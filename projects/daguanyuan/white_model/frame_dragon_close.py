import bpy, math
from mathutils import Euler
for oo in bpy.context.view_layer.objects: oo.hide_set(False)
area=next(a for a in bpy.context.screen.areas if a.type=='VIEW_3D'); sp=area.spaces.active; rv=sp.region_3d
sp.shading.type='SOLID'; sp.shading.light='STUDIO'; sp.shading.show_cavity=True
rv.view_perspective='PERSP'; rv.view_location=(0.0,-21.7,5.85); rv.view_distance=5.8
rv.view_rotation=Euler((math.radians(88),0,math.radians(0)),'XYZ').to_quaternion()
for oo in bpy.context.view_layer.objects: oo.select_set(False)
print('FRAME_DRAGON_CLOSE')
