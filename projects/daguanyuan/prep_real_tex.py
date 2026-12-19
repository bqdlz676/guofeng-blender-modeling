# 把真实资产的反照率贴图烘焙成渲染器用的提亮副本（MITSUBA bitmap 读 sRGB，整体偏暗会发灰）
import os, glob
import numpy as np
from PIL import Image, ImageEnhance
SRC = 'assets_real'
OUT = 'mi_export/tex/real'
os.makedirs(OUT, exist_ok=True)
def params(name):
    if 'leaves' in name: return 1.38, 1.12
    if 'branches' in name or 'branch' in name: return 1.34, 1.03
    if 'shrub' in name or 'fern' in name or 'grass' in name: return 1.24, 1.10
    if 'rock' in name or 'boulder' in name: return 1.18, 1.02
    return 1.24, 1.02
n = 0
for p in sorted(glob.glob(os.path.join(SRC, '*', 'textures', '*_diff_1k.jpg'))):
    base = os.path.basename(p).replace('_1k.jpg', '')
    g, s = params(base)
    dst = os.path.join(OUT, base + '_lit.jpg')
    if os.path.exists(dst) and os.path.getmtime(dst) > os.path.getmtime(p): continue
    im = Image.open(p).convert('RGB')
    im = ImageEnhance.Brightness(im).enhance(g)
    im = ImageEnhance.Color(im).enhance(s)
    im.save(dst, quality=92, subsampling=0)
    n += 1
print('REAL_TEX', n, 'written', len(glob.glob(os.path.join(OUT, '*_lit.jpg'))), 'total')
