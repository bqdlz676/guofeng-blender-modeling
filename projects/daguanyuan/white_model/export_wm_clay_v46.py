# -*- coding: utf-8 -*-
"""流式导出当前大观园白模为二进制 PLY（先写顶点临时块、再写面临时块，最后拼头，避免大数组拼接爆内存且符合 PLY 顶点块/面块分段布局）。"""
import bpy, os, json, time, shutil
import numpy as np
from mathutils import Vector
ROOT='/home/user/Doubao/chats/38454122521460994/blender-daguanyuan'; OUT=ROOT+'/mi_wm_v46'; os.makedirs(OUT,exist_ok=True)
t0=time.time(); dg=bpy.context.evaluated_depsgraph_get()
objs=[ob for ob in bpy.data.objects if ob.type=='MESH' and not ob.hide_render]
NV=0; NT=0; used=[]
for ob in objs:
    eo=ob.evaluated_get(dg); me=eo.to_mesh()
    if me is not None:
        me.calc_loop_triangles(); nv=len(me.vertices); nt=len(me.loop_triangles)
        if nv and nt: NV+=nv; NT+=nt; used.append(ob.name)
        eo.to_mesh_clear()
print('COUNT',len(used),'verts',NV,'tris',NT,'t=%.1f'%(time.time()-t0),flush=True)
vpath=os.path.join(OUT,'_verts.tmp'); fpath=os.path.join(OUT,'_faces.tmp'); path=os.path.join(OUT,'clay.ply')
bad=0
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
        if not np.isfinite(wv).all() or not np.isfinite(wn).all():
            bad+=1; wv=np.nan_to_num(wv,nan=0.0,posinf=0.0,neginf=0.0); wn=np.nan_to_num(wn,nan=0.0,posinf=0.0,neginf=0.0)
            print('NANFIX',ob.name,'bad objects so far',bad,flush=True)
        vd=np.empty((nv,6),dtype=np.float32); vd[:,0:3]=wv; vd[:,3:6]=wn; vd.tofile(vf)
        tri=np.empty(nt*3,dtype=np.int32); me.loop_triangles.foreach_get('vertices',tri); tri=tri.reshape(-1,3).astype(np.int32)+base
        fd=np.empty(nt,dtype=[('n','u1'),('a','<i4'),('b','<i4'),('c','<i4')]); fd['n']=3; fd['a']=tri[:,0]; fd['b']=tri[:,1]; fd['c']=tri[:,2]; fd.tofile(ff)
        base+=nv; done+=1; eo.to_mesh_clear()
        if done%600==0: print('EXPORT',done,'/',len(used),'t=%.1f'%(time.time()-t0),flush=True)
print('BAD_OBJS',bad,flush=True)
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
