"""大观园白模细部：配殿山墙博风板/悬鱼/砖雕圆光，以及前景阔叶枝簇补密。
所有几何均为真实建模（无贴片假透明），灰模与渲染色材质在 Mitsuba 中统一为灰泥材质。"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, Quaternion

# ---------------- gable details ----------------
PROF=[(0.40,6.25),(0.50,6.37),(1.00,6.68),(1.50,6.99),(2.00,7.32),(2.50,7.50),(3.00,7.67),
      (3.50,8.06),(4.00,8.47),(4.50,8.89),(5.00,9.33),(5.40,9.33),(5.90,8.89),(6.50,8.47),
      (7.00,8.06),(7.50,7.67),(8.00,7.32),(8.50,6.99),(9.00,6.68),(9.50,6.37),(10.00,6.25)]
def prof_z(y):
    if y<=PROF[0][0]: return PROF[0][1]
    if y>=PROF[-1][0]: return PROF[-1][1]
    for k in range(len(PROF)-1):
        y0,z0=PROF[k]; y1,z1=PROF[k+1]
        if y0<=y<=y1:
            t=(y-y0)/(y1-y0); return z0+(z1-z0)*t
    return PROF[-1][1]

def _add_cone_x(bm,r1,r2,h,xc,y,z,segs=24):
    tmp=bmesh.new(); bmesh.ops.create_cone(tmp,cap_ends=True,cap_tris=False,segments=segs,radius1=r1,radius2=r2,depth=h)
    bmesh.ops.rotate(tmp,cent=(0,0,0),matrix=Matrix.Rotation(math.pi/2,3,'Y'),verts=tmp.verts)
    bmesh.ops.translate(tmp,vec=(xc,y,z),verts=tmp.verts)
    me=bpy.data.meshes.new('tmp'); tmp.to_mesh(me); tmp.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)

def _mesh_obj(bm,name,col,clay,smooth=False):
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons: p.use_smooth=True
    me.materials.append(clay)
    ob=bpy.data.objects.new(name,me); col.objects.link(ob); return ob

def _gable_one(col,clay,name,face_x,side,y0,y1,zoff,apex):
    yc=0.5*(y0+y1)
    # --- 博风板：沿山墙屋面曲线外挑的厚木板，两条坡边连续扫掠 ---
    ns=96; ys=[y0+(y1-y0)*i/ns for i in range(ns+1)]
    xs=[face_x+side*0.0, face_x+side*0.18]
    bm=bmesh.new(); rings=[]
    for y in ys:
        top=prof_z(y)+zoff+0.27; bot=top-0.36
        ring=[bm.verts.new((xs[0],y,top)),bm.verts.new((xs[1],y,top)),bm.verts.new((xs[1],y,bot)),bm.verts.new((xs[0],y,bot))]
        rings.append(ring)
    for i in range(ns):
        a=rings[i]; b=rings[i+1]
        for k in range(4):
            bm.faces.new((a[k],a[(k+1)%4],b[(k+1)%4],b[k]))
    bm.faces.new(tuple(reversed(rings[0]))); bm.faces.new(tuple(rings[-1]))
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    # 博风板下沿加一道细线脚
    for i in range(0,ns,1):
        pass
    _mesh_obj(bm,f'{name}_Bargeboard',col,clay,False)
    # --- 山花砖雕圆光：同心圆凸雕 + 八瓣云头 + 四角如意 ---
    zc=apex-1.86
    bm=bmesh.new()
    for rad,h,extra in [(0.66,0.035,0.0),(0.54,0.070,0.02),(0.24,0.115,0.03),(0.11,0.155,0.035)]:
        xc=face_x+side*(extra+h*0.5)
        _add_cone_x(bm,rad,rad,h,xc,yc,zc,segs=28)
    for k in range(8):
        ang=k*math.pi/4; py=yc+0.72*math.cos(ang); pz=zc+0.72*math.sin(ang)
        _add_cone_x(bm,0.085,0.062,0.060,face_x+side*0.045,py,pz,segs=14)
    for (dy,dz,r) in [(-1.55,-0.42,0.16),(1.55,-0.42,0.16),(-1.18,-0.88,0.115),(1.18,-0.88,0.115),
                      (-2.05,0.05,0.10),(2.05,0.05,0.10)]:
        _add_cone_x(bm,0.20,0.20,0.030,face_x+side*0.025,yc+dy,zc+dz,segs=18)
        _add_cone_x(bm,r,r,0.062,face_x+side*0.045,yc+dy,zc+dz,segs=16)
    for p in bm.faces: p.smooth=False
    _mesh_obj(bm,f'{name}_GableMedallion',col,clay,False)
    # --- 悬鱼：山尖垂挂的透雕鱼形木饰 ---
    ztop=apex+zoff+0.02
    half=[(0.0,0.02),(0.055,0.10),(0.16,0.19),(0.235,0.36),(0.225,0.55),(0.145,0.72),
          (0.085,0.86),(0.11,1.00),(0.06,1.12),(0.0,1.30)]
    poly=[(yc+dy, ztop-dz) for dy,dz in half]+[(yc-dy, ztop-dz) for dy,dz in reversed(half[1:-1])]
    xin=face_x+side*0.0; xout=face_x+side*0.17
    bm=bmesh.new()
    front=[bm.verts.new((xout,y,z)) for y,z in poly]; back=[bm.verts.new((xin,y,z)) for y,z in poly]
    bm.faces.new(front); bm.faces.new(tuple(reversed(back)))
    n=len(poly)
    for i in range(n):
        j=(i+1)%n; bm.faces.new((front[i],back[i],back[j],front[j]))
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    _mesh_obj(bm,f'{name}_HangingFish',col,clay,False)
    # 悬鱼面心浮雕泡钉与双云卷
    bm=bmesh.new()
    for (dz,r,h) in [(0.42,0.075,0.035),(0.74,0.050,0.030),(0.97,0.060,0.030)]:
        _add_cone_x(bm,r,r,h,face_x+side*(0.17+h*0.4),yc,ztop-dz,segs=18)
    for sgn in (-1,1):
        _add_cone_x(bm,0.045,0.035,0.035,face_x+side*0.19,yc+sgn*0.105,ztop-0.86,segs=14)
    _mesh_obj(bm,f'{name}_HangingFishBoss',col,clay,False)

def build_gable_details(col,clay):
    _gable_one(col,clay,'Gable_L',-15.13,1.0,0.25,10.15,0.0,9.33)
    _gable_one(col,clay,'Gable_R',14.44,-1.0,0.05,10.35,0.15,9.48)
    _gable_one(col,clay,'Gable_L_Outer',-25.87,-1.0,0.25,10.15,0.0,9.33)
    _gable_one(col,clay,'Gable_R_Outer',26.56,1.0,0.05,10.35,0.15,9.48)

# ---------------- broadleaf boughs ----------------
def _leaf_mesh(name,W,curl,twist,serr_amp,smooth=True):
    ns=12; nx=4
    verts=[]; faces=[]
    for i in range(ns+1):
        s=i/ns
        hw=0.5*W*(math.sin(math.pi*max(0.0,min(1.0,s)))**0.68)
        hw*=1.0+serr_amp*math.sin(s*math.pi*11.0)
        hw=max(hw,0.012)
        for j in range(nx+1):
            u=-1.0+2.0*j/nx
            x=u*hw
            z=0.24*abs(x)+curl*math.sin(math.pi*s)+twist*x*(s-0.5)-0.10*W*(s-0.5)**2
            y=s*1.0
            verts.append((x,y,z))
    for i in range(ns):
        for j in range(nx):
            a=i*(nx+1)+j; b=a+1; c=a+(nx+1)+1; d=a+(nx+1)
            faces.append((a,b,c,d))
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.update()
    if smooth:
        for p in me.polygons: p.use_smooth=True
    return me

def _bez(p0,p1,p2,t):
    u=1-t
    return p0*(u*u)+p1*(2*u*t)+p2*(t*t)
def _bezt(p0,p1,p2,t):
    u=1-t
    return (p1-p0)*(2*u)+(p2-p1)*(2*t)

def _add_cone_between(bm,a,b,r1,r2,segs=6):
    d=b-a; L=d.length
    if L<1e-5: return
    tmp=bmesh.new(); bmesh.ops.create_cone(tmp,cap_ends=True,cap_tris=False,segments=segs,radius1=r1,radius2=r2,depth=L)
    q=d.normalized().to_track_quat('Z','Y')
    mat=Matrix.Translation((a+b)*0.5)@q.to_matrix().to_4x4()
    bmesh.ops.transform(tmp,matrix=mat,verts=tmp.verts)
    me=bpy.data.meshes.new('tmp'); tmp.to_mesh(me); tmp.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)

def build_bough_canopy(col_tree,col_detail,clay):
    leaf_meshes=[_leaf_mesh('Tpl_LeafBroad',0.60,0.13,0.26,0.07),_leaf_mesh('Tpl_LeafSlender',0.42,0.10,0.34,0.055),_leaf_mesh('Tpl_LeafMid',0.52,0.17,-0.21,0.065),_leaf_mesh('Tpl_LeafLobed',0.68,0.19,0.40,0.115),_leaf_mesh('Tpl_LeafCurl',0.48,0.27,-0.44,0.085)]
    for m in leaf_meshes: m.materials.append(clay); m.use_fake_user=True
    # (anchor, target, bend, leaf_count, seed)
    boughs=[
      (Vector((-19.0,-22.0,11.0)),Vector((-8.4,-18.4,10.2)),2.2,30,1),
      (Vector((-19.5,-22.0,12.8)),Vector((-4.6,-17.2,12.6)),2.6,32,2),
      (Vector((-18.0,-20.0,8.6)),Vector((-9.0,-17.4,7.6)),1.8,24,3),
      (Vector((-21.0,-19.0,10.0)),Vector((-12.0,-17.2,13.8)),2.4,28,4),
      (Vector((-17.0,-18.0,13.5)),Vector((-5.8,-15.8,15.2)),2.0,30,5),
      (Vector((-19.0,-22.0,9.0)),Vector((-7.6,-20.6,10.3)),1.5,26,6),
      (Vector((19.5,-22.5,11.0)),Vector((8.8,-18.6,10.2)),2.2,30,7),
      (Vector((20.0,-22.5,12.8)),Vector((5.0,-17.4,12.6)),2.6,32,8),
      (Vector((18.5,-20.0,8.6)),Vector((9.8,-17.6,7.6)),1.8,24,9),
      (Vector((21.5,-19.0,10.0)),Vector((12.4,-17.4,13.8)),2.4,28,10),
      (Vector((17.5,-18.0,13.5)),Vector((6.2,-16.0,15.2)),2.0,30,11),
      (Vector((19.5,-22.5,9.0)),Vector((8.0,-20.8,10.3)),1.5,26,12),
      (Vector((-19.5,-22.0,13.5)),Vector((-2.5,-16.5,14.0)),1.5,34,13),
      (Vector((20.0,-22.5,13.5)),Vector((3.5,-16.8,14.0)),1.5,34,14),
      (Vector((-19.5,-22.0,13.5)),Vector((-0.8,-16.2,15.4)),1.6,36,15),
      (Vector((20.0,-22.5,13.5)),Vector((0.8,-16.2,15.4)),1.6,36,16),
      (Vector((-18.5,-21.0,12.8)),Vector((-4.0,-16.0,15.0)),1.5,32,17),
      (Vector((18.5,-21.0,12.8)),Vector((4.0,-16.0,15.0)),1.5,32,18),
      # 向参考图靠拢：近机位顶部树冠压顶，10 根大叶主枝从两侧横跨画面上缘
      (Vector((-19.0,-22.0,12.4)),Vector((-1.0,-13.8,15.8)),1.8,62,19),
      (Vector((19.5,-22.5,12.4)),Vector((1.0,-13.8,15.8)),1.8,62,20),
      (Vector((-18.5,-21.0,11.0)),Vector((-3.6,-13.5,14.4)),1.6,58,21),
      (Vector((19.0,-21.0,11.0)),Vector((3.6,-13.5,14.4)),1.6,58,22),
      (Vector((-18.0,-20.5,14.0)),Vector((-5.0,-14.2,16.4)),1.4,56,23),
      (Vector((18.5,-20.5,14.0)),Vector((5.0,-14.2,16.4)),1.4,56,24),
      (Vector((-18.8,-22.0,10.2)),Vector((-6.8,-11.8,13.2)),1.2,52,25),
      (Vector((19.3,-22.5,10.2)),Vector((6.8,-11.8,13.2)),1.2,52,26),
      (Vector((-17.0,-19.0,13.2)),Vector((-0.5,-12.6,14.6)),1.2,58,27),
      (Vector((17.5,-19.0,13.2)),Vector((0.5,-12.6,14.6)),1.2,58,28),
      # 中景遮挡枝：从左右大树树冠伸到配殿屋顶上方与立面前，补植物压建筑轮廓
      (Vector((-25.0,-11.0,10.5)),Vector((-12.8,-5.0,11.8)),1.6,60,29),
      (Vector((25.0,-11.0,10.5)),Vector((12.8,-5.0,11.8)),1.6,60,30),
      (Vector((-24.0,-12.0,12.5)),Vector((-14.6,-6.2,13.8)),1.5,54,31),
      (Vector((24.0,-12.0,12.5)),Vector((14.6,-6.2,13.8)),1.5,54,32),
      (Vector((-27.0,-10.0,8.5)),Vector((-14.8,-4.0,9.0)),1.4,48,33),
      (Vector((27.0,-10.0,8.5)),Vector((14.8,-4.0,9.0)),1.4,48,34),
    ]
    total_leaves=0
    for bi,(p0,p2,bend,nleaf,seed) in enumerate(boughs):
        if nleaf >= 52: nleaf += 14
        rng=random.Random(100+seed)
        p1=(p0+p2)*0.5+Vector((0,-0.4,bend))
        bm=bmesh.new()
        # main bough in 16 tapering segments
        NS=16; prev=p0; radii=[]
        for i in range(1,NS+1):
            t=i/NS; p=_bez(p0,p1,p2,t); r=0.085*(1-t)**1.1+0.018
            _add_cone_between(bm,prev,p,radii[-1] if radii else 0.095,r,segs=7); radii.append(r); prev=p
        # 树皮：沿主枝随机缠绕纵向树皮棱与节疤，打散光滑圆锥的塑料感
        for bi_k in range(22):
            t0=rng.uniform(0.06,0.88); t1=min(0.97,t0+rng.uniform(0.045,0.09))
            a=rng.uniform(0,6.283); qa=_bez(p0,p1,p2,t0); qb=_bez(p0,p1,p2,t1)
            ra=0.085*(1-t0)**1.1+0.018; rb=0.085*(1-t1)**1.1+0.018
            na=Vector((math.cos(a),math.sin(a),0.25*math.sin(a*2.1))).normalized()
            _add_cone_between(bm,qa+na*ra*0.96,qb+na*rb*0.96,rng.uniform(0.026,0.040),rng.uniform(0.014,0.024),segs=5)
        for bi_k in range(3):
            tk=rng.uniform(0.25,0.8); qk=_bez(p0,p1,p2,tk); rk=0.085*(1-tk)**1.1+0.018
            ak=rng.uniform(0,6.283); nk=Vector((math.cos(ak),math.sin(ak),0.25))
            _add_cone_between(bm,qk+nk*rk*0.8,qk+nk*(rk+0.085),0.060,0.012,segs=6)
        nleaf=int(round(nleaf*1.34))
        # twigs & leaf placements
        placements=[]
        for tw in range(5):
            t0=[0.34,0.48,0.62,0.76,0.88][tw]
            base=_bez(p0,p1,p2,t0); tan=_bezt(p0,p1,p2,t0).normalized()
            sidev=Vector((rng.uniform(-1,1),rng.uniform(-1,1),rng.uniform(-0.6,1.1))).normalized()
            tw_len=rng.uniform(1.3,2.05)
            end=base+(sidev*0.78+tan*0.6).normalized()*tw_len
            mid=(base+end)*0.5+Vector((rng.uniform(-.3,.3),rng.uniform(-.2,.2),rng.uniform(-.45,.25)))
            # twig geometry
            nseg=6; pr=base
            for k in range(1,nseg+1):
                tk=k/nseg; pk=_bez(base,mid,end,tk)
                _add_cone_between(bm,pr,pk,0.030*(1-tk)+0.007,0.028*(1-tk)+0.005,segs=5); pr=pk
            for k in range(nleaf//5+1):
                tk=0.22+0.80*(k/max(1,(nleaf//5)))
                pos=_bez(base,mid,end,tk)
                placements.append((pos,(_bezt(base,mid,end,tk).normalized()+Vector((rng.uniform(-.9,.9),rng.uniform(-.9,.9),rng.uniform(-.8,.8)))).normalized()))
        # leaves along main stem
        for k in range(max(6,nleaf-len(placements))):
            tk=0.28+0.72*rng.random(); pos=_bez(p0,p1,p2,tk)
            d=(_bezt(p0,p1,p2,tk).normalized()+Vector((rng.uniform(-1,1),rng.uniform(-1,1),rng.uniform(-.9,.9)))).normalized()
            placements.append((pos,d))
        # 枝梢顶芽叶簇：把主枝末端的秃尖盖住
        for k in range(6):
            ang=rng.uniform(0,6.283); rr=rng.uniform(0.15,0.55)
            pos=p2+Vector((math.cos(ang)*rr,math.sin(ang)*rr,rng.uniform(-0.35,0.45)))
            d=(Vector((math.cos(ang),math.sin(ang),rng.uniform(-0.3,0.5)))).normalized()
            placements.append((pos,d))
        _mesh_obj(bm,f'BoughWood_{bi:02d}',col_tree,clay,True)
        for li,(pos,d) in enumerate(placements):
            lm=leaf_meshes[rng.randrange(0,len(leaf_meshes))]
            sc=rng.uniform(0.68,1.18)
            q=d.to_track_quat('Y','Z')
            q=q@Quaternion((0,1,0),rng.uniform(-1.15,1.15))
            ob=bpy.data.objects.new(f'BoughLeaf_{bi:02d}_{li:02d}',lm)
            ob.location=pos - d*0.03
            ob.rotation_mode='QUATERNION'; ob.rotation_quaternion=q
            ob.scale=(sc,sc,sc)
            col_detail.objects.link(ob); total_leaves+=1
    print('BOUGH_LEAVES',total_leaves,'boughs',len(boughs))