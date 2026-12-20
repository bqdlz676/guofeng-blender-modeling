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

def gen_bld(col,key,style,seed,cx,cy,z,over=None,name=None):
    c=newcol(name or f'GB_{key}_{seed}',col)
    r=catalog.generate(key,style,seed=seed,lod=0,collection=c,**(over or {}))
    r.location=(cx,cy,z)
    bpy.context.view_layer.update()
    n=sum(len(o.data.vertices) for o in c.objects if o.type=='MESH')
    print('EXT_BLD',key,style,seed,'at',round(cx,1),round(cy,1),round(z,2),'verts',n,flush=True)
    return c

# template copies from existing scanned assets
TREE_TEMPL=[o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('Tree_')][:12]
ROCK_TEMPL=[o for o in bpy.data.objects if o.type=='MESH' and (o.name.startswith('Taihu_') or o.name.startswith('TierRockery_') or o.name.startswith('BankRockery_'))][:10]
SHRUB_TEMPL=[o for o in bpy.data.objects if o.type=='MESH' and (o.name.startswith('ShorePlant_') or o.name.startswith('TerraceEdgePlant_'))][:8]
def copy_asset(src,col,name,x,y,scale=1.0,rot=0.0,dz=0.0):
    if src is None: return None
    ob=bpy.data.objects.new(name,src.data); ob.location=(x,y,gz(x,y)+dz); ob.scale=src.scale*scale; ob.rotation_euler=(0,0,rot)
    col.objects.link(ob); return ob

def wall_line(col,name,p0,p1,height=2.7,thick=0.42,gap=None,base_z=None):
    x0,y0=p0; x1,y1=p1; L=math.hypot(x1-x0,y1-y0); n=max(1,int(math.ceil(L/5.0)))
    bm=bmesh.new()
    for i in range(n):
        t0=i/n; t1=(i+1)/n
        ax=x0+(x1-x0)*t0; ay=y0+(y1-y0)*t0; bx=x0+(x1-x0)*t1; by=y0+(y1-y0)*t1
        if gap and abs(((ax+bx)*0.5)-(gap[0]))<gap[1]: continue
        mx=(ax+bx)*0.5; my=(ay+by)*0.5; ang=math.atan2(by-ay,bx-ax); segL=math.hypot(bx-ax,by-ay)
        zbase=min(gz(ax,ay),gz(bx,by),gz(mx,my))-0.35
        ztop=max(gz(ax,ay),gz(bx,by),gz(mx,my))+height
        h=ztop-zbase
        _box(bm,mx,my,zbase+h*0.5,segL+0.04,thick,h,ang,0.03)
        _box(bm,mx,my,ztop+0.055,segL+0.06,thick+0.18,0.11,ang,0.025)
        # 墙帽筒瓦两道 + 脊
        for sy in (-1,1):
            a=(mx-math.sin(ang)*sy*(thick*0.33), my+math.cos(ang)*sy*(thick*0.33), ztop+0.135)
            b=((ax-math.sin(ang)*sy*(thick*0.33)), (ay+math.cos(ang)*sy*(thick*0.33)), ztop+0.135)
            c=((bx-math.sin(ang)*sy*(thick*0.33)), (by+math.cos(ang)*sy*(thick*0.33)), ztop+0.135)
            _ring_tube(bm,[Vector(b),Vector(c)],[0.062,0.062],sides=6)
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

def bamboo_grove(col,name,cx,cy,rx,ry,n,seed=1):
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
        bx=cx+math.cos(a)*rx*rad; by=cy+math.sin(a)*ry*rad; z0=gz(bx,by)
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

def veg_plots(col,name,cx,cy,rows=4,cols=6):
    bm=bmesh.new(); z=gz(cx,cy)+0.03
    for r in range(rows):
        for c in range(cols):
            x=cx+(c-(cols-1)/2)*0.85; y=cy+(r-(rows-1)/2)*0.72
            _box(bm,x,y,z,0.72,0.55,0.20,0,0.05)
            _cyl(bm,(x,y,z+0.10),(x,y+0.02,z+0.44),0.09,0.025,6)
    ob=finish(bm,col,name); print('EXT_PLOTS',name,rows*cols,'verts',len(ob.data.vertices),flush=True); return ob

def podium_foot(col,name,cx,cy,xmin,xmax,ymin,ymax,pad=0.35):
    # 只给建筑自身落一块贴地台基，不把整院铺死；台基从院内最低点落到最高点+1.6m，避免悬空假山式高台
    xa,xb=cx+xmin-pad,cx+xmax+pad; ya,yb=cy+ymin-pad,cy+ymax+pad
    pts=[(xa,ya),(xb,ya),(xa,yb),(xb,yb),((xa+xb)/2,(ya+yb)/2),((xa+xb)/2,ya),((xa+xb)/2,yb)]
    zs=[gz(x,y) for x,y in pts]; ztop=max(zs)+0.04; zmin=min(zs); depth=ztop-zmin+1.8
    mx=(xa+xb)/2; my=(ya+yb)/2
    bm=bmesh.new(); _box(bm,mx,my,ztop-depth*0.5,xb-xa,yb-ya,depth,0,0.07)
    _box(bm,mx,my,ztop+0.03,xb-xa+0.26,yb-ya+0.26,0.10,0,0.03)
    finish(bm,col,name); return ztop

def main():
    full=newcol('FullGarden')
    # ---------- 1. 潇湘馆 (left rear) ----------
    col=newcol('GD_Xiaoxiang',full)
    cx,cy_hall=-48.0,27.1
    z=podium_foot(col,'XX_HallBase',cx,cy_hall,-7.45,7.45,-10.4,6.4,0.4)
    gen_bld(col,'tingtang','jiangnan',41,cx,cy_hall,z,{'bays':3})
    wall_line(col,'XX_Wall_S',(-61,13),(-37,13),gap=(-48,3.0))
    wall_line(col,'XX_Wall_E',(-37,13),(-37,36))
    wall_line(col,'XX_Wall_N',(-37,36),(-61,36))
    wall_line(col,'XX_Wall_W',(-61,36),(-61,13))
    bamboo_grove(col,'XX_Bamboo_W',-58.8,24.0,1.25,8.4,42,21)
    bamboo_grove(col,'XX_Bamboo_E',-39.2,26.5,1.15,6.8,30,22)
    bamboo_grove(col,'XX_Bamboo_N',-48,33.9,4.2,1.1,20,23)
    for i in range(3):
        copy_asset(ROCK_TEMPL[i%len(ROCK_TEMPL)],col,f'XX_Rock_{i}',-52.6+3.4*i,14.8+0.25*(i%2),0.55+0.08*(i%2),0.4*i)
    for i in range(2):
        copy_asset(TREE_TEMPL[4+i],col,f'XX_Tree_{i}',-40.6+i*2.3,34.6,0.44,0.7*i)
    print('EXT_DONE_XIAOXIANG',round(time.time()-T0,1),flush=True)

    # ---------- 2. 怡红院 (right rear) ----------
    col=newcol('GD_Yihong',full)
    cx=48.0
    zmain=podium_foot(col,'YH_MainBase',cx,25.2,-10.45,10.45,-6.9,6.5,0.4)
    gen_bld(col,'tingtang','jiangnan',42,cx,25.2,zmain,{'bays':5})
    zw=podium_foot(col,'YH_WingBaseW',32.5,18.8,-3.3,3.3,-3.8,3.2,0.35)
    gen_bld(col,'ting4','jiangnan',43,32.5,18.8,zw,{},name='GB_YihongWingW')
    ze=podium_foot(col,'YH_WingBaseE',63.5,18.8,-3.3,3.3,-3.8,3.2,0.35)
    gen_bld(col,'ting4','jiangnan',44,63.5,18.8,ze,{},name='GB_YihongWingE')
    wall_line(col,'YH_Wall_S',(28,8),(68,8),gap=(48,3.2))
    wall_line(col,'YH_Wall_E',(68,8),(68,34))
    wall_line(col,'YH_Wall_N',(68,34),(28,34))
    wall_line(col,'YH_Wall_W',(28,34),(28,8))
    banana_clump(col,'YH_Bajiao_0',39.0,12.0,31,1.15); banana_clump(col,'YH_Bajiao_1',56.5,11.6,32,1.05); banana_clump(col,'YH_Bajiao_2',62.5,27.5,33,1.1)
    for i in range(4):
        copy_asset(TREE_TEMPL[1+i],col,f'YH_Tree_{i}',34.0+i*9.5,32.0+0.3*(i%2),0.42+0.03*(i%2),0.6*i)
    for i in range(3):
        copy_asset(ROCK_TEMPL[(i+3)%len(ROCK_TEMPL)],col,f'YH_Rock_{i}',36.8+11.2*i,14.7+0.4*(i%2),0.58,0.7*i)
    print('EXT_DONE_YIHONG',round(time.time()-T0,1),flush=True)

    # ---------- 3. 蘅芜苑 (right far) ----------
    col=newcol('GD_Hengwu',full)
    cx=47.0
    zh=podium_foot(col,'HW_HallBase',cx,45.9,-11.0,11.0,-10.4,6.4,0.4)
    gen_bld(col,'tingtang','jiangnan',45,cx,45.9,zh,{'bays':5})
    zc=podium_foot(col,'HW_CorrBase',cx,30.8,-12.3,12.3,-2.8,2.8,0.3)
    gen_bld(col,'lang','jiangnan',60,cx,30.8,zc,{},name='GB_HengwuCorr')
    wall_line(col,'HW_Wall_S',(30.5,34.5),(63.5,34.5),gap=(47,3.2))
    wall_line(col,'HW_Wall_E',(63.5,34.5),(63.5,52.5))
    wall_line(col,'HW_Wall_N',(63.5,52.5),(30.5,52.5))
    wall_line(col,'HW_Wall_W',(30.5,52.5),(30.5,34.5))
    for i in range(4):
        copy_asset(ROCK_TEMPL[(i+1)%len(ROCK_TEMPL)],col,f'HW_Rock_{i}',42.4+2.7*i,37.4+0.35*(i%2),0.58+0.10*(i%2),0.5*i)
    for i,(x,y) in enumerate([(32.8,39.5),(32.6,44.0),(32.9,48.6),(61.0,40.0),(61.2,45.0),(61.0,49.8)]):
        copy_asset(SHRUB_TEMPL[i%len(SHRUB_TEMPL)],col,f'HW_Shrub_{i}',x,y,0.80,0.7*i)
    print('EXT_DONE_HENGWU',round(time.time()-T0,1),flush=True)

    # ---------- 4. 稻香村 (left far) ----------
    col=newcol('GD_Daoxiang',full)
    cx=-48.0
    zm=podium_foot(col,'DX_MainBase',cx,47.0,-4.6,4.6,-2.8,2.8,0.35)
    gen_bld(col,'maowu','north_folk',46,cx,47.0,zm,{},name='GB_DaoxiangMain')
    zw=podium_foot(col,'DX_HutWBase',-55.5,42.5,-4.8,4.8,-3.2,3.2,0.3)
    gen_bld(col,'maowu','north_folk',47,-55.5,42.5,zw,{'rot':0.5},name='GB_DaoxiangHutW')
    ze=podium_foot(col,'DX_HutEBase',-40.5,43.0,-4.8,4.8,-3.2,3.2,0.3)
    gen_bld(col,'maowu','north_folk',48,-40.5,43.0,ze,{'rot':-0.45},name='GB_DaoxiangHutE')
    fence_rect(col,'DX_Fence',-67, -27, 32.5, 53.5)
    veg_plots(col,'DX_Plots_W',-54.5,34.7,3,5); veg_plots(col,'DX_Plots_E',-42.0,34.8,3,5)
    bamboo_grove(col,'DX_Bamboo',-62.0,47.0,2.0,3.6,20,77)
    for i in range(4):
        copy_asset(TREE_TEMPL[6+i],col,f'DX_Tree_{i}',-61.5+i*10.2,37.8+0.4*i,0.44,0.5*i)
    print('EXT_DONE_DAOXIANG',round(time.time()-T0,1),flush=True)

    # ---------- 5. 沁芳亭桥 (left water) ----------
    col=newcol('GD_Qinfang',full)
    cx,cy=-35.0,-31.8
    bm=bmesh.new(); _cyl(bm,(cx,cy,-1.2),(cx,cy,0.55),4.2,3.8,24); _cyl(bm,(cx,cy,0.55),(cx,cy,0.72),4.0,3.9,24)
    finish(bm,col,'QF_Island'); gen_bld(col,'ting4','jiangnan',49,cx,cy,0.72,{},name='GB_QinfangTing')
    bridge_water(col,'QF_Bridge',(-35,-26.6),(-35,-30.1),0.30,0.68,2.3)
    for i in range(4):
        copy_asset(ROCK_TEMPL[(i+2)%len(ROCK_TEMPL)],col,f'QF_Rock_{i}',cx+(-3.4 if i%2==0 else 3.4),cy+(-1.8+1.1*i),0.31,0.6*i)
    print('EXT_DONE_QINFANG',round(time.time()-T0,1),flush=True)

    # ---------- 6. 藕香榭 (right water) ----------
    col=newcol('GD_Ouxiang',full)
    cx,cy=35.0,-31.8
    bm=bmesh.new(); _cyl(bm,(cx,cy,-1.2),(cx,cy,0.62),6.8,6.4,24); _cyl(bm,(cx,cy,0.62),(cx,cy,0.78),6.6,6.5,24)
    finish(bm,col,'OX_Platform'); gen_bld(col,'xie','jiangnan',50,cx,cy,0.78,{},name='GB_OuxiangXie')
    bridge_water(col,'OX_Bridge',(35,-26.6),(35,-29.8),0.30,0.72,2.4)
    for i in range(4):
        copy_asset(ROCK_TEMPL[(i+4)%len(ROCK_TEMPL)],col,f'OX_Rock_{i}',cx+(-4.2 if i%2==0 else 4.2),cy+(-1.8+1.2*i),0.30,0.55*i+0.3)
    print('EXT_DONE_OUXIANG',round(time.time()-T0,1),flush=True)

    nnew=0
    for o in full.all_objects:
        if o.type=='MESH':
            o.data.materials.clear(); o.data.materials.append(clay); nnew+=1
    print('EXT_FULL_DONE objs',nnew,'t=%.1fs'%(time.time()-T0),flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/daguanyuan_full_white.blend')
    print('EXT_SAVED',ROOT+'/daguanyuan_full_white.blend',flush=True)

main()
