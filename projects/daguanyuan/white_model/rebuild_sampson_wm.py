import bpy, bmesh, sys, math, random, os, time
from mathutils import Vector, Matrix, noise
T0=time.time(); random.seed(23)
ROOT='/home/user/Doubao/chats/38454122521460994/blender-daguanyuan'
SRC=ROOT+'/daguanyuan_wm.blend'
OUT=ROOT+'/daguanyuan_sampson.blend'
JIUYE='/home/user/Doubao/chats/38454122521460994/tools/jiuye-yingzao'

bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.unit_settings.system='METRIC'
def newcol(name):
    c=bpy.data.collections.new(name); sc.collection.children.link(c); return c
C_ARCH=newcol('Arch_New'); C_TER=newcol('Terrace'); C_STAIR=newcol('Stairs_Balustrade')
C_TERR=newcol('Terrain'); C_WATER=newcol('Water'); C_ROCK=newcol('Rockery'); C_TREE=newcol('Trees'); C_PLANT=newcol('ShorePlants'); C_PAD=newcol('Pads'); C_DETAIL=newcol('Details')
clay=bpy.data.materials.new('ClayGrey'); clay.diffuse_color=(0.62,0.60,0.56,1); clay.use_nodes=True
bs=clay.node_tree.nodes.get('Principled BSDF')
if bs: bs.inputs['Base Color'].default_value=(0.62,0.60,0.56,1); bs.inputs['Roughness'].default_value=0.78

def smoothstep(t):
    t=max(0.0,min(1.0,t)); return t*t*(3-2*t)
def shore_y(x):
    n=noise.noise(Vector((x*0.055,1.7,0.3)))
    return -14.9 - 0.0105*x*x + 0.9*n
def terrain_z(x,y):
    ax=abs(x)
    sy=shore_y(x); d=y-sy
    if d<=0:
        return -0.45 - min(0.02*(-d),0.6)
    yf=-8.2 if ax<=12.9 else -7.7
    span=max(5.0,yf-sy)
    t=smoothstep(d/span)
    base=0.02+1.08*t
    side=smoothstep((ax-27.5)/10.0)
    side_h=1.55*smoothstep((y+27.0)/20.0)*side
    back=smoothstep((y-12.0)/30.0)*4.6
    n=noise.noise(Vector((x*0.065,y*0.065,0.4)))+0.5
    bumps=0.42*n*t
    z=base+side_h+back+bumps
    # keep the central stair corridor low and natural under the stone steps
    if y<-6.5 and ax<10.5:
        corr=1.0-smoothstep((ax-5.8)/3.2)
        zc=-0.35+max(0.0,y+15.5)*0.12
        z=z*(1-corr)+zc*corr
    # flatten under terrace cores
    if ax<12.9 and -8.2<y<13.6:
        z=min(z,1.25)
    elif 12.9<=ax<28.8 and -7.7<y<13.6:
        z=min(z,0.92)
    return z

# ---------- jiuye architecture ----------
sys.path.insert(0,JIUYE)
from jiuye_yingzao import catalog
def gen_arch(name,key,style,seed,loc,over):
    c=newcol(name)
    r=catalog.generate(key,style,seed=seed,lod=0,collection=c,**over)
    r.location=loc; bpy.context.view_layer.update()
    print('ARCH',name,key,style,seed,'verts',sum(len(o.data.vertices) for o in c.objects if o.type=='MESH'))
    return c
gen_arch('Arch_Tower','louge','jiangnan',3,(0.0,5.0,1.90),{'floors':3})
gen_arch('Arch_LeftHall','tingtang','jiangnan',4,(-20.5,5.2,1.15),{'bays':3})
gen_arch('Arch_RightHall','tingtang','jiangnan',6,(20.5,5.2,1.15),{'bays':3})

# ---------- template meshes ----------
def obj_from_bm(bm,name,col,smooth=False):
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons: p.use_smooth=True
    me.materials.append(clay)
    ob=bpy.data.objects.new(name,me); col.objects.link(ob); return ob
def add_cube_bm(bm,sx,sy,sz,loc=(0,0,0),bev=0.0,seg=1,rotz=0.0):
    tmp=bmesh.new(); bmesh.ops.create_cube(tmp,size=1.0)
    bmesh.ops.scale(tmp,vec=(sx,sy,sz),verts=tmp.verts)
    if rotz: bmesh.ops.rotate(tmp,cent=(0,0,0),matrix=Matrix.Rotation(rotz,3,'Z'),verts=tmp.verts)
    bmesh.ops.translate(tmp,vec=loc,verts=tmp.verts)
    if bev>0: bmesh.ops.bevel(tmp,geom=list(tmp.edges),offset=bev,segments=seg,affect='EDGES')
    me=bpy.data.meshes.new('tmp'); tmp.to_mesh(me); tmp.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
def add_cyl_bm(bm,r1,r2,h,segs,loc,rotz=0.0):
    tmp=bmesh.new(); bmesh.ops.create_cone(tmp,cap_ends=True,cap_tris=False,segments=segs,radius1=r1,radius2=r2,depth=h)
    if rotz: bmesh.ops.rotate(tmp,cent=(0,0,0),matrix=Matrix.Rotation(rotz,3,'Z'),verts=tmp.verts)
    bmesh.ops.translate(tmp,vec=loc,verts=tmp.verts)
    me=bpy.data.meshes.new('tmp'); tmp.to_mesh(me); tmp.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
def inst(mesh,name,col,loc,scale=(1,1,1),rotz=0.0):
    ob=bpy.data.objects.new(name,mesh); ob.location=loc; ob.scale=scale; ob.rotation_euler[2]=rotz; col.objects.link(ob); return ob

bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1.0)
bmesh.ops.bevel(bm,geom=list(bm.edges),offset=0.055,segments=2,affect='EDGES')
m_block=bpy.data.meshes.new('Tpl_StoneBlock'); bm.to_mesh(m_block); bm.free(); m_block.materials.append(clay)

bm=bmesh.new()
add_cube_bm(bm,0.44,0.44,0.15,(0,0,0.075),0.018)
add_cyl_bm(bm,0.21,0.21,0.10,8,(0,0,0.20))
add_cyl_bm(bm,0.145,0.145,0.62,8,(0,0,0.56))
add_cyl_bm(bm,0.18,0.18,0.055,12,(0,0,0.895))
add_cyl_bm(bm,0.205,0.12,0.10,12,(0,0,0.972))
add_cyl_bm(bm,0.125,0.035,0.20,12,(0,0,1.122))
add_cyl_bm(bm,0.055,0.008,0.085,10,(0,0,1.26))
m_post=bpy.data.meshes.new('Tpl_BalPost'); bm.to_mesh(m_post); bm.free(); m_post.materials.append(clay)
for p in m_post.polygons: p.use_smooth=True

bm=bmesh.new()
add_cube_bm(bm,2.02,0.17,0.12,(0,0,0.20),0.022)
add_cube_bm(bm,2.02,0.18,0.14,(0,0,1.02),0.025)
add_cube_bm(bm,1.96,0.095,0.68,(0,0,0.60),0.018)
for sy in (-1,1):
    y=sy*0.062
    add_cube_bm(bm,1.78,0.03,0.065,(0,y,0.31),0.012)
    add_cube_bm(bm,1.78,0.03,0.065,(0,y,0.88),0.012)
    for sx in (-1,1): add_cube_bm(bm,0.07,0.03,0.57,(sx*0.86,y,0.595),0.012)
    add_cyl_bm(bm,0.215,0.215,0.035,20,(0,y,0.60))
    add_cyl_bm(bm,0.145,0.145,0.055,20,(0,y,0.60))
    add_cyl_bm(bm,0.075,0.045,0.065,12,(0,y,0.60))
    for sx in (-1,1):
        for sz in (-1,1): add_cyl_bm(bm,0.075,0.045,0.035,12,(sx*0.48,y,0.60+sz*0.135))
m_panel=bpy.data.meshes.new('Tpl_BalPanel'); bm.to_mesh(m_panel); bm.free(); m_panel.materials.append(clay)
for p in m_panel.polygons: p.use_smooth=True

bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1.0); bmesh.ops.bevel(bm,geom=list(bm.edges),offset=0.035,segments=2,affect='EDGES')
m_tile=bpy.data.meshes.new('Tpl_Paving'); bm.to_mesh(m_tile); bm.free(); m_tile.materials.append(clay)

def box_mesh_obj(name,dims,loc,col,bev=0.03):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1.0); bmesh.ops.scale(bm,vec=dims,verts=bm.verts)
    if bev>0: bmesh.ops.bevel(bm,geom=list(bm.edges),offset=bev,segments=2,affect='EDGES')
    bmesh.ops.translate(bm,vec=loc,verts=bm.verts)
    return obj_from_bm(bm,name,col,False)

# ---------- terraces: central high podium + two lower wing terraces ----------
Z_HI=1.90; Z_LO=1.15
box_mesh_obj('TerraceHigh_Core',(25.3,21.4,1.82),(0,2.7,0.94),C_TER,0.02)
box_mesh_obj('TerraceHigh_Top',(25.8,21.9,0.12),(0,2.72,1.84),C_TER,0.025)
for sx in (-1,1):
    cx=sx*20.95
    box_mesh_obj(f'TerraceLow_Core_{sx}',(15.6,21.2,1.02),(cx,2.95,0.53),C_TER,0.02)
    box_mesh_obj(f'TerraceLow_Top_{sx}',(15.8,21.4,0.09),(cx,2.95,1.105),C_TER,0.02)

def masonry_line(name,axis,fixed,start,end,z_bottom,n_courses,col,face_sign):
    ch=0.355; idx=0
    for c in range(n_courses):
        z=z_bottom+ch*(c+0.5)
        pos=start-0.18*((c)%2) if c%2 else start
        while pos<end-0.05:
            bl=random.uniform(0.70,1.28)
            if pos+bl>end-0.22: bl=end-pos
            if bl<0.25: break
            if pos<start-0.01:
                cut=min(bl,start-pos); pos+=cut; bl-=cut; continue
            center=pos+bl/2
            inset=0.045*(n_courses-1-c)
            if axis=='x': loc=(center,fixed+face_sign*inset,z); sca=(bl-0.02,0.50,ch-0.02)
            else: loc=(fixed+face_sign*inset,center,z); sca=(0.50,bl-0.02,ch-0.02)
            inst(m_block,f'{name}_{c}_{idx}',col,loc,sca,rotz=random.uniform(-0.006,0.006))
            idx+=1; pos+=bl
# central high podium walls
masonry_line('HiWall_Front','x',-8.2,-12.9,12.9,0.10,5,C_TER,-1)
masonry_line('HiWall_L','y',-12.9,-8.2,13.5,0.10,5,C_TER,-1)
masonry_line('HiWall_R','y',12.9,-8.2,13.5,0.10,5,C_TER,1)
# low wing terrace walls
for sx in (-1,1):
    x0,x1=(-28.8,-13.1) if sx<0 else (13.1,28.8)
    masonry_line(f'LoWall_Front_{sx}','x',-7.7,x0,x1,0.08,3,C_TER,-1)
    xf=sx*28.8
    masonry_line(f'LoWall_Out_{sx}','y',xf,-7.7,13.5,0.08,3,C_TER,sx)
    masonry_line(f'LoWall_In_{sx}','y',sx*13.1,-7.7,13.5,0.08,3,C_TER,sx)
# coping stones: high front with stair gap, side edges, low front
def copings_x(name,x0,x1,y,z):
    x=x0; i=0
    while x<x1-0.05:
        w=min(1.1,x1-x); inst(m_block,f'{name}_{i}',C_TER,(x+w/2,y,z),(w-0.025,0.64,0.14),0); x+=w; i+=1
def copings_y(name,x,y0,y1,z):
    y=y0; i=0
    while y<y1-0.05:
        w=min(1.1,y1-y); inst(m_block,f'{name}_{i}',C_TER,(x,y+w/2,z),(0.64,w-0.025,0.14),0); y+=w; i+=1
copings_x('CopingHiF_L',-12.95,-5.30,-8.25,1.935)
copings_x('CopingHiF_R',5.30,12.95,-8.25,1.935)
copings_y('CopingHiL',-12.95,-8.25,13.5,1.935)
copings_y('CopingHiR',12.95,-8.25,13.5,1.935)
for sx in (-1,1):
    x0,x1=(-28.9,-13.05) if sx<0 else (13.05,28.9)
    copings_x(f'CopingLoF_{sx}',x0,x1,-7.75,1.185)
# corner quoin stones high front
for sx in (-1,1):
    for c in range(5):
        z=0.10+0.355*(c+0.5); w=0.80 if c%2==0 else 0.60
        inst(m_block,f'QuoinHi_{sx}_{c}',C_TER,(sx*12.88,-8.22+0.03*c,z),(w,0.68,0.34),0)

def pave_region(x0,x1,y0,y1,z,name):
    row=0; y=y0
    while y<y1-0.2:
        dy=min(0.86,y1-y); x=x0-(0.55 if row%2 else 0.0); k=0
        while x<x1-0.15:
            dx=min(1.18,x1-x)
            if dx>0.35 and dy>0.25:
                inst(m_tile,f'{name}_{row}_{k}',C_TER,(x+dx/2,y+dy/2,z),(dx-0.018,dy-0.018,0.065),random.uniform(-0.01,0.01))
            x+=dx; k+=1
        y+=dy; row+=1
pave_region(-12.55,12.55,-8.0,-4.85,Z_HI+0.004,'PaveHiF')
for sx in (-1,1):
    xa,xb=(13.2,28.55) if sx>0 else (-28.55,-13.2)
    pave_region(xa,xb,-7.5,-6.7,Z_LO+0.004,f'PaveLoF_{sx}')

# ---------- grand stairs & landing ----------
STEP_N=10; RISE=1.62/STEP_N; RUN=0.38; W=9.4; TOP_Y=-8.22; TOP_Z=Z_HI; NOSE=0.035
for i in range(10):
    zt=TOP_Z-(i+0.5)*RISE; yc=TOP_Y-(i+0.5)*RUN
    for j,(off,sw) in enumerate([(-3.12,3.16),(0.0,3.16),(3.12,3.16)]):
        inst(m_block,f'Stair_{i}_{j}',C_STAIR,(off,yc,zt),(sw,RUN+NOSE,0.165),0)
for sx in (-1,1):
    for i in range(11):
        if i==0:
            ztop=TOP_Z-0.02; yc=TOP_Y+0.10; dy=0.55
        else:
            ztop=TOP_Z-i*RISE+0.20; yc=TOP_Y-i*RUN-0.03; dy=RUN+0.12
        h=max(0.28,ztop-0.02)
        inst(m_block,f'StairCheek_{sx}_{i}',C_STAIR,(sx*(W/2+0.40),yc,h/2+0.02),(0.82,dy,h),0)
# landing platform (top z=0.28)
box_mesh_obj('Landing_Core',(11.6,3.1,0.24),(0,-13.55,0.155),C_STAIR,0.03)
for j in range(2):
    for k in range(4):
        inst(m_block,f'LandingSlab_{j}_{k}',C_STAIR,(-4.05+k*2.70,-12.78-j*1.55,0.268),(2.62,1.50,0.085),0)
for k in range(7):
    inst(m_block,f'LandingCurb_{k}',C_STAIR,(-4.8+k*1.60,-15.02,0.145),(1.54,0.42,0.25),0)

def add_balustrade(name,axis,fixed,a0,a1,zbase):
    length=a1-a0; n=max(1,round(length/2.2)); seg=length/n
    for i in range(n+1):
        t=a0+i*seg
        loc=(t,fixed,zbase) if axis=='x' else (fixed,t,zbase)
        inst(m_post,f'{name}_Post_{i}',C_STAIR,loc,(1,1,1),0 if axis=='x' else math.pi/2)
    for i in range(n):
        tmid=a0+(i+0.5)*seg
        loc=(tmid,fixed,zbase) if axis=='x' else (fixed,tmid,zbase)
        inst(m_panel,f'{name}_Panel_{i}',C_STAIR,loc,(seg/2.02,1,1),0 if axis=='x' else math.pi/2)
add_balustrade('Bal_HiF_L','x',-8.32,-12.55,-5.30,Z_HI)
add_balustrade('Bal_HiF_R','x',-8.32,5.30,12.55,Z_HI)
add_balustrade('Bal_HiL','y',-13.02,-7.55,9.5,Z_HI)
add_balustrade('Bal_HiR','y',13.02,-7.55,9.5,Z_HI)
for sx in (-1,1):
    for (yy,zz,ps) in [(TOP_Y+0.22,TOP_Z,1.18),(-8.22-10*RUN-0.15,0.28,1.12)]:
        inst(m_post,f'StairNewel_{sx}_{yy:.1f}',C_STAIR,(sx*(W/2+0.40),yy,zz),(ps,ps,ps),0)

# ---------- terrain & water ----------
x0,x1,y0,y1=-72,72,-50,54; nx,ny=139,101
verts=[]; faces=[]
for j in range(ny+1):
    y=y0+(y1-y0)*j/ny
    for i in range(nx+1):
        x=x0+(x1-x0)*i/nx
        jx=0.22*noise.noise(Vector((x*0.9,y*0.9,5.1))) if (0<i<nx and 0<j<ny) else 0.0
        jy=0.22*noise.noise(Vector((x*0.9+7.0,y*0.9,2.1))) if (0<i<nx and 0<j<ny) else 0.0
        verts.append((x+jx,y+jy,terrain_z(x+jx,y+jy)))
for j in range(ny):
    for i in range(nx):
        a=j*(nx+1)+i; faces.append((a,a+1,a+nx+2,a+nx+1))
me=bpy.data.meshes.new('Terrain_Mesh'); me.from_pydata(verts,[],faces); me.update(); me.materials.append(clay)
for p in me.polygons: p.use_smooth=True
C_TERR.objects.link(bpy.data.objects.new('Terrain_Main',me))
# gently rippled lake surface so grazing reflections break up like real water
wx0,wx1,wy0,wy1=-62.0,62.0,-82.0,-4.0; wnx,wny=248,156
wv=[]; wf=[]
for j in range(wny+1):
    y=wy0+(wy1-wy0)*j/wny
    for i in range(wnx+1):
        x=wx0+(wx1-wx0)*i/wnx
        z=0.018*math.sin(0.62*x+0.48*y)+0.010*math.sin(1.45*x-0.92*y+1.3)+0.005*math.sin(2.6*x+1.9*y+0.4)
        wv.append((x,y,z))
for j in range(wny):
    for i in range(wnx):
        a=j*(wnx+1)+i; wf.append((a,a+1,a+wnx+2,a+wnx+1))
wm=bpy.data.meshes.new('Water_Mesh'); wm.from_pydata(wv,[],wf); wm.update(); wm.materials.append(clay)
for poly in wm.polygons: poly.use_smooth=True
C_WATER.objects.link(bpy.data.objects.new('Water_Lake',wm))
print('WATER_GRID',len(wv),len(wf))

# ---------- append high-poly assets from previous library ----------
src_map={'MASTER_island_tree_01':'RealTree_island_tree_01_01','MASTER_island_tree_02':'RealTree_island_tree_02_00','MASTER_island_tree_03':'RealTree_island_tree_03_06','MASTER_tree_small_02':'RealTree_tree_small_02_13','MASTER_slantern':'RealBK_slantern_A','MASTER_bk_taihu1':'RealBK_taihu1_A','MASTER_bk_taihu2':'RealBK_taihu2_B','MASTER_boulder_01':'RealRock_01','MASTER_rock_moss_set_01':'RealRock_02','MASTER_rock_moss_set_02':'RealRock_00','MASTER_water_lily_pad':'WmWaterLily_Pad_000','MASTER_shrub_02':'RealShrub_00','MASTER_fern_02':'RealFern_00','MASTER_grass_medium_01':'RealGrass_04','MASTER_grass_medium_02':'RealGrass_01'}
with bpy.data.libraries.load(SRC,link=False) as (df,dt):
    dt.objects=list(src_map.values())
loaded_objs=[o for o in dt.objects if o is not None]
MD={}
for o in loaded_objs:
    me=o.data; n=me.name
    if n not in src_map:
        for key,obn in src_map.items():
            if obn==o.name: n=key; me.name=key; break
    MD[n]=me; me.materials.clear(); me.materials.append(clay); me.use_fake_user=True
for o in loaded_objs: bpy.data.objects.remove(o,do_unlink=True)
print('LOADED meshes',len(MD),'MISSING',[k for k in src_map if k not in MD])

# 四类扫描树各做两份低频弯曲变形变体（仅改轮廓，不改材质与面数），减少同母树克隆感
tree_warp={}
for base_key in ('MASTER_island_tree_01','MASTER_island_tree_02','MASTER_island_tree_03','MASTER_tree_small_02'):
    base=MD.get(base_key)
    if base is None or len(base.vertices)==0: continue
    zs=[v.co.z for v in base.vertices]; zmin=min(zs); zmax=max(zs); H=max(zmax-zmin,1e-4)
    for wi,(amp,ph) in enumerate(((0.11,0.7),(0.15,2.6)), start=1):
        me=base.copy(); me.name=f'{base_key}_w{wi}'
        for v in me.vertices:
            t=(v.co.z-zmin)/H
            f=math.sin(math.pi*t)**1.15
            v.co.x += amp*f*math.sin(ph + 2.1*t)
            v.co.y += amp*0.55*f*math.cos(ph + 1.6*t)
            v.co.x += amp*0.22*f*math.sin(ph*1.7 + 5.0*t)
        me.materials.clear(); me.materials.append(clay); me.use_fake_user=True
        MD[me.name]=me; tree_warp.setdefault(base_key,[]).append(me.name)
print('TREE_WARP_VARIANTS',len(MD))

# trees: scales computed from local mesh height (tree_01 h5.0, tree_02 h3.4, tree_03 h2.6, small_02 h4.5)
trees=[
 ('MASTER_island_tree_03',-31.0,-9.0,8.2,0.5,0.25),
 ('MASTER_island_tree_02',-27.5,-13.5,5.8,1.7,0.25),
 ('MASTER_island_tree_01',-35.0,-7.0,4.9,2.4,0.25),
 ('MASTER_island_tree_02',-30.0,-17.0,5.6,2.9,0.25),
 ('MASTER_island_tree_03',-45.0,-15.5,7.5,1.1,0.25),
 ('MASTER_island_tree_02',-44.0,-2.0,5.8,0.4,0.25),
 ('MASTER_island_tree_01',-38.0,4.0,4.6,3.6,0.25),
 ('MASTER_island_tree_03',-38.0,12.0,7.5,2.0,0.25),
 ('MASTER_tree_small_02',-24.0,17.0,5.4,0.9,0.25),
 ('MASTER_island_tree_03',31.0,-9.0,8.2,2.8,0.25),
 ('MASTER_island_tree_02',27.5,-13.5,5.8,0.6,0.25),
 ('MASTER_island_tree_01',35.0,-7.0,4.9,1.2,0.25),
 ('MASTER_island_tree_02',30.0,-17.0,5.6,3.9,0.25),
 ('MASTER_island_tree_03',45.0,-15.5,7.5,4.4,0.25),
 ('MASTER_island_tree_02',44.0,-2.0,5.8,2.2,0.25),
 ('MASTER_island_tree_01',38.0,4.0,4.6,0.7,0.25),
 ('MASTER_island_tree_03',38.0,12.0,7.5,3.3,0.25),
 ('MASTER_tree_small_02',24.0,17.0,5.4,2.6,0.25),
 ('MASTER_tree_small_02',-11.5,18.5,5.0,1.5,0.25),
 ('MASTER_island_tree_02',-3.0,20.0,5.6,0.4,0.25),
 ('MASTER_tree_small_02',7.0,20.0,5.2,2.2,0.25),
 ('MASTER_island_tree_01',0.0,24.0,4.8,1.3,0.25),
 ('MASTER_tree_small_02',15.0,19.0,5.0,3.1,0.25),
 ('MASTER_island_tree_02',20.0,20.5,5.4,1.7,0.25),
 ('MASTER_island_tree_01',15.0,24.5,4.6,0.8,0.25),
 ('MASTER_island_tree_02',-18.0,21.0,5.2,2.5,0.25),
 ('MASTER_island_tree_01',-14.0,25.0,4.4,4.2,0.25),
 ('MASTER_island_tree_02',-24.0,-17.5,5.3,0.9,0.08),
 ('MASTER_island_tree_02',24.0,-17.5,5.3,2.2,0.08),
 ('MASTER_island_tree_02',-19.0,-22.0,5.6,1.4,-0.62),
 ('MASTER_island_tree_02',19.5,-22.5,5.4,3.6,-0.62),
]
# 每种树在原母树与两份弯曲变体之间轮换，并叠加轻微非等比缩放与朝向差异
tcount={}
for i,(mn,x,y,s,rz,sink) in enumerate(trees):
    if mn not in MD: continue
    vs=[mn]+tree_warp.get(mn,[]); k=tcount.get(mn,0); tcount[mn]=k+1; mn2=vs[k%len(vs)]
    sy=s*(0.93+0.14*((i*7)%5)/4.0); sz=s*(0.98+0.06*((i*3)%4)/3.0)
    inst(MD[mn2],f'Tree_{i:02d}',C_TREE,(x,y,terrain_z(x,y)-sink),(s,sy,sz),rz)
print('TREE_VARIANT_USE',tcount)

# taihu peak clusters flanking stairs/podium and wing terraces
rocks=[
 ('MASTER_bk_taihu1',-8.7,-10.0,6.2,0.4,0.55),
 ('MASTER_bk_taihu2',-11.8,-9.3,5.3,2.3,0.50),
 ('MASTER_bk_taihu1',-15.8,-9.5,4.9,1.2,0.50),
 ('MASTER_bk_taihu2',-20.6,-9.2,6.2,0.5,0.60),
 ('MASTER_bk_taihu1',-25.8,-9.0,6.8,2.8,0.65),
 ('MASTER_bk_taihu2',-29.2,-10.6,5.8,1.7,0.60),
 ('MASTER_bk_taihu1',-32.0,-14.2,4.7,0.9,0.50),
 ('MASTER_bk_taihu2',-18.0,-12.6,4.1,4.1,0.45),
 ('MASTER_bk_taihu1',-24.2,-13.6,4.9,3.3,0.50),
 ('MASTER_bk_taihu1',8.8,-10.2,6.4,1.9,0.55),
 ('MASTER_bk_taihu2',11.9,-9.4,5.5,0.2,0.50),
 ('MASTER_bk_taihu1',15.9,-9.6,4.9,2.5,0.50),
 ('MASTER_bk_taihu2',20.7,-9.3,6.0,1.4,0.60),
 ('MASTER_bk_taihu1',25.9,-9.1,6.6,0.9,0.65),
 ('MASTER_bk_taihu2',29.4,-10.8,6.0,3.5,0.60),
 ('MASTER_bk_taihu1',32.5,-14.4,4.6,2.0,0.50),
 ('MASTER_bk_taihu2',18.2,-12.8,4.2,5.0,0.45),
 ('MASTER_bk_taihu1',24.4,-13.8,4.8,1.1,0.50),
]
for i,(mn,x,y,s,rz,sink) in enumerate(rocks):
    if mn not in MD: continue
    inst(MD[mn],f'Taihu_{i:02d}',C_ROCK,(x,y,max(terrain_z(x,y),-0.15)-sink),(s,s,s),rz)
# broad mossy outcrop slabs along bank
moss_slabs=[('MASTER_rock_moss_set_01',-13.0,-12.8,0.42,0.4),('MASTER_rock_moss_set_02',-21.5,-12.4,0.46,1.8),('MASTER_rock_moss_set_01',-30.0,-15.8,0.50,2.6),('MASTER_rock_moss_set_02',-39.0,-20.5,0.52,0.9),
 ('MASTER_rock_moss_set_01',13.2,-12.9,0.42,2.2),('MASTER_rock_moss_set_02',21.8,-12.5,0.46,0.6),('MASTER_rock_moss_set_01',30.4,-15.9,0.50,3.4),('MASTER_rock_moss_set_02',39.5,-20.6,0.52,1.5)]
for i,(mn,x,y,s,rz) in enumerate(moss_slabs):
    if mn in MD:
        inst(MD[mn],f'MossSlab_{i:02d}',C_ROCK,(x,y,max(terrain_z(x,y),-0.2)-0.20),(s,s,s),rz)
# extra bank rockery against podium/low-terrace fronts (align to competition rockery mass)
extra_rocks=[
 ('MASTER_boulder_01',-6.6,-9.35,1.35,0.4,0.35),('MASTER_boulder_01',-7.9,-9.15,1.65,1.9,0.40),
 ('MASTER_rock_moss_set_01',-9.4,-9.55,0.42,0.8,0.16),('MASTER_boulder_01',-10.7,-9.0,1.75,2.7,0.45),
 ('MASTER_rock_moss_set_02',-12.2,-9.45,0.42,1.4,0.16),('MASTER_bk_taihu2',-12.8,-10.1,3.1,0.7,0.45),
 ('MASTER_boulder_01',6.6,-9.35,1.45,2.2,0.35),('MASTER_boulder_01',7.9,-9.15,1.70,0.3,0.40),
 ('MASTER_rock_moss_set_02',9.4,-9.55,0.42,2.6,0.16),('MASTER_boulder_01',10.7,-9.0,1.75,1.1,0.45),
 ('MASTER_rock_moss_set_01',12.2,-9.45,0.42,3.3,0.16),('MASTER_bk_taihu2',12.8,-10.1,3.1,4.1,0.45),
 ('MASTER_boulder_01',-14.2,-8.4,1.2,0.2,0.26),('MASTER_boulder_01',-16.4,-8.2,1.45,1.2,0.32),
 ('MASTER_rock_moss_set_01',-18.8,-8.45,0.40,2.4,0.15),('MASTER_boulder_01',-21.0,-8.15,1.6,0.8,0.38),
 ('MASTER_rock_moss_set_02',-23.6,-8.4,0.44,1.9,0.16),('MASTER_boulder_01',-26.0,-8.2,1.55,3.1,0.36),
 ('MASTER_rock_moss_set_01',-28.4,-8.45,0.42,0.5,0.15),
 ('MASTER_boulder_01',14.2,-8.4,1.25,2.9,0.26),('MASTER_boulder_01',16.4,-8.2,1.50,1.5,0.32),
 ('MASTER_rock_moss_set_02',18.8,-8.45,0.40,0.4,0.15),('MASTER_boulder_01',21.0,-8.15,1.60,2.3,0.38),
 ('MASTER_rock_moss_set_01',23.6,-8.4,0.44,3.8,0.16),('MASTER_boulder_01',26.0,-8.2,1.55,0.9,0.36),
 ('MASTER_rock_moss_set_02',28.4,-8.45,0.42,2.1,0.15),
 ('MASTER_bk_taihu2',-10.1,-8.7,2.6,2.1,0.35),('MASTER_bk_taihu2',10.2,-8.7,2.6,0.8,0.35),
]
for i,(mn,x,y,s,rz,sink) in enumerate(extra_rocks):
    if mn in MD:
        inst(MD[mn],f'BankRockery_{i:02d}',C_ROCK,(x,y,max(terrain_z(x,y),-0.1)-sink),(s,s,s),rz)
# foreground rock islets carrying the two overhanging frame trees
for cx,cy in [(-19.0,-22.0),(19.5,-22.5)]:
    for j,(dx,dy,s,rz) in enumerate([(-1.8,0.6,2.5,0.4),(1.5,1.2,2.2,2.1),(0.2,-1.6,2.0,4.0),(2.4,-0.9,1.6,1.2),(-1.2,-1.8,1.7,3.1)]):
        if 'MASTER_boulder_01' in MD:
            inst(MD['MASTER_boulder_01'],f'IsletBoulder_{cx}_{j}',C_ROCK,(cx+dx,cy+dy,-0.35),(s,s,s*0.9),rz)
    for j,(dx,dy,s,rz) in enumerate([(0.0,0.0,0.46,0.7),(2.0,0.8,0.34,2.2)]):
        mn='MASTER_rock_moss_set_01' if j==0 else 'MASTER_rock_moss_set_02'
        if mn in MD:
            inst(MD[mn],f'IsletMoss_{cx}_{j}',C_ROCK,(cx+dx,cy+dy,-0.28),(s,s,s),rz)
# boulders along water edge
bms=['MASTER_boulder_01','MASTER_boulder_01','MASTER_rock_moss_set_02']
k=0
for sx in (-1,1):
    for xx in [7.6,9.8,12.2,15.0,18.5,22.0,25.5,29.0,33.0,37.5,42.0]:
        x=sx*xx+random.uniform(-0.5,0.5); y=shore_y(x)+random.uniform(-0.2,1.5)
        if abs(x)<7.2: continue
        s=random.uniform(0.9,2.0) if bms[k%3]=='MASTER_boulder_01' else random.uniform(0.28,0.42)
        mn=bms[k%3]
        if mn in MD:
            inst(MD[mn],f'ShoreBoulder_{k:02d}',C_ROCK,(x,y,max(terrain_z(x,y),-0.08)-0.28*s),(s,s,s),random.uniform(0,6.28))
        k+=1
# extra half-submerged rocks in water near banks
for kk in range(18):
    sx=-1 if kk%2==0 else 1; x=sx*random.uniform(8.5,42.0); y=shore_y(x)-random.uniform(0.2,2.2)
    if abs(x)<8.0: continue
    mn='MASTER_boulder_01' if kk%3 else 'MASTER_rock_moss_set_01'
    if mn in MD:
        s=random.uniform(0.7,1.45) if mn=='MASTER_boulder_01' else random.uniform(0.24,0.34)
        inst(MD[mn],f'WaterBoulder_{kk:02d}',C_ROCK,(x,y,-0.32*s),(s,s,s),random.uniform(0,6.28))

# shore plants & rock-base planting (corrected scales)
plant_meshes=['MASTER_shrub_02','MASTER_fern_02','MASTER_grass_medium_02','MASTER_grass_medium_01']
def plant_scale(mn):
    if mn=='MASTER_shrub_02': return random.uniform(0.55,0.95)
    if mn=='MASTER_fern_02': return random.uniform(1.6,2.3)
    if mn=='MASTER_grass_medium_01': return random.uniform(1.5,2.0)
    return random.uniform(1.5,2.1)
k=0
for sx in (-1,1):
    xs=[7.4,8.8,10.4,12.0,13.8,16.0,18.2,21.0,23.8,27.0,30.0,33.0,36.5,40.0,44.0]
    for xx in xs:
        x=sx*xx+random.uniform(-0.6,0.6); y=shore_y(x)+random.uniform(0.35,3.0)
        if terrain_z(x,y)<0.06: y+=1.2
        mn=plant_meshes[k%len(plant_meshes)]
        if mn in MD:
            s=plant_scale(mn)
            inst(MD[mn],f'ShorePlant_{k:02d}',C_PLANT,(x,y,terrain_z(x,y)-0.04),(s,s,s),random.uniform(0,6.28))
        k+=1
# extra fern/grass tufts tucked around taihu rock bases and low terrace front
for i,(mn,x,y,s,rz,sink) in enumerate(rocks):
    if i%2==0:
        for dxy in [(-1.3,0.9),(1.4,0.6)]:
            px=x+dxy[0]+random.uniform(-0.2,0.2); py=y+dxy[1]; mn2=plant_meshes[(i+1)%len(plant_meshes)]
            if mn2 in MD and terrain_z(px,py)>0.05:
                ss=plant_scale(mn2)*0.9
                inst(MD[mn2],f'RockPlant_{i}_{dxy[0]:.1f}',C_PLANT,(px,py,terrain_z(px,py)-0.03),(ss,ss,ss),random.uniform(0,6.28))
# ferns/grass tucked around the new bank rockery base
for i,(mn,x,y,s,rz,sink) in enumerate(extra_rocks):
    if i%2==0:
        for dx,dy in [(-0.9,0.55),(0.9,0.45)]:
            px=x+dx; py=y+dy; mn2=plant_meshes[(i+1)%len(plant_meshes)]
            if mn2 in MD and terrain_z(px,py)>0.05:
                ss=plant_scale(mn2)*0.88
                inst(MD[mn2],f'BankPlant_{i}_{dx:.1f}',C_PLANT,(px,py,terrain_z(px,py)-0.03),(ss,ss,ss),random.uniform(0,6.28))
for sx in (-1,1):
    for xx in [14.2,16.8,19.4,22.2,25.0,27.6]:
        x=sx*xx; y=-7.95+random.uniform(-0.25,0.25)
        mn2=plant_meshes[(k)%len(plant_meshes)]; k+=1
        if mn2 in MD:
            ss=plant_scale(mn2)*0.92
            inst(MD[mn2],f'WallPlant_{sx}_{xx}',C_PLANT,(x,y,terrain_z(x,y)-0.03),(ss,ss,ss),random.uniform(0,6.28))

# 落花落叶：水面、落脚平台与高台沿口散落小叶片，补点景生活层
flv=[(0,0.115,0.0),(0.048,0.032,0.006),(0.030,-0.060,-0.003),(0,-0.092,0.003),(-0.038,-0.052,-0.003),(-0.050,0.035,0.005),(0,0.005,0.010)]
flf=[(6,0,1),(6,1,2),(6,2,3),(6,3,4),(6,4,5),(6,5,0)]
flm=bpy.data.meshes.new('Tpl_FallenLeaf'); flm.from_pydata(flv,[],flf); flm.update(); flm.materials.append(clay)
rng_fl=random.Random(53); fli=0
for _ in range(46):
    sx=-1 if fli%2==0 else 1; xx=rng_fl.uniform(8.8,26.0); x=sx*xx
    y=shore_y(x)-rng_fl.uniform(0.35,2.2)
    if terrain_z(x,y)>-0.02: continue
    fls=rng_fl.uniform(0.7,1.45)
    ob=bpy.data.objects.new(f'FallenLeaf_{fli:02d}',flm); ob.location=(x,y,0.034); ob.rotation_euler[2]=rng_fl.uniform(0,6.28); ob.scale=(fls,fls,fls); C_PLANT.objects.link(ob); fli+=1
for _ in range(10):
    x=rng_fl.uniform(-4.4,4.4); y=rng_fl.uniform(-14.3,-12.6); fls=rng_fl.uniform(0.7,1.3)
    ob=bpy.data.objects.new(f'FallenLeaf_{fli:02d}',flm); ob.location=(x,y,0.313); ob.rotation_euler[2]=rng_fl.uniform(0,6.28); ob.scale=(fls,fls,fls); C_PLANT.objects.link(ob); fli+=1
for _ in range(8):
    sx=-1 if fli%2==0 else 1; x=sx*rng_fl.uniform(4.8,8.2); y=rng_fl.uniform(-7.9,-6.0); fls=rng_fl.uniform(0.65,1.2)
    ob=bpy.data.objects.new(f'FallenLeaf_{fli:02d}',flm); ob.location=(x,y,1.912); ob.rotation_euler[2]=rng_fl.uniform(0,6.28); ob.scale=(fls,fls,fls); C_PLANT.objects.link(ob); fli+=1
print('FALLEN_LEAVES',fli)

# 高模扫描石灯笼替换脚本石灯（来源库 RealBK_slantern_A/B，实测高度约 1.37m，放大 1.72 倍约 2.36m）
for sx,lkey,rot in ((-1,'MASTER_slantern',0.35),(1,'MASTER_slantern',-0.45)):
    if lkey in MD:
        mine=min(v.co.z for v in MD[lkey].vertices); ls=1.72
        lz=max(terrain_z(sx*7.4,-12.6),0.18)-mine*ls
        inst(MD[lkey],f'ScannedStoneLantern_{"L" if sx<0 else "R"}',C_DETAIL,(sx*7.4,-12.6,lz),(ls,ls,ls),rot)

# ---------- v17: tiered rockery piles, pebble shoals, terrace-edge shrubs, planter bonsai ----------
tier_rocks=[
 # 左侧主叠石：三层大卵石托起三峰太湖石，总高约 4-5m，围绕台阶左翼与高台转角
 ('MASTER_boulder_01',-16.4,-9.4,-0.68,2.9,0.4),('MASTER_boulder_01',-14.1,-9.3,-0.60,3.3,1.8),
 ('MASTER_boulder_01',-11.9,-9.2,-0.70,2.7,3.0),('MASTER_boulder_01',-15.2,-10.9,-0.82,2.3,0.9),
 ('MASTER_boulder_01',-12.8,-11.0,-0.85,2.1,2.4),('MASTER_bk_taihu1',-15.3,-9.8,0.75,7.2,0.7),
 ('MASTER_bk_taihu2',-13.1,-10.0,0.85,7.4,2.1),('MASTER_bk_taihu1',-11.3,-9.6,0.45,5.8,3.5),
 # 右侧主叠石
 ('MASTER_boulder_01',16.4,-9.4,-0.68,3.0,1.1),('MASTER_boulder_01',14.1,-9.3,-0.60,3.3,2.6),
 ('MASTER_boulder_01',11.9,-9.2,-0.70,2.7,4.0),('MASTER_boulder_01',15.2,-10.9,-0.82,2.4,1.7),
 ('MASTER_boulder_01',12.8,-11.0,-0.85,2.1,3.2),('MASTER_bk_taihu2',15.3,-9.8,0.85,7.4,1.4),
 ('MASTER_bk_taihu1',13.1,-10.0,0.75,7.2,2.8),('MASTER_bk_taihu1',11.3,-9.6,0.45,5.8,0.6),
 # 两配殿外侧小叠石，补岸线中段高低起伏
 ('MASTER_boulder_01',-22.0,-9.0,-0.55,2.4,1.2),('MASTER_boulder_01',-23.8,-9.2,-0.65,2.7,2.7),
 ('MASTER_bk_taihu1',-22.8,-9.6,0.5,6.0,2.2),
 ('MASTER_boulder_01',22.0,-9.0,-0.55,2.5,3.1),('MASTER_boulder_01',23.8,-9.2,-0.65,2.7,0.5),
 ('MASTER_bk_taihu2',22.8,-9.6,0.5,6.2,1.6),
]
for i,(mn,x,y,z,s,rz) in enumerate(tier_rocks):
    if mn in MD:
        inst(MD[mn],f'TierRockery_{i:02d}',C_ROCK,(x,y,z),(s,s,s),rz)
# 浅滩卵石带：沿水线稀疏散布小石，柔化硬质岸线
rng_pb=random.Random(37)
for k in range(18):
    sx=-1 if k%2==0 else 1; xx=rng_pb.uniform(8.8,29.0)
    x=sx*xx; y=shore_y(x)+rng_pb.uniform(-0.25,0.55)
    if 'MASTER_boulder_01' in MD and abs(x)>8.4:
        s=rng_pb.uniform(0.24,0.46)
        inst(MD['MASTER_boulder_01'],f'PebbleShoal_{k:02d}',C_ROCK,(x,y,max(terrain_z(x,y),-0.04)-0.06),(s,s,s),rng_pb.uniform(0,6.28))
# 配殿低台沿口灌木蕨草：贴在高台顶 z=1.15 的沿边，不进入通道
edge_x=[12.6,14.8,17.2,19.6,22.2,24.8,27.2]
kplant=0
for sx in (-1,1):
    for xx in edge_x:
        mn=plant_meshes[kplant%len(plant_meshes)]; kplant+=1
        if mn in MD:
            s=plant_scale(mn)*(0.72 if mn=='MASTER_shrub_02' else 0.82)
            inst(MD[mn],f'TerraceEdgePlant_{sx}_{xx:.1f}',C_PLANT,(sx*xx,-7.45,1.14),(s,s,s),random.uniform(0,6.28))
# 台阶叠石脚边补蕨草与低灌木
for k,(sx,xx) in enumerate([(-1,6.6),(-1,7.8),(-1,9.2),(-1,10.6),(1,6.6),(1,7.8),(1,9.2),(1,10.6),
                            (-1,13.8),(-1,16.0),(1,13.8),(1,16.0)]):
    mn=plant_meshes[k%len(plant_meshes)]
    if mn in MD:
        y=-11.15+random.uniform(-0.25,0.25); z=max(terrain_z(sx*xx,y),0.02)-0.04
        s=plant_scale(mn)*0.85
        inst(MD[mn],f'RockfootPlant_{k:02d}',C_PLANT,(sx*xx,y,z),(s,s,s),random.uniform(0,6.28))
# 台基墙脚与台阶侧缝小蕨草/苔草，软化硬墙脚与台阶边线
rng_cv=random.Random(71)
cv_pts=[]
for sx in (-1,1):
    for xx in [13.1,14.4,15.9,17.5,19.1,20.9,22.6,24.4,26.1,27.6]:
        cv_pts.append((sx*xx,-7.82))
    for xx in [5.65,5.95,6.25]:
        for yy in [-8.8,-9.7,-10.6,-11.5]:
            cv_pts.append((sx*xx,yy))
for ci,(cx,cy) in enumerate(cv_pts):
    mn=plant_meshes[(ci+1)%len(plant_meshes)]
    if mn in MD:
        s=plant_scale(mn)*rng_cv.uniform(0.30,0.46)
        z=max(terrain_z(cx,cy),0.03)-0.03
        inst(MD[mn],f'WallCreviceGrass_{ci:02d}',C_PLANT,(cx,cy,z),(s,s,s),rng_cv.uniform(0,6.28))

# 高台石花盆里的造型灌木
if 'MASTER_shrub_02' in MD:
    for sx in (-1,1):
        inst(MD['MASTER_shrub_02'],f'PlanterBonsai_{sx}',C_PLANT,(sx*6.4,-7.0,2.52),(0.62,0.62,0.54),0.6*sx)

# lily pads: sparse shallow coves near banks
rng=random.Random(11)
clusters=[(-14.5,1.5,14),(-24.0,1.8,12),(-34.0,1.6,10),(14.5,1.5,14),(24.0,1.8,12),(34.0,1.6,10)]
pid=0
if 'MASTER_water_lily_pad' in MD:
    for cx,spread,cnt in clusters:
        for _ in range(cnt):
            x=cx+rng.gauss(0,spread)
            if abs(x)<8.2: continue
            y=shore_y(x)-abs(rng.gauss(0,1.3))-0.15
            s=rng.uniform(0.38,0.58)
            z=0.024+0.093*s
            inst(MD['MASTER_water_lily_pad'],f'Pad_{pid:03d}',C_PAD,(x,y,z),(s,s,s),rng.uniform(0,6.28)); pid+=1
    # sparse foreground pads in shallow water near both lower corners
    for cx,cy,cnt in [(-8.0,-20.5,8),(-8.6,-24.2,8),(8.2,-20.8,8),(8.8,-24.5,8)]:
        for _ in range(cnt):
            x=cx+rng.gauss(0,0.72); y=cy+rng.gauss(0,1.05)
            if abs(x)<6.0 or terrain_z(x,y)>-0.04: continue
            s=rng.uniform(0.46,0.66); z=0.026+0.093*s
            inst(MD['MASTER_water_lily_pad'],f'PadFg_{pid:03d}',C_PAD,(x,y,z),(s,s,s),rng.uniform(0,6.28)); pid+=1
print('PADS',pid)

# ---------- extra hand-built details: gable bargeboards/medallions + broadleaf bough canopy ----------
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sampson_details import build_gable_details, build_bough_canopy
from sampson_windows import build_window_screens
from sampson_dougong import build_dougong
from sampson_guahuo import build_guahuo
from sampson_ornaments import build_ridge_ornaments
from sampson_eaves import build_eave_drips
from sampson_lotus import build_lotus
from sampson_stonedetails import build_stone_details
from sampson_vines import build_vines, build_hanging_vines
from sampson_hall_screens import build_hall_screens
from sampson_sceneprops import build_scene_props
from sampson_wooddetails import build_wood_details
from sampson_rooftiles import build_roof_tiles, build_roof_tile_courses
from sampson_stonetrims import build_stone_trims
build_gable_details(C_DETAIL,clay)
build_bough_canopy(C_TREE,C_DETAIL,clay)
build_window_screens(C_DETAIL,clay)
build_dougong(C_DETAIL,clay)
build_guahuo(C_DETAIL,clay)
build_ridge_ornaments(C_DETAIL,clay)
build_eave_drips(C_DETAIL,clay)
build_lotus(C_PLANT,clay,shore_y,terrain_z)
build_stone_details(C_STAIR,clay)
build_vines(C_DETAIL,clay)
build_hall_screens(C_DETAIL,clay)
build_scene_props(C_DETAIL,clay,terrain_z)
build_wood_details(C_DETAIL,clay)
build_hanging_vines(C_DETAIL,clay)
build_roof_tiles(clay)
build_roof_tile_courses(clay)
build_stone_trims(C_TER,clay)

# ---------- camera & lights ----------
camd=bpy.data.cameras.new('Cam_Hero'); cam=bpy.data.objects.new('Cam_Hero',camd); sc.collection.objects.link(cam)
cam.location=(0.6,-37.5,1.50); tgt=Vector((0.0,4.5,9.9))
cam.rotation_euler=(tgt-cam.location).to_track_quat('-Z','Y').to_euler(); camd.lens=26.5; camd.sensor_width=36; sc.camera=cam
sund=bpy.data.lights.new('SunKey','SUN'); sund.energy=2.0; so=bpy.data.objects.new('SunKey',sund); sc.collection.objects.link(so)
so.rotation_euler=(math.radians(52),0,math.radians(48))
for ob in bpy.data.objects:
    if ob.type=='MESH':
        if len(ob.data.materials)==0: ob.data.materials.append(clay)
        else:
            for i in range(len(ob.data.materials)): ob.data.materials[i]=clay
bpy.ops.wm.save_as_mainfile(filepath=OUT)
nv=sum(len(o.data.vertices) for o in bpy.data.objects if o.type=='MESH')
print('SAMPSON_BUILD_DONE objects',len([o for o in bpy.data.objects if o.type=='MESH']),'verts',nv,'t=%.1fs'%(time.time()-T0))
# ---------- 全园补齐（主景之后追加分园与盛期植被，输出 daguanyuan_full_white.blend） ----------
import runpy
HERE=os.path.dirname(os.path.abspath(__file__))
runpy.run_path(os.path.join(HERE,'extend_full_garden.py'),run_name='__main__')
runpy.run_path(os.path.join(HERE,'extend_full_garden_bloom.py'),run_name='__main__')
runpy.run_path(os.path.join(HERE,'extend_full_garden_spatial.py'),run_name='__main__')
runpy.run_path(os.path.join(HERE,'extend_full_garden_details.py'),run_name='__main__')
runpy.run_path(os.path.join(HERE,'extend_full_garden_sites.py'),run_name='__main__')
runpy.run_path(os.path.join(HERE,'extend_full_garden_v27.py'),run_name='__main__')
runpy.run_path(os.path.join(HERE,'extend_full_garden_v27b.py'),run_name='__main__')
runpy.run_path(os.path.join(HERE,'extend_full_garden_v27c.py'),run_name='__main__')
runpy.run_path(os.path.join(HERE,'extend_full_garden_v28.py'),run_name='__main__')
runpy.run_path(os.path.join(HERE,'extend_full_garden_v29.py'),run_name='__main__')
runpy.run_path(os.path.join(HERE,'extend_full_garden_v30.py'),run_name='__main__')
runpy.run_path(os.path.join(HERE,'extend_full_garden_v31.py'),run_name='__main__')
runpy.run_path(os.path.join(HERE,'extend_full_garden_v32.py'),run_name='__main__')
runpy.run_path(os.path.join(HERE,'extend_full_garden_v33.py'),run_name='__main__')
runpy.run_path(os.path.join(HERE,'extend_full_garden_v34.py'),run_name='__main__')
runpy.run_path(os.path.join(HERE,'extend_full_garden_v35.py'),run_name='__main__')
runpy.run_path(os.path.join(HERE,'extend_full_garden_v36.py'),run_name='__main__')
runpy.run_path(os.path.join(HERE,'extend_full_garden_v37.py'),run_name='__main__')
runpy.run_path(os.path.join(HERE,'extend_full_garden_v38.py'),run_name='__main__')
runpy.run_path(os.path.join(HERE,'extend_full_garden_v39.py'),run_name='__main__')
runpy.run_path(os.path.join(HERE,'extend_full_garden_v41.py'),run_name='__main__')
runpy.run_path(os.path.join(HERE,'extend_full_garden_v42.py'),run_name='__main__')
runpy.run_path(os.path.join(HERE,'extend_full_garden_v44.py'),run_name='__main__')
runpy.run_path(os.path.join(HERE,'finalize_white_model_v40.py'),run_name='__main__')
runpy.run_path(os.path.join(HERE,'uv_project_v45.py'),run_name='__main__')
