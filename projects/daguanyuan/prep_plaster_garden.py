# -*- coding: utf-8 -*-
"""第四轮：大观园粉墙程序化贴图（米白灰泥 + 雨痕 + 剥落灰砖 + 裂纹 + 墙脚苔渍 + 檐下暗带）。
输出覆盖 mi_export/tex/plaster_dusk.png；结果确定可复现（固定随机种子）。
注意：prep_mi_tex.py 仍保留旧版粉墙生成，若误跑会把本贴图覆盖回旧版，届时重跑本脚本即可。
"""
import os
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

N = 1024
rng = np.random.default_rng(20261220)
yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
u = xx / N; v = yy / N


def fbm(sig, seed):
    # 高斯滤波白噪声近似 fBm，并归一化到 0..1，保证不同尺度的明暗可叠加
    r = np.random.default_rng(seed)
    n = gaussian_filter(r.normal(0, 1, (N, N)).astype(np.float32), sig)
    return (n - n.min()) / (n.max() - n.min() + 1e-6)


def main(out='mi_export/tex/plaster_dusk.png'):
    big, med, fine = fbm(70, 1), fbm(22, 2), fbm(3.5, 3)
    grain = rng.normal(0, 1, (N, N)).astype(np.float32)
    base = np.array([0.72, 0.705, 0.645], np.float32)      # 米白粉墙，偏冷一点避免芥末黄
    mott = 0.86 + 0.26 * (big - 0.5) + 0.16 * (med - 0.5) + 0.06 * (fine - 0.5) + 0.025 * grain
    col = np.zeros((N, N, 3), np.float32)
    col[:] = base[None, None, :] * mott[..., None]
    # 竖向雨痕：随机起点与宽度，沿高度衰减
    streak = np.zeros((N, N), np.float32)
    for _ in range(34):
        x0 = rng.integers(0, N); w = rng.integers(3, 22)
        y0 = rng.integers(0, int(N * 0.3)); y1 = rng.integers(int(N * 0.45), N)
        prof = np.exp(-((xx - x0) ** 2) / (2 * (w * 0.55) ** 2))
        vprof = np.clip((yy - y0) / max(1, (y1 - y0)), 0, 1)
        fade = (vprof ** 0.7) * (1.0 - 0.5 * np.clip((yy - y0) / max(1, (N - y0)), 0, 1))
        streak += prof * fade * rng.uniform(0.25, 0.85)
    streak = gaussian_filter(streak, 1.0)
    col *= (1.0 - 0.27 * np.clip(streak, 0, 1))[..., None]
    col += np.array([-0.025, 0.0, 0.006], np.float32)[None, None, :] * np.clip(streak, 0, 1)[..., None]
    # 墙脚剥落露灰砖（只出现在下 42%）
    peel = (fbm(30, 11) < 0.38) & (v > 0.58)
    peel = gaussian_filter(peel.astype(np.float32), 2.6)
    peel = np.clip((peel - 0.36) * 2.3, 0, 1)
    brickcol = base * np.array([0.70, 0.70, 0.72], np.float32)
    brick_pat = 0.82 + 0.28 * (fbm(5, 12) - 0.5) + 0.08 * grain
    col = col * (1 - peel[..., None] * 0.68) + brickcol[None, None, :] * (peel * 0.68)[..., None] * brick_pat[..., None]
    # 细裂纹
    crack = np.abs(fbm(38, 15) - 0.5); crack = np.exp(-(crack / 0.012) ** 2) * np.clip(fbm(8, 16), 0, 1)
    col *= (1.0 - 0.40 * crack)[..., None]
    # 墙脚苔渍
    moss_v = np.clip((v - 0.76) / 0.24, 0, 1) ** 1.5 * (0.55 + 0.45 * fbm(26, 20))
    col = col * (1 - 0.58 * moss_v[..., None]) + np.array([0.19, 0.24, 0.16], np.float32)[None, None, :] * (0.58 * moss_v[..., None]) * (0.8 + 0.4 * fbm(12, 21))[..., None]
    # 檐下暗带
    topd = np.clip((0.15 - v) / 0.15, 0, 1) ** 1.5 * (0.5 + 0.5 * fbm(18, 22)) * 0.45
    col *= (1.0 - 0.36 * topd)[..., None]
    col = np.clip(col, 0, 1)
    col = np.clip(col * (0.62 / max(col.mean(), 1e-4)), 0, 1)  # 反照率均值压到 0.62，避免补光下发黄过曝
    Image.fromarray((col * 255).astype(np.uint8)).save(out)
    print('plaster_garden written', out, col.mean(axis=(0, 1)).round(3))


if __name__ == '__main__':
    main()
