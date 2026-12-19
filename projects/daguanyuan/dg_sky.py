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

    zen = np.array([0.020, 0.058, 0.135], np.float32)
    midc = np.array([0.072, 0.178, 0.310], np.float32)
    cool_h = np.array([0.330, 0.420, 0.455], np.float32)
    warm_h = np.array([1.150, 0.720, 0.390], np.float32)

    t1 = np.clip(h / 0.30, 0, 1)[..., None]
    t2 = np.clip((h - 0.30) / 0.70, 0, 1)[..., None]
    sky = cool_h * (1 - t1) + midc * t1
    sky = sky * (1 - t2) + zen * t2

    lowf = np.exp(-(h / 0.24) ** 1.6)
    warm = (np.exp(-(ang / 0.50) ** 2) * lowf)[..., None]
    sky = sky * (1 - 0.88 * warm) + warm_h * (0.88 * warm)

    if sun_disc:
        halo = (1.90 * np.exp(-(ang / 0.11) ** 2) + 0.50 * np.exp(-(ang / 0.40) ** 1.5))[..., None] \
            * np.array([1.0, 0.68, 0.38], np.float32)
        disc = np.exp(-(ang / 0.0075) ** 2)[..., None] * np.array([140.0, 100.0, 58.0], np.float32)
        sky = sky + (halo + disc) * (lowf * np.clip(dz * 18, 0, 1))[..., None]
    else:
        # 照明用环境图：抹掉极亮的日盘（太阳由 directional 灯负责），避免二次太阳与萤火虫噪点
        halo = (0.55 * np.exp(-(ang / 0.16) ** 2))[..., None] * np.array([1.0, 0.70, 0.42], np.float32)
        sky = sky + halo * (lowf * np.clip(dz * 14, 0, 1))[..., None]

    # 透视云顶平面：云团近大远小，地平线附近压成薄层并被雾吃掉
    denom = np.maximum(dz + 0.20, 0.07)
    qx = dx / denom * 0.52 + 3.1
    qy = dy / denom * 0.52 - 1.7
    f1 = _fbm(qx * 1.45, qy * 1.45, 5, 11)
    f2 = _fbm(qx * 4.1 + 8.0, qy * 4.1, 4, 47)
    dens = 0.70 * f1 + 0.30 * f2
    cl = np.clip((dens - 0.520) / 0.140, 0, 1)
    cl = cl * cl * (3 - 2 * cl)
    cl = cl * np.clip((dz - 0.012) / 0.06, 0, 1)
    edge = np.clip(1.0 - np.abs(dens - 0.595) / 0.10, 0, 1)
    litw = np.clip(np.exp(-(ang / 0.50) ** 2) * 1.0 + 0.06 + 0.42 * edge, 0, 1)[..., None]
    c_sh = np.array([0.145, 0.205, 0.275], np.float32)
    c_li = np.array([1.28, 0.92, 0.60], np.float32)
    ccol = c_sh * (1 - litw) + c_li * litw
    sky = sky * (1 - 0.90 * cl[..., None]) + ccol * (0.90 * cl[..., None])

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