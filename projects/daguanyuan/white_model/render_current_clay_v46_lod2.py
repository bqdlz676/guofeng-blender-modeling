# -*- coding: utf-8 -*-
"""渲染当前大观园白模导出 PLY（mi_wm_v46），默认相机 Cam_Hero；参数：输出 宽 高 spp [相机名]"""
import json, math, time, os, sys
import numpy as np
import mitsuba as mi
mi.set_variant('scalar_rgb')
from PIL import Image
ROOT='/home/user/Doubao/chats/38454122521460994/blender-daguanyuan'; D=ROOT+'/mi_wm_v46_lod2'
cams=json.load(open(D+'/cams.json'))['cameras']; camname=sys.argv[5] if len(sys.argv)>5 else 'Cam_Hero'
cam=cams[camname]; out=sys.argv[1] if len(sys.argv)>1 else ROOT+'/qa/wm/_wm_v46_hero.jpg'
W=int(sys.argv[2]) if len(sys.argv)>2 else 1280; H=int(sys.argv[3]) if len(sys.argv)>3 else 720
spp=int(sys.argv[4]) if len(sys.argv)>4 else 8
fov=math.degrees(2*math.atan(0.5*cam['sensor_width']/cam['lens']))
clay={'type':'twosided','bsdf':{'type':'diffuse','reflectance':{'type':'rgb','value':[0.68,0.66,0.62]}}}
scene=mi.load_dict({
 'type':'scene',
 'integrator':{'type':'path','max_depth':3},
 'sensor':{'type':'perspective','fov':fov,'fov_axis':'x','near_clip':0.05,'far_clip':800.0,
   'to_world':mi.ScalarTransform4f.look_at(origin=cam['loc'],target=cam['target'],up=([0.0,0.0,1.0] if abs(cam['loc'][0]-cam['target'][0])+abs(cam['loc'][1]-cam['target'][1])>1e-4 else [0.0,1.0,0.0])),
   'sampler':{'type':'independent','sample_count':spp},'film':{'type':'hdrfilm','width':W,'height':H,'rfilter':{'type':'gaussian'},'pixel_format':'rgb'}},
 'clay':{'type':'ply','filename':D+'/clay.ply','bsdf':clay,'face_normals':True},
 'env':{'type':'constant','radiance':{'type':'rgb','value':[0.46,0.50,0.57]}},
 'sun_key':{'type':'directional','direction':[-0.45,0.38,-0.81],'irradiance':{'type':'rgb','value':[3.4,3.15,2.8]}},
 'sun_fill':{'type':'directional','direction':[0.50,-0.35,-0.79],'irradiance':{'type':'rgb','value':[0.7,0.8,0.95]}},
})
t0=time.time(); img=np.array(mi.render(scene,spp=spp,seed=7),dtype=np.float32); print('RENDER',camname,W,H,spp,'t=%.1fs'%(time.time()-t0),float(img.mean()),flush=True)
x=np.maximum(img,0)*1.08; x=x/(1+x*0.28); x=np.clip(x,0,1)**(1/2.2)
lum=(0.2126*x[...,0]+0.7152*x[...,1]+0.0722*x[...,2])[...,None]
x=np.clip(lum+(x-lum)*0.50,0,1)
Image.fromarray((np.clip(x,0,1)*255).astype(np.uint8)).save(out,quality=95)
print('SAVED',out,flush=True)
