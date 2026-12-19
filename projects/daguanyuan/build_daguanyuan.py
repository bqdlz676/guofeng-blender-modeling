# -*- coding: utf-8 -*-
"""大观园总装：以水为骨、曲径串院、数字堆叠假山、藏露框景；Blender 5.3 无头构建。
运行：blender -b --python build_daguanyuan.py
"""
import bpy, os, sys, math, time, random, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import dg_core as C
from dg_core import (make_materials, get_coll, box, cyl, lathe, tube, text_obj, inst_obj, STATS, rng)
import dg_nature as N
import dg_arch as A
import dg_plants as P
import dg_stage as S
import dg_props as PR
from mathutils import Vector
PI = math.pi
T0 = time.time()


def log(*a):
    print('[DG %.1fs]' % (time.time() - T0), *a, flush=True)


# ---------- 清场 ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
M = make_materials()
COLL_ARCH = get_coll('01_Architecture')
COLL_WALL = get_coll('02_Walls_Paths')
COLL_LAND = get_coll('03_Terrain_Water')
COLL_ROCK = get_coll('04_Rockery')
COLL_PLANT = get_coll('05_Plants')
COLL_FAR = get_coll('06_FarMountains')
COLL_LIGHT = get_coll('07_Lights')
COLL_CAM = get_coll('08_Cameras')
G = N.ground_z

log('materials ready')
N.init_rock_templates(M)
P.init_plant_templates(M)
log('templates ready', len(N.ROCK_TPL), len(P.PLANT_TPL))

# ---------- 地形 / 水 / 曲径 / 远山 ----------
N.build_terrain(M, COLL_LAND)
N.build_paths(M, COLL_WALL)
N.build_far_mountains(M, COLL_FAR)
log('terrain/water/paths/mountains built')


# ---------- 园墙 ----------
def wall_line(name, p0, p1, coll, height=2.8, thick=0.52, step=11.0, M=None):
    M = M or globals()['M']
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    n = max(1, int(math.ceil(L / step)))
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        q0 = (p0[0] + dx * t0, p0[1] + dy * t0)
        q1 = (p0[0] + dx * t1, p0[1] + dy * t1)
        mx, my = (q0[0] + q1[0]) / 2, (q0[1] + q1[1]) / 2
        z0 = min(G(q0[0], q0[1]), G(q1[0], q1[1]), G(mx, my)) - 0.25
        top = max(G(q0[0], q0[1]), G(q1[0], q1[1]), G(mx, my)) + height
        A.wall_straight(f'{name}_{i}', q0, q1, z0, max(height * 0.8, top - z0), thick, M, coll)


def wall_level(name, p0, p1, coll, height=2.9, thick=0.48, step=7.0):
    """院内花墙：基准取高点，保证墙顶大致齐平。"""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    n = max(1, int(math.ceil(L / step)))
    gmax = max(G(p0[0], p0[1]), G(p1[0], p1[1]), G((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2))
    gmin = min(G(p0[0], p0[1]), G(p1[0], p1[1]), G((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2))
    z0 = gmin - 0.35
    top = gmax + height
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        q0 = (p0[0] + dx * t0, p0[1] + dy * t0)
        q1 = (p0[0] + dx * t1, p0[1] + dy * t1)
        A.wall_straight(f'{name}_{i}', q0, q1, z0, top - z0, thick, M, coll)


def flat_bridge_rails(name, p0, p1, z, width, thickness=0.26, rail_h=0.72):
    ang = A.bridge_flat(name, p0, p1, z, width, M, COLL_ARCH, thickness)
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    nx, ny = -dy / L, dx / L
    off = width / 2 - 0.10
    for s in (-1, 1):
        q0 = (p0[0] + nx * off * s, p0[1] + ny * off * s)
        q1 = (p1[0] + nx * off * s, p1[1] + ny * off * s)
        A.stone_railing(f'{name}_rail{s}', q0, q1, z, M['stone'], COLL_ARCH, height=rail_h, interval=1.5)
    return ang


# 园墙
wall_line('Wall_S_e', (7.0, -61.4), (78, -61.4), COLL_WALL)
wall_line('Wall_S_w', (-78, -61.4), (-7.0, -61.4), COLL_WALL)
wall_line('Wall_W', (-78, -61.4), (-78, 78), COLL_WALL)
wall_line('Wall_E', (78, -61.4), (78, 78), COLL_WALL)
wall_line('Wall_N', (-78, 78), (78, 78), COLL_WALL)
log('perimeter walls built')

# ---------- 正门 / 翠嶂 / 沁芳亭桥 ----------
zf_gate, zr_gate = A.main_gate('MainGate', 0, -61.0, 12.6, 5.0, G(0, -61) - 0.52, M, COLL_ARCH, plaque_text='大观园')
log('gate built')

# 翠嶂大假山：正轴线上留洞，形成“曲径通幽”框景
n_cz = N.stack_mound('Cuizhang', 0.0, -43.0, 10.5, 5.0,
                     [(-6.0, 0.3, 8.8, 4.8), (6.2, 0.6, 9.6, 5.0), (-1.7, 0.8, 6.2, 3.2), (2.3, -0.6, 6.7, 3.4), (0.0, 1.5, 4.8, 2.3)],
                     COLL_ROCK, layers=14, fill=0.70, cave=(0, 0, 1.95, 3.55), seed=1)
log('Cuizhang rocks', n_cz)
# 翠嶂两侧的松枫与灌木
P.tree_pine('CuizhangPine1', -12.5, -46.5, M, COLL_PLANT, height=11.0, spread=3.8, seed=101)
P.tree_pine('CuizhangPine2', 13.0, -42.5, M, COLL_PLANT, height=12.2, spread=4.0, seed=102)
P.tree_pine('CuizhangPine3', -10.0, -36.5, M, COLL_PLANT, height=9.2, spread=3.2, seed=103)
P.tree_broad('CuizhangMaple1', 10.5, -49.0, M, COLL_PLANT, kind='maple', height=7.4, spread=3.4, seed=104)
P.tree_broad('CuizhangMaple2', -8.6, -52.0, M, COLL_PLANT, kind='maple', height=6.8, spread=3.2, seed=105)
N.rocks_cluster('CuiRocks', 12.0, -36.0, COLL_ROCK, n=7, spread=3.0, size=(0.5, 1.2))
# 门内两侧石灯
for i, (lx, ly) in enumerate([(2.4, -55.5), (-2.4, -55.5), (2.5, -33.0), (-2.5, -33.0)]):
    A.stone_lamp(f'GateLamp{i}', lx, ly, G(lx, ly) - 0.05, 0.95, M['stone'], M['lantern_amber'], COLL_ARCH, light_energy=(14 if i < 2 else 0))

# 沁芳亭桥（前景垂柳/芦苇/岸石，做近景层次）
P.tree_willow('QinfangWillowW', -16.2, -13.8, M, COLL_PLANT, height=6.6, spread=3.8, seed=771, lean=(0.22, 0.08), curtains=30)
P.reeds_cluster('QinfangReeds', -11.0, -12.2, 3.2, 1.6, 60, COLL_PLANT, seed=772)
A.arch_bridge('QinfangBridge', 0.0, -8.0, 14.4, 4.4, 2.35, 0.10, M, COLL_ARCH, rot=0.0, rails=True)
A.pavilion('QinfangPav', 0.0, -8.0, 2.45 - 0.34, 1.62, 4, M, COLL_ARCH, col_h=2.65, roof_h=2.60, plaque_text='沁芳', railing=True)
log('Cuizhang + Qinfang bridge built')

# ---------- 怡红院 ----------
YH = (44.0, -8.5)
zf_yh, zr_yh = A.hall('YihongHall', YH[0], YH[1], 16.0, 9.6, G(*YH) - 0.35, 0.0, M, COLL_ARCH,
                      bays=5, col_h=4.1, roof='hip', roof_h=3.15, wall_mat=M['plaster_red'],
                      col_mat=M['column'], platform_h=0.6, open_front=True, plaque_text='怡红院',
                      lanterns=4, lit=True, interior=True, back_windows=2, lattice_pattern='ice')
# 厅内木地板（整厅），再放绛芸轩内室
box('YihongHallFloor', YH[0], YH[1], zf_yh - 0.01, 15.4, 9.0, 0.04, M['floor_wood'], COLL_ARCH)
A.interior_yihong(YH[0], YH[1] + 9.6 / 2 - 2.35, zf_yh + 0.02, M, COLL_ARCH)
# 门屋与院墙
zf_yhg, _ = A.hall('YihongGate', 44.0, -26.2, 5.6, 3.9, G(44, -26.2) - 0.3, 0.0, M, COLL_ARCH,
                   bays=1, col_h=2.8, roof='hip', roof_h=1.85, wall_mat=M['plaster_red'],
                   col_mat=M['column'], platform_h=0.36, open_front=False, plaque_text='怡红院',
                   lanterns=2, lit=True)
A.steps('YihongGate_steps', 44.0, -26.2, zf_yhg, 3.4, 0, 0, 0, M['stone'], COLL_ARCH)
wall_level('YihongWall_S_w', (31.5, -26.2), (41.2, -26.2), COLL_WALL, height=2.7)
wall_level('YihongWall_S_e', (46.8, -26.2), (56.5, -26.2), COLL_WALL, height=2.7)
wall_level('YihongWall_W', (31.5, -26.2), (31.5, -11.9), COLL_WALL, height=2.7)
wall_level('YihongWall_E', (56.5, -26.2), (56.5, -11.9), COLL_WALL, height=2.7)
wall_level('YihongWall_N_w', (31.5, -11.9), (33.2, -11.9), COLL_WALL, height=2.7)
wall_level('YihongWall_N_e', (54.75, -11.9), (56.5, -11.9), COLL_WALL, height=2.7)
# 东西配房（面朝院内）
A.hall('YihongWestWing', 35.2, -7.6, 8.6, 3.9, G(35.2, -7.6) - 0.3, PI / 2, M, COLL_ARCH,
       bays=3, col_h=3.2, roof='hip', roof_h=2.3, wall_mat=M['plaster'], col_mat=M['column'],
       platform_h=0.4, open_front=True, lanterns=2, lit=True)
A.hall('YihongEastWing', 52.8, -7.6, 8.6, 3.9, G(52.8, -7.6) - 0.3, -PI / 2, M, COLL_ARCH,
       bays=3, col_h=3.2, roof='hip', roof_h=2.3, wall_mat=M['plaster'], col_mat=M['column'],
       platform_h=0.4, open_front=True, lanterns=2, lit=True)
# 院中假山、海棠、芭蕉
n_yh = N.stack_mound('YihongRock', 52.6, -20.8, 2.0, 1.65, [(0.0, 0.0, 3.4, 1.55), (-0.7, 0.3, 2.6, 1.25)], COLL_ROCK, layers=8, fill=0.72, seed=11)
P.tree_broad('YihongHaitang1', 33.8, -15.9, M, COLL_PLANT, kind='pink', height=5.8, spread=2.7, clusters=13, seed=111)
P.tree_broad('YihongHaitang2', 50.6, -18.4, M, COLL_PLANT, kind='pink', height=5.6, spread=2.6, clusters=12, seed=112)
P.banana_clump('YihongBajiao1', 53.2, -16.0, 1.05, M, COLL_PLANT)
P.banana_clump('YihongBajiao2', 35.2, -14.2, 0.95, M, COLL_PLANT)
for i, (lx, ly) in enumerate([(42.0, -22.0), (46.0, -22.0), (42.0, -17.8), (46.0, -17.8)]):
    A.stone_lamp(f'YihongLamp{i}', lx, ly, G(lx, ly) + 0.02, 0.72, M['stone'], M['lantern_amber'], COLL_ARCH, light_energy=(10 if i < 2 else 0))
log('Yihong built')

# ---------- 潇湘馆 ----------
XX = (-48.0, 15.5)
zf_xx, zr_xx = A.hall('XiaoxiangHall', XX[0], XX[1], 12.0, 8.2, G(*XX) - 0.35, 0.0, M, COLL_ARCH,
                      bays=3, col_h=3.5, roof='hip', roof_h=2.75, wall_mat=M['plaster'],
                      col_mat=M['column_dark'], platform_h=0.5, open_front=True, plaque_text='潇湘馆',
                      lanterns=2, lit=True, interior=False)
# 书窗内景暗示：案、灯、书卷、暖光
box('XX_desk', -48.0, 13.3, zf_xx + 0.74, 1.9, 0.62, 0.07, M['wood'], COLL_ARCH)
for sx in (-1, 1):
    for sy in (-1, 1):
        box(f'XX_deskleg{sx}{sy}', -48.0 + sx * 0.8, 13.3 + sy * 0.23, zf_xx, 0.08, 0.08, 0.74, M['wood'], COLL_ARCH)
box('XX_scroll', -48.25, 13.3, zf_xx + 0.79, 0.8, 0.32, 0.03, M['fabric_cream'], COLL_ARCH, rot=0.1)
cyl('XX_vase', -47.2, 13.42, zf_xx + 0.77, 0.09, 0.28, M['ceramic'], COLL_ARCH, seg=10, r_top=0.05)
lathe('XX_lamp', -47.0, 13.1, [(0.05, zf_xx + 0.78), (0.16, zf_xx + 0.98), (0.10, zf_xx + 1.12), (0.03, zf_xx + 1.18)], M['paper_lit'], COLL_ARCH, seg=12)
A.point_light('L_XiaoxiangRoom', -48.0, 14.0, zf_xx + 2.1, 70, (1.0, 0.55, 0.25), 0.5, COLL_ARCH)
# 院墙与东墙月洞门
wall_level('XXWall_S', (-59, -2), (-37, -2), COLL_WALL, height=2.9)
wall_level('XXWall_W', (-59, -2), (-59, 22), COLL_WALL, height=2.9)
wall_level('XXWall_N', (-59, 22), (-37, 22), COLL_WALL, height=2.9)
# 东墙：月洞段（y -2..10）+ 直线段（10..22）
z_moon = min(G(-37, -2), G(-37, 4), G(-37, 10)) - 0.15
A.moon_wall('XXMoonWall', -37.0, 4.0, z_moon, 12.0, 3.22, 0.48, 1.16, M, COLL_WALL, rot=PI / 2, hole_z=1.32)
A.plaque('XXMoonPlaque', '潇湘馆', -37.0 - 0.30, 4.0, z_moon + 2.90, 1.28, 0.44, M['plaque'], M['gold'], COLL_ARCH, rot=PI / 2)
A.stone_lamp('XXMoonLampOut', -34.2, 6.2, G(-34.2, 6.2) - 0.02, 1.05, M['stone'], M['lantern_amber'], COLL_ARCH, light_energy=18)
# 东墙北段：月洞门 + 两枚漏窗 + 壁柱/瓦帽/潮湿勒脚（主镜可见面，第四轮改造）
_z0_xe = min(G(-37, 10), G(-37, 16), G(-37, 22)) - 0.35
_top_xe = max(G(-37, 10), G(-37, 16), G(-37, 22)) + 2.9
A.wall_straight('XXWall_E_n_s', (-37, 10), (-37, 13.0), _z0_xe, _top_xe - _z0_xe, 0.48, M, COLL_WALL)
A.moon_wall('XXWall_E_moon', -37.0, 16.0, _z0_xe, 6.0, _top_xe - _z0_xe, 0.48, 0.98, M, COLL_WALL, rot=PI / 2, hole_z=1.20)
A.wall_straight('XXWall_E_n_n', (-37, 19.0), (-37, 22), _z0_xe, _top_xe - _z0_xe, 0.48, M, COLL_WALL)
for _nm, _pa, _pb in (('XXWall_E_d1', (-37, 10), (-37, 13.0)), ('XXWall_E_d2', (-37, 19.0), (-37, 22))):
    A.wall_details(_nm, _pa, _pb, _z0_xe, _top_xe - _z0_xe, 0.48, M, COLL_WALL, pilaster_every=1.5, coping_every=0.33)
A.wall_details('XXWall_E_dm', (-37, 13.0), (-37, 19.0), _z0_xe, _top_xe - _z0_xe, 0.48, M, COLL_WALL, pilaster_every=3.0, coping_every=0.33)
A.wall_leak_window('XXLeakWin_S', -37.0, 11.55, _z0_xe + 1.42, 0.56, M, COLL_WALL, rot=PI / 2, thick=0.48, face=-1)
A.wall_leak_window('XXLeakWin_N', -37.0, 20.45, _z0_xe + 1.42, 0.56, M, COLL_WALL, rot=PI / 2, thick=0.48, face=-1)
# 月洞门两侧挂落藤蔓与粉花，软化石券边缘
_rv = random.Random(9421)
for _i, (_yy, _zz, _sc, _k) in enumerate([(13.35, 2.44, 0.34, 'canopy_shrub2'), (13.9, 2.56, 0.28, 'canopy_pink'),
                                          (18.6, 2.42, 0.32, 'canopy_shrub2'), (18.05, 2.55, 0.27, 'canopy_pink'),
                                          (15.1, 2.66, 0.24, 'canopy_pink'), (16.9, 2.68, 0.23, 'canopy_shrub2')]):
    P.inst_obj(f'WallVine_{_i}', P.PLANT_TPL[_k], (-36.55, _yy, _zz), (_sc * 1.25, _sc, _sc * 0.9),
               (_rv.uniform(-0.3, 0.3), _rv.uniform(-0.3, 0.3), _rv.uniform(0, 6.28)), COLL_PLANT)
log('XX east wall moon gate/leak windows/detail done')
# 竹丛：千百竿翠竹遮映
n_bam = 0
n_bam += P.bamboo_grove('XXBamboo_W', -55.0, 10.0, 2.8, 9.0, 84, M, COLL_PLANT, hmin=5.0, hmax=8.8, seed=21)
n_bam += P.bamboo_grove('XXBamboo_SW', -52.5, 1.2, 5.0, 2.4, 50, M, COLL_PLANT, hmin=4.6, hmax=8.2, seed=22)
n_bam += P.bamboo_grove('XXBamboo_NE', -40.5, 19.0, 2.2, 2.8, 36, M, COLL_PLANT, hmin=5.0, hmax=8.6, seed=23)
n_bam += P.bamboo_grove('XXBamboo_E', -40.0, 14.5, 1.6, 4.5, 34, M, COLL_PLANT, hmin=4.8, hmax=8.0, seed=24)
n_bam += P.bamboo_grove('XXBamboo_out', -43.0, 25.5, 11.0, 2.4, 66, M, COLL_PLANT, hmin=5.2, hmax=9.2, seed=25)
log('Xiaoxiang bamboo', n_bam)
P.tree_broad('XXPear', -43.4, 8.6, M, COLL_PLANT, kind='white', height=5.8, spread=2.7, clusters=13, seed=121)
P.tree_broad('XXPear2', -56.0, 4.6, M, COLL_PLANT, kind='white', height=5.2, spread=2.4, clusters=10, seed=122)
P.banana_clump('XXBajiao', -53.4, 7.8, 0.95, M, COLL_PLANT)
N.stack_mound('XXRock', -54.6, 17.8, 1.8, 1.5, [(0, 0, 3.0, 1.4), (-0.6, 0.2, 2.2, 1.1)], COLL_ROCK, layers=7, fill=0.7, seed=13)
A.stone_lamp('XXLamp1', -41.2, 3.8, G(-41.2, 3.8) - 0.02, 0.8, M['stone'], M['lantern_amber'], COLL_ARCH, light_energy=12)
A.stone_lamp('XXLamp2', -46.2, 10.6, G(-46.2, 10.6) + 0.02, 0.8, M['stone'], M['lantern_amber'], COLL_ARCH, light_energy=0)
log('Xiaoxiang built')

# ---------- 蘅芜苑 ----------
HW = (48.0, 46.5)
zf_hw, zr_hw = A.hall('HengwuHall', HW[0], HW[1], 14.0, 7.6, G(*HW) - 0.35, 0.0, M, COLL_ARCH,
                      bays=5, col_h=3.9, roof='hip', roof_h=2.95, wall_mat=M['plaster'],
                      col_mat=M['column_dark'], platform_h=0.55, open_front=True, plaque_text='蘅芜苑',
                      lanterns=2, lit=True, interior=False)
zf_hwg, _ = A.hall('HengwuGate', 48.0, 31.4, 5.2, 3.6, G(48, 31.4) - 0.3, 0.0, M, COLL_ARCH,
                   bays=1, col_h=2.8, roof='hip', roof_h=1.75, wall_mat=M['plaster'],
                   col_mat=M['column_dark'], platform_h=0.34, open_front=False, lanterns=2, lit=True)
A.steps('HengwuGate_steps', 48.0, 31.4, zf_hwg, 3.0, 0, 0, 0, M['stone'], COLL_ARCH)
wall_level('HWWall_S_w', (35.5, 31.4), (45.3, 31.4), COLL_WALL, height=2.8)
wall_level('HWWall_S_e', (50.7, 31.4), (60.5, 31.4), COLL_WALL, height=2.8)
wall_level('HWWall_W', (35.5, 31.4), (35.5, 51.2), COLL_WALL, height=2.8)
wall_level('HWWall_E', (60.5, 31.4), (60.5, 51.2), COLL_WALL, height=2.8)
wall_level('HWWall_N', (35.5, 51.2), (41.0, 51.2), COLL_WALL, height=2.8)
wall_level('HWWall_N_e', (55.0, 51.2), (60.5, 51.2), COLL_WALL, height=2.8)
# 抄手游廊
zc_w = G(38.0, 36.0) + 0.05
A.corridor('HengwuCorr_W', [(38.2, 32.6), (38.2, 40.6), (41.4, 41.6)], M, COLL_ARCH, width=2.4, col_h=2.65, z=zc_w, spacing=3.0)
zc_e = G(58.0, 36.0) + 0.05
A.corridor('HengwuCorr_E', [(57.8, 32.6), (57.8, 40.6), (54.6, 41.6)], M, COLL_ARCH, width=2.4, col_h=2.65, z=zc_e, spacing=3.0)
# 入口石屏（无洞大假山）与两侧石壁
n_hw1 = N.stack_mound('HengwuScreen', 48.0, 35.8, 4.6, 2.0,
                      [(-2.0, 0.0, 5.6, 2.5), (2.0, 0.2, 6.2, 2.7), (0.0, 0.5, 4.3, 1.8), (-0.9, 0.0, 4.6, 1.8)],
                      COLL_ROCK, layers=11, fill=0.72, seed=21)
n_hw2 = N.stack_mound('HengwuRockW', 37.8, 40.2, 1.9, 4.2,
                      [(0.0, 0.0, 4.4, 1.8), (0.2, 2.2, 5.2, 2.0), (-0.1, -2.0, 3.8, 1.7)],
                      COLL_ROCK, layers=10, fill=0.72, seed=22)
n_hw3 = N.stack_mound('HengwuRockE', 58.2, 40.2, 1.9, 4.2,
                      [(0.0, 0.2, 4.8, 1.9), (-0.2, -2.0, 4.0, 1.7), (0.1, 2.3, 5.5, 2.0)],
                      COLL_ROCK, layers=10, fill=0.72, seed=23)
log('Hengwu rocks', n_hw1 + n_hw2 + n_hw3)
# 藤蔓香草：矮灌木与藤蔓点缀石壁
for i in range(26):
    rr = random.Random(300 + i)
    x = rr.uniform(38, 58); y = rr.uniform(33, 47)
    if abs(x - 48) < 3.2 and y < 39:
        continue
    P.shrub(f'HWShrub{i}', x, y, rr.uniform(0.55, 1.15), COLL_PLANT, moss=(i % 2 == 0))
for i, (lx, ly) in enumerate([(43.2, 33.6), (52.8, 33.6), (43.0, 40.2), (53.0, 40.2)]):
    A.stone_lamp(f'HWLamp{i}', lx, ly, G(lx, ly) + 0.03, 0.72, M['stone'], M['lantern_amber'], COLL_ARCH, light_energy=(9 if i < 2 else 0))
log('Hengwu built')

# ---------- 稻香村 ----------
DX = (-62.0, 65.0)
zf_dx, zr_dx = A.hall('DaoxiangHall', DX[0], DX[1], 11.0, 6.5, G(*DX) - 0.3, 0.0, M, COLL_ARCH,
                      bays=3, col_h=2.95, roof='thatch', roof_h=3.0, wall_mat=M['plaster_ochre'],
                      col_mat=M['column_dark'], platform_h=0.3, open_front=True, plaque_text='稻香村',
                      lanterns=2, lit=True)
A.hall('DaoxiangHut1', -71.5, 62.0, 6.2, 4.6, G(-71.5, 62.0) - 0.3, 0.55, M, COLL_ARCH,
       bays=1, col_h=2.6, roof='thatch', roof_h=2.5, wall_mat=M['plaster_ochre'], col_mat=M['column_dark'],
       platform_h=0.22, open_front=False, lanterns=1, lit=True)
A.hall('DaoxiangHut2', -52.6, 66.8, 6.0, 4.4, G(-52.6, 66.8) - 0.3, -0.42, M, COLL_ARCH,
       bays=1, col_h=2.55, roof='thatch', roof_h=2.4, wall_mat=M['plaster_ochre'], col_mat=M['column_dark'],
       platform_h=0.22, open_front=False, lanterns=1, lit=True)
# 篱笆院墙
A.fence('DXFence_S_w', [(-72, 57.6), (-59.6, 57.6)], M, COLL_ARCH, h=1.25)
A.fence('DXFence_S_e', [(-55.4, 57.6), (-50.8, 57.6)], M, COLL_ARCH, h=1.25)
A.fence('DXFence_W', [(-72, 57.6), (-72, 70.5)], M, COLL_ARCH, h=1.25)
A.fence('DXFence_E', [(-50.8, 57.6), (-50.8, 70.5)], M, COLL_ARCH, h=1.25)
A.fence('DXFence_N', [(-72, 70.5), (-50.8, 70.5)], M, COLL_ARCH, h=1.25)
# 菜畦：4 块 + 成行作物
plots = [(-69.2, 59.4, 4.6, 2.6), (-53.4, 60.2, 4.6, 3.0), (-68.5, 69.2, 4.8, 2.2), (-54.2, 68.6, 4.4, 2.4)]
for pi, (px, py, pw, pd) in enumerate(plots):
    z = max(G(px, py), G(px - pw / 2, py - pd / 2), G(px + pw / 2, py + pd / 2)) + 0.08
    box(f'DXPlot{pi}', px, py, z - 0.16, pw, pd, 0.16, M['field'], COLL_ARCH, rot=0.0)
    rr = random.Random(500 + pi)
    rows = int(pd / 0.55)
    for r in range(rows):
        for c in range(int(pw / 0.62)):
            cx_ = px - pw / 2 + 0.34 + c * 0.62 + rr.uniform(-0.05, 0.05)
            cy_ = py - pd / 2 + 0.26 + r * 0.55 + rr.uniform(-0.04, 0.04)
            inst_obj(f'DXCrop{pi}_{r}_{c}', P.PLANT_TPL['canopy_shrub2'], (cx_, cy_, z + rr.uniform(0.14, 0.24)),
                     (rr.uniform(0.20, 0.30), rr.uniform(0.18, 0.27), rr.uniform(0.16, 0.24)), (0, 0, rr.uniform(0, 6.28)), COLL_ARCH)
A.well('DXWell', -58.0, 59.4, G(-58.0, 59.4), M, COLL_ARCH)
# 草垛
for i, (hx, hy) in enumerate([(-48.8, 64.2), (-50.2, 66.6), (-73.6, 56.6), (-48.0, 61.2)]):
    lathe(f'DXHay{i}', hx, hy, [(0.95, 0.0), (0.92, 0.7), (0.78, 1.5), (0.42, 2.1), (0.06, 2.45)], M['roof_thatch'], COLL_ARCH, seg=14, smooth=True)
P.tree_broad('DXApricot1', -73.8, 62.0, M, COLL_PLANT, kind='pink', height=5.4, spread=2.5, clusters=11, seed=131)
P.tree_broad('DXApricot2', -49.2, 61.6, M, COLL_PLANT, kind='white', height=5.2, spread=2.4, clusters=10, seed=132)
P.tree_broad('DXApricot3', -66.0, 73.4, M, COLL_PLANT, kind='pink', height=5.8, spread=2.6, clusters=12, seed=133)
P.tree_willow('DXWillow', -47.2, 55.2, M, COLL_PLANT, height=6.0, spread=3.2, seed=134, lean=(0.12, -0.18), curtains=22)
A.stone_lamp('DXLamp', -56.0, 58.0, G(-56.0, 58.0), 0.8, M['stone'], M['lantern_amber'], COLL_ARCH, light_energy=12)
log('Daoxiang built')

# ---------- 藕香榭 / 芦雪广 / 紫菱洲 ----------
cyl('OuxiangPier', -31.0, 38.8, -1.6, 3.75, 1.55, M['stone_wall'], COLL_ARCH, seg=24, smooth=False)
A.pavilion('OuxiangPav', -31.0, 38.8, 0.0, 2.85, 6, M, COLL_ARCH, col_h=3.25, roof_h=3.45, plaque_text='藕香榭')
# 折桥两段：岸 → 榭
angle_ox = math.atan2(38.8 - 33.6, -31.0 - (-25.6))  # ~0.79
dxo, dyo = math.cos(angle_ox), math.sin(angle_ox)
shore = (-25.6 - dxo * 0.0, 33.6)
# 从岸到平台边缘（平台半径 3.75）
Lp = math.hypot(-31.0 - (-25.6), 38.8 - 33.6) - 3.55
end1 = (-25.6 + dxo * Lp * 0.52, 33.6 + dyo * Lp * 0.52)
end2 = (-25.6 + dxo * Lp, 33.6 + dyo * Lp)
z_oxb = 0.26
ang1 = A.bridge_flat('OuxiangBridgeA', (-25.6, 33.6), end1, z_oxb, 2.1, M, COLL_ARCH, thickness=0.26)
ang2 = A.bridge_flat('OuxiangBridgeB', end1, end2, z_oxb, 2.1, M, COLL_ARCH, thickness=0.26)
for nm, a, b, ang in [('A', (-25.6, 33.6), end1, ang1), ('B', end1, end2, ang2)]:
    Lseg = math.dist(a, b); nx_, ny_ = -math.sin(ang), math.cos(ang); off = 0.95
    for s in (-1, 1):
        A.stone_railing(f'OuxiangRail{nm}{s}', (a[0] + nx_ * off * s, a[1] + ny_ * off * s),
                        (b[0] + nx_ * off * s, b[1] + ny_ * off * s), z_oxb, M['stone'], COLL_ARCH, height=0.66, interval=1.4)
# 芦雪广
zf_lx, zr_lx = A.hall('LuxueHall', -40.5, 53.2, 8.2, 4.4, G(-40.5, 53.2) - 0.3, 0.0, M, COLL_ARCH,
                      bays=3, col_h=2.75, roof='thatch', roof_h=2.5, wall_mat=M['plaster_ochre'],
                      col_mat=M['column_dark'], platform_h=0.38, open_front=True, plaque_text='芦雪广',
                      lanterns=2, lit=True)
# 紫菱洲
A.pavilion('ZilingPav', -22.2, 15.2, 0.02, 2.25, 4, M, COLL_ARCH, col_h=2.85, roof_h=2.65, plaque_text='紫菱洲', plaque_rot=math.pi / 2)
A.pavilion('ZilingPav', -22.2, 15.2, 0.02, 2.25, 4, M, COLL_ARCH, col_h=2.85, roof_h=2.65, plaque_text='紫菱洲', plaque_rot=math.pi / 2)
# ---------- 中景月洞花墙（第四轮主镜可见面：湖岸 x=-28.6, y24.4..32.2，正对主镜，门后真竹林出院） ----------
_MWX = -28.6
_z0_mw = min(G(_MWX, 24.4), G(_MWX, 26.0), G(_MWX, 28.45), G(_MWX, 30.9), G(_MWX, 32.2)) - 0.30
_top_mw = max(G(_MWX, 24.4), G(_MWX, 26.0), G(_MWX, 28.45), G(_MWX, 30.9), G(_MWX, 32.2)) + 3.18
_h_mw = _top_mw - _z0_mw
A.wall_straight('MidWall_S', (_MWX, 24.4), (_MWX, 26.0), _z0_mw, _h_mw, 0.50, M, COLL_WALL, mat_cap=M['roof_rib'])
A.moon_wall('MidWall_Moon', _MWX, 28.45, _z0_mw, 4.9, _h_mw, 0.50, 0.98, M, COLL_WALL, rot=PI / 2, hole_z=1.36, mat_cap=M['roof_rib'])
A.wall_straight('MidWall_N', (_MWX, 30.9), (_MWX, 32.2), _z0_mw, _h_mw, 0.50, M, COLL_WALL, mat_cap=M['roof_rib'])
for _nm, _pa, _pb in (('MidWall_dS', (_MWX, 24.4), (_MWX, 26.0)), ('MidWall_dN', (_MWX, 30.9), (_MWX, 32.2))):
    A.wall_details(_nm, _pa, _pb, _z0_mw, _h_mw, 0.50, M, COLL_WALL, pilaster_every=0.8, coping_every=0.30)
A.wall_details('MidWall_dM', (_MWX, 26.0), (_MWX, 30.9), _z0_mw, _h_mw, 0.50, M, COLL_WALL, pilaster_every=2.45, coping_every=0.30)
A.wall_leak_window('MidLeak_S', _MWX, 25.2, _z0_mw + 1.95, 0.47, M, COLL_WALL, rot=PI / 2, thick=0.50, face=-1)
A.wall_leak_window('MidLeak_N', _MWX, 31.55, _z0_mw + 1.95, 0.47, M, COLL_WALL, rot=PI / 2, thick=0.50, face=-1)
# 门边石灯
A.stone_lamp('MidWallLamp_S', _MWX + 0.75, 26.42, G(_MWX + 0.75, 26.42) - 0.02, 1.05, M['stone'], M['lantern_amber'], COLL_ARCH, light_energy=20)
# 墙后一进院落：小阁探出墙头 + 门洞内一丛翠竹（真穿透可见）
A.pavilion('BackCourtPav', -35.6, 32.1, G(-35.6, 32.1) - 0.22, 1.95, 4, M, COLL_ARCH, col_h=2.62, roof_h=2.68, railing=True)
P.bamboo_grove('MidGateBamboo', -32.0, 29.4, 1.55, 2.4, 34, M, COLL_PLANT, hmin=3.4, hmax=5.6, seed=941)
# 墙头藤蔓与粉花
_rv2 = random.Random(9412)
for _i, (_yy, _zz, _sc, _k) in enumerate([(26.15, _top_mw - 0.12, 0.32, 'canopy_shrub2'), (26.65, _top_mw + 0.00, 0.26, 'canopy_pink'),
                                          (30.65, _top_mw - 0.07, 0.32, 'canopy_shrub2'), (30.15, _top_mw + 0.04, 0.26, 'canopy_pink'),
                                          (27.35, _top_mw + 0.12, 0.22, 'canopy_pink'), (29.55, _top_mw + 0.12, 0.22, 'canopy_shrub2')]):
    P.inst_obj(f'MidWallVine_{_i}', P.PLANT_TPL[_k], (_MWX + 0.62, _yy, _zz), (_sc * 1.25, _sc, _sc * 0.9),
               (_rv2.uniform(-0.3, 0.3), _rv2.uniform(-0.3, 0.3), _rv2.uniform(0, 6.28)), COLL_PLANT)
# 墙前桃李：左前粉桃，墙后白梨
if G(-25.4, 23.4) > N.WATER_Z + 0.1:
    P.tree_broad('MidPeach', -25.4, 23.4, M, COLL_PLANT, kind='pink', height=6.0, spread=2.9, clusters=15, seed=951)
if G(-33.2, 25.4) > N.WATER_Z + 0.1:
    P.tree_broad('MidPear', -33.2, 25.4, M, COLL_PLANT, kind='white', height=5.8, spread=2.7, clusters=12, seed=952)
# 门后小灯与花灌木：透过月洞可见一点暖光与竹影
A.stone_lamp('MidGateLampBack', -30.65, 28.85, G(-30.65, 28.85) - 0.02, 0.95, M['stone'], M['lantern_amber'], COLL_ARCH, light_energy=26)
for _bi, (_bx, _by, _k, _sc) in enumerate([(-24.6, 12.2, 'pink', 0.42), (-25.2, 15.6, 'white', 0.38), (-24.4, 18.8, 'pink', 0.40),
                                           (-22.6, 21.2, 'white', 0.36), (-27.9, 22.6, 'pink', 0.34), (-31.6, 24.2, 'white', 0.36)]):
    _bz = G(_bx, _by)
    if N.water_metric(_bx, _by) < -0.05 and _bz > N.WATER_Z + 0.1:
        P.inst_obj(f'ShoreBlossom_{_bi}', P.PLANT_TPL['canopy_' + _k], (_bx, _by, _bz + 0.55), (_sc * 1.25, _sc, _sc * 0.95),
                   (0, 0, (_bi * 1.37 + 0.4)), COLL_PLANT)
log('Mid moon wall + back court built')
# 锦鲤：只放在可见且确为水面的点（近景左下水域、船侧、荷丛边）
_koi_spots = [(11.4, 11.4, 2.5), (12.6, 12.4, 2.9), (11.9, 13.7, 2.2),
              (10.1, 12.7, 2.6), (13.3, 13.4, 2.0), (1.6, 11.4, 2.1)]
_koi_ok = [(x, y, a) for (x, y, a) in _koi_spots if N.is_water(x, y)]
PR.add_koi(M, COLL_PLANT, _koi_ok)
# 归鸟：掠过主镜天窗的晚霞（世界坐标对应画面上部开口）
PR.add_birds(M, COLL_PLANT, [(-62.3, 23.0, 17.8, 1.9, 0.35, 0.18), (-67.0, 26.0, 17.5, 1.5, 0.42, 0.22),
                             (-71.1, 29.2, 20.6, 1.3, 0.30, 0.15), (-54.4, 36.4, 15.1, 1.7, 0.48, 0.20),
                             (-61.4, 44.3, 20.0, 1.4, 0.25, 0.12), (-61.3, 20.1, 13.8, 1.6, 0.38, 0.24)])
log('koi', len(_koi_ok), 'and birds added')
A.bridge_flat('ZilingBridge', (-25.4, 14.4), (-23.9, 15.05), 0.24, 2.0, M, COLL_ARCH, thickness=0.24)
# 沿湖柳树
willows = [(-22.0, 24.0, (0.25, 0.10), 6.8, 3.9), (-12.0, 31.5, (0.15, -0.2), 6.2, 3.5), (20.5, 20.5, (-0.25, -0.05), 6.6, 3.8),
           (23.5, 9.0, (-0.3, 0.0), 6.4, 3.6), (-15.5, 7.5, (0.18, 0.0), 6.0, 3.4), (14.0, 34.0, (-0.2, 0.15), 6.6, 3.7),
           (-47.0, 34.5, (0.22, -0.1), 6.5, 3.7), (-20.5, 46.0, (0.12, -0.25), 6.4, 3.6), (-44.5, 48.5, (0.2, -0.1), 6.0, 3.4),
           (48.0, 10.5, (-0.15, 0.2), 6.2, 3.5), (35.0, 5.5, (0.05, 0.22), 6.0, 3.4)]
for i, (wx, wy, ln, hh, sp) in enumerate(willows):
    P.tree_willow(f'Willow{i}', wx, wy, M, COLL_PLANT, height=hh, spread=sp, seed=200 + i, lean=ln, curtains=24)
# 荷塘：藕香榭湖、沁芳湖沿岸、紫菱洲
P.lotus_cluster('Lotus_OX', -31.0, 42.2, 6.0, 3.6, 54, 16, COLL_PLANT, M, seed=31)
P.lotus_cluster('Lotus_QW', -6.0, 22.0, 6.5, 3.0, 36, 9, COLL_PLANT, M, seed=32)
P.lotus_cluster('Lotus_QE', 14.0, 17.0, 5.0, 3.0, 30, 8, COLL_PLANT, M, seed=33)
P.lotus_cluster('Lotus_ZL', -23.5, 16.8, 2.6, 1.2, 16, 4, COLL_PLANT, M, seed=34)
P.lotus_cluster('Lotus_QM', -1.5, 24.5, 5.0, 2.0, 26, 6, COLL_PLANT, M, seed=35)
P.lotus_cluster('Lotus_QE2', 9.5, 23.0, 4.0, 1.7, 20, 5, COLL_PLANT, M, seed=36)
# 芦苇
P.reeds_cluster('Reeds_OX', -36.0, 47.5, 7.0, 4.0, 70, COLL_PLANT, seed=41)
P.reeds_cluster('Reeds_Q', 4.0, 26.5, 12.0, 3.5, 60, COLL_PLANT, seed=42)
P.reeds_cluster('Reeds_W', -66.0, 22.0, 6.0, 6.0, 46, COLL_PLANT, seed=43)
# 乌篷船与船夫（湖心偏东、晨光水路之上，作画眼与叙事点景）
PR.wupeng_boat(M, COLL_ARCH, -1.5, 13.6, rot=1.22, name='WupengBoat')
PR.wupeng_boat(M, COLL_ARCH, -33.2, 43.6, rot=2.2, L=3.9, W=1.25, name='WupengBoat2')
log('Ouxiang/Luxue/Ziling + willows + lotus built')

# ---------- 大观楼建筑群 ----------
TWR = (0.0, 65.0)
z0_t = G(*TWR) - 0.4
zf_tw, zr_tw = A.hall('DaguanTower', TWR[0], TWR[1], 24.0, 11.5, z0_t, 0.0, M, COLL_ARCH,
                      bays=5, col_h=4.75, roof='hip', roof_h=3.55, double_eave=True, skirt_h=1.35,
                      wall_mat=M['plaster'], col_mat=M['column'], platform_h=1.25, open_front=True,
                      plaque_text='大观楼', lanterns=4, lit=True, interior=False)
zf_tw = z0_t + 1.25
# 前石台（与台基同高）与台阶
box('TowerTerrace', 0.0, 60.3, z0_t, 32.0, 13.6, 1.25, M['stone'], COLL_ARCH)
box('TowerTerraceTop', 0.0, 60.3, zf_tw - 0.04, 32.2, 13.8, 0.06, M['pave_wet'], COLL_ARCH)
A.steps('TowerSteps', 0.0, 60.3, zf_tw, 9.6, 4, 1.25 / 4.0, 0.46, M['stone'], COLL_ARCH, side=-1)
# 石栏（前缘留中央台阶口，两侧延伸）
for nm, a, b in [('L', (-16.0, 53.6), (-4.9, 53.6)), ('R', (4.9, 53.6), (16.0, 53.6)),
                 ('WL', (-15.8, 66.8), (-15.8, 53.7)), ('EL', (15.8, 53.7), (15.8, 66.8))]:
    A.stone_railing(f'TowerRail_{nm}', a, b, zf_tw, M['stone'], COLL_ARCH, height=0.95, interval=1.75)
# 垂带石 + 石灯 + 旗幡
for sx in (-1, 1):
    box(f'TowerStepCheek{sx}', sx * 5.2, 51.6, z0_t, 0.55, 5.2, 1.32, M['stone'], COLL_ARCH)
    A.stone_lamp(f'TowerLamp{sx}', sx * 6.6, 54.6, zf_tw - 0.02, 1.25, M['stone'], M['lantern_amber'], COLL_ARCH, light_energy=34)
    # 幡旗
    cyl(f'TowerFlagPole{sx}', sx * 14.2, 55.2, zf_tw, 0.10, 7.2, M['wood'], COLL_ARCH, seg=8)
    box(f'TowerFlag{sx}', sx * 13.55, 55.2, zf_tw + 3.0, 1.05, 0.05, 3.8, M['fabric_red'], COLL_ARCH)
    box(f'TowerFlagGold{sx}', sx * 13.55, 55.17, zf_tw + 6.45, 1.08, 0.055, 0.30, M['gold'], COLL_ARCH)
# 两翼：缀锦楼 / 含芳阁
zf_flE, _ = A.hall('ZhuijinTower', 20.5, 62.8, 9.4, 7.6, G(20.5, 62.8) - 0.35, 0.0, M, COLL_ARCH,
                   bays=3, col_h=3.75, roof='hip', roof_h=2.8, double_eave=True, skirt_h=1.0,
                   wall_mat=M['plaster_ochre'], col_mat=M['column'], platform_h=0.85, open_front=True,
                   plaque_text='缀锦楼', lanterns=2, lit=True)
zf_flW, _ = A.hall('HanfangPav', -20.5, 62.8, 9.4, 7.6, G(-20.5, 62.8) - 0.35, 0.0, M, COLL_ARCH,
                   bays=3, col_h=3.75, roof='hip', roof_h=2.8, double_eave=True, skirt_h=1.0,
                   wall_mat=M['plaster_ochre'], col_mat=M['column'], platform_h=0.85, open_front=True,
                   plaque_text='含芳阁', lanterns=2, lit=True)
# 大观楼后松林
for i, (px, py, ph, ps, sd) in enumerate([(-14.5, 74.8, 12.5, 4.2, 301), (15.0, 74.5, 12.0, 4.0, 302), (-6.0, 76.0, 10.2, 3.4, 303),
                                         (7.5, 75.6, 11.2, 3.8, 304), (-24.0, 72.5, 10.5, 3.6, 305), (25.5, 73.0, 10.8, 3.7, 306)]):
    P.tree_pine(f'TowerPine{i}', px, py, M, COLL_PLANT, height=ph, spread=ps, seed=sd)
P.tree_broad('TowerMaple1', 15.2, 58.0, M, COLL_PLANT, kind='maple', height=7.0, spread=3.0, seed=311)
P.tree_broad('TowerMaple2', -17.8, 57.4, M, COLL_PLANT, kind='maple', height=6.6, spread=2.9, seed=312)
log('Daguan tower built')

# ---------- 秋爽斋 ----------
QS = (24.0, 48.8)
zf_qs, zr_qs = A.hall('QiushuangHall', QS[0], QS[1], 9.6, 6.5, G(*QS) - 0.35, 0.0, M, COLL_ARCH,
                      bays=3, col_h=3.35, roof='hip', roof_h=2.55, wall_mat=M['plaster'],
                      col_mat=M['column_dark'], platform_h=0.45, open_front=True, plaque_text='秋爽斋',
                      lanterns=2, lit=True)
zf_qsg, _ = A.hall('QiushuangGate', 24.0, 40.2, 4.4, 3.0, G(24, 40.2) - 0.3, 0.0, M, COLL_ARCH,
                   bays=1, col_h=2.6, roof='hip', roof_h=1.65, wall_mat=M['plaster'],
                   col_mat=M['column_dark'], platform_h=0.3, open_front=False, lanterns=1, lit=True)
wall_level('QSWall_S_w', (17.8, 40.2), (21.8, 40.2), COLL_WALL, height=2.6)
wall_level('QSWall_S_e', (26.2, 40.2), (30.2, 40.2), COLL_WALL, height=2.6)
wall_level('QSWall_W', (17.8, 40.2), (17.8, 53.2), COLL_WALL, height=2.6)
wall_level('QSWall_E', (30.2, 40.2), (30.2, 53.2), COLL_WALL, height=2.6)
wall_level('QSWall_N', (17.8, 53.2), (30.2, 53.2), COLL_WALL, height=2.6)
P.tree_broad('QSWutong', 19.6, 43.8, M, COLL_PLANT, kind='green', height=7.4, spread=3.1, seed=321)
P.banana_clump('QSBajiao', 28.6, 44.0, 0.95, M, COLL_PLANT)
A.stone_lamp('QSLamp', 22.2, 41.8, G(22.2, 41.8) + 0.02, 0.75, M['stone'], M['lantern_amber'], COLL_ARCH, light_energy=10)
log('Qiushuang built')

# ---------- 园内植被补充：乔木点景、灌木、驳岸石、山石 ----------------
trees = [
    # kind, x, y, height, spread, clusters/seed
    ('green', -13.0, -28.5, 7.8, 3.3, 411), ('green', 14.5, -27.0, 7.2, 3.1, 412),
    ('pink', -19.0, -37.5, 6.2, 2.8, 413), ('green', 21.0, -33.0, 7.5, 3.2, 414),
    ('maple', 24.5, -22.0, 6.8, 2.9, 415), ('green', 29.0, -30.5, 7.6, 3.2, 416),
    ('pink', 30.0, 9.0, 5.8, 2.6, 417), ('green', 28.5, 18.0, 7.2, 3.0, 418),
    ('maple', 32.0, 26.0, 6.8, 2.9, 419), ('green', 34.5, 32.0, 7.4, 3.1, 420),
    ('pine', 64.0, 28.0, 10.0, 3.5, 421), ('green', 66.0, 46.0, 7.6, 3.2, 422),
    ('maple', 54.0, 53.0, 7.0, 3.0, 423), ('green', 34.0, 56.0, 7.6, 3.2, 424),
    ('pine', -66.0, 34.0, 10.5, 3.6, 425), ('green', -70.0, 46.0, 7.8, 3.2, 426),
    ('pink', -74.0, 28.0, 6.2, 2.8, 427), ('green', -72.0, 70.0, 7.4, 3.1, 428),
    ('maple', -60.0, 72.0, 7.2, 3.0, 429), ('green', -28.0, 64.0, 7.6, 3.2, 430),
    ('pine', 30.0, 64.0, 11.0, 3.7, 431), ('green', 42.0, 66.0, 7.8, 3.2, 432),
    ('maple', -30.0, 24.0, 6.4, 2.8, 433), ('green', -18.0, -22.0, 7.2, 3.0, 434),
    ('green', -36.0, -30.0, 7.4, 3.1, 435), ('maple', -52.0, -34.0, 6.6, 2.9, 436),
    ('green', -60.0, -42.0, 7.6, 3.2, 437), ('pine', -66.0, -18.0, 9.8, 3.4, 438),
    ('green', -70.0, 2.0, 7.4, 3.1, 439), ('pink', 62.0, -36.0, 6.0, 2.7, 440),
    ('green', 40.0, -42.0, 7.6, 3.2, 441), ('pine', 56.0, -48.0, 10.2, 3.5, 442),
    ('green', 18.0, -49.0, 7.4, 3.1, 443), ('green', -20.0, -50.0, 7.6, 3.2, 444),
    ('maple', 4.0, -52.5, 6.6, 2.9, 445), ('green', -42.0, -46.0, 7.8, 3.2, 446),
    ('green', -33.8, 19.6, 8.4, 3.5, 451), ('maple', -36.0, 28.6, 7.4, 3.2, 452),
    ('pine', -24.3, 22.0, 10.6, 3.7, 453), ('green', -38.0, 14.0, 8.0, 3.4, 454),
    ('green', -31.0, 8.0, 7.6, 3.3, 455), ('green', 12.0, 39.0, 8.2, 3.5, 456),
    ('green', -40.0, 20.0, 10.4, 4.4, 461), ('maple', -43.0, 26.5, 9.6, 4.2, 462),
    ('green', -38.5, 35.5, 10.8, 4.5, 463), ('green', -29.5, 41.0, 9.8, 4.1, 464),
]
for i, (kind, tx, ty, th, tsp, sd) in enumerate(trees):
    if G(tx, ty) < N.WATER_Z + 0.05:
        continue
    if kind == 'pine':
        P.tree_pine(f'BGTree{i}', tx, ty, M, COLL_PLANT, height=th, spread=tsp, seed=sd)
    else:
        P.tree_broad(f'BGTree{i}', tx, ty, M, COLL_PLANT, kind=kind, height=th, spread=tsp, clusters=12, seed=sd)
# 园墙外环树带（剪影层次）
outer_trees = []
rr = random.Random(601)
for i in range(46):
    side = i % 4
    if side == 0:
        x = rr.uniform(-102, 102); y = rr.uniform(-92, -68)
    elif side == 1:
        x = rr.uniform(-100, 100); y = rr.uniform(82, 104)
    elif side == 2:
        x = rr.uniform(-104, -83); y = rr.uniform(-76, 84)
    else:
        x = rr.uniform(83, 104); y = rr.uniform(-76, 84)
    if abs(x) < 18 and y < -66:
        continue
    k = rr.choice(['green', 'green', 'pine', 'maple', 'willow'])
    h = rr.uniform(7.0, 11.5) if k == 'pine' else rr.uniform(6.2, 8.8)
    if k == 'pine':
        P.tree_pine(f'OuterTree{i}', x, y, M, COLL_PLANT, height=h, spread=rr.uniform(3.2, 4.2), seed=700 + i)
    elif k == 'willow':
        P.tree_willow(f'OuterTree{i}', x, y, M, COLL_PLANT, height=h * 0.9, spread=3.4, seed=700 + i, lean=(rr.uniform(-0.2, 0.2), rr.uniform(-0.2, 0.2)), curtains=18)
    else:
        P.tree_broad(f'OuterTree{i}', x, y, M, COLL_PLANT, kind=k, height=h, spread=rr.uniform(2.8, 3.7), clusters=9, seed=700 + i)
log('trees planted')
# 驳岸石与院内山石
nr = N.shore_rocks('ShoreRock', COLL_ROCK, n=175, seed=5)
for i, (cx_, cy_, sp, nn, sz) in enumerate([(-20, 10, 2.2, 5, (0.4, 0.9)), (20, 22, 2.6, 6, (0.4, 1.0)), (-8, 45, 2.6, 5, (0.4, 1.0)),
                                           (45, -2, 2.0, 5, (0.35, 0.85)), (-29, 27, 2.0, 5, (0.4, 0.9)), (8, 36, 2.4, 5, (0.4, 1.0)),
                                           (-50, 27, 2.0, 4, (0.4, 0.85)), (56, 8, 2.2, 5, (0.4, 0.9))]):
    N.rocks_cluster(f'GardenRock{i}', cx_, cy_, COLL_ROCK, n=nn, spread=sp, size=sz)
# 灌木：沿墙根、路边、石侧（约 130 丛）
rr = random.Random(811)
placed = 0
spots = []
for seg in [((0, -60), (0, -16), 16), ((-36, 3), (-37, -1), 5), ((31, -24), (56, -24), 12), ((32, -6), (32, -24), 9),
            ((36, 31), (60, 31), 12), ((36, 32), (36, 47), 8), ((60, 32), (60, 47), 8), ((-72, 58), (-51, 58), 10),
            ((24, 40), (30, 40), 5), ((-59, -2), (-59, 21), 10), ((2, 2), (-26, 20), 12), ((4, 0), (40, -16), 12),
            ((-72, 62), (-73, 70), 5), ((42, 44), (42, 48), 4), ((54, 44), (54, 48), 4)]:
    (x0, y0), (x1, y1), n = seg
    for k in range(n):
        t = rr.random()
        x = x0 + (x1 - x0) * t + rr.uniform(-1.5, 1.5); y = y0 + (y1 - y0) * t + rr.uniform(-1.5, 1.5)
        m = N.water_metric(x, y)
        if m > -0.12:
            continue
        spots.append((x, y))
for i, (sx, sy) in enumerate(spots[:140]):
    P.shrub(f'GardenShrub{i}', sx, sy, rr.uniform(0.55, 1.25), COLL_PLANT, moss=(i % 3 == 0))
log('shrubs', len(spots[:140]))
# 地被野草野花 / 岚雾片 / 水面荷灯 / 萤火 / 花瓣
n_gc = P.scatter_groundcover(M, COLL_PLANT)
n_gc = P.scatter_groundcover(M, COLL_PLANT)
# 近岸花境：沿水际补白花/粉花/高草，主镜左下与中景水岸可见（第四轮）
import random as _rnd
_fr = _rnd.Random(4477)
for _fi, (_cx, _cy, _rx, _ry, _n) in enumerate([(-25.0, 14.5, 2.4, 2.4, 34), (-27.0, 19.5, 2.6, 2.6, 40), (-23.5, 25.0, 2.2, 2.4, 30),
                                                (-15.0, 23.5, 2.4, 2.2, 30), (-12.0, 15.5, 2.0, 2.0, 24)]):
    _cnt = 0; _tries = 0
    while _cnt < _n and _tries < _n * 20:
        _tries += 1
        _a = _fr.uniform(0, 6.283); _r = _fr.random() ** 0.7
        _x = _cx + math.cos(_a) * _r * _rx; _y = _cy + math.sin(_a) * _r * _ry
        _m = N.water_metric(_x, _y)
        if not (-0.52 < _m < -0.015):
            continue
        _z = G(_x, _y)
        _kind = 'flower_tuft' if (_cnt % 3 == 0) else ('grass_tuft' if _cnt % 3 == 1 else 'reed')
        _s = _fr.uniform(0.8, 1.35) if _kind != 'reed' else _fr.uniform(0.45, 0.72)
        P.inst_obj(f'ShoreFlora_{_fi}_{_cnt}', P.PLANT_TPL[_kind], (_x, _y, _z - 0.02), (_s, _s, _s * _fr.uniform(0.85, 1.25)),
                   (0, 0, _fr.uniform(0, 6.28)), COLL_PLANT)
        _cnt += 1
log('shore flora placed')
log('groundcover', n_gc)
N.mist_cards(M, COLL_PLANT)
P.fireflies_and_petals(M, COLL_PLANT, lantern_spots=[(-25, 42), (-31, 43.5), (-38, 44), (-36, 39.5), (-28, 40)])
log('fireflies/petals/lanterns placed')

# ---------- 舞台：世界、灯、合成、相机、渲染 ----------
S.setup_world(scene, strength=0.62)
S.setup_lights(COLL_LIGHT)
# 第四轮：船侧低位暖光（照亮镜头所见的船壳板缝与船夫衣褶，不改变逆光主调）
def _dg_point(name, loc, energy, color, radius=0.6):
    ld = bpy.data.lights.new(name, 'POINT'); ld.energy = energy; ld.color = color; ld.shadow_soft_size = radius
    lo = bpy.data.objects.new(name, ld); lo.location = loc; lo.data.use_shadow = False
    COLL_LIGHT.objects.link(lo)
_dg_point('BoatRim', (0.85, 12.2, N.WATER_Z + 1.15), 78.0, (1.0, 0.72, 0.44))
_dg_point('LakeBounce', (7.5, 8.8, N.WATER_Z + 0.9), 18.0, (1.0, 0.78, 0.52))
S.setup_compositor(scene)
S.setup_render(scene, res=(1280, 720), samples=20)
E = {
    'ground': G,
    'interior_cam': (40.55, -7.52, zf_yh + 1.66),
    'interior_tgt': (46.6, -5.3, zf_yh + 1.16),
}
cams = S.build_cameras(E, COLL_CAM)
n_hc = PR.hero_canopy(M, COLL_PLANT, (25.2, 10.0, G(25.2, 10.0) + 1.42), (-15.0, 21.5, 2.8), lens=44, tag='A', seed=9127)
n_hc2 = PR.hero_canopy(M, COLL_PLANT, (24.6, 10.6, G(24.6, 10.6) + 1.15), (-10.0, 18.0, 2.2), lens=52, tag='B', seed=4471)
log('hero canopy', n_hc + n_hc2)
scene.camera = cams['Cam_Aerial']
# 世界雾色/曝光提示
scene['dg_zf_yihong'] = zf_yh
scene['dg_zf_tower'] = zf_tw
scene['dg_zf_gate'] = zf_gate

# 统计
n_mesh = sum(1 for o in bpy.data.objects if o.type == 'MESH')
n_light = sum(1 for o in bpy.data.objects if o.type == 'LIGHT')
tris = 0
for o in bpy.data.objects:
    if o.type == 'MESH':
        tris += sum(len(p.vertices) - 2 for p in o.data.polygons)
print('BUILD_STATS objects=%d meshes=%d lights=%d cams=%d unique_mesh_tris=%d' % (
    len(bpy.data.objects), n_mesh, n_light, len(cams), tris), flush=True)
print('BUILD_DONE %.1fs' % (time.time() - T0), flush=True)

out_blend = os.path.join(HERE, 'daguanyuan.blend')
bpy.ops.wm.save_as_mainfile(filepath=out_blend)
print('SAVED', out_blend, flush=True)
