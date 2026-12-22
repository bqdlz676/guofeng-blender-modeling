import bpy, numpy as np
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
cs=np.array(cs)
def show(name,m):
    p=cs[m]; print(name,'n',len(p)); 
    for q in p[np.argsort(p[:,0]+p[:,1])][:6]: print(' ',q.round(2).tolist())
print('XMIN'); show('left',cs[:,0]<50)
print('YMIN'); show('bottom',cs[:,1]<-12.5)
print('YMAX'); show('top',cs[:,1]>5.0)
print('RIGHT'); p=cs[cs[:,0]>67]; print('right y span',p[:,1].min().round(2),p[:,1].max().round(2),'xmed',np.median(p[:,0]).round(2))
# bed object stats/dims
b=bpy.data.objects['EastBank_Path_YHLink_Bed_v94']; bb=np.array([b.matrix_world@__import__('mathutils').Vector(c) for c in b.bound_box]); print('BEDBB',bb.min(0).round(1).tolist(),bb.max(0).round(1).tolist())
