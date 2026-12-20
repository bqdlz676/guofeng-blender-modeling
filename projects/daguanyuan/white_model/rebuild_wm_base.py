import bpy, math, random
from mathutils import Vector, Matrix
ROOT='/home/user/Doubao/chats/38454122521460994/blender-daguanyuan'
SRC=ROOT+'/daguanyuan_v6_final.blend'
OUT=ROOT+'/daguanyuan_wm.blend'
bpy.ops.wm.open_mainfile(filepath=SRC)
sc=bpy.context.scene; coll=sc.collection
KEEP=('RealTree','RealRock','RealGrass','RealShrub','RealFern','RealLilyPad','RealLilyFlower','RealWhiteLotus','RealWhitePad','RealWallFern','RealBK_cpav_Ziling','RealBK_redlamp','RealBK_slantern','RealBK_taihu','Water','Terrain','Outer','ZilingPav')
# ---- 1) 清空全部脚本低模与旧物件，只保留专业高模自然/山石资产、主亭与水体地形 ----
removed=0; kept=[]
for o in list(bpy.data.objects):
    if o.type=='MESH':
        if any(o.name.startswith(p) for p in KEEP):
            kept.append(o)
        else:
            bpy.data.objects.remove(o,do_unlink=True); removed+=1
print('purged meshes',removed,'kept',len(kept))
# remove old orphan meshes/materials to keep file small
for me in list(bpy.data.meshes):
    if me.users==0: bpy.data.meshes.remove(me)
# ---- 2) 顶部补冠树（真实树资产克隆，填平天空空洞） ----
src=bpy.data.objects.get('RealTree_island_tree_01_10')
if src and not bpy.data.objects.get('RealTree_R10_CenterCanopy'):
    ob=src.copy(); coll.objects.link(ob); ob.name='RealTree_R10_CenterCanopy'
    loc=src.matrix_world.translation.copy()
    R=Matrix.Translation(loc) @ Matrix.Rotation(1.05,4,'Z') @ Matrix.Translation(-loc)
    S=Matrix.Translation(loc) @ Matrix.Diagonal((1.10,1.10,1.10,1.0)) @ Matrix.Translation(-loc)
    T=Matrix.Translation((3.8,-0.8,1.0))
    ob.matrix_world=T @ R @ S @ src.matrix_world
# ---- 3) 导入全分辨率 old_chinese_house2 高模替换藕香榭脚本盒子 ----
before=set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=ROOT+'/assets_real/blenderkit/old_chinese_house2/old_chinese_house2.glb')
new=[o for o in bpy.data.objects if o not in before]
# native bbox
mn=Vector((1e9,)*3); mx=Vector((-1e9,)*3)
for o in new:
    if o.type=='MESH':
        for v in o.bound_box:
            w=o.matrix_world@Vector(v)
            for i in range(3): mn[i]=min(mn[i],w[i]); mx[i]=max(mx[i],w[i])
c0=(mn+mx)/2
target=Vector((-31.5,38.9,-0.05+ (mx.z-mn.z)*0.95/2))
M=Matrix.Translation(target) @ Matrix.Rotation(0.85,4,'Z') @ Matrix.Scale(0.95,4) @ Matrix.Translation(-c0)
i=0
for o in new:
    if o.type=='MESH':
        o.matrix_world=M @ o.matrix_world; o.name='WmHouse2_%02d'%i; i+=1
        for s in o.material_slots:
            if s.material: s.material.name='wm_house2_'+s.material.name
print('house2 imported objs',i,'native bbox',tuple(round(v,1) for v in mn),tuple(round(v,1) for v in mx))
# ---- 4) 全新重建中段粉墙：实体开洞墙身+石基座+腰线+壁柱+砖券月洞+花窗+真瓦顶 ----
mat=lambda n: bpy.data.materials.get(n)
M_plaster=mat('plaster'); M_stone=mat('stone_base'); M_wall=mat('stone_wall'); M_slate=mat('roof_slate'); M_rib=mat('roof_rib'); M_ridge=mat('roof_ridge'); M_wood=mat('wood_dark'); M_pave=mat('pave')
def newmesh(name,verts,faces,matname,smooth=False):
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.update(); me.materials.append(mat(matname))
    if smooth:
        for p in me.polygons: p.use_smooth=True
    ob=bpy.data.objects.new(name,me); coll.objects.link(ob); return ob
def add_box(name,cx,cy,cz,sx,sy,sz,matname,bevel=0.0,rot_x=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(cx,cy,cz))
    o=bpy.context.object; o.name=name; o.scale=(sx,sy,sz); o.rotation_euler.x=rot_x
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if matname: o.data.materials.append(mat(matname))
    if bevel>0:
        md=o.modifiers.new('bv','BEVEL'); md.width=bevel; md.segments=2; md.limit_method='ANGLE'; md.angle_limit=math.radians(40)
        bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier=md.name)
    return o
X0=-28.6; YS,YE=24.4,32.2; ZB,ZT=-0.2,3.4
MOON=(28.45,1.16,1.12); WIN_N=(31.55,1.75,0.575); WIN_S=(25.2,1.75,0.575)
# 4.1 实体墙身布尔开洞
wallob=add_box('WmWall_Body',X0,(YS+YE)/2,(ZB+ZT)/2,0.5,YE-YS,ZT-ZB,'plaster',0)
for (yc,zc,R) in (MOON,WIN_N,WIN_S):
    bpy.ops.mesh.primitive_cylinder_add(vertices=128,radius=R,depth=1.6,location=(X0,yc,zc),rotation=(0,math.pi/2,0))
    cut=bpy.context.object
    md=wallob.modifiers.new('cut','BOOLEAN'); md.operation='DIFFERENCE'; md.object=cut; md.solver='EXACT'
    bpy.context.view_layer.objects.active=wallob; bpy.ops.object.modifier_apply(modifier=md.name)
    bpy.data.objects.remove(cut,do_unlink=True)
md=wallob.modifiers.new('bv','BEVEL'); md.width=0.022; md.segments=2; md.limit_method='ANGLE'; md.angle_limit=math.radians(35)
bpy.ops.object.modifier_apply(modifier=md.name)
# 4.2 墙脚石基座（分块倒角、门洞处断开+石门槛）
ys=YS-0.1
blocks=[(24.3,27.28),(29.62,31.15),(31.15,32.3)]
for bi,(a,b) in enumerate(blocks):
    n=max(1,round((b-a)/0.78)); step=(b-a)/n
    for k in range(n):
        cy=a+(k+0.5)*step; add_box('WmWall_Plinth_%d_%d'%(bi,k),X0,cy,0.20,0.68,step-0.016,0.84,'stone_wall',0.028)
        add_box('WmWall_PlinthCap_%d_%d'%(bi,k),X0,cy,0.655,0.76,step-0.012,0.105,'stone_base',0.02)
add_box('WmWall_Threshold',X0,28.45,-0.075,0.86,2.16,0.18,'stone_base',0.025)
# 4.3 腰线（双线脚）
add_box('WmWall_BandA',X0,(YS+YE)/2,2.505,0.575,YE-YS+0.04,0.075,'plaster',0.015)
add_box('WmWall_BandB',X0,(YS+YE)/2,2.585,0.615,YE-YS+0.08,0.055,'plaster',0.012)
add_box('WmWall_BandC',X0,(YS+YE)/2,2.64,0.56,YE-YS+0.02,0.04,'stone_base',0.008)
# 4.4 壁柱（分段处与两端）
for yi in (24.42,26.0,30.9,32.18):
    add_box('WmWall_Pil_%s'%str(yi).replace('.','_'),X0+0.262,yi,2.04,0.09,0.17,2.70,'plaster',0.018)
    add_box('WmWall_PilCap_%s'%str(yi).replace('.','_'),X0+0.27,yi,3.36,0.13,0.22,0.09,'stone_base',0.012)
    add_box('WmWall_PilBase_%s'%str(yi).replace('.','_'),X0+0.27,yi,0.74,0.14,0.22,0.16,'stone_base',0.015)
# 4.5 月洞门砖券圈（32 块弧形券砖，带灰缝缝）
XF=-28.35  # 墙面朝镜头面
def arc_ring_wedges(name,yc,zc,r1,r2,x0,x1,n=32,gap=0.012):
    V=[];F=[]
    for i in range(n):
        a0=2*math.pi*i/n+gap/2/r2; a1=2*math.pi*(i+1)/n-gap/2/r2
        sub=2
        pts=[]
        for j in range(sub+1):
            a=a0+(a1-a0)*j/sub; pts.append((math.cos(a),math.sin(a)))
        b=len(V)
        for (cx,sx) in pts: V.append((x0,yc+r1*cx,zc+r1*sx))
        for (cx,sx) in pts: V.append((x0,yc+r2*cx,zc+r2*sx))
        for (cx,sx) in pts: V.append((x1,yc+r2*cx,zc+r2*sx))
        for (cx,sx) in pts: V.append((x1,yc+r1*cx,zc+r1*sx))
        m=sub+1
        for j in range(sub):
            # inner face, outer face, front, back
            F.append((b+j,b+j+1,b+m+j+1,b+m+j))
            F.append((b+m+j,b+m+j+1,b+3*m+j+1,b+3*m+j))
            F.append((b+j,b+3*m+j,b+3*m+j+1,b+j+1))
            F.append((b+m+j,b+2*m+j,b+2*m+j+1,b+m+j+1))
        # end caps
        F.append((b,b+m,b+2*m,b+3*m)); F.append((b+sub,b+3*m+sub,b+2*m+sub,b+m+sub))
    ob=newmesh(name,V,F,'stone_base',False)
    md=ob.modifiers.new('bv','BEVEL'); md.width=0.008; md.segments=2; md.limit_method='ANGLE'; md.angle_limit=math.radians(35)
    bpy.context.view_layer.objects.active=ob; bpy.ops.object.modifier_apply(modifier=md.name)
    return ob
arc_ring_wedges('WmWall_MoonBrickRing',MOON[0],MOON[1],MOON[2]+0.005,MOON[2]+0.135,XF-0.02,XF+0.075,36,0.013)
# 4.6 漏窗圆框（圆环线脚）
for tag,(yc,zc,R) in (('N',WIN_N),('S',WIN_S)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R+0.035,minor_radius=0.060,major_segments=48,minor_segments=12,location=(XF+0.015,yc,zc),rotation=(0,math.pi/2,0))
    o=bpy.context.object; o.name='WmWall_WinRing_'+tag; o.scale.x=1.25; o.data.materials.append(mat('stone_base'))
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
# 4.7 漏窗棂条：S=冰裂纹随机弦网，N=八角套环景窗
def add_bar_yz(name,xc,yc,zc,dy,dz,width,depth,matname):
    L=math.hypot(dy,dz); uy,uz=dy/L,dz/L; py,pz=-uz,uy
    pts=[]; hy=width/2; hd=depth/2; hl=L/2
    ys=[yc-uy*hl, yc+uy*hl]; zs_base=[zc-uz*hl, zc+uz*hl]
    V=[];F=[]
    for x in (xc-hd,xc+hd):
        for s in (-1,1):
            for t in (-1,1):
                # not used
                pass
    V=[]
    for x in (xc-hd,xc+hd):
        for (tt,ss) in ((-1,-1),(-1,1),(1,-1),(1,1)):
            V.append((x, yc+uy*tt*hl+py*ss*hy, zc+uz*tt*hl+pz*ss*hy))
    F=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    ob=newmesh(name,V,F,matname,False)
    return ob
rng=random.Random(88)
# S 冰裂纹：随机弦+连接弧点
yc,zc,R=WIN_S; Ri=R-0.035
bars=[]
for i in range(9):
    ang=rng.uniform(0,math.pi); d=rng.uniform(-0.60,0.60)*Ri
    L=math.sqrt(max(Ri*Ri-d*d,0.001))
    # direction in YZ
    dy,dz=math.cos(ang),math.sin(ang)
    cy_,cz_=yc - math.sin(ang)*d, zc + math.cos(ang)*d
    add_bar_yz('WmWall_Lattice_S_crack_%d'%i,XF+0.008,cy_,cz_,dy*L*2,dz*L*2,0.032,0.055,'wood_dark')
# 冰裂纹外圈内枝：12 段短斜枝
for i in range(10):
    ang=rng.uniform(0,6.28); r1=rng.uniform(0.10,0.28)*Ri; r2=rng.uniform(0.55,0.92)*Ri; a2=ang+rng.uniform(-0.5,0.5)
    p1=(yc+r1*math.cos(ang),zc+r1*math.sin(ang)); p2=(yc+r2*math.cos(a2),zc+r2*math.sin(a2))
    add_bar_yz('WmWall_Lattice_S_branch_%d'%i,XF+0.008,p1[0],p1[1],p2[0]-p1[0],p2[1]-p1[1],0.030,0.052,'wood_dark')
# N 八角套环景窗
yc,zc,R=WIN_N; Ri=R-0.035
# 外环（木环）
bpy.ops.mesh.primitive_torus_add(major_radius=Ri-0.045,minor_radius=0.028,major_segments=40,minor_segments=8,location=(XF+0.02,yc,zc),rotation=(0,math.pi/2,0))
o=bpy.context.object; o.name='WmWall_Lattice_N_outerRing'; o.scale.x=1.3; o.data.materials.append(mat('wood_dark'))
# 中环
bpy.ops.mesh.primitive_torus_add(major_radius=0.21,minor_radius=0.022,major_segments=32,minor_segments=8,location=(XF+0.02,yc,zc),rotation=(0,math.pi/2,0))
o=bpy.context.object; o.name='WmWall_Lattice_N_innerRing'; o.scale.x=1.3; o.data.materials.append(mat('wood_dark'))
# 中心小环
bpy.ops.mesh.primitive_torus_add(major_radius=0.075,minor_radius=0.018,major_segments=24,minor_segments=8,location=(XF+0.02,yc,zc),rotation=(0,math.pi/2,0))
o=bpy.context.object; o.name='WmWall_Lattice_N_centerRing'; o.scale.x=1.3; o.data.materials.append(mat('wood_dark'))
# 八角 + 八角顶点向外辐射 + 错位小方框
r_oct=0.21/math.cos(math.pi/8)
octp=[(yc+r_oct*math.cos(math.pi/8+i*math.pi/4),zc+r_oct*math.sin(math.pi/8+i*math.pi/4)) for i in range(8)]
def bar_between(name,p1,p2,w,d): add_bar_yz(name,XF+0.02,p1[0],p1[1],p2[0]-p1[0],p2[1]-p1[1],w,d,'wood_dark')
for i in range(8):
    bar_between('WmWall_Lattice_N_oct_%d'%i,octp[i],octp[(i+1)%8],0.026,0.05)
    # outer spoke from oct vertex to outer ring along radial
    ro=(Ri-0.07); a=math.pi/8+i*math.pi/4
    p2=(yc+ro*math.cos(a),zc+ro*math.sin(a)); bar_between('WmWall_Lattice_N_spoke_%d'%i,octp[i],p2,0.024,0.048)
# inner square (rotated 22.5°) connecting midpoints near center ring
rs=0.14
sq=[(yc+rs*math.cos(math.pi/8+i*math.pi/2),zc+rs*math.sin(math.pi/8+i*math.pi/2)) for i in range(4)]
for i in range(4): bar_between('WmWall_Lattice_N_sq_%d'%i,sq[i],sq[(i+1)%4],0.022,0.048)
for i in range(4):
    a=math.pi/8+i*math.pi/2; bar_between('WmWall_Lattice_N_sqspoke_%d'%i,(yc+0.075*math.cos(a),zc+0.075*math.sin(a)),(yc+0.21*math.cos(a),zc+0.21*math.sin(a)),0.022,0.046)
# 4.8 墙顶真瓦：底板+两坡半圆筒瓦+瓦当+筒瓦脊+翘角
Y0=YS-0.06; Y1=YE+0.06; ycen=(Y0+Y1)/2; ylen=Y1-Y0
# 屋面板 cross-section prism
V=[];F=[]
prof=[(-0.42,3.44),(0.42,3.44),(0.42,3.52),(-0.42,3.52)]  # x rel to X0, z
# sloped surface quad prism: ridge z3.84, eave z3.52
ridge_z=3.84; eave_z=3.52; eave_x=0.42
V=[(X0-eave_x,Y0,3.46),(X0+eave_x,Y0,3.46),(X0+eave_x,Y0,eave_z),(X0,Y0,ridge_z),(X0-eave_x,Y0,eave_z),
   (X0-eave_x,Y1,3.46),(X0+eave_x,Y1,3.46),(X0+eave_x,Y1,eave_z),(X0,Y1,ridge_z),(X0-eave_x,Y1,eave_z)]
F=[(0,1,2,3),(3,2,7,8),(0,3,4),(0,4,9,5),(4,3,8,9),(5,9,8,6),(6,7,8,9),(1,6,7,2),(1,0,5,6),(2,7,8,3)]
newmesh('WmWall_RoofBase',V,F,'roof_slate',False)
# tube tiles single mesh
rng=random.Random(5)
TV=[];TF=[]
def tube_tile(sign,ycol):
    # slope from ridge (X0, ridge_z) to eave (X0+sign*eave_x, eave_z)
    p0=Vector((X0,ycol,ridge_z+0.012)); p1=Vector((X0+sign*(eave_x+0.03),ycol,eave_z+0.012))
    d=(p1-p0); L=d.length; d.normalize()
    n=Vector((-d.z,0,d.x))*sign; n.normalize()
    if n.z<0: n=-n
    r=0.060
    for seg,(t0,t1) in enumerate(((0.02,0.55),(0.48,1.0))):
        a=p0+d*(L*t0); b=p0+d*(L*t1); base=len(TV); m=8
        for k in range(m+1):
            a2=-math.pi/2+math.pi*k/m
            off=n*(r*math.cos(a2))+Vector((0,r*math.sin(a2),0))
            TV.append(tuple(a+off)); TV.append(tuple(b+off))
        for k in range(m):
            TF.append((base+2*k,base+2*k+2,base+2*k+3,base+2*k+1))
for sign in (-1,1):
    ncols=int(ylen/0.165)
    for c in range(ncols+1):
        ycol=Y0+c*ylen/ncols
        tube_tile(sign,ycol)
        # 瓦当 disc at eave
        p1=Vector((X0+sign*(eave_x+0.03),ycol,eave_z+0.012))
        d=Vector((sign*(eave_x+0.03),0,eave_z+0.012-ridge_z+0.012)); # approx
# make tiles object
tiles=newmesh('WmWall_RoofTiles',TV,[tuple(f) for f in TF],'roof_rib',True)
# wadang discs merged mesh
DV=[];DF=[]; nd=14
def disc(center,normal,r,depth):
    n=Vector(normal).normalized(); up=Vector((0,1,0)); u=n.cross(up); 
    if u.length<1e-4: u=Vector((1,0,0))
    u.normalize(); v=n.cross(u).normalized()
    base=len(DV)
    for k in range(nd):
        a=2*math.pi*k/nd; off=(u*math.cos(a)+v*math.sin(a))*r
        DV.append(tuple(center+off)); DV.append(tuple(center+off+n*depth))
    c0=len(DV); DV.append(tuple(center)); DV.append(tuple(center+n*depth))
    for k in range(nd):
        k2=(k+1)%nd
        DF.append((base+2*k,base+2*k2,base+2*k2+1,base+2*k+1))
        DF.append((base+2*k2,base+2*k,c0+1,c0))  # back cap
        DF.append((base+2*k,base+2*k2,c0))      # front face simple
for sign in (-1,1):
    ncols=int(ylen/0.165)
    for c in range(ncols+1):
        ycol=Y0+c*ylen/ncols
        p1=Vector((X0+sign*(eave_x+0.03),ycol,eave_z+0.012))
        d=Vector((sign*(eave_x+0.03),0,eave_z-ridge_z)); d.normalize()
        disc(p1+d*0.005,d,0.066,0.035)
dang=newmesh('WmWall_Wadang',DV,[tuple(f) for f in DF],'roof_ridge',False)
# ridge tube along Y
RV=[];RF=[]
def append_cyl_y(cx,cz,y0,y1,r,ns=14,nseg=12):
    base=len(RV)
    for i in range(nseg+1):
        y=y0+(y1-y0)*i/nseg
        for k in range(ns):
            a=2*math.pi*k/ns; RV.append((cx+r*math.cos(a),y,cz+r*math.sin(a)))
    for i in range(nseg):
        for k in range(ns):
            k2=(k+1)%ns; RF.append((base+i*ns+k,base+i*ns+k2,base+(i+1)*ns+k2,base+(i+1)*ns+k))
append_cyl_y(X0,ridge_z+0.075,Y0-0.12,Y1+0.12,0.085)
newmesh('WmWall_Ridge',RV,RF,'roof_ridge',True)
# 翘角（两端上翘吻兽简化曲线）
def horn(yend,diry):
    V=[];F=[]
    pts=[]; n=8
    for i in range(n+1):
        t=i/n; ang=t*1.25
        yy=yend+diry*(0.05+0.38*t); zz=ridge_z+0.08+0.22*math.sin(ang*0.8)
        r=0.085*(1-0.75*t)+0.015
        pts.append((yy,zz,r))
    ns=8; base=0
    for (yy,zz,r) in pts:
        for k in range(ns):
            a=2*math.pi*k/ns; V.append((X0+r*math.cos(a),yy,zz+r*math.sin(a)))
    for i in range(n):
        for k in range(ns):
            k2=(k+1)%ns; F.append((i*ns+k,i*ns+k2,(i+1)*ns+k2,(i+1)*ns+k))
    newmesh('WmWall_Horn_'+('N' if diry>0 else 'S'),V,F,'roof_ridge',True)
horn(Y1,1); horn(Y0,-1)
# 4.9 墙前石灯：复用真实石灯高模
sl=bpy.data.objects.get('RealBK_slantern_A')
if sl:
    for k,yy in enumerate((26.6,30.3)):
        ob=sl.copy(); coll.objects.link(ob); ob.name='WmWall_StoneLantern_%d'%k
        # estimate old pos & place by delta to target foot
        old=sl.matrix_world.translation.copy()
        tgt=Vector((-27.82,yy,sl.location.z if False else old.z))
        ob.matrix_world=Matrix.Translation((tgt.x-old.x,tgt.y-old.y,0)) @ sl.matrix_world
        ob.scale=ob.scale*0.9
print('WALL_REBUILD_DONE')
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('SAVED',OUT)
