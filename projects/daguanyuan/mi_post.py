# -*- coding: utf-8 -*-
"""Mitsuba 线性 EXR/npy → 电影感调色：OIDN 降噪、深度雾、辉光、胶片曲线、暗角、颗粒。"""
import os, ctypes, numpy as np
from PIL import Image, ImageFilter

_OIDN_READY = False
_TBB = '/home/user/.local/lib/python3.12/site-packages/oidn/lib.linux.x64/libtbb.so.12'
if os.path.exists(_TBB):
    ctypes.CDLL(_TBB, mode=ctypes.RTLD_GLOBAL)


def oidn_denoise(rgb, albedo=None, normal=None):
    """OIDN 1.4 线性 HDR 降噪（可选 albedo/normal 辅助），输入 HxWx3 float32。"""
    global _OIDN_READY
    try:
        import oidn
    except Exception as exc:
        print('OIDN_UNAVAILABLE', exc); return rgb
    h, w, _ = rgb.shape
    col = np.ascontiguousarray(np.clip(rgb, -1e6, 1e6), dtype=np.float32)
    out = np.ascontiguousarray(np.zeros_like(col), dtype=np.float32)
    dev = oidn.NewDevice()
    oidn.CommitDevice(dev)
    flt = oidn.NewFilter(dev, 'RT')
    oidn.SetSharedFilterImage(flt, 'color', col, oidn.FORMAT_FLOAT3, w, h)
    if albedo is not None:
        alb = np.ascontiguousarray(albedo, dtype=np.float32)
        oidn.SetSharedFilterImage(flt, 'albedo', alb, oidn.FORMAT_FLOAT3, w, h)
    if normal is not None:
        nrm = np.ascontiguousarray(normal, dtype=np.float32)
        oidn.SetSharedFilterImage(flt, 'normal', nrm, oidn.FORMAT_FLOAT3, w, h)
    oidn.SetSharedFilterImage(flt, 'output', out, oidn.FORMAT_FLOAT3, w, h)
    oidn.CommitFilter(flt)
    oidn.ExecuteFilter(flt)
    oidn.ReleaseFilter(flt)
    oidn.ReleaseDevice(dev)
    return out


def _blur(a, radius):
    """对 HxWxC float 数组做高斯模糊（借 PIL 实现）。"""
    h, w, c = a.shape
    img = Image.fromarray(np.clip(a * 255.0, 0, 255).astype(np.uint8))
    img = img.filter(ImageFilter.GaussianBlur(radius))
    return np.asarray(img, dtype=np.float32) / 255.0


def aces(x):
    a, b, c, d, e = 2.51, 0.03, 2.43, 0.59, 0.14
    return np.clip((x * (a * x + b)) / (x * (c * x + d) + e), 0, 1)


def develop(rgb, depth=None, exposure=1.0, fog_density=0.0030, fog_far=0.80,
            fog_color=(0.070, 0.095, 0.090), bloom=0.24, grain=0.007, vignette=0.22, seed=7,
            denoise=True, sky_mask_boost=True, saturation=0.94, lift=(0.012, 0.018, 0.020),
            contrast=1.06, warm_hi=(1.035, 1.0, 0.955),
            sky_mix=0.84, sky_top=(0.022, 0.042, 0.060), sky_hor=(0.065, 0.100, 0.106), sky_img=None):
    """rgb: 线性 HxWx3；depth: 距离（米）HxW 或 None。返回 uint8 HxWx3。"""
    x = np.asarray(rgb, dtype=np.float32).copy()
    h, w, _ = x.shape
    # 1) firefly 抑制（逐像素亮度截断到合理上限）
    lum = x @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    cap = 22.0
    scale = np.minimum(1.0, cap / np.maximum(lum, 1e-4))[..., None]
    x = x * scale
    # 2) 降噪：把曝光归一到 OIDN 的 [0,1] 友好范围
    if denoise:
        # OIDN 的相对误差阈值要求画面处于常见亮度量级：按非天空区中位亮度线性归一化后降噪，再等比还原
        xr = np.maximum(x * exposure, 0.0)
        lum0 = xr @ np.array([0.2126, 0.7152, 0.0722], np.float32)
        nz = lum0[lum0 > 1e-6]
        s_lum = float(np.median(nz)) if nz.size else 1.0
        s_lum = max(s_lum, 1e-4)
        xd = oidn_denoise(np.ascontiguousarray((xr / s_lum).astype(np.float32)))
        x = np.maximum(xd, 0.0) * s_lum / max(exposure, 1e-4)
    # 1.5) 逐像素天空接管：按相机方向合成的 HDR 晴空（深度为 0 的像素）
    if sky_img is not None and depth is not None:
        dep0 = np.asarray(depth, dtype=np.float32)
        if dep0.shape[:2] != (h, w):
            si = np.asarray(Image.fromarray(sky_img.astype(np.float32)).resize((w, h), Image.BILINEAR), dtype=np.float32)
            dep0 = np.asarray(Image.fromarray(dep0).resize((w, h), Image.BILINEAR), dtype=np.float32)
        else:
            si = np.asarray(sky_img, dtype=np.float32)
        sm = (dep0 <= 1e-4).astype(np.float32)[..., None]
        x = x * (1.0 - sm) + si * sm
    # 3) 深度雾（线性空间）
    if depth is not None:
        dep = np.asarray(depth, dtype=np.float32)
        if dep.shape[:2] != (h, w):
            dep = np.asarray(Image.fromarray(dep).resize((w, h), Image.BILINEAR), dtype=np.float32)
        dpos = np.clip(dep, 0, 2000.0)
        # AOV 中天空为 0：视作很远的雾
        sky = dpos <= 1e-4
        f = 1.0 - np.exp(-np.maximum(dpos - 4.0, 0.0) * fog_density)
        f = np.clip(f, 0.0, fog_far)
        if sky_mask_boost:
            f = np.where(sky, 0.0, f)
        f = f[..., None]
        # 雾色随高度/距离变化：远处更冷更亮
        fc = np.array(fog_color, np.float32)[None, None, :] * (0.75 + 0.7 * np.exp(-dpos / 90.0))[..., None]
        x = x * (1.0 - f) + fc * f
    # 3.5) 天空统一青岚暮色（保留少量原暖余晖），避免整片发灰发米
    sky_mask = None
    if depth is not None and sky_mix > 0:
        dep2 = np.asarray(depth, dtype=np.float32)
        if dep2.shape[:2] != (h, w):
            dep2 = np.asarray(Image.fromarray(dep2).resize((w, h), Image.BILINEAR), dtype=np.float32)
        sky_mask = (dep2 <= 1e-4).astype(np.float32)
    # 4) 曝光 + 色调映射
    x = x * exposure
    # 轻微暖调高光 / 冷调阴影（在 tonemap 前混合）
    x = x * np.array(warm_hi, np.float32)[None, None, :]
    y = aces(x)
    y = np.power(np.clip(y, 0, 1), 1.0 / 2.2)
    # 5) 色彩分级：冷影暖亮、轻微 S 曲线、降低一点饱和
    l = (y @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
    y = l + (y - l) * saturation
    y = y + (1 - l) * np.array(lift, np.float32)[None, None, :] * 0.7
    y = np.clip((y - 0.5) * contrast + 0.5, 0, 1)
    # 5.5) 天空统一青岚暮色（屏幕空间按纵向渐变染色 + 压暗）
    if sky_mask is not None and sky_mix > 0 and sky_img is None:
        yy = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
        top = np.array(sky_top, np.float32)[None, None, :]
        hor = np.array(sky_hor, np.float32)[None, None, :]
        scol = top * (1 - yy) + hor * yy
        lsky = (y @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
        tinted = scol * (0.55 + 1.15 * lsky) + (y - lsky) * 0.30
        tinted = np.clip(tinted, 0, 1)
        m = (sky_mask * sky_mix)[..., None]
        y = y * (1 - m) + tinted * m
    # 6) 高光辉光（屏幕叠加）
    if bloom > 0:
        hi = np.clip((y - 0.68) / 0.32, 0, 1)
        hi = np.power(hi, 1.6)
        b1 = _blur(hi, 6.0); b2 = _blur(hi, 20.0); b3 = _blur(hi, 46.0)
        glow = (0.55 * b1 + 0.35 * b2 + 0.22 * b3) * np.array([1.0, 0.82, 0.58], np.float32)[None, None, :]
        y = 1.0 - (1.0 - y) * (1.0 - np.clip(glow * bloom, 0, 1))
    # 7) 暗角
    if vignette > 0:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        nx = (xx / (w - 1) - 0.5) * 2; ny = (yy / (h - 1) - 0.5) * 2
        r = np.sqrt(nx * nx + ny * ny) / 1.414
        v = 1.0 - vignette * np.clip(r * 1.25, 0, 1) ** 2.2
        y = y * v[..., None]
    # 8) 胶片颗粒 + 轻微锐化
    rng = np.random.default_rng(seed)
    if grain > 0:
        n = rng.normal(0, grain, (h, w, 1)).astype(np.float32)
        n = _blur(n, 0.55)[..., 0:1] if False else n
        y = np.clip(y + n, 0, 1)
    img = Image.fromarray((np.clip(y, 0, 1) * 255.0).astype(np.uint8))
    img = img.filter(ImageFilter.UnsharpMask(radius=1.1, percent=28, threshold=2))
    return np.asarray(img)


def finalize(rgb, depth=None, exposure=1.25, sky_img=None, fog_density=0.0016, fog_far=0.55,
             fog_color=(0.60, 0.70, 0.76), bloom=0.10, bloom_thr=0.74, grain=0.003, vignette=0.12,
             saturation=1.12, contrast=1.05, lift=(0.006, 0.010, 0.014), warm_hi=(1.03, 1.0, 0.96),
             seed=7, denoise=True, sharpen=22):
    """晴空日光成片管线：线性HDR → 深度雾 → ACES → LDR空间OIDN降噪 → 天空合成 → 调色辉光暗角颗粒。
    OIDN 在显示空间(0~1)工作，避免暗部线性值过小导致降噪器阈值不触发。"""
    w = np.array([0.2126, 0.7152, 0.0722], np.float32)
    x = np.asarray(rgb, dtype=np.float32).copy()
    x = np.maximum(x, 0.0)
    h, wi, _ = x.shape
    # 1) firefly 限幅
    lum = x @ w
    x = x * np.minimum(1.0, 12.0 / np.maximum(lum, 1e-4))[..., None]
    # 2) 深度雾（线性）
    sky_mask = None
    if depth is not None:
        dep = np.asarray(depth, dtype=np.float32)
        if dep.shape[:2] != (h, wi):
            dep = np.asarray(Image.fromarray(dep).resize((wi, h), Image.BILINEAR), dtype=np.float32)
        dpos = np.clip(dep, 0, 2000.0)
        sky_mask = dpos <= 1e-4
        f = 1.0 - np.exp(-np.maximum(dpos - 4.0, 0.0) * fog_density)
        f = np.clip(f, 0.0, fog_far)
        f = np.where(sky_mask, 0.0, f)[..., None]
        fc = np.array(fog_color, np.float32)[None, None, :] * (0.78 + 0.5 * np.exp(-dpos / 120.0))[..., None]
        x = x * (1.0 - f) + fc * f
    # 3) 曝光 + ACES + gamma → 显示空间
    wh = np.array(warm_hi, np.float32)[None, None, :]
    y = aces(x * (exposure * wh))
    y = np.power(np.clip(y, 0, 1), 1.0 / 2.2)
    y = np.ascontiguousarray(y.astype(np.float32))
    # 4) OIDN 显示空间降噪
    if denoise:
        yd = np.clip(oidn_denoise(y), 0.0, 1.0)
        # denoise_mix<1 时保留一部分未降噪细节，避免 OIDN 把细密树叶/荷瓣抹成水彩
        y = yd * denoise_mix + y * (1.0 - denoise_mix)
    # 5) 天空合成（同样走 ACES，颜色与场景一致）
    if sky_img is not None and sky_mask is not None:
        si = np.asarray(sky_img, dtype=np.float32)
        if si.shape[:2] != (h, wi):
            si = np.asarray(Image.fromarray(si).resize((wi, h), Image.BILINEAR), dtype=np.float32)
        sd = np.power(aces(np.maximum(si, 0) * (exposure * wh)), 1.0 / 2.2)
        m = sky_mask[..., None]
        y = y * (1.0 - m) + sd * m
    # 6) 调色：饱和 / 对比 / 冷影暖亮
    l = (y @ w)[..., None]
    y = l + (y - l) * saturation
    lv = np.array(lift, np.float32)[None, None, :]
    y = y * (1.0 - lv) + lv
    y = np.clip((y - 0.5) * contrast + 0.5, 0, 1)
    # 7) 高光辉光
    if bloom > 0:
        hi = np.clip((y - bloom_thr) / max(1.0 - bloom_thr, 1e-3), 0, 1)
        hi = np.power(hi, 1.5)
        b1 = _blur(hi, 5.0); b2 = _blur(hi, 16.0); b3 = _blur(hi, 40.0)
        glow = (0.5 * b1 + 0.34 * b2 + 0.22 * b3) * np.array([1.0, 0.86, 0.66], np.float32)[None, None, :]
        y = 1.0 - (1.0 - y) * (1.0 - np.clip(glow * bloom, 0, 1))
    # 8) 暗角
    if vignette > 0:
        yy, xx = np.mgrid[0:h, 0:wi].astype(np.float32)
        nx = (xx / max(wi - 1, 1) - 0.5) * 2; ny = (yy / max(h - 1, 1) - 0.5) * 2
        r = np.sqrt(nx * nx + ny * ny) / 1.414
        v = 1.0 - vignette * np.clip(r * 1.25, 0, 1) ** 2.2
        y = y * v[..., None]
    # 9) 颗粒 + 轻微锐化
    rng = np.random.default_rng(seed)
    if grain > 0:
        n = rng.normal(0, grain, (h, wi, 1)).astype(np.float32)
        y = np.clip(y + n, 0, 1)
    img = Image.fromarray((np.clip(y, 0, 1) * 255.0).astype(np.uint8))
    if sharpen > 0:
        img = img.filter(ImageFilter.UnsharpMask(radius=1.0, percent=sharpen, threshold=2))
    return np.asarray(img)


def _smoothstep(a, b, x):
    t = np.clip((x - a) / max(b - a, 1e-6), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def _blur_f(a, radius):
    """float 高斯模糊（借 PIL 单通道 L 模式，8bit 足够用于屏幕空间辉光）。"""
    if radius <= 0.3:
        return a
    h, w = a.shape[:2]
    chans = []
    if a.ndim == 2:
        base = a[..., None]
    else:
        base = a
    for c in range(base.shape[2]):
        img = Image.fromarray(np.clip(base[..., c] * 255.0, 0, 255).astype(np.uint8), mode='L')
        img = img.filter(ImageFilter.GaussianBlur(radius))
        chans.append(np.asarray(img, dtype=np.float32) / 255.0)
    return np.stack(chans, axis=-1) if a.ndim == 3 else chans[0]


def finalize_cinema(rgb, depth, cam, exposure=1.05, fog_density=0.0070, fog_max=0.92,
                    fog_color=(0.34, 0.44, 0.46), mist_strength=0.20, mist_height=1.15,
                    mist_color=(0.50, 0.62, 0.64), sky_gain=1.0, bloom_tight=0.30, bloom_wide=0.14,
                    bloom_thr=(0.76, 0.90), grain=0.008, vignette=0.34, saturation=1.02,
                    contrast=0.16, shadow_tint=(0.86, 1.00, 1.02), high_tint=(1.06, 1.00, 0.90),
                    black=0.012, white=0.985, lift=(0.006, 0.012, 0.014), seed=7, denoise=True,
                    sharpen=24, warm_hi=(1.03, 1.0, 0.96), water_z=-0.34, mist_scale=0.0, shaft_strength=0.38,
                    sky_hdri=None, hdri_warm=1.0, hdri_cloud=1.0, denoise_mix=1.0):
    """东方古典电影成片管线：45/50/5 明暗律 + 深度远雾 + 贴水低雾 + 冷影暖亮分离 + 双层柔光。"""
    import dg_sky
    w3 = np.array([0.2126, 0.7152, 0.0722], np.float32)
    x = np.asarray(rgb, dtype=np.float32).copy()
    x = np.maximum(x, 0.0)
    h, wi, _ = x.shape
    # 1) firefly 限幅
    lum0 = x @ w3
    x = x * np.minimum(1.0, 14.0 / np.maximum(lum0, 1e-4))[..., None]
    # 2) 准备深度/天空/世界坐标
    dep = np.asarray(depth, dtype=np.float32) if depth is not None else np.zeros((h, wi), np.float32)
    if dep.shape[:2] != (h, wi):
        dep = np.asarray(Image.fromarray(dep).resize((wi, h), Image.BILINEAR), dtype=np.float32)
    sky_mask = dep <= 1e-4
    dpos = np.clip(dep, 0.0, 2000.0)
    D = dg_sky.camera_rays(cam, wi, h)
    loc = np.array(cam['loc'], np.float32)
    wx = loc[0] + D[..., 0] * dpos
    wy = loc[1] + D[..., 1] * dpos
    wz = loc[2] + D[..., 2] * dpos
    # 3) 远景空气透视雾
    f_far = 1.0 - np.exp(-np.maximum(dpos - 5.0, 0.0) * fog_density)
    f_far = np.clip(f_far, 0.0, fog_max)
    f_far = np.where(sky_mask, 0.0, f_far)
    fc = np.array(fog_color, np.float32)[None, None, :] * (0.80 + 0.45 * np.exp(-dpos / 110.0))[..., None]
    x = x * (1.0 - f_far[..., None]) + fc * f_far[..., None]
    # 4) 贴水低雾带（世界高度受限 + 低频漂移带，模拟水面浮岚）
    if mist_strength > 0:
        hz = np.clip((wz - water_z) / max(mist_height, 1e-3), 0.0, 6.0)
        mprof = np.exp(-hz * 1.7)
        dr = _smoothstep(3.0, 16.0, dpos) * (1.0 - _smoothstep(55.0, 120.0, dpos))
        flow = 0.72 + 0.28 * np.sin(wx * 0.21 + wy * 0.13 + 0.7) * np.sin(wy * 0.17 - wx * 0.05 + 2.1)
        f_low = np.clip(mist_strength * mprof * dr * flow, 0.0, 0.75)
        if mist_scale > 0:
            f_low = f_low * mist_scale
        f_low = np.where(sky_mask, 0.0, f_low)
        mc = np.array(mist_color, np.float32)[None, None, :]
        x = x * (1.0 - f_low[..., None]) + mc * f_low[..., None]
    # 5) 天空接管（合成 HDR 天光，走同一曝光与 ACES）
    if cam is not None:
        if sky_hdri:
            import hdri_bg
            sky = hdri_bg.render_hdri_for_cam(cam, wi, h, sky_hdri, gain=sky_gain, warm=hdri_warm, cloud_boost=hdri_cloud)
        else:
            sky = dg_sky.render_sky_for_cam(cam, wi, h, gain=sky_gain)
        sm = sky_mask[..., None]
        x = x * (1.0 - sm) + sky * sm
    # 5.5) 屏幕空间体积光：以日盘为汇聚点，从树冠/亭檐缝隙透出的径向光柱（线性空间叠加）
    if shaft_strength > 0 and cam is not None:
        loc_c = np.array(cam['loc'], np.float64); tgt_c = np.array(cam['target'], np.float64)
        fwd_c = tgt_c - loc_c; fwd_c /= np.linalg.norm(fwd_c)
        right_c = np.cross(fwd_c, np.array([0.0, 0.0, 1.0])); right_c /= np.linalg.norm(right_c)
        up_c = np.cross(right_c, fwd_c)
        sunv = dg_sky.SUN_TO.astype(np.float64)
        sf = float(np.dot(sunv, fwd_c))
        if sf > 0.08:
            fovx = 2.0 * np.arctan(0.5 * cam['sensor_width'] / cam['lens'])
            tanx = np.tan(fovx / 2.0); tany = tanx * h / wi
            nx_s = float(np.dot(sunv, right_c)) / (sf * tanx)
            ny_s = float(np.dot(sunv, up_c)) / (sf * tany)
            sun_x = (nx_s * 0.5 + 0.5) * wi
            sun_y = (1.0 - (ny_s * 0.5 + 0.5)) * h
            # 光源图：未被遮挡的天空 + 靠近太阳方向加权
            ang_s = np.arccos(np.clip(D @ dg_sky.SUN_TO, -1.0, 1.0)).astype(np.float32)
            sky_lum = x @ w3
            src = np.where(sky_mask, np.clip(sky_lum, 0.0, 3.0), 0.0) * np.exp(-(ang_s / 0.26) ** 2)
            # 树冠/亭檐遮挡（深度近处像素记为遮挡，防止把建筑亮面当光源）
            yy_i, xx_i = np.mgrid[0:h, 0:wi].astype(np.float32)
            dx_s = sun_x - xx_i; dy_s = sun_y - yy_i
            acc = np.zeros((h, wi), np.float32); wsum = 0.0
            NS = 22
            for i in range(1, NS + 1):
                t = i / NS
                sx_i = np.clip((xx_i + dx_s * t * 0.94).astype(np.int32), 0, wi - 1)
                sy_i = np.clip((yy_i + dy_s * t * 0.94).astype(np.int32), 0, h - 1)
                wgt = (1.0 - t * 0.86) ** 2
                acc += src[sy_i, sx_i] * wgt; wsum += wgt
            shafts = acc / max(wsum, 1e-3)
            # 只让光束略微溢出遮挡边缘，不把整个画面拉灰
            shafts = _blur_f(np.clip(shafts, 0.0, 1.6), max(1.0, 2.2 * wi / 1280.0))
            x = x + shafts[..., None] * np.array([1.0, 0.70, 0.40], np.float32)[None, None, :] * shaft_strength
    # 6) 曝光 + ACES + gamma → 显示空间
    wh = np.array(warm_hi, np.float32)[None, None, :]
    y = aces(x * (exposure * wh))
    y = np.power(np.clip(y, 0.0, 1.0), 1.0 / 2.2)
    y = np.ascontiguousarray(y.astype(np.float32))
    # 7) 显示空间 OIDN
    if denoise:
        yd = np.clip(oidn_denoise(y), 0.0, 1.0)
        # denoise_mix<1 时保留一部分未降噪细节，避免 OIDN 把细密树叶/荷瓣抹成水彩
        y = yd * denoise_mix + y * (1.0 - denoise_mix)
    # 8) 调色：冷影暖亮分离 + S 曲线 + 饱和
    lum = (y @ w3)[..., None]
    t = _smoothstep(0.06, 0.70, lum)
    st = np.array(shadow_tint, np.float32)[None, None, :]
    ht = np.array(high_tint, np.float32)[None, None, :]
    y = y * (st * (1.0 - t) + ht * t)
    lv = np.array(lift, np.float32)[None, None, :]
    y = y + (1.0 - y) * lv
    y = np.clip((y - black) / max(white - black, 1e-4), 0.0, 1.0)
    if contrast > 0:
        y = y + contrast * (y * y * (3.0 - 2.0 * y) - y)
    lum = (y @ w3)[..., None]
    y = np.clip(lum + (y - lum) * saturation, 0.0, 1.0)
    # 9) 双层柔光：紧致暖晕 + 宽阔 Pro-Mist
    if bloom_tight > 0 or bloom_wide > 0:
        t1, t2 = bloom_thr
        hi1 = np.clip((y - t1) / max(1.0 - t1, 1e-3), 0.0, 1.0) ** 1.8
        hi2 = np.clip((y - t2) / max(1.0 - t2, 1e-3), 0.0, 1.0) ** 1.5
        r = wi / 1280.0
        b_t = 0.55 * _blur_f(hi1, max(1.2, 3.5 * r)) + 0.45 * _blur_f(hi1, max(1.2, 11.0 * r))
        b_w = _blur_f(hi2, max(1.2, 34.0 * r))
        glow = (b_t * bloom_tight + b_w * bloom_wide) * np.array([1.0, 0.84, 0.64], np.float32)[None, None, :]
        y = 1.0 - (1.0 - y) * (1.0 - np.clip(glow, 0.0, 1.0))
    # 10) 暗角
    if vignette > 0:
        yy, xx = np.mgrid[0:h, 0:wi].astype(np.float32)
        nx = (xx / max(wi - 1, 1) - 0.5) * 2.0
        ny = (yy / max(h - 1, 1) - 0.5) * 2.0
        rr = np.sqrt(nx * nx + ny * ny) / 1.414
        v = 1.0 - vignette * np.clip(rr * 1.18, 0.0, 1.0) ** 2.0
        y = y * v[..., None]
    # 11) 颗粒 + 轻微锐化
    rng = np.random.default_rng(seed)
    if grain > 0:
        n = rng.normal(0.0, grain, (h, wi, 1)).astype(np.float32)
        y = np.clip(y + n, 0.0, 1.0)
    img = Image.fromarray((np.clip(y, 0.0, 1.0) * 255.0).astype(np.uint8))
    if sharpen > 0:
        img = img.filter(ImageFilter.UnsharpMask(radius=1.0, percent=sharpen, threshold=2))
    return np.asarray(img)


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--inp', required=True, help='linear npy or exr')
    ap.add_argument('--depth', default=None)
    ap.add_argument('--out', required=True)
    ap.add_argument('--exp', type=float, default=1.0)
    args = ap.parse_args()
    arr = np.load(args.inp) if args.inp.endswith('.npy') else None
    dep = np.load(args.depth) if args.depth else None
    out = develop(arr, dep, exposure=args.exp)
    Image.fromarray(out).save(args.out, quality=93)
