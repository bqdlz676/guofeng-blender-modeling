# -*- coding: utf-8 -*-
import os, json, numpy as np
from PIL import Image, ImageEnhance
ROOT=os.path.dirname(os.path.abspath(__file__))
OUT=os.path.join(ROOT,'mi_export','tex'); os.makedirs(OUT,exist_ok=True)
man=json.load(open(os.path.join(ROOT,'pbr','manifest.json')))
# (matname, asset, sat, val, tint)
specs=[
 ('plaster','plastered_wall_03',0.24,0.80,(1.02,0.95,0.84)),
 ('plaster_ochre','plastered_wall_03',0.28,0.70,(1.02,0.90,0.74)),
 ('plaster_red','plastered_wall_03',0.30,0.68,(1.04,0.82,0.70)),
 ('wood_dark','dark_wood',0.28,0.40,(1.0,0.92,0.84)),
 ('wood_warm','smoked_walnut_veneer',0.32,0.46,(1.02,0.90,0.78)),
 ('column_red','dark_wood',0.52,0.52,(1.06,0.42,0.30)),
 ('column_dark','dark_wood',0.26,0.34,(0.98,0.86,0.76)),
 ('floor_wood','old_wood_floor',0.30,0.46,(1.0,0.92,0.82)),
 ('stone_base','granite_tile',0.18,0.56,(0.96,0.95,0.90)),
 ('pave','precast_stone_paving',0.20,0.58,(0.97,0.94,0.88)),
 ('pave_wet','precast_stone_paving',0.20,0.46,(0.90,0.94,0.92)),
 ('plaque','dark_wood',0.25,0.32,(0.95,0.86,0.72)),
]
for name,asset,sat,val,tint in specs:
    info=man[asset]; src=os.path.join(ROOT,info['diff'])
    im=Image.open(src).convert('RGB')
    if im.width>1024: im=im.resize((1024,1024),Image.LANCZOS)
    im=ImageEnhance.Color(im).enhance(sat)
    im=ImageEnhance.Brightness(im).enhance(val)
    arr=np.asarray(im).astype(np.float32)/255.0
    arr=np.clip(arr*np.array(tint,dtype=np.float32)[None,None,:],0,1)
    Image.fromarray((arr*255).astype(np.uint8)).save(os.path.join(OUT,name+'.png'))
    print('TEX',name)

# 树皮贴图：由 textures/bark.png 压暗/调色后写入 mi_export/tex
_bark = Image.open(os.path.join(ROOT, 'textures', 'bark.png')).convert('RGB')
for _name, _sat, _val, _tint in [('bark_trunk', 0.55, 0.95, (1.0, 0.92, 0.84)), ('willow_bark_trunk', 0.50, 1.02, (0.98, 0.96, 0.82))]:
    _im = ImageEnhance.Color(_bark).enhance(_sat)
    _im = ImageEnhance.Brightness(_im).enhance(_val)
    _arr = np.asarray(_im).astype(np.float32) / 255.0 * np.array(_tint, dtype=np.float32)[None, None, :]
    Image.fromarray((np.clip(_arr, 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, _name + '.png'))
    print('TEX', _name)

# 地形贴图：将顶点色栅格化为 768x768 平面图（UV 0..1 对应 x[-100,100], y[-110,110]）
cols=np.load(os.path.join(ROOT,'mi_export','terrain_colors.npy'))
xy=np.load(os.path.join(ROOT,'mi_export','terrain_xy.npy'))
N=768
gx=np.clip(((xy[:,0]+100.0)/200.0*(N-1)).round().astype(int),0,N-1)
gy=np.clip(((xy[:,1]+110.0)/220.0*(N-1)).round().astype(int),0,N-1)
acc=np.zeros((N,N,3),np.float32); cnt=np.zeros((N,N),np.float32)
np.add.at(acc,(gy,gx),cols); np.add.at(cnt,(gy,gx),1.0)
mask=cnt>0
img=np.zeros((N,N,3),np.float32)
img[mask]=acc[mask]/cnt[mask][:,None]
# 空洞用近邻迭代填充 + 轻微模糊
for _ in range(8):
    if (~mask).sum()==0: break
    pad=np.pad(img,((1,1),(1,1),(0,0)),mode='edge'); mpad=np.pad(mask.astype(np.float32),1,mode='edge')
    s=np.zeros_like(img); c=np.zeros_like(cnt)
    for dy in (-1,0,1):
        for dx in (-1,0,1):
            s+=pad[1+dy:1+dy+N,1+dx:1+dx+N]*mpad[1+dy:1+dy+N,1+dx:1+dx+N,None]
            c+=mpad[1+dy:1+dy+N,1+dx:1+dx+N]
    fill=(~mask)&(c>0)
    img[fill]=s[fill]/c[fill][:,None]; mask|=fill
# 转屏幕方向（v=0 在底）
img=img[::-1]
# 稍微加对比
img=np.clip((img-0.5)*1.12+0.5,0,1)**1.02
Image.fromarray((img*255).astype(np.uint8)).save(os.path.join(OUT,'terrain.png'))
print('TEX terrain')
