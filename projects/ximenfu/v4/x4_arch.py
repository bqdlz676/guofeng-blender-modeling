# -*- coding: utf-8 -*-
"""Architecture kit: roofs, walls, latticework, plaques, lanterns."""
import bpy, math, random
from mathutils import Vector
from x4_core import (MATS as M, mesh_obj, box, beam_between, cyl, lathe, tubes_multi, tube,
                     quad_uv, sphere, text_obj, vertical_text, get_coll, STATS)


def boxes_mesh(name, specs, mat, coll, rot_center=None, rot_z=0.0):
    """specs: list of (cx, cy, z0, sx, sy, sz[, rot]). Combined into one mesh."""
    verts = []; faces = []
    for sp in specs:
        cx, cy, z0, sx, sy, sz = sp[:6]
        rot = sp[6] if len(sp) > 6 else 0.0
        hx, hy = sx / 2.0, sy / 2.0
        pts = [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)]
        c, s = math.cos(rot), math.sin(rot)
        b = len(verts)
        for z in (z0, z0 + sz):
            for (x, y) in pts:
                verts.append((cx + x * c - y * s, cy + x * s + y * c, z))
        for f in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
            faces.append(tuple(b + i for i in f))
    return mesh_obj(name, verts, faces, mat, coll, False, None, rot_z)


# ------------------------------------------------------------------ roofs
def _grid_faces(verts, faces, grid):
    ni = len(grid); nj = len(grid[0])
    idx = [[0] * nj for _ in range(ni)]
    for i in range(ni):
        for j in range(nj):
            idx[i][j] = len(verts)
            verts.append(tuple(grid[i][j]))
    for i in range(ni - 1):
        for j in range(nj - 1):
            a, b, c, d = idx[i][j], idx[i + 1][j], idx[i + 1][j + 1], idx[i][j + 1]
            pa, pb, pc = Vector(verts[a]), Vector(verts[b]), Vector(verts[c])
            n = (pb - pa).cross(pc - pa)
            if n.z < 0:
                faces.append((a, d, c, b))
            else:
                faces.append((a, b, c, d))


def build_roof_hip(name, cx, cy, w, d, z_eave, rise, coll, overhang=1.05, ridge_ratio=0.55,
                   lift=0.45, mat=None, rib_mat=None, ridge_mat=None, rib_step=0.30, rib_r=0.058,
                   with_ribs=True):
    mat = mat or M['roof']; rib_mat = rib_mat or M['roof_rib']; ridge_mat = ridge_mat or M['ridge']
    ew = w / 2.0 + overhang
    ed = d / 2.0 + overhang
    ridge = max(w * ridge_ratio / 2.0, 0.6)

    def front(s, u, v):
        half = ew * (1 - v) + ridge * v
        x = cx + u * half
        y = cy + s * (ed * (1 - v) + 0.02 * v)
        z = z_eave + rise * (v ** 1.42) + lift * (abs(u) ** 4) * ((1 - v) ** 2.4)
        return (x, y, z)

    def side(t, u, v):
        halfx = ew * (1 - v) + ridge * v
        x = cx + t * halfx
        y = cy + u * ed * (1 - v)
        z = z_eave + rise * (v ** 1.42) + lift * (abs(u) ** 4) * ((1 - v) ** 2.4)
        return (x, y, z)

    verts = []; faces = []
    nu, nv = 18, 8
    for s in (-1, 1):
        grid = [[front(s, -1 + 2 * i / (nu - 1), j / (nv - 1)) for j in range(nv)] for i in range(nu)]
        _grid_faces(verts, faces, grid)
    for t in (-1, 1):
        grid = [[side(t, -1 + 2 * i / 9, j / (nv - 1)) for j in range(nv)] for i in range(10)]
        _grid_faces(verts, faces, grid)
    mesh_obj(name + '_Surface', verts, faces, mat, coll, True)

    if with_ribs:
        paths = []
        # front / back parallel ribs (fixed world x)
        x = -(ew - 0.14)
        while x <= ew - 0.14:
            vmax = (ew - abs(x)) / max(ew - ridge, 1e-3)
            if vmax > 0.10:
                vmax = min(vmax, 0.975)
                for s in (-1, 1):
                    pts = []
                    for k in range(6):
                        v = vmax * k / 5.0
                        half = ew * (1 - v) + ridge * v
                        u = max(-1.0, min(1.0, x / max(half, 1e-3)))
                        y = cy + s * ed * (1 - v)
                        z = z_eave + rise * (v ** 1.42) + lift * (abs(u) ** 4) * ((1 - v) ** 2.4) + 0.05
                        pts.append((cx + x, y, z))
                    paths.append(pts)
            x += rib_step
        # side ribs (fixed offset along y)
        y0 = -(ed - 0.14)
        while y0 <= ed - 0.14:
            vmax = 1.0 - abs(y0) / ed
            if vmax > 0.10:
                vmax = min(vmax, 0.97)
                for t in (-1, 1):
                    pts = []
                    for k in range(5):
                        v = vmax * k / 4.0
                        u = max(-1.0, min(1.0, y0 / max(ed * (1 - v), 1e-3)))
                        x = cx + t * (ew * (1 - v) + ridge * v)
                        z = z_eave + rise * (v ** 1.42) + lift * (abs(u) ** 4) * ((1 - v) ** 2.4) + 0.05
                        pts.append((x, cy + y0, z))
                    paths.append(pts)
            y0 += rib_step
        tubes_multi(name + '_Ribs', paths, rib_r, rib_mat, coll, 4, True)

    # main ridge beam + upturned ridge ends (鸱吻意象)
    zr = z_eave + rise
    box(name + '_Ridge', cx, cy, zr - 0.02, 2 * ridge + 0.75, 0.36, 0.30, ridge_mat, coll)
    box(name + '_RidgeCap', cx, cy, zr + 0.28, 2 * ridge + 0.91, 0.22, 0.10, ridge_mat, coll)
    paths = []
    for sx in (-1, 1):
        base_x = cx + sx * (ridge + 0.20)
        for dz, dx in ((0.0, 0.0),):
            pass
        paths.append([(base_x, cy, zr + 0.50),
                      (base_x + sx * 0.28, cy, zr + 0.78),
                      (base_x + sx * 0.55, cy, zr + 1.02)])
        paths.append([(base_x - sx * 0.12, cy, zr + 0.44),
                      (base_x + sx * 0.04, cy, zr + 0.70)])
    tubes_multi(name + '_RidgeEnds', paths, [(0.15, 0.06), (0.11, 0.05)], ridge_mat, coll, 6, True)
    sphere(name + '_RidgePearl', cx, cy, zr + 0.46, 0.13, M['gold'], coll, 12, 8)

    # four hip ridges with flying eave tips
    hip_paths = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            pts = [(cx + sx * (ew + 0.42), cy + sy * (ed + 0.42), z_eave + lift + 0.36),
                   (cx + sx * (ew + 0.10), cy + sy * (ed + 0.10), z_eave + lift + 0.14)]
            for k in range(1, 9):
                v = k / 8.0
                x = cx + sx * (ew * (1 - v) + ridge * v)
                y = cy + sy * ed * (1 - v)
                z = z_eave + rise * (v ** 1.42) + lift * ((1 - v) ** 2.4) + 0.07
                pts.append((x, y, z))
            hip_paths.append(pts)
    tubes_multi(name + '_Hips', hip_paths, (0.070, 0.125), ridge_mat, coll, 6, True, True)
    return ridge


def build_roof_poly(name, cx, cy, R, n, z_eave, rise, lift, coll, mat=None, rib_mat=None,
                    ridge_mat=None, start_angle=0.0, rib_step=0.22, rib_r=0.05):
    mat = mat or M['roof']; rib_mat = rib_mat or M['roof_rib']; ridge_mat = ridge_mat or M['ridge']
    angs = [start_angle + 2 * math.pi * k / n for k in range(n + 1)]
    verts = []; faces = []
    nu, nv = 11, 7
    for k in range(n):
        a0, a1 = angs[k], angs[k + 1]
        grid = []
        for i in range(nu):
            u = -1 + 2 * i / (nu - 1)
            th = a0 + (a1 - a0) * (i / (nu - 1))
            col = []
            for j in range(nv):
                v = j / (nv - 1)
                rf = R * (1 - v * 0.955)
                x = cx + rf * math.cos(th)
                y = cy + rf * math.sin(th)
                z = z_eave + rise * (v ** 1.55) + lift * (abs(u) ** 2.8) * ((1 - v) ** 2.3)
                col.append((x, y, z))
            grid.append(col)
        _grid_faces(verts, faces, grid)
    mesh_obj(name + '_Surface', verts, faces, mat, coll, True)

    paths = []
    for k in range(n):
        a0, a1 = angs[k], angs[k + 1]
        nrib = max(2, int(R * 2 * math.pi / n / rib_step))
        for r_i in range(1, nrib):
            u = -1 + 2 * r_i / nrib
            th = a0 + (a1 - a0) * (r_i / nrib)
            pts = []
            for j in range(5):
                v = 0.975 * j / 4.0
                rf = R * (1 - v * 0.955)
                x = cx + rf * math.cos(th)
                y = cy + rf * math.sin(th)
                z = z_eave + rise * (v ** 1.55) + lift * (abs(u) ** 2.8) * ((1 - v) ** 2.3) + 0.045
                pts.append((x, y, z))
            paths.append(pts)
    tubes_multi(name + '_Ribs', paths, rib_r, rib_mat, coll, 4, True)

    hip_paths = []
    for k in range(n):
        a0 = angs[k]
        ca, sa = math.cos(a0), math.sin(a0)
        pts = [(cx + (R + 0.48) * ca, cy + (R + 0.48) * sa, z_eave + lift + 0.42),
               (cx + (R + 0.12) * ca, cy + (R + 0.12) * sa, z_eave + lift + 0.14)]
        for j in range(1, 8):
            v = j / 7.0
            rf = R * (1 - v * 0.955)
            pts.append((cx + rf * ca, cy + rf * sa, z_eave + rise * (v ** 1.55) + lift * ((1 - v) ** 2.3) + 0.06))
        hip_paths.append(pts)
    tubes_multi(name + '_Hips', hip_paths, (0.065, 0.115), ridge_mat, coll, 6, True, True)
    return


def finial(cx, cy, z, coll, scale=1.0):
    prof = [(0.34 * scale, 0.0), (0.30 * scale, 0.10 * scale), (0.20 * scale, 0.18 * scale),
            (0.24 * scale, 0.30 * scale), (0.22 * scale, 0.42 * scale), (0.11 * scale, 0.52 * scale),
            (0.08 * scale, 0.62 * scale), (0.15 * scale, 0.74 * scale), (0.14 * scale, 0.86 * scale),
            (0.05 * scale, 0.96 * scale), (0.015 * scale, 1.20 * scale)]
    prof = [(r, zz + z) for r, zz in prof]
    lathe('Finial', cx, cy, prof, M['gold'], coll, 16, True)


# ------------------------------------------------------------------ walls
DADO_H = 0.92


def wall_piece_x(name, xa, xb, y, za, zb, thick, coll, upper=None, dado=None, plinth=True):
    upper = upper or M['plaster']; dado = dado or M['brick']
    if xb - xa < 0.02 or zb - za < 0.02:
        return
    cx = (xa + xb) / 2.0; sx = xb - xa
    z = za
    if plinth and za < 0.1:
        box(name + '_plinth', cx, y, 0.0, sx + 0.10, thick + 0.16, 0.22, M['stone'], coll)
        z = 0.22
    if za < 0.8 and zb > za + 0.4:
        dh = min(za + (0.90 if za < 0.1 else 0.82), zb)
        box(name + '_dado', cx, y, z, sx, thick, dh - z, dado, coll)
        z = dh
    if zb - z > 0.02:
        box(name + '_upper', cx, y, z, sx, thick, zb - z, upper, coll)


def wall_piece_y(name, x, ya, yb, za, zb, thick, coll, upper=None, dado=None, plinth=True):
    upper = upper or M['plaster']; dado = dado or M['brick']
    if yb - ya < 0.02 or zb - za < 0.02:
        return
    cy = (ya + yb) / 2.0; sy = yb - ya
    z = za
    if plinth and za < 0.1:
        box(name + '_plinth', x, cy, 0.0, thick + 0.16, sy + 0.10, 0.22, M['stone'], coll)
        z = 0.22
    if za < 0.8 and zb > za + 0.4:
        dh = min(za + (0.90 if za < 0.1 else 0.82), zb)
        box(name + '_dado', x, cy, z, thick, sy, dh - z, dado, coll)
        z = dh
    if zb - z > 0.02:
        box(name + '_upper', x, cy, z, thick, sy, zb - z, upper, coll)


def compound_wall_x(name, x0, x1, y, h, thick, coll, z0=0.0, coping=True):
    wall_piece_x(name, x0, x1, y, z0, z0 + h - 0.12, thick, coll, plinth=(z0 < 0.1))
    if coping:
        cx = (x0 + x1) / 2.0; sx = x1 - x0
        box(name + '_coping', cx, y, z0 + h - 0.16, sx + 0.26, thick + 0.40, 0.12, M['ridge'], coll)
        box(name + '_ridge', cx, y, z0 + h - 0.06, sx + 0.30, 0.18, 0.13, M['ridge'], coll)
        ends = []
        for sx_ in (-1, 1):
            ex = cx + sx_ * (sx / 2.0 + 0.22)
            ends.append((ex, y, z0 + h + 0.02, 0.30, 0.22, 0.14, 0.0))
        boxes_mesh(name + '_copingEnds', ends, M['ridge'], coll)


def compound_wall_y(name, x, y0, y1, h, thick, coll, z0=0.0, coping=True):
    wall_piece_y(name, x, y0, y1, z0, z0 + h - 0.12, thick, coll, plinth=(z0 < 0.1))
    if coping:
        cy = (y0 + y1) / 2.0; sy = y1 - y0
        box(name + '_coping', x, cy, z0 + h - 0.16, thick + 0.40, sy + 0.26, 0.12, M['ridge'], coll)
        box(name + '_ridge', x, cy, z0 + h - 0.06, 0.18, sy + 0.30, 0.13, M['ridge'], coll)
        ends = []
        for sy_ in (-1, 1):
            ey = cy + sy_ * (sy / 2.0 + 0.22)
            ends.append((x, ey, z0 + h + 0.02, 0.22, 0.30, 0.14, 0.0))
        boxes_mesh(name + '_copingEnds', ends, M['ridge'], coll)


def wall_with_opening_x(name, x0, x1, y, h, thick, ox0, ox1, oh, coll, upper=None, dado=None):
    wall_piece_x(name + '_L', x0, ox0, y, 0.0, h - 0.12, thick, coll, upper, dado)
    wall_piece_x(name + '_R', ox1, x1, y, 0.0, h - 0.12, thick, coll, upper, dado)
    wall_piece_x(name + '_Top', ox0, ox1, y, oh, h - 0.12, thick, coll, upper, dado, plinth=False)
    cx = (x0 + x1) / 2.0; sx = x1 - x0
    box(name + '_coping', cx, y, h - 0.16, sx + 0.26, thick + 0.40, 0.12, M['ridge'], coll)
    box(name + '_ridge', cx, y, h - 0.06, sx + 0.30, 0.18, 0.13, M['ridge'], coll)


def wall_with_circle_x(name, x0, x1, y, h, thick, hx, hz, R, coll, upper=None, dado=None):
    """Wall in XZ plane with a round moon-gate opening. Thick 0.45."""
    upper = upper or M['plaster']; dado = dado or M['brick']
    # segments outside hole bounding square
    wall_piece_x(name + '_L', x0, hx - R, y, 0, h - 0.12, thick, coll, upper, dado)
    wall_piece_x(name + '_R', hx + R, x1, y, 0, h - 0.12, thick, coll, upper, dado)
    wall_piece_x(name + '_Bot', hx - R, hx + R, y, 0, hz - R, thick, coll, upper, dado)
    wall_piece_x(name + '_Top', hx - R, hx + R, y, hz + R, h - 0.12, thick, coll, upper, dado, plinth=False)
    # ring between circle and its bounding square (front/back faces, split dado/plaster)
    N = 64
    ring_in = []; ring_out = []
    for i in range(N):
        a = 2 * math.pi * i / N
        ca, sa = math.cos(a), math.sin(a)
        px = hx + R * ca; pz = hz + R * sa
        tx = (R / abs(ca)) if abs(ca) > 1e-6 else 1e9
        tz = (R / abs(sa)) if abs(sa) > 1e-6 else 1e9
        t = min(tx, tz)
        qx = hx + R * t * ca; qz = hz + R * t * sa
        ring_in.append((px, pz)); ring_out.append((qx, qz))

    def clip_poly(poly, zcut, keep_above):
        out = []
        n = len(poly)
        def inside(p):
            return p[1] >= zcut if keep_above else p[1] <= zcut
        for i in range(n):
            a = poly[i]; b = poly[(i + 1) % n]
            ia, ib = inside(a), inside(b)
            if ia:
                out.append(a)
            if ia != ib:
                t = (zcut - a[1]) / (b[1] - a[1])
                out.append((a[0] + (b[0] - a[0]) * t, zcut))
        return out

    def ring_face(nm, mat, keep_above, side):
        verts = []; faces = []
        for i in range(N):
            j = (i + 1) % N
            poly = [ring_in[i], ring_out[i], ring_out[j], ring_in[j]]
            clipped = clip_poly(poly, 0.92, keep_above)
            if len(clipped) < 3:
                continue
            yy = y + side * (thick / 2.0 + 0.004)
            b = len(verts)
            for (ax, az) in clipped:
                verts.append((ax, yy, az))
            pa = Vector(verts[b]); pb = Vector(verts[b + 1]); pc = Vector(verts[b + 2])
            n = (pb - pa).cross(pc - pa)
            idx = list(range(b, b + len(clipped)))
            if n.y * side < 0:
                idx.reverse()
            faces.append(tuple(idx))
        if faces:
            mesh_obj(nm, verts, faces, mat, coll)

    for side in (-1, 1):
        ring_face(f'{name}_RingHi{side}', upper, True, side)
        ring_face(f'{name}_RingLo{side}', dado, False, side)
    # inner reveal surface
    verts = []; faces = []
    for side in (-1, 1):
        yy = y + side * (thick / 2.0)
        for i in range(N):
            verts.append((ring_in[i][0], yy, ring_in[i][1]))
    for i in range(N):
        j = (i + 1) % N
        a0 = i; a1 = j; c0 = N + i; c1 = N + j
        pa = Vector(verts[a0]); pb = Vector(verts[a1]); pc = Vector(verts[c0])
        mid = (pa + pb + pc) / 3.0
        inward = Vector((hx - mid.x, 0.0, hz - mid.z))
        n = (pb - pa).cross(pc - pa)
        faces.append((a0, a1, c1, c0) if n.dot(inward) > 0 else (a0, c0, c1, a1))
    mesh_obj(name + '_Reveal', verts, faces, upper, coll)
    # stone rim on both faces
    rim_paths = []
    for side in (-1, 1):
        pts = []
        for i in range(N + 1):
            a = 2 * math.pi * i / N
            pts.append((hx + (R + 0.02) * math.cos(a), y + side * (thick / 2.0 + 0.04), hz + (R + 0.02) * math.sin(a)))
        rim_paths.append(pts)
    tubes_multi(name + '_Rim', rim_paths, 0.10, M['moon_rim'], coll, 6, True)
    # coping
    cx = (x0 + x1) / 2.0; sx = x1 - x0
    box(name + '_coping', cx, y, h - 0.16, sx + 0.26, thick + 0.40, 0.12, M['ridge'], coll)
    box(name + '_ridge', cx, y, h - 0.06, sx + 0.30, 0.18, 0.13, M['ridge'], coll)


# ------------------------------------------------------------------ columns / brackets / steps
def column_unit(name, x, y, z0, h, coll, r=0.19, mat_col=None):
    mat_col = mat_col or M['column']
    box(name + '_plinth', x, y, z0, 0.54, 0.54, 0.14, M['stone'], coll)
    cyl(name + '_drum', x, y, z0 + 0.14, 0.31, 0.16, M['stone_lamp'], coll, 16, 0.28)
    cyl(name + '_shaft', x, y, z0 + 0.30, r, h - 0.30, mat_col, coll, 16, r * 0.88)
    # decorative collar rings
    cyl(name + '_ring1', x, y, z0 + 0.30, r * 1.12, 0.06, M['gold'], coll, 16, r * 1.12, cap=False)
    cyl(name + '_ring2', x, y, z0 + 0.42, r * 1.06, 0.04, M['gold'], coll, 16, r * 1.06, cap=False)


def bracket_band(name, cx, cy, w, d, z, coll, spacing=0.78, sides=('F', 'B', 'L', 'R')):
    """Row of simplified dougong silhouettes + architrave beams under the eave."""
    specs = []
    hw, hd = w / 2.0, d / 2.0
    # architrave beams along each side (slightly outside wall line)
    box(name + '_archF', cx, cy - hd - 0.09, z - 0.30, w + 0.5, 0.16, 0.20, M['wood_dark'], coll)
    box(name + '_archB', cx, cy + hd + 0.09, z - 0.30, w + 0.5, 0.16, 0.20, M['wood_dark'], coll)
    box(name + '_archL', cx - hw - 0.09, cy, z - 0.30, 0.16, d + 0.5, 0.20, M['wood_dark'], coll)
    box(name + '_archR', cx + hw + 0.09, cy, z - 0.30, 0.16, d + 0.5, 0.20, M['wood_dark'], coll)

    def add_bracket(bx, by, bw=0.26, depth=0.44, along_x=True):
        # three stepped tiers + an outward arm
        if along_x:
            specs.extend([
                (bx, by, z - 0.10, bw, bw, 0.14),
                (bx, by, z + 0.04, 0.50, bw, 0.12),
                (bx, by, z + 0.16, 0.72, bw, 0.12),
                (bx, by, z + 0.28, bw, depth, 0.13),
                (bx, by, z + 0.41, 0.36, bw * 1.3, 0.10),
            ])
        else:
            specs.extend([
                (bx, by, z - 0.10, bw, bw, 0.14),
                (bx, by, z + 0.04, bw, 0.50, 0.12),
                (bx, by, z + 0.16, bw, 0.72, 0.12),
                (bx, by, z + 0.28, depth, bw, 0.13),
                (bx, by, z + 0.41, bw * 1.3, 0.36, 0.10),
            ])

    if 'F' in sides:
        n = max(2, int(w / spacing))
        for i in range(n + 1):
            add_bracket(cx - hw + 0.4 + (w - 0.8) * i / n, cy - hd - 0.02, along_x=True)
    if 'B' in sides:
        n = max(2, int(w / spacing))
        for i in range(n + 1):
            add_bracket(cx - hw + 0.4 + (w - 0.8) * i / n, cy + hd + 0.02, along_x=True)
    if 'L' in sides:
        n = max(2, int(d / spacing))
        for i in range(n + 1):
            add_bracket(cx - hw - 0.02, cy - hd + 0.4 + (d - 0.8) * i / n, along_x=False)
    if 'R' in sides:
        n = max(2, int(d / spacing))
        for i in range(n + 1):
            add_bracket(cx + hw + 0.02, cy - hd + 0.4 + (d - 0.8) * i / n, along_x=False)
    boxes_mesh(name + '_Dougong', specs, M['walnut'], coll)


def steps(name, cx, y_front, width, n, total_h, coll, run=0.33, mat=None):
    mat = mat or M['stone']
    for k in range(1, n + 1):
        top = total_h * k / n
        y_south = y_front - run * (n - k + 1)
        y_north = y_front - run * (n - k)
        box(f'{name}_{k}', cx, (y_south + y_north) / 2.0, 0.0, width, run + 0.02, top, mat, coll)
    # cheek stones on both sides
    total_run = run * n
    for sx in (-1, 1):
        cx2 = cx + sx * (width / 2.0 + 0.20)
        beam_between(f'{name}_cheek{sx}', (cx2, y_front + 0.02, total_h + 0.02),
                     (cx2, y_front - total_run - 0.04, 0.12), 0.28, 0.20, M['granite'], coll)


def building_base(name, cx, cy, w, d, top_z, coll, floor_mat=None, steps_width=None, n_steps=None, margin=0.85):
    ox, oy = margin, margin
    box(name + '_platform', cx, cy, 0.0, w + 2 * ox, d + 2 * oy, top_z - 0.10, M['granite'], coll)
    box(name + '_lip', cx, cy, top_z - 0.10, w + 2 * ox + 0.16, d + 2 * oy + 0.16, 0.10, M['stone'], coll)
    if floor_mat:
        box(name + '_floor', cx, cy, top_z - 0.02, w - 0.1, d - 0.1, 0.05, floor_mat, coll)
    sw = steps_width or min(w * 0.55, 5.6)
    n = n_steps or max(2, int(round(top_z / 0.16)))
    steps(name + '_steps', cx, cy - d / 2.0 - oy + 0.04, sw, n, top_z, coll)
    # platform edge trim strips
    box(name + '_trimF', cx, cy - d / 2.0 - oy - 0.03, top_z - 0.24, w + 2 * ox + 0.22, 0.06, 0.12, M['stone'], coll)
    return top_z


# ------------------------------------------------------------------ lattice / doors / windows / plaques
def lattice_panel(name, center_u, plane_c, z0, w, h, coll, axis='x', nv=4, nh=5, mat_wood=None,
                  paper_mat=None, depth=0.075, frame=0.085, inner=0.10, glow=True):
    """A framed lattice window. axis='x': lies in XZ plane at y=plane_c; center_u = x.
       axis='y': lies in YZ plane at x=plane_c; center_u = y."""
    mat_wood = mat_wood or M['walnut']
    paper_mat = paper_mat or (M['paper'] if glow else M['paper_dim'])

    def bar(uc, cc, zc, lu, lc, hz, mat):
        if axis == 'x':
            box(name + '_b', uc, cc, zc, lu, lc, hz, mat, coll)
        else:
            box(name + '_b', cc, uc, zc, lc, lu, hz, mat, coll)

    # paper sheet behind (offset +c so visible from -c side)
    pc = plane_c + 0.028
    bar(center_u, pc, z0 + frame, w - 2 * frame, 0.020, h - 2 * frame, paper_mat)
    # outer frame
    bar(center_u - w / 2.0 + frame / 2, plane_c, z0, frame, depth, h, mat_wood)
    bar(center_u + w / 2.0 - frame / 2, plane_c, z0, frame, depth, h, mat_wood)
    bar(center_u, plane_c, z0, w, depth, frame, mat_wood)
    bar(center_u, plane_c, z0 + h - frame, w, depth, frame, mat_wood)
    # inner decorative border
    iw = w - 2 * frame - 2 * inner; ih = h - 2 * frame - 2 * inner
    if iw > 0.15 and ih > 0.15:
        bx0 = center_u - iw / 2.0
        bar(bx0, plane_c, z0 + frame + inner, 0.035, depth * 0.75, ih, mat_wood)
        bar(bx0 + iw, plane_c, z0 + frame + inner, 0.035, depth * 0.75, ih, mat_wood)
        bar(center_u, plane_c, z0 + frame + inner, iw, depth * 0.75, 0.035, mat_wood)
        bar(center_u, plane_c, z0 + frame + inner + ih, iw, depth * 0.75, 0.035, mat_wood)
        # mullions inside inner rectangle
        zt = z0 + frame + inner; zb = zt + ih
        xl = center_u - iw / 2.0; xr = center_u + iw / 2.0
        for i in range(1, nv):
            uc = center_u - iw / 2.0 + iw * i / nv
            bar(uc, plane_c, zt, 0.032, depth * 0.6, ih, mat_wood)
        for j in range(1, nh):
            zc = zt + ih * j / nh
            bar(center_u, plane_c, zc, iw, depth * 0.6, 0.032, mat_wood)
        # corner squares for 步步锦 flavour
        sq = 0.12
        for xcorner in (xl, xr - sq):
            for zc2 in (zt, zb - sq):
                if (xcorner == xl and iw > 0.5) or True:
                    bar(xcorner + sq / 2, plane_c + 0.015, zc2, sq, depth * 0.5, sq, mat_wood)


def red_door(name, hinge_x, hinge_y, z0, width, height, coll, angle_deg=0.0, swing='in', studs=5, axis='x'):
    """Door leaf hinged at hinge, rotated about vertical. angle 0 = lying along +x from hinge.
       swing='in' means leaf opens toward +y (north)."""
    rot = math.radians(angle_deg)
    # local leaf extends x 0..width, thickness along y
    c, s = math.cos(rot), math.sin(rot)

    def pt(lx, ly):
        return (hinge_x + lx * c - ly * s, hinge_y + lx * s + ly * c)

    def lbox(lx0, lx1, ly0, ly1, lz0, lz1, mat, tag=''):
        p = [pt(lx0, ly0), pt(lx1, ly0), pt(lx1, ly1), pt(lx0, ly1)]
        xs = [q[0] for q in p]; ys = [q[1] for q in p]
        cx = (min(xs) + max(xs)) / 2; cy = (min(ys) + max(ys)) / 2
        # use beam_between for arbitrary orientation
        p0 = (pt(lx0, (ly0 + ly1) / 2)[0], pt(lx0, (ly0 + ly1) / 2)[1], (lz0 + lz1) / 2)
        p1 = (pt(lx1, (ly0 + ly1) / 2)[0], pt(lx1, (ly0 + ly1) / 2)[1], (lz0 + lz1) / 2)
        beam_between(name + tag + '_b', p0, p1, ly1 - ly0, lz1 - lz0, mat, coll)

    th = 0.075
    # leaf slab
    lbox(0, width, -th / 2, th / 2, z0 + 0.12, z0 + height - 0.02, M['red_door'])
    # stiles / rails
    lbox(0, 0.11, -th / 2 - 0.015, th / 2 + 0.015, z0 + 0.10, z0 + height, M['red_lacquer'])
    lbox(width - 0.11, width, -th / 2 - 0.015, th / 2 + 0.015, z0 + 0.10, z0 + height, M['red_lacquer'])
    lbox(0, width, -th / 2 - 0.015, th / 2 + 0.015, z0 + 0.10, z0 + 0.24, M['red_lacquer'])
    lbox(0, width, -th / 2 - 0.015, th / 2 + 0.015, z0 + height - 0.15, z0 + height, M['red_lacquer'])
    lbox(0, width, -th / 2 - 0.015, th / 2 + 0.015, z0 + height * 0.42, z0 + height * 0.42 + 0.09, M['red_lacquer'])
    # brass studs on both faces
    for face in (-1, 1):
        for i in range(studs):
            for j in range(studs):
                lx = width * (0.18 + 0.64 * i / max(studs - 1, 1))
                lz = z0 + height * (0.54 + 0.40 * j / max(studs - 1, 1))
                ly = face * (th / 2 + 0.035)
                px, py = pt(lx, ly)
                sphere(f'{name}_stud_{face}_{i}_{j}', px, py, lz, 0.042, M['gold'], coll, 8, 5, (1, 1, 0.7))
        # ring handle
        lx = width * 0.80; lz = z0 + height * 0.48; ly = face * (th / 2 + 0.05)
        px, py = pt(lx, ly)
        sphere(name + '_backplate', px, py, lz, 0.11, M['brass'], coll, 12, 6, (1, 1, 0.25))
        # ring as torus-like circle of tube
        ring_pts = []
        for k in range(13):
            a = 2 * math.pi * k / 12
            lx2 = lx + 0.095 * math.sin(a)
            qx, qy = pt(lx2, ly + 0.045)
            ring_pts.append((qx, py, lz - 0.095 + 0.095 * math.cos(a)))
        tube(name + '_ring', ring_pts, 0.016, M['brass'], coll, 5)
    # pivot caps
    cyl(name + '_piv1', *pt(0.1, 0), z0 + 0.05, 0.07, 0.11, M['brass'], coll, 10)
    cyl(name + '_piv2', *pt(0.1, 0), z0 + height - 0.12, 0.07, 0.11, M['brass'], coll, 10)


def plaque(name, text, cx, y, z, w, h, coll, size=None, frame=True, face='south', extrude=0.025):
    cy = y
    box(name + '_board', cx, cy, z - h / 2, w, 0.10, h, M['plaque_board'], coll)
    if frame:
        b = 0.075; t = 0.055
        box(name + '_ft', cx, cy - 0.045, z + h / 2 - b, w + 0.06, t, b, M['gold'], coll)
        box(name + '_fb', cx, cy - 0.045, z - h / 2, w + 0.06, t, b, M['gold'], coll)
        box(name + '_fl', cx - w / 2, cy - 0.045, z - h / 2 + b, b, t, h - 2 * b, M['gold'], coll)
        box(name + '_fr', cx + w / 2 - b, cy - 0.045, z - h / 2 + b, b, t, h - 2 * b, M['gold'], coll)
    size = size or h * 0.62
    text_obj(name + '_txt', text, cx, cy - 0.06, z, size, M['gold'], coll, extrude=extrude, face=face, spacing=1.12)


def couplet(name, text, x, y, z_top, size, coll, face='south'):
    n = len(text)
    total = size * 1.14 * n + 0.30
    w = size * 1.28
    if face == 'south':
        box(name + '_board', x, y, z_top - total + size * 0.6, w, 0.055, total, M['black_lacquer'], coll)
        box(name + '_edge', x, y - 0.03, z_top - total + size * 0.6, w + 0.04, 0.02, 0.045, M['gold'], coll)
        box(name + '_edge2', x, y - 0.03, z_top + size * 0.6 - 0.045, w + 0.04, 0.02, 0.045, M['gold'], coll)
        vertical_text(name, text, x, y - 0.05, z_top - size * 0.1, size, M['gold'], coll, face='south')
    elif face == 'west' or face == 'east':
        sign = -1 if face == 'west' else 1
        box(name + '_board', x, y, z_top - total + size * 0.6, 0.055, w, total, M['black_lacquer'], coll)
        vertical_text(name, text, x + sign * 0.05, y, z_top - size * 0.1, size, M['gold'], coll, face=face)


# ------------------------------------------------------------------ lanterns & stone lamps
LIGHTS = []


def lantern(name, x, y, z_top, drop, coll, size=0.34, glow_mat=None, light_energy=32.0,
            light_radius=0.16, tassel_len=0.30, light_coll='Lights', kind='round'):
    glow_mat = glow_mat or M['lantern_red']
    size = size * 0.86
    # hanging rod
    cyl(name + '_rod', x, y, z_top - drop, 0.012, drop, M['ink_dark'], coll, 6)
    zt = z_top - drop
    if kind == 'round':
        # top cap
        cyl(name + '_capT', x, y, zt - 0.06, size * 0.52, 0.09, M['gold'], coll, 12)
        cyl(name + '_capT2', x, y, zt - 0.11, size * 0.34, 0.05, M['ink_dark'], coll, 12)
        # body as scaled sphere
        sphere(name + '_body', x, y, zt - 0.10 - size * 0.62, size, glow_mat, coll, 18, 12, (1.0, 1.0, 0.86))
        # ribs (meridians)
        for k in range(8):
            a = math.pi * k / 8
            pts = []
            for i in range(9):
                ph = math.pi * (0.12 + 0.76 * i / 8)
                rr = size * 1.015
                px = x + rr * math.cos(a) * math.sin(ph)
                py = y + rr * math.sin(a) * math.sin(ph)
                pz = zt - 0.10 - size * 0.62 + rr * 0.86 * math.cos(ph)
                pts.append((px, py, pz))
            tube(f'{name}_rib{k}', pts, 0.010, M['ink_dark'], coll, 4, False)
        zb = zt - 0.10 - size * 1.36
        cyl(name + '_capB', x, y, zb - 0.08, size * 0.34, 0.07, M['gold'], coll, 12)
    else:
        cyl(name + '_capT', x, y, zt - 0.07, size * 0.42, 0.08, M['gold'], coll, 12)
        zt2 = zt - 0.08
        prof = [(size * 0.42, zt2), (size * 0.58, zt2 - size * 0.16), (size * 0.62, zt2 - size * 0.55),
                (size * 0.58, zt2 - size * 0.92), (size * 0.42, zt2 - size * 1.05)]
        lathe(name + '_body', x, y, prof, glow_mat, coll, 6, False, False, True)
        zb = zt2 - size * 1.05
    # tassel
    cyl(name + '_tassel', x, y, zb - 0.08 - tassel_len, 0.035, tassel_len, M['tassel'], coll, 8, 0.06, True, False)
    sphere(name + '_bead', x, y, zb - 0.10, 0.05, M['gold'], coll, 8, 5)
    if light_energy > 0:
        ld = bpy.data.lights.new(name + '_L', 'POINT')
        ld.energy = light_energy * 2.2
        ld.color = (1.0, 0.52, 0.22)
        ld.shadow_soft_size = light_radius
        lo = bpy.data.objects.new(name + '_L', ld)
        get_coll(light_coll).objects.link(lo)
        lo.location = (x, y, zt - 0.10 - size * 0.72)
        LIGHTS.append(lo)


def coll_objects():
    return []


def stone_lamp(name, x, y, z0, coll, height=1.25, light_energy=14.0):
    # pedestal
    box(name + '_b1', x, y, z0, 0.46, 0.46, 0.14, M['stone_lamp'], coll)
    box(name + '_b2', x, y, z0 + 0.14, 0.30, 0.30, 0.14, M['stone_lamp'], coll)
    cyl(name + '_post', x, y, z0 + 0.28, 0.12, height - 0.60, M['stone_lamp'], coll, 8, 0.10)
    # lantern box (hex)
    zb = z0 + height - 0.32
    box(name + '_capb', x, y, zb - 0.04, 0.40, 0.40, 0.06, M['stone_lamp'], coll)
    box(name + '_glow', x, y, zb + 0.02, 0.26, 0.26, 0.22, M['lantern_warm'], coll)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(name + '_post2', x + sx * 0.155, y + sy * 0.155, zb + 0.02, 0.035, 0.035, 0.22, M['stone_lamp'], coll)
    # roof cap
    lathe(name + '_roof', x, y, [(0.34, zb + 0.24), (0.26, zb + 0.32), (0.05, zb + 0.46), (0.0, zb + 0.52)],
          M['stone_lamp'], coll, 4, False, True, True)
    if light_energy > 0:
        ld = bpy.data.lights.new(name + '_L', 'POINT')
        ld.energy = light_energy * 2.2; ld.color = (1.0, 0.55, 0.25); ld.shadow_soft_size = 0.18
        lo = bpy.data.objects.new(name + '_L', ld); get_coll('Lights').objects.link(lo)
        lo.location = (x, y, zb + 0.14)
        LIGHTS.append(lo)


def railing_run(name, p0, p1, z_deck, h, coll, n_posts=None, mat=None, style='wood'):
    """Balustrade along segment p0->p1 (x,y pairs)."""
    mat = mat or M['walnut']
    x0, y0 = p0; x1, y1 = p1
    L = math.hypot(x1 - x0, y1 - y0)
    if n_posts is None:
        n_posts = max(2, int(L / 1.3) + 1)
    ang = math.atan2(y1 - y0, x1 - x0)
    posts = []
    for i in range(n_posts):
        t = i / (n_posts - 1)
        px = x0 + (x1 - x0) * t; py = y0 + (y1 - y0) * t
        posts.append((px, py, z_deck, 0.10, 0.10, h + 0.10, ang))
    boxes_mesh(name + '_posts', posts, mat, coll)
    # top handrail & bottom rail
    zm = z_deck + h
    beam_between(name + '_rail', (x0, y0, zm), (x1, y1, zm), 0.11, 0.09, mat, coll)
    beam_between(name + '_railB', (x0, y0, z_deck + 0.14), (x1, y1, z_deck + 0.14), 0.08, 0.07, mat, coll)
    if style == 'stone':
        # solid panels instead of balusters
        beam_between(name + '_panel', (x0, y0, z_deck + 0.5), (x1, y1, z_deck + 0.5), 0.10, 0.62, M['stone'], coll)
    else:
        # cross balusters
        nb = max(3, int(L / 0.33))
        specs = []
        for i in range(1, nb):
            t = i / nb
            px = x0 + (x1 - x0) * t; py = y0 + (y1 - y0) * t
            specs.append((px, py, z_deck + 0.18, 0.045, 0.045, h - 0.10, ang))
            specs.append((px, py, z_deck + 0.42, 0.14, 0.03, 0.05, ang))
        boxes_mesh(name + '_balusters', specs, mat, coll)