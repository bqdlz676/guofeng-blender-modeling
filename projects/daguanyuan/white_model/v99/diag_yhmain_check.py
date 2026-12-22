import bpy, numpy as np
from mathutils import Vector
dg=bpy.context.evaluated_depsgraph_get(); sc=bpy.context.scene
for nm in ['Path_YihongMain','Path_YihongMain_Bed_v94','JY_Path_EastLink','JY_Path_EastLink_Bed_v94']:
    o=bpy.data.objects[nm]; me=o.data; co=np.array([v.co[:] for v in me.vertices])
    print('CHK',nm,'v',len(me.vertices),'f',len(me.polygons),'bbox',np.round(co.min(0),2),np.round(co.max(0),2),'props',o.get('wm_v99f'))
# raycast top-down at several south-leg points
for pt in [(16,-13.75),(20,-13.1),(28,-8),(29,-4),(35,1.7),(44,2.55),(47,3.5)]:
    res=sc.ray_cast(dg, Vector((pt[0],pt[1],10)), Vector((0,0,-1)))
    print('RAY',pt,'hit',res[0],'loc',None if not res[0] else (round(res[1].x,2),round(res[1].y,2),round(res[1].z,3)),'obj',None if not res[0] else res[4].name)
