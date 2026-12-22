import bpy, numpy as np
from mathutils import Vector
o=bpy.data.objects['EastBank_Path_N']; me=o.data; co=np.array([o.matrix_world@v.co for v in me.vertices])
par=list(range(len(co)))
def find(a):
    while par[a]!=a: par[a]=par[par[a]]; a=par[a]
    return a
for e in me.edges:
    a,b=find(e.vertices[0]),find(e.vertices[1])
    if a!=b: par[a]=b
roots={}
for i in range(len(co)): roots.setdefault(find(i),[]).append(i)
cs=[]
for c in roots.values():
    p=co[c]; cs.append((p[:,0].min(),p[:,0].max(),p[:,1].min(),p[:,1].max(),p[:,2].min(),p[:,2].max()))
cs=np.array(cs); cs=cs[np.argsort(-cs[:,3])]
print('SORTED BY Y DESC first/last:')
for i in list(range(3))+list(range(len(cs)-3,len(cs))): print('END',np.round(cs[i],2).tolist())
# bin every 1.0m using component centers
cc=np.stack([(cs[:,0]+cs[:,1])/2,(cs[:,2]+cs[:,3])/2,(cs[:,4]+cs[:,5])/2],1)
for y0 in np.arange(-22.75,-9.5,1.0):
    m=(cc[:,1]>=y0)&(cc[:,1]<y0+1.0)
    if m.sum():
        p=cc[m]; print('CTRL',round(float(y0+0.5),2),round(float(p[:,0].mean()),2),round(float(p[:,2].max()),2),'n',int(m.sum()),'xspan',round(float(p[:,0].min()),2),round(float(p[:,0].max()),2))
# terrain zig
ter=bpy.data.objects['Terrain_Main']; inv=ter.matrix_world.inverted()
for y,x in [(-22.5,49.0),(-20,50.9),(-17,52.9),(-14,54.9),(-11,56.4),(-10.2,57.1)]:
    hit,loc,nrm,idx=ter.ray_cast(inv@Vector((x,y,20)),Vector((0,0,-1)))
    print('TER',y,x,round((ter.matrix_world@loc).z,2) if hit else None)
