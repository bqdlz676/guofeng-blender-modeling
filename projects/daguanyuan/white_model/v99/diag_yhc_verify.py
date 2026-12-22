import bpy, numpy as np
from mathutils import Vector
dg=bpy.context.evaluated_depsgraph_get(); sc=bpy.context.scene
for nm in ['Path_YihongCourtW','Path_YihongCourtW_Bed_v94','Path_YihongCourtE','Path_YihongCourtE_Bed_v94']:
    o=bpy.data.objects[nm]; co=np.array([v.co[:] for v in o.data.vertices])
    print('VER',nm,'v',len(o.data.vertices),'f',len(o.data.polygons),'min',np.round(co.min(0),2).tolist(),'max',np.round(co.max(0),2).tolist(),'wm',o.get('wm_v99g'))
for pt in [(37.5,6.3),(42,6.5),(46,6.8),(48,7.2),(52,7.4),(56,7.7),(60,9.0),(62,9.8),(53,8.5)]:
    r=sc.ray_cast(dg,Vector((pt[0],pt[1],12)),Vector((0,0,-1)))
    print('RAYV',pt,None if not r[0] else (r[4].name,round(r[1].z,2)))
