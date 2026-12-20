import bpy, math, random, sys
from mathutils import Vector, Euler, Matrix
ROOT='/home/user/Doubao/chats/38454122521460994/blender-daguanyuan'; BLEND=ROOT+'/daguanyuan_wm.blend'
rng=random.Random(20261220)
bpy.ops.wm.open_mainfile(filepath=BLEND); sc=bpy.context.scene; coll=sc.collection
SRC=ROOT+'/daguanyuan.blend'
with bpy.data.libraries.load(SRC, link=False) as (df,dt):
    dt.objects=['LotusV8_Flower_00_left','LotusV8_Bud_left_4','LotusV8_Pod_left_4','LotusV8_Pod_left_4_holes']
TMPL={}
for ob,nm in zip(dt.objects,['Fl','Bud','Pod','PodH']):
    if ob: ob.name='WmTmp_'+nm; TMPL[nm]=ob
print('TMPL loaded',list(TMPL.keys()))

# ---------- remove old flat/old lotus groups ----------
for o in list(bpy.data.objects):
    if o.type=='MESH' and (o.name.startswith('WmLotus') or o.name.startswith('RealLilyPad') or o.name.startswith('RealLilyFlower') or o.name.startswith('RealWhiteLotus') or o.name.startswith('RealWhitePad') or o.name.startswith('WmFarRidge')):
        bpy.data.objects.remove(o, do_unlink=True)
mat_leaf=[bpy.data.materials.get(n) for n in ('lotus_v8_deep','lotus_v8_sun','lotus_v8_old')]
mat_stem=bpy.data.materials.get('lotus_stem'); mat_white=bpy.data.materials.get('lotus_white'); mat_bud=bpy.data.materials.get('lotus_bud'); mat_pod=bpy.data.materials.get('lotus_pod2')
ZW=-0.315
def mkmesh(name, V, F, mats, smooth=True, matidx=None):
    me=bpy.data.meshes.new(name+'Mesh'); me.from_pydata(V,[],F); me.update()
    for m in mats: me.materials.append(m)
    if matidx is not None:
        for p,i in zip(me.polygons,matidx): p.material_index=i
    if smooth:
        for p in me.polygons: p.use_smooth=True
    ob=bpy.data.objects.new(name,me); coll.objects.link(ob); return ob
# ---------- global stem accumulator ----------
SV=[]; SF=[]
def add_tube(p0,p1,p2,p3,ns=11,nr=10,r0=0.020,r1=0.011):
    base=len(SV)
    for i in range(ns+1):
        t=i/ns; mt=1-t
        p=Vector((mt**3*p0.x+3*mt*mt*t*p1.x+3*mt*t*t*p2.x+t**3*p3.x, mt**3*p0.y+3*mt*mt*t*p1.y+3*mt*t*t*p2.y+t**3*p3.y, mt**3*p0.z+3*mt*mt*t*p1.z+3*mt*t*t*p2.z+t**3*p3.z))
        d=Vector((3*mt*mt*(p1.x-p0.x)+6*mt*t*(p2.x-p1.x)+3*t*t*(p3.x-p2.x), 3*mt*mt*(p1.y-p0.y)+6*mt*t*(p2.y-p1.y)+3*t*t*(p3.y-p2.y), 3*mt*mt*(p1.z-p0.z)+6*mt*t*(p2.z-p1.z)+3*t*t*(p3.z-p2.z))).normalized()
        ref=Vector((1,0,0)) if abs(d.x)<0.8 else Vector((0,1,0))
        u=d.cross(ref).normalized(); v=d.cross(u).normalized(); rr=r0+(r1-r0)*t
        for k in range(nr):
            a=2*math.pi*k/nr; SV.append((p.x+rr*(u.x*math.cos(a)+v.x*math.sin(a)), p.y+rr*(u.y*math.cos(a)+v.y*math.sin(a)), p.z+rr*(u.z*math.cos(a)+v.z*math.sin(a))))
    for i in range(ns):
        for k in range(nr):
            a=base+i*nr+k; b=base+i*nr+(k+1)%nr; c=base+(i+1)*nr+(k+1)%nr; d=base+(i+1)*nr+k; SF.append((a,b,c,d))
# ---------- leaf builder ----------
def make_leaf(idx,x,y,R,h_above,floating,tiltx,tilty,rotz,phase,mat):
    NTH=112; NR=24; NV=22; c0=0.05
    V=[]; F=[]; zc=-c0*R
    V.append((0,0,zc))
    for j in range(1,NR+1):
        rr=(j/NR)**0.93; r=R*rr
        for k in range(NTH):
            th=2*math.pi*k/NTH
            dvein=((th-phase+math.pi/NV)%(2*math.pi/NV))-math.pi/NV
            dmid=((th-phase+math.pi/NV)%(math.pi*2/NV))-math.pi/NV
            rib=math.exp(-(dvein/0.050)**2)
            sec=math.exp(-(dmid/0.045)**2)*max(0.0,(rr-0.52)/0.48)*0.42
            bowl=0.155*R*rr**2.25 - c0*R*math.exp(-(rr/0.11)**2)
            relief=R*(0.030*rib+0.013*sec)*rr**0.78
            wave=R*rr**4*(0.036*math.sin(9*th+phase*1.7)+0.022*math.sin(15*th+phase*2.3+0.8)+0.012*math.sin(25*th+phase*0.7+2.1))
            dcre=((th-(phase+1.3)+math.pi)%(2*math.pi))-math.pi
            crease=-R*0.045*math.exp(-(dcre/0.055)**2)*rr**3
            V.append((r*math.cos(th), r*0.96*math.sin(th), bowl+relief+wave+crease))
    for k in range(NTH):
        F.append((0,1+k,1+(k+1)%NTH))
    for j in range(1,NR):
        a0=1+(j-1)*NTH; b0=1+j*NTH
        for k in range(NTH):
            k2=(k+1)%NTH; F.append((a0+k,b0+k,b0+k2,a0+k2))
    o=mkmesh('WmLotus_Leaf_%02d'%idx,V,F,[mat],True); o.location=(x,y,ZW+ (0.025 if floating else h_above)); o.rotation_euler=(tiltx,tilty,rotz)
    # attach stem to local center underside
    Rm=o.rotation_euler.to_matrix(); aw=Rm@Vector((0,0,zc-0.004))+o.location
    fd=Vector((rng.uniform(-1,1),rng.uniform(-1,1),0)).normalized()
    p0=Vector((x+fd.x*0.16*R, y+fd.y*0.16*R, ZW-0.08)); p3=aw
    p1=Vector((x+fd.x*0.05*R,y+fd.y*0.05*R, ZW+(aw.z-ZW)*0.42)); p2=Vector((aw.x-fd.x*0.03*R,aw.y-fd.y*0.03*R, ZW+(aw.z-ZW)*0.78))
    add_tube(p0,p1,p2,p3,ns=10,nr=10,r0=0.024*max(0.7,R/0.45),r1=0.011*max(0.7,R/0.45))
    md=o.modifiers.new('solid','SOLIDIFY'); md.thickness=0.010 if floating else 0.012; md.offset=0
    bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.modifier_apply(modifier=md.name); o.select_set(False)
# ---------- petal / flower builders ----------
def petal_pts(ns,nu, rb,z0,L,Wmax,beta,cup,curlin):
    cb=math.cos(beta); sb=math.sin(beta)
    rows=[]
    for i in range(ns+1):
        s=i/ns
        wp=(s**0.50)*((max(0.0,1.0-s))**0.30); wp/=0.589
        r_c=rb + L*(cb*s - curlin*(max(0.0,s-0.55)**2)/0.2025)
        z_c=z0 + L*(sb*(s-0.08*s*s) + 0.10*max(0.0,s-0.68)**2/0.1024)
        row=[]
        for j in range(nu+1):
            u=-1+2*j/nu
            lat=u*Wmax*wp
            zcu=cup*Wmax*wp*(u*u)*0.65
            row.append((r_c, lat, z_c+zcu))
        rows.append(row)
    return rows
def add_petal(verts,faces,rows,phi,off):
    ns=len(rows)-1; nu=len(rows[0])-1; base=len(verts); cp,sp=math.cos(phi),math.sin(phi)
    for r in rows:
        for (rc,lat,z) in r:
            verts.append((off[0]+rc*cp-lat*sp, off[1]+rc*sp+lat*cp, off[2]+z))
    for i in range(ns):
        for j in range(nu):
            a=base+i*(nu+1)+j; b=a+1; c=a+(nu+1)+1; d=a+(nu+1); faces.append((a,b,c,d))
def add_sphere(verts,faces,off,rad,mat_idx,mat_list,seg=8,ring=5):
    base=len(verts)
    for i in range(ring+1):
        th=math.pi*i/ring
        for j in range(seg):
            ph=2*math.pi*j/seg; verts.append((off[0]+rad*math.sin(th)*math.cos(ph),off[1]+rad*math.sin(th)*math.sin(ph),off[2]+rad*math.cos(th)))
    for i in range(ring):
        for j in range(seg):
            a=base+i*seg+j; b=base+i*seg+(j+1)%seg; c=base+(i+1)*seg+(j+1)%seg; d=base+(i+1)*seg+j; faces.append((a,b,c,d)); mat_list.append(mat_idx)
def add_seg(verts,faces,mat_list,p0,p1,r,mat_idx,nr=4):
    base=len(verts); d=(p1-p0).normalized(); ref=Vector((1,0,0)) if abs(d.x)<0.85 else Vector((0,1,0)); u=d.cross(ref).normalized(); v=d.cross(u).normalized()
    for p in (p0,p1):
        for k in range(nr):
            a=2*math.pi*k/nr; verts.append((p.x+r*(u.x*math.cos(a)+v.x*math.sin(a)),p.y+r*(u.y*math.cos(a)+v.y*math.sin(a)),p.z+r*(u.z*math.cos(a)+v.z*math.sin(a))))
    for k in range(nr):
        k2=(k+1)%nr; faces.append((base+k,base+k2,base+nr+k2,base+nr+k)); mat_list.append(mat_idx)
def build_flower(idx,x,y,z,scale,tiltx,tilty,rotz):
    V=[]; F=[]; MI=[]
    # petals: outer 3 whorls
    rings=[(9,0.155,0.068,math.radians(20),0.34,0.05,0.0),(9,0.150,0.063,math.radians(40),0.42,0.12,0.20),(8,0.128,0.055,math.radians(62),0.50,0.22,0.35),(6,0.100,0.040,math.radians(78),0.55,0.30,0.25)]
    for wi,(n,L,W,beta,cup,curl,off) in enumerate(rings):
        for k in range(n):
            phi=2*math.pi*(k+ (wi%2)*0.5)/n + rng.uniform(-0.07,0.07)
            Lk=L*scale*rng.uniform(0.94,1.06); Wk=W*scale*rng.uniform(0.94,1.06)
            rows=petal_pts(12,6, 0.022*scale, 0.008*scale, Lk, Wk, beta+rng.uniform(-0.05,0.05), cup, curl+rng.uniform(-0.03,0.05))
            add_petal(V,F,rows,phi,(0,0,0))
            for ii in range(12):
                for jj in range(6): MI.append(0)
    # pod (inverted cone + seeded top)
    podbase=len(V); NP=24; zt=0.082*scale; zb=0.015*scale; rt=0.043*scale
    V.append((0,0,zb))
    for (rr,zz) in [(rt*0.35,zb+0.022*scale),(rt*0.72,zb+0.045*scale),(rt,zt)]:
        for k in range(NP):
            a=2*math.pi*k/NP; V.append((rr*math.cos(a),rr*math.sin(a),zz))
    for k in range(NP):
        k2=(k+1)%NP; F.append((podbase,podbase+1+k,podbase+1+k2)); MI.append(1)
    for r in range(2):
        for k in range(NP):
            a=podbase+1+r*NP+k; b=podbase+1+r*NP+(k+1)%NP; c=podbase+1+(r+1)*NP+(k+1)%NP; d=podbase+1+(r+1)*NP+k; F.append((a,b,c,d)); MI.append(1)
    # pod top disc with bumps
    topc=len(V); V.append((0,0,zt+0.004*scale)); ringb=len(V)
    for k in range(NP):
        a=2*math.pi*k/NP; V.append((rt*0.98*math.cos(a),rt*0.98*math.sin(a),zt+0.001*scale))
    for k in range(NP):
        F.append((topc,ringb+k,ringb+(k+1)%NP)); MI.append(1)
    for j,rad in enumerate([0.0,0.013,0.027]):
        cnt=1 if j==0 else (6 if j==1 else 10)
        for k in range(cnt):
            a=2*math.pi*k/cnt+0.3*j; off=(rad*scale*math.cos(a),rad*scale*math.sin(a),zt+0.006*scale)
            add_sphere(V,F,off,0.0062*scale,1,MI,8,4)
    # stamens ring
    nst=46
    for k in range(nst):
        a=2*math.pi*k/nst+rng.uniform(-0.05,0.05); rad=rng.uniform(0.048,0.060)*scale; h0=rng.uniform(0.02,0.04)*scale
        p0=Vector((rad*math.cos(a),rad*math.sin(a),h0)); ln=rng.uniform(0.06,0.082)*scale
        tilt=rng.uniform(0.35,0.75); p1=p0+Vector((ln*math.cos(tilt)*math.cos(a),ln*math.cos(tilt)*math.sin(a),ln*math.sin(tilt)))
        add_seg(V,F,MI,p0,p1,0.0022*scale,2,4)
        add_sphere(V,F,(p1.x,p1.y,p1.z),0.0058*scale,2,MI,5,3)
    o=mkmesh('WmLotus_Flower_%02d'%idx,V,F,[mat_white,mat_pod,mat_bud],True,MI); o.location=(x,y,z); o.rotation_euler=(tiltx,tilty,rotz); o.scale=(scale,scale,scale)
    md=o.modifiers.new('solid','SOLIDIFY'); md.thickness=0.0032; md.offset=0
    bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.modifier_apply(modifier=md.name); o.select_set(False)
    # stem
    fd=Vector((rng.uniform(-1,1),rng.uniform(-1,1),0)).normalized()
    p0=Vector((x+fd.x*0.10,y+fd.y*0.10,ZW-0.08)); p3=Vector((x,y,z-0.004)); p1=Vector((p0.x*0.7+x*0.3,p0.y*0.7+y*0.3,ZW+(z-ZW)*0.4)); p2=Vector((x-fd.x*0.03,y-fd.y*0.03,ZW+(z-ZW)*0.8)); add_tube(p0,p1,p2,p3,11,10,0.020*scale,0.010*scale)
def build_bud(idx,x,y,z,scale,tiltx,tilty):
    V=[]; F=[]; MI=[]
    for k in range(6):
        phi=2*math.pi*k/6+rng.uniform(-0.06,0.06); is_sep=k<2
        L=scale*(0.125 if is_sep else 0.118)*rng.uniform(0.95,1.05); W=scale*(0.036 if not is_sep else 0.033)
        rows=[]
        for i in range(11):
            s=i/10; wp=(s**0.45)*((1-s)**0.38); wp/=0.56
            r_c=0.018*scale + L*(0.30*s - 0.26*s**2.0)
            z_c=0.0 + L*(s*0.72 + 0.28*s**1.6)
            row=[]
            for j in range(6):
                u=-1+2*j/5; row.append((r_c, u*W*wp, z_c+0.55*W*wp*(u*u)))
            rows.append(row)
        add_petal(V,F,rows,phi,(0,0,0)); idxm=1 if is_sep else 0
        for i in range(10):
            for j in range(5): MI.append(idxm)
    o=mkmesh('WmLotus_Bud_%02d'%idx,V,F,[mat_white,mat_bud],True,MI); o.location=(x,y,z); o.rotation_euler=(tiltx,tilty,rng.uniform(0,6.28)); o.scale=(scale,scale,scale)
    md=o.modifiers.new('solid','SOLIDIFY'); md.thickness=0.003; md.offset=0; bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.modifier_apply(modifier=md.name); o.select_set(False)
    fd=Vector((rng.uniform(-1,1),rng.uniform(-1,1),0)).normalized(); p0=Vector((x+fd.x*0.07,y+fd.y*0.07,ZW-0.08)); p3=Vector((x,y,z)); p1=Vector((p0.x*0.6+x*0.4,p0.y*0.6+y*0.4,ZW+(z-ZW)*0.45)); p2=Vector((x-fd.x*0.03,y-fd.y*0.03,ZW+(z-ZW)*0.82)); add_tube(p0,p1,p2,p3,10,10,0.018*scale,0.009*scale)
def build_pod(idx,x,y,z,scale,tiltx,tilty):
    V=[]; F=[]; MI=[]; NP=24; rt=0.048*scale; zt=0.075*scale; zb=-0.03*scale
    V.append((0,0,zb))
    for (rr,zz) in [(rt*0.3,zb+0.025*scale),(rt*0.7,-0.008*scale),(rt*0.93,zt*0.72),(rt,zt)]:
        for k in range(NP):
            a=2*math.pi*k/NP; V.append((rr*math.cos(a),rr*math.sin(a),zz))
    for k in range(NP): F.append((0,1+k,1+(k+1)%NP)); MI.append(1)
    for r in range(3):
        for k in range(NP):
            a=1+r*NP+k; b=1+r*NP+(k+1)%NP; c=1+(r+1)*NP+(k+1)%NP; d=1+(r+1)*NP+k; F.append((a,b,c,d)); MI.append(1)
    top=len(V); V.append((0,0,zt+0.002*scale))
    for k in range(NP):
        a=2*math.pi*k/NP; V.append((rt*0.97*math.cos(a),rt*0.97*math.sin(a),zt))
    for k in range(NP): F.append((top,top+1+k,top+1+(k+1)%NP)); MI.append(1)
    for j,rad in enumerate([0.0,0.016,0.032]):
        cnt=1 if j==0 else (7 if j==1 else 12)
        for k in range(cnt):
            a=2*math.pi*k/cnt; add_sphere(V,F,(rad*scale*math.cos(a),rad*scale*math.sin(a),zt+0.006*scale),0.007*scale,1,MI,8,4)
    o=mkmesh('WmLotus_Pod_%02d'%idx,V,F,[mat_white,mat_pod],True,MI); o.location=(x,y,z); o.rotation_euler=(tiltx,tilty,rng.uniform(0,6.28)); o.scale=(scale,scale,scale)
    fd=Vector((rng.uniform(-1,1),rng.uniform(-1,1),0)).normalized(); p0=Vector((x+fd.x*0.07,y+fd.y*0.07,ZW-0.08)); p3=Vector((x,y,z-0.03)); p1=Vector((p0.x*0.7+x*0.3,p0.y*0.7+y*0.3,ZW+(z-ZW)*0.45)); p2=Vector((x+fd.x*0.02,y+fd.y*0.02,ZW+(z-ZW)*0.82)); add_tube(p0,p1,p2,p3,10,10,0.018*scale,0.009*scale)

def place_src(key, name, x,y,z,scl,tx,ty,rz, stem=True, r0=0.020,r1=0.010):
    t=TMPL[key]; o=t.copy(); o.name=name; coll.objects.link(o)
    o.location=(x,y,z); o.rotation_euler=(tx,ty,rz); bs=t.scale.x*scl; o.scale=(bs,bs,bs)
    if stem:
        fd=Vector((rng.uniform(-1,1),rng.uniform(-1,1),0)).normalized()
        p0=Vector((x+fd.x*0.09,y+fd.y*0.09,ZW-0.08)); p3=Vector((x,y,z-0.012)); p1=Vector((p0.x*0.65+x*0.35,p0.y*0.65+y*0.35,ZW+(z-ZW)*0.42)); p2=Vector((x-fd.x*0.025,y-fd.y*0.025,ZW+(z-ZW)*0.80)); add_tube(p0,p1,p2,p3,11,10,r0*scl,r1*scl)
    return o
# ---------- clusters ----------
clusters=[
 ('A',(0.6,25.0),5.0,2.05,34,0.66,6,5,3,(0.35,1.05),(0.34,0.62)),
 ('B',(11.6,19.6),4.7,2.15,40,0.82,7,6,4,(0.45,1.35),(0.33,0.60)),
 ('C',(-2.8,20.6),3.6,1.7,20,0.25,2,2,1,(0.22,0.48),(0.28,0.48)),
 ('D',(14.0,14.2),2.4,1.4,15,0.25,1,1,0,(0.24,0.44),(0.28,0.44)),
]
leaf_idx=0; fl_idx=0; bud_idx=0; pod_idx=0
for cname,(cx,cy),rx,ry,nl,tallfrac,nf,nb,np_,hr,rrng in clusters:
    pts=[]
    def sample_pos():
        for _ in range(200):
            a=rng.uniform(0,2*math.pi); rad=math.sqrt(rng.random()); x=cx+rx*rad*math.cos(a); y=cy+ry*rad*math.sin(a)
            if all((x-px)**2+(y-py)**2 > 0.26**2 for px,py in pts): return x,y
        return cx+rng.uniform(-0.2,0.2),cy+rng.uniform(-0.15,0.15)
    for i in range(nl):
        x,y=sample_pos(); pts.append((x,y))
        floating=rng.random()>tallfrac
        R=rng.uniform(*rrng)*(0.82 if floating else 1.0)
        hh=0.025 if floating else rng.uniform(*hr)*(0.75 if cname in ('C','D') else 1.0)
        tiltx=rng.uniform(-0.16,0.16)+(0.10 if not floating else 0.02); tilty=rng.uniform(-0.16,0.16); rotz=rng.uniform(0,6.28)
        mat=rng.choices(mat_leaf,weights=[0.5,0.3,0.2])[0]
        make_leaf(leaf_idx,x,y,R,hh,floating,tiltx,tilty,rotz,rng.uniform(0,6.28),mat); leaf_idx+=1
    zf=(ZW+1.08,ZW+1.50) if cname in ('A','B') else (ZW+0.25,ZW+0.46)
    zb=(ZW+0.96,ZW+1.40) if cname in ('A','B') else (ZW+0.30,ZW+0.50)
    zp=(ZW+1.02,ZW+1.36) if cname in ('A','B') else (ZW+0.32,ZW+0.48)
    for i in range(nf):
        x,y=sample_pos(); pts.append((x,y)); z=rng.uniform(*zf)
        sc_=rng.uniform(1.06,1.34); place_src('Fl','WmLotus_Flower_%02d'%fl_idx,x,y,z,sc_,rng.uniform(-0.14,0.14),rng.uniform(-0.20,0.06),rng.uniform(0,6.28),True,0.020,0.011); fl_idx+=1
    for i in range(nb):
        x,y=sample_pos(); pts.append((x,y)); z=rng.uniform(*zb)
        place_src('Bud','WmLotus_Bud_%02d'%bud_idx,x,y,z,rng.uniform(1.0,1.3),rng.uniform(-0.18,0.18),rng.uniform(-0.22,0.10),rng.uniform(0,6.28),True,0.018,0.010); bud_idx+=1
    for i in range(np_):
        x,y=sample_pos(); pts.append((x,y)); z=rng.uniform(*zp)
        sc_=rng.uniform(0.88,1.08); tx=rng.uniform(-0.15,0.15); ty=rng.uniform(-0.12,0.15); rz=rng.uniform(0,6.28)
        place_src('Pod','WmLotus_Pod_%02d'%pod_idx,x,y,z,sc_,tx,ty,rz,True,0.016,0.009); place_src('PodH','WmLotus_PodHoles_%02d'%pod_idx,x,y,z,sc_,tx,ty,rz,False); pod_idx+=1
# ---------- stem combined object ----------
if SV:
    ob=mkmesh('WmLotus_Stems',SV,SF,[mat_stem],True)
# ---------- rebuild distant ridge with irregular mountain silhouette ----------
mat_m=bpy.data.materials.get('mountain_far')
ny=200; nx=36; y0,y1=-95,155; V=[]; F=[]
def rnoise(y,t):
    return (math.sin(0.31*y+1.7+0.06*t)+math.sin(0.53*y+0.4-0.09*t)*0.6+math.sin(1.07*y+2.2+0.13*t)*0.35)
for j in range(ny+1):
    y=y0+(y1-y0)*j/ny
    rid=10.5+3.6*math.sin(0.036*y+0.3)+2.4*math.sin(0.083*y+1.2)+1.2*math.sin(0.19*y+2.4)\
        +8.0*math.exp(-((y-32)/8.5)**2)+5.2*math.exp(-((y-58)/6.0)**2)+4.5*math.exp(-((y-6)/10)**2)\
        +3.2*math.exp(-((y-108)/9)**2)+2.6*math.exp(-((y-128)/7)**2)
    rid+=1.7*abs(math.sin(0.14*y+0.7))*math.sin(0.055*y+2.0)
    for i in range(nx+1):
        t=i/nx; x=-104-82*t
        bell=math.exp(-((t-0.48)/0.26)**2)
        z=-1.6+(rid+2.0)*bell + bell*1.1*rnoise(y,t)*math.sin(math.pi*min(1,max(0,t)))
        V.append((x,y,z))
for j in range(ny):
    for i in range(nx):
        a=j*(nx+1)+i; b=a+1; c2=a+(nx+1); d=c2+1; F.append((a,b,d,c2))
# ridge removed: keep clean tree-lined horizon behind pavilion
# shift tree that still covers the right bay of hall
o=bpy.data.objects.get('RealTree_tree_small_02_16')
if o: o.location.y+=6.5
bpy.ops.wm.save_as_mainfile(filepath=BLEND, compress=True)
print('WM_LOTUS3_DONE leaves',leaf_idx,'flowers',fl_idx,'buds',bud_idx,'pods',pod_idx,'stemverts',len(SV))
