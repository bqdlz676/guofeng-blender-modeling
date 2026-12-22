# v99b: 按原著第38回“后面又有曲折竹桥暗接”重做藕香榭后曲折竹桥 + 东岸石埠 + 清桥头植被
import bpy, bmesh, math, numpy as np
from mathutils import Vector
SC=bpy.context.scene; CLAY=bpy.data.materials.get('ClayGrey')
def make_mesh(name, verts, faces, smooth=False):
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.validate(); me.update()
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces)); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth=smooth
    if CLAY: me.materials.append(CLAY)
    return me
def ensure_uv_vg(ob, lod='HIGH'):
    me=ob.data
    if len(me.uv_layers)==0 and len(me.polygons)>0:
        uvl=me.uv_layers.new(name='UVMap'); nl=len(me.loops)
        li=np.empty(nl,dtype=np.int32); me.loops.foreach_get('vertex_index',li)
        co=np.empty(len(me.vertices)*3,dtype=np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
        pn=np.empty(len(me.polygons)*3,dtype=np.float32); me.polygons.foreach_get('normal',pn); pn=pn.reshape(-1,3)
        pt=np.empty(len(me.polygons),dtype=np.int32); me.polygons.foreach_get('loop_total',pt)
        nr=np.repeat(pn,pt,axis=0); ax=np.abs(nr).argmax(1); v=co[li]; uv=np.empty((nl,2),dtype=np.float32)
        m0=ax==0; m1=ax==1; m2=ax==2
        uv[m0]=v[m0][:,[1,2]]*0.5; uv[m1]=v[m1][:,[0,2]]*0.5; uv[m2]=v[m2][:,[0,1]]*0.5
        uvl.data.foreach_set('uv',uv.ravel())
    if len(ob.vertex_groups)==0:
        vg=ob.vertex_groups.new(name='WM_All'); vg.add(list(range(len(me.vertices))),1.0,'REPLACE')
    ob['wm_material_slot']='ClayGrey'; ob['wm_lod']=lod

def add_tube(verts, faces, pts, radii, sides=7, caps=True):
    base=len(verts); n=len(pts)
    for k in range(n):
        px,py,pz=pts[k]; r=radii[k] if hasattr(radii,'__len__') else radii
        for s in range(sides):
            a=2*math.pi*s/sides; verts.append((px+r*math.cos(a),py+r*math.sin(a),pz))
    for k in range(n-1):
        for s in range(sides):
            a=base+k*sides+s; b=base+k*sides+(s+1)%sides
            c=base+(k+1)*sides+(s+1)%sides; d=base+(k+1)*sides+s
            faces.append((a,b,c,d))
    if caps:
        faces.append(tuple(base+s for s in range(sides-1,-1,-1)))
        faces.append(tuple(base+(n-1)*sides+s for s in range(sides)))
def add_ball(verts, faces, c, r, seg=8, zs=1.25):
    cx,cy,cz=c; base=len(verts); rings=4
    verts.append((cx,cy,cz+r*zs))
    for ri in range(1,rings):
        phi=math.pi*ri/rings; rr=r*math.sin(phi); zz=cz+r*zs*math.cos(phi)
        for s in range(seg):
            a=2*math.pi*s/seg; verts.append((cx+rr*math.cos(a),cy+rr*math.sin(a),zz))
    verts.append((cx,cy,cz-r*zs)); bot=len(verts)-1
    for s in range(seg): faces.append((base, base+1+s, base+1+(s+1)%seg))
    for ri in range(rings-2):
        a0=base+1+ri*seg; b0=base+1+(ri+1)*seg
        for s in range(seg): faces.append((a0+s,a0+(s+1)%seg,b0+(s+1)%seg,b0+s))
    a0=base+1+(rings-2)*seg
    for s in range(seg): faces.append((a0+s, bot, a0+(s+1)%seg))
def add_box(verts, faces, x0,x1,y0,y1,z0,z1):
    b=len(verts)
    for z in (z0,z1):
        for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1)): verts.append((x,y,z))
    for q in ((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)): faces.append(tuple(b+i for i in q))
def add_bevel_box(verts, faces, x0,x1,y0,y1,z0,z1,bev=0.04):
    # chamfered vertical edges + top edges by simple 12-corner block (octagon-ish footprint)
    b=len(verts); c=bev
    pts=[(x0+c,y0),(x1-c,y0),(x1,y0+c),(x1,y1-c),(x1-c,y1),(x0+c,y1),(x0,y1-c),(x0,y0+c)]
    for z in (z0,z1):
        for x,y in pts: verts.append((x,y,z))
    for i in range(8):
        j=(i+1)%8
        faces.append((b+i,b+j,b+8+j,b+8+i))
    faces.append(tuple(b+i for i in range(7,-1,-1)))
    faces.append(tuple(b+8+i for i in range(8)))
def add_box_rot(verts, faces, cx,cy,cz, sx,sy,sz, ang):
    b=len(verts); ca,sa=math.cos(ang),math.sin(ang)
    for dz in (-sz/2,sz/2):
        for dx,dy in ((-sx/2,-sy/2),(sx/2,-sy/2),(sx/2,sy/2),(-sx/2,sy/2)):
            verts.append((cx+dx*ca-dy*sa, cy+dx*sa+dy*ca, cz+dz))
    for q in ((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)): faces.append(tuple(b+i for i in q))

# ---------------- target design ----------------
NODES=[(43.95,-37.28),(45.15,-36.70),(46.65,-37.62),(48.12,-36.32)]
P=[np.array(p,dtype=float) for p in NODES]
HW=0.86  # deck half width
segs=[]; S=0.0; s_starts=[]
for i in range(len(P)-1):
    v=P[i+1]-P[i]; L=float(np.linalg.norm(v)); u=v/L; n=np.array([-u[1],u[0]])
    segs.append((L,u,n)); s_starts.append(S); S+=L
LTOT=S; Z0=0.80; Z1=0.305; ARCH=0.105
def deck_z(s):
    s=min(max(s,0.0),LTOT)
    return Z0+(Z1-Z0)*(s/LTOT)+ARCH*math.sin(math.pi*s/LTOT)
# miter half-width vectors at each node (left side)
ML=[]
for i in range(len(P)):
    if i==0: ML.append(segs[0][2]*HW)
    elif i==len(P)-1: ML.append(segs[-1][2]*HW)
    else:
        n0=segs[i-1][2]; n1=segs[i][2]; dot=float(np.dot(n0,n1))
        ML.append((n0+n1)/(1.0+dot)*HW)
# print geometry summary
print('V99B_NEW_NODES',[tuple(round(float(x),2) for x in p) for p in P],'L',round(LTOT,2))
for i,(L,u,n) in enumerate(segs): print('V99B_SEG',i,'L',round(L,2),'ang',round(math.degrees(math.atan2(u[1],u[0])),1),'z',round(deck_z(s_starts[i]),2),round(deck_z(s_starts[i]+L),2))

# ---------------- remove old bridge & landing ----------------
for o in list(bpy.data.objects):
    if o.name=='OXv2_BambooBridge_E' or o.name=='OXv2_BambooBridge_E_Landing' or o.name.startswith('OXv2_OUX_Stairs_'):
        me=o.data; bpy.data.objects.remove(o,do_unlink=True)
        if me and me.users==0 and isinstance(me,bpy.types.Mesh): bpy.data.meshes.remove(me)
old=None
col=None
if old:
    cols=[c for c in old.users_collection if c]; col=cols[0] if cols else None
    me=old.data; bpy.data.objects.remove(old,do_unlink=True)
    if me.users==0: bpy.data.meshes.remove(me)
if col is None:
    col=bpy.data.collections.get('FullGarden') or SC.collection
print('V99B_COL',col.name)

# ---------------- build new zigzag bridge ----------------
verts=[]; faces=[]
# base ribbon deck (top/bottom/sides) sampled per segment
for i in range(len(P)-1):
    L,u,n=segs[i]; s0=s_starts[i]; N=max(4,int(L/0.20))
    rows=[]
    for k in range(N+1):
        t=k/N; C=P[i]+(P[i+1]-P[i])*t; ml=ML[i]*(1-t)+ML[i+1]*t
        Lp=C+ml; Rp=C-ml; z=deck_z(s0+t*L); rows.append((Lp,Rp,z))
    # top and bottom surfaces
    base_top=len(verts)
    for Lp,Rp,z in rows: verts.append((float(Lp[0]),float(Lp[1]),z)); verts.append((float(Rp[0]),float(Rp[1]),z))
    base_bot=len(verts)
    for Lp,Rp,z in rows: verts.append((float(Lp[0]),float(Lp[1]),z-0.095)); verts.append((float(Rp[0]),float(Rp[1]),z-0.095))
    for k in range(N):
        a=base_top+2*k; b=a+2; c=b+1; d=a+1
        faces.append((a,b,c,d))                 # top
        a=base_bot+2*k; b=a+2; c=b+1; d=a+1
        faces.append((a,d,c,b))                 # bottom
        # left side
        faces.append((base_top+2*k, base_bot+2*k, base_bot+2*k+2, base_top+2*k+2))
        # right side
        faces.append((base_top+2*k+1, base_top+2*k+3, base_bot+2*k+3, base_bot+2*k+1))
    # end caps per segment only at true bridge ends
    if i==0:
        faces.append((base_top,base_top+1,base_bot+1,base_bot))
    if i==len(P)-2:
        faces.append((base_top+2*N,base_bot+2*N,base_bot+2*N+1,base_top+2*N+1))
# plank boards above base (real bamboo/wood strips)
for i in range(len(P)-1):
    L,u,n=segs[i]; s0=s_starts[i]; ang=math.atan2(u[1],u[0])
    nb=max(2,int(round(L/0.175)))
    for j in range(nb):
        t0=(j+0.07)/nb; t1=(j+0.87)/nb; tm=(t0+t1)/2
        C=P[i]+(P[i+1]-P[i])*tm; ml=ML[i]*(1-tm)+ML[i+1]*tm
        Lp=C+ml; Rp=C-ml; zm=deck_z(s0+tm*L)
        w=float(np.linalg.norm(Lp-Rp)); cx=(Lp[0]+Rp[0])/2; cy=(Lp[1]+Rp[1])/2
        add_box_rot(verts,faces,float(cx),float(cy),zm+0.012,(t1-t0)*L-0.016,w-0.014,0.038,ang)
# long bamboo beams under deck
for frac in (-0.72,-0.25,0.25,0.72):
    for i in range(len(P)-1):
        L,u,n=segs[i]; s0=s_starts[i]; npts=max(2,int(L/0.65))
        pts=[]
        for k in range(npts+1):
            t=k/npts; C=P[i]+(P[i+1]-P[i])*t; ml=(ML[i]*(1-t)+ML[i+1]*t)*frac
            pts.append((float(C[0]+ml[0]),float(C[1]+ml[1]),deck_z(s0+t*L)-0.135))
        add_tube(verts,faces,pts,[0.055]*(npts+1),sides=7)
# cross bamboo beams
for i in range(len(P)-1):
    L,u,n=segs[i]; s0=s_starts[i]; ncr=max(1,int(L/0.78))
    for k in range(ncr):
        t=(k+0.5)/ncr; C=P[i]+(P[i+1]-P[i])*t; ml=(ML[i]*(1-t)+ML[i+1]*t)*0.96
        z=deck_z(s0+t*L)-0.165
        add_tube(verts,faces,[(float(C[0]+ml[0]),float(C[1]+ml[1]),z),(float(C[0]-ml[0]),float(C[1]-ml[1]),z)],[0.05,0.05],sides=7)
# railings both sides: top & mid bamboo rails, posts with bud caps
for side in (1,-1):
    # collect rail polyline points along segments
    rail_pts_top=[]; rail_pts_mid=[]; node_pts=[]
    for i in range(len(P)-1):
        L,u,n=segs[i]; s0=s_starts[i]; nsp=max(2,int(L/0.55))
        for k in range(nsp+1):
            if i>0 and k==0: continue
            t=k/nsp; C=P[i]+(P[i+1]-P[i])*t; ml=(ML[i]*(1-t)+ML[i+1]*t)*side
            x=float(C[0]+ml[0]); y=float(C[1]+ml[1]); z=deck_z(s0+t*L)
            rail_pts_top.append((x,y,z+0.90)); rail_pts_mid.append((x,y,z+0.46))
            node_pts.append((x,y,z,t,i))
    add_tube(verts,faces,rail_pts_top,[0.045]*len(rail_pts_top),sides=7)
    add_tube(verts,faces,rail_pts_mid,[0.032]*len(rail_pts_mid),sides=7)
    # posts roughly 1.0m spacing incl. bends/ends
    post_s=[0.0]
    for i in range(len(P)-1): post_s.append(s_starts[i]+segs[i][0]*0.5); post_s.append(s_starts[i]+segs[i][0])
    # dedupe
    pp=[]
    for s in post_s:
        if not pp or abs(s-pp[-1])>0.35: pp.append(s)
    def edge_pt_at(s):
        for i in range(len(P)-1):
            if s<=s_starts[i]+segs[i][0]+1e-6 or i==len(P)-2:
                t=min(max((s-s_starts[i])/segs[i][0],0),1)
                C=P[i]+(P[i+1]-P[i])*t; ml=(ML[i]*(1-t)+ML[i+1]*t)*side
                return (float(C[0]+ml[0]),float(C[1]+ml[1]),deck_z(s0 if False else s))
    for s in pp:
        x,y,z=edge_pt_at(s)
        add_tube(verts,faces,[(x,y,z-0.06),(x,y,z+1.04)],[0.058,0.05],sides=8)
        add_ball(verts,faces,(x,y,z+1.10),0.075,seg=8,zs=1.3)
        for zz in (z+0.24,z+0.52,z+0.80):
            add_tube(verts,faces,[(x,y,zz),(x,y,zz+0.035)],[0.065,0.065],sides=8)
# water piles at stations
for frac in (0.22,0.52,0.80):
    s=LTOT*frac
    for i in range(len(P)-1):
        if s<=s_starts[i]+segs[i][0] or i==len(P)-2:
            t=min(max((s-s_starts[i])/segs[i][0],0),1); C=P[i]+(P[i+1]-P[i])*t; ml=(ML[i]*(1-t)+ML[i+1]*t)*0.62; z=deck_z(s); break
    for side in (1,-1):
        x=float(C[0]+ml[0]*side); y=float(C[1]+ml[1]*side)
        add_tube(verts,faces,[(x,y,z-0.10),(x,y,-1.55)],[0.072,0.085],sides=8)
    add_tube(verts,faces,[(float(C[0]-ml[0]),float(C[1]-ml[1]),z-0.20),(float(C[0]+ml[0]),float(C[1]+ml[1]),z-0.20)],[0.05,0.05],sides=7)
# west threshold beam + east end beam
for i,s in ((0,0.25),(len(P)-2,s_starts[-1]+segs[-1][0]-0.25)):
    t=0.0 if i==0 else 1.0; C=P[i]+(P[i+1]-P[i])*t; ml=ML[i]*1.0; z=deck_z(s)
    add_tube(verts,faces,[(float(C[0]+ml[0]),float(C[1]+ml[1]),z-0.06),(float(C[0]-ml[0]),float(C[1]-ml[1]),z-0.06)],[0.07,0.07],sides=8)
br=bpy.data.objects.new('OXv2_BambooBridge_E', make_mesh('OXv2_BambooBridge_E', verts, faces, smooth=False))
col.objects.link(br); ensure_uv_vg(br,'HIGH')
br['wm_v99']='original_novel_38_zigzag_bamboo_bridge'; br['wm_original_ref']='红楼梦第38回：藕香榭后面又有曲折竹桥暗接'
print('V99B_BRIDGE_VERTS',len(verts),'faces',len(faces))

# ---------------- east landing slab ----------------
lv=[]; lf=[]
add_bevel_box(lv,lf,47.25,50.75,-36.98,-35.02,0.02,0.27,bev=0.05)
# north step to path
add_bevel_box(lv,lf,47.55,50.45,-35.18,-34.82,0.02,0.215,bev=0.04)
# low south/east/west rim
add_box(lv,lf,47.25,50.75,-37.06,-36.88,0.27,0.365)
add_box(lv,lf,50.57,50.75,-37.06,-35.02,0.27,0.365)
add_box(lv,lf,47.25,47.43,-37.06,-35.02,0.27,0.365)
# four stone corner posts with lotus caps
for cx,cy in ((47.52,-36.88),(50.48,-36.88),(47.52,-35.12),(50.48,-35.12)):
    add_tube(lv,lf,[(cx,cy,0.24),(cx,cy,0.86)],[0.105,0.09],sides=8)
    add_box(lv,lf,cx-0.14,cx+0.14,cy-0.14,cy+0.14,0.84,0.92)
    add_ball(lv,lf,(cx,cy,1.00),0.09,seg=8,zs=1.25)
land=bpy.data.objects.new('OXv2_BambooBridge_E_Landing', make_mesh('OXv2_BambooBridge_E_Landing', lv, lf, smooth=False))
col.objects.link(land); ensure_uv_vg(land,'HIGH'); land['wm_v99']='east_bank_stone_landing_connects_path_S'
print('V99B_LANDING_VERTS',len(lv),'faces',len(lf))

# ---------------- stone stairs: outer terrace/bridge level 0.80 <-> pavilion floor 1.68 (east + north) ----------------
def build_stairs(name, axis, edge, center, width, floor_z=1.68, bottom_z=0.80, nstep=6, flip=1, run=1.65):
    # axis 'x': steps project +x from x=edge; axis 'y': steps project +y from y=edge (flip=-1 to project -)
    v=[]; f=[]; tread=run/nstep; rise=(floor_z-bottom_z)/nstep
    for k in range(nstep):
        top=floor_z-(k+1)*rise
        a0=edge+flip*k*tread; a1=edge+flip*(k+1)*tread
        lo,hi=min(a0,a1),max(a0,a1)
        if axis=='x': add_bevel_box(v,f,lo,hi,center-width/2,center+width/2,0.70,top,bev=0.025)
        else: add_bevel_box(v,f,center-width/2,center+width/2,lo,hi,0.70,top,bev=0.025)
    # low side cheek blocks stepped (visual stringers)
    for s in (-1,1):
        off=center+s*(width/2+0.11)
        for k in range(0,nstep,2):
            top=floor_z-(k+1)*rise+0.14
            a0=edge+flip*(k-0.12)*tread; a1=edge+flip*(k+2.05)*tread
            lo,hi=min(a0,a1),max(a0,a1)
            if axis=='x': add_bevel_box(v,f,lo,hi,off-0.10,off+0.10,0.74,top,bev=0.025)
            else: add_bevel_box(v,f,off-0.10,off+0.10,lo,hi,0.74,top,bev=0.025)
    # top newel posts
    for s in (-1,1):
        p=center+s*(width/2+0.22)
        if axis=='x': px,py=edge-0.05, p
        else: px,py=p, edge-0.05
        add_tube(v,f,[(px,py,floor_z-0.05),(px,py,floor_z+0.62)],[0.10,0.085],sides=8)
        add_box(v,f,px-0.13,px+0.13,py-0.13,py+0.13,floor_z+0.60,floor_z+0.68)
        add_ball(v,f,(px,py,floor_z+0.77),0.085,seg=8,zs=1.25)
    ob=bpy.data.objects.new(name,make_mesh(name,v,f,smooth=False)); col.objects.link(ob)
    ensure_uv_vg(ob,'HIGH'); ob['wm_v99']='ouxie_stair_original_38_access'; ob['wm_original_ref']='红楼梦第38回：藕香榭左右廊通、跨水接岸；后曲折竹桥暗接'
    print('V99B_STAIRS',name,'verts',len(v),'faces',len(f))
    return ob
build_stairs('OXv2_OUX_Stairs_E','x',42.30,-37.28,2.10,flip=1)
build_stairs('OXv2_OUX_Stairs_N','y',-33.01,37.19,1.70,flip=1,run=1.40)

# ---------------- trim vegetation & stray chishou at west mouth ----------------
def seg_dist2(px,py):
    best=1e9
    for i in range(len(P)-1):
        ax,ay=P[i]; bx,by=P[i+1]; vx=bx-ax; vy=by-ay; L2=vx*vx+vy*vy
        t=max(0.0,min(1.0,((px-ax)*vx+(py-ay)*vy)/L2))
        dx=px-(ax+t*vx); dy=py-(ay+t*vy); best=min(best,dx*dx+dy*dy)
    return best
def in_clear(x,y,pad=0.0):
    if seg_dist2(x,y) < (HW+0.46+pad)**2: return True
    if 47.0-pad<x<51.05+pad and -37.30-pad<y<-34.55+pad: return True
    if 42.45-pad<x<43.95+pad and -38.75-pad<y<-35.82+pad: return True
    return False
trim_names=['ShoreBankShrubB_13_1','ShoreBankShrubB_13_0','Shore_WillowGrass_6_1','Aq34_Calamus_17','Aq34_WaterGrass_10','Aq34_WaterGrass_04','Aq34_WaterGrass_11','Aq34_WaterGrass_07']
for nm in trim_names:
    ob=bpy.data.objects.get(nm)
    if not ob or ob.type!='MESH': continue
    bm=bmesh.new(); bm.from_mesh(ob.data); bm.verts.ensure_lookup_table(); mw=ob.matrix_world
    kill=[]
    for v in bm.verts:
        q=mw@v.co
        if in_clear(q.x,q.y): kill.append(v)
    if kill:
        bmesh.ops.delete(bm,geom=kill,context='VERTS'); bm.to_mesh(ob.data); ob.data.update()
        print('V99B_TRIM',nm,'removed_verts',len(kill),'remain',len(ob.data.vertices))
    bm.free()
# trim 台基螭首/连珠/基座线脚 at east & north stair doors
for nm in ('Pv36_Chishou_X50','Pv41_Beads_X50','Pv38_Lotus_X50','Pv37_BaseTrim_X50'):
    ob=bpy.data.objects.get(nm)
    if not ob: continue
    bm=bmesh.new(); bm.from_mesh(ob.data); mw=ob.matrix_world; kill=[]
    for v in bm.verts:
        q=mw@v.co
        inE=(41.95<q.x<42.72 and -38.50<q.y<-36.05 and 1.02<q.z<2.05)
        inN=(35.90<q.x<38.50 and -33.50<q.y<-32.50 and 1.02<q.z<2.05)
        if inE or inN: kill.append(v)
    if kill:
        bmesh.ops.delete(bm,geom=kill,context='VERTS'); bm.to_mesh(ob.data); ob.data.update()
        print('V99B_TRIM_DOOR',nm,'removed',len(kill),'remain',len(ob.data.vertices))
    bm.free()
# move rock if it collides with landing/bridge
ob=bpy.data.objects.get('Shore_WillowRock_6_0')
if ob:
    hit=0
    mw=ob.matrix_world
    for v in ob.data.vertices:
        q=mw@v.co
        if in_clear(q.x,q.y,0.15): hit+=1
    if hit:
        ob.location.x+=0.75; ob.location.y-=0.55
        print('V99B_MOVED Shore_WillowRock_6_0 hit',hit,'to',tuple(round(x,2) for x in ob.location))
# save
bpy.ops.wm.save_mainfile()
print('V99B_SAVED objects',len(SC.objects))
