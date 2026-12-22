import bpy, numpy as np
from mathutils import Vector
def bbox(n):
    o=bpy.data.objects[n]; bb=np.array([o.matrix_world@Vector(c) for c in o.bound_box]); return bb.min(0),bb.max(0)
def gap(a,b):
    gx=max(b[0][0]-a[1][0], a[0][0]-b[1][0], 0.0); gy=max(b[0][1]-a[1][1], a[0][1]-b[1][1], 0.0); return round(float((gx*gx+gy*gy)**0.5),2)
objs={k:bbox(v) for k,v in {'bridge':'OXv2_BambooBridge_E','landingA':'OXv2_BambooBridge_E_Landing','landingB':'OXv2_BambooBridge_E_Landing_B','landingC':'OXv2_BambooBridge_E_Landing_C','pathS':'EastBank_Path_S'}.items()}
for nm in ['Shore_WillowHiB_5','Shore_WillowHi_6','V27_WillowHi_0','V28_WillowHi_6','Shore_WillowHi_5']:
    mn,mx=bbox(nm); print('T',nm,'loc',tuple(round(v,1) for v in bpy.data.objects[nm].location),'bb',mn.round(1).tolist(),mx.round(1).tolist(),'gaps',{k:gap((mn,mx),b) for k,b in objs.items()})
