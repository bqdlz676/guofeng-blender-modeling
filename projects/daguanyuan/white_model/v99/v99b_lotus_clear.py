# v99 lotus revision: 4 continuous interlocking lotus belts + sparse filler, small cupped leaves, 4 layers incl. pods
import bpy, bmesh, math, random, numpy as np
SC=bpy.context.scene; CLAY=bpy.data.materials.get('ClayGrey')
def mesh_from(name, verts, faces, smooth=True):
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.validate(); me.update()
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces)); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth=smooth
    if CLAY: me.materials.append(CLAY)
    return me
def ensure_uv_vg(ob):
    me=ob.data
    if len(me.uv_layers)==0 and len(me.polygons)>0:
        uvl=me.uv_layers.new(name='UVMap'); nl=len(me.loops)
        li=np.empty(nl, dtype=np.int32); me.loops.foreach_get('vertex_index', li)
        co=np.empty(len(me.vertices)*3, dtype=np.float32); me.vertices.foreach_get('co', co); co=co.reshape(-1,3)
        pn=np.empty(len(me.polygons)*3, dtype=np.float32); me.polygons.foreach_get('normal', pn); pn=pn.reshape(-1,3)
        pt=np.empty(len(me.polygons), dtype=np.int32); me.polygons.foreach_get('loop_total', pt)
        nr=np.repeat(pn, pt, axis=0); ax=np.abs(nr).argmax(1); v=co[li]; uv=np.empty((nl,2), dtype=np.float32)
        m0=ax==0; m1=ax==1; m2=ax==2
        uv[m0]=v[m0][:,[1,2]]*0.5; uv[m1]=v[m1][:,[0,2]]*0.5; uv[m2]=v[m2][:,[0,1]]*0.5
        uvl.data.foreach_set('uv', uv.ravel())
    if len(ob.vertex_groups)==0:
        vg=ob.vertex_groups.new(name='WM_All'); vg.add(list(range(len(me.vertices))),1.0,'REPLACE')
    ob['wm_material_slot']='ClayGrey'; ob['wm_lod']=0.30

# remove old v99 patches
removed=0
for o in list(SC.objects):
    if o.type=='MESH' and o.name.startswith('V99_LotusPatch_'):
        me=o.data; bpy.data.objects.remove(o, do_unlink=True)
        if me.users==0: bpy.data.meshes.remove(me)
        removed+=1
print('V99BL_REMOVED', removed)

def in_lake(x,y,margin=0.0):
    ymin=-46.35+0.75*(0.5+0.5*math.sin(0.17*x+0.6))+0.28*math.sin(0.41*x+1.4)
    xmin=-61.8+1.4*(0.5+0.5*math.sin(0.23*y)); xmax=61.8-1.4*(0.5+0.5*math.sin(0.19*y+1.2))
    return (xmin+margin<=x<=xmax-margin) and (ymin+margin<=y<=-4.35-margin)
# v99b: 全桥、水榭平台、石埠、码头、岛台统一避让框（含1.6~1.8m桥头净空）
BLOCK_ZONES=[
 (-8.2,8.2,-46.0,-4.0),          # 御道/主桥轴线
 (24.8,51.4,-43.6,-29.8),        # 藕香榭平台+西栈埠+东石埠+曲折竹桥+北石桥
 (-37.9,-25.4,-43.7,-19.9),      # 沁芳亭桥/石矶/四角亭
 (-26.7,-19.3,-24.3,-17.6),      # 蜂腰桥
 (-14.3,-6.8,-22.3,-12.7),       # 翠烟桥
 (15.7,23.3,-22.2,-14.8),        # 滴翠亭桥
 (29.3,50.9,-31.9,-16.7),        # 紫菱洲岛台+缀锦楼+东石桥+水步石
 (-44.8,-31.9,-29.3,-14.7),      # 凹晶溪馆/水台
 (53.8,62.2,-18.2,-8.3),         # 秋水斋门/岸埠
]
def blocked99(cx,cy):
    for x0,x1,y0,y1 in BLOCK_ZONES:
        if x0<cx<x1 and y0<cy<y1: return True
    return False
def catmull(P,spseg=20):
    out=[]; n=len(P)
    for i in range(n-1):
        p0=P[max(0,i-1)]; p1=P[i]; p2=P[i+1]; p3=P[min(n-1,i+2)]
        for k in range(spseg):
            t=k/spseg; t2=t*t; t3=t2*t
            x=0.5*((2*p1[0])+(-p0[0]+p2[0])*t+(2*p0[0]-5*p1[0]+4*p2[0]-p3[0])*t2+(-p0[0]+3*p1[0]-3*p2[0]+p3[0])*t3)
            y=0.5*((2*p1[1])+(-p0[1]+p2[1])*t+(2*p0[1]-5*p1[1]+4*p2[1]-p3[1])*t2+(-p0[1]+3*p1[1]-3*p2[1]+p3[1])*t3)
            out.append((x,y))
    out.append(P[-1]); return out
def add_disk99(verts,faces,cx,cy,z,r,rng):
    seg=16; rings=3; cup=r*rng.uniform(0.16,0.28); warp=rng.uniform(0,6.28)
    tiltx=rng.uniform(-0.055,0.055)*r; tilty=rng.uniform(-0.055,0.055)*r
    top=len(verts); verts.append((cx,cy,z-r*0.04))
    for ri in range(1,rings+1):
        u=ri/rings
        for si in range(seg):
            th=2*math.pi*si/seg
            rr=r*u*(1.0+0.055*math.sin(5*th+warp)*(u**2)+0.025*math.sin(3*th+2*warp)*(u**2)-0.020*max(0.0,math.cos(3*(th-warp)))* (u**3))
            zz=z+cup*(u**1.65)+0.011*math.sin(12*th+0.3*warp)*(u**1.2)+0.016*math.sin(2*th+warp)*(u**2)
            zz+=(tiltx*math.cos(th)+tilty*math.sin(th))*u
            verts.append((cx+rr*math.cos(th),cy+rr*math.sin(th),zz))
    rim0=len(verts)
    for si in range(seg):
        th=2*math.pi*si/seg; rr=r*(1.0+0.055*math.sin(5*th+warp)+0.025*math.sin(3*th+2*warp))
        zz=z+cup+0.011*math.sin(12*th+0.3*warp)+0.016*math.sin(2*th+warp)+(tiltx*math.cos(th)+tilty*math.sin(th))-r*0.022
        verts.append((cx+rr*math.cos(th),cy+rr*math.sin(th),zz))
    for si in range(seg): faces.append((top,top+1+si,top+1+(si+1)%seg))
    for ri in range(rings-1):
        a0=top+1+ri*seg; b0=top+1+(ri+1)*seg
        for si in range(seg): faces.append((a0+si,a0+(si+1)%seg,b0+(si+1)%seg,b0+si))
    outer=top+1+(rings-1)*seg
    for si in range(seg):
        j=(si+1)%seg; faces.append((outer+si,rim0+si,rim0+j,outer+j))
def add_tube(verts,faces,pts,radii,sides=6):
    base=len(verts); n=len(pts)
    for k in range(n):
        px,py,pz=pts[k]; rad=radii[k]
        for s in range(sides):
            a=2*math.pi*s/sides; verts.append((px+rad*math.cos(a),py+rad*math.sin(a),pz))
    for k in range(n-1):
        for s in range(sides):
            a=base+k*sides+s; b=base+k*sides+(s+1)%sides; c=base+(k+1)*sides+(s+1)%sides; d=base+(k+1)*sides+s
            faces.append((a,b,c,d))
def add_bud99(verts,faces,x,y,zbase,height,rng):
    add_tube(verts,faces,[(x,y,zbase+height*t) for t in (0,.35,.7,1.0)],[0.014,0.012,0.010,0.009])
    sides=8; prof=[(0.0,0.012),(0.16,0.046),(0.45,0.066),(0.72,0.052),(0.90,0.028),(1.0,0.006)]
    base=len(verts); z0=zbase+height+0.02; hh=height*0.32
    for tt,rad in prof:
        z=z0+tt*hh
        for s in range(sides):
            a=2*math.pi*s/sides; verts.append((x+rad*math.cos(a),y+rad*math.sin(a),z))
    for k in range(len(prof)-1):
        for s in range(sides):
            a=base+k*sides+s; b=base+k*sides+(s+1)%sides; c=base+(k+1)*sides+(s+1)%sides; d=base+(k+1)*sides+s
            faces.append((a,b,c,d))
    faces.append(tuple(base+(len(prof)-1)*sides+s for s in range(sides)))
def add_flower99(verts,faces,x,y,zbase,height,rng):
    add_tube(verts,faces,[(x,y,zbase+height*t) for t in (0,.4,.75,1.0)],[0.013,0.011,0.010,0.009])
    cz=zbase+height+0.022; pet=9
    for ring in range(2):
        npet=pet if ring==0 else pet-1; tilt=0.62 if ring==0 else 0.98; length=0.140 if ring==0 else 0.115
        for p in range(npet):
            th=2*math.pi*p/npet+ring*0.35+rng.uniform(-0.08,0.08); ca,sa=math.cos(th),math.sin(th); wdir=(-sa,ca)
            W=0.048 if ring==0 else 0.040; segs_l=4; base=len(verts)
            for k in range(segs_l+1):
                t=k/segs_l; rad=length*t; zz=cz+math.sin(t*tilt*1.15)*length*0.72+0.022*math.sin(t*3.14159)
                ww=W*math.sin(math.pi*min(1.0,t*1.08))**0.65*(1.0-0.25*t*ring); cxx=x+ca*rad; cyy=y+sa*rad
                for sw in (0,1,2):
                    f=sw-1.0; zz2=zz+0.024*(f*f)*math.sin(math.pi*t)
                    verts.append((cxx+wdir[0]*ww*f,cyy+wdir[1]*ww*f,zz2))
            for k in range(segs_l):
                for sw in range(2):
                    a=base+k*3+sw; faces.append((a,a+1,a+4,a+3))
def add_pod99(verts,faces,x,y,zbase,height,rng):
    add_tube(verts,faces,[(x,y,zbase+height*t) for t in (0,.4,.75,1.0)],[0.013,0.011,0.010,0.009])
    sides=10; base=len(verts); zt=zbase+height+0.022; zb=zt-0.035; r_base=0.085; r_top=0.065
    for s in range(sides):
        a=2*math.pi*s/sides; verts.append((x+r_base*math.cos(a),y+r_base*math.sin(a),zb))
    for s in range(sides):
        a=2*math.pi*s/sides; verts.append((x+r_top*math.cos(a),y+r_top*math.sin(a),zt))
    for s in range(sides):
        j=(s+1)%sides; faces.append((base+s,base+j,base+sides+j,base+sides+s))
    faces.append(tuple(base+sides+s for s in range(sides)))
    # seed bumps on pod top
    for k in range(6):
        ang=2*math.pi*k/6+rng.uniform(-.15,.15); rr=0.036; bx=x+rr*math.cos(ang); by=y+rr*math.sin(ang); bz=zt+0.004
        b=len(verts); bs=6; verts.append((bx,by,bz+0.017))
        for s in range(bs):
            a=2*math.pi*s/bs; verts.append((bx+0.014*math.cos(a),by+0.014*math.sin(a),bz-0.003))
        for s in range(bs): faces.append((b,b+1+s,b+1+(s+1)%bs))

pts=[]
def try_add(x,y,min_dist,chan_min=0.13):
    if not in_lake(x,y,1.30) or blocked99(x,y): return False
    if abs(math.sin(x*0.12+0.55*math.sin(y*0.20)))<chan_min: return False
    if any((x-px)**2+(y-py)**2 < min_dist*min_dist for px,py in pts): return False
    pts.append((x,y)); return True
# 4 continuous lotus belts (3 rows each, spacing 0.68m, lateral 0.74m)
belts=[
 ([( -55.5,-35.5),(-48.0,-37.8),(-39.0,-38.2),(-30.0,-36.8),(-21.0,-34.0)],2.5,'W_south'),
 ([(20.0,-26.2),(27.5,-26.6),(36.0,-27.2),(45.0,-26.8),(53.0,-25.0)],2.4,'E_north'),
 ([(-55.0,-20.5),(-47.0,-21.8),(-38.0,-21.2),(-29.0,-19.8),(-19.0,-18.8)],2.2,'W_north'),
 ([(47.5,-38.0),(51.5,-34.0),(52.0,-28.0),(50.5,-22.5),(48.5,-17.5)],2.2,'E_south_arc'),
 ([(-54.0,-42.2),(-42.0,-43.0),(-29.0,-42.2),(-16.0,-41.0)],2.1,'W_south_fore'),
 ([(15.0,-40.8),(28.0,-42.0),(41.0,-42.8),(54.0,-41.8)],2.1,'E_south_fore'),
]
for bi,(ctrl,width,bname) in enumerate(belts):
    rng=random.Random(5500+bi*113); poly=catmull(ctrl,24); seg=[0.0]
    for i in range(1,len(poly)): seg.append(seg[-1]+math.hypot(poly[i][0]-poly[i-1][0], poly[i][1]-poly[i-1][1]))
    L=seg[-1]; step=0.68; made_b=0; rows=2
    s=0.25
    while s < L-0.15:
        lo=0; hi=len(seg)-1
        while lo+1<hi:
            mid=(lo+hi)//2
            if seg[mid]<=s: lo=mid
            else: hi=mid
        d=seg[hi]-seg[lo]; t=(s-seg[lo])/d if d>1e-9 else 0.0
        px=poly[lo][0]+(poly[hi][0]-poly[lo][0])*t; py=poly[lo][1]+(poly[hi][1]-poly[lo][1])*t
        la=max(0,lo-1); lb=min(len(poly)-1,hi+1); tx=poly[lb][0]-poly[la][0]; ty=poly[lb][1]-poly[la][1]; nn=math.hypot(tx,ty) or 1.0; tx/=nn; ty/=nn; nx=-ty; ny=tx
        for row in range(rows):
            off=(row-(rows-1)/2)*1.10 + rng.uniform(-0.22,0.22)
            al=rng.uniform(-0.24,0.24)
            x=px+nx*off+tx*al; y=py+ny*off+ty*al
            if try_add(x,y,0.48,0.12): made_b+=1
        s+=step
    print('V99BL_BELT',bname,'L',round(L,1),'made',made_b)
# sparse filler outside belts
zones=[(-26.0,-30.0,23.0,13.2,190),(26.0,-30.0,23.0,13.2,190),(-49.0,-23.5,10.5,13.0,85),
       (49.0,-23.0,10.5,13.0,85),(-20.5,-16.5,15.5,6.5,80),(20.5,-16.5,15.5,6.5,80)]
for zi,(cx,cy,rx,ry,target) in enumerate(zones):
    rng=random.Random(20261224+zi*197); made=0; att=0
    while made<target and att<target*120:
        att+=1; rr=math.sqrt(rng.random()); ang=rng.uniform(0,2*math.pi)
        edge=1.0+0.16*math.sin(3*ang+zi*1.7)+0.08*math.sin(5*ang+0.6)
        x=cx+rx*rr*edge*math.cos(ang); y=cy+ry*rr*edge*math.sin(ang)
        if try_add(x,y,0.90,0.13): made+=1
    print('V99BL_FILL',zi,made)
print('V99BL_CLUMPS', len(pts))
# assign patches spatially by x/y buckets? round-robin okay but ensure each patch bounded; 24 buckets
PATCH=24; buckets=[[] for _ in range(PATCH)]
for k,(x,y) in enumerate(pts): buckets[k%PATCH].append((k,x,y))
COL=bpy.data.collections.get('水生植物') or bpy.data.collections.new('水生植物')
if bpy.data.collections.get('水生植物') is None: SC.collection.children.link(COL)
totv=0
for pi,bucket in enumerate(buckets):
    if not bucket: continue
    verts=[]; faces=[]
    for k,x,y in bucket:
        rng=random.Random(990000+k); nleaf=rng.randint(6,8)
        for li in range(nleaf):
            ang=rng.uniform(0,2*math.pi); rad=0.06+0.58*math.sqrt(rng.random())
            lx=x+math.cos(ang)*rad; ly=y+math.sin(ang)*rad
            z0=0.022+rng.uniform(0,0.018); floating=(li==0 or rng.random()<0.52)
            lz=z0+(rng.uniform(0.0,0.04) if floating else rng.uniform(0.15,0.62))
            lr=rng.uniform(0.18,0.31)
            add_tube(verts,faces,[(lx,ly,z0),(lx+rng.uniform(-.025,.025),ly+rng.uniform(-.025,.025),z0+(lz-z0)*.55),(lx,ly,lz-0.012)],[0.013,0.010,0.009])
            add_disk99(verts,faces,lx,ly,lz,lr,rng)
        r=rng.random(); fx=x+rng.uniform(-.24,.24); fy=y+rng.uniform(-.24,.24)
        if r<0.21: add_flower99(verts,faces,fx,fy,0.02,rng.uniform(0.30,0.50),rng)
        elif r<0.47: add_bud99(verts,faces,fx,fy,0.02,rng.uniform(0.34,0.58),rng)
        elif r<0.59: add_pod99(verts,faces,fx,fy,0.02,rng.uniform(0.32,0.54),rng)
    nm='V99_LotusPatch_%02d'%pi
    me=mesh_from(nm,verts,faces,smooth=True); ob=bpy.data.objects.new(nm,me); COL.objects.link(ob)
    ob['wm_v99']='full_lake_lotus_6belts_small_cupped_clear_of_bridges_v99b'; ob['wm_v95']='natural_lotus_bed_small_pads'
    ensure_uv_vg(ob); totv+=len(me.vertices)
print('V99BL_DONE patches',len([o for o in SC.objects if o.name.startswith('V99_LotusPatch_')]),'verts',totv,'objects',len(SC.objects))
bpy.ops.wm.save_mainfile()
print('V99BL_SAVED')
