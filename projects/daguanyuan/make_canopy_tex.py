# 从木船原始底色贴图生成乌篷竹篾与竹骨两种贴图，并写 assets_proc/bk_canopy.json 供 render_mi.py 动态注册。
# 用法: python3 make_canopy_tex.py  （需先跑 extract_bk_orig.py 得到 mi_export/tex/bk_orig/boat_*.npy）
from PIL import Image
import numpy as np, os, json
D='mi_export/tex/bk_orig'; T='mi_export/tex/bk'
a=np.clip(np.load(os.path.join(D,'boat_0.npy')).astype(np.float32),0,1)
out=np.clip(a*np.array([0.74,0.57,0.39],np.float32),0,1)       # 深褐竹篾：压住逆光下的棕色纸板感
Image.fromarray((out*255+0.5).astype(np.uint8)).save(os.path.join(T,'bk_canopy.jpg'),'JPEG',quality=94)
b=np.clip(np.load(os.path.join(D,'boat_1.npy')).astype(np.float32),0,1)
out2=np.clip(b*np.array([0.62,0.50,0.35],np.float32),0,1)      # 竹骨与篷同色系，只略浅一点
Image.fromarray((out2*255+0.5).astype(np.uint8)).save(os.path.join(T,'bk_canopy_rib.jpg'),'JPEG',quality=94)
os.makedirs('assets_proc',exist_ok=True)
json.dump({'tag':'canopy','tris_src':0,'tris':0,'mats':{'bk_canopy_0':'bk/bk_canopy.jpg','bk_canopy_1':'bk/bk_canopy_rib.jpg'}}, open('assets_proc/bk_canopy.json','w'), ensure_ascii=False, indent=1)
print('CANOPY_TEX_DONE', (out.reshape(-1,3).mean(0)*255).round(0), (out2.reshape(-1,3).mean(0)*255).round(0))
