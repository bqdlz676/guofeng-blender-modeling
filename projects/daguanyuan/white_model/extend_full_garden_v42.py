# -*- coding: utf-8 -*-
"""v42 清单17/18：14 座剩余亭/厢房/茅屋/门屋/水榭平台补简式阶条石台基线脚（与20座主台基宫殿式须弥座区分等级，不做莲瓣/连珠）。"""
import bpy,bmesh,math,time,sys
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
col=clean_col('Meta_SecondaryTrimV42')
def ring(bm,x0,x1,y0,y1,zb,zt,out,inset=0.08):
    xa,xb=x0-out,x1+out; ya,yb=y0-out,y1+out; u0,u1,v0,v1=x0+inset,x1-inset,y0+inset,y1-inset
    O=[(xa,ya),(xb,ya),(xb,yb),(xa,yb)]; I=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
    ob=[bm.verts.new((x,y,zb)) for x,y in O]; ot=[bm.verts.new((x,y,zt)) for x,y in O]
    ib=[bm.verts.new((x,y,zb)) for x,y in I]; it=[bm.verts.new((x,y,zt)) for x,y in I]
    fs=[]
    for i in range(4):
        j=(i+1)%4
        fs += [bm.faces.new((ob[i],ob[j],ot[j],ot[i])), bm.faces.new((ib[j],ib[i],it[i],it[j])), bm.faces.new((ot[i],ot[j],it[j],it[i])), bm.faces.new((ob[j],ob[i],ib[i],ib[j]))]
    bmesh.ops.recalc_face_normals(bm,faces=fs)
plats=[o for o in bpy.data.objects if o.type=='MESH' and len(o.data.vertices) and o.name.endswith('_Platform') and not o.name.startswith(('Pv','厅堂_jiangnan_','楼阁_jiangnan_','水榭_jiangnan_'))]
# 排除主台基同名的水榭/厅堂；仅保留14座小台基（亭3/厢房5/茅屋4/门屋1/水上 OX）
plats0=[o for o in plats if o.name.startswith(('亭·四角_','民居·厢房_','茅屋_','门屋/','OX_')) and min(o.dimensions.x,o.dimensions.y)>2.0]
plats1=[o for o in bpy.data.objects if o.type=='MESH' and len(o.data.vertices) and o.name.endswith(('_HutEBase','_HutWBase','_HallBase','_ChanBase','_StudyBase','_Row_North_Base','_Row_South_Base')) and not o.name.startswith(('Pv','ColumnBases')) and min(o.dimensions.x,o.dimensions.y)>2.0]
plats=plats0+plats1
summary=[]
for po in sorted(plats,key=lambda o:o.name):
    ps=[po.matrix_world@v.co for v in po.data.vertices]; z0=min(p.z for p in ps); z1=max(p.z for p in ps); h=z1-z0
    if h<0.15: continue
    x0,x1,y0,y1=min(p.x for p in ps),max(p.x for p in ps),min(p.y for p in ps),max(p.y for p in ps)
    # 取线脚区内台基底脚外包（含底部踏跺的整体外包太宽时改 0.55h 以下保守切片）
    belt=[p for p in ps if p.z<=z0+max(0.12,min(0.30,h*0.6))]
    if len(belt)>=8:
        bx0,bx1,by0,by1=min(p.x for p in belt),max(p.x for p in belt),min(p.y for p in belt),max(p.y for p in belt)
    else: bx0,bx1,by0,by1=x0,x1,y0,y1
    bm=bmesh.new(); nb=0
    is_hut=po.name.startswith('茅屋_') or ('_Hut' in po.name) or ('_Row_' in po.name)
    if is_hut:
        zb=z0+min(0.04,h*0.15); zt=min(z1-0.02, zb+min(0.16,h*0.55))
        ring(bm,bx0,bx1,by0,by1,zb,zt,0.085,0.08); nb=1
    else:
        seg=max(0.18,h-0.10); sc=min(1.0,seg/0.34)
        zb=z0+min(0.12,h*0.22)
        for a,b,out in ((0.0,0.52,0.115),(0.52,1.0,0.060),(1.0,1.14,0.090)):
            zt=zb+b*0.31*sc; zzt=zb+a*0.31*sc
            if zt>z1-0.02: continue
            ring(bm,bx0,bx1,by0,by1,zzt,zt,out,0.07); nb+=1
    if nb==0: bm.free(); continue
    tag=po.name.replace('·','_').replace('/','_').replace('.','_')[:-len('_Platform')] if po.name.endswith('_Platform') else po.name
    ob=finish(bm,col,f'Pv42_SlimBase_{tag}'); summary.append((ob.name,nb,len(ob.data.vertices)))
print('V42_OBJS',len(summary),'verts',sum(s[2] for s in summary),flush=True)
for s in summary: print('V42_OBJ',s,flush=True)
bad=0
for o in col.all_objects:
    mats=[m.name for m in o.data.materials if m]; nan=sum(1 for v in o.data.vertices if not(math.isfinite(v.co.x) and math.isfinite(v.co.y) and math.isfinite(v.co.z)))
    bm=bmesh.new(); bm.from_mesh(o.data); bnd=sum(1 for e in bm.edges if e.is_boundary); nm=sum(1 for e in bm.edges if not e.is_manifold and not e.is_boundary); bm.free()
    if mats!=['ClayGrey'] or nan or bnd or nm: bad+=1; print('V42_BAD',o.name,mats,nan,bnd,nm)
print('V42_QA_BAD',bad,flush=True)
bpy.ops.wm.save_mainfile(); print('V42_DONE',round(time.time()-T0,1),flush=True)
