# 用荷叶/花头网格的三角形 UV 区域重绘 2K 图集：
# 凡荷叶三角面覆盖到的纹素统一重映射为荷叶绿（保留原图明暗梯度），花头三角面区域保留原粉色，
# 并向外扩 8px 安全边，根除图集粉色背景从面内/边缘漏出造成“粉圈荷叶”。
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance
from scipy.ndimage import binary_dilation
base = Image.open('assets_real/pink-water-lily/pink-water-lily_base_0.png').convert('RGB')
a = np.asarray(base).astype(np.float32); H, W = a.shape[:2]
def raster(tri_path, rad):
    tri = np.load(tri_path).astype(np.float32)
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    for t in tri:
        x = (t[:,0] % 1.0) * (W - 1); y = (1.0 - (t[:,1] % 1.0)) * (H - 1)
        d.polygon([(x[0],y[0]), (x[1],y[1]), (x[2],y[2])], fill=255)
    return binary_dilation(np.asarray(m) > 0, iterations=rad)
pm = raster('/tmp/water_lily_pad_triuv.npy', 8)
fm = raster('/tmp/water_lily_flower_triuv.npy', 6)
paint = pm  # 荷叶 UV 优先：少量与花瓣扩张区重叠处也刷绿，确保任何荷叶面都不再采到粉色
print('MASKS pad', int(pm.sum()), 'flower', int(fm.sum()), 'paint', int(paint.sum()), 'overlap%', round(float((pm & fm).sum())/max(1, pm.sum())*100, 2))
lum = (a[...,0]*0.30 + a[...,1]*0.60 + a[...,2]*0.10)
# 用原图明暗驱动橄榄绿，保留叶面柔和的受光渐变
green = np.stack([lum*0.68, lum*0.92, lum*0.52], axis=-1)
out = a.copy(); out[paint] = green[paint]
# 粉花调柔：往浅珊瑚粉方向提一点绿蓝、降饱和，避免霓虹洋红
fl = fm & (~pm)
if fl.any():
    lf = (out @ np.array([0.30, 0.60, 0.10], np.float32))[..., None]
    soft = np.clip(lf + (out - lf) * 0.80, 0, 255) * np.array([1.04, 1.15, 1.16], np.float32)
    out[fl] = soft[fl]
im = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
im = ImageEnhance.Brightness(im).enhance(0.90); im = ImageEnhance.Color(im).enhance(0.90)
im.save('mi_export/tex/real/water_lily_diff.png')
print('LILY_ATLAS_V3_SAVED')
