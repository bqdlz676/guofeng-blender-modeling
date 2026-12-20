# -*- coding: utf-8 -*-
"""v44 清单39：补齐暖香坞北侧两处真实园路断点（NX_Path_Axis→NX_Path_North，NX_Path_North→FL_Path_Main），
以地形射线落地石板/汀步连接，打通山径与全园主路网。"""
import bpy,bmesh,math,time,sys
from mathutils import Vector
WHITE='/home/user/Doubao/chats/38454122521460994/guofeng-blender-modeling/projects/daguanyuan/white_model'
sys.path.insert(0,WHITE)
from extend_full_garden_details import _boxb,finish,newcol
T0=time.time(); mainroot=bpy.data.collections.get('FullGarden') or bpy.context.scene.collection
clay=bpy.data.materials['ClayGrey']
def clean_col(name):
    def purge(c):
        for ch in list(c.children): purge(ch)
        for o in list(c.all_objects):
            if o.name in bpy.data.objects: bpy.data.objects.remove(o,do_unlink=True)
        if c.name in bpy.data.collections: bpy.data.collections.remove(c)
    c=bpy.data.collections.get(name)
    if c: purge(c)
    return newcol(name,mainroot)
col=clean_col('Meta_PathGapV44')
ter=bpy.data.objects['Terrain_Main']; dg=bpy.context.evaluated_depsgraph_get()
def ground(x,y):
    hit,loc,nor,idx=ter.ray_cast(Vector((x,y,80)),Vector((0,0,-1)),distance=150)
    return loc.z if hit else 0.0
def make_path(name,A,B,width=0.95,slab=0.95,gap=0.22):
    ax,ay=A; bx,by=B; dx=bx-ax; dy=by-ay; L=math.hypot(dx,dy); ang=math.atan2(dy,dx)
    bm=bmesh.new(); n=max(1,int(L/(slab+gap)))
    for i in range(n):
        t=(i+0.5)/n; x=ax+dx*t; y=ay+dy*t; z=ground(x,y)
        _boxb(bm,x,y,z+0.055,slab,width,0.20,ang,0.025)
    ob=finish(bm,col,name)
    return (ob.name,n,len(ob.data.vertices),round(L,2))
s1=make_path('Pv44_Path_NXAxis_North',(-19.35,28.15),(-20.05,34.35),0.95,0.92,0.25)
s2=make_path('Pv44_Path_NXN_Farm',(-20.0,36.60),(-22.05,39.55),0.85,0.82,0.24)
print('V44_OBJS',[s1,s2],flush=True)
bad=0
for o in col.all_objects:
    mats=[m.name for m in o.data.materials if m]; nan=sum(1 for v in o.data.vertices if not(math.isfinite(v.co.x) and math.isfinite(v.co.y) and math.isfinite(v.co.z)))
    bm=bmesh.new(); bm.from_mesh(o.data); bnd=sum(1 for e in bm.edges if e.is_boundary); nm=sum(1 for e in bm.edges if not e.is_manifold and not e.is_boundary); bm.free()
    if mats!=['ClayGrey'] or nan or bnd or nm: bad+=1; print('V44_BAD',o.name,mats,nan,bnd,nm)
print('V44_QA_BAD',bad,flush=True)
bpy.ops.wm.save_mainfile(); print('V44_DONE',round(time.time()-T0,1),flush=True)
