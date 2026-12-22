import bpy, bmesh, numpy as np
from mathutils import Vector
CLAY=bpy.data.materials.get('ClayGrey'); SC=bpy.context.scene
def bb(o):
    p=[o.matrix_world@Vector(c) for c in o.bound_box]
    return np.array([min(q[i] for q in p) for i in range(3)]), np.array([max(q[i] for q in p) for i in range(3)])
src=bpy.data.objects['民居·厢房_jiangnan_622_Queti']; beams=bpy.data.objects['民居·厢房_jiangnan_81_Beams']
s_mn,s_mx=bb(src); b_mn,b_mx=bb(beams)
me0=src.data; M=np.array(src.matrix_world)
X=np.empty(len(me0.vertices)*3,dtype=np.float32); me0.vertices.foreach_get('co',X); X=X.reshape(-1,3).astype(np.float64)@M[:3,:3].T+M[:3,3]
sc=(s_mn+s_mx)/2
# rotate 90deg, map template xspan(3.28)->target yspan(3.75), template yspan(1.71)->target xspan(2.78)
tx_span=(s_mx[1]-s_mn[1]); ty_span=(s_mx[0]-s_mn[0])
tgt_x0=b_mn[0]-0.12; tgt_x1=b_mx[0]+0.12; tgt_y0=b_mn[1]-0.10; tgt_y1=b_mx[1]+0.10
tgt_cx=(tgt_x0+tgt_x1)/2; tgt_cy=(tgt_y0+tgt_y1)/2
sx=(tgt_x1-tgt_x0)/tx_span; sy=(tgt_y1-tgt_y0)/ty_span
W=np.empty_like(X)
W[:,0]=tgt_cx-(X[:,1]-sc[1])*sx
W[:,1]=tgt_cy+(X[:,0]-sc[0])*sy
ztop=8.54-(s_mx[2]-s_mn[2]); W[:,2]=X[:,2]-(sc[2])+(ztop+ (s_mx[2]-s_mn[2])/2)
# simpler z map: template z min -> 8.24, max -> 8.54
W[:,2]=8.24+(X[:,2]-s_mn[2])
ls=np.empty(len(me0.polygons),dtype=np.int32); lt=np.empty(len(me0.polygons),dtype=np.int32); lv=np.empty(len(me0.loops),dtype=np.int32)
me0.polygons.foreach_get('loop_start',ls); me0.polygons.foreach_get('loop_total',lt); me0.loops.foreach_get('vertex_index',lv)
faces=[tuple(int(lv[ls[i]+k]) for k in range(lt[i])) for i in range(len(ls))]
nm='民居·厢房_jiangnan_81_Queti'
if bpy.data.objects.get(nm) is None:
    me=bpy.data.meshes.new(nm+'_mesh'); me.from_pydata([tuple(p) for p in W],[],faces); me.validate(); me.update()
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces)); bm.to_mesh(me); bm.free()
    if CLAY: me.materials.append(CLAY)
    ob=bpy.data.objects.new(nm,me); src.users_collection[0].objects.link(ob)
    uv=me.uv_layers.new(name='UVMap')
    for poly in me.polygons:
        n=poly.normal; ax=max(range(3),key=lambda i:abs(n[i]))
        for li in poly.loop_indices:
            co=me.vertices[me.loops[li].vertex_index].co
            uv.data[li].uv=((co.y*.5,co.z*.5) if ax==0 else (co.x*.5,co.z*.5) if ax==1 else (co.x*.5,co.y*.5))
    vg=ob.vertex_groups.new(name='WM_All'); vg.add(list(range(len(me.vertices))),1.0,'REPLACE')
    ob['wm_v99']='c02_queti81_cloned_from_622'; ob['wm_material_slot']='ClayGrey'; ob['wm_lod']=1.0; ob['wm_gen']='v99'
    print('Q81_BUILT',len(W),len(faces))
else: print('Q81_EXISTS')
bpy.ops.wm.save_mainfile()
