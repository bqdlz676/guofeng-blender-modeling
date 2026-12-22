# v99g: auto-centerline rebuild Path_YihongCourtW & Path_YihongCourtE -> 2-col sloped flagstones + curbs + continuous beds
import bpy, bmesh, math, random, heapq
import numpy as np
CLAY=bpy.data.materials.get('ClayGrey')
def extract_centerline(nm):
    o=bpy.data.objects[nm]; me=o.data; nv=len(me.vertices)
    co=np.array([v.co[:] for v in me.vertices])
    parent=list(range(nv))
    def find(a):
        while parent[a]!=a: parent[a]=parent[parent[a]]; a=parent[a]
        return a
    for e in me.edges:
        a,b=e.vertices; ra,rb=find(a),find(b)
        if ra!=rb: parent[ra]=rb
    comps={}
    for i in range(nv): comps.setdefault(find(i),[]).append(i)
    C=[]; Z=[]
    for ids in comps.values():
        c=co[ids]; C.append(c.mean(0)); Z.append(c[:,2].max())
    C=np.array(C); Z=np.array(Z); P=C[:,:2]; n=len(C)
    k=min(10,n-1); adj=[[] for _ in range(n)]
    for i in range(n):
        d2=((P-P[i])**2).sum(1); idx=np.argsort(d2)[1:k+1]
        for j in idx:
            w=math.sqrt(float(d2[j]))
            if w<=4.5: adj[i].append((int(j),w)); adj[int(j)].append((int(i),w))
    # ensure single connected component: link nearest between components if needed
    def reachable(src):
        seen={src}; st=[src]
        while st:
            u=st.pop()
            for v,w in adj[u]:
                if v not in seen: seen.add(v); st.append(v)
        return seen
    seen=reachable(0)
    if len(seen)<n:
        for i in range(n):
            if i in seen: continue
            d2=((P-P[i])**2).sum(1); d2[i]=1e9
            cand=[(float(d2[j]),j) for j in seen]
            dd,j=min(cand); adj[i].append((j,dd)); adj[j].append((i,dd))
            seen=reachable(0)
    def dijkstra(src):
        dist=[1e9]*n; dist[src]=0; pq=[(0.0,src)]
        while pq:
            d,u=heapq.heappop(pq)
            if d>dist[u]: continue
            for v,w in adj[u]:
                nd=d+w
                if nd<dist[v]: dist[v]=nd; heapq.heappush(pq,(nd,v))
        return np.array(dist)
    a0=0; d0=dijkstra(a0); A=int(np.argmax(d0)); dA=dijkstra(A); B=int(np.argmax(dA)); dB=dijkstra(B)
    q=(dA-dB)/(dA+dB+1e-6); order=np.argsort(q)
    nb=max(8,min(28,int(len(order)/8)+1))
    bins=np.array_split(order,nb); line=[]
    for bi in bins:
        if len(bi)==0: continue
        pc=np.average(C[bi,:2],axis=0); pz=float(np.median(Z[bi]))
        line.append([float(pc[0]),float(pc[1]),pz])
    line=np.array(line)
    # extend endpoints outward 0.42m along tangent to cover end column footprint
    def ext(tan,i):
        t=tan/np.linalg.norm(tan); p=line[i].copy(); p[:2]+=t*0.42; return p
    first=ext(line[0,:2]-line[1,:2],0); last=ext(line[-1,:2]-line[-2,:2],-1)
    line=np.vstack([first,line,last])
    return line
def build_path(nm, half, curb_w, slab_range, seed, ctrl_override=None):
    CTRL=[(float(x),float(y),float(z)) for x,y,z in (ctrl_override if ctrl_override is not None else extract_centerline(nm))]
    n=len(CTRL)
    def cr(p0,p1,p2,p3,u):
        u2=u*u; u3=u2*u
        return 0.5*((2*p1)+(-p0+p2)*u+(2*p0-5*p1+4*p2-p3)*u2+(-p0+3*p1-3*p2+p3)*u3)
    X=[];Y=[];Z=[]
    for i in range(n-1):
        x0,y0,z0=CTRL[i]; x1,y1,z1=CTRL[i+1]; p0=CTRL[max(i-1,0)]; p3=CTRL[min(i+2,n-1)]
        for k in range(10):
            u=k/10
            X.append(x0+(x1-x0)*u); Y.append(cr(p0[1],y0,y1,p3[1],u)); Z.append(cr(p0[2],z0,z1,p3[2],u))
    X.append(CTRL[-1][0]); Y.append(CTRL[-1][1]); Z.append(CTRL[-1][2])
    X=np.array(X);Y=np.array(Y);Z=np.array(Z)
    ds=np.sqrt(np.diff(X)**2+np.diff(Y)**2); S=np.concatenate([[0.0],np.cumsum(ds)]); LTOT=float(S[-1])
    TX=np.gradient(X,S);TY=np.gradient(Y,S);TN=np.sqrt(TX*TX+TY*TY);TX/=TN;TY/=TN
    def interp(s):
        s=min(max(s,0.0),LTOT)
        i=int(np.searchsorted(S,s,side='right')-1); i=min(max(i,0),len(S)-2)
        t=(s-S[i])/max(S[i+1]-S[i],1e-6)
        return (float(X[i]+(X[i+1]-X[i])*t),float(Y[i]+(Y[i+1]-Y[i])*t),float(Z[i]+(Z[i+1]-Z[i])*t))
    def local_pt(s,lat):
        x0,y0,z0=interp(s)
        sa=max(0.0,min(LTOT-0.08,s-0.04)); sb=min(LTOT,sa+0.08)
        xa,ya,za=interp(sa); xb,yb,zb=interp(sb)
        tx=xb-xa; ty=yb-ya; tl=math.hypot(tx,ty) or 1.0; tx/=tl; ty/=tl; nx,ny=-ty,tx
        return x0+nx*lat,y0+ny*lat,z0,tx,ty,nx,ny
    verts=[]; faces=[]
    def add_slab(s0,s1,lat_c,w,top_off,thick,chamf=0.026,top_jitter=0.0):
        sm=0.5*(s0+s1); L=max(s1-s0,0.05); x,y,z,tx,ty,nx,ny=local_pt(sm,0.0)
        _,_,z0,_,_,_,_=local_pt(s0,0.0); _,_,z1,_,_,_,_=local_pt(s1,0.0)
        slope=(z1-z0)/max(L,1e-6); zmid=0.5*(z0+z1)+top_off+top_jitter; hs=L/2; hw=w/2
        def wp(lx,ly,dz): return (x+tx*lx+nx*(lat_c+ly), y+ty*lx+ny*(lat_c+ly), zmid+slope*lx+dz)
        ins_t=hs-chamf; ins_n=hw-chamf
        top=[wp(-ins_t,-ins_n,0),wp(ins_t,-ins_n,0),wp(ins_t,ins_n,0),wp(-ins_t,ins_n,0)]
        mid=[wp(-hs,-hw,-chamf),wp(hs,-hw,-chamf),wp(hs,hw,-chamf),wp(-hs,hw,-chamf)]
        bs=hs-0.012; bn=hw-0.012
        bot=[wp(-bs,-bn,-thick),wp(bs,-bn,-thick),wp(bs,bn,-thick),wp(-bs,bn,-thick)]
        b=len(verts); verts.extend(top+mid+bot)
        faces.append((b,b+1,b+2,b+3))
        for i in range(4):
            j=(i+1)%4
            faces.append((b+4+i,b+8+i,b+8+j,b+4+j)); faces.append((b+i,b+4+i,b+4+j,b+j))
        faces.append((b+8,b+11,b+10,b+9))
    rnd=random.Random(seed); CURB_W=curb_w; INNER=half-CURB_W; JOINT=0.026; col_w=(2*INNER-JOINT)/2
    cols=[-INNER+col_w/2,-INNER+col_w/2+col_w+JOINT]
    for ci,lc in enumerate(cols):
        s=0.010+(0.36 if ci==1 else 0.0)
        if ci==1: add_slab(0.008,0.35,lc,col_w,0.0,0.09,0.026,rnd.uniform(-0.004,0.004)); s=0.37
        while s<LTOT-0.05:
            L=rnd.uniform(slab_range[0],slab_range[1]); e=min(s+L,LTOT-0.010)
            if LTOT-e<0.26: e=LTOT-0.010
            add_slab(s+JOINT/2,e-JOINT/2,lc,col_w-0.004,0.0,0.09,0.026,rnd.uniform(-0.004,0.004)); s=e+0.016
    for side in (-1,1):
        s=0.0; lat=side*(half-CURB_W/2)
        while s<LTOT-0.02:
            L=rnd.uniform(0.66,0.86); e=min(s+L,LTOT)
            if LTOT-e<0.24: e=LTOT
            add_slab(s+0.009,e-0.009,lat,CURB_W,0.030,0.125,0.022,rnd.uniform(-0.002,0.002)); s=e+0.012
    def apply_obj(name,v,f,props):
        o=bpy.data.objects.get(name)
        if o is None: raise RuntimeError('missing '+name)
        old=o.data; me=bpy.data.meshes.new(name+'_v99g'); me.from_pydata(v,[],f); me.validate(); me.update()
        bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces)); bm.to_mesh(me); bm.free()
        if len(me.materials)==0: me.materials.append(CLAY)
        uv=me.uv_layers.new(name='UVMap')
        for poly in me.polygons:
            for li in poly.loop_indices:
                cc=me.vertices[me.loops[li].vertex_index].co; uv.data[li].uv=(cc.x*0.35,cc.y*0.35)
        o.matrix_world.identity(); o.data=me
        if old and old.users==0: bpy.data.meshes.remove(old)
        for vg in list(o.vertex_groups): o.vertex_groups.remove(vg)
        vg=o.vertex_groups.new(name='WM_Base'); vg.add(list(range(len(me.vertices))),1.0,'REPLACE')
        o['wm_material_slot']='ClayGrey'; o['wm_lod']='HIGH'
        for k,val in props.items(): o[k]=val
    apply_obj(nm,verts,faces,{'wm_v99':'v99b_premium_flat','wm_v99g':'yhcourt_autocenter_2col_sloped_flagstones_low_curbs','wm_route_type':'curved_2col_bluestone_flagstones_courtyard_sloped_low_curbs'})
    bv=[];bf=[]; samples=np.linspace(0,LTOT,max(10,int(LTOT/0.55)+1)); BED_HALF=half+0.20; BED_TOP=-0.085; BED_BOT=-0.50
    for s in samples:
        x,y,z,tx,ty,nx,ny=local_pt(s,0.0)
        for lat,dz in ((-BED_HALF,BED_TOP),(BED_HALF,BED_TOP),(-BED_HALF+0.05,BED_BOT),(BED_HALF-0.05,BED_BOT)):
            bv.append((x+nx*lat,y+ny*lat,z+dz))
    ns=len(samples)
    for i in range(ns-1):
        a=i*4; b=(i+1)*4
        bf.append((a,a+1,b+1,b)); bf.append((a+2,b+2,b+3,a+3)); bf.append((a,a+2,b+2,b)); bf.append((a+1,b+1,b+3,a+3))
    bf.append((0,2,3,1)); bf.append(((ns-1)*4,(ns-1)*4+1,(ns-1)*4+3,(ns-1)*4+2))
    apply_obj(nm+'_Bed_v94',bv,bf,{'wm_v94':'centerline_inset_ground_follow_bed','wm_v99g':'yhcourtw_e_clean_sloped_natural_bed','wm_route_type':'continuous_bed_under_flagstones'})
    print('V99G_DONE',nm,'v',len(verts),'f',len(faces),'bed_v',len(bv),'bed_f',len(bf),'LTOT',round(LTOT,2),'CTRL',len(CTRL),'P0',[round(x,2) for x in CTRL[0]],'P1',[round(x,2) for x in CTRL[-1]])
CTRL_W=[[37.269, 6.07, 3.086], [37.976, 6.07, 3.071], [38.839, 6.071, 3.048], [39.701, 6.08, 3.004], [40.427, 6.173, 2.977], [41.19, 6.104, 2.948], [42.041, 6.342, 2.924], [42.855, 6.197, 2.909], [43.696, 6.4, 2.886], [44.538, 6.599, 2.877], [45.352, 6.461, 2.881], [46.248, 6.671, 2.892], [47.009, 6.754, 2.903], [47.719, 6.804, 2.917]]
CTRL_E=[[50.57, 7.131, 2.939], [51.372, 7.26, 2.939], [52.15, 7.224, 2.938], [53.02, 7.476, 2.936], [53.859, 7.334, 2.927], [54.721, 7.555, 2.913], [55.576, 7.781, 2.905], [56.411, 7.672, 2.898], [57.248, 7.982, 2.872], [58.067, 8.134, 2.861], [58.949, 8.361, 2.853], [59.834, 8.552, 2.839], [60.71, 9.019, 2.82], [61.525, 9.598, 2.817], [62.199, 9.594, 2.805]]
build_path('Path_YihongCourtW',1.02,0.13,(0.78,1.02),9911,CTRL_W)
build_path('Path_YihongCourtE',1.00,0.13,(0.70,0.92),9912,CTRL_E)
for o in bpy.context.scene.objects:
    try:
        if o.hide_get(): o.hide_set(False)
    except Exception: pass
bpy.ops.wm.save_mainfile()
print('V99G_SAVED')
