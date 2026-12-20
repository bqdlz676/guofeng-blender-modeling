#!/bin/bash
# 第十轮：以第六轮广角双亭构图为底，去船+精修主亭，1080p 分块累积渲染
set -e
cd /home/user/Doubao/chats/38454122521460994/blender-daguanyuan
mkdir -p renders/final10
for i in 0 1; do
  out=renders/f10_m$i
  [ -f "$out/Cam_Lake_linear.npy" ] || python3 -u render_mi_v6.py --cams Cam_Lake --res 1920x1080 --spp 24 --out $out --nosky 1 --depth 0 --seed $((610+i*37)) > $out.log 2>&1
  echo "DONE $out $(tail -n 1 $out.log)"
done
python3 - <<'PY'
import numpy as np
a=np.load('renders/f10_m0/Cam_Lake_linear.npy'); b=np.load('renders/f10_m1/Cam_Lake_linear.npy')
m=((a.astype(np.float64)+b.astype(np.float64))*0.5).astype(np.float32)
np.save('renders/final10/Cam_Lake_linear.npy',m); print('MERGED main',float(m.mean()))
PY
python3 -u render_depth.py --cams Cam_Lake --res 1920x1080 --spp 1 --out renders/final10 > renders/f10_depth_m.log 2>&1
for i in 0 1; do
  out=renders/f10_l$i
  [ -f "$out/Cam_LakeLow_linear.npy" ] || python3 -u render_mi_v6.py --cams Cam_LakeLow --res 1920x1080 --spp 20 --out $out --nosky 1 --depth 0 --seed $((710+i*41)) > $out.log 2>&1
  echo "DONE $out $(tail -n 1 $out.log)"
done
python3 - <<'PY'
import numpy as np
a=np.load('renders/f10_l0/Cam_LakeLow_linear.npy'); b=np.load('renders/f10_l1/Cam_LakeLow_linear.npy')
m=((a.astype(np.float64)+b.astype(np.float64))*0.5).astype(np.float32)
np.save('renders/final10/Cam_LakeLow_linear.npy',m); print('MERGED low',float(m.mean()))
PY
python3 -u render_depth.py --cams Cam_LakeLow --res 1920x1080 --spp 1 --out renders/final10 > renders/f10_depth_l.log 2>&1
cat > /tmp/grade_final10.py <<'PY'
import json, numpy as np
import mi_post, grade_final6 as g
from PIL import Image
meta=json.load(open('mi_export/scene.json'))
for cam in ('Cam_Lake','Cam_LakeLow'):
    lin=np.load('renders/final10/%s_linear.npy'%cam); dep=np.load('renders/final10/%s_depth.npy'%cam)
    out=mi_post.finalize_cinema(lin,dep,meta['cameras'][cam],exposure=g.EXPOSURE,**g.COMMON)
    out=g.sky_grade(out,dep)
    fn='renders/final10/%s_final10.jpg'%cam
    Image.fromarray(out).save(fn,quality=96); print('GRADED',fn,out.shape)
PY
python3 /tmp/grade_final10.py
echo ALL_FINAL10_DONE
