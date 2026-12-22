import bpy, numpy as np
names=['Path_OuxiangAccess','Path_YihongCourtW','Path_YihongCourtMain','Path_YihongCourtE','Path_EastLoop','WestRing_Path','Path_HengwuBeidao','Path_XiaoxiangDaoxiang','EastRing_Path_S','WestBank_Path_LX_AJ','Path_LakeWest','Path_EntryNorth','Path_EntrySouth','Path_WestMain','SouthEntry_Path']
for nm in names:
    o=bpy.data.objects.get(nm)
    if not o: print('NO',nm); continue
    me=o.data; nv=len(me.vertices); co=np.array([v.co[:] for v in me.vertices])
    # assume vertex groups of 8 sequential? detect components via edges union-find fast
    parent=list(range(nv))
    def find(a):
        while parent[a]!=a: parent[a]=parent[parent[a]]; a=parent[a]
        return a
    for e in me.edges:
        a,b=e.vertices; ra,rb=find(a),find(b)
        if ra!=rb: parent[ra]=rb
    comps={}
    for i in range(nv): comps.setdefault(find(i),[]).append(i)
    dims=[]; zs=[]
    for ids in comps.values():
        c=co[ids]; d=c.max(0)-c.min(0); dims.append(sorted(d[:2])); zs.append(c[:,2].max())
    dims=np.array(dims); zs=np.array(zs)
    med=np.median(dims,axis=0); p10=np.percentile(dims,10,axis=0); p90=np.percentile(dims,90,axis=0)
    print('OLD',nm,'v',nv,'f',len(me.polygons),'comps',len(comps),'dim_min',np.round(p10,2).tolist(),'dim_med',np.round(med,2).tolist(),'dim_max',np.round(p90,2).tolist(),'z',round(zs.min(),2),round(zs.max(),2),'bbox',np.round(co.min(0),1).tolist(),np.round(co.max(0),1).tolist())
