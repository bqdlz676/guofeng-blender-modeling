# -*- coding: utf-8 -*-
"""大观园全园补齐第一批：在主景后方东西两侧补 潇湘馆、怡红院、蘅芜苑、稻香村、沁芳亭桥、藕香榭。
为什么：原白模只有中轴主楼+两配殿单景，缺大观园原著与规格中的分园内容；本脚本不重做主景，
利用九野 Level0 建筑、已有扫描山石/树木和程序竹/蕉/菜畦补出可辨识的院落与水上景点。
适用条件：在当前 daguanyuan_sampson.blend 上增量运行，保存为 daguanyuan_full_white.blend；不渲染。
"""
import bpy, bmesh, math, random, sys, time
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
T0=time.time()
ROOT='/home/user/Doubao/chats/38454122521460994/blender-daguanyuan'
JIUYE='/home/user/Doubao/chats/38454122521460994/tools/jiuye-yingzao'
WHITE='/home/user/Doubao/chats/38454122521460994/guofeng-blender-modeling/projects/daguanyuan/white_model'
sys.path.insert(0,JIUYE); sys.path.insert(0,WHITE)
from jiuye_yingzao import catalog
from sampson_rooftiles import _ring_tube
from garden_sites import SITES, P, RZ, C, rot2
clay=bpy.data.materials['ClayGrey']

def newcol(name,parent=None):
    c=bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(c); return c

def _merge(m,dst):
    me=bpy.data.meshes.new('tmp'); m.to_mesh(me); m.free(); dst.from_mesh(me); bpy.data.meshes.remove(me)

def _box(bm,cx,cy,cz,sx,sy,sz,rot=0.0,bev=0.0):
    m=bmesh.new(); bmesh.ops.create_cube(m,size=1.0); bmesh.ops.scale(m,vec=(sx,sy,sz),verts=m.verts)
    if bev>0: bmesh.ops.bevel(m,geom=list(m.edges),offset=bev,segments=1,affect='EDGES')
    if rot: bmesh.ops.rotate(m,cent=(0,0,0),matrix=Matrix.Rotation(rot,3,'Z'),verts=m.verts)
    bmesh.ops.translate(m,vec=(cx,cy,cz),verts=m.verts); _merge(m,bm)

def _cyl(bm,a,b,r1,r2,segs=8):
    a=Vector(a); b=Vector(b); d=b-a; L=d.length
    if L<1e-5: return
    m=bmesh.new(); bmesh.ops.create_cone(m,cap_ends=True,cap_tris=False,segments=segs,radius1=r1,radius2=r2,depth=L)
    rot=Vector((0,0,1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
    bmesh.ops.transform(m,matrix=Matrix.Translation((a+b)*0.5)@rot,verts=m.verts); _merge(m,bm)

def finish(bm,col,name):
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(clay)
    ob=bpy.data.objects.new(name,me); col.objects.link(ob); return ob

# terrain query
ter=bpy.data.objects['Terrain_Main']; mw=ter.matrix_world
TBVH=BVHTree.FromPolygons([mw@v.co for v in ter.data.vertices],[tuple(p.vertices) for p in ter.data.polygons])
def gz(x,y):
    h=TBVH.ray_cast(Vector((x,y,60)),Vector((0,0,-1)),120)
    return h[0].z if h[0] else -0.45

def add_platform(col,cx,cy,w,d,topz,depth=2.4):
    bm=bmesh.new()
    _box(bm,cx,cy,topz-depth*0.5,w,d,depth,0,0.06)
    _box(bm,cx,cy,topz+0.03,w+0.24,d+0.24,0.10,0,0.035)
    finish(bm,col,f'BldPlat_{int(cx)}_{int(cy)}')

def gen_bld(col,key,style,seed,cx,cy,z,over=None,name=None,rot=0.0):
    c=newcol(name or f'GB_{key}_{seed}',col)
    r=catalog.generate(key,style,seed=seed,lod=0,collection=c,**(over or {}))
    r.location=(cx,cy,z); r.rotation_euler=(0,0,rot)
    bpy.context.view_layer.update()
    n=sum(len(o.data.vertices) for o in c.objects if o.type=='MESH')
    print('EXT_BLD',key,style,seed,'at',round(cx,1),round(cy,1),round(z,2),'rot',round(math.degrees(rot),1),'verts',n,flush=True)
    return c

# template copies from existing scanned assets
TREE_TEMPL=[o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('Tree_')][:12]
ROCK_TEMPL=[o for o in bpy.data.objects if o.type=='MESH' and (o.name.startswith('Taihu_') or o.name.startswith('TierRockery_') or o.name.startswith('BankRockery_'))][:10]
SHRUB_TEMPL=[o for o in bpy.data.objects if o.type=='MESH' and (o.name.startswith('ShorePlant_') or o.name.startswith('TerraceEdgePlant_'))][:8]
def copy_asset(src,col,name,x,y,scale=1.0,rot=0.0,dz=0.0):
    if src is None: return None
    ob=bpy.data.objects.new(name,src.data); ob.location=(x,y,gz(x,y)+dz); ob.scale=src.scale*scale; ob.rotation_euler=(0,0,rot)
    col.objects.link(ob); return ob

def wall_line(col,name,p0,p1,height=2.7,thick=0.42,gaps=None):
    # gaps: [(世界中心点(x,y), 宽度), ...]，按投影在线上的参数切分，不再整段误删
    x0,y0=p0; x1,y1=p1; dx=x1-x0; dy=y1-y0; L=math.hypot(dx,dy); ux,uy=dx/L,dy/L
    cuts=[]
    for (gx,gy),w in (gaps or []):
        t=((gx-x0)*ux+(gy-y0)*uy); cuts.append((max(0.0,min(L,t-w/2)),max(0.0,min(L,t+w/2))))
    cuts.sort(); runs=[]; cur=0.0
    for a,b in cuts:
        if a>cur+0.05: runs.append((cur,a))
        cur=max(cur,b)
    if cur<L-0.05: runs.append((cur,L))
    bm=bmesh.new()
    for ra,rb in runs:
        n=max(1,int(math.ceil((rb-ra)/4.6)))
        for i in range(n):
            ta=ra+(rb-ra)*i/n; tb=ra+(rb-ra)*(i+1)/n
            ax=x0+ux*ta; ay=y0+uy*ta; bx=x0+ux*tb; by=y0+uy*tb
            mx=(ax+bx)*0.5; my=(ay+by)*0.5; ang=math.atan2(by-ay,bx-ax); segL=math.hypot(bx-ax,by-ay)
            zbase=min(gz(ax,ay),gz(bx,by),gz(mx,my))-0.35
            ztop=max(gz(ax,ay),gz(bx,by),gz(mx,my))+height; h=ztop-zbase
            _box(bm,mx,my,zbase+h*0.5,segL+0.04,thick,h,ang,0.03)
            _box(bm,mx,my,ztop+0.055,segL+0.06,thick+0.18,0.11,ang,0.025)
            for sy in (-1,1):
                ox=-math.sin(ang)*sy*(thick*0.33); oy=math.cos(ang)*sy*(thick*0.33)
                _ring_tube(bm,[Vector((ax+ox,ay+oy,ztop+0.135)),Vector((bx+ox,by+oy,ztop+0.135))],[0.062,0.062],sides=6)
            _ring_tube(bm,[Vector((ax,ay,ztop+0.20)),Vector((bx,by,ztop+0.20))],[0.075,0.075],sides=6)
    return finish(bm,col,name)

def bridge_water(col,name,p0,p1,z0,z1,width=2.2):
    # 梁桥：桥面板逐块 + 两侧石栏柱
    x0,y0=p0; x1,y1=p1; L=math.hypot(x1-x0,y1-y0); ang=math.atan2(y1-y0,x1-x0)
    bm=bmesh.new(); n=max(4,int(L/0.9))
    for i in range(n):
        t=(i+0.5)/n; x=x0+(x1-x0)*t; y=y0+(y1-y0)*t; z=z0+(z1-z0)*t
        _box(bm,x,y,z,width,L/n-0.025,0.16,ang,0.025)
        if i%2==0:
            for s in (-1,1):
                nx=-math.sin(ang)*s*(width*0.5-0.12); ny=math.cos(ang)*s*(width*0.5-0.12)
                _box(bm,x+nx,y+ny,z+0.47,0.16,0.16,0.90,ang,0.02)
                _box(bm,x+nx,y+ny,z+0.96,0.22,0.22,0.10,ang,0.02)
    # 栏杆横梁
    for s in (-1,1):
        ox=-math.sin(ang)*s*(width*0.5-0.12); oy=math.cos(ang)*s*(width*0.5-0.12)
        _box(bm,(x0+x1)*0.5+ox,(y0+y1)*0.5+oy,(z0+z1)*0.5+0.82,L,0.09,0.10,ang,0.015)
    return finish(bm,col,name)

def bamboo_grove(col,name,cx,cy,rx,ry,n,seed=1,site=None,clx=0.0,cly=0.0):
    rng=random.Random(seed); bm=bmesh.new(); leafcnt=0
    def leaf(p,d,L,W):
        d=d.normalized(); side=d.cross(Vector((0,0,1)))
        if side.length<0.1: side=Vector((1,0,0))
        side.normalize(); up=side.cross(d).normalized()
        rings=[]
        for k in range(5):
            s=k/4.0; pos=p+d*(L*s)+Vector((0,0,-0.30*L*s*s))
            hw=W*0.5*(math.sin(math.pi*min(1.0,0.12+s*0.88))**0.65)
            rings.append([bm.verts.new(pos-side*hw+up*(0.03*L*s)),bm.verts.new(pos+up*(-0.02*L*math.sin(math.pi*s))),bm.verts.new(pos+side*hw+up*(0.03*L*s))])
        for k in range(4):
            a,b=rings[k],rings[k+1]
            bm.faces.new((a[0],a[1],b[1],b[0])); bm.faces.new((a[1],a[2],b[2],b[1]))
    for ci in range(n):
        a=rng.uniform(0,6.283); rad=math.sqrt(rng.random())
        if site:
            bx,by=P(site,clx+math.cos(a)*rx*rad,cly+math.sin(a)*ry*rad)
        else:
            bx=cx+math.cos(a)*rx*rad; by=cy+math.sin(a)*ry*rad
        z0=gz(bx,by)
        h=rng.uniform(4.6,8.4); lean=Vector((rng.uniform(-.55,.55),rng.uniform(-.55,.55),0))
        pts=[]; rr=[]; NS=10
        for k in range(NS+1):
            t=k/NS; pts.append(Vector((bx+lean.x*t*t,by+lean.y*t*t,z0+h*t)))
            r=0.043*(1-0.72*t)+0.010
            if 0<k<NS: r*=1.15  # 竹节凸起
            rr.append(r)
        _ring_tube(bm,pts,rr,sides=6)
        # 叶簇集中在上部枝
        for bi in range(8):
            t=0.55+0.45*rng.random(); p=pts[int(round(t*NS))]
            ba=rng.uniform(0,6.283); bd=Vector((math.cos(ba),math.sin(ba),rng.uniform(-0.15,0.35))).normalized()
            bl=rng.uniform(.35,.75)
            for li in range(4):
                q=p+bd*rng.uniform(0.05,bl)
                ld=(bd+Vector((rng.uniform(-.7,.7),rng.uniform(-.7,.7),rng.uniform(-.7,.2)))).normalized()
                leaf(q,ld,rng.uniform(.24,.42),rng.uniform(.032,.055)); leafcnt+=1
    ob=finish(bm,col,name); print('EXT_BAMBOO',name,'culms',n,'leaves',leafcnt,'verts',len(ob.data.vertices),flush=True); return ob

def banana_clump(col,name,cx,cy,seed=1,s=1.0):
    rng=random.Random(seed); bm=bmesh.new(); z0=gz(cx,cy)
    # 假茎
    pts=[Vector((cx,cy,z0+0.05+1.45*s*k/3)) for k in range(4)]
    _ring_tube(bm,pts,[0.11*s,0.09*s,0.075*s,0.055*s],sides=8)
    for li in range(8):
        az=rng.uniform(0,6.283); tilt=rng.uniform(0.55,1.15); L=rng.uniform(1.3,1.9)*s; W=rng.uniform(.32,.44)*s
        d=Vector((math.cos(az)*math.sin(tilt),math.sin(az)*math.sin(tilt),math.cos(tilt))).normalized()
        side=d.cross(Vector((0,0,1))); 
        if side.length<0.1: side=Vector((1,0,0))
        side.normalize(); up=side.cross(d).normalized(); p=Vector((cx,cy,z0+1.05*s+rng.uniform(-.1,.1)))
        rings=[]
        for k in range(8):
            t=k/7.0; pos=p+d*(L*t)+Vector((0,0,-0.55*s*t*t))
            hw=W*0.5*math.sin(math.pi*min(1.0,0.10+0.9*t))**0.62
            rings.append([bm.verts.new(pos-side*hw-up*0.10*hw/0.2),bm.verts.new(pos),bm.verts.new(pos+side*hw+up*0.10*hw/0.2)])
        for k in range(7):
            a,b=rings[k],rings[k+1]
            bm.faces.new((a[0],a[1],b[1],b[0])); bm.faces.new((a[1],a[2],b[2],b[1]))
    ob=finish(bm,col,name); print('EXT_BANANA',name,'verts',len(ob.data.vertices),flush=True); return ob

def fence_rect(col,name,x0,x1,y0,y1,h=1.15):
    bm=bmesh.new(); segs=[((x0,y0),(x1,y0)),((x1,y0),(x1,y1)),((x1,y1),(x0,y1)),((x0,y1),(x0,y0))]
    for (ax,ay),(bx,by) in segs:
        L=math.hypot(bx-ax,by-ay); ang=math.atan2(by-ay,bx-ax); n=max(1,int(L/1.4))
        for i in range(n+1):
            t=i/n; x=ax+(bx-ax)*t; y=ay+(by-ay)*t; z=gz(x,y)
            _cyl(bm,(x,y,z-0.1),(x,y,z+h),0.045,0.035,6)
        for zz in (0.35,0.82):
            zmid=(gz(ax,ay)+gz(bx,by))*0.5+zz
            _box(bm,(ax+bx)*0.5,(ay+by)*0.5,zmid,L,0.05,0.06,ang)
    ob=finish(bm,col,name); print('EXT_FENCE',name,'verts',len(ob.data.vertices),flush=True); return ob

def veg_plots(col,name,cx,cy,rows=4,cols=6,site=None,clx=0.0,cly=0.0):
    bm=bmesh.new()
    for r in range(rows):
        for c in range(cols):
            lx=clx+(c-(cols-1)/2)*0.85; ly=cly+(r-(rows-1)/2)*0.72
            x,y=P(site,lx,ly) if site else (cx+lx,cy+ly)
            z=gz(x,y)+0.03
            _box(bm,x,y,z,0.72,0.55,0.20,0,0.05)
            _cyl(bm,(x,y,z+0.10),(x,y+0.02,z+0.44),0.09,0.025,6)
    ob=finish(bm,col,name); print('EXT_PLOTS',name,rows*cols,'verts',len(ob.data.vertices),flush=True); return ob

def podium_foot(col,name,cx,cy,rot,xmin,xmax,ymin,ymax,pad=0.35):
    # 建筑自身贴地台基：四角按建筑朝向旋转后取地形高差，台基底埋入院内最低点
    xa,xb=xmin-pad,xmax+pad; ya,yb=ymin-pad,ymax+pad
    lpts=[(xa,ya),(xb,ya),(xa,yb),(xb,yb),((xa+xb)/2,ya),((xa+xb)/2,yb)]
    c=math.cos(rot); n=math.sin(rot)
    wpts=[(cx+lx*c-ly*n, cy+lx*n+ly*c) for lx,ly in lpts]
    zs=[gz(x,y) for x,y in wpts]; ztop=max(zs)+0.04; zmin=min(zs); depth=ztop-zmin+1.8
    lmx=(xa+xb)/2; lmy=(ya+yb)/2; mx=cx+lmx*c-lmy*n; my=cy+lmx*n+lmy*c
    bm=bmesh.new(); _box(bm,mx,my,ztop-depth*0.5,xb-xa,yb-ya,depth,rot,0.07)
    _box(bm,mx,my,ztop+0.03,xb-xa+0.26,yb-ya+0.26,0.10,rot,0.03)
    finish(bm,col,name); return ztop

def fence_seg(col,name,p0,p1,h=1.15):
    bm=bmesh.new(); ax,ay=p0; bx,by=p1; L=math.hypot(bx-ax,by-ay); ang=math.atan2(by-ay,bx-ax); n=max(1,int(L/1.3))
    for i in range(n+1):
        t=i/n; x=ax+(bx-ax)*t; y=ay+(by-ay)*t; z=gz(x,y)
        _cyl(bm,(x,y,z-0.1),(x,y,z+h),0.045,0.035,6)
    for zz in (0.35,0.82):
        zmid=(gz(ax,ay)+gz(bx,by))*0.5+zz
        _box(bm,(ax+bx)*0.5,(ay+by)*0.5,zmid,L,0.05,0.06,ang)
    return finish(bm,col,name)

def poly_platform(col,name,cx,cy,rot,rx,ry,top,thick=1.9,sides=16):
    bm=bmesh.new()
    for (rrx,rry,zt,zb) in [(rx,ry,top,top-0.18),(rx*1.04,ry*1.04,top-0.18,top-0.42),(rx*0.94,ry*0.94,top-0.42,top-thick)]:
        m=bmesh.new(); bmesh.ops.create_cone(m,cap_ends=True,cap_tris=False,segments=sides,radius1=1.0,radius2=1.0,depth=max(0.02,zt-zb))
        bmesh.ops.scale(m,vec=(rrx,rry,1.0),verts=m.verts)
        bmesh.ops.rotate(m,cent=(0,0,0),matrix=Matrix.Rotation(rot,3,'Z'),verts=m.verts)
        bmesh.ops.translate(m,vec=(cx,cy,(zt+zb)*0.5),verts=m.verts); _merge(m,bm)
    return finish(bm,col,name)

def qinfang_bridge_pavilion(col,site):
    # 亭桥一体：北岸起拱石桥，桥面中段放宽成亭基，桥上立四角亭，南端落石矶
    cx,cy=SITES[site]['cx'],SITES[site]['cy']; rot=RZ(site)
    pvx,pvy=P(site,0,7.4)
    y0=-23.25; y1=-33.55; xb=cx; n=34; crest=1.12
    shore_z=0.16; south_z=0.70
    def deck_z(y):
        t=max(0.0,min(1.0,(y-y0)/(y1-y0))); return shore_z*(1-t)+south_z*t + (crest-max(shore_z,south_z))*math.sin(math.pi*t)**0.9
    bm=bmesh.new()
    for i in range(n):
        ya=y0+(y1-y0)*i/n; yb=y0+(y1-y0)*(i+1)/n; ym=(ya+yb)*0.5; zm=deck_z(ym); ang=math.atan2(deck_z(yb)-deck_z(ya),yb-ya)
        # 桥面中段放宽到 6.4m 托亭，两端 2.8m
        t=(ym-y0)/(y1-y0); widen=math.sin(math.pi*max(0,min(1,t)))**0.45; w=2.8+3.6*widen
        _box(bm,xb,ym,zm,w,abs(yb-ya)+0.02,0.18,-ang if False else 0.0,0.02)
    # 桥墩、桥台与拱券
    for yy in (y0+0.5, y1-0.5):
        _box(bm,xb,yy,deck_z(yy)-1.1,3.2,1.3,1.7,0,0.05)
    for side in (-1,1):
        for k in range(20):
            a0=math.pi*k/20; a1=math.pi*(k+1)/20; am=(a0+a1)*0.5
            yy=(-29.35)+math.cos(am)*2.35; zz=-1.05+math.sin(am)*2.25
            _box(bm,xb+side*1.45,yy,zz,0.34,0.42,0.30,0,0.025)
        for k in range(10):
            a0=math.pi*k/10; a1=math.pi*(k+1)/10; am=(a0+a1)*0.5
            yy=(-29.35)+math.cos(am)*2.35; zz=-1.05+math.sin(am)*2.25
            _box(bm,xb,yy,zz,2.9,0.34,0.24,0,0.02)
    finish(bm,col,'QF_ArchDeck')
    # 桥下木桩/石墩
    bm=bmesh.new()
    for sx in (-1.0,1.0):
        for yy in (-27.8,-29.35,-30.9):
            _cyl(bm,(xb+sx,yy,-0.9),(xb+sx,yy,deck_z(yy)-0.2),0.12,0.10,8)
    finish(bm,col,'QF_Piles')
    # 南端石矶驳岸
    poly_platform(col,'QF_Island',cx,-37.2,-2.0,4.4,3.8,0.70,2.0,18)
    z=deck_z(pvy)+0.03
    gen_bld(col,'ting4','jiangnan',49,pvx,pvy,z,{},name='GB_QinfangTing',rot=rot)
    return z

def main():
    full=newcol('FullGarden')
    # ---------- 1. 潇湘馆 (西侧，逆时针错位 -8°) ----------
    site='xiaoxiang'; col=newcol('GD_Xiaoxiang',full)
    hx,hy=P(site,1.5,2.6); z=podium_foot(col,'XX_HallBase',hx,hy,RZ(site),-7.45,7.45,-10.4,6.4,0.4)
    gen_bld(col,'tingtang','jiangnan',41,hx,hy,z,{'bays':3},rot=RZ(site))
    # 南墙留给月洞门+漏窗组合墙（由空间补齐脚本生成），其余三面先围合
    wall_line(col,'XX_Wall_E',P(site,12,-11.5),P(site,12,11.5))
    wall_line(col,'XX_Wall_N',P(site,12,11.5),P(site,-12,11.5))
    wall_line(col,'XX_Wall_W',P(site,-12,11.5),P(site,-12,-11.5))
    bamboo_grove(col,'XX_Bamboo_W',0,0,1.15,8.4,40,21,site=site,clx=-10.4,cly=-0.6)
    bamboo_grove(col,'XX_Bamboo_E',0,0,1.05,6.6,28,22,site=site,clx=10.4,cly=1.0)
    bamboo_grove(col,'XX_Bamboo_N',0,0,3.8,0.85,18,23,site=site,clx=-1.5,cly=10.35)
    for i,(lx,ly) in enumerate([(-6.2,-8.8),(-3.2,-9.0),(4.0,-8.7)]):
        x,y=P(site,lx,ly); copy_asset(ROCK_TEMPL[i%len(ROCK_TEMPL)],col,f'XX_Rock_{i}',x,y,0.55+0.08*(i%2),0.4*i+RZ(site))
    for i,(lx,ly) in enumerate([(-8.8,8.6),(-8.2,6.7)]):
        x,y=P(site,lx,ly); copy_asset(TREE_TEMPL[4+i],col,f'XX_Tree_{i}',x,y,0.44,0.7*i+RZ(site))
    print('EXT_DONE_XIAOXIANG',round(time.time()-T0,1),flush=True)

    # ---------- 2. 怡红院 (东侧，错位 +6°，南退贴湖) ----------
    site='yihong'; col=newcol('GD_Yihong',full)
    hx,hy=P(site,0,3.2); zmain=podium_foot(col,'YH_MainBase',hx,hy,RZ(site),-10.45,10.45,-6.9,6.5,0.4)
    gen_bld(col,'tingtang','jiangnan',42,hx,hy,zmain,{'bays':5},rot=RZ(site))
    wx,wy=P(site,-14.6,-1.8); zw=podium_foot(col,'YH_WingBaseW',wx,wy,RZ(site),-3.3,3.3,-3.8,3.2,0.35)
    gen_bld(col,'ting4','jiangnan',43,wx,wy,zw,{},name='GB_YihongWingW',rot=RZ(site))
    ex,ey=P(site,14.6,-1.8); ze=podium_foot(col,'YH_WingBaseE',ex,ey,RZ(site),-3.3,3.3,-3.8,3.2,0.35)
    gen_bld(col,'ting4','jiangnan',44,ex,ey,ze,{},name='GB_YihongWingE',rot=RZ(site))
    gate=P(site,0,-11.5)
    wall_line(col,'YH_Wall_S',P(site,-18.5,-11.5),P(site,18.5,-11.5),gaps=[(gate,3.0)])
    gate_e=P(site,18.5,3.2)
    wall_line(col,'YH_Wall_E',P(site,18.5,-11.5),P(site,18.5,11.5),gaps=[(gate_e,2.4)])
    wall_line(col,'YH_Wall_N',P(site,18.5,11.5),P(site,-18.5,11.5))
    wall_line(col,'YH_Wall_W',P(site,-18.5,11.5),P(site,-18.5,-11.5))
    # 园门由空间补齐脚本加门楼，先留口
    for i,(lx,ly) in enumerate([(-9.0,-8.8),(8.5,-9.1),(13.3,5.8),(-13.3,6.2)]):
        x,y=P(site,lx,ly); banana_clump(col,f'YH_Bajiao_{i}',x,y,31+i,1.05)
    for i,(lx,ly) in enumerate([(-16.0,9.4),(16.0,9.0),(15.4,-9.8),(-15.3,-9.7)]):
        x,y=P(site,lx,ly); copy_asset(TREE_TEMPL[1+i],col,f'YH_Tree_{i}',x,y,0.40+0.03*(i%2),0.6*i+RZ(site))
    for i,(lx,ly) in enumerate([(-8.6,-7.4),(7.0,-6.4),(2.2,-7.8)]):
        x,y=P(site,lx,ly); copy_asset(ROCK_TEMPL[(i+3)%len(ROCK_TEMPL)],col,f'YH_Rock_{i}',x,y,0.52,0.7*i+RZ(site))
    print('EXT_DONE_YIHONG',round(time.time()-T0,1),flush=True)

    # ---------- 3. 蘅芜苑 (东北高处，错位 -5°，三间清厦留出侧院) ----------
    site='hengwu'; col=newcol('GD_Hengwu',full)
    hx,hy=P(site,0,2.8); zh=podium_foot(col,'HW_HallBase',hx,hy,RZ(site),-6.6,6.6,-7.2,5.2,0.4)
    gen_bld(col,'tingtang','jiangnan',45,hx,hy,zh,{'bays':5,'bay_w':2.72,'jia_len':1.25},rot=RZ(site))
    gate=P(site,0,-9.8); gate_e=P(site,15.5,-3.5)
    wall_line(col,'HW_Wall_S',P(site,-15.5,-9.8),P(site,15.5,-9.8),gaps=[(gate,2.9)])
    wall_line(col,'HW_Wall_E',P(site,15.5,-9.8),P(site,15.5,9.8),gaps=[(gate_e,2.4)])
    wall_line(col,'HW_Wall_N',P(site,15.5,9.8),P(site,-15.5,9.8))
    wall_line(col,'HW_Wall_W',P(site,-15.5,9.8),P(site,-15.5,-9.8))
    for i,(lx,ly) in enumerate([(-9.6,-7.0),(9.2,-7.2),(9.8,-1.2)]):
        x,y=P(site,lx,ly); copy_asset(ROCK_TEMPL[(i+1)%len(ROCK_TEMPL)],col,f'HW_Rock_{i}',x,y,0.55+0.08*(i%2),0.5*i+RZ(site))
    for i,(lx,ly) in enumerate([(-13.3,2.0),(-13.0,-3.8),(-12.9,7.6),(13.2,2.0),(13.0,-3.8),(13.0,7.7)]):
        x,y=P(site,lx,ly); copy_asset(SHRUB_TEMPL[i%len(SHRUB_TEMPL)],col,f'HW_Shrub_{i}',x,y,0.78,0.7*i+RZ(site))
    for i,(lx,ly) in enumerate([(-13.0,0.2),(13.0,0.2)]):
        x,y=P(site,lx,ly); copy_asset(TREE_TEMPL[6+i],col,f'HW_Tree_{i}',x,y,0.33,0.5*i+RZ(site))
    print('EXT_DONE_HENGWU',round(time.time()-T0,1),flush=True)

    # ---------- 4. 稻香村 (西北，+6°错位，缩进留出与潇湘馆的廊道) ----------
    site='daoxiang'; col=newcol('GD_Daoxiang',full)
    hx,hy=P(site,0,3.0); zm=podium_foot(col,'DX_MainBase',hx,hy,RZ(site),-4.6,4.6,-2.8,2.8,0.35)
    gen_bld(col,'maowu','north_folk',46,hx,hy,zm,{},name='GB_DaoxiangMain',rot=RZ(site))
    h1x,h1y=P(site,-9.5,1.1); zw=podium_foot(col,'DX_HutWBase',h1x,h1y,RZ(site)+0.35,-4.8,4.8,-3.2,3.2,0.3)
    gen_bld(col,'maowu','north_folk',47,h1x,h1y,zw,{},name='GB_DaoxiangHutW',rot=RZ(site)+0.35)
    h2x,h2y=P(site,9.5,1.3); ze=podium_foot(col,'DX_HutEBase',h2x,h2y,RZ(site)-0.35,-4.8,4.8,-3.2,3.2,0.3)
    gen_bld(col,'maowu','north_folk',48,h2x,h2y,ze,{},name='GB_DaoxiangHutE',rot=RZ(site)-0.35)
    # 围篱南面留 2.4m 村门
    fence_seg(col,'DX_Fence_SW',P(site,-18,-6),P(site,-1.2,-6)); fence_seg(col,'DX_Fence_SE',P(site,1.2,-6),P(site,18,-6))
    fence_seg(col,'DX_Fence_E',P(site,18,-6),P(site,18,6)); fence_seg(col,'DX_Fence_N',P(site,18,6),P(site,-18,6)); fence_seg(col,'DX_Fence_W',P(site,-18,6),P(site,-18,-6))
    veg_plots(col,'DX_Plots_W',0,0,3,4,site=site,clx=-8.5,cly=-4.0); veg_plots(col,'DX_Plots_E',0,0,3,4,site=site,clx=8.5,cly=-4.0)
    bamboo_grove(col,'DX_Bamboo',0,0,1.7,2.6,18,77,site=site,clx=-15.4,cly=2.7)
    for i,(lx,ly) in enumerate([(-15.4,-4.5),(15.4,-4.4),(-15.5,0.1)]):
        x,y=P(site,lx,ly); copy_asset(TREE_TEMPL[6+i],col,f'DX_Tree_{i}',x,y,0.30,0.5*i+RZ(site))
    print('EXT_DONE_DAOXIANG',round(time.time()-T0,1),flush=True)

    # ---------- 5. 沁芳亭桥（亭桥一体，不在对称轴） ----------
    site='qinfang'; col=newcol('GD_Qinfang',full)
    zq=qinfang_bridge_pavilion(col,site)
    for i,(lx,ly) in enumerate([(-3.3,9.6),(3.2,9.8),(-2.9,13.2)]):
        x,y=P(site,lx,ly); copy_asset(ROCK_TEMPL[(i+2)%len(ROCK_TEMPL)],col,f'QF_Rock_{i}',x,y,0.33,0.6*i)
    print('EXT_DONE_QINFANG',round(time.time()-T0,1),flush=True)

    # ---------- 6. 藕香榭（右前水面，-7°错位，非圆平台） ----------
    site='ouxiang'; col=newcol('GD_Ouxiang',full)
    cx,cy=C(site); rot=RZ(site)
    poly_platform(col,'OX_Platform',cx,cy,rot,7.15,5.65,0.78,2.0,18)
    # 水下木桩簇
    bm=bmesh.new()
    for i in range(10):
        a=2*math.pi*i/10; xx=cx+(7.15*0.86)*math.cos(a)*math.cos(rot)-(5.65*0.86)*math.sin(a)*math.sin(rot); yy=cy+(7.15*0.86)*math.cos(a)*math.sin(rot)+(5.65*0.86)*math.sin(a)*math.cos(rot)
        _cyl(bm,(xx,yy,-1.2),(xx,yy,0.52),0.14,0.12,8)
    finish(bm,col,'OX_Piles')
    gen_bld(col,'xie','jiangnan',50,cx,cy,0.78,{},name='GB_OuxiangXie',rot=rot)
    for i,(lx,ly) in enumerate([(-6.2,5.6),(6.2,5.4),(-7.4,0.0),(7.4,0.2)]):
        x,y=P(site,lx,ly); copy_asset(ROCK_TEMPL[(i+4)%len(ROCK_TEMPL)],col,f'OX_Rock_{i}',x,y,0.32,0.55*i+0.3)
    print('EXT_DONE_OUXIANG',round(time.time()-T0,1),flush=True)

    nnew=0
    for o in full.all_objects:
        if o.type=='MESH':
            o.data.materials.clear(); o.data.materials.append(clay); nnew+=1
    print('EXT_FULL_DONE objs',nnew,'t=%.1fs'%(time.time()-T0),flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/daguanyuan_full_white.blend')
    print('EXT_SAVED',ROOT+'/daguanyuan_full_white.blend',flush=True)

main()
