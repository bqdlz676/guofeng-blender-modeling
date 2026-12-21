import bpy, bmesh, numpy as np
from mathutils import Vector
bpy.context.view_layer.update()

# ---- surface tests (stairs + high/low terrace slabs + landing) ----
stair_boxes=[]
for o in bpy.data.objects:
    if o.type=='MESH' and o.name.startswith('Stair_'):
        bb=[o.matrix_world @ Vector(c) for c in o.bound_box]
        stair_boxes.append((min(v.x for v in bb),max(v.x for v in bb),min(v.y for v in bb),max(v.y for v in bb),max(v.z for v in bb)))
def stair_top(x,y):
    if -5.8<=x<=5.8 and -15.22<=y<=-11.95: return 0.30
    if -6.0<=x<=6.0 and -12.10<=y<=-8.12:
        zs=[zb for (a,b,c,d,zb) in stair_boxes if a-0.15<=x<=b+0.15 and c-0.06<=y<=d+0.06]
        if zs: return max(zs)-0.015
        if y>-8.2: return 1.90
        return 0.44 + max(0.0,(-12.04-y))*0.421
    if -8.3<=y<=-7.80 and -6.2<=x<=6.2: return 1.90
    return None
def should_prune(x,y,z):
    if -12.66<=x<=12.66 and -8.05<=y<=-4.80 and z>1.86: return True
    if -7.65<=y<=-6.45 and z>1.125 and (-29.0<=x<=-13.0 or 13.0<=x<=29.0): return True
    t=stair_top(x,y)
    return t is not None and z>t
PREF=('BankPlant','RockPlant','RockfootPlant','ShorePlant','ShoreBankShrub','SkyPlant','Grass','Fern','Weed','Vine','Ivy','Hosta','Lily','ShoreGrass','ShrubPatch','ChrysCluster')
SKIP=('V85_Penjing','StonePlanter','Boundary_','Fence','Wall','FlowerLattice','Tree','Willow')
targets=[]
for o in bpy.data.objects:
    if o.type!='MESH': continue
    n=o.name
    if any(k in n for k in SKIP): continue
    if not any(k in n for k in PREF): continue
    targets.append(o)
print('SCAN_TARGETS',len(targets))
hits=[]
for o in targets:
    mw=o.matrix_world
    R=np.array([[mw[i][j] for j in range(3)] for i in range(3)], dtype=np.float64)
    t=np.array([mw[0][3],mw[1][3],mw[2][3]], dtype=np.float64)
    me=o.data; n=len(me.vertices)
    if n==0: continue
    co=np.empty(n*3, dtype=np.float32); me.vertices.foreach_get('co', co); co=co.reshape(-1,3).astype(np.float64)
    w=co @ R.T + t
    # bbox quick reject on world coords
    if w[:,0].max()<-29.2 or w[:,0].min()>29.2 or w[:,1].max()<-15.3 or w[:,1].min()>-4.7: continue
    mask=np.zeros(n,dtype=bool)
    # high terrace box
    mask |= (w[:,0]>=-12.66)&(w[:,0]<=12.66)&(w[:,1]>=-8.05)&(w[:,1]<=-4.80)&(w[:,2]>1.86)
    # low terrace strips
    mask |= ((w[:,0]>=-29.0)&(w[:,0]<=-13.0)|(w[:,0]>=13.0)&(w[:,0]<=29.0))&(w[:,1]>=-7.65)&(w[:,1]<=-6.45)&(w[:,2]>1.125)
    # stair/landing region (vectorized subset)
    sel=(w[:,0]>=-6.0)&(w[:,0]<=6.0)&(w[:,1]>=-15.22)&(w[:,1]<=-7.80)
    idx=np.nonzero(sel)[0]
    for i in idx:
        tz=stair_top(w[i,0],w[i,1])
        if tz is not None and w[i,2]>tz+0.02:
            mask[i]=True
    cnt=int(mask.sum())
    if cnt: hits.append((o.name,cnt,n))
print('HITS',len(hits))
for h in hits: print('  HIT',h)
# ---- prune only hit objects ----
for name,cnt,n in hits:
    o=bpy.data.objects[name]
    if o.data.users>1:
        o.data=o.data.copy()
    me=o.data; mw=o.matrix_world
    bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    kill=[]
    for v in bm.verts:
        w=mw @ v.co
        if should_prune(w.x,w.y,w.z): kill.append(v)
    if kill:
        bmesh.ops.delete(bm, geom=kill, context='VERTS')
        bm.to_mesh(me); me.update()
        print('  PRUNED',name,len(kill),'-> verts',len(me.vertices))
    bm.free(); bpy.context.view_layer.update()
# ---- save + frame hi ----
bpy.ops.wm.save_mainfile()
import math
from mathutils import Euler
area=next(a for a in bpy.context.screen.areas if a.type=='VIEW_3D'); sp=area.spaces.active; rv=sp.region_3d
sp.shading.type='SOLID'; sp.shading.light='STUDIO'; sp.shading.show_cavity=True
rv.view_perspective='PERSP'; rv.view_location=(0,-6.2,1.9); rv.view_distance=11.5
rv.view_rotation=Euler((math.radians(56),0,0),'XYZ').to_quaternion()
for o in bpy.context.view_layer.objects: o.select_set(False)
bpy.context.view_layer.objects.active=None
area.tag_redraw()
print('V85D_TARGETED_DONE')
