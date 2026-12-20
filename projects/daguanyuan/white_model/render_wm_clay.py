import json, math, time, os, sys
import numpy as np
import mitsuba as mi
mi.set_variant('scalar_rgb')
from PIL import Image
ROOT='/home/user/Doubao/chats/38454122521460994/blender-daguanyuan'; D=ROOT+'/mi_wm_clay'
cams=json.load(open(D+'/cams.json'))['cameras']; cam=cams['Cam_Lake']; W,H=1920,1080; spp=int(sys.argv[1]) if len(sys.argv)>1 else 36
fov=math.degrees(2*math.atan(0.5*cam['sensor_width']/cam['lens']))
clay={'type':'twosided','bsdf':{'type':'diffuse','reflectance':{'type':'rgb','value':[0.62,0.60,0.56]}}}
scene=mi.load_dict({
 'type':'scene',
 'integrator':{'type':'path','max_depth':3},
 'sensor':{'type':'perspective','fov':fov,'fov_axis':'x','near_clip':0.05,'far_clip':800.0,
   'to_world':mi.ScalarTransform4f.look_at(origin=cam['loc'],target=cam['target'],up=[0.0,0.0,1.0]),
   'sampler':{'type':'independent','sample_count':spp},'film':{'type':'hdrfilm','width':W,'height':H,'rfilter':{'type':'box'},'pixel_format':'rgb'}},
 'clay':{'type':'ply','filename':D+'/clay.ply','bsdf':clay,'face_normals':True},
 'env':{'type':'constant','radiance':{'type':'rgb','value':[0.30,0.34,0.42]}},
 'sun_key':{'type':'directional','direction':[-0.52,0.42,-0.74],'irradiance':{'type':'rgb','value':[2.9,2.65,2.25]}},
 'sun_fill':{'type':'directional','direction':[0.48,-0.36,-0.80],'irradiance':{'type':'rgb','value':[0.62,0.70,0.80]}},
})
t0=time.time(); img=np.array(mi.render(scene,spp=spp,seed=4),dtype=np.float32); print('RENDER t=%.1fs'%(time.time()-t0),float(img.mean()))
# tonemap simple filmic
x=np.maximum(img,0)*1.0; x=x/(1+x*0.28); x=np.clip(x,0,1)**(1/2.2)
Image.fromarray((np.clip(x,0,1)*255).astype(np.uint8)).save(ROOT+'/qa/wm/_wm_full_clay.jpg',quality=93)
print('CLAY_FULL_SAVED')
