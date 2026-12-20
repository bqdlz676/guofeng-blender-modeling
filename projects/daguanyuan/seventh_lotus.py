# -*- coding: utf-8 -*-
"""第七轮荷塘 v2：删除扁平睡莲，重建写实荷花群——带 V 缺口/波缘/卷边/凹心的 64×12 高细分荷叶 + 叶脉贴图 +
迎光朝向镜头 + 长茎挺水 + 真实扫描白粉荷花花头（Poly Haven lotus_flower）+ 少量浮叶。三簇：左侧主丛、船后中右、
右下近景压角；按 Cam_Lake 44mm 投影布置，避开画舫与主亭。"""
import bpy, os, math, random
from mathutils import Vector, Quaternion
ROOT = os.path.dirname(os.path.abspath(__file__)); PROC = os.path.join(ROOT, 'assets_proc'); coll = bpy.context.scene.collection
rng = random.Random(20261220)
WZ = -0.340
# Cam_Lake: loc(25.2,10,1.383), target(15.59,12.75,1.72), 44mm/36mm
F = Vector((15.591-25.2, 12.749-10.0)); F.normalize()
R = Vector((0.2752, 0.9612, 0)); R.normalize()
ASPECT = 16/9.0; HALF_X = 18.0/44.0; HALF_Y = HALF_X/ASPECT
TARGET = Vector((15.591, 12.749, 1.722)); CAM = Vector((25.2, 10.0, 1.383))
def screen_to_ground(sx, sy, z=WZ):
    # 像素比例 sx∈[0,1] 左→右, sy∈[0,1] 上→下，交于水面 z=WZ
    dx = (sx-0.5)*2*HALF_X; dy = (0.5-sy)*2*HALF_Y
    # 相机基线方向：用 look_at 旋转，近似取水平朝向 F + 俯角
    v = (TARGET-CAM).normalized()
    r = v.cross(Vector((0,0,1))).normalized() * -1.0
    # 直接构建相机正交基
    fwd = (TARGET-CAM).normalized(); right = fwd.cross(Vector((0,0,1))).normalized(); up = right.cross(fwd).normalized()
    d = fwd + right*dx*2 + up*dy*2  # 注意 fov_axis=x, HALF_X 已是 tan(hfov/2)
    if d.z >= -1e-4: return None
    t = (z - CAM.z)/d.z
    p = CAM + d*t
    return p.x, p.y
def screen_pt(sx, dep, z=WZ):
    """按水平距离 dep（沿视线水平投影）定位，便于控制景深层次。"""
    p0 = screen_to_ground(sx, 0.5, WZ)
    # 用中轴方向近似
    import math
    return None
# 为稳妥沿用已验证的带俯角投影公式：世界地面上取水平前向 F 与 right R，垂直小角度近似（44mm 俯角约2.6°，误差很小）
def gpos(sx, dep):
    lat = (sx-0.5)*2*HALF_X*dep
    return 25.2 + F.x*dep + R.x*lat, 10.0 + F.y*dep + R.y*lat

def get_mat(name):
    m = bpy.data.materials.get(name)
    if m is None: m = bpy.data.materials.new(name)
    return m
for o in list(bpy.data.objects):
    if o.name.startswith(('RealLilyPad_', 'RealLilyFlower_', 'RealWhitePad_', 'RealWhiteLotus_', 'RealLotusV7_')):
        bpy.data.objects.remove(o, do_unlink=True)

def leaf_template(name, mat):
    S, RINGS = 64, 12
    verts = [(0.0, 0.0, -0.058)]
    def warp(th):
        d = abs(math.atan2(math.sin(th), math.cos(th)))
        notch = math.exp(-((d/0.105)**2)); gap = 1.0 - 0.88*notch
        return gap*(1.0 + 0.060*math.sin(3*th+1.1) + 0.032*math.sin(7*th+0.3))
    for i in range(1, RINGS+1):
        u = i/RINGS
        for k in range(S):
            th = 2*math.pi*k/S; rho = u*warp(th)*0.5
            z = -0.085*(u**1.25) + 0.155*(u**2.7) + 0.082*math.sin(4*th+0.6)*(u**2.2) + 0.036*math.sin(9*th)*(u**3) - 0.040*math.cos(2*th+0.4)*(u**3)
            verts.append((rho*math.cos(th), rho*math.sin(th), z + 0.006*math.sin(13*th)*u))
    faces = [(0, 1+k, 1+(k+1) % S) for k in range(S)]
    for i in range(1, RINGS):
        a0 = 1+(i-1)*S; b0 = 1+i*S
        for k in range(S):
            k2 = (k+1) % S; faces.append((a0+k, b0+k, b0+k2, a0+k2))
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    me.materials.append(get_mat(mat))
    uv = me.uv_layers.new(name='UVMap')
    for poly in me.polygons:
        for li in poly.loop_indices:
            vi = me.loops[li].vertex_index; v = verts[vi]
            uv.data[li].uv = (0.5 + v[0]*0.86, 0.5 + v[1]*0.86)
        poly.use_smooth = True
    return me
leaf_mesh = {k: leaf_template('LotusV7Leaf_'+k, 'lotus_v7_'+k) for k in ('deep','sun','old')}

with bpy.data.libraries.load(os.path.join(PROC, 'lotus_flower.blend'), link=False) as (df, dt):
    dt.objects = ['MASTER_lotus_flower']
fm = dt.objects[0].data.copy(); fm.name = 'LotusV7FlowerMesh'
fm.materials.clear(); fm.materials.append(get_mat('lotus_white'))
fzs = [v.co.z for v in fm.vertices]; fzmin, fzmax = min(fzs), max(fzs)

stem_v=[]; stem_f=[]
def add_stem(bx, by, tx, ty, tz, r0=0.015, r1=0.009, n=7, seg=8):
    bendx=rng.uniform(-0.06,0.06); bendy=rng.uniform(-0.06,0.06)
    b0=len(stem_v)
    for i in range(n):
        t=i/(n-1); a=(1-t)**2; b=2*t*(1-t); c=t*t
        px=a*bx+b*(0.5*(bx+tx)+bendx)+c*tx
        py=a*by+b*(0.5*(by+ty)+bendy)+c*ty
        pz=WZ-0.03+(tz-0.03-(WZ-0.03))*t
        rr=r0+(r1-r0)*t
        for k in range(seg):
            ang=2*math.pi*k/seg; stem_v.append((px+rr*math.cos(ang), py+rr*math.sin(ang), pz))
    for i in range(n-1):
        for k in range(seg):
            k2=(k+1)%seg; stem_f.append((b0+i*seg+k,b0+i*seg+k2,b0+(i+1)*seg+k2,b0+(i+1)*seg+k))

def leaf_quat(lean, rnd, rz, up_bias=1.0):
    # 法线朝太阳与镜头方向（+x,-y 略偏）倾斜，让叶面受光并被镜头看到
    n = Vector((0.97*lean + rng.uniform(-rnd,rnd), -0.12*lean + rng.uniform(-rnd,rnd), up_bias)).normalized()
    return n.to_track_quat('Z', 'Y') @ Quaternion((0,0,1), rz)

def add_leaf(name, x, y, h, scale, mat='deep', lean=0.42, rnd=0.26, float_pad=False):
    ob = bpy.data.objects.new(name, leaf_mesh[mat]); coll.objects.link(ob)
    ob.location = (x, y, WZ + h); ob.scale = (scale,)*3
    ob.rotation_mode = 'QUATERNION'
    if float_pad:
        n = Vector((rng.uniform(-0.07,0.07), rng.uniform(-0.07,0.07), 1.0)).normalized()
        ob.rotation_quaternion = n.to_track_quat('Z','Y') @ Quaternion((0,0,1), rng.uniform(0,6.283))
    else:
        ob.rotation_quaternion = leaf_quat(lean, rnd, rng.uniform(0,6.283))
        add_stem(x+rng.uniform(-0.10,0.10), y+rng.uniform(-0.07,0.07), x, y, WZ+h-0.035*scale,
                 r0=0.014+0.004*rng.random(), r1=0.0075+0.002*rng.random())
    return ob

def add_flower(name, x, y, h, scale):
    ob = bpy.data.objects.new(name, fm); coll.objects.link(ob)
    ob.location = (x, y, WZ + h - 0.5*(fzmin+fzmax)*scale); ob.scale = (scale,)*3
    tilt = Vector((rng.uniform(-0.16,0.10), rng.uniform(-0.12,0.12), 1.0)).normalized()
    ob.rotation_mode = 'QUATERNION'
    ob.rotation_quaternion = tilt.to_track_quat('Z','Y') @ Quaternion((0,0,1), rng.uniform(0,6.283))
    add_stem(x+rng.uniform(-0.06,0.06), y+rng.uniform(-0.05,0.05), x, y, WZ+h-0.10*scale,
             r0=0.012+0.003*rng.random(), r1=0.0075)
    return ob

idx=0; fi=0
def clump(label, sx0, dep0, spx, spd, n_leaf, n_flower, hr, sr, flower_h, flower_s):
    global idx, fi
    for j in range(n_leaf):
        ang=rng.uniform(0,6.283); rr=math.sqrt(rng.random())
        sx=sx0+math.cos(ang)*spx*rr; dep=dep0+math.sin(ang)*spd*rr
        if 0.57 < sx < 0.99 and 20.0 < dep < 26.5:  # 画舫禁区
            sx = sx0 - 0.14 if sx>sx0 else sx0 + 0.11
        x, y = gpos(sx, dep)
        mat = rng.choices(['deep','sun','old'], weights=[0.46,0.38,0.16])[0]
        add_leaf('RealLotusV7_Leaf_%02d_%s'%(idx,label), x, y, rng.uniform(*hr), rng.uniform(*sr), mat,
                 lean=rng.uniform(0.28,0.88), rnd=0.30)
        idx+=1
    for j in range(n_flower):
        ang=rng.uniform(0,6.283); rr=math.sqrt(rng.random())*0.9
        sx=sx0+math.cos(ang)*spx*rr; dep=dep0+math.sin(ang)*spd*rr
        if 0.59 < sx < 0.97 and 20.5 < dep < 26.0:
            sx = sx0 - 0.12 if sx>sx0 else sx0 + 0.10
        x, y = gpos(sx, dep)
        add_flower('RealLotusV7_Flower_%02d_%s'%(fi,label), x, y, rng.uniform(*flower_h), rng.uniform(*flower_s))
        fi+=1

# 左侧主荷丛（中近景，约画面左 0~22%，高矮错落）
clump('left', 0.115, 21.0, 0.115, 3.2, 16, 0, (0.32,0.86), (0.62,1.02), (1.1,1.4), (0.38,0.47))
for (fsx, fdep, fh, fsc) in [(0.055,22.6,1.68,0.48),(0.118,20.4,1.46,0.46),(0.178,22.0,1.56,0.44),(0.02,19.8,1.38,0.44)]:
    x,y = gpos(fsx, fdep); add_flower('RealLotusV7_Flower_%02d_left'%fi, x, y, fh, fsc); fi+=1
# 中景两小丛：一处在亭与画舫之间的水面缺口，一处贴右岸将远景托出（避开画舫轮廓）
clump('midgap', 0.405, 30.5, 0.035, 2.3, 8, 2, (0.36,0.80), (0.62,0.95), (1.02,1.34), (0.38,0.45))
clump('rightfar', 0.925, 26.0, 0.045, 2.4, 9, 2, (0.38,0.82), (0.66,0.98), (1.02,1.34), (0.38,0.45))
# 右下近景压角（贴画面右下，不挡画舫）
for j in range(7):
    sx=rng.uniform(0.85,1.04); dep=rng.uniform(6.8,11.2); x,y=gpos(sx,dep)
    add_leaf('RealLotusV7_Leaf_%02d_fg'%idx, x, y, rng.uniform(0.34,0.62), rng.uniform(0.68,0.92),
             rng.choices(['deep','sun','old'],weights=[0.45,0.40,0.15])[0], lean=rng.uniform(0.30,0.85), rnd=0.26); idx+=1
for j in range(2):
    sx=rng.uniform(0.90,0.99); dep=rng.uniform(8.4,10.6); x,y=gpos(sx,dep)
    add_flower('RealLotusV7_Flower_%02d_fg'%fi, x, y, rng.uniform(0.86,0.98), rng.uniform(0.31,0.36)); fi+=1
# 中央零星浮叶（打破空水面，大小有别、聚散成组）
for j in range(12):
    sx=rng.uniform(0.30,0.60); dep=rng.uniform(9.5,18.5); x,y=gpos(sx,dep)
    add_leaf('RealLotusV7_Leaf_%02d_float'%idx, x, y, 0.018, rng.uniform(0.42,0.64),
             rng.choices(['deep','sun'],weights=[0.55,0.45])[0], float_pad=True); idx+=1
# 贴近左岸的一带碎叶，衔接墙根
for j in range(8):
    sx=rng.uniform(0.02,0.26); dep=rng.uniform(33.0,39.0); x,y=gpos(sx,dep)
    add_leaf('RealLotusV7_Leaf_%02d_shore'%idx, x, y, rng.uniform(0.15,0.45), rng.uniform(0.52,0.78),
             rng.choices(['deep','sun','old'],weights=[0.5,0.30,0.20])[0], lean=rng.uniform(0.30,0.75), rnd=0.28); idx+=1

stems=bpy.data.meshes.new('LotusV7_Stems'); stems.from_pydata(stem_v, [], stem_f); stems.update(); stems.materials.append(get_mat('lotus_stem'))
so=bpy.data.objects.new('RealLotusV7_Stems', stems); coll.objects.link(so)
print('LOTUS7_DONE leaves=%d flowers=%d stem_faces=%d' % (idx, fi, len(stem_f)))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'daguanyuan.blend'))
