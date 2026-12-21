# -*- coding: utf-8 -*-
"""用 Mitsuba 3 CPU 渲染大观园全园白模（ClayGrey 单材质），参数：相机名 输出路径 宽 高 spp"""
import json, math, time, os, sys, resource
import numpy as np
import mitsuba as mi
mi.set_variant('scalar_rgb')
from PIL import Image
ROOT='/home/user/Doubao/chats/38454122521460994/blender-daguanyuan'; D=ROOT+'/mi_wm_clay'
cams=json.load(open(D+'/cams.json'))['cameras']; camname=sys.argv[1] if len(sys.argv)>1 else 'Cam_Lake'
cam=cams[camname]; out=sys.argv[2] if len(sys.argv)>2 else ROOT+'/qa/wm/_wm_v46_%s.jpg'%camname
W=int(sys.argv[3]) if len(sys.argv)>3 else 1280; H=int(sys.argv[4]) if len(sys.argv)>4 else 720
spp=int(sys.argv[5]) if len(sys.argv)>5 else 16
fov=math.degrees(2*math.atan(0.5*cam['sensor_width']/cam['lens']))
clay={'type':'twosided','bsdf':{'type':'diffuse','reflectance':{'type':'rgb','value':[0.66,0.64,0.60]}}}
scene=mi.load_dict({
 'type':'scene',
 'integrator':{'type':'path','max_depth':3},
 'sensor':{'type':'perspective','fov':fov,'fov_axis':'x','near_clip':0.05,'far_clip':800.0,
   'to_world':mi.ScalarTransform4f.look_at(origin=cam['loc'],target=cam['target'],up=[0.0,0.0,1.0]),
   'sampler':{'type':'independent','sample_count':spp},'film':{'type':'hdrfilm','width':W,'height':H,'rfilter':{'type':'gaussian'},'pixel_format':'rgb'}},
 'clay':{'type':'ply','filename':D+'/clay.ply','bsdf':clay,'face_normals':True},
 'env':{'type':'constant','radiance':{'type':'rgb','value':[0.38,0.41,0.47]}},
 'sun_key':{'type':'directional','direction':[-0.52,0.42,-0.74],'irradiance':{'type':'rgb','value':[2.9,2.65,2.25]}},
 'sun_fill':{'type':'directional','direction':[0.48,-0.36,-0.80],'irradiance':{'type':'rgb','value':[0.62,0.70,0.80]}},
})
t0=time.time(); img=np.array(mi.render(scene,spp=spp,seed=7),dtype=np.float32); print('RENDER',camname,W,H,spp,'t=%.1fs'%(time.time()-t0),float(img.mean()),flush=True)
x=np.maximum(img,0)*1.05; x=x/(1+x*0.30); x=np.clip(x,0,1)**(1/2.2)
lum=(0.2126*x[...,0]+0.7152*x[...,1]+0.0722*x[...,2])[...,None]
x=np.clip(lum+(x-lum)*0.55,0,1)
Image.fromarray((np.clip(x,0,1)*255).astype(np.uint8)).save(out,quality=95)
print('SAVED',out,flush=True); print('MAXRSS_MB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,flush=True)
