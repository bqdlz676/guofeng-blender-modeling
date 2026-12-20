# -*- coding: utf-8 -*-
"""v9 成片调色：电影管线 + 自绘晚霞天空 + 前景景深虚化 + 左上来光暖晕。
用法: python3 grade_v9.py <lin_dir> <cam> <out.jpg> [exposure]"""
import json, os, sys, numpy as np, mi_post, sky_v9
from PIL import Image
from scipy.ndimage import gaussian_filter
COMMON = dict(fog_density=0.0017, fog_max=0.47, mist_strength=0.08, vignette=0.40,
              saturation=1.34, contrast=0.985, grain=0.0025, shaft_strength=1.10, white=0.92, black=0.018,
              bloom_tight=0.32, bloom_wide=0.15, denoise=True, denoise_mix=0.94, sharpen=34,
              sky_hdri=None, sky_gain=0.72, shadow_tint=(0.80, 0.98, 1.06), high_tint=(1.13, 0.96, 0.80))

def finish(out, dep, cam, W, H):
    # 1) 晚霞天空覆盖
    out = out.astype(np.float32) / 255.0
    sky = sky_v9.sky_for_cam(cam, W, H); m = (dep <= 1e-4)
    mf = gaussian_filter(m.astype(np.float32), 0.8)[..., None]
    out = out * (1 - mf) + sky * mf
    # 2) 近景浅景深：9.2m 内起虚，10m 左右荷丛边缘柔化，保留主体（15m+）清晰
    dd = np.clip(dep, 0, 500)
    w = (1.0 - mi_post._smoothstep(9.0, 12.0, dd)) * 0.46
    w = np.where(dep <= 1e-4, 0.0, w).astype(np.float32)
    if w.max() > 0.01:
        sig = max(1.2, 3.4 * W / 1280.0)
        blur = np.stack([gaussian_filter(out[..., c], sig) for c in range(3)], -1)
        out = out * (1 - w[..., None]) + blur * w[..., None]
    # 3) 左上来光柔晕（太阳在画外左上，轻微暖雾入镜）
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    g = np.exp(-(((xx + 0.08 * W) / (0.62 * W)) ** 2 + ((yy + 0.05 * H) / (0.65 * H)) ** 2))
    out = out + g[..., None] * np.array([0.115, 0.066, 0.028], np.float32) * (1.0 - out)
    return (np.clip(out, 0, 1) * 255).astype(np.uint8)

if __name__ == '__main__':
    d, camn, outfn = sys.argv[1], sys.argv[2], sys.argv[3]
    exp = float(sys.argv[4]) if len(sys.argv) > 4 else 1.14
    meta = json.load(open('mi_export/scene.json')); cam = meta['cameras'][camn]
    lin = np.load('%s/%s_linear.npy' % (d, camn)); dep = np.load('%s/%s_depth.npy' % (d, camn))
    out = mi_post.finalize_cinema(lin, dep, cam, exposure=exp, **COMMON)
    img = finish(out, dep, cam, out.shape[1], out.shape[0])
    Image.fromarray(img).save(outfn, quality=95); print('GRADED', outfn, img.shape)
