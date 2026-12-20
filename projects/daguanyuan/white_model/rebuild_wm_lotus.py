import bpy, math, random
from mathutils import Vector
ROOT='/home/user/Doubao/chats/38454122521460994/blender-daguanyuan'
SRC=ROOT+'/daguanyuan.blend'; BLEND=ROOT+'/daguanyuan_wm.blend'
bpy.ops.wm.open_mainfile(filepath=BLEND)
sc=bpy.context.scene; coll=sc.collection; rng=random.Random(20261220); zw=-0.315
# load materials + flower/bud/pod templates from v9 source
with bpy.data.libraries.load(SRC, link=False) as (df,dt):
    dt.materials=[m for m in ['lotus_v8_deep','lotus_v8_sun','lotus_v8_old','lotus_bud','lotus_pod2','lotus_stem','lotus_white'] if m in df.materials]
    dt.objects=[o for o in ['LotusV8_Flower_00_left','LotusV8_Bud_left_4','LotusV8_Pod_left_4','LotusV8_Leaf_00_left','LotusV8_Leaf_03_left','LotusV8_Leaf_06_left'] if o in df.objects]
print('loaded materials',[m.name for m in dt.materials])
T={o.name:o for o in dt.objects if o}
M={o.name:o.data for o in dt.objects if o}
# make sure shared materials named cleanly: if .001 duplicates, remap to existing base or rename
def clean_mat(name):
    m=bpy.data.materials.get(name)
    if m: return m
    m=bpy.data.materials.get(name+'.001')
    if m: m.name=name; return m
    return bpy.data.materials.new(name)
m_deep=clean_mat('lotus_v8_deep'); m_sun=clean_mat('lotus_v8_sun'); m_old=clean_mat('lotus_v8_old'); m_flower=clean_mat('lotus_white'); m_bud=clean_mat('lotus_bud'); m_pod=clean_mat('lotus_pod2'); m_stem=clean_mat('lotus_stem')
M['LotusV8_Flower_00_left'].materials.clear(); M['LotusV8_Flower_00_left'].materials.append(m_flower)
M['LotusV8_Bud_left_4'].materials.clear(); M['LotusV8_Bud_left_4'].materials.append(m_bud)
M['LotusV8_Pod_left_4'].materials.clear(); M['LotusV8_Pod_left_4'].materials.append(m_pod)
# delete template objects (data kept by usage? ensure fake user)
for k,o in T.items():
    d=o.data; d.use_fake_user=True; bpy.data.objects.remove(o,do_unlink=True)
# ---- high-res cupped ruffled lotus leaves ----
def build_leaf(name,loc,rotz,s,matname,floating,idx):
    R=0.505*s; nθ=76; nr=18
    ph1=rng.uniform(0,6.28); ph2=rng.uniform(0,6.28); ph3=rng.uniform(0,6.28); ph4=rng.uniform(0,6.28)
    th0=rng.uniform(0,6.28); notch=rng.uniform(0.15,0.30)
    wob1=rng.uniform(0.035,0.065); wob2=rng.uniform(0.012,0.032); nw=rng.uniform(4.6,6.4)
    cup=(rng.uniform(0.035,0.055) if floating else rng.uniform(0.16,0.32))
    ruf=(rng.uniform(0.020,0.035) if floating else rng.uniform(0.06,0.12))
    pleat=(0.005 if floating else 0.015)
    verts=[]; uvs=[]
    zc=(0.008 if floating else -0.032)*R
    verts.append((0,0,zc)); uvs.append((0.5,0.5))
    for i in range(1,nr+1):
        t=i/nr; sv=t**0.92
        for j in range(nθ):
            th=th0+notch/2+(2*math.pi-notch)*(j/(nθ-1))
            Rth=R*(1+wob1*math.sin(3*th+ph1)+wob2*math.sin(7*th+ph2))
            r=sv*Rth
            z=cup*R*(sv**1.9) - 0.030*R*math.exp(-(sv/0.22)**2)
            z+=ruf*R*math.sin(nw*th+ph3+1.3*sv)*(sv**2.4)
            z+=pleat*R*math.cos(16*th+ph4)*(sv**0.8)*(1-0.55*sv)
            verts.append((r*math.cos(th),r*math.sin(th),z)); uvs.append((0.5+0.5*sv*math.cos(th),0.5+0.5*sv*math.sin(th)))
    faces=[]
    for j in range(nθ-1): faces.append((0,1+j,2+j))
    for i in range(nr-1):
        b=1+i*nθ; b2=b+nθ
        for j in range(nθ-1): faces.append((b+j,b2+j,b2+j+1,b+j+1))
    me=bpy.data.meshes.new(name+'_mesh'); me.from_pydata(verts,[],faces); me.update()
    uv=me.uv_layers.new(name='UVMap')
    for poly in me.polygons:
        poly.use_smooth=True
        for li in poly.loop_indices: uv.data[li].uv=uvs[me.loops[li].vertex_index]
    me.materials.append({'deep':m_deep,'sun':m_sun,'old':m_old}[matname])
    ob=bpy.data.objects.new(name,me); coll.objects.link(ob); ob.location=loc; ob.rotation_euler=(0,0,rotz)
    if not floating:
        ob.rotation_euler.x=rng.uniform(-0.14,0.14); ob.rotation_euler.y=rng.uniform(-0.14,0.14)
        bpy.context.view_layer.update()
        bb=[ob.matrix_world@Vector(v) for v in ob.bound_box]; minz=min(p.z for p in bb)
        if minz<zw+0.03: ob.location.z+=(zw+0.03-minz)
    return ob
cx,cy,rx,ry=1.2,24.6,6.2,3.1; leaves=[]
for i in range(56):
    ang=rng.uniform(0,6.283); rr=math.sqrt(rng.random())*0.98
    x=cx+rx*rr*math.cos(ang); y=cy+ry*rr*math.sin(ang)
    kind=rng.choices(['deep','sun','old'],weights=[0.42,0.38,0.20])[0]
    floating=(rr>0.72 and rng.random()<0.8) or rng.random()<0.18
    h=0.014 if floating else 0.11+0.62*(rng.random()**1.15)
    s=0.62+0.52*rng.random()
    ob=build_leaf('WmLotus_Leaf_%02d'%i,(x,y,zw+h),rng.uniform(0,6.283),s,kind,floating,i)
    leaves.append((ob,floating))
def place(name,mesh,loc,rot,scale,matobj=None):
    ob=bpy.data.objects.new(name,mesh); coll.objects.link(ob); ob.location=loc; ob.rotation_euler=(0,0,rot); ob.scale=scale; return ob
anchors=[]
for i in range(11):
    ang=rng.uniform(0,6.283); rr=math.sqrt(rng.random())*0.8
    x=cx+rx*rr*math.cos(ang)-0.5; y=cy+ry*rr*math.sin(ang)
    h=0.26+0.36*rng.random(); s=0.19+0.075*rng.random()
    place('WmLotus_Flower_%02d'%i,M['LotusV8_Flower_00_left'],(x,y,zw+h),rng.uniform(0,6.283),(s,s,s)); anchors.append((x,y,zw+h,0.020))
for i in range(10):
    ang=rng.uniform(0,6.283); rr=math.sqrt(rng.random())*0.92
    x=cx+rx*rr*math.cos(ang)+0.3; y=cy+ry*rr*math.sin(ang)
    h=0.20+0.36*rng.random(); s=1.08+0.48*rng.random()
    place('WmLotus_Bud_%02d'%i,M['LotusV8_Bud_left_4'],(x,y,zw+h),rng.uniform(0,6.283),(s,s,s)); anchors.append((x,y,zw+h,0.016))
for i in range(4):
    ang=rng.uniform(0,6.283); rr=math.sqrt(rng.random())*0.75
    x=cx+rx*rr*math.cos(ang); y=cy+ry*rr*math.sin(ang)
    h=0.24+0.28*rng.random(); s=0.9+0.5*rng.random()
    place('WmLotus_Pod_%02d'%i,M['LotusV8_Pod_left_4'],(x,y,zw+h),rng.uniform(0,6.283),(s,s,s)); anchors.append((x,y,zw+h,0.015))
# stems curved tubes
def add_tube(p0,p1,lean,r0,r1,nseg=6,nside=8):
    p0=Vector(p0); p1=Vector(p1); mid=(p0+p1)/2+Vector((lean[0],lean[1],0)); verts=[]; faces=[]
    def bez(t): return (1-t)**2*p0+2*(1-t)*t*mid+t*t*p1
    for i in range(nseg+1):
        t=i/nseg; c=bez(t); tan=(bez(min(1,t+0.02))-bez(max(0,t-0.02))).normalized()
        side=tan.cross(Vector((0,0,1)))
        if side.length<1e-4: side=Vector((1,0,0))
        side.normalize(); nrm=side.cross(tan).normalized(); r=r0*(1-t)+r1*t
        for k in range(nside):
            a=2*math.pi*k/nside; verts.append(tuple(c+side*(r*math.cos(a))+nrm*(r*math.sin(a))))
    for i in range(nseg):
        for k in range(nside):
            k2=(k+1)%nside; faces.append((i*nside+k,i*nside+k2,(i+1)*nside+k2,(i+1)*nside+k))
    return verts,faces
V=[];F=[]
def append_tube(p0,p1,lean,r0,r1):
    v,f=add_tube(p0,p1,lean,r0,r1); b=len(V); V.extend(v); F.extend([tuple(x+b for x in ff) for ff in f])
for ob,fl in leaves:
    if fl: continue
    x,y,z=ob.location; append_tube((x+rng.uniform(-0.02,0.02),y+rng.uniform(-0.02,0.02),zw-0.01),(x,y,z+0.005),(rng.uniform(-0.09,0.09),rng.uniform(-0.09,0.09)),0.021,0.013)
for x,y,z,r in anchors:
    append_tube((x+rng.uniform(-0.015,0.015),y+rng.uniform(-0.015,0.015),zw-0.01),(x,y,z+0.01),(rng.uniform(-0.06,0.06),rng.uniform(-0.06,0.06)),r*1.15,r*0.8)
me=bpy.data.meshes.new('WmLotus_StemsMesh'); me.from_pydata(V,[],F); me.update()
for p in me.polygons: p.use_smooth=True
me.materials.append(m_stem); so=bpy.data.objects.new('WmLotus_Stems',me); coll.objects.link(so)
print('lotus leaves',len(leaves),'tris leaves',sum(len(o.data.polygons)*2 for o,_ in leaves),'stems faces',len(F))
bpy.ops.wm.save_as_mainfile(filepath=BLEND, compress=True)
print('WM_LOTUS_DONE')
