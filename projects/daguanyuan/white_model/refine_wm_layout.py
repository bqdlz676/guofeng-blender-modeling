import bpy, math
from mathutils import Vector, Matrix
ROOT='/home/user/Doubao/chats/38454122521460994/blender-daguanyuan'; BLEND=ROOT+'/daguanyuan_wm.blend'
bpy.ops.wm.open_mainfile(filepath=BLEND); sc=bpy.context.scene; coll=sc.collection
# --- move house2 right/back and slightly rotate so its full facade & platform show right of wall ---
hs=[o for o in bpy.data.objects if o.name.startswith('WmHouse2_')]
mn=Vector((1e9,)*3); mx=Vector((-1e9,)*3)
for o in hs:
    for v in o.bound_box:
        w=o.matrix_world@Vector(v)
        for i in range(3): mn[i]=min(mn[i],w[i]); mx[i]=max(mx[i],w[i])
c=(mn+mx)/2
M=Matrix.Translation((1.05,1.55,0.05)) @ Matrix.Translation(c) @ Matrix.Rotation(-0.13,4,'Z') @ Matrix.Translation(-c)
for o in hs: o.matrix_world=M @ o.matrix_world
print('house moved to center',tuple(round(v,2) for v in (M@c)))
# --- distant ridge backdrop (smooth high-res heightfield, rebuild clean) ---
mat=bpy.data.materials.get('mountain_far')
if not mat:
    mat=bpy.data.materials.new('mountain_far'); mat.diffuse_color=(0.45,0.5,0.55,1)
ny=180; nx=34; y0,y1=-90,150; V=[];F=[]
for j in range(ny+1):
    y=y0+(y1-y0)*j/ny
    ridge=17.0+7.0*math.sin(0.045*y+0.6)+3.8*math.sin(0.105*y+2.1)+1.5*math.sin(0.24*y+0.3)+0.7*math.sin(0.53*y)
    for i in range(nx+1):
        t=i/nx  # 0..1 across depth
        x=-90-78*t
        bell=math.exp(-((t-0.5)/0.23)**2)
        z=-1.5 + (ridge+2.5)*bell
        V.append((x,y,z))
for j in range(ny):
    for i in range(nx):
        a=j*(nx+1)+i; b=a+1; c2=a+(nx+1); d=c2+1
        F.append((a,b,d,c2))
me=bpy.data.meshes.new('WmFarRidgeMesh'); me.from_pydata(V,[],F); me.update(); me.materials.append(mat)
for p in me.polygons: p.use_smooth=True
ob=bpy.data.objects.new('WmFarRidge',me); coll.objects.link(ob)
print('ridge added',len(V),len(F))
bpy.ops.wm.save_as_mainfile(filepath=BLEND, compress=True); print('WM_LAYOUT_DONE')
