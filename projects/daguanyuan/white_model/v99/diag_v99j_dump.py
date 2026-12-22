import bpy, numpy as np, json
names=['Path_HengwuBeidao','SV_Path_Lane','Path_HengwuCourtyardEast','Path_HengwuCourtyardMain']
out={}
for nm in names:
    o=bpy.data.objects[nm]; me=o.data; nv=len(me.vertices); co=np.array([v.co[:] for v in me.vertices])
    parent=list(range(nv))
    def find(a):
        while parent[a]!=a: parent[a]=parent[parent[a]]; a=parent[a]
        return a
    for e in me.edges:
        a,b=e.vertices; ra,rb=find(a),find(b)
        if ra!=rb: parent[ra]=rb
    comps={}
    for i in range(nv): comps.setdefault(find(i),[]).append(i)
    pts=[]; areas=[]
    for ids in comps.values():
        c=co[ids]; pts.append([float(c[:,0].mean()),float(c[:,1].mean()),float(c[:,2].max())]); d=c.max(0)-c.min(0); areas.append(float(d[0]*d[1]))
    out[nm]={'pts':pts,'n':len(pts),'area_sum':float(sum(areas))}
    print('DUMPJ',nm,len(pts),round(sum(areas),1),np.round(co.min(0),2).tolist(),np.round(co.max(0),2).tolist())
json.dump(out,open('/home/user/Doubao/chats/38454122521460994/out_wm/v99j_pts.json','w'))
