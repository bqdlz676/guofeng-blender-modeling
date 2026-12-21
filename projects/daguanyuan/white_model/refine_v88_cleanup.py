# -*- coding: utf-8 -*-
# v88: clean floating RidgeScrolls, roof pipe-nubs -> chiwen finials,
# QS wall infill -> clean lattice, QS interiors trimmed, stone lanterns redesigned,
# south forecourt water clutter removed, new stone causeway + balustrades + imperial way.
import bpy, bmesh, math, re, sys, time
from mathutils import Vector, Matrix

T0=time.time()
ROOT='/home/user/Doubao/chats/38454122521460994'
DRY='--dry' in sys.argv
MAT=bpy.data.materials.get('ClayGrey')

def log(*a): print('V88', *a, flush=True)

def del_obj(o):
    if o is None: return
    me=o.data if o.type=='MESH' else None
    bpy.data.objects.remove(o, do_unlink=True)
    if me and getattr(me,'users',0)==0:
        try: bpy.data.meshes.remove(me)
        except Exception: pass

def mesh_comps(me):
    n=len(me.vertices); adj=[[] for _ in range(n)]
    for e in me.edges:
        a,b=e.vertices; adj[a].append(b); adj[b].append(a)
    seen=[False]*n; comps=[]
    for i in range(n):
        if seen[i]: continue
        st=[i]; seen[i]=True; c=[]
        while st:
            k=st.pop(); c.append(k)
            for j in adj[k]:
                if not seen[j]: seen[j]=True; st.append(j)
        comps.append(c)
    return comps

def comp_stats(c, wco):
    pts=[wco[i] for i in c]
    x0=min(p.x for p in pts); x1=max(p.x for p in pts)
    y0=min(p.y for p in pts); y1=max(p.y for p in pts)
    z0=min(p.z for p in pts); z1=max(p.z for p in pts)
    return (x0,x1,y0,y1,z0,z1,len(c))

def delete_verts(o, idxs):
    if not idxs: return
    me=o.data; bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in idxs], context='VERTS')
    bm.to_mesh(me); bm.free(); me.update()

def new_mesh_obj(name, verts, faces, mat=None):
    me=bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    ob=bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    m=mat or MAT
    if m: me.materials.append(m)
    try:
        bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.update()
    except Exception as e:
        log('recalc warn',name,e)
    return ob

# ---- low-level primitives (accumulate into verts/faces lists) ----
def add_box(verts, faces, center, size, axes=None):
    cx,cy,cz=center; sx,sy,sz=size
    ax=axes or (Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1)))
    base=len(verts)
    for dx in (-0.5,0.5):
        for dy in (-0.5,0.5):
            for dz in (-0.5,0.5):
                p=Vector((cx,cy,cz))+ax[0]*(dx*sx)+ax[1]*(dy*sy)+ax[2]*(dz*sz)
                verts.append(p)
    # map index(dx,dy,dz): dx*4+dy*2+dz
    idx=lambda a,b,c: base+a*4+b*2+c
    faces.extend([
        (idx(0,0,0),idx(0,1,0),idx(0,1,1),idx(0,0,1)),
        (idx(1,0,0),idx(1,0,1),idx(1,1,1),idx(1,1,0)),
        (idx(0,0,0),idx(0,0,1),idx(1,0,1),idx(1,0,0)),
        (idx(0,1,0),idx(1,1,0),idx(1,1,1),idx(0,1,1)),
        (idx(0,0,0),idx(1,0,0),idx(1,1,0),idx(0,1,0)),
        (idx(0,0,1),idx(0,1,1),idx(1,1,1),idx(1,0,1)),
    ])

def add_ellipsoid(verts, faces, center, radii, axes=None, segs=10, rings=6):
    c=Vector(center); ra,rb,rc=radii
    ax=axes or (Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1)))
    base=len(verts)
    for i in range(rings+1):
        th=math.pi*i/rings
        z=math.cos(th); rr=math.sin(th)
        for j in range(segs):
            ph=2*math.pi*j/segs
            lx=rr*math.cos(ph)*ra; ly=rr*math.sin(ph)*rb; lz=z*rc
            verts.append(c+ax[0]*lx+ax[1]*ly+ax[2]*lz)
    def vi(i,j): return base+i*segs+(j%segs)
    for i in range(rings):
        for j in range(segs):
            faces.append((vi(i,j),vi(i,j+1),vi(i+1,j+1),vi(i+1,j)))
    # caps: rings at poles collapse; use triangles fan? quads degenerate at poles acceptable; skip

def add_lathe(verts, faces, cx, cy, z0, s, profile, sides, offset=0.0, cap_bottom=False, cap_top=False):
    base=len(verts)
    for (r,z) in profile:
        for k in range(sides):
            a=offset+2*math.pi*k/sides
            verts.append(Vector((cx+math.cos(a)*r*s, cy+math.sin(a)*r*s, z0+z*s)))
    def vi(i,k): return base+i*sides+(k%sides)
    for i in range(len(profile)-1):
        for k in range(sides):
            faces.append((vi(i,k),vi(i,k+1),vi(i+1,k+1),vi(i+1,k)))
    if cap_bottom:
        faces.append(tuple(vi(0,k) for k in range(sides-1,-1,-1)))
    if cap_top:
        faces.append(tuple(vi(len(profile)-1,k) for k in range(sides)))

def add_tube_world(verts, faces, pts, radii, sides=8, cap=True):
    if isinstance(radii,(int,float)): radii=[radii]*len(pts)
    elif len(radii)==1: radii=list(radii)*len(pts)
    rings=[]
    for i,p in enumerate(pts):
        p=Vector(p)
        if i==0: t=Vector(pts[1])-Vector(pts[0])
        elif i==len(pts)-1: t=Vector(pts[-1])-Vector(pts[-2])
        else: t=Vector(pts[i+1])-Vector(pts[i-1])
        if t.length<1e-9: t=Vector((1,0,0))
        t.normalize()
        ref=Vector((0,0,1))
        if abs(t.dot(ref))>0.92: ref=Vector((0,1,0))
        u=t.cross(ref).normalized(); v=t.cross(u).normalized()
        r=max(1e-4, radii[i])
        ring=[p+u*(math.cos(2*math.pi*k/sides)*r)+v*(math.sin(2*math.pi*k/sides)*r) for k in range(sides)]
        rings.append(ring)
    bases=[]
    for ring in rings:
        bases.append(len(verts)); verts.extend(ring)
    for i in range(len(rings)-1):
        a0=bases[i]; b0=bases[i+1]
        for k in range(sides):
            k2=(k+1)%sides
            faces.append((a0+k,a0+k2,b0+k2,b0+k))
    if cap:
        faces.append(tuple(bases[0]+k for k in range(sides-1,-1,-1)))
        faces.append(tuple(bases[-1]+k for k in range(sides)))

def add_tube_planar_local(verts, faces, O, ax_u, ax_v, ax_w, path_ah, radii, sides=8, cap=True):
    if isinstance(radii,(int,float)): radii=[radii]*len(path_ah)
    elif len(radii)==1: radii=list(radii)*len(path_ah)
    rings=[]
    for i,(a,h) in enumerate(path_ah):
        if i==0: da,dh=path_ah[1][0]-a, path_ah[1][1]-h
        elif i==len(path_ah)-1: da,dh=a-path_ah[-2][0], h-path_ah[-2][1]
        else: da,dh=path_ah[i+1][0]-path_ah[i-1][0], path_ah[i+1][1]-path_ah[i-1][1]
        L=math.hypot(da,dh) or 1.0; da/=L; dh/=L
        na,nh=-dh,da
        r=max(1e-4,radii[i]); ring=[]
        for k in range(sides):
            ang=2*math.pi*k/sides
            off_u=na*math.cos(ang)*r; off_w=nh*math.cos(ang)*r; off_v=math.sin(ang)*r
            ring.append(O+ax_u*(a+off_u)+ax_v*off_v+ax_w*(h+off_w))
        rings.append(ring)
    bases=[]
    for ring in rings:
        bases.append(len(verts)); verts.extend(ring)
    for i in range(len(rings)-1):
        a0=bases[i]; b0=bases[i+1]
        for k in range(sides):
            k2=(k+1)%sides
            faces.append((a0+k,a0+k2,b0+k2,b0+k))
    if cap:
        faces.append(tuple(bases[0]+k for k in range(sides-1,-1,-1)))
        faces.append(tuple(bases[-1]+k for k in range(sides)))

# ============ 1. delete floating ridge scrolls & water clutter ============
del_patterns=[
    re.compile(r'^厅堂_jiangnan_\d+_RidgeScrolls$'),
    re.compile(r'^PadFg_\d+$'),
    re.compile(r'^Pad_\d+$'),
    re.compile(r'^WLv76_'),
    re.compile(r'^FallenLeaf_\d+$'),
    re.compile(r'^Water_RippleField$'),
    re.compile(r'^Water_RippleRings$'),
]
for exact in ['Lotus_Flowers_Leaves','Reed_Clumps']:
    o=bpy.data.objects.get(exact)
    if o: log('DEL',exact); del_obj(o)
for o in list(bpy.context.scene.objects):
    if any(p.search(o.name) for p in del_patterns):
        nm=o.name; log('DEL',nm); del_obj(o)

# ============ 2. trim QS interiors ============
# main hall inner clear box
o=bpy.data.objects.get('QS_MainKuoLangInterior')
if o:
    me=o.data; mw=o.matrix_world; wco=[mw@v.co for v in me.vertices]; comps=mesh_comps(me)
    keep=[]; rem=[]
    for c in comps:
        st=comp_stats(c,wco); x0,x1,y0,y1,z0,z1,n=st
        if x0>=52.95 and x1<=58.25 and y0>=-4.60 and y1<=-0.95 and z1<=6.20:
            keep.append(st)
        else:
            rem.append(c)
    idxs=[i for c in rem for i in c]
    log('INT main isl',len(comps),'del',len(rem),'delverts',len(idxs))
    if not DRY: delete_verts(o, idxs)
for nm in ['QS_StudyInterior']:
    o=bpy.data.objects.get(nm)
    if o:
        log('DEL interior',nm,len(o.data.vertices))
        if not DRY: del_obj(o)

# ============ 3. clean QS wall window infills, add classical lattice ============
def pca_axis_xy(pts):
    n=len(pts); mx=sum(p.x for p in pts)/n; my=sum(p.y for p in pts)/n
    sxx=sum((p.x-mx)**2 for p in pts); syy=sum((p.y-my)**2 for p in pts); sxy=sum((p.x-mx)*(p.y-my) for p in pts)
    # eigenvector of largest eigenvalue for [[sxx,sxy],[sxy,syy]]
    tr=sxx+syy; det=sxx*syy-sxy*sxy
    lam=0.5*(tr+math.sqrt(max(0.0,tr*tr-4*det)))
    if abs(sxy)>1e-6:
        vx,vy=lam-syy, sxy
    elif sxx>=syy:
        vx,vy=1.0,0.0
    else:
        vx,vy=0.0,1.0
    L=math.hypot(vx,vy) or 1.0
    return Vector((vx/L,vy/L,0.0))

def build_lattice(verts, faces, center, u, n, width, height, depths=0.10):
    z=Vector((0,0,1)); w=Vector((0,0,1))
    c=Vector(center)
    # border frame
    bw=0.075; bd=0.105
    add_box(verts,faces,c+w*(height/2-bw/2),(width,bd,bw),(u,n,w))
    add_box(verts,faces,c-w*(height/2-bw/2),(width,bd,bw),(u,n,w))
    add_box(verts,faces,c+u*(width/2-bw/2),(bd,bw,height),(u,n,w))
    add_box(verts,faces,c-u*(width/2-bw/2),(bd,bw,height),(u,n,w))
    # center cross
    add_box(verts,faces,c,(0.055,bd,height-2*bw),(u,n,w))
    add_box(verts,faces,c,(width-2*bw,bd,0.055),(u,n,w))
    # diamond / 海棠套方
    hw=width/2-bw; hh=height/2-bw
    for sx in (-1,1):
        for sz in (-1,1):
            # bar from edge midpoint (u=0,w=sz*hh) to side midpoint (u=sx*hw,w=0)
            p1=Vector((0,sz*hh)); p2=Vector((sx*hw,0))
            mid=(p1+p2)/2; vec=(p2-p1); ln=vec.length
            ang=math.atan2(vec.y,vec.x)
            uu=(u*math.cos(ang)+w*math.sin(ang)).normalized()
            ww=(-u*math.sin(ang)+w*math.cos(ang)).normalized()
            add_box(verts,faces,c+u*mid.x+w*mid.y,(ln,0.085,0.052),(uu,n,ww))
    # inner diamond ring
    hw2=hw*0.46; hh2=hh*0.46
    for sx in (-1,1):
        for sz in (-1,1):
            p1=Vector((0,sz*hh2)); p2=Vector((sx*hw2,0))
            mid=(p1+p2)/2; vec=(p2-p1); ln=vec.length; ang=math.atan2(vec.y,vec.x)
            uu=(u*math.cos(ang)+w*math.sin(ang)).normalized(); ww=(-u*math.sin(ang)+w*math.cos(ang)).normalized()
            add_box(verts,faces,c+u*mid.x+w*mid.y,(ln,0.09,0.05),(uu,n,ww))
    # corner diagonals
    for sx in (-1,1):
        for sz in (-1,1):
            p1=Vector((sx*hw*0.46,sz*hh*0.46)); p2=Vector((sx*hw,sz*hh))
            mid=(p1+p2)/2; vec=(p2-p1); ln=vec.length; ang=math.atan2(vec.y,vec.x)
            uu=(u*math.cos(ang)+w*math.sin(ang)).normalized(); ww=(-u*math.sin(ang)+w*math.cos(ang)).normalized()
            add_box(verts,faces,c+u*mid.x+w*mid.y,(ln,0.08,0.05),(uu,n,ww))

ZAX=Vector((0,0,1))
for o in list(bpy.context.scene.objects):
    if o.type!='MESH' or not o.name.startswith('QS_Wall_'): continue
    me=o.data; mw=o.matrix_world; wco=[mw@v.co for v in me.vertices]; comps=mesh_comps(me)
    u=pca_axis_xy(wco); n=Vector((-u.y,u.x,0.0))
    del_comps=[]; del_idx=[]
    for c in comps:
        st=comp_stats(c,wco); x0,x1,y0,y1,z0,z1,nv=st
        dx=x1-x0; dy=y1-y0; dz=z1-z0
        is_infill=False
        if nv in (246,150,102,42,30):
            is_infill=True
        elif nv==12:
            # small bars inside openings, not coping tiles (which are long strips)
            if max(dx,dy)<1.35 and dz>0.03 and z0>3.70 and z1<5.45:
                is_infill=True
        if is_infill:
            del_comps.append(c); del_idx.extend(c)
    log('WALL',o.name,'u',round(u.x,2),round(u.y,2),'delcomp',len(del_comps),'delv',len(del_idx))
    if not del_comps: continue
    # cluster deleted comps by proximity (expanded bbox 0.28)
    cstats=[(c,comp_stats(c,wco)) for c in del_comps]
    par=list(range(len(cstats)))
    def find(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    def union(a,b):
        ra,rb=find(a),find(b)
        if ra!=rb: par[rb]=ra
    for i in range(len(cstats)):
        a=cstats[i][1]
        for j in range(i+1,len(cstats)):
            b=cstats[j][1]
            if a[0]-0.28<=b[1] and b[0]-0.28<=a[1] and a[2]-0.28<=b[3] and b[2]-0.28<=a[3] and a[4]-0.25<=b[5] and b[4]-0.25<=a[5]:
                union(i,j)
    groups={}
    for i,(c,st) in enumerate(cstats): groups.setdefault(find(i),[]).append(c)
    latt_v=[]; latt_f=[]
    for g in groups.values():
        idxs=[i for c in g for i in c]
        if len(idxs)<20: continue
        pts=[wco[i] for i in idxs]
        # project
        us=[p.dot(u) for p in pts]; ns=[p.dot(n) for p in pts]; zs=[p.z for p in pts]
        u0,u1=min(us),max(us); n0,n1=min(ns),max(ns); z0,z1=min(zs),max(zs)
        wdt=u1-u0; hgt=z1-z0
        if wdt<0.5 or hgt<0.5: continue
        uc=(u0+u1)/2; nc=(n0+n1)/2; zc=(z0+z1)/2
        center=u*uc+n*nc+ZAX*zc
        build_lattice(latt_v,latt_f,center,u,n,wdt,hgt)
        log('  OPEN center',round(center.x,2),round(center.y,2),round(center.z,2),'w',round(wdt,2),'h',round(hgt,2))
    if not DRY:
        delete_verts(o, del_idx)
        if latt_f:
            # merge into wall object mesh? create separate clean object
            new_mesh_obj(o.name+'_Lattice_v88', latt_v, latt_f)

# ============ 4. roof nubs -> chiwen finials ============
def build_finial(verts, faces, base, inward, nrm, scale):
    # Proper 正吻/鸱吻: thick dragon-fish head biting ridge inward, heavy curled tail volute standing on outer edge.
    u=inward.normalized(); v=nrm.normalized(); w=Vector((0,0,1))
    O=Vector(base)
    def P(a,b,h): return O+u*a+v*b+w*h
    # plinth seat astride ridge
    add_box(verts,faces,P(0.04,0,0.045),(0.46*scale,0.28*scale,0.09*scale),(u,v,w))
    # heavy curled body / tail volute (C-scroll)
    body=[(0.08,0.075),(0.05,0.18),(0.00,0.285),(-0.08,0.375),(-0.17,0.435),(-0.25,0.435),(-0.30,0.365),(-0.27,0.295),(-0.195,0.275)]
    br=[0.130,0.132,0.126,0.114,0.100,0.084,0.068,0.052,0.036]
    add_tube_planar_local(verts,faces,O,u,v,w,body,[r*scale for r in br],sides=10)
    # inner small volute eye (gives carved spiral read)
    add_ellipsoid(verts,faces,P(-0.155,0,0.325),(0.085*scale,0.070*scale,0.072*scale),(u,v,w),segs=10,rings=5)
    # dragon head skull
    add_ellipsoid(verts,faces,P(0.135,0,0.145),(0.150*scale,0.108*scale,0.128*scale),(u,v,w),segs=12,rings=6)
    # upper snout & lower jaw, open mouth biting ridge
    upper=[(0.20,0.175),(0.295,0.165),(0.385,0.140),(0.435,0.150)]
    add_tube_planar_local(verts,faces,O,u,v,w,upper,[r*scale for r in (0.078,0.064,0.047,0.027)],sides=9)
    lower=[(0.18,0.078),(0.265,0.062),(0.355,0.070),(0.405,0.090)]
    add_tube_planar_local(verts,faces,O,u,v,w,lower,[r*scale for r in (0.056,0.045,0.032,0.020)],sides=8)
    # upper lip curl / nose ridge
    lip=[(0.33,0.185),(0.395,0.175),(0.425,0.158)]
    add_tube_planar_local(verts,faces,O,u,v,w,lip,[r*scale for r in (0.030,0.024,0.016)],sides=6)
    # teeth / fangs
    add_tube_planar_local(verts,faces,O,u,v,w,[(0.335,0.128),(0.345,0.088)],[0.018*scale,0.004*scale],sides=5)
    add_tube_planar_local(verts,faces,O,u,v,w,[(0.325,0.075),(0.332,0.108)],[0.016*scale,0.004*scale],sides=5)
    # horn sweeping back
    horn=[(0.105,0.235),(-0.015,0.300),(-0.125,0.290)]
    add_tube_planar_local(verts,faces,O,u,v,w,horn,[r*scale for r in (0.044,0.032,0.014)],sides=7)
    # brow ridge
    brow=[(0.08,0.230),(0.16,0.238),(0.245,0.212)]
    add_tube_planar_local(verts,faces,O,u,v,w,brow,[r*scale for r in (0.030,0.027,0.016)],sides=6)
    # jaw beard curl
    beard=[(0.20,0.085),(0.145,0.045),(0.085,0.055)]
    add_tube_planar_local(verts,faces,O,u,v,w,beard,[r*scale for r in (0.042,0.030,0.016)],sides=6)
    # eyes
    for sb in (-1,1):
        add_ellipsoid(verts,faces,P(0.175,sb*0.090*scale,0.195*scale),(0.028*scale,0.020*scale,0.027*scale),(u,v,w),segs=8,rings=5)
        add_ellipsoid(verts,faces,P(0.196,sb*0.102*scale,0.197*scale),(0.012*scale,0.010*scale,0.012*scale),(u,v,w),segs=6,rings=4)
    # dorsal fins along outer curve
    for (fa,fh,da,dh) in [(-0.105,0.395,-0.045,0.115),(-0.195,0.455,-0.045,0.110),(-0.275,0.435,-0.020,0.105)]:
        add_tube_planar_local(verts,faces,O,u,v,w,[(fa,fh),(fa+da,fh+dh)],[0.044*scale,0.006*scale],sides=6)
    # base sill / front foot
    add_box(verts,faces,P(0.13,0,0.055),(0.28*scale,0.23*scale,0.11*scale),(u,v,w))
    # small tail fin at outer top
    add_tube_planar_local(verts,faces,O,u,v,w,[(-0.285,0.425),(-0.36,0.475),(-0.40,0.535)],[0.042*scale,0.030*scale,0.010*scale],sides=6)

roof_names=[]
for o in list(bpy.context.scene.objects):
    if o.type=='MESH' and re.match(r'^(厅堂|民居·厢房)_jiangnan_\d+_Roof(\.\d+)?$', o.name):
        roof_names.append(o)
log('ROOFS', [o.name for o in roof_names])
for o in roof_names:
    me=o.data; mw=o.matrix_world; wco=[mw@v.co for v in me.vertices]; comps=mesh_comps(me)
    zmax=max(p.z for p in wco)
    cand=[]
    for c in comps:
        st=comp_stats(c,wco); x0,x1,y0,y1,z0,z1,n=st
        dx=x1-x0; dy=y1-y0; dz=z1-z0
        if 16<=n<=34 and 0.30<=dz<=0.95 and z1>=zmax-1.0 and max(dx,dy)<=0.92 and min(dx,dy)<=0.58:
            cand.append((c,st))
    # keep topmost two separated candidates (usually the ridge end blocks)
    cand.sort(key=lambda t:-t[1][5])
    sel=[]
    for c,st in cand:
        cx=(st[0]+st[1])/2; cy=(st[2]+st[3])/2
        if all(math.hypot(cx-((s[1][0]+s[1][1])/2), cy-((s[1][2]+s[1][3])/2))>0.8 for s in sel):
            sel.append((c,st))
        if len(sel)>=2: break
    if len(sel)!=2:
        log('ROOF skip',o.name,'cand',len(cand),[(round((s[1][0]+s[1][1])/2,2),round((s[1][2]+s[1][3])/2,2),round(s[1][5],2),s[1][6]) for s in sel])
        continue
    cA,sA=sel[0]; cB,sB=sel[1]
    pA=Vector(((sA[0]+sA[1])/2,(sA[2]+sA[3])/2,sA[4]))
    pB=Vector(((sB[0]+sB[1])/2,(sB[2]+sB[3])/2,sB[4]))
    mid=(pA+pB)/2
    d=pB-pA; d.z=0
    if d.length<1.0: log('ROOF skip close',o.name); continue
    d.normalize()
    left=min([pA,pB],key=lambda p:(p-mid).dot(d)); right=max([pA,pB],key=lambda p:(p-mid).dot(d))
    nrm=Vector((-d.y,d.x,0)); H=(sA[5]-sA[4]+sB[5]-sB[4])/2
    scale=max(0.65,min(1.45,H/0.60))
    fv=[]; ff=[]
    build_finial(fv,ff,left,d,nrm,scale)
    build_finial(fv,ff,right,-d,nrm,scale)
    log('ROOF chiwen',o.name,'H',round(H,2),'scale',round(scale,2),'pA',tuple(round(x,2) for x in pA),'pB',tuple(round(x,2) for x in pB))
    if not DRY:
        delete_verts(o, [i for c,_ in sel for i in c])
        new_mesh_obj(o.name+'_Chiwen_v88', fv, ff)

# ============ 5. stone lanterns ============
def build_lantern(cx,cy,z0,H):
    verts=[]; faces=[]; s=H/2.62
    def lat(profile,sides,off=0.0,cb=False,ct=False):
        add_lathe(verts,faces,cx,cy,z0,s,profile,sides,off,cb,ct)
    # base plinth (octagonal)
    lat([(0.365,0.00),(0.38,0.045),(0.365,0.115),(0.325,0.16),(0.27,0.165)],8,math.pi/8,True,False)
    # lotus pedestal
    lat([(0.235,0.155),(0.33,0.195),(0.355,0.245),(0.325,0.295),(0.245,0.335),(0.18,0.36)],12,0,False,False)
    # waist + shaft with bands
    lat([(0.105,0.34),(0.125,0.39),(0.118,0.43),(0.115,0.72),(0.132,0.78),(0.118,0.84),(0.11,1.10),(0.12,1.15),(0.108,1.42),(0.115,1.47)],8,math.pi/8,False,False)
    # deck
    lat([(0.17,1.46),(0.28,1.50),(0.305,1.56),(0.275,1.62),(0.235,1.65)],6,0,False,True)
    # chamber floor
    lat([(0.225,1.64),(0.235,1.66),(0.225,1.68)],6,0,False,False)
    # 6 corner posts + beams + lattice
    R=0.245*s; zbot=z0+1.66*s; ztop=z0+2.045*s
    posts=[]
    for k in range(6):
        a=2*math.pi*k/6
        px=cx+math.cos(a)*R; py=cy+math.sin(a)*R
        p1=Vector((px,py,zbot)); p2=Vector((px,py,ztop))
        add_tube_world(verts,faces,[p1,p2],[0.042*s],sides=6)
        posts.append(Vector((cx+math.cos(a)*R,cy+math.sin(a)*R,0)))
    # top/bottom hex frame beams
    for zz in (zbot+0.03*s, ztop-0.035*s):
        for k in range(6):
            a=posts[k].copy(); b=posts[(k+1)%6].copy(); a.z=zz; b.z=zz
            add_tube_world(verts,faces,[a,b],[0.035*s],sides=6)
    # face lattice
    for k in range(6):
        a=Vector((posts[k].x,posts[k].y,0)); b=Vector((posts[(k+1)%6].x,posts[(k+1)%6].y,0))
        mid=(a+b)/2
        add_tube_world(verts,faces,[Vector((mid.x,mid.y,zbot+0.05*s)),Vector((mid.x,mid.y,ztop-0.05*s))],[0.016*s],sides=5)
        zmid=(zbot+ztop)/2
        add_tube_world(verts,faces,[Vector((a.x,a.y,zmid)),Vector((b.x,b.y,zmid))],[0.016*s],sides=5)
    # roof: curved hexagonal pavilion roof
    lat([(0.455,2.065),(0.415,2.10),(0.345,2.155),(0.265,2.215),(0.185,2.27),(0.105,2.315),(0.045,2.345),(0.02,2.355)],6,0,False,True)
    # upturned corner eave horns
    for k in range(6):
        a=2*math.pi*k/6; dx=math.cos(a); dy=math.sin(a)
        pts=[Vector((cx+dx*0.43*s,cy+dy*0.43*s,z0+2.085*s)),
             Vector((cx+dx*0.535*s,cy+dy*0.535*s,z0+2.10*s)),
             Vector((cx+dx*0.595*s,cy+dy*0.595*s,z0+2.17*s))]
        add_tube_world(verts,faces,pts,[0.034*s,0.026*s,0.012*s],sides=6)
    # lotus-bud finial
    lat([(0.095,2.335),(0.12,2.365),(0.105,2.40),(0.09,2.445),(0.075,2.51),(0.05,2.565),(0.018,2.61),(0.006,2.62)],10,0,False,True)
    return verts,faces

lantern_count=0
for o in list(bpy.context.scene.objects):
    if o.type!='MESH' or len(o.data.vertices)!=1270: continue
    if not ('StoneLantern' in o.name or 'DeckLantern' in o.name): continue
    if 'ScannedStoneLantern' in o.name: continue
    mw=o.matrix_world; pts=[mw@v.co for v in o.data.vertices]
    x0=min(p.x for p in pts); x1=max(p.x for p in pts); y0=min(p.y for p in pts); y1=max(p.y for p in pts); z0=min(p.z for p in pts); z1=max(p.z for p in pts)
    cx=(x0+x1)/2; cy=(y0+y1)/2; H=z1-z0
    if H<1.0: continue
    log('LANTERN',o.name,'H',round(H,2),'base',round(z0,2))
    if DRY: continue
    verts,faces=build_lantern(cx,cy,z0,H)
    old_me=o.data
    new_me=bpy.data.meshes.new(o.name+'_v88')
    new_me.from_pydata([tuple(v) for v in verts],[],faces); new_me.update()
    if MAT: new_me.materials.append(MAT)
    # object stays at identity transform; bake world coordinates
    o.matrix_world=Matrix.Identity(4)
    o.data=new_me
    if old_me.users==0:
        try: bpy.data.meshes.remove(old_me)
        except Exception: pass
    lantern_count+=1
log('LANTERN rebuilt',lantern_count)

# ============ 6. south causeway ============
def make_causeway():
    y_n=-25.0; y_s=-46.48; xw=3.5; top=0.438
    # deck + embankment body
    dv=[]; df=[]
    add_box(dv,df,((0),(y_n+y_s)/2,0.02),(xw*2, y_n-y_s, 0.80))
    # embankment protruding courses both sides
    y=y_s+0.12; row=0
    while y<y_n-0.4:
        ln=min(1.25,y_n-0.2-y)
        if ln<0.35: break
        for sb in (-1,1):
            add_box(dv,df,((sb*(xw+0.025+(0.02 if row%2 else 0))),(y+ln/2),-0.045),(0.11, ln-0.025, 0.28))
            add_box(dv,df,((sb*(xw+0.025-(0.015 if row%2 else 0))),(y+ln/2),0.235),(0.09, ln-0.025, 0.27))
        y+=ln; row+=1
    new_mesh_obj('WM88_Causeway_Body',dv,df)
    # side walk paving slabs + kerbs
    pv=[]; pf=[]
    # base underlay
    add_box(pv,pf,(0,(y_n+y_s)/2,top-0.02),(xw*2,y_n-y_s,0.06))
    # kerbs framing imperial way and outer edge
    for xk,wk in [(1.25,0.16),(3.58,0.18)]:
        for sb in (-1,1):
            add_box(pv,pf,(sb*xk,(y_n+y_s)/2,top+0.016),(wk,y_n-y_s-0.04,0.075))
    # slab rows
    ys=y_s+0.10; row=0; slab_len=0.95
    cols=[1.75,2.94]
    while ys+0.72<y_n-0.05:
        ylen=slab_len
        if ys+ylen>y_n-0.05: ylen=y_n-0.05-ys
        # skip central region
        for sb in (-1,1):
            for ci,xc in enumerate(cols):
                # slight staggered joint offset
                off=0.0
                add_box(pv,pf,(sb*xc, ys+ylen/2, top+0.012),(0.995, ylen-0.022, 0.055))
        ys+=ylen; row+=1
    new_mesh_obj('WM88_Causeway_Paving',pv,pf)
    # imperial way relief
    iv=[]; ifc=[]
    add_box(iv,ifc,(0,(y_n+y_s)/2,top+0.015),(2.30,y_n-y_s-0.04,0.07))
    # border strips
    for sb in (-1,1):
        add_box(iv,ifc,(sb*1.09,(y_n+y_s)/2,top+0.058),(0.075,y_n-y_s-0.10,0.028))
    # panels from north to south
    n_pan=9
    y1=y_n-0.32; y2=y_s+0.32
    total=y1-y2; gap=0.14; plen=(total-gap*(n_pan-1))/n_pan
    for i in range(n_pan):
        py0=y1-i*(plen+gap)-plen; py1=py0+plen; cy=(py0+py1)/2
        # transverse frame bands
        for yy in (py0,py1):
            add_box(iv,ifc,(0,yy,top+0.058),(2.16,0.075,0.025))
        for sb in (-1,1):
            add_box(iv,ifc,(sb*1.035,cy,top+0.056),(0.06,plen-0.06,0.022))
        # corner brackets (simple stepped ruyi cloud corners)
        for sx in (-1,1):
            for sy in (-1,1):
                cx=sx*0.86; yy=cy+sy*(plen/2-0.22)
                add_box(iv,ifc,(cx,yy,top+0.060),(0.22,0.065,0.026))
                add_box(iv,ifc,(cx-sx*0.08,yy-sy*0.085,top+0.060),(0.065,0.20,0.026))
        # central medallion: concentric rings + 8 petals + boss
        cz=top+0.058
        ringpts=[Vector((math.cos(2*math.pi*k/28)*0.34, cy+math.sin(2*math.pi*k/28)*0.34, cz)) for k in range(29)]
        add_tube_world(iv,ifc,ringpts,0.038,6,cap=False)
        ring2=[Vector((math.cos(2*math.pi*k/20)*0.165, cy+math.sin(2*math.pi*k/20)*0.165, cz+0.006)) for k in range(21)]
        add_tube_world(iv,ifc,ring2,0.026,6,cap=False)
        add_ellipsoid(iv,ifc,(0,cy,cz+0.012),(0.085,0.085,0.036),segs=12,rings=5)
        for k in range(8):
            ang=2*math.pi*k/8+math.pi/8
            uu=Vector((math.cos(ang),0,0)); vv=Vector((0,math.sin(ang),0)); ww=Vector((0,0,1))
            rr=0.255
            add_ellipsoid(iv,ifc,(math.cos(ang)*rr, cy+math.sin(ang)*rr, cz+0.004),(0.085,0.042,0.020),(uu,vv,ww),segs=8,rings=4)
    new_mesh_obj('WM88_Causeway_ImperialWay',iv,ifc)
    # balustrades both sides
    bv=[]; bf=[]
    ys_posts=[y_s+0.28 + i*(y_n-y_s-0.56)/9 for i in range(10)]
    for sb in (-1,1):
        xrail=sb*3.30
        # plinth rail and handrail
        add_box(bv,bf,(xrail,(y_s+y_n)/2,top+0.075),(0.26,y_n-y_s-0.10,0.15))
        add_box(bv,bf,(xrail,(y_s+y_n)/2,top+0.995),(0.22,y_n-y_s-0.10,0.13))
        # posts
        for i,yy in enumerate(ys_posts):
            big = (i==0 or i==9)
            wd=0.26 if big else 0.22
            add_box(bv,bf,(xrail,yy,top+0.66),(wd,wd,1.32))
            add_box(bv,bf,(xrail,yy,top+1.35),(wd+0.04,wd+0.04,0.06))
            add_ellipsoid(bv,bf,(xrail,yy,top+1.44),(0.115,0.115,0.085),segs=10,rings=5)
            add_ellipsoid(bv,bf,(xrail,yy,top+1.52),(0.062,0.062,0.075),segs=8,rings=4)
            add_tube_world(bv,bf,[Vector((xrail,yy,top+1.55)),Vector((xrail,yy,top+1.66))],[0.035,0.008],6)
        # panels between posts
        for i in range(9):
            ya=ys_posts[i]+0.13; yb=ys_posts[i+1]-0.13; cy=(ya+yb)/2; ln=yb-ya
            add_box(bv,bf,(xrail,cy,top+0.52),(0.13,ln,0.74))
            # raised border on both faces
            for sx in (-1,1):
                xx=xrail+sx*0.068
                add_box(bv,bf,(xx,cy,top+0.865),(0.028,ln-0.04,0.055))
                add_box(bv,bf,(xx,cy,top+0.175),(0.028,ln-0.04,0.055))
                add_box(bv,bf,(xx,ya+0.035,top+0.52),(0.028,0.055,0.67))
                add_box(bv,bf,(xx,yb-0.035,top+0.52),(0.028,0.055,0.67))
                # central ruyi boss
                add_ellipsoid(bv,bf,(xx+sx*0.012,cy,top+0.52),(0.022,0.17,0.11),segs=10,rings=5)
                add_ellipsoid(bv,bf,(xx+sx*0.02,cy,top+0.52),(0.018,0.085,0.085),segs=8,rings=4)
    new_mesh_obj('WM88_Causeway_Balustrade',bv,bf)

if not DRY:
    make_causeway()
    log('CAUSEWAY built')

# save
if not DRY:
    bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/blender-daguanyuan/daguanyuan_full_white.blend')
    log('V88_SAVED')
log('DONE time',round(time.time()-T0,2))
