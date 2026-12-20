import bpy, os, json, time, sys
import numpy as np
from mathutils import Vector
ROOT='/home/user/Doubao/chats/38454122521460994/blender-daguanyuan'; OUT=ROOT+'/mi_wm_sampson'; os.makedirs(OUT,exist_ok=True)
t0=time.time(); dg=bpy.context.evaluated_depsgraph_get()
def collect(objs):
    V=[];N=[];F=[]; base=0; ninfo=[]
    for ob in objs:
        if ob.type!='MESH' or ob.hide_render or ob.users_collection==(): continue
        eo=ob.evaluated_get(dg); me=eo.to_mesh(); me.calc_loop_triangles()
        nv=len(me.vertices); nt=len(me.loop_triangles)
        if nv==0 or nt==0: eo.to_mesh_clear(); continue
        co=np.empty(nv*3,dtype=np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
        mw=np.array(eo.matrix_world,dtype=np.float32); wv=co@mw[:3,:3].T+mw[:3,3]
        nr=np.empty(nv*3,dtype=np.float32); me.vertices.foreach_get('normal',nr); nr=nr.reshape(-1,3)
        inv=np.linalg.inv(mw[:3,:3]).T; wn=nr@inv.T; ln=np.linalg.norm(wn,axis=1,keepdims=True); wn=wn/np.maximum(ln,1e-8)
        tri=np.empty(nt*3,dtype=np.int32); me.loop_triangles.foreach_get('vertices',tri); tri=tri.reshape(-1,3).astype(np.int32)+base
        V.append(wv); N.append(wn.astype(np.float32)); F.append(tri); base+=nv; ninfo.append((ob.name,nv,nt)); eo.to_mesh_clear()
    return np.concatenate(V,0),np.concatenate(N,0),np.concatenate(F,0),ninfo
def write_ply(path,verts,norms,tris):
    header=["ply","format binary_little_endian 1.0",f"element vertex {len(verts)}","property float x","property float y","property float z","property float nx","property float ny","property float nz",f"element face {len(tris)}","property list uchar int vertex_indices","end_header",""]
    with open(path,'wb') as f:
        f.write(('\n'.join(header)).encode('ascii'))
        vd=np.empty((len(verts),6),dtype=np.float32); vd[:,0:3]=verts; vd[:,3:6]=norms; vd.tofile(f)
        fd=np.empty(len(tris),dtype=[('n','u1'),('a','<i4'),('b','<i4'),('c','<i4')]); fd['n']=3; fd['a']=tris[:,0]; fd['b']=tris[:,1]; fd['c']=tris[:,2]; fd.tofile(f)
water=bpy.data.objects.get('Water_Lake')
wobjs=[o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('Window_')]
objs=[o for o in bpy.data.objects if o is not water and not o.name.startswith('Window_')]
verts,norms,tris,ninfo=collect(objs)
if wobjs:
    wv,wn,wt,_=collect(wobjs); write_ply(os.path.join(OUT,'windows.ply'),wv,wn,wt)
    print('PLY windows',len(wv),'verts',len(wt),'tris')
print('CLAY EXTRACT',len(ninfo),'objs verts',len(verts),'tris',len(tris),'t=%.1fs'%(time.time()-t0))
write_ply(os.path.join(OUT,'clay.ply'),verts,norms,tris)
print('PLY clay',os.path.getsize(OUT+'/clay.ply')//1048576,'MB')
if water:
    wv,wn,wt,_=collect([water]); write_ply(os.path.join(OUT,'water.ply'),wv,wn,wt); print('PLY water',len(wv),'verts',len(wt),'tris')
cams={}
for ob in bpy.data.objects:
    if ob.type!='CAMERA': continue
    d=ob.data; loc=ob.matrix_world.translation.copy(); q=ob.matrix_world.to_quaternion(); fw=q@Vector((0,0,-1)); cams[ob.name]={'loc':[float(v) for v in loc],'target':[float(v) for v in loc+fw*10.0],'sensor_width':float(d.sensor_width),'lens':float(d.lens)}
json.dump({'cameras':cams},open(os.path.join(OUT,'cams.json'),'w'))
print('CAMS',list(cams.keys())); print('EXPORT_SAMPSON_DONE t=%.1f'%(time.time()-t0))