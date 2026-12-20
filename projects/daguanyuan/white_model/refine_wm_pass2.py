import bpy, math, random
from mathutils import Vector, Matrix
ROOT='/home/user/Doubao/chats/38454122521460994/blender-daguanyuan'; BLEND=ROOT+'/daguanyuan_wm.blend'; SRCV9=ROOT+'/daguanyuan.blend'
bpy.ops.wm.open_mainfile(filepath=BLEND); sc=bpy.context.scene; coll=sc.collection
M=lambda n: bpy.data.materials.get(n)
def newmesh(name,verts,faces,matname,smooth=False):
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.update(); me.materials.append(M(matname))
    if smooth:
        for p in me.polygons: p.use_smooth=True
    ob=bpy.data.objects.new(name,me); coll.objects.link(ob); return ob
def add_box(name,cx,cy,cz,sx,sy,sz,matname,bevel=0.0,rot_z=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(cx,cy,cz)); o=bpy.context.object; o.name=name; o.scale=(sx,sy,sz); o.rotation_euler.z=rot_z
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if matname: o.data.materials.append(M(matname))
    if bevel>0:
        md=o.modifiers.new('bv','BEVEL'); md.width=bevel; md.segments=2; md.limit_method='ANGLE'; md.angle_limit=math.radians(40); bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier=md.name)
    return o
def bbox_of(objs):
    mn=Vector((1e9,)*3); mx=Vector((-1e9,)*3)
    for o in objs:
        for v in o.bound_box:
            w=o.matrix_world@Vector(v)
            for i in range(3): mn[i]=min(mn[i],w[i]); mx[i]=max(mx[i],w[i])
    return mn,mx
# ============ 1) 厅堂前移旋转，让整座立面和台基在粉墙右侧完整露出 ============
hs=[o for o in bpy.data.objects if o.name.startswith('WmHouse2_')]
mn,mx=bbox_of(hs); c=(mn+mx)/2
Mh=Matrix.Translation(Vector((-26.4,41.1,c.z))-c) @ Matrix.Translation(c) @ Matrix.Rotation(0.30,4,'Z') @ Matrix.Translation(-c)
for o in hs: o.matrix_world=Mh @ o.matrix_world
print('house center ->',tuple(round(v,2) for v in (Mh@c)))
# ============ 2) 主亭石台基+踏跺，解决悬浮感 ============
X0,X1=-26.6,-17.8; Y0,Y1=11.1,19.3
add_box('WmPav_PlatLower',(X0+X1)/2-0.35,(Y0+Y1)/2,-0.28,X1-X0+0.7,Y1-Y0+0.7,0.72,'stone_wall',0.04)
add_box('WmPav_PlatCap',(X0+X1)/2,(Y0+Y1)/2,0.20,X1-X0,Y1-Y0,0.20,'stone_base',0.035)
# 台基压顶线脚
add_box('WmPav_PlatBand',(X0+X1)/2,(Y0+Y1)/2,0.13,X1-X0+0.16,Y1-Y0+0.16,0.07,'stone_base',0.02)
# 踏跺三级（面向镜头 +X）
for k in range(3):
    cx=X1+0.25+k*0.38; top=0.30-0.16*(k+1); hz=0.55
    add_box('WmPav_Step_%d'%k,cx,15.2,top-hz/2,0.46,3.4+0.24*k,hz,'stone_base',0.03)
# 踏跺两侧垂带石
for sy in (13.35,17.05):
    add_box('WmPav_StepRail_%s'%('L' if sy<15 else 'R'),X1+0.65,sy,0.06,1.35,0.26,0.44,'stone_wall',0.03)
# ============ 3) 粉墙上部加回纹砖雕饰带 + 壁柱顶斗拱承托 ============
XF=-28.35; X0W=-28.6; YS, YE=24.4,32.2
def band_between(name,ya,yb,zc,h=0.19):
    # 回纹单元：方回卷，细条 0.02，凸出墙面 0.03
    unit=0.24; n=max(1,int((yb-ya)/unit)); u=(yb-ya)/n; x=X0W+0.25+0.018
    V=[];F=[]
    d=0.035; w=0.020
    def bar(y0,z0,y1,z1):
        b=len(V)
        if abs(y1-y0)>abs(z1-z0):
            V.extend([(x-d,y0-w/2,z0-w/2),(x-d,y0-w/2,z0+w/2),(x-d,y1+w/2,z0+w/2),(x-d,y1+w/2,z0-w/2),(x+d,y0-w/2,z0-w/2),(x+d,y0-w/2,z0+w/2),(x+d,y1+w/2,z0+w/2),(x+d,y1+w/2,z0-w/2)])
        else:
            V.extend([(x-d,y0-w/2,z0-w/2),(x-d,y0+w/2,z0-w/2),(x-d,y0+w/2,z1+w/2),(x-d,y0-w/2,z1+w/2),(x+d,y0-w/2,z0-w/2),(x+d,y0+w/2,z0-w/2),(x+d,y0+w/2,z1+w/2),(x+d,y0-w/2,z1+w/2)])
        F.extend([(b,b+1,b+2,b+3),(b+4,b+7,b+6,b+5),(b,b+4,b+5,b+1),(b+1,b+5,b+6,b+2),(b+2,b+6,b+7,b+3),(b+3,b+7,b+4,b)])
    for i in range(n):
        a=ya+i*u; a2=a+u
        # 一个回字：外三边 + 内折
        z0=zc-h/2; z1=zc+h/2
        bar(a+0.02,z0,a2-0.02,z0)      # 下横
        bar(a+0.02,z1,a2-0.02,z1)      # 上横
        bar(a+0.02,z0,a+0.02,z1)       # 左竖
        bar(a2-0.02,z0,a2-0.02,z1)     # 右竖
        if i%2==0:
            bar(a+0.07,z0+0.05,a2-0.07,z0+0.05); bar(a+0.07,z0+0.05,a+0.07,z1-0.05); bar(a+0.07,z1-0.05,a+u*0.55,z1-0.05); bar(a+0.07,z0+0.10,a+u*0.40,z0+0.10); bar(a+u*0.40,z0+0.10,a+u*0.40,z1-0.09)
        else:
            bar(a+0.07,z1-0.05,a2-0.07,z1-0.05); bar(a2-0.07,z0+0.05,a2-0.07,z1-0.05); bar(a+0.07,z0+0.05,a2-0.07,z0+0.05); bar(a2-0.07,z0+0.09,a+u*0.42,z0+0.09); bar(a+u*0.42,z0+0.09,a+u*0.42,z1-0.06)
    newmesh(name,V,F,'stone_base',False)
band_between('WmWall_Frieze_S',24.55,25.91,3.12)
band_between('WmWall_Frieze_M',26.10,30.80,3.12)
band_between('WmWall_Frieze_N',30.99,32.07,3.12)
# 壁柱顶斗拱：三层逐级出挑
for yi in (24.42,26.0,30.9,32.18):
    for tier,(out,wd) in enumerate(((0.08,0.19),(0.18,0.25),(0.28,0.31))):
        add_box('WmWall_Dougong_%s_%d'%(str(yi).replace('.','_'),tier),X0W+0.25+out*0.5,yi,3.18+tier*0.085,out+0.10,wd,0.085,'wood_warm' if tier==1 else 'stone_base',0.012)
# ============ 4) 主镜头右下增补太湖石峰组 ============
srcA=bpy.data.objects.get('RealBK_taihu1_A'); srcC=bpy.data.objects.get('RealBK_taihu1_C'); srcB=bpy.data.objects.get('RealBK_taihu2_B')
def clone_rock(src,name,target_center_xy,scale):
    if not src: return
    bb=[src.matrix_world@Vector(v) for v in src.bound_box]; c=Vector((sum(p.x for p in bb)/8,sum(p.y for p in bb)/8,min(p.z for p in bb)))
    ob=src.copy(); coll.objects.link(ob); ob.name=name
    ob.matrix_world=Matrix.Translation((target_center_xy[0]-c.x,target_center_xy[1]-c.y,0.12)) @ Matrix.Translation(c) @ Matrix.Diagonal((scale,scale,scale*1.25,1.0)) @ Matrix.Translation(-c) @ src.matrix_world
clone_rock(srcA,'WmRock_RightPeak_A',(-26.4,34.8),1.45)
clone_rock(srcC,'WmRock_RightPeak_B',(-25.4,36.0),1.1)
clone_rock(srcB,'WmRock_RightPeak_C',(-27.6,36.3),1.25)
# ============ 5) 荷塘二次精修：减缺口、加卷边与叶缘起伏、加厚叶片、弯茎加粗 ============
for o in list(bpy.data.objects):
    if o.name.startswith(('WmLotus_Leaf_','WmLotus_Stems')): bpy.data.objects.remove(o,do_unlink=True)
with bpy.data.libraries.load(SRCV9, link=False) as (df,dt):
    dt.materials=[m for m in ['lotus_v8_deep','lotus_v8_sun','lotus_v8_old','lotus_stem'] if m in df.materials]
mats={'deep':bpy.data.materials.get('lotus_v8_deep'),'sun':bpy.data.materials.get('lotus_v8_sun'),'old':bpy.data.materials.get('lotus_v8_old')}
for k in list(mats):
    if mats[k] is None:
        for m in dt.materials:
            if m and m.name.split('.')[0]=='lotus_v8_'+k: mats[k]=m; break
stem_mat=bpy.data.materials.get('lotus_stem') or next((m for m in dt.materials if m and m.name.startswith('lotus_stem')),None)
rng=random.Random(7777); zw=-0.315; cx,cy,rx,ry=1.2,24.8,6.7,3.35
def build_leaf(name,loc,rotz,s,matname,floating):
    R=0.505*s; nθ=84; nr=18
    ph1=rng.uniform(0,6.28); ph2=rng.uniform(0,6.28); ph3=rng.uniform(0,6.28); ph4=rng.uniform(0,6.28); ph5=rng.uniform(0,6.28)
    th0=rng.uniform(0,6.28); notch=rng.uniform(0.045,0.11)
    lob1=rng.uniform(0.055,0.095); lob2=rng.uniform(0.018,0.040); nw=rng.uniform(5.2,7.2)
    cup=(rng.uniform(0.025,0.045) if floating else rng.uniform(0.10,0.24))
    ruf=(rng.uniform(0.018,0.032) if floating else rng.uniform(0.07,0.14))
    pleat=(0.0035 if floating else 0.010)
    V=[];UV=[]
    zc=(0.006 if floating else -0.026)*R
    V.append((0,0,zc)); UV.append((0.5,0.5))
    for i in range(1,nr+1):
        t=i/nr; sv=t**0.95
        for j in range(nθ):
            th=th0+notch/2+(2*math.pi-notch)*(j/(nθ-1))
            Rth=R*(1+lob1*math.sin(3*th+ph1)+lob2*math.sin(7*th+ph2)+0.018*math.sin(11*th+ph5))
            r=sv*Rth
            z=cup*R*(sv**1.7) - 0.022*R*math.exp(-(sv/0.20)**2)
            z+=ruf*R*math.sin(nw*th+ph3+1.1*sv)*(sv**2.2)
            z+=0.4*ruf*R*math.sin((nw*1.9)*th+ph5)*(sv**3.0)
            z+=pleat*R*math.cos(18*th+ph4)*(sv**0.85)*(1-0.5*sv)
            # 叶缘内卷：最后两环微微上翻
            if i>=nr-1: z+=0.02*R*math.sin(nw*th+ph3)*(sv**3)
            V.append((r*math.cos(th),r*math.sin(th),z)); UV.append((0.5+0.5*sv*math.cos(th),0.5+0.5*sv*math.sin(th)))
    F=[]
    for j in range(nθ-1): F.append((0,1+j,2+j))
    for i in range(nr-1):
        b=1+i*nθ; b2=b+nθ
        for j in range(nθ-1): F.append((b+j,b2+j,b2+j+1,b+j+1))
    me=bpy.data.meshes.new(name+'_mesh'); me.from_pydata(V,[],F); me.update()
    uv=me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        p.use_smooth=True
        for li in p.loop_indices: uv.data[li].uv=UV[me.loops[li].vertex_index]
    me.materials.append(mats[matname])
    ob=bpy.data.objects.new(name,me); coll.objects.link(ob); ob.location=loc; ob.rotation_euler=(0,0,rotz)
    # solidify edge thickness via solidify modifier (apply)
    md=ob.modifiers.new('sol','SOLIDIFY'); md.thickness=0.010 if not floating else 0.007; md.offset=0
    bpy.context.view_layer.objects.active=ob; bpy.ops.object.modifier_apply(modifier=md.name)
    if not floating:
        ob.rotation_euler.x=rng.uniform(-0.17,0.17); ob.rotation_euler.y=rng.uniform(-0.17,0.17)
        bpy.context.view_layer.update()
        bb=[ob.matrix_world@Vector(v) for v in ob.bound_box]; minz=min(p.z for p in bb)
        if minz<zw+0.03: ob.location.z+=(zw+0.03-minz)
    return ob
leaves=[]
for i in range(68):
    ang=rng.uniform(0,6.283); rr=math.sqrt(rng.random())*0.98
    x=cx+rx*rr*math.cos(ang); y=cy+ry*rr*math.sin(ang)
    kind=rng.choices(['deep','sun','old'],weights=[0.42,0.38,0.20])[0]
    floating=(rr>0.74 and rng.random()<0.8) or rng.random()<0.16
    h=0.015 if floating else 0.12+0.66*(rng.random()**1.1)
    s=0.56+0.48*rng.random()
    ob=build_leaf('WmLotus_Leaf_%02d'%i,(x,y,zw+h),rng.uniform(0,6.283),s,kind,floating); leaves.append((ob,floating))
anchors=[(o.location.x,o.location.y,o.location.z,0.019 if 'Flower' in o.name else 0.015) for o in bpy.data.objects if o.name.startswith(('WmLotus_Flower_','WmLotus_Bud_','WmLotus_Pod_'))]
# curved stems thicker
def add_tube(p0,p1,lean,r0,r1,nseg=8,nside=10):
    p0=Vector(p0); p1=Vector(p1); mid=(p0+p1)/2+Vector((lean[0],lean[1],0.0)); V=[];F=[]
    def bez(t): return (1-t)**2*p0+2*(1-t)*t*mid+t*t*p1
    for i in range(nseg+1):
        t=i/nseg; c=bez(t); tan=(bez(min(1,t+0.02))-bez(max(0,t-0.02))).normalized(); side=tan.cross(Vector((0,0,1)))
        if side.length<1e-4: side=Vector((1,0,0))
        side.normalize(); nrm=side.cross(tan).normalized(); r=r0*(1-t)+r1*t
        for k in range(nside):
            a=2*math.pi*k/nside; V.append(tuple(c+side*(r*math.cos(a))+nrm*(r*math.sin(a))))
    for i in range(nseg):
        for k in range(nside):
            k2=(k+1)%nside; F.append((i*nside+k,i*nside+k2,(i+1)*nside+k2,(i+1)*nside+k))
    return V,F
VV=[];FF=[]
def app(p0,p1,lean,r0,r1):
    v,f=add_tube(p0,p1,lean,r0,r1); b=len(VV); VV.extend(v); FF.extend([tuple(x+b for x in ff) for ff in f])
for ob,fl in leaves:
    if fl: continue
    x,y,z=ob.location; app((x+rng.uniform(-0.03,0.03),y+rng.uniform(-0.03,0.03),zw-0.02),(x,y,z+0.01),(rng.uniform(-0.18,0.18),rng.uniform(-0.18,0.18)),0.028,0.017)
for x,y,z,r in anchors:
    if z-zw<0.04: continue
    app((x+rng.uniform(-0.02,0.02),y+rng.uniform(-0.02,0.02),zw-0.02),(x,y,z+0.015),(rng.uniform(-0.12,0.12),rng.uniform(-0.12,0.12)),r*1.35,r*0.9)
me=bpy.data.meshes.new('WmLotus_StemsMesh2'); me.from_pydata(VV,[],FF); me.update()
for p in me.polygons: p.use_smooth=True
me.materials.append(stem_mat); so=bpy.data.objects.new('WmLotus_Stems',me); coll.objects.link(so)
print('lotus pass2 leaves',len(leaves),'tris approx',sum(len(o.data.polygons)*2 for o,_ in leaves),'stem faces',len(FF))
bpy.ops.wm.save_as_mainfile(filepath=BLEND, compress=True); print('WM_PASS2_DONE')
