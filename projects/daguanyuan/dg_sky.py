# -*- coding: utf-8 -*-
"""破晓晴空 HDR 生成：青蓝天顶 → 暖金地平线，受低角日照染金的积云，太阳辉光。
坐标：Blender/Mitsuba 场景统一 Z-up（x 东、y 北、z 天顶）。
一份函数两处用：导出等距柱状环境图给全局照明；后处理按相机像素方向逐像素合成清晰天空。
"""
import numpy as np

SUN_TO = np.array([0.74, -0.62, 0.30], np.float32)   # 指向太阳（东南偏东低角，仰角约 17°：暖金长影）
import os as _os
if _os.environ.get('DG_SUN_TO'):
    SUN_TO = np.array([float(v) for v in _os.environ['DG_SUN_TO'].split(',')], np.float32)
SUN_TO = SUN_TO / np.linalg.norm(SUN_TO)
SUN_PROP = (-SUN_TO).astype(np.float32).tolist()         # 光传播方向


def _vnoise(x, y, seed=0):
    xi = np.floor(x).astype(np.int64); yi = np.floor(y).astype(np.int64)
    xf = (x - xi).astype(np.float32); yf = (y - yi).astype(np.float32)
    xf = xf * xf * (3 - 2 * xf); yf = yf * yf * (3 - 2 * yf)

    def h(i, j):
        n = (i * 374761393 + j * 668265263 + seed * 982451653) & 0x7fffffff
        n = ((n ^ (n >> 13)) * 1274126177) & 0x7fffffff
        n = n ^ (n >> 16)
        return (n & 0xffff).astype(np.float32) / 65535.0
    a = h(xi, yi); b = h(xi + 1, yi); c = h(xi, yi + 1); d = h(xi + 1, yi + 1)
    return (a * (1 - xf) + b * xf) * (1 - yf) + (c * (1 - xf) + d * xf) * yf


def _fbm(x, y, octv=5, seed=0, lac=2.03, gain=0.5):
    s = np.zeros_like(x, dtype=np.float32); amp = 1.0; norm = 0.0; f = 1.0
    for o in range(octv):
        s += amp * _vnoise(x * f, y * f, seed + o * 17).astype(np.float32)
        norm += amp; amp *= gain; f *= lac
    return s / norm


def sky_rgb(dx, dy, dz, sun_disc=True):
    """dx,dy,dz: 同形状 float 数组（任意形状）。返回 (...,3) 线性辐射亮度。"""
    dx = np.asarray(dx, np.float32); dy = np.asarray(dy, np.float32); dz = np.asarray(dz, np.float32)
    n = np.sqrt(dx * dx + dy * dy + dz * dz) + 1e-8
    dx = dx / n; dy = dy / n; dz = dz / n
    cosang = np.clip(dx * SUN_TO[0] + dy * SUN_TO[1] + dz * SUN_TO[2], -1, 1)
    ang = np.arccos(cosang)
    h = np.clip(dz, 0, 1)

    zen = np.array([0.016, 0.052, 0.155], np.float32)
    midc = np.array([0.048, 0.155, 0.335], np.float32)
    cool_h = np.array([0.105, 0.230, 0.450], np.float32)
    warm_h = np.array([1.220, 0.460, 0.095], np.float32)

    t1 = np.clip(h / 0.155, 0, 1)[..., None]
    t2 = np.clip((h - 0.155) / 0.60, 0, 1)[..., None]
    sky = cool_h * (1 - t1) + midc * t1
    sky = sky * (1 - t2) + zen * t2

    lowf = np.exp(-(h / 0.105) ** 1.5)
    # 太阳方向暖晕：贴地平强，10° 以上迅速让位给冷蓝，不再把整片天染成奶油
    warmw = np.exp(-(ang / 0.42) ** 2) * (0.12 + 0.78 * lowf + 0.10 * np.exp(-(h / 0.22) ** 2)) * 0.88
    sky = sky * (1 - warmw[..., None]) + warm_h * warmw[..., None]
    # 地平线环带微暖（远离太阳一侧保持冷蓝）
    ring = np.exp(-(h / 0.062) ** 1.5) * 0.17
    sky = sky * (1 - ring[..., None]) + np.array([0.88, 0.44, 0.20], np.float32) * ring[..., None]

    if sun_disc:
        halo = (1.10 * np.exp(-(ang / 0.065) ** 2) + 0.16 * np.exp(-(ang / 0.22) ** 1.5))[..., None] \
            * np.array([1.0, 0.62, 0.30], np.float32)
        disc = np.exp(-(ang / 0.0070) ** 2)[..., None] * np.array([130.0, 92.0, 52.0], np.float32)
        sky = sky + (halo + disc) * (lowf * np.clip(dz * 16, 0, 1))[..., None]
    else:
        halo = (0.20 * np.exp(-(ang / 0.11) ** 2))[..., None] * np.array([1.0, 0.64, 0.34], np.float32)
        sky = sky + halo * (lowf * np.clip(dz * 14, 0, 1))[..., None]

    # 透视云顶平面（第四轮 v3）：横向铺展的碎积云带 + 细碎絮状边缘 + 方向明暗，避免单块平滑“剪纸云”
    denom = np.maximum(dz + 0.38, 0.10)
    qx = dx / denom * 1.26 + 3.1
    qy = dy / denom * 1.26 - 1.7
    # 小尺度域扭曲：拉出絮状卷曲而不把整朵云拖成糊片
    wx = (_fbm(qx * 1.15 + 4.0, qy * 1.15, 3, 71) - 0.5) * 0.34 \
        + (_fbm(qx * 3.6, qy * 3.4 + 5.0, 3, 72) - 0.5) * 0.14
    wy = (_fbm(qx * 1.15, qy * 1.15 + 9.0, 3, 73) - 0.5) * 0.34 \
        + (_fbm(qx * 3.6 + 2.0, qy * 3.4, 3, 74) - 0.5) * 0.14
    q1x, q1y = qx + wx, qy + wy
    # 鱼鳞状高积云：主团 + 中尺度分瓣 + 细碎絮边（近各向同性，避免整片横抹）
    f1 = _fbm(q1x * 2.05, q1y * 1.85, 5, 11)
    f2 = _fbm(q1x * 5.4 + 8.0, q1y * 4.8, 4, 47)
    f3 = _fbm(q1x * 13.0, q1y * 11.0 + 3.0, 3, 83)
    f4 = _fbm(q1x * 27.0 + 1.0, q1y * 23.0, 3, 131)
    dens = 0.42 * f1 + 0.30 * f2 + 0.18 * f3 + 0.10 * f4
    lo, hi = 0.552, 0.603
    cl = np.clip((dens - lo) / (hi - lo), 0, 1)
    cl = cl * cl * (3 - 2 * cl)
    # 低云带（只在低空出现，细长层次）
    lo2, hi2 = 0.535, 0.598
    clb = np.clip((dens * 0.92 + 0.08 * f3 - lo2) / (hi2 - lo2), 0, 1)
    clb = clb * clb * (3 - 2 * clb) * np.clip(1.0 - h / 0.18, 0, 1) ** 0.85
    cl = np.clip(np.maximum(cl, clb * 0.85), 0, 1)
    cl = cl * np.clip((dz - 0.010) / 0.036, 0, 1)
    # 朝太阳方向平移采样密度：密度沿光向下降的一侧为迎光面（伪体积明暗）
    sx_, sy_ = SUN_TO[0] * 0.40, SUN_TO[1] * 0.40
    s1 = _fbm((q1x + sx_) * 2.05, (q1y + sy_) * 1.85, 5, 11)
    s2 = _fbm((q1x + sx_) * 5.4 + 8.0, (q1y + sy_) * 4.8, 4, 47)
    ds = 0.42 * s1 + 0.30 * s2 + 0.18 * f3 + 0.10 * f4
    bevel = np.clip((dens - ds) / 0.018, -1, 1)          # >0 正对太阳的云面
    wisp = _fbm(q1x * 7.5 + 2.0, q1y * 6.5 - 4.0, 4, 97)
    wisp2 = _fbm(q1x * 18.0, q1y * 15.0 + 6.0, 3, 101)
    # 受光量：太阳侧暖、背光侧紫蓝；云缘与迎光面亮，云腹暗
    sunside = np.exp(-(ang / 0.64) ** 2) * (0.34 + 0.28 * lowf)
    edge = np.clip(1.0 - np.abs(dens - 0.582) / 0.040, 0, 1)
    sunlit = np.clip(0.07 + 0.44 * sunside + 0.28 * edge + 0.44 * bevel
                     + 0.46 * (wisp - 0.5) + 0.16 * (wisp2 - 0.5), 0, 1)
    lit = sunlit[..., None]
    c_sh = np.array([0.170, 0.145, 0.235], np.float32)
    c_mid = np.array([0.520, 0.370, 0.440], np.float32)
    hgt = np.clip(h / 0.40, 0, 1)[..., None]
    c_li = (np.array([1.16, 0.52, 0.16], np.float32) * (1 - hgt)
            + np.array([0.82, 0.34, 0.30], np.float32) * hgt)
    ccol = c_sh * (1 - lit) + c_mid * lit * 0.85
    lw = np.clip((sunlit - 0.22) / 0.46, 0, 1)[..., None] ** 1.15
    ccol = ccol * (1 - lw) + c_li * lw
    # 云腹厚度遮挡：密度高处沉入暗蓝紫，保持受光边明亮
    cthick = np.clip((dens - 0.556) / 0.09, 0, 1) * (0.34 - 0.26 * np.clip(bevel, 0, 1))
    ccol = ccol * (1 - cthick[..., None])
    ccol = ccol * (0.82 + 0.26 * np.clip((h - 0.04) / 0.24, 0, 1))[..., None]
    # 云的不透明度随细碎噪声破损，边缘半透，露出天色
    opac = cl * (0.78 + 0.22 * np.clip((f3 - 0.30) / 0.35, 0, 1)) * 0.86
    sky = sky * (1 - opac[..., None]) + ccol * opac[..., None]

    # 高空横向卷层云带：给冷蓝天几缕粉紫丝缕，打破天空的平涂感
    band = _fbm(qx * 1.30 + 11.0, qy * 5.0 - 3.0, 4, 151)
    band = np.clip((band - 0.575) / 0.12, 0, 1)
    band = band * band * (3 - 2 * band) * np.clip((dz - 0.03) / 0.12, 0, 1)
    bw = (np.exp(-(ang / 0.85) ** 2) * 0.60 + 0.10)[..., None]
    bcol = np.array([0.28, 0.30, 0.50], np.float32) * (1 - bw) + np.array([0.95, 0.58, 0.46], np.float32) * bw
    sky = sky * (1 - 0.11 * band[..., None]) + bcol * (0.11 * band[..., None])

    # 高层卷云：被风吹成细长丝缕，近太阳处染粉金
    if sun_disc:
        qpx = dx / np.maximum(dz + 0.30, 0.08) * 0.30 + 1.0
        qpy = dy / np.maximum(dz + 0.30, 0.08) * 0.30 + 5.0
        cir = _fbm(qpx * 1.1 + _fbm(qpx * 1.7, qpy * 1.7, 3, 31) * 0.6, qpy * 3.6, 4, 29)
        cir = np.clip((cir - 0.60) / 0.18, 0, 1) * np.clip((dz - 0.06) / 0.18, 0, 1)
        cirw = np.clip(np.exp(-(ang / 0.70) ** 2) * 0.75 + 0.12, 0, 1)[..., None]
        cir_c = np.array([0.44, 0.52, 0.66], np.float32) * (1 - cirw) + np.array([0.98, 0.68, 0.58], np.float32) * cirw
        sky = sky * (1 - 0.10 * cir[..., None]) + cir_c * (0.10 * cir[..., None])

    gnd = np.array([0.13, 0.15, 0.12], np.float32)
    below = np.clip(-dz / 0.10, 0, 1)[..., None]
    sky = sky * (1 - below) + gnd * below
    return sky.astype(np.float32)


def make_equirect(W=2048, H=1024, sun_disc=False):
    u = (np.arange(W, dtype=np.float32) + 0.5) / W
    v = (np.arange(H, dtype=np.float32) + 0.5) / H
    U, V = np.meshgrid(u, v)
    az = (U - 0.5) * 2 * np.pi
    el = (0.5 - V) * np.pi
    dx = np.cos(el) * np.cos(az); dy = np.cos(el) * np.sin(az); dz = np.sin(el)
    return sky_rgb(dx, dy, dz, sun_disc=sun_disc)


def camera_rays(cam, W, H):
    """返回 (H,W,3) 归一化视线方向（Z-up，与 scene.json 相机参数一致）。"""
    loc = np.array(cam['loc'], np.float64); tgt = np.array(cam['target'], np.float64)
    fwd = tgt - loc; fwd /= np.linalg.norm(fwd)
    up = np.array([0.0, 0.0, 1.0])
    right = np.cross(fwd, up); right /= np.linalg.norm(right)
    upv = np.cross(right, fwd)
    fov = 2.0 * np.arctan(0.5 * cam['sensor_width'] / cam['lens'])
    tanx = np.tan(fov / 2.0); tany = tanx * H / W
    xs = ((np.arange(W, dtype=np.float64) + 0.5) / W * 2 - 1) * tanx
    ys = (1 - (np.arange(H, dtype=np.float64) + 0.5) / H * 2) * tany
    X, Y = np.meshgrid(xs, ys)
    D = fwd[None, None, :] + X[..., None] * right[None, None, :] + Y[..., None] * upv[None, None, :]
    D /= np.linalg.norm(D, axis=-1, keepdims=True)
    return D.astype(np.float32)


def render_sky_for_cam(cam, W, H, gain=1.0):
    D = camera_rays(cam, W, H)
    return sky_rgb(D[..., 0], D[..., 1], D[..., 2]) * gain