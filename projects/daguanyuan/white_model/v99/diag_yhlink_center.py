import bpy, numpy as np
from mathutils import Vector
o=bpy.data.objects['EastBank_Path_YHLink']; me=o.data; co=np.array([o.matrix_world@v.co for v in me.vertices])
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
    p=co[c]; cs.append(((p[:,0].min()+p[:,0].max())/2,(p[:,1].min()+p[:,1].max())/2,p[:,2].max(),p[:,0].max()-p[:,0].min(),p[:,1].max()-p[:,1].min()))
cs=np.array(cs); print('NC',len(cs),'dimmed',np.median(cs[:,3]).round(2),np.median(cs[:,4]).round(2))
# nearest neighbor degree and endpoints
D=np.sqrt(((cs[:,None,:2]-cs[None,:,:2])**2).sum(2)); D.sort(1); deg=[int(np.sum(D[i,1:4]<0.9)) for i in range(len(cs))]
ends=[i for i in range(len(cs)) if deg[i]<=1]
print('ENDS',[(round(float(cs[i,0]),1),round(float(cs[i,1]),1),round(float(cs[i,2]),2)) for i in ends][:15])
# print samples ordered by bin x 2m
for x0 in np.arange(48,69,2.0):
    m=(cs[:,0]>=x0)&(cs[:,0]<x0+2.0)
    if m.sum(): print('BINX',x0,'n',int(m.sum()),'y',round(float(cs[m,1].min()),1),round(float(cs[m,1].mean()),1),round(float(cs[m,1].max()),1),'z',round(float(cs[m,2].min()),2),round(float(cs[m,2].max()),2))
# also y bins 2m
for y0 in np.arange(-13.5,7.5,2.0):
    m=(cs[:,1]>=y0)&(cs[:,1]<y0+2.0)
    if m.sum(): print('BINY',y0,'n',int(m.sum()),'x',round(float(cs[m,0].min()),1),round(float(cs[m,0].mean()),1),round(float(cs[m,0].max()),1),'z',round(float(cs[m,2].min()),2),round(float(cs[m,2].max()),2))
