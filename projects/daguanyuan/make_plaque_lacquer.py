# -*- coding: utf-8 -*-
"""第七轮匾额大漆底（无字）：深孔雀蓝地剥落描金碎屑 + 木胎大漆云斑；文字改用 3D 金漆字（plaque_gold 微发光），暗檐下仍清晰可读。"""
import numpy as np
from PIL import Image
def fbm(H,W,beta,seed):
    r=np.random.default_rng(seed); F=np.fft.fft2(r.normal(size=(H,W)).astype(np.float32)); fy=np.fft.fftfreq(H)[:,None]; fx=np.fft.fftfreq(W)[None,:]; f=np.sqrt(fx*fx+fy*fy); f[0,0]=1; F*=1/(f**beta+1e-6); F[0,0]=0; a=np.real(np.fft.ifft2(F)).astype(np.float32); a-=a.mean(); a/=a.std()+1e-6; return a
def make(out,W=2048,H=720,seed=3,base=(0.070,0.138,0.138)):
    rng=np.random.default_rng(seed); yy,xx=np.mgrid[0:H,0:W].astype(np.float32); u=xx/W; v=yy/H
    img=np.ones((H,W,3),np.float32)*np.array(base,np.float32)
    cloud=fbm(H,W,2.5,seed+1); cloud2=fbm(H,W,1.7,seed+2)
    grain=0.5+0.5*np.sin(v*H*0.18+2.0*fbm(H,W,2.2,seed+3))
    img*= (0.86+0.22*cloud[...,None]+0.10*grain[...,None]+0.06*cloud2[...,None])
    # 中心略亮、四边略沉，但不死黑
    glow=np.exp(-(((u-0.5)/0.48)**2+((v-0.48)/0.55)**2))
    img*= (0.78+0.34*glow[...,None])
    # 细木纹划丝
    img[...,0]*=1.0+0.04*np.sin(u*160+cloud*3); img[...,1]*=1.0+0.02*np.sin(u*140)
    # 撒金碎屑（细密但不抢）
    n=int(W*H*0.00035); sy=rng.integers(1,H-1,n); sx=rng.integers(1,W-1,n)
    gold=np.array([0.80,0.62,0.27],np.float32)
    for dy,dx in ((0,0),(1,0),(0,1),(-1,0),(0,-1)):
        m=0.22 if (dx or dy) else 0.55
        img[(sy+dy)%H,(sx+dx)%W]=img[(sy+dy)%H,(sx+dx)%W]*(1-m)+gold*m
    # 轻微边缘磨旧
    edge=np.clip((np.maximum(np.abs(u-0.5),np.abs(v-0.5))*2-0.88)/0.12,0,1)
    img=img*(1-0.18*edge[...,None])+np.array([0.20,0.17,0.11],np.float32)*(0.18*edge[...,None])
    img=np.clip(img,0,1)
    Image.fromarray((img*255+0.5).astype(np.uint8)).save('mi_export/tex/'+out)
    print('LACQ',out,(img.reshape(-1,3).mean(0)*255).round(1))
make('ziling_lacquer_v8.png',2048,720,3,(0.070,0.145,0.142))
make('huafang_lacquer_v8.png',1280,460,9,(0.072,0.140,0.138))
