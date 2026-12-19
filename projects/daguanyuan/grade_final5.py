# 第五轮最终成片调色：真实 HDRI 天空 + OIDN 混合降噪 + 冷影暖亮 + 双层柔光 + 天空冷暖渐变收束
import json, numpy as np, mi_post
from PIL import Image
meta = json.load(open('mi_export/scene.json'))
COMMON = dict(fog_density=0.0015, fog_max=0.38, mist_strength=0.06, vignette=0.42,
              saturation=1.30, contrast=0.80, grain=0.004, shaft_strength=0.48, white=0.90,
              bloom_tight=0.28, bloom_wide=0.13, denoise=True, denoise_mix=0.74, sharpen=34,
              sky_hdri='assets_real/hdris/kloppenheim_06_puresky_2k.hdr', sky_gain=0.42,
              hdri_warm=0.55, hdri_cloud=1.15, shadow_tint=(0.90, 1.03, 0.97), high_tint=(1.06, 1.00, 0.92))

def sky_grade(out, dep, k=0.85):
    # 在最终显示空间把天空压成“顶部冷青 → 近树线暖奶金 + 日侧暖晕”，与绿荫/暖墙形成冷暖对仗
    im = out.astype(np.float32) / 255.0; H, W = im.shape[:2]
    if dep.shape != (H, W): dep = np.asarray(Image.fromarray(dep).resize((W, H), Image.BILINEAR))
    sky = (dep <= 1e-4).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    ty = np.clip(yy / (H * 0.28), 0, 1)
    top = np.array([0.62, 0.74, 0.82], np.float32); bot = np.array([0.98, 0.86, 0.68], np.float32)
    grad = top[None, None, :] * (1 - ty[..., None]) + bot[None, None, :] * ty[..., None]
    l = (im @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
    tint = l * grad * 1.25
    sx, sy = 0.33 * W, -0.08 * H
    r2 = ((xx - sx) / W / 0.5) ** 2 + ((yy - sy) / H / 0.6) ** 2
    tint = np.clip(tint + np.exp(-r2 * 2.0)[..., None] * np.array([0.20, 0.13, 0.05], np.float32), 0, 1)
    o = im * (1 - sky[..., None] * k) + tint * sky[..., None] * k
    return (np.clip(o, 0, 1) * 255).astype(np.uint8)

for cam, fn, exp in [('Cam_Lake', 'Cam_Lake_final5.jpg', 0.90), ('Cam_LakeLow', 'Cam_LakeLow_final5.jpg', 0.90)]:
    lin = np.load('renders/final5/%s_linear.npy' % cam); dep = np.load('renders/final5/%s_depth.npy' % cam)
    out = mi_post.finalize_cinema(lin, dep, meta['cameras'][cam], exposure=exp, **COMMON)
    out = sky_grade(out, dep)
    Image.fromarray(out).save('renders/final5/' + fn, quality=95)
    print('GRADED', fn, out.shape)
