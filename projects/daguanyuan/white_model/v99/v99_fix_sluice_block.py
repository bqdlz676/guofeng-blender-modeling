# v99 hotfix: QinfangSluice_Gates/Steps were sitting on the causeway deck and blocking the road.
# Compress sluice gates below bridge deck (top z <= 0.36 < deck 0.39) and remove steps that stood above deck.
import bpy, numpy as np
from mathutils import Vector
g=bpy.data.objects.get('QinfangSluice_Gates')
if g:
    me=g.data; M=np.array(g.matrix_world); Mi=np.linalg.inv(M)
    n=len(me.vertices); co=np.empty(n*3,dtype=np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3).astype(np.float64)
    W=co@M[:3,:3].T+M[:3,3]
    zmin=W[:,2].min(); zmax=W[:,2].max(); target_max=0.36
    W[:,2]=zmin+(W[:,2]-zmin)*((target_max-zmin)/(zmax-zmin))
    N=W@Mi[:3,:3].T+Mi[:3,3]; me.vertices.foreach_set('co',N.astype(np.float32).ravel()); me.update()
    g['wm_v99']='sluice_gates_compressed_below_deck_for_clear_causeway'
    g['wm_orig_zmax']=float(zmax); g['wm_orig_zmin']=float(zmin)
    print('SLUICE_FIXED',g.name,'z',round(zmin,2),'->',round(target_max,2))
s=bpy.data.objects.get('QinfangSluice_Steps')
if s:
    me=s.data; bpy.data.objects.remove(s,do_unlink=True)
    if me.users==0: bpy.data.meshes.remove(me)
    print('SLUICE_STEPS_REMOVED')
bpy.ops.wm.save_mainfile()
# report any remaining object intersecting walkable causeway corridor
print('CORRIDOR_CHECK')
for o in bpy.context.scene.objects:
    if o.type!='MESH' or o.name.startswith('WM88_Causeway') or 'Lotus' in o.name or 'Shore' in o.name or 'Bank' in o.name or 'Rock' in o.name or 'Terrain' in o.name: continue
    p=[o.matrix_world@Vector(c) for c in o.bound_box]
    mn=[min(q[i] for q in p) for i in range(3)]; mx=[max(q[i] for q in p) for i in range(3)]
    if mx[0]>-3.3 and mn[0]<3.3 and mx[1]>-46.3 and mn[1]<-25.3 and mx[2]>0.52 and mn[2]<2.3:
        print('CORRIDOR_OBJ',o.name,'bb',[round(x,2) for x in mn],[round(x,2) for x in mx])
