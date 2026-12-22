# v99k: rebuild Path_OuxiangAccess & Path_LakeWest with measured binned centerlines -> 2-col sloped flagstones + curbs + continuous beds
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
        old=o.data; me=bpy.data.meshes.new(name+'_v99k'); me.from_pydata(v,[],f); me.validate(); me.update()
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
    apply_obj(nm,verts,faces,{'wm_v99':'v99b_premium_flat','wm_v99k':'loop_2col_sloped_flagstones_low_curbs','wm_route_type':'curved_2col_bluestone_flagstones_loop_sloped_low_curbs'})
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
    apply_obj(nm+'_Bed_v94',bv,bf,{'wm_v94':'centerline_inset_ground_follow_bed','wm_v99k':'loop_clean_sloped_natural_bed','wm_route_type':'continuous_bed_under_flagstones'})
    print('V99H_DONE',nm,'v',len(verts),'f',len(faces),'bed_v',len(bv),'bed_f',len(bf),'LTOT',round(LTOT,2),'CTRL',len(CTRL),'P0',[round(x,2) for x in CTRL[0]],'P1',[round(x,2) for x in CTRL[-1]])
CTRL_E=[[61.472, 37.165, 7.295], [62.364, 36.269, 7.283], [63.51, 35.49, 7.233], [64.574, 34.872, 7.181], [65.53, 34.117, 7.111], [66.476, 33.257, 7.008], [67.281, 32.289, 6.872], [68.039, 31.573, 6.784], [68.632, 30.599, 6.585], [69.121, 29.64, 6.355], [69.461, 28.57, 6.088], [70.062, 27.956, 5.941], [70.271, 26.914, 5.638], [70.497, 26.052, 5.388], [70.784, 25.284, 5.183], [71.108, 24.604, 5.027], [71.194, 23.77, 4.781], [71.366, 23.057, 4.566], [71.537, 22.394, 4.404], [71.66, 21.613, 4.241], [71.77, 20.872, 4.056], [72.013, 20.321, 3.931], [71.902, 19.691, 3.81], [71.974, 19.048, 3.698], [72.116, 18.336, 3.592], [72.089, 17.639, 3.49], [72.133, 16.986, 3.4], [72.155, 16.275, 3.316], [72.355, 15.482, 3.225], [72.252, 14.793, 3.162], [72.301, 14.06, 3.105], [72.247, 13.249, 3.061], [72.322, 12.333, 3.029], [72.224, 11.482, 3.013], [72.197, 10.51, 3.013], [71.989, 9.539, 3.012], [71.664, 8.596, 3.01], [71.36, 7.63, 3.008], [70.972, 6.702, 2.986], [70.342, 5.864, 2.964], [69.625, 5.085, 2.918], [68.93, 4.344, 2.889], [68.048, 3.866, 2.855], [67.251, 3.253, 2.838], [66.191, 2.965, 2.829], [65.107, 2.781, 2.817], [64.173, 2.527, 2.813], [63.192, 2.549, 2.813], [62.16, 2.301, 2.811], [61.058, 2.376, 2.812], [59.996, 2.4, 2.823], [58.96, 2.452, 2.857], [57.841, 2.444, 2.897], [56.682, 2.471, 2.94], [55.59, 2.697, 2.963], [54.394, 2.653, 2.996], [53.155, 2.796, 3.019], [51.903, 3.001, 3.025], [50.937, 3.596, 3.026], [49.669, 3.933, 3.005]]
CTRL_X=[[-47.212, 38.075, 7.533], [-46.264, 37.361, 7.55], [-45.118, 36.913, 7.48], [-44.191, 37.027, 7.469], [-43.262, 37.063, 7.454], [-42.313, 37.198, 7.442], [-41.426, 37.283, 7.402], [-40.418, 37.413, 7.377], [-39.455, 37.31, 7.321], [-38.563, 37.159, 7.286], [-37.615, 36.902, 7.247], [-36.735, 36.506, 7.142], [-35.913, 35.96, 7.0], [-35.187, 35.187, 6.777], [-34.503, 34.492, 6.527], [-34.035, 33.669, 6.28], [-33.576, 32.85, 6.01], [-33.241, 31.98, 5.766], [-32.833, 31.219, 5.54], [-32.722, 30.266, 5.319], [-32.388, 29.544, 5.049], [-32.135, 28.813, 4.852], [-31.978, 28.022, 4.661], [-32.007, 27.231, 4.502], [-31.809, 26.517, 4.327], [-31.754, 25.82, 4.164], [-31.556, 25.149, 4.001], [-31.632, 24.413, 3.845], [-31.609, 23.753, 3.695], [-31.592, 23.09, 3.546], [-31.572, 22.426, 3.388], [-31.499, 21.692, 3.247], [-31.624, 20.941, 3.121], [-31.49, 20.126, 2.985], [-31.641, 19.444, 2.856], [-31.649, 18.71, 2.743], [-31.771, 17.929, 2.629], [-31.765, 17.019, 2.452], [-31.933, 16.204, 2.381], [-32.125, 15.272, 2.335], [-32.352, 14.365, 2.276], [-32.629, 13.458, 2.309], [-33.069, 12.621, 2.402], [-33.443, 11.675, 2.484], [-34.167, 11.03, 2.652], [-34.958, 10.376, 2.85], [-35.863, 9.906, 2.983], [-36.681, 9.447, 3.037], [-37.606, 9.28, 3.081], [-38.504, 8.961, 3.107], [-39.47, 8.936, 3.14], [-40.42, 8.71, 3.158], [-41.41, 8.784, 3.172], [-42.394, 8.67, 3.182], [-43.307, 8.934, 3.198], [-44.183, 8.735, 3.204], [-45.057, 9.027, 3.201], [-46.054, 9.197, 3.204], [-47.002, 9.344, 3.189], [-47.943, 9.503, 3.188], [-48.927, 9.722, 3.155], [-49.842, 10.033, 3.148], [-50.682, 10.533, 3.093], [-51.412, 11.083, 3.071]]
CTRL_R=[[69.843, -41.637, 0.604], [69.728, -40.812, 0.621], [69.498, -39.929, 0.632], [69.257, -39.037, 0.662], [69.127, -38.078, 0.686], [68.744, -37.178, 0.712], [68.769, -36.259, 0.741], [68.53, -35.395, 0.769], [68.422, -34.454, 0.809], [68.286, -33.56, 0.836], [68.219, -32.732, 0.884], [68.32, -31.856, 0.915], [68.181, -30.937, 0.953], [68.126, -29.973, 0.997], [68.078, -29.007, 1.024], [68.054, -28.227, 1.044], [68.023, -27.385, 1.081], [67.986, -26.414, 1.113], [67.956, -25.44, 1.17], [67.928, -24.597, 1.212], [67.915, -23.813, 1.291], [67.898, -22.834, 1.383], [67.868, -21.86, 1.481], [67.736, -20.937, 1.588], [67.925, -20.127, 1.669], [67.762, -19.273, 1.785], [67.707, -18.309, 1.911], [67.656, -17.344, 2.036], [67.498, -16.436, 2.161], [67.655, -15.63, 2.261], [67.358, -14.735, 2.394], [67.57, -14.088, 2.423]]
build_path('Path_EastLoop',1.05,0.13,(0.72,0.96),9951,CTRL_E)
build_path('Path_XiaoxiangDaoxiang',1.02,0.13,(0.72,0.96),9952,CTRL_X)
build_path('EastRing_Path_S',1.05,0.13,(0.72,0.96),9953,CTRL_R)
for o in bpy.context.scene.objects:
    try: o.hide_set(False)
    except Exception: pass
bpy.ops.wm.save_mainfile()
print('V99K_SAVED')
