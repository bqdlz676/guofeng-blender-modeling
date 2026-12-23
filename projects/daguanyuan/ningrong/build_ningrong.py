# -*- coding: utf-8 -*-
"""宁荣二府独立场景建模脚本（《红楼梦》全盛期 · 与主大观园同一套程序化材质 / 建筑生成器）。"""
import bpy, bmesh, math, sys, os, random, time
from mathutils import Vector

T0 = time.time()
REPO = '/home/user/Doubao/chats/38454122521460994/guofeng-blender-modeling/projects/daguanyuan'
OUT_WM = '/home/user/Doubao/chats/38454122521460994/out_wm'
OUT_BLEND = '/home/user/Doubao/chats/38454122521460994/blender-daguanyuan/ningrongerfu.blend'
sys.path.insert(0, REPO)
sys.path.insert(0, OUT_WM)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
import dg_core, dg_arch, dg_plants
from nr_materials import build_all
import bpy

# ---------- 材质 ----------
m = build_all()
M = {
    'roof': m['roof_tile'], 'roof_dark': m['roof_ridge'], 'roof_rib': m['roof_tile'],
    'plaster': m['plaster'], 'plaster_ochre': m['plaster'],
    'wood': m['wood_red'], 'wood_warm': m['wood_warm'], 'column': m['column_red'], 'column_dark': m['wood_dark'],
    'door_red': m['column_red'], 'stone': m['stone_base'], 'stone_wall': m['stone_wall'], 'pave': m['stone_pave'],
    'floor_wood': m['wood_warm'], 'gold': m['gold'], 'plaque': m['wood_dark'],
    'paper_lit': m['paper_lit'], 'paper_dim': m['paper'],
    'lantern_red': m['lantern'], 'lantern_amber': m['lantern'],
    'fabric_red': m['fabric_red'], 'fabric_cream': m['fabric_cream'], 'fabric_teal': m['fabric_teal'],
    'ceramic': m['ceramic'], 'water': m['water'], 'moss': m['rock_moss'],
    'roof_thatch': m['wood_warm'], 'roof_bark': m['tree_bark'],
    # 植物材质键（供 dg_plants 使用）
    'trunk': m['tree_bark'], 'willow_trunk': m['tree_bark'],
    'leaf_green_l': m['tree_leaf_l'], 'leaf_green': m['tree_leaf'], 'leaf_deep_l': m['tree_leaf'],
    'leaf_sun_l': m['tree_leaf_l'], 'leaf_pink_l': m['blossom_pink'], 'leaf_white_l': m['blossom_white'],
    'leaf_willow_l': m['willow_leaf'], 'pine_needle_l': m['tree_leaf'],
    'leaf_blossom': m['blossom_pink'], 'leaf_blossom_w': m['blossom_white'],
    'leaf_maple_l': m['peony'], 'shrub_l': m['shrub'], 'grass_l': m['grass'],
    'bamboo_culm': m['bamboo'], 'bamboo_leaf': m['bamboo'], 'reed': m['reed'],
    'lotus_leaf': m['lotus_leaf'], 'lotus_leaf_sun': m['lotus_leaf'],
    'lotus_flower': m['peony'], 'lotus_flower_inner': m['blossom_pink'], 'lotus_pod': m['reed'],
    'firefly': m['lantern'],
    'rock': m['rock'], 'rock_moss': m['rock_moss'], 'rock_dark': m['stone_wall'],
}
for _k, _v in m.items():
    M.setdefault(_k, _v)

# 空匾额不生成文字对象（保持不刻字的干净匾心）
_orig_text_obj = dg_arch.text_obj
def _safe_text_obj(name, text, *a, **kw):
    if not text or not str(text).strip():
        return None
    return _orig_text_obj(name, text, *a, **kw)
dg_arch.text_obj = _safe_text_obj

# dg_plants 默认绑定大观园地形/湖体；本独立场景地面 z=0、水面 z=0.06，重绑以复用其树木/莲荷模板
dg_plants.ground_z = lambda x, y: 0.0
dg_plants.WATER_Z = 0.085
dg_plants.is_water = lambda x, y: True
dg_plants.init_plant_templates(M)

COLL = {name: dg_core.get_coll(name) for name in [
    'NR_Ground', 'NR_Street', 'NR_Rong_Walls', 'NR_Ning_Walls', 'NR_Rong_Arch', 'NR_Ning_Arch',
    'NR_Rong_Garden', 'NR_Ning_Garden', 'NR_Gates', 'NR_Plants', 'NR_Cameras', 'NR_Lights']}
C_GROUND = COLL['NR_Ground']; C_STREET = COLL['NR_Street']
C_RW = COLL['NR_Rong_Walls']; C_NW = COLL['NR_Ning_Walls']
C_RA = COLL['NR_Rong_Arch']; C_NA = COLL['NR_Ning_Arch']
C_RG = COLL['NR_Rong_Garden']; C_NG = COLL['NR_Ning_Garden']
C_GATE = COLL['NR_Gates']; C_PL = COLL['NR_Plants']

PI = math.pi
def xf(x, y, cx, cy, rot):
    c, s = math.cos(rot), math.sin(rot)
    return (cx + x * c - y * s, cy + x * s + y * c)

def box(name, cx, cy, z0, sx, sy, sz, mat, coll, rot=0.0):
    return dg_core.box(name, cx, cy, z0, sx, sy, sz, mat, coll, rot=rot)

def walk_box(name, x0, x1, y0, y1, z0, sz, mat, coll):
    return box(name, (x0 + x1) / 2, (y0 + y1) / 2, z0, x1 - x0, y1 - y0, sz, mat, coll)

# ---------- 建筑辅助 ----------
def build_wall(name, p0, p1, z0, height, thick, M, coll, detail=True, mat_wall=None, mat_cap=None):
    dg_arch.wall_straight(name, p0, p1, z0, height, thick, M, coll, mat_wall=mat_wall, mat_cap=mat_cap)
    if detail:
        dg_arch.wall_details(name + '_det', p0, p1, z0, height, thick, M, coll, pilaster_every=3.4, coping_every=0.52)

def call_hall(name, cx, cy, w, d, z0, rot, coll, *, bays=5, col_h=3.6, roof='hip', roof_h=None,
              wall_mat=None, col_mat=None, platform_h=0.5, open_front=True, lanterns=0, lit=True,
              double_eave=False, skirt_h=1.0, interior=False, steps_w=None, ridge_mat=None,
              roof_overhang=1.05, lattice_pattern='grid', back_windows=2, side_windows=1, add_steps=True):
    zf, ze = dg_arch.hall(name, cx, cy, w, d, z0, rot, M, coll, bays=bays, col_h=col_h, roof=roof,
                          roof_h=roof_h, wall_mat=wall_mat, col_mat=col_mat, platform_h=platform_h,
                          open_front=open_front, plaque_text=None, lanterns=lanterns, lit=lit,
                          double_eave=double_eave, skirt_h=skirt_h, interior=interior, steps_w=steps_w,
                          ridge_mat=ridge_mat, roof_overhang=roof_overhang, lattice_pattern=lattice_pattern,
                          back_windows=back_windows, side_windows=side_windows)
    # 删掉 hall() 自带的、埋在台基内部的原生台阶，改到台基南缘正确起阶
    for ob in list(bpy.data.objects):
        if ob.name.startswith(name + '_steps'):
            bpy.data.objects.remove(ob, do_unlink=True)
    if add_steps and platform_h > 0.08:
        sw = steps_w or min(w * 0.42, 6.0)
        fx, fy = xf(0.0, -(d / 2 + 1.3), cx, cy, rot)
        n = max(3, int(round(platform_h / 0.22)))
        dg_arch.steps(name + '_frontsteps', fx, fy, zf, sw, n, platform_h / n, 0.42, M['stone'], coll, rot=rot)
    # 悬山山墙补缝：dg_arch 的 gable 三角起于 z_roof_base，而墙顶只到 zf+col_h-0.36，
    # 中间约 0.7m 会露出黑洞与内部构架；补一条同材质山墙带直抵屋面。
    if roof == 'gable':
        for sx in (-1, 1):
            wx, wy = xf(sx * (w / 2), 0.0, cx, cy, rot)
            box(f'{name}_gableBand{sx}', wx, wy, zf + col_h - 0.36, 0.30, d, 0.76,
                wall_mat or M['plaster'], coll, rot=rot)
    return zf, ze

def furnish_hall(name, cx, cy, zf, w, d, rot, coll, accent='teal'):
    """厅堂内陈设：地毯、屏风、条案、太师椅、瓷瓶、宫灯；只在敞开门时可见，增加进深层次。"""
    def P(lx, ly, lz):
        wx, wy = xf(lx, ly, cx, cy, rot); return wx, wy, lz
    # 地毯
    rx, ry, rz = P(0, 0.3, zf + 0.015)
    box(name + '_rug', rx, ry, rz, min(w * 0.46, 9.5), min(d * 0.42, 5.2), 0.03, M['fabric_red'], coll, rot=rot)
    rx2, ry2, rz2 = P(0, 0.3, zf + 0.042)
    box(name + '_rug_in', rx2, ry2, rz2, min(w * 0.38, 7.8), min(d * 0.34, 4.2), 0.02, M['fabric_cream'], coll, rot=rot)
    # 后屏（五扇）
    for k in range(5):
        lx = (k - 2) * 0.92
        wx, wy, wz = P(lx, d / 2 - 1.4, zf + 0.25)
        box(f'{name}_scrF{k}', wx, wy, wz, 0.82, 0.16, 2.55, M['wood_dark'], coll, rot=rot)
        wx, wy, wz = P(lx, d / 2 - 1.5, zf + 0.55)
        box(f'{name}_scrP{k}', wx, wy, wz, 0.64, 0.05, 1.6, M['fabric_teal'] if accent == 'teal' else M['fabric_cream'], coll, rot=rot)
        wx, wy, wz = P(lx, d / 2 - 1.52, zf + 2.22)
        box(f'{name}_scrG{k}', wx, wy, wz, 0.58, 0.04, 0.16, M['gold'], coll, rot=rot)
    # 条案、供器、太师椅
    wx, wy, wz = P(0, d / 2 - 3.1, zf)
    box(name + '_altar', wx, wy, wz, 3.6, 0.78, 0.92, M['wood_dark'], coll, rot=rot)
    box(name + '_altarTop', *P(0, d / 2 - 3.1, zf + 0.92), 3.9, 0.9, 0.10, M['wood_warm'], coll, rot=rot)
    for sx in (-1, 1):
        wx, wy, wz = P(sx * 1.25, d / 2 - 3.1, zf + 1.02)
        dg_core.cyl(f'{name}_vase{sx}', wx, wy, wz, 0.16, 0.48, M['ceramic'], coll, seg=12, r_top=0.10)
        wx, wy, wz = P(sx * 1.95, d / 2 - 4.1, zf)
        box(f'{name}_chair{sx}', wx, wy, wz, 0.86, 0.76, 0.50, M['wood_dark'], coll, rot=rot)
        wx, wy, wz = P(sx * 1.95, d / 2 - 4.45, zf + 0.48)
        box(f'{name}_chairBack{sx}', wx, wy, wz, 0.86, 0.10, 1.05, M['wood_dark'], coll, rot=rot)
        wx, wy, wz = P(sx * 1.95, d / 2 - 4.12, zf + 0.50)
        box(f'{name}_chairSeat{sx}', wx, wy, wz, 0.66, 0.58, 0.07, M['fabric_red'], coll, rot=rot)
    # 两侧宫灯
    for sx in (-1, 1):
        wx, wy, wz = P(sx * min(w * 0.22, 5.0), -d * 0.10, zf + 2.65)
        dg_arch.lantern(f'{name}_inlan{sx}', wx, wy, wz, 0.50, M['lantern_red'], coll, M['gold'], tassel=True)

LION_MESH = None
def get_lion_mesh():
    """取仓库内真实石狮高模资产（BlenderKit stone_lion，5684 三角），统一换为本场景清洁石材。"""
    global LION_MESH
    if LION_MESH is not None:
        return LION_MESH
    path = '/home/user/Doubao/chats/38454122521460994/blender-daguanyuan/assets_proc/bk_slion.blend'
    with bpy.data.libraries.load(path, link=False) as (df, dt):
        dt.objects = ['MASTER_bk_slion']
    src = dt.objects[0]
    me = src.data
    me.materials.clear()
    me.materials.append(m['stone_base'])
    for p in me.polygons:
        p.use_smooth = True
    bpy.data.objects.remove(src, do_unlink=True)
    LION_MESH = me
    return me

def stone_lion(name, cx, cy, mat, coll, s=1.0, face=-1):
    """府门石狮：须弥座 + 真实石狮高模，面朝南（街面）。"""
    box(name + '_base1', cx, cy, 0.05, 2.25 * s, 1.70 * s, 0.24 * s, mat, coll)
    box(name + '_base2', cx, cy, 0.29 * s, 1.95 * s, 1.45 * s, 0.28 * s, mat, coll)
    box(name + '_shu', cx, cy, 0.57 * s, 1.45 * s, 1.15 * s, 0.82 * s, mat, coll)
    box(name + '_cap', cx, cy, 1.39 * s, 1.72 * s, 1.32 * s, 0.13 * s, mat, coll)
    # 须弥座束腰四角小立柱
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f'{name}_corner{sx}{sy}', cx + sx * 0.67 * s, cy + sy * 0.52 * s, 0.58 * s, 0.14 * s, 0.14 * s, 0.83 * s, mat, coll)
    me = get_lion_mesh()
    ob = bpy.data.objects.new(name + '_lion', me)
    coll.objects.link(ob)
    ob.location = (cx, cy, 1.52 * s)
    ob.rotation_mode = 'XYZ'
    ob.rotation_euler = (0.0, 0.0, PI)  # 资产原朝向 +Y，转 180° 面南
    sc = 3.65 * s
    ob.scale = (sc, sc, sc)

def screen_wall(name, cx, cy, width=22.0, mat=M['plaster'], coll=C_STREET):
    """府门前大影壁：石须弥座 + 粉壁 + 石雕框心 + 黛瓦压顶，北面朝府门。"""
    box(name + '_base', cx, cy, 0.04, width + 1.2, 1.75, 1.05, M['stone_wall'], coll)
    box(name + '_base2', cx, cy - 0.02, 1.09, width + 0.7, 1.42, 0.28, M['stone_base'], coll)
    box(name + '_body', cx, cy, 1.37, width, 1.10, 3.15, mat, coll)
    # 北侧浮雕框心
    box(name + '_frOut', cx, cy + 0.58, 1.88, 7.4, 0.16, 2.25, M['stone_base'], coll)
    box(name + '_frIn', cx, cy + 0.64, 2.02, 6.6, 0.12, 1.97, mat, coll)
    for sx in (-1, 1):
        box(f'{name}_pil{sx}', cx + sx * (width / 2 - 0.55), cy, 1.37, 1.05, 1.28, 3.25, M['stone_wall'], coll)
        box(f'{name}_pilcap{sx}', cx + sx * (width / 2 - 0.55), cy, 4.62, 1.32, 1.48, 0.20, M['stone_base'], coll)
    # 瓦顶：小双坡 + 正脊
    dg_arch.gable_strip_roof(name + '_roof', (cx - width / 2 - 0.5, cy, 0), (cx + width / 2 + 0.5, cy, 0),
                             4.52, 1.9, 0.85, M['roof'], M['roof_dark'], M['plaster'], coll, upturn=0.10, overhang=0.3, thick=0.12)
    # 壁心菱形石饰
    for k in range(3):
        lx = (k - 1) * 1.75
        box(f'{name}_med{k}', cx + lx, cy + 0.72, 2.35, 0.82, 0.06, 0.82, M['stone_base'], coll)
        box(f'{name}_medin{k}', cx + lx, cy + 0.75, 2.50, 0.50, 0.04, 0.50, M['stone_wall'], coll)

def make_pond(name, cx, cy, rx, ry, coll, mat=M['water'], z=0.095, seg=72, bridge_x=None):
    def R(a):
        return 1.0 + 0.06 * math.sin(3 * a + 0.7) + 0.035 * math.sin(5 * a)
    verts = [(cx, cy, z)]
    for k in range(seg):
        a = 2 * PI * k / seg
        r = R(a)
        verts.append((cx + math.cos(a) * rx * r, cy + math.sin(a) * ry * r, z))
    faces = [(0, 1 + k, 1 + (k + 1) % seg) for k in range(seg)]
    dg_core.mesh_obj(name, verts, faces, mat, coll)
    # 连续石驳岸：内口贴水面、外口压草地，形成完整池沿而非散落方块
    bw = 0.78
    bverts = []
    for k in range(seg):
        a = 2 * PI * k / seg
        r = R(a)
        ix = cx + math.cos(a) * rx * r
        iy = cy + math.sin(a) * ry * r
        ox = cx + math.cos(a) * (rx * r + bw)
        oy = cy + math.sin(a) * (ry * r + bw * 0.82)
        bverts += [(ix, iy, 0.215), (ox, oy, 0.245), (ix, iy, 0.03), (ox, oy, 0.02)]
    bfaces = []
    for k in range(seg):
        k2 = (k + 1) % seg
        a0 = k * 4; b0 = k2 * 4
        bfaces += [(a0, b0, b0 + 1, a0 + 1), (a0 + 2, a0 + 3, b0 + 3, b0 + 2),
                   (a0, a0 + 2, b0 + 2, b0), (a0 + 1, b0 + 1, b0 + 3, a0 + 3)]
    dg_core.mesh_obj(name + '_Bank', bverts, bfaces, M['stone_wall'], coll)
    # 池沿压顶石分缝（短浅条石，增加砌筑节奏）
    rr = random.Random(88)
    nb = 34
    for k in range(nb):
        a = 2 * PI * (k + 0.5) / nb
        r = R(a)
        px = cx + math.cos(a) * (rx * r + bw * 0.50)
        py = cy + math.sin(a) * (ry * r + bw * 0.42)
        if bridge_x is not None and abs(px - bridge_x) < 2.0:
            continue
        ln = rr.uniform(1.2, 2.2)
        box(f'{name}_Rim{k}', px, py, 0.23, ln, 0.52, 0.075, M['stone_base'], coll, rot=a + PI / 2 + rr.uniform(-0.08, 0.08))

def boulder(name, x, y, sx, sy, sz, mat, coll, seed=0, rot=0.0):
    rr = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    for v in bm.verts:
        f = 0.78 + 0.30 * rr.random() + 0.12 * math.sin(v.co.x * 3.1 + seed)
        v.co.x *= sx * f; v.co.y *= sy * f; v.co.z *= sz * f * (0.85 + 0.20 * rr.random())
    bmesh.ops.translate(bm, vec=(x, y, max(0.02, 0.05 + sz * 0.32)), verts=bm.verts)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me); coll.objects.link(ob)
    ob.rotation_euler = (0, 0, rot)

def potted_shrub(name, x, y, coll, z0=0.05, s=0.60, seed=0):
    """石/瓷盆中的点缀灌木，用来打破大院子空旷感，不挡甬道。"""
    dg_core.lathe(name + '_pot', x, y, [(0.30, z0), (0.42, z0 + 0.36), (0.46, z0 + 0.58), (0.38, z0 + 0.62), (0.34, z0 + 0.56)],
                  M['ceramic'], coll, seg=14, smooth=True, cap_top=True, cap_bottom=True)
    tpl = dg_plants.PLANT_TPL['canopy_shrub']
    dg_core.inst_obj(name + '_leaf', tpl, (x, y, z0 + 0.58 + s * 0.28), (s, s, s * 0.72), (0, 0, seed * 1.37), coll)

def add_blank_plaque(name, cx, cy, z_roof_base, w, d, rot, coll, pw=4.6, ph=0.95):
    """素面匾额：深漆匾心 + 金边，按此前约束不刻字。"""
    px, py = xf(0.0, -(d / 2 + 0.42), cx, cy, rot)
    dg_arch.plaque(name + '_pk', '', px, py, z_roof_base - 0.72, pw, ph, M['plaque'], M['gold'], coll, rot=rot)

def bronze_ding(name, x, y, z0, coll, s=1.0, mat=None):
    """三足铜鼎/香炉。"""
    mat = mat or M['gold']
    for i, (dx, dy) in enumerate([(-0.35, 0.0), (0.35, 0.0), (0.0, -0.35)]):
        dg_core.cyl(f'{name}_leg{i}', x + dx * s, y + dy * s, z0, 0.10 * s, 0.52 * s, mat, coll, seg=8)
    dg_core.lathe(name + '_body', x, y, [(0.26 * s, z0 + 0.50 * s), (0.45 * s, z0 + 0.67 * s), (0.50 * s, z0 + 0.94 * s),
                                        (0.42 * s, z0 + 1.07 * s), (0.47 * s, z0 + 1.15 * s), (0.36 * s, z0 + 0.86 * s),
                                        (0.26 * s, z0 + 0.58 * s)], mat, coll, seg=14, smooth=True)
    # 双耳
    for sx in (-1, 1):
        box(f'{name}_ear{sx}', x + sx * 0.50 * s, y, z0 + 0.98 * s, 0.09 * s, 0.22 * s, 0.26 * s, mat, coll)
    # 鼎中香灰/暗红
    dg_core.cyl(name + '_ash', x, y, z0 + 1.03 * s, 0.37 * s, 0.05 * s, M['stone_wall'], coll, seg=14)

def stone_table_set(name, cx, cy, coll):
    """园中石桌石凳一组。"""
    dg_core.cyl(name + '_base', cx, cy, 0.05, 0.34, 0.68, M['stone_base'], coll, seg=10)
    dg_core.lathe(name + '_top', cx, cy, [(0.34, 0.72), (0.66, 0.76), (0.70, 0.86), (0.64, 0.90)],
                  M['stone_base'], coll, seg=18, smooth=True, cap_top=True)
    for i, (dx, dy) in enumerate([(1.32, 0.0), (-1.32, 0.0), (0.0, 1.32), (0.0, -1.32)]):
        dg_core.lathe(f'{name}_stool{i}', cx + dx, cy + dy, [(0.22, 0.05), (0.30, 0.24), (0.29, 0.46), (0.23, 0.50)],
                      M['stone_base'], coll, seg=12, smooth=True, cap_top=True)

def chuihuamen(name, cx, cy, rot, coll, width=7.0, depth=3.25, h=3.35):
    """内宅垂花门：两主柱、垂莲柱、额枋、双扇朱门半开、青瓦悬山门罩与石台明。"""
    def B(nm, lx, ly, z, sx, sy, sz, mat):
        wx, wy = xf(lx, ly, cx, cy, rot)
        box(f'{name}_{nm}', wx, wy, z, sx, sy, sz, mat, coll, rot=rot)
    def C(nm, lx, ly, z, r, hh, mat, seg=10, r_top=None):
        wx, wy = xf(lx, ly, cx, cy, rot)
        dg_core.cyl(f'{name}_{nm}', wx, wy, z, r, hh, mat, coll, seg=seg, r_top=r_top)
    # 台明与南北踏步
    B('base', 0, 0, 0.02, width + 0.55, depth + 0.45, 0.20, M['stone_base'])
    B('top', 0, 0, 0.215, width + 0.76, depth + 0.66, 0.055, M['stone_pave'])
    B('stepS', 0, -(depth / 2 + 0.68), 0.02, width * 0.62, 0.62, 0.17, M['stone_base'])
    B('stepN', 0, (depth / 2 + 0.68), 0.02, width * 0.62, 0.62, 0.17, M['stone_base'])
    # 四根主柱 + 柱础
    for sx in (-1, 1):
        for sy in (-1, 1):
            lx = sx * (width / 2 - 0.55); ly = sy * (depth / 2 - 0.42)
            C(f'col{sx}{sy}', lx, ly, 0.27, 0.16, h, M['column_red'], seg=12, r_top=0.14)
            C(f'base{sx}{sy}', lx, ly, 0.27, 0.24, 0.16, M['stone_base'], seg=10)
    # 前后额枋、随梁枋
    for sy in (-1, 1):
        B(f'beam{sy}', 0, sy * (depth / 2 - 0.42), 0.27 + h - 0.42, width + 0.15, 0.24, 0.38, M['wood_red'])
        B(f'beam2{sy}', 0, sy * (depth / 2 - 0.42), 0.27 + h - 0.78, width - 0.1, 0.16, 0.18, M['wood_warm'])
    # 垂莲柱（前后各二）与挑檐枋、倒挂楣子
    for sy in (-1, 1):
        ly = sy * (depth / 2 + 0.28)
        for sx in (-1, 1):
            lx = sx * (width / 2 - 0.55)
            C(f'hcol{sy}{sx}', lx, ly, 1.92, 0.125, 1.10, M['column_red'], seg=10)
            wx, wy = xf(lx, ly, cx, cy, rot)
            dg_core.lathe(f'{name}_lotus{sy}{sx}', wx, wy, [(0.02, 1.58), (0.11, 1.66), (0.17, 1.80), (0.12, 1.93), (0.10, 1.98)],
                          M['gold'] if (sx == sy) else M['wood_warm'], coll, seg=10, smooth=True)
        B(f'eaveBeam{sy}', 0, ly, 2.72, width - 0.25, 0.22, 0.26, M['wood_red'])
        # 倒挂楣子：小回纹条与竖棂
        q0x = -width / 2 + 0.72; q1x = width / 2 - 0.72
        B(f'fretTop{sy}', 0, ly - sy * 0.02, 2.48, width - 1.6, 0.06, 0.09, M['wood_warm'])
        for k in range(7):
            lx = q0x + (q1x - q0x) * (k + 0.5) / 7
            B(f'fretV{sy}{k}', lx, ly - sy * 0.02, 2.18, 0.055, 0.055, 0.34, M['wood_warm'])
        B(f'fretBot{sy}', 0, ly - sy * 0.02, 2.14, width - 1.6, 0.06, 0.08, M['wood_warm'])
    # 两侧花板（位于门框与主柱之间的边跨，不侵入门扇开启范围）：槛墙 + 绿屏心 + 木棂
    for sx in (-1, 1):
        lx = sx * (width / 2 - 1.17)
        B(f'sideBase{sx}', lx, 0, 0.27, 0.98, 0.18, 0.55, M['wood_dark'])
        B(f'sidePanel{sx}', lx, 0, 0.82, 0.86, 0.08, 1.85, M['fabric_teal'])
        B(f'sideFrameT{sx}', lx, 0, 2.60, 1.02, 0.16, 0.16, M['wood_red'])
        for dx in (-0.42, 0.0, 0.42):
            B(f'sideMull{sx}{dx}', lx + dx, 0, 0.82, 0.070, 0.14, 1.86, M['wood_red'])
        for dz in (1.35, 1.85, 2.32):
            B(f'sideRail{sx}{dz}', lx, 0, dz, 0.90, 0.12, 0.06, M['wood_red'])
    # 门槛石 & 门簪/门框
    B('sill', 0, 0, 0.27, 3.2, 0.24, 0.26, M['stone_base'])
    for sx in (-1, 1):
        B(f'doorJamb{sx}', sx * 1.62, 0, 0.27, 0.20, 0.24, 2.72, M['wood_red'])
        B(f'doorTop{sx}', sx * 1.62, 0, 2.92, 0.34, 0.30, 0.26, M['wood_dark'])
    B('doorLintel', 0, 0, 2.78, 3.48, 0.24, 0.26, M['wood_red'])
    # 双扇朱漆大门半开（向内开启约 68°），门钉与铺首
    door_w = 1.47; door_h = 2.38; ang_open = math.radians(68)
    for sx in (-1, 1):
        hinge_lx = sx * 1.48
        # 左扇向内(+y)摆 +x 方向；右扇向内摆 -x 方向
        if sx < 0:
            dirx, diry = math.cos(ang_open), math.sin(ang_open)
            leaf_ang = ang_open
        else:
            dirx, diry = -math.cos(ang_open), math.sin(ang_open)
            leaf_ang = PI - ang_open
        mid_lx = hinge_lx + dirx * door_w / 2
        mid_ly = diry * door_w / 2
        wx, wy = xf(mid_lx, mid_ly, cx, cy, rot)
        box(f'{name}_leaf{sx}', wx, wy, 0.34, door_w - 0.05, 0.085, door_h, M['column_red'], coll, rot=rot + leaf_ang)
        # 门钉 3×4：沿门扇局部方向排布
        for c_ in range(3):
            for r_ in range(4):
                along = (c_ - 1) * 0.38 + 0.06
                lx = hinge_lx + dirx * (door_w / 2 + along) - diry * (-0.05)
                ly = diry * (door_w / 2 + along) + dirx * (-0.05)
                wx, wy = xf(lx, ly, cx, cy, rot)
                box(f'{name}_stud{sx}_{c_}_{r_}', wx, wy, 0.66 + r_ * 0.45, 0.072, 0.075, 0.072, M['gold'], coll, rot=rot + leaf_ang)
        # 铺首衔环
        lx = hinge_lx + dirx * (door_w * 0.72) - diry * (-0.07)
        ly = diry * (door_w * 0.72) + dirx * (-0.07)
        wx, wy = xf(lx, ly, cx, cy, rot)
        dg_core.cyl(f'{name}_knocker{sx}', wx, wy, 1.55, 0.105, 0.055, M['gold'], coll, seg=10, rot=rot + leaf_ang)
    # 门罩：小青瓦悬山，脊沿门宽方向
    p0 = xf(-(width / 2 + 0.45), 0, cx, cy, rot)
    p1 = xf((width / 2 + 0.45), 0, cx, cy, rot)
    dg_arch.gable_strip_roof(name + '_roof', p0, p1, 3.42, depth + 1.15, 1.40, M['roof'], M['roof_dark'], M['wood_red'], coll,
                             upturn=0.28, overhang=0.42, thick=0.12)
    # 门罩山花下木枋
    B('roofBeam', 0, 0, 3.20, width + 0.7, 0.20, 0.24, M['wood_dark'])
    # 木山花板（封住悬山两端，免露屋顶空腔）
    for sx in (-1, 1):
        gx = sx * (width / 2 + 0.30)
        vs = []
        for yy, zz in [(-(depth / 2 + 0.52), 3.54), ((depth / 2 + 0.52), 3.54), (0.0, 4.78)]:
            wx, wy = xf(gx, yy, cx, cy, rot)
            vs.append((wx, wy, zz))
        dg_core.mesh_obj(f'{name}_gableBoard{sx}', vs, [(0, 1, 2)], M['wood_red'], coll)
        # 悬鱼小金饰
        wx, wy = xf(gx + sx * 0.03, 0.0, cx, cy, rot)
        dg_core.cyl(f'{name}_xuanyu{sx}', wx, wy, 3.92, 0.10, 0.05, M['gold'], coll, seg=8, rot=PI / 4)

def upper_balcony(name, cx, cy, zf, w, d, col_h, rot, coll, skirt_h=1.0, ring=1.0):
    """楼阁上层木回廊：在重檐上层墙外挑出木楼板、栏杆与垂柱，令后罩楼/天香楼读作真正的“楼”。"""
    z_up = zf + col_h + 0.34 + skirt_h + 0.55
    floor_z = z_up + 0.10
    wi, di = w - 1.4, d - 1.4
    def B(nm, lx, ly, z, sx, sy, sz, mat):
        wx, wy = xf(lx, ly, cx, cy, rot)
        box(f'{name}_{nm}', wx, wy, z, sx, sy, sz, mat, coll, rot=rot)
    # 木楼板三面回廊（前、左、右）；后侧紧贴后墙不挑
    B('floorF', 0, -(di / 2) - ring / 2, floor_z, w - 0.15, ring, 0.14, M['wood_warm'])
    B('floorL', -(wi / 2) - ring / 2, 0, floor_z, ring, di, 0.14, M['wood_warm'])
    B('floorR', (wi / 2) + ring / 2, 0, floor_z, ring, di, 0.14, M['wood_warm'])
    # 楼层压边枋
    B('beamF', 0, -(di / 2) - ring + 0.08, floor_z - 0.15, w - 0.15, 0.17, 0.25, M['wood_red'])
    B('beamL', -(wi / 2) - ring + 0.08, 0, floor_z - 0.15, 0.17, di + 0.2, 0.25, M['wood_red'])
    B('beamR', (wi / 2) + ring - 0.08, 0, floor_z - 0.15, 0.17, di + 0.2, 0.25, M['wood_red'])
    # 栏杆
    rail_h = 0.86
    xl = -(wi / 2) - ring + 0.10; xr = (wi / 2) + ring - 0.10; yf = -(di / 2) - ring + 0.10; yb = (di / 2) + 0.05
    def railing(nm, x0, y0, x1, y1):
        L = math.hypot(x1 - x0, y1 - y0); n = max(2, int(round(L / 1.55)))
        ang = math.atan2(y1 - y0, x1 - x0)
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        wx, wy = xf(mx, my, cx, cy, rot)
        box(f'{name}_top{nm}', wx, wy, floor_z + 0.14 + rail_h, L, 0.10, 0.09, M['wood_red'], coll, rot=rot + ang)
        box(f'{name}_bot{nm}', wx, wy, floor_z + 0.24, L, 0.07, 0.07, M['wood_red'], coll, rot=rot + ang)
        for k in range(n + 1):
            t = k / n; px = x0 + (x1 - x0) * t; py = y0 + (y1 - y0) * t
            wx, wy = xf(px, py, cx, cy, rot)
            box(f'{name}_post{nm}{k}', wx, wy, floor_z + 0.14, 0.12, 0.12, rail_h + 0.15, M['wood_dark'], coll, rot=rot)
        for k in range(n):
            for j in range(3):
                t = (k + (j + 1) / 4) / n; px = x0 + (x1 - x0) * t; py = y0 + (y1 - y0) * t
                wx, wy = xf(px, py, cx, cy, rot)
                box(f'{name}_bal{nm}{k}_{j}', wx, wy, floor_z + 0.25, 0.055, 0.055, rail_h - 0.14, M['wood_warm'], coll, rot=rot)
    railing('F', xl, yf, xr, yf)
    railing('L', xl, yb, xl, yf)
    railing('R', xr, yf, xr, yb)
    # 挑檐垂柱/斜撑：沿前沿与两侧
    nb = max(3, int(w / 2.4))
    for k in range(nb):
        lx = -(w / 2 - 0.9) + (w - 1.8) * k / (nb - 1)
        B(f'brkF{k}', lx, -(di / 2) - ring + 0.16, floor_z - 0.62, 0.19, 0.42, 0.48, M['wood_dark'])
    for sy in (-1, 1):
        for k in range(2):
            ly = (di / 2 - 0.5) * (k - 0.5) * 1.6
            B(f'brkL{sy}{k}', -(wi / 2) - ring + 0.16, ly, floor_z - 0.62, 0.38, 0.19, 0.48, M['wood_dark'])
            B(f'brkR{sy}{k}', (wi / 2) + ring - 0.16, ly, floor_z - 0.62, 0.38, 0.19, 0.48, M['wood_dark'])
    # 上层侧墙 / 后墙格扇窗：打破大面积空白粉壁，同时保持木构楼阁的层级
    for sx in (-1, 1):
        n = max(2, int(di / 2.8))
        for k in range(n):
            ly = -di / 2 + di * (k + 0.5) / n
            B(f'upwinS{sx}{k}', sx * (wi / 2 + 0.02), ly, floor_z + 0.55, 0.08, 1.35, 1.32, M['wood_red'])
            B(f'uppaperS{sx}{k}', sx * (wi / 2 + 0.068), ly, floor_z + 0.64, 0.03, 1.15, 1.14, M['paper_lit'])
            for j in (-0.30, 0.0, 0.30):
                B(f'upbarS{sx}{k}{j}', sx * (wi / 2 + 0.09), ly + j, floor_z + 0.64, 0.025, 0.05, 1.14, M['wood_red'])
            for zz in (0.98, 1.42):
                B(f'upbarSH{sx}{k}{zz}', sx * (wi / 2 + 0.09), ly, floor_z + zz, 0.025, 1.15, 0.05, M['wood_red'])
    n = max(2, int(wi / 3.2))
    for k in range(n):
        lx = -wi / 2 + wi * (k + 0.5) / n
        B(f'upwinB{k}', lx, di / 2 + 0.02, floor_z + 0.55, 1.38, 0.08, 1.32, M['wood_red'])
        B(f'uppaperB{k}', lx, di / 2 + 0.068, floor_z + 0.64, 1.18, 0.03, 1.14, M['paper_lit'])
        for j in (-0.30, 0.0, 0.30):
            B(f'upbarB{k}{j}', lx + j, di / 2 + 0.09, floor_z + 0.64, 0.05, 0.025, 1.14, M['wood_red'])
        for zz in (0.98, 1.42):
            B(f'upbarBH{k}{zz}', lx, di / 2 + 0.09, floor_z + zz, 1.18, 0.025, 0.05, M['wood_red'])
    # 回廊前檐小灯笼三盏
    for k, lx in enumerate([-(wi / 2) + 0.45, 0.0, (wi / 2) - 0.45]):
        wx, wy = xf(lx, yf - 0.05, cx, cy, rot)
        dg_arch.lantern(f'{name}_balcLan{k}', wx, wy, floor_z + 1.14, 0.34, M['lantern_red'], coll, M['gold'], tassel=False)

# ---------- 地形 / 街道 ----------
box('NR_Ground', 0, -20, -0.4, 560, 380, 0.4, M['terrain'], C_GROUND)
# 宁荣街：东西向 16m 宽，x -170..160，y -91..-75
walk_box('NR_Jie_Pave', -170, 160, -91, -75, -0.10, 0.15, M['stone_pave'], C_STREET)  # 顶 0.05
walk_box('NR_Jie_EdgeN', -170, 160, -75.45, -75.0, 0.05, 0.025, M['stone_base'], C_STREET)
walk_box('NR_Jie_EdgeS', -170, 160, -91.0, -90.55, 0.05, 0.025, M['stone_base'], C_STREET)
# 街道石板分缝（顺着街道的浅色石带 + 横向接缝）
for k in range(-38, 40):
    x = k * 4.5
    walk_box(f'NR_Jie_SeamX{k}', x - 0.035, x + 0.035, -90.55, -75.45, 0.052, 0.012, M['stone_wall'], C_STREET)
for y in (-86.5, -80.5):
    walk_box(f'NR_Jie_SeamY{int(y)}', -170, 160, y - 0.035, y + 0.035, 0.052, 0.012, M['stone_wall'], C_STREET)
# 人行道：北侧 y -75..-70.5；南侧 y -96..-91；夹道地面 x -6..6 y -70.5..95
walk_box('NR_Sidewalk_N', -170, 160, -75.0, -70.5, -0.02, 0.075, M['stone_base'], C_STREET)
walk_box('NR_Sidewalk_S', -170, 160, -96.0, -91.0, -0.02, 0.075, M['stone_base'], C_STREET)
walk_box('NR_Alley', -6.0, 6.0, -70.5, 95.0, -0.02, 0.06, M['stone_pave'], C_STREET)

# 两府基地：砖墁院内地面
walk_box('NR_Rong_Ground', -138, -6, -70.5, 88, -0.15, 0.19, M['brick'], C_GROUND)   # 顶 0.04
walk_box('NR_Ning_Ground', 6, 126, -70.5, 80, -0.15, 0.19, M['brick'], C_GROUND)     # 顶 0.04

# ---------- 府门前影壁、石狮、路灯 ----------
screen_wall('RGF_Yingbi', -72, -94.0, 22.0, coll=C_STREET)
screen_wall('NGF_Yingbi', 66, -94.0, 22.0, coll=C_STREET)
for sx in (-1, 1):
    stone_lion(f'RGF_Lion{sx}', -72 + sx * 12.6, -73.0, M['stone_base'], C_GATE, s=1.0)
    stone_lion(f'NGF_Lion{sx}', 66 + sx * 12.6, -73.0, M['stone_base'], C_GATE, s=1.0)
    # 上马石
    box(f'RGF_HorseStone{sx}', -72 + sx * 17.0, -72.9, 0.05, 1.6, 0.85, 0.55, M['stone_base'], C_GATE, rot=0.0)
    box(f'NGF_HorseStone{sx}', 66 + sx * 17.0, -72.9, 0.05, 1.6, 0.85, 0.55, M['stone_base'], C_GATE, rot=0.0)
for i, x in enumerate([-148, -128, -108, -88, -52, -32, -12, 10, 30, 48, 86, 106, 126, 144]):
    dg_arch.stone_lamp(f'NR_Lamp_S{i}', x, -93.4, 0.05, 0.85, M['stone'], M['lantern'], C_STREET, light_energy=0)
for i, x in enumerate([-140, -116, -96, -48, -28, -4, 16, 36, 88, 112, 134]):
    dg_arch.stone_lamp(f'NR_Lamp_N{i}', x, -73.1, 0.05, 0.72, M['stone'], M['lantern'], C_STREET, light_energy=0)

# 宁荣街南侧铺面（面北，红柱格窗、青瓦铺面，丰富长街界面）
walk_box('NR_ShopLane', -165, 156, -103.8, -96.2, -0.05, 0.10, M['brick'], C_STREET)
SHOPS = [(-147, 24, 'gable'), (-121, 24, 'gable'), (-97, 22, 'gable'), (-49, 22, 'gable'),
         (-23, 24, 'hip'), (3, 22, 'gable'), (89, 22, 'gable'), (113, 24, 'hip'), (138, 22, 'gable')]
for i, (sx, sw, rf) in enumerate(SHOPS):
    call_hall(f'NR_Shop{i}', sx, -99.2, sw, 7.0, 0.05, PI, C_STREET, bays=5, col_h=3.0, roof=rf, roof_h=2.25,
              platform_h=0.34, open_front=False, lanterns=0, lit=True, steps_w=3.8)
    # 门前灯杆/幌子座（素面木牌，不刻字）
    if i % 2 == 0:
        box(f'NR_ShopSign{i}', sx, -95.0, 0.05, 0.22, 0.22, 3.4, M['wood_dark'], C_STREET)
        box(f'NR_ShopBoard{i}', sx, -94.85, 2.35, 0.78, 0.08, 1.05, M['wood_warm'], C_STREET)

# ---------- 围墙 ----------
WALL_H = 4.2
# 荣国府外墙（南墙留大门 -81.2..-62.8；东墙即夹道西壁，北墙、西墙完整）
build_wall('RGF_Wall_FrontW', (-138, -70.5), (-81.2, -70.5), 0, WALL_H, 0.95, M, C_RW)
build_wall('RGF_Wall_FrontE', (-62.8, -70.5), (-6, -70.5), 0, WALL_H, 0.95, M, C_RW)
build_wall('RGF_Wall_West', (-138, -70.5), (-138, 88), 0, WALL_H, 0.95, M, C_RW)
build_wall('RGF_Wall_East', (-6, -70.5), (-6, 88), 0, WALL_H, 0.95, M, C_RW)
build_wall('RGF_Wall_North', (-138, 88), (-6, 88), 0, WALL_H, 0.95, M, C_RW)
# 宁国府外墙（南墙留大门 57.2..74.8）
build_wall('NGF_Wall_FrontW', (6, -70.5), (57.2, -70.5), 0, WALL_H, 0.95, M, C_NW)
build_wall('NGF_Wall_FrontE', (74.8, -70.5), (126, -70.5), 0, WALL_H, 0.95, M, C_NW)
build_wall('NGF_Wall_West', (6, -70.5), (6, 80), 0, WALL_H, 0.95, M, C_NW)
build_wall('NGF_Wall_East', (126, -70.5), (126, 80), 0, WALL_H, 0.95, M, C_NW)
build_wall('NGF_Wall_North', (6, 80), (126, 80), 0, WALL_H, 0.95, M, C_NW)
# 夹道北端封墙 + 小后门
build_wall('NR_Alley_EndW', (-6, 80), (-1.2, 80), 0, WALL_H, 0.8, M, C_RW, detail=False)
build_wall('NR_Alley_EndE', (1.2, 80), (6, 80), 0, WALL_H, 0.8, M, C_NW, detail=False)
# 夹道南口小门柱
for sx in (-6, 6):
    box(f'NR_AlleyGatePost{sx}', sx, -70.5, 0, 1.0, 1.2, 4.6, M['stone_wall'], C_STREET)

# ============================================================
#                          荣 国 府
# ============================================================
# 大门
zf_gate, apex_gate = dg_arch.main_gate('RGF_MainGate', -72, -65, 18, 11, 0, M, C_GATE, plaque_text='')
# 前院倒座房（面向北）
call_hall('RGF_DaozuoW', -102, -63.0, 26, 7.0, 0, PI, C_RA, bays=5, col_h=3.0, roof='gable', roof_h=2.2,
          platform_h=0.35, open_front=False, lanterns=0, lit=False, add_steps=True, steps_w=4.0)
call_hall('RGF_DaozuoE', -42, -63.0, 26, 7.0, 0, PI, C_RA, bays=5, col_h=3.0, roof='gable', roof_h=2.2,
          platform_h=0.35, open_front=False, lanterns=0, lit=False, add_steps=True, steps_w=4.0)
# 前院甬道
walk_box('RGF_FrontPath', -75.6, -68.4, -57.0, -40.4, 0.04, 0.04, M['stone_base'], C_RA)
for k in range(-14, 0):
    walk_box(f'RGF_FrontPathSeam{k}', -75.6, -68.4, k * 1.2 - 0.03, k * 1.2 + 0.03, 0.08, 0.012, M['stone_wall'], C_RA)
# 座凳/树池在倒座房前
for sx, cx0 in ((-1, -102), (1, -42)):
    walk_box(f'RGF_DaozuoApron{sx}', cx0 - 14, cx0 + 14, -59.5, -57.5, 0.04, 0.10, M['stone_base'], C_RA)
# 仪门
dg_arch.main_gate('RGF_Yimen', -72, -34.0, 12, 7, 0, M, C_GATE, plaque_text='')
# 仪门分隔墙（y=-34），留西/东跨院月洞门（x=-120、-24）
for nm, x0, x1 in [('A', -138, -123.4), ('B', -116.6, -79.0), ('C', -65.0, -27.4), ('D', -20.6, -6.0)]:
    build_wall(f'RGF_DivWall_{nm}', (x0, -34.0), (x1, -34.0), 0, 3.5, 0.72, M, C_RW, detail=True)
chuihuamen('RGF_ChuiHua_W', -120, -34.0, 0, C_RW)
chuihuamen('RGF_ChuiHua_E', -24, -34.0, 0, C_RW)

# 中轴主院：铺地与甬道
walk_box('RGF_MainCourt_Pave', -100.3, -43.7, -32.2, 13.0, 0.04, 0.08, M['stone_pave'], C_RA)
walk_box('RGF_MainPath', -75.8, -68.2, -32.0, 8.0, 0.125, 0.03, M['stone_base'], C_RA)
# 十字甬道通向东西厢房
walk_box('RGF_CrossPath', -100.3, -43.7, -14.0, -10.6, 0.12, 0.03, M['stone_base'], C_RA)

# 主院石板分缝（浅凹深缝，打破大面积平涂灰）
for k in range(9):
    xx = -96.0 + k * 6.0
    box(f'RGF_CourtSeamX{k}', xx, -9.6, 0.118, 0.055, 44.0, 0.012, M['stone_wall'], C_RA)
for k in range(7):
    yy = -30.0 + k * 6.0
    box(f'RGF_CourtSeamY{k}', -72, yy, 0.118, 55.6, 0.055, 0.012, M['stone_wall'], C_RA)

# 东西厢房
call_hall('RGF_XiangW', -109, -4.0, 24, 10, 0, PI / 2, C_RA, bays=5, col_h=3.7, roof='gable', roof_h=2.6,
          platform_h=0.5, open_front=False, lanterns=0, lit=True, steps_w=4.5)
call_hall('RGF_XiangE', -35, -4.0, 24, 10, 0, -PI / 2, C_RA, bays=5, col_h=3.7, roof='gable', roof_h=2.6,
          platform_h=0.5, open_front=False, lanterns=0, lit=True, steps_w=4.5)
# 抄手游廊（沿主院两侧，从仪门北侧折向荣禧堂月台两翼）
dg_arch.corridor('RGF_CorrW', [(-100, -29.5), (-100, 9.2), (-91.8, 12.6)], M, C_RA, width=2.8, col_h=2.9, z=0.06, spacing=3.4)
dg_arch.corridor('RGF_CorrE', [(-44, -29.5), (-44, 9.2), (-52.2, 12.6)], M, C_RA, width=2.8, col_h=2.9, z=0.06, spacing=3.4)

# 荣禧堂（中轴正堂，重檐歇山）
zf, ze = call_hall('RGF_RongXiHall', -72, 23.0, 38, 17, 0, 0, C_RA, bays=7, col_h=5.6, roof='hip', roof_h=4.9,
                   platform_h=1.25, open_front=True, lanterns=4, lit=True, double_eave=True, skirt_h=1.05,
                   interior=True, steps_w=10.0, add_steps=True)
furnish_hall('RGF_RongXiHall', -72, 23.0, zf, 38, 17, 0, C_RA, accent='teal')
add_blank_plaque('RGF_RongXiHall', -72, 23.0, 7.19, 38, 17, 0, C_RA, pw=5.6)
# 月台：在荣禧堂正前方加出 26×5.0 石台、栏杆、台阶，与台基同高 1.25
MZ = 1.25
walk_box('RGF_Yuetai', -85.0, -59.0, 8.2, 13.5, 0.0, MZ, M['stone_base'], C_RA)
walk_box('RGF_YuetaiTop', -85.35, -58.65, 8.05, 13.45, MZ - 0.02, 0.10, M['stone_pave'], C_RA)
dg_arch.steps('RGF_YuetaiSteps', -72, 8.2, MZ + 0.08, 10.0, 5, MZ / 5.0, 0.42, M['stone'], C_RA)
dg_arch.stone_railing('RGF_YuetaiRailW', (-85.0, 8.2), (-85.0, 13.2), MZ + 0.08, M['stone_base'], C_RA, height=0.92)
dg_arch.stone_railing('RGF_YuetaiRailE', (-59.0, 8.2), (-59.0, 13.2), MZ + 0.08, M['stone_base'], C_RA, height=0.92)
dg_arch.stone_railing('RGF_YuetaiRailSW', (-85.0, 8.2), (-77.0, 8.2), MZ + 0.08, M['stone_base'], C_RA, height=0.92)
dg_arch.stone_railing('RGF_YuetaiRailSE', (-67.0, 8.2), (-59.0, 8.2), MZ + 0.08, M['stone_base'], C_RA, height=0.92)
# 月台前铜鼎/香炉一对（简式三足了）
for sx in (-1, 1):
    bx, by = -72 + sx * 10.8, 6.2
    dg_core.cyl(f'RGF_DingLeg{sx}a', bx - 0.35, by, 0.05, 0.10, 0.52, M['gold'], C_RA, seg=8)
    dg_core.cyl(f'RGF_DingLeg{sx}b', bx + 0.35, by, 0.05, 0.10, 0.52, M['gold'], C_RA, seg=8)
    dg_core.cyl(f'RGF_DingLeg{sx}c', bx, by - 0.35, 0.05, 0.10, 0.52, M['gold'], C_RA, seg=8)
    dg_core.lathe(f'RGF_Ding{sx}', bx, by, [(0.26, 0.55), (0.46, 0.72), (0.50, 1.02), (0.42, 1.14), (0.46, 1.22), (0.36, 0.92), (0.26, 0.62)],
                  M['gold'], C_RA, seg=14, smooth=True)

# 后院：院墙 y=38 带月洞门 + 后罩楼
for nm, x0, x1 in [('W', -96.0, -75.6), ('M', -68.4, -48.0)]:
    build_wall(f'RGF_RearDiv_{nm}', (x0, 38.0), (x1, 38.0), 0, 3.4, 0.68, M, C_RW, detail=False)
dg_arch.moon_wall('RGF_RearMoon', -72, 38.0, 0, 7.2, 4.1, 0.68, 1.55, M, C_RW)
walk_box('RGF_RearPath', -75.2, -68.8, 33.5, 63.0, 0.04, 0.06, M['stone_base'], C_RA)
zf_r, ze_r = call_hall('RGF_HouzhaoLou', -72, 70.5, 34, 12.5, 0, 0, C_RA, bays=7, col_h=4.3, roof='hip', roof_h=4.0,
                       platform_h=0.95, open_front=True, lanterns=4, lit=True, double_eave=True, skirt_h=0.85,
                       interior=True, steps_w=8.0)
furnish_hall('RGF_HouzhaoLou', -72, 70.5, zf_r, 34, 12.5, 0, C_RA, accent='red')
add_blank_plaque('RGF_HouzhaoLou', -72, 70.5, 5.59, 34, 12.5, 0, C_RA, pw=5.0)
upper_balcony('RGF_HouzhaoLou', -72, 70.5, 0.95, 34, 12.5, 4.3, 0, C_RA, skirt_h=0.85)
# 后罩楼两侧后罩房（沿北墙）
call_hall('RGF_BackW', -116, 78.0, 26, 8.5, 0, PI, C_RA, bays=5, col_h=3.2, roof='gable', roof_h=2.4,
          platform_h=0.45, open_front=False, lanterns=0, lit=False, steps_w=4.2)
call_hall('RGF_BackE', -28, 78.0, 26, 8.5, 0, PI, C_RA, bays=5, col_h=3.2, roof='gable', roof_h=2.4,
          platform_h=0.45, open_front=False, lanterns=0, lit=False, steps_w=4.2)

# 荣国府西路·贾母院（x=-120 轴）
call_hall('RGF_Jiamu_Zheng', -120, 11.0, 24, 12, 0, 0, C_RA, bays=5, col_h=4.4, roof='hip', roof_h=3.8,
          platform_h=0.85, open_front=True, lanterns=2, lit=True, interior=True, steps_w=7.5)
furnish_hall('RGF_Jiamu_Zheng', -120, 11.0, 0.85, 24, 12, 0, C_RA, accent='teal')
add_blank_plaque('RGF_Jiamu_Zheng', -120, 11.0, 5.59, 24, 12, 0, C_RA, pw=4.8)
walk_box('RGF_JiamuPath', -123.2, -116.8, -32.0, 0.6, 0.04, 0.05, M['stone_base'], C_RA)
# 贾母院前院东西厢房
call_hall('RGF_Jiamu_XiangW', -133.0, -13.0, 16, 6.8, 0, PI / 2, C_RA, bays=3, col_h=3.3, roof='gable', roof_h=2.1,
          platform_h=0.42, open_front=False, lanterns=0, lit=True, steps_w=3.5)
call_hall('RGF_Jiamu_XiangE', -107.0, -13.0, 16, 6.8, 0, -PI / 2, C_RA, bays=3, col_h=3.3, roof='gable', roof_h=2.1,
          platform_h=0.42, open_front=False, lanterns=0, lit=True, steps_w=3.5)
# 贾母院后罩房
call_hall('RGF_Jiamu_Hou', -120, 35.0, 26, 9.5, 0, 0, C_RA, bays=5, col_h=3.6, roof='gable', roof_h=2.6,
          platform_h=0.55, open_front=False, lanterns=0, lit=True, steps_w=4.8)
# 贾母院与主院之间短廊（x=-107? 与月洞门/正房相接，留出穿行）
dg_arch.corridor('RGF_Jiamu_Corr', [(-113.5, -30.0), (-113.5, 3.1)], M, C_RA, width=2.3, col_h=2.65, z=0.05, spacing=3.2, lanterns=False)

# 荣国府东路·王夫人/凤姐院（x=-24 轴）
call_hall('RGF_EastRoad_Zheng', -24, 9.0, 22, 10.5, 0, 0, C_RA, bays=5, col_h=4.1, roof='hip', roof_h=3.5,
          platform_h=0.78, open_front=True, lanterns=2, lit=True, interior=True, steps_w=7.0)
furnish_hall('RGF_EastRoad_Zheng', -24, 9.0, 0.78, 22, 10.5, 0, C_RA, accent='red')
add_blank_plaque('RGF_EastRoad_Zheng', -24, 9.0, 5.22, 22, 10.5, 0, C_RA, pw=4.4)
walk_box('RGF_EastPath', -26.8, -21.2, -32.0, -0.8, 0.04, 0.05, M['stone_base'], C_RA)
call_hall('RGF_East_XiangW', -37.0, -14.0, 14, 6.4, 0, PI / 2, C_RA, bays=3, col_h=3.2, roof='gable', roof_h=2.0,
          platform_h=0.4, open_front=False, lanterns=0, lit=True, steps_w=3.2)
call_hall('RGF_East_XiangE', -10.0, -14.0, 14, 6.4, 0, -PI / 2, C_RA, bays=3, col_h=3.2, roof='gable', roof_h=2.0,
          platform_h=0.4, open_front=False, lanterns=0, lit=True, steps_w=3.2)
call_hall('RGF_East_Hou', -24, 32.0, 24, 9.2, 0, 0, C_RA, bays=5, col_h=3.5, roof='gable', roof_h=2.5,
          platform_h=0.52, open_front=False, lanterns=0, lit=True, steps_w=4.5)

# 荣国府东北角·梨香院（x=-24 轴，y 42..82；前有月洞墙）
for nm, x0, x1 in [('W', -42.0, -27.4), ('E', -20.6, -6.0)]:
    build_wall(f'RGF_Lixiang_Div{nm}', (x0, 42.0), (x1, 42.0), 0, 3.4, 0.68, M, C_RW, detail=False)
dg_arch.moon_wall('RGF_Lixiang_Moon', -24, 42.0, 0, 6.8, 4.1, 0.68, 1.55, M, C_RW)
call_hall('RGF_Lixiang_Zheng', -24, 68.0, 20, 9.0, 0, 0, C_RA, bays=5, col_h=3.5, roof='gable', roof_h=2.5,
          platform_h=0.55, open_front=False, lanterns=2, lit=True, steps_w=4.5)
add_blank_plaque('RGF_Lixiang_Zheng', -24, 68.0, 4.39, 20, 9.0, 0, C_RA, pw=4.2)
walk_box('RGF_LixiangPath', -26.5, -21.5, 43.2, 62.2, 0.04, 0.05, M['stone_base'], C_RA)
# 梨香院角门（东墙开小门洞示意：门外贴石框+门枕）
box('RGF_CornerGate_L', -5.45, 78.0, 0, 0.55, 2.9, 3.3, M['stone_wall'], C_RW)
box('RGF_CornerGate_R', -5.45, 78.0, 0, 0.55, 0.4, 3.3, M['stone_wall'], C_RW)

# ============================================================
#                          宁 国 府
# ============================================================
dg_arch.main_gate('NGF_MainGate', 66, -65, 18, 11, 0, M, C_GATE, plaque_text='')
# 前院倒座房
call_hall('NGF_DaozuoW', 30, -63.0, 26, 7.0, 0, PI, C_NA, bays=5, col_h=3.0, roof='gable', roof_h=2.2,
          platform_h=0.35, open_front=False, lanterns=0, lit=False, steps_w=4.0)
call_hall('NGF_DaozuoE', 102, -63.0, 26, 7.0, 0, PI, C_NA, bays=5, col_h=3.0, roof='gable', roof_h=2.2,
          platform_h=0.35, open_front=False, lanterns=0, lit=False, steps_w=4.0)
walk_box('NGF_FrontPath', 62.4, 69.6, -57.0, -40.4, 0.04, 0.04, M['stone_base'], C_NA)
for k in range(-14, 0):
    walk_box(f'NGF_FrontPathSeam{k}', 62.4, 69.6, k * 1.2 - 0.03, k * 1.2 + 0.03, 0.08, 0.012, M['stone_wall'], C_NA)
# 仪门
dg_arch.main_gate('NGF_Yimen', 66, -34.0, 12, 7, 0, M, C_GATE, plaque_text='')
# 仪门分隔墙（y=-34），留西/东跨院月洞门（x=24、108）
for nm, x0, x1 in [('A', 6.0, 20.6), ('B', 27.4, 59.0), ('C', 73.0, 104.6), ('D', 111.4, 126.0)]:
    build_wall(f'NGF_DivWall_{nm}', (x0, -34.0), (x1, -34.0), 0, 3.5, 0.72, M, C_NW, detail=True)
chuihuamen('NGF_ChuiHua_W', 24, -34.0, 0, C_NW)
chuihuamen('NGF_ChuiHua_E', 108, -34.0, 0, C_NW)

# 中轴主院铺地
walk_box('NGF_MainCourt_Pave', 39.7, 92.3, -32.2, 4.6, 0.04, 0.08, M['stone_pave'], C_NA)
walk_box('NGF_MainPath', 62.2, 69.8, -32.0, 3.8, 0.125, 0.03, M['stone_base'], C_NA)
walk_box('NGF_CrossPath', 39.7, 92.3, -14.0, -10.6, 0.12, 0.03, M['stone_base'], C_NA)

for k in range(9):
    xx = 42.0 + k * 6.0
    box(f'NGF_CourtSeamX{k}', xx, -13.8, 0.118, 0.055, 36.4, 0.012, M['stone_wall'], C_NA)
for k in range(6):
    yy = -29.0 + k * 6.0
    box(f'NGF_CourtSeamY{k}', 66, yy, 0.118, 51.8, 0.055, 0.012, M['stone_wall'], C_NA)

# 东西路前院厢房（各两座，分列甬道两侧；修正旧版大厢房压住正房与甬道的碰撞）
for _nm, _cx, _cy, _rot in [
    ('NGF_WestCourt_XiangW', 13.2, -8.5, PI / 2),
    ('NGF_WestCourt_XiangE', 33.2, -8.5, -PI / 2),
    ('NGF_EastCourt_XiangW', 98.8, -8.5, PI / 2),
    ('NGF_EastCourt_XiangE', 118.8, -8.5, -PI / 2),
]:
    call_hall(_nm, _cx, _cy, 16, 6.6, 0, _rot, C_NA, bays=3, col_h=3.1, roof='gable', roof_h=2.1,
              platform_h=0.42, open_front=False, lanterns=0, lit=True, steps_w=3.6)
dg_arch.corridor('NGF_CorrW', [(40, -29.5), (40, -0.5), (47.2, 4.2)], M, C_NA, width=2.8, col_h=2.9, z=0.06, spacing=3.4)
dg_arch.corridor('NGF_CorrE', [(92, -29.5), (92, -0.5), (84.8, 4.2)], M, C_NA, width=2.8, col_h=2.9, z=0.06, spacing=3.4)

# 宁国府大厅（正厅，七间重檐）
zf, ze = call_hall('NGF_Dating', 66, 18.0, 36, 16, 0, 0, C_NA, bays=7, col_h=5.2, roof='hip', roof_h=4.6,
                   platform_h=1.15, open_front=True, lanterns=4, lit=True, double_eave=True, skirt_h=1.0,
                   interior=True, steps_w=10.0)
furnish_hall('NGF_Dating', 66, 18.0, zf, 36, 16, 0, C_NA, accent='red')
add_blank_plaque('NGF_Dating', 66, 18.0, 6.69, 36, 16, 0, C_NA, pw=5.6)
# 大厅前院铜鼎一对（分列甬道两侧，不压铺地拼缝与通道）
for i, dx in enumerate((59.0, 73.0)):
    box(f'NGF_Court_DingBase{i}', dx, -1.5, 0.045, 1.15, 1.15, 0.44, M['stone_base'], C_NA)
    bronze_ding(f'NGF_Court_Ding{i}', dx, -1.5, 0.485, C_NA, s=0.92)
N_MZ = 1.15
walk_box('NGF_Yuetai', 53.0, 79.0, 3.8, 8.9, 0.0, N_MZ, M['stone_base'], C_NA)
walk_box('NGF_YuetaiTop', 52.65, 79.35, 3.65, 8.85, N_MZ - 0.02, 0.10, M['stone_pave'], C_NA)
dg_arch.steps('NGF_YuetaiSteps', 66, 3.8, N_MZ + 0.08, 10.0, 5, N_MZ / 5.0, 0.42, M['stone'], C_NA)
dg_arch.stone_railing('NGF_YuetaiRailW', (53.0, 3.8), (53.0, 8.7), N_MZ + 0.08, M['stone_base'], C_NA, height=0.92)
dg_arch.stone_railing('NGF_YuetaiRailE', (79.0, 3.8), (79.0, 8.7), N_MZ + 0.08, M['stone_base'], C_NA, height=0.92)
dg_arch.stone_railing('NGF_YuetaiRailSW', (53.0, 3.8), (61.0, 3.8), N_MZ + 0.08, M['stone_base'], C_NA, height=0.92)
dg_arch.stone_railing('NGF_YuetaiRailSE', (71.0, 3.8), (79.0, 3.8), N_MZ + 0.08, M['stone_base'], C_NA, height=0.92)

# 内厅（宁国府内正堂）
zf_n, ze_n = call_hall('NGF_Neiting', 66, 42.0, 28, 12, 0, 0, C_NA, bays=5, col_h=4.4, roof='hip', roof_h=3.8,
                       platform_h=0.95, open_front=True, lanterns=2, lit=True, interior=True, steps_w=8.0)
furnish_hall('NGF_Neiting', 66, 42.0, zf_n, 28, 12, 0, C_NA, accent='teal')
add_blank_plaque('NGF_Neiting', 66, 42.0, 5.69, 28, 12, 0, C_NA, pw=5.0)
walk_box('NGF_MidPath', 63.2, 68.8, 30.5, 34.8, 0.04, 0.05, M['stone_base'], C_NA)

# 宁国府西路（x=24 轴）
call_hall('NGF_West_Zheng', 24, 10.0, 22, 10.0, 0, 0, C_NA, bays=5, col_h=4.3, roof='hip', roof_h=3.3,
          platform_h=0.75, open_front=True, lanterns=2, lit=True, interior=True, steps_w=6.5)
furnish_hall('NGF_West_Zheng', 24, 10.0, 0.75, 22, 10, 0, C_NA, accent='teal')
add_blank_plaque('NGF_West_Zheng', 24, 10.0, 5.39, 22, 10, 0, C_NA, pw=5.2)
# 贾氏宗祠陈设（宁国府西路）：石栏杆、铜鼎一对、古松一对、匾额已置
Z = 0.75 + 0.08
dg_arch.stone_railing('NGF_Zongci_RailFW', (11.9, 3.72), (20.65, 3.72), Z, M['stone_base'], C_NA, height=0.92)
dg_arch.stone_railing('NGF_Zongci_RailFE', (27.35, 3.72), (36.1, 3.72), Z, M['stone_base'], C_NA, height=0.92)
dg_arch.stone_railing('NGF_Zongci_RailW', (11.9, 3.8), (11.9, 15.8), Z, M['stone_base'], C_NA, height=0.92)
dg_arch.stone_railing('NGF_Zongci_RailE', (36.1, 3.8), (36.1, 15.8), Z, M['stone_base'], C_NA, height=0.92)
for i, dx in enumerate((18.9, 29.1)):
    box(f'NGF_Zongci_DingBase{i}', dx, 2.0, 0.045, 1.15, 1.15, 0.44, M['stone_base'], C_NA)
    bronze_ding(f'NGF_Zongci_Ding{i}', dx, 2.0, 0.485, C_NA, s=0.92)
dg_plants.tree_pine('NGF_Zongci_PineW', 13.6, -2.6, M, C_NA, height=9.6, spread=3.2, seed=331, trunk_r=0.36)
dg_plants.tree_pine('NGF_Zongci_PineE', 34.4, -2.6, M, C_NA, height=9.3, spread=3.1, seed=332, trunk_r=0.35)
walk_box('NGF_WestPath', 21.4, 26.6, -32.0, -0.5, 0.04, 0.05, M['stone_base'], C_NA)
call_hall('NGF_West_Hou', 24, 34.0, 22, 9.0, 0, 0, C_NA, bays=5, col_h=3.5, roof='gable', roof_h=2.5,
          platform_h=0.52, open_front=False, lanterns=0, lit=True, steps_w=4.4)
# 宁国府东路（x=108 轴）
call_hall('NGF_East_Zheng', 108, 10.0, 22, 10.0, 0, 0, C_NA, bays=5, col_h=4.0, roof='hip', roof_h=3.3,
          platform_h=0.75, open_front=True, lanterns=2, lit=True, interior=True, steps_w=6.5)
furnish_hall('NGF_East_Zheng', 108, 10.0, 0.75, 22, 10, 0, C_NA, accent='red')
add_blank_plaque('NGF_East_Zheng', 108, 10.0, 5.09, 22, 10, 0, C_NA, pw=4.4)
walk_box('NGF_EastPath', 105.4, 110.6, -32.0, -0.5, 0.04, 0.05, M['stone_base'], C_NA)
call_hall('NGF_East_Hou', 108, 34.0, 22, 9.0, 0, 0, C_NA, bays=5, col_h=3.5, roof='gable', roof_h=2.5,
          platform_h=0.52, open_front=False, lanterns=0, lit=True, steps_w=4.4)

# ============================================================
#                    宁国府·会芳园（北园）
# ============================================================
# 会芳园隔墙 y=50.2，中轴及两侧留月洞门
for nm, x0, x1 in [('A', 8.0, 27.4), ('B', 33.4, 61.4), ('C', 70.6, 98.6), ('D', 104.6, 124.0)]:
    build_wall(f'NGF_Huifang_Div{nm}', (x0, 50.2), (x1, 50.2), 0, 3.3, 0.68, M, C_NW, detail=False)
dg_arch.moon_wall('NGF_Huifang_MoonW', 30.4, 50.2, 0, 6.0, 4.0, 0.68, 1.40, M, C_NW)
dg_arch.moon_wall('NGF_Huifang_MoonC', 66.0, 50.2, 0, 9.2, 4.2, 0.68, 1.62, M, C_NW)
walk_box('NGF_Huifang_PathC', 63.4, 68.6, 50.2, 57.4, 0.04, 0.05, M['stone_base'], C_NG)

# 园地草皮（略高于砖地）
walk_box('NGF_Huifang_Lawn', 8.0, 124.0, 51.0, 79.6, 0.04, 0.035, M['terrain'], C_NG)
# 曲形荷塘
POND = (64.0, 63.0, 25.0, 7.2)
make_pond('NGF_Huifang_Pond', *POND, C_NG, bridge_x=81.0)
walk_box('NGF_PondPathN', 34.0, 94.0, 72.2, 74.4, 0.05, 0.06, M['stone_base'], C_NG)
walk_box('NGF_PondPathS', 34.0, 96.0, 53.4, 55.6, 0.05, 0.06, M['stone_base'], C_NG)
# 池西拱桥（东西跨水）
dg_arch.arch_bridge('NGF_Huifang_Bridge', 81.0, 63.0, 13.5, 3.0, 1.30, 0.14, M, C_NG, rot=0.0, steps_n=4, rails=True)
walk_box('NGF_BridgeLinkN', 79.6, 82.4, 68.9, 74.6, 0.05, 0.06, M['stone_base'], C_NG)
walk_box('NGF_BridgeLinkS', 79.6, 82.4, 53.4, 57.4, 0.05, 0.06, M['stone_base'], C_NG)
# 会芳亭（六角攒尖，池北岸）
dg_arch.pavilion('NGF_Huifang_Ting', 58.0, 71.4, 0.05, 2.6, 6, M, C_NG, col_h=3.1, roof_h=3.3,
                 plaque_text=None, railing=True, lantern_level=False, open_floor=True)
# 天香楼（重檐楼阁，园东北）
zf_t, ze_t = call_hall('NGF_TianxiangLou', 106.0, 66.5, 20, 10.5, 0, 0, C_NG, bays=5, col_h=4.2, roof='hip', roof_h=3.6,
                       platform_h=0.85, open_front=True, lanterns=2, lit=True, double_eave=True, skirt_h=0.85,
                       interior=True, steps_w=6.0)
furnish_hall('NGF_TianxiangLou', 106.0, 66.5, zf_t, 20, 10.5, 0, C_NG, accent='teal')
add_blank_plaque('NGF_TianxiangLou', 106.0, 66.5, 5.39, 20, 10.5, 0, C_NG, pw=4.6)
upper_balcony('NGF_TianxiangLou', 106.0, 66.5, 0.85, 20, 10.5, 4.2, 0, C_NG, skirt_h=0.85)
# 逗蜂轩（园西小歇厅）
call_hall('NGF_DoufengXuan', 22.0, 65.5, 14, 8.0, 0, PI / 2, C_NG, bays=3, col_h=3.3, roof='hip', roof_h=2.5,
          platform_h=0.55, open_front=True, lanterns=2, lit=True, interior=True, steps_w=4.0)
add_blank_plaque('NGF_DoufengXuan', 22.0, 65.5, 4.19, 14, 8.0, PI / 2, C_NG, pw=3.8)
# 池北折廊（天香楼与会芳亭间）
dg_arch.corridor('NGF_Huifang_Corr', [(68.0, 72.8), (92.5, 72.8)], M, C_NG, width=2.6, col_h=2.65, z=0.07, spacing=3.4, lanterns=False)
# 园南墙脚花木/灌木丛
for i, (bx, by, s) in enumerate([(14, 53, 1.2), (50, 52.5, 1.0), (78, 52.5, 1.15), (116, 54, 1.3), (12, 76, 1.1), (48, 77, 1.2), (38, 71.5, 0.95), (88, 75.5, 1.0), (108, 56.0, 1.05), (28, 68.5, 0.9)]):
    dg_plants.shrub(f'NGF_Shrub{i}', bx, by, s, C_NG)

# ============================================================
#                          植物配置
# ============================================================
def tree(prefix, x, y, kind='green', h=8.0, spread=3.4, seed=1, coll=C_PL, clusters=11):
    dg_plants.tree_broad(prefix, x, y, M, coll, kind=kind, height=h, spread=spread, clusters=clusters, seed=seed)

# 宁荣街南侧行道槐树（避开影壁）
for i, x in enumerate([-144, -116, -96, -52, -32, -12, 8, 28, 44, 88, 110, 130, 148]):
    tree(f'StreetTree{i}', x, -93.8 if i % 2 == 0 else -94.0, 'green', h=7.6 + (i % 3) * 0.6, spread=3.1, seed=100 + i)
# 两府门前北侧小树列（街边，避开大门和上马石）
for i, x in enumerate([-126, -102, -46, -22, 12, 38, 90, 114, 142]):
    tree(f'SideTree{i}', x, -73.8, 'green', h=5.4, spread=2.1, seed=140 + i, clusters=8)
# 荣国府：前院两株国槐、后院海棠、贾母院花树、梨香院梨花
tree('RGF_FrontTreeW', -94, -45.5, 'green', h=8.5, spread=3.5, seed=201)
tree('RGF_FrontTreeE', -50, -45.5, 'green', h=8.5, spread=3.5, seed=202)
tree('RGF_RearHaitang1', -91, 50.0, 'pink', h=7.2, spread=3.2, seed=203)
tree('RGF_RearHaitang2', -53, 52.0, 'pink', h=7.0, spread=3.1, seed=204)
tree('RGF_RearGreen', -108, 57.0, 'green', h=8.0, spread=3.4, seed=205)
tree('RGF_Jiamu_Blossom', -129.0, -26.0, 'pink', h=6.6, spread=2.7, seed=206)
tree('RGF_Jiamu_Green', -110.0, 45.5, 'green', h=7.6, spread=3.2, seed=207)
tree('RGF_Lixiang_Pear1', -36.0, 56.0, 'white', h=7.0, spread=2.9, seed=208)
tree('RGF_Lixiang_Pear2', -13.0, 57.0, 'white', h=6.8, spread=2.8, seed=209)
tree('RGF_Lixiang_Pear3', -24.0, 53.0, 'white', h=6.4, spread=2.6, seed=210)
tree('RGF_EastRoad_Blossom', -36.0, 30.5, 'pink', h=6.2, spread=2.5, seed=211)
# 宁国府：前院两株国槐、西路花树、会芳园垂柳/花树/竹
tree('NGF_FrontTreeW', 35, -46.0, 'green', h=8.3, spread=3.4, seed=301)
tree('NGF_FrontTreeE', 97, -46.0, 'green', h=8.3, spread=3.4, seed=302)
tree('NGF_West_Blossom', 12.5, -22.0, 'pink', h=6.2, spread=2.5, seed=303)
tree('NGF_West_Green', 35.0, 26.0, 'green', h=7.5, spread=3.0, seed=304)
tree('NGF_East_White', 118.0, 24.0, 'white', h=7.6, spread=3.0, seed=305)
tree('RGF_WestBackGreen', -130.5, 62.0, 'green', h=7.8, spread=3.1, seed=212)
tree('RGF_EastRoadWhite', -12.0, 48.5, 'white', h=6.2, spread=2.4, seed=213)
tree('NGF_WestPink', 12.5, 28.0, 'pink', h=6.2, spread=2.4, seed=306)
tree('NGF_EastWhite2', 120.0, 44.0, 'white', h=6.6, spread=2.6, seed=307)
# 会芳园
tree('NGF_Huifang_Willow1', 34.0, 60.5, 'willow', h=6.8, spread=3.4, seed=311)
tree('NGF_Huifang_Willow2', 88.5, 66.5, 'willow', h=6.6, spread=3.2, seed=312)
tree('NGF_Huifang_Willow3', 70.5, 66.0, 'willow', h=6.2, spread=2.9, seed=313)
tree('NGF_Huifang_Peach1', 47.0, 76.0, 'pink', h=6.6, spread=2.7, seed=314)
tree('NGF_Huifang_Pear2', 82.0, 76.0, 'white', h=6.8, spread=2.8, seed=315)
tree('NGF_Huifang_Green1', 12.0, 69.0, 'green', h=8.2, spread=3.3, seed=316)
tree('NGF_Huifang_Green2', 106.0, 55.8, 'green', h=7.2, spread=2.8, seed=317)
dg_plants.tree_pine('NGF_Huifang_Pine1', 94.0, 58.0, M, C_NG, height=8.5, spread=3.0, seed=318, trunk_r=0.33)
tree('NGF_Huifang_Pink2', 61.0, 76.8, 'pink', h=6.4, spread=2.5, seed=319)
tree('NGF_Huifang_Green3', 118.0, 73.5, 'green', h=7.4, spread=2.9, seed=320)
tree('NGF_Huifang_White3', 26.0, 57.5, 'white', h=6.2, spread=2.4, seed=321)
# 竹丛（会芳园西北角与梨香院墙角）
dg_plants.bamboo_grove('NGF_Bamboo', 16.0, 60.0, 4.2, 2.4, 12, M, C_NG, hmin=4.2, hmax=6.4, seed=402)
dg_plants.bamboo_grove('RGF_Bamboo', -119.0, 47.5, 2.2, 2.0, 7, M, C_RA, hmin=3.8, hmax=5.4, seed=403)
# 池岸太湖石/山石点景
for i, (bx, by, bsx, bsy, bsz) in enumerate([
    (37.5, 62.0, 1.3, 0.9, 0.95), (42.5, 68.6, 0.9, 0.7, 0.65), (48.0, 57.0, 1.1, 0.8, 0.72),
    (72.0, 70.8, 1.0, 0.8, 0.78), (93.0, 62.0, 1.25, 0.9, 0.80), (85.0, 56.2, 1.0, 0.75, 0.62),
    (31.0, 55.6, 0.75, 0.6, 0.52), (97.0, 67.0, 0.9, 0.7, 0.62),
]):
    boulder(f'NGF_PondRock{i}', bx, by, bsx, bsy, bsz, M['rock_moss'] if i % 3 == 0 else M['rock'], C_NG, seed=800 + i, rot=i * 0.73)

# 荷塘：荷叶严格收小（pad_scale 0.18-0.34），疏密成片、不过度铺满
dg_plants.lotus_cluster('NGF_LotusA', 56.0, 62.8, 7.0, 3.2, 36, 6, C_NG, M, seed=11, pad_scale=(0.18, 0.34))
dg_plants.lotus_cluster('NGF_LotusB', 70.5, 64.2, 5.8, 2.6, 28, 5, C_NG, M, seed=12, pad_scale=(0.16, 0.30))
# 池周芦苇（小尺度，桥口与池西石桌一侧留空）
rr = random.Random(33)
tpl = dg_plants.PLANT_TPL['reed']
for k in range(46):
    a = rr.uniform(0, 2 * PI)
    r = 1.02 + rr.uniform(-0.05, 0.08)
    px = 64.0 + math.cos(a) * 25.0 * r
    py = 63.0 + math.sin(a) * 7.2 * r
    if 78.2 < px < 83.8 and 53.5 < py < 72.5:
        continue
    if px < 45.5 and 55.0 < py < 61.5:
        continue
    sc = rr.uniform(0.55, 0.95)
    dg_core.inst_obj(f'NGF_Reed{k}', tpl, (px, py, 0.10), (sc, sc, sc * rr.uniform(0.85, 1.25)), (0, 0, rr.uniform(0, 6.28)), C_NG)
# 池西石桌石凳一组
stone_table_set('NGF_StoneTable', 33.5, 58.0, C_NG)
# 园路石灯两盏
dg_arch.stone_lamp('NGF_GardenLampN', 45.0, 73.6, 0.05, 0.9, M['stone_base'], M['paper_lit'], C_NG)
dg_arch.stone_lamp('NGF_GardenLampS', 88.0, 52.6, 0.05, 0.9, M['stone_base'], M['paper_lit'], C_NG)

# 两府周边背景树（北侧和东西外侧，填充鸟瞰天际线）
for i, (x, y) in enumerate([(-155, -20), (-155, 25), (-155, 70), (-120, 100), (-70, 104), (-20, 102), (30, 100), (80, 102), (130, 98), (146, 50), (146, 10), (146, -30), (-155, -60)]):
    tree(f'BGTree{i}', x, y, 'green', h=9.0 + (i % 3) * 0.8, spread=4.0, seed=500 + i, clusters=9)

# 庭院盆栽点缀（月台、主院四角）
for i, (px, py, pz, ss) in enumerate([
    (-83.0, 10.6, 1.34, 0.55), (-61.0, 10.6, 1.34, 0.55),
    (-97.3, 5.6, 0.13, 0.62), (-46.7, 5.6, 0.13, 0.62), (-97.3, -27.2, 0.13, 0.62), (-46.7, -27.2, 0.13, 0.62),
    (55.6, 6.4, 1.24, 0.55), (76.4, 6.4, 1.24, 0.55),
    (42.2, 0.6, 0.13, 0.62), (89.8, 0.6, 0.13, 0.62), (42.2, -27.4, 0.13, 0.62), (89.8, -27.4, 0.13, 0.62),
    (-109.6, 2.4, 0.05, 0.52), (-15.0, 1.3, 0.05, 0.52), (31.0, 70.0, 0.08, 0.50), (12.5, 74.5, 0.08, 0.58),
]):
    potted_shrub(f'NR_Pot{i}', px, py, C_RG if px < -6 else C_NG, z0=pz, s=ss, seed=700 + i)

# ---------- 灯光 / 世界 / 相机 ----------
for ob in list(bpy.data.objects):
    if ob.type == 'LIGHT' and ob.name.startswith('L_'):
        bpy.data.objects.remove(ob, do_unlink=True)

# 太阳
sun_data = bpy.data.lights.new('NR_Sun', 'SUN')
sun_data.energy = 3.7
sun_data.angle = math.radians(1.6)
sun_data.color = (1.0, 0.86, 0.70)
sun = bpy.data.objects.new('NR_Sun', sun_data)
COLL['NR_Lights'].objects.link(sun)
sun.rotation_euler = (math.radians(52), 0.0, math.radians(-32))
# 补光太阳（冷色低强度，从反向勾勒）
fill_data = bpy.data.lights.new('NR_SkyFill', 'SUN')
fill_data.energy = 0.35
fill_data.angle = math.radians(18)
fill_data.color = (0.72, 0.82, 1.0)
fill = bpy.data.objects.new('NR_SkyFill', fill_data)
COLL['NR_Lights'].objects.link(fill)
fill.rotation_euler = (math.radians(48), 0.0, math.radians(148))

world = bpy.data.worlds.new('NR_World')
scene.world = world
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == 'BACKGROUND')
bg.inputs['Color'].default_value = (0.35, 0.48, 0.73, 1.0)
bg.inputs['Strength'].default_value = 0.90

def add_cam(name, loc, target, lens):
    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens
    cam_data.sensor_width = 36.0
    cam = bpy.data.objects.new(name, cam_data)
    COLL['NR_Cameras'].objects.link(cam)
    cam.location = loc
    d = Vector(target) - Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return cam

cams = [
    add_cam('Cam_Overview', (-150, -258, 166), (-4, 0, 5), 36.0),
    add_cam('Cam_Street', (-163, -84.0, 3.8), (-38, -81.0, 8.2), 28.0),
    add_cam('Cam_Gate_Rong', (-100, -82.5, 3.4), (-72, -67.5, 7.2), 30.0),
    add_cam('Cam_Gate_Ning', (94, -82.5, 3.4), (66, -67.5, 7.2), 30.0),
    add_cam('Cam_RongHall', (-72, -28.5, 16.5), (-72, 21.5, 7.2), 25.0),
    add_cam('Cam_RongOblique', (-24, -50, 38), (-72, 20, 5.5), 30.0),
    add_cam('Cam_RongRear', (-112, 30, 20), (-68, 68, 5.5), 27.0),
    add_cam('Cam_NingHall', (66, -28.5, 16.5), (66, 17.0, 7.0), 25.0),
    add_cam('Cam_NingGarden', (4, 30, 34), (66, 64.0, 2.2), 26.0),
    add_cam('Cam_RongJiamu', (-120.0, -29.0, 7.5), (-120.0, 11.0, 3.3), 20.0),
    add_cam('Cam_NingZongci', (24.0, -29.0, 7.5), (24.0, 10.5, 3.5), 20.0),
    add_cam('Cam_TianxiangLou', (82.0, 49.5, 15.0), (106.0, 66.5, 7.8), 30.0),
    add_cam('Cam_ChuiHuaMen', (-108.5, -47.5, 6.2), (-120.0, -34.0, 3.4), 28.0),
]
scene.camera = cams[0]

# 渲染设置
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 16
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 4
scene.cycles.diffuse_bounces = 2
scene.cycles.glossy_bounces = 2
scene.cycles.transmission_bounces = 0
scene.cycles.transparent_max_bounces = 0
scene.render.use_persistent_data = True
scene.render.resolution_x = 1600
scene.render.resolution_y = 900
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.view_settings.view_transform = 'AgX'
try:
    scene.view_settings.look = 'AgX - Medium High Contrast'
except Exception:
    pass
scene.view_settings.exposure = -0.03

# 统计
objs = [o for o in bpy.data.objects if o.type == 'MESH']
verts = sum(len(o.data.vertices) for o in objs)
faces = sum(len(o.data.polygons) for o in objs)
print(f'NR_BUILD objects={len(objs)} instanced_meshes={len(bpy.data.meshes)} verts={verts} faces={faces} mats={len(bpy.data.materials)} time={time.time()-T0:.1f}s')
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print('SAVED', OUT_BLEND)
