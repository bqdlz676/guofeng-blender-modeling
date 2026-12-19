# -*- coding: utf-8 -*-
"""East garden: moon gate, pond, bridge, hex pavilion, rockery, flowers and trees."""
import math, random
from mathutils import Vector
from x4_core import (MATS as M, box, beam_between, cyl, lathe, tubes_multi, tube, quad_uv, sphere,
                     text_obj, vertical_text, mesh_obj, get_coll)
from x4_arch import (boxes_mesh, build_roof_poly, finial, compound_wall_x, compound_wall_y,
                     wall_with_circle_x, column_unit, lattice_panel, plaque, lantern, stone_lamp,
                     railing_run)
from x4_props import long_table, drum_stool, tea_set, vase, plum_branch
from x4_nature import (tree_round, tree_willow, tree_pine, bamboo_clump, banana, rock_pile,
                       icosphere_obj, pond_water, lotus, koi, scatter_leaves)
from x4_site import area_light, point_light


def path_strip(name, pts, width, z_top, mat, coll, thick=0.06):
    zc = z_top - thick / 2.0
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]; x1, y1 = pts[i + 1]
        beam_between(f'{name}_{i}', (x0, y0, zc), (x1, y1, zc), width, thick, mat, coll)
        if i > 0:
            # filler disk at bend
            cyl(f'{name}_joint{i}', x0, y0, z_top - 0.088, width * 0.5, 0.080, mat, coll, 24)


def slab_between(name, x0, y0, x1, y1, zc, width, thick, mat, coll):
    beam_between(name, (x0, y0, zc), (x1, y1, zc), width, thick, mat, coll)


def build_garden_walls():
    coll = 'Walls'
    # south garden wall with moon gate
    wall_with_circle_x('GardenWallS', 11.2, 38.8, 40.0, 4.0, 0.46, 23.5, 1.92, 1.55, coll)
    for sx, wx in ((-1, 20.15), (1, 26.85)):
        lattice_panel(f'GardenLeakWin{sx}', wx, 39.74, 2.02, 1.15, 1.15, coll, axis='x', nv=3, nh=3,
                      glow=False, mat_wood=M['wood_dark'], paper_mat=M['paper_shade'])
        box(f'GardenLeakSill{sx}', wx, 39.70, 1.92, 1.38, 0.16, 0.10, M['carved_stone'], coll)
    # west garden wall
    compound_wall_y('GardenWallW', 11.2, 40.0, 86.0, 3.55, 0.45, coll)
    # garden ground soil
    box('GardenSoil', 25.0, 62.9, -0.05, 27.5, 45.7, 0.065, M['soil'], 'Ground')
    # south wall inner ledge tiles
    box('GardenWallBaseS', 25.0, 40.0, 0.0, 27.7, 0.66, 0.20, M['stone'], coll)
    # plaque over moon gate
    plaque('MoonGatePlaque', '别有洞天', 23.5, 39.66, 3.73, 1.85, 0.42, coll, size=0.27)
    # small lanterns on wall either side of moon gate
    for sx in (-1, 1):
        lantern(f'MoonGateLantern{sx}', 23.5 + sx * 2.35, 39.62, 4.35, 0.42, coll, size=0.27,
                glow_mat=M['lantern_red'], light_energy=30)
        # warm halo on the plaster wall under each lantern so the facade is not a flat dark slab
        area_light(f'MoonGateWash{sx}', (23.5 + sx * 2.25, 38.35, 3.25), (1.8, 1.6), 42, (1.0, 0.52, 0.26),
                   rot=(math.radians(86), 0, 0))
    area_light('MoonGateSoftFill', (23.5, 35.4, 5.2), (4.5, 2.6), 55, (0.66, 0.62, 0.80), rot=(math.radians(58), 0, 0))


def build_forecourt():
    coll = 'Garden'
    # soil bed over forecourt paving
    box('ForeSoil', 25.2, 30.0, 0.0, 26.8, 19.3, 0.045, M['soil'], 'Ground')
    # path from east courtyard doorway to moon gate
    pts = [(11.8, 25.8), (14.8, 27.0), (18.2, 30.8), (21.2, 35.0), (23.4, 39.2)]
    path_strip('ForePath', pts, 1.85, 0.085, M['stone_garden'], coll)
    # path edges
    # bamboo / banana / trees / rocks
    bamboo_clump('ForeBamboo1', 13.3, 37.3, 0.03, 'Trees', seed=101, n=10, height=5.8)
    bamboo_clump('ForeBamboo2', 16.2, 33.6, 0.03, 'Trees', seed=102, n=8, height=5.0)
    bamboo_clump('ForeBamboo3', 34.6, 36.5, 0.03, 'Trees', seed=103, n=10, height=5.6)
    bamboo_clump('ForeBamboo4', 36.0, 26.6, 0.03, 'Trees', seed=104, n=8, height=4.8)
    banana('ForeBanana1', 31.4, 35.9, 0.03, 'Trees', seed=105, height=2.6)
    banana('ForeBanana2', 14.4, 22.8, 0.03, 'Trees', seed=106, height=2.3)
    tree_pine('ForePine', 36.1, 32.4, 0.03, 'Trees', seed=107, height=7.0, lean=(-1.1, 0.4))
    tree_round('ForeBlossom', 19.4, 23.3, 0.03, 'Trees', seed=108, height=4.8, crown_r=2.2, leaf_count=420, leaf_size=0.17, kind='blossom')
    tree_round('ForeTreeE', 34.2, 22.2, 0.03, 'Trees', seed=109, height=6.2, crown_r=2.7, leaf_count=420, leaf_size=0.24)
    rock_pile('ForeRock', 17.4, 36.6, 0.02, coll, seed=110, n=7, spread_x=1.5, spread_y=1.0, max_h=1.9)
    rock_pile('ForeRockE', 32.4, 27.6, 0.02, coll, seed=111, n=5, spread_x=1.2, spread_y=1.0, max_h=1.4)
    # stone lamps flanking approach
    stone_lamp('ForeLampW', 21.0, 37.6, 0.03, coll, height=1.25, light_energy=15)
    stone_lamp('ForeLampE', 26.0, 37.6, 0.03, coll, height=1.25, light_energy=15)
    # ceramic vats with lotus near gate
    for i, (vx, vy) in enumerate(((19.6, 39.0), (27.4, 39.0))):
        lathe(f'ForeVat{i}', vx, vy, [(0.38, 0.03), (0.48, 0.11), (0.52, 0.41), (0.47, 0.65), (0.38, 0.73)], M['ceramic_dark'], coll, 20)
        lathe(f'ForeVatWater{i}', vx, vy, [(0.44, 0.63), (0.001, 0.64)], M['water'], coll, 18)
        for k in range(2):
            a = k * 2.4 + i
            sphere(f'ForeVatPad{i}_{k}', vx + 0.16 * math.cos(a), vy + 0.16 * math.sin(a), 0.675, 0.14, M['leaf_mid'], coll, 10, 5, (1, 1, 0.15))
    # hanging lanterns along the bamboo path (on low wooden posts)
    for i, (px, py) in enumerate(((16.5, 30.5), (20.3, 35.4))):
        cyl(f'ForePost{i}', px, py, 0.03, 0.055, 2.15, M['wood_dark'], coll, 8, 0.045)
        beam_between(f'ForePostArm{i}', (px, py, 2.05), (px + 0.45, py + 0.15, 2.25), 0.05, 0.05, M['wood_dark'], coll)
        lantern(f'ForeHang{i}', px + 0.45, py + 0.15, 2.26, 0.16, coll, size=0.22,
                glow_mat=M['lantern_red'], light_energy=16)


def build_pond_and_bridge():
    coll = 'Garden'
    pcx, pcy, prx, pry, wz = 25.8, 68.2, 8.55, 6.05, 0.058
    # stretch basin ellipse: lathe is circular; instead use scaled pond water only and shoreline rocks
    pond_water('PondWater', pcx, pcy, prx, pry, wz, coll, seg=80, rings=12)
    # pavilion island pad
    lathe('PondIsland', 29.3, 69.4, [(3.55, 0.0), (3.50, 0.20), (3.15, 0.38), (2.95, 0.42)], M['rock'], coll, 20, True, True, True)
    # shoreline rocks
    rng = random.Random(77)
    n_shore = 40
    for i in range(n_shore):
        a = 2 * math.pi * i / n_shore + rng.uniform(-0.04, 0.04)
        # gap for bridge on south
        if abs(((a - (-math.pi / 2)) + math.pi) % (2 * math.pi) - math.pi) < 0.14:
            continue
        # gap where island overlaps east-southeast
        ex = pcx + (prx + 0.05) * math.cos(a); ey = pcy + (pry + 0.05) * math.sin(a)
        if (ex - 29.3) ** 2 + (ey - 69.4) ** 2 < 3.9 ** 2:
            continue
        rx = rng.uniform(0.35, 0.78); ry = rng.uniform(0.30, 0.62); rz = rng.uniform(0.16, 0.34)
        icosphere_obj(f'ShoreRock{i}', ex, ey, 0.03 + rz * 0.55, rx, ry, rz,
                      M['rock'] if i % 3 else M['rock_dark'], coll, seed=200 + i, subdiv=2, rough=0.4)
    # willow & rockery on banks
    tree_willow('WillowW', 16.0, 68.6, 0.02, 'Trees', seed=121, height=9.2, lean=(1.58, 0.25))
    tree_willow('WillowNE', 33.3, 77.0, 0.02, 'Trees', seed=122, height=8.4, lean=(-1.85, -0.75))
    rock_pile('GardenRockNW', 17.4, 63.0, 0.03, coll, seed=123, n=11, spread_x=2.1, spread_y=1.7, max_h=2.9)
    rock_pile('GardenRockE', 33.7, 65.2, 0.03, coll, seed=124, n=9, spread_x=1.9, spread_y=1.6, max_h=2.5)
    rock_pile('GardenRockN', 21.0, 78.1, 0.03, coll, seed=125, n=7, spread_x=1.7, spread_y=1.3, max_h=2.1)
    rock_pile('GardenRockNE', 35.0, 80.3, 0.03, coll, seed=126, n=6, spread_x=1.5, spread_y=1.2, max_h=1.9)
    # lotus and koi
    lotus('PondLotus', 24.4, 66.7, wz, coll, seed=131, n_pads=22, n_flowers=6, rx=5.9, ry=3.9)
    lotus('PondLotus2', 26.4, 71.6, wz, coll, seed=132, n_pads=10, n_flowers=3, rx=4.6, ry=2.1)
    koi_data = [(21.6, 65.8, 0.5, 0.42, M['koi_orange']), (23.2, 65.0, 2.2, 0.36, M['koi_white']),
                (27.3, 64.6, -0.6, 0.40, M['koi_orange']), (24.6, 70.7, 2.8, 0.38, M['koi_black']),
                (22.3, 70.2, -2.3, 0.35, M['koi_white']), (27.8, 71.6, 1.5, 0.33, M['koi_orange'])]
    for i, (kx, ky, ka, kl, km) in enumerate(koi_data):
        koi(f'Koi{i}', kx, ky, wz + 0.015, ka, kl, km, coll, seed=i)
    # ---------------- bridge
    bpts = [(25.3, 60.7), (25.95, 62.7), (27.25, 64.8), (28.55, 66.85), (29.15, 68.75)]
    deck_z = 0.36; deck_top = deck_z + 0.075; width = 1.62
    for i in range(len(bpts) - 1):
        x0, y0 = bpts[i]; x1, y1 = bpts[i + 1]
        L = math.hypot(x1 - x0, y1 - y0)
        nseg = max(2, int(round(L / 0.58)))
        for k in range(nseg):
            t0 = k / nseg; t1 = (k + 0.94) / nseg
            slab_between(f'BridgeSlab{i}_{k}', x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0,
                         x0 + (x1 - x0) * t1, y0 + (y1 - y0) * t1, deck_z, width, 0.075,
                         M['stone_garden'] if (k + i) % 2 else M['stone'], coll)
        # longitudinal support beams under deck
        beam_between(f'BridgeBeam{i}L', (x0, y0, deck_z - 0.12), (x1, y1, deck_z - 0.12), 0.18, 0.16, M['granite'], coll)
    # bridge railings on both sides using offset polyline
    def offset_pts(pts, off):
        out = []
        for i, (x, y) in enumerate(pts):
            if i == 0:
                dx, dy = pts[1][0] - x, pts[1][1] - y
            elif i == len(pts) - 1:
                dx, dy = x - pts[i - 1][0], y - pts[i - 1][1]
            else:
                dx, dy = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
            L = math.hypot(dx, dy); nx, ny = -dy / L, dx / L
            out.append((x + nx * off, y + ny * off))
        return out
    for side, off in (('L', width / 2 - 0.07), ('R', -(width / 2 - 0.07))):
        op = offset_pts(bpts, off)
        for i in range(len(op) - 1):
            railing_run(f'BridgeRail{side}{i}', op[i], op[i + 1], deck_top, 0.70, coll, n_posts=3, mat=M['walnut'])
        # lamp posts at bridge start & end
        for j, (lx, ly) in enumerate((op[0], op[-1])):
            cyl(f'BridgeLampPost{side}{j}', lx, ly, deck_top - 0.42, 0.06, 1.72, M['wood_dark'], coll, 8, 0.045)
            lantern(f'BridgeLamp{side}{j}', lx, ly, deck_top + 1.30, 0.14, coll, size=0.22,
                    glow_mat=M['lantern_red'], light_energy=18)
    # bridge entry steps (south)
    for k in range(2):
        zt = 0.12 + k * 0.12
        box(f'BridgeStepS{k}', 25.3, 60.85 - 0.28 * k, 0.02, 2.0, 0.42, zt, M['stone'], coll)
    # north steps onto island platform
    for k in range(2):
        box(f'BridgeStepN{k}', 29.18, 68.55 - 0.20 * k, 0.05, 1.9, 0.42, 0.30 - k * 0.10, M['stone'], coll)
    # ---------------- hex pavilion (重檐六角亭)
    px, py, top = 29.3, 69.4, 0.42
    coll_p = coll
    # hex platform
    lathe('PavPlatform', px, py, [(2.62, 0.0), (2.62, 0.32), (2.48, top)], M['stone_garden'], coll_p, 6, False, True, True)
    lathe('PavPlatformTop', px, py, [(2.42, top - 0.01), (2.42, top + 0.035)], M['granite'], coll_p, 6, False, True, True)
    angles = [math.radians(30 + 60 * k) for k in range(6)]
    col_R = 2.08
    col_pts = []
    for k, a in enumerate(angles):
        x = px + col_R * math.cos(a); y = py + col_R * math.sin(a)
        col_pts.append((x, y))
        column_unit(f'PavCol{k}', x, y, top, 3.25, coll_p, r=0.135, mat_col=M['column'])
    # ring beam under eave
    for k in range(6):
        x0, y0 = col_pts[k]; x1, y1 = col_pts[(k + 1) % 6]
        # extend slightly outward for eave bracket feel
        beam_between(f'PavRing{k}', (x0, y0, top + 3.08), (x1, y1, top + 3.08), 0.18, 0.20, M['wood_dark'], coll_p)
    # railings on 5 edges; skip edge from col 3 (210°) to col 4 (270°) near bridge
    closed_angles = [math.degrees(a) % 360 for a in angles]
    def closest_col_to_bridge():
        bx, by = 25.3 - px, 60.7 - py
        ba = math.degrees(math.atan2(by, bx)) % 360
        return ba
    # bridge arrives near direction 250 deg -> between col at 210 and 270: index 3->4
    for k in range(6):
        if k == 3:
            continue
        x0, y0 = col_pts[k]; x1, y1 = col_pts[(k + 1) % 6]
        railing_run(f'PavRail{k}', (x0, y0), (x1, y1), top, 0.66, coll_p, n_posts=3, mat=M['walnut'])
    # bench planks inside railings
    for k in range(6):
        if k == 3:
            continue
        x0, y0 = col_pts[k]; x1, y1 = col_pts[(k + 1) % 6]
        mx = (x0 + x1) / 2; my = (y0 + y1) / 2
        vx, vy = x1 - x0, y1 - y0; L = math.hypot(vx, vy)
        ang = math.atan2(vy, vx)
        # inward normal
        nx, ny = -vy / L, vx / L
        if (mx + nx * 0.2 - px) ** 2 + (my + ny * 0.2 - py) ** 2 > (mx - px) ** 2 + (my - py) ** 2:
            nx, ny = -nx, -ny
        box(f'PavBench{k}', mx + nx * 0.28, my + ny * 0.28, top + 0.40, L - 0.28, 0.34, 0.06, M['walnut'], coll_p, ang)
    # lower roof
    eave1 = top + 3.25 + 0.16
    build_roof_poly('PavRoofLower', px, py, 3.55, 6, eave1, 1.50, 0.50, coll_p,
                    mat=M['roof'], rib_mat=M['roof_rib'], ridge_mat=M['ridge'],
                    start_angle=math.radians(30), rib_step=0.27, rib_r=0.050)
    # clerestory drum between roofs
    r2 = 1.72
    for k, a in enumerate(angles):
        x = px + r2 * math.cos(a); y = py + r2 * math.sin(a)
        cyl(f'PavDrumPost{k}', x, y, eave1 + 0.55, 0.075, 0.92, M['column'], coll_p, 8, 0.065)
    for k in range(6):
        a0 = angles[k]; a1 = angles[(k + 1) % 6]
        x0 = px + r2 * math.cos(a0); y0 = py + r2 * math.sin(a0)
        x1 = px + r2 * math.cos(a1); y1 = py + r2 * math.sin(a1)
        for dz in (0.05, 0.92):
            beam_between(f'PavDrumRing{k}_{dz}', (x0, y0, eave1 + 0.55 + dz), (x1, y1, eave1 + 0.55 + dz), 0.10, 0.11, M['wood_dark'], coll_p)
        # glowing paper clerestory panel
        am = (a0 + a1) / 2
        mx = px + (r2 + 0.02) * math.cos(am); my = py + (r2 + 0.02) * math.sin(am)
        seg_len = math.hypot(x1 - x0, y1 - y0) - 0.22
        box(f'PavDrumGlow{k}', mx, my, eave1 + 0.64, seg_len, 0.045, 0.62, M['lantern_paper'], coll_p, am + math.pi / 2)
        # lattice bars on glow
        specs = []
        nb = 5
        for j in range(1, nb):
            t = j / nb
            qx = x0 + (x1 - x0) * t; qy = y0 + (y1 - y0) * t
            specs.append((qx, qy, eave1 + 0.64, 0.035, 0.065, 0.62, am + math.pi / 2))
        boxes_mesh(f'PavDrumBars{k}', specs, M['wood_dark'], coll_p)
    # upper roof
    eave2 = eave1 + 1.28
    build_roof_poly('PavRoofUpper', px, py, 2.12, 6, eave2, 1.02, 0.40, coll_p,
                    mat=M['roof'], rib_mat=M['roof_rib'], ridge_mat=M['ridge'],
                    start_angle=math.radians(30), rib_step=0.25, rib_r=0.045)
    finial(px, py, eave2 + 1.02 - 0.02, coll_p, scale=1.05)
    # interior: stone table, stools, tea set, lanterns
    long_table('PavTable', px, py, top + 0.03, 1.0, 1.0, 0.72, coll_p, style='desk', mat_top=M['stone_lamp'])
    tea_set('PavTea', px, py, top + 0.75, coll_p)
    for k, a in enumerate((0.5, 2.1, 3.6, 5.2)):
        drum_stool(f'PavStool{k}', px + 0.95 * math.cos(a), py + 0.95 * math.sin(a), top + 0.03, coll_p, 0.22, 0.43, M['stone_lamp'])
    lantern('PavLanternCenter', px, py, eave1 + 0.02, 0.68, coll_p, size=0.34, glow_mat=M['lantern_warm'], light_energy=42)
    for k, deg in enumerate((30, 150, 270)):
        a = math.radians(deg)
        lx = px + 2.3 * math.cos(a); ly = py + 2.3 * math.sin(a)
        lantern(f'PavLanternOut{k}', lx, ly, eave1 - 0.05, 0.34, coll_p, size=0.25,
                glow_mat=M['lantern_red'], light_energy=22)
    area_light('PavFill', (px, py, eave1 - 0.15), (2.8, 2.8), 95, (1.0, 0.68, 0.38))


def build_garden_planting():
    coll = 'Garden'
    # garden paths
    path_strip('GardenPathGate', [(23.5, 40.5), (23.5, 43.0), (23.5, 46.9)], 2.15, 0.085, M['stone_garden'], coll)
    # borders of main path (alternating slabs)
    for i in range(9):
        box(f'GardenPathSlab{i}', 23.5, 40.9 + i * 0.70, 0.085, 2.3, 0.10, 0.03, M['granite'], coll)
    # around to 翡翠轩 back & bridge
    path_strip('GardenPathNorth', [(23.5, 54.45), (24.5, 56.6), (24.9, 58.8), (25.25, 60.3)], 1.9, 0.085, M['stone_garden'], coll)
    # west loop
    west = [(18.6, 56.3), (16.7, 60.8), (15.4, 66.2), (15.4, 72.5), (17.6, 78.0), (22.4, 81.2), (28.5, 81.4), (32.6, 78.3)]
    path_strip('GardenPathWest', west, 1.25, 0.085, M['stone_garden'], coll)
    east = [(31.0, 56.6), (33.6, 59.6), (35.7, 63.8), (36.2, 69.5), (35.3, 75.0), (32.6, 78.3)]
    path_strip('GardenPathEast', east, 1.25, 0.085, M['stone_garden'], coll)
    # garden trees
    tree_round('GardenBlossomSW', 32.4, 54.6, 0.03, 'Trees', seed=141, height=5.9, crown_r=2.5, leaf_count=640, leaf_size=0.16, kind='blossom')
    tree_pine('GardenPineW', 15.8, 80.2, 0.03, 'Trees', seed=143, height=7.5, lean=(1.2, 0.0))
    tree_pine('GardenPineE', 35.8, 60.8, 0.03, 'Trees', seed=144, height=7.0, lean=(-1.0, -0.2))
    tree_round('GardenTreeNE', 35.6, 82.0, 0.03, 'Trees', seed=145, height=7.6, crown_r=3.0, leaf_count=560, leaf_size=0.24)
    tree_round('GardenTreeW2', 10.8, 60.2, 0.03, 'Trees', seed=146, height=6.8, crown_r=2.7, leaf_count=480, leaf_size=0.24)
    tree_round('GardenTreeN', 24.2, 82.6, 0.03, 'Trees', seed=147, height=7.2, crown_r=2.9, leaf_count=480, leaf_size=0.24)
    # bamboo clumps
    bamboo_clump('GardenBamboo1', 12.9, 44.7, 0.03, 'Trees', seed=151, n=11, height=5.8)
    bamboo_clump('GardenBamboo2', 36.8, 44.4, 0.03, 'Trees', seed=152, n=11, height=5.6)
    bamboo_clump('GardenBamboo3', 37.0, 70.8, 0.03, 'Trees', seed=153, n=9, height=5.2)
    bamboo_clump('GardenBamboo4', 12.8, 83.2, 0.03, 'Trees', seed=154, n=10, height=5.4)
    bamboo_clump('GardenBamboo5', 32.8, 80.6, 0.03, 'Trees', seed=155, n=7, height=4.6)
    bamboo_clump('GardenBamboo6', 14.5, 50.0, 0.03, 'Trees', seed=156, n=7, height=4.6)
    # bananas
    banana('GardenBanana1', 19.9, 47.9, 0.03, 'Trees', seed=161, height=2.15)
    banana('GardenBanana2', 27.0, 48.0, 0.03, 'Trees', seed=162, height=2.2)
    banana('GardenBanana3', 34.4, 57.0, 0.03, 'Trees', seed=163, height=2.5)
    banana('GardenBanana4', 13.8, 74.4, 0.03, 'Trees', seed=164, height=2.4)
    # flower shrubs along paths & pond
    rng = random.Random(161)
    shrub_spots = [(20.6, 42.8, 1.2), (26.5, 42.7, 1.2), (19.2, 58.6, 1.5), (30.4, 58.4, 1.4),
                   (17.2, 74.6, 1.6), (32.0, 79.6, 1.6), (25.0, 80.2, 1.5), (34.8, 70.4, 1.4),
                   (22.2, 56.2, 1.2), (27.2, 55.6, 1.2), (16.4, 65.2, 1.4), (35.0, 65.8, 1.4),
                   (25.2, 75.8, 1.5), (29.2, 44.1, 1.3), (18.2, 44.2, 1.3), (34.2, 47.8, 1.4),
                   (14.6, 55.8, 1.3), (19.4, 79.2, 1.5)]
    for si, (sx, sy, sr) in enumerate(shrub_spots):
        centers = []
        for k in range(int(150 * sr)):
            a = rng.random() * 6.28; r = rng.random() ** 0.62 * sr
            z = 0.12 + math.sin(r / sr * 1.45) * sr * 0.58 + rng.uniform(-0.10, 0.16)
            centers.append(Vector((sx + r * math.cos(a), sy + r * math.sin(a), max(0.10, z))))
        scatter_leaves(f'GardenShrub{si}', centers, M['leaf_mid'] if si % 2 else M['leaf_dark'], coll, 0.135, 0.50, 300 + si, 0.55)
        half = [c + Vector((rng.uniform(-0.16, 0.16), rng.uniform(-0.16, 0.16), rng.uniform(0.05, 0.24))) for c in centers[::2]]
        scatter_leaves(f'GardenShrubB{si}', half, M['leaf_light'] if si % 2 else M['leaf_mid'], coll, 0.115, 0.48, 320 + si, 0.55)
        c2 = [c + Vector((rng.uniform(-0.14, 0.14), rng.uniform(-0.14, 0.14), 0.20)) for c in centers[::4]]
        scatter_leaves(f'GardenFlower{si}', c2, M['blossom'] if si % 3 else M['blossom_white'], coll, 0.075, 0.85, 350 + si)
    # fireflies drifting over the pond bank and under the trees
    frng = random.Random(909)
    for k in range(52):
        a = frng.random() * 6.283
        rx = frng.uniform(8.8, 11.4); ry = frng.uniform(6.4, 8.8)
        fx = 25.8 + rx * math.cos(a); fy = 68.2 + ry * math.sin(a)
        fz = frng.uniform(0.35, 2.55)
        if 17.4 < fx < 34.4 and 57.0 < fy < 79.0:
            sphere(f'Firefly{k}', fx, fy, fz, frng.uniform(0.013, 0.026), M['firefly'], coll, 6, 4)
    for k in range(14):
        fx = frng.uniform(18.5, 22.0); fy = frng.uniform(42.0, 45.0); fz = frng.uniform(0.4, 2.2)
        sphere(f'FireflyB{k}', fx, fy, fz, frng.uniform(0.013, 0.024), M['firefly'], coll, 6, 4)
    # garden stone lamps & path lights
    for i, (lx, ly, en) in enumerate(((21.8, 43.2, 16), (25.2, 43.2, 16), (20.0, 60.5, 14), (27.8, 60.7, 14),
                                      (16.8, 61.8, 14), (35.0, 61.8, 14), (14.2, 73.0, 14), (33.4, 79.3, 14),
                                      (23.6, 80.0, 14))):
        stone_lamp(f'GardenLamp{i}', lx, ly, 0.03, coll, height=1.2, light_energy=en)
    # stone table set in bamboo glade
    long_table('GardenStoneTbl', 14.4, 47.2, 0.04, 0.95, 0.95, 0.68, coll, style='desk', mat_top=M['stone_lamp'])
    for k, (dx, dy) in enumerate(((0, 0.8), (0, -0.8), (0.8, 0), (-0.8, 0))):
        drum_stool(f'GardenStoneStool{k}', 14.4 + dx, 47.2 + dy, 0.04, coll, 0.22, 0.42, M['stone_lamp'])
    # fallen petals / leaves patches on ground near blossom trees
    for i, (fx, fy) in enumerate(((30.5, 56.8), (17.8, 56.2), (24.2, 45.8))):
        cs = []
        for k in range(70):
            a = rng.random() * 6.28; r = rng.random() ** 0.5 * 1.9
            cs.append(Vector((fx + r * math.cos(a), fy + r * math.sin(a), 0.092)))
        scatter_leaves(f'FallenPetals{i}', cs, M['blossom_white'] if i % 2 else M['blossom'], coll, 0.075, 0.7, 400 + i)
    # hanging lanterns in trees (two warm accents)
    point_light('GardenAccentWillow', 18.2, 68.0, 2.5, 70, (1.0, 0.6, 0.3), 0.3)
    point_light('GardenPondGlow', 24.8, 64.6, 1.35, 55, (1.0, 0.60, 0.30), 0.35)
    point_light('GardenAccentPav', 31.0, 77.5, 2.3, 58, (1.0, 0.6, 0.3), 0.3)

def build_east_orchard():
    """East service yard between herb shop and garden forecourt: kitchen garden/orchard."""
    coll = 'Garden'
    # soil bed over paved yard
    box('OrchardSoil', 25.6, 10.4, 0.0, 24.8, 18.8, 0.085, M['soil'], 'Ground')
    # central cross path
    path_strip('OrchardPathE', [(17.6, 10.6), (37.6, 10.6)], 1.35, 0.152, M['stone_garden'], coll)
    path_strip('OrchardPathN', [(27.2, 1.6), (27.2, 19.6)], 1.15, 0.130, M['stone_garden'], coll)
    # small orchard grid
    tree_pos = [(21.6, 4.8, 'blossom'), (27.0, 4.6, 'green'), (32.4, 4.8, 'green'), (36.6, 5.2, 'blossom'),
                (21.8, 15.6, 'green'), (30.8, 17.8, 'green')]
    for i, (tx, ty, kind) in enumerate(tree_pos):
        tree_round(f'OrchardTree{i}', tx, ty, 0.08, 'Trees', seed=170 + i, height=4.9 + (i % 3) * 0.35,
                   crown_r=1.95, leaf_count=380, leaf_size=0.155, kind=kind)
    # vegetable beds with rows of greens
    rng = random.Random(181)

    def veg_bed(nm, cx, cy, w, d, seed):
        box(nm + '_border', cx, cy, 0.08, w + 0.16, d + 0.16, 0.16, M['wood_plank'], coll)
        box(nm + '_soil', cx, cy, 0.18, w - 0.10, d - 0.10, 0.09, M['soil'], coll)
        rows = int(w / 0.52)
        for r in range(rows):
            rx = cx - w / 2 + 0.30 + r * (w - 0.60) / max(1, rows - 1)
            centers = []
            for k in range(max(2, int(d / 0.34))):
                ry = cy - d / 2 + 0.24 + k * (d - 0.48) / max(1, int(d / 0.34) - 1)
                centers.append(Vector((rx + rng.uniform(-0.05, 0.05), ry + rng.uniform(-0.04, 0.04), 0.31)))
            scatter_leaves(nm + f'_row{r}', centers, M['leaf_light'] if r % 2 else M['leaf_mid'], coll,
                           0.145, 0.85, seed + r)

    veg_bed('OrchardBed0', 20.4, 17.6, 4.4, 2.3, 190)
    veg_bed('OrchardBed1', 31.5, 13.6, 4.8, 2.4, 200)
    veg_bed('OrchardBed2', 21.0, 12.8, 4.2, 2.1, 210)
    # raised herb / flower box near path
    box('OrchardMiniBed', 33.9, 17.5, 0.08, 2.2, 1.7, 0.18, M['stone'], coll)
    box('OrchardMiniSoil', 33.9, 17.5, 0.24, 1.95, 1.45, 0.08, M['soil'], coll)
    cs = [Vector((33.9 + rng.uniform(-0.8, 0.8), 17.5 + rng.uniform(-0.55, 0.55), 0.40)) for _ in range(46)]
    scatter_leaves('OrchardMiniFlowers', cs, M['blossom_white'], coll, 0.12, 0.8, 221)
    # stone well with timber frame and roof
    wx, wy = 33.6, 9.0
    lathe('OrchardWellRing', wx, wy, [(0.88, 0.08), (0.88, 0.62), (0.74, 0.70), (0.64, 0.66), (0.64, 0.12)],
          M['stone_garden'], coll, 20, True, False, False)
    lathe('OrchardWellWater', wx, wy, [(0.62, 0.50), (0.001, 0.505)], M['water'], coll, 18)
    for sx in (-1, 1):
        box(f'OrchardWellPost{sx}', wx + sx * 0.78, wy, 0.08, 0.12, 0.12, 2.05, M['wood_dark'], coll)
    beam_between('OrchardWellBeam', (wx - 0.86, wy, 2.08), (wx + 0.86, wy, 2.08), 0.12, 0.12, M['wood_dark'], coll)
    cyl('OrchardWellRope', wx, wy, 1.24, 0.025, 0.76, M['bamboo'], coll, 6)
    lathe('OrchardWellBucket', wx, wy, [(0.15, 0.75), (0.18, 1.18), (0.16, 1.23)], M['wood_plank'], coll, 12)
    build_roof_poly('OrchardWellRoof', wx, wy, 1.18, 4, 2.10, 0.62, 0.17, coll)
    # thatched tool shed / open pavilion in NE corner
    sx0, sy0 = 36.5, 15.8
    for px, py in ((sx0 - 1.35, sy0 - 1.0), (sx0 + 1.35, sy0 - 1.0), (sx0 - 1.35, sy0 + 1.0), (sx0 + 1.35, sy0 + 1.0)):
        box('OrchardShedPost', px, py, 0.08, 0.14, 0.14, 2.15, M['wood_dark'], coll)
    box('OrchardShedBack', sx0, sy0 + 1.05, 0.08, 2.75, 0.08, 1.85, M['wood_plank'], coll)
    box('OrchardShedSideL', sx0 - 1.38, sy0, 0.08, 0.08, 2.0, 1.70, M['wood_plank'], coll)
    build_roof_poly('OrchardShedRoof', sx0, sy0, 2.35, 4, 2.24, 0.82, 0.23, coll)
    # hay bales & firewood stack near shed
    for k in range(3):
        lathe(f'OrchardHay{k}', sx0 - 0.9 + k * 0.62, sy0 + 0.15, [(0.29, 0.08), (0.31, 0.42), (0.28, 0.76)], M['bamboo'], coll, 12)
    for k in range(5):
        beam_between(f'OrchardWood{k}', (34.1, sy0 + 0.55, 0.14 + k * 0.11),
                     (35.1, sy0 + 0.55, 0.14 + k * 0.11), 0.09, 0.09, M['bark'], coll)
    # terracotta jars row along wall
    for k in range(4):
        lathe(f'OrchardJarRow{k}', 18.2 + k * 0.62, 19.2, [(0.15, 0.08), (0.22, 0.28), (0.23, 0.54), (0.16, 0.68)], M['ceramic_dark'], coll, 12)
