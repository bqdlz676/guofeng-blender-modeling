# 第七轮最终成片调色：以 960 预览调色为基准，保留清晰度与通透水色；轻量雾/光束/泛光与 HDRI 云层 42%，不过曝。
# 用法: python3 grade_final7.py [cam ...]  （默认两机位；读 renders/final7/*_linear.npy 与 *_depth.npy）
import json, os, sys, numpy as np, mi_post
from PIL import Image
COMMON = dict(fog_density=0.0015, fog_max=0.43, mist_strength=0.085, vignette=0.38,
              saturation=1.31, contrast=0.885, grain=0.0025, shaft_strength=0.60, white=0.90,
              bloom_tight=0.30, bloom_wide=0.14, denoise=True, denoise_mix=0.93, sharpen=32,
              sky_hdri='assets_real/hdris/kloppenheim_06_puresky_2k.hdr', sky_gain=0.50,
              hdri_warm=0.55, hdri_cloud=1.40, shadow_tint=(0.90, 1.03, 0.97), high_tint=(1.06, 1.00, 0.92))
EXPOSURE = 1.05
SKY_K = 0.58

def sky_grade(out, dep, k=SKY_K):
    im = out.astype(np.float32) / 255.0; H, W = im.shape[:2]
    if dep.shape != (H, W):
        dep = np.asarray(Image.fromarray(dep.astype(np.float32)).resize((W, H), Image.BILINEAR))
    sky = (dep <= 1e-4).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    ty = np.clip(yy / (H * 0.30), 0, 1)
    top = np.array([0.58, 0.72, 0.82], np.float32); bot = np.array([0.99, 0.87, 0.69], np.float32)
    grad = top[None, None, :] * (1 - ty[..., None]) + bot[None, None, :] * ty[..., None]
    l = (im @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
    tint = l * grad * 1.25
    sx, sy = 0.33 * W, -0.08 * H
    r2 = ((xx - sx) / W / 0.5) ** 2 + ((yy - sy) / H / 0.6) ** 2
    tint = np.clip(tint + np.exp(-r2 * 2.0)[..., None] * np.array([0.20, 0.13, 0.05], np.float32), 0, 1)
    o = im * (1 - sky[..., None] * k) + tint * sky[..., None] * k
    return (np.clip(o, 0, 1) * 255).astype(np.uint8)

if __name__ == '__main__':
    meta = json.load(open('mi_export/scene.json'))
    cams = sys.argv[1:] or ['Cam_Lake', 'Cam_LakeLow']
    os.makedirs('renders/final7', exist_ok=True)
    for cam in cams:
        lin = np.load('renders/final7/%s_linear.npy' % cam)
        dep = np.load('renders/final7/%s_depth.npy' % cam)
        out = mi_post.finalize_cinema(lin, dep, meta['cameras'][cam], exposure=EXPOSURE, **COMMON)
        out = sky_grade(out, dep)
        fn = 'renders/final7/%s_final7.jpg' % cam
        Image.fromarray(out).save(fn, quality=95)
        print('GRADED', fn, out.shape)
