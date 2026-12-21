import bpy, bmesh, math, random, numpy as np
from mathutils import Matrix, Vector
CLAY = bpy.data.materials.get('ClayGrey')
ROOT = bpy.context.scene.collection
# ---------- helpers ----------
def new_col(name):
    c=bpy.data.collections.get(name)
    if c is None:
        c=bpy.data.collections.new(name); ROOT.children.link(c)
    return c
COL_ARCH=new_col('V89_建筑修复')
COL_PATH=new_col('V89_园路连续慢床')
COL_WATER=new_col('V89_湖岸水体')
COL_PLANT=new_col('V89_水生植物')
COL_BRIDGE=new_col('V89_甬道桥涵')
def make_obj(name, verts, faces, col, mat=CLAY, smooth=False):
    me=bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    me.validate(verbose=False); me.update()
    bm=bmesh.new(); bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons: p.use_smooth=True
    ob=bpy.data.objects.new(name, me); col.objects.link(ob)
    if mat: me.materials.append(mat)
    return ob
def add_box(verts, faces, x0,x1,y0,y1,z0,z1):
    if x1<x0: x0,x1=x1,x0
    if y1<y0: y0,y1=y1,y0
    if z1<z0: z0,z1=z1,z0
    b=len(verts)
    verts += [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
    faces += [(b,b+3,b+2,b+1),(b+4,b+5,b+6,b+7),(b,b+1,b+5,b+4),(b+1,b+2,b+6,b+5),(b+2,b+3,b+7,b+6),(b+3,b,b+4,b+7)]
def add_prism(verts, faces, pts_bottom, pts_top):
    b=len(verts); n=len(pts_bottom)
    verts += list(pts_bottom)+list(pts_top)
    # bottom reversed, top normal, sides
    faces.append(tuple(b+i for i in reversed(range(n))))
    faces.append(tuple(b+n+i for i in range(n)))
    for i in range(n):
        j=(i+1)%n
        faces.append((b+i,b+j,b+n+j,b+n+i))
def world_verts(o):
    me=o.data; n=len(me.vertices)
    a=np.empty(n*3,dtype=np.float32); me.vertices.foreach_get('co',a); a=a.reshape(-1,3)
    m=np.array(o.matrix_world,dtype=np.float32)
    return a@m[:3,:3].T+m[:3,3]
def bm_comps_world(bm, mw_mat):
    n=len(bm.verts); bm.verts.ensure_lookup_table()
    seen=[False]*n; comps=[]
    for i in range(n):
        if seen[i]: continue
        st=[i]; seen[i]=True; cur=[]
        while st:
            k=st.pop(); cur.append(bm.verts[k])
            for e in bm.verts[k].link_edges:
                o=e.other_vert(bm.verts[k]); j=o.index
                if not seen[j]: seen[j]=True; st.append(j)
        comps.append(cur)
    return comps
def delete_components(o, keep_fn, mw=None):
    me=o.data; bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    mw = o.matrix_world if mw is None else mw
    comps=bm_comps_world(bm, mw)
    kill=[]; kept=0
    for cur in comps:
        pts=[mw @ v.co for v in cur]
        mn=Vector((min(p.x for p in pts),min(p.y for p in pts),min(p.z for p in pts)))
        mx=Vector((max(p.x for p in pts),max(p.y for p in pts),max(p.z for p in pts)))
        if keep_fn(len(cur),mn,mx): kept+=1
        else: kill += cur
    if kill:
        bmesh.ops.delete(bm, geom=kill, context='VERTS')
        bm.to_mesh(me); me.update()
    bm.free()
    return len(comps), kept, len(comps)-kept
# ============================================================
# 1. 山墙中段悬挑斗拱：仅删实心山墙上的平身科，保留前檐/后檐与角科
# ============================================================
print('=== V89 BRACKET GABLE FIX ===')
for o in list(bpy.context.scene.objects):
    nm=o.name
    if not nm.startswith('厅堂_jiangnan_') or '_Brackets' not in nm: continue
    base=nm.split('_Brackets')[0]
    wall=bpy.data.objects.get(base+'_Walls')
    if wall is None:
        cand=[x for x in bpy.context.scene.objects if x.name.startswith(base+'_Walls')]
        wall=cand[0] if cand else None
    if wall is None: continue
    wb=world_verts(wall); wmn=wb.min(0); wmx=wb.max(0)
    margin=0.65
    def keep(n,mn,mx):
        cx=(mn.x+mx.x)/2; cy=(mn.y+mx.y)/2
        in_mid_y = (wmn[1]+margin) < cy < (wmx[1]-margin)
        outside_x = (cx > wmx[0]+0.06) or (cx < wmn[0]-0.06)
        return not (in_mid_y and outside_x)
    tot,kept,removed=delete_components(o, keep)
    print('BRKFIX',nm,'comps',tot,'kept',kept,'removed',removed)
# Bookshelf 退出 681 东墙内侧 0.05m 穿模
bs=bpy.data.objects.get('JY_MainIn_Bookshelf')
if bs:
    bs.matrix_world.translation.x -= 0.12
    bpy.context.view_layer.update()
    w=world_verts(bs); print('BOOKFIX bbox',np.round(w.min(0),2).tolist(),np.round(w.max(0),2).tolist())
# ============================================================
# 2. 园路：给每条离散小块园路加连续慢床（低于铺石顶 2cm，向四周外扩 0.34m）
# ============================================================
print('=== V89 PATH BEDS ===')
path_specs=['Path_EntryNorth','Path_EntrySouth','Path_LakeWest','Path_WestMain','Path_XiaoxiangDaoxiang','Path_YihongMain','Path_EastLoop','Path_HengwuBeidao','Path_HengwuCourtyardEast','Path_OuxiangAccess','EastBank_Path_YHLink','WestBank_Path_LX_AJ','EastRing_Path_S','JY_Path_EastLink','SV_Path_Lane']
def get_comps_world(o):
    me=o.data; n=len(me.vertices); parent=list(range(n))
    def find(a):
        while parent[a]!=a:
            parent[a]=parent[parent[a]]; a=parent[a]
        return a
    ev=np.empty(len(me.edges)*2,dtype=np.int32); me.edges.foreach_get('vertices',ev)
    for i in range(0,len(ev),2):
        a,b=find(int(ev[i])),find(int(ev[i+1]))
        if a!=b: parent[b]=a
    w=world_verts(o); g={}
    for i in range(n): g.setdefault(find(i),[]).append(i)
    return [(len(v),w[v].min(0),w[v].max(0)) for v in g.values()]
for pn in path_specs:
    o=bpy.data.objects.get(pn)
    if o is None or o.type!='MESH': print('PATHMISS',pn); continue
    cs=get_comps_world(o)
    if len(cs)<20: print('PATHSKIP',pn,len(cs)); continue
    verts=[]; faces=[]; pad=0.34
    for n,mn,mx in cs:
        top=float(mx[2])-0.02
        add_box(verts, faces, float(mn[0])-pad, float(mx[0])+pad, float(mn[1])-pad, float(mx[1])+pad, top-0.16, top)
    name=pn+'_Bed_v89'
    old=bpy.data.objects.get(name)
    if old: bpy.data.objects.remove(old, do_unlink=True)
    bed=make_obj(name, verts, faces, COL_PATH)
    bed['wm_v89']='continuous_path_bed'
    print('PATHBED',pn,'comps',len(cs),'verts',len(verts))
# ============================================================
# 3. 南湖：裁掉南墙外 34m 水片、做自然岸线；外水门加出水河道
# ============================================================
print('=== V89 LAKE ===')
def ymin_wave(x):
    return -46.35 + 0.75*(0.5+0.5*math.sin(0.17*x+0.6)) + 0.28*math.sin(0.41*x+1.4)
def xmin_wave(y):
    return -61.8 + 1.4*(0.5+0.5*math.sin(0.23*y))
def xmax_wave(y):
    return 61.8 - 1.4*(0.5+0.5*math.sin(0.19*y+1.2))
def in_lake(x,y, margin=0.0):
    return (xmin_wave(y)+margin <= x <= xmax_wave(y)-margin) and (ymin_wave(x)+margin <= y <= -4.35-margin)
water=bpy.data.objects.get('Water_Lake')
if water:
    me=water.data; mw=water.matrix_world.copy()
    wv=[mw @ v.co for v in me.vertices]
    verts=[]; faces=[]; idx={}
    for p in me.polygons:
        vi=list(p.vertices)
        c=sum((wv[i] for i in vi), Vector((0,0,0)))/len(vi)
        if not in_lake(c.x,c.y): continue
        nf=[]
        for i in vi:
            if i not in idx:
                idx[i]=len(verts); verts.append(tuple(wv[i]))
            nf.append(idx[i])
        faces.append(tuple(nf))
    water.matrix_world=Matrix.Identity(4)
    water.data=bpy.data.meshes.new('Water_Lake_v89')
    water.data.from_pydata(verts, [], faces); water.data.validate(); water.data.update()
    bm=bmesh.new(); bm.from_mesh(water.data); bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces)); bm.to_mesh(water.data); bm.free()
    if not water.data.materials: water.data.materials.append(CLAY)
    water['wm_v89']='lake_trim_inside_wall'
    print('WATERTRIM verts',len(water.data.vertices),'faces',len(water.data.polygons))
# 外水门河道
v=[]; f=[]
ny=10
for iy in range(ny+1):
    y=-70.0+iy*(24.0/ny)
    for ix in range(2):
        x=-3.7+ix*7.4
        v.append((x,y,0.0))
for iy in range(ny):
    a=iy*2; f.append((a,a+1,a+3,a+2))
old=bpy.data.objects.get('V89_Water_OuterChannel')
if old: bpy.data.objects.remove(old,do_unlink=True)
ch=make_obj('V89_Water_OuterChannel',v,f,COL_WATER); ch['wm_v89']='outer_watergate_channel'
# 外河道两侧石驳岸
v=[]; f=[]
for sx in [-4.55,4.05]:
    add_box(v,f,sx,sx+0.5,-70.0,-47.7,-0.45,0.55)
old=bpy.data.objects.get('V89_OuterChannel_Banks')
if old: bpy.data.objects.remove(old,do_unlink=True)
make_obj('V89_OuterChannel_Banks',v,f,COL_WATER)
# 删掉旧的零散岸生/浮叶/圆盘，防止继续漂浮
kill_prefix=('ShoreReedB','WLv78_','ShorePebbleShoal','OXv2_Lotus','OXv2_WaterLilyPad','OXv2_Reed','OXv2_ShoreReed','QFS_Lotus','QFS_Pad','QFS_Reed','LX_Reeds','LX_Lotus','LX_Reed','OX_Lotus_Pad')
ndel=0
for o in list(bpy.context.scene.objects):
    if o.name.startswith(kill_prefix):
        bpy.data.objects.remove(o, do_unlink=True); ndel+=1
print('WATERCLEAN removed',ndel)
# 南岸卵石/土岸带：低矮起伏椭圆石滩，贴岸不漂水
v=[]; f=[]; rng=random.Random(8901)
for xi in range(-56,57,4):
    if abs(xi)<7: continue
    cx=xi+rng.uniform(-0.6,0.6); cy=ymin_wave(xi)-0.28+rng.uniform(-0.12,0.12)
    rx=rng.uniform(2.0,2.8); ry=rng.uniform(0.42,0.62); rz=rng.uniform(0.16,0.26)
    ns=14; nr=6; base=len(v)
    for j in range(nr+1):
        lat=-math.pi/2 + math.pi*j/nr
        for i in range(ns):
            lon=2*math.pi*i/ns
            wob=1.0+0.12*math.sin(3*lon+xi*0.1)+0.06*math.sin(5*lon+xi)
            x=cx+rx*math.cos(lat)*math.cos(lon)*wob
            y=cy+ry*math.cos(lat)*math.sin(lon)*wob
            z=0.02+rz*math.sin(lat)*(1.0+0.18*math.sin(4*lon+xi*0.3))
            v.append((x,y,z))
    for j in range(nr):
        for i in range(ns):
            a=base+j*ns+i; b=base+j*ns+(i+1)%ns; c=base+(j+1)*ns+(i+1)%ns; d=base+(j+1)*ns+i
            f.append((a,b,c,d))
old=bpy.data.objects.get('V89_SouthBank_Shoals')
if old: bpy.data.objects.remove(old,do_unlink=True)
sb=make_obj('V89_SouthBank_Shoals',v,f,COL_WATER,smooth=True); sb['wm_v89']='south_bank_shoals'
# ============================================================
# 4. 水生植物：3D 挺水荷叶+花苞+岸苇，按水域分区
# ============================================================
print('=== V89 AQUATICS ===')
def build_lotus_clump(name, cx, cy, scale, seed, col):
    rng=random.Random(seed); v=[]; f=[]
    nl=rng.randint(4,7)
    for li in range(nl):
        ang=rng.uniform(0,2*math.pi); rr=rng.uniform(0.12,0.95)*scale
        bx=cx+math.cos(ang)*rr; by=cy+math.sin(ang)*rr
        lh=rng.uniform(0.22,1.05)*scale
        # stem curved
        segs=4; sides=6; sx=bx; sy=by; base=len(v)
        bendx=rng.uniform(-0.18,0.18)*scale; bendy=rng.uniform(-0.18,0.18)*scale
        for k in range(segs+1):
            t=k/segs; px=bx+bendx*t*t; py=by+bendy*t*t; pz=0.0+lh*t
            rad=0.030*scale*(1.0-0.35*t)
            for s in range(sides):
                a=2*math.pi*s/sides; v.append((px+rad*math.cos(a),py+rad*math.sin(a),pz))
        for k in range(segs):
            for s in range(sides):
                a=base+k*sides+s; b=base+k*sides+(s+1)%sides
                c=base+(k+1)*sides+(s+1)%sides; d=base+(k+1)*sides+s
                f.append((a,b,c,d))
        lx=bx+bendx; ly=by+bendy; lz=lh
        rad_leaf=rng.uniform(0.36,0.62)*scale
        sec=14; rings=4; phase=rng.uniform(0,6.28)
        top=len(v)
        # top center
        v.append((lx,ly,lz+0.015))
        for ri in range(1,rings+1):
            u=ri/rings
            for si in range(sec):
                th=2*math.pi*si/sec
                wav=1.0+0.10*math.sin(6*th+phase)*u*u
                z=lz + 0.055*u*u + 0.045*math.sin(6*th+phase)*u*u*u + 0.008*math.sin(3*th+phase*2)*u
                v.append((lx+rad_leaf*u*wav*math.cos(th), ly+rad_leaf*u*wav*math.sin(th), z))
        # top fan ring 1
        for si in range(sec):
            f.append((top, top+1+si, top+1+(si+1)%sec))
        for ri in range(rings-1):
            a0=top+1+ri*sec; b0=top+1+(ri+1)*sec
            for si in range(sec):
                f.append((a0+si,a0+(si+1)%sec,b0+(si+1)%sec,b0+si))
        # underside copy offset -0.018 and rim connect
        bot=len(v)
        for ri in range(rings+1):
            u=ri/rings
            for si in range(sec):
                th=2*math.pi*si/sec
                wav=1.0+0.10*math.sin(6*th+phase)*u*u
                z=lz + 0.055*u*u + 0.045*math.sin(6*th+phase)*u*u*u + 0.008*math.sin(3*th+phase*2)*u - 0.022
                if ri==0:
                    v.append((lx,ly,lz-0.022))
                else:
                    v.append((lx+rad_leaf*u*wav*math.cos(th), ly+rad_leaf*u*wav*math.sin(th), z))
        # bottom faces reversed using same layout
        for si in range(sec):
            f.append((bot, bot+1+(si+1)%sec, bot+1+si))
        for ri in range(rings-1):
            a0=bot+1+ri*sec; b0=bot+1+(ri+1)*sec
            for si in range(sec):
                f.append((a0+si,b0+si,b0+(si+1)%sec,a0+(si+1)%sec))
        # outer rim connect top last ring to bot last ring
        tr=top+1+(rings-1)*sec; br=bot+1+(rings-1)*sec
        for si in range(sec):
            f.append((tr+si, br+si, br+(si+1)%sec, tr+(si+1)%sec))
    # flower buds
    for bi in range(rng.randint(1,2)):
        ang=rng.uniform(0,2*math.pi); rr=rng.uniform(0.15,0.6)*scale
        bx=cx+math.cos(ang)*rr; by=cy+math.sin(ang)*rr; h=rng.uniform(0.6,1.05)*scale
        # simple bud: 7 rings x 8 sides teardrop
        base=len(v); sides=8; prof=[(0.0,0.018),(0.18,0.08),(0.5,0.115),(0.78,0.085),(0.95,0.04),(1.0,0.008)]
        for k,(tt,rad) in enumerate(prof):
            z=0.02+(h-0.02)*tt; r=rad*scale
            for s in range(sides):
                a=2*math.pi*s/sides; v.append((bx+r*math.cos(a),by+r*math.sin(a),z))
        for k in range(len(prof)-1):
            for s in range(sides):
                a=base+k*sides+s; b=base+k*sides+(s+1)%sides
                c=base+(k+1)*sides+(s+1)%sides; d=base+(k+1)*sides+s
                f.append((a,b,c,d))
        f.append(tuple(base+len(prof)*sides - sides + s for s in range(sides)))
    old=bpy.data.objects.get(name)
    if old: bpy.data.objects.remove(old,do_unlink=True)
    ob=make_obj(name,v,f,col,smooth=True)
    ob['wm_v89']='emergent_lotus_clump'; return ob
lotus_centers=[
 (-45,-40),(-38,-43),(-31,-38),(-24,-42),(-17,-36),(-11,-40),(-42,-31),(-33,-30),(-25,-28),(-15,-30),(-46,-28),(-8,-34),
 (10,-39),(16,-42),(23,-37),(11,-29),(18,-28),(25,-42),(44,-41),(48,-35),(45,-29),(52,-32),
]
# keep inside lake with margin
valid=[]
for i,(x,y) in enumerate(lotus_centers):
    if in_lake(x,y,2.4) and not (-5.5<x<5.5) and not (30<x<43 and -42<y<-31):
        sc=random.Random(900+i).uniform(0.78,1.12)
        build_lotus_clump('V89_Lotus_%02d'%i, x, y, sc, 1000+i, COL_PLANT)
        valid.append((x,y))
print('LOTUS placed',len(valid))
# reeds along bank edge (shallow water inside bank line)
def build_reed_clump(name,cx,cy,n,seed,col):
    rng=random.Random(seed); v=[]; f=[]
    for i in range(n):
        ang=rng.uniform(0,2*math.pi); rr=rng.uniform(0.05,0.55)
        bx=cx+math.cos(ang)*rr; by=cy+math.sin(ang)*rr
        h=rng.uniform(0.55,1.35); lean=rng.uniform(0.15,0.45)*rng.choice([-1,1]); az=rng.uniform(0,2*math.pi)
        w=rng.uniform(0.02,0.038); segs=4; base=len(v)
        for k in range(segs+1):
            t=k/segs
            px=bx+math.cos(az)*lean*t*t; py=by+math.sin(az)*lean*t*t; pz=0.02+h*t
            ww=w*(1.0-0.75*t)
            # ribbon perpendicular to azimuth
            dx=-math.sin(az)*ww; dy=math.cos(az)*ww
            v.append((px-dx,py-dy,pz)); v.append((px+dx,py+dy,pz))
        for k in range(segs):
            a=base+k*2; f.append((a,a+1,a+3,a+2))
    old=bpy.data.objects.get(name)
    if old: bpy.data.objects.remove(old,do_unlink=True)
    ob=make_obj(name,v,f,col); ob['wm_v89']='reed_clump'; return ob
ri=0
for x in range(-52,53,5):
    if abs(x)<7: continue
    y=ymin_wave(x)+0.15+rng.uniform(-0.1,0.15)
    if in_lake(x,y,0.15):
        build_reed_clump('V89_Reed_%02d'%ri, x, y, 26+ri%5, 3000+ri, COL_PLANT); ri+=1
print('REEDS placed',ri)
# ============================================================
# 5. 甬道：中间改成三墩四孔石梁桥（保持桥面高程不变）
# ============================================================
print('=== V89 CAUSEWAY BRIDGE ===')
body=bpy.data.objects.get('WM88_Causeway_Body')
if body:
    # remove the full-length solid box and side blocks inside central span
    def keep(n,mn,mx):
        dy=mx.y-mn.y
        if dy>15.0: return False
        cy=(mn.y+mx.y)/2
        if -41.5 < cy < -30.0: return False
        return True
    tot,kept,rem=delete_components(body,keep)
    print('BODYFIX comps',tot,'kept',kept,'rem',rem)
v=[]; f=[]
# south / north abutments
add_box(v,f,-3.5,3.5,-46.48,-41.5,-0.55,0.42)
add_box(v,f,-3.5,3.5,-30.0,-25.0,-0.55,0.42)
# central thin deck slab
add_box(v,f,-3.5,3.5,-41.5,-30.0,0.26,0.42)
# three piers with pointed cutwaters on east/west faces
for yc in (-38.625,-35.75,-32.875):
    add_box(v,f,-3.28,3.28,yc-0.28,yc+0.28,-0.55,0.26)
    # wedge cutwaters east and west (pointing outwards in x, water flow east-west)
    for sgn in (-1.0,1.0):
        xin=sgn*3.28; xout=sgn*3.80
        pts_b=[(xin,yc-0.30,-0.55),(xout,yc,-0.55),(xin,yc+0.30,-0.55)]
        pts_t=[(xin,yc-0.30,0.20),(xout,yc,0.20),(xin,yc+0.30,0.20)]
        add_prism(v,f,pts_b,pts_t)
    # corbel brackets under deck on both sides
    for sgn in (-1.0,1.0):
        add_box(v,f,min(sgn*3.42,sgn*3.05),max(sgn*3.42,sgn*3.05),yc-0.52,yc+0.50,0.17,0.27)
old=bpy.data.objects.get('V89_Causeway_Bridge')
if old: bpy.data.objects.remove(old,do_unlink=True)
br=make_obj('V89_Causeway_Bridge',v,f,COL_BRIDGE)
# link to same collection as causeway body for visibility
if body and body.users_collection and body.users_collection[0]!=COL_BRIDGE:
    COL_BRIDGE.objects.unlink(br); body.users_collection[0].objects.link(br)
br['wm_v89']='causeway_3pier_4span_bridge'
# ============================================================
# 6. .001 重名清理（无基名的直接还原基名；有基名的改 _B）
# ============================================================
print('=== V89 NAMES ===')
ren=0; still=0
for o in list(bpy.data.objects):
    if not o.name.endswith('.001'): continue
    base=o.name[:-4]
    if base not in bpy.data.objects:
        o.name=base; ren+=1
    else:
        # e.g. DX_StoneMill.001 with base existing -> suffix _B
        o.name=base+'_B'; ren+=1
print('RENAMED',ren)
# ============================================================
# 7. 保存 & 统计
# ============================================================
bpy.context.view_layer.update()
meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
totv=sum(len(o.data.vertices) for o in meshes); totf=sum(len(o.data.polygons) for o in meshes)
print('V89_TOTAL mesh',len(meshes),'verts',totv,'faces',totf)
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print('V89_SAVED')
