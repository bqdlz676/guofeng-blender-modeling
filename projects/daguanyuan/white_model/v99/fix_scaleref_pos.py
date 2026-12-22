import bpy
from mathutils import Vector
SC=bpy.context.scene; ob=bpy.data.objects['ScaleRef_165cm_mannequin']; deps=bpy.context.evaluated_depsgraph_get()
for x,y in ((2.15,-30.0),(2.35,-34.0),(-2.2,-30.0)):
    hit,loc,nor,idx,obj,mat=SC.ray_cast(deps,Vector((x,y,8)),Vector((0,0,-1)))
    print('RAY',x,y,hit,round(loc.z,2),obj.name if obj else None)
hit,loc,nor,idx,obj,mat=SC.ray_cast(deps,Vector((2.2,-31.0,8)),Vector((0,0,-1)))
if hit:
    dz=loc.z-1.498
    for v in ob.data.vertices: v.co.x += 1.0; v.co.y += -1.5; v.co.z += dz
    ob.data.update(); SC['wm_v99_scale_ref_ground_z']=float(loc.z)
    print('MOVED',round(loc.z,2),round(dz,2),obj.name)
bpy.ops.wm.save_mainfile()
