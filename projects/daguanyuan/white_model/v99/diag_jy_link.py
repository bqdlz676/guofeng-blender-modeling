import bpy, bmesh, numpy as np
for nm in ['JY_Path_EastLink','JY_Path_EastLink_Bed_v94']:
    o=bpy.data.objects.get(nm)
    if o is None: print('MISSING',nm); continue
    me=o.data; n=len(me.vertices); co=np.array([v.co[:] for v in me.vertices])
    print('INFO',nm,'v',n,'f',len(me.polygons),'bbox',np.round(co.min(0),2),np.round(co.max(0),2))
    bm=bmesh.new(); bm.from_mesh(me)
    seen=set(); comps=[]
    for v in bm.verts:
        if v.index in seen: continue
        st=[v]; seen.add(v.index); vs=[]; fs=set()
        while st:
            u=st.pop(); vs.append(u)
            for f in u.link_faces: fs.add(f)
            for e in u.link_edges:
                w=e.other_vert(u)
                if w.index not in seen: seen.add(w.index); st.append(w)
        cs=np.array([u.co[:] for u in vs]); comps.append((len(vs),len(fs),cs.min(0),cs.max(0),cs.mean(0)))
    bm.free(); print('COMPONENTS',len(comps))
    sizes=np.array([c[0] for c in comps]); print('COMP_SIZE_STATS',np.percentile(sizes,[0,25,50,75,100]))
    for c in comps[:8]: print('COMP',c[0],c[1],np.round(c[2],2),np.round(c[3],2),np.round(c[4],2))
    # centroids distribution
    if nm=='JY_Path_EastLink':
        cen=np.array([c[4] for c in comps])
        print('CEN_RANGE',np.round(cen.min(0),2),np.round(cen.max(0),2))
        # bin by y and print x spread
        for y0 in np.arange(-11.5,2.0,1.5):
            m=(cen[:,1]>=y0)&(cen[:,1]<y0+1.5)
            if m.sum(): print('BINY',round(y0,1),int(m.sum()),'x',round(cen[m,0].min(),2),round(cen[m,0].max(),2),'ym',round(cen[m,1].mean(),2),'z',round(cen[m,2].mean(),2),round(cen[m,2].max(),2))
        for x0 in np.arange(41,50,1.5):
            m=(cen[:,0]>=x0)&(cen[:,0]<x0+1.5)
            if m.sum(): print('BINX',round(x0,1),int(m.sum()),'y',round(cen[m,1].min(),2),round(cen[m,1].max(),2),'xm',round(cen[m,0].mean(),2),'z',round(cen[m,2].mean(),2),round(cen[m,2].max(),2))
