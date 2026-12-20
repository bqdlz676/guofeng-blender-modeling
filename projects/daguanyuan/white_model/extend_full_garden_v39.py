# -*- coding: utf-8 -*-
"""v39 清单13：为缺少柱础的厅堂/亭榭/厢房/茅屋/门屋补覆盆莲瓣柱础。
从每个 *_Columns 对象底部顶点聚类求出柱心，补方座+收分覆盆+连珠环；
已有 ColumnBases_HallL/HallR/Tower 覆盖的柱心跳过。全 ClayGrey、不做旧、不渲染。"""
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
col=clean_col('Meta_ColumnPlinthV39')

def add_frustum(bm,cx,cy,zb,zt,r0,r1,seg=12):
    b=[bm.verts.new((cx+r0*math.cos(2*math.pi*i/seg),cy+r0*math.sin(2*math.pi*i/seg),zb)) for i in range(seg)]
    t=[bm.verts.new((cx+r1*math.cos(2*math.pi*i/seg),cy+r1*math.sin(2*math.pi*i/seg),zt)) for i in range(seg)]
    fs=[]
    for i in range(seg):
        j=(i+1)%seg; fs.append(bm.faces.new((b[i],b[j],t[j],t[i])))
    fs.append(bm.faces.new(tuple(reversed(b)))); fs.append(bm.faces.new(tuple(t)))
    bmesh.ops.recalc_face_normals(bm,faces=fs)
def add_torus(bm,cx,cy,z,R,r,seg=12,tube=6):
    vs=[]
    for i in range(seg):
        a=2*math.pi*i/seg; c=Vector((cx+R*math.cos(a),cy+R*math.sin(a),z)); rad=Vector((math.cos(a),math.sin(a),0))
        ring=[]
        for j in range(tube):
            b=2*math.pi*j/tube
            ring.append(bm.verts.new(c+rad*(r*math.cos(b))+Vector((0,0,r*math.sin(b)))))
        vs.append(ring)
    fs=[]
    for i in range(seg):
        for j in range(tube):
            fs.append(bm.faces.new((vs[i][j],vs[(i+1)%seg][j],vs[(i+1)%seg][(j+1)%tube],vs[i][(j+1)%tube])))
    bmesh.ops.recalc_face_normals(bm,faces=fs)
def add_base(bm,cx,cy,cz):
    _boxb(bm,cx,cy,cz+0.035,0.52,0.52,0.070,0.0,0.022)  # 方座
    add_frustum(bm,cx,cy,cz+0.070,cz+0.175,0.255,0.205,12)  # 收分覆盆
    add_torus(bm,cx,cy,cz+0.145,0.220,0.018,12,5)  # 覆盆连珠环
    # 覆盆外圈 8 枚仰莲瓣浅浮雕（5 顶点封闭菱锥）
    for k in range(8):
        a=2*math.pi*(k+0.5)/8.0
        nx,ny=math.cos(a),math.sin(a); ux,uy=-ny,nx
        r0=0.226; ox=cx+nx*r0; oy=cy+ny*r0; zc=cz+0.120
        w=0.043; h=0.050; d=0.034
        c0=Vector((ox,oy,zc))
        U=Vector((ux,uy,0)); V=Vector((0,0,1)); N=Vector((nx,ny,0))
        rim=[bm.verts.new(c0+U*(w*su)+V*(h*sv)+N*(-0.010)) for su,sv in ((1,0),(0,1),(-1,0),(0,-1))]
        ap=bm.verts.new(c0+N*d); fs=[bm.faces.new((rim[i],rim[(i+1)%4],ap)) for i in range(4)]+[bm.faces.new(tuple(reversed(rim)))]
        bmesh.ops.recalc_face_normals(bm,faces=fs)

# 已有柱础的三个对象包围盒（按 XY 框+柱底 z 邻域跳过）
existing=[]
for n in ('ColumnBases_HallL','ColumnBases_HallR','ColumnBases_Tower'):
    o=bpy.data.objects.get(n)
    if o and o.type=='MESH' and len(o.data.vertices):
        ps=[o.matrix_world@v.co for v in o.data.vertices]
        existing.append((min(p.x for p in ps)-0.3,max(p.x for p in ps)+0.3,min(p.y for p in ps)-0.3,max(p.y for p in ps)+0.3,min(p.z for p in ps)-1.2,max(p.z for p in ps)+0.8))
def covered(cx,cy,cz):
    return any(x0<cx<x1 and y0<cy<y1 and z0<cz<z1 for x0,x1,y0,y1,z0,z1 in existing)
cols=[o for o in bpy.data.objects if o.type=='MESH' and len(o.data.vertices) and o.name.endswith('_Columns') and not o.name.startswith(('Pv','ColumnBases'))]
summary=[]; skipped=0
for co in sorted(cols,key=lambda o:o.name):
    ps=[co.matrix_world@v.co for v in co.data.vertices]; zmin=min(p.z for p in ps)
    bot=[p for p in ps if p.z<=zmin+min(0.30,max(0.12,(max(q.z for q in ps)-zmin)*0.08))]
    # 贪心聚类，容差 0.52 包容圆柱底环
    clusters=[]
    for p in bot:
        found=False
        for c in clusters:
            if (c[0]-p.x)**2+(c[1]-p.y)**2<0.52**2:
                c[2].append(p); found=True; break
        if not found: clusters.append([p.x,p.y,[p]])
    # 合并质心过近的簇（防环分裂）
    merged=[]
    for cx,cy,qs in clusters:
        mx=sum(q.x for q in qs)/len(qs); my=sum(q.y for q in qs)/len(qs)
        hit=None
        for m in merged:
            if (m[0]-mx)**2+(m[1]-my)**2<0.45**2: hit=m; break
        if hit: hit[2]+=qs; hit[0]=sum(q.x for q in hit[2])/len(hit[2]); hit[1]=sum(q.y for q in hit[2])/len(hit[2])
        else: merged.append([mx,my,list(qs)])
    bm=bmesh.new(); n=0
    for cx,cy,qs in merged:
        if len(qs)<2: continue
        cz=min(q.z for q in qs)
        if covered(cx,cy,cz): skipped+=1; continue
        add_base(bm,cx,cy,cz); n+=1
    if n==0: bm.free(); continue
    tag=co.name[:-len('_Columns')].replace('·','_').replace('/','_').replace('.','_')
    ob=finish(bm,col,f'Pv39_ColumnBase_{tag}')
    summary.append((ob.name,n,len(ob.data.vertices),round(zmin,2)))
print('V39_OBJS',len(summary),'bases',sum(s[1] for s in summary),'verts',sum(s[2] for s in summary),'skipped_covered',skipped,flush=True)
for s in summary: print('V39_OBJ',s,flush=True)
bad=0
for o in col.all_objects:
    mats=[m.name for m in o.data.materials if m]
    nan=sum(1 for v in o.data.vertices if not (math.isfinite(v.co.x) and math.isfinite(v.co.y) and math.isfinite(v.co.z)))
    bm=bmesh.new(); bm.from_mesh(o.data)
    bnd=sum(1 for e in bm.edges if e.is_boundary); nm=sum(1 for e in bm.edges if not e.is_manifold and not e.is_boundary); bm.free()
    if mats!=['ClayGrey'] or nan or bnd or nm: bad+=1; print('V39_BAD',o.name,mats,nan,bnd,nm)
print('V39_QA_BAD',bad,flush=True)
bpy.ops.wm.save_mainfile(); print('V39_DONE',round(time.time()-T0,1),flush=True)
