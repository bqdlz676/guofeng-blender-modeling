import bpy, numpy as np
for nm in ['Path_HengwuBeidao','Path_HengwuBeidao_Bed_v94','SV_Path_Lane','SV_Path_Lane_Bed_v94','Path_HengwuCourtyardEast','Path_HengwuCourtyardEast_Bed_v94']:
    o=bpy.data.objects[nm]; co=np.array([v.co[:] for v in o.data.vertices]); print('JB',nm,len(o.data.vertices),len(o.data.polygons),np.round(co.min(0),2).tolist(),np.round(co.max(0),2).tolist(),o.get('wm_v99j'))
