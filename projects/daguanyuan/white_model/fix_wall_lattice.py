import bpy, math, random
from mathutils import Vector
ROOT='/home/user/Doubao/chats/38454122521460994/blender-daguanyuan'; BLEND=ROOT+'/daguanyuan_wm.blend'
bpy.ops.wm.open_mainfile(filepath=BLEND); sc=bpy.context.scene; coll=sc.collection
for o in list(bpy.data.objects):
    if o.name.startswith('WmWall_Lattice_'): bpy.data.objects.remove(o,do_unlink=True)
M_wood=bpy.data.materials.get('wood_dark')
XF=-28.35; WIN_N=(31.55,1.75,0.575); WIN_S=(25.2,1.75,0.575)
def bar(name,p1,p2,width,depth,xc,matname='wood_dark'):
    yc=(p1[0]+p2[0])/2; zc=(p1[1]+p2[1])/2; dy=p2[0]-p1[0]; dz=p2[1]-p1[1]; L=math.hypot(dy,dz)
    uy,uz=dy/L,dz/L; py,pz=-uz,uy; hy=width/2; hd=depth/2; hl=L/2
    V=[]
    for x in (xc-hd,xc+hd):
        for (tt,ss) in ((-1,-1),(-1,1),(1,-1),(1,1)):
            V.append((x, yc+uy*tt*hl+py*ss*hy, zc+uz*tt*hl+pz*ss*hy))
    F=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); me.update(); me.materials.append(M_wood)
    ob=bpy.data.objects.new(name,me); coll.objects.link(ob); return ob
# ---- S window: 冰裂纹 random full chords + branches, staggered depth ----
rng=random.Random(2027); yc,zc,R=WIN_S; Ri=R-0.045
for i in range(12):
    ang=math.pi*(i+rng.uniform(-0.32,0.32))/12 + 0.15
    d=rng.uniform(-0.66,0.66)*Ri
    L=math.sqrt(max(Ri*Ri-d*d,0.0001))
    dy,dz=math.cos(ang),math.sin(ang); ny,nz=-dz,dy
    c=(yc+ny*d,zc+nz*d); p1=(c[0]-dy*L,c[1]-dz*L); p2=(c[0]+dy*L,c[1]+dz*L)
    bar('WmWall_Lattice_S_crack_%d'%i,p1,p2,0.030,0.052,XF+0.012+0.004*(i%3)-0.004)
for i in range(13):
    ang=rng.uniform(0,6.28); r1=rng.uniform(0.06,0.25)*Ri; r2=rng.uniform(0.55,0.96)*Ri; a2=ang+rng.uniform(-0.45,0.45)
    p1=(yc+r1*math.cos(ang),zc+r1*math.sin(ang)); p2=(yc+r2*math.cos(a2),zc+r2*math.sin(a2))
    bar('WmWall_Lattice_S_branch_%d'%i,p1,p2,0.026,0.050,XF+0.005+0.003*(i%2))
# ---- N window: 八角套环景窗（放射棂条直达外环） ----
yc,zc,R=WIN_N; Ri=R-0.045
def torus(name,major,minor,nmaj=40,nmin=8,xscale=1.3):
    bpy.ops.mesh.primitive_torus_add(major_radius=major,minor_radius=minor,major_segments=nmaj,minor_segments=nmin,location=(XF+0.02,yc,zc),rotation=(0,math.pi/2,0))
    o=bpy.context.object; o.name=name; o.scale.x=xscale; o.data.materials.append(M_wood); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); return o
torus('WmWall_Lattice_N_outerRing',Ri-0.045,0.028,48,10,1.2)
torus('WmWall_Lattice_N_midRing',0.275,0.022,36,8,1.2)
torus('WmWall_Lattice_N_innerRing',0.095,0.018,24,8,1.2)
r_oct=0.20/math.cos(math.pi/8)
octp=[(yc+r_oct*math.cos(math.pi/8+i*math.pi/4),zc+r_oct*math.sin(math.pi/8+i*math.pi/4)) for i in range(8)]
ro=Ri-0.058
for i in range(8):
    a=math.pi/8+i*math.pi/4
    bar('WmWall_Lattice_N_oct_%d'%i,octp[i],octp[(i+1)%8],0.026,0.050,XF+0.022)
    p2=(yc+ro*math.cos(a),zc+ro*math.sin(a))
    bar('WmWall_Lattice_N_spoke_%d'%i,octp[i],p2,0.024,0.048,XF+0.026)
# 四个海棠瓣式短枝：从八角中点向外环分叉（每边两叉）
for i in range(8):
    p1=((octp[i][0]+octp[(i+1)%8][0])/2,(octp[i][1]+octp[(i+1)%8][1])/2)
    a=math.pi/8+(i+0.5)*math.pi/4
    for off in (-0.125,0.125):
        p2=(yc+(ro-0.03)*math.cos(a+off),zc+(ro-0.03)*math.sin(a+off))
        bar('WmWall_Lattice_N_petal_%d_%s'%(i,'a' if off<0 else 'b'),p1,p2,0.022,0.046,XF+0.014)
# 内方框与中环连枝
rs=0.155
sq=[(yc+rs*math.cos(math.pi/8+i*math.pi/2),zc+rs*math.sin(math.pi/8+i*math.pi/2)) for i in range(4)]
for i in range(4):
    bar('WmWall_Lattice_N_sq_%d'%i,sq[i],sq[(i+1)%4],0.022,0.048,XF+0.018)
    a=math.pi/8+i*math.pi/2
    bar('WmWall_Lattice_N_sqspoke_%d'%i,(yc+0.095*math.cos(a),zc+0.095*math.sin(a)),(yc+0.275*math.cos(a),zc+0.275*math.sin(a)),0.022,0.046,XF+0.016)
# 斜向小枝增强密度
for i in range(4):
    a=math.pi/8+(i+0.5)*math.pi/2
    bar('WmWall_Lattice_N_diag_%d'%i,(yc+0.105*math.cos(a),zc+0.105*math.sin(a)),(yc+0.24*math.cos(a+0.55),zc+0.24*math.sin(a+0.55)),0.020,0.044,XF+0.012)
# 夹在墙洞中心的透光薄板去掉，保留通透
bpy.ops.wm.save_as_mainfile(filepath=BLEND, compress=True); print('LATTICE_FIXED')
