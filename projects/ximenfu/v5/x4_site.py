# -*- coding: utf-8 -*-
"""Main axis: ground, boundary walls, gatehouse, herb shop, yimen, hall, inner house, 翡翠轩."""
import math, random
from mathutils import Vector
from x4_core import (MATS as M, box, beam_between, cyl, lathe, tubes_multi, tube, quad_uv, sphere,
                     text_obj, vertical_text, mesh_obj, get_coll)
from x4_arch import (boxes_mesh, build_roof_hip, build_roof_poly, finial, wall_piece_x, wall_piece_y,
                     compound_wall_x, compound_wall_y, wall_with_opening_x, column_unit, bracket_band,
                     steps, building_base, lattice_panel, red_door, plaque, couplet, lantern, stone_lamp,
                     railing_run)
from x4_props import (long_table, chair, drum_stool, bed_canopy, folding_screen, hanging_scroll,
                      clothes_rack, vanity_table, vase, plum_branch, incense_burner, candlestick,
                      tea_set, books, guqin, small_cabinet, bedroom_cabinet, drape)
from x4_nature import (tree_round, tree_willow, tree_pine, bamboo_clump, banana, rock_pile,
                       icosphere_obj, pond_water, lotus, koi, scatter_leaves)


def area_light(name, loc, size, energy, color=(1.0, 0.72, 0.46), rot=(0, 0, 0)):
    import bpy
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


def point_light(name, x, y, z, energy, color=(1.0, 0.52, 0.22), radius=0.16):
    import bpy
    ld = bpy.data.lights.new(name, 'POINT'); ld.energy = energy; ld.color = color; ld.shadow_soft_size = radius
    lo = bpy.data.objects.new(name, ld)
    get_coll('Lights').objects.link(lo); lo.location = (x, y, z)
    return lo


def drum_stone(name, x, y, z0, coll):
    box(name + '_base', x, y, z0, 0.62, 0.72, 0.16, M['carved_stone'], coll)
    box(name + '_seat', x, y, z0 + 0.16, 0.50, 0.58, 0.10, M['carved_stone'], coll)
    # horizontal drum along x
    tube(name + '_drum', [(x - 0.13, y, z0 + 0.56), (x + 0.13, y, z0 + 0.56)], 0.34, M['carved_stone'], coll, 18)
    for sx in (-1, 1):
        tube(name + f'_rim{sx}', [(x + sx * 0.145, y, z0 + 0.56), (x + sx * 0.175, y, z0 + 0.56)], 0.36, M['moon_rim'], coll, 20)
        sphere(name + f'_boss{sx}', x + sx * 0.18, y, z0 + 0.56, 0.09, M['bronze'], coll, 8, 5, (0.4, 1, 1))
    # little scroll feet
    for sx in (-1, 1):
        box(name + f'_scroll{sx}', x + sx * 0.18, y, z0 + 0.16, 0.14, 0.50, 0.14, M['carved_stone'], coll)


def build_ground():
    # far earth base
    box('GroundFar', 0, 0, -0.35, 300, 300, 0.25, M['far_ground'], 'Ground')
    # street and compound paving
    box('StreetPave', 0, -14.0, -0.10, 130, 26.0, 0.115, M['pave'], 'Ground')
    box('CompoundPave', 12, 42.0, -0.10, 54.0, 88.0, 0.105, M['pave'], 'Ground')
    # stone kerb lines along street edges
    box('StreetKerbN', 0, -1.1, 0.0, 110, 0.18, 0.09, M['stone'], 'Ground')
    box('StreetKerbS', 0, -26.8, 0.0, 110, 0.18, 0.09, M['stone'], 'Ground')


def build_outer_walls():
    coll = 'Walls'
    # south boundary wall (street side), split by gatehouse platform (x +-6.55)
    compound_wall_x('OutWallS_L', -15.0, -6.55, -0.85, 3.35, 0.45, coll)
    compound_wall_x('OutWallS_R', 6.55, 39.0, -0.85, 3.35, 0.45, coll)
    # outer west / east / north
    compound_wall_y('OutWallW', -15.0, -0.85, 86.0, 3.55, 0.45, coll)
    compound_wall_y('OutWallE', 39.0, -0.85, 86.0, 3.55, 0.45, coll)
    compound_wall_x('OutWallN', -15.0, 39.0, 86.0, 3.55, 0.45, coll)


def build_boundary_walls():
    coll = 'Walls'
    # front courtyard side walls
    compound_wall_y('FrontCourtW', -11.0, 5.95, 20.0, 3.25, 0.42, coll)
    compound_wall_y('FrontCourtE', 11.0, 5.95, 20.0, 3.25, 0.42, coll)
    compound_wall_x('FrontCourtS_L', -11.0, -6.55, 5.95, 3.25, 0.42, coll)
    compound_wall_x('FrontCourtS_R', 6.55, 11.0, 5.95, 3.25, 0.42, coll)
    # wall at y=20 beside 仪门 platform (platform spans x +-4.15)
    compound_wall_x('YimenWall_W', -11.0, -4.15, 20.0, 3.25, 0.42, coll)
    compound_wall_x('YimenWall_E', 4.15, 11.0, 20.0, 3.25, 0.42, coll)
    # middle courtyard west wall continuous from y=20 to 42.4
    compound_wall_y('MidCourtW', -11.0, 20.0, 42.4, 3.25, 0.42, coll)
    # middle courtyard east wall with doorway to garden forecourt
    h = 3.25; thick = 0.42; x = 11.0
    wall_piece_y('MidCourtE_A', x, 20.0, 24.4, 0.0, h - 0.12, thick, coll)
    wall_piece_y('MidCourtE_B', x, 27.2, 42.4, 0.0, h - 0.12, thick, coll)
    wall_piece_y('MidCourtE_Top', x, 24.4, 27.2, 2.9, h - 0.12, thick, coll, plinth=False)
    box('MidCourtE_coping', x, 31.2, h - 0.16, thick + 0.40, 22.7, 0.12, M['ridge'], coll)
    box('MidCourtE_ridge', x, 31.2, h - 0.06, 0.18, 22.7, 0.13, M['ridge'], coll)
    # doorway trim (stone frame)
    box('MidCourtDoor_L', x, 24.34, 0.0, 0.56, 0.18, 2.98, M['stone'], coll)
    box('MidCourtDoor_R', x, 27.26, 0.0, 0.56, 0.18, 2.98, M['stone'], coll)
    box('MidCourtDoor_T', x, 25.8, 2.9, 0.56, 3.1, 0.18, M['stone'], coll)
    # walls connecting hall platform sides to courtyard walls at y=42.4
    compound_wall_x('HallSideWallW', -11.0, -8.62, 42.4, 3.25, 0.42, coll)
    compound_wall_x('HallSideWallE', 8.62, 11.0, 42.4, 3.25, 0.42, coll)
    # back courtyard walls
    compound_wall_y('BackCourtW', -10.5, 42.4, 57.55, 3.15, 0.42, coll)
    compound_wall_y('BackCourtE', 10.5, 42.4, 57.55, 3.15, 0.42, coll)
    compound_wall_x('BackCourtS_W', -10.5, -8.12, 57.55, 3.15, 0.42, coll)
    compound_wall_x('BackCourtS_E', 8.12, 10.5, 57.55, 3.15, 0.42, coll)
    # forecourt south wall at y=20.0 from x 11..39
    compound_wall_x('ForecourtSouth', 11.15, 39.0, 20.0, 3.25, 0.45, coll)


# ---------------------------------------------------------------- gatehouse
def build_gatehouse():
    coll = 'Buildings'
    cx, cy, w, d, top = 0.0, 2.2, 11.4, 5.8, 0.5
    building_base('GateBase', cx, cy, w, d, top, coll, floor_mat=M['pave'], steps_width=4.2, n_steps=3, margin=0.85)
    ch = 4.0
    eave = top + ch + 0.18
    wall_top = eave - 0.20
    yf = cy - d / 2.0
    # front wall with door opening 2.9m wide, 3.55m high
    wall_piece_x('GateFrontL', cx - w / 2, -1.45, yf, top, wall_top, 0.42, coll)
    wall_piece_x('GateFrontR', 1.45, cx + w / 2, yf, top, wall_top, 0.42, coll)
    wall_piece_x('GateFrontTop', -1.45, 1.45, yf, top + 3.55, wall_top, 0.42, coll, plinth=False)
    # side walls
    wall_piece_y('GateSideL', cx - w / 2 + 0.1, yf, cy + d / 2.0, top, wall_top, 0.42, coll)
    wall_piece_y('GateSideR', cx + w / 2 - 0.1, yf, cy + d / 2.0, top, wall_top, 0.42, coll)
    # beam frieze under roof
    box('GateFriezeF', cx, yf, wall_top - 0.10, w + 0.10, 0.30, 0.30, M['wood_dark'], coll)
    box('GateFriezeB', cx, cy + d / 2, wall_top - 0.10, w + 0.10, 0.30, 0.30, M['wood_dark'], coll)
    # columns front / back
    for sx in (-1, 1):
        for x in (4.95, 1.76):
            column_unit(f'GateColF_{sx}_{x}', sx * x, yf + 0.32, top, ch, coll, r=0.21)
            column_unit(f'GateColB_{sx}_{x}', sx * x, cy + d / 2 - 0.32, top, ch, coll, r=0.21)
    bracket_band('GateBracket', cx, cy, w - 0.4, d - 0.5, eave - 0.36, coll, spacing=0.88)
    build_roof_hip('GateRoof', cx, cy, w, d, eave, 2.05, coll, overhang=1.18, ridge_ratio=0.58,
                   lift=0.52, rib_step=0.30, rib_r=0.060)
    # door frame + threshold
    for sx in (-1, 1):
        box(f'GateDoorPost{sx}', sx * 1.52, yf - 0.05, top, 0.16, 0.34, 3.62, M['black_lacquer'], coll)
    box('GateDoorLintel', 0, yf - 0.05, top + 3.55, 3.20, 0.34, 0.20, M['black_lacquer'], coll)
    box('GateThreshold', 0, yf, top, 3.05, 0.26, 0.12, M['stone'], coll)
    # big red doors opened inward
    red_door('GateDoorL', -1.45, yf - 0.01, top, 1.42, 3.50, coll, angle_deg=80, studs=5)
    red_door('GateDoorR', 1.45, yf - 0.01, top, 1.42, 3.50, coll, angle_deg=100, studs=5)
    # flanking lattice windows (paper glow)
    for sx in (-1, 1):
        lattice_panel(f'GateWin{sx}', sx * 3.55, yf - 0.27, top + 0.95, 2.35, 2.45, coll, axis='x',
                      nv=4, nh=5, glow=True, mat_wood=M['walnut'])
        box(f'GateSill{sx}', sx * 3.55, yf - 0.24, top + 0.86, 2.65, 0.22, 0.10, M['stone'], coll)
        box(f'GateLintelTrim{sx}', sx * 3.55, yf - 0.24, top + 3.42, 2.70, 0.16, 0.09, M['stone'], coll)
    # plaque & couplets
    plaque('GatePlaque', '西门府', 0, yf - 0.36, 4.08, 2.05, 0.66, coll, size=0.44)
    couplet('GateCoupletL', '朱户深藏千日酒', -1.76, yf + 0.52, 3.78, 0.30, coll)
    couplet('GateCoupletR', '画堂高敞四时春', 1.76, yf + 0.52, 3.78, 0.30, coll)
    # 抱鼓石 on platform
    for sx in (-1, 1):
        drum_stone(f'GateDrum{sx}', sx * 2.45, yf - 0.34, top, coll)
    # hanging lanterns under eaves
    for sx, xx in ((-1, 2.65), (1, 2.65), (-1, 4.35), (1, 4.35)):
        lantern(f'GateLantern{sx}_{xx}', sx * xx, yf - 0.82, eave - 0.06, 0.46, coll, size=0.34 if xx < 3 else 0.28,
                glow_mat=M['lantern_red'], light_energy=44 if xx < 3 else 30, light_radius=0.18)
    # interior passage lantern
    lantern('GateInnerLantern', 0, 2.6, wall_top + 0.12, 0.52, coll, size=0.30, glow_mat=M['lantern_warm'], light_energy=30)
    # interior simple benches along walls
    for sx in (-1, 1):
        long_table(f'GateBench{sx}', sx * 4.45, 2.7, top, 1.0, 2.7, 0.48, coll, style='bench', rot=math.radians(90))
    # warm practical wash: light spilling from the paper windows onto plaster & eaves, plus pool on paving
    for sx in (-1, 1):
        area_light(f'GateWinWash{sx}', (sx * 3.55, yf - 1.35, top + 2.20), (2.4, 2.2), 42, (1.0, 0.56, 0.28),
                   rot=(math.radians(82), 0, 0))
        area_light(f'GateEaveSpill{sx}', (sx * 3.1, yf - 2.2, top + 3.25), (2.6, 1.6), 55, (1.0, 0.50, 0.24),
                   rot=(math.radians(16), 0, 0))
    return eave


def build_herb_shop():
    coll = 'Buildings'
    cx, cy, w, d, top = 12.6, 3.4, 7.2, 4.8, 0.30
    building_base('ShopBase', cx, cy, w, d, top, coll, floor_mat=M['pave'], steps_width=3.2, n_steps=2, margin=0.75)
    ch = 3.35
    eave = top + ch + 0.16
    wall_top = eave - 0.20
    yf = cy - d / 2.0; yb = cy + d / 2.0
    # back wall & side walls
    wall_piece_x('ShopBack', cx - w / 2, cx + w / 2, yb, top, wall_top, 0.40, coll)
    wall_piece_y('ShopSideL', cx - w / 2 + 0.1, yf + 0.3, yb, top, wall_top, 0.40, coll)
    wall_piece_y('ShopSideR', cx + w / 2 - 0.1, yf + 0.3, yb, top, wall_top, 0.40, coll)
    # short front wing walls at sides
    wall_piece_x('ShopFrontL', cx - w / 2, cx - 2.75, yf + 0.3, top, wall_top, 0.36, coll)
    wall_piece_x('ShopFrontR', cx + 2.75, cx + w / 2, yf + 0.3, top, wall_top, 0.36, coll)
    box('ShopFrontTop', cx, yf + 0.3, top + 2.8, 5.5, 0.30, wall_top - top - 2.8, M['wood_dark'], coll)
    # columns open shopfront
    for x in (-3.1, -1.05, 1.05, 3.1):
        column_unit(f'ShopColF_{x}', cx + x, yf + 0.52, top, ch - 0.05, coll, r=0.17)
        column_unit(f'ShopColB_{x}', cx + x, yb - 0.30, top, ch - 0.05, coll, r=0.17)
    bracket_band('ShopBracket', cx, cy, w - 0.3, d - 0.4, eave - 0.34, coll, spacing=0.85)
    build_roof_hip('ShopRoof', cx, cy, w, d, eave, 1.55, coll, overhang=1.0, ridge_ratio=0.60,
                   lift=0.44, rib_step=0.32, rib_r=0.054)
    # lattice transom over open front
    for sx in (-1, 0, 1):
        lattice_panel(f'ShopTransom{sx}', cx + sx * 2.02, yf + 0.20, top + 2.35, 1.95, 0.52, coll, axis='x',
                      nv=4, nh=1, glow=True, mat_wood=M['wood_dark'])
    plaque('ShopPlaque', '生药铺', cx, yf + 0.02, eave - 0.36, 1.95, 0.56, coll, size=0.35)
    # counter at front
    long_table('ShopCounter', cx, yf + 1.25, top, 4.6, 0.72, 0.95, coll, style='desk', mat_top=M['wood_dark'])
    # medicinal jars on counter
    rng = random.Random(7)
    cms = [M['ceramic_blue'], M['ceramic_green'], M['ceramic_dark'], M['ceramic_white']]
    for i in range(7):
        vase(f'ShopJarC{i}', cx - 1.95 + i * 0.65, yf + 1.22 + rng.uniform(-0.08, 0.08), top + 0.95,
             rng.uniform(0.22, 0.34), rng.uniform(0.08, 0.12), coll, cms[i % 4], style='tianqiu')
    # shelf cabinet against back wall with many herb jars
    box('ShopShelf', cx, yb - 0.42, top, 5.2, 0.42, 2.85, M['wood_dark'], coll)
    for lev in range(4):
        zz = top + 0.55 + lev * 0.62
        box(f'ShopShelfTop{lev}', cx, yb - 0.64, zz - 0.04, 5.3, 0.58, 0.06, M['walnut'], coll)
        for i in range(9):
            px = cx - 2.2 + i * 0.55
            vase(f'ShopShelfJar{lev}_{i}', px, yb - 0.68, zz, 0.30 + rng.uniform(0, 0.08),
                 0.10 + rng.uniform(0, 0.03), coll, cms[(i + lev) % 4], style=rng.choice(['meiping', 'tianqiu', 'zun']))
    # mortar & drawers & herbs boxes on counter
    lathe('ShopMortar', cx - 1.1, yf + 1.05, [(0.13, top + 0.95), (0.17, top + 1.08), (0.15, top + 1.22), (0.16, top + 1.24)],
          M['bronze'], coll, 16)
    tube('ShopPestle', [(cx - 1.05, yf + 1.02, top + 1.05), (cx - 0.95, yf + 1.08, top + 1.42)], 0.028, M['bronze'], coll, 8)
    for k in (-1, 0, 1):
        box(f'ShopBox{k}', cx + 0.55 + k * 0.42, yf + 1.34, top + 0.95, 0.34, 0.26, 0.18, M['silk_cream'] if k % 2 else M['red_lacquer'], coll)
    # hanging herb bundles from beam
    for k in range(6):
        px = cx - 2.3 + k * 0.92
        tube(f'ShopHerb{k}', [(px, yf + 1.8, eave - 0.55), (px + 0.04, yf + 1.8, eave - 1.15)], (0.04, 0.09), M['leaf_dark'] if k % 2 else M['bark'], coll, 6)
    # lanterns
    for sx in (-1, 1):
        lantern(f'ShopLantern{sx}', cx + sx * 2.4, yf - 0.2, eave - 0.05, 0.36, coll, size=0.27,
                glow_mat=M['lantern_red'], light_energy=26)
    lantern('ShopInLantern', cx, yf + 1.95, eave - 0.28, 0.45, coll, size=0.30, glow_mat=M['lantern_warm'], light_energy=40)
    point_light('ShopFill', cx, yb - 1.2, top + 2.35, 55, (1.0, 0.62, 0.34), 0.3)


# ---------------------------------------------------------------- 仪门
def build_yimen():
    coll = 'Buildings'
    cx, cy, w, d, top = 0.0, 20.0, 6.8, 3.2, 0.35
    building_base('YimenBase', cx, cy, w, d, top, coll, floor_mat=M['pave'], steps_width=3.9, n_steps=2, margin=0.72)
    ch = 3.35
    eave = top + ch + 0.16
    wall_top = eave - 0.20
    yf = cy - d / 2.0; yb = cy + d / 2.0
    # front & back walls flanking central passage
    for tag, yy in (('F', yf), ('B', yb)):
        wall_piece_x(f'Yimen{tag}L', cx - w / 2, -1.55, yy, top, wall_top, 0.38, coll)
        wall_piece_x(f'Yimen{tag}R', 1.55, cx + w / 2, yy, top, wall_top, 0.38, coll)
        wall_piece_x(f'Yimen{tag}Top', -1.55, 1.55, yy, top + 3.05, wall_top, 0.38, coll, plinth=False)
    wall_piece_y('YimenSideL', cx - w / 2 + 0.08, yf, yb, top, wall_top, 0.38, coll)
    wall_piece_y('YimenSideR', cx + w / 2 - 0.08, yf, yb, top, wall_top, 0.38, coll)
    # columns
    for yy in (yf + 0.34, yb - 0.34):
        for x in (-3.15, -1.58, 1.58, 3.15):
            column_unit(f'YimenCol_{yy}_{x}', x, yy, top, ch, coll, r=0.16)
    # beams over passage
    box('YimenPassBeamF', 0, yf - 0.02, top + 3.05, 3.3, 0.28, 0.22, M['wood_dark'], coll)
    box('YimenPassBeamB', 0, yb + 0.02, top + 3.05, 3.3, 0.28, 0.22, M['wood_dark'], coll)
    box('YimenFriezeF', 0, yf, wall_top - 0.08, w + 0.1, 0.28, 0.26, M['wood_dark'], coll)
    bracket_band('YimenBracket', cx, cy, w - 0.2, d - 0.25, eave - 0.34, coll, spacing=0.78)
    build_roof_hip('YimenRoof', cx, cy, w, d, eave, 1.40, coll, overhang=0.95, ridge_ratio=0.55,
                   lift=0.42, rib_step=0.30, rib_r=0.052)
    # open red door leaves inside passage
    red_door('YimenDoorL', -1.55, yf + 0.02, top, 1.50, 3.0, coll, angle_deg=84, studs=4)
    red_door('YimenDoorR', 1.55, yf + 0.02, top, 1.50, 3.0, coll, angle_deg=96, studs=4)
    # stone door jambs
    for sx in (-1, 1):
        box(f'YimenJamb{sx}', sx * 1.62, yf - 0.02, top, 0.20, 0.42, 3.12, M['stone'], coll)
    box('YimenLintel', 0, yf - 0.02, top + 3.05, 3.45, 0.42, 0.16, M['stone'], coll)
    plaque('YimenPlaque', '仪门', 0, yf - 0.34, eave - 0.30, 1.65, 0.52, coll, size=0.34)
    for sx in (-1, 1):
        couplet(f'YimenCouplet{sx}', '瑞气盈朱户' if sx < 0 else '祥光满画堂', sx * 1.58, yf + 0.24, 3.32, 0.27, coll)
    lantern('YimenLanternIn', 0, cy, top + ch + 0.04, 0.42, coll, size=0.28, glow_mat=M['lantern_warm'], light_energy=28)
    for sx in (-1, 1):
        lantern(f'YimenLanternOut{sx}', sx * 2.35, yf - 0.68, eave - 0.05, 0.34, coll, size=0.26,
                glow_mat=M['lantern_red'], light_energy=26)
    # warm facade wash from lanterns + a soft direct fill in the courtyard so the gate reads at blue hour
    for sx in (-1, 1):
        area_light(f'YimenWash{sx}', (sx * 2.5, yf - 1.6, top + 2.55), (3.0, 2.2), 55, (1.0, 0.55, 0.27),
                   rot=(math.radians(80), 0, 0))
    area_light('YimenCourtFill', (0, 15.0, 5.4), (5.5, 3.2), 90, (0.72, 0.62, 0.78), rot=(math.radians(42), 0, 0))


# ---------------------------------------------------------------- 大厅
def build_hall():
    coll = 'Buildings'
    cx, cy, w, d, top = 0.0, 36.8, 15.5, 8.8, 0.62
    building_base('HallBase', cx, cy, w, d, top, coll, floor_mat=M['floor_hall'], steps_width=6.4, n_steps=4, margin=0.85)
    ch = 4.05
    eave = top + ch + 0.18
    wall_top = eave - 0.22
    yf = cy - d / 2.0; yb = cy + d / 2.0
    # columns
    col_xs = [-7.22, -4.35, -1.45, 1.45, 4.35, 7.22]
    for x in col_xs:
        column_unit(f'HallColF_{x}', cx + x, yf + 0.32, top, ch, coll, r=0.23)
        column_unit(f'HallColB_{x}', cx + x, yb - 0.32, top, ch, coll, r=0.23)
    # front walls for side bays only
    wall_piece_x('HallFrontL', cx - w / 2, -4.35, yf, top, wall_top, 0.42, coll)
    wall_piece_x('HallFrontR', 4.35, cx + w / 2, yf, top, wall_top, 0.42, coll)
    wall_piece_y('HallSideL', cx - w / 2 + 0.1, yf, yb, top, wall_top, 0.42, coll)
    wall_piece_y('HallSideR', cx + w / 2 - 0.1, yf, yb, top, wall_top, 0.42, coll)
    wall_piece_x('HallBack', cx - w / 2, cx + w / 2, yb, top, wall_top, 0.42, coll)
    # front transom beam and lattice
    box('HallTransomBeam', 0, yf + 0.02, top + 2.86, 8.9, 0.26, 0.26, M['wood_dark'], coll)
    for k, sx in enumerate((-1, 0, 1)):
        lattice_panel(f'HallTransom{k}', sx * 2.86, yf - 0.06, top + 3.12, 2.78, 0.85, coll, axis='x',
                      nv=5, nh=2, glow=False, mat_wood=M['wood_dark'])
    # side bay lattice windows
    for sx in (-1, 1):
        lattice_panel(f'HallWin{sx}', sx * 6.08, yf - 0.27, top + 1.05, 2.35, 2.28, coll, axis='x',
                      nv=4, nh=5, glow=True, mat_wood=M['walnut'])
        box(f'HallWinSill{sx}', sx * 6.08, yf - 0.24, top + 0.95, 2.62, 0.22, 0.10, M['stone'], coll)
    box('HallFriezeF', 0, yf, wall_top - 0.08, w + 0.1, 0.30, 0.28, M['wood_dark'], coll)
    box('HallFriezeB', 0, yb, wall_top - 0.08, w + 0.1, 0.30, 0.28, M['wood_dark'], coll)
    bracket_band('HallBracket', cx, cy, w - 0.4, d - 0.5, eave - 0.34, coll, spacing=0.82)
    build_roof_hip('HallRoof', cx, cy, w, d, eave, 2.30, coll, overhang=1.18, ridge_ratio=0.62,
                   lift=0.52, rib_step=0.30, rib_r=0.062)
    # plaque & couplets on front
    plaque('HallPlaque', '积善堂', 0, yf - 0.34, top + 3.52, 2.85, 0.72, coll, size=0.48)
    couplet('HallCoupletL', '忠厚传家久', -1.45, yf + 0.58, top + 2.72, 0.34, coll)
    couplet('HallCoupletR', '诗书继世长', 1.45, yf + 0.58, top + 2.72, 0.34, coll)
    # eave lanterns outside
    for sx in (-1, 1):
        lantern(f'HallLanternOut{sx}', sx * 3.1, yf - 0.85, eave - 0.08, 0.48, coll, size=0.32,
                glow_mat=M['lantern_red'], light_energy=34)
    # ---------------- interior
    # ceiling + beams
    box('HallCeiling', 0, cy, top + ch - 0.06, w - 0.25, d - 0.25, 0.08, M['wood_plank'], coll)
    beam_specs = []
    for yy in (yf + 1.1, yf + 2.55, yf + 4.0, yf + 5.45, yf + 6.9, yf + 8.28):
        beam_specs.append((0, yy, top + ch - 0.38, w - 0.2, 0.22, 0.30))
    for xx in (-5.2, 0, 5.2):
        beam_specs.append((xx, cy, top + ch - 0.34, 0.22, d - 0.2, 0.26))
    boxes_mesh('HallBeams', beam_specs, M['wood_dark'], coll)
    # wooden wainscot on inner side walls
    for sx in (-1, 1):
        box(f'HallWains{sx}', sx * (w / 2 - 0.29), cy, top, 0.07, d - 1.1, 0.95, M['wood_plank'], coll)
        box(f'HallWainsRail{sx}', sx * (w / 2 - 0.33), cy, top + 0.95, 0.10, d - 1.0, 0.09, M['wood_dark'], coll)
    # rug
    quad_uv('HallRug', [(-3.9, 35.1, top + 0.048), (3.9, 35.1, top + 0.048), (3.9, 39.6, top + 0.048), (-3.9, 39.6, top + 0.048)],
            M['rug'], coll, [(0, 0), (1, 0), (1, 1), (0, 1)])
    # back screen
    folding_screen('HallScreen', 0, 40.08, top, 6.9, 3.05, 3, coll)
    # altar table and offerings
    altar_y = 39.02
    long_table('HallAltarTable', 0, altar_y, top, 4.7, 0.80, 1.06, coll, style='altar')
    zt = top + 1.06
    incense_burner('HallCenser', 0, altar_y, zt, coll, scale=0.82)
    for sx in (-1, 1):
        candlestick(f'HallCandle{sx}', sx * 1.45, altar_y, zt, coll, h=0.62, lit=True)
        vase(f'HallVase{sx}', sx * 2.02, altar_y, zt, 0.48, 0.15, coll, M['ceramic_green'] if sx < 0 else M['ceramic_blue'], style='meiping')
        plum_branch(f'HallPlum{sx}', sx * 2.02, altar_y, zt + 0.46, coll, seed=10 + sx, height=1.25, spread=0.72)
    # offering dishes
    for k, dx in enumerate((-0.62, 0.62)):
        lathe(f'HallDish{k}', dx, altar_y - 0.18, [(0.05, zt), (0.16, zt + 0.03), (0.18, zt + 0.06), (0.15, zt + 0.065)], M['ceramic_blue'], coll, 16)
        for j in range(5):
            a = 2 * math.pi * j / 5
            sphere(f'HallFruit{k}_{j}', dx + 0.07 * math.cos(a), altar_y - 0.18 + 0.07 * math.sin(a), zt + 0.095, 0.045, M['koi_orange'], coll, 8, 5)
    # grand chairs flanking altar
    chair('HallChairL', -3.15, 39.25, top, 0.45, coll, high=True, armrests=True)
    chair('HallChairR', 3.15, 39.25, top, -0.45, coll, high=True, armrests=True)
    # side tables & chairs
    for sx in (-1, 1):
        long_table(f'HallSideTbl{sx}', sx * 5.35, 37.4, top, 1.05, 0.90, 0.86, coll, style='desk')
        chair(f'HallSideChairS{sx}', sx * 5.35, 36.28, top, math.pi, coll, armrests=True)
        chair(f'HallSideChairN{sx}', sx * 5.35, 38.52, top, 0.0, coll, armrests=True)
        tea_set(f'HallTea{sx}', sx * 5.35, 37.4, top + 0.86, coll) if sx > 0 else books(f'HallBooks{sx}', sx * 5.35, 37.4, top + 0.86, coll)
    # scrolls on walls
    for sx in (-1, 1):
        hanging_scroll(f'HallScrollBack{sx}', sx * 5.85, yb - 0.24, top + 3.65, 0.95, 2.05, coll, face='south')
    hanging_scroll('HallScrollE', w / 2 - 0.36, 38.4, top + 3.7, 0.92, 2.0, coll, face='west')
    hanging_scroll('HallScrollW', -(w / 2 - 0.36), 38.4, top + 3.7, 0.92, 2.0, coll, face='east')
    # small cabinet under east scroll
    small_cabinet('HallCabinetE', w / 2 - 0.72, 38.4, top, 1.35, 0.46, 0.98, coll, rot=math.radians(-90))
    vase('HallCabVase', w / 2 - 0.74, 38.85, top + 0.98, 0.42, 0.13, coll, M['ceramic_green'], style='meiping')
    # interior hanging lanterns
    positions = [(-1.5, 36.2), (2.6, 36.2), (-3.0, 38.3), (3.0, 38.3)]
    for i, (lx, ly) in enumerate(positions):
        lantern(f'HallLantern{i}', lx, ly, top + ch - 0.25, 1.00, coll, size=0.31,
                glow_mat=M['lantern_red'] if i % 2 == 0 else M['lantern_warm'], light_energy=36)
    # fill light
    vase('HallForeVase', 6.55, 35.1, top, 0.92, 0.28, coll, M['ceramic_blue'], style='zun')
    plum_branch('HallForePlum', 6.55, 35.1, top + 0.86, coll, seed=31, height=1.75, spread=1.05)
    area_light('HallFill', (0, 37.1, top + ch - 0.55), (6.5, 4.0), 195, (1.0, 0.72, 0.42))
    area_light('HallAltarWash', (0, 35.1, top + ch - 0.70), (4.4, 0.9), 150, (1.0, 0.68, 0.38), rot=(math.radians(-46), 0, 0))


# ---------------------------------------------------------------- 上房 (inner house)
def build_shangfang():
    coll = 'Buildings'
    cx, cy, w, d, top = 0.0, 63.0, 14.5, 8.2, 0.55
    building_base('ShangBase', cx, cy, w, d, top, coll, floor_mat=M['wood_floor'], steps_width=5.0, n_steps=3, margin=0.85)
    ch = 3.85
    eave = top + ch + 0.18
    wall_top = eave - 0.22
    yf = cy - d / 2.0; yb = cy + d / 2.0
    col_xs = [-6.75, -4.05, -1.35, 1.35, 4.05, 6.75]
    for x in col_xs:
        column_unit(f'ShangColF_{x}', x, yf + 0.30, top, ch, coll, r=0.22)
        column_unit(f'ShangColB_{x}', x, yb - 0.30, top, ch, coll, r=0.22)
    # front wall with central door opening
    wall_piece_x('ShangFrontL', cx - w / 2, -1.30, yf, top, wall_top, 0.42, coll)
    wall_piece_x('ShangFrontR', 1.30, cx + w / 2, yf, top, wall_top, 0.42, coll)
    wall_piece_x('ShangFrontTop', -1.30, 1.30, yf, top + 3.05, wall_top, 0.42, coll, plinth=False)
    wall_piece_y('ShangSideL', cx - w / 2 + 0.1, yf, yb, top, wall_top, 0.42, coll)
    wall_piece_y('ShangSideR', cx + w / 2 - 0.1, yf, yb, top, wall_top, 0.42, coll)
    wall_piece_x('ShangBack', cx - w / 2, cx + w / 2, yb, top, wall_top, 0.42, coll)
    # windows: four across the front
    for xx in (-5.65, -3.0, 3.0, 5.65):
        ww = 1.9 if abs(xx) > 4 else 2.05
        lattice_panel(f'ShangWin{xx}', xx, yf - 0.27, top + 0.92, ww, 2.25, coll, axis='x',
                      nv=4, nh=5, glow=True, mat_wood=M['walnut'])
        box(f'ShangWinSill{xx}', xx, yf - 0.24, top + 0.82, ww + 0.28, 0.22, 0.10, M['stone'], coll)
    box('ShangFriezeF', 0, yf, wall_top - 0.08, w + 0.1, 0.30, 0.28, M['wood_dark'], coll)
    box('ShangFriezeB', 0, yb, wall_top - 0.08, w + 0.1, 0.30, 0.28, M['wood_dark'], coll)
    bracket_band('ShangBracket', cx, cy, w - 0.4, d - 0.5, eave - 0.34, coll, spacing=0.82)
    build_roof_hip('ShangRoof', cx, cy, w, d, eave, 2.05, coll, overhang=1.12, ridge_ratio=0.60,
                   lift=0.50, rib_step=0.30, rib_r=0.058)
    # door frame & open red doors
    for sx in (-1, 1):
        box(f'ShangPost{sx}', sx * 1.37, yf - 0.04, top, 0.15, 0.34, 3.15, M['black_lacquer'], coll)
    box('ShangLintel', 0, yf - 0.04, top + 3.05, 2.9, 0.34, 0.18, M['black_lacquer'], coll)
    red_door('ShangDoorL', -1.30, yf, top, 1.28, 3.0, coll, angle_deg=80, studs=4)
    red_door('ShangDoorR', 1.30, yf, top, 1.28, 3.0, coll, angle_deg=100, studs=4)
    plaque('ShangPlaque', '上房', 0, yf - 0.36, eave - 0.34, 1.75, 0.55, coll, size=0.36)
    # outer lanterns
    for sx in (-1, 1):
        lantern(f'ShangLanternOut{sx}', sx * 2.35, yf - 0.82, eave - 0.06, 0.45, coll, size=0.31,
                glow_mat=M['lantern_red'], light_energy=30)
    # ---------------- interior
    box('ShangCeiling', 0, cy, top + ch - 0.06, w - 0.25, d - 0.25, 0.08, M['wood_plank'], coll)
    beam_specs = []
    for yy in (yf + 1.0, yf + 2.6, yf + 4.1, yf + 5.6, yf + 7.0, yf + 7.78):
        beam_specs.append((0, yy, top + ch - 0.36, w - 0.2, 0.20, 0.28))
    boxes_mesh('ShangBeams', beam_specs, M['wood_dark'], coll)
    # wooden wainscot inside
    box('ShangWainsBack', 0, yb - 0.30, top, w - 1.2, 0.07, 0.85, M['wood_plank'], coll)
    # bed left-back
    bed_canopy('ShangBed', -4.35, 63.45, top, coll, fabric_mat=M['fabric_red'])
    # rug under bed and center
    quad_uv('ShangRug', [(-1.6, 60.15, top + 0.048), (3.45, 60.15, top + 0.048), (3.45, 64.15, top + 0.048), (-1.6, 64.15, top + 0.048)],
            M['rug'], coll, [(0, 0), (1, 0), (1, 1), (0, 1)])
    # vanity against east wall
    vanity_table('ShangVanity', 4.55, 66.35, top, coll, rot=0.0, facing='south')
    # clothes rack with silk
    clothes_rack('ShangRack', 1.32, 65.85, top, coll)
    # hanging scroll north wall
    hanging_scroll('ShangScroll', 2.96, yb - 0.24, top + 3.55, 0.88, 2.0, coll, face='south')
    # small cabinet north-east + vase
    bedroom_cabinet('ShangCab', -1.55, yb - 0.62, top, coll)
    # low tea table with tea set mid-right foreground
    long_table('ShangTeaTbl', 1.62, 62.75, top, 1.0, 0.58, 0.44, coll, style='desk', mat_top=M['walnut'])
    tea_set('ShangTea', 1.62, 62.75, top + 0.44, coll)
    drum_stool('ShangStool1', 0.86, 63.42, top, coll, 0.22, 0.42, M['walnut'])
    drum_stool('ShangStool2', 2.48, 62.18, top, coll, 0.22, 0.42, M['walnut'])
    # books & scroll bundle on tea table edge
    books('ShangBooks', 1.22, 62.58, top + 0.44, coll, n=3)
    # folding screen near north-east
    folding_screen('ShangScreen', 3.9, 66.25, top, 3.0, 2.45, 2, coll) if False else None
    # small floor vase with branches near screen/rack
    vase('ShangFloorVase', 0.15, 66.25, top, 0.72, 0.22, coll, M['ceramic_blue'], style='zun')
    plum_branch('ShangFloorPlum', 0.15, 66.25, top + 0.68, coll, seed=21, height=1.4, spread=0.85)
    # interior lanterns
    lantern('ShangLantern1', -0.55, 62.3, top + ch - 0.28, 0.92, coll, size=0.25, glow_mat=M['lantern_warm'], light_energy=24)
    lantern('ShangLantern2', -2.2, 64.3, top + ch - 0.28, 1.42, coll, size=0.25, glow_mat=M['lantern_warm'], light_energy=22)
    lantern('ShangLantern3', 3.9, 63.2, top + ch - 0.30, 1.05, coll, size=0.24, glow_mat=M['lantern_paper'], light_energy=18)
    area_light('ShangFill', (0.2, 63.0, top + ch - 0.55), (5.5, 3.5), 210, (1.0, 0.70, 0.42))
    area_light('ShangBedWash', (-4.1, 63.4, top + ch - 0.62), (2.6, 2.0), 52, (1.0, 0.66, 0.38))
    point_light('ShangBedLamp', -4.35, 63.05, top + 2.02, 34, (1.0, 0.62, 0.34), 0.22)
    point_light('ShangQuiltFill', -3.25, 62.45, top + 1.72, 26, (1.0, 0.58, 0.36), 0.16)
    point_light('ShangVanityLamp', 4.55, 65.4, top + 2.2, 10, (1.0, 0.68, 0.40), 0.2)
    # bedside candle
    candlestick('ShangBedCandle', -2.55, 65.05, top + 0.68, coll, h=0.36, lit=True)


# ---------------------------------------------------------------- 翡翠轩
def build_feicuixuan():
    coll = 'Buildings'
    cx, cy, w, d, top = 23.5, 51.2, 8.6, 4.8, 0.50
    building_base('FeiBase', cx, cy, w, d, top, coll, floor_mat=M['floor_hall'], steps_width=3.1, n_steps=3, margin=0.82)
    ch = 3.3
    eave = top + ch + 0.16
    wall_top = eave - 0.20
    yf = cy - d / 2.0; yb = cy + d / 2.0
    cols = [-4.06, -1.40, 1.40, 4.06]
    for x in cols:
        column_unit(f'FeiColF_{x}', cx + x, yf + 0.30, top, ch, coll, r=0.19)
        column_unit(f'FeiColB_{x}', cx + x, yb - 0.30, top, ch, coll, r=0.19)
    # back & side walls
    wall_piece_x('FeiBack', cx - w / 2, cx + w / 2, yb, top, wall_top, 0.40, coll)
    wall_piece_y('FeiSideL', cx - w / 2 + 0.08, yf + 0.1, yb, top, wall_top, 0.40, coll)
    wall_piece_y('FeiSideR', cx + w / 2 - 0.08, yf + 0.1, yb, top, wall_top, 0.40, coll)
    box('FeiFriezeB', cx, yb, wall_top - 0.08, w + 0.1, 0.28, 0.26, M['wood_dark'], coll)
    box('FeiTransomBeam', cx, yf + 0.04, top + 2.62, 8.5, 0.24, 0.24, M['wood_dark'], coll)
    # transom lattice across front
    for k, sx in enumerate((-1, 0, 1)):
        lattice_panel(f'FeiTransom{k}', cx + sx * 2.74, yf - 0.04, top + 2.83, 2.66, 0.72, coll, axis='x',
                      nv=5, nh=2, glow=False, mat_wood=M['wood_dark'])
    # low railings in outer bays
    for sx in (-1, 1):
        x0 = cx + sx * 4.06; x1 = cx + sx * 1.40
        railing_run(f'FeiRail{sx}', (x0, yf + 0.32), (x1, yf + 0.32), top, 0.74, coll)
    bracket_band('FeiBracket', cx, cy, w - 0.3, d - 0.35, eave - 0.32, coll, spacing=0.78)
    build_roof_hip('FeiRoof', cx, cy, w, d, eave, 1.72, coll, overhang=1.02, ridge_ratio=0.56,
                   lift=0.46, rib_step=0.30, rib_r=0.054)
    plaque('FeiPlaque', '翡翠轩', cx, yf - 0.34, eave - 0.32, 1.95, 0.58, coll, size=0.38)
    couplet('FeiCoupletL', '花影月当户', cx - 1.40, yf + 0.55, top + 2.48, 0.29, coll)
    couplet('FeiCoupletR', '竹风秋满庭', cx + 1.40, yf + 0.55, top + 2.48, 0.29, coll)
    # back windows glowing
    for sx in (-1, 1):
        lattice_panel(f'FeiBackWin{sx}', cx + sx * 3.18, yb + 0.22, top + 1.15, 1.0, 1.75, coll, axis='x',
                      nv=2, nh=4, glow=True, mat_wood=M['walnut'])
    # ceiling
    box('FeiCeiling', cx, cy, top + ch - 0.06, w - 0.25, d - 0.25, 0.08, M['wood_plank'], coll)
    beam_specs = [(cx, yf + 1.0, top + ch - 0.34, w - 0.2, 0.18, 0.24),
                  (cx, yf + 2.5, top + ch - 0.34, w - 0.2, 0.18, 0.24),
                  (cx, yf + 3.9, top + ch - 0.34, w - 0.2, 0.18, 0.24),
                  (cx - 2.2, cy, top + ch - 0.32, 0.18, d - 0.2, 0.22),
                  (cx + 2.2, cy, top + ch - 0.32, 0.18, d - 0.2, 0.22)]
    boxes_mesh('FeiBeams', beam_specs, M['wood_dark'], coll)
    # interior back screen (ink landscape)
    folding_screen('FeiScreen', cx, yb - 0.48, top, 5.0, 2.62, 3, coll)
    # guqin table + chair
    long_table('FeiTable', cx, cy + 0.55, top, 1.75, 0.66, 0.80, coll, style='desk')
    guqin('FeiGuqin', cx, cy + 0.55, top + 0.80, coll)
    chair('FeiChair', cx, cy + 1.45, top, 0.0, coll, high=True, armrests=True)
    # incense burner on table end
    lathe('FeiBurner', cx - 0.72, cy + 0.50, [(0.05, top + 0.80), (0.10, top + 0.86), (0.09, top + 0.94), (0.05, top + 0.98)], M['bronze'], coll, 14)
    # vase with branches on floor west side
    vase('FeiFloorVase', cx - 3.35, yb - 1.05, top, 0.70, 0.21, coll, M['ceramic_green'], style='meiping')
    plum_branch('FeiPlum', cx - 3.35, yb - 1.05, top + 0.66, coll, seed=31, height=1.35, spread=0.85)
    # small bamboo stool / drum stool
    drum_stool('FeiStool', cx + 2.7, cy + 1.0, top, coll, 0.22, 0.44, M['walnut'])
    # lanterns
    lantern('FeiLantern1', cx - 2.1, cy - 0.1, top + ch - 0.24, 0.52, coll, size=0.30, glow_mat=M['lantern_warm'], light_energy=28)
    lantern('FeiLantern2', cx + 2.1, cy - 0.1, top + ch - 0.24, 0.52, coll, size=0.30, glow_mat=M['lantern_warm'], light_energy=28)
    for sx in (-1, 1):
        lantern(f'FeiLanternOut{sx}', cx + sx * 2.7, yf - 0.62, eave - 0.06, 0.38, coll, size=0.27,
                glow_mat=M['lantern_red'], light_energy=24)
    area_light('FeiFill', (cx, cy, top + ch - 0.50), (4.2, 2.2), 75, (1.0, 0.72, 0.44))


# ---------------------------------------------------------------- courtyards
def build_front_courtyard():
    coll = 'Props'
    # central stone path from gate steps to 仪门
    box('FrontPath', 0, 10.6, 0.0, 3.2, 13.2, 0.06, M['stone_garden'], coll)
    for i in range(14):
        box(f'FrontPathSlab{i}', 0, 4.4 + i * 0.86, 0.055, 3.35, 0.06, 0.025, M['granite'], coll)
    # side paving accents / drain borders
    for sx in (-1, 1):
        box(f'FrontParterre{sx}', sx * 5.0, 11.4, 0.0, 4.8, 5.6, 0.16, M['stone'], coll)
        box(f'FrontParterreSoil{sx}', sx * 5.0, 11.4, 0.12, 4.4, 5.2, 0.09, M['soil'], coll)
    # locust trees
    tree_round('FrontTreeL', -7.2, 12.0, 0.05, 'Trees', seed=3, height=8.6, crown_r=3.8, leaf_count=620, leaf_size=0.24)
    tree_round('FrontTreeR', 7.5, 13.2, 0.05, 'Trees', seed=5, height=8.0, crown_r=3.5, leaf_count=580, leaf_size=0.24)
    # small blossom in planters
    tree_round('FrontBlossomL', -5.2, 9.4, 0.15, 'Trees', seed=8, height=4.2, crown_r=1.8, leaf_count=360, leaf_size=0.16, kind='blossom')
    tree_round('FrontBlossomR', 7.4, 15.4, 0.15, 'Trees', seed=9, height=4.4, crown_r=1.7, leaf_count=420, leaf_size=0.145, kind='blossom')
    # shrubs in planters
    rng = random.Random(41)
    for sx in (-1, 1):
        centers = []
        for k in range(90):
            cx0 = sx * 5.0 + rng.uniform(-2.0, 2.0); cy0 = 11.4 + rng.uniform(-2.3, 2.3)
            centers.append(Vector((cx0, cy0, 0.21 + rng.uniform(0.08, 0.34))))
        scatter_leaves(f'FrontShrub{sx}', centers, M['leaf_mid'], coll, 0.13, 0.6, 50 + sx)
        centers2 = [c + Vector((rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2), 0.14)) for c in centers[::5]]
        scatter_leaves(f'FrontFlower{sx}', centers2, M['blossom'], coll, 0.09, 0.9, 60 + sx)
    # stone lamps along path & courtyard
    for sx in (-1, 1):
        stone_lamp(f'FrontLampA{sx}', sx * 2.45, 7.0, 0.0, coll, height=1.35, light_energy=16)
        stone_lamp(f'FrontLampB{sx}', sx * 2.45, 15.6, 0.0, coll, height=1.35, light_energy=16)
    # bronze censer on stone plinth near center
    box('FrontCenserPlinth', -4.7, 14.6, 0.0, 1.25, 1.25, 0.28, M['stone'], coll)
    incense_burner('FrontCenser', -4.7, 14.6, 0.28, coll, scale=0.68)
    # bamboo / banana at corners
    bamboo_clump('FrontBambooL', -9.2, 17.8, 0.0, 'Trees', seed=12, n=8, height=5.0)
    banana('FrontBananaR', 9.4, 8.6, 0.0, 'Trees', seed=13, height=2.4)
    # side walls lattice windows (decorative, facing into courtyard)
    for sx in (-1, 1):
        for k, yy in enumerate((9.5, 15.5)):
            lattice_panel(f'FrontWallWin{sx}_{k}', yy, sx * 10.78, 1.35, 2.0, 1.35, coll, axis='y',
                          nv=4, nh=2, glow=False, mat_wood=M['walnut'])


def build_middle_courtyard():
    coll = 'Props'
    box('MidPath', 0, 25.5, 0.0, 3.4, 9.6, 0.06, M['stone_garden'], coll)
    for i in range(10):
        box(f'MidPathSlab{i}', 0, 21.6 + i * 0.86, 0.055, 3.55, 0.06, 0.025, M['granite'], coll)
    for sx in (-1, 1):
        box(f'MidParterre{sx}', sx * 5.6, 25.6, 0.0, 4.6, 8.0, 0.18, M['stone'], coll)
        box(f'MidParterreSoil{sx}', sx * 5.6, 25.6, 0.14, 4.2, 7.6, 0.09, M['soil'], coll)
    # stone lamps along path
    for sx in (-1, 1):
        stone_lamp(f'MidLampA{sx}', sx * 2.55, 22.4, 0.0, coll, height=1.45, light_energy=17)
        stone_lamp(f'MidLampB{sx}', sx * 2.55, 29.4, 0.0, coll, height=1.45, light_energy=17)
    # bronze tripod censer center
    box('MidCenserPlinth', 0, 26.2, 0.0, 1.5, 1.5, 0.26, M['granite'], coll)
    incense_burner('MidCenser', 0, 26.2, 0.26, coll, scale=0.95)
    # blossom trees at back corners & shrub beds
    tree_round('MidBlossomL', -7.8, 28.8, 0.18, 'Trees', seed=17, height=5.6, crown_r=2.4, leaf_count=520, leaf_size=0.18, kind='blossom')
    tree_round('MidBlossomR', 7.8, 28.8, 0.18, 'Trees', seed=18, height=5.6, crown_r=2.4, leaf_count=520, leaf_size=0.18, kind='blossom')
    rng = random.Random(52)
    for sx in (-1, 1):
        centers = []
        for k in range(130):
            centers.append(Vector((sx * 5.6 + rng.uniform(-1.9, 1.9), 25.6 + rng.uniform(-3.5, 3.5),
                                   0.26 + rng.uniform(0.10, 0.52))))
        scatter_leaves(f'MidShrub{sx}', centers, M['leaf_mid'], coll, 0.15, 0.55, 70 + sx)
        centers2 = [c + Vector((rng.uniform(-0.25, 0.25), rng.uniform(-0.25, 0.25), 0.2)) for c in centers[::4]]
        scatter_leaves(f'MidFlower{sx}', centers2, M['blossom_white'], coll, 0.10, 0.9, 80 + sx)
    # wall lanterns along east/west walls
    for sx in (-1, 1):
        for k, yy in enumerate((23.2, 28.2)):
            lantern(f'MidWallLantern{sx}_{k}', sx * 10.55, yy, 3.0, 0.25, coll, size=0.25,
                    glow_mat=M['lantern_red'], light_energy=20)
    # bamboo by east door
    bamboo_clump('MidBambooE', 9.7, 28.8, 0.0, 'Trees', seed=22, n=7, height=4.8)


def build_back_courtyard():
    coll = 'Props'
    box('BackPath', 0, 49.6, 0.0, 3.0, 13.8, 0.05, M['pave'], coll)
    for sx in (-1, 1):
        stone_lamp(f'BackLamp{sx}', sx * 2.35, 46.5, 0.0, coll, height=1.35, light_energy=14)
    # pomegranate / blossom tree on west side
    tree_round('BackTreeW', -6.6, 48.2, 0.1, 'Trees', seed=25, height=6.2, crown_r=2.7, leaf_count=560, leaf_size=0.20, kind='blossom')
    bamboo_clump('BackBambooW', -8.6, 54.4, 0.0, 'Trees', seed=26, n=9, height=5.4)
    # stone table & stools on east side
    long_table('BackStoneTbl', 6.4, 49.0, 0.0, 1.0, 1.0, 0.72, coll, style='desk', mat_top=M['stone_lamp'])
    for k, (dx, dy) in enumerate(((0, 0.85), (0, -0.85), (0.85, 0), (-0.85, 0))):
        drum_stool(f'BackStoneStool{k}', 6.4 + dx, 49.0 + dy, 0.0, coll, 0.24, 0.44, M['stone_lamp'])
    # big ceramic fish vat near path
    lathe('BackVat', -3.2, 53.2, [(0.45, 0.0), (0.55, 0.08), (0.62, 0.42), (0.58, 0.72), (0.48, 0.80), (0.44, 0.82)],
          M['ceramic_dark'], coll, 28, True, True, False)
    lathe('BackVatWater', -3.2, 53.2, [(0.48, 0.74), (0.00, 0.75)], M['water'], coll, 24, True, False, False)
    for k in range(3):
        a = k * 2.1
        sphere(f'BackVatLily{k}', -3.2 + 0.18 * math.cos(a), 53.2 + 0.18 * math.sin(a), 0.755, 0.12, M['leaf_mid'], coll, 10, 5, (1, 1, 0.12))
    bamboo_clump('BackBambooE', 8.7, 54.6, 0.0, 'Trees', seed=28, n=8, height=5.0)


# ---------------------------------------------------------------- street, neighbors, pagoda
def neighbor_house(name, cx, cy, w, d, wall_h=3.3, rise=1.7, coll='Surround', lit=True, rib_step=0.42):
    top = 0.15
    box(name + '_base', cx, cy, 0.0, w + 0.6, d + 0.6, top, M['stone'], coll)
    box(name + '_dado', cx, cy, top, w, d, 0.85, M['brick'] if 'brick' in M else M['neighbor_wall'], coll)
    box(name + '_body', cx, cy, top + 0.85, w, d, wall_h - top - 0.85, M['neighbor_wall'], coll)
    eave = top + wall_h
    build_roof_hip(name + '_Roof', cx, cy, w, d, eave, rise, coll, overhang=0.85, ridge_ratio=0.55,
                   lift=0.34, mat=M['neighbor_roof'], rib_mat=M['roof_rib'], ridge_mat=M['ridge'],
                   rib_step=rib_step, rib_r=0.048, with_ribs=True)
    # front door & windows (facing south)
    yf = cy - d / 2.0
    box(name + '_door', cx - w * 0.15, yf - 0.04, top, 1.1, 0.08, 2.1, M['wood_dark'], coll)
    for k, xx in enumerate((cx + w * 0.10, cx + w * 0.30)):
        if xx < cx + w * 0.42:
            box(name + f'_win{k}', xx, yf - 0.03, top + 1.15, 0.85, 0.05, 1.0,
                M['lantern_paper'] if lit else M['paper_dim'], coll)
            specs = []
            for i in range(4):
                specs.append((xx - 0.34 + i * 0.22, yf - 0.07, top + 1.15, 0.035, 0.04, 1.0))
            boxes_mesh(name + f'_winbar{k}', specs, M['wood_dark'], coll)


def build_street_and_neighbors():
    coll = 'Surround'
    # south-side row (behind camera in Gate view, visible in pano/aerial)
    for i, (cx, w) in enumerate(((-25, 9.0), (-14, 8.0), (14, 8.5), (26, 9.0), (-38, 10.0), (38, 10.0))):
        neighbor_house(f'SouthShop{i}', cx, -29.0, w, 6.5, wall_h=3.4, rise=1.7, coll=coll)
        if i < 4:
            lantern(f'StreetLanternN{i}', cx, -25.6, 3.4, 0.30, 'Props', size=0.26, glow_mat=M['lantern_red'], light_energy=22)
    # west outside row
    for i, cy0 in enumerate((8.0, 24.0, 42.0, 60.0, 78.0)):
        neighbor_house(f'WestHouse{i}', -23.0, cy0, 8.5, 8.0, wall_h=3.2, rise=1.6, coll=coll)
    # east outside row
    for i, cy0 in enumerate((8.0, 26.0, 48.0, 68.0, 84.0)):
        neighbor_house(f'EastHouse{i}', 48.5, cy0, 8.0, 8.0, wall_h=3.2, rise=1.6, coll=coll)
    # north outside row
    for i, cx0 in enumerate((-28.0, -10.0, 10.0, 28.0)):
        neighbor_house(f'NorthHouse{i}', cx0, 96.0, 10.0, 7.5, wall_h=3.3, rise=1.8, coll=coll)
    # outer belt houses for aerial layering
    for i, (nx, ny, nw, nd) in enumerate(((-36.0, 24.0, 9.0, 8.0), (-37.0, 58.0, 9.5, 8.5), (60.0, 18.0, 9.5, 8.5),
                                          (61.0, 52.0, 9.0, 8.0), (60.0, 86.0, 10.0, 8.0), (-14.0, 110.0, 11.0, 8.0),
                                          (16.0, 108.0, 10.0, 8.0), (34.0, 105.0, 9.0, 8.0), (-34.0, 92.0, 9.0, 8.0))):
        neighbor_house(f'OuterHouse{i}', nx, ny, nw, nd, wall_h=3.0, rise=1.6, coll=coll)
    # street vendor stalls
    for i, (sx, sy) in enumerate(((-8.2, -6.8), (9.5, -8.4))):
        box(f'StallTable{i}', sx, sy, 0.0, 2.0, 1.0, 0.78, M['wood_dark'], 'Props' if False else coll)
        box(f'StallCloth{i}', sx, sy, 0.78, 2.1, 0.08, 0.50, M['fabric_red'], coll)
        # canopy
        for dx in (-0.9, 0.9):
            for dy in (-0.45, 0.45):
                cyl(f'StallPole{i}_{dx}_{dy}', sx + dx, sy + dy, 0.0, 0.035, 2.3, M['bamboo'], coll, 6)
        box(f'StallCanopy{i}', sx, sy, 2.3, 2.3, 1.25, 0.07, M['silk_cream'], coll)
        lantern(f'StallLantern{i}', sx + 0.85, sy - 0.5, 2.25, 0.25, coll, size=0.22, glow_mat=M['lantern_warm'], light_energy=18)
        for k in range(4):
            lathe(f'StallBasket{i}_{k}', sx - 0.6 + k * 0.4, sy - 0.28, [(0.13, 0.78), (0.17, 0.86), (0.15, 0.92)], M['bark'], coll, 10)
    # street trees
    tree_round('StreetTree1', -6.6, -4.6, 0.02, 'Trees', seed=33, height=8.0, crown_r=3.1, leaf_count=1350, leaf_size=0.185)
    tree_round('StreetTree2', 10.2, -6.2, 0.02, 'Trees', seed=36, height=7.4, crown_r=3.2, leaf_count=560, leaf_size=0.22)
    tree_round('StreetTree3', -21.5, -10.5, 0.02, 'Trees', seed=37, height=7.8, crown_r=3.2, leaf_count=420, leaf_size=0.25)
    tree_round('StreetTree4', 23.0, -9.8, 0.02, 'Trees', seed=38, height=7.2, crown_r=3.0, leaf_count=420, leaf_size=0.25)
    # surrounding trees outside compound walls
    ext_positions = [(-17.8, 6.0, 8.2), (-18.5, 33.0, 8.8), (-18.2, 55.0, 8.0), (-18.5, 80.0, 8.6),
                     (41.5, 15.0, 8.0), (41.8, 40.0, 8.6), (42.0, 60.0, 8.2), (42.2, 78.0, 8.4),
                     (-8.0, 90.5, 8.4), (16.0, 90.0, 8.2), (44.0, 90.0, 7.8), (-33.0, 45.0, 8.0), (-34.5, 84.0, 8.2), (52.0, 44.0, 8.0), (50.5, 72.0, 8.4), (22.0, 100.0, 8.2), (-2.5, 104.5, 8.0), (-22.0, 102.0, 7.8),
                     (58.0, 32.0, 8.0), (58.0, 66.0, 7.8), (-33.0, 16.0, 7.8), (-32.0, 72.0, 7.6)]
    for i, (tx, ty, th) in enumerate(ext_positions):
        tree_round(f'ExtTree{i}', tx, ty, 0.0, 'Trees', seed=60 + i, height=th, crown_r=th * 0.40,
                   leaf_count=280 if i > 1 else 460, leaf_size=0.28)
    # pagoda landmark in distance
    build_pagoda('Pagoda', 47.0, 106.0, coll)
    # far trees near pagoda
    tree_round('PagodaTree1', 38.0, 102.0, 0.0, 'Trees', seed=91, height=8.5, crown_r=3.4, leaf_count=240, leaf_size=0.30)
    tree_round('PagodaTree2', 55.0, 99.0, 0.0, 'Trees', seed=92, height=8.0, crown_r=3.2, leaf_count=240, leaf_size=0.30)


def build_pagoda(name, x, y, coll):
    base_z = 0.0
    # plinth
    box(name + '_plinth', x, y, 0, 9.5, 9.5, 0.8, M['stone'], coll)
    z = 0.8
    tiers = [(6.2, 4.0, 5.6, 1.35), (5.2, 3.4, 4.9, 1.15), (4.3, 2.9, 4.2, 1.0), (3.5, 2.5, 3.6, 0.9), (2.8, 2.2, 3.0, 0.8)]
    for i, (bw, bh, R, rise) in enumerate(tiers):
        box(f'{name}_body{i}', x, y, z, bw, bw, bh, M['neighbor_wall'] if i % 2 == 0 else M['plaster'], coll)
        # arched dark openings on south face
        for dx in (-bw * 0.22, bw * 0.22):
            box(f'{name}_open{i}_{dx}', x + dx, y - bw / 2 - 0.02, z + bh * 0.28, bw * 0.20, 0.06, bh * 0.46, M['ink_dark'], coll)
        eave = z + bh
        build_roof_poly(f'{name}_roof{i}', x, y, R, 4, eave, rise, 0.35 + i * 0.06, coll,
                        mat=M['neighbor_roof'], rib_mat=M['roof_rib'], ridge_mat=M['ridge'],
                        start_angle=math.pi / 4, rib_step=0.42, rib_r=0.055)
        z = eave + rise * 0.55
    # spire
    finial(x, y, z + 0.1, coll, scale=2.4)
    # small lantern lights at each tier corner
    for i in range(5):
        for sx in (-1, 1):
            pass
    return z