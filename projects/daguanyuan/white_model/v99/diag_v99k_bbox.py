import bpy, numpy as np
for nm in ['Path_EastLoop','Path_EastLoop_Bed_v94','Path_XiaoxiangDaoxiang','Path_XiaoxiangDaoxiang_Bed_v94','EastRing_Path_S','EastRing_Path_S_Bed_v94']:
    o=bpy.data.objects[nm]; co=np.array([v.co[:] for v in o.data.vertices]); print('KB',nm,len(o.data.vertices),len(o.data.polygons),np.round(co.min(0),2).tolist(),np.round(co.max(0),2).tolist(),o.get('wm_v99k'))
