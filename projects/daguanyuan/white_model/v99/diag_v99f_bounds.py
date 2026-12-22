import bpy, numpy as np
for nm in ['Path_YihongMain','Path_YihongMain_Bed_v94','JY_Path_EastLink','JY_Path_EastLink_Bed_v94']:
    o=bpy.data.objects[nm]; co=np.array([v.co[:] for v in o.data.vertices])
    print('FB',nm,len(o.data.vertices),len(o.data.polygons),np.round(co.min(0),2).tolist(),np.round(co.max(0),2).tolist())
meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
print('CNT',len(meshes),sum(1 for o in meshes if 'wm_v94' in o),sum(1 for o in meshes if 'wm_v99' in o),len({o.data.name for o in meshes}))
