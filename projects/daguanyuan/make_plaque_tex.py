# -*- coding: utf-8 -*-
"""生成雕漆描金匾额贴图：深墨绿/黑漆底 + 撒金 + 木纹 + 行书金漆字（浮雕高光/暗边/磨损）+ 回纹金边。
默认输出 ziling_plaque_v7.png（紫菱洲）；也可生成画舫小匾 huafang_plaque_v7.png（沁芳）。"""
import numpy as np, math, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FONT = 'assets_real/fonts/MaShanZheng-Regular.ttf'
def fbm_shape(H, W, beta, seed):
    r = np.random.default_rng(seed); w = r.normal(size=(H, W)).astype(np.float32); F = np.fft.fft2(w)
    fy = np.fft.fftfreq(H)[:, None]; fx = np.fft.fftfreq(W)[None, :]; f = np.sqrt(fx*fx+fy*fy); f[0,0]=1
    F *= 1/(f**beta+1e-6); F[0,0]=0; a=np.real(np.fft.ifft2(F)).astype(np.float32); a-=a.mean(); a/=a.std()+1e-6; return a

def plaque(text, out, W=2048, H=720, seal='菱', font_scale=0.60):
    rng = np.random.default_rng(20261220 + len(text))
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u = xx / W; v = yy / H
    # ---- 深墨绿黑漆底 ----
    base = np.array([0.042, 0.075, 0.064], np.float32)
    img = np.ones((H, W, 3), np.float32) * base
    # 横向木纹 & 大漆云斑
    grain = 0.5 + 0.5*np.sin(v*H*0.16 + 2.6*fbm_shape(H, W, 2.2, 31) + 0.9*np.sin(u*22))
    cloud = fbm_shape(H, W, 2.6, 32)
    img *= (0.86 + 0.26*grain[..., None]*0.45 + 0.16*(0.5+0.5*cloud[..., None]))
    img[..., 0] *= 1.0 + 0.05*(cloud*0.5)
    img[..., 2] *= 0.94
    # 四周压暗（漆面暗角）
    rv = np.maximum(np.abs(u-0.5), np.abs(v-0.5))*2.0
    img *= (1.0 - 0.35*np.clip((rv-0.62)/0.38, 0, 1)**1.6)[..., None]
    # 撒金碎屑（细碎金箔斑点）
    n_speck = int(W*H*0.00045)
    sy = rng.integers(0, H, n_speck); sx = rng.integers(0, W, n_speck)
    for dy_ in range(-2, 3):
        for dx_ in range(-2, 3):
            m = np.exp(-(dx_*dx_+dy_*dy_)/2.2)
            img[(sy+dy_) % H, (sx+dx_) % W] = img[(sy+dy_) % H, (sx+dx_) % W]*(1-0.55*m) + np.array([0.56,0.42,0.17], np.float32)*(0.55*m)
    # ---- 雕花外框 + 回纹金线（烘焙在贴图里，另配 3D 框条）----
    fw = int(H*0.075)
    frame_img = np.zeros((H, W, 4), np.float32)
    def rect_mask(m, val=1.0):
        frame_img[m, 3] = np.maximum(frame_img[m, 3], val)
    outer = (xx < fw) | (xx >= W-fw) | (yy < fw) | (yy >= H-fw)
    # 红木擦漆框体
    wood_col = np.array([0.19, 0.055, 0.032], np.float32) * (0.85 + 0.25*grain[..., None]) * (0.88 + 0.12*fbm_shape(H,W,1.5,41)[...,None]*0.3)
    frame_img[outer, :3] = wood_col[outer]; frame_img[outer, 3] = 1.0
    # 框内金线（内外两道）
    gl1 = outer & ~((xx >= fw*0.30) & (xx < W-fw*0.30) & (yy >= fw*0.30) & (yy < H-fw*0.30))
    frame_img[gl1, :3] = np.array([0.62, 0.45, 0.17], np.float32); frame_img[gl1, 3] = 1.0
    inner_panel = (xx >= fw*1.55) & (xx < W-fw*1.55) & (yy >= fw*1.55) & (yy < H-fw*1.55)
    inner_line = inner_panel & ~((xx >= fw*1.55+5) & (xx < W-fw*1.55-5) & (yy >= fw*1.55+5) & (yy < H-fw*1.55-5))
    frame_img[inner_line, :3] = np.array([0.58, 0.42, 0.16], np.float32); frame_img[inner_line, 3] = 1.0
    # 角部如意云纹
    for cx, cy0, sx, sy in [(fw*1.8, fw*1.8, 1, 1), (W-fw*1.8, fw*1.8, -1, 1), (fw*1.8, H-fw*1.8, 1, -1), (W-fw*1.8, H-fw*1.8, -1, -1)]:
        for k in range(3):
            rr = fw*(0.42 + 0.33*k)
            ring = np.abs(np.sqrt(((xx-cx)*sx)**2 + ((yy-cy0)*sy)**2) - rr) < fw*0.065
            arc = ring & ((xx-cx)*sx >= -fw*0.15) & ((yy-cy0)*sy >= -fw*0.15) & ~((xx-cx)*sx > fw*0.46) & ~((yy-cy0)*sy > fw*0.46)
            frame_img[arc, :3] = np.array([0.64, 0.47, 0.18], np.float32); frame_img[arc, 3] = 1.0
    # 合成框（保留透明给非框部分用背景）
    rgb = img*(1-frame_img[..., 3:4]) + frame_img[..., :3]*frame_img[..., 3:4]
    # ---- 金漆行书字（带浮雕高光/暗边/磨损）----
    fpath = FONT; fsize = int(H*font_scale)
    font = ImageFont.truetype(fpath, fsize)
    # 逐字精调间距
    n = len(text); adv = int(fsize*1.06); total = adv*(n-1) + fsize
    x0 = (W-total)//2; y0 = int(H*0.50)
    mask = Image.new('L', (W, H), 0); md = ImageDraw.Draw(mask)
    for i, ch in enumerate(text):
        md.text((x0 + i*adv + fsize*0.5, y0), ch, font=font, fill=255, anchor='mm')
    # 字体微旋转/倾斜让笔势更活
    mask = mask.rotate(-1.2, resample=Image.BICUBIC, center=(W/2, H/2))
    m = np.asarray(mask, np.float32)/255.0
    # 暗边/浮雕阴影
    sh = np.asarray(mask.filter(ImageFilter.GaussianBlur(7)), np.float32)/255.0
    sh = np.roll(np.roll(sh, 6, axis=0), 5, axis=1)
    rgb = rgb*(1-0.50*sh[..., None]) + np.array([0.025,0.022,0.015], np.float32)*(0.50*sh[..., None])
    # 金箔基底：竖向渐变 + 斑驳 + 边缘微暗
    grad = 1.08 - 0.28*np.clip((v-0.30)/0.45, 0, 1) + 0.20*np.exp(-((v-0.42)/0.12)**2)
    patina = 0.86 + 0.20*fbm_shape(H, W, 1.7, 51) + 0.08*fbm_shape(H, W, 0.8, 52)
    gold = np.array([0.90, 0.68, 0.26], np.float32)[None, None, :] * (grad*patina)[..., None]
    gold[..., 0] *= 1.04; gold[..., 2] *= 0.85
    # 浮雕高光：沿左上方向产生亮边；沿右下方向暗铜边
    hi = np.clip(m - np.roll(np.roll(m, 3, axis=0), 3, axis=1), 0, 1)
    lo = np.clip(m - np.roll(np.roll(m, -3, axis=0), -3, axis=1), 0, 1)
    gold = np.clip(gold*1.02 + (hi[..., None]*np.array([0.55,0.48,0.28], np.float32)) - lo[..., None]*np.array([0.28,0.20,0.08], np.float32), 0, 1.35)
    # 金漆轻微磨损：孔洞/擦痕
    wear_n = fbm_shape(H, W, 0.4, 61)
    wear = np.clip((wear_n-1.35)*0.55, 0, 0.5)
    gold = gold*(0.92 + 0.08*fbm_shape(H,W,1.0,62)[...,None]) * (1-0.25*wear[...,None])
    alpha = np.clip(m*1.25, 0, 1)
    rgb = rgb*(1-alpha[..., None]) + gold*alpha[..., None]
    # 落款朱印（右侧小方印，白文）
    if seal:
        ss = int(fsize*0.34); sx0 = x0 + total + int(fsize*0.06); sy0 = y0 - int(fsize*0.24)
        if sx0 + ss < W - fw*2:
            img_pil = Image.fromarray((np.clip(rgb,0,1)*255).astype(np.uint8)); d = ImageDraw.Draw(img_pil)
            d.rounded_rectangle([sx0, sy0, sx0+ss, sy0+ss], radius=8, fill=(128, 22, 14))
            f2 = ImageFont.truetype(fpath, int(ss*0.82)); d.text((sx0+ss/2, sy0+ss/2), seal, font=f2, fill=(219, 185, 150), anchor='mm')
            # 轻微做旧印泥
            a2 = np.asarray(img_pil, np.float32)/255.0
            rgb = a2
    rgb = np.clip(rgb, 0, 1)
    out_im = (rgb*255+0.5).astype(np.uint8)
    Image.fromarray(out_im).save('mi_export/tex/'+out)
    Image.fromarray(out_im).resize((1024, int(1024*H/W))).save('qa/_'+out.replace('.png','_prev.jpg'), quality=93)
    print('PLAQUE_TEX', out, out_im.shape)
if __name__ == '__main__':
    plaque('紫菱洲', 'ziling_plaque_v7.png', 2048, 720, seal='菱', font_scale=0.62)
    plaque('沁芳', 'huafang_plaque_v7.png', 1280, 460, seal='芳', font_scale=0.64)
