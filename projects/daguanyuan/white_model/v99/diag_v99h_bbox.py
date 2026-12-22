import bpy, numpy as np
for nm in ['Path_OuxiangAccess','Path_OuxiangAccess_Bed_v94','Path_LakeWest','Path_LakeWest_Bed_v94']:
    o=bpy.data.objects[nm]; co=np.array([v.co[:] for v in o.data.vertices])
    print('HB',nm,len(o.data.vertices),len(o.data.polygons),np.round(co.min(0),2).tolist(),np.round(co.max(0),2).tolist())
