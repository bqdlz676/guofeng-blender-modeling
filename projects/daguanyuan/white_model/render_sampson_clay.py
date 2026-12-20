import json, math, time, os, sys
import numpy as np
import mitsuba as mi
mi.set_variant('scalar_rgb')
from PIL import Image
ROOT='/home/user/Doubao/chats/38454122521460994/blender-daguanyuan'; D=ROOT+'/mi_wm_sampson'
cams=json.load(open(D+'/cams.json'))['cameras']; cam=cams.get(sys.argv[3] if len(sys.argv)>3 else 'Cam_Hero')
W=int(sys.argv[4]) if len(sys.argv)>4 else 1600; H=int(sys.argv[5]) if len(sys.argv)>5 else 900
spp=int(sys.argv[1]) if len(sys.argv)>1 else 24
out=(sys.argv[2] if len(sys.argv)>2 else ROOT+'/qa/wm/_wm_sampson_preview.jpg')
fov=math.degrees(2*math.atan(0.5*cam['sensor_width']/cam['lens']))
clay={'type':'twosided','bsdf':{'type':'diffuse','reflectance':{'type':'rgb','value':[0.70,0.685,0.655]}}}
clay_win={'type':'twosided','bsdf':{'type':'diffuse','reflectance':{'type':'rgb','value':[0.88,0.865,0.835]}}}
water_bsdf={'type':'twosided','bsdf':{'type':'roughplastic','distribution':'ggx','alpha':0.012,'int_ior':1.333,
    'diffuse_reflectance':{'type':'rgb','value':[0.075,0.095,0.115]},'specular_reflectance':{'type':'rgb','value':[0.88,0.90,0.92]}}}
scene=mi.load_dict({
 'type':'scene',
 'integrator':{'type':'path','max_depth':3,'hide_emitters':False},
 'sensor':{'type':'perspective','fov':fov,'fov_axis':'x','near_clip':0.05,'far_clip':900.0,
   'to_world':mi.ScalarTransform4f.look_at(origin=cam['loc'],target=cam['target'],up=[0.0,0.0,1.0]),
   'sampler':{'type':'independent','sample_count':spp},'film':{'type':'hdrfilm','width':W,'height':H,'rfilter':{'type':'box'},'pixel_format':'rgb'}},
 'clay':{'type':'ply','filename':D+'/clay.ply','bsdf':clay,'face_normals':True},
 'windows':{'type':'ply','filename':D+'/windows.ply','bsdf':clay_win,'face_normals':True},
 'water':{'type':'ply','filename':D+'/water.ply','bsdf':water_bsdf,'face_normals':False},
 'env':{'type':'envmap','filename':ROOT+'/assets_real/hdris/kloppenheim_06_puresky_2k.hdr','scale':0.58},
 'sun_key':{'type':'directional','direction':[0.56,0.30,-0.77],'irradiance':{'type':'rgb','value':[3.15,2.92,2.55]}},
 'sun_fill':{'type':'directional','direction':[-0.52,0.32,-0.79],'irradiance':{'type':'rgb','value':[0.52,0.60,0.72]}},
 'sun_rim':{'type':'directional','direction':[-0.1,-0.58,-0.80],'irradiance':{'type':'rgb','value':[0.22,0.24,0.29]}},
 'sun_front':{'type':'directional','direction':[0.06,0.98,0.16],'irradiance':{'type':'rgb','value':[1.05,1.01,0.95]}},
})
t0=time.time(); img=np.array(mi.render(scene,spp=spp,seed=4),dtype=np.float32); print('RENDER t=%.1fs'%(time.time()-t0),float(img.mean()))
x=np.maximum(img,0)*1.0; x=x/(1+x*0.255); x=np.clip(x,0,1)**(1/2.2)
# neutral clay grade: gently desaturate the sky/HDRI so the sheet reads as white-model study
lum=(0.2126*x[...,0]+0.7152*x[...,1]+0.0722*x[...,2])[...,None]
x=np.clip(lum+(x-lum)*0.58,0,1)
x=np.clip((x-0.5)*1.06+0.5,0,1)
Image.fromarray((np.clip(x,0,1)*255).astype(np.uint8)).save(out,quality=94)
print('SAVED',out)