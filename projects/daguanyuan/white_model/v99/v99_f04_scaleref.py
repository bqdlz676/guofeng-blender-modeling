# v99 F04: hidden 1.65m scale mannequin collection for acceptance shots
import bpy, bmesh, math
from mathutils import Vector
SC=bpy.context.scene
cname='验收_人尺度参照_临时'
col=bpy.data.collections.get(cname)
if col is None:
    col=bpy.data.collections.new(cname); SC.collection.children.link(col)
# raycast ground at x=3.2,y=-29.5
deps=bpy.context.evaluated_depsgraph_get()
hit,loc,nor,idx,obj,mat=SC.ray_cast(deps, Vector((3.2,-29.5,10.0)), Vector((0,0,-1)))
z=loc.z if hit else 0.45
print('F04_HIT',hit,round(z,3),obj.name if obj else None)
# clear old
for o in list(col.objects): bpy.data.objects.remove(o,do_unlink=True)
parts=[]
# legs (two tapered cylinders), body, head, arms
def cyl_seg(verts,faces,x,y,z0,z1,r0,r1,seg=10,rot=0):
    b=len(verts)
    for zz,rr in ((z0,r0),(z1,r1)):
        for s in range(seg):
            a=2*math.pi*s/seg+rot; verts.append((x+rr*math.cos(a),y+rr*math.sin(a),zz))
    for s in range(seg):
        a=b+s; b2=b+(s+1)%seg; c=b2+seg; d=a+seg; faces.append((a,b2,c,d))
    faces.append(tuple(b+s for s in reversed(range(seg)))); faces.append(tuple(b+seg+s for s in range(seg)))
verts=[];faces=[]
H=1.65
# feet/shoes
for sx in (-0.10,0.10):
    cyl_seg(verts,faces,sx,0.01,z,z+0.07,0.065,0.07,8)
    cyl_seg(verts,faces,sx,0,z+0.07,z+0.86,0.055,0.085,10)  # legs
# torso
cyl_seg(verts,faces,0,0,z+0.84,z+1.06,0.15,0.125,12)
cyl_seg(verts,faces,0,0,z+1.06,z+1.38,0.125,0.19,12)
# shoulders cap
cyl_seg(verts,faces,0,0,z+1.38,z+1.45,0.19,0.10,12)
# neck + head
cyl_seg(verts,faces,0,0,z+1.45,z+1.51,0.05,0.05,8)
cyl_seg(verts,faces,0,0,z+1.51,z+1.65,0.095,0.075,12)
# arms slightly out
for sx in (-0.20,0.20):
    cyl_seg(verts,faces,sx,0,z+0.90,z+1.42,0.04,0.055,8)
me=bpy.data.meshes.new('ScaleRef_165_mannequin_mesh'); me.from_pydata(verts,[],faces); me.validate(); me.update()
bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces)); bm.to_mesh(me); bm.free()
mat=bpy.data.materials.get('ClayGrey');
if mat: me.materials.append(mat)
ob=bpy.data.objects.new('ScaleRef_165cm_mannequin',me); col.objects.link(ob)
vg=ob.vertex_groups.new(name='WM_All'); vg.add(list(range(len(me.vertices))),1.0,'REPLACE')
uv=me.uv_layers.new(name='UVMap')
for poly in me.polygons:
    for li in poly.loop_indices:
        co=me.vertices[me.loops[li].vertex_index].co; uv.data[li].uv=(co.x*.5,co.z*.5)
ob['wm_temp']='f04_scale_reference_165cm'; ob['wm_material_slot']='ClayGrey'; ob['wm_lod']=1.0; ob['wm_gen']='v99'
col.hide_render=True; col.hide_viewport=True
# keep excluded by default through hide flags; store ground z
SC['wm_v99_scale_ref_ground_z']=float(z); SC['wm_v99_scale_ref_height']=1.65
bpy.ops.wm.save_mainfile()
print('F04_CREATED',len(me.vertices),len(me.polygons),'z',round(z,2),'col',col.name,'hide',col.hide_render,col.hide_viewport)
