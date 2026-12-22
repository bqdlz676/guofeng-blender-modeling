import bpy, math, random
from mathutils import Vector

def material(name='ClayGrey'):
    m=bpy.data.materials.get(name)
    if not m:
        m=bpy.data.materials.new(name); m.diffuse_color=(0.72,0.72,0.72,1)
    return m

def build_slab(name, cx, cy, rx, ry, n, seed, rot, z_top, thick=0.25, inset=0.055):
    rnd=random.Random(seed)
    outer=[]; top=[]; mid=[]
    for i in range(n):
        a=2*math.pi*i/n + rot
        r=0.90+0.16*rnd.random()
        ox=cx+math.cos(a)*rx*r; oy=cy+math.sin(a)*ry*r
        outer.append((ox,oy))
        top.append((cx+(ox-cx)*0.93, cy+(oy-cy)*0.93))
        mid.append((ox,oy))
    v=[]
    # 0..n-1 top outer inset ring at z_top
    for x,y in top: v.append((x,y,z_top))
    # n..2n-1 chamfer ring at z_top-0.055
    for x,y in mid: v.append((x,y,z_top-0.055))
    # 2n..3n-1 bottom skirt slightly expanded at z_top-thick
    for x,y in mid: v.append((cx+(x-cx)*1.035, cy+(y-cy)*1.035, z_top-thick))
    f=[]
    # top face center fan
    ct=len(v); v.append((cx,cy,z_top+0.005))
    for i in range(n):
        j=(i+1)%n
        f.append((ct,i,j))
    # chamfer band
    for i in range(n):
        j=(i+1)%n
        f.append((i,n+i,n+j,j))
    # skirt
    for i in range(n):
        j=(i+1)%n
        f.append((n+i,2*n+i,2*n+j,n+j))
    f.append(tuple(range(2*n,3*n)))  # bottom
    me=bpy.data.meshes.new(name+'_mesh')
    me.from_pydata(v,[],f); me.update()
    # fix normals outward
    import bmesh
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new(name,me)
    col=bpy.data.collections.get('FullGarden') or bpy.context.scene.collection
    col.objects.link(o)
    me.materials.append(material())
    # UV simple planar
    uv=me.uv_layers.new(name='UVMap')
    for poly in me.polygons:
        for li in poly.loop_indices:
            co=me.vertices[me.loops[li].vertex_index].co
            uv.data[li].uv=(co.x*0.5,co.y*0.5)
    vg=o.vertex_groups.new(name='WM_Base')
    vg.add(list(range(len(me.vertices))),1.0,'REPLACE')
    o['wm_material_slot']='ClayGrey'; o['wm_lod']='HIGH'
    o['wm_v99b']='refined_low_irregular_stone_landing_subtle_an_jie'
    o['wm_original_ref']='红楼梦第38回：藕香榭后面曲折竹桥暗接'
    return o

# delete old bulky landing
for o in list(bpy.data.objects):
    if o.name=='OXv2_BambooBridge_E_Landing':
        me=o.data; bpy.data.objects.remove(o,do_unlink=True)
        if me and me.users==0: bpy.data.meshes.remove(me)

# Three organically overlapping low slabs: bridge foot -> stepping stones -> path south mouth
A=build_slab('OXv2_BambooBridge_E_Landing', 48.42, -36.18, 1.05, 0.95, 10, 7, 0.18, 0.296, thick=0.30)
B=build_slab('OXv2_BambooBridge_E_Landing_B', 49.12, -35.42, 0.92, 0.74, 9, 11, 0.55, 0.246, thick=0.28)
C=build_slab('OXv2_BambooBridge_E_Landing_C', 48.25, -35.42, 0.62, 0.50, 8, 21, 0.25, 0.252, thick=0.22)

for o in bpy.context.scene.objects:
    if o.hide_get(): o.hide_set(False)
bpy.ops.wm.save_mainfile()
print('LANDING_V2',len(bpy.data.objects),'A',len(A.data.vertices),'B',len(B.data.vertices),'C',len(C.data.vertices))
