#!/bin/bash
set -e
cd /home/user/Doubao/chats/38454122521460994/blender-daguanyuan
export DG_SUN_TO="-0.48,-0.66,0.58"
mkdir -p renders/final9
for cam in Cam_Lake Cam_LakeLow; do
  if [ "$cam" = "Cam_Lake" ]; then tag=m; else tag=l; fi
  for i in 0 1 2 3; do
    out=renders/f9_${tag}${i}
    if [ ! -f "$out/${cam}_linear.npy" ]; then
      python3 -u render_mi.py --cams $cam --res 1920x1080 --spp 24 --out $out --nosky 1 --depth 0 --seed $((911 + i*29 + ${#tag}*5)) > ${out}.log 2>&1
    fi
    echo "DONE $out $(tail -n 1 ${out}.log)"
  done
  python3 - <<PY
import numpy as np
cam='$cam'; tag='$tag'
arrs=[np.load('renders/f9_%s%d/%s_linear.npy'%(tag,i,cam)) for i in range(4)]
m=np.mean(np.stack(arrs,0),0).astype(np.float32)
np.save('renders/final9/%s_linear.npy'%cam, m)
print('MERGED',cam,m.shape,m.mean())
PY
  if [ ! -f "renders/final9/${cam}_depth.npy" ]; then
    python3 -u render_depth.py --cams $cam --res 1920x1080 --spp 1 --out renders/final9 > renders/f9_depth_${tag}.log 2>&1
  fi
  echo "DEPTH_DONE $cam"
done
echo "ALL_RENDER_DONE"
