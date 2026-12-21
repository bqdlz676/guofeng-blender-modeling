# -*- coding: utf-8 -*-
"""当前大观园白模（mi_wm_v46_lod2，紧凑 LOD PLY）Mitsuba CPU 白模图；HDRI 柔光+四向补光。参数：输出 宽 高 spp 相机名"""
import json, math, time, os, sys
import numpy as np
import mitsuba as mi
mi.set_variant('scalar_rgb')
from PIL import Image
ROOT='/home/user/Doubao/chats/38454122521460994/blender-daguanyuan'; D=ROOT+'/mi_wm_v46_lod2'
cams=json.load(open(D+'/cams.json'))['cameras']; camname=sys.argv[5] if len(sys.argv)>5 else 'Cand_L3'
cam=cams[camname]; out=sys.argv[1] if len(sys.argv)>1 else ROOT+'/qa/wm/_wm_v47.jpg'
W=int(sys.argv[2]) if len(sys.argv)>2 else 1920; H=int(sys.argv[3]) if len(sys.argv)>3 else 1080
spp=int(sys.argv[4]) if len(sys.argv)>4 else 32
fov=math.degrees(2*math.atan(0.5*cam['sensor_width']/cam['lens']))
HDR='/home/user/Doubao/chats/38454122521460994/blender-daguanyuan/assets_real/hdris/kloppenheim_06_puresky_2k.hdr'
clay={'type':'twosided','bsdf':{'type':'diffuse','reflectance':{'type':'rgb','value':[0.70,0.685,0.655]}}}
scene=mi.load_dict({
 'type':'scene',
 'integrator':{'type':'path','max_depth':3,'hide_emitters':False},
 'sensor':{'type':'perspective','fov':fov,'fov_axis':'x','near_clip':0.05,'far_clip':900.0,
   'to_world':mi.ScalarTransform4f.look_at(origin=cam['loc'],target=cam['target'],up=[0.0,0.0,1.0]),
   'sampler':{'type':'independent','sample_count':spp},'film':{'type':'hdrfilm','width':W,'height':H,'rfilter':{'type':'box'},'pixel_format':'rgb'}},
 'clay':{'type':'ply','filename':D+'/clay.ply','bsdf':clay,'face_normals':True},
 'env':{'type':'envmap','filename':HDR,'scale':0.58},
 'sun_key':{'type':'directional','direction':[0.56,0.30,-0.77],'irradiance':{'type':'rgb','value':[3.15,2.92,2.55]}},
 'sun_fill':{'type':'directional','direction':[-0.52,0.32,-0.79],'irradiance':{'type':'rgb','value':[0.52,0.60,0.72]}},
 'sun_rim':{'type':'directional','direction':[-0.1,-0.58,-0.80],'irradiance':{'type':'rgb','value':[0.22,0.24,0.29]}},
 'sun_front':{'type':'directional','direction':[0.06,0.98,0.16],'irradiance':{'type':'rgb','value':[1.05,1.01,0.95]}},
})
t0=time.time(); img=np.array(mi.render(scene,spp=spp,seed=4),dtype=np.float32); print('RENDER',camname,W,H,spp,'t=%.1fs'%(time.time()-t0),float(img.mean()),flush=True)
x=np.maximum(img,0)*1.0; x=x/(1+x*0.255); x=np.clip(x,0,1)**(1/2.2)
lum=(0.2126*x[...,0]+0.7152*x[...,1]+0.0722*x[...,2])[...,None]
x=np.clip(lum+(x-lum)*0.58,0,1); x=np.clip((x-0.5)*1.06+0.5,0,1)
Image.fromarray((np.clip(x,0,1)*255).astype(np.uint8)).save(out,quality=95)
print('SAVED',out,flush=True)
