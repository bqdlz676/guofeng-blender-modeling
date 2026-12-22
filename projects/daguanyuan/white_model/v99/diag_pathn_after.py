import bpy, numpy as np, math
from mathutils import Vector
for n in ['EastBank_Path_N','EastBank_Path_N_Bed_v94']:
    o=bpy.data.objects[n]; co=np.array([o.matrix_world@v.co for v in o.data.vertices]); print('BB',n,co.min(0).round(2).tolist(),co.max(0).round(2).tolist(),'v',len(co),'f',len(o.data.polygons))
ter=bpy.data.objects['Terrain_Main']; inv=ter.matrix_world.inverted()
def tz(x,y):
    hit,loc,nrm,idx=ter.ray_cast(inv@Vector((x,y,30)),Vector((0,0,-1)))
    return round(float((ter.matrix_world@loc).z),2) if hit else None
for y,x in [(-20.25,50.35),(-17.25,52.55),(-14.25,54.42),(-11.25,56.2)]:
    print('CROSS y',y,'x',x,'tz',tz(x,y),'left1.1',tz(x-0.8,y+1.1),'right1.1',tz(x+0.8,y-1.1),'xz',[tz(x+d,y) for d in (-1.1,-0.6,0,0.6,1.1)])
