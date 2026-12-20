# -*- coding: utf-8 -*-
"""v35 清单38/55：打通省亲广场东缘至怡红院主路西端的东西路网断点。
做四件事：1) 省亲广场东侧栏杆开 1.78m 净宽缺口；2) 将挡道的岸石/岸植局部清障并安置小石，
3) 广场东缘做三踏石阶下至岸地；4) 按既有 build_path 做法接通至 Path_YihongMain 西端。全 ClayGrey，不做旧，不渲染。"""
import bpy,bmesh,math,time,sys
from mathutils import Vector
WHITE='/home/user/Doubao/chats/38454122521460994/guofeng-blender-modeling/projects/daguanyuan/white_model'
sys.path.insert(0,WHITE)
import extend_full_garden_spatial as sp
import extend_full_garden_details as d
from extend_full_garden_details import _boxb,finish,newcol

T0=time.time(); mainroot=bpy.data.collections.get('FullGarden') or bpy.context.scene.collection

def clean_col(name):
    def purge(c):
        for ch in list(c.children): purge(ch)
        for o in list(c.all_objects):
            if o.name in bpy.data.objects: bpy.data.objects.remove(o,do_unlink=True)
        if c.name in bpy.data.collections: bpy.data.collections.remove(c)
    c=bpy.data.collections.get(name)
    if c: purge(c)
    return newcol(name,mainroot)

col=clean_col('Meta_RoadV35')
# 1) 省亲广场东侧栏杆开缺口（保留 -16.25 与 -14.25 两根望柱，移除中间 -15.25 望柱及北侧栏板）
plaza=bpy.data.objects.get('ShengqinPlaza')
removed=0
if plaza and plaza.type=='MESH':
    mw=plaza.matrix_world; bm=bmesh.new(); bm.from_mesh(plaza.data)
    kill=[]
    for f in bm.faces:
        c=mw@f.calc_center_median()
        if c.x>7.95 and c.z>0.55 and -16.05<c.y<-14.45:
            kill.append(f)
    if kill:
        removed=len(kill); bmesh.ops.delete(bm,geom=kill,context='FACES')
        bm.normal_update(); bm.to_mesh(plaza.data); plaza.data.update()
    bm.free()
print('V35_PLAZA_RAIL_CUT',removed,flush=True)

# 2) 挪走两块闭合岸石（避免开口石面）：小石移到南岸，大卧石南移 2.2m 让出廊道
rock=bpy.data.objects.get('ShoreShoalRock_6')
if rock: rock.location=(13.9,-16.0,rock.location.z)
boulder=bpy.data.objects.get('ShoreBoulder_12')
if boulder: boulder.location.y-=2.2
# 清障：仅对岸滩低矮资产沿廊道中线 1.15m 内删除面（植物叶片/芦苇/苔石可自然形成路侧切口，不切闭合大石）
route=[Vector((8.42,-15.25)),Vector((9.60,-14.95)),Vector((10.40,-13.10)),Vector((11.93,-13.53))]
def seg_dist(p,a,b):
    ab=b-a; L2=ab.length_squared
    t=0.0 if L2<1e-9 else max(0.0,min(1.0,(p-a).dot(ab)/L2))
    return (p-(a+ab*t)).length
prefixes=('ShorePlant','ShoreReed','ShoreBankShrub','ShoreShrub','PebbleShoal','ShorePebbleShoal','MossSlab','BankPlant','BankGrass','TierRock')
cut_report=[]
for o in list(bpy.data.objects):
    if o.type!='MESH' or not o.name.startswith(prefixes): continue
    mw=o.matrix_world; me=o.data
    bm=bmesh.new(); bm.from_mesh(me)
    total=len(bm.faces); kill=[]
    for f in bm.faces:
        c=mw@f.calc_center_median()
        if c.z>2.05: continue
        p=Vector((c.x,c.y))
        if any(seg_dist(p,route[i],route[i+1])<1.08 for i in range(len(route)-1)):
            kill.append(f)
    if kill:
        if len(kill)>=0.6*total:
            bm.free(); o.name=o.name  # 删前留名
            cut_report.append((o.name,len(kill))); bpy.data.objects.remove(o,do_unlink=True); continue
        bmesh.ops.delete(bm,geom=kill,context='FACES')
        bm.normal_update()
        if me.users>1: me=me.copy(); o.data=me
        bm.to_mesh(me); me.update()
        cut_report.append((o.name,len(kill)))
    bm.free()
print('V35_CARVE_OBJS',len(cut_report),'total_faces',sum(n for _,n in cut_report),flush=True)
print('V35_CARVE_TOP',sorted(cut_report,key=lambda kv:-kv[1])[:8],flush=True)

# 3) 广场东缘三踏石阶（与广场面 0.41 齐平，降到岸地约 0.07）
bm=bmesh.new()
for sx,top in ((8.59,0.41),(8.97,0.24),(9.35,0.07)):
    _boxb(bm,sx,-15.25,top-0.12,0.38,1.74,0.24,0,0.022)
# 阶侧垂带石压边
for sy in (-1,1):
    _boxb(bm,8.86,-15.25+sy*0.93,-0.03,1.02,0.14,0.40,0,0.025)
steps=finish(bm,col,'Steps_PlazaEastLink',loc=(0,0),rot=0,elev=0)

# 4) 接入既有 Path_YihongMain 西端点的石板路
path=sp.build_path(col,'Path_PlazaEastLink',[(9.57,-15.02),(10.40,-13.10),(11.93,-13.53)],width=1.62,slab=0.74,curb=True,smooth=1,thick=0.32)
# 末段 0.9m 轻压 5.5cm 与既有 Path_YihongMain 西端顶面(0.30~0.32)平顺衔接
for v in path.data.vertices:
    t=max(0.0,min(1.0,(v.co.x-11.02)/0.85))
    v.co.z-=0.055*t
path.data.update()
print('V35_STEPS',len(steps.data.vertices),'PATH',len(path.data.vertices),flush=True)

# 5) 清理历史零面空对象后自检；并列印 v35 新增对象 bbox/材质/NaN
zero=[o for o in bpy.data.objects if o.type=='MESH' and len(o.data.polygons)==0]
print('V35_EMPTY_PURGED',len(zero),flush=True)
for o in zero: bpy.data.objects.remove(o,do_unlink=True)
def check(o):
    xs=[];ys=[];zs=[]
    for b in o.bound_box:
        w=o.matrix_world@Vector(b); xs.append(w.x);ys.append(w.y);zs.append(w.z)
    nan=sum(1 for v in o.data.vertices if not (math.isfinite(v.co.x) and math.isfinite(v.co.y) and math.isfinite(v.co.z)))
    mats=[m.name for m in o.data.materials if m]
    print('V35_CHK',o.name,'verts',len(o.data.vertices),'bbox',tuple(round(v,2) for v in (min(xs),max(xs),min(ys),max(ys),min(zs),max(zs))),'mats',mats,'nan',nan,flush=True)
for o in col.all_objects: check(o)
bpy.ops.wm.save_mainfile()
print('V35_DONE',round(time.time()-T0,1),flush=True)
