# -*- coding: utf-8 -*-
"""全园空间与内容补齐：正门-翠嶂-柳岸-游线、潇湘馆月洞门漏窗墙、怡红院绛芸轩内室、
园门/游廊/夹道/月台/石径/汀步/散水、稻香村生活小品、沁芳亭桥与藕香榭桥榭收口。
全盛期干净素模：不做旧、不残缺；所有网格归 ClayGrey。不渲染。"""
import bpy,bmesh,math,random,sys,time
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
ROOT='/home/user/Doubao/chats/38454122521460994/blender-daguanyuan'
JIUYE='/home/user/Doubao/chats/38454122521460994/tools/jiuye-yingzao'
WHITE='/home/user/Doubao/chats/38454122521460994/guofeng-blender-modeling/projects/daguanyuan/white_model'
sys.path.insert(0,JIUYE); sys.path.insert(0,WHITE)
from jiuye_yingzao import catalog
from sampson_rooftiles import _ring_tube
from garden_sites import SITES, P, RZ, C, rot2
T0=time.time(); clay=bpy.data.materials['ClayGrey']
ter=bpy.data.objects['Terrain_Main']; mw=ter.matrix_world
TBVH=BVHTree.FromPolygons([mw@v.co for v in ter.data.vertices],[tuple(p.vertices) for p in ter.data.polygons])
def gz(x,y):
    h=TBVH.ray_cast(Vector((x,y,60)),Vector((0,0,-1)),120); return h[0].z if h[0] else -0.45
def shore_y(x): return -14.9-0.0105*x*x
mainroot=bpy.data.collections.get('FullGarden') or bpy.context.scene.collection
def newcol(name,parent=None):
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
def finish(bm,col,name,loc=None,rot=0.0,elev=None):
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces)); me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(clay); ob=bpy.data.objects.new(name,me); col.objects.link(ob)
    if loc is not None: ob.location=(loc[0],loc[1],elev or 0.0); ob.rotation_euler=(0,0,rot)
    return ob
def add_bevel_ob(ob,width=0.02):
    pass

# ---------- reusable template copies ----------
TREE_T=[o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('Tree_')][:12]
ROCK_T=[o for o in bpy.data.objects if o.type=='MESH' and (o.name.startswith('Taihu_') or o.name.startswith('TierRockery_'))][:12]
SHRUB_T=[o for o in bpy.data.objects if o.type=='MESH' and (o.name.startswith('ShorePlant_') or o.name.startswith('TerraceEdgePlant_'))][:10]
def place_copy(src,col,name,x,y,scale=1.0,rot=0.0,base_z=None,zadd=0.0):
    if src is None: return None
    ob=bpy.data.objects.new(name,src.data); col.objects.link(ob); ob.scale=src.scale*scale; ob.rotation_euler=(0,0,rot); ob.location=(x,y,0)
    bpy.context.view_layer.update(); mw=ob.matrix_world; mn=min((mw@Vector(c)).z for c in ob.bound_box)
    tz=(gz(x,y) if base_z is None else base_z)+zadd; ob.location.z=tz-mn; return ob
def gen_bld(col,key,style,seed,cx,cy,z,over=None,name=None,rot=0.0,sub=True):
    c=newcol(name or f'GB_{key}_{seed}') if sub else col
    r=catalog.generate(key,style,seed=seed,lod=0,collection=c,**(over or {})); r.location=(cx,cy,z); r.rotation_euler=(0,0,rot)
    bpy.context.view_layer.update(); return c,r

# ---------- 1. entry gate, screen rockery, willows ----------
def place_main_gate(col):
    gx,gy,rot=-61.4,-12.6,math.pi/2
    sub=newcol('Entry_MainGate',col); r=catalog.generate('menwu','ming',seed=71,lod=0,collection=sub,bays=3,bay_w=2.85,jia_len=1.2)
    bpy.context.view_layer.update(); xs=[];ys=[];zs=[]
    for o in sub.all_objects:
        if o.type=='MESH':
            for c in o.bound_box:
                w=o.matrix_world@Vector(c); xs.append(w.x); ys.append(w.y); zs.append(w.z)
    mnx,mxx,mny,mxy=min(xs),max(xs),min(ys),max(ys); lcx=(mnx+mxx)/2; lcy=(mny+mxy)/2
    c=math.cos(rot); s=math.sin(rot); pts=[]
    for lx,ly in [(mnx,mny),(mxx,mny),(mnx,mxy),(mxx,mxy)]:
        wx=gx+lx*c-ly*s; wy=gy+lx*s+ly*c; pts.append((wx,wy))
    zvals=[gz(x,y) for x,y in pts]; ztop=max(zvals)+0.05; zmin=min(zvals); depth=ztop-zmin+1.8
    mx=gx+lcx*c-lcy*s; my=gy+lcx*s+lcy*c
    bm=bmesh.new(); _boxb(bm,mx,my,ztop-depth*0.5,mxx-mnx+1.2,mxy-mny+1.2,depth,rot,0.07); _boxb(bm,mx,my,ztop+0.03,mxx-mnx+1.45,mxy-mny+1.45,0.11,rot,0.04)
    finish(bm,col,'Entry_GatePodium'); r.location=(gx,gy,ztop); r.rotation_euler=(0,0,rot)
    # 侧翼粉墙与门屋相接（世界坐标沿 y 方向）
    y_n=mxy+lcy+0.4; y_s=mny+lcy-0.4; wx=mx-0.2
    wall_nodes=[((wx,y_s), (wx,-23.5)), ((wx,y_n),(wx,0.8))]
    bm=bmesh.new()
    for p0,p1 in wall_nodes:
        ax,ay=p0; bx,by=p1; L=math.hypot(bx-ax,by-ay); ang=math.atan2(by-ay,bx-ax); n=max(1,int(math.ceil(L/4.2)))
        for i in range(n):
            t0=i/n; t1=(i+1)/n; x0=ax+(bx-ax)*t0; y0=ay+(by-ay)*t0; x1=ax+(bx-ax)*t1; y1=ay+(by-ay)*t1
            mx2=(x0+x1)/2; my2=(y0+y1)/2; segL=math.hypot(x1-x0,y1-y0); zb=min(gz(x0,y0),gz(x1,y1))-0.35; zt=max(gz(x0,y0),gz(x1,y1))+2.75; h=zt-zb
            _boxb(bm,mx2,my2,zb+h*0.5,segL+0.03,0.42,h,ang,0.03); _boxb(bm,mx2,my2,zt+0.05,segL+0.05,0.60,0.11,ang,0.025)
            _ring_tube(bm,[Vector((mx2,my2,zt+0.20)),Vector((mx2+math.cos(ang)*0.01,my2+math.sin(ang)*0.01,zt+0.20))],[0.07,0.07],sides=6)
    finish(bm,col,'Entry_FlankWalls')
    print('SP_MAIN_GATE',round(mx,1),round(my,1),'ztop',round(ztop,2),flush=True)
    return (mx,y_s),(mx,y_n)

def build_cuizhang(col,cx=-54.4,cy=-11.4):
    rng=random.Random(77); zb=gz(cx,cy)
    # 主峰、次峰、配峰分三层叠成屏嶂，不用单一巨石充数
    layout=[(0.0,0.0,1.28,0.0),( -2.2,0.9,0.98,1.3),(2.25,0.7,1.02,2.6),(-1.0,1.3,0.92,0.6),(1.1,1.4,0.88,3.1),(0.3,-0.4,0.68,2.0),(-2.9,-0.4,0.55,1.6),(2.8,-0.3,0.52,3.7)]
    for i,(dx,dy,sc,rt) in enumerate(layout):
        src=ROCK_T[(i+2)%len(ROCK_T)]; zadd=0.0
        if i in (3,4): zadd=1.65
        if i==5: zadd=0.65
        place_copy(src,col,f'CZ_Rock_{i}',cx+dx,cy+dy,sc,rt,base_z=zb,zadd=zadd)
    for i,(dx,dy) in enumerate([(-3.2,-0.6),(3.0,-0.8),(0.0,2.0)]):
        place_copy(SHRUB_T[i%len(SHRUB_T)],col,f'CZ_Shrub_{i}',cx+dx,cy+dy,0.9,0.7*i,base_z=zb)
    # 嶂后挡一丛竹，令视线绕行
    bm=bmesh.new(); rng=random.Random(78)
    for bi in range(11):
        bx=cx+rng.uniform(-4.2,4.2); by=cy+rng.uniform(1.2,3.2); bz=gz(bx,by); hh=rng.uniform(3.8,5.6); pts=[]
        for q in range(7):
            t=q/6; pts.append(Vector((bx+math.sin(t*2.2+bi)*0.22,by+math.cos(t*1.7+bi)*0.12,bz-0.1+t*hh)))
        _ring_tube(bm,pts,[0.060,0.058,0.052,0.048,0.042,0.036,0.028],sides=6)
        for q in range(2,7):
            p=pts[q]
            for lf in range(3):
                a=2*math.pi*lf/3+bi+q*0.8; d=Vector((math.cos(a),math.sin(a),rng.uniform(-.15,.35))).normalized(); side=d.cross(Vector((0,0,1))).normalized(); L=rng.uniform(.55,.9); W=rng.uniform(.055,.085)
                v=[bm.verts.new(p),bm.verts.new(p+d*L*.5+side*W),bm.verts.new(p+d*L),bm.verts.new(p+d*L*.5-side*W)]
                bm.faces.new((v[0],v[1],v[2],v[3]))
    finish(bm,col,'CZ_BambooBehind')
    print('SP_CUIZHANG',round(cx,1),round(cy,1),'z',round(zb,2),flush=True)

def build_willow(col,name,x,y,h=8.5,seed=1):
    rng=random.Random(seed); z0=gz(x,y); bm=bmesh.new()
    lean=Vector((rng.uniform(-.5,.5),rng.uniform(-.35,.35),0))
    trunk=[Vector((x,y,z0-0.15)),Vector((x+lean.x*.25,y+lean.y*.25,z0+h*.35)),Vector((x+lean.x*.65,y+lean.y*.65,z0+h*.68)),Vector((x+lean.x,y+lean.y,z0+h*.9))]
    _ring_tube(bm,trunk,[0.32,0.24,0.16,0.08],sides=10)
    # 主枝向外舒展
    branch_ends=[]
    for bi in range(6):
        az=2*math.pi*bi/6+rng.uniform(-.25,.25); reach=rng.uniform(2.2,3.3); up=rng.uniform(.45,.95)
        base=trunk[2+rng.randint(0,1)]
        e=base+Vector((math.cos(az)*reach,math.sin(az)*reach,h*0.16+rng.uniform(-.4,.5)))
        mid=base.lerp(e,0.55)+Vector((0,0,0.35)); _ring_tube(bm,[base,mid,e],[0.085,0.055,0.035],sides=7)
        branch_ends.append((e,az))
    # 垂丝细枝 + 窄叶
    for e,az in branch_ends:
        for ti in range(5):
            ox=rng.uniform(-1.0,1.0); oy=rng.uniform(-1.0,1.0); start=e+Vector((ox*0.7,oy*0.7,-rng.uniform(0,.3)))
            drop=rng.uniform(2.0,3.4); sway=rng.uniform(-.35,.35)
            pts=[start,start+Vector((sway*.35,sway*.25,-drop*.4)),start+Vector((sway*.8,sway*.5,-drop*.78)),start+Vector((sway,sway*.55,-drop))]
            _ring_tube(bm,pts,[0.022,0.016,0.010,0.006],sides=5)
            for k in range(8):
                t=.20+.78*k/7; p=start+Vector((sway*t,sway*.6*t,-drop*t*t*.95))
                for s in (-1,1):
                    d=Vector((rng.uniform(-.7,.7)+s*.35,rng.uniform(-.7,.7),rng.uniform(-1.0,-.35))).normalized(); L=rng.uniform(.16,.28); W=rng.uniform(.020,.032)
                    side=d.cross(Vector((0,0,1))); 
                    if side.length<.1: side=Vector((1,0,0))
                    side.normalize(); up=side.cross(d).normalized(); rows=[]
                    for q in range(3):
                        tt=q/2.0; pos=p+d*L*tt; hw=W*.5*math.sin(math.pi*min(1,.15+.8*tt))**.7
                        rows.append([bm.verts.new(pos-side*hw),bm.verts.new(pos+up*.005),bm.verts.new(pos+side*hw)])
                    for q in range(2):
                        a,b=rows[q],rows[q+1]; bm.faces.new((a[0],a[1],b[1],b[0])); bm.faces.new((a[1],a[2],b[2],b[1]))
    return finish(bm,col,name)

def build_willow_bank(col):
    xs=[-48,-40,-28,-22,24,42,50]
    for i,x in enumerate(xs):
        y=shore_y(x)+3.9
        build_willow(col,f'Shore_Willow_{i}',x,y,h=7.6+0.45*((i*3)%4),seed=110+i)
        for j in range(3):
            px=x+(j-1)*1.35; py=y-0.7-0.3*j
            place_copy(ROCK_T[(i+j)%len(ROCK_T)],col,f'Shore_WillowRock_{i}_{j}',px,py,0.42+0.08*(j%2),0.8*j+i,base_z=gz(px,py))
        for j in range(2):
            px=x+(-1)**j*1.8; py=y+0.4+0.5*j
            place_copy(SHRUB_T[(i+j)%len(SHRUB_T)],col,f'Shore_WillowGrass_{i}_{j}',px,py,0.8,0.6*j,base_z=gz(px,py))
    print('SP_WILLOWS',len(xs),flush=True)

# ---------- 2. moon gate & leak-window wall for Xiaoxiang ----------
def _wall_panel(col,site,name,lx0,lx1,ly,kind):
    s=SITES[site]; rot=RZ(site); midx=(lx0+lx1)/2; mx,my=P(site,midx,ly); w=lx1-lx0
    p0=P(site,lx0,ly); p1=P(site,lx1,ly); g0=gz(*p0); g1=gz(*p1); gc=gz(mx,my); gmin=min(g0,g1,gc); zbase=gmin-0.35; ztop=max(g0,g1,gc)+2.90; H=ztop-zbase; zmid=(zbase+ztop)/2; thick=0.44
    hole_zc = (gc + (1.48 if kind=='moon' else 1.55)) - zmid; R=1.12 if kind=='moon' else 0.86
    # wall blank in local object coords centered at (0,0,zmid)
    bm=bmesh.new(); _boxb(bm,0,0,0,w,thick,H); ob=finish(bm,col,name+'_Wall',loc=(mx,my),rot=rot,elev=zmid)
    if kind in ('moon','window'):
        cm=bmesh.new(); bmesh.ops.create_cone(cm,cap_ends=True,cap_tris=False,segments=32,radius1=R,radius2=R,depth=thick*3.0)
        bmesh.ops.rotate(cm,cent=(0,0,0),matrix=Matrix.Rotation(math.pi/2,3,'X'),verts=cm.verts)
        cme=bpy.data.meshes.new('cut'); cm.to_mesh(cme); cm.free(); cut=bpy.data.objects.new('cut',cme); bpy.context.scene.collection.objects.link(cut); cut.location=(mx,my,0)
        # cutter is in world coords: place relative to wall object through local coords
        cut.matrix_world=Matrix.Translation((mx,my,zmid))@Matrix.Rotation(rot,4,'Z')@Matrix.Translation((0,0,hole_zc))
        bpy.context.view_layer.update()
        bpy.context.view_layer.objects.active=ob; ob.select_set(True)
        md=ob.modifiers.new('hole','BOOLEAN'); md.operation='DIFFERENCE'; md.solver='EXACT'; md.object=cut
        try: bpy.ops.object.modifier_apply(modifier=md.name)
        except Exception as e: print('SP_BOOL_WARN',name,e,flush=True)
        bpy.data.objects.remove(cut,do_unlink=True)
    # decorations in local frame: plinth, cap, rings, lattice
    db=bmesh.new()
    _boxb(db,0,0,-H*0.5+0.18,w+0.03,thick+0.14,0.36,0,0.025)
    _boxb(db,0,0,H*0.5+0.05,w+0.04,thick+0.18,0.10,0,0.02)
    for sy in (-1,1):
        _ring_tube(db,[Vector((-w/2, sy*(thick*0.33),H/2+0.125)),Vector((w/2, sy*(thick*0.33),H/2+0.125))],[0.06,0.06],sides=6)
    _ring_tube(db,[Vector((-w/2,0,H/2+0.18)),Vector((w/2,0,H/2+0.18))],[0.072,0.072],sides=6)
    if kind in ('moon','window'):
        # 石券脸：24 块券石环绕洞口
        n=26 if kind=='moon' else 20
        for i in range(n):
            a=math.pi*2*i/n; a2=math.pi*2*(i+1)/n; am=(a+a2)*.5
            rr=R+0.105; cx=math.cos(am)*rr; cz=hole_zc+math.sin(am)*rr
            arc=2*math.pi*(R+0.105)/n*0.92
            mat=Matrix.Translation((cx,0,cz))@Matrix.Rotation(-am+math.pi/2,4,'Y')
            _boxm(db,(0,0,0),(arc,thick+0.10,0.20),mat,0.015)
        if kind=='moon':
            _boxb(db,0,0,-H*0.5+0.22,w+0.18,thick+0.32,0.18,0,0.02)
            # 两扇向内敞开的棂格门扇
            for sgn in (-1,1):
                hx=sgn*(R-0.02); hy=0.10; pw=R-0.05
                bottom=(gc-zmid)+0.10
                hinge=Vector((hx,hy,bottom)); ang=(-1 if sgn>0 else 1)*math.radians(72)
                Rm=Matrix.Rotation(ang,4,'Z')
                def gp(u,v=0.0,w=0.0): return hinge+Rm@Vector((-sgn*u,v,w))
                # 门框与棂格
                for ww,hh in [(0.05,0.12),(2.10,0.12)]:
                    _boxm(db,gp(pw/2,0,ww),(pw,0.055,hh),Rm,0.008)
                for uu in (0.05,pw*0.5,pw-0.05):
                    _boxm(db,gp(uu,0,1.05),(0.06,0.06,2.06),Rm,0.008)
                for ww in (0.68,1.42):
                    _boxm(db,gp(pw/2,0,ww),(pw-0.04,0.045,0.055),Rm,0.006)
                for cu in (pw*0.27,pw*0.73):
                    for cw in (0.36,0.98,1.78):
                        _boxm(db,gp(cu,0,cw),(0.22,0.035,0.48),Rm,0.006)
        else:
            # 漏窗棂格：冰裂/步步锦简化几何，双面可见
            for xx in (-0.44,0.0,0.44):
                _boxb(db,xx,0,hole_zc,0.055,0.10,R*1.92,0,0.008)
            for zz in (-0.42,0.0,0.42):
                _boxb(db,0,0,hole_zc+zz,R*1.92,0.10,0.055,0,0.008)
            for j in range(8):
                a=math.pi*2*j/8; rr=R*0.48; mat=Matrix.Translation((math.cos(a)*rr,0,hole_zc+math.sin(a)*rr))@Matrix.Rotation(-a+math.pi/2,4,'Y')
                _boxm(db,(0,0,0),(0.26,0.09,0.05),mat)
    finish(db,col,name+'_Trim',loc=(mx,my),rot=rot,elev=zmid)

def build_xiaoxiang_moonwall(col):
    site='xiaoxiang'; ly=-11.5
    panels=[(-12.0,-8.1,'wall'),(-8.1,-5.1,'window'),(-5.1,-1.9,'wall'),(-1.9,1.9,'moon'),(1.9,5.1,'wall'),(5.1,8.1,'window'),(8.1,12.0,'wall')]
    for i,(a,b,k) in enumerate(panels): _wall_panel(col,site,f'XX_South_{i}_{k}',a,b,ly,k)
    print('SP_MOONGATE built',flush=True)

# ---------- 3. garden gates + rustic gate ----------
def build_garden_gate(col,name,site,lx,ly,width=3.0,rustic=False,extra_rot=0.0):
    gx,gy=P(site,lx,ly); rot=RZ(site)+extra_rot; base=gz(gx,gy)
    ztop=2.85 if rustic else 3.25
    bm=bmesh.new()
    if not rustic:
        for sx in (-1,1):
            px=sx*(width/2+0.28)
            _boxb(bm,px,0,1.12,0.44,0.58,2.25,0,0.03)
            _boxb(bm,px,0,2.32,0.56,0.70,0.13,0,0.025)
            _boxb(bm,px,0,0.22,0.62,0.82,0.44,0,0.03)
            _boxb(bm,px,0,2.83,0.36,0.46,0.22,0,0.02)
        _boxb(bm,0,0,2.68,width+1.35,0.44,0.22,0,0.025)
        _boxb(bm,0,0,2.48,width+0.85,0.34,0.16,0,0.02)
        _boxb(bm,0,0,0.09,width,0.62,0.18,0,0.02)
        # 两坡小瓦顶
        for sy in (-1,1):
            mat=Matrix.Translation((0,sy*0.39,2.92))@Matrix.Rotation(sy*math.radians(-24),4,'X')
            _boxm(bm,(0,0,0),(width+1.8,0.95,0.11),mat)
            for k in range(7):
                xx=-width/2-0.65+(width+1.3)*k/6
                mat2=Matrix.Translation((xx,sy*0.39,2.985))@Matrix.Rotation(sy*math.radians(-24),4,'X')
                _boxm(bm,(0,0,0),(0.065,0.96,0.065),mat2)
        _ring_tube(bm,[Vector((-width/2-0.95,0,3.20)),Vector((width/2+0.95,0,3.20))],[0.075,0.075],sides=6)
        # 门扇向院内（+y）敞开
        for sgn in (-1,1):
            hinge=Vector((sgn*(width/2-0.02),0.12,0.18)); ang=(-1 if sgn>0 else 1)*math.radians(68)
            Rm=Matrix.Rotation(ang,4,'Z'); pw=width/2-0.06
            def gp(u,v=0.0,w=0.0): return hinge+Rm@Vector((-sgn*u,v,w))
            for zz in (0.05,2.10): _boxm(bm,gp(pw/2,0,zz),(pw,0.055,0.12),Rm,0.008)
            for uu in (0.05,pw-0.05): _boxm(bm,gp(uu,0,1.08),(0.075,0.075,2.15),Rm,0.008)
            for uu in (pw*0.34,pw*0.67): _boxm(bm,gp(uu,0,1.08),(0.05,0.06,2.02),Rm,0.006)
            for zz in (0.55,1.15,1.75): _boxm(bm,gp(pw/2,0,zz),(pw-0.10,0.04,0.05),Rm,0.005)
    else:
        for sx in (-1,1):
            px=sx*(width/2+0.16)
            _cyl(bm,(px,0,-0.15),(px,0,2.30),0.11,0.09,8); _boxb(bm,px,0,2.24,0.28,0.28,0.08,0,0.02)
        _boxb(bm,0,0,2.32,width+0.94,0.15,0.13,0,0.02); _boxb(bm,0,0,2.12,width+0.45,0.13,0.10,0,0.02)
        # 茅草两坡顶
        for sy in (-1,1):
            mat=Matrix.Translation((0,sy*0.35,2.50))@Matrix.Rotation(sy*math.radians(-27),4,'X'); _boxm(bm,(0,0,0),(width+1.25,0.9,0.14),mat,0.03)
        _ring_tube(bm,[Vector((-width/2-0.65,0,2.76)),Vector((width/2+0.65,0,2.76))],[0.085,0.085],sides=6)
        for sgn in (-1,1):
            for k in range(5):
                xx=sgn*(0.25+k*0.24); _cyl(bm,(xx,0.10,0.12),(xx+sgn*0.15,0.6,1.72),0.028,0.022,6)
    finish(bm,col,name,loc=(gx,gy),rot=rot,elev=base)
    # 院外三级石阶
    sb=bmesh.new(); c=math.cos(rot); s=math.sin(rot)
    for k in range(3):
        ly2=-0.45-k*0.34; zz=base-0.02-k*0.15
        wx=gx+(-ly2)*s; wy=gy+ly2*c
        mat=Matrix.Translation((0,0,0)); _boxm(sb,(wx,wy,zz+0.08),(width+0.5,0.38,0.16),Matrix.Translation((0,0,0))@Matrix.Rotation(rot,4,'Z'),0.015)
    finish(sb,col,name+'_Steps')
    print('SP_GATE',name,round(gx,1),round(gy,1),flush=True)

# ---------- 4. willows etc printed above ----------

# ---------- 5. Yihong interior: Jiangyunxuan ----------
def cloth_panel(bm,p0,p1,z0,z1,folds,amp,ny=12,nz=6):
    p0=Vector(p0); p1=Vector(p1); rows=[]
    for j in range(nz+1):
        t=j/nz; z=z0+(z1-z0)*t; row=[]
        for i in range(ny+1):
            s=i/ny; p=p0.lerp(p1,s); off=math.sin(s*math.pi*folds)*amp*(0.35+0.65*math.sin(math.pi*t)); row.append(bm.verts.new((p.x,p.y+off,z)))
        rows.append(row)
    for j in range(nz):
        for i in range(ny):
            bm.faces.new((rows[j][i],rows[j][i+1],rows[j+1][i+1],rows[j+1][i]))

def lattice_front(bm,cx,cy,z0,w,h,ny=4,nz=4,bar=0.035,depth=0.05):
    _boxb(bm,cx,cy,z0+h*0.5,w+depth,depth,depth,0,0.005)
    for zz in (z0+depth,z0+h-depth): _boxb(bm,cx,cy,zz,w,depth,bar,0,0.005)
    for i in range(ny+1):
        xx=cx-w/2+w*i/ny; _boxb(bm,xx,cy,z0+h*0.5,bar,depth,h,0,0.005)
    for j in range(1,nz):
        zz=z0+h*j/nz; _boxb(bm,cx,cy,zz,w,depth*0.8,bar*0.8,0,0.004)

def build_yh_interior(col):
    site='yihong'; rot=RZ(site); hx,hy=P(site,0,3.2)
    plat=bpy.data.objects.get('厅堂_jiangnan_42_Platform')
    floor=max((plat.matrix_world@Vector(c)).z for c in plat.bound_box)+0.005
    def out(bm,name): return finish(bm,col,name,loc=(hx,hy),rot=rot,elev=floor)
    # 地毯
    bm=bmesh.new(); _boxb(bm,0.05,0.95,0.012,4.8,3.25,0.024,0,0.006)
    for sx in (-1,1):
        _boxb(bm,0.05+sx*2.28,0.95,0.028,0.10,3.08,0.012,0,0.004); _boxb(bm,0.05+sx*1.95,0.95,0.026,0.05,2.78,0.010,0,0.003)
        for k in range(7): _boxb(bm,0.05+sx*2.12,0.95-1.3+k*0.43,0.03,0.16,0.16,0.012,math.pi/4,0.003)
    for sy in (-1,1):
        _boxb(bm,0.05,0.95+sy*1.50,0.028,4.50,0.10,0.012,0,0.004); _boxb(bm,0.05,0.95+sy*1.27,0.026,4.2,0.05,0.010,0,0.003)
    out(bm,'YH_Interior_Rug')
    # 拔步床
    bm=bmesh.new(); bx,by=-4.15,3.55
    _boxb(bm,bx,by,0.10,3.30,2.55,0.20,0,0.04); _boxb(bm,bx,by,0.39,2.95,2.20,0.42,0,0.05)
    _boxb(bm,bx,by-0.05,0.585,2.72,1.98,0.16,0,0.04)
    for sx in (-1,1):
        for sy in (-1,1): _boxb(bm,bx+sx*1.425,by+sy*1.045,1.36,0.115,0.115,2.22,0,0.015)
        _boxb(bm,bx+sx*1.425,by,2.40,0.10,2.20,0.11,0,0.012); _boxb(bm,bx+sx*1.425,by+0.2,0.76,0.08,1.65,0.08,0,0.01)
        for k in range(4):
            _boxb(bm,bx+sx*1.425,by-0.6+k*0.4,1.10,0.055,0.055,0.62,0,0.01)
    for sy in (-1,1): _boxb(bm,bx,by+sy*1.045,2.40,2.86,0.10,0.11,0,0.012)
    # 床围棂格
    for i in range(8):
        xx=bx-1.22+i*0.35; _boxb(bm,xx,by+1.005,1.18,0.055,0.045,0.78,0,0.008)
    for zz in (0.86,1.56): _boxb(bm,bx,by+1.005,zz,2.68,0.05,0.06,0,0.008)
    # 枕、被
    for k in (-1,1): _boxb(bm,bx+k*0.62,by+0.62,0.73,0.58,0.34,0.14,0.04*k,0.05)
    _boxb(bm,bx,by-0.20,0.69,2.35,1.35,0.09,0,0.06)
    # 床帐
    cloth_panel(bm,(bx+1.15,by-0.95,1.0),(bx+1.15,by+0.98,1.0),0.62,2.34,4,0.045,16,8)
    cloth_panel(bm,(bx-1.15,by+0.98,1.0),(bx+1.15,by+0.98,1.0),0.62,2.34,5,0.042,18,7)
    cloth_panel(bm,(bx-0.92,by-0.96,1.0),(bx-0.30,by-0.96,1.0),0.62,2.30,2,0.035,7,6)
    out(bm,'YH_Interior_Bed')
    # 书案与椅子
    bm=bmesh.new(); dx,dy=3.70,3.30
    _boxb(bm,dx,dy,0.84,1.95,0.80,0.08,0,0.02); _boxb(bm,dx,dy,0.69,1.70,0.55,0.10,0,0.015)
    for sx in (-1,1):
        for sy in (-1,1): _boxb(bm,dx+sx*0.82,dy+sy*0.31,0.38,0.10,0.10,0.76,0,0.02)
    _boxb(bm,dx,dy+0.02,0.44,1.55,0.06,0.14,0,0.01)
    for k in range(3):
        mat=Matrix.Translation((dx-0.55+k*0.55,dy-0.25,0.72))@Matrix.Rotation(k*.45,4,'Z'); _boxm(bm,(0,0,0),(0.42,0.30,0.055),mat,0.012)
    # 展开卷轴与卷轴头、砚台笔筒
    _boxb(bm,dx-0.25,dy+0.02,0.892,1.02,0.36,0.015,0.02,0.004)
    for sx in (-1,1): _cyl(bm,(dx-0.25+sx*0.52,dy-0.13,0.90),(dx-0.25+sx*0.52,dy+0.17,0.90),0.035,0.035,10)
    _boxb(bm,dx+0.55,dy+0.12,0.89,0.26,0.18,0.04,0.06,0.02)
    _cyl(bm,(dx+0.72,dy+0.10,0.88),(dx+0.72,dy+0.10,1.08),0.065,0.06,12)
    for k in range(4):
        aa=k*1.1; _cyl(bm,(dx+0.72+math.cos(aa)*0.02,dy+0.10+math.sin(aa)*0.02,0.98),(dx+0.72+math.cos(aa)*0.12,dy+0.10+math.sin(aa)*0.12,1.27),0.012,0.006,6)
    # 镜子与镜架
    _boxb(bm,dx-0.45,dy+0.24,1.13,0.48,0.05,0.42,0,0.025); _cyl(bm,(dx-0.45,dy+0.21,1.13),(dx-0.45,dy+0.25,1.13),0.17,0.17,24)
    # 椅子
    cx0,cy0=dx,dy-0.95
    _boxb(bm,cx0,cy0,0.47,0.66,0.60,0.07,0,0.03); _boxb(bm,cx0,cy0+0.27,0.96,0.66,0.07,0.90,0,0.025)
    _boxb(bm,cx0,cy0+0.29,1.17,0.50,0.035,0.52,0,0.02)
    for sx in (-1,1):
        _boxb(bm,cx0+sx*0.29,cy0+0.02,0.24,0.07,0.52,0.48,0,0.02); _boxb(bm,cx0+sx*0.34,cy0,0.70,0.07,0.66,0.07,0,0.015)
        _boxb(bm,cx0+sx*0.29,cy0+0.30,1.48,0.10,0.10,0.14,0,0.025)
    out(bm,'YH_Interior_DeskChair')
    # 圆桌与绣墩
    bm=bmesh.new(); tx,ty=3.80,0.65
    _cyl(bm,(tx,ty,0.76),(tx,ty,0.84),0.68,0.68,32); _cyl(bm,(tx,ty,0.58),(tx,ty,0.76),0.15,0.44,24); _cyl(bm,(tx,ty,0.07),(tx,ty,0.30),0.40,0.24,16)
    for i in range(4):
        a=math.pi/4+i*math.pi/2; sx=tx+math.cos(a)*1.02; sy=ty+math.sin(a)*1.02
        _cyl(bm,(sx,sy,0.06),(sx,sy,0.44),0.22,0.26,18); _cyl(bm,(sx,sy,0.44),(sx,sy,0.50),0.24,0.25,18)
    # 茶具
    _cyl(bm,(tx-0.15,ty-0.08,0.84),(tx-0.15,ty-0.08,0.97),0.17,0.11,16)
    _cyl(bm,(tx+0.18,ty+0.15,0.84),(tx+0.18,ty+0.15,0.90),0.055,0.048,12)
    _cyl(bm,(tx+0.31,ty-0.12,0.84),(tx+0.31,ty-0.12,0.90),0.055,0.048,12)
    out(bm,'YH_Interior_TableStools')
    # 三扇屏风
    bm=bmesh.new(); sx0,sy0=0.0,3.82
    for k in (-1,0,1):
        ang=k*math.radians(22); cx=sx0+k*0.66*math.cos(ang); cy=sy0+k*0.66*math.sin(ang)
        M=Matrix.Translation((cx,cy,0))@Matrix.Rotation(math.radians(90)-ang,4,'Z')
        for zz in (0.08,2.18): _boxm(bm,(0,0,zz),(0.66,0.055,0.10),M,0.012)
        for xx in (-0.31,0.31): _boxm(bm,(xx,0,1.13),(0.06,0.065,2.12),M,0.01)
        _boxm(bm,(0,0,0.62),(0.56,0.035,0.86),M,0.012)
        _boxm(bm,(0,0,1.76),(0.56,0.03,0.70),M,0.006)
        for i in range(4): _boxm(bm,(-0.20+i*0.13,0,1.76),(0.025,0.045,0.66),M,0.004)
        for zz in (1.50,1.86): _boxm(bm,(0,0,zz),(0.55,0.04,0.025),M,0.004)
    out(bm,'YH_Interior_Screen')
    # 多宝格与器物
    bm=bmesh.new(); gx0,gy0=0.25,4.88; gw=3.3; gh=2.62; gd=0.36
    for sx in (-1,1): _boxb(bm,gx0+sx*gw/2,gy0,gh/2,0.09,gd,gh,0,0.012)
    for zz in (0.05,0.72,1.30,1.92,gh-0.05): _boxb(bm,gx0,gy0,zz,gw+0.10,gd+0.06,0.075,0,0.012)
    for xx in (gx0-gw*0.25,gx0+gw*0.08,gx0+gw*0.33):
        _boxb(bm,xx,gy0,1.0,0.065,gd,1.20,0,0.008)
    _boxb(bm,gx0+gw*0.08,gy0,1.65,0.065,gd,0.86,0,0.008)
    _boxb(bm,gx0-gw*0.26,gy0,2.28,0.065,gd,0.42,0,0.008)
    # 瓷器与书函
    _cyl(bm,(gx0-0.9,gy0,1.33),(gx0-0.9,gy0,1.56),0.11,0.06,14); _cyl(bm,(gx0-0.9,gy0,1.33),(gx0-0.9,gy0,1.72),0.10,0.08,14)
    _cyl(bm,(gx0-0.38,gy0,1.33),(gx0-0.38,gy0,1.58),0.09,0.14,14); _cyl(bm,(gx0-0.38,gy0,1.58),(gx0-0.38,gy0,1.66),0.14,0.08,14)
    for k in range(5): _boxb(bm,gx0+0.72,gy0,0.90+k*0.09,0.50,0.22,0.07,k*0.02,0.008)
    for k in range(4): _boxb(bm,gx0+0.65,gy0,2.12+k*0.09,0.36,0.22,0.065,-k*.025,0.008)
    _cyl(bm,(gx0+0.05,gy0,1.95),(gx0+0.05,gy0,2.22),0.06,0.10,14)
    out(bm,'YH_Interior_CurioShelf')
    # 方角柜
    bm=bmesh.new(); wx,wy=-5.15,0.65
    _boxb(bm,wx,wy,1.18,0.68,1.75,2.30,0,0.04); _boxb(bm,wx,wy,0.14,0.78,1.86,0.26,0,0.035); _boxb(bm,wx,wy,2.38,0.82,1.86,0.16,0,0.035)
    for sy in (-1,1):
        _boxb(bm,wx+0.355,wy+sy*0.41,1.20,0.055,0.75,1.80,0,0.018)
        _boxb(bm,wx+0.395,wy+sy*0.10,1.20,0.05,0.04,0.42,0,0.012)
        lattice_front(bm,wx+0.40,wy+sy*0.42,1.55,0.62,0.48,3,2,0.03,0.035)
    out(bm,'YH_Interior_Wardrobe')
    # 门帘
    bm=bmesh.new(); _cyl(bm,(-2.1,-5.45,3.12),(2.1,-5.45,3.12),0.045,0.045,10)
    cloth_panel(bm,(-2.0,-5.40,1.1),(-0.55,-5.40,1.1),0.06,3.06,3,0.10,14,10)
    cloth_panel(bm,(0.55,-5.40,1.1),(2.0,-5.40,1.1),0.06,3.06,3,0.10,14,10)
    cloth_panel(bm,(-2.0,-5.38,3.10),(2.0,-5.38,3.10),2.76,3.08,7,0.045,20,3)
    for sgn in (-1,1):
        _boxm(bm,(sgn*1.45,-5.35,1.72),(0.08,0.12,0.34),Matrix.Translation((0,0,0)))
    out(bm,'YH_Interior_Curtains')
    # 三盏宫灯
    bm=bmesh.new()
    for lx,ly in [(-2.9,1.0),(3.2,0.8),(0.2,-1.5)]:
        _cyl(bm,(lx,ly,2.96),(lx,ly,3.55),0.025,0.025,6)
        _cyl(bm,(lx,ly,2.92),(lx,ly,2.98),0.34,0.32,6); _cyl(bm,(lx,ly,2.42),(lx,ly,2.48),0.32,0.34,6)
        for i in range(6):
            a=math.pi*2*i/6; px=lx+math.cos(a)*0.29; py=ly+math.sin(a)*0.29
            _cyl(bm,(px,py,2.48),(px,py,2.92),0.022,0.022,6)
            a2=a+math.pi/6; _boxm(bm,(lx,ly,(2.48+2.92)/2),(0.015,0.015,0.0),Matrix.Translation((0,0,0)))
        _cyl(bm,(lx,ly,2.24),(lx,ly,2.42),0.03,0.06,8); _cyl(bm,(lx,ly,2.08),(lx,ly,2.24),0.035,0.025,6)
        for j in range(3): _cyl(bm,(lx-0.04+j*0.04,ly,1.78),(lx-0.04+j*0.04,ly,2.08),0.012,0.008,5)
    out(bm,'YH_Interior_Lanterns')
    print('SP_INTERIOR floor',round(floor,2),'objects',12,flush=True)

# ---------- 6. Daoxiang rural details ----------
def _at(site,lx,ly):
    x,y=P(site,lx,ly); return (x,y,gz(x,y))
def build_dx_mill(col):
    site='daoxiang'; x,y,z=_at(site,-13.5,-3.6); rot=RZ(site); bm=bmesh.new()
    _cyl(bm,(0,0,-0.1),(0,0,0.28),0.74,0.66,20); _cyl(bm,(0,0,0.28),(0,0,0.52),0.60,0.60,22)
    _cyl(bm,(0,0,0.52),(0,0,0.76),0.55,0.53,22); _cyl(bm,(0,0,0.76),(0,0,0.82),0.16,0.13,16)
    for i in range(10):
        a=math.pi*2*i/10; _boxm(bm,(0,0,0),(0.48,0.035,0.045),Matrix.Translation((math.cos(a)*0.31,math.sin(a)*0.31,0.80))@Matrix.Rotation(a,4,'Z'))
    _boxb(bm,0.77,0,0.80,0.62,0.11,0.10,0,0.03); _cyl(bm,(0.46,0,0.56),(0.46,0,0.92),0.045,0.045,8)
    _cyl(bm,(1.40,0,0.02),(1.40,0,0.42),0.24,0.28,14); _cyl(bm,(1.40,0,0.42),(1.40,0,0.48),0.29,0.27,14)
    _boxb(bm,1.05,0,0.86,0.70,0.055,0.055,0.4,0.02)
    finish(bm,col,'DX_StoneMill',loc=(x,y),rot=rot,elev=z)
    print('SP_DX_MILL',flush=True)
def build_dx_well(col):
    site='daoxiang'; x,y,z=_at(site,13.5,-3.5); rot=RZ(site); bm=bmesh.new()
    for i in range(16):
        a=math.pi*2*i/16; r=0.78; _boxb(bm,math.cos(a)*r,math.sin(a)*r,0.25,0.34,0.24,0.48,a+math.pi/2,0.02)
    _boxb(bm,0,0,0.04,2.2,2.2,0.14,0,0.04); _cyl(bm,(0,0,-0.08),(0,0,0.18),0.66,0.66,20)
    _cyl(bm,(0,0,0.16),(0,0,0.22),0.58,0.58,20)
    for sx in (-0.72,0.72):
        _boxb(bm,sx,0,1.15,0.14,0.14,1.90,0,0.03); _boxb(bm,sx,0,0.24,0.28,0.28,0.18,0,0.025)
    _boxb(bm,0,0,2.02,1.68,0.16,0.14,0,0.03); _boxb(bm,0,0,1.84,1.50,0.10,0.09,0,0.02)
    _cyl(bm,(-0.48,0,1.58),(0.48,0,1.58),0.13,0.13,14)
    _cyl(bm,(0.58,0,1.58),(0.58,0.38,1.58),0.025,0.025,6); _cyl(bm,(0.58,0.38,1.58),(0.58,0.38,1.30),0.035,0.035,6)
    _cyl(bm,(0.0,0,1.58),(0.0,0,0.96),0.022,0.022,6)
    _cyl(bm,(0,0,0.62),(0,0,0.93),0.17,0.19,14); _cyl(bm,(0,0,0.60),(0,0,0.66),0.19,0.19,14)
    _ring_tube(bm,[Vector((-0.16,0,0.93)),Vector((0,0,1.05)),Vector((0.16,0,0.93))],[0.018,0.018,0.018],sides=6)
    finish(bm,col,'DX_Well',loc=(x,y),rot=rot,elev=z)
    print('SP_DX_WELL',flush=True)
def build_dx_woodpile(col):
    site='daoxiang'; x,y,z=_at(site,-16.5,-0.9); rot=RZ(site); rng=random.Random(44); bm=bmesh.new()
    for sx in (-0.62,0.62): _boxb(bm,sx,0,0.80,0.10,0.10,1.65,0,0.02); _boxb(bm,sx,0,0.05,0.36,0.36,0.12,0,0.02)
    _boxb(bm,0,0,0.80,1.30,0.07,0.08,0,0.015)
    for row in range(4):
        n=4-row; zz=0.18+row*0.30
        for k in range(n):
            xx=-0.42+k*0.28+row*0.14; ss=rng.uniform(.92,1.06)
            _cyl(bm,(xx,-0.62,zz),(xx+0.02,0.62,zz),0.14*ss,0.13*ss,10)
            _cyl(bm,(xx+0.02,0.62,zz),(xx+0.02,0.66,zz),0.12*ss,0.10*ss,10)
    finish(bm,col,'DX_Woodpile',loc=(x,y),rot=rot,elev=z)
    print('SP_DX_WOODPILE',flush=True)
def build_dx_trellis(col):
    site='daoxiang'; x,y,z=_at(site,3.8,-4.15); rot=RZ(site); rng=random.Random(55); bm=bmesh.new()
    W,D,H=2.5,1.15,2.05
    for sx in (-W/2,W/2):
        for sy in (-D/2,D/2):
            _cyl(bm,(sx,sy,-0.12),(sx,sy,H),0.055,0.048,7)
    for sy in (-D/2,D/2): _cyl(bm,(-W/2-0.15,sy,H),(W/2+0.15,sy,H),0.05,0.05,7)
    for k in range(7):
        xx=-W/2+W*k/6; _cyl(bm,(xx,-D/2,H),(xx,D/2,H),0.028,0.028,5)
    for k in range(5): _cyl(bm,(-W/2,-D/2+k*D/4,H-0.12),(W/2,-D/2+k*D/4,H-0.12),0.022,0.022,5)
    # 攀缘藤与阔叶
    for v in range(4):
        base=Vector((-W/2+0.2+v*0.68,-D/2,0.0)); pts=[]
        for q in range(13):
            t=q/12; pts.append(base+Vector((math.sin(t*math.pi*2+v)*0.12,t*D,t*H+0.08*math.sin(t*9))))
        _ring_tube(bm,pts,[0.022]*len(pts),sides=5)
        for q in range(4,13):
            p=pts[q]
            for lf in range(3):
                az=rng.uniform(0,6.28); d=Vector((math.cos(az),math.sin(az),rng.uniform(.1,.5))).normalized(); side=Vector((-math.sin(az),math.cos(az),0)); L=rng.uniform(.22,.34); Wd=rng.uniform(.16,.26)
                vv=[bm.verts.new(p),bm.verts.new(p+d*L*.5+side*Wd*.5),bm.verts.new(p+d*L),bm.verts.new(p+d*L*.5-side*Wd*.5)]
                bm.faces.new((vv[0],vv[1],vv[2],vv[3]))
    # 葫芦
    for gx,gy,gz0 in [(-0.55,D/2-0.05,1.28),(0.35,D/2-0.03,1.18),(0.95,D/2-0.08,1.40),(-0.15,D/2-0.10,1.55)]:
        _cyl(bm,(gx,gy,gz0+0.20),(gx,gy,H),0.015,0.01,5)
        _cyl(bm,(gx,gy,gz0+0.15),(gx,gy,gz0+0.30),0.09,0.15,10); _cyl(bm,(gx,gy,gz0),(gx,gy,gz0+0.16),0.15,0.10,10); _cyl(bm,(gx,gy,gz0-0.03),(gx,gy,gz0),0.03,0.02,6)
    for sy in (-D/2,): _cyl(bm,(-W/2+0.1,sy-0.03,0.08),(W/2-0.1,sy-0.03,0.08),0.035,0.035,6)
    finish(bm,col,'DX_GourdTrellis',loc=(x,y),rot=rot,elev=z)
    print('SP_DX_TRELLIS',flush=True)
def build_dx_tools(col):
    site='daoxiang'; x,y,z=_at(site,-16.3,-4.2); rot=RZ(site); bm=bmesh.new()
    # 农具架与锄、耙、锹、篮
    _boxb(bm,0,0.1,0.80,1.70,0.10,0.08,0,0.02)
    for sx in (-0.78,0.78): _boxb(bm,sx,0.1,0.44,0.10,0.10,0.88,0,0.02)
    for i,(dx,ang) in enumerate([(-0.55,-0.18),(0.0,0.05),(0.55,0.22)]):
        top=Vector((dx,0.08,1.72)); bot=Vector((dx+math.sin(ang)*1.35,0.05,0.15))
        _cyl(bm,bot,top,0.028,0.024,6)
        if i==0: _boxb(bm,bot.x,bot.y-0.08,0.43,0.26,0.035,0.22,0.0,0.01)
        elif i==1:
            _boxb(bm,bot.x,bot.y,0.49,0.30,0.05,0.08,0,0.01)
            for k in range(5): _cyl(bm,(bot.x-0.12+k*0.06,bot.y-0.05,0.49),(bot.x-0.12+k*0.06,bot.y-0.22,0.43),0.012,0.008,5)
        else: _boxb(bm,bot.x,bot.y-0.06,0.42,0.24,0.035,0.30,0,0.012)
    _cyl(bm,(0.98,-0.20,0.03),(0.98,-0.20,0.38),0.27,0.32,14); _cyl(bm,(0.98,-0.20,0.38),(0.98,-0.20,0.41),0.33,0.32,14)
    _ring_tube(bm,[Vector((0.72,-0.20,0.40)),Vector((0.98,-0.20,0.56)),Vector((1.24,-0.20,0.40))],[0.025,0.025,0.025],sides=6)
    finish(bm,col,'DX_FarmTools',loc=(x,y),rot=rot,elev=z)
    print('SP_DX_TOOLS',flush=True)
def build_dx_drying(col):
    site='daoxiang'; x,y,z=_at(site,15.2,0.25); rot=RZ(site); bm=bmesh.new()
    for sx in (-1.05,1.05):
        for sy in (-0.48,0.48):
            _cyl(bm,(sx,sy,-0.1),(sx*0.82,sy*0.0,1.72),0.05,0.04,6)
        _boxb(bm,sx,0,0.08,0.10,1.20,0.10,0,0.02)
    _cyl(bm,(-1.05,0,1.72),(1.05,0,1.72),0.045,0.045,8); _cyl(bm,(-1.0,0,1.20),(1.0,0,1.20),0.035,0.035,8)
    # 悬晒的玉米串、辣椒串、布
    for i,sx in enumerate([-0.78,-0.50,-0.22,0.22,0.50,0.78]):
        _cyl(bm,(sx,0,1.70),(sx,0.02,1.12 if i%2 else 0.98),0.012,0.01,5)
        if i%2==0:
            for k in range(4):
                _cyl(bm,(sx,0.02,1.58-k*0.13),(sx+0.06,0.03,1.54-k*0.13),0.055,0.035,8)
        else:
            for k in range(6):
                a=math.pi*2*k/6; _cyl(bm,(sx+0.03*math.cos(a),0.02+0.03*math.sin(a),1.56-k*0.09),(sx+0.06*math.cos(a),0.03+0.06*math.sin(a),1.48-k*0.09),0.024,0.012,5)
    # 竹匾
    for i,(sx,zz) in enumerate([(-0.62,0.52),(0.58,0.52)]):
        _cyl(bm,(sx,0.30,zz),(sx,0.30,zz+0.05),0.37,0.37,20); _cyl(bm,(sx,0.30,zz+0.05),(sx,0.30,zz+0.10),0.37,0.33,20)
        for k in range(8): _boxb(bm,sx+0.18*math.cos(k*math.pi/4),0.30+0.18*math.sin(k*math.pi/4),zz+0.10,0.09,0.04,0.028,k*math.pi/4,0.008)
    finish(bm,col,'DX_DryingRack',loc=(x,y),rot=rot,elev=z)
    print('SP_DX_DRYING',flush=True)

# ---------- 7. paths, stepping stones, aprons, steps ----------
def build_path(col,name,pts,width=1.75,slab=0.86,curb=True,smooth=1,thick=0.34):
    Pts=[Vector((p[0],p[1])) for p in pts]
    for _ in range(smooth):
        out=[Pts[0]]
        for i in range(len(Pts)-1):
            p,q=Pts[i],Pts[i+1]; out += [p*0.75+q*0.25,p*0.25+q*0.75]
        out.append(Pts[-1]); Pts=out
    segs=[]
    for i in range(len(Pts)-1):
        p,q=Pts[i],Pts[i+1]; L=(q-p).length
        if L<1e-4: continue
        n=max(1,int(round(L/slab)))
        for k in range(n):
            a=p.lerp(q,k/n); b=p.lerp(q,(k+1)/n); segs.append((a,b))
    bm=bmesh.new()
    for a,b in segs:
        d=b-a; L=d.length; mx=(a.x+b.x)*.5; my=(a.y+b.y)*.5; ang=math.atan2(d.y,d.x); z=gz(mx,my)
        _boxb(bm,mx,my,z-thick*0.5+0.055,width,L+0.018,thick,ang,0.025)
        if curb:
            nx=-math.sin(ang); ny=math.cos(ang)
            for s in (-1,1):
                _boxb(bm,mx+nx*s*(width/2+0.065),my+ny*s*(width/2+0.065),z-thick*0.5+0.075,0.15,L+0.01,thick+0.05,ang,0.02)
    return finish(bm,col,name)

def build_stepping_stones(col,name,coords,seed=1):
    rng=random.Random(seed); bm=bmesh.new()
    for i,(x,y) in enumerate(coords):
        z=max(gz(x,y)+0.06,0.10); rx=rng.uniform(.34,.48); ry=rx*rng.uniform(.72,.95); ang=rng.uniform(0,6.28)
        m=bmesh.new(); bmesh.ops.create_cone(m,cap_ends=True,cap_tris=False,segments=9,radius1=rx,radius2=rx*0.92,depth=0.16)
        bmesh.ops.scale(m,vec=(1,ry/rx,1),verts=m.verts); bmesh.ops.rotate(m,cent=(0,0,0),matrix=Matrix.Rotation(ang,3,'Z'),verts=m.verts); bmesh.ops.translate(m,vec=(x,y,z-0.08),verts=m.verts); _merge(m,bm)
    return finish(bm,col,name)

def build_apron(col,name,site,lx0,lx1,ly0,ly1):
    corners=[P(site,lx0,ly0),P(site,lx1,ly0),P(site,lx1,ly1),P(site,lx0,ly1),P(site,lx0,ly0)]
    for i in range(4):
        build_path(col,f'{name}_{i}',[corners[i],corners[i+1]],width=0.56,slab=0.82,curb=False,smooth=0,thick=0.24)

def build_portal_steps(col,name,x0,y0,rot,width=3.0):
    bm=bmesh.new(); c=math.cos(rot); s=math.sin(rot); base=gz(x0,y0)
    for k in range(3):
        oy=-(0.38+k*0.34); cx=x0+s*oy; cy=y0+c*oy; zz=base-0.02-k*0.15
        _boxb(bm,cx,cy,zz-0.06,width+0.3,0.37,0.20,rot,0.02)
    return finish(bm,col,name)

# ---------- 8. corridor, yuetai, bridges finish ----------
def build_corridor(col,name,p0,p1,width=2.2,height=3.15,bay=2.05):
    x0,y0=p0; x1,y1=p1; L=math.hypot(x1-x0,y1-y0); ang=math.atan2(y1-y0,x1-x0); ux,uy=math.cos(ang),math.sin(ang)
    n=max(2,int(math.ceil(L/bay))); gs=[]
    for i in range(n+1):
        x=x0+ux*(L*i/n); y=y0+uy*(L*i/n); gs.append(gz(x,y))
    baseZ=min(gs); topZ=max(gs)+height; bm=bmesh.new()
    # 每间柱、柱础、枋、雀替、挂落
    for i in range(n+1):
        xx=L*i/n; g=gs[i]-baseZ
        for sy in (-1,1):
            yy=sy*width/2
            _boxb(bm,xx,yy,g+0.12,0.34,0.34,0.22,0,0.03)
            _cyl(bm,(xx,yy,g+0.22),(xx,yy,topZ-baseZ-0.58),0.11,0.10,10)
            _boxb(bm,xx,yy,topZ-baseZ-0.54,0.22,0.22,0.16,0,0.02)
            _boxb(bm,xx,yy-0.0,topZ-baseZ-0.74,0.30,0.18,0.12,0,0.02)
    for sy in (-1,1):
        yy=sy*width/2; _boxb(bm,L/2,yy,topZ-baseZ-0.40,L+0.15,0.16,0.20,0,0.02)
        _boxb(bm,L/2,yy,topZ-baseZ-0.18,L+0.10,0.13,0.13,0,0.015)
    for i in range(n):
        xa=L*i/n; xb=L*(i+1)/n; xm=(xa+xb)/2; ga=gs[i]-baseZ; gb=gs[i+1]-baseZ
        # 横向额枋与雀替
        _boxb(bm,xa,0,topZ-baseZ-0.40,0.15,width+0.30,0.18,0,0.02)
        for sy in (-1,1):
            yy=sy*(width/2-0.16)
            _boxm(bm,(xa+0.26,yy,topZ-baseZ-0.70),(0.50,0.10,0.10),Matrix.Translation((0,0,0))@Matrix.Rotation(0.55,4,'Y'),0.01)
            # 坐凳栏杆：上下枋 + 棂条
            gmid=(ga+gb)*.5; yc=sy*(width/2-0.04)
            _boxb(bm,xm,yc,gmid+0.48,(xb-xa)-0.18,0.08,0.08,0,0.012)
            _boxb(bm,xm,yc,gmid+0.84,(xb-xa)-0.18,0.07,0.06,0,0.01)
            for k in range(5):
                xx=xa+0.16+(xb-xa-0.32)*k/4; _boxb(bm,xx,yc,gmid+0.66,0.045,0.045,0.36,0,0.008)
            _boxb(bm,xm,yc,gmid+0.32,(xb-xa)-0.18,0.09,0.06,0,0.012)
        # 地面石板随地形
        dxL=math.hypot(xb-xa,0); mxw=x0+ux*(xa+xb)*.5; myw=y0+uy*(xa+xb)*.5; gzw=gz(mxw,myw)-baseZ
        _boxb(bm,xm,0,gzw+0.03,(xb-xa)-0.03,width+0.25,0.24,0,0.025)
    # 两坡瓦顶
    ridge_z=topZ-baseZ+0.72; eave_z=topZ-baseZ+0.18; half=width/2+0.62
    slope_len=math.hypot(half,ridge_z-eave_z); ang_slope=math.atan2(eave_z-ridge_z,half)
    for sy in (-1,1):
        mat=Matrix.Translation((L/2,sy*half/2,(ridge_z+eave_z)/2))@Matrix.Rotation(-sy*abs(ang_slope),4,'X')
        _boxm(bm,(0,0,0),(L+0.85,slope_len,0.12),mat,0.02)
        for k in range(5):
            vv=(0.25+0.75*k/4)*half; zz=ridge_z+(eave_z-ridge_z)*(vv/half)+0.065
            _ring_tube(bm,[Vector((0.05,sy*vv,zz)),Vector((L-0.05,sy*vv,zz))],[0.052,0.052],sides=6)
    _ring_tube(bm,[Vector((-0.2,0,ridge_z+0.09)),Vector((L+0.2,0,ridge_z+0.09))],[0.085,0.085],sides=7)
    for i in range(n+1):
        xx=L*i/n; _cyl(bm,(xx,-half,ridge_z-0.55),(xx,half,ridge_z-0.55),0.045,0.045,6)
    ob=finish(bm,col,name,loc=(x0,y0),rot=ang,elev=baseZ); print('SP_CORRIDOR',name,'L',round(L,1),'verts',len(ob.data.vertices),flush=True); return ob

def get_floor_top(sub_name):
    c=bpy.data.collections.get(sub_name)
    if not c: return None
    root=next((o for o in c.all_objects if o.type=='EMPTY'),None)
    return root.location.z+0.75 if root else None

def build_yuetai(col,name,site,front_ly,width,depth,topz,steps_w=2.3):
    rot=RZ(site); s=SITES[site]
    bm=bmesh.new(); yc=front_ly-depth/2
    _boxb(bm,0,yc,topz-0.12,width,depth,0.24,0,0.025)
    # 台基身从地面起，避免悬空
    gmin=min(gz(*P(site,lx,ly)) for lx,ly in [(-width/2,front_ly-depth),(width/2,front_ly-depth),(0,front_ly)])
    h=topz-0.24-(gmin-0.35)
    if h>0.05: _boxb(bm,0,yc,topz-0.24-h*0.5,width-0.18,depth-0.16,h,0,0.03)
    # 三面石栏（前缘中间留踏跺）
    posts=[]
    for sx in (-1,1):
        for k in range(max(2,int(round(depth/0.55)))):
            yy=front_ly-0.08-k*(depth-0.15)/(max(2,int(round(depth/0.55)))-1); posts.append((sx*(width/2-0.07),yy))
    nfront=max(2,int(round((width-steps_w)/2/0.55)))
    for k in range(nfront+1):
        off=steps_w/2+0.05+(width/2-0.07-steps_w/2-0.05)*k/nfront
        posts.append((-off,front_ly-depth+0.07)); posts.append((off,front_ly-depth+0.07))
    for px,py in posts:
        _boxb(bm,px,py,topz+0.48,0.12,0.12,0.98,0,0.018); _boxb(bm,px,py,topz+1.0,0.19,0.19,0.09,0,0.02)
        _cyl(bm,(px,py,topz+1.04),(px,py,topz+1.16),0.065,0.04,8)
    # 栏板横枋
    for sx in (-1,1):
        _boxb(bm,sx*(width/2-0.07),yc,topz+0.84,depth-0.13,0.075,0.07,0,0.01)
        _boxb(bm,sx*(width/2-0.07),yc,topz+0.42,depth-0.13,0.045,0.32,0,0.008)
    for sgn in (-1,1):
        seg0=sgn*(steps_w/2+0.08); seg1=sgn*(width/2-0.08); xm=(seg0+seg1)/2; wseg=abs(seg1-seg0)
        _boxb(bm,xm,front_ly-depth+0.07,topz+0.84,wseg,0.075,0.07,0,0.01)
        _boxb(bm,xm,front_ly-depth+0.07,topz+0.42,wseg,0.045,0.32,0,0.008)
    # 前缘踏跺三级
    for k in range(3):
        yy=front_ly-depth-0.17-k*0.30; zz=topz-0.18-k*0.16; _boxb(bm,0,yy,zz-0.08,steps_w,0.32,0.20,0,0.025)
    ob=finish(bm,col,name,loc=(s['cx'],s['cy']),rot=rot,elev=0.0); print('SP_YUETAI',name,round(topz,2),flush=True); return ob

def build_oux_bridge(col):
    site='ouxiang'; p0=(36.72,-26.68); x,y=P(site,0,5.65); p1=(x,y+0.05)
    dx,dy=p1[0]-p0[0],p1[1]-p0[1]; L=math.hypot(dx,dy); ang=math.atan2(dy,dx)
    z0=gz(*p0); z1=0.78; bm=bmesh.new(); n=8
    def dz(t): return z0*(1-t)+z1*t+0.26*math.sin(math.pi*t)
    for i in range(n):
        t0=i/n; t1=(i+1)/n; xm=L*(t0+t1)*.5; zc=dz((t0+t1)*.5); a=math.atan2(dz(t1)-dz(t0),L*(t1-t0))
        mat=Matrix.Translation((xm,0,zc-0.07))@Matrix.Rotation(-a,4,'Y'); _boxm(bm,(0,0,0),(L/n+0.015,2.35,0.16),mat,0.025)
    for sy in (-1,1):
        for k in range(5):
            t=k/4; xx=L*t; zz=dz(t); _boxb(bm,xx,sy*1.12,zz+0.42,0.17,0.17,0.84,0,0.02); _boxb(bm,xx,sy*1.12,zz+0.88,0.23,0.23,0.08,0,0.02)
        for k in range(4):
            t0=k/4; t1=(k+1)/4; xm=L*(t0+t1)*.5; zm=(dz(t0)+dz(t1))*.5; _boxb(bm,xm,sy*1.12,zm+0.44,(L/4)-0.20,0.06,0.34,0,0.01)
            _boxb(bm,xm,sy*1.12,zm+0.72,(L/4)-0.12,0.08,0.07,0,0.01)
    # 北岸石埠两级
    for k in range(2): _boxb(bm,-0.25-k*0.28,0,z0-0.08-k*0.14,0.30,2.75,0.20,0,0.02)
    # 平台入口踏步
    for k in range(2): _boxb(bm,L+0.16+k*0.28,0,0.62-k*0.13,0.30,2.55,0.18,0,0.02)
    finish(bm,col,'OX_ArchSteppingBridge',loc=p0,rot=ang,elev=0.0)
    print('SP_OUX_BRIDGE len',round(L,2),flush=True)

def build_qf_finish(col):
    site='qinfang'; cx,cy=SITES[site]['cx'],SITES[site]['cy']
    bm=bmesh.new(); zshore=gz(cx,-22.9)
    for sx in (-1,1):
        for yy in (-23.15,-24.5):
            _boxb(bm,cx+sx*1.48,yy,max(zshore+0.42,0.40),0.16,0.16,0.90,0,0.02); _boxb(bm,cx+sx*1.48,yy,max(zshore+0.92,0.88),0.22,0.22,0.08,0,0.02)
            _boxb(bm,cx+sx*1.48,yy-0.66,max(zshore+0.35-zshore*0.35,0.25),0.08,1.05,0.38,0,0.01)
    for k in range(3): _boxb(bm,cx,-22.62-k*0.32,zshore+0.02+k*0.015,3.0,0.36,0.16,0,0.02)
    finish(bm,col,'QF_LandingRails')
    print('SP_QF_FINISH',flush=True)

def main():
    # 1. 正门、翠嶂、柳岸
    c_entry=newcol('Spatial_Entry'); flanks=place_main_gate(c_entry); build_cuizhang(c_entry)
    c_willow=newcol('Spatial_Willows'); build_willow_bank(c_willow)
    # 2. 潇湘馆月洞门+漏窗墙
    c_moon=newcol('Spatial_XiaoxiangMoonGate'); build_xiaoxiang_moonwall(c_moon)
    # 3. 园门（其余三院+东侧夹道门+稻香村木门）
    c_gate=newcol('Spatial_Gates')
    build_garden_gate(c_gate,'Gate_Yihong_S','yihong',0,-11.5,3.0,False)
    build_garden_gate(c_gate,'Gate_Yihong_E','yihong',18.5,3.2,2.4,False,math.pi/2)
    build_garden_gate(c_gate,'Gate_Hengwu_S','hengwu',0,-9.8,2.9,False)
    build_garden_gate(c_gate,'Gate_Hengwu_E','hengwu',15.5,-3.5,2.4,False,math.pi/2)
    build_garden_gate(c_gate,'Gate_Daoxiang_S','daoxiang',0,-6.0,2.4,True)
    # 4. 怡红院绛芸轩内室
    c_int=newcol('Spatial_YihongInterior'); build_yh_interior(c_int)
    # 5. 稻香村生活小品
    c_dx=newcol('Spatial_DaoxiangLife')
    build_dx_mill(c_dx); build_dx_well(c_dx); build_dx_woodpile(c_dx); build_dx_trellis(c_dx); build_dx_tools(c_dx); build_dx_drying(c_dx)
    # 6. 月台
    c_yt=newcol('Spatial_Yuetai')
    ty=get_floor_top('GB_tingtang_42'); build_yuetai(c_yt,'YH_Yuetai','yihong',-3.7,4.8,1.35,ty if ty else 6.5)
    tx=get_floor_top('GB_tingtang_41'); build_yuetai(c_yt,'XX_Yuetai','xiaoxiang',-7.8,4.2,0.95,tx if tx else 7.6)
    # 7. 游廊与夹道
    c_corr=newcol('Spatial_Corridors')
    build_corridor(c_corr,'Corr_West',(-31.85,16.4),(-31.45,24.0),2.05,3.05)
    build_corridor(c_corr,'Corr_EastFront',(43.4,2.8),(35.0,2.0),2.05,3.00)
    build_corridor(c_corr,'Corr_Beidao',(26.55,22.0),(26.4,16.3),1.9,2.95)
    # 8. 石径、庭院甬路、散水、汀步
    c_route=newcol('Spatial_Routes')
    gateX=P('xiaoxiang',0,-11.5); gateY=P('yihong',0,-11.5); gateH=P('hengwu',0,-9.8)
    gateHe=P('hengwu',15.5,-3.5); gateYe=P('yihong',18.5,3.2); gateD=P('daoxiang',0,-6.0)
    build_path(c_route,'Path_EntryNorth',[(-59.0,-12.4),(-58.4,-8.4),(-56.0,-6.0),(-52.4,-5.0),(-50.4,-1.5),(-47.8,4.2),(-48.7,8.8),gateX],1.9,0.85,True,1)
    build_path(c_route,'Path_EntrySouth',[(-59.0,-12.4),(-59.2,-15.0),(-56.8,-18.0),(-51.0,-21.0),(-43.5,-24.6),(-36.5,-23.6),(-32.6,-22.9),(-30.9,-22.9)],1.8,0.85,True,1)
    build_path(c_route,'Path_LakeWest',[(-40.5,-24.0),(-35.0,-20.0),(-31.0,-15.5),(-27.5,-12.5),(-19.0,-13.5),(-14.0,-14.2)],1.6,0.85,True,1)
    build_path(c_route,'Path_WestMain',[gateX,(-51.7,10.4),(-46.5,9.6),(-41.0,9.5),(-35.2,10.6),(-30.6,13.2),(-29.9,13.5)],1.75,0.85,True,1)
    build_path(c_route,'Path_XiaoxiangDaoxiang',[gateX,(-51.7,10.2),(-46.5,9.2),(-40.5,8.4),(-34.0,10.2),(-31.9,15.0),(-31.5,22.0),(-31.8,27.0),(-32.8,31.2),(-34.8,35.3),(-38.4,37.6),(-43.2,37.2),(-47.0,36.1),gateD],1.55,0.82,True,1)
    build_path(c_route,'Path_YihongMain',[gateY,P('yihong',0,-14.5),(41.5,2.1),(33.0,1.8),(29.8,-1.5),(29.2,-8.0),(24.5,-12.0),(17.0,-13.8),(12.2,-14.1)],1.68,0.85,True,1)
    build_path(c_route,'Path_EastLoop',[gateY,P('yihong',0,-14.5),(55.5,2.6),(62.0,2.2),(68.3,3.2),(72.2,8.2),(72.3,15.5),(71.6,23.0),(68.8,31.0),(64.2,35.4),(gateHe[0],gateHe[1])],1.55,0.82,True,1)
    build_path(c_route,'Path_YihongEastLink',[(71.6,23.0),(68.6,22.8),gateYe],1.35,0.8,True,0)
    build_path(c_route,'Path_HengwuBeidao',[gateH,P('hengwu',0,-11.7),(40.0,31.2),(36.0,31.2),(30.8,31.5),(27.2,30.2),(25.8,27.5),(26.6,23.0),(26.5,18.0),(26.4,16.2),(22.0,15.3),(12.0,15.0),(0.0,15.2)],1.6,0.84,True,1)
    build_path(c_route,'Path_HengwuCourtyardMain',[P('hengwu',0,-9.8),P('hengwu',0,-4.7)],1.5,0.82,True,0)
    build_path(c_route,'Path_HengwuCourtyardEast',[P('hengwu',0,-7.8),P('hengwu',8.4,-7.6),P('hengwu',11.0,-4.0),P('hengwu',15.3,-3.5)],1.2,0.78,True,1)
    build_path(c_route,'Path_OuxiangAccess',[(29.2,-8.0),(31.0,-15.0),(34.4,-21.0),(36.0,-24.8),(36.7,-26.65)],1.45,0.82,True,1)
    build_path(c_route,'Path_XiaoxiangCourt',[P('xiaoxiang',0,-11.5),P('xiaoxiang',0,-9.85)],1.55,0.8,True,0)
    build_path(c_route,'Path_YihongCourtMain',[P('yihong',0,-11.5),P('yihong',0,-6.1)],1.65,0.82,True,0)
    build_path(c_route,'Path_YihongCourtW',[P('yihong',0,-10.6),P('yihong',-9.8,-10.6),P('yihong',-13.4,-10.0)],1.05,0.78,True,1)
    build_path(c_route,'Path_YihongCourtE',[P('yihong',0,-10.6),P('yihong',9.8,-10.6),P('yihong',13.4,-9.2),P('yihong',13.9,-8.2)],1.05,0.78,True,1)
    build_path(c_route,'Path_DaoxiangCourtMain',[P('daoxiang',0,-6.0),P('daoxiang',0,0.0)],1.35,0.8,True,0)
    build_path(c_route,'Path_DaoxiangCourtW',[P('daoxiang',0,-1.5),P('daoxiang',-4.0,-1.6),P('daoxiang',-11.0,-1.6),P('daoxiang',-13.0,-2.55)],1.05,0.76,True,1)
    build_path(c_route,'Path_DaoxiangCourtE',[P('daoxiang',0,-1.5),P('daoxiang',4.6,-1.6),P('daoxiang',11.0,-1.6),P('daoxiang',13.4,-2.55)],1.05,0.76,True,1)
    # 散水
    build_apron(c_route,'Apron_YH','yihong',-10.8,10.8,-4.35,-4.35)
    build_apron(c_route,'Apron_HW','hengwu',-6.8,6.8,-5.0,-5.0)
    build_apron(c_route,'Apron_DX','daoxiang',-4.4,4.4,-0.45,-0.45)
    build_path(c_route,'Apron_YH_W',[P('yihong',-11.45,-4.2),P('yihong',-11.45,9.2)],0.56,0.85,False,0,0.24)
    build_path(c_route,'Apron_YH_E',[P('yihong',11.45,-4.2),P('yihong',11.45,9.2)],0.56,0.85,False,0,0.24)
    build_path(c_route,'Apron_HW_W',[P('hengwu',-7.65,-4.8),P('hengwu',-7.65,7.9)],0.56,0.85,False,0,0.24)
    build_path(c_route,'Apron_HW_E',[P('hengwu',7.65,-4.8),P('hengwu',7.65,7.9)],0.56,0.85,False,0,0.24)
    # 汀步：西岸柳荫小径通往浅水石矶
    build_stepping_stones(c_route,'Path_SteppingStones_West',[(-41.6,-24.8),(-40.8,-25.9),(-41.5,-27.1),(-40.7,-28.2),(-41.4,-29.4),(-40.6,-30.6),(-41.3,-31.8),(-40.6,-33.0),(-41.1,-34.1)],33)
    # 9. 沁芳亭桥、藕香榭桥榭收口
    c_water=newcol('Spatial_Bridges'); build_oux_bridge(c_water); build_qf_finish(c_water)
    # 统一新增网格材质为 ClayGrey
    cnt=0
    for c in [c_entry,c_willow,c_moon,c_gate,c_int,c_dx,c_yt,c_corr,c_route,c_water]:
        for o in c.all_objects:
            if o.type=='MESH':
                o.data.materials.clear(); o.data.materials.append(clay); cnt+=1
    print('SP_DONE objs',cnt,'t=%.1fs'%(time.time()-T0),flush=True)
    bpy.ops.wm.save_mainfile(); print('SP_SAVED',flush=True)


if __name__=='__main__':
    main()
