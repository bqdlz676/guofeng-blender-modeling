import bpy, math
from mathutils import Euler
for oo in bpy.context.view_layer.objects: oo.hide_set(False)
area=next(a for a in bpy.context.screen.areas if a.type=='VIEW_3D'); sp=area.spaces.active; rv=sp.region_3d
sp.shading.type='SOLID'; sp.shading.light='STUDIO'; sp.shading.show_cavity=True
rv.view_perspective='PERSP'; rv.view_location=(58.0,-4.0,2.6); rv.view_distance=14.0
rv.view_rotation=Euler((math.radians(68),0,math.radians(50)),'XYZ').to_quaternion()
for oo in bpy.context.view_layer.objects: oo.select_set(False)
print('V89_FRAME_PATH')
