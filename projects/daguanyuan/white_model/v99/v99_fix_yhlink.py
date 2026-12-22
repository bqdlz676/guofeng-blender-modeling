# v99: rebuild EastBank_Path_YHLink U-ring cleanly (no fan head in front of Qiushuang/QS gate), terminal merges at QS axis south end
import bpy, bmesh, math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
SC=bpy.context.scene; CLAY=bpy.data.materials.get('ClayGrey')
dg=bpy.context.evaluated_depsgraph_get(); TERR=bpy.data.objects.get('Terrain_Main'); TBVH=BVHTree.FromObject(TERR,dg) if TERR else None
DOWN=Vector((0,0,-1)); UPZ=500.0
def terr_z(x,y):
    if TBVH is None: return 2.8
    h=TBVH.ray_cast(Vector((float(x),float(y),UPZ)),DOWN); return float(h[0].z) if h[0] is not None else 2.8
def mesh_from(name, verts, faces, smooth=False):
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.validate(); me.update()
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces)); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth=smooth
    if CLAY: me.materials.append(CLAY)
    return me
def ensure_uv_vg(ob):
    me=ob.data
    if len(me.uv_layers)==0 and len(me.polygons)>0:
        uv=me.uv_layers.new(name='UVMap')
        for poly in me.polygons:
            n=poly.normal; ax=max(range(3),key=lambda i:abs(n[i]))
            for li in poly.loop_indices:
                co=me.vertices[me.loops[li].vertex_index].co
                if ax==0: uv.data[li].uv=(co.y*.5,co.z*.5)
                elif ax==1: uv.data[li].uv=(co.x*.5,co.z*.5)
                else: uv.data[li].uv=(co.x*.5,co.y*.5)
    if len(ob.vertex_groups)==0:
        vg=ob.vertex_groups.new(name='WM_All'); vg.add(list(range(len(me.vertices))),1.0,'REPLACE')
    ob['wm_material_slot']='ClayGrey'; ob['wm_lod']=1.0
def add_box(verts,faces,cx,cy,zt,ang,hx,hy,th):
    c,s=math.cos(ang),math.sin(ang); b=len(verts)
    for z in (zt,zt-th):
        for lx,ly in ((-hx,-hy),(hx,-hy),(hx,hy),(-hx,hy)):
            verts.append((cx+lx*c-ly*s,cy+lx*s+ly*c,z))
    faces.extend([(b,b+1,b+2,b+3),(b+7,b+6,b+5,b+4),(b,b+4,b+5,b+1),(b+1,b+5,b+6,b+2),(b+2,b+6,b+7,b+3),(b+3,b+7,b+4,b)])
def replace_obj(name, me, props):
    o=bpy.data.objects.get(name)
    if o is None:
        o=bpy.data.objects.new(name,me); SC.collection.objects.link(o)
    else:
        old=o.data; o.data=me
        if old.users==0 and old!=me: bpy.data.meshes.remove(old)
    for k,v in props.items(): o[k]=v
    ensure_uv_vg(o); return o

# control points: keep outer U route, replace messy head with clean junction at QS axis south end (57.08,-11.35)
ctrl=[(49.202,6.063),(49.4,4.55),(55.0,4.85),(62.0,5.0),(67.5,4.2),(67.5,-1.5),(67.5,-7.5),(67.2,-11.6),(65.0,-12.25),(62.0,-12.4),(59.8,-12.25),(58.4,-11.85),(57.08,-11.35)]
def catmull(P, samples_per_seg=24):
    out=[]
    n=len(P)
    for i in range(n-1):
        p0=P[max(0,i-1)]; p1=P[i]; p2=P[i+1]; p3=P[min(n-1,i+2)]
        for k in range(samples_per_seg):
            t=k/samples_per_seg; t2=t*t; t3=t2*t
            x=0.5*((2*p1[0])+(-p0[0]+p2[0])*t+(2*p0[0]-5*p1[0]+4*p2[0]-p3[0])*t2+(-p0[0]+3*p1[0]-3*p2[0]+p3[0])*t3)
            y=0.5*((2*p1[1])+(-p0[1]+p2[1])*t+(2*p0[1]-5*p1[1]+4*p2[1]-p3[1])*t2+(-p0[1]+3*p1[1]-3*p2[1]+p3[1])*t3)
            out.append((x,y))
    out.append(P[-1]); return out
poly=catmull(ctrl,32)
# arc length + resample helper
seg=[0.0]
for i in range(1,len(poly)): seg.append(seg[-1]+math.hypot(poly[i][0]-poly[i-1][0], poly[i][1]-poly[i-1][1]))
L=seg[-1]
def sample(s):
    s=max(0.0,min(L,s)); lo=0; hi=len(seg)-1
    while lo+1<hi:
        mid=(lo+hi)//2
        if seg[mid]<=s: lo=mid
        else: hi=mid
    d=seg[hi]-seg[lo]; t=0.0 if d<1e-9 else (s-seg[lo])/d
    x=poly[lo][0]+(poly[hi][0]-poly[lo][0])*t; y=poly[lo][1]+(poly[hi][1]-poly[lo][1])*t
    # tangent via finite difference
    sa=max(0,s-0.05); sb=min(L,s+0.05)
    lo2=0; hi2=len(seg)-1
    return x,y,sa,sb
def tangent(s):
    s0=max(0.0,s-0.06); s1=min(L,s+0.06)
    # locate
    def pos(ss):
        lo=0; hi=len(seg)-1
        while lo+1<hi:
            mid=(lo+hi)//2
            if seg[mid]<=ss: lo=mid
            else: hi=mid
        d=seg[hi]-seg[lo]; t=0 if d<1e-9 else (ss-seg[lo])/d
        return (poly[lo][0]+(poly[hi][0]-poly[lo][0])*t, poly[lo][1]+(poly[hi][1]-poly[lo][1])*t)
    a=pos(s0); b=pos(s1); dx=b[0]-a[0]; dy=b[1]-a[1]; n=math.hypot(dx,dy) or 1.0
    return dx/n, dy/n

W=1.12; half=W/2; lane_off=0.28; brick_across_half=0.26; brick_along_half=0.145; step=0.32; thick=0.065
verts=[]; faces=[]; nbrick=0
for lane in (0,1):
    off=lane_off if lane==0 else -lane_off
    s=0.15 if lane==0 else 0.15+step/2
    while s<=L-0.02:
        x,y=tangent(s)[0]*0,0  # placeholder
        tx,ty=tangent(s); nx,ny=-ty,tx
        # position at arc s
        lo=0; hi=len(seg)-1
        while lo+1<hi:
            mid=(lo+hi)//2
            if seg[mid]<=s: lo=mid
            else: hi=mid
        d=seg[hi]-seg[lo]; t=(s-seg[lo])/d if d>1e-9 else 0.0
        px=poly[lo][0]+(poly[hi][0]-poly[lo][0])*t; py=poly[lo][1]+(poly[hi][1]-poly[lo][1])*t
        cx=px+nx*off; cy=py+ny*off
        ang=math.atan2(ty,tx)
        zt=terr_z(cx,cy)+0.085
        # skip if inside QS axis footprint near terminal to avoid double stack? terminal intentionally flush; allow slight overlap
        add_box(verts,faces,cx,cy,zt,ang,brick_along_half,brick_across_half,thick); nbrick+=1
        s+=step
print('V99_YHLINK N', nbrick, 'L', round(L,2), 'verts', len(verts))
me=mesh_from('EastBank_Path_YHLink_v99', verts, faces, smooth=False)
ob=replace_obj('EastBank_Path_YHLink', me, {'wm_v99':'eastbank_u_route_clean_no_fan_head','wm_v93':'closed_mask_running_bond','wm_route_type':'u_ring_relay'})
# bed ribbon
bverts=[]; bfaces=[]; nst=max(8,int(L/0.45)); stepb=L/nst
prev=None
for k in range(nst):
    s0=k*stepb; s1=min(L,(k+1)*stepb); sm=(s0+s1)/2
    tx,ty=tangent(sm); nx,ny=-ty,tx
    def pos(ss):
        lo=0; hi=len(seg)-1
        while lo+1<hi:
            mid=(lo+hi)//2
            if seg[mid]<=ss: lo=mid
            else: hi=mid
        d=seg[hi]-seg[lo]; t=(ss-seg[lo])/d if d>1e-9 else 0.0
        return poly[lo][0]+(poly[hi][0]-poly[lo][0])*t, poly[lo][1]+(poly[hi][1]-poly[lo][1])*t
    p0=pos(s0); p1=pos(s1); tw=0.57
    # normals at ends
    t0x,t0y=tangent(max(0,s0-0.03)); t1x,t1y=tangent(min(L,s1+0.03)); n0=(-t0y,t0x); n1=(-t1y,t1x)
    aL=(p0[0]+n0[0]*tw,p0[1]+n0[1]*tw); aR=(p0[0]-n0[0]*tw,p0[1]-n0[1]*tw)
    bL=(p1[0]+n1[0]*tw,p1[1]+n1[1]*tw); bR=(p1[0]-n1[0]*tw,p1[1]-n1[1]*tw)
    za=terr_z(p0[0],p0[1])+0.022; zb=terr_z(p1[0],p1[1])+0.022
    ba=len(bverts)
    bverts += [(aL[0],aL[1],za),(aR[0],aR[1],za),(bR[0],bR[1],zb),(bL[0],bL[1],zb),
               (aL[0],aL[1],za-0.14),(aR[0],aR[1],za-0.14),(bR[0],bR[1],zb-0.14),(bL[0],bL[1],zb-0.14)]
    bfaces += [(ba,ba+1,ba+2,ba+3),(ba+7,ba+6,ba+5,ba+4),(ba,ba+4,ba+5,ba+1),(ba+1,ba+5,ba+6,ba+2),(ba+2,ba+6,ba+7,ba+3),(ba+3,ba+7,ba+4,ba)]
meb=mesh_from('EastBank_Path_YHLink_Bed_v94', bverts, bfaces, smooth=False)
replace_obj('EastBank_Path_YHLink_Bed_v94', meb, {'wm_v99':'eastbank_u_route_clean_bed','wm_v94':'centerline_inset_ground_follow_bed'})
bpy.ops.wm.save_mainfile()
print('V99_YHLINK_SAVED objects', len(SC.objects), 'meshes', len([o for o in SC.objects if o.type=='MESH']))
