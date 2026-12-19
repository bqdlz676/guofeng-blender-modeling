# -*- coding: utf-8 -*-
"""v5 雪夜灯会：中院抄手游廊、积雪堆、荷花水灯、室内陈设与暖光、飘雪粒子。"""
import bpy, math, random
from mathutils import Vector
from x4_core import (MATS as M, box, beam_between, cyl, lathe, tube, quad_uv, sphere,
                     mesh_obj, get_coll, STATS)
from x4_arch import boxes_mesh, column_unit, railing_run, lantern, finial
from x4_props import incense_burner, drape
from x4_nature import icosphere_obj


def _area_light(name, loc, size, energy, color=(1.0, 0.70, 0.42), rot=(0, 0, 0)):
    ld = bpy.data.lights.new(name, 'AREA')
    ld.energy = energy
    ld.color = color
    ld.shape = 'RECTANGLE'
    ld.size = size[0]; ld.size_y = size[1]
    lo = bpy.data.objects.new(name, ld)
    get_coll('Lights').objects.link(lo)
    lo.location = loc
    lo.rotation_euler = rot
    return lo


def _point_light(name, loc, energy, color=(1.0, 0.58, 0.30), radius=0.2):
    ld = bpy.data.lights.new(name, 'POINT')
    ld.energy = energy
    ld.color = color
    ld.shadow_soft_size = radius
    lo = bpy.data.objects.new(name, ld)
    get_coll('Lights').objects.link(lo)
    lo.location = loc
    return lo


# ------------------------------------------------------------------ 抄手游廊
def side_corridor(name, side, y0, y1, coll='Buildings'):
    """中院东西两侧抄手游廊：柱列、单坡瓦顶、椽条、挂落、美人靠与廊灯。"""
    xw = side * 10.72           # 院墙内皮
    xc = side * 8.86            # 廊柱一线
    hcol = 2.62
    length = y1 - y0
    ymid = (y0 + y1) / 2.0
    xmid = (xw + xc) / 2.0
    wfloor = abs(xw - xc) + 0.95
    # 廊台基
    box(f'{name}_floor', xmid, ymid, -0.02, wfloor, length + 0.6, 0.17, M['stone_garden'], coll)
    box(f'{name}_step', xc - side * 0.56, ymid, -0.02, 0.34, length + 0.35, 0.11, M['stone'], coll)
    # 柱列
    n = max(3, int(round(length / 2.45)) + 1)
    ys = [y0 + 0.32 + (length - 0.64) * i / (n - 1) for i in range(n)]
    for i, y in enumerate(ys):
        column_unit(f'{name}_col{i}', xc, y, 0.12, hcol, coll, r=0.155)
        box(f'{name}_cap{i}', xc, y, 0.12 + hcol - 0.04, 0.42, 0.34, 0.12, M['wood_dark'], coll)
        beam_between(f'{name}_tie{i}', (xc, y, 0.12 + hcol - 0.16), (xw - side * 0.12, y, 3.30),
                     0.13, 0.16, M['wood_dark'], coll)
        # 雀替小角撑
        beam_between(f'{name}_bracket{i}', (xc - side * 0.02, y, 0.12 + hcol - 0.42),
                     (xc - side * 0.34, y, 0.12 + hcol - 0.08), 0.07, 0.10, M['wood_dark'], coll)
    # 檐枋 + 檐桁
    beam_between(f'{name}_eave', (xc, y0 - 0.12, 0.12 + hcol + 0.02), (xc, y1 + 0.12, 0.12 + hcol + 0.02),
                 0.17, 0.20, M['wood_dark'], coll)
    beam_between(f'{name}_plate', (xw - side * 0.16, y0 - 0.12, 3.36), (xw - side * 0.16, y1 + 0.12, 3.36),
                 0.16, 0.16, M['wood_dark'], coll)
    # 单坡屋面
    x_wall = xw - side * 0.10
    x_eave = xc - side * 0.62
    z_w, z_e = 3.68, 2.90
    ye0, ye1 = y0 - 0.30, y1 + 0.30
    top = [(x_wall, ye0, z_w), (x_eave, ye0, z_e), (x_eave, ye1, z_e), (x_wall, ye1, z_w)]
    if side > 0:
        top = [top[1], top[0], top[3], top[2]]
    uvtop = [(0, 0), (3.2, 0), (3.2, (ye1 - ye0) * 1.15), (0, (ye1 - ye0) * 1.15)]
    quad_uv(f'{name}_roof', top, M['roof'], coll, uvtop)
    bot = [(p[0], p[1], p[2] - 0.10) for p in top]
    quad_uv(f'{name}_roof_under', [bot[3], bot[2], bot[1], bot[0]], M['wood_plank'], coll,
            [(0, 0), (0, 2.4), ((ye1 - ye0) * 0.8, 2.4), ((ye1 - ye0) * 0.8, 0)])
    # 檐口封板与滴水瓦当节奏
    box(f'{name}_fascia', x_eave, ymid, z_e - 0.12, 0.10, ye1 - ye0, 0.15, M['wood_dark'], coll)
    nd = int((ye1 - ye0) / 0.26)
    drips = []
    for k in range(nd):
        yy = ye0 + (k + 0.5) * (ye1 - ye0) / nd
        drips.append((x_eave - side * 0.015, yy, z_e - 0.075, 0.10, 0.075, 0.11))
        if k % 2 == 0:
            drips.append((x_eave - side * 0.035, yy, z_e - 0.135, 0.06, 0.11, 0.08))
    boxes_mesh(f'{name}_drips', drips, M['roof_rib'], coll)
    # 椽条
    nb = int((ye1 - ye0) / 0.46)
    for k in range(nb):
        yy = ye0 + 0.2 + k * (ye1 - ye0 - 0.4) / max(1, nb - 1)
        beam_between(f'{name}_rafter{k}', (x_wall, yy, z_w - 0.13), (x_eave - side * 0.04, yy, z_e - 0.13),
                     0.065, 0.075, M['wood_dark'], coll)
    # 屋脊
    box(f'{name}_ridge', x_wall - side * 0.04, ymid, z_w - 0.03, 0.24, ye1 - ye0 + 0.12, 0.18, M['ridge'], coll)
    finial(x_wall - side * 0.04, ye0, z_w + 0.14, coll, scale=0.42)
    finial(x_wall - side * 0.04, ye1, z_w + 0.14, coll, scale=0.42)
    # 美人靠（栏杆 + 坐板）
    railing_run(f'{name}_rail', (xc, y0 + 0.36), (xc, y1 - 0.36), 0.18, 0.46, coll,
                n_posts=max(4, n * 2 - 1), mat=M['walnut'], style='wood')
    xb = xc - side * 0.27
    box(f'{name}_bench', xb, ymid, 0.55, 0.36, length - 0.95, 0.065, M['walnut'], coll)
    for i, y in enumerate(ys):
        beam_between(f'{name}_benchbrk{i}', (xc, y, 0.48), (xb - side * 0.02, y, 0.545), 0.07, 0.08, M['wood_dark'], coll)
    # 廊下挂落（雀替之间的简化花格）
    for i in range(n - 1):
        y_a, y_b = ys[i] + 0.28, ys[i + 1] - 0.28
        zm = 0.12 + hcol - 0.18
        beam_between(f'{name}_latheTop{i}', (xc, y_a, zm), (xc, y_b, zm), 0.055, 0.06, M['wood_dark'], coll)
        nv = 5
        for j in range(nv):
            yy = y_a + (y_b - y_a) * (j + 0.5) / nv
            box(f'{name}_latheV{i}_{j}', xc, yy, zm - 0.20, 0.05, 0.05, 0.20, M['wood_dark'], coll)
    # 廊灯：每两跨一盏，红暖交替
    bay = 0
    li = 0
    for i in range(n - 1):
        if i % 2 == 0:
            yy = (ys[i] + ys[i + 1]) / 2.0
            lantern(f'{name}_lan{li}', xc - side * 0.07, yy, z_e - 0.005, 0.15, coll, size=0.235,
                    glow_mat=M['lantern_red'] if li % 2 == 0 else M['lantern_warm'],
                    light_energy=18.0, tassel_len=0.16)
            li += 1
    # 廊内暖补光：让椽条、美人靠与廊墙显形，外冷内暖
    nfill = max(1, int(length / 6.2))
    for i in range(nfill):
        fy = y0 + length * (i + 0.5) / nfill
        _point_light(f'{name}_fill{i}', (xmid, fy, 2.48), 56.0, (1.0, 0.63, 0.36), 0.45)
    return li


def relocate_mid_planting():
    """游廊落地前把挡在廊内的竹丛与贴近廊柱的花树挪开，避免穿模。"""
    for ob in bpy.data.objects:
        nm = ob.name
        if nm.startswith('MidBambooE'):
            ob.location.x += 2.8; ob.location.y += 15.8
        elif nm.startswith('MidBlossomL'):
            ob.location.x += 1.15; ob.location.y += 2.7
        elif nm.startswith('MidBlossomR'):
            ob.location.x -= 1.15; ob.location.y += 2.7


def refine_mid_parterre():
    """把中院花圃的碎叶贴片换成覆雪黄杨球：雪地中不再出现漂浮的菱形叶片。"""
    for ob in list(bpy.data.objects):
        if ob.name.startswith('MidShrub') or ob.name.startswith('MidFlower'):
            bpy.data.objects.remove(ob, do_unlink=True)
    rng = random.Random(881)
    coll = 'Props'
    for sx in (-1, 1):
        for i in range(30):
            px = sx * 5.6 + rng.uniform(-1.70, 1.70)
            py = 22.1 + rng.uniform(0.0, 7.0)
            r = rng.uniform(0.22, 0.42)
            rz = r * rng.uniform(0.78, 1.0)
            icosphere_obj(f'MidBox{sx}_{i}', px, py, 0.23 + rz * 0.28, r, r * rng.uniform(0.85, 1.15), rz,
                          M['boxwood'], coll,
                          seed=910 + i + (7 if sx > 0 else 0), subdiv=2, rough=0.32, smooth=True)


def build_middle_corridors():
    relocate_mid_planting()
    refine_mid_parterre()
    n = 0
    n += side_corridor('CorrW', -1, 21.55, 40.85)
    n += side_corridor('CorrE1', 1, 21.55, 23.95)
    n += side_corridor('CorrE2', 1, 27.75, 40.85)
    print('CORRIDORS built, lanterns=%d' % n)


# ------------------------------------------------------------------ 室内升级
def _stand_lamp(name, x, y, z0, coll='Buildings', height=1.74, glow_mat=None, light_energy=30.0):
    glow_mat = glow_mat or M['lantern_warm']
    cyl(name + '_base', x, y, z0, 0.27, 0.09, M['bronze'], coll, 18, 0.24)
    cyl(name + '_base2', x, y, z0 + 0.09, 0.16, 0.08, M['gold'], coll, 16, 0.11)
    cyl(name + '_stem', x, y, z0 + 0.15, 0.035, height - 0.15, M['bronze'], coll, 10, 0.028)
    # 中段装饰盘
    for k, dz in enumerate((0.55, 1.05)):
        cyl(f'{name}_knot{k}', x, y, z0 + dz, 0.075, 0.035, M['gold'], coll, 12, 0.06)
    zd = z0 + height - 0.08
    cyl(name + '_tray', x, y, zd, 0.17, 0.045, M['bronze'], coll, 16, 0.15)
    # 绢灯罩（收腰宫灯式）
    prof = [(0.09, zd + 0.045), (0.155, zd + 0.10), (0.185, zd + 0.28),
            (0.185, zd + 0.46), (0.150, zd + 0.58), (0.085, zd + 0.62)]
    lathe(name + '_shade', x, y, prof, glow_mat, coll, 18, True, True, False)
    # 竖棱
    for k in range(8):
        a = math.pi * 2 * k / 8
        pts = [(x + r * math.cos(a), y + r * math.sin(a), zz) for r, zz in prof]
        tube(f'{name}_rib{k}', pts, 0.012, M['wood_dark'], coll, 4, False)
    cyl(name + '_capB', x, y, zd + 0.032, 0.11, 0.022, M['gold'], coll, 14)
    cyl(name + '_capT', x, y, zd + 0.655, 0.095, 0.035, M['gold'], coll, 14, 0.07)
    cyl(name + '_fin', x, y, zd + 0.69, 0.026, 0.09, M['gold'], coll, 8, 0.012)
    if light_energy > 0:
        _point_light(name + '_L', (x, y, zd + 0.33), light_energy, (1.0, 0.62, 0.32), 0.22)


def hall_upgrade():
    top = 0.62
    coll = 'Buildings'
    # 提亮顶棚材质
    for nm in ('HallCeiling', 'ShangCeiling'):
        ob = bpy.data.objects.get(nm)
        if ob is not None:
            ob.data.materials.clear()
            ob.data.materials.append(M['ceiling_hall'])
    # 屏风两侧垂落红绸
    drape('HallDrapeL', -4.30, -3.52, 39.90, 4.50, 3.86, coll, M['silk_red'], folds=4.5, amp=0.075)
    drape('HallDrapeR', 3.52, 4.30, 39.90, 4.50, 3.86, coll, M['silk_red'], folds=4.5, amp=0.075)
    for sx, xa, xb in ((-1, -4.30, -3.52), (1, 3.52, 4.30)):
        xm = (xa + xb) / 2.0
        box(f'HallDrapeTie{sx}', xm, 39.83, 2.42, 0.78, 0.075, 0.095, M['gold'], coll)
        cyl(f'HallDrapeTassel{sx}', xm, 39.78, 2.05, 0.045, 0.38, M['tassel'], coll, 10, 0.06, True, False)
    # 屏风两侧落地宫灯
    _stand_lamp('HallStandLampL', -4.55, 38.55, top, coll, light_energy=44.0)
    _stand_lamp('HallStandLampR', 4.55, 38.55, top, coll, light_energy=44.0)
    # 顶棚向上的暖反光与地面补光
    _area_light('HallCeilBounce', (0.0, 37.2, top + 3.42), (6.2, 3.6), 82, (1.0, 0.58, 0.30), rot=(math.pi, 0, 0))
    _area_light('HallFrontWarm', (-2.0, 33.2, top + 2.75), (3.5, 0.9), 62, (1.0, 0.64, 0.36),
                rot=(math.radians(72), 0, math.radians(-22)))


def inner_upgrade():
    top = 0.55
    coll = 'Buildings'
    # 拔步床侧第二盏宫灯与茶席边落地灯
    _stand_lamp('ShangFloorLamp', 2.95, 64.85, top, coll, light_energy=26.0)
    # 床前红绸帐幔（半掩）
    drape('ShangBedDrapeL', -6.25, -5.62, 61.78, 4.12, 3.42, coll, M['silk_red'], folds=4.0, amp=0.07)
    drape('ShangBedDrapeR', -3.05, -2.42, 61.78, 4.12, 3.42, coll, M['silk_red'], folds=4.0, amp=0.07)
    # 顶棚向上暖反光 + 门口暖光
    _area_light('ShangCeilBounce', (0.0, 63.6, top + 3.05), (5.4, 3.2), 78, (1.0, 0.58, 0.32), rot=(math.pi, 0, 0))


# ------------------------------------------------------------------ 水灯与积雪
def floating_lanterns():
    coll = 'Garden'
    wz = 0.068
    spots = [(20.0, 65.8), (21.4, 64.2), (19.6, 69.0), (21.8, 71.8), (23.6, 72.9),
             (32.5, 66.2), (32.0, 71.0), (33.3, 68.6), (23.4, 64.4), (25.2, 72.9)]
    for i, (x, y) in enumerate(spots):
        z0 = wz + 0.004
        cyl(f'WaterLan{i}_pad', x, y, z0, 0.20, 0.028, M['leaf_dark'], coll, 16)
        for k in range(8):
            a = math.pi * 2 * k / 8 + (i % 3) * 0.2
            dx, dy = 0.13 * math.cos(a), 0.13 * math.sin(a)
            sphere(f'WaterLan{i}_pet{k}', x + dx, y + dy, z0 + 0.075, 0.06, M['lantern_warm'], coll,
                   10, 5, scale=(1.75, 0.85, 0.55))
        sphere(f'WaterLan{i}_core', x, y, z0 + 0.095, 0.062, M['paper'], coll, 12, 7, scale=(1, 1, 0.9))
        _point_light(f'WaterLan{i}_L', (x, y, z0 + 0.17), 5.5, (1.0, 0.56, 0.24), 0.12)


def snow_drifts():
    coll = 'Ground'
    rng = random.Random(515)
    k = 0

    def add(x, y, rx=None, ry=None, rz=None, z=0.025):
        nonlocal k
        rx = rx if rx is not None else rng.uniform(0.45, 0.95)
        ry = ry if ry is not None else rng.uniform(0.30, 0.58)
        rz = rz if rz is not None else rng.uniform(0.10, 0.20)
        icosphere_obj(f'SnowDrift{k}', x, y, z, rx, ry, rz, M['snow'], coll,
                      seed=700 + k, subdiv=2, rough=0.42, smooth=True)
        k += 1

    # 中院：廊前与花圃边
    for sx in (-1, 1):
        y = 22.2
        while y < 40.6:
            add(sx * (8.20 + rng.uniform(-0.10, 0.08)), y + rng.uniform(-0.3, 0.3))
            y += rng.uniform(1.9, 2.5)
        y = 23.2
        while y < 39.8:
            add(sx * rng.uniform(4.6, 5.3), y)
            y += rng.uniform(2.6, 3.6)
        # 前院墙根
        y = 7.4
        while y < 19.2:
            add(sx * (10.05 + rng.uniform(-0.08, 0.05)), y)
            y += rng.uniform(2.2, 2.9)
        # 后院墙根
        y = 43.6
        while y < 56.0:
            add(sx * (8.0 + rng.uniform(-0.1, 0.1)), y)
            y += rng.uniform(2.8, 3.6)
    # 花园围墙内侧（避开月洞门与翡翠轩）
    y = 43.5
    while y < 84.5:
        add(11.65 + rng.uniform(0, 0.2), y, rx=rng.uniform(0.5, 1.1), ry=rng.uniform(0.35, 0.6))
        add(38.05 - rng.uniform(0, 0.2), y + 1.1, rx=rng.uniform(0.5, 1.1), ry=rng.uniform(0.35, 0.6))
        y += rng.uniform(2.8, 3.8)
    for x in [12.4 + i * 2.6 for i in range(4)] + [26.0 + i * 2.6 for i in range(5)]:
        add(x, 40.95 + rng.uniform(-0.08, 0.12), rx=rng.uniform(0.55, 1.0), ry=rng.uniform(0.3, 0.5))
    for i in range(10):
        x = 12.4 + i * 2.85
        if abs(x - 23.5) > 1.8:
            add(x, 85.0 - rng.uniform(0.0, 0.2), rx=rng.uniform(0.55, 1.05), ry=rng.uniform(0.3, 0.5))
    # 池岸雪堤
    for deg in (-168, -140, -112, -62, -35, -12, 32, 58, 88, 118, 148, 172):
        a = math.radians(deg)
        x = 25.8 + 8.55 * 1.07 * math.cos(a)
        y = 68.2 + 6.05 * 1.07 * math.sin(a)
        add(x, y, rx=rng.uniform(0.55, 0.95), ry=rng.uniform(0.34, 0.55), rz=rng.uniform(0.10, 0.17), z=0.06)
    # 临街墙根
    for x in (-13.2, -10.6, -8.2, 8.0, 10.4, 13.0, 15.6, 18.4, 21.0, 24.0, 27.2, 30.5, 33.8, 36.8):
        add(x, -1.30 + rng.uniform(-0.08, 0.08), rx=rng.uniform(0.6, 1.15), ry=rng.uniform(0.3, 0.48), rz=rng.uniform(0.11, 0.19))
    print('SNOW_DRIFTS', k)


# ------------------------------------------------------------------ 飘雪
def _indoor(x, y, z):
    """屋顶/廊顶之下不落室内雪，避免雪花穿过顶棚落在厅堂里。"""
    if -8.5 < x < 8.5 and 30.8 < y < 42.4 and z < 5.5:
        return True
    if -8.5 < x < 8.5 and 57.6 < y < 67.0 and z < 5.3:
        return True
    if -6.3 < x < 6.3 and -1.2 < y < 5.6 and z < 5.9:
        return True
    if -4.5 < x < 4.5 and 17.5 < y < 22.0 and z < 4.9:
        return True
    if 18.2 < x < 28.8 and 48.2 < y < 54.3 and z < 4.9:
        return True
    if (x - 29.3) ** 2 + (y - 69.4) ** 2 < 3.9 ** 2 and z < 5.1:
        return True
    if 8.35 < abs(x) < 10.95 and 21.2 < y < 41.2 and z < 3.9:
        return True
    return False


def make_snowfall():
    rng = random.Random(20261219)
    verts = []
    faces = []
    clusters = [
        ((-10.5, 10.5), (7.0, 42.5), (0.15, 10.5), 3600, 0.008, 0.020),
        ((12.0, 36.0), (46.0, 80.0), (0.15, 11.5), 4300, 0.008, 0.021),
        ((-12.5, 12.5), (-13.5, 5.5), (0.15, 9.5), 2100, 0.008, 0.020),
        ((-6.0, 40.0), (-12.0, 88.0), (6.0, 26.0), 900, 0.024, 0.048),
        ((-25.0, 48.0), (88.0, 120.0), (0.5, 18.0), 600, 0.024, 0.048),
    ]
    for (x0, x1), (y0, y1), (z0, z1), cnt, smin, smax in clusters:
        made = 0
        tries = 0
        while made < cnt and tries < cnt * 3:
            tries += 1
            cx = rng.uniform(x0, x1); cy = rng.uniform(y0, y1); cz = rng.uniform(z0, z1)
            if _indoor(cx, cy, cz):
                continue
            r = rng.uniform(smin, smax)
            elong = 1.0 if rng.random() < 0.66 else rng.uniform(1.35, 1.75)
            a = rng.uniform(0, 6.283)
            tx, ty, tz = math.cos(a), math.sin(a), rng.uniform(-0.30, 0.30)
            u = Vector((tx, ty, tz)).normalized() * r
            v = Vector((-ty * 0.45, tx * 0.45, 1.0)).normalized() * (r * elong)
            base = len(verts)
            # 六边形薄片：远景读成圆润雪点而不是方纸片
            for k in range(6):
                ang = k * math.pi / 3.0 + rng.uniform(-0.18, 0.18)
                p = Vector((cx, cy, cz)) + u * math.cos(ang) + v * math.sin(ang)
                verts.append((p.x, p.y, p.z))
            faces.append(tuple(range(base, base + 6)))
            made += 1
    ob = mesh_obj('Snowfall', verts, faces, M['snow_fall'], 'Lights', smooth=False)
    ob.visible_shadow = False
    try:
        ob.visible_diffuse = False
        ob.visible_glossy = False
    except Exception:
        pass
    print('SNOWFALL flakes=%d' % (len(faces)))


# ------------------------------------------------------------------ 灯光调校
def tune_lights():
    mult = {
        'HallFill': 1.10, 'HallAltarWash': 1.50,
        'ShangFill': 1.26, 'ShangBedWash': 1.75, 'ShangBedLamp': 1.65, 'ShangQuiltFill': 1.45,
        'GardenAccentWillow': 1.38, 'GardenPondGlow': 1.40, 'GardenAccentPav': 1.35,
        'PavFill': 1.32, 'MoonGateWash': 1.30, 'MoonGateSoftFill': 1.35,
        'GateWinWash': 1.15, 'GateEaveSpill': 1.15, 'YimenWash': 1.18, 'YimenCourtFill': 1.25,
    }
    prefix_mult = {
        'HallLantern': 1.25, 'ShangLantern': 1.25,
    }
    for ob in bpy.data.objects:
        if ob.type != 'LIGHT':
            continue
        e = ob.data.energy
        nm = ob.name
        if nm in mult:
            ob.data.energy = e * mult[nm]
        else:
            for p, m in prefix_mult.items():
                if nm.startswith(p):
                    ob.data.energy = e * m
                    break
