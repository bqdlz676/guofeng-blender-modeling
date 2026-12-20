import bpy
from mathutils import Vector, Matrix
ROOT='/home/user/Doubao/chats/38454122521460994/blender-daguanyuan'; BLEND=ROOT+'/daguanyuan_wm.blend'
bpy.ops.wm.open_mainfile(filepath=BLEND); sc=bpy.context.scene; coll=sc.collection
M=lambda n: bpy.data.materials.get(n)
# --- move right-side foreground trees out of the house sightline (keep as garden for other views) ---
moves={'RealTree_island_tree_01_03':(2.0,22.0),'RealTree_island_tree_02_02':(1.0,25.0),'RealTree_tree_small_02_22':(0.0,20.0),'RealTree_island_tree_02_19':(0.0,22.0),'RealTree_island_tree_01_18':(0.0,10.0),'RealTree_island_tree_02_20':(0.0,15.0)}
for n,(dx,dy) in moves.items():
    o=bpy.data.objects.get(n)
    if o: o.location.x+=dx; o.location.y+=dy
# --- place house at clear right-center water pavilion position, facing camera ---
hs=[o for o in bpy.data.objects if o.name.startswith('WmHouse2_')]
mn=Vector((1e9,)*3); mx=Vector((-1e9,)*3)
for o in hs:
    for v in o.bound_box:
        w=o.matrix_world@Vector(v)
        for i in range(3): mn[i]=min(mn[i],w[i]); mx[i]=max(mx[i],w[i])
c=(mn+mx)/2
T=Vector((-24.5,38.6,c.z))
Mh=Matrix.Translation(T-c) @ Matrix.Translation(c) @ Matrix.Rotation(-0.10,4,'Z') @ Matrix.Translation(-c)
for o in hs: o.matrix_world=Mh @ o.matrix_world
# recompute new bbox for foundation
mn=Vector((1e9,)*3); mx=Vector((-1e9,)*3)
for o in hs:
    for v in o.bound_box:
        w=o.matrix_world@Vector(v)
        for i in range(3): mn[i]=min(mn[i],w[i]); mx[i]=max(mx[i],w[i])
print('house bbox',tuple(round(v,1) for v in mn),tuple(round(v,1) for v in mx))
# --- stone foundation under hall (piers & plinth) so it sits in water like a water pavilion ---
def add_box(name,cx,cy,cz,sx,sy,sz,mat,bevel=0.03):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(cx,cy,cz)); o=bpy.context.object; o.name=name; o.scale=(sx,sy,sz); bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(M(mat)); md=o.modifiers.new('bv','BEVEL'); md.width=bevel; md.segments=2; md.limit_method='ANGLE'; md.angle_limit=0.7; bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier=md.name); return o
cxh=(mn.x+mx.x)/2; cyh=(mn.y+mx.y)/2; wx=(mx.x-mn.x); wy=(mx.y-mn.y)
add_box('WmHouse2_Foundation',cxh,cyh,-0.58,wx*0.86,wy*0.86,1.0,'stone_wall',0.04)
add_box('WmHouse2_FoundationCap',cxh,cyh,-0.045,wx*0.90,wy*0.90,0.13,'stone_base',0.03)
# stone steps down to water from front (+X? front towards camera along rot dir) simple landing slabs on camera side
add_box('WmHouse2_WaterLanding',cxh+wx*0.38,cyh-wy*0.16,-0.36,2.0,3.2,0.34,'stone_base',0.04)
add_box('WmHouse2_WaterStep',cxh+wx*0.38+1.2,cyh-wy*0.16,-0.50,0.9,2.6,0.22,'stone_base',0.03)
bpy.ops.wm.save_as_mainfile(filepath=BLEND, compress=True); print('WM_PASS3_DONE')
