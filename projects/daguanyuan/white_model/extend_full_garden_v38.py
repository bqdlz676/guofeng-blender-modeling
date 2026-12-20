# -*- coding: utf-8 -*-
"""v38 清单12/13：11 座主要台基须弥座束腰补连续垂莲瓣浅浮雕。
每瓣为封闭菱盾形浅浮雕（8 边轮廓 + 1 凸点，9 顶点），沿台基四边束腰带均匀排布；
按台基线脚高度带矩形外包定位，随台基高度比例缩放。全 ClayGrey，不做旧，不渲染。"""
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
col=clean_col('Meta_BaseLotusV38')

def add_petal(bm,origin,u,v,n,w,h,d):
    """在 origin 处按切向 u、法向 n 建一枚浅浮雕莲瓣；背面 v=-0.01 内嵌。"""
    u=Vector(u); v=Vector(v); n=Vector(n)
    prof=[(0.0,1.0),(0.68,0.62),(1.0,0.0),(0.68,-0.62),(0.0,-0.82),(-0.68,-0.62),(-1.0,0.0),(-0.68,0.62)]
    rim=[origin+u*(w*pu)+v*(h*pv)+n*(-0.012) for pu,pv in prof]
    rimv=[bm.verts.new(p) for p in rim]
    apex=bm.verts.new(origin+n*d)
    fs=[]
    for i in range(len(rimv)):
        fs.append(bm.faces.new((rimv[i],rimv[(i+1)%len(rimv)],apex)))
    fs.append(bm.faces.new(tuple(reversed(rimv))))
    bmesh.ops.recalc_face_normals(bm,faces=fs)

def rect_union_at(pts,zlo,zhi):
    s=[p for p in pts if zlo-0.02<=p.z<=zhi+0.02]
    if len(s)<12: s=pts
    return (min(p.x for p in s),max(p.x for p in s),min(p.y for p in s),max(p.y for p in s))
plats=[o for o in bpy.data.objects if o.type=='MESH' and len(o.data.vertices) and
       (((o.name.startswith('厅堂_jiangnan_') or o.name.startswith('楼阁_jiangnan_') or o.name.startswith('水榭_jiangnan_')) and
       o.name.endswith('_Platform')) or (o.name.endswith('_MainBase') and 4.0<min(o.dimensions.x,o.dimensions.y) and max(o.dimensions.x,o.dimensions.y)<80.0))]
plats=[o for o in plats if (min(o.dimensions.x,o.dimensions.y)>6.0 or '_3_' in o.name or o.name.endswith('_MainBase')) and not o.name.startswith(('Pv37_','Pv38_'))]
summary=[]
for po in sorted(plats,key=lambda o:o.name):
    pts=[po.matrix_world@v.co for v in po.data.vertices]
    z0=min(p.z for p in pts); z1=max(p.z for p in pts); h=z1-z0
    if h<0.45: continue
    scale=min(1.0,max(0.30,h-0.34)/0.80); base=z0+min(0.24,h*0.24)
    zlo=base; zhi=base+0.80*scale
    x0,x1,y0,y1=rect_union_at(pts,zlo,zhi)
    zc=base+0.44*scale  # 束腰带中心
    out=0.050  # 与 v37 束腰带外扩一致
    w=0.074*scale; ph=0.105*scale; depth=0.105  # 瓣背进入束腰 0.038，瓣尖凸出约 0.067
    bm=bmesh.new(); npet=0
    sides=[('S',x0,x1,y0-out,(0,0,-1),(1,0,0),x0,x1),
           ('N',x0,x1,y1+out,(0,0,1),(-1,0,0),x0,x1),
           ('W',y0,y1,x0-out,(-1,0,0),(0,-1,0),y0,y1),
           ('E',y0,y1,x1+out,(1,0,0),(0,1,0),y0,y1)]
    for tag,a,b,fixed,nrm,tang,lo,hi in sides:
        L=hi-lo
        if L<0.8: continue
        cnt=max(1,int((L-0.5)/(0.44*scale)))
        for k in range(cnt):
            t=lo+0.25+(hi-lo-0.5)*(k+0.5)/cnt
            if tag in ('S','N'): org=Vector((t,fixed,zc))
            else: org=Vector((fixed,t,zc))
            add_petal(bm,org,tang,(0,0,1),nrm,w,ph,depth); npet+=1
    if npet==0: bm.free(); continue
    tag=po.name.replace('厅堂_jiangnan_','H').replace('楼阁_jiangnan_','T').replace('水榭_jiangnan_','X').replace('_Platform','').replace('.','_')
    ob=finish(bm,col,f'Pv38_Lotus_{tag}')
    summary.append((ob.name,npet,len(ob.data.vertices),len(ob.data.polygons)))
print('V38_OBJS',len(summary),'petals',sum(s[1] for s in summary),'verts',sum(s[2] for s in summary),flush=True)
for s in summary: print('V38_OBJ',s,flush=True)
bad=0
for o in col.all_objects:
    mats=[m.name for m in o.data.materials if m]
    nan=sum(1 for v in o.data.vertices if not (math.isfinite(v.co.x) and math.isfinite(v.co.y) and math.isfinite(v.co.z)))
    bm=bmesh.new(); bm.from_mesh(o.data)
    bnd=sum(1 for e in bm.edges if e.is_boundary); nm=sum(1 for e in bm.edges if not e.is_manifold and not e.is_boundary); bm.free()
    if mats!=['ClayGrey'] or nan or bnd or nm: bad+=1; print('V38_BAD',o.name,mats,nan,bnd,nm)
print('V38_QA_BAD',bad,flush=True)
bpy.ops.wm.save_mainfile(); print('V38_DONE',round(time.time()-T0,1),flush=True)
