# 第六轮贴图定色：从原始 GLB 提取的 sRGB 底色（bk_orig/*.npy）出发，按材质族做低饱和、冷暖校正；
# 古建木瓦压住糖水红，木船转暖木/竹编色，太湖石不比粉墙更白。没有原始 npy 的 tag 保持现值。
from PIL import Image
import numpy as np, glob, os
TAG = {
 'cpav':    dict(gain=1.24, sat=0.40, tint=(0.86, 0.99, 1.08)),
 'boat':    dict(gain=1.12, sat=0.42, tint=(1.06, 0.96, 0.83)),
 'taihu1':  dict(gain=0.48, sat=0.55, tint=(1.00, 0.93, 0.82)),
 'taihu2':  dict(gain=0.48, sat=0.55, tint=(1.00, 0.93, 0.82)),
 'ochouse2':dict(gain=1.20, sat=0.78, tint=(1.00, 0.98, 0.95)),
 'slantern':dict(gain=0.38, sat=0.72, tint=(0.98, 0.94, 0.86)),
}
for f in sorted(glob.glob('mi_export/tex/bk_orig/*.npy')):
    stem = os.path.basename(f)[:-4]; tag = stem.rsplit('_', 1)[0]
    if tag not in TAG: continue
    p = TAG[tag]
    a = np.clip(np.load(f).astype(np.float32), 0, 1)
    a = a * p['gain'] * np.array(p['tint'], np.float32)
    lum = (a * np.array([0.2126, 0.7152, 0.0722], np.float32)).sum(-1, keepdims=True)
    a = np.clip(lum + (a - lum) * p['sat'], 0, 1)
    Image.fromarray((a * 255 + 0.5).astype(np.uint8)).save('mi_export/tex/bk/bk_%s.jpg' % stem, 'JPEG', quality=92)
    print('FINALIZED', stem, 'mean', (a.reshape(-1,3).mean(0)*255).round(0))
