import bpy, math, time, os, sys
from mathutils import Vector
sc=bpy.context.scene
outdir='/home/user/Doubao/chats/38454122521460994/out_wm/render_v99k_mat/'
os.makedirs(outdir,exist_ok=True)
w=sc.world or bpy.data.worlds.new('MatWorld'); sc.world=w; w.use_nodes=True
bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND')
bg.inputs['Color'].default_value=(0.50,0.62,0.80,1); bg.inputs['Strength'].default_value=0.85
for o in list(sc.objects):
    if o.type=='LIGHT': bpy.data.objects.remove(o,do_unlink=True)
def sun(name,rot,energy,color,angle):
    d=bpy.data.lights.new(name,'SUN'); d.energy=energy; d.color=color; d.angle=angle
    o=bpy.data.objects.new(name,d); sc.collection.objects.link(o); o.rotation_euler=rot
sun('RM_Key',(math.radians(50),0,math.radians(-35)),3.4,(1.0,0.94,0.84),0.08)
sun('RM_Fill',(math.radians(62),0,math.radians(135)),0.75,(0.78,0.86,1.0),0.4)
co=bpy.data.objects.get('Cam_Render_Overview')
if not co:
    cd=bpy.data.cameras.new('Cam_Render_Overview'); cd.lens=32; co=bpy.data.objects.new('Cam_Render_Overview',cd); sc.collection.objects.link(co)
    co.location=(0.0,-136.0,94.0); tgt=Vector((0.0,1.0,4.0)); co.rotation_euler=(tgt-co.location).to_track_quat('-Z','Y').to_euler()
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.use_denoising=True
sc.cycles.max_bounces=4; sc.cycles.diffuse_bounces=2; sc.cycles.glossy_bounces=2; sc.cycles.transmission_bounces=0; sc.cycles.volume_bounces=0
sc.render.use_persistent_data=True; sc.render.image_settings.file_format='PNG'
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=0.0
cams={o.name:o for o in sc.objects if o.type=='CAMERA'}
views=[
 ('00_全园鸟瞰','RENDOBJ',(1600,900),20),
 ('01_入口牌坊','Cam_Hero',(1280,720),12),
 ('02_牌坊正景','Cam_01',(1280,720),12),
 ('03_大观楼仰视','Cam_Render_Tower',(1280,720),12),
 ('04_怡红院','Cam_03',(1280,720),12),
 ('05_潇湘馆','Cam_04',(1280,720),12),
 ('06_蘅芜苑','Cam_05',(1280,720),12),
 ('07_稻香村','Cam_Render_Daoxiang',(1280,720),12),
 ('08_藕香榭','Cam_07',(1280,720),12),
 ('09_秋爽斋','Cam_08',(1280,720),12),
 ('10_栊翠庵','Cam_09',(1280,720),12),
 ('11_凸碧山庄','Cam_10',(1280,720),12),
 ('12_凹晶溪馆','Cam_11',(1280,720),12),
 ('13_芦雪广','Cam_Render_LuXue',(1280,720),12),
 ('14_暖香坞','Cam_13',(1280,720),12),
 ('15_沁芳亭','Cam_14',(1280,720),12),
 ('16_紫菱洲','Cam_15',(1280,720),12),
]
sel=os.environ.get('MAT_VIEWS','')
if sel:
    idxs=set(int(x) for x in sel.split(','))
    views=[v for i,v in enumerate(views) if i in idxs]
for label,key,res,spp in views:
    if key=='RENDOBJ': sc.camera=co
    else:
        c=next((o for n,o in cams.items() if n.startswith(key+'_') or n==key),None)
        if c is None: print('MISSING',label,flush=True); continue
        sc.camera=c
    sc.render.resolution_x,sc.render.resolution_y=res; sc.cycles.samples=spp
    sc.render.filepath=outdir+label+'.png'
    print('RENDER_START',label,flush=True); t=time.time(); bpy.ops.render.render(write_still=True); print('RENDER_DONE',label,round(time.time()-t,1),flush=True)
print('ALL_DONE',flush=True)
