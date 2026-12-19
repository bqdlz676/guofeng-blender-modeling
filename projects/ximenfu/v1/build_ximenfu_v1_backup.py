# -*- coding: utf-8 -*-
"""
金瓶梅 · 西门府 3D 场景（Blender 5.3 无头建模脚本）
=====================================================
用 Blender Python（bpy / bmesh）程序化搭建西门府：街面生药铺 → 大门 → 前院影壁 →
仪门 → 中院大厅（月台/穿廊）→ 内宅上房 → 东侧花园（池塘/曲桥/湖心亭/翡翠轩/藏春坞/
假山/葡萄架/花木）。绢帛水墨配色：暖粉墙、黛瓦、栗木、暖金、墨绿。

运行（走 blender-core 的 run_in_blender.py，或直接 blender --background）：
    BLENDER_EXE=/home/user/tools/blender-5.3.1-linux-x64/blender \
      python3 <skill>/blender-core/scripts/run_in_blender.py --empty build_ximenfu.py

输出：
    ximenfu.blend   可编辑工程（含五台相机、灯光、材质）
"""
import bpy
import bmesh
import math
import random
import os
from mathutils import Vector

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
random.seed(11)

# ────────────────────────────────────────────────────────────────
# 0. 清场与场景设置
# ────────────────────────────────────────────────────────────────
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 32
scene.cycles.use_denoising = True
scene.render.resolution_x = 1024
scene.render.resolution_y = 576
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.view_settings.view_transform = 'AgX'

COLLS = {}


def get_coll(name):
    if name not in COLLS:
        c = bpy.data.collections.new(name)
        scene.collection.children.link(c)
        COLLS[name] = c
    return COLLS[name]


# ────────────────────────────────────────────────────────────────
# 1. 材质（纯 Principled，glTF 可导出；不依赖外部贴图）
# ────────────────────────────────────────────────────────────────
def make_mat(name, color, rough=0.75, metallic=0.0, emission=None, emission_strength=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metallic
    if emission is not None:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    m.diffuse_color = (*color, 1.0)
    return m


MAT_WALL = make_mat("M_绢帛粉墙", (0.84, 0.79, 0.68), 0.92)
MAT_STONE = make_mat("M_青石台基", (0.42, 0.43, 0.41), 0.88)
MAT_STONE_LIGHT = make_mat("M_阶条石", (0.55, 0.54, 0.49), 0.85)
MAT_TILE = make_mat("M_黛瓦", (0.115, 0.125, 0.135), 0.62)
MAT_TILE_EDGE = make_mat("M_瓦脊", (0.20, 0.21, 0.22), 0.55)
MAT_WOOD = make_mat("M_栗木柱", (0.235, 0.105, 0.065), 0.62)
MAT_WOOD_LIGHT = make_mat("M_木作", (0.42, 0.25, 0.13), 0.66)
MAT_WOOD_DARK = make_mat("M_乌木家具", (0.105, 0.06, 0.042), 0.45)
MAT_DOOR = make_mat("M_朱漆门", (0.40, 0.085, 0.055), 0.42)
MAT_LATTICE = make_mat("M_窗棂", (0.115, 0.07, 0.05), 0.6)
MAT_GOLD = make_mat("M_暖金", (0.86, 0.63, 0.26), 0.32, metallic=0.85)
MAT_PLAQUE = make_mat("M_匾额底", (0.07, 0.045, 0.035), 0.5)
MAT_TEXT_GOLD = make_mat("M_金字", (0.95, 0.76, 0.36), 0.35, metallic=0.6,
                         emission=(0.95, 0.72, 0.3), emission_strength=0.15)
MAT_SILK = make_mat("M_屏风绢帛", (0.80, 0.72, 0.55), 0.85)
MAT_SILK_RED = make_mat("M_帐幔胭脂", (0.42, 0.10, 0.09), 0.9)
MAT_WATER = make_mat("M_池水", (0.055, 0.16, 0.17), 0.06, metallic=0.05)
MAT_ROCK = make_mat("M_太湖石", (0.48, 0.48, 0.45), 0.9)
MAT_TRUNK = make_mat("M_老干", (0.17, 0.115, 0.08), 0.9)
MAT_LEAF_A = make_mat("M_墨绿", (0.075, 0.165, 0.10), 0.88)
MAT_LEAF_B = make_mat("M_青绿", (0.14, 0.25, 0.14), 0.86)
MAT_LEAF_PINK = make_mat("M_桃夭", (0.72, 0.38, 0.36), 0.85)
MAT_LEAF_GOLD = make_mat("M_秋黄", (0.62, 0.46, 0.14), 0.85)
MAT_GRASS = make_mat("M_园圃", (0.24, 0.28, 0.17), 0.95)
MAT_EARTH = make_mat("M_街土", (0.40, 0.36, 0.29), 0.95)
MAT_LANTERN = make_mat("M_灯笼", (0.75, 0.18, 0.08), 0.5,
                       emission=(1.0, 0.38, 0.12), emission_strength=4.5)
MAT_FLOWER_RED = make_mat("M_榴花", (0.62, 0.11, 0.08), 0.8)
MAT_FLOWER_YELLOW = make_mat("M_菊黄", (0.80, 0.58, 0.14), 0.8)
MAT_GRAPE = make_mat("M_葡萄", (0.22, 0.10, 0.24), 0.5)

FONT_KAI = None


def get_font():
    global FONT_KAI
    if FONT_KAI is None:
        FONT_KAI = bpy.data.fonts.load('/usr/share/fonts/truetype/arphic/ukai.ttc')
    return FONT_KAI


# ────────────────────────────────────────────────────────────────
# 2. 基础几何工具（全部从 from_pydata 建干干净净的网格，无未应用缩放）
# ────────────────────────────────────────────────────────────────
def add_mesh(name, verts, faces, material, coll, smooth=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.validate()
    me.update()
    ob = bpy.data.objects.new(name, me)
    ob.data.materials.append(material)
    get_coll(coll).objects.link(ob)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    return ob


def add_box(name, cx, cy, z0, sx, sy, sz, material, coll, rot=0.0):
    hx, hy = sx / 2.0, sy / 2.0
    base = [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)]
    if rot:
        c, s = math.cos(rot), math.sin(rot)
        base = [(x * c - y * s, x * s + y * c) for x, y in base]
    verts = [(cx + x, cy + y, z0) for x, y in base] + \
            [(cx + x, cy + y, z0 + sz) for x, y in base]
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
             (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return add_mesh(name, verts, faces, material, coll)


def add_cyl(name, cx, cy, z0, r, h, material, coll, seg=12, r_top=None, smooth=True):
    r_top = r if r_top is None else r_top
    verts = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        verts.append((cx + r * math.cos(a), cy + r * math.sin(a), z0))
    for i in range(seg):
        a = 2 * math.pi * i / seg
        verts.append((cx + r_top * math.cos(a), cy + r_top * math.sin(a), z0 + h))
    faces = []
    for i in range(seg):
        j = (i + 1) % seg
        faces.append((i, j, seg + j, seg + i))
    faces.append(tuple(range(seg - 1, -1, -1)))
    faces.append(tuple(range(seg, 2 * seg)))
    return add_mesh(name, verts, faces, material, coll, smooth=smooth)


def add_tube(name, p1, p2, r, material, coll, seg=8, r2=None):
    """两点之间的圆柱（管），用于屋脊 / 翘角 / 树枝。"""
    p1, p2 = Vector(p1), Vector(p2)
    d = p2 - p1
    L = d.length
    if L < 1e-5:
        return None
    r2 = r if r2 is None else r2
    q = d.to_track_quat('Z', 'Y')
    verts = []
    for rad, z in ((r, 0.0), (r2, L)):
        for i in range(seg):
            a = 2 * math.pi * i / seg
            v = q @ Vector((rad * math.cos(a), rad * math.sin(a), z))
            verts.append(tuple(p1 + v))
    faces = []
    for i in range(seg):
        j = (i + 1) % seg
        faces.append((i, j, seg + j, seg + i))
    faces.append(tuple(range(seg - 1, -1, -1)))
    faces.append(tuple(range(seg, 2 * seg)))
    return add_mesh(name, verts, faces, material, coll, smooth=True)


def add_roof(name, cx, cy, w, d, z, rh, material, coll, ridge_ratio=0.62, axis='x'):
    """庑殿式简化坡顶（歇山意）：四坡汇于正脊；axis='y' 时正脊沿 Y 轴。"""
    rl = w * ridge_ratio
    local = [(-w / 2, -d / 2, 0.0), (w / 2, -d / 2, 0.0),
             (w / 2, d / 2, 0.0), (-w / 2, d / 2, 0.0),
             (-rl / 2, 0.0, rh), (rl / 2, 0.0, rh)]

    def tr(dx, dy, dz):
        if axis == 'y':
            dx, dy = -dy, dx
        return (cx + dx, cy + dy, z + dz)

    verts = [tr(*p) for p in local]
    faces = [(0, 1, 5, 4), (2, 3, 4, 5), (3, 0, 4), (1, 2, 5)]
    return add_mesh(name, verts, faces, material, coll)


def add_hip_ridges(name, cx, cy, w, d, z, rh, coll, axis='x', ridge_ratio=0.62,
                   mat=None, r=0.14):
    """正脊 + 四条垂脊 + 四角翘檐。"""
    mat = mat or MAT_TILE_EDGE
    rl = w * ridge_ratio
    if axis == 'x':
        r1 = (cx - rl / 2, cy, z + rh + 0.10)
        r2 = (cx + rl / 2, cy, z + rh + 0.10)
        corners = [(cx - w / 2, cy - d / 2), (cx + w / 2, cy - d / 2),
                   (cx + w / 2, cy + d / 2), (cx - w / 2, cy + d / 2)]
        ridge_ends = [r1, r2, r2, r1]
    else:
        r1 = (cx, cy - rl / 2, z + rh + 0.10)
        r2 = (cx, cy + rl / 2, z + rh + 0.10)
        # 屋脊沿 Y 时：本地 w→世界 Y，d→世界 X；角序 西南/东南/东北/西北
        corners = [(cx - d / 2, cy - w / 2), (cx + d / 2, cy - w / 2),
                   (cx + d / 2, cy + w / 2), (cx - d / 2, cy + w / 2)]
        ridge_ends = [r1, r1, r2, r2]
    add_tube(name + '_正脊', r1, r2, r * 1.25, mat, coll, seg=10)
    for i, (c, e) in enumerate(zip(corners, ridge_ends)):
        add_tube(f'{name}_垂脊{i}', (c[0], c[1], z + 0.02), e, r, mat, coll, seg=8)
        # 翘角：自角柱向外上方挑出
        ox = 1 if c[0] > cx else -1
        oy = 1 if c[1] > cy else -1
        add_tube(f'{name}_翘角{i}', (c[0], c[1], z + 0.05),
                 (c[0] + ox * 0.75, c[1] + oy * 0.75, z + 0.70), r * 0.8, mat, coll, seg=6)
    # 脊端吻兽（简化为金色小方墩）
    for i, e in enumerate((r1, r2)):
        add_box(f'{name}_吻{i}', e[0], e[1], e[2], 0.32, 0.32, 0.42, MAT_GOLD, coll)


def add_text(name, body, x, y, z, size, material, coll, extrude=0.02):
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = body
    cu.font = get_font()
    cu.size = size
    cu.align_x = 'CENTER'
    cu.align_y = 'CENTER'
    cu.extrude = extrude
    ob = bpy.data.objects.new(name, cu)
    get_coll(coll).objects.link(ob)
    ob.location = (x, y, z)
    ob.rotation_euler = (math.radians(90), 0, 0)  # 字面朝南（-Y）
    cu.materials.append(material)
    bpy.context.view_layer.update()
    for o in list(bpy.context.selected_objects):
        o.select_set(False)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    try:
        bpy.ops.object.convert(target='MESH')
    except Exception as exc:  # pragma: no cover
        print('text convert failed', name, exc)
    return ob


def add_plaque(name, cx, y, z, w, h, text, coll='Buildings', text_size=None):
    """匾额：乌木底 + 暖金边框 + 楷体金字。y 为板中心。"""
    add_box(name + '_底', cx, y, z, w, 0.12, h, MAT_PLAQUE, coll)
    add_box(name + '_框上', cx, y - 0.02, z + h - 0.06, w + 0.16, 0.17, 0.09, MAT_GOLD, coll)
    add_box(name + '_框下', cx, y - 0.02, z - 0.03, w + 0.16, 0.17, 0.09, MAT_GOLD, coll)
    add_box(name + '_框左', cx - w / 2 - 0.01, y - 0.02, z, 0.09, 0.17, h, MAT_GOLD, coll)
    add_box(name + '_框右', cx + w / 2 + 0.01, y - 0.02, z, 0.09, 0.17, h, MAT_GOLD, coll)
    ts = text_size or (h * 0.78 / max(1, len(text)))
    add_text(name + '_字', text, cx, y - 0.085, z + h * 0.5, ts, MAT_TEXT_GOLD, coll)


def add_icosphere(name, cx, cy, cz, rx, ry, rz, material, coll, subdiv=2, jitter=0.0, seed=0):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1.0)
    bm.verts.ensure_lookup_table()
    bm.verts.index_update()
    rnd = random.Random(seed)
    verts = []
    for v in bm.verts:
        x, y, z = v.co
        s = 1.0 + (rnd.uniform(-jitter, jitter) if jitter else 0.0)
        verts.append((cx + x * rx * s, cy + y * ry * s, cz + z * rz * s))
    faces = [tuple(v.index for v in f.verts) for f in bm.faces]
    bm.free()
    return add_mesh(name, verts, faces, material, coll, smooth=True)


# ────────────────────────────────────────────────────────────────
# 3. 建筑构件与房屋
# ────────────────────────────────────────────────────────────────
def add_window(name, cx, y, z0, w, h, coll):
    """槛窗：绢帛窗纸 + 深木格棂（竖 4 横 3）。y 为窗面中心，朝南。"""
    add_box(name + '_纸', cx, y, z0, w - 0.16, 0.05, h - 0.12, MAT_SILK, coll)
    n_v, n_h = 4, 3
    for i in range(n_v):
        x = cx - w / 2 + w * (i + 1) / (n_v + 1)
        add_box(f'{name}_竖棂{i}', x, y - 0.05, z0, 0.055, 0.055, h, MAT_LATTICE, coll)
    for j in range(n_h):
        z = z0 + h * (j + 1) / (n_h + 1)
        add_box(f'{name}_横棂{j}', cx, y - 0.05, z - 0.027, w, 0.055, 0.055, MAT_LATTICE, coll)
    add_box(name + '_框上', cx, y - 0.04, z0 + h - 0.07, w, 0.08, 0.09, MAT_WOOD_LIGHT, coll)
    add_box(name + '_框下', cx, y - 0.04, z0, w, 0.08, 0.09, MAT_WOOD_LIGHT, coll)
    add_box(name + '_框左', cx - w / 2 + 0.045, y - 0.04, z0, 0.09, 0.08, h, MAT_WOOD_LIGHT, coll)
    add_box(name + '_框右', cx + w / 2 - 0.045, y - 0.04, z0, 0.09, 0.08, h, MAT_WOOD_LIGHT, coll)


def build_hall(name, cx, cy, w, d, bays=3, platform_h=0.5, col_h=3.4, roof_h=2.2,
               open_center=True, plaque=None, coll='Buildings', roof_ratio=0.62,
               side_walls=True, door_leaves=True):
    zb = platform_h
    y_front = cy - d / 2
    y_back = cy + d / 2
    x_left = cx - w / 2
    x_right = cx + w / 2
    # 台基 + 阶条石压边
    add_box(name + '_台基', cx, cy, 0, w + 1.8, d + 1.8, platform_h, MAT_STONE, coll)
    add_box(name + '_阶条', cx, cy, platform_h - 0.05, w + 1.95, d + 1.95, 0.07, MAT_STONE_LIGHT, coll)
    # 南向踏跺三步
    step_w = min(w * 0.42, 7.0)
    y_edge = y_front - 0.9
    for i in range(3):
        h = platform_h * (3 - i) / 3.0
        add_box(f'{name}_踏跺{i}', cx, y_edge - 0.25 - i * 0.52, 0, step_w, 0.52, h, MAT_STONE_LIGHT, coll)
    # 柱位（前后两排 + 山面中柱）
    xs = [x_left + 0.32 + (w - 0.64) * i / bays for i in range(bays + 1)]
    ys_front = y_front + 0.32
    ys_back = y_back - 0.32
    for tag, side_y in (('前', ys_front), ('后', ys_back)):
        for i, x in enumerate(xs):
            add_cyl(f'{name}_柱{tag}{i}_础', x, side_y, zb, 0.40, 0.16, MAT_STONE_LIGHT, coll, seg=12)
            add_cyl(f'{name}_柱{tag}{i}', x, side_y, zb + 0.16, 0.24, col_h - 0.16, MAT_WOOD, coll, seg=12)
    for tag, side_x in (('西', x_left + 0.32), ('东', x_right - 0.32)):
        add_cyl(f'{name}_柱{tag}_础', side_x, cy, zb, 0.40, 0.16, MAT_STONE_LIGHT, coll, seg=12)
        add_cyl(f'{name}_柱{tag}', side_x, cy, zb + 0.16, 0.24, col_h - 0.16, MAT_WOOD, coll, seg=12)
    # 墙体
    wall_top = zb + col_h - 0.15
    wall_h = wall_top - zb
    if side_walls:
        add_box(name + '_西墙', x_left + 0.16, cy, zb, 0.26, d - 0.3, wall_h, MAT_WALL, coll)
        add_box(name + '_东墙', x_right - 0.16, cy, zb, 0.26, d - 0.3, wall_h, MAT_WALL, coll)
    add_box(name + '_后墙', cx, y_back - 0.16, zb, w - 0.3, 0.26, wall_h, MAT_WALL, coll)
    # 前檐：逐间槛墙 + 槛窗；明间开敞并挂门扇
    center_bay = bays // 2
    for i in range(bays):
        x0, x1 = xs[i], xs[i + 1]
        bw = x1 - x0
        bx = (x0 + x1) / 2
        if i == center_bay and open_center:
            if door_leaves:
                lw = bw / 2 - 0.16
                a = math.radians(72)
                add_box(f'{name}_门左', x0 + 0.12 + (lw / 2) * math.cos(a),
                        y_front + 0.1 + (lw / 2) * math.sin(a), zb + 0.05,
                        lw, 0.09, col_h - 0.55, MAT_DOOR, coll, rot=a)
                add_box(f'{name}_门右', x1 - 0.12 - (lw / 2) * math.cos(a),
                        y_front + 0.1 + (lw / 2) * math.sin(a), zb + 0.05,
                        lw, 0.09, col_h - 0.55, MAT_DOOR, coll, rot=-a)
            continue
        knee_h = 0.95
        add_box(f'{name}_槛墙{i}', bx, y_front + 0.18, zb, bw - 0.42, 0.24, knee_h, MAT_WALL, coll)
        add_box(f'{name}_窗台{i}', bx, y_front + 0.16, zb + knee_h, bw - 0.36, 0.32, 0.10, MAT_WOOD_LIGHT, coll)
        win_h = col_h - knee_h - 0.5
        add_window(f'{name}_窗{i}', bx, y_front + 0.14, zb + knee_h + 0.1, bw - 0.5, win_h, coll)
    # 额枋与雀替
    add_box(name + '_前额枋', cx, ys_front, zb + col_h - 0.14, w + 0.5, 0.34, 0.40, MAT_WOOD, coll)
    add_box(name + '_后额枋', cx, ys_back, zb + col_h - 0.14, w + 0.5, 0.34, 0.40, MAT_WOOD, coll)
    for i, x in enumerate(xs):
        add_box(f'{name}_雀替前{i}', x, ys_front, zb + col_h - 0.52, 0.5, 0.16, 0.38, MAT_WOOD_LIGHT, coll)
    # 屋顶
    roof_w, roof_d = w + 2.4, d + 2.4
    eave_z = zb + col_h + 0.30
    add_roof(name + '_屋顶', cx, cy, roof_w, roof_d, eave_z, roof_h, MAT_TILE, coll, ridge_ratio=roof_ratio)
    add_hip_ridges(name + '_屋脊', cx, cy, roof_w, roof_d, eave_z, roof_h, coll, ridge_ratio=roof_ratio)
    # 封檐板
    add_box(name + '_檐口南', cx, cy - roof_d / 2, eave_z - 0.18, roof_w, 0.18, 0.30, MAT_WOOD, coll)
    add_box(name + '_檐口北', cx, cy + roof_d / 2, eave_z - 0.18, roof_w, 0.18, 0.30, MAT_WOOD, coll)
    add_box(name + '_檐口西', cx - roof_w / 2, cy, eave_z - 0.18, 0.18, roof_d, 0.30, MAT_WOOD, coll)
    add_box(name + '_檐口东', cx + roof_w / 2, cy, eave_z - 0.18, 0.18, roof_d, 0.30, MAT_WOOD, coll)
    # 匾额
    if plaque:
        add_plaque(name + '_匾', cx, y_front - 0.25, zb + col_h - 0.72,
                   min(w * 0.34, 3.0), 0.95, plaque, coll)
    return {'zb': zb, 'y_front': y_front, 'y_back': y_back, 'col_h': col_h, 'xs': xs}


def build_corridor(name, cx, y0, y1, width=2.8, col_h=2.9, coll='Buildings'):
    length = y1 - y0
    cy = (y0 + y1) / 2
    add_box(name + '_台基', cx, cy, 0, width + 0.8, length + 0.4, 0.25, MAT_STONE, coll)
    n = max(2, int(round(length / 3.2)))
    for i in range(n + 1):
        y = y0 + length * i / n
        for dx in (-width / 2, width / 2):
            add_cyl(f'{name}_柱{i}_{int(dx * 10)}', cx + dx, y, 0.25, 0.17, col_h, MAT_WOOD, coll, seg=10)
    for dx in (-width / 2, width / 2):
        add_box(f'{name}_枋{int(dx * 10)}', cx + dx, cy, 0.25 + col_h - 0.1, 0.22, length, 0.28, MAT_WOOD, coll)
    add_box(name + '_栏板东', cx + width / 2, cy, 0.25, 0.12, length, 0.55, MAT_WOOD_LIGHT, coll)
    add_box(name + '_栏板西', cx - width / 2, cy, 0.25, 0.12, length, 0.55, MAT_WOOD_LIGHT, coll)
    eave_z = 0.25 + col_h + 0.25
    add_roof(name + '_屋顶', cx, cy, length + 0.8, width + 1.8, eave_z, 1.10, MAT_TILE, coll, ridge_ratio=0.95, axis='y')
    add_hip_ridges(name + '_屋脊', cx, cy, length + 0.8, width + 1.8, eave_z, 1.10, coll, axis='y', ridge_ratio=0.95, r=0.10)


def build_gateway(name, cx, y, width=3.4, col_h=3.0, coll='Buildings'):
    """垂花门（内外宅分界）：双柱 + 垂花柱头 + 小巧庑殿顶。"""
    for dx in (-width / 2, width / 2):
        add_cyl(f'{name}_础{int(dx * 10)}', cx + dx, y, 0, 0.34, 0.18, MAT_STONE_LIGHT, coll, seg=12)
        add_cyl(f'{name}_柱{int(dx * 10)}', cx + dx, y, 0.18, 0.20, col_h - 0.18, MAT_WOOD, coll, seg=12)
        add_cyl(f'{name}_垂花{int(dx * 10)}', cx + dx, y, col_h - 0.45, 0.26, 0.30, MAT_GOLD, coll, seg=10, r_top=0.06)
    add_box(name + '_额枋', cx, y, col_h - 0.12, width + 0.8, 0.26, 0.32, MAT_WOOD, coll)
    add_box(name + '_门槛', cx, y, 0, width, 0.18, 0.16, MAT_WOOD, coll)
    add_roof(name + '_顶', cx, y, width + 2.4, 2.4, col_h + 0.28, 0.85, MAT_TILE, coll, ridge_ratio=0.95, axis='x')
    add_hip_ridges(name + '_脊', cx, y, width + 2.4, 2.4, col_h + 0.28, 0.85, coll, axis='x', ridge_ratio=0.95, r=0.09)


def add_wall(name, x0, y0, x1, y1, h=3.1, thick=0.42, coll='Walls'):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    sx, sy = abs(x1 - x0), abs(y1 - y0)
    if sx < 1e-6:
        sx = thick
    if sy < 1e-6:
        sy = thick
    add_box(name + '_基', cx, cy, 0, sx + 0.10, sy + 0.10, 0.50, MAT_STONE, coll)
    add_box(name + '_身', cx, cy, 0.50, sx, sy, h - 0.50, MAT_WALL, coll)
    if sx >= sy:
        add_roof(name + '_瓦', cx, cy, sx + 0.1, sy + 0.85, h, 0.36, MAT_TILE, coll, ridge_ratio=0.985, axis='x')
    else:
        add_roof(name + '_瓦', cx, cy, sy + 0.1, sx + 0.85, h, 0.36, MAT_TILE, coll, ridge_ratio=0.985, axis='y')


def build_screen_wall(name, cx, cy, w=7.0, h=3.1, coll='Walls'):
    """影壁：石基 + 粉墙 + 暖金圆镜砖雕 + 瓦檐。"""
    add_box(name + '_基', cx, cy, 0, w + 0.4, 0.85, 0.55, MAT_STONE, coll)
    add_box(name + '_身', cx, cy, 0.55, w, 0.5, h - 0.55, MAT_WALL, coll)
    add_tube(name + '_镜', (cx, cy - 0.27, 1.95), (cx, cy - 0.34, 1.95), 0.85, MAT_GOLD, coll, seg=28)
    add_box(name + '_心框上', cx, cy - 0.28, 2.74, 2.3, 0.06, 0.12, MAT_TILE_EDGE, coll)
    add_box(name + '_心框下', cx, cy - 0.28, 1.14, 2.3, 0.06, 0.12, MAT_TILE_EDGE, coll)
    add_roof(name + '_檐', cx, cy, w + 1.4, 1.7, h, 0.55, MAT_TILE, coll, ridge_ratio=0.92, axis='x')
    add_hip_ridges(name + '_脊', cx, cy, w + 1.4, 1.7, h, 0.55, coll, axis='x', ridge_ratio=0.92, r=0.09)


# ────────────────────────────────────────────────────────────────
# 4. 陈设与灯具
# ────────────────────────────────────────────────────────────────
def add_table(name, cx, cy, z, w, d, h=0.85, material=None, coll='Props'):
    material = material or MAT_WOOD_DARK
    add_box(name + '_面', cx, cy, z + h - 0.08, w, d, 0.08, material, coll)
    add_box(name + '_牙板', cx, cy, z + h - 0.22, max(0.2, w - 0.24), max(0.15, d - 0.18), 0.14, material, coll)
    for dx in (-w / 2 + 0.10, w / 2 - 0.10):
        for dy in (-d / 2 + 0.08, d / 2 - 0.08):
            add_box(f'{name}_腿{int(dx * 100)}_{int(dy * 100)}', cx + dx, cy + dy, z, 0.09, 0.09, h - 0.08, material, coll)


def add_chair(name, cx, cy, z, rot=0.0, material=None, coll='Props'):
    material = material or MAT_WOOD_DARK
    c, s = math.cos(rot), math.sin(rot)
    add_box(name + '_座', cx, cy, z + 0.44, 0.56, 0.50, 0.07, material, coll, rot=rot)
    for dx, dy in ((-0.24, -0.21), (0.24, -0.21), (0.24, 0.21), (-0.24, 0.21)):
        ox, oy = dx * c - dy * s, dx * s + dy * c
        add_box(f'{name}_腿{int(dx * 100)}_{int(dy * 100)}', cx + ox, cy + oy, z, 0.055, 0.055, 0.44, material, coll)
    bx, by = -0.22 * s, 0.22 * c
    add_box(name + '_靠背', cx + bx, cy + by, z + 0.50, 0.52, 0.06, 0.62, material, coll, rot=rot)


def add_screen(name, cx, cy, z, width, height, panels=3, coll='Props'):
    pw = width / panels
    add_box(name + '_框底', cx, cy, z + 0.45, width + 0.12, 0.14, 0.09, MAT_WOOD_DARK, coll)
    add_box(name + '_框顶', cx, cy, z + 0.45 + height, width + 0.12, 0.16, 0.10, MAT_WOOD_DARK, coll)
    for i in range(panels):
        px = cx - width / 2 + pw * (i + 0.5)
        add_box(f'{name}_绢{i}', px, cy, z + 0.54, pw - 0.12, 0.06, height - 0.09, MAT_SILK, coll)
        add_box(f'{name}_竖{i}', cx - width / 2 + pw * i, cy, z + 0.45, 0.07, 0.12, height + 0.1, MAT_WOOD_DARK, coll)
        # 简笔水墨山形
        add_box(f'{name}_墨{i}', px, cy - 0.055, z + 0.54 + height * 0.42, pw * 0.46, 0.02, height * 0.30, MAT_LATTICE, coll)
        add_box(f'{name}_墨峰{i}', px + pw * 0.12, cy - 0.055, z + 0.54 + height * 0.55, pw * 0.22, 0.02, height * 0.22, MAT_LATTICE, coll)
    add_box(name + '_竖末', cx + width / 2, cy, z + 0.45, 0.07, 0.12, height + 0.1, MAT_WOOD_DARK, coll)
    for dx in (-width / 2 + 0.3, width / 2 - 0.3):
        add_box(f'{name}_脚{int(dx * 10)}', cx + dx, cy, z, 0.16, 0.5, 0.45, MAT_WOOD_DARK, coll)


def add_bed(name, cx, cy, z, w=2.0, d=2.4, canopy_h=2.6, coll='Props'):
    add_box(name + '_床座', cx, cy, z, w + 0.16, d + 0.16, 0.45, MAT_WOOD_DARK, coll)
    add_box(name + '_褥', cx, cy, z + 0.45, w - 0.1, d - 0.1, 0.16, MAT_SILK_RED, coll)
    add_box(name + '_枕', cx, cy + d / 2 - 0.35, z + 0.61, 0.55, 0.3, 0.14, MAT_SILK, coll)
    for dx in (-w / 2, w / 2):
        for dy in (-d / 2, d / 2):
            add_box(f'{name}_柱{int(dx * 10)}_{int(dy * 10)}', cx + dx, cy + dy, z, 0.09, 0.09, canopy_h, MAT_WOOD, coll)
    add_box(name + '_帐顶', cx, cy, z + canopy_h, w + 0.26, d + 0.26, 0.10, MAT_WOOD_DARK, coll)
    add_box(name + '_帐左', cx - w / 2 - 0.02, cy, z + 0.6, 0.05, d - 0.4, canopy_h - 0.75, MAT_SILK_RED, coll)
    add_box(name + '_帐右', cx + w / 2 + 0.02, cy, z + 0.6, 0.05, d - 0.4, canopy_h - 0.75, MAT_SILK_RED, coll)
    add_box(name + '_帐后', cx, cy + d / 2 + 0.02, z + 0.6, w - 0.2, 0.05, canopy_h - 0.75, MAT_SILK_RED, coll)


def add_lantern(name, x, y, z_top, coll='Props', scale=1.0, light=True, energy=42.0):
    drop = 0.55 * scale
    add_tube(name + '_绳', (x, y, z_top), (x, y, z_top - drop), 0.018, MAT_WOOD_DARK, coll, seg=6)
    cz = z_top - drop
    add_cyl(name + '_上盖', x, y, cz - 0.05 * scale, 0.13 * scale, 0.08 * scale, MAT_GOLD, coll, seg=12)
    add_icosphere(name + '_身', x, y, cz - 0.30 * scale, 0.24 * scale, 0.24 * scale, 0.27 * scale, MAT_LANTERN, coll, subdiv=2)
    add_cyl(name + '_下盖', x, y, cz - 0.60 * scale, 0.13 * scale, 0.07 * scale, MAT_GOLD, coll, seg=12)
    add_tube(name + '_穗', (x, y, cz - 0.62 * scale), (x, y, cz - 0.95 * scale), 0.035 * scale, MAT_FLOWER_RED, coll, seg=6, r2=0.02 * scale)
    if light:
        ld = bpy.data.lights.new(name + '_光', type='POINT')
        ld.energy = energy
        ld.color = (1.0, 0.55, 0.26)
        ld.shadow_soft_size = 0.25
        lo = bpy.data.objects.new(name + '_光', ld)
        lo.location = (x, y, cz - 1.05 * scale)  # 灯珠置于灯笼纱罩之外，否则点光被罩体网格挡住无法照亮室内
        get_coll('Lights').objects.link(lo)


def add_lion(name, x, y, coll='Props'):
    add_box(name + '_座', x, y, 0, 1.0, 1.0, 1.0, MAT_STONE, coll)
    add_icosphere(name + '_身', x, y + 0.05, 1.55, 0.42, 0.55, 0.55, MAT_STONE, coll, subdiv=2)
    add_icosphere(name + '_首', x, y - 0.35, 2.0, 0.35, 0.35, 0.36, MAT_STONE, coll, subdiv=2)
    add_icosphere(name + '_球', x, y - 0.55, 1.18, 0.2, 0.2, 0.2, MAT_STONE, coll, subdiv=1)


# ────────────────────────────────────────────────────────────────
# 5. 花园
# ────────────────────────────────────────────────────────────────
def add_tree(name, x, y, h=5.2, canopy=2.2, kind='broad', coll='Garden', seed=1):
    rnd = random.Random(seed)
    trunk_h = h * 0.52
    add_cyl(name + '_干', x, y, 0, 0.26 * (h / 5.0), trunk_h, MAT_TRUNK, coll, seg=10, r_top=0.15 * (h / 5.0))
    for b in range(3):
        bx = x + rnd.uniform(-0.7, 0.7)
        by = y + rnd.uniform(-0.7, 0.7)
        add_tube(f'{name}_枝{b}', (x, y, trunk_h * 0.85), (bx, by, trunk_h + canopy * 0.35), 0.11, MAT_TRUNK, coll, seg=6, r2=0.05)
    leaf = MAT_LEAF_A if seed % 2 == 0 else MAT_LEAF_B
    if kind == 'pine':
        for layer in range(4):
            r = canopy * (1.0 - layer * 0.18)
            zz = trunk_h + layer * canopy * 0.34
            add_icosphere(f'{name}_松盖{layer}', x, y, zz, r, r * 0.95, r * 0.30, MAT_LEAF_A, coll, subdiv=2, jitter=0.12, seed=seed * 10 + layer)
    elif kind == 'willow':
        for k in range(5):
            a = rnd.uniform(0, 2 * math.pi)
            rr = rnd.uniform(0.5, 1.3) * canopy * 0.5
            add_icosphere(f'{name}_垂帘{k}', x + rr * math.cos(a), y + rr * math.sin(a),
                          trunk_h + canopy * 0.45, 0.42, 0.42, canopy * 0.95, MAT_LEAF_B, coll,
                          subdiv=2, jitter=0.10, seed=seed * 10 + k)
    elif kind == 'blossom':
        for k in range(4):
            a = rnd.uniform(0, 2 * math.pi)
            rr = rnd.uniform(0.2, 0.8) * canopy
            add_icosphere(f'{name}_花冠{k}', x + rr * math.cos(a), y + rr * math.sin(a),
                          trunk_h + canopy * 0.45 + rnd.uniform(-0.3, 0.5), canopy * 0.55, canopy * 0.55, canopy * 0.42,
                          MAT_LEAF_PINK, coll, subdiv=2, jitter=0.10, seed=seed * 10 + k)
    else:
        for k in range(5):
            a = rnd.uniform(0, 2 * math.pi)
            rr = rnd.uniform(0.0, 0.75) * canopy
            add_icosphere(f'{name}_冠{k}', x + rr * math.cos(a), y + rr * math.sin(a),
                          trunk_h + canopy * 0.62 + rnd.uniform(-0.35, 0.55), canopy * 0.62, canopy * 0.62, canopy * 0.46,
                          leaf, coll, subdiv=2, jitter=0.14, seed=seed * 10 + k)


def add_bamboo(name, x, y, n=6, h=4.5, coll='Garden', seed=3):
    rnd = random.Random(seed)
    for i in range(n):
        bx = x + rnd.uniform(-0.7, 0.7)
        by = y + rnd.uniform(-0.7, 0.7)
        hh = h * rnd.uniform(0.75, 1.1)
        add_cyl(f'{name}_竿{i}', bx, by, 0, 0.045, hh, MAT_LEAF_B, coll, seg=6, r_top=0.03)
        add_icosphere(f'{name}_叶{i}', bx, by, hh * 0.92, 0.45, 0.45, 0.55, MAT_LEAF_A, coll, subdiv=1, jitter=0.15, seed=seed + i)


def add_rock(name, x, y, s=1.0, coll='Garden', seed=0):
    add_icosphere(name + '_主', x, y, s * 0.9, s * 0.85, s * 0.7, s * 1.15, MAT_ROCK, coll, subdiv=2, jitter=0.34, seed=seed)
    add_icosphere(name + '_副', x + s * 0.7, y + s * 0.25, s * 0.45, s * 0.5, s * 0.55, s * 0.6, MAT_ROCK, coll, subdiv=2, jitter=0.36, seed=seed + 7)
    add_icosphere(name + '_小', x - s * 0.6, y + s * 0.5, s * 0.28, s * 0.36, s * 0.32, s * 0.38, MAT_ROCK, coll, subdiv=1, jitter=0.30, seed=seed + 13)


def add_rockery(name, x, y, s=2.2, coll='Garden', seed=0):
    add_rock(name + '_a', x, y, s, coll, seed)
    add_rock(name + '_b', x + s * 0.9, y - s * 0.4, s * 0.7, coll, seed + 30)
    add_rock(name + '_c', x - s * 0.8, y + s * 0.6, s * 0.55, coll, seed + 60)


def add_stone_table(name, x, y, coll='Garden'):
    add_cyl(name + '_座', x, y, 0, 0.28, 0.68, MAT_STONE, coll, seg=12)
    add_cyl(name + '_面', x, y, 0.68, 0.62, 0.10, MAT_STONE_LIGHT, coll, seg=20)
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        add_cyl(f'{name}_凳{i}', x + 1.15 * math.cos(a), y + 1.15 * math.sin(a), 0, 0.23, 0.46, MAT_STONE_LIGHT, coll, seg=12)


def add_flowerbed(name, x, y, w, d, coll='Garden', seed=0):
    add_box(name + '_土', x, y, 0, w, d, 0.22, MAT_GRASS, coll)
    add_box(name + '_边南', x, y - d / 2, 0, w + 0.2, 0.14, 0.34, MAT_STONE_LIGHT, coll)
    add_box(name + '_边北', x, y + d / 2, 0, w + 0.2, 0.14, 0.34, MAT_STONE_LIGHT, coll)
    add_box(name + '_边西', x - w / 2, y, 0, 0.14, d + 0.2, 0.34, MAT_STONE_LIGHT, coll)
    add_box(name + '_边东', x + w / 2, y, 0, 0.14, d + 0.2, 0.34, MAT_STONE_LIGHT, coll)
    rnd = random.Random(seed)
    for i in range(8):
        fx = x + rnd.uniform(-w / 2 + 0.35, w / 2 - 0.35)
        fy = y + rnd.uniform(-d / 2 + 0.35, d / 2 - 0.35)
        add_icosphere(f'{name}_花{i}', fx, fy, 0.45, 0.16, 0.16, 0.20,
                      MAT_FLOWER_RED if i % 2 == 0 else MAT_FLOWER_YELLOW, coll, subdiv=1)
    for i in range(6):
        fx = x + rnd.uniform(-w / 2 + 0.3, w / 2 - 0.3)
        fy = y + rnd.uniform(-d / 2 + 0.3, d / 2 - 0.3)
        add_icosphere(f'{name}_叶{i}', fx, fy, 0.32, 0.28, 0.28, 0.25, MAT_LEAF_A, coll, subdiv=1)


def build_pond(name, cx, cy, rx, ry, coll='Garden'):
    n = 28
    verts = [(cx + rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n), 0.07) for i in range(n)]
    add_mesh(name + '_水面', verts, [tuple(range(n))], MAT_WATER, coll)
    rnd = random.Random(5)
    for i in range(n):
        a = 2 * math.pi * i / n + 0.06
        x = cx + (rx + 0.25) * math.cos(a)
        y = cy + (ry + 0.25) * math.sin(a)
        ang = math.atan2(ry * math.cos(a), -rx * math.sin(a))
        add_box(f'{name}_岸{i}', x, y, 0, rnd.uniform(0.55, 1.0), 0.55, rnd.uniform(0.16, 0.34), MAT_ROCK, coll, rot=ang)
    rnd2 = random.Random(9)
    for i in range(10):
        a = rnd2.uniform(0, 2 * math.pi)
        rr = rnd2.uniform(0.15, 0.78)
        x = cx + rx * rr * math.cos(a)
        y = cy + ry * rr * math.sin(a)
        add_cyl(f'{name}_莲叶{i}', x, y, 0.075, rnd2.uniform(0.28, 0.5), 0.02, MAT_LEAF_B, coll, seg=10)
    for i in range(4):
        a = rnd2.uniform(0, 2 * math.pi)
        rr = rnd2.uniform(0.2, 0.6)
        x = cx + rx * rr * math.cos(a)
        y = cy + ry * rr * math.sin(a)
        add_icosphere(f'{name}_荷花{i}', x, y, 0.22, 0.11, 0.11, 0.16, MAT_LEAF_PINK, coll, subdiv=1)


def add_bridge_segment(name, x0, y0, x1, y1, z=0.45, width=1.5, coll='Garden'):
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    ang = math.atan2(dy, dx)
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    add_box(name + '_板', mx, my, z, L, width, 0.14, MAT_WOOD_LIGHT, coll, rot=ang)
    add_box(name + '_墩', mx, my, 0, 0.5, width + 0.2, z, MAT_STONE, coll, rot=ang)
    nx, ny = -math.sin(ang), math.cos(ang)
    for side in (-1, 1):
        ox, oy = nx * side * (width / 2 - 0.06), ny * side * (width / 2 - 0.06)
        add_box(f'{name}_栏{side}', mx + ox, my + oy, z + 0.42, L, 0.08, 0.10, MAT_WOOD, coll, rot=ang)
        add_box(f'{name}_栏下{side}', mx + ox, my + oy, z + 0.14, L, 0.06, 0.06, MAT_WOOD, coll, rot=ang)
        npost = max(2, int(L / 1.4) + 1)
        for k in range(npost):
            t = k / (npost - 1)
            px = x0 + dx * t + ox
            py = y0 + dy * t + oy
            add_box(f'{name}_望柱{side}_{k}', px, py, z + 0.1, 0.10, 0.10, 0.62, MAT_WOOD, coll)
            add_icosphere(f'{name}_望头{side}_{k}', px, py, z + 0.78, 0.075, 0.075, 0.075, MAT_GOLD, coll, subdiv=1)


def build_pavilion(name, cx, cy, r=2.8, coll='Garden'):
    """湖心六角亭：石台 + 六柱 + 坐凳栏 + 攒尖顶 + 宝顶。"""
    base_h = 0.42
    add_cyl(name + '_台', cx, cy, 0.0, r + 1.0, base_h, MAT_STONE, coll, seg=6)
    cols = []
    rr = r * 0.84
    for i in range(6):
        a = 2 * math.pi * i / 6
        x, y = cx + rr * math.cos(a), cy + rr * math.sin(a)
        cols.append((x, y))
        add_cyl(f'{name}_柱{i}', x, y, base_h, 0.19, 3.0, MAT_WOOD, coll, seg=12)
    for i in range(6):
        x0, y0 = cols[i]
        x1, y1 = cols[(i + 1) % 6]
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        ang = math.atan2(y1 - y0, x1 - x0)
        dist = math.hypot(x1 - x0, y1 - y0)
        add_box(f'{name}_栏{i}', mx, my, base_h + 0.42, dist - 0.4, 0.09, 0.5, MAT_WOOD_LIGHT, coll, rot=ang)
        add_box(f'{name}_额枋{i}', mx, my, base_h + 3.0, dist, 0.2, 0.26, MAT_WOOD, coll, rot=ang)
    eave_z = base_h + 3.0 + 0.32
    eave_r = r + 1.3
    ring = []
    for i in range(6):
        a = 2 * math.pi * i / 6
        ring.append((cx + eave_r * math.cos(a), cy + eave_r * math.sin(a), eave_z))
    apex = (cx, cy, eave_z + 2.7)
    verts = ring + [apex, (cx, cy, eave_z - 0.05)]
    faces = []
    for i in range(6):
        j = (i + 1) % 6
        faces.append((i, j, 6))
        faces.append((7, j, i))
    add_mesh(name + '_屋顶', verts, faces, MAT_TILE, coll)
    for i in range(6):
        add_tube(f'{name}_垂脊{i}', ring[i], apex, 0.09, MAT_TILE_EDGE, coll, seg=8)
        ox, oy = ring[i][0] - cx, ring[i][1] - cy
        L = math.hypot(ox, oy) or 1.0
        add_tube(f'{name}_翘角{i}', ring[i], (ring[i][0] + ox / L * 0.65, ring[i][1] + oy / L * 0.65, ring[i][2] + 0.55), 0.07, MAT_TILE_EDGE, coll, seg=6)
    add_icosphere(name + '_宝顶', cx, cy, apex[2] + 0.28, 0.30, 0.30, 0.38, MAT_GOLD, coll, subdiv=2)
    add_tube(name + '_宝刹', (cx, cy, apex[2] + 0.6), (cx, cy, apex[2] + 1.15), 0.07, MAT_GOLD, coll, seg=8, r2=0.015)
    add_lantern(name + '_灯A', cx - 0.9, cy, base_h + 3.0, coll, scale=0.85, light=True, energy=80.0)
    add_lantern(name + '_灯B', cx + 0.9, cy, base_h + 3.0, coll, scale=0.85, light=True, energy=80.0)


def build_trellis(name, cx, cy, w=5.0, d=4.0, coll='Garden'):
    h = 2.8
    for dx in (-w / 2, w / 2):
        for dy in (-d / 2, d / 2):
            add_cyl(f'{name}_柱{int(dx)}_{int(dy)}', cx + dx, cy + dy, 0, 0.11, h, MAT_TRUNK, coll, seg=8)
    for i in range(5):
        x = cx - w / 2 + w * i / 4
        add_box(f'{name}_梁X{i}', x, cy, h, 0.10, d + 0.3, 0.12, MAT_WOOD_LIGHT, coll)
    for j in range(4):
        y = cy - d / 2 + d * j / 3
        add_box(f'{name}_梁Y{j}', cx, y, h + 0.12, w + 0.3, 0.10, 0.10, MAT_WOOD_LIGHT, coll)
    rnd = random.Random(21)
    for i in range(10):
        x = cx + rnd.uniform(-w / 2 + 0.5, w / 2 - 0.5)
        y = cy + rnd.uniform(-d / 2 + 0.5, d / 2 - 0.5)
        add_icosphere(f'{name}_叶{i}', x, y, h + 0.42, rnd.uniform(0.5, 0.9), rnd.uniform(0.5, 0.9), 0.22, MAT_LEAF_B, coll, subdiv=1)
    for i in range(6):
        x = cx + rnd.uniform(-w / 2 + 0.6, w / 2 - 0.6)
        y = cy + rnd.uniform(-d / 2 + 0.6, d / 2 - 0.6)
        for k in range(5):
            add_icosphere(f'{name}_葡萄{i}_{k}', x + rnd.uniform(-0.12, 0.12), y + rnd.uniform(-0.12, 0.12),
                          h - 0.1 - k * 0.10, 0.07, 0.07, 0.08, MAT_GRAPE, coll, subdiv=1)


# ────────────────────────────────────────────────────────────────
# 6. 场景装配：街面 → 门楼 → 前院 → 仪门 → 中院 → 内宅 → 花园
# ────────────────────────────────────────────────────────────────
# 地面铺装
add_box('大地', 6, 36, -0.4, 120, 140, 0.4, MAT_EARTH, 'Ground')
add_box('前街石板', 4, -8.8, 0.0, 98, 4.0, 0.05, MAT_STONE, 'Ground')
add_box('前院铺地', 0, 9.0, 0.0, 36, 16.5, 0.05, MAT_STONE_LIGHT, 'Ground')
add_box('中院铺地', 0, 32.0, 0.0, 34, 24, 0.05, MAT_STONE_LIGHT, 'Ground')
add_box('甬道', 0, 30.0, 0.02, 3.2, 30, 0.06, MAT_STONE, 'Ground')
add_box('内宅铺地', -4, 61.0, 0.0, 34, 37, 0.05, MAT_STONE_LIGHT, 'Ground')
add_box('东偏院铺地', 25, 32.0, 0.0, 18, 31, 0.05, MAT_STONE_LIGHT, 'Ground')
add_box('花园园圃', 24, 64.0, 0.0, 20, 40, 0.06, MAT_GRASS, 'Ground')

# 围墙
add_wall('南墙西', -22, 0.5, -6.4, 0.5, h=3.2)
add_wall('南墙东', 6.4, 0.5, 34, 0.5, h=3.2)
add_wall('西墙', -22, 0, -22, 84, h=3.2)
add_wall('东墙', 34, 0, 34, 84, h=3.2)
add_wall('北墙', -22, 84, 34, 84, h=3.2)
# 内宅分界墙 y=44（垂花门居中 x=0，留 3.8m 口）
add_wall('内宅墙西', -22, 44, -2.0, 44, h=2.6, thick=0.36)
add_wall('内宅墙东', 2.0, 44, 14, 44, h=2.6, thick=0.36)
# 花园西墙 x=14（y 44..84）
add_wall('园西墙', 14, 44, 14, 84, h=2.6, thick=0.36)
# 花园南墙 y=44（x 14..34，留园门 19..23）
add_wall('园南墙西', 14, 44, 19.2, 44, h=2.6, thick=0.36)
add_wall('园南墙东', 23.2, 44, 34, 44, h=2.6, thick=0.36)

# 门楼与街面
build_hall('门楼', 0, 2.6, 12, 4.6, bays=3, platform_h=0.45, col_h=3.8, roof_h=2.2,
           open_center=True, plaque='西门府')
build_screen_wall('影壁', 0, 11.5, w=7.0, h=3.1)
add_lion('石狮西', -4.6, -2.4)
add_lion('石狮东', 4.6, -2.4)

# 前院东西厢房
build_hall('前院西厢', -15.3, 10.5, 10.5, 5.2, bays=3, platform_h=0.4, col_h=3.3, roof_h=2.0, open_center=True)
build_hall('前院东厢', 15.3, 10.5, 10.5, 5.2, bays=3, platform_h=0.4, col_h=3.3, roof_h=2.0, open_center=True)

# 仪门
build_hall('仪门', 0, 20.5, 10, 4.2, bays=3, platform_h=0.40, col_h=3.3, roof_h=1.9, open_center=True)

# 大厅 + 月台
hall = build_hall('大厅', 0, 35, 24, 10, bays=5, platform_h=0.85, col_h=4.3, roof_h=3.0,
                  open_center=True, plaque='大厅')
# 月台（大厅前石台）与踏跺
add_box('月台', 0, 27.7, 0, 14, 3.2, 0.85, MAT_STONE, 'Buildings')
add_box('月台压边', 0, 27.7, 0.79, 14.2, 3.35, 0.07, MAT_STONE_LIGHT, 'Buildings')
for i in range(3):
    hh = 0.85 * (3 - i) / 3.0
    add_box(f'月台踏跺{i}', 0, 25.85 - i * 0.52, 0, 6.5, 0.52, hh, MAT_STONE_LIGHT, 'Buildings')
# 月台铜香炉
add_cyl('香炉座', 0, 27.6, 0.85, 0.42, 0.55, MAT_TILE_EDGE, 'Props', seg=14)
add_cyl('香炉腹', 0, 27.6, 1.40, 0.55, 0.30, MAT_GOLD, 'Props', seg=14)
add_cyl('香炉盖', 0, 27.6, 1.70, 0.36, 0.28, MAT_TILE_EDGE, 'Props', seg=14, r_top=0.08)
for dx, dy in ((-0.3, -0.2), (0.3, -0.2), (0.0, 0.32)):
    add_cyl(f'香炉足{int(dx * 10)}{int(dy * 10)}', dx, 27.6 + dy, 0.85, 0.09, 0.34, MAT_TILE_EDGE, 'Props', seg=8)

# 穿廊（中院两侧连接仪门与大厅）
build_corridor('西穿廊', -15.2, 22.8, 29.0)
build_corridor('东穿廊', 15.2, 22.8, 29.0)

# 东偏院：账房 + 厨房
build_hall('账房', 25, 29.5, 10, 4.8, bays=3, platform_h=0.35, col_h=3.2, roof_h=1.9, open_center=True, plaque='账房')
build_hall('厨房', 26, 39.2, 8.4, 4.2, bays=3, platform_h=0.30, col_h=3.1, roof_h=1.8, open_center=True)

# 垂花门
build_gateway('垂花门', 0, 44, width=3.6, col_h=3.0)

# 内宅：上房与东西厢房
inner = build_hall('内宅上房', -4, 62, 20, 9, bays=5, platform_h=0.65, col_h=3.9, roof_h=2.5,
                   open_center=True, plaque='内宅')
build_hall('内宅西厢', -18.0, 51.0, 5.6, 5.6, bays=2, platform_h=0.35, col_h=3.0, roof_h=1.8, open_center=True)
build_hall('内宅东厢', 10.0, 50.5, 5.4, 5.0, bays=2, platform_h=0.35, col_h=3.0, roof_h=1.8, open_center=True)

# 花园：翡翠轩、藏春坞、池塘、湖心亭、曲桥、假山、葡萄架
garden_hall = build_hall('翡翠轩', 20.5, 50.5, 10, 4.6, bays=3, platform_h=0.42, col_h=3.3, roof_h=2.0,
                         open_center=True, plaque='翡翠轩')
build_hall('藏春坞', 29.5, 77.5, 6.2, 3.8, bays=2, platform_h=0.35, col_h=3.0, roof_h=1.7,
           open_center=True, plaque='藏春坞')
build_pond('莲池', 24, 64, 6.5, 8.5)
build_pavilion('湖心亭', 24, 66, r=2.8)
# 曲桥：南岸 → 亭
bridge_pts = [(24.0, 55.3), (22.5, 57.6), (25.2, 59.5), (23.4, 61.6), (24.0, 62.4)]
for i in range(len(bridge_pts) - 1):
    add_bridge_segment(f'曲桥{i}', *bridge_pts[i], *bridge_pts[i + 1])
# 假山
add_rockery('假山A', 16.8, 63.5, s=1.9, seed=101)
add_rockery('假山B', 31.3, 70.5, s=1.5, seed=202)
add_rockery('假山C', 27.5, 79.5, s=1.7, seed=303)
add_rockery('假山D', 16.6, 45.8, s=1.2, seed=404)
# 葡萄架
build_trellis('葡萄架', 18.2, 79.0, w=5.0, d=4.0)
# 石桌石凳
add_stone_table('石桌', 16.0, 59.5)
# 花池
add_flowerbed('花池A', 31.6, 62.5, 2.2, 3.0, seed=1)
add_flowerbed('花池B', 16.1, 55.2, 2.2, 3.0, seed=2)
add_flowerbed('内宅花池', -4, 54.6, 9.0, 1.6, seed=3)
# 花木：柳 / 松 / 花树 / 竹
add_tree('柳A', 30.3, 54.6, h=5.6, canopy=2.4, kind='willow', seed=11)
add_tree('柳B', 17.4, 73.2, h=5.2, canopy=2.2, kind='willow', seed=22)
add_tree('松A', 31.2, 81.0, h=5.4, canopy=2.1, kind='pine', seed=33)
add_tree('松B', 16.4, 68.6, h=4.8, canopy=1.9, kind='pine', seed=44)
add_tree('花树A', 15.8, 47.6, h=4.6, canopy=1.9, kind='blossom', seed=55)
add_tree('花树B', 31.6, 47.4, h=4.4, canopy=1.8, kind='blossom', seed=66)
add_tree('花树C', 30.6, 74.4, h=4.6, canopy=1.9, kind='blossom', seed=77)
add_tree('花树D', -12.0, 51.8, h=4.4, canopy=1.8, kind='blossom', seed=88)
add_tree('松C', 12.2, 73.0, h=5.0, canopy=2.0, kind='pine', seed=99)
add_bamboo('竹A', 32.4, 52.8, n=6, h=4.6, seed=5)
add_bamboo('竹B', 15.6, 81.0, n=5, h=4.2, seed=6)

# 中院古槐
add_tree('古槐A', -11.6, 24.8, h=6.2, canopy=2.6, kind='broad', seed=201)
add_tree('古槐B', 11.6, 24.8, h=6.2, canopy=2.6, kind='broad', seed=202)

# 前街生药铺
build_hall('生药铺', 20.5, -5.2, 9, 4.4, bays=3, platform_h=0.30, col_h=3.3, roof_h=1.9,
           open_center=True, plaque='生药铺')

# ────────────────────────────────────────────────────────────────
# 7. 室内陈设：大厅 / 内宅上房 / 翡翠轩 / 藏春坞
# ────────────────────────────────────────────────────────────────
zb_hall = 0.85
# 大厅屏风与公案
add_screen('大厅屏风', 0, 35 + 5 - 1.1, zb_hall, 6.4, 2.6, panels=3)
add_table('大厅公案', 0, 36.6, zb_hall, 2.8, 1.0, 0.95)
add_chair('大厅主椅', 0, 37.6, zb_hall, rot=math.pi)
add_chair('大厅客椅左', -2.0, 36.6, zb_hall, rot=math.pi / 2)
add_chair('大厅客椅右', 2.0, 36.6, zb_hall, rot=-math.pi / 2)
# 两侧客座
for i, sx in enumerate((-7.0, 7.0)):
    add_table(f'大厅侧几{i}', sx, 34.0, zb_hall, 0.6, 1.4, 0.85)
    add_chair(f'大厅侧椅{i}A', sx, 32.6, zb_hall, rot=0.0)
    add_chair(f'大厅侧椅{i}B', sx, 35.4, zb_hall, rot=math.pi)
# 大厅灯笼
add_lantern('大厅灯左', -4.2, 33.6, zb_hall + 4.3 + 0.2, scale=1.0, light=True, energy=260.0)
add_lantern('大厅灯右', 4.2, 33.6, zb_hall + 4.3 + 0.2, scale=1.0, light=True, energy=260.0)

zb_inner = 0.65
add_bed('上房拔步床', -7.6, 64.6, zb_inner, w=2.4, d=2.7, canopy_h=2.7)
add_screen('上房屏风', -1.2, 65.0, zb_inner, 4.6, 2.4, panels=3)
add_table('上房桌', -1.0, 61.6, zb_inner, 1.9, 0.8, 0.86)
add_chair('上房椅A', -1.0, 60.8, zb_inner, rot=0.0)
add_chair('上房椅B', -2.2, 61.6, zb_inner, rot=math.pi / 2)
add_chair('上房椅C', 0.2, 61.6, zb_inner, rot=-math.pi / 2)
add_lantern('上房灯左', -4.0, 60.2, zb_inner + 3.9 + 0.2, scale=0.95, light=True, energy=200.0)
add_lantern('上房灯右', 0.4, 60.2, zb_inner + 3.9 + 0.2, scale=0.95, light=True, energy=200.0)

zb_g = 0.42
add_table('翡翠轩桌', 20.5, 50.4, zb_g, 2.2, 0.85, 0.86)
add_chair('翡翠轩椅A', 20.5, 49.6, zb_g, rot=0.0)
add_chair('翡翠轩椅B', 19.6, 50.4, zb_g, rot=math.pi / 2)
add_chair('翡翠轩椅C', 21.4, 50.4, zb_g, rot=-math.pi / 2)
add_screen('翡翠轩屏', 20.5, 52.1, zb_g, 3.4, 2.2, panels=3)
add_lantern('翡翠轩灯左', 18.0, 49.8, zb_g + 3.3 + 0.2, scale=0.85, light=True, energy=150.0)
add_lantern('翡翠轩灯右', 23.0, 49.8, zb_g + 3.3 + 0.2, scale=0.85, light=True, energy=150.0)

zb_c = 0.35
add_table('藏春坞榻', 29.5, 78.0, zb_c, 2.2, 1.5, 0.5)
add_lantern('藏春坞灯', 29.5, 77.6, zb_c + 3.0 + 0.2, scale=0.8, light=False)

# 门楼、仪门、生药铺挂灯
add_lantern('门楼灯左', -3.4, 1.8, 0.45 + 3.8 + 0.2, scale=0.95, light=True, energy=70.0)
add_lantern('门楼灯右', 3.4, 1.8, 0.45 + 3.8 + 0.2, scale=0.95, light=True, energy=70.0)
add_lantern('仪门灯', 0, 19.5, 0.40 + 3.3 + 0.2, scale=0.85, light=True, energy=80.0)
add_lantern('药铺灯', 20.5, -6.5, 0.30 + 3.3 + 0.2, scale=0.85, light=True, energy=80.0)

# ────────────────────────────────────────────────────────────────
# 8. 灯光、世界与相机
# ────────────────────────────────────────────────────────────────
sun_d = bpy.data.lights.new('主日', type='SUN')
sun_d.energy = 3.2
sun_d.angle = math.radians(3.0)
sun_d.color = (1.0, 0.90, 0.74)
sun = bpy.data.objects.new('主日', sun_d)
sun.rotation_euler = (math.radians(52), 0, math.radians(-35))
get_coll('Lights').objects.link(sun)

fill_d = bpy.data.lights.new('天光补光', type='SUN')
fill_d.energy = 0.85
fill_d.color = (0.70, 0.80, 0.95)
fill = bpy.data.objects.new('天光补光', fill_d)
fill.rotation_euler = (math.radians(62), 0, math.radians(140))
get_coll('Lights').objects.link(fill)

world = bpy.data.worlds.new('绢帛天')
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get('Background')
bg.inputs[0].default_value = (0.78, 0.72, 0.60, 1.0)
bg.inputs[1].default_value = 0.55


def add_cam(name, loc, target, lens=32):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.clip_end = 600.0
    ob = bpy.data.objects.new(name, cd)
    ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    get_coll('Cameras').objects.link(ob)
    return ob


cams = {
    'Cam_Aerial': add_cam('Cam_Aerial', (50, -26, 44), (4, 40, 0), lens=36),
    'Cam_Gate': add_cam('Cam_Gate', (0.6, -15, 2.3), (0, 4, 3.2), lens=30),
    'Cam_Court': add_cam('Cam_Court', (5.2, 24.4, 2.1), (0, 33.0, 4.0), lens=21),
    'Cam_Hall': add_cam('Cam_Hall', (-6.0, 33.8, 2.0), (0.0, 37.6, 2.3), lens=22),
    'Cam_Garden': add_cam('Cam_Garden', (20.2, 56.4, 2.2), (25.5, 67.0, 3.4), lens=22),
    'Cam_Inner': add_cam('Cam_Inner', (0, 48.2, 2.2), (-4, 62, 3.4), lens=28),
}
scene.camera = cams['Cam_Aerial']

# ────────────────────────────────────────────────────────────────
# 9. 保存工程
# ────────────────────────────────────────────────────────────────
blend_path = os.path.join(OUT_DIR, 'ximenfu.blend')
bpy.ops.wm.save_as_mainfile(filepath=blend_path)

meshes = [o for o in bpy.data.objects if o.type == 'MESH']
tris = 0
for o in meshes:
    o.data.calc_loop_triangles()
    tris += len(o.data.loop_triangles)
print('BUILD_OK objects=%d meshes=%d tris=%d materials=%d' % (
    len(bpy.data.objects), len(meshes), tris, len(bpy.data.materials)))
print('SAVED', blend_path)