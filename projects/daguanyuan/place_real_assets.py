# -*- coding: utf-8 -*-
"""第五轮：底场景 + 已减面的真实资产主本 → 布置真实树/灌木/蕨/草/苔石，保存正式 daguanyuan.blend。
只做导入、实例布点与地形落地，不做任何程序化几何生成。"""
import bpy, os, math, time
ROOT = os.path.dirname(os.path.abspath(__file__))
PROC = os.path.join(ROOT, 'assets_proc')
t0 = time.time()
coll = bpy.context.scene.collection
dg = bpy.context.evaluated_depsgraph_get()

def append_master(aid):
    with bpy.data.libraries.load(os.path.join(PROC, aid + '.blend'), link=False) as (df, dt):
        dt.objects = ['MASTER_' + aid]
    ob = dt.objects[0]
    coll.objects.link(ob)
    return ob

def ground_z(x, y):
    ok, loc, nrm, idx, ob, mat = bpy.context.scene.ray_cast(dg, (x, y, 40.0), (0, 0, -1.0))
    return loc.z if ok else 0.0

def land_hit(x, y):
    ok, loc, nrm, idx, ob, mat = bpy.context.scene.ray_cast(dg, (x, y, 40.0), (0, 0, -1.0))
    if not ok: return None
    nm = ob.name
    if nm.startswith(('Terrain', 'path', 'plaza')) and -0.02 <= loc.z <= 1.5:
        return loc.z
    return None

def place(master, name, x, y, s, rz, sink=0.04, sx=None, sy=None, must=False):
    z = land_hit(x, y)
    if z is None:
        if must: raise RuntimeError('not land: %s %s %s' % (name, x, y))
        return None, None
    c = bpy.data.objects.new(name, master.data)
    coll.objects.link(c)
    c.location = (x, y, z - sink)
    c.rotation_euler = (0.0, 0.0, rz)
    c.scale = (s if sx is None else sx, s if sy is None else sy, s)
    return c, z

# ---------- 大树 ----------
trees = {a: append_master(a) for a in ['island_tree_01', 'island_tree_02', 'island_tree_03', 'tree_small_02']}
tree_places = [
    # 近景框景树（新增）：左岸近机位高树 + 右岸近机位高树，让真实叶片进入画面四角
    ('island_tree_02', -8.5, 6.5, 2.15, 2.4),
    ('island_tree_01', -25.0, 7.5, 1.85, 1.2),
    ('island_tree_02', 1.5, 31.5, 2.30, 4.0),
    ('island_tree_01', -6.5, 35.0, 1.95, 0.4),
    # 左岸林：从画框左缘向匾额后方递进
    ('island_tree_01', -33.0, 6.5, 1.55, 0.8),
    ('island_tree_02', -36.0, 10.5, 2.15, 2.1),
    ('island_tree_03', -36.0, 8.5, 2.65, 3.3),
    ('island_tree_03', -40.0, 17.0, 2.75, 1.7),
    ('island_tree_02', -44.5, 21.5, 2.45, 4.4),
    ('island_tree_01', -44.5, 27.5, 2.05, 2.2),
    # 月洞墙后（墙外陆地，树冠越出墙头）
    ('island_tree_01', -37.5, 26.5, 1.95, 3.6),
    ('island_tree_03', -40.0, 30.0, 2.95, 0.3),
    ('island_tree_02', -42.5, 33.0, 2.55, 5.2),
    ('tree_small_02', -32.5, 33.0, 2.05, 0.5),
    # 更远天际线
    ('island_tree_02', -44.5, 36.0, 2.65, 1.3),
    ('island_tree_01', -44.5, 42.0, 2.15, 4.9),
    # 右岸林
    ('tree_small_02', -22.0, 42.0, 1.95, 2.2),
    ('island_tree_03', -19.0, 43.5, 2.75, 3.1),
    ('island_tree_01', -15.0, 33.5, 1.80, 0.9),
    ('island_tree_02', -11.0, 36.5, 2.30, 2.7),
    ('island_tree_02', -16.0, 40.0, 2.25, 4.1),
    ('island_tree_03', -7.0, 41.5, 2.65, 1.1),
    ('tree_small_02', -8.0, 39.0, 1.85, 5.0),
]
# 第五轮构图校准：远景古树放大 1.35~1.5 倍，让真实树冠越过墙头、撑满天际线（参考竞赛级园林镜头）
tree_scale_mult = [1.12, 1.15, 1.30, 1.45, 1.15, 1.15, 1.15, 1.30, 1.35, 1.40, 1.55, 1.40, 1.35, 1.35, 1.35, 1.40, 1.45, 1.35, 1.40, 1.35, 1.40, 1.30, 1.40]
# 额外补两株墙后高树：正对主镜中上部的树冠帷幕，留左上日位/林隙
tree_places += [
    ('island_tree_01', -36.5, 29.0, 2.75, 1.9),
    ('island_tree_01', -34.0, 34.5, 2.70, 3.4),
]
tree_scale_mult += [1.0, 1.0]
for i, (aid, x, y, s, rz) in enumerate(tree_places):
    s = s * tree_scale_mult[i]
    c, z = place(trees[aid], 'RealTree_%s_%02d' % (aid, i), x, y, s, rz, sink=0.10, must=True)
    print('TREE', i, aid, round(x, 1), round(y, 1), 's', round(s, 2), 'z', round(z, 2), flush=True)
for ob in trees.values(): bpy.data.objects.remove(ob, do_unlink=True)

# ---------- 灌木 / 蕨 / 草 / 苔石 ----------
sh = {a: append_master(a) for a in ['shrub_02', 'shrub_03', 'shrub_04', 'fern_02', 'grass_medium_01', 'grass_medium_02', 'rock_moss_set_01', 'rock_moss_set_02', 'boulder_01']}
shrub_places = [
    # 左岸与亭后
    ('shrub_02', -30.2, 9.4, 1.25, 0.4), ('shrub_04', -28.6, 8.8, 1.7, 1.6),
    ('shrub_03', -31.4, 11.6, 1.3, 2.2), ('shrub_02', -31.6, 19.6, 1.45, 3.0),
    ('shrub_04', -29.8, 21.4, 1.85, 0.7), ('shrub_03', -33.4, 22.6, 1.4, 1.1),
    ('shrub_02', -26.8, 19.2, 1.25, 4.2), ('shrub_04', -24.8, 18.0, 1.6, 2.9),
    # 月洞墙墙根与两侧
    ('shrub_03', -27.9, 24.8, 1.25, 0.2), ('shrub_02', -27.7, 26.6, 1.3, 4.4),
    ('shrub_03', -27.8, 28.8, 1.25, 2.4), ('shrub_02', -27.7, 30.8, 1.3, 5.0),
    ('shrub_04', -29.8, 29.4, 1.65, 1.8), ('shrub_03', -30.4, 31.2, 1.3, 3.6),
    # 右岸与右亭后
    ('shrub_02', -25.2, 36.0, 1.4, 2.0), ('shrub_04', -23.6, 34.0, 1.7, 0.9),
    ('shrub_03', -14.2, 31.6, 1.3, 4.8), ('shrub_02', -12.6, 33.8, 1.45, 1.3),
    ('shrub_04', -10.6, 36.8, 1.75, 3.3), ('shrub_03', -7.4, 40.2, 1.35, 2.4),
    ('shrub_02', -18.6, 41.4, 1.35, 3.0), ('shrub_03', -21.4, 40.8, 1.3, 1.4),
]
for i, (aid, x, y, s, rz) in enumerate(shrub_places):
    place(sh[aid], 'RealShrub_%02d' % i, x, y, s, rz, sink=0.04)

fern_places = [
    # 月洞墙墙根：由左至右成带，间有疏密
    (-27.9, 24.6, 1.5, 0.2), (-27.6, 25.6, 1.3, 1.9), (-28.1, 26.8, 1.6, 3.7),
    (-27.9, 27.9, 1.4, 0.8), (-27.7, 29.2, 1.55, 2.6), (-28.1, 30.4, 1.3, 4.4),
    (-27.8, 31.6, 1.45, 1.2), (-29.4, 26.4, 1.5, 3.1), (-30.0, 28.6, 1.4, 5.0),
    # 左岸亭畔与路径石缝
    (-26.6, 12.6, 1.4, 1.1), (-27.4, 14.0, 1.6, 3.2), (-26.2, 15.8, 1.35, 5.1),
    (-27.2, 16.8, 1.45, 2.1), (-28.2, 18.4, 1.5, 4.0), (-24.2, 19.8, 1.35, 0.6),
    (-22.4, 10.6, 1.4, 2.8), (-21.0, 12.4, 1.5, 1.4), (-30.8, 14.2, 1.45, 3.9),
    # 右岸林下
    (-15.0, 33.0, 1.45, 1.5), (-13.0, 32.2, 1.3, 4.0), (-12.2, 35.0, 1.5, 0.9),
    (-10.4, 34.4, 1.4, 2.7), (-9.0, 36.4, 1.55, 1.2), (-8.0, 38.4, 1.35, 3.5),
    (-19.6, 41.0, 1.4, 2.0), (-21.4, 42.4, 1.45, 0.4),
]
for i, (x, y, s, rz) in enumerate(fern_places):
    place(sh['fern_02'], 'RealFern_%02d' % i, x, y, s, rz, sink=0.03)

# 月洞墙墙帽垂蕨：打破中景大墙面的空白，真实蕨叶从墙头披落（墙帽 z≈3.62）
fern_top = [(-28.48, 25.0, 2.05, 0.3), (-28.42, 26.3, 1.85, 2.1), (-28.50, 27.4, 2.15, 4.0),
            (-28.44, 28.8, 1.95, 1.2), (-28.49, 30.2, 2.10, 3.3), (-28.43, 31.5, 1.85, 5.1)]
for i, (x, y, s, rz) in enumerate(fern_top):
    c = bpy.data.objects.new('RealWallFern_%02d' % i, sh['fern_02'].data)
    coll.objects.link(c)
    c.location = (x, y, 3.62 + 0.01 * (i % 2))
    c.rotation_euler = (0.0, 0.06 * ((i % 3) - 1), rz); c.scale = (s, s, s)

base_g = [
    # 月洞墙根一线（草丛与蕨交错）
    (-28.2, 24.4), (-28.1, 25.2), (-28.0, 26.2), (-28.2, 27.2), (-28.0, 28.2),
    (-28.0, 29.6), (-28.1, 30.8), (-28.0, 32.0), (-29.2, 25.4), (-29.6, 27.0),
    (-29.4, 29.0), (-29.8, 31.4), (-30.2, 33.0),
    # 左岸路径与亭畔
    (-27.0, 10.2), (-26.0, 11.4), (-25.4, 13.0), (-27.6, 12.6), (-28.6, 14.6),
    (-27.8, 15.8), (-26.6, 17.4), (-25.4, 18.6), (-24.0, 20.0), (-22.8, 11.8),
    (-21.4, 13.4), (-30.4, 18.2), (-31.4, 20.4), (-29.6, 20.6), (-28.6, 22.6),
    # 右岸草坡
    (-14.8, 32.2), (-13.6, 31.0), (-12.8, 32.8), (-11.8, 34.2), (-10.8, 35.2),
    (-9.8, 36.0), (-9.0, 37.4), (-12.0, 37.0), (-13.6, 37.8), (-15.2, 38.6),
    (-18.4, 40.0), (-20.0, 41.2), (-22.4, 41.4), (-23.6, 43.0), (-8.2, 40.4),
    # 远岸墙后
    (-34.0, 34.0), (-36.0, 35.0), (-38.0, 33.8), (-40.0, 32.6),
]
for i, (x, y) in enumerate(base_g):
    aid = 'grass_medium_01' if i % 2 == 0 else 'grass_medium_02'
    place(sh[aid], 'RealGrass_%02d' % i, x, y, 1.75 + (i % 3) * 0.18, (i * 1.37) % 6.28, sink=0.015)

rock_places = [
    # 左岸水际（紧贴陆地一侧，水中点会被 land_hit 过滤）
    ('rock_moss_set_02', -22.4, 10.6, 0.55, 0.3), ('boulder_01', -21.2, 12.0, 0.60, 2.1),
    ('rock_moss_set_01', -27.4, 15.4, 0.58, 1.2), ('rock_moss_set_02', -27.8, 17.6, 0.55, 4.3),
    ('rock_moss_set_01', -25.4, 17.8, 0.58, 5.1), ('rock_moss_set_02', -25.6, 19.4, 0.55, 0.7),
    ('rock_moss_set_01', -20.6, 20.4, 0.58, 2.9), ('rock_moss_set_02', -19.8, 21.6, 0.52, 3.8),
    ('boulder_01', -18.4, 22.6, 0.58, 1.5), ('rock_moss_set_01', -17.4, 23.8, 0.55, 5.4),
    ('rock_moss_set_02', -17.6, 25.0, 0.55, 4.1), ('rock_moss_set_01', -19.2, 26.4, 0.58, 2.5),
    ('rock_moss_set_02', -20.4, 28.0, 0.55, 0.9), ('rock_moss_set_01', -20.0, 29.6, 0.58, 3.1),
    ('boulder_01', -19.8, 31.0, 0.58, 1.9), ('rock_moss_set_02', -19.4, 32.2, 0.55, 4.7),
    # 月洞墙与石岸之间补石
    ('rock_moss_set_01', -29.2, 20.0, 0.55, 0.6), ('rock_moss_set_02', -31.0, 23.2, 0.55, 2.4),
    # 右岸水际
    ('rock_moss_set_02', -14.6, 32.6, 0.55, 1.3), ('boulder_01', -13.8, 33.8, 0.58, 5.2),
    ('rock_moss_set_01', -13.0, 35.0, 0.55, 2.0), ('rock_moss_set_02', -11.4, 35.6, 0.55, 3.7),
    ('boulder_01', -10.0, 36.4, 0.58, 0.8), ('rock_moss_set_01', -9.0, 37.6, 0.55, 4.4),
    ('rock_moss_set_02', -7.6, 38.8, 0.55, 1.7),
]
for i, (aid, x, y, s, rz) in enumerate(rock_places):
    place(sh[aid], 'RealRock_%02d' % i, x, y, s, rz, sink=0.14)

for ob in sh.values():
    try: bpy.data.objects.remove(ob, do_unlink=True)
    except Exception: pass

# ---------- 真实荷莲资产（CC0：带叶睡莲拆成纯荷叶/纯花头，白莲花配独立浮叶） ----------
lotus = {}
for aid, key in [('water_lily_pad', 'water_lily_pad'), ('water_lily_flower', 'water_lily_flower'), ('lotus_flower', 'lotus_white')]:
    path = os.path.join(PROC, aid + '.blend')
    with bpy.data.libraries.load(path, link=False) as (df, dt):
        dt.objects = ['MASTER_' + aid]
    ob = dt.objects[0]
    for i, mm in enumerate(ob.data.materials):
        if mm is not None: mm.name = key if i == 0 else '%s_%d' % (key, i)
    coll.objects.link(ob)
    lotus[aid] = ob

def cam_xy(sx, dep):
    # 主镜相机平面坐标 → 世界坐标（精确控制荷丛在画面右下/中景的分布）
    lat = (sx - 0.5) * 0.816 * dep
    x = 25.2 - 0.961 * dep + 0.275 * lat
    y = 10.0 + 0.275 * dep + 0.961 * lat
    return x, y

def water_hit(x, y):
    ok, loc, nrm, idx, ob, mat = bpy.context.scene.ray_cast(dg, (x, y, 40.0), (0, 0, -1.0))
    if ok and 'Water' in ob.name: return loc.z
    return None

def water_xy(sx, dep):
    x, y = cam_xy(sx, dep)
    wz = water_hit(x, y)
    if wz is None:
        x, y = cam_xy(sx - 0.03, dep); wz = water_hit(x, y)
    return (x, y, wz) if wz is not None else None

# 叶群：前景右下水带（近大）+ 中景右 + 远处靠船尾（小），避开左侧小船与匾额
pad_specs = [
    (0.93, 9.8, 0.40, 0.4), (1.02, 10.2, 0.44, 2.2), (0.84, 10.6, 0.42, 4.1), (1.07, 11.0, 0.38, 1.3),
    (0.75, 11.2, 0.44, 5.0), (0.90, 11.9, 0.46, 3.2), (1.00, 12.2, 0.40, 0.9), (0.67, 12.6, 0.42, 2.7),
    (0.82, 13.2, 0.48, 4.6), (0.94, 13.8, 0.44, 1.8), (1.05, 14.0, 0.42, 3.7), (0.72, 14.4, 0.46, 0.2),
    (0.60, 15.2, 0.46, 2.4), (0.86, 15.8, 0.50, 5.2), (0.97, 16.4, 0.46, 1.1), (0.68, 16.8, 0.50, 3.6),
    (0.78, 17.6, 0.52, 0.6), (0.90, 18.2, 0.48, 2.9), (0.57, 18.8, 0.48, 4.3), (0.70, 19.6, 0.52, 1.5),
    (0.84, 20.6, 0.50, 3.9), (0.62, 21.4, 0.50, 0.8), (0.95, 22.0, 0.48, 2.1), (0.75, 22.8, 0.52, 4.8),
    (0.54, 24.2, 0.54, 1.7), (0.66, 25.6, 0.56, 3.4), (0.80, 26.8, 0.54, 0.3), (0.58, 27.6, 0.56, 2.6),
    (0.72, 29.0, 0.58, 4.9), (0.86, 30.4, 0.56, 1.2), (0.54, 31.8, 0.58, 3.1), (0.64, 34.0, 0.60, 0.5),
    (0.77, 35.4, 0.60, 2.3),
    # 前景左下水带：补满船前空水面，形成由近及远的荷丛纵深
    (0.05, 8.2, 0.36, 1.1), (0.14, 8.8, 0.40, 3.3), (0.26, 9.4, 0.38, 5.0), (0.08, 10.1, 0.42, 2.2),
    (0.19, 10.8, 0.44, 4.1), (0.31, 11.4, 0.40, 0.6), (0.43, 11.9, 0.42, 2.9), (0.12, 12.2, 0.44, 5.4),
    (0.24, 12.8, 0.40, 1.4), (0.35, 13.4, 0.44, 3.7), (0.46, 14.2, 0.42, 0.2),
]
placed_pads = []
for i, (sx, dep, s, rz) in enumerate(pad_specs):
    w = water_xy(sx, dep)
    if w is None: continue
    x, y, wz = w
    s = s * 1.42   # 真荷叶径约 0.8–1.2m
    z0 = wz + 0.274 * s + 0.006 + 0.004 * ((i % 3) - 1)  # 睡莲叶是浅碗形(z -0.273..-0.093)，整体抬到水面上不再只露月牙边
    c = bpy.data.objects.new('RealLilyPad_%02d' % i, lotus['water_lily_pad'].data)
    coll.objects.link(c)
    c.location = (x, y, z0); c.rotation_euler = (0.0, 0.0, rz); c.scale = (s, s, s)
    placed_pads.append((x, y, z0, s, i))

# 粉花：只开在约 1/3 的叶上（古典荷塘以叶为主、花为点缀）
pink_idx = {0, 2, 5, 8, 11, 14, 17, 20, 23, 26, 29, 32, 34, 37, 40, 42}
made_pf = 0
for (x, y, z0, s, i) in placed_pads:
    if i not in pink_idx: continue
    k = len([1 for j in pink_idx if j < i])
    c = bpy.data.objects.new('RealLilyFlower_%02d' % i, lotus['water_lily_flower'].data)
    coll.objects.link(c)
    ox = 0.04 * s * ((k % 3) - 1); oy = 0.03 * s * ((k % 2) * 2 - 1)
    c.location = (x + ox, y + oy, z0 + 0.155 * s * 0.92)  # 花头在碗心，随叶面抬升保持原 GLB 相对高度
    c.rotation_euler = (0.0, 0.0, (k * 1.7) % 6.28); c.scale = (s * 0.92, s * 0.92, s * 0.92)
    made_pf += 1

# 白莲花：配一片独立浮叶，花托落在叶面之上
white_specs = [
    (0.87, 12.2, 0.155, 0.8), (0.73, 14.0, 0.165, 2.3), (0.98, 15.4, 0.16, 4.0),
    (0.64, 17.2, 0.17, 1.2), (0.82, 18.6, 0.175, 3.2), (0.71, 21.0, 0.18, 5.0),
    (0.92, 19.4, 0.17, 0.4), (0.61, 23.6, 0.19, 2.0), (0.78, 25.2, 0.20, 4.4),
    (0.55, 28.6, 0.22, 1.0), (0.70, 32.0, 0.24, 3.0),
    # 前景与中景补白莲
    (0.16, 9.6, 0.20, 0.4), (0.36, 10.6, 0.21, 1.7), (0.50, 9.2, 0.20, 3.2), (0.72, 10.4, 0.21, 4.8),
    (0.62, 11.8, 0.20, 2.5), (0.88, 12.8, 0.21, 0.9), (0.45, 15.8, 0.22, 3.9), (0.52, 20.4, 0.23, 1.1),
]
made_w = 0
for i, (sx, dep, s, rz) in enumerate(white_specs):
    w = water_xy(sx, dep)
    if w is None: continue
    x, y, wz = w
    ps = 0.40 + 0.05 * (i % 3)
    pz = wz + 0.274 * ps + 0.006
    pad = bpy.data.objects.new('RealWhitePad_%02d' % i, lotus['water_lily_pad'].data)
    coll.objects.link(pad); pad.location = (x, y, pz); pad.rotation_euler = (0.0, 0.0, rz + 1.3); pad.scale = (ps, ps, ps)
    s = s * 1.18
    c = bpy.data.objects.new('RealWhiteLotus_%02d' % i, lotus['lotus_flower'].data)
    coll.objects.link(c)
    c.location = (x, y, pz - 0.274 * ps + 0.405 * s + 0.004)
    c.rotation_euler = (0.0, 0.0, rz); c.scale = (s, s, s)
    made_w += 1
made_p = len(placed_pads)
print('LOTUS pads=%d pinkflowers=%d white=%d' % (made_p, made_pf, made_w), flush=True)
for ob in lotus.values():
    try: bpy.data.objects.remove(ob, do_unlink=True)
    except Exception: pass

for _ in range(2):
    try: bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=False, do_recursive=True)
    except Exception: pass
print('REAL_DONE objects=%d %.1fs' % (len(bpy.data.objects), time.time() - t0), flush=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'daguanyuan.blend'))
