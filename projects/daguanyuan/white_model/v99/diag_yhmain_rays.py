import bpy
from mathutils import Vector
dg=bpy.context.evaluated_depsgraph_get(); sc=bpy.context.scene
for y,xs in [(-8,[27.6,27.8,28.0,28.2,28.4,28.6,28.8,29.0,29.2,29.4,29.6]),(-4,[28.9,29.1,29.3,29.5,29.7,29.9,30.1,30.3,30.5]), (2.5,[43.4,43.8,44.2,44.6,45.0])]:
    out=[]
    for x in xs:
        r=sc.ray_cast(dg,Vector((x,y,10)),Vector((0,0,-1)))
        out.append((x, None if not r[0] else r[4].name[-6:], None if not r[0] else round(r[1].z,3)))
    print('CROSS',y,out)
