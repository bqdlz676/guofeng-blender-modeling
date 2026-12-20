# -*- coding: utf-8 -*-
"""全场景表面贴图总成（v9）：荷叶叶脉/法线、做旧粉墙+法线、画舫木壳板缝、水面波纹法线、驳岸青石、木石凹凸图。"""
import os, math, numpy as np
from PIL import Image, ImageFilter, ImageOps, ImageDraw
TEX = 'mi_export/tex'; REAL = os.path.join(TEX, 'real'); OS = os.path.join(TEX, 'os')
os.makedirs(OS, exist_ok=True)
rng = np.random.default_rng(20261220)

def fbm(N, beta, seed):
    r = np.random.default_rng(seed); w = r.normal(size=(N, N)).astype(np.float32); F = np.fft.fft2(w)
    fy = np.fft.fftfreq(N)[:, None]; fx = np.fft.fftfreq(N)[None, :]; f = np.sqrt(fx*fx + fy*fy); f[0, 0] = 1
    F *= 1.0 / (f ** beta + 1e-6); F[0, 0] = 0
    a = np.real(np.fft.ifft2(F)).astype(np.float32); return (a - a.mean()) / (a.std() + 1e-6)

def save_rgb(arr, fn):
    Image.fromarray((np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8)).save(fn)

def normal_from_height(h, strength=1.0):
    # h: HxW height, tileable central differences → tangent normal RGB (raw, linear)
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5
    nx = -dx * strength; ny = dy * strength; nz = np.ones_like(h)
    ln = np.sqrt(nx*nx + ny*ny + nz*nz)
    return np.stack([(nx/ln)*0.5 + 0.5, (ny/ln)*0.5 + 0.5, (nz/ln)*0.5 + 0.5], -1)

# ================= 1. 荷叶 =================
N = 1024
yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
cx = cy = N / 2.0
dx = (xx - cx) / (N * 0.48); dy = (yy - cy) / (N * 0.48)
r = np.sqrt(dx*dx + dy*dy); theta = np.arctan2(dy, dx)
noise_l = fbm(N, 2.4, 11); noise_m = fbm(N, 1.5, 17); noise_f = fbm(N, 0.85, 23)

def lotus_tex(name, center, mid, edge, vein, vhi, yellow=0.0, vein_n=22, seed=3, spots=0.0, height_out=None):
    rr = np.clip(r, 0, 1.15)[..., None]
    col = np.array(center, np.float32)*(1 - np.clip(rr, 0, 1)) + np.array(mid, np.float32)*np.clip(rr, 0, 1)
    em = np.clip((r - 0.66) / 0.40, 0, 1)[..., None]
    col = col*(1 - em) + np.array(edge, np.float32)*em
    # 斑驳色块 + 细颗粒；不要规则网格
    patch = 0.50*noise_l + 0.30*noise_m
    col *= (1.0 + 0.085*patch[..., None] + 0.020*noise_f[..., None])
    # 放射主脉 + 二歧分叉细脉（极坐标自然连续）
    rt = np.random.default_rng(seed)
    height = np.zeros((N, N), np.float32) + 0.50
    for k in range(vein_n):
        a0 = 2*math.pi*k/vein_n + rt.uniform(-0.06, 0.06)
        curv = 0.045*r + 0.012*np.sin(r*9.0 + k*1.7)
        dth = np.angle(np.exp(1j*(theta - (a0 + curv))))
        w = 0.0085 + 0.0035*(1 - np.clip(r, 0, 1)) + 0.0018*np.sin(r*15 + k)
        line = np.exp(-(dth/w)**2) * np.clip((r - 0.018)/0.045, 0, 1) * (1 - 0.55*np.clip((r - 0.86)/0.14, 0, 1))
        hi = np.exp(-((np.abs(dth) - 1.55*w)/(w*0.9))**2) * np.clip((r - 0.02)/0.05, 0, 1)
        # 分叉侧脉：两条从主脉斜向分出的细线
        for b in range(2):
            r0 = 0.30 + 0.30*b + rt.uniform(-0.03, 0.03)
            sgn = 1 if b == 0 else -1
            dd = np.angle(np.exp(1j*(dth - sgn*(0.055 + 0.075*b)*(r - r0)/0.28)))
            side = np.exp(-(dd/(w*0.62))**2) * np.exp(-((r - r0 - 0.16)/0.17)**2) * 0.52
            col = col*(1 - 0.32*side[..., None]) + np.array(vein, np.float32)*(0.32*side[..., None])
            height -= 0.18*side
        col = col*(1 - 0.50*line[..., None]) + np.array(vein, np.float32)*(0.50*line[..., None])
        col = col*(1 - 0.24*hi[..., None]) + np.array(vhi, np.float32)*(0.24*hi[..., None])
        height += 0.55*line + 0.18*hi
    # 中心叶脐：浅黄绿放射凹窝
    c0 = np.exp(-(r/0.085)**2)
    col = col*(1 - 0.62*c0[..., None]) + np.array([0.43, 0.45, 0.21], np.float32)*(0.62*c0[..., None])
    height -= 0.6*c0
    # 细碎叶肉起伏（强度低，避免噪点）
    height += 0.10*noise_m + 0.04*noise_f
    # 老叶焦边、褐斑
    if yellow > 0:
        ym = np.clip((r - 0.72)/0.28, 0, 1)**1.5 * np.clip(0.55 + 0.45*noise_l, 0.1, 1.0)
        col = col*(1 - 0.62*ym[..., None]*yellow) + np.array([0.43, 0.31, 0.11], np.float32)*(0.62*ym[..., None]*yellow)
        if spots > 0:
            sp = np.clip(noise_m*0.6 + noise_l*0.4 - 0.75, 0, 1) * np.clip((r-0.15)/0.5, 0, 1)
            sp = sp / (sp.max() + 1e-6)
            col = col*(1 - 0.55*sp[..., None]*spots) + np.array([0.34, 0.24, 0.09], np.float32)*(0.55*sp[..., None]*spots)
    # 少量水珠：暗边+高光小点（真实露水，不是大色斑）
    for _ in range(7):
        ang = rt.uniform(0, 2*math.pi); rad = rt.uniform(2.0, 4.2)
        px = rt.uniform(0.15, 0.85)*N; py = rt.uniform(0.15, 0.85)*N
        if ((px-cx)/(N*0.48))**2 + ((py-cy)/(N*0.48))**2 > 0.78: continue
        d2 = ((xx-px)**2 + (yy-py)**2)/(rad*rad)
        drop = np.exp(-d2*1.2); hi = np.exp(-(((xx-px-0.35*rad)**2 + (yy-py-0.35*rad)**2))/(0.16*rad*rad))
        sh = np.exp(-(((xx-px+0.4*rad)**2 + (yy-py+0.5*rad)**2))/(0.5*rad*rad))
        col *= (1 - 0.18*sh[..., None]); col = col*(1 - 0.55*drop[..., None]) + np.array([0.60, 0.70, 0.50], np.float32)*(0.55*drop[..., None])
        col = col*(1 - 0.8*hi[..., None]) + np.array([0.96, 0.98, 0.88], np.float32)*(0.8*hi[..., None])
        height += 0.45*drop
    save_rgb(col, os.path.join(REAL, name))
    if height_out:
        save_rgb(normal_from_height(height, 1.35), os.path.join(REAL, height_out))
        Image.fromarray((np.clip((height-height.min())/(height.max()-height.min()+1e-6),0,1)*255).astype('uint8')).save(os.path.join(REAL, height_out.replace('_n.png','_h.png')))
    print('LOTUS_TEX', name, np.round(np.clip(col,0,1).reshape(-1,3).mean(0)*255,1))

lotus_tex('lotus_v8_deep.png', (0.34,0.43,0.21), (0.22,0.32,0.16), (0.13,0.20,0.095), (0.085,0.135,0.060), (0.30,0.39,0.18), yellow=0.0, seed=11, height_out='lotus_v8_n.png')
lotus_tex('lotus_v8_sun.png', (0.48,0.57,0.27), (0.34,0.45,0.20), (0.20,0.29,0.13), (0.13,0.20,0.080), (0.46,0.54,0.23), yellow=0.10, seed=22)
lotus_tex('lotus_v8_old.png', (0.47,0.46,0.23), (0.35,0.37,0.17), (0.27,0.25,0.115), (0.16,0.15,0.070), (0.40,0.39,0.17), yellow=0.85, seed=33, spots=1.0)

# ================= 2. 粉墙 =================
N = 1024
yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
n1 = fbm(N, 2.6, 101); n2 = fbm(N, 1.6, 102); n3 = fbm(N, 0.8, 103)
base = np.array([0.810, 0.780, 0.695], np.float32)
col = np.broadcast_to(base, (N, N, 3)).copy()
# 大块泛黄/霉灰潮斑
mott = np.clip(0.5 + 0.28*n1 + 0.16*n2, 0, 1)
col *= (0.87 + 0.22*mott[..., None])
# 竖向雨痕：每列缓慢变化的条纹，上重下轻（图像 y 小=上）
streak = fbm(N, 0.9, 104); streak = np.cumsum(streak*0.02, axis=0); streak -= streak.mean(0, keepdims=True)
streak = np.clip(streak, -1.2, 1.2)
# 局部柱状流挂
for _ in range(18):
    px = rng.integers(20, N-20); py = rng.integers(0, N//2); ln = rng.integers(80, 380); wd = rng.uniform(4, 16)
    m = np.exp(-(((xx-px)/wd)**2)) * np.clip((yy-py)/20, 0, 1) * np.clip((py+ln-yy)/60, 0, 1)
    col *= (1 - 0.11*(m*(0.7+0.3*n3))[..., None])
col *= (1 - 0.055*streak[..., None])
# 墙脚潮渍与青苔（底部 18%，上下两缘都做轻微以便 UV 朝向未知，但底部更重）
for yb, wgt in [(N*0.92, 1.0), (N*0.08, 0.35)]:
    band = np.clip((yy - (yb - 150))/150, 0, 1) * wgt if yb > N/2 else np.clip(((yb + 120) - yy)/120, 0, 1) * wgt
    band = band * np.clip(0.55 + 0.55*n2, 0.1, 1)
    col = col*(1 - 0.36*band[..., None]) + np.array([0.46, 0.47, 0.34], np.float32)*(0.36*band[..., None])
    moss = band * np.clip(n2*0.8 + n3*0.4 - 0.25, 0, 1)
    col = col*(1 - 0.30*moss[..., None]) + np.array([0.29, 0.36, 0.21], np.float32)*(0.30*moss[..., None])
# 剥落斑与细裂纹
peel = np.clip(n1*0.55 + n2*0.55 - 0.78, 0, 1) * 2.2
peel = np.clip(peel, 0, 1)
col = col*(1 - 0.20*peel[..., None]) + np.array([0.67, 0.63, 0.53], np.float32)*(0.20*peel[..., None])
height = 0.5 + 0.22*n2 + 0.14*n3 - 0.45*peel
# 裂纹：1px 发丝细线，低对比，不抢画面
crack_im = Image.new('L', (N, N), 0); cd = ImageDraw.Draw(crack_im)
for _ in range(7):
    x0 = rng.uniform(0, N); y0 = rng.uniform(0, N); ang = rng.uniform(0, 2*math.pi); seg = rng.integers(26, 80)
    pts = []
    for s in range(seg):
        pts.append((x0, y0)); ang += rng.normal(0, 0.22); x0 += math.cos(ang)*rng.uniform(3, 6); y0 += math.sin(ang)*rng.uniform(3, 6)
    cd.line(pts, fill=255, width=1)
crack = np.asarray(crack_im, dtype=np.float32) / 255.0
crack = np.asarray(Image.fromarray((crack*255).astype('uint8')).filter(ImageFilter.GaussianBlur(0.6)), dtype=np.float32)/255.0
col *= (1 - 0.18*crack[..., None])
height -= 0.15*crack
save_rgb(col, os.path.join(TEX, 'plaster_ivory_v9.png'))
save_rgb(normal_from_height(height, 1.5), os.path.join(TEX, 'plaster_v9_n.png'))
print('PLASTER', np.round(col.reshape(-1,3).mean(0)*255,1), np.round(col.reshape(-1,3).std(0)*255,1))

# ================= 3. 画舫木壳（板缝沿 U 方向）=================
W, H = 1024, 1024
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
u = xx / W; v = yy / H
grain = fbm(H, 1.0, 201)  # 竖向? 旋转拉长沿 U
# 木纹沿 u 拉长：对 fbm 做横向均值/低通
def stretch_u(a, k=31):
    from scipy.ndimage import uniform_filter1d
    return uniform_filter1d(a, size=k, axis=1)
g1 = stretch_u(fbm(H, 1.3, 202), 45)
g2 = stretch_u(fbm(H, 0.9, 203), 15)
# 板条（9 条沿 U）
NPL = 9
vp = v * NPL
plank_id = np.floor(vp).astype(int) % NPL
frac = vp - np.floor(vp)
seam = np.minimum(frac, 1 - frac)
seam_mask = np.exp(-(seam/0.018)**2)  # 板缝
base_col = np.array([0.235, 0.060, 0.036], np.float32)
col = np.zeros((H, W, 3), np.float32) + base_col
# 每条板轻微色差 & 沿长度磨损
rngp = np.random.default_rng(77)
tone = rngp.uniform(-0.18, 0.16, NPL)[plank_id]
col *= (1 + tone[..., None])
col *= (0.88 + 0.16*grain[..., None] + 0.06*g2[..., None])
# 刷漆高光磨损：板面中段稍亮、缝边压暗
col *= (0.78 + 0.35*np.clip(1 - seam/0.12, 0, 1)[..., None])
col = col*(1 - 0.62*seam_mask[..., None]) + np.array([0.030, 0.017, 0.012], np.float32)*(0.62*seam_mask[..., None])
# 竖向板接缝（错缝）
for k in range(1, 18):
    xk = int((k*0.137 + 0.31*np.sin(k*2.3)) * W) % W
    col[:, max(0, xk-1):xk+2] *= 0.55
# 铜钉小点：板条交界处成对
for k in range(NPL):
    for xk in range(48, W, 112):
        for dv in (-0.022, 0.022):
            py = int((k + 0.5 + dv) / NPL * H); px = (xk + (k % 2) * 26) % W
            d2 = (xx - px)**2 + (yy - py)**2
            dot = np.exp(-d2 / 9.0)
            col = col*(1 - 0.5*dot[..., None]) + np.array([0.52, 0.36, 0.14], np.float32)*(0.5*dot[..., None])
# 底部水线湿暗 & 上部日晒褪色
col *= (1 - 0.18*np.clip((frac - 0.55)/0.45, 0, 1)[..., None])
height = 0.5 + 0.25*grain + 0.12*g2 - 0.9*seam_mask
save_rgb(col, os.path.join(TEX, 'hull_plank_v9.png'))
save_rgb(normal_from_height(height, 1.2), os.path.join(TEX, 'hull_plank_v9_n.png'))
print('HULL', np.round(col.reshape(-1,3).mean(0)*255,1))

# ================= 4. 水面波纹法线（可平铺）=================
N = 1024
r = np.random.default_rng(404)
fx = np.fft.fftfreq(N)[None, :] * N; fy = np.fft.fftfreq(N)[:, None] * N
k = np.sqrt(fx*fx + fy*fy); k[0, 0] = 1
ang = np.arctan2(fy, fx)
# 主风向沿 x（-x 轴风）；各向异性波谱：顺风长波 + 横向短波
wind = np.exp(-((np.cos(ang*2 - 0.5))/1.0)**2)  # broad anisotropy
spec = np.exp(-((k - 14.0)/9.0)**2) * (0.55 + 0.65*wind) / (k**0.8)
spec += 0.35*np.exp(-((k - 36.0)/14.0)**2) / (k**0.4) * (0.5 + 0.5*wind)
spec[0, 0] = 0
ph = r.uniform(0, 2*np.pi, (N, N))
Hw = np.real(np.fft.ifft2(np.sqrt(spec) * np.exp(1j*ph))).astype(np.float32)
Hw = (Hw - Hw.mean()) / (Hw.std() + 1e-6)
# 轻微域扭曲让波纹不规则
warp = fbm(N, 2.2, 405) * 6.0
yyw, xxw = np.mgrid[0:N, 0:N].astype(np.float32)
Hw2 = Hw[np.clip((yyw + warp).astype(int) % N, 0, N-1), np.clip((xxw + warp*0.6).astype(int) % N, 0, N-1)]
save_rgb(normal_from_height(Hw2, 2.2), os.path.join(TEX, 'water_normal_v9.png'))
Image.fromarray(((Hw2*0.15+0.5).clip(0,1)*255).astype(np.uint8)).save(os.path.join(TEX, 'water_height_v9.png'))
print('WATER_NORM ok')

# ================= 5. 驳岸青石 =================
W, H = 1024, 512
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
u = xx / W; v = yy / H
rows = 4
rv = v * rows; ri = np.floor(rv).astype(int); rf = rv - np.floor(rv)
# 错缝砌块：每行块数不同
ncol = np.array([5, 6, 5, 6])[np.clip(ri, 0, rows-1)]
off = np.array([0.15, 0.55, 0.35, 0.78])[np.clip(ri, 0, rows-1)]
cu = (u * ncol + off) % 1.0; cid = np.floor(u * ncol + off).astype(int)
seam = np.minimum(np.minimum(rf, 1-rf)*H/rows/18.0, cu)  # normalized near edges
seam2 = np.minimum(np.minimum(rf, 1-rf)/0.045, np.minimum(cu, 1-cu)/0.035)
mortar = np.clip(1 - seam2, 0, 1)**1.5
# 每块石头明度差异
rr2 = np.random.default_rng(88)
tone = rr2.uniform(-0.14, 0.14, (rows, 8))[(np.clip(ri,0,rows-1), np.clip(cid,0,7))]
g = fbm(H, 1.6, 501) if H == 1024 else None
# 生成可平铺噪声
def fbm_rect(W, H, seed, scales):
    r = np.random.default_rng(seed); out = np.zeros((H, W), np.float32)
    for (sx, sy, amp) in scales:
        base = r.normal(size=(H//sy+1, W//sx+1)).astype(np.float32)
        img = np.asarray(Image.fromarray(base).resize((W+W//sx, H+H//sy), Image.BICUBIC))[:H, :W]
        # 首尾平滑拼接用 fft 平铺更稳：直接频域滤波
        pass
    return out
# 用频域可平铺噪声
def tile_noise(W, H, beta, seed):
    r = np.random.default_rng(seed); w = r.normal(size=(H, W)).astype(np.float32); F = np.fft.fft2(w)
    fy = np.fft.fftfreq(H)[:, None]; fx = np.fft.fftfreq(W)[None, :]; f = np.sqrt(fx*fx + fy*fy); f[0, 0] = 1
    F *= 1/(f**beta + 1e-6); F[0, 0] = 0; a = np.real(np.fft.ifft2(F)).astype(np.float32)
    return (a - a.mean())/(a.std()+1e-6)
n1 = tile_noise(W, H, 2.0, 502); n2 = tile_noise(W, H, 1.1, 503); n3 = tile_noise(W, H, 0.6, 504)
stone = np.array([0.42, 0.42, 0.37], np.float32)
col = np.zeros((H, W, 3), np.float32) + stone
col *= (1 + tone[..., None]) * (0.86 + 0.12*n1[..., None] + 0.06*n2[..., None])
# 缝隙泥灰压暗
col = col*(1 - 0.72*mortar[..., None]) + np.array([0.12, 0.125, 0.10], np.float32)*(0.72*mortar[..., None])
# 水线青苔与水渍（底部 v 大；UV v=0 顶部；如反向也不致命）
damp = np.clip((v - 0.38)/0.62, 0, 1)**1.3 * np.clip(0.55 + 0.5*n1, 0.15, 1)
col = col*(1 - 0.34*damp[..., None]) + np.array([0.16, 0.22, 0.12], np.float32)*(0.34*damp[..., None])
moss = np.clip(n2*0.55 + n1*0.45 - 0.15, 0, 1) * np.clip((v - 0.5)/0.5, 0, 1)
col = col*(1 - 0.38*moss[..., None]) + np.array([0.20, 0.30, 0.12], np.float32)*(0.38*moss[..., None])
# 白色水垢/盐霜边
col += (np.clip((v - 0.30)/0.1, 0, 1) * np.clip((0.42 - v)/0.1, 0, 1) * 0.10)[..., None]
height = 0.55 + 0.25*n1 + 0.12*n2 - 0.65*mortar
save_rgb(col, os.path.join(TEX, 'os/embank_v9.png'))
save_rgb(normal_from_height(height, 1.35), os.path.join(TEX, 'os/embank_v9_n.png'))
print('EMBANK ok')

# ================= 6. 木石凹凸灰阶图 =================
for src, dst in [('wood_dark_v3.png','bump_wood_dark.png'), ('wood_warm_v3.png','bump_wood_warm.png'),
                 ('column_red_v4.png','bump_column_red.png'), ('stone_base_v3.png','bump_stone_base.png'),
                 ('floor_wood_v3.png','bump_floor_wood.png')]:
    p = os.path.join(TEX, src)
    if os.path.exists(p):
        g = ImageOps.grayscale(Image.open(p).convert('RGB'))
        g = ImageOps.autocontrast(g, cutoff=1)
        g.save(os.path.join(TEX, 'os/' + dst))
        print('BUMP', dst)
# 屋顶筒瓦凹凸：复用 bk 贴图灰度
for bk in ['bk_cpav_4.jpg','bk_ochouse2_3.jpg','bk_ctemple_4.jpg']:
    p = os.path.join(TEX, 'bk', bk)
    if os.path.exists(p):
        g = ImageOps.grayscale(Image.open(p).convert('RGB')); g = ImageOps.autocontrast(g, cutoff=2)
        g.save(os.path.join(TEX, 'os/bump_' + bk.replace('.jpg','.png')))
