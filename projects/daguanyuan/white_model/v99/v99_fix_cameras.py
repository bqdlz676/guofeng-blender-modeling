# v99 G07: correct 15 acceptance cameras poses (previous targets were 60-120m away)
import bpy
from mathutils import Vector
poses={
'Cam_01_Paifang':((0,-42,7.0),(0,-21.5,5.5),32),
'Cam_02_DaguanTower':((0,-30,15.0),(0,2.0,5.5),35),
'Cam_03_Yihong':((42,-10,17.0),(47.7,20.0,5.5),30),
'Cam_04_Xiaoxiang':((-44,2,16.0),(-48.5,24.5,6.5),30),
'Cam_05_Hengwu':((38,22,17.0),(45.2,43.5,7.2),30),
'Cam_06_Daoxiang':((-48,27,15.0),(-48.0,46.0,7.2),30),
'Cam_07_Ouxiang':((30,-60,9.0),(36.5,-37.0,2.0),32),
'Cam_08_Qiushuang':((48,-22,11.0),(57.0,-4.5,4.2),30),
'Cam_09_LongCuiAn':((10,25,14.0),(10.2,44.5,6.3),30),
'Cam_10_TuBiShan':((-2,24,17.0),(-6.0,42.0,6.2),30),
'Cam_11_AoJingXiGuan':((-33,-40,9.0),(-47.0,-24.0,1.8),30),
'Cam_12_LuXueGuang':((-39,-26,8.0),(-55.0,-37.5,1.0),30),
'Cam_13_NuanXiangWu':((-8,18,13.0),(-20.0,31.0,5.4),30),
'Cam_14_QinfangTing':((-31,-48,8.0),(-31.8,-30.0,1.5),30),
'Cam_15_ZilingZhou':((21,-45,10.0),(38.0,-23.0,1.8),30),
}
for nm,(loc,tgt,lens) in poses.items():
    cam=bpy.data.objects.get(nm)
    if cam is None or cam.type!='CAMERA': print('CAM_MISS',nm); continue
    cam.location=Vector(loc)
    d=Vector(tgt)-Vector(loc)
    cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    cam.data.lens=lens; cam.data.sensor_fit='HORIZONTAL'; cam.data.sensor_width=36
    cam['wm_v99']='g07_camera_pose_corrected'; cam['wm_target']=list(tgt)
    print('CAMSET',nm,'dist',round(d.length,1),'lens',lens)
bpy.ops.wm.save_mainfile()
