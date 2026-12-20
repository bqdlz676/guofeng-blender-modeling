# -*- coding: utf-8 -*-
"""v9 晚霞天空：低仰角可见范围（1°~9°）内有层次的真实感层积云/卷云 + 暖金地平线 + 左侧日晕。
直接在显示空间输出（与 ACES 后的画面亮度匹配），仅替换天空像素。"""
import numpy as np, dg_sky

def _vnoise(x, y, seed=0):
    xi = np.floor(x).astype(np.int64); yi = np.floor(y).astype(np.int64)
    xf = (x - xi).astype(np.float32); yf = (y - yi).astype(np.float32)
    xf = xf*xf*(3-2*xf); yf = yf*yf*(3-2*yf)
    def h(i, j):
        n = (i*374761393 + j*668265263 + seed*982451653) & 0x7fffffff
        n = ((n ^ (n >> 13))*1274126177) & 0x7fffffff; n = n ^ (n >> 16)
        return (n & 0xffff).astype(np.float32)/65535.0
    a=h(xi,yi); b=h(xi+1,yi); c=h(xi,yi+1); d=h(xi+1,yi+1)
    return (a*(1-xf)+b*xf)*(1-yf)+(c*(1-xf)+d*xf)*yf

def _fbm(x, y, octv=6, seed=0, lac=2.07, gain=0.52):
    s=np.zeros_like(x, dtype=np.float32); amp=1.0; norm=0.0; f=1.0
    for o in range(octv):
        s += amp*_vnoise(x*f, y*f, seed+o*19).astype(np.float32); norm+=amp; amp*=gain; f*=lac
    return s/norm

def _sstep(a,b,x):
    t=np.clip((x-a)/(b-a+1e-9),0,1); return t*t*(3-2*t)

def sky_for_cam(cam, W, H, seed=5):
    D = dg_sky.camera_rays(cam, W, H).astype(np.float32)
    dx, dy, dz = D[...,0], D[...,1], D[...,2]
    loc=np.array(cam['loc'],np.float32); tgt=np.array(cam['target'],np.float32)
    fwd=tgt-loc; fwd/=np.linalg.norm(fwd)
    right=np.cross(fwd,[0,0,1.0]); right/=np.linalg.norm(right); up=np.cross(right,fwd)
    # 屏幕方向角（弧度）
    az = np.arctan2(D@right, D@fwd)
    el = np.arcsin(np.clip(dz,-1,1))
    sun = dg_sky.SUN_TO.astype(np.float32)
    ang = np.arccos(np.clip(dx*sun[0]+dy*sun[1]+dz*sun[2], -1, 1)).astype(np.float32)
    glow = np.exp(-(ang/0.62)**2); glow2 = np.exp(-(ang/0.24)**2)
    # 太阳在本镜左侧画外约 53°：用屏幕方位算方向光，左暖右冷
    az_sun = -0.93
    lglow = np.exp(-((az - az_sun - 0.08) / 0.95) ** 2).astype(np.float32)
    rshadow = np.clip((az + 0.05) / 0.62, 0.0, 1.0).astype(np.float32)
    # 渐变底：低空暖杏金 → 高空青蓝；左侧暖、右侧偏紫蓝
    hor = np.array([1.00, 0.73, 0.45], np.float32); mid = np.array([0.58, 0.72, 0.85], np.float32); zen = np.array([0.24, 0.42, 0.67], np.float32)
    t1 = _sstep(0.0, 0.075, el)[...,None]; t2 = _sstep(0.06, 0.26, el)[...,None]
    sky = hor*(1-t1) + mid*t1; sky = sky*(1-t2) + zen*t2
    sky = sky*(1-0.30*rshadow[...,None]) + np.array([0.54,0.55,0.74],np.float32)*0.30*rshadow[...,None]
    # 日晕增暖：左侧低空染橙金
    warm = np.array([1.00, 0.56, 0.22], np.float32)
    sky = sky*(1-0.60*lglow[...,None]) + warm*(0.60*lglow[...,None])
    # 云层坐标：低视角横向拉伸 + 域扭曲
    u = az*2.7 + 1.3; v = el*10.5 + 0.7
    wx = _fbm(u*0.85+3.1, v*1.2, 4, seed+3)-0.5; wy = _fbm(u*0.85+7.4, v*1.2, 4, seed+11)-0.5
    f1 = _fbm(u*1.45 + 1.25*wx, v*2.35 + 1.25*wy, 7, seed)
    f2 = _fbm(u*3.4 + 0.9*wx, v*5.0, 6, seed+41)
    f3 = _fbm(u*7.5 + 0.5*wx, v*10.5, 5, seed+83)
    vshape = f1*0.64 + f2*0.26 + f3*0.10
    dens = _sstep(0.435, 0.615, vshape)
    # 云边缘厚度：越厚越暗（模拟光学厚度）
    thick = _sstep(0.53, 0.70, vshape)
    # 高层薄卷云
    fc = _fbm(u*2.0 + 2.4*wx, v*8.0, 6, seed+71)
    cirrus = _sstep(0.52, 0.70, fc) * 0.50 * _sstep(0.04, 0.18, el)
    # 云体受光：左侧向日暖金、云顶亮；右侧/云腹蓝灰阴影
    topf = np.clip(0.50 + 0.50*(f2-0.35)*2.0, 0.0, 1.0)
    lightf = np.clip(0.16 + 0.82*lglow*topf + 0.18*(1-thick), 0.0, 1.0)
    shadow = np.array([0.36, 0.43, 0.60], np.float32); lit = np.array([1.00, 0.80, 0.58], np.float32); rim = np.array([1.00, 0.94, 0.84], np.float32)
    ccol = shadow*(1-lightf[...,None]) + lit*lightf[...,None]
    # 云缘银边（暖白）
    edge = (dens*(1-dens)*4.0)
    ccol = ccol + edge[...,None]*0.46*rim*(0.25+0.75*lglow[...,None])
    # 云底暗紫灰 + 太阳反射暖
    ccol = ccol*(1-0.22*thick[...,None]*rshadow[...,None]) + np.array([0.15,0.07,0.02],np.float32)*(0.5*lglow[...,None]*thick[...,None])
    a = np.clip(dens*(0.80+0.16*thick) + cirrus*(1-dens*0.85), 0.0, 0.95)[...,None]
    out = sky*(1-a) + ccol*a
    # 地平线薄霾（和远山/雾自然衔接），左侧金、右侧灰蓝
    haze = np.exp(-(np.maximum(el,0)/0.030)**1.25)
    hcol = np.array([0.90,0.78,0.62], np.float32)*(0.80+0.45*lglow[...,None]) + np.array([0.55,0.64,0.70],np.float32)*(0.25*haze[...,None])
    out = out*(1-0.48*haze[...,None]) + hcol*(0.48*haze[...,None])
    return np.clip(out,0,1).astype(np.float32)
