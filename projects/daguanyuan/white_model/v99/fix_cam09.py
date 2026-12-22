import bpy
from mathutils import Vector
for o in bpy.context.scene.objects:
    if o.type=='CAMERA' and o.name.startswith('Cam_09'):
        print('FOUND',repr(o.name))
        loc=Vector((10,25,14)); tgt=Vector((10.2,44.5,6.3))
        o.location=loc; o.rotation_euler=(tgt-loc).to_track_quat('-Z','Y').to_euler(); o.data.lens=30
        o.data.sensor_fit='HORIZONTAL'; o.data.sensor_width=36; o['wm_v99']='g07_camera_pose_corrected'; o['wm_target']=list(tgt)
        print('CAMSET9',round((tgt-loc).length,1))
bpy.ops.wm.save_mainfile()
