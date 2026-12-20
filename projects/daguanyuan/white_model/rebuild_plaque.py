import bpy, math, bmesh
from mathutils import Vector, Matrix, Euler
ROOT='/home/user/Doubao/chats/38454122521460994/blender-daguanyuan'; BLEND=ROOT+'/daguanyuan_wm.blend'; FONT=ROOT+'/assets_fonts/MaShanZheng-Regular.ttf'
bpy.ops.wm.open_mainfile(filepath=BLEND); sc=bpy.context.scene; coll=sc.collection
pav=bpy.data.objects['RealBK_cpav_Ziling']; MWp=pav.matrix_world.copy()
for o in list(bpy.data.objects):
    if o.name.startswith('ZilingPav_plaque') or o.name.startswith('WmPlaque'):
        bpy.data.objects.remove(o, do_unlink=True)
def mat_get(n,color,rough=0.4,metal=0.0):
    m=bpy.data.materials.get(n)
    if not m:
        m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes.get('Principled BSDF')
        if b: b.inputs['Base Color'].default_value=(*color,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
        m.diffuse_color=(*color,1)
    return m
M_board=bpy.data.materials.get('plaque') or mat_get('plaque',(0.025,0.055,0.12),0.32,0.0)
M_gold=bpy.data.materials.get('plaque_gold') or mat_get('plaque_gold',(0.78,0.55,0.18),0.28,0.85)
M_frame=mat_get('plaque_frame',(0.085,0.028,0.018),0.36,0.0)
M_brass=mat_get('plaque_iron',(0.22,0.15,0.075),0.38,0.75)
# ---------- plaque placement ----------
W=2.02; H=0.72; FW=0.102
XC=3.06; ZC=2.76; TILT=math.radians(14.0)
Mpl=MWp @ Matrix.Translation((XC,0.0,ZC)) @ Matrix.Rotation(-TILT,4,'Y')
def new_obj(name,V,F,mat,smooth=True,matidx=None,mats=None):
    me=bpy.data.meshes.new(name+'Mesh'); me.from_pydata(V,[],F); me.update()
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); me.update()
    for m in (mats or [mat]): me.materials.append(m)
    if matidx is not None:
        for p,mi in zip(me.polygons,matidx): p.material_index=mi
    if smooth:
        for p in me.polygons: p.use_smooth=True
    o=bpy.data.objects.new(name,me); coll.objects.link(o); return o
# ---------- rectangular 委角 path (CCW, diagonal averaged normals -> chamfered corners) ----------
def rect_path(W,H,ns=28):
    cs=[(W/2,H/2),(-W/2,H/2),(-W/2,-H/2),(W/2,-H/2)]
    pts=[]
    for i in range(4):
        c0=Vector(cs[i]); c1=Vector(cs[(i+1)%4])
        for k in range(ns): pts.append(tuple(c0+(c1-c0)*k/ns))
    return pts
def make_bevel_board(name, Wb,Hb,xc,thick,mat,bev,segs=2):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1.0)
    for v in bm.verts:
        v.co.x=v.co.x*thick+xc; v.co.y=v.co.y*Wb; v.co.z=v.co.z*Hb
    me=bpy.data.meshes.new(name+'Mesh'); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    o=bpy.data.objects.new(name,me); coll.objects.link(o)
    md=o.modifiers.new('bv','BEVEL'); md.width=bev; md.segments=segs; md.limit_method='ANGLE'; md.angle_limit=0.6
    bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.modifier_apply(modifier=md.name); o.select_set(False)
    for p in o.data.polygons: p.use_smooth=True
    o.matrix_world=Mpl; return o
make_bevel_board('WmPlaque_Board', W-0.020, H-0.020, -0.002, 0.074, M_board, 0.014, 2)
make_bevel_board('WmPlaque_InnerPanel', 1.780, 0.484, 0.036, 0.014, M_board, 0.007, 2)
# ---------- carved frame sweep (square path -> 委角中式边框) ----------
path=rect_path(W-FW,H-FW,28); N=len(path)
prof=[(-0.051,-0.020),(-0.051,0.068),(-0.046,0.095),(-0.036,0.112),(-0.026,0.116),(-0.020,0.130),(-0.010,0.145),(0.002,0.146),(0.014,0.135),(0.022,0.120),(0.032,0.110),(0.040,0.119),(0.047,0.124),(0.051,0.108),(0.051,-0.020)]
V=[]; F=[]
for i in range(N):
    p0=Vector(path[(i-1)%N]); p1=Vector(path[(i+1)%N]); t=(p1-p0).normalized(); ny,nz=t.y,-t.x; nlen=math.hypot(ny,nz); ny/=nlen; nz/=nlen
    y,z=path[i]
    for (off,x) in prof: V.append((x, y+off*ny, z+off*nz))
P=len(prof)
for i in range(N):
    i2=(i+1)%N
    for k in range(P-1):
        a=i*P+k; b=i*P+k+1; c=i2*P+k+1; d=i2*P+k; F.append((a,b,c,d))
frame=new_obj('WmPlaque_Frame',V,F,M_frame,True); frame.matrix_world=Mpl
# ---------- bas-relief square tubes & spheres (all in plaque local coords) ----------
def add_ribbon(V,F,pts,thick_x,half_w,closed_caps=True):
    # pts: [(y,z,x)]; square-section bar; in-plane width 2*half_w, depth thick_x
    base=len(V); n=len(pts)
    for i,p in enumerate(pts):
        if i==0: t=Vector((pts[1][0]-p[0],pts[1][1]-p[1]))
        elif i==n-1: t=Vector((p[0]-pts[-2][0],p[1]-pts[-2][1]))
        else: t=Vector((pts[i+1][0]-pts[i-1][0],pts[i+1][1]-pts[i-1][1]))
        if t.length<1e-9: t=Vector((1,0))
        t.normalize(); ny,nz=t.y,-t.x
        ring=[(p[2]-thick_x, p[0]-ny*half_w, p[1]-nz*half_w),(p[2]+thick_x*0.35, p[0]-ny*half_w, p[1]-nz*half_w),(p[2]+thick_x*0.35, p[0]+ny*half_w, p[1]+nz*half_w),(p[2]-thick_x, p[0]+ny*half_w, p[1]+nz*half_w)]
        V.extend(ring)
    for i in range(n-1):
        for k in range(4):
            k2=(k+1)%4; a=base+i*4+k; b=base+i*4+k2; c=base+(i+1)*4+k2; d=base+(i+1)*4+k; F.append((a,b,c,d))
    # end caps
    for idx in (0,n-1):
        b0=base+idx*4; F.append((b0,b0+1,b0+2,b0+3))
def add_sphere(V,F,off,rad,seg=14,ring=9,scale=(1,1,1)):
    base=len(V)
    for i in range(ring+1):
        th=math.pi*i/ring
        for j in range(seg):
            ph=2*math.pi*j/seg; V.append((off[0]+rad*scale[0]*math.sin(th)*math.cos(ph),off[1]+rad*scale[1]*math.sin(th)*math.sin(ph),off[2]+rad*scale[2]*math.cos(th)))
    for i in range(ring):
        for j in range(seg):
            a=base+i*seg+j; b=base+i*seg+(j+1)%seg; c=base+(i+1)*seg+(j+1)%seg; d=base+(i+1)*seg+j; F.append((a,b,c,d))
# ---------- 回纹 frieze on all four frame rails ----------
V=[]; F=[]
xband=0.149
unit=[(0.0,-0.5),(0.0,0.5),(0.88,0.5),(0.88,-0.26),(0.24,-0.26),(0.24,0.18),(0.56,0.18)]
def fret_strip(horiz, rail_c, span_half, band_h, count):
    pitch=span_half*2/count; u_span=pitch*0.86; start=-span_half
    # baseline
    if horiz:
        pts=[(start+i*(2*span_half)/40, rail_c-band_h*0.5, xband) for i in range(41)]
    else:
        pts=[(rail_c-band_h*0.5, start+i*(2*span_half)/40, xband) for i in range(41)]
    add_ribbon(V,F,pts,0.0042,0.0054)
    for c in range(count):
        y0=start+c*pitch+pitch*0.07; z0=rail_c-band_h*0.5
        up=[]
        for (u,v) in unit:
            yy=y0+u*u_span; zz=z0+v*band_h
            if horiz: up.append((yy,zz,xband+0.002))
            else: up.append((zz,yy,xband+0.002))
        if not horiz: # orientation already mapping (y=zz,z=yy) rotates 90deg
            pass
        add_ribbon(V,F,up,0.0045,0.0045)
zr=H/2-FW/2; yr=W/2-FW/2
fret_strip(True, zr, 0.78, 0.058, 9)
fret_strip(True, -zr, 0.78, 0.058, 9)
fret_strip(False, yr, 0.225, 0.050, 3)
fret_strip(False, -yr, 0.225, 0.050, 3)
fret=new_obj('WmPlaque_Fretwork',V,F,M_gold,False); fret.matrix_world=Mpl
# ---------- brass corner brackets + rivets ----------
V=[]; F=[]; MI=[]
poly=[(0.0,0.0),(0.192,0.0),(0.192,0.048),(0.070,0.048),(0.050,0.068),(0.048,0.150),(0.0,0.150)]
def add_corner_plate(sy,sz):
    pts2=[]
    for (u,v) in poly:
        y=sy*(W/2-0.002-u); z=sz*(H/2-0.002-v); pts2.append((y,z))
    # ensure CCW in yz
    area=sum(pts2[i][0]*pts2[(i+1)%len(pts2)][1]-pts2[(i+1)%len(pts2)][0]*pts2[i][1] for i in range(len(pts2)))
    if area<0: pts2=list(reversed(pts2))
    x0=0.1445; x1=0.1575; n=len(pts2); base=len(V)
    for x in (x0,x1):
        for (y,z) in pts2: V.append((x,y,z))
    # front & back ngon
    F.append(tuple(base+n+i for i in range(n))) # front +x
    F.append(tuple(base+i for i in reversed(range(n)))) # back
    for i in range(n):
        i2=(i+1)%n; F.append((base+i, base+i2, base+n+i2, base+n+i))
for sy in (-1,1):
    for sz in (-1,1):
        add_corner_plate(sy,sz)
        # rivets on two arms
        for (u,v) in [(0.135,0.024),(0.024,0.098)]:
            add_sphere(V,F,(0.158,sy*(W/2-0.002-u),sz*(H/2-0.002-v)),0.0095,12,8,(0.55,1,1))
brass=new_obj('WmPlaque_BrassCorners',V,F,M_brass,True,MI); brass.matrix_world=Mpl
# ---------- small brass bosses on side rails ----------
V=[]; F=[]
for sy in (-1,1):
    for z in (-0.11,0.11):
        add_sphere(V,F,(0.144,sy*yr,z),0.012,12,8,(0.5,1,1))
studs=new_obj('WmPlaque_SideBosses',V,F,M_gold,True); studs.matrix_world=Mpl
# ---------- calligraphy 紫菱洲 (right-to-left) ----------
font=bpy.data.fonts.load(FONT)
chars=[('紫',0.525),('菱',0.0),('洲',-0.525)]
for i,(ch,ypos) in enumerate(chars):
    cu=bpy.data.curves.new('WmPlaqueTxt_%d'%i,'FONT'); cu.body=ch; cu.font=font; cu.size=0.530; cu.extrude=0.027; cu.bevel_depth=0.0028; cu.bevel_resolution=3; cu.align_x='CENTER'; cu.align_y='CENTER'
    o=bpy.data.objects.new('WmPlaqueTxt_%d'%i,cu); coll.objects.link(o); cu.materials.append(M_gold)
    o.matrix_world=Mpl @ Matrix.Translation((0.063,ypos,0.012)) @ Euler((math.pi/2,0,math.pi/2)).to_matrix().to_4x4()
    bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.convert(target='MESH'); o.select_set(False)
    for p in o.data.polygons: p.use_smooth=True
    print('CHAR',ch,'dims',tuple(round(v,3) for v in o.dimensions),'verts',len(o.data.vertices))
# ---------- chains & eave anchors ----------
def link_torus(V,F,center,D,Vax,long_r,short_r,tube,nmaj=22,nmin=7):
    base=len(V); D=D.normalized(); Vax=(Vax-D*D.dot(Vax)).normalized(); N=D.cross(Vax).normalized()
    for i in range(nmaj):
        a=2*math.pi*i/nmaj; c=center + D*(math.cos(a)*long_r) + Vax*(math.sin(a)*short_r); T=(-D*math.sin(a)+Vax*math.cos(a)).normalized()
        B=(T.cross(N)).normalized(); A=B.cross(T).normalized()
        for k in range(nmin):
            b=2*math.pi*k/nmin; V.append(c + A*(tube*math.cos(b)) + N*(tube*math.sin(b)))
    for i in range(nmaj):
        i2=(i+1)%nmaj
        for k in range(nmin):
            k2=(k+1)%nmin; a=base+i*nmin+k; b=base+i*nmin+k2; c=base+i2*nmin+k2; d=base+i2*nmin+k; F.append((a,b,c,d))
V=[]; F=[]
for s in (-1,1):
    anchor_w=MWp @ Vector((3.175, s*0.62, 3.325)); eye_w=Mpl @ Vector((0.090, s*0.62, H/2+0.018))
    dvec=anchor_w-eye_w; L=dvec.length; dn=dvec.normalized()
    side1=MWp.to_3x3() @ Vector((0,1,0)); side1=(side1-dn*dn.dot(side1)).normalized(); side2=dn.cross(side1).normalized()
    nlinks=4
    for li in range(nlinks):
        c=eye_w+dvec*((li+0.5)/nlinks); Vax=side1 if li%2==0 else side2
        link_torus(V,F,c,dn,Vax,0.025,0.0155,0.0052,22,7)
    add_sphere(V,F,(anchor_w.x,anchor_w.y,anchor_w.z+0.003),0.048,20,10,(1,1,0.20))
    link_torus(V,F,eye_w,dn,side1,0.021,0.018,0.0062,20,7)
chains=new_obj('WmPlaque_Chains',V,F,M_brass,True)
bpy.ops.wm.save_as_mainfile(filepath=BLEND, compress=True)
print('PLAQUE_REBUILT',[o.name for o in coll.objects if o.name.startswith('WmPlaque')])
