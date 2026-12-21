# -*- coding: utf-8 -*-
"""为 3.9GB 内存环境导出一份渲染 LOD 版当前白模 PLY：建筑/台基/门窗保持原精度，仅对高面数植被与山石按数据块去面，所有对象与布局不变。不保存 .blend。"""
import bpy, os, json, time, shutil
import numpy as np
from mathutils import Vector
ROOT='/home/user/Doubao/chats/38454122521460994/blender-daguanyuan'; OUT=ROOT+'/mi_wm_v46_lod2'; os.makedirs(OUT,exist_ok=True)
t0=time.time()
def lod_ratio(mn, weighted):
    s=mn.lower()
    if 'tree' in s or 'pine' in s or 'willow' in s or 'peach' in s or 'plum' in s or 'begonia' in s or 'maple' in s or 'cypress' in s or 'wutong' in s or 'persimmon' in s or 'apricot' in s:
        return 0.35
    if any(k in s for k in ['boulder','taihu','rock','moss','pebble','shoal']):
        return 0.40
    if any(k in s for k in ['grass','shrub','fern','lily','lotus','reed','bamboo','flower','crop','vine']):
        return 0.45
    return 1.0
# collect groups
from collections import defaultdict
groups=defaultdict(list)
for ob in bpy.data.objects:
    if ob.type=='MESH' and not ob.hide_render: groups[ob.data.name].append(ob)
todo=[]
for mn,obs in groups.items():
    wv=len(bpy.data.meshes[mn].vertices)*len(obs); r=lod_ratio(mn,wv)
    if r<1.0 and wv>=120000: todo.append((wv,mn,len(obs),len(bpy.data.meshes[mn].vertices),r,obs))
todo.sort(reverse=True)
print('LOD_TODO',len(todo),'weighted before',sum(x[0] for x in todo),flush=True)
for i,(wv,mn,nobs,nv,r,obs) in enumerate(todo):
    o=obs[0]; me=o.data
    if me.users>1:
        me2=me.copy(); o.data=me2; me=me2
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
    mod=o.modifiers.new('LOD_DEC','DECIMATE'); mod.decimate_type='COLLAPSE'; mod.ratio=r; mod.use_collapse_triangulate=True
    bpy.ops.object.modifier_apply(modifier=mod.name)
    newme=o.data
    for x in obs[1:]: x.data=newme
    print('LOD %d/%d %-28s ratio=%.2f verts %d -> %d (x%d) t=%.1f'%(i+1,len(todo),mn,r,nv,len(o.data.vertices),nobs,time.time()-t0),flush=True)
print('LOD_DONE t=%.1f'%(time.time()-t0),flush=True)
# export streaming
dg=bpy.context.evaluated_depsgraph_get(); objs=[o for o in bpy.data.objects if o.type=='MESH' and not o.hide_render]
NV=0; NT=0; used=[]
for ob in objs:
    eo=ob.evaluated_get(dg); me=eo.to_mesh()
    if me is not None:
        me.calc_loop_triangles(); nv=len(me.vertices); nt=len(me.loop_triangles)
        if nv and nt:
            tri0=np.empty(nt*3,dtype=np.int32); me.loop_triangles.foreach_get('vertices',tri0)
            NV+=len(np.unique(tri0)); NT+=nt; used.append(ob.name)
        eo.to_mesh_clear()
print('COUNT',len(used),'verts_compact',NV,'tris',NT,'t=%.1f'%(time.time()-t0),flush=True)
vpath=os.path.join(OUT,'_verts.tmp'); fpath=os.path.join(OUT,'_faces.tmp'); path=os.path.join(OUT,'clay.ply')
with open(vpath,'wb') as vf, open(fpath,'wb') as ff:
    base=0; done=0
    for ob in objs:
        eo=ob.evaluated_get(dg); me=eo.to_mesh()
        if me is None: continue
        me.calc_loop_triangles(); nv=len(me.vertices); nt=len(me.loop_triangles)
        if nv==0 or nt==0: eo.to_mesh_clear(); continue
        co=np.empty(nv*3,dtype=np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
        mw=np.array(eo.matrix_world,dtype=np.float32); wv=co@mw[:3,:3].T+mw[:3,3]
        nr=np.empty(nv*3,dtype=np.float32); me.vertices.foreach_get('normal',nr); nr=nr.reshape(-1,3)
        inv=np.linalg.inv(mw[:3,:3]).T; wn=nr@inv.T; ln=np.linalg.norm(wn,axis=1,keepdims=True); wn=wn/np.maximum(ln,1e-8)
        tri=np.empty(nt*3,dtype=np.int32); me.loop_triangles.foreach_get('vertices',tri); tri=tri.reshape(-1,3)
        used=np.unique(tri); remap=np.full(nv,-1,dtype=np.int32); remap[used]=np.arange(len(used),dtype=np.int32); tri2=remap[tri]+base
        wv2=wv[used]; wn2=wn[used]; nv2=len(used)
        vd=np.empty((nv2,6),dtype=np.float32); vd[:,0:3]=wv2; vd[:,3:6]=wn2; vd.tofile(vf)
        fd=np.empty(nt,dtype=[('n','u1'),('a','<i4'),('b','<i4'),('c','<i4')]); fd['n']=3; fd['a']=tri2[:,0]; fd['b']=tri2[:,1]; fd['c']=tri2[:,2]; fd.tofile(ff)
        base+=nv2; done+=1; eo.to_mesh_clear()
with open(path,'wb') as f:
    header=["ply","format binary_little_endian 1.0",f"element vertex {NV}","property float x","property float y","property float z","property float nx","property float ny","property float nz",f"element face {NT}","property list uchar int vertex_indices","end_header",""]
    f.write(('\n'.join(header)).encode('ascii'))
    with open(vpath,'rb') as vf: shutil.copyfileobj(vf,f,16*1024*1024)
    with open(fpath,'rb') as ff: shutil.copyfileobj(ff,f,16*1024*1024)
os.remove(vpath); os.remove(fpath)
print('PLY',path,os.path.getsize(path)//1048576,'MB t=%.1f'%(time.time()-t0),flush=True)
cams={}
for ob in bpy.data.objects:
    if ob.type!='CAMERA': continue
    d=ob.data; loc=ob.matrix_world.translation.copy(); q=ob.matrix_world.to_quaternion()
    cams[ob.name]={'loc':[float(v) for v in loc],'target':[float(v) for v in loc+(q@Vector((0,0,-1)))*10.0],'sensor_width':float(d.sensor_width),'lens':float(d.lens)}
json.dump({'cameras':cams},open(os.path.join(OUT,'cams.json'),'w'),indent=1)
print('CAMS',list(cams.keys()),'EXPORT_DONE t=%.1f'%(time.time()-t0),flush=True)
