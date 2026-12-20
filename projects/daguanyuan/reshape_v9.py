# -*- coding: utf-8 -*-
"""v9 构图重塑：树木让出主亭/画舫视线，远山叠嶂，近中景补足大片立叶荷花群落。"""
import bpy, math, random
from mathutils import Vector, Matrix, Quaternion
coll = bpy.context.scene.collection; ROOT='/home/user/Doubao/chats/38454122521460994/blender-daguanyuan'
rng = random.Random(9207); WZ = -0.340

# ---------- 1) 树木整形：删掉把主亭/画舫挡成绿墙的树，保留左右框景树，重布两棵
def rm(n):
    ob = bpy.data.objects.get(n)
    if ob: bpy.data.objects.remove(ob, do_unlink=True)

for n in ['RealTree_island_tree_01_04', 'RealTree_island_tree_02_05', 'RealTree_island_tree_03_06',
          'RealTree_island_tree_01_03', 'RealTree_island_tree_02_19', 'RealTree_island_tree_02_20',
          'RealTree_island_tree_03_21', 'RealTree_tree_small_02_22', 'RealTree_island_tree_03_17',
          'RealTree_tree_small_02_16']:
    rm(n)
# 01_18 移到粉墙后偏右当高树剪影
ob = bpy.data.objects.get('RealTree_island_tree_01_18')
if ob:
    c = Vector((-15.1, 34.35, 0.0)); piv = Vector((-15.1, 34.35, 0.0))
    M = Matrix.Translation((-19.0, 4.0, 0.0)) @ Matrix.Translation(piv) @ Matrix.Diagonal((0.80, 0.80, 0.80, 1)) @ Matrix.Translation(-piv)
    ob.matrix_world = M @ ob.matrix_world
# 02_02 右移到画舫右后当框景，缩放 0.85
ob = bpy.data.objects.get('RealTree_island_tree_02_02')
if ob:
    piv = Vector((-0.9, 34.15, 0.0))
    M = Matrix.Translation((-1.2, 5.6, 0.0)) @ Matrix.Translation(piv) @ Matrix.Diagonal((0.86, 0.86, 0.86, 1)) @ Matrix.Translation(-piv)
    ob.matrix_world = M @ ob.matrix_world
# 02_00 左前树缩到 0.72 并向左让出主亭屋顶
ob = bpy.data.objects.get('RealTree_island_tree_02_00')
if ob:
    piv = Vector((-6.35, 8.45, 0.0))
    M = Matrix.Translation((-0.7, -2.2, 0.0)) @ Matrix.Translation(piv) @ Matrix.Diagonal((0.72, 0.72, 0.72, 1)) @ Matrix.Translation(-piv)
    ob.matrix_world = M @ ob.matrix_world
# 01_01 左框景略缩
ob = bpy.data.objects.get('RealTree_island_tree_01_01')
if ob:
    piv = Vector((-24.95, 8.1, 0.0))
    M = Matrix.Translation(piv) @ Matrix.Diagonal((0.88, 0.88, 0.88, 1)) @ Matrix.Translation(-piv)
    ob.matrix_world = M @ ob.matrix_world
# 小树02_13 缩 0.82 贴粉墙后
ob = bpy.data.objects.get('RealTree_tree_small_02_13')
if ob:
    piv = Vector((-31.45, 31.55, 0.0))
    M = Matrix.Translation(piv) @ Matrix.Diagonal((0.82, 0.82, 0.82, 1)) @ Matrix.Translation(-piv)
    ob.matrix_world = M @ ob.matrix_world

# 删除旧的先前景 Lotus 微调：保留左侧与船前，删掉右下角贴边病态的一小丛
for ob in list(bpy.data.objects):
    if ob.name.startswith('LotusV8_') and ('rightcorner' in ob.name or 'frontmid' in ob.name or 'leftlow' in ob.name):
        bpy.data.objects.remove(ob, do_unlink=True)

# ---------- 2) 远山三层剪影（水墨层次，抗单调天空）
def hill_mat(name, rgb):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = False; m.diffuse_color = (*rgb, 1.0); return m
def add_ridge(name, dist, span, peaks, base_z=-2.0, seg=150, seed=1):
    rr = random.Random(seed)
    cx, cy = 25.2, 10.0; fx, fy = -0.965, 0.262; rx, ry = 0.262, 0.965
    verts = []; faces = []
    def H(s):
        h = 0.0
        for (c, w, a) in peaks:
            h += a * math.exp(-((s - c) / w) ** 2)
        h += 1.3 * math.sin(s * 0.17 + seed) + 0.7 * math.sin(s * 0.41 + seed * 2.1) + 0.35 * math.sin(s * 1.1 + seed * 3.3)
        return max(0.4, h)
    for i in range(seg + 1):
        t = i / seg; lat = (t - 0.5) * span
        h = H(lat)
        px = cx + fx * dist + rx * lat; py = cy + fy * dist + ry * lat
        verts.append((px, py, base_z)); verts.append((px, py, base_z + h))
    for i in range(seg):
        a = i * 2; b = a + 2
        faces.append((a, b, b + 1, a + 1)); faces.append((a + 1, b + 1, b, a))
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    me.materials.append(bpy.data.materials[name.replace('FarHill_', 'hill_')])
    ob = bpy.data.objects.new(name, me); coll.objects.link(ob)
    for p in me.polygons: p.use_smooth = True
    return ob
hill_mat('hill_far', (0.42, 0.50, 0.55)); hill_mat('hill_mid', (0.30, 0.40, 0.44)); hill_mat('hill_near', (0.16, 0.25, 0.27))
# 每层：中心山群 + 左右低峰（位置以画面横向米数 s 表示）
add_ridge('FarHill_far', 360, 460, [(-95, 55, 44), (-10, 48, 34), (70, 60, 40), (170, 70, 46), (-190, 60, 38)], seg=160, seed=11)
add_ridge('FarHill_mid', 255, 360, [(-88, 44, 30), (-12, 40, 23), (56, 38, 27), (135, 55, 31), (-160, 50, 24)], seg=150, seed=23)
add_ridge('FarHill_near', 175, 300, [(-82, 34, 15), (-28, 30, 11), (22, 26, 9), (70, 32, 14), (130, 46, 16)], seg=140, seed=37)

# ---------- 3) 补植大片荷花（立叶群落，尺度真实，避开船体与匾额）
cam = Vector((25.2, 10.0, 1.42)); FWD = Vector((-39.0, 10.6, 0.0)).normalized(); RGT = Vector((FWD.y, -FWD.x, 0.0)); HALF_X = 18.0 / 58.0
leaf_mesh = {k: bpy.data.meshes['LotusV8Leaf_' + k] for k in ('deep', 'sun', 'old')}
flower_mesh = bpy.data.meshes['LotusV8FlowerMesh']; bud_mesh = bpy.data.meshes['LotusV8BudMesh']
fzs = [v.co.z for v in flower_mesh.vertices]; fzmid = 0.5 * (min(fzs) + max(fzs))
stem_v = []; stem_f = []
def gpos(sx, dep):
    lat = (sx - 0.5) * 2 * HALF_X * dep
    return cam.x + FWD.x * dep + RGT.x * lat, cam.y + FWD.y * dep + RGT.y * lat
def add_stem(bx, by, tx, ty, tz, r0=0.010, r1=0.005):
    bendx = rng.uniform(-0.06, 0.06); bendy = rng.uniform(-0.05, 0.05); n = 6; seg = 7; b0 = len(stem_v)
    for i in range(n):
        t = i / (n - 1); a = (1 - t) ** 2; b = 2 * t * (1 - t); c = t * t
        px = a * bx + b * (0.5 * (bx + tx) + bendx) + c * tx
        py = a * by + b * (0.5 * (by + ty) + bendy) + c * ty
        pz = WZ - 0.04 + (tz - (WZ - 0.04)) * t; rr = r0 + (r1 - r0) * t
        for k in range(seg):
            ang = 2 * math.pi * k / seg; stem_v.append((px + rr * math.cos(ang), py + rr * math.sin(ang), pz))
    for i in range(n - 1):
        for k in range(seg):
            k2 = (k + 1) % seg; stem_f.append((b0 + i * seg + k, b0 + i * seg + k2, b0 + (i + 1) * seg + k2, b0 + (i + 1) * seg + k))
Lidx = 0; Fidx = 0
def leaf(x, y, h, sc, key, lean=0.3, rnd=0.15, flat=False, label='x'):
    global Lidx
    ob = bpy.data.objects.new('LotusV8_LeafX_%03d_%s' % (Lidx, label), leaf_mesh[key]); coll.objects.link(ob)
    ob.location = (x, y, WZ + h); ob.scale = (sc, sc, sc * (0.32 if flat else 1.0)); ob.rotation_mode = 'QUATERNION'
    if flat:
        n = Vector((rng.uniform(-0.04, 0.04), rng.uniform(-0.04, 0.04), 1.0)).normalized()
        ob.rotation_quaternion = n.to_track_quat('Z', 'Y') @ Quaternion((0, 0, 1), rng.uniform(0, 6.283))
    else:
        n = Vector((lean + rng.uniform(-rnd, rnd), rng.uniform(-rnd, rnd), 1.0)).normalized()
        ob.rotation_quaternion = n.to_track_quat('Z', 'Y') @ Quaternion((0, 0, 1), rng.uniform(0, 6.283))
        add_stem(x + rng.uniform(-0.05, 0.05), y + rng.uniform(-0.05, 0.05), x, y, WZ + h - 0.02, r0=0.008 + 0.003 * rng.random(), r1=0.0045)
    Lidx += 1
def flower(x, y, h, sc, label='x'):
    global Fidx
    ob = bpy.data.objects.new('LotusV8_FlowerX_%02d_%s' % (Fidx, label), flower_mesh); coll.objects.link(ob)
    ob.location = (x, y, WZ + h - fzmid * sc); ob.scale = (sc,) * 3; ob.rotation_mode = 'QUATERNION'
    n = Vector((0.10 + rng.uniform(-0.09, 0.09), rng.uniform(-0.09, 0.09), 1.0)).normalized()
    ob.rotation_quaternion = n.to_track_quat('Z', 'Y') @ Quaternion((0, 0, 1), rng.uniform(0, 6.283))
    add_stem(x + rng.uniform(-0.03, 0.03), y + rng.uniform(-0.03, 0.03), x, y, WZ + h - 0.06, r0=0.0075, r1=0.0048)
    Fidx += 1
def bud(x, y, h, sc, label='x'):
    global Fidx
    ob = bpy.data.objects.new('LotusV8_BudX_%02d_%s' % (Fidx, label), bud_mesh); coll.objects.link(ob)
    ob.location = (x, y, WZ + h); ob.scale = (sc,) * 3; ob.rotation_euler = (0.10 + rng.uniform(-0.1, 0.1), rng.uniform(-0.1, 0.1), rng.uniform(0, 6.28))
    add_stem(x + rng.uniform(-0.025, 0.025), y + rng.uniform(-0.025, 0.025), x, y, WZ + h - 0.02, r0=0.007, r1=0.0045)
    Fidx += 1

def colony(label, sx0, dep0, wsx, wdep, nleaf, nlow=0, nflower=2, nbud=1, nold=1, hr=(0.18, 0.62), sr=(0.34, 0.56), fh=(0.38, 0.72), fs=(0.105, 0.14)):
    for j in range(nleaf):
        ang = rng.uniform(0, 6.283); rr = math.sqrt(rng.random())
        sx = sx0 + math.cos(ang) * wsx * rr; dep = dep0 + math.sin(ang) * wdep * rr
        x, y = gpos(sx, dep)
        key = rng.choices(['deep', 'sun', 'old'], weights=[0.52, 0.38, 0.10])[0]
        leaf(x, y, rng.uniform(*hr), rng.uniform(*sr), key, lean=rng.uniform(0.16, 0.46), label=label)
    for j in range(nlow):
        sx = sx0 + rng.uniform(-wsx, wsx); dep = dep0 + rng.uniform(-wdep, wdep)
        x, y = gpos(sx, dep)
        leaf(x, y, rng.uniform(0.10, 0.34), rng.uniform(0.34, 0.52), rng.choices(['deep', 'sun'], weights=[0.5, 0.5])[0], lean=rng.uniform(0.42, 0.72), label=label + 'low')
    for j in range(nold):
        sx = sx0 + rng.uniform(-wsx, wsx) * 0.9; dep = dep0 + rng.uniform(-wdep, wdep) * 0.9
        x, y = gpos(sx, dep)
        leaf(x, y, rng.uniform(0.04, 0.22), rng.uniform(0.32, 0.48), 'old', lean=rng.uniform(0.62, 0.95), label=label + 'old')
    for j in range(nflower):
        sx = sx0 + rng.uniform(-wsx, wsx) * 0.85; dep = dep0 + rng.uniform(-wdep, wdep) * 0.85
        x, y = gpos(sx, dep); flower(x, y, rng.uniform(*fh), rng.uniform(*fs), label)
    for j in range(nbud):
        sx = sx0 + rng.uniform(-wsx, wsx) * 0.85; dep = dep0 + rng.uniform(-wdep, wdep) * 0.85
        x, y = gpos(sx, dep); bud(x, y, rng.uniform(0.34, 0.64), rng.uniform(0.80, 1.05), label)

# 左前近景荷丛（大面积，承接左下角）
colony('Lnear', 0.155, 12.0, 0.105, 2.0, 26, nlow=6, nflower=4, nbud=2, nold=2, hr=(0.20, 0.68), sr=(0.34, 0.58), fh=(0.46, 0.78), fs=(0.105, 0.14))
# 左中景第二丛（和后方老丛连成片）
colony('Lmid', 0.180, 19.5, 0.085, 2.2, 20, nlow=4, nflower=3, nbud=2, nold=1, hr=(0.18, 0.62), sr=(0.34, 0.56), fh=(0.42, 0.68))
# 前景中左小丛
colony('Cpre', 0.355, 10.6, 0.045, 1.4, 11, nlow=3, nflower=2, nbud=1, nold=1, hr=(0.12, 0.46), sr=(0.32, 0.48), fh=(0.32, 0.50), fs=(0.10, 0.125))
# 右下近景大丛（压住右下角）
colony('Rnear', 0.865, 10.8, 0.075, 1.7, 24, nlow=5, nflower=3, nbud=2, nold=2, hr=(0.16, 0.64), sr=(0.34, 0.56), fh=(0.40, 0.68), fs=(0.10, 0.135))
# 画面中右、画舫前方荷丛
colony('Rmid', 0.745, 18.0, 0.060, 1.8, 18, nlow=4, nflower=2, nbud=2, nold=1, hr=(0.14, 0.56), sr=(0.34, 0.54), fh=(0.36, 0.60))
# 船前远一点的低矮荷丛（只到船舷下，不挡舱体）
colony('BoatFront', 0.565, 27.0, 0.055, 1.6, 12, nlow=6, nflower=2, nbud=1, nold=1, hr=(0.08, 0.38), sr=(0.34, 0.5), fh=(0.26, 0.36), fs=(0.10, 0.12))
# 漂浮圆叶与落瓣补缝
for j in range(26):
    sx = rng.uniform(0.10, 0.95); dep = rng.uniform(9.0, 22.0)
    x, y = gpos(sx, dep)
    leaf(x, y, 0.008, rng.uniform(0.24, 0.44), rng.choices(['deep', 'sun', 'old'], weights=[0.5, 0.4, 0.1])[0], flat=True, label='floatX')
me = bpy.data.meshes.new('LotusV8_StemsX'); me.from_pydata(stem_v, [], stem_f); me.update()
me.materials.append(bpy.data.materials['lotus_stem']); so = bpy.data.objects.new('LotusV8_StemsX', me); coll.objects.link(so)
for p in me.polygons: p.use_smooth = True

# 补几片浮在水面的粉白落瓣（在莲丛近旁）
for (sx0, dep0, n) in [(0.20, 11.5, 8), (0.38, 10.5, 5), (0.84, 10.0, 8), (0.72, 17.5, 6), (0.56, 26.0, 6)]:
    for j in range(n):
        x, y = gpos(sx0 + rng.uniform(-0.06, 0.06), dep0 + rng.uniform(-1.4, 1.4))
        sz = rng.uniform(0.05, 0.085); yaw = rng.uniform(0, 6.283); cs, sn = math.cos(yaw), math.sin(yaw)
        pts = [(-sz, 0, 0.0), (-sz * .35, sz * .42, 0.012), (sz * .55, sz * .30, 0.014), (sz, 0, 0.005), (sz * .5, -sz * .28, 0.008), (-sz * .4, -sz * .40, 0.003)]
        vv = [(x + px * cs - py * sn, y + px * sn + py * cs, WZ + 0.014 + pz) for px, py, pz in pts]
        m = bpy.data.meshes.new('PetalX'); m.from_pydata(vv, [], [(0, 1, 2, 3, 4, 5)]); m.update(); m.materials.append(bpy.data.materials['lotus_petal'])
        o = bpy.data.objects.new('LotusV8_PetalX_%d' % j, m); coll.objects.link(o)
print('RESHAPE_DONE leaves=%d flowers+buds=%d' % (Lidx, Fidx))
bpy.ops.wm.save_as_mainfile(filepath=ROOT + '/daguanyuan.blend')
