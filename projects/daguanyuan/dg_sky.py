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
    cool_h = np.array([0.185, 0.315, 0.490], np.float32)
    warm_h = np.array([1.050, 0.420, 0.120], np.float32)

    t1 = np.clip(h / 0.155, 0, 1)[..., None]
    t2 = np.clip((h - 0.155) / 0.60, 0, 1)[..., None]
    sky = cool_h * (1 - t1) + midc * t1
    sky = sky * (1 - t2) + zen * t2

    lowf = np.exp(-(h / 0.115) ** 1.4)
    # 太阳方向暖晕：贴地平强，10° 以上迅速让位给冷蓝，不再把整片天染成奶油
    warmw = np.exp(-(ang / 0.55) ** 2) * (0.055 + 0.88 * lowf) * 0.88
    sky = sky * (1 - warmw[..., None]) + warm_h * warmw[..., None]
    # 地平线环带微暖（远离太阳一侧保持冷蓝）
    ring = np.exp(-(h / 0.060) ** 1.5) * 0.20
    sky = sky * (1 - ring[..., None]) + np.array([0.78, 0.46, 0.32], np.float32) * ring[..., None]

    if sun_disc:
        halo = (1.10 * np.exp(-(ang / 0.065) ** 2) + 0.16 * np.exp(-(ang / 0.22) ** 1.5))[..., None] \
            * np.array([1.0, 0.62, 0.30], np.float32)
        disc = np.exp(-(ang / 0.0070) ** 2)[..., None] * np.array([130.0, 92.0, 52.0], np.float32)
        sky = sky + (halo + disc) * (lowf * np.clip(dz * 16, 0, 1))[..., None]
    else:
        halo = (0.20 * np.exp(-(ang / 0.11) ** 2))[..., None] * np.array([1.0, 0.64, 0.34], np.float32)
        sky = sky + halo * (lowf * np.clip(dz * 14, 0, 1))[..., None]

    # 透视云顶平面：大块积云 + 细节侵蚀 + 云缘银边
    denom = np.maximum(dz + 0.40, 0.10)
    qx = dx / denom * 1.05 + 3.1
    qy = dy / denom * 1.05 - 1.7
    # 轻域扭曲让云缘呈卷曲絮状
    wx = (_fbm(qx * 0.8 + 4.0, qy * 0.8, 3, 71) - 0.5) * 0.40
    wy = (_fbm(qx * 0.8, qy * 0.8 + 9.0, 3, 73) - 0.5) * 0.40
    q1x, q1y = qx + wx, qy + wy
    f1 = _fbm(q1x * 1.30, q1y * 1.30, 5, 11)
    f2 = _fbm(q1x * 3.8 + 8.0, q1y * 3.8, 4, 47)
    f3 = _fbm(q1x * 8.2, q1y * 8.2 + 3.0, 3, 83)
    dens = 0.62 * f1 + 0.28 * f2 + 0.10 * f3
    lo, hi = 0.580, 0.670
    cl = np.clip((dens - lo) / (hi - lo), 0, 1)
    cl = cl * cl * (3 - 2 * cl)
    cl = cl * np.clip((dz - 0.012) / 0.045, 0, 1)
    # 云顶亮缘（密度梯度）与太阳同向的受光面
    grad = np.clip((dens - 0.625) / 0.080, -1, 1)
    edge = np.clip(1.0 - np.abs(dens - 0.640) / 0.062, 0, 1)
    sunlit = np.clip(np.exp(-(ang / 0.52) ** 2) * (0.20 + 0.62 * lowf) + 0.46 * edge + 0.22 * grad, 0, 1)[..., None]
    c_sh = np.array([0.030, 0.055, 0.125], np.float32)
    c_mid = np.array([0.14, 0.165, 0.265], np.float32)
    c_li = np.array([0.98, 0.56, 0.24], np.float32)
    ccol = c_sh * (1 - sunlit) + c_mid * sunlit
    ccol = ccol * (1 - np.clip(sunlit * 1.25, 0, 1)) + c_li * np.clip(sunlit * 1.25, 0, 1)
    cthick = np.clip((dens - 0.60) / 0.14, 0, 1) * 0.35
    ccol = ccol * (1 - cthick[..., None] * 0.55)
    cl = cl * (0.86 + 0.14 * f3)
    sky = sky * (1 - 0.96 * cl[..., None]) + ccol * (0.96 * cl[..., None])

    # 高层卷云：被风吹成细长丝缕，近太阳处染粉金
    if sun_disc:
        qpx = dx / np.maximum(dz + 0.30, 0.08) * 0.30 + 1.0
        qpy = dy / np.maximum(dz + 0.30, 0.08) * 0.30 + 5.0
        cir = _fbm(qpx * 1.1 + _fbm(qpx * 1.7, qpy * 1.7, 3, 31) * 0.6, qpy * 3.6, 4, 29)
        cir = np.clip((cir - 0.60) / 0.18, 0, 1) * np.clip((dz - 0.06) / 0.18, 0, 1)
        cirw = np.clip(np.exp(-(ang / 0.70) ** 2) * 0.75 + 0.12, 0, 1)[..., None]
        cir_c = np.array([0.44, 0.52, 0.66], np.float32) * (1 - cirw) + np.array([0.98, 0.68, 0.58], np.float32) * cirw
        sky = sky * (1 - 0.16 * cir[..., None]) + cir_c * (0.16 * cir[..., None])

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