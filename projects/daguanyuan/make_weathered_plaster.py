# -*- coding: utf-8 -*-
"""生成可无缝平铺的旧粉墙贴图（plaster_ivory.png，Mitsuba 以 0.05 UV 缩放≈5.7m/瓦片）。
对标竞赛参考：暖奶白灰泥基底 + 冷灰绿潮湿斑 + 雨水垂痕 + 细裂纹与剥落，避免整面墙像新刷的纯色塑料板。"""
import numpy as np
from PIL import Image, ImageFilter
rng = np.random.default_rng(20261220)
N = 1024
def fbm(beta=2.2, seed=0, bias=0.0):
    r = np.random.default_rng(seed)
    w = r.normal(size=(N, N)).astype(np.float32)
    F = np.fft.fft2(w)
    fy = np.fft.fftfreq(N)[:, None]; fx = np.fft.fftfreq(N)[None, :]
    f = np.sqrt(fx * fx + fy * fy); f[0, 0] = 1.0
    F *= 1.0 / (f ** beta + 1e-6)
    F[0, 0] = 0.0
    a = np.real(np.fft.ifft2(F)).astype(np.float32)
    a = (a - a.mean()) / (a.std() + 1e-6)
    return a * (0.20 + 0.80 * (1.0 + bias))
# 1) 多尺度基底斑驳（全部频域生成，天然无缝）
low = fbm(2.6, 11); mid = fbm(1.9, 22); fine = fbm(0.9, 33)
base = np.array([0.815, 0.790, 0.705], np.float32)   # 暖奶灰泥（sRGB）
img = np.ones((N, N, 3), np.float32) * base
lum = 1.0 + 0.085 * low + 0.045 * mid + 0.016 * fine
warm = 0.5 + 0.5 * np.tanh(fbm(2.4, 44) * 0.7)
img *= lum[..., None]
img[..., 0] *= 1.0 + 0.025 * (warm - 0.5)
img[..., 2] *= 1.0 - 0.045 * (warm - 0.5)
# 2) 潮湿/霉斑大块（冷灰绿，集中在低频低洼处，边缘被中频打散）
damp_field = 0.65 * fbm(2.7, 55) + 0.35 * fbm(1.5, 66)
damp = np.clip((-damp_field - 0.30) * 1.10, 0.0, 1.0) ** 1.3
damp_col = np.array([0.34, 0.375, 0.305], np.float32)
img = img * (1 - 0.20 * damp[..., None]) + damp_col * (0.20 * damp[..., None])
# 底部泛碱/水渍灰带：靠 t 世界方向无法在平铺贴图里固定，改做大面积不规则灰斑
ash = np.clip((fbm(2.9, 77) - 0.35) * 0.9, 0.0, 1.0)
ash_col = np.array([0.52, 0.515, 0.47], np.float32)
img = img * (1 - 0.10 * ash[..., None]) + ash_col * (0.10 * ash[..., None])
# 3) 雨水垂痕：细长竖向流挂（高斯横截面 × 纵向断续 × 长度包络），x 方向环绕无缝
yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
streak = np.zeros((N, N), np.float32)
for _ in range(110):
    x0 = rng.uniform(0, N); sig = rng.uniform(1.0, 5.0); length = rng.uniform(140, 620); y0 = rng.uniform(0, N)
    amp = rng.uniform(0.10, 0.38)
    dx = np.abs(xx - x0); dx = np.minimum(dx, N - dx)
    gx = np.exp(-(dx / sig) ** 2)
    dy = (yy - y0) % N
    env = np.exp(-dy / length) * (0.45 + 0.55 * np.exp(-((dy - 18) / 26.0) ** 2))
    wave = 0.62 + 0.38 * np.sin(dy * rng.uniform(0.035, 0.09) + rng.uniform(0, 6.28)) * np.sin(dy * 0.017 + rng.uniform(0, 6.28))
    streak += amp * gx * env * wave
streak = np.clip(streak, 0, 0.55)
st_col = np.array([0.40, 0.385, 0.325], np.float32)
img = img * (1 - 0.28 * streak[..., None]) + st_col * (0.28 * streak[..., None])
# 4) 细裂纹：随机游走折线，轻微暗线
crack = Image.new('L', (N, N), 0); px = crack.load()
for _ in range(7):
    x = rng.uniform(0, N); y = rng.uniform(0, N); ang = rng.uniform(0, 6.28); steps = int(rng.uniform(70, 190))
    for i in range(steps):
        ang += rng.normal(0, 0.18)
        x += np.cos(ang) * 1.2; y += np.sin(ang) * 1.2
        xi, yi = int(x) % N, int(y) % N
        px[xi, yi] = max(px[xi, yi], int(rng.uniform(70, 150)))
        if rng.random() < 0.4:
            px[(xi + 1) % N, yi] = max(px[(xi + 1) % N, yi], 70)
        if i % 23 == 0 and rng.random() < 0.6:   # 分叉
            bx, by, ba = x, y, ang + rng.choice([-1, 1]) * rng.uniform(0.6, 1.1)
            for j in range(int(rng.uniform(15, 45))):
                ba += rng.normal(0, 0.2); bx += np.cos(ba) * 1.1; by += np.sin(ba) * 1.1
                px[int(bx) % N, int(by) % N] = max(px[int(bx) % N, int(by) % N], 80)
crack = crack.filter(ImageFilter.GaussianBlur(0.45))
c = np.asarray(crack, np.float32) / 255.0
img = img * (1 - 0.22 * c[..., None]) + np.array([0.30, 0.29, 0.25], np.float32) * (0.22 * c[..., None])
# 5) 局部抹灰剥落：露出偏冷灰的底层，边缘由中频噪声打散
p = 0.60 * fbm(2.2, 88) + 0.40 * fbm(1.2, 99)
peel = np.clip((p - 1.15) * 1.6, 0.0, 1.0)
peel = np.clip(peel * (0.55 + 0.45 * (0.5 + 0.5 * mid)), 0.0, 0.8)
under = np.array([0.47, 0.455, 0.41], np.float32)
img = img * (1 - 0.18 * peel[..., None]) + under * (0.18 * peel[..., None])
# 6) 细颗粒与极轻的青苔绿晕
img += (rng.normal(0, 1, (N, N, 1)).astype(np.float32) * 0.010)
moss = np.clip((fbm(2.0, 111) - 1.05) * 1.2, 0, 0.28)
img = img * (1 - 0.16 * moss[..., None]) + np.array([0.38, 0.42, 0.30], np.float32) * (0.16 * moss[..., None])
img = np.clip(img, 0, 1)
out = (img * 255 + 0.5).astype(np.uint8)
Image.fromarray(out).save('mi_export/tex/plaster_ivory.png')
Image.fromarray(out).resize((640, 640)).save('qa/_plaster_tile_preview.jpg', quality=92)
print('PLASTER_TEX_DONE mean_srgb', out.reshape(-1, 3).mean(0).round(1), 'std', out.reshape(-1, 3).std(0).round(1))
