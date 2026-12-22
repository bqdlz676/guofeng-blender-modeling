import bpy, numpy as np, json
nm='Path_YihongCourtMain'; o=bpy.data.objects[nm]; me=o.data; nv=len(me.vertices); co=np.array([v.co[:] for v in me.vertices])
parent=list(range(nv))
def find(a):
    while parent[a]!=a: parent[a]=parent[parent[a]]; a=parent[a]
    return a
for e in me.edges:
    a,b=e.vertices; ra,rb=find(a),find(b)
    if ra!=rb: parent[ra]=rb
comps={}
for i in range(nv): comps.setdefault(find(i),[]).append(i)
C=[];Z=[]
for ids in comps.values():
    c=co[ids]; C.append(c.mean(0)); Z.append(c[:,2].max())
C=np.array(C); Z=np.array(Z)
print('YHCM',len(C),np.round(C.min(0),2).tolist(),np.round(C.max(0),2).tolist())
for y0 in np.arange(7.4,10.8,0.5):
    m=(C[:,1]>=y0)&(C[:,1]<y0+0.5)
    if m.sum(): print('BIN',round(y0,1),int(m.sum()),'x',round(C[m,0].min(),2),round(C[m,0].max(),2),'xm',round(C[m,0].mean(),2),'z',round(Z[m].mean(),2),round(Z[m].max(),2))
