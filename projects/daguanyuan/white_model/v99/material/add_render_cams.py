import bpy
from mathutils import Vector
sc=bpy.context.scene
specs=[
 ('Cam_Render_Tower',(0,-62,30),(0,3,10.5),38),
 ('Cam_Render_Daoxiang',(-33,26,19),(-48,46,7),30),
 ('Cam_Render_LuXue',(-42,-46,15),(-55,-37.5,2.0),28),
]
for name,loc,tgt,lens in specs:
    o=bpy.data.objects.get(name)
    if o is None:
        cd=bpy.data.cameras.new(name); o=bpy.data.objects.new(name,cd); sc.collection.objects.link(o)
    o.data.lens=lens; o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
bpy.ops.wm.save_mainfile()
print('CAMS_SAVED')
