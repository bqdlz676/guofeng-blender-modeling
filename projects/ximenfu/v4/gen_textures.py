# -*- coding: utf-8 -*-
"""生成西门府 v4 的场景贴图（全部程序化，可平铺）。
用法：python3 gen_textures.py
输出到同目录 textures/ 下，构建脚本在 Blender 里作为 Image Texture 读取。"""
import os
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'textures')
os.makedirs(OUT, exist_ok=True)
RNG = np.random.default_rng(20261219)


def fnoise(h, w, sigma):
    """周期性的平滑噪声（FFT 低通），天然可平铺；均值 0 方差 1。"""
    n = RNG.normal(size=(h, w))
    F = np.fft.fft2(n)
    fy = np.fft.fftfreq(h)[:, None]
    fx = np.fft.fftfreq(w)[None, :]
    g = np.exp(-2.0 * (np.pi ** 2) * (sigma ** 2) * (fx ** 2 + fy ** 2))
    f = np.fft.ifft2(F * g).real
    return (f - f.mean()) / (f.std() + 1e-9)


def vstreak(h, w, sx=1.0, sy=18.0):
    """竖向拉长的噪声（雨痕、木纹）。"""
    n = fnoise(h, w, 1.0)
    F = np.fft.fft2(n)
    fy = np.fft.fftfreq(h)[:, None]
    fx = np.fft.fftfreq(w)[None, :]
    g = np.exp(-2.0 * (np.pi ** 2) * ((sx ** 2) * (fx ** 2) + (sy ** 2) * (fy ** 2)))
    f = np.fft.ifft2(F * g).real
    return (f - f.mean()) / (f.std() + 1e-9)


def stretch_noise(h, w, sy=14.0, sx=1.0):
    """sx 横向平滑 / sy 纵向平滑，按频域椭圆滤波。"""
    n = RNG.normal(size=(h, w))
    F = np.fft.fft2(n)
    fy = np.fft.fftfreq(h)[:, None]
    fx = np.fft.fftfreq(w)[None, :]
    g = np.exp(-2.0 * (np.pi ** 2) * ((sx ** 2) * (fx ** 2) + (sy ** 2) * (fy ** 2)))
    f = np.fft.ifft2(F * g).real
    return (f - f.mean()) / (f.std() + 1e-9)


def save_rgb(name, arr):
    arr = np.clip(arr, 0.0, 1.0)
    img = Image.fromarray((arr * 255).astype(np.uint8), 'RGB')
    img.save(os.path.join(OUT, name), optimize=True)
    print('TEX', name, img.size)


def tint(gray):
    return np.repeat(gray[:, :, None], 3, axis=2)


def make_plaster():
    H = W = 1024
    broad = stretch_noise(H, W, 70, 70)
    mid = stretch_noise(H, W, 13, 13)
    fine = fnoise(H, W, 1.1)
    streak = stretch_noise(H, W, 2.5, 60)  # 竖长雨痕
    base = np.array([0.76, 0.70, 0.58])[None, None, :]
    arr = np.ones((H, W, 3)) * base
    arr *= (1.0 + 0.055 * broad + 0.035 * mid + 0.018 * fine)[:, :, None]
    # 雨痕处略偏灰绿，带一点旧
    arr += np.array([-0.035, -0.02, -0.04])[None, None, :] * np.clip(streak, 0, 2.5)[:, :, None] * 0.35
    # 局部剥落与霉斑：低频阈值
    stain = np.clip(stretch_noise(H, W, 26, 26) - 0.7, 0, 3)
    arr -= np.array([0.09, 0.08, 0.07])[None, None, :] * stain[:, :, None] * 0.30
    # 细裂纹
    im = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(im, 'RGBA')
    for _ in range(14):
        x = RNG.uniform(0, W)
        y = RNG.uniform(0, H)
        pts = [(x, y)]
        for _k in range(int(RNG.integers(5, 16))):
            x += RNG.uniform(-18, 18)
            y += RNG.uniform(6, 30)
            pts.append((x, y))
        d.line(pts, fill=(70, 62, 52, 40), width=1)
    im = im.filter(ImageFilter.GaussianBlur(0.6))
    im.save(os.path.join(OUT, 'plaster.png'), optimize=True)
    print('TEX plaster.png')


def make_brick():
    H = W = 1024
    im = Image.new('RGB', (W, H), (36, 37, 36))
    d = ImageDraw.Draw(im)
    rows = 12
    rh = H // rows
    for r in range(rows):
        y0 = r * rh
        bw = 256
        off = (r % 2) * bw // 2
        x = -off
        while x < W:
            w = bw + int(RNG.integers(-10, 11))
            g = RNG.uniform(0.80, 1.18)
            col = (int(88 * g), int(92 * g), int(94 * g))
            d.rectangle([x + 3, y0 + 3, x + w - 3, y0 + rh - 3], fill=col)
            # 砖面局部明暗
            d.rectangle([x + 8, y0 + 8, x + w - 8, y0 + rh // 2], fill=(int(col[0] * 1.06), int(col[1] * 1.06), int(col[2] * 1.06)))
            x += w
    arr = np.asarray(im).astype(np.float32) / 255.0
    broad = stretch_noise(H, W, 18, 18)
    fine = fnoise(H, W, 1.0)
    arr *= (1.0 + 0.06 * broad + 0.05 * fine)[:, :, None]
    # 砖缝青苔
    moss = np.clip(stretch_noise(H, W, 6, 6) - 1.1, 0, 2.0)
    edge_dark = np.asarray(Image.fromarray((arr.mean(axis=2) * 255).astype(np.uint8)).filter(ImageFilter.FIND_EDGES)).astype(np.float32) / 255.0
    moss_mask = np.clip(moss * 0.8 + edge_dark * 3.0, 0, 1.0)
    arr[..., 1] += 0.045 * moss_mask
    arr[..., 0] -= 0.02 * moss_mask
    save_rgb('brick.png', arr)


def make_roof():
    H = W = 512
    base = np.array([0.085, 0.095, 0.105])[None, None, :]
    arr = np.ones((H, W, 3)) * base
    streak = stretch_noise(H, W, 2.0, 30)
    mid = stretch_noise(H, W, 10, 10)
    fine = fnoise(H, W, 1.0)
    arr *= (1.0 + 0.16 * streak + 0.10 * mid + 0.06 * fine)[:, :, None]
    lichen = np.clip(stretch_noise(H, W, 8, 8) - 1.0, 0, 2.2)
    arr += np.array([0.10, 0.10, 0.085])[None, None, :] * lichen[:, :, None] * 0.40
    arr += np.array([0.03, 0.02, 0.0])[None, None, :] * np.clip(mid, 0, 2)[:, :, None] * 0.15
    save_rgb('roof.png', arr)


def make_wood(name, base, dark=0.40, light=0.10, contrast=1.0):
    H = W = 1024
    grain = stretch_noise(H, W, 90, 1.6) * contrast
    ring = np.sin((np.arange(W)[None, :] / W * math.pi * 2 * 13) + stretch_noise(H, W, 60, 3.0) * 1.8)
    fine = fnoise(H, W, 0.9)
    base = np.array(base)[None, None, :]
    arr = np.ones((H, W, 3)) * base
    arr *= (1.0 + light * grain + 0.045 * ring + 0.02 * fine)[:, :, None]
    arr += np.array([-0.02, -0.015, -0.01])[None, None, :] * np.clip(grain, 0, 2.5)[:, :, None] * dark
    save_rgb(name, arr)


def make_stone_pave():
    H = W = 1024
    im = Image.new('RGB', (W, H), (24, 24, 22))
    d = ImageDraw.Draw(im)
    rows = 6
    rh = H // rows
    for r in range(rows):
        y0 = r * rh
        x = -int(RNG.uniform(0, 120))
        while x < W:
            w = int(RNG.integers(150, 280))
            g = RNG.uniform(0.82, 1.12)
            col = (int(104 * g), int(104 * g), int(99 * g))
            d.rectangle([x + 4, y0 + 4, x + w - 4, y0 + rh - 4], fill=col)
            # 石面中心微亮
            d.rectangle([x + 12, y0 + 10, x + w - 14, y0 + rh // 2], fill=(int(col[0] * 1.05), int(col[1] * 1.05), int(col[2] * 1.04)))
            x += w
    arr = np.asarray(im).astype(np.float32) / 255.0
    broad = stretch_noise(H, W, 24, 24)
    fine = fnoise(H, W, 1.0)
    arr *= (1.0 + 0.10 * broad + 0.06 * fine)[:, :, None]
    # 缝里青苔
    lum = arr.mean(axis=2)
    edge = np.asarray(Image.fromarray((lum * 255).astype(np.uint8)).filter(ImageFilter.FIND_EDGES)).astype(np.float32) / 255.0
    moss = np.clip(edge * 3.0 * (0.5 + 0.5 * np.tanh(stretch_noise(H, W, 14, 14))), 0, 1)
    arr[..., 1] += 0.07 * moss
    arr[..., 0] -= 0.03 * moss
    save_rgb('stone_pave.png', arr)


def make_stone_block():
    H = W = 512
    base = np.array([0.60, 0.59, 0.55])[None, None, :]
    arr = np.ones((H, W, 3)) * base
    fine = fnoise(H, W, 0.7)
    mid = stretch_noise(H, W, 16, 16)
    speck = (RNG.random((H, W)) > 0.996).astype(np.float32)
    speck = np.asarray(Image.fromarray((speck * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.0))).astype(np.float32) / 255.0
    arr *= (1.0 + 0.04 * fine + 0.05 * mid)[:, :, None]
    arr -= speck[:, :, None] * 0.25
    save_rgb('stone_block.png', arr)


def make_floor_hall():
    H = W = 1024
    im = Image.new('RGB', (W, H), (30, 26, 22))
    d = ImageDraw.Draw(im)
    n = 4
    cell = W // n
    for r in range(n):
        for c in range(n):
            g = RNG.uniform(0.88, 1.12)
            col = (int(64 * g), int(56 * g), int(48 * g))
            d.rectangle([c * cell + 4, r * cell + 4, (c + 1) * cell - 4, (r + 1) * cell - 4], fill=col)
            d.line([c * cell + 8, r * cell + 8, (c + 1) * cell - 8, r * cell + 8], fill=(int(col[0] * 1.3), int(col[1] * 1.3), int(col[2] * 1.3)), width=2)
    arr = np.asarray(im).astype(np.float32) / 255.0
    fine = fnoise(H, W, 1.2)
    mid = stretch_noise(H, W, 20, 20)
    arr *= (1.0 + 0.05 * fine + 0.08 * mid)[:, :, None]
    save_rgb('floor_hall.png', arr)


def make_rug():
    H, W = 512, 1024
    base = np.array([0.22, 0.030, 0.035])[None, None, :]
    arr = np.ones((H, W, 3)) * base
    weave = np.sin(np.arange(W)[None, :] * 2.1) * np.sin(np.arange(H)[:, None] * 2.3)
    arr *= (1.0 + 0.045 * weave + 0.03 * fnoise(H, W, 1.0))[:, :, None]
    im = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(im, 'RGBA')
    gold = (156, 112, 46, 190)
    dim = (124, 86, 34, 150)
    d.rectangle([18, 18, W - 18, H - 18], outline=gold, width=5)
    d.rectangle([34, 34, W - 34, H - 34], outline=dim, width=2)
    # 中心团花与云纹
    cx, cy = W // 2, H // 2
    for rad, col in ((120, gold), (100, dim), (74, gold)):
        d.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], outline=col, width=4)
    for k in range(8):
        a = k * math.pi / 4
        px, py = cx + math.cos(a) * 86, cy + math.sin(a) * 86
        d.arc([px - 34, py - 34, px + 34, py + 34], int(a * 180 / math.pi), int(a * 180 / math.pi) + 220, fill=dim, width=3)
    # 四角回纹
    for ox in (92, W - 92):
        for oy in (92, H - 92):
            d.rectangle([ox - 28, oy - 28, ox + 28, oy + 28], outline=dim, width=3)
            d.rectangle([ox - 14, oy - 14, ox + 14, oy + 14], outline=gold, width=2)
    im = im.filter(ImageFilter.GaussianBlur(0.35))
    im.save(os.path.join(OUT, 'rug.png'), optimize=True)
    print('TEX rug.png')


def make_fabric(name, base, pattern=None):
    H = W = 512
    arr = np.ones((H, W, 3)) * np.array(base)[None, None, :]
    weave = np.sin(np.arange(W)[None, :] * 2.4) * 0.5 + np.sin(np.arange(H)[:, None] * 2.4) * 0.5
    arr *= (1.0 + 0.04 * weave + 0.03 * fnoise(H, W, 1.2))[:, :, None]
    im = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(im, 'RGBA')
    if pattern == 'gold':
        step = 64
        for y in range(0, H + step, step):
            for x in range(0, W + step, step):
                ox = (x // step % 2) * step // 2
                px, py = x + ox, y
                col = (172, 128, 54, 70)
                d.arc([px - 14, py - 14, px + 14, py + 14], 20, 200, fill=col, width=3)
                d.arc([px - 14 + 16, py - 14, px + 14 + 16, py + 14], 200, 380, fill=col, width=3)
    elif pattern == 'stripe':
        for x in range(0, W, 48):
            d.line([(x, 0), (x, H)], fill=(255, 255, 255, 18), width=3)
    im = im.filter(ImageFilter.GaussianBlur(0.3))
    im.save(os.path.join(OUT, name), optimize=True)
    print('TEX', name)


def make_paper():
    H = W = 512
    base = np.array([0.88, 0.80, 0.61])[None, None, :]
    arr = np.ones((H, W, 3)) * base
    mott = stretch_noise(H, W, 22, 22)
    arr *= (1.0 + 0.05 * mott)[:, :, None]
    # 纤维
    im = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(im, 'RGBA')
    for _ in range(500):
        x, y = RNG.uniform(0, W), RNG.uniform(0, H)
        a = RNG.uniform(0, math.pi)
        L = RNG.uniform(5, 26)
        d.line([(x, y), (x + math.cos(a) * L, y + math.sin(a) * L)], fill=(120, 96, 60, 26), width=1)
    im = im.filter(ImageFilter.GaussianBlur(0.35))
    im.save(os.path.join(OUT, 'paper.png'), optimize=True)
    print('TEX paper.png')


def mountain_mask(W, H, base_y, amp, seed, layers=1):
    r = np.random.default_rng(seed)
    xs = np.linspace(0, 1, W)
    ridge = np.zeros(W)
    for k in range(1, 7):
        ridge += (amp / k) * np.sin(2 * math.pi * k * xs * r.uniform(0.8, 1.6) + r.uniform(0, 6.28))
    # 几个峰
    for _ in range(4):
        cx = r.uniform(0.08, 0.92)
        wdt = r.uniform(0.05, 0.16)
        hh = r.uniform(0.5, 1.1) * amp
        ridge += hh * np.exp(-((xs - cx) / wdt) ** 2)
    line = base_y - ridge
    yy = np.arange(H)[:, None]
    mask = (yy > line[None, :]).astype(np.float32)
    return mask


def make_scroll():
    W, H = 512, 1024
    r = np.random.default_rng(7)
    paper = np.ones((H, W, 3)) * np.array([0.87, 0.80, 0.64])[None, None, :]
    paper *= (1.0 + 0.035 * stretch_noise(H, W, 40, 40))[:, :, None]
    img = paper.copy()
    # 远中近三层山，越远越淡
    specs = [(430, 110, 11, (0.52, 0.56, 0.58), 0.42),
             (560, 130, 23, (0.38, 0.42, 0.44), 0.50),
             (700, 150, 37, (0.20, 0.24, 0.25), 0.72),
             (820, 110, 53, (0.10, 0.12, 0.12), 0.86)]
    for by, amp, seed, col, alpha in specs:
        m = mountain_mask(W, H, by, amp, seed)
        # 墨晕：边缘模糊 + 底部渐淡
        mi = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3.5))
        m = np.asarray(mi).astype(np.float32) / 255.0
        grad = np.clip((np.arange(H)[:, None] - by + 150) / 320.0, 0, 1)
        grad = 1.0 - 0.55 * grad
        a = (m * grad * alpha)[:, :, None]
        img = img * (1 - a) + np.array(col)[None, None, :] * a
    # 云雾横带
    for y0 in (620, 760):
        band = np.exp(-((np.arange(H)[:, None] - y0) / 48.0) ** 2) * (0.35 + 0.25 * stretch_noise(H, W, 30, 3))
        band = np.clip(band, 0, 0.55)[:, :, None]
        img = img * (1 - band) + np.array([0.92, 0.88, 0.78])[None, None, :] * band
    # 淡月
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(im, 'RGBA')
    d.ellipse([370, 110, 426, 166], fill=(238, 226, 198, 200))
    # 下方松与石
    d.polygon([(0, 980), (40, 900), (90, 930), (130, 870), (210, 950), (280, 900), (340, 965), (420, 930), (512, 985), (512, 1024), (0, 1024)], fill=(36, 42, 40, 185))
    d.line([(250, 1000), (268, 900), (300, 820)], fill=(28, 30, 28, 220), width=7)
    for k in range(6):
        yy = 900 - k * 16
        d.line([(268 - k * 3, yy), (210 - k * 4, yy - 18)], fill=(24, 28, 26, 190), width=5)
        d.line([(272 + k * 3, yy), (330 + k * 4, yy - 14)], fill=(24, 28, 26, 190), width=5)
    im = im.filter(ImageFilter.GaussianBlur(0.5))
    # 题字与朱印
    d = ImageDraw.Draw(im)
    try:
        font = ImageFont.truetype('/usr/share/fonts/truetype/arphic/ukai.ttc', 34)
        text = '山色有无中'
        for i, ch in enumerate(text):
            d.text((444, 230 + i * 40), ch, font=font, fill=(34, 30, 26, 230))
    except Exception as e:
        print('font skip', e)
    d.rectangle([70, 900, 100, 930], outline=(150, 32, 26, 230), width=3)
    d.rectangle([76, 906, 94, 924], fill=(150, 32, 26, 200))
    im.save(os.path.join(OUT, 'scroll.png'), optimize=True)
    print('TEX scroll.png')


def make_screen():
    W, H = 1024, 512
    paper = np.ones((H, W, 3)) * np.array([0.86, 0.80, 0.68])[None, None, :]
    paper *= (1.0 + 0.03 * stretch_noise(H, W, 30, 30))[:, :, None]
    img = paper.copy()
    specs = [(230, 75, 3, (0.55, 0.60, 0.62), 0.40),
             (300, 95, 9, (0.36, 0.42, 0.45), 0.50),
             (380, 100, 17, (0.17, 0.22, 0.24), 0.75)]
    for by, amp, seed, col, alpha in specs:
        m = mountain_mask(W, H, by, amp, seed)
        mi = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3.0))
        m = np.asarray(mi).astype(np.float32) / 255.0
        grad = np.clip((np.arange(H)[:, None] - by + 110) / 260.0, 0, 1)
        grad = 1.0 - 0.55 * grad
        a = (m * grad * alpha)[:, :, None]
        img = img * (1 - a) + np.array(col)[None, None, :] * a
    for y0 in (300, 390):
        band = np.exp(-((np.arange(H)[:, None] - y0) / 28.0) ** 2) * (0.35 + 0.25 * stretch_noise(H, W, 22, 3))
        band = np.clip(band, 0, 0.5)[:, :, None]
        img = img * (1 - band) + np.array([0.93, 0.89, 0.80])[None, None, :] * band
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(im, 'RGBA')
    d.ellipse([770, 64, 826, 120], fill=(206, 74, 52, 170))
    d.rectangle([80, 448, 108, 476], outline=(150, 32, 26, 220), width=3)
    im = im.filter(ImageFilter.GaussianBlur(0.4))
    im.save(os.path.join(OUT, 'screen.png'), optimize=True)
    print('TEX screen.png')


def make_bark():
    H = W = 512
    base = np.array([0.24, 0.20, 0.16])[None, None, :]
    arr = np.ones((H, W, 3)) * base
    g = stretch_noise(H, W, 40, 2.2)
    fine = fnoise(H, W, 0.9)
    arr *= (1.0 + 0.22 * g + 0.10 * fine)[:, :, None]
    save_rgb('bark.png', arr)


def make_leaf_variation():
    # 单张叶片色彩图，带主脉与色斑（供叶片贴图用）
    H, W = 256, 128
    arr = np.ones((H, W, 3)) * np.array([0.92, 0.95, 0.86])[None, None, :]
    arr[:, W // 2 - 2:W // 2 + 2] *= 0.82
    arr *= (0.92 + 0.08 * np.linspace(0, 1, H)[:, None])[:, :, None]
    save_rgb('leaf.png', arr)


if __name__ == '__main__':
    make_plaster()
    make_brick()
    make_roof()
    make_wood('wood_red.png', (0.34, 0.075, 0.045), dark=0.4, light=0.13)
    make_wood('wood_dark.png', (0.095, 0.055, 0.036), dark=0.5, light=0.22)
    make_wood('wood_light.png', (0.44, 0.27, 0.14), dark=0.35, light=0.15)
    make_stone_pave()
    make_stone_block()
    make_floor_hall()
    make_rug()
    make_fabric('silk_green.png', (0.055, 0.16, 0.145), pattern='gold')
    make_fabric('silk_red.png', (0.30, 0.045, 0.05), pattern='gold')
    make_fabric('silk_cream.png', (0.72, 0.64, 0.48), pattern='stripe')
    make_fabric('silk_blue.png', (0.075, 0.11, 0.19), pattern='stripe')
    make_paper()
    make_scroll()
    make_screen()
    make_bark()
    make_leaf_variation()