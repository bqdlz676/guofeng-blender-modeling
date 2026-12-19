# 为 Poly Haven 的 JS 黑底叶片/草丛图集生成 RGBA 透明裁切素材：
# 以最大通道亮度提 alpha，用距离变换把最近叶色扩散进黑底边缘，避免双线性过滤出黑边。
import os, numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt
TEX = 'mi_export/tex/real'
names = ['island_tree_01_leaves_diff_lit', 'island_tree_02_leaves_diff_lit', 'island_tree_03_leaves_diff_lit',
         'tree_small_02_leaves_diff_lit', 'grass_medium_01_diff_lit', 'grass_medium_02_diff_lit']
for nm in names:
    im = np.asarray(Image.open(os.path.join(TEX, nm + '.jpg')).convert('RGB')).astype(np.float32)
    lum = im.max(2)
    alpha = np.clip((lum - 6.0) / 34.0, 0.0, 1.0)
    solid = lum >= 26.0
    # 把最近的实心叶色向黑底扩散 16px，消除透明边缘的黑晕
    dist, idx = distance_transform_edt(~solid, return_indices=True)
    fill = im[idx[0], idx[1]]
    out = np.where((lum < 26.0)[..., None] & (dist[..., None] < 16.0), fill, im)
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(os.path.join(TEX, nm.replace('_diff_lit', '_cut.png')))
    Image.fromarray((alpha * 255).astype(np.uint8), 'L').save(os.path.join(TEX, nm.replace('_diff_lit', '_alpha.png')))
    print('CUTOUT', nm, 'alpha_mean', round(float(alpha.mean()), 3))
