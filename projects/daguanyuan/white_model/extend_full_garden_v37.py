# -*- coding: utf-8 -*-
"""v37 清单12：主要殿阁台基须弥座式线脚补齐。
在 11 座主要殿阁/厅堂/水榭台基墙身外圈补五层须弥座叠涩线脚（圭角、下枋、束腰、上枋、上枭线）
与四角圭角墩；每层按该高度处真实墙身水平切片外沿外扩，避免用包含踏跺的总包围盒。
全 ClayGrey、不做旧、不渲染、可重复执行。"""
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
col=clean_col('Meta_BaseTrimV37')

def add_rect_ring(bm,x0,x1,y0,y1,zb,zt,out,inset=0.10):
    """封闭矩形环带：外扩 out、内嵌 inset，8 顶点 16 面（外壁4+内壁4+顶4+底4）。"""
    xa,xb=x0-out,x1+out; ya,yb=y0-out,y1+out
    u0,u1,v0,v1=x0+inset,x1-inset,y0+inset,y1-inset
    O=[(xa,ya),(xb,ya),(xb,yb),(xa,yb)]
    I=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
    ob=[bm.verts.new((x,y,zb)) for x,y in O]; ot=[bm.verts.new((x,y,zt)) for x,y in O]
    ib=[bm.verts.new((x,y,zb)) for x,y in I]; it=[bm.verts.new((x,y,zt)) for x,y in I]
    fs=[]
    for i in range(4):
        j=(i+1)%4
        fs.append(bm.faces.new((ob[i],ob[j],ot[j],ot[i])))  # 外壁
        fs.append(bm.faces.new((ib[j],ib[i],it[i],it[j])))  # 内壁
        fs.append(bm.faces.new((ot[i],ot[j],it[j],it[i])))  # 顶面
        fs.append(bm.faces.new((ob[j],ob[i],ib[i],ib[j])))  # 底面
    bmesh.ops.recalc_face_normals(bm,faces=fs)

def rect_union_at(pts,zlo,zhi):
    """取线脚高度带内台基全部顶点的矩形外包，避免局部切片稀疏/踏跺缺口造成半圈线脚。"""
    s=[p for p in pts if zlo-0.02<=p.z<=zhi+0.02]
    if len(s)<12: s=pts
    return (min(p.x for p in s),max(p.x for p in s),min(p.y for p in s),max(p.y for p in s))

plats=[o for o in bpy.data.objects if o.type=='MESH' and len(o.data.vertices) and
       (((o.name.startswith('厅堂_jiangnan_') or o.name.startswith('楼阁_jiangnan_') or o.name.startswith('水榭_jiangnan_')) and
       o.name.endswith('_Platform')) or (o.name.endswith('_MainBase') and 4.0<min(o.dimensions.x,o.dimensions.y) and max(o.dimensions.x,o.dimensions.y)<80.0))]
plats=[o for o in plats if (min(o.dimensions.x,o.dimensions.y)>6.0 or '_3_' in o.name or o.name.endswith('_MainBase')) and not o.name.startswith(('Pv37_','Pv38_'))]
# 相对台基高度归一化的五层线脚：(起,止,外扩) 从台基底面以上 0.24 处起叠，低台基按高度压缩
BANDS=[(0.00,0.15,0.150),(0.15,0.30,0.105),(0.30,0.58,0.050),(0.58,0.72,0.115),(0.72,0.80,0.075)]
summary=[]
for pobj in sorted(plats,key=lambda o:o.name):
    pts=[pobj.matrix_world@v.co for v in pobj.data.vertices]
    z0=min(p.z for p in pts); z1=max(p.z for p in pts); h=z1-z0
    if h<0.45: continue
    avail=max(0.30,h-0.34)
    scale=min(1.0,avail/0.80)
    base=z0+min(0.24,h*0.24)
    bm=bmesh.new(); nbands=0
    zlo=base; zhi=base+0.80*scale
    x0,x1,y0,y1=rect_union_at(pts,zlo,zhi)
    if min(x1-x0,y1-y0)<1.2: bm.free(); continue
    corner_rect=(x0,x1,y0,y1)
    for (a,b,out) in BANDS:
        zb=base+a*scale; zt=base+b*scale
        if zt>z1-0.04: continue
        add_rect_ring(bm,x0,x1,y0,y1,zb,zt,out,inset=min(0.12,(x1-x0)*0.06,(y1-y0)*0.06))
        nbands+=1
    # 四角圭角墩（比底层线脚再外凸 0.05，厚 0.24，带倒角）
    ncorner=0
    if corner_rect:
        zc=base+0.075*scale; bh=0.17*scale
        for sx in (-1,1):
            for sy in (-1,1):
                cx=(x1+0.155) if sx>0 else (x0-0.155)
                cy=(y1+0.155) if sy>0 else (y0-0.155)
                _boxb(bm,cx,cy,zc,0.30,0.30,bh,0.0,0.032)
                ncorner+=1
    if nbands==0: bm.free(); continue
    tag=pobj.name.replace('厅堂_jiangnan_','H').replace('楼阁_jiangnan_','T').replace('水榭_jiangnan_','X').replace('_Platform','').replace('.','_')
    ob=finish(bm,col,f'Pv37_BaseTrim_{tag}')
    summary.append((ob.name,nbands,ncorner,len(ob.data.vertices),round(h,2)))
print('V37_OBJS',len(summary),'verts',sum(s[3] for s in summary),flush=True)
for s in summary: print('V37_OBJ',s,flush=True)
bad=0
for o in col.all_objects:
    mats=[m.name for m in o.data.materials if m]
    nan=sum(1 for v in o.data.vertices if not (math.isfinite(v.co.x) and math.isfinite(v.co.y) and math.isfinite(v.co.z)))
    bm=bmesh.new(); bm.from_mesh(o.data)
    boundary=sum(1 for e in bm.edges if e.is_boundary); nonman=sum(1 for e in bm.edges if not e.is_manifold and not e.is_boundary); bm.free()
    if mats!=['ClayGrey'] or nan or boundary or nonman: bad+=1; print('V37_BAD',o.name,mats,nan,'bnd',boundary,'nm',nonman)
print('V37_QA_BAD',bad,flush=True)
bpy.ops.wm.save_mainfile(); print('V37_DONE',round(time.time()-T0,1),flush=True)
