# -*- coding: utf-8 -*-
"""v41 清单13：20 座台基须弥座下枋/上枋立面补连珠纹浅浮雕。
每粒为 5 顶点封闭菱锥（背面方框+正面凸点），沿四边上下两道均匀排布；
按台基高度带矩形外包定位并随台基比例缩放。全 ClayGrey、不做旧、不渲染。"""
import bpy,bmesh,math,time,sys
from mathutils import Vector
WHITE='/home/user/Doubao/chats/38454122521460994/guofeng-blender-modeling/projects/daguanyuan/white_model'
sys.path.insert(0,WHITE)
from extend_full_garden_details import finish,newcol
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
col=clean_col('Meta_BaseBeadV41')
def add_bead(bm,o,u,v,n,r,d):
    o=Vector(o); u=Vector(u); v=Vector(v); n=Vector(n)
    rim=[bm.verts.new(o+u*(r*su)+v*(r*sv)+n*(-0.008)) for su,sv in ((1,1),(-1,1),(-1,-1),(1,-1))]
    ap=bm.verts.new(o+n*d); fs=[]
    for i in range(4): fs.append(bm.faces.new((rim[i],rim[(i+1)%4],ap)))
    fs.append(bm.faces.new(tuple(reversed(rim))))
    bmesh.ops.recalc_face_normals(bm,faces=fs)
def rect_union_at(pts,zlo,zhi):
    s=[p for p in pts if zlo-0.02<=p.z<=zhi+0.02]
    if len(s)<12: s=pts
    return (min(p.x for p in s),max(p.x for p in s),min(p.y for p in s),max(p.y for p in s))
plats=[o for o in bpy.data.objects if o.type=='MESH' and len(o.data.vertices) and
       ((((o.name.startswith('厅堂_jiangnan_') or o.name.startswith('楼阁_jiangnan_') or o.name.startswith('水榭_jiangnan_')) and o.name.endswith('_Platform'))
       or (o.name.endswith('_MainBase') and 4.0<min(o.dimensions.x,o.dimensions.y) and max(o.dimensions.x,o.dimensions.y)<80.0)))
       and not o.name.startswith(('Pv37_','Pv38_','Pv39_','Pv41_'))]
plats=[o for o in plats if (min(o.dimensions.x,o.dimensions.y)>6.0 or '_3_' in o.name or o.name.endswith('_MainBase'))]
summary=[]
for po in sorted(plats,key=lambda o:o.name):
    pts=[po.matrix_world@v.co for v in po.data.vertices]; z0=min(p.z for p in pts); z1=max(p.z for p in pts); h=z1-z0
    if h<0.45: continue
    scale=min(1.0,max(0.30,h-0.34)/0.80); base=z0+min(0.24,h*0.24)
    x0,x1,y0,y1=rect_union_at(pts,base,base+0.80*scale)
    rows=[(0.225,0.105),(0.650,0.115)]  # (带中心相对高度, 外扩)
    bm=bmesh.new(); nb=0; r=0.022*scale; d=0.032
    for zfrac,out in rows:
        zc=base+zfrac*scale; spacing=0.30*scale
        sides=[(x0,x1,y0-out,(0,0,-1),(1,0,0)),(x0,x1,y1+out,(0,0,1),(-1,0,0)),
               (y0,y1,x0-out,(-1,0,0),(0,-1,0)),(y0,y1,x1+out,(1,0,0),(0,1,0))]
        for a,b,fixed,nrm,tang in sides:
            L=b-a
            if L<0.6: continue
            cnt=max(1,int((L-0.36)/spacing))
            if a==x0 and fixed in (y0-out,y1+out):
                lo,hi=a,b
                for k in range(cnt):
                    t=lo+0.18+(L-0.36)*(k+0.5)/cnt; org=Vector((t,fixed,zc))
                    add_bead(bm,org,tang,(0,0,1),nrm,r,d); nb+=1
            else:
                lo,hi=a,b
                for k in range(cnt):
                    t=lo+0.18+(L-0.36)*(k+0.5)/cnt; org=Vector((fixed,t,zc))
                    add_bead(bm,org,tang,(0,0,1),nrm,r,d); nb+=1
    if nb==0: bm.free(); continue
    tag=po.name.replace('厅堂_jiangnan_','H').replace('楼阁_jiangnan_','T').replace('水榭_jiangnan_','X').replace('_Platform','').replace('.','_').replace('·','_').replace('/','_')
    ob=finish(bm,col,f'Pv41_Beads_{tag}'); summary.append((ob.name,nb,len(ob.data.vertices)))
print('V41_OBJS',len(summary),'beads',sum(s[1] for s in summary),'verts',sum(s[2] for s in summary),flush=True)
for s in summary: print('V41_OBJ',s,flush=True)
bad=0
for o in col.all_objects:
    mats=[m.name for m in o.data.materials if m]
    nan=sum(1 for v in o.data.vertices if not (math.isfinite(v.co.x) and math.isfinite(v.co.y) and math.isfinite(v.co.z)))
    bm=bmesh.new(); bm.from_mesh(o.data)
    bnd=sum(1 for e in bm.edges if e.is_boundary); nm=sum(1 for e in bm.edges if not e.is_manifold and not e.is_boundary); bm.free()
    if mats!=['ClayGrey'] or nan or bnd or nm: bad+=1; print('V41_BAD',o.name,mats,nan,bnd,nm)
print('V41_QA_BAD',bad,flush=True)
bpy.ops.wm.save_mainfile(); print('V41_DONE',round(time.time()-T0,1),flush=True)
