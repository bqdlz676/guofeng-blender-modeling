# -*- coding: utf-8 -*-
"""Trees, bamboo, banana, rocks, lotus, koi, distant hills."""
import bpy, bmesh, math, random
from mathutils import Vector, noise
from x4_core import (MATS as M, mesh_obj, box, cyl, lathe, tubes_multi, tube, sphere, get_coll, STATS)


def _add_quads(verts, faces, quads):
    for q in quads:
        b = len(verts)
        verts.extend([tuple(p) for p in q])
        faces.append((b, b + 1, b + 2, b + 3))


def _leaf_quad(c, u, v, a, b):
    u = u * a; v = v * b
    return [c - u, c + v, c + u, c - v]


def scatter_leaves(name, centers, mat, coll, size=0.24, aspect=0.55, seed=0, scale_var=0.45):
    rng = random.Random(seed)
    verts = []; faces = []
    for c in centers:
        r = size * (1.0 - scale_var + rng.random() * scale_var)
        th = rng.random() * math.pi
        ph = rng.random() * 2 * math.pi
        tilt = rng.random() * 0.9 - 0.45
        u = Vector((math.cos(th) * math.cos(ph), math.cos(th) * math.sin(ph), math.sin(th) + tilt)).normalized()
        ref = Vector((rng.random() - 0.5, rng.random() - 0.5, rng.random() - 0.5))
        v = u.cross(ref)
        if v.length < 1e-4:
            v = Vector((1, 0, 0))
        v.normalize()
        c = Vector(c)
        _add_quads(verts, faces, [_leaf_quad(c, u, v, r, r * aspect)])
    return mesh_obj(name, verts, faces, mat, coll, False)


def _branch_skeleton(name, rng, x, y, z0, height, spread, coll, mat_bark, trunk_r=0.30, lean=(0.0, 0.0),
                     n_main=5, droop=0.0):
    top = Vector((x + lean[0], y + lean[1], z0 + height * 0.52))
    trunk = []
    for i in range(8):
        t = i / 7.0
        px = x + lean[0] * (t ** 1.6) + rng.uniform(-0.08, 0.08)
        py = y + lean[1] * (t ** 1.6) + rng.uniform(-0.08, 0.08)
        pz = z0 + (height * 0.52) * t
        trunk.append((px, py, pz))
    paths = [trunk]
    radii = [(trunk_r, trunk_r * 0.55)]
    # root flares
    for k in range(4):
        a = rng.random() * 2 * math.pi
        paths.append([(x + 0.12 * math.cos(a), y + 0.12 * math.sin(a), z0 + 0.55),
                      (x + 0.42 * math.cos(a), y + 0.42 * math.sin(a), z0 + 0.14),
                      (x + 0.62 * math.cos(a), y + 0.62 * math.sin(a), z0 + 0.02)])
        radii.append((trunk_r * 0.45, trunk_r * 0.16))
    tips = []
    branch_pts = []
    for i in range(n_main):
        ang = 2 * math.pi * i / n_main + rng.uniform(-0.35, 0.35)
        start = Vector(trunk[-2 + (i % 2)])
        reach = spread * rng.uniform(0.62, 1.0)
        rise = height * rng.uniform(0.18, 0.34)
        pts = [tuple(start)]
        for k in range(1, 5):
            t = k / 4.0
            px = start.x + math.cos(ang) * reach * t
            py = start.y + math.sin(ang) * reach * t
            pz = start.z + rise * (t ** 0.85) - droop * (t ** 2) * 1.2 + rng.uniform(-0.10, 0.10)
            pts.append((px, py, pz))
        paths.append(pts)
        radii.append((trunk_r * 0.42, trunk_r * 0.10))
        tips.append(Vector(pts[-1]))
        branch_pts.extend(pts[1:])
        # secondary branches
        for j in range(rng.randint(2, 3)):
            t = rng.uniform(0.35, 0.8)
            idx = min(int(t * 4), 3)
            basep = Vector(pts[idx])
            a2 = ang + rng.uniform(-1.0, 1.0)
            l2 = reach * rng.uniform(0.35, 0.58)
            up2 = rise * rng.uniform(0.15, 0.45)
            sub = [tuple(basep)]
            for k in range(1, 4):
                tt = k / 3.0
                sub.append((basep.x + math.cos(a2) * l2 * tt, basep.y + math.sin(a2) * l2 * tt,
                            basep.z + up2 * tt + rng.uniform(-0.06, 0.06)))
            paths.append(sub)
            radii.append((trunk_r * 0.16, trunk_r * 0.045))
            tips.append(Vector(sub[-1]))
            branch_pts.extend(sub[1:])
    tubes_multi(name + '_Wood', paths, radii, mat_bark, coll, 5, True)
    return tips, branch_pts, trunk


def _crown_centers(rng, tips, branch_pts, cx, cy, cz, rx, ry, rz, count, zmin):
    centers = []
    for i in range(count):
        if tips and rng.random() < 0.55:
            t = rng.choice(tips)
            c = Vector((t.x + rng.gauss(0, 0.75), t.y + rng.gauss(0, 0.75), t.z + rng.gauss(0, 0.55)))
        elif branch_pts and rng.random() < 0.45:
            t = Vector(rng.choice(branch_pts))
            c = Vector((t.x + rng.gauss(0, 0.6), t.y + rng.gauss(0, 0.6), t.z + rng.gauss(0, 0.45)))
        else:
            # point in ellipsoid
            u = rng.random() * 2 - 1; th = rng.random() * 2 * math.pi
            rr = rng.random() ** 0.45
            sq = math.sqrt(max(1 - u * u, 0))
            c = Vector((cx + rx * rr * sq * math.cos(th), cy + ry * rr * sq * math.sin(th), cz + rz * rr * u))
        if c.z >= zmin:
            centers.append(c)
    return centers


def tree_round(name, x, y, z0, coll, seed=1, height=7.5, crown_r=3.2, leaf_count=760, leaf_size=0.24,
               kind='green'):
    rng = random.Random(seed)
    lean = (rng.uniform(-0.5, 0.5), rng.uniform(-0.4, 0.4))
    tips, bpts, trunk = _branch_skeleton(name, rng, x, y, z0, height, crown_r, coll, M['bark'],
                                         trunk_r=0.30 + height * 0.012, lean=lean, n_main=5, droop=0.2)
    cx = x + lean[0]; cy = y + lean[1]; cz = z0 + height * 0.74
    centers = _crown_centers(rng, tips, bpts, cx, cy, cz, crown_r, crown_r, height * 0.30, leaf_count, z0 + height * 0.36)
    if kind == 'blossom':
        # finer, denser blossom clouds: many small petals instead of few chunky cards
        ext = []
        for c in centers:
            c = Vector(c)
            for k in range(4):
                ext.append(c + Vector((rng.uniform(-0.44, 0.44), rng.uniform(-0.44, 0.44), rng.uniform(-0.34, 0.34))))
        third = len(ext) // 3
        scatter_leaves(name + '_BlossomA', ext[:third], M['blossom'], coll, leaf_size * 0.52, 0.74, seed + 1, 0.5)
        scatter_leaves(name + '_BlossomB', ext[third:2 * third], M['blossom_white'], coll, leaf_size * 0.50, 0.72, seed + 2, 0.5)
        scatter_leaves(name + '_BlossomC', ext[2 * third:], M['blossom'], coll, leaf_size * 0.42, 0.68, seed + 4, 0.5)
        scatter_leaves(name + '_Sprout', centers[::5], M['leaf_light'], coll, leaf_size * 0.32, 0.42, seed + 3)
    else:
        ext = []
        for c in centers:
            c = Vector(c)
            for k in range(4):
                ext.append(c + Vector((rng.uniform(-0.52, 0.52), rng.uniform(-0.52, 0.52), rng.uniform(-0.38, 0.38))))
        third = len(ext) // 3
        scatter_leaves(name + '_LeavesA', ext[:third], M['leaf_dark'], coll, leaf_size * 0.62, 0.46, seed + 1, 0.52)
        scatter_leaves(name + '_LeavesB', ext[third:2 * third], M['leaf_mid'], coll, leaf_size * 0.60, 0.46, seed + 2, 0.52)
        scatter_leaves(name + '_LeavesC', ext[2 * third:], M['leaf_light'], coll, leaf_size * 0.52, 0.42, seed + 3, 0.52)


def tree_willow(name, x, y, z0, coll, seed=1, height=8.5, lean=(2.0, 0.3)):
    rng = random.Random(seed)
    tips, bpts, trunk = _branch_skeleton(name, rng, x, y, z0, height, 3.4, coll, M['bark_willow'],
                                         trunk_r=0.34, lean=lean, n_main=6, droop=1.4)
    top = Vector(trunk[-1])
    # hanging strands
    strand_paths = []
    strand_leaf_centers = []
    n_strands = 86
    for i in range(n_strands):
        src = rng.choice(bpts) if rng.random() < 0.55 else tips[rng.randrange(len(tips))]
        if not isinstance(src, Vector):
            src = Vector(src)
        # outward from crown center
        off = Vector((rng.gauss(0, 1.2), rng.gauss(0, 1.2), rng.uniform(-0.3, 0.6)))
        start = Vector((src.x + off.x, src.y + off.y, src.z + off.z))
        start.z = max(start.z, z0 + height * 0.45)
        length = rng.uniform(2.0, 4.2)
        sway = (rng.uniform(-0.5, 0.5), rng.uniform(-0.4, 0.4))
        pts = [start]
        nseg = 7
        for k in range(1, nseg + 1):
            t = k / nseg
            p = Vector((start.x + sway[0] * t + 0.12 * math.sin(t * 6 + i), start.y + sway[1] * t,
                        start.z - length * t))
            if p.z < z0 + 1.0:
                break
            pts.append(p)
        if len(pts) < 3:
            continue
        strand_paths.append(pts)
        # leaves along strand (hanging elongated)
        for k in range(len(pts) - 1):
            for j in range(6):
                t = rng.random()
                c = pts[k].lerp(pts[k + 1], t) + Vector((rng.uniform(-0.16, 0.16), rng.uniform(-0.16, 0.16), 0))
                strand_leaf_centers.append(c)
    tubes_multi(name + '_Strands', strand_paths, 0.016, M['bark_willow'], coll, 3, True)
    # willow leaves: long narrow quads mostly vertical-ish
    verts = []; faces = []
    for c in strand_leaf_centers:
        a = 0.165 * rng.uniform(0.7, 1.2)
        b = 0.042 * rng.uniform(0.8, 1.3)
        th = rng.uniform(0, math.pi)
        u = Vector((math.cos(th) * 0.18, math.sin(th) * 0.18, 1.0)).normalized()
        v = Vector((math.cos(th + 1.57), math.sin(th + 1.57), rng.uniform(-0.3, 0.3))).normalized()
        _add_quads(verts, faces, [_leaf_quad(c, u, v, a, b)])
    mesh_obj(name + '_Leaves', verts, faces, M['leaf_willow'], coll, False)
    # a second lighter layer
    centers2 = [c + Vector((rng.uniform(-0.25, 0.25), rng.uniform(-0.25, 0.25), rng.uniform(-0.35, 0.2))) for c in strand_leaf_centers[::3]]
    scatter_leaves(name + '_LeavesB', centers2, M['leaf_mid'], coll, 0.17, 0.20, seed + 7)


def tree_pine(name, x, y, z0, coll, seed=1, height=7.2, lean=(1.2, 0.2)):
    rng = random.Random(seed)
    top = Vector((x + lean[0], y + lean[1], z0 + height * 0.72))
    trunk = []
    for i in range(8):
        t = i / 7.0
        trunk.append((x + lean[0] * (t ** 1.5) + 0.25 * math.sin(t * 4 + seed), y + lean[1] * t, z0 + height * 0.72 * t))
    paths = [trunk]; radii = [(0.33, 0.12)]
    pads = []
    tiers = 6
    for i in range(tiers):
        t = 0.34 + 0.62 * i / (tiers - 1)
        idx = min(int(t * 7), 7)
        bp = Vector(trunk[idx])
        n_b = 2 if i < 2 else 3
        for j in range(n_b):
            ang = rng.uniform(0, 2 * math.pi)
            L = (2.3 - 1.05 * t) * rng.uniform(0.7, 1.15)
            pts = [tuple(bp)]
            for k in range(1, 5):
                tt = k / 4.0
                pts.append((bp.x + math.cos(ang) * L * tt, bp.y + math.sin(ang) * L * tt,
                            bp.z + 0.26 * tt - 0.12 * tt * tt + rng.uniform(-0.05, 0.05)))
            paths.append(pts)
            radii.append((0.11, 0.035))
            pads.append((Vector(pts[-1]), L * rng.uniform(0.55, 0.75)))
            bpts = Vector(pts[2])
            pads.append((bpts, L * 0.5))
    tubes_multi(name + '_Wood', paths, radii, M['bark_pine'], coll, 5, True)
    # needle pads (flattened ellipsoids of small quads)
    verts = []; faces = []
    for (center, rad) in pads:
        cnt = max(72, int(rad * 98))
        for i in range(cnt):
            u = rng.random() * 2 - 1; th = rng.random() * 2 * math.pi
            rr = rng.random() ** 0.5; sq = math.sqrt(max(1 - u * u, 0))
            c = Vector((center.x + rad * 1.05 * rr * sq * math.cos(th), center.y + rad * 1.05 * rr * sq * math.sin(th),
                        center.z + rad * 0.36 * rr * u + 0.06))
            th2 = rng.random() * math.pi
            uu = Vector((math.cos(th2), math.sin(th2), rng.uniform(-0.3, 0.3))).normalized()
            vv = uu.cross(Vector((0, 0, 1))).normalized()
            a = rng.uniform(0.17, 0.29); b = rng.uniform(0.045, 0.075)
            _add_quads(verts, faces, [_leaf_quad(c, uu, vv, a, b)])
    mesh_obj(name + '_Needles', verts, faces, M['leaf_dark'], coll, False)
    # mid-green crown layer + lighter tips
    centers = []
    for (center, rad) in pads:
        cnt2 = max(22, int(rad * 30))
        for i in range(cnt2):
            a = rng.random() * 6.28; r = rad * rng.uniform(0.05, 0.92)
            centers.append(Vector((center.x + r * math.cos(a), center.y + r * math.sin(a),
                                   center.z + rng.uniform(-0.10, 0.30))))
    scatter_leaves(name + '_Tips', centers, M['leaf_mid'], coll, 0.24, 0.42, seed + 5)
    centers_hi = [c + Vector((rng.uniform(-0.14, 0.14), rng.uniform(-0.14, 0.14), rng.uniform(0.03, 0.14))) for c in centers[::2]]
    scatter_leaves(name + '_TipsHi', centers_hi, M['leaf_light'], coll, 0.19, 0.40, seed + 6)


def bamboo_clump(name, x, y, z0, coll, seed=1, n=9, height=5.5):
    rng = random.Random(seed)
    paths = []; radii = []
    leaf_verts = []; leaf_faces = []
    node_specs = []
    for i in range(n):
        bx = x + rng.uniform(-0.55, 0.55); by = y + rng.uniform(-0.55, 0.55)
        h = height * rng.uniform(0.72, 1.08)
        lean = (rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5))
        pts = []
        for k in range(6):
            t = k / 5.0
            pts.append((bx + lean[0] * t * t, by + lean[1] * t * t, z0 + h * t))
        paths.append(pts); radii.append((0.055, 0.022))
        # node bands
        for k in range(1, 8):
            t = k / 8.0
            px = bx + lean[0] * t * t; py = by + lean[1] * t * t; pz = z0 + h * t
            node_specs.append((px, py, pz - 0.02, 0.062, h * 0.022))
        # branches + leaves from upper nodes
        for k in range(3, 9):
            t = 0.38 + 0.60 * (k - 3) / 5.0
            bp = Vector((bx + lean[0] * t * t, by + lean[1] * t * t, z0 + h * t))
            for j in range(rng.randint(1, 2)):
                ang = rng.random() * 2 * math.pi
                L = rng.uniform(0.55, 1.2)
                tip = bp + Vector((math.cos(ang) * L, math.sin(ang) * L, rng.uniform(0.1, 0.45)))
                paths.append([tuple(bp), tuple(tip)]); radii.append((0.018, 0.008))
                # leaves fan at tip and mid
                for q in range(5):
                    c = bp.lerp(tip, rng.uniform(0.5, 1.1)) + Vector((rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2), rng.uniform(-0.1, 0.15)))
                    th = rng.random() * 6.28
                    uu = Vector((math.cos(th), math.sin(th), rng.uniform(-0.6, 0.25))).normalized()
                    vv = uu.cross(Vector((0, 0, 1))).normalized()
                    a = rng.uniform(0.20, 0.34); b = 0.038
                    _add_quads(leaf_verts, leaf_faces, [_leaf_quad(c, uu, vv, a, b)])
    tubes_multi(name + '_Culms', paths, radii, M['bamboo'], coll, 5, True)
    # node rings: small cylinders
    for idx, (px, py, pz, r, hh) in enumerate(node_specs):
        cyl(f'{name}_n{idx}', px, py, pz, r * 1.25, hh, M['bamboo_node'], coll, 6, r * 1.25, smooth=True, cap=False)
    mesh_obj(name + '_Leaves', leaf_verts, leaf_faces, M['leaf_bamboo'], coll, False)


def banana(name, x, y, z0, coll, seed=1, height=2.5):
    rng = random.Random(seed)
    # stems
    n_stems = 2
    for s_i in range(n_stems):
        bx = x + s_i * 0.55; by = y + rng.uniform(-0.25, 0.25)
        h = height * rng.uniform(0.85, 1.08)
        cyl(f'{name}_stem{s_i}', bx, by, z0, 0.13, h, M['bamboo_node'], coll, 10, 0.09)
        n_leaves = 6
        for i in range(n_leaves):
            ang = 2 * math.pi * i / n_leaves + rng.uniform(-0.35, 0.35)
            L = rng.uniform(1.7, 2.3)
            droop = rng.uniform(0.55, 0.95)
            tilt = rng.uniform(0.25, 0.65)
            verts = []; faces = []
            rows = 9; cols = 3
            for r in range(rows):
                t = r / (rows - 1)
                dist = L * t
                hz = h * 0.97 + L * (tilt * t - droop * t * t * 0.85)
                wid = 0.05 + 0.38 * math.sin(math.pi * min(t * 1.05, 1.0)) ** 0.75
                # direction perpendicular to leaf
                px = bx + math.cos(ang) * dist; py = by + math.sin(ang) * dist
                dx, dy = -math.sin(ang), math.cos(ang)
                for c in range(cols):
                    w = -1 + 2 * c / (cols - 1)
                    fold = -0.10 * (1 - abs(w)) * wid  # slight V fold
                    verts.append((px + dx * wid * w, py + dy * wid * w, z0 + hz + fold))
            for r in range(rows - 1):
                for c in range(cols - 1):
                    a = r * cols + c; b = a + 1; d = a + cols; e = d + 1
                    faces.append((a, b, e, d))
            mesh_obj(f'{name}_leaf{s_i}_{i}', verts, faces, M['leaf_mid'] if i % 2 else M['leaf_dark'], coll, True)
            # midrib
            rib = []
            for r in range(rows):
                t = r / (rows - 1); dist = L * t
                hz = h * 0.97 + L * (tilt * t - droop * t * t * 0.85)
                rib.append((bx + math.cos(ang) * dist, by + math.sin(ang) * dist, z0 + hz + 0.01))
            tube(f'{name}_rib{s_i}_{i}', rib, 0.022, M['bamboo_node'], coll, 4, False)


def icosphere_obj(name, cx, cy, cz, rx, ry, rz, mat, coll, seed=0, subdiv=2, rough=0.35, smooth=True):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1.0)
    rng = random.Random(seed)
    off = Vector((rng.random() * 10, rng.random() * 10, rng.random() * 10))
    for v in bm.verts:
        co = v.co.copy()
        n1 = noise.noise(co * 1.7 + off)
        n2 = noise.noise(co * 3.8 + off * 1.7)
        d = 1.0 + rough * (n1 * 0.75 + n2 * 0.35)
        v.co = Vector((co.x * rx * d, co.y * ry * d, co.z * rz * d))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    get_coll(coll).objects.link(ob)
    ob.location = (cx, cy, cz)
    me.materials.append(mat)
    if 'uv_tile' in mat:
        from x4_core import box_uv
        box_uv(me, float(mat['uv_tile']))
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    STATS['objects'] += 1
    return ob


def rock_pile(name, cx, cy, z0, coll, seed=1, n=11, spread_x=2.6, spread_y=2.0, max_h=2.8, tall=True):
    rng = random.Random(seed)
    rocks = []
    for i in range(n):
        t = i / max(n - 1, 1)
        ang = rng.random() * 2 * math.pi
        # cluster near center-back
        rad = rng.random() ** 0.8
        px = cx + math.cos(ang) * spread_x * rad
        py = cy + math.sin(ang) * spread_y * rad
        if tall and i < max(2, n // 4):
            rx = rng.uniform(0.45, 0.75); ry = rng.uniform(0.45, 0.7); rz = max_h * rng.uniform(0.45, 0.68)
            pz = z0 + rz * 0.9
        elif tall and i < n // 2:
            rx = rng.uniform(0.75, 1.25); ry = rng.uniform(0.6, 1.0); rz = rng.uniform(0.7, 1.25)
            pz = z0 + rz * 0.62
        else:
            rx = rng.uniform(0.55, 1.05); ry = rng.uniform(0.48, 0.85); rz = rng.uniform(0.32, 0.62)
            pz = z0 + rz * 0.55
        rocks.append((px, py, pz, rx, ry, rz, rng.choice([M['rock'], M['rock_dark'], M['rock']])))
    for i, (px, py, pz, rx, ry, rz, mat) in enumerate(rocks):
        icosphere_obj(f'{name}_{i}', px, py, pz, rx, ry, rz, mat, coll, seed=seed * 17 + i, subdiv=2, rough=0.38)
    return rocks


def pond_water(name, cx, cy, rx, ry, z, coll, seg=72, rings=10):
    verts = [(cx, cy, z)]
    faces = []
    for r_i in range(1, rings + 1):
        fr = r_i / rings
        for i in range(seg):
            a = 2 * math.pi * i / seg
            verts.append((cx + rx * fr * math.cos(a), cy + ry * fr * math.sin(a), z))
    for i in range(seg):
        j = (i + 1) % seg
        faces.append((0, 1 + i, 1 + j))
    for r_i in range(1, rings):
        b0 = 1 + (r_i - 1) * seg; b1 = 1 + r_i * seg
        for i in range(seg):
            j = (i + 1) % seg
            faces.append((b0 + i, b1 + i, b1 + j, b0 + j))
    return mesh_obj(name, verts, faces, M['water'], coll, True)


def lotus(name, cx, cy, water_z, coll, seed=1, n_pads=16, n_flowers=5, rx=6.2, ry=4.2):
    rng = random.Random(seed)
    pad_mat = M['leaf_mid']
    for i in range(n_pads):
        ang = rng.random() * 2 * math.pi; rad = rng.random() ** 0.6
        x = cx + math.cos(ang) * rx * rad * 0.8
        y = cy + math.sin(ang) * ry * rad * 0.8
        r = rng.uniform(0.32, 0.62)
        z = water_z + rng.uniform(0.03, 0.10)
        seg = 20
        verts = [(x, y, z + 0.03)]
        faces = []
        for k in range(seg):
            a = 2 * math.pi * k / seg
            # slight scallop
            rr = r * (1 + 0.06 * math.sin(k * 5))
            px = x + rr * math.cos(a); py = y + rr * math.sin(a)
            # cupped rim: lift edge slightly
            verts.append((px, py, z + 0.05 + 0.04 * math.cos(a * 2)))
        for k in range(seg):
            faces.append((0, 1 + k, 1 + (k + 1) % seg))
        mesh_obj(f'{name}_pad{i}', verts, faces, pad_mat, coll, True)
        # stem
        tube(f'{name}_stem{i}', [(x, y, water_z - 0.15), (x + 0.05, y, water_z - 0.02), (x, y, z)], 0.025, M['bamboo'], coll, 4, False)
    # flowers
    petal_mats = [M['blossom'], M['blossom_white']]
    for f_i in range(n_flowers):
        ang = rng.random() * 2 * math.pi; rad = rng.uniform(0.25, 0.85)
        x = cx + math.cos(ang) * rx * rad * 0.7
        y = cy + math.sin(ang) * ry * rad * 0.7
        zb = water_z + rng.uniform(0.32, 0.55)
        tube(f'{name}_fstem{f_i}', [(x, y, water_z - 0.1), (x, y, zb)], 0.025, M['bamboo'], coll, 4, False)
        # petals
        for layer in range(2):
            n_pet = 9 if layer == 0 else 6
            for p_i in range(n_pet):
                a = 2 * math.pi * p_i / n_pet + layer * 0.35
                out = rng.uniform(0.34, 0.48) if layer == 0 else rng.uniform(0.20, 0.30)
                up = rng.uniform(0.28, 0.40) if layer == 0 else rng.uniform(0.34, 0.44)
                verts = []; faces = []
                for rr in range(4):
                    t = rr / 3.0
                    w = 0.15 * math.sin(math.pi * (0.15 + 0.85 * t)) + 0.025
                    dist = out * t
                    hz = up * t
                    cx0 = x + math.cos(a) * dist; cy0 = y + math.sin(a) * dist
                    dx, dy = -math.sin(a), math.cos(a)
                    for cc in range(2):
                        ww = (-1 if cc == 0 else 1) * w
                        verts.append((cx0 + dx * ww, cy0 + dy * ww, zb + hz + 0.04 * (1 - abs(ww) / max(w, 1e-3))))
                for rr in range(3):
                    a0 = rr * 2; b0 = a0 + 1; d0 = a0 + 2; e0 = d0 + 1
                    faces.append((a0, b0, e0, d0))
                mesh_obj(f'{name}_petal{f_i}_{layer}_{p_i}', verts, faces, petal_mats[layer], coll, True)
        sphere(f'{name}_core{f_i}', x, y, zb + 0.12, 0.085, M['gold'], coll, 8, 6, (1, 1, 0.7))


def koi(name, x, y, z, ang, length, mat_body, coll, seed=0):
    rng = random.Random(seed)
    # body scaled sphere
    c = math.cos(ang); s = math.sin(ang)
    ob = sphere(f'{name}_body', 0, 0, 0, 0.10, mat_body, coll, 12, 8, (length * 2.0, 1.0, 0.62))
    ob.rotation_euler = (0, 0, ang)
    ob.location = (x, y, z)
    # tail fin (two petals) at rear
    bx = x - c * length * 1.05; by = y - s * length * 1.05
    px = -s; py = c
    verts = [(bx, by, z), (bx - c * 0.38 + px * 0.20, by - s * 0.38 + py * 0.20, z + 0.02),
             (bx - c * 0.48, by - s * 0.48, z), (bx - c * 0.38 - px * 0.20, by - s * 0.38 - py * 0.20, z + 0.02)]
    mesh_obj(f'{name}_tail', verts, [(0, 1, 2, 3)], mat_body, coll, False)


def hills(name, coll, seed=0):
    rng = random.Random(seed)
    # three arcs of distant mountain silhouettes (north, west, east)
    def ridge(cx, cy, span, width, n_peaks, max_h, rot=0.0, nm='N'):
        nx, ny = 48, 9
        verts = []; faces = []
        peaks = [(rng.uniform(-0.85, 0.85), rng.uniform(0.35, 1.0), rng.uniform(0.07, 0.16)) for _ in range(n_peaks)]
        c, s = math.cos(rot), math.sin(rot)
        for i in range(nx):
            u = -1 + 2 * i / (nx - 1)
            h = 0.0
            for (pu, ph, pw) in peaks:
                d = (u - pu) / pw
                h = max(h, ph * math.exp(-d * d))
            h = max_h * (0.28 + 0.72 * h) * (0.6 + 0.4 * math.cos(u * 1.3))
            for j in range(ny):
                v = j / (ny - 1)  # 0 front base ... 1 back base
                yy = (v - 0.5) * width
                zz = h * (1 - abs(2 * v - 1) ** 1.35)
                lx = u * span / 2.0; ly = yy
                verts.append((cx + lx * c - ly * s, cy + lx * s + ly * c, zz - 1.5))
        for i in range(nx - 1):
            for j in range(ny - 1):
                a = i * ny + j; b = a + ny; cc = b + 1; d = a + 1
                faces.append((a, b, cc, d))
        mesh_obj(name + nm, verts, faces, M['hill'], coll, True)

    ridge(0, 175, 420, 70, 7, 36, 0.0, 'N')
    ridge(-165, 60, 320, 60, 6, 30, math.pi / 2, 'W')
    ridge(165, 70, 320, 60, 6, 32, math.pi / 2, 'E')
    ridge(0, -170, 380, 60, 5, 22, 0.0, 'S')