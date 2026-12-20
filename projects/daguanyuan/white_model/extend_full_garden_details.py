# -*- coding: utf-8 -*-
"""v25 空间与内容残余补齐（上）：正门仪制、翠嶂山石、柳岸水生、潇湘馆、怡红院、蘅芜苑、
稻香村、藕香榭、沁芳亭桥、卷棚游廊、铺装细部。只修白模几何、全盛期、不做旧、不渲染。"""
import bpy,bmesh,math,random,sys,time,importlib
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
ROOT='/home/user/Doubao/chats/38454122521460994/blender-daguanyuan'
JIUYE='/home/user/Doubao/chats/38454122521460994/tools/jiuye-yingzao'
WHITE='/home/user/Doubao/chats/38454122521460994/guofeng-blender-modeling/projects/daguanyuan/white_model'
sys.path.insert(0,JIUYE); sys.path.insert(0,WHITE)
from jiuye_yingzao import catalog
from sampson_rooftiles import _ring_tube as _rt0
def _rt(bm,pts,radii,**kw):
    pts=[p if isinstance(p,Vector) else Vector(p) for p in pts]
    return _rt0(bm,pts,radii,**kw)
import extend_full_garden as g1
import extend_full_garden_spatial as sp
from garden_sites import SITES,P,RZ,C,rot2
T0=time.time(); clay=bpy.data.materials['ClayGrey']
ter=bpy.data.objects['Terrain_Main']; mw=ter.matrix_world
TBVH=BVHTree.FromPolygons([mw@v.co for v in ter.data.vertices],[tuple(p.vertices) for p in ter.data.polygons])
def gz(x,y):
    h=TBVH.ray_cast(Vector((x,y,60)),Vector((0,0,-1)),120); return h[0].z if h[0] else -0.45
def shore_y(x): return -14.9-0.0105*x*x
mainroot=bpy.data.collections.get('FullGarden') or bpy.context.scene.collection
def newcol(name,parent=None):
    c=bpy.data.collections.get(name)
    if c: return c
    c=bpy.data.collections.new(name); (parent or mainroot).children.link(c); return c
def _merge(m,dst):
    me=bpy.data.meshes.new('tmp'); m.to_mesh(me); m.free(); dst.from_mesh(me); bpy.data.meshes.remove(me)
def _boxb(bm,cx,cy,cz,sx,sy,sz,rotz=0.0,bev=0.0):
    m=bmesh.new(); bmesh.ops.create_cube(m,size=1.0); bmesh.ops.scale(m,vec=(sx,sy,sz),verts=m.verts)
    if bev>0: bmesh.ops.bevel(m,geom=list(m.edges),offset=bev,segments=1,affect='EDGES')
    if rotz: bmesh.ops.rotate(m,cent=(0,0,0),matrix=Matrix.Rotation(rotz,3,'Z'),verts=m.verts)
    bmesh.ops.translate(m,vec=(cx,cy,cz),verts=m.verts); _merge(m,bm)
def _boxm(bm,center,size,mat=None,bev=0.0):
    m=bmesh.new(); bmesh.ops.create_cube(m,size=1.0); bmesh.ops.scale(m,vec=size,verts=m.verts)
    if bev>0: bmesh.ops.bevel(m,geom=list(m.edges),offset=bev,segments=1,affect='EDGES')
    if mat: bmesh.ops.transform(m,matrix=mat,verts=m.verts)
    bmesh.ops.translate(m,vec=center,verts=m.verts); _merge(m,bm)
def _cyl(bm,a,b,r1,r2,segs=8,cap=True):
    a=Vector(a); b=Vector(b); d=b-a; L=d.length
    if L<1e-5: return
    m=bmesh.new(); bmesh.ops.create_cone(m,cap_ends=cap,cap_tris=False,segments=segs,radius1=r1,radius2=r2,depth=L)
    rot=Vector((0,0,1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
    bmesh.ops.transform(m,matrix=Matrix.Translation((a+b)*0.5)@rot,verts=m.verts); _merge(m,bm)
def _ball(bm,c,r,seg=10,scale=(1,1,1)):
    m=bmesh.new(); bmesh.ops.create_icosphere(m,subdivisions=2,radius=r)
    bmesh.ops.scale(m,vec=scale,verts=m.verts); bmesh.ops.translate(m,vec=c,verts=m.verts); _merge(m,bm)
def finish(bm,col,name,loc=None,rot=0.0,elev=None):
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces)); me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.clear(); me.materials.append(clay); ob=bpy.data.objects.new(name,me); col.objects.link(ob)
    if loc is not None: ob.location=(loc[0],loc[1],elev if elev is not None else 0.0); ob.rotation_euler=(0,0,rot)
    return ob
def del_collection_objs(names):
    for nm in names:
        for o in list(bpy.data.objects):
            if o.name==nm or o.name.startswith(nm+'.'):
                bpy.data.objects.remove(o,do_unlink=True)

# ---------- 从 WM 来源库追加可复用真实扫描资产 ----------
WM_ASSETS={}
def ensure_wm(prefixes):
    need=[]
    with bpy.data.libraries.load(ROOT+'/daguanyuan_wm.blend',link=False) as (df,dt):
        for n in df.objects:
            if any(n.startswith(p) for p in prefixes) and n not in bpy.data.objects:
                need.append(n)
        dt.objects=[n for n in df.objects if n in need]
    for o in dt.objects:
        if o: WM_ASSETS[o.name]=o
    for o in bpy.data.objects:
        if any(o.name.startswith(p) for p in prefixes) and o.type=='MESH':
            WM_ASSETS.setdefault(o.name,o)
def place_asset(name,col,new_name,x,y,zbase,scale=1.0,rot=0.0):
    src=WM_ASSETS.get(name) or bpy.data.objects.get(name)
    if src is None: return None
    ob=bpy.data.objects.new(new_name,src.data); col.objects.link(ob); ob.scale=Vector(src.scale)*scale; ob.rotation_euler=(0,0,rot); ob.location=(x,y,0)
    bpy.context.view_layer.update(); mn=min((ob.matrix_world@Vector(b)).z for b in ob.bound_box); ob.location.z=zbase-mn; return ob
def asset_list(prefix):
    return sorted([n for n in WM_ASSETS if n.startswith(prefix)])

# ================= 1. 正门仪制 =================
def build_entry_ceremony(col):
    gy=-12.6; doorx=-58.72; ptop=3.92
    # 门钉、铺首、门簪、门槛
    bm=bmesh.new()
    for y0 in (-13.58,-12.62):
        _boxb(bm,doorx+0.10,y0+0.48,4.98,0.10,0.93,2.28,0,0.015)
        for j in range(7):
            for i in range(5):
                zz=4.10+j*0.29; yy=y0+0.17+i*0.155
                _cyl(bm,(doorx+0.14,yy,zz),(doorx+0.205,yy,zz),0.045,0.035,10)
                _ball(bm,(doorx+0.205,yy,zz),0.043,8,(0.75,1,1))
    _boxb(bm,doorx+0.14,gy,4.04,0.16,2.30,0.12,0,0.015)
    # 铺首衔环
    for yy in (-13.15,-12.05):
        _cyl(bm,(doorx+0.15,yy,5.15),(doorx+0.24,yy,5.15),0.18,0.16,14)
        pts=[Vector((doorx+0.25,yy+math.cos(a)*0.16,5.02+math.sin(a)*0.17)) for a in [2*math.pi*k/16 for k in range(17)]]
        _rt(bm,pts,[0.028]*17,sides=7)
        _ball(bm,(doorx+0.27,yy,5.13),0.06,8)
    # 门簪四枚
    for yy in (-13.35,-12.95,-12.25,-11.85):
        _cyl(bm,(doorx+0.05,yy,6.60),(doorx+0.38,yy,6.60),0.095,0.085,8)
        _cyl(bm,(doorx+0.38,yy,6.60),(doorx+0.42,yy,6.60),0.115,0.095,8)
    finish(bm,col,'Entry_DoorStuds')
    # 门槛
    bm=bmesh.new(); _boxb(bm,doorx+0.12,gy,ptop+0.10,0.30,2.45,0.24,0,0.03); _boxb(bm,doorx+0.12,gy,ptop-0.03,0.42,2.7,0.06,0,0.02)
    finish(bm,col,'Entry_Threshold')
    # 门前四级石阶
    bm=bmesh.new()
    for k in range(4):
        xx=-57.05-k*0.34; zz=3.76-k*0.20
        _boxb(bm,xx,gy,zz-0.10,0.40,4.1,0.22,0,0.025)
        _boxb(bm,xx,gy,zz-0.02,0.46,4.2,0.05,0,0.018)
    finish(bm,col,'Entry_FrontSteps')
    # 抱鼓石一对
    bm=bmesh.new()
    for yy in (-14.95,-10.25):
        zg=gz(-56.2,yy)
        _boxb(bm,-56.35,yy,zg+0.24,0.62,0.78,0.48,0,0.04)
        _boxb(bm,-56.35,yy,zg+0.53,0.46,0.58,0.14,0,0.03)
        _cyl(bm,(-56.68,yy,zg+1.03),(-56.72,yy,zg+1.03),0.43,0.43,28)
        _cyl(bm,(-56.15,yy,zg+1.03),(-56.10,yy,zg+1.03),0.43,0.43,28)
        _rt(bm,[Vector((-56.65+math.cos(a)*0.28,yy,zg+1.03+math.sin(a)*0.28)) for a in [2*math.pi*k/18 for k in range(19)]],[0.035]*19,sides=7)
        _boxm(bm,(-56.4,yy,zg+0.78),(0.30,0.22,0.36),Matrix.Rotation(0.55,4,'Y'),0.025)
    finish(bm,col,'Entry_DrumStones')
    # 上马石两座（带踏步）
    bm=bmesh.new()
    for xx,yy,ang in [(-54.9,-18.25,0.1),(-53.9,-5.25,-0.2)]:
        zg=gz(xx,yy)
        _boxb(bm,xx,yy,zg+0.30,1.55,0.72,0.60,ang,0.04)
        _boxb(bm,xx+0.25,yy,zg+0.72,0.62,0.62,0.30,ang,0.025)
        _boxb(bm,xx+0.48,yy,zg+0.96,0.22,0.62,0.20,ang,0.02)
        for sx in (-0.95,-0.62):
            _boxb(bm,xx+sx,yy,zg+0.14,0.26,0.78,0.28,ang,0.025)
    finish(bm,col,'Entry_HorseStones')
    # 八字撇山影壁两段
    bm=bmesh.new()
    for yy,ang in [(-17.55,0.18),(-7.65,-0.18)]:
        # 沿门面方向（x）延伸的影壁墙
        zg=gz(-56.0,yy); c=math.cos(ang); s=math.sin(ang)
        cx=-56.0; cy=yy
        _boxb(bm,cx,cy,zg+1.10,2.25,0.30,2.40,math.pi/2+ang,0.035)
        _boxb(bm,cx,cy,zg+2.37,2.45,0.50,0.15,math.pi/2+ang,0.03)
        _boxb(bm,cx,cy,zg+0.22,2.35,0.46,0.44,math.pi/2+ang,0.03)
        # 中心套框
        _boxb(bm,cx,cy,zg+1.38,1.25,0.05,1.25,math.pi/2+ang,0.02)
        _boxb(bm,cx,cy,zg+1.38,0.92,0.06,0.92,math.pi/2+ang,0.015)
        _rt(bm,[Vector((cx+math.cos(a)*1.2,cy-math.sin(a)*1.2,zg+2.53)) for a in [0,math.pi]],[0.075,0.075],sides=7)
    finish(bm,col,'Entry_YingbiWings')
    # 门房值房：两侧门房内条案、值班凳、灯架、隔扇
    for side,cy in (('N',-10.55),('S',-14.65)):
        bm=bmesh.new(); zc=g1.gz(-62.3,cy)+0.05
        # 案桌
        _boxb(bm,-61.7,cy,4.48,1.45,0.52,0.08,0,0.018)
        for sx in (-0.58,0.58):
            for sy in (-0.18,0.18): _boxb(bm,-61.7+sx,cy+sy,4.12,0.09,0.09,0.72,0,0.012)
        _boxb(bm,-61.7,cy,4.02,1.2,0.08,0.10,0,0.012)
        # 凳
        for yy in (cy-0.62,cy+0.62):
            _boxb(bm,-61.5,yy,4.22,0.72,0.32,0.06,0,0.02)
            for sx in (-0.28,0.28):
                for sy in (-0.11,0.11): _boxb(bm,-61.5+sx,yy+sy,4.02,0.055,0.055,0.44,0,0.01)
        finish(bm,col,'Entry_GateRoom_'+side)
    print('DETAIL_ENTRY done',flush=True)

# ================= 2. 翠嶂重做 =================
def build_cuizhang_v2(col):
    del_collection_objs('CZ_Rock_'); del_collection_objs('CZ_Shrub_'); del_collection_objs('CZ_BambooBehind')
    cx,cy=-54.4,-11.4; zb=gz(cx,cy); rng=random.Random(88)
    R=sp.ROCK_T if len(sp.ROCK_T)>=8 else g1.ROCK_TEMPL
    # 主峰、次峰、洞顶横石与两侧山腿：层叠 18 块，留出中洞与登山石级
    layout=[
      (-3.4,-0.4,0.72,0.3,0.0),(3.3,-0.2,0.78,1.1,0.0),(-2.3,1.6,0.92,2.2,0.0),(2.2,1.7,1.02,0.5,0.0),
      (-3.7,1.0,0.55,2.8,0.9),(3.7,0.8,0.58,1.9,0.9),(-1.4,2.4,0.70,0.1,1.3),(1.5,2.5,0.72,2.7,1.35),
      (-2.8,-1.3,0.64,1.4,0.0),(2.7,-1.5,0.58,2.5,0.0),
      # 洞柱（南北两侧）与洞顶
      (-1.0,-0.95,0.54,0.9,0.0),(1.0,-0.95,0.56,2.1,0.0),(-1.0,0.65,0.55,1.8,0.0),(1.0,0.65,0.57,0.4,0.0),
      (0.0,-0.10,0.74,1.5,1.72),(0.15,0.25,0.62,2.9,2.55),
      # 顶巅
      (0.2,1.6,0.72,0.9,2.25),(-0.8,1.9,0.55,2.2,2.45),(1.1,1.8,0.55,1.2,2.45),
    ]
    for i,(dx,dy,sc,rt,za) in enumerate(layout):
        x=cx+dx; y=cy+dy; bz=gz(x,y)
        sp.place_copy(R[(i+1)%len(R)],col,f'CZv2_Rock_{i}',x,y,sc,rt,base_z=bz,zadd=za)
    # 后侧竹屏
    bm=bmesh.new(); rng=random.Random(78)
    for bi in range(13):
        bx=cx+rng.uniform(-4.4,4.4); by=cy+rng.uniform(2.2,4.0); bz=gz(bx,by); hh=rng.uniform(4.2,6.0); pts=[]
        for q in range(7):
            t=q/6; pts.append(Vector((bx+math.sin(t*2.2+bi)*0.25,by+math.cos(t*1.7+bi)*0.14,bz-0.1+t*hh)))
        _rt(bm,pts,[0.062,0.060,0.054,0.048,0.043,0.036,0.028],sides=6)
        for q in range(2,7):
            p=pts[q]
            for lf in range(3):
                a=2*math.pi*lf/3+bi+q*0.8; d=Vector((math.cos(a),math.sin(a),rng.uniform(-.15,.35))).normalized(); side=d.cross(Vector((0,0,1))).normalized(); L=rng.uniform(.55,.9); W=rng.uniform(.055,.085)
                v=[bm.verts.new(p),bm.verts.new(p+d*L*.5+side*W),bm.verts.new(p+d*L),bm.verts.new(p+d*L*.5-side*W)]; bm.faces.new(v)
    finish(bm,col,'CZv2_BambooBehind')
    # 山脚草丛
    for i,(dx,dy) in enumerate([(-4.2,-1.2),(4.1,-1.5),(-3.6,2.6),(3.5,2.7),(0.0,3.6),(-1.8,-2.4),(2.0,-2.5)]):
        sp.place_copy(sp.SHRUB_T[i%len(sp.SHRUB_T)],col,f'CZv2_Shrub_{i}',cx+dx,cy+dy,0.95,0.7*i,base_z=gz(cx+dx,cy+dy))
    # 穿洞小径（石级）: 从门内穿过翠嶂中洞到东侧
    pts=[(-57.7,-12.4),(-56.2,-11.9),(-54.4,-11.4),(-52.5,-10.7),(-51.0,-9.6),(-50.6,-7.2)]
    sp.build_path(col,'CZv2_CavePath',pts,1.45,0.74,False,0,0.42)
    # 绕山登山石级：沿南坡盘旋至观景石台
    bm=bmesh.new(); base=gz(cx,cy)
    n=18; pathpts=[]
    for i in range(n):
        t=i/(n-1); ang=math.radians(-135+95*t); rad=4.35-2.35*t
        px=cx+math.cos(ang)*rad; py=cy+0.6+math.sin(ang)*rad; zz=base+0.16+i*0.19
        tang=ang+math.pi/2; L=1.25; wd=1.05
        _boxb(bm,px,py,zz-0.10,L,wd,0.20,tang,0.03)
        pathpts.append((px,py,zz))
    # 观景石台与石栏
    tx,ty,tz=pathpts[-1][0],pathpts[-1][1],pathpts[-1][2]+0.05
    _boxb(bm,tx+0.45,ty+0.45,tz-0.14,2.4,2.2,0.32,0.2,0.05)
    for sx,sy in [(-0.95,-0.65),(0.15,-0.85),(1.15,-0.35),(1.25,0.55),(0.55,1.15),(-0.65,1.05)]:
        _boxb(bm,tx+0.45+sx,ty+0.45+sy,tz+0.48,0.14,0.14,0.95,0.2,0.02); _boxb(bm,tx+0.45+sx,ty+0.45+sy,tz+0.99,0.20,0.20,0.08,0.2,0.02)
    finish(bm,col,'CZv2_ClimbStairs')
    # 石台下方堆石支撑（避免悬空）
    sp.place_copy(R[2],col,'CZv2_SummitRock0',tx+0.5,ty+0.4,0.58,1.2,base_z=gz(tx+0.5,ty+0.4),zadd=tz-gz(tx+0.5,ty+0.4)-1.55)
    sp.place_copy(R[5],col,'CZv2_SummitRock1',tx+0.2,ty+0.2,0.50,2.3,base_z=gz(tx+0.2,ty+0.2),zadd=tz-gz(tx+0.2,ty+0.2)-1.45)
    print('DETAIL_CUIZHANG rebuilt',flush=True)

# ================= 3. 柳岸水生与卵石滩 =================
def build_lakebank_v2(col):
    for i,x in enumerate([-54.2,-44.1,-15.4,16.8,30.4,46.2,56.8]):
        y=shore_y(x)+3.8; sp.build_willow(col,f'Shore_WillowB_{i}',x,y,7.4+0.4*(i%3),seed=210+i)
    for i,x in enumerate([-55.0,-50.0,-45.0,-36.5,-25.5,-20.0,-12.0,-4.0,6.0,14.0,22.5,29.0,43.0,48.0,54.0]):
        y=shore_y(x)+3.3
        for j in range(2):
            px=x+(-1)**j*1.1; py=y+0.5*j
            sp.place_copy(sp.SHRUB_T[(i+j)%len(sp.SHRUB_T)],col,f'ShoreBankShrubB_{i}_{j}',px,py,0.85,0.5*j+i,base_z=gz(px,py))
    # 芦苇丛（从来源库调用真实扫描）
    ensure_wm(('WmReed_','WmReedFern_','RealFern_','RealGrass_','RealShrub_','WmLotus_Bud_','WmWaterLily_Pad_'))
    reeds=asset_list('WmReed_'); reeds=[n for n in reeds if 'Fern' not in n]; reedf=asset_list('WmReedFern_')
    xs=[-57,-52,-47,-42,-37,-33.5,-26,-23,-13,-8,2,10,18,21.5,26.5,32,45,50,55,59]
    k=0
    for x in xs:
        y=shore_y(x)+1.1
        for j in range(3):
            nm=(reeds[k%len(reeds)] if (k%2==0 and reeds) else (reedf[k%len(reedf)] if reedf else (reeds[0] if reeds else None)))
            if nm: place_asset(nm,col,f'ShoreReedB_{k}',x+(j-1)*0.7,y+0.35*((k%3)-1),-0.42,1.05+0.22*(k%4),0.6*k)
            k+=1
    # 鹅卵石滩
    rng=random.Random(301)
    for si,x in enumerate([-58,-49,-38,-27,-14,-2,9,20,28.5,45,51,58]):
        y=shore_y(x)+1.8; bm=bmesh.new(); n=16
        for j in range(n):
            a=rng.uniform(0,6.28); r=rng.uniform(0.2,1.9); px=x+math.cos(a)*r*1.25; py=y+math.sin(a)*r*0.55
            zz=gz(px,py)
            if zz is None: continue
            rr=rng.uniform(0.10,0.27); hh=rr*rng.uniform(0.35,0.6)
            m=bmesh.new(); bmesh.ops.create_icosphere(m,subdivisions=1,radius=rr)
            bmesh.ops.scale(m,vec=(rng.uniform(.9,1.6),rng.uniform(.75,1.2),hh/max(rr,1e-3)),verts=m.verts)
            bmesh.ops.rotate(m,cent=(0,0,0),matrix=Matrix.Rotation(rng.uniform(0,6.28),3,'Z'),verts=m.verts)
            bmesh.ops.translate(m,vec=(px,py,max(zz,0.02)+hh*0.22),verts=m.verts); _merge(m,bm)
        finish(bm,col,f'ShorePebbleShoal_{si}')
        # 大石
        if sp.ROCK_T:
            sp.place_copy(sp.ROCK_T[si%len(sp.ROCK_T)],col,f'ShoreShoalRock_{si}',x+0.8*((-1)**si),y+0.5,0.28+0.06*(si%3),0.7*si,base_z=gz(x+0.8*((-1)**si),y+0.5))
    print('DETAIL_LAKEBANK done',flush=True)

# ================= 通用：花墙漏窗、卷棚游廊、宫灯与家具 =================
def build_wall_windows(col,name,site,axis,fixed,a,b,windows,H=2.72,thick=0.42,win_w=1.34,win_h=1.38):
    """site 局部坐标直墙，按 windows=[(中心t, 样式)] 开矩形窗洞并装石框棂格；保留墙帽、勒脚。"""
    def wp(t,v=0.0):
        return (t,fixed+v) if axis=='x' else (fixed-v,t)
    def gw(t): return gz(*P(site,*wp(t,0)))
    g0,g1,gm=gw(a),gw(b),gw((a+b)/2); zbase=min(g0,g1,gm)-0.35; ztop=max(g0,g1,gm)+H
    def wb(bm,u,du,h,dv,dz,ang=0.0,bev=0.0):
        cx,cy=wp(u,du)
        if axis=='x': _boxb(bm,cx,cy,(0),1,1,1,0,0) if False else None
        # box uses site-local coords, z absolute
        rz=ang if axis=='x' else ang+math.pi/2
        _boxb(bm,cx,cy,0,0,0,0) if False else None
        # direct call with center z requires z; handle via helper below
    def addbox(bm,u,v,z,su,sv,sz,ang=0.0,bev=0.0):
        cx,cy=wp(u,v); rz=ang if axis=='x' else ang+math.pi/2
        _boxb(bm,cx,cy,z,su,sv,sz,rz,bev)
    bm=bmesh.new(); wins=sorted(windows,key=lambda q:q[0])
    edges=[a]+[e for c,_ in wins for e in (c-win_w/2,c+win_w/2)]+[b]
    # 竖段（洞间实墙）
    spans=[(a,wins[0][0]-win_w/2)] if wins else [(a,b)]
    for i,(c,_) in enumerate(wins):
        if i+1<len(wins): spans.append((c+win_w/2,wins[i+1][0]-win_w/2))
    spans.append((wins[-1][0]+win_w/2,b))
    for s0,s1 in spans:
        if s1-s0>0.03:
            addbox(bm,(s0+s1)/2,0,(zbase+ztop)/2,s1-s0,thick,ztop-zbase,0,0.012)
    for c,kind in wins:
        zc=gz(*P(site,*wp(c,0)))+1.68; hw=win_w/2; hh=win_h/2
        # 窗下槛墙、窗上墙
        addbox(bm,c,0,(zbase+zc-hh)/2,win_w,thick,(zc-hh)-zbase,0,0.012)
        addbox(bm,c,0,(zc+hh+ztop)/2,win_w,thick,ztop-(zc+hh),0,0.012)
        # 石窗套
        for du in (-hw-0.07,hw+0.07): addbox(bm,c+du,0,zc,0.16,thick+0.11,win_h+0.32,0,0.014)
        for dz in (-hh-0.07,hh+0.07): addbox(bm,c,0,zc+dz,win_w+0.32,thick+0.11,0.16,0,0.014)
        # 内外墙面棂格（中心 + 双面压条）
        R=min(hw,hh)
        def pt2(uu,zz,v): x,y=wp(c+uu,v); return Vector((x,y,zc+zz))
        if kind=='round':
            for v in (-thick/2-0.02,thick/2+0.02):
                pts=[pt2(math.cos(2*math.pi*k/24)*R*0.92,math.sin(2*math.pi*k/24)*R*0.92,v) for k in range(25)]
                _rt(bm,pts,[0.035]*25,sides=6)
                for ang in (math.pi/4,-math.pi/4,0,math.pi/2):
                    pa=pt2(-math.cos(ang)*R*0.92,-math.sin(ang)*R*0.92,v); pb=pt2(math.cos(ang)*R*0.92,math.sin(ang)*R*0.92,v)
                    _cyl(bm,pa,pb,0.026,0.026,6)
                pts2=[pt2(math.cos(2*math.pi*k/16)*R*0.45,math.sin(2*math.pi*k/16)*R*0.45,v) for k in range(17)]; _rt(bm,pts2,[0.03]*17,sides=6)
        elif kind=='hex':
            for v in (-thick/2-0.02,thick/2+0.02):
                for rr in (0.94,0.55):
                    pts=[pt2(math.cos(math.pi/6+i*math.pi/3)*R*rr,math.sin(math.pi/6+i*math.pi/3)*R*rr,v) for i in range(7)]; _rt(bm,pts,[0.034]*7,sides=6)
                for i in range(6):
                    a=math.pi/6+i*math.pi/3; _cyl(bm,pt2(0,0,v),pt2(math.cos(a)*R*.94,math.sin(a)*R*.94,v),0.025,0.025,6)
        elif kind=='diamond':
            for v in (-thick/2-0.02,thick/2+0.02):
                pts=[pt2(0,R*.95,v),pt2(R*.95,0,v),pt2(0,-R*.95,v),pt2(-R*.95,0,v),pt2(0,R*.95,v)]; _rt(bm,pts,[0.04]*5,sides=6)
                for uu in (-0.45,0,0.45):
                    _cyl(bm,pt2(uu*R,-R*.82,v),pt2(uu*R,R*.82,v),0.024,0.024,6)
                for zz in (-0.45,0,0.45):
                    _cyl(bm,pt2(-R*.82,zz*R,v),pt2(R*.82,zz*R,v),0.024,0.024,6)
        elif kind=='quatrefoil':
            for v in (-thick/2-0.02,thick/2+0.02):
                for sgn in (-1,1):
                    pts=[]
                    for k in range(41):
                        th=math.pi*k/20; rr=R*(0.50+0.40*abs(math.cos(th))**0.8); pts.append(pt2(sgn*rr*math.cos(th)*1.0,rr*math.sin(th)*0.9,v))
                    _rt(bm,pts,[0.032]*41,sides=6)
                for zz in (-0.5*R,0,0.5*R):
                    _cyl(bm,pt2(-R*.62,zz,v),pt2(R*.62,zz,v),0.024,0.024,6)
                _cyl(bm,pt2(0,-R*.86,v),pt2(0,R*.86,v),0.028,0.028,6)
        else: # step / 步步锦
            for v in (-thick/2-0.02,thick/2+0.02):
                for uu in (-0.62,-0.21,0.21,0.62):
                    _cyl(bm,pt2(uu*R,-R*.9,v),pt2(uu*R,R*.9,v),0.028,0.028,6)
                for zz in (-0.62,-0.21,0.21,0.62):
                    _cyl(bm,pt2(-R*.9,zz*R,v),pt2(R*.9,zz*R,v),0.028,0.028,6)
                for i in range(4):
                    for j in range(4):
                        if (i+j)%2==0:
                            addbox(bm,c+i*0.42*R-0.63*R,v*0.35,zc+j*0.42*R-0.63*R,0.21*R,0.04,0.21*R,0,0.008)
    # 墙身内外抹面/压顶/勒脚/筒瓦线
    addbox(bm,(a+b)/2,0,zbase+0.19,b-a,thick+0.12,0.36,0,0.02)
    addbox(bm,(a+b)/2,0,ztop+0.04,b-a,thick+0.16,0.12,0,0.02)
    for vv in (-thick*0.34,thick*0.34):
        h0=wp(a,vv); h1=wp(b,vv)
        _rt(bm,[Vector((h0[0],h0[1],ztop+0.14)),Vector((h1[0],h1[1],ztop+0.14))],[0.058,0.058],sides=6)
    h0=wp(a,0); h1=wp(b,0); _rt(bm,[Vector((h0[0],h0[1],ztop+0.19)),Vector((h1[0],h1[1],ztop+0.19))],[0.072,0.072],sides=6)
    return finish(bm,col,name,loc=C(site),rot=RZ(site),elev=0.0)

def build_lantern(col,name,site,lx,ly,z_floor,h=1.05,r=0.21,elev_obj=False):
    bm=bmesh.new(); ztop=z_floor+2.95; zc=ztop-h*0.55
    _cyl(bm,(lx,ly,ztop),(lx,ly,zc+h*0.34),0.018,0.018,6)
    _cyl(bm,(lx,ly,zc+h*0.34),(lx,ly,zc+h*0.30),r*1.08,r*0.86,6)
    _cyl(bm,(lx,ly,zc-h*0.26),(lx,ly,zc-h*0.30),r*0.86,r*1.06,6)
    for i in range(6):
        a=math.pi*2*i/6; px=lx+math.cos(a)*r*0.86; py=ly+math.sin(a)*r*0.86
        _cyl(bm,(px,py,zc-h*0.28),(px,py,zc+h*0.32),0.015,0.015,6)
        # 纱面竖棂
        a2=a+math.pi/6; qx=lx+math.cos(a2)*r*0.92; qy=ly+math.sin(a2)*r*0.92
        _cyl(bm,(qx,qy,zc-h*0.23),(qx,qy,zc+h*0.27),0.009,0.009,5)
    _cyl(bm,(lx,ly,zc-h*0.30),(lx,ly,zc-h*0.40),0.035,0.065,8)
    _cyl(bm,(lx,ly,zc-h*0.42),(lx,ly,zc-h*0.60),0.028,0.022,6)
    for j in range(4): _cyl(bm,(lx-0.03+j*0.02,ly,zc-h*0.86),(lx-0.03+j*0.02,ly,zc-h*0.58),0.010,0.007,5)
    return finish(bm,col,name,loc=C(site),rot=RZ(site),elev=0.0)

def build_stone_lantern(col,name,site,lx,ly):
    x,y=P(site,lx,ly); zg=gz(x,y); bm=bmesh.new()
    # 方座、须弥座、莲瓣座
    _boxb(bm,x,y,zg+0.12,0.72,0.72,0.24,0.1,0.035); _boxb(bm,x,y,zg+0.32,0.56,0.56,0.18,0.1,0.03)
    _boxb(bm,x,y,zg+0.45,0.44,0.44,0.10,0.1,0.025)
    _cyl(bm,(x,y,zg+0.50),(x,y,zg+1.32),0.15,0.13,8)
    for k in range(8):
        a=k*math.pi/4; _ball(bm,(x+math.cos(a)*0.16,y+math.sin(a)*0.16,zg+0.58),0.10,6,(1.2,0.8,0.7))
    _cyl(bm,(x,y,zg+1.32),(x,y,zg+1.44),0.22,0.34,6)
    _cyl(bm,(x,y,zg+1.44),(x,y,zg+1.54),0.34,0.34,6)
    # 六角灯室
    for k in range(6):
        a=k*math.pi/3; px=x+math.cos(a)*0.30; py=y+math.sin(a)*0.30
        _cyl(bm,(px,py,zg+1.54),(px,py,zg+2.12),0.045,0.04,6)
    # 窗棂与火焰券洞
    for k in range(6):
        a=k*math.pi/3; a2=(k+1)*math.pi/3; mx=(math.cos(a)+math.cos(a2))*0.28+x; my=(math.sin(a)+math.sin(a2))*0.28+y
        ang=a+math.pi/6
        _boxb(bm,mx,my,zg+1.83,0.30,0.035,0.44,ang,0.01)
        _boxb(bm,mx,my,zg+1.90,0.035,0.045,0.30,ang,0.006); _boxb(bm,mx,my,zg+1.84,0.20,0.045,0.03,ang,0.006)
    _cyl(bm,(x,y,zg+2.12),(x,y,zg+2.26),0.36,0.16,6)
    for k in range(6):
        a=k*math.pi/3+math.pi/6; px=x+math.cos(a)*0.38; py=y+math.sin(a)*0.38
        _ball(bm,(px,py,zg+2.17),0.055,6)
    _ball(bm,(x,y,zg+2.36),0.10,8,(1,1,1.3)); _cyl(bm,(x,y,zg+2.44),(x,y,zg+2.64),0.045,0.02,6)
    return finish(bm,col,name)

def build_peony_fence(col,name,site,clx,cly,sx,sy,seed=1):
    # 低石栏/竹木芍药栏，围住花畦外沿
    bm=bmesh.new(); rot=RZ(site); cx,cy=SITES[site]['cx'],SITES[site]['cy']
    pad=0.16; pts=[]
    nx=max(3,int((2*sx+2*pad)/1.0)); ny=max(2,int((2*sy+2*pad)/0.9))
    for i in range(nx+1): pts.append((clx-sx-pad+(2*sx+2*pad)*i/nx, cly-sy-pad))
    for j in range(1,ny+1): pts.append((clx+sx+pad, cly-sy-pad+(2*sy+2*pad)*j/ny))
    for i in range(1,nx+1): pts.append((clx+sx+pad-(2*sx+2*pad)*i/nx, cly+sy+pad))
    for j in range(1,ny): pts.append((clx-sx-pad, cly+sy+pad-(2*sy+2*pad)*j/ny))
    # 以世界坐标建造，避开各畦已有植株
    bm=bmesh.new(); wpts=[P(site,lx,ly) for lx,ly in pts]
    for i,(x,y) in enumerate(wpts[:-1]):
        x1,y1=wpts[i+1]; z=gz(x,y); z1=gz(x1,y1); L=math.hypot(x1-x,y1-y); ang=math.atan2(y1-y,x1-x)
        _boxb(bm,x,y,z+0.33,0.085,0.085,0.66,ang,0.015)
        _boxb(bm,x,y,z+0.78,0.12,0.12,0.10,ang,0.02); _ball(bm,(x,y,z+0.86),0.075,6)
            # 两道横栏与斜撑小棂
        _boxb(bm,(x+x1)/2,(y+y1)/2,(z+z1)/2+0.38,L,0.055,0.055,ang,0.01)
        _boxb(bm,(x+x1)/2,(y+y1)/2,(z+z1)/2+0.62,L,0.045,0.045,ang,0.008)
        nn=max(1,int(L/0.42))
        for j in range(1,nn):
            t=j/nn; xx=x+(x1-x)*t; yy=y+(y1-y)*t; zz=z+(z1-z)*t
            _boxb(bm,xx,yy,zz+0.50,0.032,0.032,0.24,ang+0.6,0.006)
    return finish(bm,col,name)

# ================= 通用家具布置 =================
def build_hall_furnish(col,prefix,site,clx,cly,floor_z,seed=1,style='seat'):
    rng=random.Random(seed)
    def out(bm,name): return finish(bm,col,prefix+'_'+name,loc=C(site),rot=RZ(site),elev=0.0)
    # 毯
    bm=bmesh.new(); _boxb(bm,clx,cly+0.25,floor_z+0.015,4.5,3.0,0.03,0,0.008)
    for sy in (-1,1): _boxb(bm,clx,cly+0.25+sy*1.34,floor_z+0.034,4.2,0.09,0.012,0,0.004)
    for sx in (-1,1): _boxb(bm,clx+sx*2.08,cly+0.25,floor_z+0.034,0.09,2.7,0.012,0,0.004)
    out(bm,'Rug')
    # 后屏（五扇折屏）
    bm=bmesh.new(); sy0=cly+2.05
    for k in range(-2,3):
        ang=k*math.radians(11); ww=0.62
        cx=clx+k*0.585; cy=sy0+abs(k)*0.10
        M=Matrix.Translation((cx,cy,floor_z))@Matrix.Rotation(math.pi/2+ang,4,'Z')
        _boxm(bm,(0,0,0.10),(ww,0.055,0.14),M,0.014); _boxm(bm,(0,0,2.12),(ww+0.05,0.075,0.12),M,0.014)
        for sx in (-ww/2+0.03,ww/2-0.03): _boxm(bm,(sx,0,1.10),(0.06,0.06,2.04),M,0.012)
        _boxm(bm,(0,0,0.58),(ww-0.08,0.04,0.78),M,0.014); _boxm(bm,(0,0,1.72),(ww-0.08,0.035,0.66),M,0.01)
        for uu in (-0.17,0.0,0.17): _boxm(bm,(uu,0,1.72),(0.03,0.045,0.60),M,0.006)
        for zz in (1.56,1.86): _boxm(bm,(0,0,zz),(ww-0.06,0.04,0.03),M,0.006)
    out(bm,'Screen')
    # 罗汉床/坐榻
    bm=bmesh.new(); bx,by=clx-2.85,cly+0.65
    _boxb(bm,bx,by,floor_z+0.22,2.05,0.92,0.40,0,0.04); _boxb(bm,bx,by,floor_z+0.44,2.10,0.98,0.10,0,0.035)
    _boxb(bm,bx,by+0.43,floor_z+0.82,2.08,0.10,0.70,0,0.025)
    for sx in (-1,1): _boxb(bm,bx+sx*0.98,by,floor_z+0.64,0.10,0.92,0.42,0,0.025)
    for sx in (-0.62,0.0,0.62): _boxb(bm,bx+sx,by-0.08,floor_z+0.53,0.52,0.66,0.09,0,0.04)
    # 炕几
    _boxb(bm,bx,by-0.05,floor_z+0.60,0.62,0.44,0.055,0,0.015)
    for sx in (-0.24,0.24): _boxb(bm,bx+sx,by-0.05,floor_z+0.56,0.07,0.36,0.08,0,0.01)
    out(bm,'Couch')
    # 书柜/博古架
    bm=bmesh.new(); gx,gy=clx+3.55,cly+1.20; gw=1.25; gh=2.55
    for sx in (-1,1): _boxb(bm,gx+sx*gw/2,gy,floor_z+gh/2,0.07,0.40,gh,0,0.012)
    for zz in (0.06,0.62,1.18,1.76,gh): _boxb(bm,gx,gy,floor_z+zz,gw+0.08,0.43,0.065,0,0.012)
    for xx in (-0.15,0.12): _boxb(bm,gx+xx,gy,floor_z+1.48 if xx<0 else floor_z+0.90,0.05,0.38,1.1 if xx<0 else 0.55,0,0.008)
    for li,zz in enumerate((0.68,1.24,1.82)):
        for j in range(rng.randint(3,5)):
            ww=rng.uniform(0.07,0.11); hh=rng.uniform(0.28,0.40)
            _boxb(bm,gx-0.48+j*0.15,gy,floor_z+zz+hh*0.5,ww,0.26,hh,rng.uniform(-.04,.04),0.008)
    _cyl(bm,(gx+0.38,gy,floor_z+2.36),(gx+0.38,gy,floor_z+2.13),0.09,0.14,12)
    out(bm,'Bookshelf')
    # 方桌、圈椅两组、茶具
    bm=bmesh.new(); tx,ty=clx+1.25,cly-0.20
    _boxb(bm,tx,ty,floor_z+0.79,1.18,0.82,0.075,0,0.02)
    for sx in (-1,1):
        for sy in (-1,1): _boxb(bm,tx+sx*0.48,ty+sy*0.32,floor_z+0.41,0.09,0.09,0.74,0,0.018)
    _boxb(bm,tx,ty,floor_z+0.62,1.02,0.06,0.12,0,0.01)
    for sx in (-1,1):
        cx0=tx+sx*1.02; cy0=ty
        _boxb(bm,cx0,cy0,floor_z+0.48,0.60,0.56,0.07,0,0.025)
        _boxb(bm,cx0+sx*0.02,cy0+0.26,floor_z+0.95,0.60,0.065,0.86,0,0.025)
        _boxb(bm,cx0+sx*0.02,cy0+0.27,floor_z+1.12,0.44,0.04,0.44,0,0.02)
        for ssy in (-1,1): _boxb(bm,cx0,cy0+ssy*0.24,floor_z+0.72,0.68,0.06,0.06,0,0.02)
        for ssx in (-1,1):
            _boxb(bm,cx0+ssx*0.28,cy0,floor_z+0.24,0.07,0.50,0.46,0,0.02)
            _boxb(bm,cx0+ssx*0.32,cy0+ssy*0.24,floor_z+0.70,0.065,0.065,0.46,0,0.018)
    # 茶具
    _cyl(bm,(tx-0.12,ty,floor_z+0.83),(tx-0.12,ty,floor_z+0.98),0.16,0.11,16)
    for i in range(4):
        a=i*math.pi/2; _cyl(bm,(tx+math.cos(a)*0.28,ty+math.sin(a)*0.22,floor_z+0.83),(tx+math.cos(a)*0.28,ty+math.sin(a)*0.22,floor_z+0.90),0.055,0.045,12)
    _boxb(bm,tx+0.02,ty-0.02,floor_z+0.835,0.82,0.42,0.012,0.1,0.005)
    out(bm,'TableChairs')
    # 香几与铜炉
    bm=bmesh.new(); ix,iy=clx-1.45,cly+1.55
    _cyl(bm,(ix,iy,floor_z+0.05),(ix,iy,floor_z+0.10),0.26,0.27,8); _cyl(bm,(ix,iy,floor_z+0.10),(ix,iy,floor_z+0.78),0.09,0.07,8)
    _cyl(bm,(ix,iy,floor_z+0.78),(ix,iy,floor_z+0.86),0.28,0.31,8)
    _cyl(bm,(ix,iy,floor_z+0.87),(ix,iy,floor_z+1.05),0.13,0.18,14); _cyl(bm,(ix,iy,floor_z+1.05),(ix,iy,floor_z+1.11),0.19,0.16,14)
    for a in (0,math.pi): _boxb(bm,ix+math.cos(a)*0.22,iy,floor_z+1.08,0.04,0.05,0.14,0,0.01)
    _ball(bm,(ix,iy,floor_z+1.15),0.055,8); _cyl(bm,(ix,iy,floor_z+1.11),(ix,iy,floor_z+1.19),0.03,0.05,8)
    out(bm,'IncenseStand')
    # 落地大瓶与花枝
    bm=bmesh.new(); vx,vy=clx-3.9,cly+1.8
    pts=[Vector((vx,vy,floor_z+0.02)),Vector((vx,vy,floor_z+0.48)),Vector((vx,vy,floor_z+0.72)),Vector((vx,vy,floor_z+0.92)),Vector((vx,vy,floor_z+1.06))]
    _rt(bm,pts,[0.18,0.34,0.30,0.13,0.17],sides=18)
    for k in range(3):
        aa=k*2.1; tip=Vector((vx+math.cos(aa)*0.65,vy+math.sin(aa)*0.45,floor_z+1.95+0.1*k))
        _rt(bm,[Vector((vx,vy,floor_z+1.02)),Vector((vx+math.cos(aa)*0.26,vy+math.sin(aa)*0.18,floor_z+1.52)),tip],[0.035,0.028,0.012],sides=6)
        for j in range(3):
            p=tip.lerp(Vector((vx+math.cos(aa)*0.26,vy+math.sin(aa)*0.18,floor_z+1.52)),j/3.0); a2=aa+j*1.2
            _ball(bm,(p.x+math.cos(a2)*0.10,p.y+math.sin(a2)*0.10,p.z+0.08),0.095,6,(1,0.7,0.9))
    out(bm,'FloorVase')
    # 四盏宫灯
    for i,(lx,ly) in enumerate([(clx-2.7,cly+0.4),(clx+2.8,cly+0.4),(clx-0.8,cly-1.2),(clx+1.4,cly-1.2)]):
        build_lantern(col,prefix+f'_Lantern_{i}',site,lx,ly,floor_z,h=0.95,r=0.20)
    print('DETAIL_FURNISH',prefix,flush=True)

def new_corridor(col,name,p0,p1,width=1.95,height=3.15,bay=1.9,bench=(1,-1),bench_back=True):
    """卷棚式游廊：逐间找平地面、柱础/收分圆柱、额枋/雀替/回纹挂落、坐凳美人靠、双曲卷棚瓦顶与筒瓦垄。"""
    x0,y0=p0; x1,y1=p1; L=math.hypot(x1-x0,y1-y0); ang=math.atan2(y1-y0,x1-x0)
    ux,uy=math.cos(ang),math.sin(ang); px,py=-uy,ux
    n=max(2,int(math.ceil(L/bay))); dx=L/n
    def W(t,off,z): return Vector((x0+ux*t+px*off,y0+uy*t+py*off,z))
    node_g=[gz(x0+ux*dx*i,y0+uy*dx*i) for i in range(n+1)]
    bay_floor=[(node_g[i]+node_g[i+1])*0.5+0.26 for i in range(n)]
    floor_max=max(bay_floor); roof_z=floor_max+height; span=width/2+0.64; rise=0.88
    bm=bmesh.new()
    # 地面石板与路缘
    for i in range(n):
        fm=bay_floor[i]; tc=(i+0.5)*dx
        c=W(tc,0,fm-0.13)
        _boxb(bm,c.x,c.y,c.z,dx-0.025,width+0.20,0.26,ang,0.03)
        # 中央条石与两侧席纹小砖
        c2=W(tc,0,fm+0.006); _boxb(bm,c2.x,c2.y,c2.z,dx-0.18,width*0.46,0.035,ang,0.012)
        for sy in (-1,1):
            for k in range(3):
                oy=sy*(width*0.30+0.03*k)
                cc=W(tc+((k%2)-0.5)*0.22,oy,fm+0.004); _boxb(bm,cc.x,cc.y,cc.z,dx*0.36,width*0.11,0.028,ang+ (0.0 if k%2==0 else math.pi/2),0.008)
    # 柱、柱础、柱头
    for i in range(n+1):
        t=i*dx; fg=bay_floor[min(max(i-1,0),n-1)] if i in (0,n) else (bay_floor[i-1]+bay_floor[i])*0.5
        for sy in (-1,1):
            off=sy*width/2
            bc=W(t,off,fg+0.10)
            # 鼓形柱础
            _cyl(bm,(bc.x,bc.y,fg+0.0),(bc.x,bc.y,fg+0.14),0.24,0.21,10)
            _cyl(bm,(bc.x,bc.y,fg+0.14),(bc.x,bc.y,fg+0.22),0.17,0.15,10)
            top=roof_z-0.46
            _cyl(bm,(bc.x,bc.y,fg+0.22),(bc.x,bc.y,top),0.115,0.092,12)
            cc=W(t,off,top-0.04); _boxb(bm,cc.x,cc.y,cc.z,0.23,0.23,0.16,ang,0.025)
            # 雀替（柱两侧斜撑）
            for s in (-1,1):
                q0=W(t+s*0.02,off,roof_z-0.86); q1=W(t+s*0.48,off,roof_z-0.47)
                mid=(q0+q1)*0.5; _boxm(bm,(mid.x,mid.y,mid.z),(0.52,0.075,0.085),Matrix.Translation((0,0,0))@Matrix.Rotation(ang,4,'Z')@Matrix.Rotation(s*0.72,4,'Y'),0.012)
    # 额枋、随梁枋、横向抱头梁
    for sy in (-1,1):
        off=sy*width/2; c=W(L/2,off,roof_z-0.36); _boxb(bm,c.x,c.y,c.z,L+0.26,0.17,0.22,ang,0.025)
        c=W(L/2,off,roof_z-0.70); _boxb(bm,c.x,c.y,c.z,L+0.12,0.12,0.13,ang,0.018)
    for i in range(n+1):
        t=i*dx; c=W(t,0,roof_z-0.36); _boxb(bm,c.x,c.y,c.z,0.17,width+0.34,0.20,ang,0.022)
        c=W(t,0,roof_z+0.03); _boxb(bm,c.x,c.y,c.z,0.12,width*0.75,0.12,ang,0.015)
    # 回纹挂落（两侧每间）
    z1=roof_z-0.83; z2=roof_z-0.49
    for sy in (-1,1):
        off=sy*(width/2)
        for i in range(n):
            a=i*dx+0.20; b=(i+1)*dx-0.20; Lb=b-a
            def bar(ta,tb,za,zb,th=0.034):
                p=W((ta+tb)/2,off,(za+zb)/2); M=Matrix.Translation((p.x,p.y,p.z))@Matrix.Rotation(ang,4,'Z')
                _boxm(bm,(0,0,0),(abs(tb-ta)+th,0.045,abs(zb-za)+th),M,0.005)
            bar(a,b,z2,z2,0.045); bar(a,b,z1,z1,0.04)
            nv=max(3,int(Lb/0.19))
            for k in range(nv+1):
                t=a+Lb*k/nv; bar(t,t,z1,z2,0.028)
            # 回纹小方格与横档
            for k in range(nv):
                if k%2==0:
                    t0=a+Lb*k/nv; t1=a+Lb*(k+1)/nv; zm=(z1+z2)/2
                    bar(t0,t1,zm,zm,0.028)
                    bar((t0+t1)/2,(t0+t1)/2,z1,zm,0.026)
    # 坐凳楣子与美人靠
    for sy in bench:
        off=sy*(width/2)
        for i in range(n):
            fm=bay_floor[i]; a=i*dx+0.17; b=(i+1)*dx-0.17; Lb=b-a
            seat=W((a+b)/2,sy*(width/2-0.15),fm+0.48)
            _boxb(bm,seat.x,seat.y,seat.z,Lb,0.36,0.075,ang,0.022)
            # 凳下枋与棂条
            for zz in (fm+0.16,fm+0.40):
                c=W((a+b)/2,sy*(width/2-0.03),zz); _boxb(bm,c.x,c.y,c.z,Lb,0.07,0.065,ang,0.012)
            ns=max(3,int(Lb/0.17))
            for k in range(ns):
                t=a+Lb*(k+0.5)/ns; c=W(t,sy*(width/2-0.03),fm+0.28); _boxb(bm,c.x,c.y,c.z,0.038,0.038,0.25,ang,0.007)
            if bench_back:
                # 靠背鹅颈扶手与细棂
                c=W((a+b)/2,sy*(width/2+0.08),fm+1.00); _boxb(bm,c.x,c.y,c.z,Lb,0.09,0.075,ang,0.022)
                for k in range(ns+1):
                    t=a+Lb*k/ns
                    p0b=W(t,sy*(width/2-0.15),fm+0.50); p1b=W(t,sy*(width/2-0.02),fm+0.74); p2b=W(t,sy*(width/2+0.08),fm+1.00)
                    pts=[p0b,p1b,p2b]; _rt(bm,pts,[0.028,0.026,0.028],sides=6)
    # 双曲卷棚屋面（内外双层）
    NPH=12; nseg=max(3,int(L/0.85)); xstations=[L*k/nseg for k in range(nseg+1)]
    def prof(phi, dz=0.0):
        return span*math.sin(phi), roof_z+rise*(max(0.0,math.cos(phi))**0.85)+dz
    top_grid=[]; bot_grid=[]
    for x in xstations:
        rowt=[]; rowb=[]
        for k in range(NPH+1):
            phi=-math.pi/2+math.pi*k/NPH; off,z=prof(phi,0.075); rowt.append(bm.verts.new(W(x,off,z)))
            off2,z2=prof(phi,-0.045); rowb.append(bm.verts.new(W(x,off2,z2)))
        top_grid.append(rowt); bot_grid.append(rowb)
    def face(vs):
        try: bm.faces.new(vs)
        except Exception: pass
    for i in range(nseg):
        for k in range(NPH):
            face((top_grid[i][k],top_grid[i+1][k],top_grid[i+1][k+1],top_grid[i][k+1]))
            face((bot_grid[i][k+1],bot_grid[i+1][k+1],bot_grid[i+1][k],bot_grid[i][k]))
        for k in (0,NPH):
            face((top_grid[i][k],bot_grid[i][k],bot_grid[i+1][k],top_grid[i+1][k]))
    for i in (0,nseg):
        for k in range(NPH):
            face((top_grid[i][k],top_grid[i][k+1],bot_grid[i][k+1],bot_grid[i][k]))
    # 封檐板
    for sy in (-1,1):
        c=W(L/2,sy*span,roof_z-0.05); _boxb(bm,c.x,c.y,c.z,L+0.28,0.085,0.17,ang,0.015)
    # 筒瓦垄：每 0.29m 一排，从檐口卷到脊部
    ntile=max(3,int(L/0.29))
    for j in range(ntile+1):
        tx=0.10+(L-0.20)*j/ntile
        for sy in (-1,1):
            pts=[]
            for k in range(8):
                u=k/7; phi=sy*math.pi/2*(1-u)
                off,z=prof(phi,0.112); pts.append(W(tx,off,z))
            _rt(bm,pts,[0.058]*8,sides=6)
    # 卷棚圆脊
    for j in range(ntile):
        xa=0.10+(L-0.20)*j/ntile; xb=0.10+(L-0.20)*(j+1)/ntile
        _rt(bm,[W(xa,0,roof_z+rise+0.115),W(xb,0,roof_z+rise+0.115)],[0.105,0.105],sides=8)
    # 两端博风板（弧形）
    for xe in (0.0,L):
        for sy in (-1,1):
            pts=[W(xe,sy*span*0.99,roof_z-0.03)]; pr=[]
            for k in range(8):
                u=k/7; phi=sy*math.pi/2*(1-u) if False else (math.pi/2 if sy>0 else -math.pi/2)*(1-u)
                off,z=prof(phi,-0.01); pr.append(W(xe,off,z))
            _rt(bm,pr,[0.065]*8,sides=6)
    # 端头垂莲柱与石阶
    for xe,outdir in ((0.0,-1.0),(L,1.0)):
        for sy in (-1,1):
            c=W(xe+outdir*0.05,sy*(width/2+0.02),roof_z-0.72); _cyl(bm,(c.x,c.y,c.z+0.35),(c.x,c.y,c.z-0.10),0.075,0.045,8); _ball(bm,(c.x,c.y,c.z-0.17),0.075,8,(1,1,1.25))
        # 端部石阶
        fe=bay_floor[0 if xe==0 else n-1]; g_end=node_g[0 if xe==0 else n]; drop=fe-g_end
        if drop>0.06:
            for st in range(2):
                zz=fe-0.14*(st+1); tt=xe+outdir*(0.26+0.30*st)
                c=W(tt,0,zz-0.08); _boxb(bm,c.x,c.y,c.z,0.36,width*0.82,0.16,ang,0.02)
    ob=finish(bm,col,name); print('DETAIL_CORRIDOR',name,'L',round(L,1),'verts',len(ob.data.vertices),flush=True); return ob

def build_bamboo_bridge(col,name,p0,p1,top0=0.82,z1=0.14,width=1.9,rise=0.34):
    """竹桥/竹栈桥：弯竹纵梁、密排竹片桥面、竹节横档、两侧竹栏与斜撑，用于藕香榭东岸。"""
    x0,y0=p0; x1,y1=p1; L=math.hypot(x1-x0,y1-y0); ang=math.atan2(y1-y0,x1-x0)
    ux,uy=math.cos(ang),math.sin(ang); px,py=-uy,ux; bm=bmesh.new()
    def W(t,off,z): return Vector((x0+ux*t+px*off,y0+uy*t+py*off,z))
    def zc(t): return top0+(z1-top0)*(t/L)+rise*math.sin(math.pi*t/L)
    # 两根主纵梁 + 四根次梁
    for off,zz0 in [(-width*0.42,-0.20),(-width*0.16,-0.10),(width*0.16,-0.10),(width*0.42,-0.20)]:
        pts=[W(L*k/10,off,zc(t=None) if False else 0) for k in range(1)]
        pts=[W(L*k/10,off,zc(L*k/10)+zz0) for k in range(11)]
        _rt(bm,pts,[0.085]*11,sides=8)
    # 竹片桥面板（沿桥长密排，微微起伏）
    nb=int(L/0.17)
    for i in range(nb):
        t0=L*(i+0.08)/nb; t1=L*(i+0.86)/nb; tm=(t0+t1)/2
        for j in range(7):
            off=-width/2+width*(j+0.5)/7+0.025*math.sin(i*1.7+j)
            p=W(tm,off,zc(tm)+0.005+0.012*math.sin(i*1.2+j*.8))
            _boxb(bm,p.x,p.y,p.z,(t1-t0),width/7-0.018,0.055,ang+0.06*math.sin(i*.5+j),0.015)
    # 横担竹竿与节
    for i in range(9):
        t=L*(i+0.5)/9; p=W(t,0,zc(t)-0.12)
        _rt(bm,[W(t,-width/2-0.10,zc(t)-0.12),W(t,width/2+0.10,zc(t)-0.12)],[0.065,0.065],sides=8)
        for off in (-width*0.42,width*0.42):
            _rt(bm,[W(t-0.05,off,zc(t)-0.12),W(t+0.05,off,zc(t)-0.12)],[0.08,0.08],sides=8)
    # 两侧竹栏（三段竹竿连接、望柱头、竹节）
    for sy in (-1,1):
        off=sy*(width/2+0.04)
        # 顶栏与中栏
        for hh,rr in ((1.02,0.052),(0.54,0.04)):
            pts=[W(L*k/12,off,zc(L*k/12)+hh) for k in range(13)]
            _rt(bm,pts,[rr]*13,sides=7)
        for i in range(8):
            t=L*i/7; ztop=zc(t)
            _rt(bm,[W(t,off,ztop-0.25),W(t,off,ztop+1.12)],[0.055,0.05],sides=7)
            # 柱头竹节/莲苞
            _ball(bm,W(t,off,ztop+1.17),0.075,8,(1,1,1.25))
            for k in range(4): _rt(bm,[W(t,off,ztop+0.25+k*0.22),W(t,off,ztop+0.29+k*0.22)],[0.063,0.063],sides=7)
            if i<7:
                t2=L*(i+1)/7; z2=zc(t2)
                for s2 in (1,-1):
                    _rt(bm,[W(t,off,ztop+0.12),W((t+t2)/2,off,(ztop+z2)/2+(1.12 if s2>0 else .54)),W(t2,off,z2+(1.12 if s2>0 else .54))],[0.035]*3,sides=6)
                    # 栏下斜撑
                _rt(bm,[W(t,off,ztop+0.05),W(t2,off,z2+0.98)],[0.032]*2,sides=6)
    # 入水竹桩与斜撑
    for t in (L*0.18,L*0.5,L*0.82):
        for sy in (-1,1):
            off=sy*width*0.42; top=zc(t)-0.16
            _rt(bm,[W(t,off,top+0.12),W(t,off,-1.4)],[0.075,0.085],sides=8)
        _rt(bm,[W(t,-width*0.42,top-0.1),W(t,width*0.42,top-0.1)],[0.06,0.06],sides=7)
        for sy in (-1,1):
            _rt(bm,[W(t+0.6,sy*width*0.42,top-0.6),W(t,sy*width*0.42,-0.5)],[0.04,0.045],sides=6)
    # 两端石踏步/石墩
    for t,zz in ((0,top0),(L,z1)):
        c=W(t,0,zz-0.16); _boxb(bm,c.x,c.y,c.z,0.55,width+0.46,0.28,ang,0.035)
        c=W(t,0,zz-0.36); _boxb(bm,c.x,c.y,c.z,0.74,width+0.62,0.18,ang,0.03)
    return finish(bm,col,name)

def plat_floor(name,default=0.0):
    o=bpy.data.objects.get(name)
    if not o: return default
    return max((o.matrix_world@Vector(c)).z for c in o.bound_box)

# ================= 4. 潇湘馆 =================
def build_xiaoxiang_v2(col):
    site='xiaoxiang'; rot=RZ(site)
    # 四墙改为带花窗序列的漏窗粉墙：北墙、西墙、东墙（东墙沿廊可见）
    for nm in ('XX_Wall_N','XX_Wall_E','XX_Wall_W'): del_collection_objs(nm)
    build_wall_windows(col,'XXv2_Wall_N',site,'x',11.5,-12,12,[(-7.3,'hex'),(-2.5,'round'),(2.4,'diamond'),(7.2,'quatrefoil')])
    build_wall_windows(col,'XXv2_Wall_W',site,'y',-12,-11.5,11.5,[(-4.2,'round'),(0.8,'step'),(8.9,'quatrefoil')])
    build_wall_windows(col,'XXv2_Wall_E',site,'y',12,-11.5,11.5,[(-4.4,'step'),(-0.2,'hex'),(4.2,'diamond'),(8.0,'round')])
    # 西侧小轩书房（九野 xiangfang 缩放 + 贴地台基）
    sx,sy=P(site,-8.9,5.75); srot=rot+math.pi/2
    ztop=g1.podium_foot(col,'XX_StudyBase',sx,sy,srot,-2.55,2.55,-1.80,1.80,0.34)
    csub=newcol('GB_XXStudy',col)
    r=catalog.generate('xiangfang','jiangnan',seed=81,lod=0,collection=csub,bays=3,bay_w=1.7,jia_len=0.9); r.location=(sx,sy,ztop); r.rotation_euler=(0,0,srot); r.scale=(0.66,0.55,0.62)
    bpy.context.view_layer.update()
    for o in csub.all_objects:
        if o.type=='MESH': o.data.materials.clear(); o.data.materials.append(clay)
    # 书房小轩内桌案、书架、挂轴、竹帘（以轩内world坐标建）
    fl=None
    for o in csub.all_objects:
        if o.type=='MESH' and 'Platform' in o.name: fl=max((o.matrix_world@Vector(c)).z for c in o.bound_box)
    if fl is None: fl=ztop+0.45
    bm=bmesh.new(); c,sn=math.cos(srot),math.sin(srot)
    def SL(lx,ly,zz): return (sx+lx*c-ly*sn,sy+lx*sn+ly*c,fl+zz)
    # 书案、椅、书架、卷轴、笔筒
    cx0,cy0,_=SL(0.0,0.35,0.0); _boxb(bm,cx0,cy0,fl+0.80,1.55,0.62,0.065,srot,0.018)
    for dx in (-0.66,0.66):
        for dy in (-0.22,0.22):
            px,py,_=SL(dx,0.35+dy,0); _boxb(bm,px,py,fl+0.42,0.075,0.075,0.76,0,0.014)
    px,py,_=SL(0,0.35,0.0); _boxb(bm,px,py,fl+0.62,0.58,0.42,0.09,0,0.012)
    for k in range(3):
        px,py,_=SL(-0.35+k*0.34,0.33,0); _boxb(bm,px,py,fl+0.842,0.28,0.36,0.016,k*0.12,0.004)
    px,py,_=SL(0.52,0.34,0); _cyl(bm,(px,py,fl+0.84),(px,py,fl+1.06),0.055,0.05,10)
    # 椅子
    cx1,cy1,_=SL(0.0,-0.42,0.0)
    _boxb(bm,cx1,cy1,fl+0.46,0.56,0.52,0.06,srot,0.02); _boxb(bm,cx1,cy1,fl+0.90,0.56,0.06,0.84,srot+0.1,0.02)
    _boxb(bm,cx1,cy1,fl+1.13,0.42,0.04,0.40,srot,0.015)
    # 小书架
    bx0,by0,_=SL(-1.55,0.65,0.0)
    _boxb(bm,bx0,by0,fl+1.05,0.42,1.28,2.10,srot,0.025)
    for k in range(4):
        px,py,_=SL(-1.33,0.65,0); _boxb(bm,px,py,fl+0.30+k*0.45,0.04,1.06,0.18,0,0.006)
    # 书画挂轴两幅
    for k in (-1,1):
        px,py,_=SL(k*0.72,1.68,0.0); _boxb(bm,px,py,fl+1.72,0.52,0.03,1.25,srot,0.006)
        px,py,_=SL(k*0.72,1.65,0.0); _cyl(bm,(px-0.28*c,py-0.28*sn,fl+2.38),(px+0.28*c,py+0.28*sn,fl+2.38),0.025,0.025,8)
    finish(bm,col,'XXv2_StudyInterior')
    # 东墙沿墙卷棚游廊（东侧墙内向，内侧敞开）
    new_corridor(col,'XXv2_Corridor_East',P(site,10.62,-6.4),P(site,10.62,8.7),width=1.42,height=2.95,bay=1.82,bench=(-1,),bench_back=False)
    # 石灯一对
    build_stone_lantern(col,'XXv2_StoneLantern_W',site,-2.85,-7.55); build_stone_lantern(col,'XXv2_StoneLantern_E',site,2.85,-7.55)
    # 井台：石井栏、辘轳架、吊桶、石水盂、铺地
    x,y=P(site,-7.55,0.75); zg=gz(x,y); bm=bmesh.new()
    _cyl(bm,(x,y,zg-0.1),(x,y,zg+0.10),0.92,0.92,20)
    _cyl(bm,(x,y,zg+0.10),(x,y,zg+0.20),0.82,0.80,20)
    # 井圈与井口
    for k in range(8):
        a=k*math.pi/4; _boxb(bm,x+math.cos(a)*0.46,y+math.sin(a)*0.46,zg+0.48,0.34,0.22,0.68,a+math.pi/2,0.03)
    _cyl(bm,(x,y,zg+0.76),(x,y,zg+0.88),0.62,0.56,20)
    _cyl(bm,(x,y,zg+0.88),(x,y,zg+0.92),0.58,0.58,20)
    _cyl(bm,(x,y,zg+0.70),(x,y,zg+0.92),0.38,0.38,18)
    # 辘轳架
    for sy in (-1,1):
        _boxb(bm,x+0.82,y+sy*0.75,zg+1.15,0.13,0.13,2.10,0,0.02)
        _boxb(bm,x+0.82,y+sy*0.45,zg+1.86,0.08,0.62,0.09,0,0.015)
    _cyl(bm,(x+0.82,y-0.72,zg+1.78),(x+0.82,y+0.72,zg+1.78),0.07,0.07,12)
    _cyl(bm,(x+0.82,y-0.72,zg+1.78),(x+0.82,y-0.95,zg+1.78),0.11,0.11,10)
    for a in range(3):
        _cyl(bm,(x+0.82,y-0.95,zg+1.78),(x+1.02*math.cos(a*2.1),y-0.95+0.22*math.sin(a*2.1),zg+1.78+0.22*math.sin(a*2.1+1)),0.032,0.028,8)
    _cyl(bm,(x+0.82,y,zg+1.78),(x+0.82,y,zg+1.10),0.022,0.022,6)
    _cyl(bm,(x+0.82,y,zg+1.28),(x+0.82,y,zg+1.04),0.16,0.20,12)
    # 小石盆
    _cyl(bm,(x-0.95,y+0.55,zg+0.05),(x-0.95,y+0.55,zg+0.45),0.28,0.38,14); _cyl(bm,(x-0.95,y+0.55,zg+0.40),(x-0.95,y+0.55,zg+0.48),0.34,0.30,14)
    finish(bm,col,'XXv2_Well')
    # 鹦鹉架：十字木架、铜链、彩羽鹦鹉
    x,y=P(site,-10.85,1.95); zg=gz(x,y); bm=bmesh.new()
    _cyl(bm,(x,y,zg),(x,y,zg+1.96),0.045,0.036,10)
    _boxb(bm,x,y,zg+0.10,0.56,0.56,0.14,0.5,0.025)
    _cyl(bm,(x,y,zg+1.55),(x,y,zg+1.55),0.5,0.5,4) if False else None
    _cyl(bm,(x-0.56,y,zg+1.55),(x+0.56,y,zg+1.55),0.028,0.028,8)
    _cyl(bm,(x,y-0.48,zg+1.38),(x,y+0.48,zg+1.38),0.028,0.028,8)
    for sx in (-0.52,0.52):
        for sy in (-0.03,0.03): _cyl(bm,(x+sx,y+sy,zg+1.55),(x+sx,y+sy,zg+1.28),0.010,0.008,6)
        _ball(bm,(x+sx,y,zg+1.26),0.035,6)
        _cyl(bm,(x+sx,y,zg+1.24),(x+sx,y,zg+1.06),0.013,0.012,6)
    # 鹦鹉站在中心横杆
    px,py,pz=x+0.10,y,zg+1.62
    _ball(bm,(px,py,pz+0.10),0.125,10,(0.9,0.8,1.35))
    _ball(bm,(px+0.03,py,pz+0.25),0.085,10,(1,0.95,1.0))
    _ball(bm,(px+0.12,py,pz+0.24),0.055,8,(1.5,0.9,0.8))  # 喙
    _cyl(bm,(px-0.02,py,pz+0.19),(px-0.02,py,pz+0.27),0.015,0.012,6) # 眼
    _boxb(bm,px-0.02,py,pz-0.06,0.10,0.15,0.30,0.15,0.04)  # 翅
    _boxb(bm,px-0.40,py,pz-0.18,0.62,0.045,0.11,-0.24,0.03) # 尾
    _cyl(bm,(px+0.03,py-0.04,pz-0.01),(px+0.04,py-0.05,pz-0.08),0.02,0.018,6); _cyl(bm,(px+0.03,py+0.04,pz-0.01),(px+0.04,py+0.05,pz-0.08),0.02,0.018,6)
    finish(bm,col,'XXv2_ParrotStand')
    # 墙脚山石与竹丛
    ensure_wm(('RealFern_','RealGrass_','RealShrub_'))
    rock_pos=[(-10.9,10.2),(-6.6,10.35),(3.4,10.45),(6.0,10.15),(9.5,10.2),(-11.05,-2.7),(-11.0,-4.4),(11.05,-9.8)]
    for i,(lx,ly) in enumerate(rock_pos):
        wx,wy=P(site,lx,ly); sp.place_copy(sp.ROCK_T[(i+3)%len(sp.ROCK_T)],col,f'XXv2_WallRock_{i}',wx,wy,0.22+0.04*(i%3),0.8*i,base_z=gz(wx,wy))
    g1.bamboo_grove(col,'XXv2_Bamboo_NE',0,0,1.15,0.50,11,42,site=site,clx=8.4,cly=10.25)
    for i,(lx,ly) in enumerate([(-11.1,-5.2),(-11.0,-3.2),(-10.8,9.4),(4.6,10.55),(7.5,10.55),(-9.9,10.5)]):
        wx,wy=P(site,lx,ly); ferns=[n for n in asset_list('RealFern_') if n]; nm=ferns[i%len(ferns)] if ferns else None
        if nm: place_asset(nm,col,f'XXv2_WallFern_{i}',wx,wy,gz(wx,wy)-0.03,0.8+0.15*(i%3),i*0.8)
    # 庭院点景树两株
    for i,(lx,ly,sc) in enumerate([(-8.2,9.35,0.32),(8.5,-9.3,0.33)]):
        wx,wy=P(site,lx,ly); sp.place_copy(sp.TREE_T[(i+2)%len(sp.TREE_T)],col,f'XXv2_CourtTree_{i}',wx,wy,sc,0.5*i+rot,base_z=gz(wx,wy))
    # 轩前竹帘两幅
    bm=bmesh.new()
    for k in (-1,1):
        px,py=P(site,-8.9+k*1.25,2.85)
        # 沿轩前后方向卷帘：细竹片与横绳
        for j in range(14):
            ox=(j-6.5)*0.07; zt=ztop+3.55-0.18*abs(j-6.5)/6.5
            _cyl(bm,(px+ox*math.cos(rot),py+ox*math.sin(rot),zt),(px+ox*math.cos(rot),py+ox*math.sin(rot),zt-0.78),0.014,0.014,5)
        for zz in (0.0,-0.28,-0.56,-0.78):
            _cyl(bm,(px-0.48*math.cos(rot),py-0.48*math.sin(rot),ztop+3.35+zz),(px+0.48*math.cos(rot),py+0.48*math.sin(rot),ztop+3.35+zz),0.012,0.012,5)
    finish(bm,col,'XXv2_StudyBlinds')
    print('DETAIL_XIAOXIANG done',flush=True)

def add_blossom_cloud(col,name,cx,cy,zmin,zmax,rx,ry,seed,n=55,size=0.10):
    rng=random.Random(seed); bm=bmesh.new(); cz=(zmin+zmax)*0.58; rz=(zmax-zmin)*0.42
    for i in range(n):
        th=rng.uniform(0,2*math.pi); ph=rng.uniform(0.15,math.pi-0.15); rr=rng.uniform(0.65,1.0)
        px=cx+math.cos(th)*math.sin(ph)*rx*rr; py=cy+math.sin(th)*math.sin(ph)*ry*rr; pz=cz+math.cos(ph)*rz*rr
        nrm=Vector((math.cos(th)*math.sin(ph),math.sin(th)*math.sin(ph),math.cos(ph)+0.3)).normalized()
        s1=nrm.cross(Vector((0,0,1)))
        if s1.length<0.1: s1=Vector((1,0,0))
        s1.normalize(); s2=nrm.cross(s1).normalized(); sc=size*rng.uniform(0.75,1.3)
        # 五瓣花
        for p in range(5):
            a=2*math.pi*p/5+rng.uniform(-.15,.15); d=s1*math.cos(a)+s2*math.sin(a); c=Vector((px,py,pz))+d*sc*0.75+nrm*0.015
            # 花瓣: 小扇面四角
            b1=d*sc*0.85; b2=(s1*math.sin(a)-s2*math.cos(a))*sc*0.42
            v=[bm.verts.new(Vector((px,py,pz))+nrm*0.01),bm.verts.new(c+b2*0.5),bm.verts.new(c+b1+b2*0.15),bm.verts.new(c+b1-b2*0.15),bm.verts.new(c-b2*0.5)]
            try: bm.faces.new(v)
            except Exception: pass
        _ball(bm,tuple(Vector((px,py,pz))+nrm*0.03),sc*0.25,5)
        # 短花梗回接树冠内
        if i%2==0:
            p_in=Vector((cx+(px-cx)*0.78,cy+(py-cy)*0.78,cz+(pz-cz)*0.78))
            _cyl(bm,(px,py,pz),p_in,0.012,0.016,5)
    return finish(bm,col,name)

# ================= 5. 怡红院 =================
def build_yihong_v2(col):
    site='yihong'; rot=RZ(site); ensure_wm(('RealFern_','RealGrass_'))
    # 海棠两株（前院东西各一）与花云
    for i,(lx,ly,sc) in enumerate([(-11.2,-8.55,0.39),(11.1,-8.65,0.38)]):
        x,y=P(site,lx,ly); z=gz(x,y); ob=sp.place_copy(sp.TREE_T[(i*3+1)%len(sp.TREE_T)],col,f'YHv2_Begonia_{i}',x,y,sc,0.8*i+rot,base_z=z)
        if ob:
            bpy.context.view_layer.update(); wpts=[ob.matrix_world@Vector(c) for c in ob.bound_box]
            xs=[p.x for p in wpts]; ys=[p.y for p in wpts]; zs=[p.z for p in wpts]
            add_blossom_cloud(col,f'YHv2_BegoniaBlossoms_{i}',(min(xs)+max(xs))/2,(min(ys)+max(ys))/2,min(zs),max(zs),(max(xs)-min(xs))*0.50,(max(ys)-min(ys))*0.50,501+i,65,0.095)
    # 芍药栏（四畦）
    for nm,lx,ly,sx,sy in [('A',-6.1,-8.0,2.4,1.35),('B',6.0,-8.1,2.6,1.35),('W',-14.7,-6.3,1.9,1.2),('E',14.4,-6.4,1.8,1.2)]:
        build_peony_fence(col,'YHv2_PeonyFence_'+nm,site,lx,ly,sx,sy,seed=20+ord(nm))
    # 山石小品：西、东、后三处叠石
    for i,(lx,ly,sc,rt) in enumerate([(-17.0,-8.9,0.34,0.5),(-16.6,-7.7,0.26,1.4),(16.9,-9.2,0.32,2.1),(16.6,-7.7,0.24,0.2),(16.6,8.4,0.30,1.8),(-17.2,7.9,0.25,0.9)]):
        x,y=P(site,lx,ly); sp.place_copy(sp.ROCK_T[(i+2)%len(sp.ROCK_T)],col,f'YHv2_Rock_{i}',x,y,sc,rt+rot,base_z=gz(x,y))
    # 南墙两段与游廊围合（墙侧坐凳，内侧敞开）
    new_corridor(col,'YHv2_Corridor_SW',P(site,-17.25,-10.65),P(site,-3.45,-10.65),width=1.42,height=3.00,bay=1.85,bench=(-1,),bench_back=False)
    new_corridor(col,'YHv2_Corridor_SE',P(site,3.45,-10.65),P(site,17.25,-10.65),width=1.42,height=3.00,bay=1.85,bench=(-1,),bench_back=False)
    # 东西配房室内陈设（两亭）
    for side,clx,cly,zf,seed in [('W',-14.6,-1.8,plat_floor('亭·四角_jiangnan_43_Platform',4.3),71),('E',14.6,-1.8,plat_floor('亭·四角_jiangnan_44_Platform',4.5),72)]:
        bm=bmesh.new()
        # 地毯、方桌、两鼓凳、条案、屏风、书架、茶具、吊灯
        _boxb(bm,clx,cly,zf+0.015,2.5,2.1,0.03,0,0.008)
        _boxb(bm,clx+0.7,cly+0.2,zf+0.78,0.94,0.82,0.07,0,0.02)
        for sx in (-1,1):
            for sy in (-1,1): _boxb(bm,clx+0.7+sx*0.38,cly+0.2+sy*0.31,zf+0.40,0.085,0.085,0.72,0,0.015)
        for k in (-1,1):
            px,py=clx+0.7+k*0.85,cly-0.25; _cyl(bm,(px,py,zf+0.05),(px,py,zf+0.45),0.19,0.23,14); _cyl(bm,(px,py,zf+0.45),(px,py,zf+0.50),0.23,0.23,14)
        pts=[Vector((clx+0.7,cly+0.2,zf+0.815)),Vector((clx+0.7,cly+0.2,zf+0.96)),Vector((clx+0.7,cly+0.2,zf+1.05)),Vector((clx+0.7,cly+0.2,zf+1.10))]; _rt(bm,pts,[0.12,0.17,0.11,0.08],sides=14)
        _boxb(bm,clx-0.9,cly+0.75,zf+0.84,1.05,0.48,0.065,0,0.015)
        for sx in (-1,1):
            for sy in (-1,1): _boxb(bm,clx-0.9+sx*0.43,cly+0.75+sy*0.18,zf+0.43,0.07,0.07,0.80,0,0.014)
        # 三扇小屏
        for k in (-1,0,1):
            px,py=clx+k*0.48,cly+1.02; _boxb(bm,px,py,zf+1.05,0.46,0.045,1.84,0.15*k,0.015)
            _boxb(bm,px,py,zf+1.45,0.34,0.05,0.70,0.15*k,0.01)
        finish(bm,col,f'YHv2_WingInterior_{side}',loc=C(site),rot=rot,elev=0.0)
        build_lantern(col,f'YHv2_WingLantern_{side}',site,clx,cly,zf,0.9,0.17)
    # 绛芸轩内室补项：与已有 9 对象错位布置
    hx,hy=P(site,0,3.2); floor=plat_floor('厅堂_jiangnan_42_Platform',6.46)+0.005; bm=bmesh.new()
    # 碧纱橱：前部隔断两段（中留过道），上部棂格、下部裙板
    for sx in (-1,1):
        c0x=sx*2.25; y0=-1.55; W_=3.3
        _boxb(bm,c0x,y0,floor+1.28,W_,0.10,2.52,0,0.02)
        # 中间门洞开缝已由两段间留 1.2m；贴棂格与裙板
        for j in range(5):
            xx=c0x-1.4+j*0.7
            _boxb(bm,xx,y0-0.07,floor+0.52,0.045,0.07,0.82,0,0.01)
            _boxb(bm,xx,y0-0.07,floor+1.76,0.04,0.07,1.12,0,0.01)
        for zz in (0.12,0.92,1.18,2.34): _boxb(bm,c0x,y0-0.07,floor+zz,W_,0.08,0.065,0,0.012)
        for zz in (1.40,1.72,2.04): _boxb(bm,c0x,y0-0.075,floor+zz,W_-0.12,0.05,0.035,0,0.006)
    out=lambda bm,name: finish(bm,col,'YHv2_Interior_'+name,loc=(hx,hy),rot=rot,elev=0.0)
    out(bm,'BishaChu')
    # 挂画两幅 + 对联一对（后排西侧与东侧空墙）
    bm=bmesh.new()
    for k,(px,py,pw,ph,zz) in enumerate([(-2.3,4.92,1.05,1.55,2.85),(1.35,4.92,0.80,1.25,2.95)]):
        _boxb(bm,px,py,floor+zz,pw,0.035,ph,0,0.008)
        for sx in (-1,1): _cyl(bm,(px+sx*pw/2,py-0.03,floor+zz-ph/2-0.08),(px+sx*pw/2,py-0.03,floor+zz+ph/2+0.08),0.032,0.032,8)
        _boxb(bm,px,py-0.03,floor+zz,pw*0.72,0.03,ph*0.76,0,0.004)
    for sx in (-1,1):
        _boxb(bm,sx*1.35,4.91,floor+2.75,0.22,0.035,1.42,0,0.006)
    out(bm,'ScrollsCouplets')
    # 香几香炉
    bm=bmesh.new(); ix,iy=-1.15,2.35
    _cyl(bm,(ix,iy,floor+0.04),(ix,iy,floor+0.10),0.24,0.25,8); _cyl(bm,(ix,iy,floor+0.10),(ix,iy,floor+0.78),0.075,0.065,8); _cyl(bm,(ix,iy,floor+0.78),(ix,iy,floor+0.86),0.24,0.28,8)
    _cyl(bm,(ix,iy,floor+0.87),(ix,iy,floor+1.03),0.10,0.16,14); _cyl(bm,(ix,iy,floor+1.03),(ix,iy,floor+1.10),0.17,0.13,14)
    for a in (0,math.pi): _boxb(bm,ix+math.cos(a)*0.21,iy,floor+1.06,0.035,0.045,0.13,0,0.01)
    # 烛台一对（桌上）
    for sx in (-1,1):
        cx0,cy0=3.8+sx*0.46,0.65+0.12
        _cyl(bm,(cx0,cy0,floor+0.84),(cx0,cy0,floor+0.89),0.10,0.08,10); _cyl(bm,(cx0,cy0,floor+0.89),(cx0,cy0,floor+1.28),0.028,0.022,8); _cyl(bm,(cx0,cy0,floor+1.28),(cx0,cy0,floor+1.34),0.085,0.055,10)
        _cyl(bm,(cx0,cy0,floor+1.34),(cx0,cy0,floor+1.50),0.035,0.032,8)
    out(bm,'IncenseCandles')
    # 铜镜妆奁、衣架、脚踏、痰盒、茶具盘
    bm=bmesh.new(); tx,ty=-1.8,0.45
    _boxb(bm,tx,ty,floor+0.08,1.15,0.56,0.16,0,0.025) # 妆台
    for sx in (-1,1): _boxb(bm,tx+sx*0.48,ty,floor+0.36,0.09,0.44,0.50,0,0.02)
    _boxb(bm,tx,ty+0.10,floor+0.63,0.68,0.16,0.055,0,0.015); _boxb(bm,tx,ty-0.12,floor+0.36,0.40,0.30,0.30,0,0.02)
    _cyl(bm,(tx,ty+0.17,floor+0.80),(tx,ty+0.20,floor+0.80),0.24,0.24,24); _cyl(bm,(tx,ty+0.19,floor+0.90),(tx,ty+0.19,floor+0.94),0.22,0.22,16)
    for sx in (-1,1): _boxb(bm,tx+sx*0.27,ty+0.18,floor+1.03,0.05,0.05,0.44,0,0.014)
    _boxb(bm,tx,ty+0.18,floor+1.24,0.54,0.06,0.08,0,0.02)
    # 妆奁箱、镜匣
    _boxb(bm,tx+0.38,ty-0.02,floor+0.72,0.28,0.22,0.19,0.1,0.025); _boxb(bm,tx+0.38,ty-0.02,floor+0.82,0.30,0.24,0.04,0.1,0.015)
    # 衣架
    ax,ay=-5.25,-0.10
    for sy in (-1,1): _boxb(bm,ax,ay+sy*0.42,floor+0.92,0.09,0.09,1.78,0,0.02)
    _boxb(bm,ax,ay,floor+1.74,0.11,1.12,0.10,0,0.02); _boxb(bm,ax,ay,floor+1.34,0.08,1.0,0.07,0,0.015)
    for sy in (-1,1): _boxb(bm,ax,ay+sy*0.45,floor+0.07,0.28,0.13,0.10,0,0.025)
    # 搭在衣架上的罗披
    _boxb(bm,ax-0.02,ay,floor+1.42,0.10,0.85,0.86,0,0.05); _boxb(bm,ax-0.12,ay-0.10,floor+1.02,0.06,0.46,0.72,0.12,0.04)
    # 脚踏两处
    for px,py in [(-4.15,2.22),(3.8,5.05)]:
        _boxb(bm,px,py,floor+0.17,0.86,0.36,0.10,0,0.02)
        for sx in (-1,1): _boxb(bm,px+sx*0.35,py,floor+0.08,0.12,0.30,0.16,0,0.012)
    # 痰盒、铜盆
    for px,py in [(-1.2,1.7),(1.2,1.4)]:
        _cyl(bm,(px,py,floor),(px,py,floor+0.14),0.14,0.17,14); _cyl(bm,(px,py,floor+0.14),(px,py,floor+0.18),0.18,0.16,14)
    # 茶具博古盘一对
    for px,py in [(3.2,0.45),(4.3,0.85)]:
        _cyl(bm,(px,py,floor+0.84),(px,py,floor+0.87),0.25,0.25,16)
        _cyl(bm,(px-0.05,py,floor+0.87),(px-0.05,py,floor+1.0),0.11,0.08,12)
        for k in (-1,1): _cyl(bm,(px+0.13,py+k*0.10,floor+0.87),(px+0.13,py+k*0.10,floor+0.92),0.04,0.034,8)
    out(bm,'DressingClothesTea')
    # 床后围屏（四扇）
    bm=bmesh.new(); bx,by=-4.15,3.55
    for k in range(4):
        px=bx-1.44+k*0.96; py=by+1.36
        _boxb(bm,px,py,floor+1.45,0.86,0.05,2.05,0,0.015)
        _boxb(bm,px,py,floor+1.05,0.72,0.055,0.80,0,0.02); _boxb(bm,px,py,floor+1.85,0.68,0.055,0.72,0,0.012)
        for j in (-1,0,1): _boxb(bm,px+j*0.20,py-0.02,floor+1.85,0.035,0.06,0.62,0,0.006)
    out(bm,'BedScreen')
    # 挂灯补两盏
    build_lantern(col,'YHv2_Interior_WallLantern_0',site,-2.4,3.2-0.8,floor,0.9,0.17)
    print('DETAIL_YIHONG done',flush=True)

def build_vine_patch(col,name,site,plane,fixed,center_t,zbase,width,height,outdir=1.0,seed=1,nleaf=100):
    """墙面/柱面攀援藤蔓：主藤、侧枝、卷须与成簇心形叶。plane='x' 沿局部分 x 展开（固定 y），'y' 沿局部 y 展开（固定 x）。"""
    rng=random.Random(seed); bm=bmesh.new()
    def pt(t,v,z):
        if plane=='x': return Vector((t,fixed+v*outdir,z))
        else: return Vector((fixed+v*outdir,t,z))
    def add_stem(pts,r0=0.032,r1=0.016):
        _rt(bm,pts,[r0+(r1-r0)*i/(len(pts)-1) for i in range(len(pts))],sides=6)
    stems=5
    for si in range(stems):
        t0=center_t+rng.uniform(-width*0.48,width*0.48); t=t0; hh=height*rng.uniform(0.55,0.98); nseg=8
        pts=[pt(t0,0.03,zbase)]
        for k in range(1,nseg+1):
            zz=zbase+hh*k/nseg; t+=(center_t-t)*0.10*(k/nseg)+rng.uniform(-0.18,0.18); t=max(center_t-width/2,min(center_t+width/2,t))
            pts.append(pt(t,0.05+0.04*math.sin(k*1.4+si),zz))
            if k>=3 and (k%2==1):
                tt=t+rng.choice([-1,1])*rng.uniform(0.18,0.38); zz2=zz+rng.uniform(-0.12,0.20)
                add_stem([pts[-1],pt((t+tt)/2,0.07,zz2-0.08),pt(tt,0.05,zz2)],0.022,0.010)
                # 卷须
                if k%4==1:
                    curl=[pt(tt,0.08,zz2)]; ccx,ccz=tt,zz2
                    for j in range(1,6):
                        a=j*1.3; curl.append(pt(ccx+0.08*math.cos(a)*j/5,0.09,ccz+0.08*math.sin(a)*j/5+0.04*j)); add_stem(curl,0.014,0.006); curl=[curl[-1]]
            # 叶片簇
            t_leaf=rng.uniform(0.62,1.0)
            for j in range(3 if k%2==0 else 2):
                lt=t+rng.uniform(-width/nseg*0.8,width/nseg*0.8); lz=zz+rng.uniform(-0.18,0.18); lv=rng.uniform(0.02,0.16)
                c=pt(lt,lv,lz); ang=rng.uniform(0,6.28); L=rng.uniform(0.11,0.21); Wd=rng.uniform(0.07,0.13)
                if plane=='x': bx=Vector((math.cos(ang),0,math.sin(ang))); by=Vector((0,1,0)); nn=Vector((0,outdir,0))
                else: bx=Vector((0,math.cos(ang),math.sin(ang))); by=Vector((1,0,0)); nn=Vector((outdir,0,0))
                # 心形五边叶
                vs=[c, c+bx*L*0.45+by*Wd*0.55, c+bx*L+by*Wd*0.18, c+bx*L-by*Wd*0.18, c+bx*L*0.45-by*Wd*0.55]
                vv=[bm.verts.new(v+nn*0.02) for v in vs]
                try: bm.faces.new(vv)
                except Exception: pass
        add_stem(pts,0.036,0.018)
    # 底部小草与藤根
    for j in range(8):
        tt=center_t+rng.uniform(-width*0.45,width*0.45); p=pt(tt,0.10,zbase+0.02)
        for k in range(3):
            a=rng.uniform(0,6.28); q=p+Vector((math.cos(a)*0.14,math.sin(a)*0.06,0.22+rng.uniform(0,0.12)))
            _rt(bm,[p,q],[0.018,0.005],sides=5)
    return finish(bm,col,name,loc=C(site),rot=RZ(site),elev=0.0)

# ================= 6. 蘅芜苑 =================
def build_hengwu_v2(col):
    site='hengwu'; rot=RZ(site)
    # 无洞大假山石屏（西墙内侧纵列，五主峰加低石连接）
    row=[(-14.45,-1.35,0.62,0.3,1.25),(-14.52,0.35,0.74,1.5,1.25),(-14.48,2.30,0.80,2.7,1.32),(-14.55,4.28,0.72,0.8,1.28),(-14.42,6.05,0.62,2.1,1.18)]
    for i,(lx,ly,sc,rt,zstretch) in enumerate(row):
        x,y=P(site,lx,ly); ob=sp.place_copy(sp.ROCK_T[(i+2)%len(sp.ROCK_T)],col,f'HWv2_RockScreen_{i}',x,y,sc,rt+rot,base_z=gz(x,y))
        if ob: ob.scale.z*=zstretch
        # 石顶云头叠石
        if i in (1,2,3):
            x2,y2=P(site,lx+0.1,ly+0.2); ob2=sp.place_copy(sp.ROCK_T[(i+5)%len(sp.ROCK_T)],col,f'HWv2_RockScreenTop_{i}',x2,y2,sc*0.52,rt*1.7+rot,base_z=gz(x,y),zadd=2.20+0.15*(i%2)); 
            if ob2: ob2.scale.z*=1.15
    for i,(lx,ly,sc,rt) in enumerate([(-14.35,-2.3,0.34,0.8),(-14.3,1.3,0.30,1.9),(-14.32,3.2,0.33,2.6),(-14.3,5.2,0.30,0.4),(-14.35,7.1,0.28,1.2)]):
        x,y=P(site,lx,ly); sp.place_copy(sp.ROCK_T[(i+1)%len(sp.ROCK_T)],col,f'HWv2_RockScreenBase_{i}',x,y,sc,rt+rot,base_z=gz(x,y))
    # 抄手游廊：西侧通长、东侧后半，贴墙侧设坐凳
    new_corridor(col,'HWv2_Corridor_West',P(site,-10.28,-5.75),P(site,-10.28,6.95),width=1.80,height=3.06,bay=1.75,bench=(1,),bench_back=False)
    new_corridor(col,'HWv2_Corridor_East',P(site,10.28,0.25),P(site,10.28,7.75),width=1.80,height=3.06,bay=1.75,bench=(-1,),bench_back=False)
    # 藤蔓攀附：前檐四柱/墙面、东西山墙与后墙两角
    patches=[('x',-2.62,-5.25,2.90,1.15,3.45,-1,211,45),('x',-2.62,-3.55,2.90,1.05,3.40,-1,212,42),
             ('x',-2.62,3.55,2.90,1.05,3.40,-1,213,42),('x',-2.62,5.25,2.90,1.15,3.45,-1,214,45),
             ('y',-6.66,0.2,2.90,1.65,3.55,-1,215,65),('y',-6.66,4.8,2.92,1.55,3.40,-1,216,60),
             ('y',6.66,1.2,2.90,1.55,3.30,1,217,55),('y',6.66,5.4,2.90,1.50,3.45,1,218,58),
             ('x',8.08,-4.4,2.90,1.5,3.4,1,219,55),('x',8.08,4.6,2.90,1.5,3.3,1,220,52)]
    for i,(plane,fixed,ct,zbase,wd,ht,out,seed,nl) in enumerate(patches):
        if plane=='x': zb=gz(*P(site,ct,fixed))
        else: zb=gz(*P(site,fixed,ct))
        build_vine_patch(col,f'HWv2_Vines_{i}',site,plane,fixed,ct,zb-0.03,wd,ht,out,seed,nl)
    # 五间清厦内部陈设
    zf=plat_floor('厅堂_jiangnan_45_Platform',8.45)+0.006
    build_hall_furnish(col,'HWv2_Interior',site,0.0,2.8,zf,seed=301,style='seat')
    # 廊下盆兰与阶前石灯
    for i,(lx,ly) in enumerate([(-9.0,-2.6),(9.0,-2.2)]):
        build_stone_lantern(col,f'HWv2_StoneLantern_{i}',site,lx,ly)
    # 前院石盆植藤两处
    for i,(lx,ly) in enumerate([(-3.7,-5.9),(3.6,-5.9)]):
        x,y=P(site,lx,ly); zg=gz(x,y); bm=bmesh.new()
        _cyl(bm,(x,y,zg),(x,y,zg+0.34),0.26,0.40,14); _cyl(bm,(x,y,zg+0.30),(x,y,zg+0.40),0.42,0.34,14)
        _rt(bm,[Vector((x,y,zg+0.38)),Vector((x+0.08,y,zg+0.86)),Vector((x-0.12,y+0.1,zg+1.35))],[0.035,0.028,0.014],sides=6)
        for k in range(12):
            a=k*2.1; zz=zg+0.55+0.065*k; c=Vector((x+0.12*math.cos(a*1.7),y+0.12*math.sin(a*1.5),zz)); bx=Vector((math.cos(a),math.sin(a),0.4)).normalized()*0.16; by=Vector((-math.sin(a),math.cos(a),0))*0.09
            vv=[bm.verts.new(c),bm.verts.new(c+bx*0.5+by),bm.verts.new(c+bx),bm.verts.new(c+bx*0.5-by)]; bm.faces.new(vv)
        finish(bm,col,f'HWv2_PlantPot_{i}')
    print('DETAIL_HENGWU done',flush=True)

# ================= 7. 稻香村 =================
def _dxw(site,lx,ly):
    x,y=P(site,lx,ly); return x,y,gz(x,y)

def build_daoxiang_v2(col):
    site='daoxiang'; rot=RZ(site); ensure_wm(('RealFern_','RealGrass_','RealShrub_','WmReed_'))
    def outb(bm,name): return finish(bm,col,'DXv2_'+name,loc=C(site),rot=rot,elev=0.0)
    # 石碾：圆形碾盘与碾槽、中心石轴、石碾轮、木架
    bm=bmesh.new(); cx,cy=15.35,-1.55; x,y,z0=_dxw(site,cx,cy)
    zbase=z0
    # 碾盘座与圆环槽（局部坐标）
    _cyl(bm,(cx,cy,zbase-0.05),(cx,cy,zbase+0.16),1.08,1.06,28)
    for k in range(28):
        a=2*math.pi*k/28; a2=2*math.pi*(k+1)/28; am=(a+a2)/2
        _boxb(bm,cx+math.cos(am)*0.77,cy+math.sin(am)*0.77,zbase+0.25,0.25,0.30,0.20,am+math.pi/2,0.02)
    _cyl(bm,(cx,cy,zbase+0.16),(cx,cy,zbase+0.42),0.58,0.54,24)
    _cyl(bm,(cx,cy,zbase+0.42),(cx,cy,zbase+1.05),0.11,0.095,12)
    # 碾轮（圆柱横置贴槽）
    wa=math.radians(-40); wr=0.66; wx=cx+math.cos(wa)*wr; wy=cy+math.sin(wa)*wr
    tx,ty=-math.sin(wa),math.cos(wa); rw=0.40; th=0.27
    _cyl(bm,(wx-tx*th/2,wy-ty*th/2,zbase+0.68),(wx+tx*th/2,wy+ty*th/2,zbase+0.68),0.43,0.43,24)
    _cyl(bm,(wx-tx*(th/2+0.03),wy-ty*(th/2+0.03),zbase+0.68),(wx+tx*(th/2+0.03),wy+ty*(th/2+0.03),zbase+0.68),0.13,0.13,12)
    # 横轴与木架
    _cyl(bm,(cx,cy,zbase+0.92),(wx,wy,zbase+0.82),0.07,0.065,10)
    _cyl(bm,(cx,cy,zbase+1.02),(cx-0.95,cy+0.15,zbase+1.02),0.065,0.055,10)
    _cyl(bm,(cx,cy,zbase+0.92),(cx+0.72,cy-0.55,zbase+0.92),0.062,0.052,10)
    outb(bm,'Millstone')
    # 草垛两座
    for hi,(hx_,hy_,sc) in enumerate([(16.25,4.98,0.92),(16.30,-4.95,0.82)]):
        bm=bmesh.new(); x,y=hx_,hy_; z0=gz(*P(site,x,y)); rng=random.Random(700+hi)
        R0=0.72*sc; H0=1.85*sc
        pts=[Vector((x,y,z0+0.02)),Vector((x,y,z0+H0*0.30)),Vector((x,y,z0+H0*0.68)),Vector((x,y,z0+H0*0.93)),Vector((x,y,z0+H0))]
        _rt(bm,pts,[R0,R0*0.95,R0*0.66,R0*0.30,0.05],sides=18)
        # 束草纹理与垂穗
        for k in range(44):
            a=math.pi*2*k/44; rr=R0*rng.uniform(0.82,1.04); top=z0+H0*rng.uniform(0.55,0.95)
            p0=Vector((x+math.cos(a)*rr*0.55,y+math.sin(a)*rr*0.55,z0+H0*0.40))
            p1=Vector((x+math.cos(a)*rr,y+math.sin(a)*rr,top*0.82+z0*0.18))
            p2=Vector((x+math.cos(a)*rr*1.04,y+math.sin(a)*rr*1.04,z0+rng.uniform(0.10,0.25)))
            _rt(bm,[p0,p1,p2],[0.032,0.028,0.012],sides=5)
        for zz in (z0+H0*0.33,z0+H0*0.55):
            _rt(bm,[Vector((x+math.cos(a)*R0*0.95,y+math.sin(a)*R0*0.95,zz)) for a in [2*math.pi*k/20 for k in range(21)]],[0.035]*21,sides=5)
        outb(bm,f'Haystack_{hi}')
    # 鸡四只
    for ci,(lx,ly,fa,sc) in enumerate([(2.25,-5.10,0.7,0.88),(3.35,-5.35,2.2,0.95),(4.55,-5.05,-0.4,0.84),(4.0,-5.55,1.4,0.80)]):
        bm=bmesh.new(); x,y=lx,ly; z0=gz(*P(site,x,y)); c,sn=math.cos(fa),math.sin(fa); ux,uy=c,sn; vx,vy=-sn,c
        def CP(u,v,w): return (x+ux*u+vx*v, y+uy*u+vy*v, z0+w)
        # 身、颈、头、喙、肉冠、肉垂、翅、尾羽、腿爪
        _ball(bm,CP(0,0,0.34*sc),0.25*sc,10,(1.25,0.86,1.0))
        _ball(bm,CP(0.18*sc,0,0.48*sc),0.16*sc,10,(1.0,0.85,1.1))
        _ball(bm,CP(0.28*sc,0,0.63*sc),0.115*sc,10,(1.0,0.9,1.0))
        _cyl(bm,CP(0.35*sc,0,0.62*sc),CP(0.46*sc,0,0.60*sc),0.052*sc,0.008*sc,8)
        for k in range(3): _boxb(bm,*CP(0.26*sc+k*0.025*sc,0,0.72*sc),0.05*sc,0.035*sc,0.09*sc,fa,0.015)
        _ball(bm,CP(0.34*sc,0,0.55*sc),0.042*sc,6,(1,0.8,1.3))
        for sy in (-1,1):
            _boxb(bm,*CP(0.0,sy*0.18*sc,0.35*sc),0.32*sc,0.08*sc,0.20*sc,fa+sy*0.15,0.04)
            _cyl(bm,CP(0.02*sc,sy*0.09*sc,0.12*sc),CP(0.02*sc,sy*0.10*sc,0.56*sc),0.022*sc,0.018*sc,6)
            for k in (-1,0,1): _cyl(bm,CP(0.02*sc,sy*0.10*sc,0.01),CP((0.10+k*0.05)*sc,sy*0.10*sc,0.0),0.014*sc,0.008*sc,5)
        # 尾羽三片翘起
        for k in range(3):
            a=0.55+k*0.38; p0=Vector(CP(-0.23*sc,0,0.38*sc)); p1=Vector(CP(-0.38*sc,0,0.55*sc)); p2=Vector(CP(-0.48*sc,0.04*(k-1)*sc,0.48*sc+0.13*sc*math.sin(a)))
            _rt(bm,[p0,p1,p2],[0.05*sc,0.065*sc,0.016*sc],sides=6)
        outb(bm,f'Chicken_{ci}')
    # 黄狗一只（坐姿）
    bm=bmesh.new(); x,y=2.45,-0.55; z0=gz(*P(site,x,y)); fa=math.pi*0.92; c,sn=math.cos(fa),math.sin(fa); ux,uy=c,sn; vx,vy=-sn,c
    def DP(u,v,w): return (x+ux*u+vx*v,y+uy*u+vy*v,z0+w)
    _ball(bm,DP(0,0,0.42),0.32,12,(1.0,0.86,1.1)) # 胸
    _ball(bm,DP(-0.18,0,0.34),0.30,12,(1.1,0.95,1.0)) # 后躯
    _ball(bm,DP(0.05,0,0.66),0.22,12,(1.0,0.95,1.0)) # 颈
    _ball(bm,DP(0.10,0,0.92),0.19,12,(1.0,0.92,0.95)) # 头
    _ball(bm,DP(0.26,0,0.86),0.12,10,(1.15,0.85,0.75)) # 吻
    _ball(bm,DP(0.35,0,0.88),0.04,8) # 鼻
    for sy in (-1,1):
        _ball(bm,DP(0.02,sy*0.14,1.07),0.085,8,(0.65,0.55,1.35)) # 耳
        _ball(bm,DP(0.27,sy*0.085,0.96),0.025,6) # 眼
        _cyl(bm,DP(0.14,sy*0.12,0.05),DP(0.13,sy*0.12,0.62),0.065,0.055,8)
        _ball(bm,DP(0.19,sy*0.12,0.04),0.085,8,(1.4,0.9,0.6))
        _ball(bm,DP(-0.08,sy*0.20,0.18),0.16,10,(1.1,0.8,0.9))
    # 尾巴卷起
    tp=[DP(-0.34,0,0.34),DP(-0.49,0,0.50),DP(-0.50,0,0.76),DP(-0.38,0,0.90),DP(-0.27,0,0.79)]
    _rt(bm,tp,[0.075,0.07,0.06,0.048,0.035],sides=7)
    # 项圈
    _rt(bm,[DP(0.07,math.cos(a)*0.20,0.65+math.sin(a)*0.20) for a in [2*math.pi*k/14 for k in range(15)]],[0.03]*15,sides=6)
    outb(bm,'Dog')
    # 小犬舍
    bm=bmesh.new(); x,y=3.65,-0.55; z0=gz(*P(site,x,y))
    _boxb(bm,x,y,z0+0.42,1.15,0.85,0.84,0.15,0.03)
    _boxb(bm,x,y-0.24,z0+0.35,0.86,0.40,0.70,0.15,0.03)
    # 屋顶两坡
    for sy in (-1,1):
        _boxb(bm,x+sy*0.23*math.cos(0.15),y+sy*0.23*math.sin(0.15),z0+1.02,1.42,0.62,0.10,0.15,0.025)
    outb(bm,'Doghouse')
    # 场院：鹅卵石/乱石铺地椭圆压顶 + 簸箕、扫帚、粮袋、谷堆
    cx,cy=-3.25,-5.12; x,y,z0=_dxw(site,cx,cy); bm=bmesh.new()
    # 椭圆环形沿石
    for k in range(30):
        a0=2*math.pi*k/30; a1=2*math.pi*(k+1)/30; am=(a0+a1)/2
        _boxb(bm,cx+math.cos(am)*1.72,cy+math.sin(am)*0.63,z0+0.055,0.42,0.10,0.12,am+math.pi/2,0.02)
    # 内部小卵石拼花（同心波纹）
    rng=random.Random(811)
    for k in range(130):
        a=rng.uniform(0,6.28); rr=math.sqrt(rng.random()); px=cx+math.cos(a)*1.56*rr; py=cy+math.sin(a)*0.52*rr
        if rr<0.22: continue
        _ball(bm,(px,py,z0+0.05+rng.uniform(0,0.015)),rng.uniform(0.04,0.075),6,(1.1,1.0,0.55))
    for rr in (0.45,0.9,1.32):
        _rt(bm,[Vector((cx+math.cos(a)*rr,cy+math.sin(a)*rr*0.37,z0+0.06)) for a in [2*math.pi*k/22 for k in range(23)]],[0.028]*23,sides=5)
    # 圆形石碾小谷堆（场院中央）
    _rt(bm,[Vector((cx-0.25,cy+0.02,z0+0.06)),Vector((cx-0.25,cy+0.02,z0+0.22)),Vector((cx-0.25,cy+0.02,z0+0.36))],[0.50,0.38,0.06],sides=16)
    # 簸箕与扫帚
    _boxb(bm,cx+0.72,cy+0.18,z0+0.10,0.55,0.44,0.05,0.4,0.04); _boxb(bm,cx+0.92,cy+0.28,z0+0.12,0.5,0.045,0.035,0.4,0.02)
    for k in range(4): _boxb(bm,cx+0.9+k*0.05,cy+0.28+k*0.02,z0+0.12,0.045,0.14,0.03,0.4,0.01)
    # 扫帚靠边
    _cyl(bm,(cx-1.35,cy+0.42,z0+0.04),(cx-1.12,cy+0.35,z0+1.18),0.025,0.022,8)
    for k in range(6):
        a=k*1.0; _rt(bm,[Vector((cx-1.35,cy+0.42,z0+0.10)),Vector((cx-1.46-0.04*k,cy+0.48+0.02*k,z0+0.01))],[0.018,0.008],sides=5)
    # 粮袋两只
    for bi,(bx,by,bz) in enumerate([(-4.65,-4.82,0.0),(-4.48,-4.56,0.16)]):
        pts=[Vector((bx,by,z0+bz+0.03)),Vector((bx,by,z0+bz+0.22)),Vector((bx,by,z0+bz+0.46)),Vector((bx+0.02,by,z0+bz+0.60))]
        _rt(bm,pts,[0.18,0.27,0.23,0.08],sides=12); _cyl(bm,(bx+0.02,by,z0+bz+0.58),(bx+0.02,by,z0+bz+0.67),0.075,0.11,8)
    outb(bm,'ThreshingYard')
    # 酒幌（无字素面褐边旗 + 葫芦小幌，不写文字）
    cx,cy=2.65,-7.65; x,y=cx,cy; z0=gz(*P(site,x,y)); bm=bmesh.new()
    _boxb(bm,x,y,z0+0.15,0.58,0.58,0.30,rot+0.2,0.04); _boxb(bm,x,y,z0+0.36,0.34,0.34,0.20,rot+0.2,0.03)
    _rt(bm,[Vector((x,y,z0+0.30)),Vector((x+0.03,y,z0+2.5)),Vector((x-0.02,y,z0+4.35))],[0.065,0.055,0.038],sides=8)
    # 横杆与垂旗（褶皱布面）
    top=Vector((x,y+0.22,z0+4.12)); _rt(bm,[Vector((x-0.05,y,z0+4.10)),Vector((x+0.05,y+1.05,z0+4.10))],[0.032,0.028],sides=7)
    # 旗布：从横杆垂下，三幅折叠
    for panel,(y0,y1) in enumerate([(0.16,0.92)]):
        NX=10; NZ=14; grid_t=[]; grid_b=[]
        for iz in range(NZ+1):
            zt=z0+4.08-1.55*iz/NZ; row=[]
            for ix in range(NX+1):
                t=ix/NX; yy=y+y0+(y1-y0)*t; xx=x+0.06+0.10*math.sin(t*math.pi*2.5+iz*0.22)*min(1,iz/3)+0.02*math.sin(iz*1.2)
                row.append(bm.verts.new(Vector((xx,yy,zt-0.05*math.sin(t*math.pi*3)*iz/NZ))))
            grid_b.append(row)
        for iz in range(NZ):
            for ix in range(NX):
                bm.faces.new((grid_b[iz][ix],grid_b[iz][ix+1],grid_b[iz+1][ix+1],grid_b[iz+1][ix]))
    # 旗边镶条与下摆穗
    _rt(bm,[Vector((x+0.05,y+0.15,z0+2.57)),Vector((x+0.05,y+0.93,z0+2.57))],[0.035,0.035],sides=6)
    for k in range(7):
        yy=y+0.20+k*0.105; _cyl(bm,(x+0.03,yy,z0+2.60),(x+0.03,yy,z0+2.34),0.012,0.006,5)
    # 葫芦幌子挂在杆侧
    hx,hy=x+0.45,y+0.30
    _cyl(bm,(x+0.05,y+0.30,z0+3.22),(hx,hy,z0+3.20),0.02,0.02,6)
    _ball(bm,(hx,hy,z0+2.95),0.13,12,(1,0.92,1.05)); _ball(bm,(hx,hy,z0+2.72),0.19,12,(1,0.92,1.05)); _cyl(bm,(hx,hy,z0+3.1),(hx,hy,z0+3.23),0.035,0.028,8)
    outb(bm,'WineBanner')
    # 第二座瓜架（西侧）：木竹拱架、藤叶、丝瓜南瓜葫芦
    lx,ly=-3.45,-4.12; x,y=lx,ly; z0=gz(*P(site,x,y)); w,d,h=2.55,1.15,2.02; bm=bmesh.new(); rng=random.Random(92)
    def LP(u,v,zz): return Vector((x+u,y+v,z0+zz))
    # 四立柱与拱顶横杆
    for sx in (-1,1):
        for sy in (-1,1):
            _rt(bm,[LP(sx*w/2,sy*d/2,0),LP(sx*w/2,sy*d/2,h)],[0.045,0.035],sides=7)
    for i in range(5):
        u=-w/2+w*i/4
        for arch in (-1,1):
            pts=[LP(u,arch*d/2*math.cos(a),h+d/2*0.82*math.sin(a)) for a in [math.pi*k/8 for k in range(9)]]
            _rt(bm,pts,[0.036]*9,sides=6)
    for sy in (-1,1): _rt(bm,[LP(-w/2,sy*d/2,h),LP(w/2,sy*d/2,h)],[0.04,0.04],sides=7)
    for u in (-w/4,0,w/4):
        for sy in (-1,1): _rt(bm,[LP(u,sy*d/2,0.2),LP(u,sy*d/2,h)],[0.022,0.02],sides=5)
    # 藤蔓与叶
    for vi in range(14):
        u=rng.uniform(-w/2,w/2); sy=rng.choice([-1,1]); zz0=rng.uniform(0.15,h*0.65)
        pts=[LP(u,sy*d/2+0.02*sy,zz0),LP(u+rng.uniform(-.25,.25),sy*(d/2+0.10),zz0+0.45),LP(u+rng.uniform(-.4,.4),sy*(d/2-0.10),min(h+0.15,zz0+0.95))]
        _rt(bm,pts,[0.025,0.020,0.012],sides=5)
        for j in range(4):
            p=pts[-1].lerp(pts[-2],j/4.0); a=rng.uniform(0,6.28); L=rng.uniform(0.15,0.25); Wd=rng.uniform(0.10,0.16); bx=Vector((math.cos(a),math.sin(a),rng.uniform(-.1,.4))).normalized(); by=bx.cross(Vector((0,0,1))).normalized()
            vs=[bm.verts.new(p),bm.verts.new(p+bx*L*.5+by*Wd),bm.verts.new(p+bx*L),bm.verts.new(p+bx*L*.5-by*Wd)]; bm.faces.new(vs)
    # 棚顶密叶
    for j in range(90):
        u=rng.uniform(-w/2,w/2); v=rng.uniform(-d/2,d/2); zz=h+d/2*0.82*math.sqrt(max(0,1-(v/(d/2))**2))+rng.uniform(0.02,0.14)
        p=LP(u,v,zz); a=rng.uniform(0,6.28); L=rng.uniform(0.12,0.22); Wd=rng.uniform(0.08,0.13); bx=Vector((math.cos(a),math.sin(a),rng.uniform(-.25,.25))).normalized(); by=bx.cross(Vector((0,0,1))).normalized()
        vs=[bm.verts.new(p),bm.verts.new(p+bx*L*.5+by*Wd),bm.verts.new(p+bx*L),bm.verts.new(p+bx*L*.5-by*Wd)]; bm.faces.new(vs)
    # 悬挂丝瓜/葫芦（长条与球葫芦）
    for j in range(9):
        u=rng.uniform(-w/2+.15,w/2-.15); v=rng.uniform(-d/2+.1,d/2-.1); zt=h*0.93-0.20; ln=rng.uniform(0.35,0.62)
        if j%3==0:
            _rt(bm,[LP(u,v,zt),LP(u+0.04,v+0.03,zt-ln*0.55),LP(u+0.02,v+0.02,zt-ln)],[0.045,0.058,0.03],sides=8)
            _rt(bm,[LP(u,v,zt),LP(u,v,zt+0.16)],[0.015,0.012],sides=5)
        elif j%3==1:
            _ball(bm,LP(u,v,zt-0.22),0.11,8,(1,1,1.05)); _ball(bm,LP(u,v,zt-0.40),0.17,10,(1,1,1.08)); _rt(bm,[LP(u,v,zt),LP(u,v,zt+0.13)],[0.018,0.012],sides=5)
        else:
            _rt(bm,[LP(u,v,zt),LP(u+0.04,v+0.03,zt-ln*0.55),LP(u+0.02,v+0.02,zt-ln)],[0.045,0.058,0.03],sides=8)
            _rt(bm,[LP(u,v,zt),LP(u,v,zt+0.16)],[0.015,0.012],sides=5)
    outb(bm,'Trellis_West')
    # 篱笆杂草与墙根蕨
    fern_names=asset_list('RealFern_'); grass_names=asset_list('RealGrass_'); shrub_names=[n for n in asset_list('RealShrub_')]
    spots=[(-16.9,-4.9),(-16.2,-5.55),(-13.8,-5.55),(-11.0,-5.55),(-9.0,-5.55),(-7.0,-5.55),(-5.9,-5.5),(-1.6,-5.55),(1.6,-5.5),(5.7,-5.5),(6.0,-5.1),(12.0,-5.59),(15.0,-5.55),(17.1,-5.4),(17.3,-3.0),(17.2,-0.6),(17.3,1.8),(17.1,4.5),(17.0,5.5),(15.6,5.6),(12.8,5.55),(8.0,5.6),(3.5,5.6),(0.0,5.65),(-3.2,5.6),(-7.0,5.6),(-10.8,5.55),(-14.5,5.55),(-17.2,4.3),(-17.3,1.0),(-17.2,-2.5),(-9.4,4.9),(-6.8,5.1),(11.2,-5.35),(13.9,5.1)]
    for i,(lx,ly) in enumerate(spots):
        x,y=P(site,lx,ly); z0=gz(x,y)
        if i%3==0 and fern_names: place_asset(fern_names[(i//3)%len(fern_names)],col,f'DXv2_FenceFern_{i}',x,y,z0-0.02,0.75+0.16*(i%4),i*0.6)
        elif i%3==1 and grass_names: place_asset(grass_names[(i//3)%len(grass_names)],col,f'DXv2_FenceGrass_{i}',x,y,z0-0.02,0.8+0.14*(i%3),i*0.9)
        else: sp.place_copy(sp.SHRUB_T[i%len(sp.SHRUB_T)],col,f'DXv2_FenceWeed_{i}',x,y,0.55+0.08*(i%3),i*0.7,base_z=z0)
    # 灌溉水渠：绕东菜畦南、东缘，接井台；毛石渠沿+水槽+小闸板
    bm=bmesh.new()
    def ditch(pts,tag):
        # 沿折线以盒石砌渠沿与水槽
        for i in range(len(pts)-1):
            ax,ay=pts[i]; bx,by=pts[i+1]; L=math.hypot(bx-ax,by-ay); ang=math.atan2(by-ay,bx-ax); n=max(1,int(L/0.55))
            for k in range(n):
                t0=k/n; t1=(k+1)/n; mx=ax+(bx-ax)*(t0+t1)/2; my=ay+(by-ay)*(t0+t1)/2
                wx,wy=P(site,mx,my); z0=gz(wx,wy)
                # transform local segment to site object coords directly (site-local coords)
                _boxb(bm,mx,my,z0+0.015,L/n-0.015,0.20,0.05,ang,0.012) # 槽底
                nx,ny=-math.sin(ang),math.cos(ang)
                for s in (-1,1):
                    _boxb(bm,mx+nx*s*0.155,my+ny*s*0.155,z0+0.075,L/n-0.012,0.09,0.16,ang,0.018)
                # 水面浅浮雕带
                _boxb(bm,mx,my,z0+0.045,L/n-0.06,0.16,0.022,ang,0.004)
        # 端头小闸板
        ex,ey=pts[-1]; wx,wy=P(site,ex,ey); z0=gz(wx,wy)
    ditch([(6.55,-5.32),(11.0,-5.32),(11.0,-3.05)],'E')
    ditch([(11.0,-3.78),(12.58,-3.78)],'well')
    # 跨渠小石板三块与小型分水口闸
    for xx in (7.5,8.8,10.0):
        yy=-5.32; z0=gz(*P(site,xx,yy)); _boxb(bm,xx,yy,z0+0.16,0.55,0.50,0.10,0.0,0.025)
        _boxb(bm,xx-0.05,yy,z0+0.11,0.05,0.46,0.10,0.0,0.015)
    z0=gz(*P(site,6.55,-5.32)); _boxb(bm,6.55,-5.32,z0+0.12,0.12,0.42,0.30,0,0.018)
    _boxb(bm,6.63,-5.32,z0+0.24,0.04,0.34,0.22,0.3,0.012)
    outb(bm,'IrrigationDitch')
    print('DETAIL_DAOXIANG done',flush=True)

# ================= 8. 藕香榭 =================
def build_ellipse_railing(col,name,site,rx,ry,ztop,gaps):
    """沿椭圆外沿石望柱寻杖栏杆；gaps=[(角度°,半宽°)] 留出桥口，无遮挡。"""
    bm=bmesh.new()
    def in_gap(deg):
        for g,hw in gaps:
            d=(deg-g+180)%360-180
            if abs(d)<hw: return True
        return False
    N=30; nodes=[]
    for k in range(N):
        deg=360.0*k/N; a=math.radians(deg); x=rx*math.cos(a); y=ry*math.sin(a)
        ok=not in_gap(deg); nodes.append((deg,x,y,ok))
        if not ok: continue
        # 望柱、柱头莲苞
        _boxb(bm,x,y,ztop+0.53,0.14,0.14,1.06,0,0.02)
        _boxb(bm,x,y,ztop+1.08,0.20,0.20,0.08,0,0.02)
        _cyl(bm,(x,y,ztop+1.12),(x,y,ztop+1.24),0.075,0.04,8); _ball(bm,(x,y,ztop+1.27),0.055,6)
    # 栏板（相邻两柱均在缺口外）
    for k in range(N):
        d0,x0,y0,o0=nodes[k]; d1,x1,y1,o1=nodes[(k+1)%N]
        if not (o0 and o1): continue
        L=math.hypot(x1-x0,y1-y0); ang=math.atan2(y1-y0,x1-x0); xm=(x0+x1)/2; ym=(y0+y1)/2
        # 寻杖、腰枋、地栿
        for zz,sz,wd in [(0.96,0.075,0.10),(0.38,0.07,0.12),(0.08,0.09,0.14)]:
            _boxb(bm,xm,ym,ztop+zz,L+0.03,wd,sz,ang,0.012)
        # 棂条与中心云纹方胜
        nx=-math.sin(ang); ny=math.cos(ang)
        nbar=max(2,int(L/0.32))
        for j in range(nbar):
            t=(j+0.5)/nbar; px=x0+(x1-x0)*t; py=y0+(y1-y0)*t
            _boxb(bm,px,py,ztop+0.55,0.045,0.055,0.72,ang,0.008)
        # 中间花板（透空方胜）
        _boxb(bm,xm,ym,ztop+0.67,L*0.32,0.055,0.32,ang,0.012)
        _boxb(bm,xm,ym,ztop+0.67,L*0.32,0.06,0.06,ang+0.62,0.008) if False else None
    # 缺口两侧的抱鼓石（简化竖鼓）
    for g,hw in gaps:
        for s in (-1,1):
            deg=g+s*(hw+4); a=math.radians(deg); x=rx*math.cos(a)*1.04; y=ry*math.sin(a)*1.04
            _boxb(bm,x,y,ztop+0.28,0.38,0.58,0.56,a+math.pi/2,0.035)
            _cyl(bm,(x,y,ztop+0.72),(x,y,ztop+0.72),0.29,0.29,18) if False else None
            _cyl(bm,(x-math.sin(a)*0.16*0+math.cos(a)*0.10,y+math.sin(a)*0.10,ztop+0.70),(x+math.cos(a)*0.10,y+math.sin(a)*0.10,ztop+0.70),0.27,0.27,18)
    return finish(bm,col,name,loc=C(site),rot=RZ(site),elev=0.0)

def build_oux_v2(col):
    site='ouxiang'; rot=RZ(site); ensure_wm(('WmLotus_','WmWaterLily_Pad_','WmReed_','RealFern_'))
    # 外沿椭圆石栏杆（北桥口与东竹桥口留缺口）
    build_ellipse_railing(col,'OXv2_OuterRailing',site,7.18,5.68,0.78,[(8,12.5),(90,13.5)])
    # 东岸竹桥：平台东缘到岸上，微拱、密排竹片、竹栏、入水竹桩
    p0=P(site,6.86,0.92); p1=(48.35,-36.15); z1=max(gz(p1[0],p1[1])+0.18,0.28)
    build_bamboo_bridge(col,'OXv2_BambooBridge_E',p0,p1,top0=0.80,z1=z1,width=1.86,rise=0.26)
    # 西侧木栈埠头：木板梁、挑梁桩、系船桩（无船）
    p0w=P(site,-6.88,0.45); p1w=P(site,-10.1,0.45); Lw=math.hypot(p1w[0]-p0w[0],p1w[1]-p0w[1]); angw=math.atan2(p1w[1]-p0w[1],p1w[0]-p0w[0])
    uxw,uyw=math.cos(angw),math.sin(angw); pxw,pyw=-uyw,uxw; bm=bmesh.new()
    def DW(t,off,z): return Vector((p0w[0]+uxw*t+pxw*off,p0w[1]+uyw*t+pyw*off,z))
    topw=0.78
    # 纵梁与密排木板
    for off in (-0.82,-0.27,0.27,0.82):
        _rt(bm,[DW(Lw*k/6,off,topw-0.11),DW(Lw*(k+1)/6,off,topw-0.11)],[0.07,0.07],sides=7) if False else None
        _boxb(bm,*(DW(Lw/2,off,topw-0.10)),Lw,0.14,0.18,angw,0.02)
    nbd=int(Lw/0.18)
    for i in range(nbd):
        t=Lw*(i+0.5)/nbd; _boxb(bm,*(DW(t,0,topw+0.015+0.004*math.sin(i*1.7))),0.165,2.28,0.065,angw,0.018)
    # 挑梁与竹桩
    for i in range(4):
        t=Lw*i/3
        _boxb(bm,*(DW(t,0,topw-0.24)),0.18,2.45,0.17,angw,0.025)
        for off in (-1.02,1.02):
            p=DW(t,off,topw-0.30); _rt(bm,[p+Vector((0,0,0.16)),Vector((p.x,p.y,-1.3))],[0.095,0.11],sides=8)
    # 入口石阶（平台到栈桥）
    for st in range(2):
        t=-0.26-st*0.30; _boxb(bm,*(DW(t,0,topw-0.06-0.14*(st+1)-0.07)),0.34,2.1,0.16,angw,0.02)
    # 系船桩两根 + 缆绳环
    for off in (0.88,-0.88):
        p=DW(Lw*0.92,off,topw); _rt(bm,[p+Vector((0,0,0.48)),Vector((p.x,p.y,-1.2))],[0.09,0.085],sides=8)
        _boxb(bm,p.x,p.y,topw+0.46,0.20,0.20,0.10,angw,0.02)
        for zz in (topw+0.15,topw+0.22): _rt(bm,[Vector((p.x+math.cos(a)*0.12,p.y+math.sin(a)*0.12,zz)) for a in [2*math.pi*k/12 for k in range(13)]],[0.028]*13,sides=6)
    finish(bm,col,'OXv2_WoodLanding_W')
    # 水榭前檐垂帘（细竹丝/珠串帘，五间，错落卷起）
    bm=bmesh.new(); rng=random.Random(432)
    # 帘杆
    _cyl(bm,(-4.65,3.12,4.48),(4.65,3.12,4.48),0.05,0.05,12)
    for bi,bx0 in enumerate([-3.75,-1.90,0.0,1.90,3.75]):
        wpanel=1.62
        # 卷起的帘头（上方圆柱束）
        _cyl(bm,(bx0-wpanel/2,3.14,4.33),(bx0+wpanel/2,3.14,4.33),0.13,0.13,12)
        if bi in (2,): bot=2.42
        elif bi in (1,3): bot=1.95
        else: bot=1.64
        nst=17
        for j in range(nst):
            xx=bx0-wpanel/2+0.04+j*(wpanel-0.08)/(nst-1)
            nbead=10 if bot<2 else 6
            ztop=4.28
            # 细竹丝
            pts=[Vector((xx,3.13+0.02*math.sin(z*2+j),ztop-(ztop-bot)*k/9)) for k in range(10) for z in [k]]
            _rt(bm,pts,[0.013]*10,sides=5)
            # 珠粒与流苏
            for k in range(nbead):
                zz=ztop-(ztop-bot)*k/(nbead-1); _ball(bm,(xx,3.15+0.01*math.sin(k+j),zz),0.023,5)
            for k in range(4):
                _cyl(bm,(xx,3.15,bot),(xx+(-0.01+0.01*k),3.15,bot-0.13-0.012*(k%2)),0.009,0.004,5)
        # 上下压条
        for zz in (4.30,bot+0.04):
            _boxb(bm,bx0,3.14,zz,wpanel+0.08,0.045,0.050,0,0.006)
    finish(bm,col,'OXv2_BambooBlinds',loc=C(site),rot=rot,elev=0.0)
    # 水榭内部桌案坐具、书柜屏风、香炉、宫灯
    floor=plat_floor('水榭_jiangnan_50_Platform',1.68)+0.005
    build_hall_furnish(col,'OXv2_Interior',site,-0.15,0.62,floor,seed=411,style='seat')
    # 平台外圈与东/南/西水面密植荷叶、花苞、睡莲（真实扫描件）
    leaves=asset_list('WmLotus_Leaf_'); flowers=asset_list('WmLotus_Flower_'); buds=asset_list('WmLotus_Bud_'); pads=asset_list('WmWaterLily_Pad_'); reeds=asset_list('WmReed_'); reedf=asset_list('WmReedFern_')
    rng=random.Random(445); k=0
    angs=[24,38,52,68,112,128,146,164,182,200,218,236,254,272,290,308,326,344,354]
    for ai,deg in enumerate(angs):
        a0=math.radians(deg+(-7)+rng.uniform(-4,4))
        rf=rng.uniform(1.08,1.34); ex=7.15*rf*math.cos(a0); ey=5.65*rf*math.sin(a0); xw,yw=P(site,ex,ey)
        if gz(xw,yw)>0.05: continue
        if leaves:
            for j in range(2):
                place_asset(leaves[(k*3+j)%len(leaves)],col,f'OXv2_LotusLeaf_{k}_{j}',xw+rng.uniform(-.6,.6),yw+rng.uniform(-.5,.5),-0.22,0.95+0.22*rng.random(),rng.uniform(0,6.28))
        if k%2==0 and (flowers or buds):
            nm=flowers[(k//2)%len(flowers)] if flowers and k%4==0 else buds[(k//2)%len(buds)]
            place_asset(nm,col,f'OXv2_LotusBloom_{k}',xw+rng.uniform(-.4,.4),yw+rng.uniform(-.4,.4),0.02,1.0+0.12*rng.random(),rng.uniform(0,6.28))
        if pads:
            for j in range(2):
                place_asset(pads[(k*2+j)%len(pads)],col,f'OXv2_WaterLilyPad_{k}_{j}',xw+rng.uniform(-1.0,1.0),yw+rng.uniform(-.9,.9),0.015,0.85+0.30*rng.random(),rng.uniform(0,6.28))
        k+=1
    # 榭外缘芦苇丛（西南、东南、北岸侧）
    reed_angles=[132,150,170,190,212,232,250,270,288,306,324,342,356]
    k=0
    for deg in reed_angles:
        a0=math.radians(deg-7+rng.uniform(-4,4)); rf=rng.uniform(1.20,1.46); xw,yw=P(site,7.15*rf*math.cos(a0),5.65*rf*math.sin(a0))
        if gz(xw,yw)>0.18: continue
        for j in range(2):
            nm=(reeds[k%len(reeds)] if reeds else (reedf[k%len(reedf)] if reedf else None))
            if nm: place_asset(nm,col,f'OXv2_Reed_{k}_{j}',xw+(j-0.5)*0.45,yw+0.25*(j-0.5),-0.40,1.0+0.22*((k+j)%3),0.7*k)
        k+=1
    # 东岸与南岸浅水芦苇、蕨草
    for i,(xw,yw) in enumerate([(49.6,-38.6),(49.3,-33.6),(47.0,-42.6),(44.6,-44.0),(40.5,-44.7),(33.0,-45.0),(28.5,-43.2),(49.8,-39.8)]):
        if gz(xw,yw)>0.15: continue
        nm=(reeds[i%len(reeds)] if reeds else None)
        if nm: place_asset(nm,col,f'OXv2_ShoreReed_{i}',xw,yw,-0.40,1.05+0.18*(i%3),i*0.8)
    print('DETAIL_OUXIANG done',flush=True)

# ================= 9. 沁芳亭桥 =================
def _qf_deck_z(y):
    y0=-23.25; y1=-33.55; t=max(0.0,min(1.0,(y-y0)/(y1-y0)))
    return 0.16*(1-t)+0.70*t+(1.12-max(0.16,0.70))*math.sin(math.pi*t)**0.9

def _lion(bm,x,y,z,ang,sc=1.0):
    """桥头石狮/瑞兽：须弥座、蹲坐狮身、螺髻、前爪、尾卷，局部 +y 为面向。"""
    c,sn=math.cos(ang),math.sin(ang)
    def L(u,v,w): return (x+(u*c-v*sn)*sc, y+(u*sn+v*c)*sc, z+w*sc)
    # 须弥座
    _boxb(bm,*L(0,0,0.14),0.62*sc,0.86*sc,0.28*sc,ang,0.035*sc)
    _boxb(bm,*L(0,0,0.33),0.52*sc,0.74*sc,0.12*sc,ang,0.025*sc)
    zb=0.39
    _ball(bm,L(0,-0.12,zb+0.28),0.26*sc,10,(0.95,1.15,1.05)) # 后躯
    _ball(bm,L(0,0.10,zb+0.46),0.25*sc,10,(0.92,0.85,1.25)) # 胸
    _ball(bm,L(0,0.18,zb+0.83),0.22*sc,10,(1.0,0.98,0.95)) # 头
    _ball(bm,L(0,0.35,zb+0.77),0.135*sc,8,(1.05,0.95,0.82)) # 吻
    _ball(bm,L(0,0.46,zb+0.79),0.05*sc,6) # 鼻
    for sx in (-1,1):
        _ball(bm,L(sx*0.17,zb*0+0.18,0.98+zb-0.0),0.085*sc,6,(0.8,0.7,1.0)) # 耳
        _ball(bm,L(sx*0.095,0.37,zb+0.86),0.026*sc,6) # 眼
        # 前腿与前爪
        _cyl(bm,L(sx*0.14,0.12,zb+0.02),L(sx*0.14,0.22,zb+0.42),0.075*sc,0.068*sc,8)
        _ball(bm,L(sx*0.15,0.31,zb+0.045),0.095*sc,8,(0.95,1.35,0.65))
        _ball(bm,L(sx*0.20,-0.20,zb+0.17),0.17*sc,8,(0.9,1.1,1.0)) # 后腿
    # 螺髻鬃毛一圈
    for k in range(9):
        a=math.pi*0.15+math.pi*1.7*k/8
        _ball(bm,L(math.cos(a)*0.20,-0.02+math.sin(a)*0.15,zb+0.90+0.09*math.sin(a)),0.075*sc,6)
    # 颈下铃铛、尾卷
    _ball(bm,L(0,0.30,zb+0.60),0.055*sc,6)
    _rt(bm,[Vector(L(0,-0.34,zb+0.26)),Vector(L(0.09,-0.42,zb+0.46)),Vector(L(0.02,-0.38,zb+0.70)),Vector(L(-0.08,-0.30,zb+0.68))],[0.065*sc,0.06*sc,0.052*sc,0.035*sc],sides=6)

def build_qinfang_v2(col):
    site='qinfang'; rot=RZ(site); ensure_wm(('WmLotus_Leaf_','WmLotus_Flower_','WmWaterLily_Pad_'))
    for nm in ('QF_ArchDeck','QF_Piles','QF_LandingRails'): del_collection_objs(nm)
    y0=-23.25; y1=-33.55; xb=-31.0; pvx,pvy=P(site,0,7.4)
    arch_cx=pvx-0.1
    def xc(y):
        t=max(0.0,min(1.0,(y-y0)/(y1-y0))); return xb+(pvx-xb)*(math.sin(math.pi*t)**0.75)
    def wid(y):
        t=max(0.0,min(1.0,(y-y0)/(y1-y0))); return 2.8+3.6*max(0.0,math.sin(math.pi*t))**0.45
    def topz(y,u=0.0): return _qf_deck_z(y)+0.045*(1-u*u)
    # 连续曲面桥身（拱起+中段放宽）
    NS=64; NU=8; bm=bmesh.new(); top=[]; bot=[]
    for i in range(NS+1):
        y=y0+(y1-y0)*i/NS; t=i/NS; w=wid(y); xc0=xc(y); rt=[]; rb=[]
        for j in range(NU+1):
            u=-1+2*j/NU; xx=xc0+u*w*0.5; zt=topz(y,u)
            rt.append(bm.verts.new(Vector((xx,y,zt)))); rb.append(bm.verts.new(Vector((xx,y,zt-0.26))))
        top.append(rt); bot.append(rb)
    for i in range(NS):
        for j in range(NU):
            bm.faces.new((top[i][j],top[i+1][j],top[i+1][j+1],top[i][j+1]))
            bm.faces.new((bot[i][j+1],bot[i+1][j+1],bot[i+1][j],bot[i][j]))
        bm.faces.new((top[i][0],bot[i][0],bot[i+1][0],top[i+1][0]))
        bm.faces.new((top[i][NU],top[i+1][NU],bot[i+1][NU],bot[i][NU]))
    for i in (0,NS):
        for j in range(NU): bm.faces.new((top[i][j],top[i][j+1],bot[i][j+1],bot[i][j]) if i==0 else (top[i][j+1],top[i][j],bot[i][j],bot[i][j+1]))
    # 桥面横向石缝压条与中轴御道
    for k in range(1,17):
        y=y0+(y1-y0)*k/17; w=wid(y); xx=xc(y); slope=math.atan2(_qf_deck_z(y-0.25)-_qf_deck_z(y+0.25),0.5)
        _boxb(bm,xx,y,topz(y)+0.016,w*0.96,0.055,0.035,0,0.008)
    # 中轴条石带（分段浮雕）
    last=None
    for k in range(0,NS+1,4):
        y=y0+(y1-y0)*k/NS; w=wid(y); xx=xc(y)
        if last:
            ym=(y+last[0])/2; xm=(xx+last[1])/2; zm=(_qf_deck_z(y)+_qf_deck_z(last[0]))/2+0.065
            ang=math.atan2(xx-last[1],y-last[0]); L=math.hypot(y-last[0],xx-last[1])
            _boxb(bm,xm,ym,zm,1.15,0.34,L-0.05,0,0.015) if False else None
            # 沿桥向长条石：旋转对 z 只需近似 ang（绕z），但桥轴接近 -y，用 ry 轴？直接建小方块沿 y 组合更稳
        last=(y,xx)
    # 横向中心条石分块（沿 y 每 0.9m，宽1.2）
    nk=int((y1-y0)/0.86)
    for k in range(nk):
        ya=y0+(y1-y0)*k/nk; yb=y0+(y1-y0)*(k+1)/nk; ym=(ya+yb)/2
        _boxb(bm,xc(ym),ym,topz(ym)+0.045,0.56,abs(yb-ya)-0.04,0.04,0,0.012)
        _boxb(bm,xc(ym)-0.01,ym,topz(ym)+0.025,0.60,abs(yb-ya)-0.035,0.045,math.atan2(xc(yb)-xc(ya),yb-ya),0.012) if False else None
    # 两侧条石路缘（连续弧带 + 分段压顶）
    for sgn in (-1,1):
        prev=None
        for k in range(0,NS+1,2):
            y=y0+(y1-y0)*k/NS; w=wid(y); x=xc(y)+sgn*(w/2-0.15); z=topz(y,1.0)+0.085
            if prev:
                ym=(y+prev[0])/2; xm=(x+prev[1])/2; zm=(z+prev[2])/2
                p=Vector((xm,ym,zm)); dx=x-prev[1]; dy=y-prev[0]; _boxb(bm,p.x,p.y,p.z,math.hypot(dx,dy)+0.04,0.30,0.16,math.atan2(dy,dx),0.025)
            prev=(y,x,z)
    # 桥腹侧墙与拱券（两片石拱脸 + 拱石）
    arch_yc=-29.35; arch_ry=2.36; arch_rz=2.05; arch_zc=-1.25; zside=arch_cx
    for side in (-1,1):
        xs=zside+side*1.42; ylist=[y0+0.25+(y1-y0-0.5)*i/36 for i in range(37)]
        # 侧墙条带
        for a,b in zip(ylist[:-1],ylist[1:]):
            def botz(y):
                if abs(y-arch_yc)<arch_ry: return arch_zc+arch_rz*math.sqrt(max(0,1-((y-arch_yc)/arch_ry)**2))-0.02
                return -1.35
            za=botz(a); zb=botz(b); zta=_qf_deck_z(a)-0.14; ztb=_qf_deck_z(b)-0.14
            # 四边形薄墙片
            v1=bm.verts.new((xs,a,za)); v2=bm.verts.new((xs,b,zb)); v3=bm.verts.new((xs,b,ztb)); v4=bm.verts.new((xs,a,zta))
            try: bm.faces.new((v1,v2,v3,v4) if side>0 else (v4,v3,v2,v1))
            except Exception: pass
        # 拱券石
        for k in range(21):
            a0=math.pi*k/20; a1=math.pi*(k+1)/20; am=(a0+a1)/2
            py=arch_yc+arch_ry*math.cos(am); pz=arch_zc+arch_rz*math.sin(am)
            M=Matrix.Translation((xs+side*0.02,py,pz))@Matrix.Rotation(am-math.pi/2 if False else (math.pi/2-am),4,'X')
            _boxm(bm,(0,0,0),(0.57,0.37,0.26),M,0.025)
        # 拱肩云纹浮雕块两道
        for yy in (arch_yc-2.8,arch_yc+2.8):
            _boxb(bm,xs+side*0.03,yy,(_qf_deck_z(yy)-0.55),0.10,0.9,0.55,0,0.035)
        # 桥墩分水尖（东西两侧）
    for ypier in (arch_yc-arch_ry-0.28,arch_yc+arch_ry+0.28):
        for side in (-1,1):
            xs=zside+side*1.42
            # 矩形墩身
            _boxb(bm,xs,ypier,-0.62,0.98,0.94,1.70,0,0.035)
            # 尖端楔体（朝外）
            m=bmesh.new()
            vs=[m.verts.new((xs+side*0.40,ypier-0.44,-1.30)),m.verts.new((xs+side*0.40,ypier+0.44,-1.30)),m.verts.new((xs+side*1.15,ypier,0.22)),m.verts.new((xs+side*0.40,ypier-0.44,0.30)),m.verts.new((xs+side*0.40,ypier+0.44,0.30))]
            for f in [(0,1,2),(0,3,2),(1,4,2),(3,4,2),(0,1,4,3)]:
                try: m.faces.new([vs[i] for i in f])
                except Exception: pass
            _merge(m,bm)
            # 石墩上沿压顶
            _boxb(bm,xs,ypier,0.28,0.86,0.86,0.14,0,0.03)
    finish(bm,col,'QFv2_BridgeBody')
    # 石栏杆：望柱、寻杖、栏板透空、荷灯灯座
    bm=bmesh.new(); post_ys=[]; npost=15
    for i in range(npost):
        yy=y0-0.05+(y1-y0+0.05)*i/(npost-1); post_ys.append(yy)
    for sgn in (-1,1):
        prev=None
        for i,yy in enumerate(post_ys):
            w=wid(yy); xx=xc(yy)+sgn*(w/2-0.22); zb=topz(yy,1.0)+0.135
            if i in (0,npost-1):
                hpost=1.35
            else: hpost=1.08
            _boxb(bm,xx,yy,zb+hpost*0.5,0.18,0.18,hpost,0,0.022)
            _boxb(bm,xx,yy,zb+hpost+0.05,0.25,0.25,0.10,0,0.025)
            _cyl(bm,(xx,yy,zb+hpost+0.10),(xx,yy,zb+hpost+0.23),0.085,0.042,8)
            _ball(bm,(xx,yy,zb+hpost+0.26),0.06,6)
            is_lamp = (i in (2,4,6,8,10,12)) and (sgn==1 or i in (2,10,12))
            if is_lamp:
                # 莲瓣荷灯灯座
                lz=zb+hpost+0.30
                _cyl(bm,(xx,yy,lz),(xx,yy,lz+0.10),0.23,0.20,16)
                for k in range(10):
                    a=2*math.pi*k/10; px=xx+math.cos(a)*0.22; py=yy+math.sin(a)*0.22
                    _ball(bm,(px,py,lz+0.13),0.095,6,(0.72,1.25,0.55))
                    _rot=None
                _cyl(bm,(xx,yy,lz+0.16),(xx,yy,lz+0.31),0.15,0.22,14)
                _cyl(bm,(xx,yy,lz+0.31),(xx,yy,lz+0.36),0.22,0.17,14)
                _ball(bm,(xx,yy,lz+0.44),0.075,8,(1,1,1.35))
            if prev:
                yp,xp,zp=prev; L=math.hypot(yy-yp,xx-xp); ang=math.atan2(xx-xp,yy-yp)
                # 寻杖（斜扶手）、下枋
                _rt(bm,[Vector((xp,yp,zp+0.91)),Vector((xx,yy,zb+0.91))],[0.06,0.06],sides=8)
                _rt(bm,[Vector((xp,yp,zp+0.16)),Vector((xx,yy,zb+0.16))],[0.055,0.055],sides=7)
                # 栏板：里外双面框 + 透空棂条/圆光
                ym=(yp+yy)/2; xm=(xp+xx)/2; zm=(zp+zb)/2; Lp=math.hypot(yy-yp,xx-xp)
                _boxb(bm,xm,ym,zm+0.53,Lp-0.20,0.10,0.56,ang,0.015)
                # 透过栏板做浮雕：中心圆光凸起与四角云头
                _cyl(bm,(xm-0.055*math.cos(ang),ym+0.055*math.sin(ang),zm+0.53),(xm+0.055*math.cos(ang),ym-0.055*math.sin(ang),zm+0.53),0.17,0.17,16)
                for tt in (-0.30,0.30):
                    _boxb(bm,xm+(yy-yp)*tt,ym-(xx-xp)*tt,zm+0.53,0.12,0.13,0.25,ang,0.02)
                # 板下小云拱
                _boxb(bm,xm,ym,zm+0.12,Lp-0.25,0.09,0.11,ang,0.012)
            prev=(yy,xx,zb)
    finish(bm,col,'QFv2_Balustrade')
    # 桥头石兽与抱鼓石
    bm=bmesh.new()
    for yy,face in [(y0+0.22,math.pi),(y1+0.20,0.0)]:
        w=wid(yy); zb=_qf_deck_z(yy)
        for sgn in (-1,1):
            xx=xc(yy)+sgn*(w/2-0.38)
            _lion(bm,xx,yy,zb+0.03,face+rot*0,0.92)
            # 抱鼓石（竖鼓，面向桥轴）
            px=xc(yy)+sgn*(w/2+0.38); zg=min(gz(px,yy),zb)
            _boxb(bm,px,yy,zg+0.20,0.42,0.66,0.40,0,0.035); _boxb(bm,px,yy,zg+0.44,0.32,0.46,0.10,0,0.02)
            _cyl(bm,(px,yy-0.16,zg+0.76),(px,yy+0.16,zg+0.76),0.34,0.34,20)
            _rt(bm,[Vector((px+math.cos(a)*0.21,yy-0.18,zg+0.76+math.sin(a)*0.21)) for a in [2*math.pi*k/16 for k in range(17)]],[0.028]*17,sides=6)
            _rt(bm,[Vector((px+math.cos(a)*0.21,yy+0.18,zg+0.76+math.sin(a)*0.21)) for a in [2*math.pi*k/16 for k in range(17)]],[0.028]*17,sides=6)
    finish(bm,col,'QFv2_StoneBeasts')
    # 两端引桥石阶与驳岸压条
    bm=bmesh.new()
    for k in range(3):
        yy=y0-0.30-k*0.30; zz=_qf_deck_z(y0)-0.10-k*0.12; w=3.3
        _boxb(bm,xb,yy,zz,w,0.36,0.20,0,0.025)
    # 南端岛面引道与短栏
    for k in range(4):
        yy=y1+0.20+k*0.42; _boxb(bm,xb,yy,0.70-0.05,wid(y1)+0.3-0.1*k,0.42,0.14,0,0.02) if False else None
    for sx in (-1,1):
        for yy in (y1+0.35,y1+1.45):
            xx=xb+sx*(wid(y1)/2+0.05); _boxb(bm,xx,yy,0.70+0.48,0.14,0.14,0.96,0,0.02); _boxb(bm,xx,yy,0.70+1.01,0.20,0.20,0.08,0,0.02); _cyl(bm,(xx,yy,0.70+1.05),(xx,yy,0.70+1.17),0.065,0.035,8)
        x1=xb+sx*(wid(y1)/2+0.05); _boxb(bm,x1,y1+0.90,0.70+0.82,0.07,1.15,0.08,0,0.015); _boxb(bm,x1,y1+0.90,0.70+0.38,0.05,1.10,0.26,0,0.01)
    finish(bm,col,'QFv2_Landings')
    # 桥侧水面荷灯/荷叶点缀（不遮桥身）
    leaves=asset_list('WmLotus_Leaf_'); flowers=asset_list('WmLotus_Flower_'); pads=asset_list('WmWaterLily_Pad_')
    for i,(dx,dy) in enumerate([(-4.3,-25.2),(-4.6,-27.8),(4.4,-26.5),(4.7,-29.8),(-4.2,-31.2),(3.9,-32.0),(-3.8,-23.8)]):
        xx=xb+dx; yy=dy
        if gz(xx,yy)>0.0: continue
        if leaves: place_asset(leaves[(i*4)%len(leaves)],col,f'QFv2_LotusLeaf_{i}',xx,yy,-0.22,0.90+0.15*(i%3),i*0.9)
        if flowers and i%2==0: place_asset(flowers[(i*3)%len(flowers)],col,f'QFv2_LotusBloom_{i}',xx+0.4,yy+0.2,0.02,0.95,i*1.2)
        if pads: place_asset(pads[(i*5)%len(pads)],col,f'QFv2_WaterLily_{i}',xx-0.35,yy+0.25,0.015,0.9,i*0.7)
    print('DETAIL_QINFANG done',flush=True)

# ================= 10. 铺装细部：冰裂纹、鹅卵石团花、青砖席纹、条石错缝路缘 =================
def _clip_poly(poly, a, b, c):
    # 保留 a*x+b*y <= c 一侧
    out=[]
    for i,p in enumerate(poly):
        q=poly[(i+1)%len(poly)]; dp=a*p[0]+b*p[1]-c; dq=a*q[0]+b*q[1]-c
        if dp<=1e-9: out.append(p)
        if (dp<-1e-9 and dq>1e-9) or (dp>1e-9 and dq<-1e-9):
            t=dp/(dp-dq); out.append((p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t))
    return out

def build_icecrack_patch(col,name,site,clx,cly,w,h,n=17,seed=1,stone_h=0.085,top_off=0.062):
    rng=random.Random(seed); sites=[]
    # 抖动网格点让冰裂更匀
    gx=int(math.ceil(math.sqrt(n*w/h))); gy=max(2,int(math.ceil(n/gx)))
    for j in range(gy):
        for i in range(gx):
            u=(-w/2)+(i+0.5)*w/gx+rng.uniform(-w/gx*0.30,w/gx*0.30)
            v=(-h/2)+(j+0.5)*h/gy+rng.uniform(-h/gy*0.30,h/gy*0.30)
            sites.append((u,v))
    rect=[(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)]; bm=bmesh.new()
    for si,(ux,uy) in enumerate(sites):
        poly=rect[:]
        for sj,(vx,vy) in enumerate(sites):
            if si==sj: continue
            a=2*(vx-ux); b=2*(vy-uy); c=vx*vx+vy*vy-ux*ux-uy*uy
            poly=_clip_poly(poly,a,b,c)
            if len(poly)<3: break
        if len(poly)<3: continue
        # 缩边留冰裂纹缝
        mx=sum(p[0] for p in poly)/len(poly); my=sum(p[1] for p in poly)/len(poly)
        pts=[]
        for u,v in poly:
            uu=mx+(u-mx)*0.955; vv=my+(v-my)*0.955
            # 硬夹回矩形边界，防半平面裁剪偶发越界片飞出院落
            uu=max(-w/2,min(w/2,uu)); vv=max(-h/2,min(h/2,vv)); pts.append((uu,vv))
        wx,wy=P(site,clx+mx,cly+my); zt=gz(wx,wy)+top_off; zb=zt-stone_h
        vb=[bm.verts.new((clx+u,cly+v,zb)) for u,v in pts]
        vt=[bm.verts.new((clx+u,cly+v,zt)) for u,v in pts]
        k=len(pts)
        # 顶/底中心扇面
        ct=bm.verts.new((clx+mx,cly+my,zt+0.006)); cb=bm.verts.new((clx+mx,cly+my,zb))
        for i in range(k):
            j=(i+1)%k
            bm.faces.new((ct,vt[i],vt[j])); bm.faces.new((cb,vb[j],vb[i])); bm.faces.new((vt[i],vb[i],vb[j],vt[j]))
    return finish(bm,col,name,loc=C(site),rot=RZ(site),elev=0.0)

def build_pebble_medallion(col,name,site,clx,ly,r=0.68,seed=1):
    rng=random.Random(seed); x0,y0=P(site,clx,ly); z0=gz(x0,y0)+0.070; bm=bmesh.new()
    # 外圈石环与内细环
    _rt(bm,[Vector((x0+math.cos(a)*(r+0.09),y0+math.sin(a)*(r+0.09),z0)) for a in [2*math.pi*k/36 for k in range(37)]],[0.055]*37,sides=7)
    _rt(bm,[Vector((x0+math.cos(a)*(r-0.04),y0+math.sin(a)*(r-0.04),z0+0.005)) for a in [2*math.pi*k/28 for k in range(29)]],[0.028]*29,sides=6)
    # 中心莲花团花：8瓣，每瓣5颗卵石，瓣间填卵石
    for p in range(8):
        a=p*math.pi/4
        for j in range(5):
            rr=0.10+j*0.085; sc=0.052*(1.0-0.08*j)
            px=x0+math.cos(a)*rr; py=y0+math.sin(a)*rr
            _ball(bm,(px,py,z0+0.018),sc,6,(1.55,0.95,0.52)) if False else None
            # 用旋转椭球：先建小球再按角度拉伸
            m=bmesh.new(); bmesh.ops.create_icosphere(m,subdivisions=1,radius=sc); bmesh.ops.scale(m,vec=(1.5,0.9,0.55),verts=m.verts)
            bmesh.ops.rotate(m,cent=(0,0,0),matrix=Matrix.Rotation(a,3,'Z'),verts=m.verts); bmesh.ops.translate(m,vec=(px,py,z0+0.012),verts=m.verts); _merge(m,bm)
        a2=a+math.pi/8
        for j in range(3):
            rr=0.26+j*0.10; px=x0+math.cos(a2)*rr; py=y0+math.sin(a2)*rr
            _ball(bm,(px,py,z0+0.010),0.034,6,(1.15,0.9,0.48))
    for j in range(26):
        a=2*math.pi*j/26; rr=r*0.78+0.03*math.sin(j*2.3)
        _ball(bm,(x0+math.cos(a)*rr,y0+math.sin(a)*rr,z0+0.008),0.032,6,(1.2,0.9,0.5))
    _ball(bm,(x0,y0,z0+0.025),0.085,10,(1.15,1.15,0.55))
    for k in range(6):
        a=k*math.pi/3; _ball(bm,(x0+math.cos(a)*0.04,y0+math.sin(a)*0.04,z0+0.045),0.028,6)
    return finish(bm,col,name)

def build_weave_brick_patch(col,name,site,clx,cly,w,h,seed=1,top_off=0.055):
    bm=bmesh.new(); cell=0.46; nx=int(w/cell); ny=int(h/cell); x_off=clx-(nx*cell)/2; y_off=cly-(ny*cell)/2
    for j in range(ny):
        for i in range(nx):
            cxs=x_off+(i+0.5)*cell; cys=y_off+(j+0.5)*cell; wx,wy=P(site,cxs,cys); zt=gz(wx,wy)+top_off
            if (i+j)%2==0:
                for sy in (-1,1): _boxb(bm,cxs,cys+sy*0.108,zt-0.018,cell-0.026,0.096,0.036,0,0.007)
            else:
                for sx in (-1,1): _boxb(bm,cxs+sx*0.108,cys,zt-0.018,0.096,cell-0.026,0.036,0,0.007)
    # 周边条石压边
    for pts in [[(x_off-0.07,y_off-0.07),(x_off+nx*cell+0.07,y_off-0.07)],[(x_off-0.07,y_off+ny*cell+0.07),(x_off+nx*cell+0.07,y_off+ny*cell+0.07)]]:
        (ax,ay),(bx,by)=pts; L=math.hypot(bx-ax,by-ay); m=(L/0.8); 
        for k in range(max(1,int(round(m)))):
            t0=k/max(1,int(round(m))); t1=(k+1)/max(1,int(round(m))); mx=ax+(bx-ax)*(t0+t1)/2; my=ay+(by-ay)*(t0+t1)/2; zt=gz(*P(site,mx,my))+top_off+0.015
            _boxb(bm,mx,my,zt-0.02,L/round(m)-0.015,0.15,0.075,math.atan2(by-ay,bx-ax),0.015)
    for xx in (x_off-0.07,x_off+nx*cell+0.07):
        for k in range(max(1,int(round(ny*cell/0.8)))):
            nseg=max(1,int(round(ny*cell/0.8))); t0=k/nseg; t1=(k+1)/nseg; my=y_off+ny*cell*(t0+t1)/2; zt=gz(*P(site,xx,my))+top_off+0.015
            _boxb(bm,xx,my,zt-0.02,0.15,(ny*cell)/nseg-0.015,0.075,0,0.015)
    return finish(bm,col,name,loc=C(site),rot=RZ(site),elev=0.0)

def build_stagger_curbs(col,name,pts,width=1.6,seed=1):
    rng=random.Random(seed); bm=bmesh.new()
    for si in range(len(pts)-1):
        p=Vector(pts[si]); q=Vector(pts[si+1]); d=q-p; L=d.length
        if L<0.05: continue
        ang=math.atan2(d.y,d.x); nx=-math.sin(ang); ny=math.cos(ang)
        for s in (-1,1):
            t=0.0; first=True
            while t<L-0.05:
                ln=min(rng.uniform(0.55,1.05),L-t)
                if L-t-ln<0.28: ln=L-t
                tm=t+ln/2; mx=p.x+d.x/L*tm+nx*s*(width/2+0.155+rng.uniform(-0.018,0.025)); my=p.y+d.y/L*tm+ny*s*(width/2+0.155+rng.uniform(-0.018,0.025)); z=gz(mx,my)
                # 偶发微微错位与尺寸变化
                _boxb(bm,mx,my,z+0.055,ln-0.022,0.165+rng.uniform(-0.015,0.02),0.15,ang+rng.uniform(-0.008,0.008),0.022)
                t+=ln
    return finish(bm,col,name)

# ================= 11. 三段旧游廊改为卷棚游廊 =================
def build_corridors_v2(col):
    c=bpy.data.collections.get('Spatial_Corridors')
    if c:
        for o in list(c.all_objects): bpy.data.objects.remove(o,do_unlink=True)
    new_corridor(col,'Corr_West',(-31.85,16.4),(-31.45,24.0),width=2.05,height=3.05,bay=1.9,bench=(1,-1),bench_back=True)
    new_corridor(col,'Corr_EastFront',(43.4,2.8),(35.0,2.0),width=2.05,height=3.00,bay=1.9,bench=(1,-1),bench_back=True)
    new_corridor(col,'Corr_Beidao',(26.55,22.0),(26.4,16.3),width=1.90,height=2.95,bay=1.8,bench=(1,-1),bench_back=False)
    print('DETAIL_CORRIDORS rebuilt',flush=True)

# ================= 12. 大观楼三层室内与两配殿室内 =================
def _tower_cut_stairwell():
    plat=bpy.data.objects.get('楼阁_jiangnan_3_Platform')
    if not plat: return
    bm=bmesh.new(); _boxb(bm,5.60,5.60,7.30,4.70,6.30,10.20,0,0.0)
    me=bpy.data.meshes.new('tw_cut'); bm.to_mesh(me); bm.free()
    cut=bpy.data.objects.new('tw_cut',me); bpy.context.scene.collection.objects.link(cut)
    vl=bpy.context.view_layer; vl.update(); vl.objects.active=plat
    try:
        for o in vl.objects: o.select_set(False)
        plat.select_set(True); vl.update()
        print('DETAIL_TOWER_CUT_CTX',bpy.context.mode,bpy.context.object.name if bpy.context.object else None,flush=True)
        md=plat.modifiers.new('stairwell','BOOLEAN'); md.operation='DIFFERENCE'; md.solver='EXACT'; md.object=cut; md.use_self=True
        bpy.ops.object.modifier_apply(modifier=md.name); print('DETAIL_TOWER_CUT ok',len(plat.data.vertices),flush=True)
    except Exception as e: print('DETAIL_TOWER_CUT_WARN',repr(e),flush=True)
    try: bpy.data.objects.remove(cut,do_unlink=True)
    except Exception: pass
    plat.data.materials.clear(); plat.data.materials.append(clay)

def _tower_stairs(col):
    f1,f2,f3=3.26,7.86,11.94; bm=bmesh.new()
    def flight(xc,width,y0,y1,z0,z1,n,tag):
        dy=(y1-y0)/n; dz=(z1-z0)/n; run_abs=abs(dy); ang=math.atan2(dz,dy) if dy>0 else math.atan2(dz,dy)+math.pi
        # 斜梁
        Lh=math.hypot(y1-y0,z1-z0); ym=(y0+y1)/2; zm=(z0+z1)/2
        for sx in (-1,1):
            mat=Matrix.Translation((xc+sx*(width/2-0.05),ym,zm-0.16))@Matrix.Rotation(math.atan2(dz,y1-y0),4,'X')
            _boxm(bm,(0,0,0),(0.14,Lh+0.15,0.34),mat,0.025)
        for i in range(n):
            yi=y0+(i+0.5)*dy; zi=z0+(i+1)*dz
            _boxb(bm,xc,yi,zi-0.032,width,run_abs+0.045,0.065,0,0.015)
            _boxb(bm,xc,yi-dy*0.5,zi-0.09,width-0.06,0.035,0.085,0,0.01)
        # 扶手与望柱（内侧）
        railx=xc-(width/2-0.06) if tag=='A' else xc+(width/2-0.06)
        nr=max(3,int(Lh/1.1))
        for k in range(nr+1):
            t=k/nr; yy=y0+(y1-y0)*t; zz=z0+(z1-z0)*t
            _boxb(bm,railx,yy,zz+0.48,0.075,0.075,0.98,0,0.014)
            _boxb(bm,railx,yy,zz+1.01,0.12,0.12,0.065,0,0.018); _ball(bm,(railx,yy,zz+1.08),0.055,6)
            if k>0:
                t0=(k-1)/nr; yp=y0+(y1-y0)*t0; zp=z0+(z1-z0)*t0
                _rt(bm,[Vector((railx,yp,zp+0.93)),Vector((railx,yy,zz+0.93))],[0.042,0.042],sides=7)
                _rt(bm,[Vector((railx,yp,zp+0.48)),Vector((railx,yy,zz+0.48))],[0.035,0.035],sides=6)
                for j in range(1,3):
                    u=j/3; _boxb(bm,railx,yp+(yy-yp)*u,zp+(zz-zp)*u+0.70,0.035,0.035,0.46,0,0.006)
    flight(6.55,1.80,2.75,8.25,f1,f2,22,'A')
    flight(4.35,1.80,8.25,2.75,f2,f3,20,'B')
    # 转台与上下口楼板补板、栏杆
    _boxb(bm,5.60,8.50,f2+0.005,4.75,0.70,0.065,0,0.012)
    _boxb(bm,5.60,2.25,f3-0.015,4.75,1.05,0.065,0,0.012)
    # 楼板洞口西缘护栏（二层、三层）
    for fl,tag in [(f2,'2'),(f3,'3')]:
        for yy in [2.75,4.1,5.45,6.8,8.15]:
            _boxb(bm,3.28,yy,fl+0.48,0.085,0.085,0.96,0,0.014); _boxb(bm,3.28,yy,fl+0.99,0.13,0.13,0.07,0,0.02); _ball(bm,(3.28,yy,fl+1.06),0.055,6)
        for zz in (0.42,0.88):
            _boxb(bm,3.28,5.45,fl+zz,0.055,5.55,0.07,0,0.012)
        for k in range(11):
            yy=2.8+k*0.53; _boxb(bm,3.28,yy,fl+0.65,0.035,0.035,0.44,0,0.006)
    ob=finish(bm,col,'Tower_Stairs'); print('DETAIL_TOWER_STAIRS verts',len(ob.data.vertices),flush=True)

def _caisson(col,name,cx,cy,zc,r,rise,seed=1):
    bm=bmesh.new(); R=[r,r*0.74,r*0.48,r*0.24]; Z=[zc,zc+rise*0.38,zc+rise*0.72,zc+rise*0.94]
    da=math.pi/4
    for k in range(3):
        ra,za,rb,zb=R[k],Z[k],R[k+1],Z[k+1]
        # 八角横环板
        for j in range(8):
            a=j*da+da/2; rr=(ra*math.cos(da/2)+rb*math.cos(da/2))/2 + 0
            seg=2*ra*math.sin(da/2)
            _boxb(bm,cx+math.cos(a)*ra*math.cos(da/2)*0.93,cy+math.sin(a)*ra*math.cos(da/2)*0.93,za,seg*0.98,(ra-rb)*1.05,0.085,a+math.pi/2,0.018)
            # 内壁斗四斜板/立板
            segb=2*rb*math.sin(da/2)
            _boxb(bm,cx+math.cos(a)*rb*math.cos(da/2),cy+math.sin(a)*rb*math.cos(da/2),(za+zb)/2,segb*1.0,0.085,max(0.10,zb-za),a+math.pi/2,0.015)
            # 角部云纹小斗
            av=j*da; px=cx+math.cos(av)*ra; py=cy+math.sin(av)*ra
            _cyl(bm,(px,py,za),(px,py,za+0.10),0.09,0.055,8)
    # 顶心圆镜/盘龙浮雕
    zr=Z[-1]; _cyl(bm,(cx,cy,zr-0.03),(cx,cy,zr+0.05),R[-1]+0.08,R[-1]+0.08,24)
    # 盘龙：S 形盘旋管 + 头/爪/云珠
    pts=[]
    for k in range(40):
        t=k/39; ang=t*math.pi*3.4+seed*0.3; rr=R[-1]*(0.78*(1-t*0.55)); pts.append(Vector((cx+math.cos(ang)*rr,cy+math.sin(ang)*rr,zr-0.11-0.02*math.sin(t*9))))
    _rt(bm,pts,[0.06-0.04*k/39 for k in range(40)],sides=7)
    hx,hy,hz=pts[-1]; _ball(bm,(hx,hy,hz-0.02),0.075,8,(1.3,0.9,0.75)); _ball(bm,(hx-0.06,hy+0.05,hz+0.04),0.036,6)
    for k in (8,16,24,32):
        p=pts[k]; _ball(bm,(p.x+0.10,p.y-0.10,p.z-0.15),0.085,8,(0.66,0.66,0.55))
    # 轩辕镜：吊杆与悬珠（垂在藻井下方）
    _cyl(bm,(cx,cy,zr),(cx,cy,zc-0.10),0.018,0.018,8)
    _ball(bm,(cx,cy,zc-0.22),0.17,14); _cyl(bm,(cx,cy,zc-0.32),(cx,cy,zc-0.46),0.065,0.035,10)
    # 外圈垂莲柱头 8 枚
    for j in range(8):
        av=j*da; px=cx+math.cos(av)*r; py=cy+math.sin(av)*r
        _cyl(bm,(px,py,zc-0.05),(px,py,zc-0.30),0.085,0.045,8); _ball(bm,(px,py,zc-0.37),0.075,8,(1,1,1.25))
    return finish(bm,col,name)

def _tower_frame_and_ceiling(col):
    f=[3.26,7.86,11.94]; ceilings=[6.76,11.34,15.10]; head=[0.72,0.34,0.68]
    xcols=[-5.8,-2.0,1.9]; yrows=[2.9,7.1]
    bm=bmesh.new()
    for fi,(zf,zc) in enumerate(zip(f,ceilings)):
        # 室内金柱、柱础、额枋与雀替
        for xx in xcols:
            for yy in yrows:
                if fi==0 or fi==1 or fi==2:
                    _cyl(bm,(xx,yy,zf+0.02),(xx,yy,zf+0.22),0.30,0.26,12); _cyl(bm,(xx,yy,zf+0.22),(xx,yy,zc-0.30),0.20,0.17,14)
                    _boxb(bm,xx,yy,zc-0.26,0.36,0.36,0.15,0,0.025)
                    for dx,dy in [(0.42,0),(-0.42,0),(0,0.42),(0,-0.42)]:
                        mat=Matrix.Translation((xx+dx*0.5,yy+dy*0.5,zc-0.48))@Matrix.Rotation(math.atan2(dy,dx),4,'Z')@Matrix.Rotation(0.62 if dx!=0 else -0.62 if dy>0 else 0.62,4,'X' if dy==0 else 'Y')
                        # 简化雀替小斜板
                        _boxm(bm,(0,0,0),(0.50,0.08,0.12),Matrix.Translation((xx+dx*0.45,yy+dy*0.45,zc-0.46))@Matrix.Rotation(0.65 if dy==0 else 0,4,'Y')@Matrix.Rotation(0.65 if dx==0 else 0,4,'X'),0.018)
        # 纵横梁架
        for yy in yrows:
            _boxb(bm,-1.9,yy,zc-0.16,10.4,0.26,0.34,0,0.025)
        for xx in xcols:
            _boxb(bm,xx,5.0,zc-0.16,0.24,5.0,0.32,0,0.025)
        # 井口天花：方格支条与天花板（避开藻井与楼梯井）
        caX,caY=-1.9,5.0; cr=[1.92,1.68,1.42][fi] if fi<2 else 1.45
        # 天花大框：西区 x[-7.6,3.05] y[1.45,8.85]
        for yy in [2.1,3.7,5.0,6.3,7.9]:
            _boxb(bm,-2.28,yy,zc+0.03,10.6,0.10,0.12,0,0.012) if abs(yy-5.0)>0.1 else None
        for xx in [-6.6,-4.8,-3.0,-0.8,0.8,2.4]:
            _boxb(bm,xx,5.15,zc+0.03,0.10,7.5,0.12,0,0.012)
        # 藻井外圈平板填缝：四个八边形围板
        for (xx,yy,wx,wy) in [(caX,caY+1.90,3.9,0.55),(caX,caY-1.90,3.9,0.55),(caX-1.90,caY,0.55,3.4),(caX+1.90,caY,0.55,3.4)]:
            _boxb(bm,xx,yy,zc+0.015,wx,wy,0.055,0,0.012)
        # 楼板面层板
        _boxb(bm,-2.5,5.15,zf-0.018,10.2,7.4,0.035,0,0.01)
    finish(bm,col,'Tower_ColumnsBeamsCeiling')
    for fi,(zf,zc,hd,cr) in enumerate(zip(f,ceilings,head,[1.92,1.68,1.45])):
        _caisson(col,f'Tower_Caisson_F{fi+1}',-1.9,5.0,zc,cr,hd,seed=fi+3)
    print('DETAIL_TOWER_FRAME done',flush=True)

def _tower_partitions(col):
    for fi,zf in enumerate([3.26,7.86,11.94]):
        bm=bmesh.new(); yp=1.42; H=2.42 if fi<2 else 2.28
        # 两侧各四扇隔扇（中间留 2.4m 门洞）
        for side in (-1,1):
            for k in range(4):
                x0=side*(1.35+k*1.42); xc=x0+side*0.70; w=1.36
                # 边框
                _boxb(bm,xc,yp,zf+0.06,w,0.075,0.12,0,0.015); _boxb(bm,xc,yp,zf+H,w+0.04,0.085,0.13,0,0.018)
                for xx in (xc-w/2+0.045,xc+w/2-0.045): _boxb(bm,xx,yp,zf+H/2,0.075,0.07,H,0,0.014)
                # 裙板、绦环板、棂格
                _boxb(bm,xc,yp,zf+0.46,w-0.12,0.035,0.72,0,0.028)
                _boxb(bm,xc,yp,zf+0.92,w-0.08,0.05,0.08,0,0.012)
                zt0=zf+1.02; zt1=zf+H-0.12
                # 步步锦棂格
                for i in range(3):
                    xx=xc-w/2+0.18+i*(w-0.36)/2
                    _boxb(bm,xx,yp,(zt0+zt1)/2,0.03,0.045,zt1-zt0,0,0.006)
                for j in range(4):
                    zz=zt0+(zt1-zt0)*j/3
                    _boxb(bm,xc,yp,zz,w-0.14,0.045,0.03,0,0.006)
                for i in range(2):
                    for j in range(3):
                        xx=xc-w/2+0.27+i*(w-0.54)/1.0; zz=zt0+(zt1-zt0)*(j+0.5)/3
                        _boxb(bm,xx,yp,zz,(w-0.54)*0.42,0.04,(zt1-zt0)/3*0.52,0,0.008)
        # 门洞上方横披
        _boxb(bm,0,yp,zf+H+0.02,2.75,0.09,0.16,0,0.018)
        finish(bm,col,f'Tower_LatticePartitions_F{fi+1}')
    print('DETAIL_TOWER_PARTITIONS done',flush=True)

def _tower_extra_furnish(col):
    # 三层大香炉、落地大瓶、挂轴、琴桌、屏架等
    for fi,(zf,zc) in enumerate(zip([3.26,7.86,11.94],[6.76,11.34,15.10])):
        bm=bmesh.new(); tag=f'F{fi+1}'
        # 铜鼎香炉一对
        for sgn in (-1,1):
            cx,cy=sgn*2.0 if fi==0 else sgn*1.7, 2.7 if fi==0 else 3.3
            if fi==0: cx,cy=sgn*1.9,2.4
            # 鼎身、三足、双耳、盖钮
            _ball(bm,(cx,cy,zf+0.52),0.30,14,(1.0,1.0,0.86)); _cyl(bm,(cx,cy,zf+0.70),(cx,cy,zf+0.86),0.27,0.20,16); _cyl(bm,(cx,cy,zf+0.86),(cx,cy,zf+0.92),0.20,0.06,12); _ball(bm,(cx,cy,zf+0.98),0.065,8)
            for k in range(3):
                a=2*math.pi*k/3; _cyl(bm,(cx+math.cos(a)*0.20,cy+math.sin(a)*0.20,zf+0.02),(cx+math.cos(a)*0.18,cy+math.sin(a)*0.18,zf+0.30),0.048,0.07,8)
            for k in (-1,1): _rt(bm,[Vector((cx+k*0.26,cy,zf+0.72)),Vector((cx+k*0.42,cy,zf+0.84)),Vector((cx+k*0.40,cy,zf+0.60)),Vector((cx+k*0.27,cy,zf+0.52))],[0.035,0.035,0.032,0.03],sides=6)
        # 落地大瓶一对
        for sx in (-1,1):
            cx,cy=sx*7.0,8.2 if fi==0 else 8.0
            pts=[Vector((cx,cy,zf+0.02)),Vector((cx,cy,zf+0.55)),Vector((cx,cy,zf+0.86)),Vector((cx,cy,zf+1.14)),Vector((cx,cy,zf+1.34))]
            _rt(bm,pts,[0.18,0.37,0.33,0.15,0.20],sides=18)
            # 瓶中梅枝/松枝
            for k in range(3):
                a=k*2.0+fi; tip=Vector((cx+math.cos(a)*0.6,cy+math.sin(a)*0.5,zf+2.15+0.1*k))
                _rt(bm,[Vector((cx,cy,zf+1.30)),Vector((cx+math.cos(a)*0.25,cy+math.sin(a)*0.2,zf+1.75)),tip],[0.04,0.028,0.012],sides=6)
                for j in range(4):
                    p=tip.lerp(Vector((cx+math.cos(a)*0.25,cy+math.sin(a)*0.2,zf+1.75)),j/4.0); _ball(bm,(p.x+0.06*math.cos(j+fi),p.y+0.06*math.sin(j+fi),p.z+0.08),0.085,6,(1,0.8,0.9))
        # 挂轴（西山墙与后墙）
        for k,(yy,zz,ph) in enumerate([(4.0,2.05,1.9),(6.1,2.15,1.75)]):
            _boxb(bm,-8.08,yy,zf+zz,0.035,1.15,ph,0,0.01); _boxb(bm,-8.10,yy,zf+zz,0.03,0.84,ph*0.76,0,0.006)
            for sy in (-1,1): _cyl(bm,(-8.2,yy-ph*0.54-0.06 if False else yy-0.63,zf+zz),(-8.2,yy+0.63,zf+zz),0.028,0.028,8) if False else None
        # 琴桌/书案（三层特设）
        if fi>=1:
            tx,ty=1.8,6.6 if fi==1 else 1.5
            _boxb(bm,tx,ty,zf+0.80,1.9,0.62,0.07,0,0.018)
            for sx in (-1,1): _boxb(bm,tx+sx*0.82,ty,zf+0.38,0.10,0.52,0.76,0,0.018)
            # 古琴
            _rt(bm,[Vector((tx-0.80,ty,zf+0.88)),Vector((tx,ty,zf+0.92)),Vector((tx+0.80,ty,zf+0.88))],[0.15,0.14,0.12],sides=8)
            for k in range(7):
                _cyl(bm,(tx-0.72,ty-0.10+k*0.032,zf+0.955),(tx+0.72,ty-0.10+k*0.032,zf+0.955),0.006,0.006,4)
        finish(bm,col,f'Tower_ExtraFurnish_{tag}')
    print('DETAIL_TOWER_EXTRA done',flush=True)

def build_tower_and_halls(col):
    _tower_cut_stairwell()
    _tower_stairs(col)
    _tower_frame_and_ceiling(col)
    _tower_partitions(col)
    # 临时站点，让通用家具按局部坐标落到楼内
    SITES['_tower1']={'cx':0.0,'cy':5.0,'rot':0.0}; SITES['_tower2']={'cx':0.0,'cy':5.0,'rot':0.0}; SITES['_tower3']={'cx':0.0,'cy':5.0,'rot':0.0}
    build_hall_furnish(col,'Tower_F1', '_tower1',-2.6,5.8,3.27,seed=601,style='seat')
    build_hall_furnish(col,'Tower_F2', '_tower2',-2.7,5.5,7.87,seed=602,style='seat')
    build_hall_furnish(col,'Tower_F3', '_tower3',-2.7,5.5,11.95,seed=603,style='seat')
    _tower_extra_furnish(col)
    # 大观楼两层外廊栏杆补望柱头（已存在 Railings，仅补室内屏门两侧落地罩）
    # 两侧配殿：左厅、右厅（原三开间）+ 内部完整陈设、挂轴、宫灯
    SITES['_lefthall']={'cx':-20.5,'cy':5.2,'rot':0.0}; SITES['_righthall']={'cx':20.5,'cy':5.2,'rot':0.0}
    fl=plat_floor('厅堂_jiangnan_4_Platform',2.0)+0.006; fr=plat_floor('厅堂_jiangnan_6_Platform',2.05)+0.006
    build_hall_furnish(col,'ArchLeft_Interior','_lefthall',0.0,0.0,fl,seed=611,style='seat')
    build_hall_furnish(col,'ArchRight_Interior','_righthall',0.0,0.0,fr,seed=612,style='seat')
    print('DETAIL_TOWER_HALLS done',flush=True)

def build_paving_details(col):
    build_icecrack_patch(col,'XXv2_IceCrackPaving','xiaoxiang',0.0,-9.05,2.50,1.35,14,seed=71)
    build_icecrack_patch(col,'YHv2_IceCrackPaving','yihong',0.0,-5.25,3.20,1.55,18,seed=72)
    build_icecrack_patch(col,'HWv2_IceCrackPaving','hengwu',0.0,-5.60,3.10,1.65,17,seed=73)
    build_pebble_medallion(col,'YHv2_PebbleMedallion','yihong',0.0,-8.60,0.68,seed=81)
    build_pebble_medallion(col,'HWv2_PebbleMedallion','hengwu',0.0,-7.15,0.66,seed=82)
    build_weave_brick_patch(col,'HWv2_BrickWeave_EastGate','hengwu',12.65,-2.35,2.60,1.50,seed=91)
    build_weave_brick_patch(col,'YHv2_BrickWeave_EastGate','yihong',16.15,3.20,2.75,1.55,seed=92)
    build_stagger_curbs(col,'YHv2_CurbStagger_Main',[P('yihong',0,-11.35),P('yihong',0,-6.20)],1.65,101)
    build_stagger_curbs(col,'HWv2_CurbStagger_Main',[P('hengwu',0,-9.65),P('hengwu',0,-4.75)],1.50,102)
    build_stagger_curbs(col,'XXv2_CurbStagger_Main',[P('xiaoxiang',0,-11.35),P('xiaoxiang',0,-9.85)],1.55,103)
    build_stagger_curbs(col,'DXv2_CurbStagger_Main',[P('daoxiang',0,-5.80),P('daoxiang',0,0.0)],1.35,104)
    print('DETAIL_PAVING done',flush=True)

def main():
    col=mainroot
    build_entry_ceremony(col)
    build_cuizhang_v2(col)
    build_lakebank_v2(col)
    build_xiaoxiang_v2(col)
    build_yihong_v2(col)
    build_hengwu_v2(col)
    build_daoxiang_v2(col)
    build_oux_v2(col)
    build_qinfang_v2(col)
    build_corridors_v2(col)
    build_tower_and_halls(col)
    build_paving_details(col)
    # 全部网格统一 ClayGrey
    cnt=0; verts=0; tris=0; bad=0
    for o in bpy.context.scene.objects:
        if o.type=='MESH':
            for slot in o.material_slots:
                if slot.material!=clay: slot.material=clay
            if len(o.material_slots)==0: o.data.materials.append(clay)
            cnt+=1; verts+=len(o.data.vertices)
            o.data.calc_loop_triangles(); tris+=len(o.data.loop_triangles)
            for v in o.data.vertices:
                if not all(math.isfinite(c) for c in v.co): bad+=1; break
    print('DETAIL_ALL mesh',cnt,'verts',verts,'tris',tris,'bad',bad,'t=%.1fs'%(time.time()-T0),flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/daguanyuan_full_white.blend')
    print('DETAIL_SAVED',flush=True)

if __name__=='__main__':
    main()
