import bpy, bmesh, numpy as np
o=bpy.data.objects['JY_Path_EastLink']; me=o.data
bm=bmesh.new(); bm.from_mesh(me); seen=set(); cen=[]
for v in bm.verts:
    if v.index in seen: continue
    st=[v]; seen.add(v.index); vs=[]
    while st:
        u=st.pop(); vs.append(u)
        for e in u.link_edges:
            w=e.other_vert(u)
            if w.index not in seen: seen.add(w.index); st.append(w)
    cs=np.array([u.co[:] for u in vs]); cen.append(cs.mean(0))
bm.free(); cen=np.array(cen); idx=np.lexsort((cen[:,0],cen[:,1]))
for i in idx: print('PT',round(cen[i,0],2),round(cen[i,1],2),round(cen[i,2],2))
