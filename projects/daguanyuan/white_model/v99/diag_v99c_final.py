import bpy, numpy as np
from mathutils import Vector
def bbox(n):
    o=bpy.data.objects[n]; bb=np.array([o.matrix_world@Vector(c) for c in o.bound_box]); return bb.min(0),bb.max(0)
def rect_dist(a,b):
    dx=max(a[0]-b[1],b[0]-a[1],0); dy=max(a[1]-b[3],b[1]-a[3],0); return (dx*dx+dy*dy)**0.5
objs={'bridge':bbox('OXv2_BambooBridge_E'),'landingA':bbox('OXv2_BambooBridge_E_Landing'),'landingB':bbox('OXv2_BambooBridge_E_Landing_B'),'landingC':bbox('OXv2_BambooBridge_E_Landing_C'),'pathS':bbox('EastBank_Path_S'),'pathBed':bbox('EastBank_Path_S_Bed_v94')}
for nm in ['Shore_WillowHiB_5','Shore_WillowHi_6','V27_WillowHi_0','V28_WillowHi_6','Shore_WillowHi_5']:
    mn,mx=bbox(nm); print('TREE',nm,'bb',mn.round(2).tolist(),mx.round(2).tolist())
    for k,(a,b) in objs.items():
        print('  DIST',k,'xy_m',round(rect_dist((mn[0],mn[1],0,mx[1]),(a[0],a[1],0,b[1])),2),'zbottom',round(float(mn[2]),2))
for n in ['EastBank_Path_S','EastBank_Path_S_Bed_v94','Shore_WillowHiB_5']:
    o=bpy.data.objects[n]; print('OBJ',n,'v',len(o.data.vertices),'f',len(o.data.polygons))
rem=[o.name for o in bpy.context.scene.objects if o.name.startswith(('Aq34_WaterGrass','Shore_WillowGrass','ShoreBankShrubB_14','ShorePlant_29'))]
print('REM',rem)
