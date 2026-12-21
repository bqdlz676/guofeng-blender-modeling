"""v76 挺水荷叶群：补 v54 第20条——原有荷叶/睡莲全贴水（z0.01..0.30），无 0.3..1.0m 挺水立叶。
   新塑 3 尊挺水荷叶母版（弯曲荷梗+盾状叶盘+波状卷缘+12 放射脉），沿 10 处既有荷塘簇布植 53 株，
   纯几何 ClayGrey，挂在对应既有荷塘集合，标签 wm_v76。经 MCP 在 GUI 会话内执行保存。"""
import bpy, bmesh, math, random
from mathutils import Vector

def make_leaf_mesh(name, h, R, tilt_deg, lean, phase, mat):
    """盾状荷叶：叶心凹（0.03R），叶缘上卷 0.16R*r^2，6 瓣波缘 0.05R*r^3，12 放射脉；厚 0.012；弯曲梗。"""
    verts=[]; faces=[]
    nA=28; nR=9
    tilt=math.radians(tilt_deg); ct=math.cos(tilt); st=math.sin(tilt)
    def blade_pt(x,y,z,thick=0.0):
        z=z-thick
        # tilt about Y, then place at stem tip
        xx=x*ct+z*st; zz=-x*st+z*ct
        return (lean+xx, y, h+zz)
    zc=-0.03*R
    # top center + rings
    top=[]; bot=[]
    top.append(len(verts)); verts.append(blade_pt(0,0,zc))
    bot.append(len(verts)); verts.append(blade_pt(0,0,zc,0.012))
    ring_t=[]; ring_b=[]
    for i in range(1,nR+1):
        rr=(i/nR)**0.88
        rt=[]; rb=[]
        for j in range(nA):
            th=2*math.pi*j/nA
            r=rr*R; x=r*math.cos(th); y=r*math.sin(th)
            z=zc + 0.16*R*rr**2 + 0.05*R*rr**3*math.sin(6*th+phase) + 0.010*R*rr*math.cos(12*th)
            rt.append(len(verts)); verts.append(blade_pt(x,y,z))
            rb.append(len(verts)); verts.append(blade_pt(x,y,z,0.012))
        ring_t.append(rt); ring_b.append(rb)
    # top faces CCW from +Z
    for j in range(nA):
        faces.append((top[0], ring_t[0][j], ring_t[0][(j+1)%nA]))
    for i in range(nR-1):
        a=ring_t[i]; b=ring_t[i+1]
        for j in range(nA):
            faces.append((a[j], b[j], b[(j+1)%nA], a[(j+1)%nA]))
    # bottom faces reversed
    for j in range(nA):
        faces.append((bot[0], ring_b[0][(j+1)%nA], ring_b[0][j]))
    for i in range(nR-1):
        a=ring_b[i]; b=ring_b[i+1]
        for j in range(nA):
            faces.append((a[j], a[(j+1)%nA], b[(j+1)%nA], b[j]))
    # rim thickness
    a=ring_t[-1]; b=ring_b[-1]
    for j in range(nA):
        faces.append((a[j], a[(j+1)%nA], b[(j+1)%nA], b[j]))
    # 弯曲荷梗（6 边管，底 z=-0.20，顶至叶心下方 h-0.025）
    ns=6; nseg=8; r0=0.015; r1=0.009; zbase=-0.20; ztop=h-0.025
    stem=[]; cidx=[]
    for i in range(nseg+1):
        t=i/nseg
        cx=lean*(t**1.7); cy=0.0
        cz=zbase+(ztop-zbase)*t
        rad=r0+(r1-r0)*t
        ring=[]
        for j in range(ns):
            th=2*math.pi*j/ns
            ring.append(len(verts)); verts.append((cx+rad*math.cos(th), cy+rad*math.sin(th), cz))
        stem.append(ring)
    cb=len(verts); verts.append((0,0,zbase)); ctop=len(verts); verts.append((lean,0,ztop))
    for j in range(ns):
        faces.append((cb, stem[0][(j+1)%ns], stem[0][j]))
        faces.append((ctop, stem[-1][j], stem[-1][(j+1)%ns]))
    for i in range(nseg):
        a=stem[i]; b=stem[i+1]
        for j in range(ns):
            faces.append((a[j], a[(j+1)%ns], b[(j+1)%ns], b[j]))
    me=bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update(calc_edges=True)
    bm=bmesh.new(); bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    me.polygons.foreach_set('use_smooth', [True]*len(me.polygons))
    me.materials.append(mat)
    me["wm_v76"] = name
    return me

SPECS=[
    ("WLv76_TallCup",   0.94, 0.36, 16.0, 0.05, 0.4),
    ("WLv76_Leaning",   0.70, 0.42, 40.0, 0.09, 1.7),
    ("WLv76_TallLean",  1.08, 0.31, 24.0, 0.15, 2.9),
]
PLAN={'AJ':4,'CY':4,'DC':5,'LX':3,'OXv2':12,'QF':3,'QFv2':4,'QFS':5,'XY':7,'ZL':6}
PREF_ORDER=['OXv2','QFv2','AJ','CY','DC','LX','QF','QFS','XY','ZL']

def wbox(o):
    pts=[o.matrix_world @ Vector(c) for c in o.bound_box]
    return (min(p.x for p in pts),max(p.x for p in pts),min(p.y for p in pts),max(p.y for p in pts),min(p.z for p in pts),max(p.z for p in pts))

def run():
    clay=bpy.data.materials.get('ClayGrey') or bpy.data.meshes['MASTER_water_lily_pad'].materials[0]
    masters=[make_leaf_mesh(n,h,R,t,ln,ph,clay) for (n,h,R,t,ln,ph) in SPECS]
    clusters={p:[] for p in PLAN}
    colls={}
    for o in bpy.data.objects:
        if o.type!='MESH': continue
        pref=None
        for p in PREF_ORDER:
            if o.name.startswith(p+'_'): pref=p; break
        if pref is None or pref=='QF' and o.name.startswith('QFv2'): continue
        if not any(k in o.name for k in ('Lotus','Pad','WaterLily')): continue
        if any(k in o.name for k in ('LampBase','Finial','LotusLamp','LotusLights')): continue
        b=wbox(o)
        if b[5]-b[4] > 1.3 or b[4] > 0.8: continue
        clusters[pref].append(((b[0]+b[1])/2,(b[2]+b[3])/2))
        colls.setdefault(pref, o.users_collection[0])
    total=0; log=[]
    for pref,nnew in PLAN.items():
        pts=clusters.get(pref,[])
        if not pts: print("V76_SKIP", pref, "no anchors"); continue
        rnd=random.Random(7600+sum(ord(c) for c in pref))
        xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
        xmin,xmax=min(xs)-0.6,max(xs)+0.6; ymin,ymax=min(ys)-0.6,max(ys)+0.6
        placed=[]
        tries=0
        while len(placed)<nnew and tries<400:
            tries+=1
            ax,ay=rnd.choice(pts)
            ang=rnd.uniform(0,2*math.pi); rad=rnd.uniform(0.6,1.9)
            x=ax+rad*math.cos(ang); y=ay+rad*math.sin(ang)
            if not (xmin<=x<=xmax and ymin<=y<=ymax): continue
            if any((x-px)**2+(y-py)**2 < 0.55**2 for px,py in placed): continue
            if any((x-px)**2+(y-py)**2 < 0.22**2 for px,py in pts): continue
            placed.append((x,y))
        for i,(x,y) in enumerate(placed):
            mi=rnd.randrange(len(SPECS))
            ob=bpy.data.objects.new(f"WLv76_{pref}_{i:02d}", masters[mi])
            ob.location=(x,y,0.0)
            ob.rotation_euler=(0,0,rnd.uniform(0,2*math.pi))
            s=rnd.uniform(0.82,1.18)
            ob.scale=(s,s,rnd.uniform(0.88,1.15))
            ob["wm_v76"]='EmergentLotus'
            colls[pref].objects.link(ob)
            total+=1
        log.append((pref,len(pts),len(placed)))
    bpy.context.view_layer.update()
    print("V76_DONE total", total, "clusters", log)
    print("V76_MASTERS", [(m.name,len(m.vertices),len(m.polygons)) for m in masters])
    print("V76_COLLS", {k:v.name for k,v in colls.items()})
    bpy.ops.wm.save_mainfile()
    print("V76_SAVED")

run()
