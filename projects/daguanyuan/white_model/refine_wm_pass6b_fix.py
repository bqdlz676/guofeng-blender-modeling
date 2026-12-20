import bpy, math, random
from mathutils import Vector
ROOT='/home/user/Doubao/chats/38454122521460994/blender-daguanyuan'
ZW=-0.315; rng=random.Random(77)
# 1 raise pads & blossoms above water surface
for o in bpy.data.objects:
    if o.name.startswith('WmWaterLily_Pad_'):
        vz=[v.co.z for v in o.data.vertices]; maxz=max(vz)
        o.location.z=ZW+0.032 - maxz*o.scale.z
        # slightly thinner + varied
        o.scale.z*=0.85
    elif o.name.startswith('WmWaterLily_Blossom_'):
        vz=[v.co.z for v in o.data.vertices]; maxz=max(vz)
        o.scale.x*=1.35; o.scale.y*=1.35; o.scale.z*=1.25
        o.location.z=ZW+0.045 - maxz*o.scale.z
# 2 rebuild islet rocks lower/wider and reposition reeds/ferns
rockA=bpy.data.objects.get('WmRock_RightPeak_A'); rockC=bpy.data.objects.get('WmRock_RightPeak_C')
for o in list(bpy.data.objects):
    if o.name.startswith('WmIslet_Rock_') or o.name.startswith('WmReed'):
        bpy.data.objects.remove(o,do_unlink=True)
def lb(obj):
    vs=[v.co for v in obj.data.vertices]
    return (min(v.z for v in vs),max(v.z for v in vs))
lbA=lb(rockA); lbC=lb(rockC)
def rock_clone(name,src,lbb,pos_xy,scale_xy,height,rz):
    lz=lbb[1]-lbb[0]; sz=height/lz; zloc=pos_xy[2]-lbb[0]*sz
    o=bpy.data.objects.new(name,src.data); bpy.context.scene.collection.objects.link(o)
    o.location=(pos_xy[0],pos_xy[1],zloc); o.scale=(scale_xy,scale_xy,sz); o.rotation_euler=(0,0,rz)
    return o
rocks=[
 ('WmIslet_Rock_0','A',(11.30,9.25,ZW+0.00),2.45,0.62,0.5),
 ('WmIslet_Rock_1','C',(12.05,9.85,ZW+0.00),2.15,0.78,2.2),
 ('WmIslet_Rock_2','C',(10.65,9.75,ZW+0.00),1.85,0.48,4.1),
 ('WmIslet_Rock_3','A',(12.75,10.55,ZW+0.00),1.55,0.42,1.4),
]
for name,typ,pos,sxy,hh,rz in rocks:
    src=rockA if typ=='A' else rockC; lbb=lbA if typ=='A' else lbC
    rock_clone(name,src,lbb,pos,sxy,hh,rz)
grass=bpy.data.objects.get('RealGrass_13') or bpy.data.objects.get('RealGrass_15')
fern=bpy.data.objects.get('RealFern_09') or bpy.data.objects.get('RealFern_14')
def linked_dup(src,name,loc_w,scale,rotz=0.0):
    o=bpy.data.objects.new(name,src.data); bpy.context.scene.collection.objects.link(o)
    o.location=loc_w; o.scale=(scale,scale,scale); o.rotation_euler=(0,0,rotz); return o
if grass:
    for i,(x,y,s,rz) in enumerate([(11.35,9.95,0.85,0.6),(12.25,9.35,0.72,2.6),(10.85,9.55,0.55,4.0),(-17.25,11.15,0.62,1.8),(-16.95,20.85,0.58,4.1),(-15.7,27.0,0.48,3.0)]):
        linked_dup(grass,f'WmReed_{i}',(x,y,ZW if x>0 else 0.05),s,rz)
if fern:
    for i,(x,y,z,s,rz) in enumerate([(12.0,10.15,0.15,0.38,1.2),(11.0,9.85,0.10,0.32,3.5),(-16.7,11.0,0.22,0.36,0.2),(-16.8,20.7,0.25,0.38,2.4)]):
        linked_dup(fern,f'WmReedFern_{i}',(x,y,z),s,rz)
# 3 trees: reveal left xie, fill above hall/wall
t=bpy.data.objects.get('RealTree_island_tree_02_00')
if t: t.location=(-7.5,-4.5,-0.05)
t=bpy.data.objects.get('RealTree_island_tree_02_14')
if t: t.location=(-40.5,37.0,0.2); t.scale=(4.70,4.70,4.70)
t=bpy.data.objects.get('RealTree_island_tree_01_15')
if t: t.location=(-41.5,45.0,0.2); t.scale=(3.40,3.40,3.40)
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/daguanyuan_wm.blend')
print('PASS6B_SAVED')
