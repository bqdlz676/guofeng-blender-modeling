import bpy, numpy as np
for name in ['EastBank_Path_N','EastBank_Path_N_Bed_v94']:
    o=bpy.data.objects[name]; me=o.data; co=np.array([o.matrix_world@v.co for v in me.vertices]); print('===',name,'v',len(co),'f',len(me.polygons))
    # union find on edges
    par=list(range(len(co)))
    def find(a):
        while par[a]!=a: par[a]=par[par[a]]; a=par[a]
        return a
    for e in me.edges:
        a,b=find(e.vertices[0]),find(e.vertices[1])
        if a!=b: par[a]=b
    roots={};
    for i in range(len(co)): roots.setdefault(find(i),[]).append(i)
    comps=list(roots.values()); print('COMPS',len(comps),'sizes',sorted([len(c) for c in comps])[:5],sorted([len(c) for c in comps])[-5:])
    ys=co[:,1]; bins=np.arange(-23,-9.0,1.0)
    for y0 in bins:
        m=(ys>=y0)&(ys<y0+1.0)
        if m.sum()>0:
            c=co[m]; print('BIN y',round(float(y0),1),'n',int(m.sum()),'x',round(float(c[:,0].min()),2),round(float(c[:,0].mean()),2),round(float(c[:,0].max()),2),'z',round(float(c[:,2].min()),2),round(float(c[:,2].max()),2))
    # box stats if comps 8
    if len(comps)>0 and np.median([len(c) for c in comps])<=12:
        areas=[]; dims=[]
        for c in comps[:2000]:
            p=co[c]; d=p.max(0)-p.min(0); dims.append(d); areas.append(d[0]*d[1])
        dims=np.array(dims); areas=np.array(areas)
        print('DIM median',np.median(dims,0).round(3).tolist(),'p10',np.percentile(dims,10,0).round(3).tolist(),'p90',np.percentile(dims,90,0).round(3).tolist(),'area med',round(float(np.median(areas)),3),'sum',round(float(areas.sum()),1))
