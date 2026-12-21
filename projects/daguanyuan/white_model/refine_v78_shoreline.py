"""v78 驳岸缓坡：补 v54 第17条“驳岸缺缓坡浅滩/卵石滩/条石收边段”。
   在 7 处自然土岸（首击 Terrain_Main、岸高 0..0.55）做 0.5m 细网格射线找水岸线；
   新塑 3 组卵石滩（34 卵石母版）与 3 组条石收边（倒角条石顺岸排布），按岸线切向/水向撒布，
   贴水线 z≈0 半浸半露；集合 ShorePlants，标签 wm_v78。经 MCP 在 GUI 内执行保存。"""
import bpy, bmesh, math, random, hashlib
from mathutils import Vector, Matrix

def make_pebbles(name, seed, mat):
    rng=random.Random(seed); verts=[]; faces=[]
    def ellipsoid(cx,cy,cz,rx,ry,rz,nu=8,nv=5):
        top=len(verts); verts.append((cx,cy,cz+rz)); rings=[]
        for iv in range(1,nv):
            ph=math.pi*iv/nv; rr=math.sin(ph); zz=math.cos(ph); ring=[]
            for iu in range(nu):
                th=2*math.pi*iu/nu
                jit=1+rng.uniform(-0.10,0.10)
                ring.append(len(verts)); verts.append((cx+rx*rr*math.cos(th)*jit, cy+ry*rr*math.sin(th)*jit, cz+rz*zz*(1+rng.uniform(-0.07,0.07))))
            rings.append(ring)
        bot=len(verts); verts.append((cx,cy,cz-rz))
        for iu in range(nu):
            faces.append((top, rings[0][iu], rings[0][(iu+1)%nu]))
            faces.append((bot, rings[-1][(iu+1)%nu], rings[-1][iu]))
        for iv in range(len(rings)-1):
            a=rings[iv]; b=rings[iv+1]
            for iu in range(nu):
                faces.append((a[iu], b[iu], b[(iu+1)%nu], a[(iu+1)%nu]))
    pos=[]
    tries=0
    while len(pos)<36 and tries<1200:
        tries+=1
        x=rng.gauss(0,0.82); x=max(-2.25,min(2.25,x))
        ylim=0.68*(1-(abs(x)/2.55)**1.5)
        y=rng.uniform(-ylim,ylim)
        big=(len(pos)<5)
        rx=(rng.uniform(0.24,0.34) if big else rng.uniform(0.085,0.20))*(1-0.30*abs(x)/2.4)
        ry=rx*rng.uniform(0.68,0.92); rz=rx*rng.uniform(0.42,0.62)
        if any((x-px)**2+(y-py)**2 < (rx+prx)*0.55 for px,py,prx in pos): continue
        pos.append((x,y,rx))
        cz=rng.uniform(-0.055,0.015)+rz*0.55
        ellipsoid(x,y,cz,rx,ry,rz)
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.update(calc_edges=True)
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.materials.append(mat); me["wm_v78"]=name
    return me

def make_edgestones(name, seed, mat):
    rng=random.Random(seed)
    bm=bmesh.new()
    nblocks=rng.choice([6,7,8])
    xcur=-2.15; ycur=rng.uniform(-0.12,0.12)
    for i in range(nblocks):
        ln=rng.uniform(0.62,0.92); wd=rng.uniform(0.28,0.34); ht=rng.uniform(0.20,0.27)
        res=bmesh.ops.create_cube(bm,size=1.0); vs=res['verts']
        bmesh.ops.scale(bm, vec=(ln,wd,ht), verts=vs)
        yaw=rng.uniform(-0.05,0.05); ycur+=rng.uniform(-0.035,0.035)
        M=Matrix.Translation((xcur+ln/2, ycur, 0.02+rng.uniform(-0.015,0.015))) @ Matrix.Rotation(yaw,4,'Z')
        bmesh.ops.transform(bm, matrix=M, verts=vs)
        es=[e for e in bm.edges if e.verts[0] in vs and e.verts[1] in vs]
        bmesh.ops.bevel(bm, geom=es, offset=min(wd,ht)*0.14, segments=1, affect='EDGES')
        xcur+=ln+rng.uniform(0.015,0.035)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.materials.append(mat); me["wm_v78"]=name
    return me

def scan_region(scene, dg, cx, cy, half=6.0, step=0.5):
    n=int(2*half/step)+1; grid={}; pts={}
    for i in range(n):
        for j in range(n):
            x=cx-half+i*step; y=cy-half+j*step
            hit,loc,nor,idx,obj,mat=scene.ray_cast(dg, Vector((x,y,4.0)), Vector((0,0,-1)))
            pts[(i,j)]=(x,y)
            if hit and obj is not None and ('Water_Lake' in obj.name or 'Water_Ripple' in obj.name) and loc.z<0.15:
                grid[(i,j)]='/'
            else:
                grid[(i,j)]='L' if (hit and obj and 'Terrain' in obj.name and -0.05<=loc.z<=0.55) else 'x'
    out={}
    for (i,j),v in grid.items():
        if v!='/': continue
        wx,wy=pts[(i,j)]
        for di,dj in ((1,0),(-1,0),(0,1),(0,-1)):
            if grid.get((i+di,j+dj))=='L':
                lx,ly=pts[(i+di,j+dj)]; mx=(wx+lx)/2; my=(wy+ly)/2
                d=(wx-lx, wy-ly); dn=math.hypot(*d); d=(d[0]/dn,d[1]/dn)
                key=(round(mx/0.35), round(my/0.35))
                if key not in out: out[key]=[0.0,0.0,0.0,0.0,0]
                rec=out[key]; rec[0]+=mx; rec[1]+=my; rec[2]+=d[0]; rec[3]+=d[1]; rec[4]+=1
    res=[]
    for k,(sx,sy,dx,dy,n) in out.items():
        dn=math.hypot(dx,dy)
        if dn>1e-6: res.append((sx/n, sy/n, dx/dn, dy/dn))
    return res

REGIONS=[(-6,-14),(6,-14),(-28,-24),(40,-32),(-36,-30),(-50,-42),(-44,-36),(52,-44)]

def run():
    clay=bpy.data.materials.get('ClayGrey') or bpy.data.meshes['WLv76_TallCup'].materials[0]
    scene=bpy.context.scene; dg=bpy.context.evaluated_depsgraph_get()
    cand=[]
    for (cx,cy) in REGIONS:
        pts=scan_region(scene,dg,cx,cy,6.0,0.5)
        print("V78_SCAN", (cx,cy), len(pts))
        cand+=pts
    # greedy anchor selection 4.2m spacing
    anchors=[]
    for p in sorted(cand, key=lambda q:(round(q[1],1), round(q[0],1))):
        if all((p[0]-a[0])**2+(p[1]-a[1])**2 > 4.2**2 for a in anchors):
            # local tangent via PCA of boundary pts within 2.5m; water direction avg
            near=[q for q in cand if (q[0]-p[0])**2+(q[1]-p[1])**2 < 2.5**2]
            mx=sum(q[0] for q in near)/len(near); my=sum(q[1] for q in near)/len(near)
            sxx=sum((q[0]-mx)**2 for q in near); syy=sum((q[1]-my)**2 for q in near); sxy=sum((q[0]-mx)*(q[1]-my) for q in near)
            ang=0.5*math.atan2(2*sxy, sxx-syy)
            tx,ty=math.cos(ang), math.sin(ang)
            wx=sum(q[2] for q in near); wy=sum(q[3] for q in near); wn=math.hypot(wx,wy); wx,wy=(wx/wn,wy/wn) if wn>1e-6 else (0,0)
            anchors.append((p[0],p[1],tx,ty,wx,wy))
    print("V78_ANCHORS", len(anchors), [(round(a[0],1),round(a[1],1)) for a in anchors])
    shoal=[make_pebbles(n,7800+i*31,clay) for i,n in enumerate(['WM78_PebbleShoal_A','WM78_PebbleShoal_B','WM78_PebbleShoal_C'])]
    edge=[make_edgestones(n,7850+i*37,clay) for i,n in enumerate(['WM78_EdgeStone_A','WM78_EdgeStone_B','WM78_EdgeStone_C'])]
    print("V78_MASTERS", [(m.name,len(m.vertices),len(m.polygons)) for m in shoal+edge])
    coll=bpy.data.collections.get('ShorePlants')
    if coll is None:
        coll=bpy.data.collections.new('ShorePlants'); scene.collection.children.link(coll)
    ns=ne=0
    for idx,a in enumerate(anchors):
        x,y,tx,ty,wx,wy=a
        is_edge=(idx%3==2)
        if is_edge:
            me=edge[idx%3]; ox=x-wx*0.06; oy=y-wy*0.06
            ob=bpy.data.objects.new(f"WLv78_EdgeStone_{idx:02d}", me); ob.location=(ox,oy,0.0)
            ob.rotation_euler=(0,0,math.atan2(ty,tx)+ (math.pi/2 if abs(ty)<abs(tx) else 0)) if False else (0,0,math.atan2(ty,tx))
            ob["wm_v78"]='EdgeStone'; ne+=1
        else:
            me=shoal[idx%3]; ox=x+wx*0.32; oy=y+wy*0.32
            ob=bpy.data.objects.new(f"WLv78_PebbleShoal_{idx:02d}", me); ob.location=(ox,oy,0.0)
            ob.rotation_euler=(0,0,math.atan2(ty,tx))
            sc=0.88+0.27*((idx*7)%5)/4.0; ob.scale=(sc,sc,sc)
            ob["wm_v78"]='PebbleShoal'; ns+=1
        coll.objects.link(ob)
    bpy.context.view_layer.update()
    print("V78_DONE shoals", ns, "edges", ne, "total", ns+ne)
    bpy.ops.wm.save_mainfile(); print("V78_SAVED")

run()
