# v99 stage 1: QS courtyard paving rebuild, WestMain continuous relay, Huazhong remnant removal, full-lake lotus rebuild
import bpy, bmesh, math, random, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
CLAY = bpy.data.materials.get('ClayGrey')
SC = bpy.context.scene
dg = bpy.context.evaluated_depsgraph_get()
TERR = bpy.data.objects.get('Terrain_Main')
TBVH = BVHTree.FromObject(TERR, dg) if TERR else None
DOWN = Vector((0,0,-1)); UPZ = 500.0
def terr_z(x,y):
    if TBVH is None: return None
    h=TBVH.ray_cast(Vector((float(x),float(y),UPZ)),DOWN)
    return float(h[0].z) if h[0] is not None else None

def mesh_from(name, verts, faces, smooth=False, recalc=True):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.validate(); me.update()
    if recalc:
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces)); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = smooth
    if CLAY: me.materials.append(CLAY)
    return me

def ensure_uv_vg(ob):
    me = ob.data
    if len(me.uv_layers) == 0 and len(me.polygons) > 0:
        uv = me.uv_layers.new(name='UVMap')
        for poly in me.polygons:
            n = poly.normal; ax = max(range(3), key=lambda i: abs(n[i]))
            for li in poly.loop_indices:
                co = me.vertices[me.loops[li].vertex_index].co
                if ax == 0: uv.data[li].uv = (co.y * 0.5, co.z * 0.5)
                elif ax == 1: uv.data[li].uv = (co.x * 0.5, co.z * 0.5)
                else: uv.data[li].uv = (co.x * 0.5, co.y * 0.5)
    if len(ob.vertex_groups) == 0:
        vg = ob.vertex_groups.new(name='WM_All'); vg.add(list(range(len(me.vertices))), 1.0, 'REPLACE')
    if 'wm_material_slot' not in ob: ob['wm_material_slot'] = 'ClayGrey'
    if 'wm_lod' not in ob: ob['wm_lod'] = 1.0

def add_box(verts, faces, cx, cy, zt, ang, hx, hy, th=0.065):
    c,s = math.cos(ang), math.sin(ang); b=len(verts)
    for z in (zt, zt-th):
        for lx,ly in ((-hx,-hy),(hx,-hy),(hx,hy),(-hx,hy)):
            verts.append((cx+lx*c-ly*s, cy+lx*s+ly*c, z))
    faces.extend([(b,b+1,b+2,b+3),(b+7,b+6,b+5,b+4),(b,b+4,b+5,b+1),(b+1,b+5,b+6,b+2),(b+2,b+6,b+7,b+3),(b+3,b+7,b+4,b)])

def replace_obj(name, me, col=None, props=None):
    old = bpy.data.objects.get(name)
    if old is not None:
        oldm = old.data; old.data = me
        if oldm.users == 0 and oldm != me: bpy.data.meshes.remove(oldm)
        ob = old
    else:
        ob = bpy.data.objects.new(name, me); (col or SC.collection).objects.link(ob)
    if props:
        for k,v in props.items(): ob[k]=v
    ensure_uv_vg(ob); return ob

def pave_rect(name, u0,u1,v0,v1, axis='y', top_fn=None, brick_len=0.58, brick_gap=0.02, brick_w=0.32,
              th=0.065, col=None, props=None):
    # u = along path, v = across path; long brick axis across v; rows along u
    L=u1-u0; W=v1-v0
    nu=max(1,round(L/(brick_w+brick_gap))); pu=L/nu; wu=pu-brick_gap
    nv=max(1,round(W/(brick_len+brick_gap))); pv=W/nv; lv=pv-brick_gap
    verts=[]; faces=[]
    for i in range(nu):
        uc=u0+pu*(i+0.5); off=(0.5*pv if i%2 else 0.0)
        k=-1
        while True:
            a=v0 + k*pv - off; b=a+lv
            k+=1
            if a>=v1-0.04: break
            if b<=v0+0.04: continue
            aa=max(a,v0); bb=min(b,v1)
            if bb-aa < 0.05: continue
            vc=(aa+bb)*0.5
            x,y=(vc,uc) if axis=='y' else (uc,vc)
            zt=top_fn(x,y)
            if axis=='y': hx=(bb-aa)*0.5; hy=wu*0.5; ang=0.0
            else: hx=wu*0.5; hy=(bb-aa)*0.5; ang=0.0
            add_box(verts,faces,x,y,zt,ang,hx,hy,th)
    me=mesh_from(name+'_v99',verts,faces,smooth=False)
    return replace_obj(name, me, col, props)

def bed_grid(name, x0,x1,y0,y1, ztop_fn, nx=12, ny=6, col=None, props=None):
    xs=np.linspace(x0,x1,nx+1); ys=np.linspace(y0,y1,ny+1)
    verts=[]; faces=[]
    for i in range(nx):
        for j in range(ny):
            xa,xb=xs[i],xs[i+1]; ya,yb=ys[j],ys[j+1]
            xc=(xa+xb)/2; yc=(ya+yb)/2
            zt=ztop_fn(xc,yc); zb=min(terr_z(xc,yc) if terr_z(xc,yc) is not None else zt-0.25, zt-0.02)-0.20
            b=len(verts)
            verts.extend([(xa,ya,zt),(xb,ya,zt),(xb,yb,zt),(xa,yb,zt),(xa,ya,zb),(xb,ya,zb),(xb,yb,zb),(xa,yb,zb)])
            faces.extend([(b,b+1,b+2,b+3),(b+7,b+6,b+5,b+4),(b,b+4,b+5,b+1),(b+1,b+5,b+6,b+2),(b+2,b+6,b+7,b+3),(b+3,b+7,b+4,b)])
    me=mesh_from(name+'_v99',verts,faces,smooth=False)
    return replace_obj(name, me, col, props)

# ---------- 1. 潇湘馆门口：清圆饼，按门洞中心重铺轴线 + 书斋前廊直带 ----------
for nm in ['QSv29_Pearl','QS_Path_Axis','QS_Path_Study']:
    o=bpy.data.objects.get(nm)
    if o:
        me=o.data; bpy.data.objects.remove(o, do_unlink=True)
        if me.users==0: bpy.data.meshes.remove(me)
COL_AQ = bpy.data.collections.get('水生植物')
COL_ROUTE = bpy.data.collections.get('Spatial_Routes') or SC.collection
def qs_top(x,y):
    tz = terr_z(x,y)
    if tz is None: tz=2.8
    return min(max(tz+0.092, 2.66), 2.975)
ob_a=pave_rect('QS_Path_Axis', -11.35, -6.95, 56.10, 58.02, axis='y', top_fn=qs_top,
               brick_len=0.58, brick_w=0.32, brick_gap=0.02, col=COL_ROUTE,
               props={'wm_v99':'qs_gate_axis_running_bond','wm_v94':'centerline_local_tangent_running_bond'})
bed_grid('QS_Path_Axis_Bed_v94', 56.10, 58.02, -11.35, -6.95, lambda x,y: qs_top(x,y)-0.055,
         nx=4, ny=12, col=bpy.data.collections.get('园路_连续底床'), props={'wm_v99':'qs_gate_axis_bed','wm_v94':'centerline_inset_ground_follow_bed'})
ob_s=pave_rect('QS_Path_Study', 58.04, 64.42, -8.48, -6.95, axis='x', top_fn=qs_top,
               brick_len=0.50, brick_w=0.32, brick_gap=0.02, col=COL_ROUTE,
               props={'wm_v99':'qs_study_front_walk_running_bond','wm_v94':'centerline_local_tangent_running_bond'})
bed_grid('QS_Path_Study_Bed_v94', 58.04, 64.42, -8.48, -6.95, lambda x,y: qs_top(x,y)-0.055,
         nx=14, ny=4, col=bpy.data.collections.get('园路_连续底床'), props={'wm_v99':'qs_study_front_walk_bed','wm_v94':'centerline_inset_ground_follow_bed'})
print('V99_QS_DONE', len(ob_a.data.vertices), len(ob_s.data.vertices))

# ---------- 2. Path_WestMain 连续重铺 ----------
ow=bpy.data.objects.get('Path_WestMain')
pts=[]
if ow:
    mw=ow.matrix_world; me=ow.data; nv=len(me.vertices); par=list(range(nv))
    def find(a):
        while par[a]!=a: par[a]=par[par[a]]; a=par[a]
        return a
    for e in me.edges:
        a,b=find(e.vertices[0]),find(e.vertices[1])
        if a!=b: par[a]=b
    d={}
    for i in range(nv): d.setdefault(find(i),[]).append(mw @ me.vertices[i].co)
    for vs in d.values():
        zt=max(p.z for p in vs); cx=sum(p.x for p in vs)/len(vs); cy=sum(p.y for p in vs)/len(vs)
        pts.append((cx,cy,zt))
print('V99_WEST_PTS', len(pts))
if len(pts)>=10:
    arr=np.array(pts); order=np.argsort(arr[:,0]); arr=arr[order]
    # bin along x to smooth duplicate lanes
    bx=[]; by=[]; bz=[]
    for x0 in np.arange(arr[:,0].min(), arr[:,0].max()+0.31, 0.31):
        m=(arr[:,0]>=x0-0.16)&(arr[:,0]<x0+0.16)
        if m.sum()>0:
            bx.append(float(arr[m,0].mean())); by.append(float(arr[m,1].mean())); bz.append(float(arr[m,2].mean()))
    bx=np.array(bx); by=np.array(by); bz=np.array(bz)
    cyfit=np.polyfit(bx,by,2); czfit=np.polyfit(bx,bz,2)
    def west_y(x): return float(np.polyval(cyfit,x))
    def west_dy(x): return float(2*cyfit[0]*x+cyfit[1])
    def west_z(x):
        z=float(np.polyval(czfit,x))
        y=west_y(x); tz=terr_z(x,y)
        if tz is not None: z=max(z, tz+0.078)
        return z
    xmin,xmax=float(arr[:,0].min())-0.15, float(arr[:,0].max())+0.15
    verts=[]; faces=[]; nrows=0
    # integrate arc-length-ish rows
    x=xmin
    while x < xmax+0.04:
        y=west_y(x); dy=west_dy(x); norm=math.hypot(1.0,dy)
        ang=math.atan2(dy,1.0)
        zt=west_z(x)
        # long side across path (0.66m), narrow along path (0.30m)
        add_box(verts, faces, x, y, zt, ang, 0.15, 0.33, 0.065)  # hx along local x? add_box rotates hx along x, hy along y
        # add_box rotates standard x/y; with ang tangent, local x is along tangent, so hx=0.15 along tangent, hy=0.33 across; good
        nrows+=1; x += 0.315/norm
    # second lane? one wide brick already spans 0.66 across
    me=mesh_from('Path_WestMain_v99', verts, faces, smooth=False)
    obw=replace_obj('Path_WestMain', me, COL_ROUTE, {'wm_v99':'westmain_continuous_relay','wm_v94':'centerline_local_tangent_running_bond'})
    # continuous bed ribbon
    bverts=[]; bfaces=[]; steps=60; dx=(xmax-xmin)/steps; zt_top=lambda xx: west_z(xx)-0.050
    for k in range(steps):
        xa=xmin+dx*k; xb=xmin+dx*(k+1); xm=(xa+xb)/2; ang=math.atan2(k and west_dy(xm) or west_dy(xm),1.0) if False else math.atan2(west_dy(xm),1.0)
        ya=west_y(xa); yb=west_y(xb); za=zt_top(xa); zb=zt_top(xb)
        # use 4 cross-section points offset perpendicular ±0.42m in x/y
        def off(xx,yy,ang):
            nx,ny=-math.sin(ang), math.cos(ang); return (xx+nx*0.44,yy+ny*0.44),(xx-nx*0.44,yy-ny*0.44)
        ang_a=math.atan2(west_dy(xa),1.0); ang_b=math.atan2(west_dy(xb),1.0)
        aL,aR=off(xa,ya,ang_a); bL,bR=off(xb,yb,ang_b)
        base=len(bverts)
        bverts += [(aL[0],aL[1],za),(aR[0],aR[1],za),(bR[0],bR[1],zb),(bL[0],bL[1],zb),
                   (aL[0],aL[1],za-0.20),(aR[0],aR[1],za-0.20),(bR[0],bR[1],zb-0.20),(bL[0],bL[1],zb-0.20)]
        bfaces += [(base,base+1,base+2,base+3),(base+7,base+6,base+5,base+4),(base,base+4,base+5,base+1),(base+1,base+5,base+6,base+2),(base+2,base+6,base+7,base+3),(base+3,base+7,base+4,base)]
    meb=mesh_from('Path_WestMain_Bed_v94', bverts, bfaces, smooth=False)
    replace_obj('Path_WestMain_Bed_v94', meb, bpy.data.collections.get('园路_连续底床'), {'wm_v99':'westmain_continuous_bed','wm_v94':'centerline_inset_ground_follow_bed'})
    print('V99_WEST_DONE tiles', nrows, 'range', round(xmin,2), round(xmax,2), 'verts', len(me.vertices))

# ---------- 3. 花冢2砖残段删除 ----------
for nm in ['Path_Huazhong','Path_Huazhong_Bed_v94']:
    o=bpy.data.objects.get(nm)
    if o:
        me=o.data; bpy.data.objects.remove(o, do_unlink=True)
        if me.users==0: bpy.data.meshes.remove(me)
        print('V99_DEL_HZ', nm)

# ---------- 4. 全湖莲荡重建（统一代际、连续带、立叶花苞、更小浅碗叶、叶缘厚度） ----------
LOT_PREF=['QFv2_WaterLily_','ZL_WaterLily_','AJ_Lotus_','XY_Lotus_','DC_Lotus_','V95_LotusPatch_','V96_ZLLotusPatch_']
removed=0
for o in list(SC.objects):
    if o.type=='MESH' and any(o.name.startswith(p) for p in LOT_PREF):
        me=o.data; bpy.data.objects.remove(o, do_unlink=True)
        if me.users==0: bpy.data.meshes.remove(me)
        removed+=1
print('V99_LOTUS_REMOVED', removed)

def in_lake(x, y, margin=0.0):
    ymin = -46.35 + 0.75 * (0.5 + 0.5 * math.sin(0.17 * x + 0.6)) + 0.28 * math.sin(0.41 * x + 1.4)
    xmin = -61.8 + 1.4 * (0.5 + 0.5 * math.sin(0.23 * y))
    xmax = 61.8 - 1.4 * (0.5 + 0.5 * math.sin(0.19 * y + 1.2))
    return (xmin + margin <= x <= xmax - margin) and (ymin + margin <= y <= -4.35 - margin)

def blocked99(cx, cy):
    if -8.2 < cx < 8.2: return True
    if 28.0 < cx < 44.0 and -42.5 < cy < -30.5: return True
    if 54.0 < cx < 62.0 and -18.0 < cy < -8.5: return True  # 紫菱洲岸台/水榭附近留空
    return False

def add_disk99(verts, faces, cx, cy, z, r, rng):
    seg=16; rings=3; cup=r*rng.uniform(0.13,0.24); warp=rng.uniform(0,6.28)
    tiltx=rng.uniform(-0.055,0.055)*r; tilty=rng.uniform(-0.055,0.055)*r
    top=len(verts); verts.append((cx,cy,z-r*0.04))
    for ri in range(1,rings+1):
        u=ri/rings
        for si in range(seg):
            th=2*math.pi*si/seg
            rr=r*u*(1.0+0.05*math.sin(5*th+warp)*(u**2)+0.02*math.sin(3*th+2*warp)*(u**2))
            zz=z+cup*(u**1.65)+0.009*math.sin(12*th+0.3*warp)*(u**1.2)+0.014*math.sin(2*th+warp)*(u**2)
            zz+=(tiltx*math.cos(th)+tilty*math.sin(th))*u
            verts.append((cx+rr*math.cos(th),cy+rr*math.sin(th),zz))
    # rim skirt (thin leaf edge)
    rim0=len(verts)
    for si in range(seg):
        th=2*math.pi*si/seg; rr=r*(1.0+0.05*math.sin(5*th+warp)+0.02*math.sin(3*th+2*warp))
        zz=z+cup+0.009*math.sin(12*th+0.3*warp)+0.014*math.sin(2*th+warp)+(tiltx*math.cos(th)+tilty*math.sin(th))-r*0.022
        verts.append((cx+rr*math.cos(th),cy+rr*math.sin(th),zz))
    for si in range(seg): faces.append((top, top+1+si, top+1+(si+1)%seg))
    for ri in range(rings-1):
        a0=top+1+ri*seg; b0=top+1+(ri+1)*seg
        for si in range(seg): faces.append((a0+si,a0+(si+1)%seg,b0+(si+1)%seg,b0+si))
    outer=top+1+(rings-1)*seg
    for si in range(seg):
        j=(si+1)%seg; faces.append((outer+si,rim0+si,rim0+j,outer+j))

def add_tube(verts, faces, pts, radii, sides=6):
    base=len(verts); n=len(pts)
    for k in range(n):
        px,py,pz=pts[k]; rad=radii[k]
        for s in range(sides):
            a=2*math.pi*s/sides
            verts.append((px+rad*math.cos(a),py+rad*math.sin(a),pz))
    for k in range(n-1):
        for s in range(sides):
            a=base+k*sides+s; b=base+k*sides+(s+1)%sides
            c=base+(k+1)*sides+(s+1)%sides; d=base+(k+1)*sides+s
            faces.append((a,b,c,d))

def add_bud99(verts, faces, x, y, zbase, height, rng):
    add_tube(verts, faces, [(x,y,zbase+height*t) for t in (0,.35,.7,1.0)], [0.015,0.013,0.011,0.010])
    sides=8; prof=[(0.0,0.012),(0.16,0.048),(0.45,0.070),(0.72,0.055),(0.90,0.030),(1.0,0.006)]
    base=len(verts); z0=zbase+height+0.02; hh=height*0.34
    for tt,rad in prof:
        z=z0+tt*hh
        for s in range(sides):
            a=2*math.pi*s/sides; verts.append((x+rad*math.cos(a),y+rad*math.sin(a),z))
    for k in range(len(prof)-1):
        for s in range(sides):
            a=base+k*sides+s; b=base+k*sides+(s+1)%sides; c=base+(k+1)*sides+(s+1)%sides; d=base+(k+1)*sides+s
            faces.append((a,b,c,d))
    faces.append(tuple(base+(len(prof)-1)*sides+s for s in range(sides)))

def add_flower99(verts, faces, x, y, zbase, height, rng):
    add_tube(verts, faces, [(x,y,zbase+height*t) for t in (0,.4,.75,1.0)], [0.014,0.012,0.011,0.010])
    cz=zbase+height+0.025; pet=9
    for ring in range(2):
        npet=pet if ring==0 else pet-1; tilt=0.62 if ring==0 else 0.98; length=0.150 if ring==0 else 0.125
        for p in range(npet):
            th=2*math.pi*p/npet+ring*0.35+rng.uniform(-0.08,0.08); ca,sa=math.cos(th),math.sin(th); wdir=(-sa,ca)
            W=0.050 if ring==0 else 0.042; segs_l=4; base=len(verts)
            for k in range(segs_l+1):
                t=k/segs_l; rad=length*t
                zz=cz+math.sin(t*tilt*1.15)*length*0.72+0.025*math.sin(t*3.14159)
                ww=W*math.sin(math.pi*min(1.0,t*1.08))**0.65*(1.0-0.25*t*ring)
                cxx=x+ca*rad; cyy=y+sa*rad
                for sw in (0,1,2):
                    f=sw-1.0; zz2=zz+0.024*(f*f)*math.sin(math.pi*t)
                    verts.append((cxx+wdir[0]*ww*f,cyy+wdir[1]*ww*f,zz2))
            for k in range(segs_l):
                for sw in range(2):
                    a=base+k*3+sw; b=a+1; c=b+3; d=a+3; faces.append((a,b,c,d))

zones99=[(-26.0,-29.5,23.0,13.2,235),(26.0,-29.5,23.0,13.2,235),(-49.0,-23.5,10.5,13.0,105),
         (49.0,-23.0,10.5,13.0,105),(-20.5,-16.5,15.5,6.5,100),(20.5,-16.5,15.5,6.5,100)]
pts=[]; attempts=0
for zi,(cx,cy,rx,ry,target) in enumerate(zones99):
    made=0; att=0; rng=random.Random(20261224+zi*197)
    while made<target and att<target*80:
        att+=1; attempts+=1
        rr=math.sqrt(rng.random()); ang=rng.uniform(0,2*math.pi)
        edge=1.0+0.16*math.sin(3*ang+zi*1.7)+0.08*math.sin(5*ang+0.6)
        x=cx+rx*rr*edge*math.cos(ang); y=cy+ry*rr*edge*math.sin(ang)
        if not in_lake(x,y,1.35) or blocked99(x,y): continue
        chan=abs(math.sin(x*0.12+0.55*math.sin(y*0.20)+zi*1.1)); 
        if chan<0.14: continue
        if any((x-px)**2+(y-py)**2 < 1.02**2 for px,py in pts): continue
        pts.append((x,y)); made+=1
    print('V99_LOTUS_ZONE', zi, made, 'att', att)
print('V99_LOTUS_CLUMPS', len(pts))
PATCH=24; buckets=[[] for _ in range(PATCH)]
for k,p in enumerate(pts): buckets[k%PATCH].append((k,p))
COL_LOTUS = bpy.data.collections.get('水生植物') or bpy.data.collections.new('水生植物')
if bpy.data.collections.get('水生植物') is None: SC.collection.children.link(COL_LOTUS)
made_patches=0; total_v=0
for pi,bucket in enumerate(buckets):
    if not bucket: continue
    verts=[]; faces=[]
    for k,(x,y) in bucket:
        rng=random.Random(990000+k); nleaf=rng.randint(6,8)
        for li in range(nleaf):
            ang=rng.uniform(0,2*math.pi); rad=rng.uniform(0.05,0.52)
            lx=x+math.cos(ang)*rad; ly=y+math.sin(ang)*rad
            z0=0.022+rng.uniform(0,0.018)
            floating=(li==0 or rng.random()<0.50)
            lz=z0+(rng.uniform(0.0,0.04) if floating else rng.uniform(0.14,0.52))
            lr=rng.uniform(0.19,0.33)
            add_tube(verts,faces,[(lx,ly,z0),(lx+rng.uniform(-.025,.025),ly+rng.uniform(-.025,.025),z0+(lz-z0)*.55),(lx,ly,lz-0.012)],[0.015,0.012,0.010])
            add_disk99(verts,faces,lx,ly,lz,lr,rng)
        r=rng.random()
        if r<0.22: add_flower99(verts,faces,x+rng.uniform(-.22,.22),y+rng.uniform(-.22,.22),0.02,rng.uniform(0.30,0.52),rng)
        elif r<0.48: add_bud99(verts,faces,x+rng.uniform(-.22,.22),y+rng.uniform(-.22,.22),0.02,rng.uniform(0.36,0.60),rng)
    nm='V99_LotusPatch_%02d'%pi
    me=mesh_from(nm,verts,faces,smooth=True)
    ob=bpy.data.objects.new(nm,me); COL_LOTUS.objects.link(ob)
    ob['wm_v99']='full_lake_lotus_dense_clusters'; ob['wm_v95']='natural_lotus_bed_small_pads'
    ensure_uv_vg(ob); made_patches+=1; total_v+=len(me.vertices)
print('V99_LOTUS_DONE patches', made_patches, 'verts', total_v)

bpy.ops.wm.save_mainfile()
ms=[o for o in SC.objects if o.type=='MESH']
print('V99_STAGE1_SAVED objects', len(SC.objects), 'meshes', len(ms), 'verts', sum(len(o.data.vertices) for o in ms), 'polys', sum(len(o.data.polygons) for o in ms))
