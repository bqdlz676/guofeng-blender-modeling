# -*- coding: utf-8 -*-
"""真实 HDRI 天空背景（Poly Haven CC0）：按场景太阳方位对齐，做黄昏暖调分级后用于主镜背景。
只替换背景天空合成，场景照明仍由 dg_sky + 方向光控制，保证与既有曝光/雾/光柱一致。"""
import os, numpy as np
import mitsuba as mi
import dg_sky

ROOT = os.path.dirname(os.path.abspath(__file__))
HD = os.path.join(ROOT, 'assets_real', 'hdris')
_cache = {}

def _load(path):
    if path not in _cache:
        arr = np.array(mi.Bitmap(path), dtype=np.float32)
        if arr.ndim == 3 and arr.shape[2] > 3: arr = arr[..., :3]
        _cache[path] = arr
    return _cache[path]

def _sun_uv(arr):
    # 在低分辨率上找最亮区域中心，作为 HDRI 的太阳方位
    a = arr[::8, ::8]; h, w = a.shape[:2]
    lum = a @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    # 列方向平滑避免单像素 hot pixel
    cs = lum.mean(axis=0)
    j = int(np.argmax(cs))
    return (j + 0.5) / w, (float(lum[:, max(0, j-2):j+3].mean()),)

def render_hdri_for_cam(cam, W, H, path, gain=1.0, warm=1.0, cloud_boost=1.0):
    arr = _load(path); ah, aw = arr.shape[:2]
    us, _ = _sun_uv(arr)
    D = dg_sky.camera_rays(cam, W, H).astype(np.float32)
    dx, dy, dz = D[..., 0], D[..., 1], D[..., 2]
    # 世界方位角 → HDRI 经度，对齐太阳方位
    th_w = np.arctan2(dy, dx)
    th_sun = float(np.arctan2(dg_sky.SUN_TO[1], dg_sky.SUN_TO[0]))
    u = (th_w - th_sun) / (2 * np.pi) + us
    u = u - np.floor(u)
    v = np.arccos(np.clip(dz, -1.0, 1.0)) / np.pi
    fx = u * aw - 0.5; fy = v * ah - 0.5
    x0 = np.floor(fx).astype(np.int32); y0 = np.floor(fy).astype(np.int32)
    wx = (fx - x0)[..., None]; wy = (fy - y0)[..., None]
    x1 = (x0 + 1) % aw; y1 = np.clip(y0 + 1, 0, ah - 1); x0 %= aw; y0 = np.clip(y0, 0, ah - 1)
    c = (arr[y0, x0] * (1 - wx) + arr[y0, x1] * wx) * (1 - wy) + (arr[y1, x0] * (1 - wx) + arr[y1, x1] * wx) * wy
    c = np.maximum(c, 0.0)
    # 去掉地面半球（polyhaven 纯天空下方多为灰地面反射），用近地平线颜色延展
    lum = c @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    ang = np.arccos(np.clip(dx * dg_sky.SUN_TO[0] + dy * dg_sky.SUN_TO[1] + dz * dg_sky.SUN_TO[2], -1, 1)).astype(np.float32)
    if warm > 0:
        # 云腹提亮：给低亮度云层叠一层近地平线的暖霾，压掉原 HDRI 里发黑的云底
        hz_lift = 0.045 + 0.10 * np.exp(-(ang / 0.85) ** 2)
        c = c + hz_lift[..., None] * np.array([0.95, 0.72, 0.52], np.float32)
        h = np.clip(dz, 0.0, 1.0)
        # 冷蓝天→黄昏暖金：低空近太阳处染橙金，高处留冷紫蓝对比
        lowf = np.exp(-(h / 0.17) ** 1.4)
        glow = np.exp(-(ang / 0.50) ** 2) * (0.25 + 0.75 * lowf)
        cw = c * np.array([1.34, 1.00, 0.80], np.float32)
        # 云/亮部保留细节，不整体过曝
        cw = cw + (c * np.array([1.9, 0.95, 0.42], np.float32) - cw) * (glow * 0.85)[..., None]
        cw = cw * (1 - 0.35 * warm) + c * (0.35 * warm)
        if cloud_boost != 1.0:
            l0 = (c @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
            cw = np.clip(l0 + (cw - l0) * cloud_boost, 0.0, None)
        c = cw
    # 压住太阳盘高亮，避免 ACES 后一片死白
    c = np.minimum(c, 18.0)
    return (c * gain).astype(np.float32)
