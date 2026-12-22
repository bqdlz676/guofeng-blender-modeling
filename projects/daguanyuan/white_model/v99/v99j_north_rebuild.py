# v99j: rebuild Path_OuxiangAccess & Path_LakeWest with measured binned centerlines -> 2-col sloped flagstones + curbs + continuous beds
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
        old=o.data; me=bpy.data.meshes.new(name+'_v99j'); me.from_pydata(v,[],f); me.validate(); me.update()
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
    apply_obj(nm,verts,faces,{'wm_v99':'v99b_premium_flat','wm_v99j':'north_2col_sloped_flagstones_low_curbs','wm_route_type':'curved_2col_bluestone_flagstones_north_sloped_low_curbs'})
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
    apply_obj(nm+'_Bed_v94',bv,bf,{'wm_v94':'centerline_inset_ground_follow_bed','wm_v99j':'north_clean_sloped_natural_bed','wm_route_type':'continuous_bed_under_flagstones'})
    print('V99H_DONE',nm,'v',len(verts),'f',len(faces),'bed_v',len(bv),'bed_f',len(bf),'LTOT',round(LTOT,2),'CTRL',len(CTRL),'P0',[round(x,2) for x in CTRL[0]],'P1',[round(x,2) for x in CTRL[-1]])
CTRL_H=[[1.885, 15.069, 1.789], [2.933, 15.197, 1.806], [4.029, 15.192, 1.829], [5.177, 15.127, 1.841], [6.312, 15.038, 1.843], [7.292, 15.143, 1.846], [8.441, 15.082, 1.845], [9.59, 15.022, 1.836], [10.576, 15.142, 1.829], [11.725, 15.082, 1.807], [12.874, 15.022, 1.78], [13.916, 15.205, 1.765], [15.038, 15.078, 1.74], [16.135, 15.082, 1.716], [17.269, 15.176, 1.708], [18.4, 15.274, 1.702], [19.481, 15.32, 1.716], [20.592, 15.227, 1.729], [21.653, 15.533, 1.764], [22.749, 15.493, 1.807], [23.877, 15.769, 1.867], [26.337, 17.49, 2.134], [26.322, 18.43, 2.248], [26.596, 19.472, 2.469], [26.449, 20.576, 2.628], [26.607, 21.606, 2.83], [26.447, 22.569, 3.004], [26.503, 23.536, 3.218], [26.282, 24.467, 3.401], [26.285, 25.417, 3.599], [26.231, 26.474, 3.862], [26.249, 27.524, 4.084], [26.623, 28.474, 4.345], [29.581, 30.872, 5.197], [30.672, 31.194, 5.343], [31.704, 31.301, 5.636], [32.893, 31.379, 5.902], [34.029, 31.299, 6.014], [35.057, 31.268, 6.181], [36.168, 31.329, 6.258], [37.257, 31.162, 6.257], [38.344, 31.134, 6.252], [39.455, 31.221, 6.215], [40.553, 30.904, 6.167], [41.553, 31.007, 6.145], [42.694, 31.181, 6.144], [43.925, 31.519, 6.215]]
CTRL_L=[[26.013736724853516, 36.056116819381714, 5.705432662963867], [26.082675457000732, 36.856246842278374, 5.812834510803222], [26.5346253712972, 37.70646455552843, 5.918638954162597], [26.696009635925293, 38.67812933240618, 6.001250038146972], [26.752666234970093, 39.50956869125366, 6.044707069396972], [26.83216154575348, 40.44303739070892, 6.103300819396972], [26.843754768371582, 41.44004603794643, 6.124327430725097], [26.868135452270508, 42.23139572143555, 6.129729042053222], [26.881651878356934, 43.094032883644104, 6.137938270568847], [26.882996218545095, 44.09528718675886, 6.140715370178222], [26.882973384857177, 44.89672412872314, 6.145140419006347], [26.87950026988983, 45.763521671295166, 6.154112586975097], [26.855422973632812, 46.75535896846226, 6.156676063537597], [26.832558572292328, 47.747535943984985, 6.155363807678222], [26.808981132507324, 48.5984806060791, 6.144072303771972], [26.82697492837906, 49.396164774894714, 6.134276161193847], [26.935337781906128, 50.02466869354248, 6.113420257568359]]
CTRL_E=[[45.8296993970871, 34.14050531387329, 6.775572547912597], [46.55140209197998, 34.08427848815918, 6.769896278381347], [47.343143463134766, 34.0402638571603, 6.769926795959472], [48.14047985076904, 34.00305671691895, 6.774077186584472], [49.00340676307678, 33.96070611476898, 6.787352333068847], [49.874084091186525, 33.942600059509275, 6.800932655334472], [50.60690498352051, 34.03510840733846, 6.820647010803222], [51.371740659077965, 34.01785373687744, 6.852385292053222], [52.16036973680769, 34.36308601924351, 6.926390419006347], [52.97280979156494, 34.73236887795584, 7.016691932678222], [53.83463487625122, 35.121082592010495, 7.169005165100097], [54.599053382873535, 35.794500732421874, 7.225981483459472], [55.30145687527127, 36.23321829901801, 7.276915321350097], [56.174452100481304, 36.60944502694266, 7.306120643615722], [56.942757765452065, 37.0954860051473, 7.326536903381347], [57.75631945473807, 36.980534417288645, 7.327910194396972], [58.39517326354981, 37.131744384765625, 7.328581581115722]]
build_path('Path_HengwuBeidao',1.20,0.14,(0.72,0.96),9941,CTRL_H)
build_path('SV_Path_Lane',0.95,0.14,(0.72,0.96),9942,CTRL_L)
build_path('Path_HengwuCourtyardEast',1.00,0.13,(0.72,0.96),9943,CTRL_E)
for o in bpy.context.scene.objects:
    try: o.hide_set(False)
    except Exception: pass
bpy.ops.wm.save_mainfile()
print('V99J_SAVED')
