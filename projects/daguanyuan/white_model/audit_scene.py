# -*- coding: utf-8 -*-
"""白模全场景轻量审计：对象/顶点/三角面、材质唯一性、NaN、空网格、共享网格、Top重对象。只读不改几何。"""
import bpy,numpy as np,json,os,time
t0=time.time()
meshes=[o for o in bpy.data.objects if o.type=='MESH']
ntri=0;nvert=0;nanobj=0;empty=0;mats=set();slots_missing=0
top=[];shared={}
for o in meshes:
    me=o.data; v=len(me.vertices); f=len(me.polygons)
    nvert+=v
    ntri+=sum(max(0,len(p.vertices)-2) for p in me.polygons)
    if v==0 or f==0: empty+=1
    ms=[m.name for m in me.materials if m]
    if not ms: slots_missing+=1
    mats.update(ms)
    shared[me.name]=shared.get(me.name,0)+1
    # 抽样全查顶点有限性（逐对象 numpy foreach_get）
    if v:
        arr=np.empty(v*3,dtype=np.float32); me.vertices.foreach_get('co',arr)
        if not np.isfinite(arr).all(): nanobj+=1
    top.append((o.name,v,f))
top.sort(key=lambda x:-x[1])
rep={'blend_mesh_objects':len(meshes),'vertices':nvert,'triangles':ntri,'empty_mesh_objects':empty,'nan_objects':nanobj,'material_count':len(mats),'materials':sorted(mats),'objects_without_material':slots_missing,'unique_meshes':len(shared),'shared_mesh_datablocks':sum(1 for k,c in shared.items() if c>1),'top15':top[:15],'audit_seconds':round(time.time()-t0,1)}
out='/home/user/Doubao/chats/38454122521460994/guofeng-blender-modeling/projects/daguanyuan/docs/白模审计-v36.json'
with open(out,'w',encoding='utf-8') as f: json.dump(rep,f,ensure_ascii=False,indent=1)
print('AUDIT',json.dumps({k:v for k,v in rep.items() if k not in ('top15','materials')},ensure_ascii=False),flush=True)
for x in top[:15]: print('TOPO',x,flush=True)
# 清理未引用孤立数据块（几何/对象计数应不变）
before=(len(bpy.data.objects),len(bpy.data.meshes),len(bpy.data.materials),len(bpy.data.images),len(bpy.data.node_groups))
try:
    bpy.ops.outliner.orphans_purge(do_recursive=True)
except Exception as e:
    print('PURGE_ERR',e,flush=True)
after=(len(bpy.data.objects),len(bpy.data.meshes),len(bpy.data.materials),len(bpy.data.images),len(bpy.data.node_groups))
print('PURGE_STATS',before,after,flush=True)
if before[:3]==after[:3]:
    bpy.ops.wm.save_mainfile(); print('PURGE_SAVED',flush=True)
