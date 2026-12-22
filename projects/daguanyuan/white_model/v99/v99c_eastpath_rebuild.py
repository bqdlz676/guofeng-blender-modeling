# v99c: rebuild EastBank_Path_S (flagstone pavers + curbs) and its continuous bed,
# replacing the 806-box fish-scale bed and 105 scattered single pavers.
import bpy, bmesh, math, random
import numpy as np

CLAY = bpy.data.materials.get('ClayGrey')
# control points ordered south -> north: (y, x, z_top)
CTRL = [
    (-35.60, 48.95, 0.190),
    (-34.60, 49.32, 0.225),
    (-33.70, 49.58, 0.270),
    (-32.80, 49.58, 0.330),
    (-31.90, 49.58, 0.365),
    (-31.00, 49.64, 0.405),
    (-30.10, 49.56, 0.452),
    (-29.20, 49.32, 0.485),
    (-28.30, 49.08, 0.515),
    (-27.40, 48.90, 0.555),
    (-26.50, 48.92, 0.608),
    (-25.60, 48.84, 0.662),
    (-24.70, 48.94, 0.742),
    (-23.90, 49.04, 0.792),
    (-23.20, 49.12, 0.862),
    (-22.65, 49.16, 0.935),
]
def cr(p0,p1,p2,p3,u):
    u2=u*u; u3=u2*u
    return 0.5*((2*p1)+(-p0+p2)*u+(2*p0-5*p1+4*p2-p3)*u2+(-p0+3*p1-3*p2+p3)*u3)

# dense centerline table with arclength s (planar length)
Y=[]; X=[]; Z=[]
n=len(CTRL)
for i in range(n-1):
    y0,x0,z0=CTRL[i]; y1,x1,z1=CTRL[i+1]
    p0=CTRL[max(i-1,0)]; p3=CTRL[min(i+2,n-1)]
    steps=14
    for k in range(steps):
        u=k/steps
        Y.append(y0+(y1-y0)*u)
        X.append(cr(p0[1],x0,x1,p3[1],u))
        Z.append(cr(p0[2],z0,z1,p3[2],u))
Y.append(CTRL[-1][0]); X.append(CTRL[-1][1]); Z.append(CTRL[-1][2])
X=np.array(X); Y=np.array(Y); Z=np.array(Z)
ds=np.sqrt(np.diff(X)**2+np.diff(Y)**2)
S=np.concatenate([[0.0],np.cumsum(ds)])
LTOT=float(S[-1])
# tangents
TX=np.gradient(X,S); TY=np.gradient(Y,S)
TN=np.sqrt(TX*TX+TY*TY); TX/=TN; TY/=TN
# lateral normal (left side = +N) rotate tangent +90deg: (-TY, TX)
NX=-TY; NY=TX

def interp(s):
    s=min(max(s,0.0),LTOT)
    i=int(np.searchsorted(S,s,side='right')-1); i=min(max(i,0),len(S)-2)
    t=(s-S[i])/max(S[i+1]-S[i],1e-6)
    return (float(X[i]+(X[i+1]-X[i])*t), float(Y[i]+(Y[i+1]-Y[i])*t), float(Z[i]+(Z[i+1]-Z[i])*t),
            float(TX[i]+(TX[i+1]-TX[i])*t), float(TY[i]+(TY[i+1]-TY[i])*t),
            float(NX[i]+(NX[i+1]-NX[i])*t), float(NY[i]+(NY[i+1]-NY[i])*t))

def local_pt(s,lat):
    x,y,z,tx,ty,nx,ny=interp(s)
    l=math.hypot(nx,ny) or 1.0
    return x+nx/l*lat, y+ny/l*lat, z, tx, ty, nx/l, ny/l

verts=[]; faces=[]
def add_beveled_box(s0,s1,lat_c,w,top_off,thick,chamf=0.028,top_jitter=0.0):
    """4-corner slab along curved centerline between s0,s1; lateral width w; top = centerline z + top_off"""
    sc=(s0+s1)/2; sm=0.5*(s0+s1); L=max(s1-s0,0.05)
    x,y,z,tx,ty,nx,ny=local_pt(sm,lat_c)
    # renormalize tangent/normal
    tl=math.hypot(tx,ty); tx/=tl; ty/=tl
    nx,ny=-ty,tx
    hs=L/2; hw=w/2
    # slope along tangent from centerline z diff
    x0,y0,z0,_,_,_,_=local_pt(s0,lat_c); x1,y1,z1,_,_,_,_=local_pt(s1,lat_c)
    zmid=0.5*(z0+z1)+top_off+top_jitter
    def wp(lx,ly,dz):
        return (x + tx*lx + nx*ly, y + ty*lx + ny*ly, zmid + dz)
    # top inner ring (inset ch), mid outer ring at -ch, bottom ring at -thick
    ins_t=hs-chamf; ins_n=hw-chamf
    top=[wp(-ins_t,-ins_n,0.0), wp(ins_t,-ins_n,0.0), wp(ins_t,ins_n,0.0), wp(-ins_t,ins_n,0.0)]
    mid=[wp(-hs,-hw,-chamf), wp(hs,-hw,-chamf), wp(hs,hw,-chamf), wp(-hs,hw,-chamf)]
    # bottoms slightly narrower
    bs=hs-0.012; bn=hw-0.012
    bot=[wp(-bs,-bn,-thick), wp(bs,-bn,-thick), wp(bs,bn,-thick), wp(-bs,bn,-thick)]
    b=len(verts)
    verts.extend(top+mid+bot)
    # top face, chamfer band, sides, bottom
    faces.append((b,b+1,b+2,b+3))
    for i in range(4):
        j=(i+1)%4
        faces.append((b+4+i,b+8+i,b+8+j,b+4+j))
        faces.append((b+i,b+4+i,b+4+j,b+j))
    faces.append((b+8,b+11,b+10,b+9))

rnd=random.Random(3826)
# --- flagstone slabs: two columns inside curbs, staggered longitudinal joints ---
HALF=1.00; CURB_W=0.145; INNER=HALF-CURB_W  # 0.855
JOINT=0.026
col_w=(2*INNER-JOINT)/2   # 0.842
cols=[-(JOINT/2+col_w/2), (JOINT/2+col_w/2)]  # -0.434, +0.434
for ci,lc in enumerate(cols):
    s=0.015 + (0.42 if ci==1 else 0.0)
    # first short piece from 0 to first joint for right column? handle start cap separately
    if ci==1:
        # start segment 0..0.42 for right column
        add_beveled_box(0.01,0.40,lc,col_w,0.0,0.095,0.028, rnd.uniform(-0.004,0.004))
        s=0.415
    while s<LTOT-0.05:
        L=rnd.uniform(0.78,1.10)
        e=min(s+L,LTOT-0.012)
        if LTOT-e<0.28: e=LTOT-0.012
        add_beveled_box(s+JOINT/2,e-JOINT/2,lc,col_w-0.004,0.0,0.095,0.028, rnd.uniform(-0.005,0.005))
        s=e+0.016
# --- curbs: low long side stones both sides, segmented ---
for side in (-1,1):
    s=0.0
    lat=side*(HALF-CURB_W/2)
    while s<LTOT-0.02:
        L=rnd.uniform(0.70,0.92)
        e=min(s+L,LTOT)
        if LTOT-e<0.25: e=LTOT
        add_beveled_box(s+0.009,e-0.009,lat,CURB_W,0.032,0.135,0.022, rnd.uniform(-0.002,0.002))
        s=e+0.012

# assign mesh to EastBank_Path_S
def apply_obj_mesh(name, v, f, props):
    o=bpy.data.objects.get(name)
    if o is None: raise RuntimeError('missing '+name)
    old=o.data
    me=bpy.data.meshes.new(name+'_v99c'); me.from_pydata(v,[],f); me.validate(); me.update()
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces)); bm.to_mesh(me); bm.free()
    if len(me.materials)==0: me.materials.append(CLAY)
    uv=me.uv_layers.new(name='UVMap')
    for poly in me.polygons:
        for li in poly.loop_indices:
            co=me.vertices[me.loops[li].vertex_index].co
            uv.data[li].uv=(co.x*0.35,co.y*0.35)
    o.matrix_world.identity(); o.data=me
    if old and old.users==0: bpy.data.meshes.remove(old)
    # vertex group all
    for vg in list(o.vertex_groups): o.vertex_groups.remove(vg)
    vg=o.vertex_groups.new(name='WM_Base'); vg.add(list(range(len(me.vertices))),1.0,'REPLACE')
    o['wm_material_slot']='ClayGrey'; o['wm_lod']='HIGH'
    for k,val in props.items(): o[k]=val
    return o

apply_obj_mesh('EastBank_Path_S', verts, faces, {
    'wm_v99':'v99b_premium_flat',
    'wm_v99b':'eastbank_natural_ring_1_flagstone_2col_staggered_curbs',
    'wm_route_type':'curved_2col_bluestone_flagstones_with_low_curbs',
    'wm_original_ref':'大观园东岸园路—第17回自然曲折石径意',
})

# --- continuous bed under pavers/curbs ---
bv=[]; bf=[]
samples=np.linspace(0,LTOT,max(10,int(LTOT/0.55)+1))
BED_HALF=HALF+0.22; BED_TOP_OFF=-0.085; BED_BOT=-0.50
for s in samples:
    x,y,z,tx,ty,nx,ny=local_pt(s,0.0)
    l=math.hypot(nx,ny) or 1.0; nx/=l; ny/=l
    for lat,dz in ((-BED_HALF,BED_TOP_OFF),(BED_HALF,BED_TOP_OFF),(-BED_HALF+0.05,BED_BOT),(BED_HALF-0.05,BED_BOT)):
        bv.append((x+nx*lat, y+ny*lat, z+dz))
ns=len(samples)
for i in range(ns-1):
    a=i*4; b=(i+1)*4
    bf.append((a,a+1,b+1,b))      # top
    bf.append((a+2,b+2,b+3,a+3))  # bottom
    bf.append((a,a+2,b+2,b))      # left side
    bf.append((a+1,b+1,b+3,a+3))  # right side
bf.append((0,2,3,1)); bf.append(((ns-1)*4,(ns-1)*4+1,(ns-1)*4+3,(ns-1)*4+2))
apply_obj_mesh('EastBank_Path_S_Bed_v94', bv, bf, {
    'wm_v94':'centerline_inset_ground_follow_bed',
    'wm_v99b':'eastbank_path_s_clean_natural_bed',
    'wm_route_type':'continuous_bed_under_flagstones',
})

for o in bpy.context.scene.objects:
    try:
        if o.hide_get(): o.hide_set(False)
    except Exception: pass
bpy.ops.wm.save_mainfile()
print('EASTPATH_REBUILT','verts',len(verts),'faces',len(faces),'bed_v',len(bv),'bed_f',len(bf),'LTOT',round(LTOT,2),'objs',len(bpy.context.scene.objects))
