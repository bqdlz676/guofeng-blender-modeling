import bpy, bmesh, math, random, numpy as np
from mathutils import Vector
CLAY=bpy.data.materials.get('ClayGrey')
COL_P=bpy.data.collections.get('V89_水生植物')
if COL_P is None:
    COL_P=bpy.data.collections.new('V89_水生植物'); bpy.context.scene.collection.children.link(COL_P)
def col(name):
    c=bpy.data.collections.get(name)
    if c is None:
        c=bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c)
    return c
def make_obj(name, verts, faces, col, smooth=False):
    old=bpy.data.objects.get(name)
    if old: bpy.data.objects.remove(old,do_unlink=True)
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.validate(); me.update()
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces)); bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons: p.use_smooth=True
    ob=bpy.data.objects.new(name,me); col.objects.link(ob); ob.data.materials.append(CLAY)
    return ob
def in_lake(x,y,margin=0.0):
    ymin=-46.35 + 0.75*(0.5+0.5*math.sin(0.17*x+0.6)) + 0.28*math.sin(0.41*x+1.4)
    xmin=-61.8 + 1.4*(0.5+0.5*math.sin(0.23*y))
    xmax=61.8 - 1.4*(0.5+0.5*math.sin(0.19*y+1.2))
    return (xmin+margin<=x<=xmax-margin) and (ymin+margin<=y<=-4.35-margin)
def blocked(cx,cy):
    if -5.8<cx<5.8: return True
    if 28.0<cx<44.0 and -42.5<cy<-30.5: return True
    return False
def build_lotus(name,cx,cy,scale,seed,col):
    rng=random.Random(seed); v=[]; f=[]
    nl=rng.randint(5,7)
    for li in range(nl):
        ang=rng.uniform(0,2*math.pi); rr=rng.uniform(0.10,0.85)*scale
        bx=cx+math.cos(ang)*rr; by=cy+math.sin(ang)*rr
        lh=rng.uniform(0.20,0.98)*scale
        segs=4; sides=6; base=len(v)
        bendx=rng.uniform(-0.15,0.15)*scale; bendy=rng.uniform(-0.15,0.15)*scale
        for k in range(segs+1):
            t=k/segs; px=bx+bendx*t*t; py=by+bendy*t*t; pz=lh*t
            rad=0.028*scale*(1-0.3*t)
            for s in range(sides):
                a=2*math.pi*s/sides; v.append((px+rad*math.cos(a),py+rad*math.sin(a),pz))
        for k in range(segs):
            for s in range(sides):
                a=base+k*sides+s; b=base+k*sides+(s+1)%sides; c=base+(k+1)*sides+(s+1)%sides; d=base+(k+1)*sides+s
                f.append((a,b,c,d))
        lx=bx+bendx; ly=by+bendy; lz=lh
        rl=rng.uniform(0.30,0.52)*scale
        sec=20; rings=5; phase=rng.uniform(0,6.28)
        top=len(v); v.append((lx,ly,lz-0.015))
        for ri in range(1,rings+1):
            u=ri/rings
            for si in range(sec):
                th=2*math.pi*si/sec
                wav=1.0+0.11*math.sin(10*th+phase)*(u**1.2)+0.05*math.sin(5*th+phase*1.7)*(u**2)
                z=lz + 0.09*(u**1.6) + 0.022*math.cos(10*th+phase)*(u**1.5) + 0.015*math.sin(5*th+phase)*(u**2) - 0.015
                v.append((lx+rl*u*wav*math.cos(th), ly+rl*u*wav*math.sin(th), z))
        for si in range(sec):
            f.append((top,top+1+si,top+1+(si+1)%sec))
        for ri in range(rings-1):
            a0=top+1+ri*sec; b0=top+1+(ri+1)*sec
            for si in range(sec):
                f.append((a0+si,a0+(si+1)%sec,b0+(si+1)%sec,b0+si))
        # bottom layer
        bot=len(v); v.append((lx,ly,lz-0.032))
        for ri in range(1,rings+1):
            u=ri/rings
            for si in range(sec):
                th=2*math.pi*si/sec
                wav=1.0+0.11*math.sin(10*th+phase)*(u**1.2)+0.05*math.sin(5*th+phase*1.7)*(u**2)
                z=lz + 0.09*(u**1.6) + 0.022*math.cos(10*th+phase)*(u**1.5) + 0.015*math.sin(5*th+phase)*(u**2) - 0.032
                v.append((lx+rl*u*wav*math.cos(th), ly+rl*u*wav*math.sin(th), z))
        for si in range(sec):
            f.append((bot,bot+1+(si+1)%sec,bot+1+si))
        for ri in range(rings-1):
            a0=bot+1+ri*sec; b0=bot+1+(ri+1)*sec
            for si in range(sec):
                f.append((a0+si,b0+si,b0+(si+1)%sec,a0+(si+1)%sec))
        tr=top+1+(rings-1)*sec; br=bot+1+(rings-1)*sec
        for si in range(sec):
            f.append((tr+si,br+si,br+(si+1)%sec,tr+(si+1)%sec))
    # buds
    for bi in range(rng.randint(1,2)):
        ang=rng.uniform(0,2*math.pi); rr=rng.uniform(0.1,0.5)*scale
        bx=cx+math.cos(ang)*rr; by=cy+math.sin(ang)*rr; h=rng.uniform(0.62,1.05)*scale
        base=len(v); sides=8; prof=[(0,0.018),(0.18,0.075),(0.5,0.105),(0.78,0.075),(0.95,0.035),(1.0,0.006)]
        for k,(tt,rad) in enumerate(prof):
            z=0.02+(h-0.02)*tt
            for s in range(sides):
                a=2*math.pi*s/sides; r=rad*scale; v.append((bx+r*math.cos(a),by+r*math.sin(a),z))
        for k in range(len(prof)-1):
            for s in range(sides):
                a=base+k*sides+s; b=base+k*sides+(s+1)%sides; c=base+(k+1)*sides+(s+1)%sides; d=base+(k+1)*sides+s
                f.append((a,b,c,d))
        f.append(tuple(base+(len(prof)-1)*sides+s for s in range(sides)))
    ob=make_obj(name,v,f,col,smooth=False); ob['wm_v89']='dense_lotus_bed'; return ob
# gather existing lotus positions
pts=[]; maxidx=-1
for o in list(bpy.context.scene.objects):
    if o.name.startswith('V89_Lotus_'):
        nm=o.name; idx=int(nm.split('_')[-1]); maxidx=max(maxidx,idx)
        if len(o.data.vertices)>0:
            m=np.array(o.matrix_world,dtype=np.float32); w=np.empty(len(o.data.vertices)*3,dtype=np.float32); o.data.vertices.foreach_get('co',w); w=w.reshape(-1,3)@m[:3,:3].T+m[:3,3]
            pts.append((float(w[:,0].mean()),float(w[:,1].mean())))
print('EXIST_LOTUS',len(pts),'maxidx',maxidx)
zones=[(-27.0,-31.0,21.0,11.0,150),(25.0,-31.5,21.0,11.5,160),(-49.0,-23.0,8.0,11.0,38),(49.0,-22.0,7.0,10.0,38)]
newpts=[]; seedc=0
for zi,(cx,cy,rx,ry,target) in enumerate(zones):
    made=0; attempts=0
    rng=random.Random(20261222+zi*101)
    while made<target and attempts<target*40:
        attempts+=1
        u=rng.random(); rr=math.sqrt(u); ang=rng.uniform(0,2*math.pi)
        # ragged edge modulation
        edge=1.0+0.18*math.sin(3*ang+zi*1.7)+0.09*math.sin(5*ang+0.6)
        x=cx+rx*rr*edge*math.cos(ang); y=cy+ry*rr*edge*math.sin(ang)
        if not in_lake(x,y,1.8) or blocked(x,y): continue
        # leave a few natural open-water channels (curved bands)
        if zi in (0,1):
            chan=abs(math.sin(x*0.13+0.5*math.sin(y*0.21)+zi*1.1))
            if chan<0.16: continue
        if any((x-px)**2+(y-py)**2<1.05**2 for px,py in pts): continue
        if any((x-px)**2+(y-py)**2<1.32**2 for px,py in newpts): continue
        pts.append((x,y)); newpts.append((x,y)); made+=1
    print('ZONE',zi,'made',made,'attempts',attempts)
for k,(x,y) in enumerate(newpts):
    idx=maxidx+1+k
    sc=random.Random(31000+k).uniform(1.02,1.62)
    build_lotus('V89_Lotus_%03d'%idx,x,y,sc,41000+k,COL_P)
print('LOTUS_TOTAL',len(pts),'new',len(newpts))
# water surface ripples
wo=bpy.data.objects.get('Water_Lake')
if wo:
    me=wo.data; n=len(me.vertices); mw=wo.matrix_world; mwi=mw.inverted()
    cnt=0
    for v in me.vertices:
        p=mw@v.co
        wv=0.034*math.sin(p.x*1.55+p.y*0.85+0.4*math.sin(p.x*0.33)) + 0.022*math.sin(p.y*2.25-p.x*0.65+0.3*math.sin(p.y*0.41)) + 0.010*math.sin((p.x+p.y)*3.4)
        q=p.copy(); q.z+=wv; v.co=mwi@q; cnt+=1
    me.update()
    for pl in me.polygons: pl.use_smooth=True
    print('WATER_RIPPLE',cnt)
meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
print('V89G_TOTAL',len(meshes),sum(len(o.data.vertices) for o in meshes),sum(len(o.data.polygons) for o in meshes))
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print('V89G_SAVED')
