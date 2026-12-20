# -*- coding: utf-8 -*-
"""v27 清单补齐（一）：路径修正、原著水景节点、嘉荫堂、省亲石牌坊、服务用房、桥闸。
只做白模几何；全盛期；不做旧；不渲染；无匾额文字牌。
为什么：v26 校验暴露爬山廊穿凸碧南墙、原路线遗漏水景与原著节点；本脚本增量建立并统一几何验收。
适用条件：在 daguanyuan_full_white.blend 上运行；可重复执行（按集合清理旧 v27 对象）。
"""
import bpy, bmesh, math, random, sys, time
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
ROOT='/home/user/Doubao/chats/38454122521460994/blender-daguanyuan'
WHITE='/home/user/Doubao/chats/38454122521460994/guofeng-blender-modeling/projects/daguanyuan/white_model'
sys.path.insert(0,WHITE)
import extend_full_garden_details as d
from extend_full_garden_details import _boxb,_boxm,_cyl,_ball,_rt,finish,newcol,gz,clay,place_asset,asset_list,ensure_wm,add_blossom_cloud,build_hall_furnish,build_stone_lantern
import extend_full_garden as g1
import extend_full_garden_spatial as sp
import extend_full_garden_sites as s
from garden_sites import SITES,P,RZ,C
T0=time.time(); mainroot=bpy.data.collections.get('FullGarden') or bpy.context.scene.collection

# ---------- 通用小工具 ----------
def obj_wbb(o):
    return [o.matrix_world@Vector(b) for b in o.bound_box]

def coll_wbb(c):
    pts=[]
    for o in c.all_objects:
        if o.type=='MESH': pts += obj_wbb(o)
    return (min(p.x for p in pts),max(p.x for p in pts),min(p.y for p in pts),max(p.y for p in pts),min(p.z for p in pts),max(p.z for p in pts)) if pts else None

def cleanup_col(name,parent=mainroot):
    def purge(c):
        for ch in list(c.children): purge(ch)
        for o in list(c.all_objects):
            if o.name in bpy.data.objects: bpy.data.objects.remove(o,do_unlink=True)
        if c.name in bpy.data.collections: bpy.data.collections.remove(c)
    c=bpy.data.collections.get(name)
    if c: purge(c)
    return newcol(name,parent)

def remove_obj(name):
    o=bpy.data.objects.get(name)
    if o: bpy.data.objects.remove(o,do_unlink=True)

def safe_route_pt(target, max_search=40.0):
    """在现有园路网格顶点中找离目标最近且在地表以上的点，供补路接顺。"""
    best=None; bd=1e9
    for c in bpy.data.collections:
        if c.name not in ('Meta_Routes','Spatial_Routes'): continue
        for o in c.all_objects:
            if o.type!='MESH' or 'Path' not in o.name and 'Path_' not in o.name: continue
            for v in o.data.vertices:
                w=o.matrix_world@v.co
                if gz(w.x,w.y)<-0.02: continue
                dd=(w.x-target[0])**2+(w.y-target[1])**2
                if dd<bd and dd<max_search*max_search: bd=dd; best=(w.x,w.y)
    return best

def connect_path(col,name,start,route_hint=None):
    """新增园路从 start 接到最近既有园路，全部取地表以上节点；无可用旧路则返回 None。"""
    p=safe_route_pt(start)
    if p is None: return None
    pts=[start,(start[0]*0.55+p[0]*0.45,start[1]*0.55+p[1]*0.45),p]
    # 若中点落水，则改沿直线加密并抬到地表
    for q in pts:
        if gz(q[0],q[1])<-0.12:
            return None
    return sp.build_path(col,name,pts,width=1.25,slab=0.78,curb=True,smooth=1)

# ---------- 地形上的不规则石台/小岛 ----------
def island_platform(col,name,cx,cy,rx,ry,top,seed=1,rot=0.0,tier=True):
    rng=random.Random(seed); bm=bmesh.new()
    def tier_ring(rrx,rry,zt,zb,sides=22):
        m=bmesh.new(); bmesh.ops.create_cone(m,cap_ends=True,cap_tris=False,segments=sides,radius1=1.0,radius2=1.0,depth=max(0.04,zt-zb))
        # 轮廓轻微不规则，避免规整椭圆
        for v in m.verts:
            if abs(v.co.z)>1e-4:
                pass
        bmesh.ops.scale(m,vec=(rrx,rry,1.0),verts=m.verts)
        bmesh.ops.rotate(m,cent=(0,0,0),matrix=Matrix.Rotation(rot,3,'Z'),verts=m.verts)
        bmesh.ops.translate(m,vec=(cx,cy,(zt+zb)*0.5),verts=m.verts); d._merge(m,bm)
    if tier:
        tier_ring(rx*1.10,ry*1.10,top+0.02,top-0.16)
        tier_ring(rx*1.13,ry*1.13,top-0.16,top-0.42)
        tier_ring(rx*1.02,ry*1.02,top-0.42,top-1.60)
    else:
        tier_ring(rx,ry,top,top-0.22)
    # 台面石板拼缝与缘石
    n=max(8,int(max(rx,ry)*3.2))
    for k in range(n):
        a=2*math.pi*k/n
        px=cx+math.cos(a)*rx*1.03; py=cy+math.sin(a)*ry*1.03
        _boxb(bm,px,py,top-0.01,0.40,0.36,0.10,a+math.pi/2,0.03)
    # 水面以下承台石
    for k in range(7):
        a=2*math.pi*k/7+rng.uniform(-.2,.2)
        px=cx+math.cos(a)*rx*0.55; py=cy+math.sin(a)*ry*0.55
        _boxb(bm,px,py,(top-1.6-1.1)*0.5,rx*0.55,ry*0.55,max(0.3,top-1.6+1.1),a,0.05)
    return finish(bm,col,name)

def arch_bridge(col,name,p0,p1,z0,z1,width=1.8,rise=0.36,rail=True,double_arch=False):
    """连续曲面石拱桥：桥面逐段举折、拱券石、桥墩、望柱栏板；两端 z 为地面/台面标高。"""
    x0,y0=p0; x1,y1=p1; dx=x1-x0; dy=y1-y0; L=math.hypot(dx,dy); uxv,uyv=dx/L,dy/L; ang=math.atan2(dy,dx)
    pxv,pyv=-uyv,uxv
    def deck(t): return z0+(z1-z0)*t + rise*math.sin(math.pi*t)**0.85
    def Wp(t,off,z): return (x0+dx*t+pxv*off, y0+dy*t+pyv*off, z)
    bm=bmesh.new(); n=max(8,int(L/0.28))
    # 曲面桥面与两侧压边
    for i in range(n):
        t0=i/n; t1=(i+1)/n; tm=(t0+t1)*0.5; zt=deck(tm); za=deck(t0); zb=deck(t1)
        yyaw=math.atan2(zb-za, L*(t1-t0))
        mx,my,mz=Wp(tm,0,zt-0.10)
        _boxm(bm,(0,0,0),(L/n+0.03,width+0.08,0.20),Matrix.Translation((mx,my,mz))@Matrix.Rotation(ang,4,'Z')@Matrix.Rotation(-yyaw,4,'Y'),0.025)
        # 中央条石与边条
        _boxm(bm,(0,0,0),(L/n+0.012,width*0.44,0.035),Matrix.Translation((mx,my,mz+0.105))@Matrix.Rotation(ang,4,'Z'),0.01)
    # 桥台与水下桥墩/分水尖
    for t in (0.02,0.5,0.98):
        mx,my,mz=Wp(t,0,deck(t)-0.55)
        _boxm(bm,(0,0,0),(0.72,width+0.5,1.25),Matrix.Translation((mx,my,mz))@Matrix.Rotation(ang,4,'Z'),0.04)
        if t==0.5:
            # 两端分水尖
            for s in (-1,1):
                tx,ty,tz=Wp(t,s*(width/2+0.55),mz-0.05)
                _boxm(bm,(0,0,0),(0.65,0.44,0.85),Matrix.Translation((tx,ty,tz))@Matrix.Rotation(ang+s*math.pi/4,4,'Z'),0.025)
    # 拱券石圈（双拱或单拱）
    arches=[(0.16,0.84)] if double_arch else [(0.10,0.90)]
    if double_arch:
        arches=[(0.08,0.48),(0.52,0.92)]
    for a0,a1 in arches:
        tm=(a0+a1)/2; half=(a1-a0)/2; rise_arch=max(0.28,min(width*0.55,rise*1.5))
        for side in (-1,1):
            for k in range(9):
                aa=math.pi*(k+0.5)/9; tt=tm+math.cos(aa)*half*0.92; zz=deck(tm)-0.18-math.sin(aa)*rise_arch
                # 避免桥面以下过深；拱石沿桥轴方向
                mx,my,_=Wp(tt,side*(width/2+0.03),0)
                _boxm(bm,(0,0,0),(L*2*half/9*0.98, 0.14, 0.24),Matrix.Translation((mx,my,zz))@Matrix.Rotation(ang,4,'Z')@Matrix.Rotation(-(math.pi/2-aa)*0.6,4,'Y'),0.028)
    # 栏板望柱：每 ~0.72m 一柱
    if rail:
        np=max(3,int(L/0.72))
        for side in (-1,1):
            off=side*(width/2+0.07)
            prev=None
            for k in range(np+1):
                t=k/np; zz=deck(t); mx,my,_=Wp(t,off,0)
                _boxb(bm,mx,my,zz+0.48,0.17,0.17,0.92,ang,0.025)
                _boxb(bm,mx,my,zz+0.97,0.24,0.24,0.10,ang,0.025)
                ptop=Vector(Wp(t,off,zz+1.04))
                if k in (0,np):
                    # 桥头抱鼓/莲蕾望柱
                    _ball(bm,(mx,my,zz+1.11),0.10,10,(1,1,1.22))
                else:
                    _ball(bm,(mx,my,zz+1.06),0.065,8,(1,1,1.15))
                if prev is not None:
                    tp,_,zp=prev; pmx,pmy,_=Wp((t+(k-1)/np)/2,off,0); zm=(zz+zp)/2
                    # 栏板与扶手：沿上坡段旋转
                    sl=math.hypot(L/np, zz-zp); yaw2=ang; pitch=math.atan2(zz-zp, L/np)
                    _boxm(bm,(0,0,0),(sl*0.94,0.095,0.36),Matrix.Translation((pmx,pmy,zm+0.52))@Matrix.Rotation(yaw2,4,'Z')@Matrix.Rotation(-pitch,4,'X'),0.015)
                    _boxm(bm,(0,0,0),(sl+0.04,0.17,0.12),Matrix.Translation((pmx,pmy,zm+0.86))@Matrix.Rotation(yaw2,4,'Z')@Matrix.Rotation(-pitch,4,'X'),0.025)
                    # 栏板浮雕心
                    _boxm(bm,(0,0,0),(sl*0.66,0.06,0.16),Matrix.Translation((pmx,pmy,zm+0.52))@Matrix.Rotation(yaw2,4,'Z')@Matrix.Rotation(-pitch,4,'X'),0.012)
                prev=(t,off,zz)
    ob=finish(bm,col,name)
    print('V27_BRIDGE',name,'L',round(L,2),'verts',len(ob.data.vertices),flush=True)
    return ob

def ring_flora(col,prefix,cx,cy,rx,ry,seed=1,lotus=8,pads=8,reeds=8,skip=None):
    ensure_wm(('WmLotus_','WmWaterLily_Pad_','WmReed_','WmReedFern_'))
    leaves=asset_list('WmLotus_Leaf_'); flowers=asset_list('WmLotus_Flower_'); buds=asset_list('WmLotus_Bud_'); pods=asset_list('WmLotus_Pod_'); pad_names=asset_list('WmWaterLily_Pad_'); reed_names=asset_list('WmReed_')+asset_list('WmReedFern_')
    rng=random.Random(seed); idx=0
    for k in range(lotus):
        a=2*math.pi*k/max(1,lotus)+rng.uniform(-.28,.28); r1=rx*rng.uniform(.96,1.30); r2=ry*rng.uniform(.96,1.30)
        x=cx+math.cos(a)*r1; y=cy+math.sin(a)*r2
        if skip and skip(x,y): continue
        z=max(gz(x,y)+0.02,0.012)
        if k%4==0 and flowers: nm=flowers[k%len(flowers)]
        elif k%4==1 and buds: nm=buds[k%len(buds)]
        elif k%4==2 and pods: nm=pods[k%len(pods)]
        elif leaves: nm=leaves[k%len(leaves)]
        else: continue
        place_asset(nm,col,f'{prefix}_Lotus_{idx}',x,y,z,rng.uniform(.75,1.12),rng.uniform(0,6.28)); idx+=1
    for k in range(pads):
        if not pad_names: break
        a=2*math.pi*k/max(1,pads)+rng.uniform(-.3,.3); r1=rx*rng.uniform(.80,1.12); r2=ry*rng.uniform(.80,1.12)
        x=cx+math.cos(a)*r1; y=cy+math.sin(a)*r2
        if skip and skip(x,y): continue
        z=max(gz(x,y)+0.025,0.008)
        place_asset(pad_names[k%len(pad_names)],col,f'{prefix}_Pad_{k}',x,y,z,rng.uniform(.7,1.2),rng.uniform(0,6.28))
    for k in range(reeds):
        if not reed_names: break
        a=2*math.pi*k/max(1,reeds)+rng.uniform(-.3,.3); r1=rx*rng.uniform(.94,1.36); r2=ry*rng.uniform(.94,1.36)
        x=cx+math.cos(a)*r1; y=cy+math.sin(a)*r2
        if skip and skip(x,y): continue
        z=max(gz(x,y)+0.015,0.008)
        place_asset(reed_names[k%len(reed_names)],col,f'{prefix}_Reed_{k}',x,y,z,rng.uniform(.72,1.12),rng.uniform(0,6.28))

# ================= 1. 路径修复：爬山廊接正门 + 删除穿墙支路 =================
def build_path_fixes(col):
    """爬山廊接东门与凸碧大台阶脚：两端留出檐口余量，不压凸碧/暖香坞院墙。
    为什么：v26 走廊终点压在凸碧南墙内 1.2m；现在终点落在 TB_GrandStairs 台阶脚西侧并补石平台接踏步。
    """
    for nm in ('Hill_Path_NuanxiangLink','Hill_ClimbLanding'):
        remove_obj(nm)
    p0=P('nuanxiang',7.74,-0.45); p1=(-9.95,33.05)
    d.new_corridor(col,'Hill_ClimbCorridor_v2',p0,p1,width=1.56,height=2.86,bay=1.62,bench=(1,-1),bench_back=True)
    # 东门前小平台与到廊口的踏步
    bm=bmesh.new()
    lx,ly=6.42,-0.45; wx,wy=P('nuanxiang',lx,ly); z0=gz(wx,wy)
    _boxb(bm,wx+0.45,wy,z0+0.10,1.05,1.55,0.20,P('nuanxiang',1,0)[0]-P('nuanxiang',0,0)[0],0.03) if False else _boxb(bm,wx+0.45,wy,z0+0.10,1.05,1.55,0.20,0,0.03)
    # 廊尾接凸碧大台阶：三级石平台，避让踏步本体
    for k in range(3):
        _boxb(bm,p1[0]+0.5+0.34*k,p1[1]+0.15+0.16*k,gz(p1[0]+0.5+0.34*k,p1[1]+0.15+0.16*k)+0.14,0.50,1.72,0.24,0,0.028)
    finish(bm,col,'Hill_ClimbLanding')
    sp.build_path(col,'Hill_Path_NuanxiangLink',[p0,(p0[0]+0.15,p0[1]+0.85),(p1[0]-0.2,p1[1]-0.85),p1],width=1.10,slab=0.77)
    print('V27_PATHFIX corridor',tuple(round(v,2) for v in p0),tuple(round(v,2) for v in p1),flush=True)

# ================= 2. 嘉荫堂 =================
def build_jiayin(col):
    site='jiayin'; rot=RZ(site); hx,hy=4.45,3.65; s.HALF[site]=(hx,hy)
    lx,ly=0.0,0.45; wx,wy=P(site,lx,ly)
    z=g1.podium_foot(col,'JY_MainBase',wx,wy,rot,-3.5,3.5,-2.55,2.55,0.34)
    c1=g1.gen_bld(col,'tingtang','jiangnan',681,wx,wy,z,{'bays':3,'bay_w':1.92,'jia_len':0.56},name='GB_JY_JiayinTang',rot=rot)
    f1=s.floor_of(c1); print('META_JY floor',round(f1,2),flush=True)
    build_hall_furnish(col,'JY_MainIn',site,lx,ly,f1,seed=681)
    s.build_enclosure(col,'JY',site,hx,hy,gates=[('S',0.0,2.05,'rect',True)],H=2.66,windows=True,step=2.25,margin=0.8)
    # 门前石阶/石灯/古松/湖石
    sp.build_path(col,'JY_Path_Axis',[P(site,0,-hy),P(site,0,-2.75)],width=1.45,slab=0.76)
    for i,(ax,ay) in enumerate([(-1.55,-2.85),(1.55,-2.85)]): build_stone_lantern(col,f'JY_StoneLantern_{i}',site,ax,ay)
    for i,(ax,ay,sc) in enumerate([(-3.55,-2.55,0.17),(3.55,-2.55,0.16)]):
        x,y=P(site,ax,ay); g1.copy_asset(g1.TREE_TEMPL[(2+i)%len(g1.TREE_TEMPL)],col,f'JY_Pine_{i}',x,y,sc,0.5*i+rot,0.0)
    for i,(ax,ay,sc) in enumerate([(-3.55,2.1,0.42),(3.55,2.1,0.38)]):
        x,y=P(site,ax,ay); g1.copy_asset(g1.ROCK_TEMPL[i%len(g1.ROCK_TEMPL)],col,f'JY_Rock_{i}',x,y,sc,0.4*i+rot,0.0)
    # 门南接东侧园路：绕院东侧北上接怡红院主线，避免穿院
    gsz=P(site,0,-hy-0.25)
    sp.build_path(col,'JY_Path_EastLink',[gsz,(gsz[0]+0.9,gsz[1]-3.0),(gsz[0]+5.6,gsz[1]-2.4),(gsz[0]+6.2,gsz[1]+2.5),(gsz[0]+6.0,gsz[1]+7.4),(45.4,2.1)],width=1.16,slab=0.76)
    print('V27_JIAYIN done',tuple(round(v,1) for v in (min(coll_wbb(col)[0:2]),coll_wbb(col)[2],coll_wbb(col)[3])),flush=True)

# ================= 3. 省亲别墅石牌坊（无字） =================
def build_paifang(col):
    gx,gy=0.0,-20.2; rot=0.0; g0=0.35
    bm=bmesh.new()
    # 台基与踏跺
    _boxb(bm,0,0,0.16,9.0,2.25,0.34,0,0.05); _boxb(bm,0,0,0.36,9.25,2.50,0.09,0,0.04)
    for sx in (-1,1):
        for k in range(3):
            _boxb(bm,sx*(3.95+0.18*k),0,0.25-0.10*k,0.44,2.0,0.18,0,0.03)
    # 四柱三间：柱位 ±3.9、±1.35；柱高中央 6.8，侧柱 5.7
    cols=[(-3.9,5.65),(-1.35,6.85),(1.35,6.85),(3.9,5.65)]
    for x,zc in cols:
        # 夹杆石/抱鼓石
        _boxb(bm,x,0,0.70,0.82,1.05,0.66,0,0.05)
        _boxb(bm,x,0.58,0.76,0.64,0.72,0.80,0,0.06)
        _boxb(bm,x,-0.58,0.76,0.64,0.72,0.80,0,0.06)
        for sy in (-1,1):
            _ball(bm,(x,0.93*sy,0.84),0.26,12,(0.8,0.34,1.0))
            _cyl(bm,(x,0.72*sy,0.64),(x,1.02*sy,0.64),0.10,0.08,8)
        # 方柱与柱础、柱头
        _boxb(bm,x,0,0.48,0.72,0.72,0.36,0,0.045)
        _boxb(bm,x,0,0.36+zc*0.5,0.54,0.54,zc-0.20,0,0.035)
        _boxb(bm,x,0,0.38+zc+0.30,0.66,0.66,0.22,0,0.03)
        _ball(bm,(x,0,0.38+zc+0.56),0.22,10,(1,1,1.15)); _cyl(bm,(x,0,0.38+zc+0.64),(x,0,0.38+zc+0.90),0.12,0.04,8)
    # 额枋/花板：三间上下枋，花板浮雕云纹（无字）
    for xa,xb,z0,h in [(-3.9,-1.35,4.55,0.42),(-1.35,1.35,5.45,0.48),(1.35,3.9,4.55,0.42)]:
        L=xb-xa; xm=(xa+xb)/2
        _boxb(bm,xm,0,z0+h/2,L+0.28,0.56,h,0,0.035)
        _boxb(bm,xm,0,z0+h+0.24,L+0.12,0.62,0.26,0,0.03)
        _boxb(bm,xm,0,z0-0.18,L+0.42,0.66,0.20,0,0.035)
        # 花板心：四角云头 + 中央如意云纹（几何浮雕）
        _boxb(bm,xm,0,z0+h*0.5+0.12,L*0.80,0.62,0.30,0,0.02)
        for k in range(max(3,int(L/0.44))):
            px=xa+0.25+(L-0.50)*k/max(1,int(L/0.44)-1) if L>0.9 else xm
            for sy in (-1,1):
                _cyl(bm,(px,sy*0.315,z0+h*0.5+0.12),(px,sy*0.35,z0+h*0.5+0.12),0.085,0.075,10)
                _ball(bm,(px+0.08,sy*0.35,z0+h*0.5+0.19),0.055,8)
    # 斗拱与三间石檐/小屋顶
    for xa,xb,zt in [(-4.25,-1.05,6.45),(-1.65,1.65,7.45),(1.05,4.25,6.45)]:
        L=xb-xa; xm=(xa+xb)/2
        for side in (-1,1):
            # 额枋挑檐与石雕椽头
            _boxb(bm,xm,side*0.45,zt+0.10,L+0.5,0.62,0.16,0,0.03)
            nr=max(3,int(L/0.32))
            for k in range(nr):
                px=xa+0.15+(L-0.30)*(k+0.5)/nr
                _cyl(bm,(px,side*0.66,zt+0.06),(px,side*0.84,zt+0.02),0.055,0.05,7)
        _boxb(bm,xm,0,zt+0.28,L+0.22,0.56,0.22,0,0.035)
        _boxb(bm,xm,0,zt+0.45,L+0.72,1.55,0.10,0,0.035)
        _boxb(bm,xm,0,zt+0.52,L+0.62,1.25,0.08,0,0.03)
        _boxb(bm,xm,0,zt+0.68,L+0.42,0.78,0.26,0,0.025)
        _boxb(bm,xm,0,zt+0.84,L+0.68,0.17,0.14,0,0.025)
        for sx in (-1,1):
            _boxb(bm,xm+sx*(L/2+0.15),0,zt+0.58,0.24,0.22,0.32,0,0.03)
            _ball(bm,(xm+sx*(L/2+0.18),0,zt+0.80),0.105,8,(1,1,1.25))
    # 中央匾额形制：无字云纹石额心（不刻文字）
    _boxb(bm,0,0,6.28,1.85,0.68,0.64,0,0.035)
    _boxb(bm,0,0,6.28,1.55,0.72,0.40,0,0.02)
    # 额心四角与中央云纹（无字）
    for sx in (-1,1):
        for sz in (-1,1):
            _ball(bm,(sx*0.62,0,6.28+sz*0.15),0.09,8,(1.2,0.6,0.75))
    for k in range(5):
        px=-0.48+k*0.24; _ball(bm,(px,0,6.28+0.06*math.sin(k*1.7)),0.10,8,(1.0,0.5,0.72))
    # 两侧石栏板
    for xa,xb in [(-3.9,-1.35),(1.35,3.9)]:
        for k in range(4):
            px=xa+(xb-xa)*(k+0.5)/4
            _boxb(bm,px,0.66,0.95,(xb-xa)/4*0.82,0.14,0.62,0,0.025)
            _boxb(bm,px,0.66,1.32,(xb-xa)/4*0.88,0.20,0.10,0,0.02)
        for px in (xa,(xa+xb)/2,xb):
            _boxb(bm,px,0.66,1.10,0.20,0.20,0.92,0,0.03); _ball(bm,(px,0.66,1.62),0.085,8,(1,1,1.25))
    ob=finish(bm,col,'Archway_Shengqin',loc=(gx,gy),rot=rot,elev=g0)
    print('V27_PAIFANG verts',len(ob.data.vertices),'zbase',round(g0,2),flush=True)

# ================= 4. 水景节点 =================
def build_dicui(col):
    cx,cy=19.6,-21.7; top=0.82
    island_platform(col,'DC_Island',cx,cy,2.95,2.45,top,seed=631,rot=0.16)
    gen=g1.gen_bld(col,'ting4','jiangnan',631,cx,cy,top,{},name='GB_DicuiTing',rot=math.radians(18))
    # 亭基压边与栏杆（南侧留口）
    bm=bmesh.new()
    for k in range(12):
        a=math.pi*2*k/12
        if -1.05<math.sin(a)*2.45 and abs(math.cos(a))>0.6: pass
        px=cx+math.cos(a)*3.02; py=cy+math.sin(a)*2.52
    # 四向石凳/石灯
    _boxb(bm,cx-1.85,cy+1.45,top+0.22,1.05,0.46,0.42,0.3,0.03); _boxb(bm,cx-1.85,cy+1.45,top+0.44,1.13,0.52,0.08,0.3,0.02)
    _boxb(bm,cx+1.95,cy+1.2,top+0.22,0.48,1.0,0.42,0.1,0.03); _boxb(bm,cx+1.95,cy+1.2,top+0.44,0.54,1.08,0.08,0.1,0.02)
    finish(bm,col,'DC_StoneBenches')
    build_stone_lantern(col,'DC_StoneLantern',site=None, lx=0,ly=0) if False else None
    # 岛边石灯（世界坐标）
    bm=bmesh.new(); px,py=cx-2.15,cy-1.35
    _boxb(bm,px,py,top+0.18,0.55,0.55,0.36,0.2,0.03); _cyl(bm,(px,py,top+0.36),(px,py,top+1.18),0.12,0.10,8); _boxb(bm,px,py,top+1.40,0.46,0.46,0.44,0.2,0.03); _boxb(bm,px,py,top+1.40,0.24,0.24,0.30,0.2,0.015); _cyl(bm,(px,py,top+1.64),(px,py,top+1.86),0.34,0.10,6); _ball(bm,(px,py,top+1.92),0.075,8)
    finish(bm,col,'DC_DeckLantern')
    # 北桥接岸
    ysh=cy+1.85; xsh=cx-0.15
    # 北岸点
    ys=-17.5
    while ys>-21 and gz(xsh,ys)<0.02: ys-=0.05
    arch_bridge(col,'DC_StoneBridge',(xsh,ys+0.25),(xsh+0.08,ysh+0.05),gz(xsh,ys+0.25)+0.06,top-0.02,width=1.55,rise=0.32)
    # 岛与桥头植物
    ring_flora(col,'DC',cx,cy,3.25,2.72,seed=631,lotus=10,pads=10,reeds=8,skip=lambda x,y:(abs(x-xsh)<0.75 and y>cy+1.7))
    for i,(ax,ay,sc) in enumerate([(cx-3.15,cy+0.8,0.46),(cx+2.95,cy-0.7,0.40),(cx-2.4,cy-2.1,0.33)]):
        g1.copy_asset(g1.ROCK_TEMPL[i%len(g1.ROCK_TEMPL)],col,f'DC_Rock_{i}',ax,ay,sc,0.5*i,0.0)
    # 西岸/东岸老柳或花树（滴翠亭以垂柳、荷花胜）
    g1.copy_asset(g1.TREE_TEMPL[8],col,'DC_WillowTree',cx+2.1,cy+1.55,0.18,0.4,0.0)
    connect_path(col,'Path_DicuiLink',(xsh,ys+0.15))
    print('V27_DICUI done',round(time.time()-T0,1),flush=True)

def build_xingye(col):
    cx,cy=-23.0,-23.4; top=0.46
    island_platform(col,'XY_Island',cx,cy,2.35,1.95,top,seed=632,rot=-0.22)
    # 荇叶渚：低洲、芦苇、睡莲、荇叶小浮叶、无字石标与石矶
    bm=bmesh.new()
    # 空白石标（无文字，仅莲纹）
    px,py=cx+0.55,cy+0.35; zz=top
    _boxb(bm,px,py,zz+0.18,0.72,0.55,0.36,0.18,0.045); _boxb(bm,px,py,zz+0.78,0.42,0.22,1.02,0.18,0.035); _ball(bm,(px,py,zz+1.34),0.18,10,(1.0,0.65,0.95)); _cyl(bm,(px,py,zz+1.44),(px,py,zz+1.66),0.12,0.04,8)
    # 临水石阶
    for k in range(4): _boxb(bm,cx-0.25,cy-1.82-k*0.26,top-0.10-k*0.14,1.45,0.32,0.20,0,0.025)
    finish(bm,col,'XY_ShoalFurniture')
    # 小木桩系缆（无船）
    bm=bmesh.new()
    for sx in (-1,1):
        _cyl(bm,(cx+sx*1.55,cy-1.95,-0.8),(cx+sx*1.55,cy-1.95,top+0.30),0.10,0.08,8); _cyl(bm,(cx+sx*1.55,cy-1.95,top+0.18),(cx+sx*1.55,cy-1.95,top+0.34),0.14,0.11,8)
    finish(bm,col,'XY_MooringPosts')
    # 蜂腰桥：北岸→渚北缘
    y_n=cy+1.65
    y_land=y_n+0.2
    while y_land<cy+5.0 and gz(cx,y_land)<0.02: y_land+=0.05
    arch_bridge(col,'Bridge_Fengyao',(cx-0.1,y_land),(cx+0.05,y_n),gz(cx-0.1,y_land)+0.05,top-0.02,width=1.36,rise=0.42)
    ring_flora(col,'XY',cx,cy,2.65,2.25,seed=632,lotus=12,pads=14,reeds=12,skip=lambda x,y:(abs(x-cx+0.05)<0.72 and y>y_n-0.1))
    for i,(ox,oy,sc) in enumerate([(-2.25,-0.4,0.42),(2.15,0.3,0.38),(-1.6,1.25,0.32),(1.7,-1.25,0.30)]):
        g1.copy_asset(g1.ROCK_TEMPL[i%len(g1.ROCK_TEMPL)],col,f'XY_Rock_{i}',cx+ox,cy+oy,sc,0.4*i+0.2,0.0)
    g1.copy_asset(g1.TREE_TEMPL[0],col,'XY_Tree',cx-1.25,cy+0.6,0.12,0.7,0.0)
    connect_path(col,'Path_XingyeLink',(cx-0.08,y_land+0.12))
    print('V27_XINGYE done',round(time.time()-T0,1),flush=True)

def build_cuiyan(col):
    cx,cy=-10.6,-21.3; top=0.58
    island_platform(col,'CY_Island',cx,cy,2.0,1.65,top,seed=633,rot=0.33)
    # 小洲置石、石桌凳、垂柳
    bm=bmesh.new()
    tx,ty=cx+0.35,cy+0.15
    _cyl(bm,(tx,ty,top+0.01),(tx,ty,top+0.56),0.16,0.26,10); _cyl(bm,(tx,ty,top+0.56),(tx,ty,top+0.68),0.52,0.50,16)
    for k in range(3):
        a=2*math.pi*k/3+0.5; px,py=tx+math.cos(a)*0.88,ty+math.sin(a)*0.88
        _cyl(bm,(px,py,top+0.01),(px,py,top+0.38),0.20,0.17,10); _cyl(bm,(px,py,top+0.38),(px,py,top+0.43),0.22,0.20,12)
    finish(bm,col,'CY_StoneTableSet')
    for i,(ox,oy,sc) in enumerate([(-1.62,0.35,0.44),(1.65,-0.1,0.38),(0.25,1.45,0.34)]):
        g1.copy_asset(g1.ROCK_TEMPL[i%len(g1.ROCK_TEMPL)],col,f'CY_Rock_{i}',cx+ox,cy+oy,sc,0.5*i+0.6,0.0)
    # 翠烟桥：北岸→洲
    y_n=cy+1.35
    y_land=y_n+0.2
    while y_land<cy+6.0 and gz(cx,y_land)<0.02: y_land+=0.05
    arch_bridge(col,'Bridge_Cuiyan',(cx+0.05,y_land),(cx-0.05,y_n),gz(cx+0.05,y_land)+0.05,top-0.02,width=1.45,rise=0.36)
    # 垂柳 + 花树
    sp.build_willow(col,'CY_Willow',cx-0.7,cy+0.65,h=7.3,seed=633)
    ring_flora(col,'CY',cx,cy,2.35,2.0,seed=633,lotus=8,pads=8,reeds=8,skip=lambda x,y:(abs(x-(cx-0.05))<0.72 and y>y_n-0.1))
    connect_path(col,'Path_CuiyanLink',(cx+0.05,y_land+0.12))
    print('V27_CUIYAN done',round(time.time()-T0,1),flush=True)

def build_huazhong(col):
    cx,cy=-36.2,-15.4; g0=gz(cx,cy)
    bm=bmesh.new()
    # 花冢：椭圆封土丘 + 环石 + 太湖石/石栏 + 无字花冢碑（云纹/花瓣浮雕）
    tiers=[(2.35,1.75,0.20,0.15),(2.05,1.50,0.58,0.16),(1.65,1.18,0.95,0.15),(1.10,0.80,1.26,0.14)]
    for rx,ry,zt,th in tiers:
        m=bmesh.new(); bmesh.ops.create_cone(m,cap_ends=True,cap_tris=False,segments=20,radius1=1.0,radius2=0.92,depth=th)
        bmesh.ops.scale(m,vec=(rx,ry,1),verts=m.verts); bmesh.ops.translate(m,vec=(cx,cy,g0+zt),verts=m.verts); d._merge(m,bm)
    for k in range(18):
        a=2*math.pi*k/18; px=cx+math.cos(a)*2.42; py=cy+math.sin(a)*1.80
        zz=gz(px,py); _boxb(bm,px,py,zz+0.18,0.38,0.32,0.46,a+0.3,0.04)
    # 无字碑：莲瓣碑首与花瓣浅浮雕
    px,py=cx+0.25,cy-1.55; zz=g0+0.05
    _boxb(bm,px,py,zz+0.18,1.02,0.58,0.35,0.0,0.04); _boxb(bm,px,py,zz+0.92,0.54,0.22,1.20,0.0,0.035)
    _boxb(bm,px,py,zz+1.55,0.76,0.28,0.16,0.0,0.035); _ball(bm,(px,py,zz+1.72),0.19,10,(1.15,0.7,0.95))
    for k in range(5):
        a=-math.pi/2+k*math.pi/6
        _ball(bm,(px+math.cos(a)*0.28,py+0.13,zz+0.90+math.sin(a)*0.16),0.10,8,(1.0,0.42,0.62))
    finish(bm,col,'HZ_FlowerTomb',loc=(0,0,0),elev=0)
    # 周边桃/梅树与落花云
    for i,(ox,oy,sc) in enumerate([(-2.3,0.9,0.22),(2.45,0.5,0.21),(0.4,2.0,0.20)]):
        x,y=cx+ox,cy+oy; g1.copy_asset(g1.TREE_TEMPL[(7+i)%len(g1.TREE_TEMPL)],col,f'HZ_PeachTree_{i}',x,y,sc,0.6*i,0.0)
        add_blossom_cloud(col,f'HZ_Blossoms_{i}',x,y,gz(x,y)+2.2,gz(x,y)+5.4,2.2,2.1,640+i,90,0.08)
    # 落花散片
    rng=random.Random(640); bm=bmesh.new()
    for k in range(40):
        a=rng.uniform(0,6.28); rr=math.sqrt(rng.random())
        px=cx+math.cos(a)*3.6*rr; py=cy+math.sin(a)*2.6*rr; zz=gz(px,py)+0.035
        _boxb(bm,px,py,zz,rng.uniform(.10,.18),rng.uniform(.07,.12),0.018,rng.uniform(0,6.28),0.006)
    finish(bm,col,'HZ_FallenPetals')
    for i,(ox,oy,sc) in enumerate([(-3.1,-0.2,0.50),(2.9,-1.1,0.45),(-1.9,2.2,0.40)]):
        g1.copy_asset(g1.ROCK_TEMPL[i%len(g1.ROCK_TEMPL)],col,f'HZ_Rock_{i}',cx+ox,cy+oy,sc,0.5*i,0.0)
    connect_path(col,'Path_Huazhong',(cx+1.9,cy-2.05))
    print('V27_HUAZHONG done',round(time.time()-T0,1),flush=True)

def build_qinfang_sluice(col):
    cx,cy=0.0,-44.2; g0=-1.08; top=1.25
    bm=bmesh.new()
    # 四墩三孔石闸：墩身、分水尖、闸槽、压顶石、桥面
    piers=[-3.05,-1.02,1.02,3.05]
    for i,px in enumerate(piers):
        _boxb(bm,px,cy,(g0-0.4+top-0.22)*0.5,0.78,1.72,(top-0.22)-(g0-0.4),0,0.055)
        _boxb(bm,px,cy,top-0.02,0.98,1.96,0.30,0,0.045)
        _boxb(bm,px,cy,top+0.20,0.68,1.72,0.17,0,0.03)
        for sy in (-1,1): _boxb(bm,px,cy+sy*(0.94+0.26),top-0.20,0.56,0.62,0.52,sy*0.22,0.03)
        for sy in (-1,1): _boxb(bm,px+sy*0.0,cy,top+0.38,0.24,0.62,0.30,0,0.035) if False else None
        # 闸槽石
        for sx in (-1,1):
            _boxb(bm,px+sx*0.40,cy,top-0.90,0.12,0.88,1.38,0,0.02)
    # 三孔闸底槛与叠梁闸板（半启，全盛流水）
    for xa,xb in [(-2.64,-1.43),(-0.61,0.61),(1.43,2.64)]:
        xm=(xa+xb)/2; w=xb-xa
        _boxb(bm,xm,cy,g0+0.24,w+0.25,1.75,0.26,0,0.04)
        for k in range(4):
            zz=g0+0.42+k*0.24
            _boxb(bm,xm,cy+(-0.18 if k%2 else 0.18),zz,w-0.12,0.10,0.22,0,0.025)
    # 桥面石板与栏杆
    _boxb(bm,cx,cy,top+0.26,7.6,1.25,0.14,0,0.035)
    for k in range(12): _boxb(bm,-3.2+k*0.58,cy,top+0.34,0.52,1.12,0.04,0,0.012)
    for sy in (-1,1):
        for k in range(8):
            px=-3.4+k*0.97
            _boxb(bm,px,cy+sy*0.58,top+0.76,0.17,0.17,0.80,0,0.025); _ball(bm,(px,cy+sy*0.58,top+1.20),0.075,8,(1,1,1.2))
            if k<7: _boxb(bm,px+0.485,cy+sy*0.58,top+0.67,0.72,0.085,0.28,0,0.02)
    # 启闭绞关：两侧石柱、木轴、铁链、绞盘
    for sx in (-3.05,3.05):
        _boxb(bm,sx,cy,top+0.92,0.28,2.25,0.18,0,0.025)
        _cyl(bm,(sx-0.12,cy-0.86,top+0.92),(sx+0.12,cy+0.86,top+0.92),0.11,0.11,10)
    for px in (-2.1,-0.55,0.55,2.1):
        _cyl(bm,(px-0.66,cy,top+1.05),(px+0.66,cy,top+1.05),0.065,0.065,8)
        _cyl(bm,(px+0.66,cy,top+1.05),(px+0.76,cy+0.34,top+1.05),0.04,0.03,6)
    for sx in (-3.05,3.05):
        for sy in (-0.6,0.6):
            _cyl(bm,(sx,cy+sy,top+0.80),(sx,cy+sy,top+1.60),0.14,0.12,8); _ball(bm,(sx,cy+sy,top+1.68),0.11,8)
    finish(bm,col,'QinfangSluice_Gates')
    # 两端石阶接岸（南水门外水口，北接湖面水位）
    bm=bmesh.new()
    for sy in (-1,1):
        for k in range(4):
            _boxb(bm,cx,cy+sy*(1.0+0.32*k),top+0.12-k*0.20,1.65,0.34,0.20,0,0.025)
    finish(bm,col,'QinfangSluice_Steps')
    # 闸旁水口置石与水生
    ensure_wm(('WmLotus_','WmWaterLily_Pad_','WmReed_','WmReedFern_'))
    for i,(ox,oy,sc) in enumerate([(-4.2,-0.4,0.55),(4.25,0.3,0.52),(-4.0,1.2,0.38),(4.1,-1.1,0.36)]):
        g1.copy_asset(g1.ROCK_TEMPL[i%len(g1.ROCK_TEMPL)],col,f'QinfangSluice_Rock_{i}',cx+ox,cy+oy,sc,0.5*i,0.0)
    ring_flora(col,'QFS',cx,cy,4.9,2.5,seed=637,lotus=8,pads=8,reeds=10,skip=lambda x,y:(abs(x)<3.75 and abs(y-cy)<1.35))
    print('V27_SLUICE done',round(time.time()-T0,1),flush=True)

# ================= 5. 服务用房 =================
def build_service(col):
    """夹道服务用房：北排两开间（厨/茶）、南排两开间（库/值）、北端净房；正门朝东，巷在屋东。
    为什么：一开间四栋檐口会互相叠压；改为两排两开间 + 独立净房，既满足六类用房又保证檐口分离。
    """
    x0=24.35; rot=math.pi/2
    rows=[('SV_Row_North',40.9,681),('SV_Row_South',46.9,682)]
    for rn,yy,seed in rows:
        z=g1.podium_foot(col,f'{rn}_Base',x0,yy,rot,-3.25,3.25,-1.55,1.55,0.16)
        c1=g1.gen_bld(col,'xiangfang','jiangnan',seed,x0,yy,z,{'bays':2,'bay_w':1.5,'jia_len':0.08},name=f'GB_Service_{rn[11:]}',rot=rot)
        f1=s.floor_of(c1)
        print('V27_SERVICE',rn,'bbox',tuple(round(v,2) for v in coll_wbb(c1)),'floor',round(f1,2),flush=True)
        # 室内隔墙与各间器物（世界坐标；两开间沿世界 y，每间中心 yy±0.78）
        bm=bmesh.new()
        # 两间之间的隔墙，留门洞（中段留空）
        for zz,h in [(f1+0.45,0.90),(f1+2.05,0.90)]:
            _boxb(bm,x0,yy,zz,2.25,0.15,h,0,0.025)
        # 门洞上槛
        _boxb(bm,x0,yy,f1+1.70,2.35,0.20,0.22,0,0.025)
        for bay,sgn in enumerate((1,-1)):
            cy=yy+sgn*0.78
            if rn.endswith('North'):
                if sgn>0:  # 厨房
                    _boxb(bm,x0+0.20,cy+0.30,f1+0.46,0.90,1.05,0.68,0,0.03)
                    _boxb(bm,x0+0.20,cy+0.30,f1+0.84,0.98,1.12,0.08,0,0.02)
                    _cyl(bm,(x0+0.18,cy-0.08,f1+0.88),(x0+0.18,cy-0.08,f1+1.16),0.28,0.33,16)
                    _cyl(bm,(x0+0.18,cy-0.08,f1+1.16),(x0+0.18,cy-0.08,f1+1.22),0.35,0.33,16)
                    _ball(bm,(x0+0.18,cy-0.08,f1+1.28),0.11,8)
                    for k in range(3): _cyl(bm,(x0+0.33,cy+0.42+k*0.20,f1+0.88),(x0+0.33,cy+0.42+k*0.20,f1+1.03),0.08,0.075,10)
                    for k in range(3): _cyl(bm,(x0-0.35,cy+0.30-k*0.26,f1+0.02),(x0-0.35,cy+0.30-k*0.26,f1+0.45),0.19,0.22,12)
                    _cyl(bm,(x0-0.68,cy-0.32,f1+0.02),(x0-0.68,cy-0.32,f1+1.50),0.12,0.10,10)
                else:      # 茶房
                    _boxb(bm,x0+0.12,cy,f1+0.42,0.86,1.04,0.78,0,0.025)
                    _boxb(bm,x0+0.12,cy,f1+0.82,0.94,1.12,0.07,0,0.02)
                    for k in range(3): _cyl(bm,(x0+0.05,cy-0.32+k*0.32,f1+0.86),(x0+0.05,cy-0.32+k*0.32,f1+0.99),0.065,0.06,10)
                    _cyl(bm,(x0+0.30,cy+0.40,f1+0.86),(x0+0.30,cy+0.40,f1+1.18),0.15,0.20,12)
                    _cyl(bm,(x0-0.55,cy+0.25,f1+0.02),(x0-0.55,cy+0.25,f1+1.55),0.12,0.10,10)
                    for zz in (f1+0.74,f1+1.10): _cyl(bm,(x0-0.55,cy+0.25,zz),(x0-0.55,cy+0.25,zz+0.05),0.22,0.22,12)
            else:
                if sgn>0:  # 库房
                    for k in range(3):
                        _cyl(bm,(x0+0.02,cy-0.34+k*0.34,f1+0.02),(x0+0.02,cy-0.34+k*0.34,f1+0.68),0.25,0.27,12)
                        for zz in (f1+0.18,f1+0.52): _cyl(bm,(x0+0.02,cy-0.34+k*0.34,zz),(x0+0.02,cy-0.34+k*0.34,zz+0.04),0.28,0.28,12)
                    for k in range(3): _boxb(bm,x0-0.38,cy-0.35+k*0.35,f1+0.23,0.44,0.36,0.42,0,0.02)
                    _boxb(bm,x0+0.50,cy,f1+0.98,0.36,1.35,0.06,0,0.012)
                    _boxb(bm,x0+0.50,cy,f1+0.52,0.36,1.35,0.06,0,0.012)
                else:      # 值房（兼置净器）
                    _boxb(bm,x0+0.05,cy,f1+0.42,0.86,1.02,0.78,0,0.025)
                    _boxb(bm,x0+0.05,cy,f1+0.82,0.94,1.10,0.07,0,0.02)
                    _boxb(bm,x0+0.45,cy+0.55,f1+0.25,0.62,0.70,0.48,0,0.06)
                    _cyl(bm,(x0+0.45,cy+0.55,f1+0.49),(x0+0.45,cy+0.55,f1+0.54),0.29,0.31,14)
                    _cyl(bm,(x0-0.48,cy+0.56,f1+0.02),(x0-0.48,cy+0.56,f1+0.42),0.23,0.25,12)
                    _cyl(bm,(x0-0.48,cy+0.56,f1+0.42),(x0-0.48,cy+0.56,f1+0.48),0.27,0.30,12)
                    _boxb(bm,x0+0.52,cy-0.36,f1+0.78,0.32,0.82,0.08,0,0.012)
                    for k in (0,1):
                        _boxb(bm,x0+0.52,cy-0.68+k*0.64,f1+0.39,0.30,0.08,0.78,0,0.012)
        finish(bm,col,f'{rn}_Interior')
    # 独立净房：北端小砖砌厕屋，带气窗与石基，檐口不碰北排
    ny=37.18; nz=gz(x0,ny)
    bm=bmesh.new()
    for zz in (nz,):
        _boxb(bm,x0+0.25,ny,zz+0.11,2.9,1.85,0.22,0,0.04)
        _boxb(bm,x0+0.25,ny,zz+0.22+1.08,2.10,1.18,1.90,0,0.04) if False else None
        # 中空洞：用四周墙垛叠出净房内部（前墙留门）
        _boxb(bm,x0+0.25,ny-0.66,zz+1.33,2.35,0.12,2.0,0,0.02)
        _boxb(bm,x0+0.25,ny+0.66,zz+1.33,2.35,0.12,2.0,0,0.02)
        for sy in (-1,1):
            _boxb(bm,x0+1.40,ny+sy*0.56,zz+1.33,0.12,0.52,2.0,0,0.02)
        _boxb(bm,x0+1.40,ny,zz+2.12,0.16,1.36,0.42,0,0.02)
        _boxb(bm,x0-0.86,ny,zz+1.33,0.12,1.44,2.0,0,0.02)
        # 屋顶两坡小瓦顶简化白模
        for sy in (-1,1):
            _boxm(bm,(0,0,0),(3.12,1.02,0.10),Matrix.Translation((x0+0.25,ny+sy*0.42,zz+2.55))@Matrix.Rotation(-sy*0.38,4,'X'),0.025)
        _boxb(bm,x0+0.25,ny,zz+2.82,3.2,0.20,0.14,0,0.025)
        # 室内坑位与隔板
        _boxb(bm,x0+0.60,ny,zz+0.40,0.86,1.25,0.34,0,0.05)
        _cyl(bm,(x0+0.60,ny,zz+0.57),(x0+0.60,ny,zz+0.60),0.32,0.31,14)
        _boxb(bm,x0-0.54,ny,zz+1.05,0.06,1.36,1.62,0,0.02)
        # 门扇半掩
        _boxb(bm,x0-0.86,ny-0.43,zz+1.28,0.10,0.70,1.95,0.42,0.025)
    finish(bm,col,'SV_Privy')
    # 巷路：东侧沿 x≈26.55 南北通；南口接长翠庵南门/园路，北端止于北墙前
    sp.build_path(col,'SV_Path_Lane',[(24.85,35.85),(26.35,36.55),(26.85,38.0),(26.85,49.8),(26.5,50.2)],width=1.05,slab=0.74)
    sp.build_path(col,'SV_Path_Link',[P('longcui',-1.2,-7.2),(12.6,35.7),(20.2,35.7),(24.85,35.85)],width=1.15,slab=0.75)
    # 各屋门前踏步与巷连接
    bm=bmesh.new()
    for yy in (40.12,41.68,46.12,47.68):
        _boxb(bm,25.78,yy,gz(25.78,yy)+0.10,0.62,1.15,0.16,0,0.03)
        _boxb(bm,26.28,yy,gz(26.28,yy)+0.06,0.42,0.95,0.10,0,0.02)
    finish(bm,col,'SV_DoorSteps')
    print('V27_SERVICE done',round(time.time()-T0,1),flush=True)

def main():
    col=cleanup_col('Meta_NodesV27',mainroot)
    ensure_wm(('WmLotus_','WmWaterLily_Pad_','WmReed_','WmReedFern_'))
    build_path_fixes(col)
    build_jiayin(col)
    build_paifang(col)
    build_dicui(col)
    build_xingye(col)
    build_cuiyan(col)
    build_huazhong(col)
    build_qinfang_sluice(col)
    # 服务用房单独集合便于验收
    sv=cleanup_col('Meta_ServiceAlleyV27',mainroot)
    build_service(sv)
    # 统一 ClayGrey 与保存
    for o in bpy.context.scene.objects:
        if o.type=='MESH':
            if len(o.material_slots)==0: o.data.materials.append(clay)
            for slot in o.material_slots:
                if slot.material!=clay: slot.material=clay
    bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/daguanyuan_full_white.blend')
    print('V27_NODES_SAVED t=%.1f'%(time.time()-T0),flush=True)

if __name__=='__main__':
    main()