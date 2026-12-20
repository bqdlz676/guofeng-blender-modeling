# -*- coding: utf-8 -*-
"""生成三种荷叶底色贴图（深翡翠/逆光暖绿/边缘泛黄）供新荷叶网格使用。"""
import numpy as np, math
from PIL import Image, ImageFilter, ImageDraw
rng = np.random.default_rng(77)
N = 1024
def fbm(beta, seed):
    r = np.random.default_rng(seed); w = r.normal(size=(N, N)).astype(np.float32); F = np.fft.fft2(w)
    fy = np.fft.fftfreq(N)[:, None]; fx = np.fft.fftfreq(N)[None, :]; f = np.sqrt(fx*fx+fy*fy); f[0,0]=1
    F *= 1/(f**beta+1e-6); F[0,0]=0; a=np.real(np.fft.ifft2(F)).astype(np.float32); return (a-a.mean())/(a.std()+1e-6)
yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
cx = cy = N/2.0
dx = (xx-cx)/(N*0.48); dy = (yy-cy)/(N*0.48)
r = np.sqrt(dx*dx+dy*dy); theta = np.arctan2(dy, dx)
noise_l = fbm(2.1, 3); noise_m = fbm(1.2, 5); noise_f = fbm(0.7, 9)
def make(name, center, mid, edge, vein, vein_hi, yellow=0.0, vein_n=26, seed=1):
    rr = np.clip(r, 0, 1)[..., None]
    col = np.array(center, np.float32)*(1-rr) + np.array(mid, np.float32)*rr
    edge_mask = np.clip((r-0.72)/0.28, 0, 1)[..., None]
    col = col*(1-edge_mask) + np.array(edge, np.float32)*edge_mask
    # 斑驳与细颗粒
    col *= (1.0 + 0.09*noise_l[..., None] + 0.045*noise_m[..., None] + 0.025*noise_f[..., None])
    # 放射叶脉：主脉 + 分叉细脉，画在极坐标里（周期连续）
    rt = rng = np.random.default_rng(seed)
    phase = rt.uniform(0, 6.28, vein_n)
    for k in range(vein_n):
        a0 = 2*math.pi*k/vein_n + phase[k]*0.12
        # 主脉略弯：角随 r 轻微偏移
        da = np.angle(np.exp(1j*(theta - (a0 + 0.055*r + 0.018*np.sin(r*11+k)))))
        w = 0.012 + 0.006*(1-r)
        line = np.exp(-(da/w)**2) * np.clip((r-0.02)/0.05, 0, 1)
        # 主脉两侧高光
        hi = np.exp(-((da-w*1.5)/(w*0.8))**2) * np.clip((r-0.02)/0.05, 0, 1)
        col = col*(1-0.55*line[..., None]) + np.array(vein, np.float32)*(0.55*line[..., None])
        col = col*(1-0.20*hi[..., None]) + np.array(vein_hi, np.float32)*(0.20*hi[..., None])
        # 侧脉：从主脉向外分叉的小脉
        for j in range(4):
            r0 = 0.20 + 0.19*j
            side = np.exp(-((da - (0.09+0.10*j)*(r-r0)/0.25)/(w*0.55))**2) * np.exp(-((r-r0-0.07)/0.10)**2)
            col = col*(1-0.25*side[..., None]) + np.array(vein, np.float32)*(0.25*side[..., None])
    # 中心浅黄绿与叶脐
    col = col*(1-0.55*np.exp(-(r/0.10)**2)[..., None]) + np.array([0.38,0.42,0.16], np.float32)*(0.55*np.exp(-(r/0.10)**2)[..., None])
    # 边缘泛黄/褐变
    if yellow > 0:
        ym = np.clip((r-0.80)/0.20,0,1)**1.4 * np.clip(0.5+0.5*noise_l, 0.15, 1.0) * yellow
        col = col*(1-0.65*ym[..., None]) + np.array([0.44,0.34,0.12], np.float32)*(0.65*ym[..., None])
    # 水珠高光与暗边（稀疏）
    for _ in range(int(18*yellow+10)):
        ang=rt.uniform(0,2*math.pi); rad=rt.uniform(0.15,0.85)*(N*0.48); px=cx+math.cos(ang)*rad; py=cy+math.sin(ang)*rad; pr=rt.uniform(2.2,5.5)
        d2=((xx-px)**2+(yy-py)**2)
        drop=np.exp(-d2/(pr*pr)); shadow=np.exp(-(((xx-px+2)**2+(yy-py+2.5)**2))/(pr*pr*1.3))
        col=col*(1-0.25*shadow[..., None])+np.array([0.03,0.05,0.02],np.float32)*(0.25*shadow[..., None])
        col=col*(1-0.55*drop[..., None])+np.array([0.72,0.80,0.62],np.float32)*(0.55*drop[..., None])
    col = np.clip(col, 0, 1)
    Image.fromarray((col*255+0.5).astype(np.uint8)).save('mi_export/tex/real/'+name)
    print('LEAF_TEX', name, (col.reshape(-1,3).mean(0)*255).round(1))
make('lotus_v7_deep.png', (0.38,0.52,0.23), (0.22,0.38,0.16), (0.11,0.23,0.095), (0.08,0.15,0.055), (0.30,0.44,0.18), yellow=0.0, seed=11)
make('lotus_v7_sun.png', (0.57,0.67,0.29), (0.34,0.52,0.20), (0.16,0.30,0.115), (0.12,0.23,0.085), (0.47,0.59,0.22), yellow=0.12, seed=22)
make('lotus_v7_old.png', (0.55,0.58,0.27), (0.34,0.45,0.18), (0.23,0.29,0.125), (0.115,0.18,0.075), (0.42,0.48,0.19), yellow=0.58, seed=33)
# 预览小图
sh=Image.new('RGB',(3*340,340),(20,20,20))
for i,n in enumerate(['lotus_v7_deep.png','lotus_v7_sun.png','lotus_v7_old.png']):
    sh.paste(Image.open('mi_export/tex/real/'+n).resize((340,340)),(i*340,0))
sh.save('qa/_lotus_leaf_tex_v7.jpg',quality=92)
