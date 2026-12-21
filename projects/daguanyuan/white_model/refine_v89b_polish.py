import bpy, bmesh, math, random, numpy as np
from mathutils import Vector
CLAY=bpy.data.materials.get('ClayGrey')
ROOT=bpy.context.scene.collection
def col(name):
    c=bpy.data.collections.get(name)
    if c is None:
        c=bpy.data.collections.new(name); ROOT.children.link(c)
    return c
COL_G=col('V89_建筑修复'); COL_P=col('V89_水生植物')
def world_verts(o):
    me=o.data; n=len(me.vertices)
    a=np.empty(n*3,dtype=np.float32); me.vertices.foreach_get('co',a); a=a.reshape(-1,3)
    m=np.array(o.matrix_world,dtype=np.float32); return a@m[:3,:3].T+m[:3,3]
def delete_comps(o, pred):
    me=o.data; bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    mw=o.matrix_world; n=len(bm.verts); seen=[False]*n; kill=[]; tot=0; rem=0
    for i in range(n):
        if seen[i]: continue
        st=[i]; seen[i]=True; cur=[]
        while st:
            k=st.pop(); cur.append(bm.verts[k])
            for e in bm.verts[k].link_edges:
                j=e.other_vert(bm.verts[k]).index
                if not seen[j]: seen[j]=True; st.append(j)
        tot+=1
        pts=[mw@v.co for v in cur]
        mn=Vector((min(p.x for p in pts),min(p.y for p in pts),min(p.z for p in pts)))
        mx=Vector((max(p.x for p in pts),max(p.y for p in pts),max(p.z for p in pts)))
        if pred(mn,mx): kill+=cur; rem+=1
    if kill:
        bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(me); me.update()
    bm.free(); return tot,rem
# 1. gable brackets: any component poking beyond the gable wall face in mid-y gets removed
print('=== V89B BRACKET DEEP CLEAN ===')
for o in list(bpy.context.scene.objects):
    nm=o.name
    if not nm.startswith('厅堂_jiangnan_') or '_Brackets' not in nm: continue
    base=nm.split('_Brackets')[0]
    wall=bpy.data.objects.get(base+'_Walls')
    if wall is None:
        cand=[x for x in bpy.context.scene.objects if x.name.startswith(base+'_Walls')]
        wall=cand[0] if cand else None
    if wall is None: continue
    wb=world_verts(wall); wmn=wb.min(0); wmx=wb.max(0); margin=0.65
    def pred(mn,mx):
        cy=(mn.y+mx.y)/2
        in_mid=(wmn[1]+margin)<cy<(wmx[1]-margin)
        poke=(mx.x>wmx[0]+0.005) or (mn.x<wmn[0]-0.005)
        return in_mid and poke
    tot,rem=delete_comps(o,pred)
    print('BRKDEEP',nm,'comps',tot,'removed',rem)
# 2. rebuild lotus in dense beds, scalloped pleated leaves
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
# remove old sparse lotus
for o in list(bpy.context.scene.objects):
    if o.name.startswith('V89_Lotus_'): bpy.data.objects.remove(o,do_unlink=True)
groves=[(-15,-35,6.2,3.8,18),(-21,-42,4.5,1.8,8),(15,-35,6.2,3.8,18),(22,-29,4.5,2.0,8),(46,-34,4.5,3.4,10),(-44,-34,4.5,3.4,10)]
pts=[]
for cx,cy,rx,ry,n in groves:
    made=0
    for k in range(n*4):
        if made>=n: break
        u=random.Random(7000+len(pts)*17+k).random(); rr=math.sqrt(u)*1.0
        ang=2*math.pi*random.Random(8000+len(pts)*13+k).random()
        x=cx+rx*rr*math.cos(ang); y=cy+ry*rr*math.sin(ang)
        if not in_lake(x,y,2.0) or blocked(x,y): continue
        if any((x-px)**2+(y-py)**2<0.85**2 for px,py in pts): continue
        pts.append((x,y)); made+=1
for i,(x,y) in enumerate(pts):
    sc=random.Random(9100+i).uniform(0.85,1.14)
    build_lotus('V89_Lotus_%02d'%i,x,y,sc,9500+i,COL_P)
print('LOTUS_DENSE',len(pts))
# 3. stats save
meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
print('V89B_TOTAL mesh',len(meshes),'verts',sum(len(o.data.vertices) for o in meshes),'faces',sum(len(o.data.polygons) for o in meshes))
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print('V89B_SAVED')
