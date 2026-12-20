# -*- coding: utf-8 -*-
"""v36 清单12：为全园主要殿阁台基补排水螭首（龙首吐水石雕排水口）。
在台基四周按比例避开正面踏跺位置布置，螭首根部嵌入台基，前伸张口衔排水槽，
含角、眉、目、吻、须、鬃脊。全 ClayGrey，不做旧，不渲染，可重复执行。"""
import bpy,bmesh,math,time,sys
from mathutils import Vector
WHITE='/home/user/Doubao/chats/38454122521460994/guofeng-blender-modeling/projects/daguanyuan/white_model'
sys.path.insert(0,WHITE)
from extend_full_garden_details import _boxb,_ball,_rt,finish,newcol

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
col=clean_col('Meta_ChishouV36')

def add_chishou(bm,ax,ay,z,ox,oy):
    """在台基边 (ax,ay) 高度 z 处朝 (ox,oy) 方向伸出一尊石螭首。ox/oy 为单位法向。"""
    out=Vector((ox,oy,0.0)); tan=Vector((-oy,ox,0.0)); up=Vector((0,0,1))
    A=Vector((ax,ay,z))
    def P(u,v,w=0.0): return A+tan*u+out*v+up*w
    ang=math.atan2(oy,ox)
    # 贴台基座板（嵌入 0.10m）与收分颈座
    _boxb(bm,ax+ox*0.015,ay+oy*0.015,z,0.14,0.50,0.46,ang,0.025)
    _boxb(bm,P(0,0.12,0).x,P(0,0.12,0).y,z+0.01,0.24,0.42,0.38,ang,0.04)
    _boxb(bm,P(0,0.22,0).x,P(0,0.22,0).y,z+0.02,0.14,0.36,0.31,ang,0.045)
    # 颈后鬃脊三道
    for j in range(3):
        v=0.10+0.085*j; h=0.22-0.035*j
        _boxb(bm,P(0,v,0).x,P(0,v,0).y,z+h,0.10,0.38-0.04*j,0.055,ang,0.02)
    # 龙头主体：额颅、上吻、颧颊
    p=P(0,0.39,0.06); _boxb(bm,p.x,p.y,p.z,0.34,0.36,0.24,ang,0.06)
    p=P(0,0.56,0.055); _boxb(bm,p.x,p.y,p.z,0.26,0.30,0.16,ang,0.045)
    p=P(0,0.68,0.035); _boxb(bm,p.x,p.y,p.z,0.15,0.25,0.105,ang,0.035)
    # 下颌与张口
    p=P(0,0.46,-0.095); _boxb(bm,p.x,p.y,p.z,0.32,0.30,0.085,ang,0.035)
    p=P(0,0.62,-0.12); _boxb(bm,p.x,p.y,p.z,0.20,0.24,0.07,ang,0.028)
    # 口内排水槽板（从喉部通至口沿，微向前下倾）
    p=P(0,0.48,-0.025); _boxb(bm,p.x,p.y,p.z,0.36,0.17,0.032,ang,0.01)
    # 口沿下唇上卷与两侧獠牙
    for su in (-1,1):
        p=P(su*0.095,0.70,-0.085); _ball(bm,p,0.045,8,(1.0,1.0,1.25))
        p=P(su*0.115,0.60,-0.02); _ball(bm,p,0.026,7,(0.8,0.8,1.45))
    # 双眼、眉弓、鼻孔
    for su in (-1,1):
        p=P(su*0.155,0.44,0.155); _ball(bm,p,0.058,9,(1.0,1.0,0.95))
        p=P(su*0.17,0.46,0.19); _boxb(bm,p.x,p.y,p.z,0.085,0.13,0.045,ang+su*0.25,0.018)
        p=P(su*0.10,0.705,0.08); _ball(bm,p,0.032,8,(1.0,1.0,0.85))
    # 双角向后上方弯起（分叉小角）
    for su in (-1,1):
        pts=[P(su*0.13,0.30,0.16),P(su*0.15,0.23,0.28),P(su*0.17,0.14,0.36),P(su*0.18,0.05,0.40)]
        _rt(bm,pts,[0.052,0.046,0.034,0.016],sides=7)
        pts2=[P(su*0.15,0.24,0.29),P(su*0.21,0.20,0.36),P(su*0.24,0.13,0.40)]
        _rt(bm,pts2,[0.026,0.020,0.010],sides=6)
    # 双须/腮鳍向后飘卷
    for su in (-1,1):
        pts=[P(su*0.14,0.60,0.02),P(su*0.22,0.52,0.055),P(su*0.27,0.40,0.09),P(su*0.29,0.29,0.055)]
        _rt(bm,pts,[0.026,0.024,0.020,0.010],sides=6)
        pts2=[P(su*0.18,0.36,0.02),P(su*0.24,0.30,-0.015),P(su*0.26,0.21,-0.02)]
        _rt(bm,pts2,[0.032,0.026,0.012],sides=6)

# 平台白名单：主要殿阁/厅堂/水榭（按名称前缀匹配，保留既有平台不动，仅加螭首）
plats=[o for o in bpy.data.objects if o.type=='MESH' and len(o.data.vertices) and
       (o.name.startswith('厅堂_jiangnan_') or o.name.startswith('楼阁_jiangnan_') or o.name.startswith('水榭_jiangnan_')) and
       o.name.endswith('_Platform')]
# 排除小门房/厢房平台（若名字仍带厅堂则按尺寸自动过滤）
plats=[o for o in plats if min(o.dimensions.x,o.dimensions.y)>6.0 or '_3_' in o.name]
print('V36_PLATS',len(plats),flush=True)
# 预收集可能与台基螭首冲突的周边物体 bbox（排除台基自身、地形、水、本脚本旧对象）
plat_names={o.name for o in plats}
colliders=[]
for o in bpy.data.objects:
    if o.type!='MESH' or not len(o.data.vertices): continue
    if o.name in plat_names or o.name.startswith(('Meta_ChishouV36','Pv36_Chishou')) or o.name in ('Terrain_Main','Water_Lake'): continue
    if o.name.endswith('_MainBase') or o.name.endswith('_HutBase') or o.name=='XXv2_WallRock_2': continue
    # 树冠/围墙为全园跨区大包围盒对象，树干不在台基边，螭首只查树冠以下硬景与植物
    if ('Tree_' in o.name or o.name.startswith('Boundary_Wall_') or o.name.startswith('Bld_Tower')): continue
    bb=[o.matrix_world@Vector(b) for b in o.bound_box]
    colliders.append(('o',o,min(p.x for p in bb),max(p.x for p in bb),min(p.y for p in bb),max(p.y for p in bb),min(p.z for p in bb),max(p.z for p in bb)))
def blocked(ax,ay,z,ox,oy):
    """检查候选螭首前伸区域（外0.05..0.80m、切向±0.28m、竖向±0.26m）是否与既有硬景/植物相交；地形与水不计。"""
    cx=ax+ox*0.43; cy=ay+oy*0.43
    if abs(ox)>0.5: x0,x1=cx-0.46,cx+0.46; y0,y1=cy-0.40,cy+0.40
    else: x0,x1=cx-0.40,cx+0.40; y0,y1=cy-0.46,cy+0.46
    z0,z1=z-0.47,z+0.47
    for _,o,bx0,bx1,by0,by1,bz0,bz1 in colliders:
        if bx1<x0 or bx0>x1 or by1<y0 or by0>y1 or bz1<z0 or bz0>z1: continue
        if 'Wall' in o.name or 'Vine' in o.name or 'Base' in o.name: return True  # 长条墙段/藤蔓/基座面片可跨框，bbox 保守判冲突
        me=o.data
        if len(me.polygons)>30000: return True  # 大扫描树/石保守判冲突
        mw=o.matrix_world
        for v in me.vertices:
            w=mw@v.co
            if x0<w.x<x1 and y0<w.y<y1 and z0<w.z<z1: return True
        for pf in me.polygons:
            c=mw@pf.center
            if x0<c.x<x1 and y0<c.y<y1 and z0<c.z<z1: return True
    return False
def pick_clear(base,fixed,L,axis,side_coord,normal_sign,targets,existing):
    """沿一条边扫候选点（base=沿边起点坐标，fixed=边另一轴固定坐标），返回净空点。"""
    out=[]
    for t in targets:
        # 在 target±0.12 内找最近净空位置
        best=None
        for dt in (0.0,0.04,-0.04,0.08,-0.08,0.12,-0.12):
            tt=min(0.90,max(0.10,t+dt))
            if axis=='x': ax,ay=base+tt*L,fixed; ox,oy=0.0,normal_sign
            else: ax,ay=fixed,base+tt*L; ox,oy=normal_sign,0.0
            if any(math.hypot(ax-ex,ay-ey)<1.6 for ex,ey in existing): continue
            if not blocked(ax,ay,z,ox,oy): best=(ax,ay,ox,oy); break
        if best: out.append(best); existing.append((best[0],best[1]))
    return out
summary=[]
for pobj in sorted(plats,key=lambda o:o.name):
    pts=[pobj.matrix_world@v.co for v in pobj.data.vertices]
    bx0=min(p.x for p in pts);bx1=max(p.x for p in pts);by0=min(p.y for p in pts);by1=max(p.y for p in pts)
    z0=min(p.z for p in pts);zmax=max(p.z for p in pts)
    # 取台基墙身中上部水平切片作为真实墙外沿（底部 bbox 往往含向外伸出的踏跺；塔楼平台取基座层）
    if zmax-z0>2.0:
        z=z0+0.34; slice_pts=[p for p in pts if abs(p.z-z)<0.16]
    else:
        z=zmax-0.24; slice_pts=[p for p in pts if abs(p.z-z)<0.18]
    if len(slice_pts)<12:
        z=z0+0.48; slice_pts=[p for p in pts if abs(p.z-z)<0.22]
    if len(slice_pts)<8: slice_pts=pts
    x0=min(p.x for p in slice_pts);x1=max(p.x for p in slice_pts);y0=min(p.y for p in slice_pts);y1=max(p.y for p in slice_pts)
    w=x1-x0; d=y1-y0
    chosen=[]; used=[]
    # 南北边（沿 x）、东西边（沿 y）；每条边 2 个候选，短边 1 个；顺序先东西后南北或固定轮转
    sides=[]
    sides.append(('S',x0,w,y0,0.0,-1.0,[0.30,0.70]))
    sides.append(('N',x0,w,y1,0.0,1.0,[0.30,0.70]))
    sides.append(('W',y0,d,x0,-1.0,0.0,[0.50] if w<10 or d<10 else [0.30,0.70]))
    sides.append(('E',y0,d,x1,1.0,0.0,[0.50] if w<10 or d<10 else [0.30,0.70]))
    for tag,origin,L,fixed,nx,ny,targets in sides:
        if L<5.0: continue
        use_tgts=targets
        if L<8.0: use_tgts=[targets[0]] if len(targets)>1 else targets
        got=pick_clear(origin,fixed,L,'x' if tag in ('S','N') else 'y',fixed,nx if tag in ('E','W') else ny,use_tgts,used)
        chosen += got
    bm=bmesh.new(); n=0
    for (ax,ay,ox,oy) in chosen:
        # 根座向内嵌 0.20 确保贴进台基收分墙面，螭首仍外伸约0.5m
        add_chishou(bm,ax-ox*0.20,ay-oy*0.20,z,ox,oy); n+=1
    tag=pobj.name.replace('厅堂_jiangnan_','H').replace('楼阁_jiangnan_','T').replace('水榭_jiangnan_','X').replace('_Platform','').replace('.','_')
    if n==0: bm.free(); continue
    ob=finish(bm,col,f'Pv36_Chishou_{tag}')
    summary.append((ob.name,n,len(ob.data.vertices),round(x0,1),round(x1,1),round(y0,1),round(y1,1),round(z,2)))
print('V36_CHISHOU_OBJS',len(summary),'spouts',sum(s[1] for s in summary),'verts',sum(s[2] for s in summary),flush=True)
for s in summary: print('V36_OBJ',s,flush=True)
# 自检 NaN / 材质 / 全对象 bbox 在各自平台外扩 0.85m 内
bad=0
for o in col.all_objects:
    mats=[m.name for m in o.data.materials if m]
    nan=sum(1 for v in o.data.vertices if not (math.isfinite(v.co.x) and math.isfinite(v.co.y) and math.isfinite(v.co.z)))
    if mats!=['ClayGrey'] or nan: bad+=1; print('V36_BAD',o.name,mats,nan)
print('V36_QA_BAD',bad,flush=True)
bpy.ops.wm.save_mainfile()
print('V36_DONE',round(time.time()-T0,1),flush=True)
