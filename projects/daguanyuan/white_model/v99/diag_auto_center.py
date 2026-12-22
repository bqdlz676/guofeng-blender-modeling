import bpy, numpy as np, heapq, json, math
names=['Path_YihongCourtW','Path_YihongCourtE','Path_OuxiangAccess','Path_EastLoop','Path_LakeWest','Path_WestMain']
out={}
for nm in names:
    o=bpy.data.objects.get(nm)
    if not o: continue
    me=o.data; nv=len(me.vertices); co=np.array([v.co[:] for v in me.vertices])
    parent=list(range(nv))
    def find(a):
        while parent[a]!=a: parent[a]=parent[parent[a]]; a=parent[a]
        return a
    for e in me.edges:
        a,b=e.vertices; ra,rb=find(a),find(b)
        if ra!=rb: parent[ra]=rb
    comps={}
    for i in range(nv): comps.setdefault(find(i),[]).append(i)
    C=[]; Z=[]; AREA=[]
    for ids in comps.values():
        c=co[ids]; C.append(c.mean(0)); Z.append(c[:,2].max()); d=c.max(0)-c.min(0); AREA.append(d[0]*d[1])
    C=np.array(C); Z=np.array(Z); W2=C[:,:2]; n=len(C)
    # kNN graph k=8
    k=min(8,n-1); adj=[[] for _ in range(n)]
    for i in range(n):
        d2=((W2-W2[i])**2).sum(1); idx=np.argsort(d2)[1:k+1]
        for j in idx:
            w=math.sqrt(float(d2[j]))
            if w>4.0: continue
            adj[i].append((int(j),w)); adj[int(j)].append((int(i),w))
    def dijkstra(src):
        dist=[1e9]*n; dist[src]=0; par=[-1]*n; pq=[(0.0,src)]
        while pq:
            d,u=heapq.heappop(pq)
            if d>dist[u]: continue
            for v,w in adj[u]:
                nd=d+w
                if nd<dist[v]: dist[v]=nd; par[v]=u; heapq.heappush(pq,(nd,v))
        return np.array(dist),par
    # 2-sweep farthest
    a0=int(np.argmin(C[:,0])) # arbitrary border? better point farthest from centroid
    d0,_=dijkstra(a0); A=int(np.argmax(d0)); dA,_=dijkstra(A); B=int(np.argmax(dA)); dB,_=dijkstra(B)
    # some nodes unreachable? check
    reach=int((dA<1e8).sum())
    q=(dA-dB)/(dA+dB+1e-6)
    order=np.argsort(q)
    nb=max(6,int(min(30,max(8,len(order)//40))))
    # equal-count bins
    bins=np.array_split(order,nb)
    line=[]
    for bi in bins:
        pc=np.average(C[bi,:2],axis=0,weights=None); pz=float(np.median(Z[bi]))
        line.append([float(pc[0]),float(pc[1]),pz])
    line=np.array(line)
    # path length
    seg=np.sqrt(((np.diff(line[:,:2],axis=0))**2).sum(1)); L=float(seg.sum())
    estW=float(np.sum(AREA)*0.9/max(L,1e-6))
    out[nm]={'pts':C.tolist(),'line':line.tolist(),'L':L,'estW':estW,'ncomp':n,'reach':reach,'A':C[A,:2].tolist(),'B':C[B,:2].tolist()}
    print('AC',nm,'comps',n,'A',np.round(C[A],1).tolist(),'B',np.round(C[B],1).tolist(),'L',round(L,2),'estW',round(estW,2),'z',round(line[:,2].min(),2),round(line[:,2].max(),2),'line',[[round(x,1),round(y,1)] for x,y,z in line])
json.dump(out,open('/home/user/Doubao/chats/38454122521460994/out_wm/auto_centers.json','w'))
print('AC_DONE')
