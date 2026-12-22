# v99e: rebuild EastBank_Path_YHLink U-shaped walkway with natural 2-col sloped flagstones + curbs + continuous bed
# replacing 291 small fan-arranged pavers and 103-box bed.
import bpy, bmesh, math, random
import numpy as np
CLAY=bpy.data.materials.get('ClayGrey')
# U path ordered west-top -> east -> south -> west-bottom: (x, y, z_top)
CTRL=[
 (48.80, 4.75, 2.950),
 (54.00, 4.75, 2.940),
 (60.00, 4.75, 2.930),
 (65.00, 4.75, 2.910),
 (66.80, 4.55, 2.890),
 (67.35, 3.80, 2.875),
 (67.55, 2.00, 2.860),
 (67.55,-2.00, 2.850),
 (67.55,-6.00, 2.840),
 (67.55,-9.50, 2.820),
 (67.35,-11.50, 2.790),
 (66.70,-12.50, 2.750),
 (65.20,-12.80, 2.715),
 (62.00,-12.80, 2.680),
 (57.00,-12.80, 2.620),
]
def cr(p0,p1,p2,p3,u):
    u2=u*u; u3=u2*u
    return 0.5*((2*p1)+(-p0+p2)*u+(2*p0-5*p1+4*p2-p3)*u2+(-p0+3*p1-3*p2+p3)*u3)
X=[];Y=[];Z=[]; n=len(CTRL)
for i in range(n-1):
    x0,y0,z0=CTRL[i]; x1,y1,z1=CTRL[i+1]; p0=CTRL[max(i-1,0)]; p3=CTRL[min(i+2,n-1)]
    for k in range(14):
        u=k/14
        X.append(x0+(x1-x0)*u); Y.append(cr(p0[1],y0,y1,p3[1],u)); Z.append(cr(p0[2],z0,z1,p3[2],u))
X.append(CTRL[-1][0]); Y.append(CTRL[-1][1]); Z.append(CTRL[-1][2])
X=np.array(X);Y=np.array(Y);Z=np.array(Z)
ds=np.sqrt(np.diff(X)**2+np.diff(Y)**2); S=np.concatenate([[0.0],np.cumsum(ds)]); LTOT=float(S[-1])
TX=np.gradient(X,S);TY=np.gradient(Y,S);TN=np.sqrt(TX*TX+TY*TY);TX/=TN;TY/=TN; NX=-TY;NY=TX
def interp(s):
    s=min(max(s,0.0),LTOT)
    i=int(np.searchsorted(S,s,side='right')-1); i=min(max(i,0),len(S)-2)
    t=(s-S[i])/max(S[i+1]-S[i],1e-6)
    return (float(X[i]+(X[i+1]-X[i])*t),float(Y[i]+(Y[i+1]-Y[i])*t),float(Z[i]+(Z[i+1]-Z[i])*t),
            float(TX[i]+(TX[i+1]-TX[i])*t),float(TY[i]+(TY[i+1]-TY[i])*t))
def local_pt(s,lat):
    x,y,z,tx,ty=interp(s); tl=math.hypot(tx,ty) or 1.0; tx/=tl; ty/=tl; nx,ny=-ty,tx
    return x+nx*lat,y+ny*lat,z,tx,ty,nx,ny
verts=[]; faces=[]
def add_slab(s0,s1,lat_c,w,top_off,thick,chamf=0.024,top_jitter=0.0):
    sm=0.5*(s0+s1); L=max(s1-s0,0.05)
    x,y,z,tx,ty=interp(sm); tl=math.hypot(tx,ty); tx/=tl; ty/=tl; nx,ny=-ty,tx
    x0,y0,z0,_,_=interp(s0); x1,y1,z1,_,_=interp(s1); slope=(z1-z0)/max(L,1e-6)
    zmid=0.5*(z0+z1)+top_off+top_jitter; hs=L/2; hw=w/2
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
rnd=random.Random(4471)
HALF=0.80; CURB_W=0.12; INNER=HALF-CURB_W; JOINT=0.024; ncol=2
col_w=(2*INNER-(ncol-1)*JOINT)/ncol
cols=[-INNER+col_w/2+i*(col_w+JOINT) for i in range(ncol)]
print('COLS',round(col_w,3),[round(c,3) for c in cols],'LTOT',round(LTOT,2))
for ci,lc in enumerate(cols):
    s=0.012+(0.34 if ci==1 else 0.0)
    if ci==1: add_slab(0.008,0.33,lc,col_w,0.0,0.085,0.024,rnd.uniform(-0.004,0.004)); s=0.36
    while s<LTOT-0.05:
        L=rnd.uniform(0.64,0.88); e=min(s+L,LTOT-0.012)
        if LTOT-e<0.24: e=LTOT-0.012
        add_slab(s+JOINT/2,e-JOINT/2,lc,col_w-0.004,0.0,0.085,0.024,rnd.uniform(-0.004,0.004)); s=e+0.015
for side in (-1,1):
    s=0.0; lat=side*(HALF-CURB_W/2)
    while s<LTOT-0.02:
        L=rnd.uniform(0.62,0.82); e=min(s+L,LTOT)
        if LTOT-e<0.22: e=LTOT
        add_slab(s+0.008,e-0.008,lat,CURB_W,0.027,0.115,0.020,rnd.uniform(-0.002,0.002)); s=e+0.011
def apply_obj_mesh(name,v,f,props):
    o=bpy.data.objects.get(name)
    if o is None: raise RuntimeError('missing '+name)
    old=o.data; me=bpy.data.meshes.new(name+'_v99e'); me.from_pydata(v,[],f); me.validate(); me.update()
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces)); bm.to_mesh(me); bm.free()
    if len(me.materials)==0: me.materials.append(CLAY)
    uv=me.uv_layers.new(name='UVMap')
    for poly in me.polygons:
        for li in poly.loop_indices:
            co=me.vertices[me.loops[li].vertex_index].co; uv.data[li].uv=(co.x*0.35,co.y*0.35)
    o.matrix_world.identity(); o.data=me
    if old and old.users==0: bpy.data.meshes.remove(old)
    for vg in list(o.vertex_groups): o.vertex_groups.remove(vg)
    vg=o.vertex_groups.new(name='WM_Base'); vg.add(list(range(len(me.vertices))),1.0,'REPLACE')
    o['wm_material_slot']='ClayGrey'; o['wm_lod']='HIGH'
    for k,val in props.items(): o[k]=val
    return o
apply_obj_mesh('EastBank_Path_YHLink',verts,faces,{
 'wm_v99':'v99b_premium_flat','wm_v99e':'eastbank_yhlink_2col_sloped_flagstones_low_curbs',
 'wm_route_type':'curved_2col_bluestone_flagstones_u_link_sloped_low_curbs',
 'wm_original_ref':'大观园东岸—怡红院连接石径',
})
bv=[];bf=[]
samples=np.linspace(0,LTOT,max(10,int(LTOT/0.55)+1)); BED_HALF=HALF+0.22; BED_TOP_OFF=-0.075; BED_BOT=-0.38
for s in samples:
    x,y,z,tx,ty,nx,ny=local_pt(s,0.0); l=math.hypot(nx,ny) or 1.0; nx/=l; ny/=l
    for lat,dz in ((-BED_HALF,BED_TOP_OFF),(BED_HALF,BED_TOP_OFF),(-BED_HALF+0.04,BED_BOT),(BED_HALF-0.04,BED_BOT)):
        bv.append((x+nx*lat,y+ny*lat,z+dz))
ns=len(samples)
for i in range(ns-1):
    a=i*4; b=(i+1)*4
    bf.append((a,a+1,b+1,b)); bf.append((a+2,b+2,b+3,a+3)); bf.append((a,a+2,b+2,b)); bf.append((a+1,b+1,b+3,a+3))
bf.append((0,2,3,1)); bf.append(((ns-1)*4,(ns-1)*4+1,(ns-1)*4+3,(ns-1)*4+2))
apply_obj_mesh('EastBank_Path_YHLink_Bed_v94',bv,bf,{
 'wm_v94':'centerline_inset_ground_follow_bed','wm_v99e':'eastbank_yhlink_clean_sloped_natural_bed',
 'wm_route_type':'continuous_bed_under_flagstones',
})
for o in bpy.context.scene.objects:
    try:
        if o.hide_get(): o.hide_set(False)
    except Exception: pass
bpy.ops.wm.save_mainfile()
print('YHLINK_REBUILT','verts',len(verts),'faces',len(faces),'bed_v',len(bv),'bed_f',len(bf),'LTOT',round(LTOT,2),'objs',len(bpy.context.scene.objects))
