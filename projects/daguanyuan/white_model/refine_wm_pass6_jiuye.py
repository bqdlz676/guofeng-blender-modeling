import bpy, math, random, sys
from mathutils import Vector
rng=random.Random(20261220)
ROOT='/home/user/Doubao/chats/38454122521460994/blender-daguanyuan'
# camera for screen-guided placements (Cam_Lake)
loc=Vector((25.2,10.0,1.3831306)); tgt=Vector((15.591178,12.748789,1.721798)); lens=44.0; sens=36.0
fw=(tgt-loc).normalized(); rt=fw.cross(Vector((0,0,1))).normalized(); up=rt.cross(fw)
th=sens/2.0/lens; tv=th*9.0/16.0; ZW=-0.315
def world_on_water(nx,ny,z=ZW):
    d=(fw+(2*nx-1)*th*rt+(1-2*ny)*tv*up).normalized(); t=(z-loc.z)/d.z
    return loc+t*d
def linked_dup(src,name,loc_w,scale,rotz=0.0,tiltx=0.0,tilty=0.0):
    o=bpy.data.objects.new(name, src.data); bpy.context.scene.collection.objects.link(o)
    o.location=loc_w; o.scale=scale if isinstance(scale,(tuple,list)) else (scale,scale,scale); o.rotation_euler=(tiltx,tilty,rotz)
    return o
def remove_prefix(prefixes):
    for o in list(bpy.data.objects):
        if any(o.name.startswith(p) for p in prefixes): bpy.data.objects.remove(o,do_unlink=True)
remove_prefix(['WmFloatPad_','WmIslet_','WmShoreRock_','WmShorePlant_','WmWaterLily_','WmWaterPad_','WmJiuye_'])

# remove old jiuye collections if any
for c in list(bpy.data.collections):
    if c.name.startswith('Jiuye_'): bpy.data.collections.remove(c)

# ---------- 1. floating water-lily pads + pink floating lilies (real assets) ----------
def append_master(path,name):
    with bpy.data.libraries.load(path) as (src,dst):
        if name in src.objects: dst.objects=[name]
    return dst.objects[0] if dst.objects and dst.objects[0] else None
pad_src=append_master(ROOT+'/assets_proc/water_lily_pad.blend','MASTER_water_lily_pad')
lily_src=append_master(ROOT+'/assets_proc/pink-water-lily.blend','MASTER_pink-water-lily')
print('MASTERS',pad_src.name if pad_src else None,lily_src.name if lily_src else None, 'padverts',len(pad_src.data.vertices))
# patches normalized screen (nx,ny,rx,ry,n,smin,smax)
patches=[(0.17,0.89,0.10,0.05,12,0.34,0.62),(0.44,0.945,0.12,0.045,10,0.28,0.52),
         (0.27,0.78,0.12,0.045,9,0.26,0.50),(0.66,0.86,0.12,0.05,12,0.28,0.54),
         (0.82,0.80,0.085,0.05,8,0.28,0.52)]
pts=[]
for nx0,ny0,rx,ry,n,smin,smax in patches:
    placed=0; tries=0
    while placed<n and tries<n*30:
        tries+=1
        nx=rng.gauss(nx0,rx*0.55); ny=rng.gauss(ny0,ry*0.55)
        if not (0.01<nx<0.99 and 0.67<ny<0.985): continue
        w=world_on_water(nx,ny); s=rng.uniform(smin,smax)
        if w.x<-13 or w.x>23.5 or w.y<4 or w.y>33: continue
        minsep=0.72*s
        if any((w.x-px)**2+(w.y-py)**2 < (minsep+0.72*ps)**2 for px,py,ps in pts): continue
        # keep small open islet clear
        if (w.x-11.6)**2+(w.y-9.6)**2 < 1.05**2: continue
        pts.append((w.x,w.y,s)); placed+=1
# small scatter pads
for k in range(26):
    for _ in range(60):
        nx=rng.uniform(0.03,0.92); ny=rng.uniform(0.69,0.97); w=world_on_water(nx,ny); s=rng.uniform(0.11,0.21)
        if w.x<-10 or w.x>23: continue
        if any((w.x-px)**2+(w.y-py)**2 < (0.5*max(ps,0.3)+0.35)**2 for px,py,ps in pts): continue
        pts.append((w.x,w.y,s)); break
for i,(x,y,s) in enumerate(pts):
    if pad_src and pad_src.data:
        o=linked_dup(pad_src,f'WmWaterLily_Pad_{i:03d}',(x,y,ZW+0.015+0.006*rng.random()),(s,s,s*0.55),rng.uniform(0,6.283),rng.uniform(-0.02,0.02),rng.uniform(-0.02,0.02))
print('WATER_PADS',len(pts))
# a few floating pink water lilies (asset includes pad+flower)
if lily_src and lily_src.data:
    for i,(nx,ny,s) in enumerate([(0.20,0.875,0.27),(0.36,0.905,0.24),(0.55,0.895,0.25),(0.69,0.835,0.23),(0.88,0.78,0.22),(0.08,0.80,0.24)]):
        w=world_on_water(nx,ny); linked_dup(lily_src,f'WmWaterLily_Blossom_{i}',(w.x,w.y,ZW+0.012),(s,s,s*0.8),rng.uniform(0,6.283))

# ---------- 2. Taihu porous rocks (reuse WmRock_RightPeak_A/C mesh) + reeds/ferns ----------
rockA=bpy.data.objects.get('WmRock_RightPeak_A'); rockC=bpy.data.objects.get('WmRock_RightPeak_C')
# gather local bounds for z offset
def lb(obj):
    vs=[v.co for v in obj.data.vertices]
    return (min(v.x for v in vs),max(v.x for v in vs),min(v.y for v in vs),max(v.y for v in vs),min(v.z for v in vs),max(v.z for v in vs))
lbA=lb(rockA); lbC=lb(rockC)
def rock_clone(name,src,lbb,pos_xy,scale_xy,height,rz):
    # choose z scale to reach requested height from local bbox range; base at given pos z
    lz=lbb[5]-lbb[4]
    sz=height/lz; sx=scale_xy; sy=scale_xy
    bottom=pos_xy[2]
    zloc=bottom - lbb[4]*sz
    o=linked_dup(src,name,(pos_xy[0],pos_xy[1],zloc),(sx,sy,sz),rz)
    return o
rocks=[
 # foreground islet (screen bottom-left, modest porous rocks)
 ('WmIslet_Rock_0','A',(11.35,9.35,ZW+0.00),1.55,1.05,0.4),
 ('WmIslet_Rock_1','C',(12.15,9.95,ZW+0.00),1.35,1.25,2.3),
 ('WmIslet_Rock_2','C',(10.75,9.85,ZW+0.00),1.15,0.72,4.1),
 # flanking pavilion water stairs (surround existing platform)
 ('WmShoreRock_PavL1','A',(-16.9,10.6,0.08),1.55,1.45,0.3),
 ('WmShoreRock_PavL2','C',(-15.5,10.1,0.00),1.15,0.95,2.6),
 ('WmShoreRock_PavR1','C',(-17.0,20.3,0.08),1.55,1.55,4.2),
 ('WmShoreRock_PavR2','A',(-15.6,20.9,0.00),1.25,1.15,1.1),
 ('WmShoreRock_Wall1','C',(-15.1,27.4,0.00),1.20,1.05,2.9),
 ('WmShoreRock_Wall2','A',(-13.9,28.7,0.00),1.05,0.85,5.2),
]
for name,typ,pos,sxy,hh,rz in rocks:
    src=rockA if typ=='A' else rockC; lbb=lbA if typ=='A' else lbC
    rock_clone(name,src,lbb,pos,sxy,hh,rz)
# reeds/ferns small clumps
fern=bpy.data.objects.get('RealFern_09') or bpy.data.objects.get('RealFern_14')
grass=bpy.data.objects.get('RealGrass_13') or bpy.data.objects.get('RealGrass_15')
if grass:
    for i,(x,y,z,s,rz) in enumerate([(11.45,9.95,ZW,-0.62,0.6),(12.25,9.35,ZW,-0.42,2.6),(-17.25,11.15,0.1,0.55,1.8),(-16.95,20.85,0.12,0.6,4.1),(-15.7,27.0,0.02,0.45,3.0)]):
        linked_dup(grass,f'WmReed_{i}',(x,y,z),(s,s,s),rz)
if fern:
    for i,(x,y,z,s,rz) in enumerate([(12.0,10.15,0.28,0.35,1.2),(11.0,9.6,0.2,0.3,3.5),(-16.7,11.0,0.25,0.36,0.2),(-16.8,20.7,0.28,0.38,2.4)]):
        linked_dup(fern,f'WmReedFern_{i}',(x,y,z),(s,s,s),rz)

# ---------- 3. jiuye-yingzao parametric buildings (tested on Blender 5.3.1) ----------
if '/tmp/ghprobe/jiuye-yingzao' not in sys.path: sys.path.insert(0,'/tmp/ghprobe/jiuye-yingzao')
from jiuye_yingzao import catalog
def gen_jiuye(name,key,style,seed,pos_xy,z,rotz,over=None):
    col=bpy.data.collections.new('Jiuye_'+name); bpy.context.scene.collection.children.link(col)
    root=catalog.generate(key,style,seed=seed,lod=0,collection=col,**(over or {}))
    root.location=(pos_xy[0],pos_xy[1],z); root.rotation_euler=(0,0,rotz)
    bpy.context.view_layer.update()
    objs=[o for o in col.objects if o.type=='MESH']
    nv=sum(len(o.data.vertices) for o in objs)
    print('JIUYE',name,key,'objs',len(objs),'verts',nv)
    return root,col
# left wing water pavilion (xie), front (+X), sits left of main pavilion and fills left foreground gap
gen_jiuye('XieLeft','xie','jiangnan',3,(-20.8,4.6),0.0,math.pi/2)
# connector corridor (lang) between pavilion right side and pink wall (3 bays ~ shorter)
try:
    gen_jiuye('LangLink','lang','jiangnan',3,(-25.0,21.3),0.0,math.pi/2,{'bays':3})
except Exception as e:
    print('LANG_BAYS_FAIL',e); gen_jiuye('LangLink','lang','jiangnan',3,(-25.0,21.3),0.0,math.pi/2,{'bays':4})
# compute overall mesh count
bpy.context.view_layer.update()
meshes=[o for o in bpy.data.objects if o.type=='MESH']
nv=sum(len(o.data.vertices) for o in meshes)
print('TOTAL_MESHES',len(meshes),'TOTAL_VERTS',nv)
bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/daguanyuan_wm.blend')
print('PASS6_SAVED')
