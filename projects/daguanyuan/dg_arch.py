# -*- coding: utf-8 -*-
"""大观园建筑库：曲面屋顶、歇山/攒尖/茅草、厅堂、亭桥、游廊、月洞墙、灯与室内陈设。"""
import bpy, bmesh, math
from mathutils import Vector
from dg_core import (mesh_obj, box, cyl, lathe, tube, text_obj, inst_obj, get_coll,
                     STATS, rng, FONT_KAI, FONT_SERIF)

PI = math.pi


def _recalc(ob):
    me = ob.data
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free(); me.update()
    return ob


def xf(x, y, cx, cy, rot):
    c, s = math.cos(rot), math.sin(rot)
    return (cx + x * c - y * s, cy + x * s + y * c)


def queti(name, px, py, z_top, ang, mat, coll, side=1, L=0.40, H=0.20, thick=0.065):
    """雀替：柱侧带弧的三角形托木，挤在额枋下与挂落之间增加木构密度。"""
    ux, uy = math.cos(ang) * side, math.sin(ang) * side
    nx, ny = -math.sin(ang), math.cos(ang)
    prof = [(0.0, 0.0), (L, 0.0), (L * 0.46, -H * 0.56), (0.0, -H)]
    verts = []
    for ln in (-thick / 2, thick / 2):
        for (ls, dz) in prof:
            verts.append((px + ux * ls + nx * ln, py + uy * ls + ny * ln, z_top + dz))
    faces = [(0, 1, 2, 3), (7, 6, 5, 4)] + [(i, i + 4, ((i + 1) % 4) + 4, (i + 1) % 4) for i in range(4)]
    ob = mesh_obj(name, verts, faces, mat, coll, smooth=False)
    _recalc(ob)
    return ob


def fret_panel(name, p0, p1, z_top, h, mat, coll, depth=0.06, cells=4, rail=0.045, bar=0.032):
    """额枋下镂空回纹挂落：上下横枋 + 竖棂 + 每格步步锦小框（合并为一个网格）。"""
    x0, y0 = p0; x1, y1 = p1
    L = math.hypot(x1 - x0, y1 - y0)
    if L < 0.22:
        return None
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    nx, ny = -uy, ux
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    verts, faces = [], []
    def addb(cs, cn, cz, ls, ln, lz):
        hx, hy = ls / 2, ln / 2
        base = len(verts)
        for dz in (-lz / 2, lz / 2):
            for (a, b) in [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)]:
                verts.append((mx + ux * (cs + a) + nx * (cn + b), my + uy * (cs + a) + ny * (cn + b), cz + dz))
        for f in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
            faces.append(tuple(base + i for i in f))
    zc = z_top - h / 2
    addb(0, 0, z_top - rail / 2, L, rail, depth)
    addb(0, 0, z_top - h + rail / 2, L, rail, depth)
    cw = L / cells
    for i in range(1, cells):
        addb(-L / 2 + cw * i, 0, zc, bar, depth, h - 2 * rail)
    for i in range(cells):
        c0 = -L / 2 + cw * i + cw / 2
        addb(c0, 0, zc, cw * 0.54, depth * 0.9, bar * 0.85)
        for sgn in (-1, 1):
            addb(c0 + sgn * cw * 0.22, 0, zc, bar, depth * 0.85, h - 2 * rail - 0.07)
            addb(c0 + sgn * cw * 0.11, 0, z_top - h * 0.78, cw * 0.22, depth * 0.85, bar * 0.8)
            addb(c0 + sgn * cw * 0.11, 0, z_top - h * 0.22, cw * 0.22, depth * 0.85, bar * 0.8)
    return mesh_obj(name, verts, faces, mat, coll, smooth=False)


def _shell_from_rows(name, top_rows, thick, mat, coll, recalc=True):
    """由若干排点构造带厚度的实体薄壳（屋顶）。"""
    nt, nu = len(top_rows), len(top_rows[0])
    verts = []
    for row in top_rows:
        verts.extend(row)
    for row in top_rows:
        verts.extend([(x, y, z - thick) for (x, y, z) in row])
    N = nt * nu
    faces = []
    for it in range(nt - 1):
        for iu in range(nu - 1):
            a = it * nu + iu; b = a + 1; c = a + nu + 1; d = a + nu
            faces.append((a, b, c, d))          # 上表面
            faces.append((N + d, N + c, N + b, N + a))  # 下表面
    # 四周封边
    for iu in range(nu - 1):
        faces.append((iu, iu + 1, N + iu + 1, N + iu))
        a = (nt - 1) * nu + iu
        faces.append((a + 1, a, N + a, N + a + 1))
    for it in range(nt - 1):
        a = it * nu; b = a + nu
        faces.append((b, a, N + a, N + b))
        a2 = it * nu + nu - 1; b2 = a2 + nu
        faces.append((a2, b2, N + b2, N + a2))
    ob = mesh_obj(name, verts, faces, mat, coll, smooth=True)
    if recalc:
        _recalc(ob)
    return ob


def hip_roof(name, cx, cy, z_eave, ridge_len, half_depth, H, mat_roof, mat_ridge, coll,
             rot=0.0, hip=True, upturn=0.62, thick=0.15, ridge_r=0.14, horn=0.55, hip_w=None, mat_rib=None):
    """歇山/悬山曲面屋顶：凹曲屋面 + 翘角 + 正脊/垂脊 + 鸱吻。"""
    rl = ridge_len / 2.0
    el = rl + (hip_w if hip_w is not None else 0.64 * half_depth) if hip else rl + 0.75
    nt, nu = 8, 16
    apex = z_eave + H

    def mk_rows(sign):
        rows = []
        for it in range(nt):
            t = it / (nt - 1)
            hl = rl + (el - rl) * (t ** 0.82) if hip else el
            row = []
            for iu in range(nu):
                u = -1 + 2 * iu / (nu - 1)
                x = u * hl * (1 + 0.035 * (abs(u) ** 4) * (t ** 4))
                z = z_eave + H * (1 - t ** 0.88) + upturn * (abs(u) ** 5) * (t ** 5)
                y = sign * t * half_depth
                wx, wy = xf(x, y, cx, cy, rot)
                row.append((wx, wy, z))
            rows.append(row)
        return rows

    _shell_from_rows(name + '_roofF', mk_rows(-1), thick, mat_roof, coll)
    _shell_from_rows(name + '_roofB', mk_rows(1), thick, mat_roof, coll)
    # 瓦垄：筒瓦垄由正脊放射到檐口（21 垄/坡，略亮瓦垄材质让远景读出瓦行节奏）
    mrib = mat_rib or mat_roof
    for sign in (-1, 1):
        for ir in range(21):
            u = -0.88 + 1.76 * ir / 20.0
            pts = []
            for k in range(7):
                t = 0.03 + 0.96 * k / 6.0
                hl = rl + (el - rl) * (t ** 0.82) if hip else el
                x = u * hl * (1 + 0.035 * (abs(u) ** 4) * (t ** 4))
                z = z_eave + H * (1 - t ** 0.88) + upturn * (abs(u) ** 5) * (t ** 5) + 0.05
                y = sign * (t * half_depth + 0.022)
                wx, wy = xf(x, y, cx, cy, rot)
                pts.append((wx, wy, z))
            tube(f'{name}_rib{sign}_{ir}', pts, 0.058, mrib, coll, seg=5)
            # 瓦当端头
            t_e = 0.032
            hl_e = rl + (el - rl) * (t_e ** 0.82) if hip else el
            xe = u * hl_e * (1 + 0.035 * (abs(u) ** 4) * (t_e ** 4))
            ye = sign * (t_e * half_depth + 0.022)
            wx, wy = xf(xe, ye, cx, cy, rot)
            ox, oy = xf(0, sign * 0.07, cx, cy, rot)
            odx, ody = ox - cx, oy - cy
            ze = z_eave + H * (1 - t_e ** 0.88) + upturn * (abs(u) ** 5) * (t_e ** 5) + 0.10
            tube(f'{name}_wadang{sign}_{ir}', [(wx, wy, ze), (wx + odx, wy + ody, ze - 0.015)], 0.068, mat_ridge, coll, seg=8, caps=True)
    # 檐口瓦口/封檐板 + 檐下椽子排（前后檐）
    for sign in (-1, 1):
        fx, fy = xf(0, sign * (half_depth + 0.02), cx, cy, rot)
        box(f'{name}_eaveband{sign}', fx, fy, z_eave - 0.10, 2.0 * el * 0.99, 0.085, 0.15, mat_ridge, coll, rot=rot)
        nr = max(7, int(2.0 * el / 0.52))
        for ir in range(nr):
            u = -1.0 + 2.0 * (ir + 0.5) / nr
            x = u * el * 0.92
            t_in = max(0.05, (half_depth - 0.46) / half_depth)
            zin = z_eave + H * (1.0 - t_in ** 0.88) - thick - 0.02
            p0 = xf(x, sign * (half_depth - 0.46), cx, cy, rot)
            p1 = xf(x, sign * (half_depth + 0.08), cx, cy, rot)
            tube(f'{name}_rafter{sign}_{ir}', [(p0[0], p0[1], zin), (p1[0], p1[1], z_eave - 0.15)], 0.034, mat_ridge, coll, seg=4)
    # 正脊
    p0 = xf(-rl - 0.22, 0, cx, cy, rot); p1 = xf(rl + 0.22, 0, cx, cy, rot)
    tube(name + '_ridge', [(p0[0], p0[1], apex + 0.10), (p1[0], p1[1], apex + 0.10)], ridge_r, mat_ridge, coll, seg=8)
    # 鸱吻（脊端向内上卷）
    for sgn in (-1, 1):
        pts = []
        for k in range(5):
            u = k / 4.0
            x = sgn * (rl + 0.2 - 0.55 * u * sgn * 0)
            pts.append(None)
        pts = []
        base_x = sgn * (rl + 0.18)
        for k in range(5):
            u = k / 4.0
            x = base_x - sgn * 0.34 * u * u
            z = apex + 0.14 + 0.76 * u + 0.12 * u * u
            wx, wy = xf(x, 0.0, cx, cy, rot)
            pts.append((wx, wy, z))
        tube(name + f'_chiwen{sgn}', pts, [ridge_r * 1.05, ridge_r * 0.95, ridge_r * 0.8, ridge_r * 0.62, 0.03], mat_ridge, coll, seg=6)
    # 垂脊/戗脊 + 翘角
    if hip:
        for sx in (-1, 1):
            for sy in (-1, 1):
                pts = []
                tt = [i / 8.0 for i in range(1, 10)]
                for t in tt:
                    tc = min(t, 1.0)
                    hl = rl + (el - rl) * (tc ** 0.82)
                    x = sx * hl * (1 + 0.035 * (tc ** 4))
                    z = z_eave + H * (1 - tc ** 0.88) + upturn * (tc ** 5) + 0.075
                    y = sy * tc * half_depth
                    wx, wy = xf(x, y, cx, cy, rot)
                    pts.append((wx, wy, z))
                # 翘角上挑
                ex, ey, ez = pts[-1]
                tipx, tipy = xf(sx * el * 1.06, sy * (half_depth + 0.35), cx, cy, rot)
                pts.append((tipx, tipy, ez + 0.46))
                pts.append((tipx + 0 + (tipx - ex) * 0.25, tipy + (tipy - ey) * 0.25, ez + 0.78))
                tube(name + f'_hip{sx}_{sy}', pts, [0.10] * (len(pts) - 2) + [0.065, 0.022], mat_ridge, coll, seg=6)
    return apex


def pavilion_roof(name, cx, cy, z_eave, R, sides, H, mat_roof, mat_ridge, coll, rot=0.0,
                  upturn=0.62, thick=0.13, finial=True, mat_rib=None):
    """攒尖顶：多边形放射曲面 + 宝顶 + 角脊上翘。"""
    apex = z_eave + H
    corners = []
    for k in range(sides):
        a = rot + (k + 0.5) * 2 * PI / sides
        corners.append((R * math.cos(a), R * math.sin(a)))
    nt, nu = 9, 10
    mrib = mat_rib or mat_roof
    for k in range(sides):
        v0 = Vector(corners[k]); v1 = Vector(corners[(k + 1) % sides])
        rows = []
        for it in range(nt):
            t = it / (nt - 1)
            row = []
            for iu in range(nu):
                u = -1 + 2 * iu / (nu - 1)
                p = v0.lerp(v1, (u + 1) / 2.0) * (t * (1 + 0.03 * abs(u) ** 4 * t ** 4))
                z = z_eave + H * (1 - t ** 0.90) + upturn * (abs(u) ** 4) * (t ** 5)
                wx, wy = xf(p.x, p.y, cx, cy, 0.0)
                row.append((wx, wy, z))
            rows.append(row)
        _shell_from_rows(f'{name}_side{k}', rows, thick, mat_roof, coll)
        # 瓦垄（每面 11 垄，略亮瓦垄材质 + 更大半径，远景可读）
        for ir in range(11):
            uu = -0.80 + 1.60 * ir / 10.0
            pts = []
            for kk in range(8):
                t = 0.06 + 0.91 * kk / 7.0
                p = v0.lerp(v1, (uu + 1) / 2.0) * (t * (1 + 0.03 * abs(uu) ** 4 * t ** 4)) * 1.012
                z = z_eave + H * (1 - t ** 0.90) + upturn * (abs(uu) ** 4) * (t ** 5) + 0.042
                wx, wy = xf(p.x, p.y, cx, cy, 0.0)
                pts.append((wx, wy, z))
            tube(f'{name}_rib{k}_{ir}', pts, 0.056, mrib, coll, seg=5)
            # 瓦当：每垄檐口端头短圆筒
            p_e = v0.lerp(v1, (uu + 1) / 2.0) * 1.022
            wx, wy = xf(p_e.x, p_e.y, cx, cy, 0.0)
            bn = (v0.normalized() + v1.normalized())
            if bn.length < 1e-4:
                bn = v0.normalized()
            bn.normalize()
            bnwx, bnwy = xf(bn.x, bn.y, cx, cy, 0.0)
            bdx, bdy = bnwx - cx, bnwy - cy
            z_e_pt = z_eave + upturn * (abs(uu) ** 4) * 0.03 ** 5 + 0.052
            tube(f'{name}_wadang{k}_{ir}', [(wx - bdx * 0.02, wy - bdy * 0.02, z_e_pt), (wx + bdx * 0.045, wy + bdy * 0.045, z_e_pt)], 0.064, mat_ridge, coll, seg=8, caps=True)
        # 檐口嵌边（瓦口）与檐下椽子
        ep = []
        for iu in range(9):
            u = -1 + 2 * iu / 8.0
            p = v0.lerp(v1, (u + 1) / 2.0) * (1.0 + 0.03 * abs(u) ** 4)
            ep.append((p.x + cx, p.y + cy, z_eave + upturn * (abs(u) ** 4) - 0.045))
        tube(f'{name}_eave{k}', ep, 0.052, mat_ridge, coll, seg=5)
        for ir in range(9):
            uu = -0.82 + 1.64 * ir / 8.0
            pin = v0.lerp(v1, (uu + 1) / 2.0) * (0.83 * (1 + 0.03 * abs(uu) ** 4 * 0.83 ** 4))
            zin = z_eave + H * (1 - 0.83 ** 0.90) + upturn * (abs(uu) ** 4) * (0.83 ** 5) - thick - 0.015
            pout = v0.lerp(v1, (uu + 1) / 2.0) * (1.0 + 0.03 * abs(uu) ** 4)
            zout = z_eave + upturn * (abs(uu) ** 4) - 0.17
            tube(f'{name}_rafter{k}_{ir}', [(pin.x + cx, pin.y + cy, zin), (pout.x + cx, pout.y + cy, zout)], 0.028, mat_ridge, coll, seg=4)
    # 角脊 + 翘角
    for k, (px, py) in enumerate(corners):
        pts = []
        for i in range(1, 9):
            t = i / 8.0
            z = z_eave + H * (1 - t ** 0.90) + upturn * (t ** 5) + 0.07
            wx, wy = xf(px * t * 1.03, py * t * 1.03, cx, cy, 0.0)
            pts.append((wx, wy, z))
        ex, ey, ez = pts[-1]
        wx, wy = xf(px * 1.075, py * 1.075, cx, cy, 0.0)
        pts.append((wx, wy, ez + 0.34)); pts.append((wx + (wx - ex) * 0.2, wy + (wy - ey) * 0.2, ez + 0.60))
        tube(f'{name}_hip{k}', pts, [0.085] * (len(pts) - 2) + [0.05, 0.02], mat_ridge, coll, seg=6)
    if finial:
        prof = [(0.0, apex + 0.98), (0.10, apex + 0.90), (0.23, apex + 0.78), (0.16, apex + 0.68),
                (0.26, apex + 0.56), (0.20, apex + 0.44), (0.30, apex + 0.30), (0.30, apex + 0.16), (0.14, apex + 0.06), (0.18, apex)]
        lathe(name + '_finial', cx, cy, prof, mat_ridge, coll, seg=18, smooth=True)
    return apex


def skirt_roof(name, cx, cy, z_inner, wi, di, wo, do, H, mat_roof, mat_ridge, coll, rot=0.0,
               upturn=0.55, thick=0.14):
    """重檐下层的腰檐（回字形坡面）。wi/di/wo/do 为半宽半深。"""
    nt, nu = 5, 12
    for k in range(4):
        # 每条边：内端点与外端点；k=0 南(-y), 1 东(+x), 2 北(+y), 3 西(-x)
        if k == 0:
            i0, i1 = (-wi, -di), (wi, -di); o0, o1 = (-wo, -do), (wo, -do); nrm = Vector((0, -1))
        elif k == 1:
            i0, i1 = (wi, -di), (wi, di); o0, o1 = (wo, -do), (wo, do); nrm = Vector((1, 0))
        elif k == 2:
            i0, i1 = (wi, di), (-wi, di); o0, o1 = (wo, do), (-wo, do); nrm = Vector((0, 1))
        else:
            i0, i1 = (-wi, di), (-wi, -di); o0, o1 = (-wo, do), (-wo, -do); nrm = Vector((-1, 0))
        rows = []
        for it in range(nt):
            t = it / (nt - 1)
            row = []
            for iu in range(nu):
                u = -1 + 2 * iu / (nu - 1)
                ix = i0[0] + (i1[0] - i0[0]) * (u + 1) / 2; iy = i0[1] + (i1[1] - i0[1]) * (u + 1) / 2
                ox = o0[0] + (o1[0] - o0[0]) * (u + 1) / 2; oy = o0[1] + (o1[1] - o0[1]) * (u + 1) / 2
                x = ix + (ox - ix) * t; y = iy + (oy - iy) * t
                z = z_inner - H * (t ** 0.9) + upturn * (abs(u) ** 4) * (t ** 5)
                wx, wy = xf(x, y, cx, cy, rot)
                row.append((wx, wy, z))
            rows.append(row)
        _shell_from_rows(f'{name}_skirt{k}', rows, thick, mat_roof, coll)
    # 四条角脊
    for sx in (-1, 1):
        for sy in (-1, 1):
            ix, iy = sx * wi, sy * di; ox, oy = sx * wo, sy * do
            pts = []
            for i in range(1, 6):
                t = i / 5.0
                x = ix + (ox - ix) * t; y = iy + (oy - iy) * t
                z = z_inner - H * (t ** 0.9) + upturn * (t ** 5) + 0.06
                wx, wy = xf(x, y, cx, cy, rot)
                pts.append((wx, wy, z))
            ex, ey, ez = pts[-1]
            wx, wy = xf(sx * (wo + 0.25), sy * (do + 0.25), cx, cy, rot)
            pts.append((wx, wy, ez + 0.30)); pts.append((wx + (wx - ex) * 0.2, wy + (wy - ey) * 0.2, ez + 0.52))
            tube(f'{name}_skirt_hip{sx}_{sy}', pts, 0.075, mat_ridge, coll, seg=6)


def gable_strip_roof(name, p0, p1, z_eave, width, H, mat_roof, mat_ridge, mat_gable, coll,
                     upturn=0.22, thick=0.11, overhang=0.55):
    """两柱点之间的悬山/茅草廊顶（沿 p0->p1 方向为屋脊）。"""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    if L < 0.01:
        return
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    hw = width / 2.0
    nt_u, nt_t = 7, 5
    for sign in (-1, 1):
        rows = []
        for it in range(nt_t):
            t = it / (nt_t - 1)
            row = []
            for iu in range(nt_u):
                u = iu / (nt_u - 1)
                x = -overhang + (L + 2 * overhang) * u
                y = sign * t * (hw + 0.25)
                z = z_eave + H * (1 - t ** 0.92) + upturn * (t ** 5)
                wx = p0[0] + ux * x + nx * y; wy = p0[1] + uy * x + ny * y
                row.append((wx, wy, z))
            rows.append(row)
        _shell_from_rows(f'{name}_r{sign}', rows, thick, mat_roof, coll)
    ridge = [(p0[0] - ux * 0.1, p0[1] - uy * 0.1, z_eave + H + 0.07), (p1[0] + ux * 0.1, p1[1] + uy * 0.1, z_eave + H + 0.07)]
    tube(name + '_ridge', ridge, 0.085, mat_ridge, coll, seg=6)


def bars_block(verts, faces, cx, cy, z0, sx, sy, sz, rot=0.0):
    """向现有 verts/faces 追加一个长方体（减少对象数量）。"""
    hx, hy = sx / 2, sy / 2
    pts = [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)]
    c, s = math.cos(rot), math.sin(rot)
    base = len(verts)
    for z in (0, sz):
        for x, y in pts:
            verts.append((cx + x * c - y * s, cy + x * s + y * c, z0 + z))
    fs = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    faces.extend([tuple(base + i for i in f) for f in fs])


def lattice_window(name, cx, cy, z0, w, h, mat_bar, mat_paper, coll, rot=0.0, cols=6, rows=4,
                   pattern='grid', lit=True, frame=0.09, depth=0.07):
    """格扇窗：发光纸面 + 木框 + 棂条（合并为一个网格）。"""
    # 纸面（朝向 -y）
    box(name + '_paper', cx, cy, z0, w, 0.04, h, mat_paper, coll, rot=rot)
    verts, faces = [], []
    c, s = math.cos(rot), math.sin(rot)
    def P(lx, lz, ly=0.0):
        return (cx + lx * c - ly * s, cy + lx * s + ly * c, z0 + lz)
    # 外框
    for (lx, ly, sx, sy, sz) in [
        (-w / 2, -0.055, frame, 0.12, h), (w / 2 - frame, -0.055, frame, 0.12, h),
        (0, -0.055, w, 0.12, frame), (0, -0.055, w, 0.12, frame),
    ]:
        pass
    # 用 bars_block 画框（需要在世界坐标里绕 rot；逐块套局部旋转）
    def add_bar(lx, ly, lz, sx, sy, sz):
        # 局部块中心 (lx,ly)，尺寸 sx(切向)x sy(法向) —— 转到世界
        wx, wy = cx + lx * c - ly * s, cy + lx * s + ly * c
        bars_block(verts, faces, wx, wy, z0 + lz, sx, sy if abs(rot) < 1e-6 else sy, sz, rot=rot)
        # 注意：bars_block 的 sx 沿世界 x；旋转时交换尺寸近似即可，窗宽小影响小
    # 让 bars_block 基于局部坐标系更稳：直接构造局部点再旋转
    verts.clear(); faces.clear()
    def add_local_box(lx, lz, sx, sy, sz):
        hx, hy = sx / 2, sy / 2
        pts = [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)]
        base = len(verts)
        for zz in (lz, lz + sz):
            for (x, y) in pts:
                wx = cx + (lx + x) * c - (ly0 + y) * s; wy = cy + (lx + x) * s + (ly0 + y) * c
                verts.append((wx, wy, z0 + zz))
        fs = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        faces.extend([tuple(base + i for i in f) for f in fs])
    ly0 = -0.07
    add_local_box(-w / 2, 0, frame, 0.12, h); add_local_box(w / 2 - frame, 0, frame, 0.12, h)
    add_local_box(0, 0, w, 0.12, frame); add_local_box(0, h - frame, w, 0.12, frame)
    # 棂条
    bw = 0.035
    for i in range(1, cols):
        lx = -w / 2 + w * i / cols
        add_local_box(lx - bw / 2, frame, bw, 0.10, h - 2 * frame)
    for j in range(1, rows):
        lz = frame + (h - 2 * frame) * j / rows
        add_local_box(0, lz - bw / 2, w - 2 * frame, 0.10, bw)
    if pattern == 'ice':
        # 冰裂纹：再加两组对角棂
        for k in range(3):
            lx = -w / 3 + 2 * w / 3 * k / 2
            add_local_box(lx, frame + (h - 2 * frame) * 0.35, bw, 0.09, (h - 2 * frame) * 0.55)
    ob = mesh_obj(name + '_lattice', verts, faces, mat_bar, coll)
    return ob


def lantern(name, cx, cy, z_top, scale, mat_lantern, coll, mat_cap=None, tassel=True):
    s = scale
    # 挂绳 + 上下盖 + 灯身（鼓形旋转体）+ 流苏
    tube(name + '_cord', [(cx, cy, z_top + 0.55 * s), (cx, cy, z_top + 0.1 * s)], 0.018, mat_cap, coll, seg=4)
    lathe(name + '_body', cx, cy, [(0.02, -0.42 * s), (0.26 * s, -0.36 * s), (0.34 * s, -0.15 * s), (0.34 * s, 0.02 * s),
                                   (0.26 * s, 0.16 * s), (0.06 * s, 0.22 * s)], mat_lantern, coll, seg=12, smooth=True)
    cyl(name + '_capT', cx, cy, z_top + 0.02 * s, 0.17 * s, 0.07 * s, mat_cap, coll, seg=10)
    cyl(name + '_capB', cx, cy, z_top - 0.50 * s, 0.15 * s, 0.06 * s, mat_cap, coll, seg=10)
    if tassel:
        cyl(name + '_tassel', cx, cy, z_top - 0.92 * s, 0.035 * s, 0.40 * s, mat_lantern, coll, seg=5, r_top=0.015 * s)


def point_light(name, cx, cy, cz, energy, color, radius=0.35, coll=None, kind='POINT'):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy; ld.color = color
    if kind == 'POINT':
        ld.shadow_soft_size = radius
    ob = bpy.data.objects.new(name, ld); (coll or bpy.context.scene.collection).objects.link(ob)
    ob.location = (cx, cy, cz)
    return ob


def plaque(name, text, cx, cy, z, w, h, mat_board, mat_gold, coll, rot=0.0):
    # 匾额与题字用微发光鎏金材质：暮色逆光里仍可读，不与金属门钉/灯笼帽共用导体材质
    mat_trim = bpy.data.materials.get('plaque_gold') or mat_gold
    box(name + '_board', cx, cy, z - h / 2, w, 0.12, h, mat_board, coll, rot=rot)
    # 金边
    for dz, hh in ((z - h / 2, 0.04), (z + h / 2 - 0.04, 0.04)):
        box(name + '_gold' + str(dz), cx, cy - 0.005, dz, w + 0.05, 0.13, hh, mat_trim, coll, rot=rot)
    for sx in (-1, 1):
        wx, wy = xf(sx * (w / 2), -0.005, cx, cy, rot)
        box(name + '_goldV' + str(sx), wx, wy, z - h / 2, 0.045, 0.13, h, mat_trim, coll, rot=rot)
    # 题字必须在匾心而不是垂到框外：align_y=CENTER 时直接放在匾心 z；
    # 字号按匾高 0.62、匾宽 0.80/字数 双约束，避免三字挤满或溢出（第五轮修复）
    size = min(h * 0.62, w * 0.80 / max(len(text), 1))
    wx, wy = xf(0, -0.095, cx, cy, rot)
    import os as _os
    _f = '/usr/share/fonts/truetype/arphic/ukai.ttc'
    _font = _f if _os.path.exists(_f) else FONT_SERIF
    text_obj(name + '_txt', text, wx, wy, z, size, mat_trim, coll, extrude=0.020, face='south', rot_z=rot, font=_font, spacing=1.04)


def _window_auto(name, cx, cy, z0, w, h, mat_bar, mat_paper, coll, rot=0.0, lit=True, pattern='grid'):
    lattice_window(name, cx, cy, z0, w, h, mat_bar, mat_paper, coll, rot=rot, cols=max(3, int(w / 0.48)), rows=max(2, int(h / 0.55)), pattern=pattern)


def stone_lamp(name, cx, cy, z0, s, mat_stone, mat_glow, coll, light_energy=0):
    cyl(name + '_base1', cx, cy, z0, 0.36 * s, 0.16 * s, mat_stone, coll, seg=6)
    cyl(name + '_stem', cx, cy, z0 + 0.16 * s, 0.14 * s, 0.85 * s, mat_stone, coll, seg=6)
    box(name + '_box', cx, cy, z0 + 1.0 * s, 0.48 * s, 0.48 * s, 0.46 * s, mat_stone, coll)
    box(name + '_light', cx, cy, z0 + 1.08 * s, 0.52 * s, 0.30 * s, 0.26 * s, mat_glow, coll)
    cyl(name + '_cap', cx, cy, z0 + 1.46 * s, 0.42 * s, 0.16 * s, mat_stone, coll, seg=4, r_top=0.04 * s, rot=PI / 4)
    tube(name + '_top', [(cx, cy, z0 + 1.6 * s), (cx, cy, z0 + 1.85 * s)], 0.035 * s, mat_stone, coll, seg=5)
    if light_energy > 0:
        point_light('L_' + name, cx, cy, z0 + 1.75 * s, light_energy, (1.0, 0.55, 0.24), 0.25, coll)


def stone_railing(name, p0, p1, z, mat, coll, height=0.95, interval=1.6, gap_start=0.0, gap_end=0.0):
    """两点间石栏杆/木栏：望柱 + 上下横枋 + 中花板。"""
    x0, y0 = p0; x1, y1 = p1
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    if L < 0.05:
        return
    ux, uy = dx / L, dy / L
    ang = math.atan2(dy, dx)
    n = max(1, int(round(L / interval)))
    for i in range(n + 1):
        t = i / n
        px, py = x0 + dx * t, y0 + dy * t
        box(f'{name}_post{i}', px, py, z, 0.16, 0.16, height + 0.12, mat, coll, rot=ang)
        cyl(f'{name}_cap{i}', px, py, z + height + 0.12, 0.11, 0.14, mat, coll, seg=8, r_top=0.03)
    # 上下横枋
    mid = ((x0 + x1) / 2, (y0 + y1) / 2)
    box(name + '_top', mid[0], mid[1], z + height - 0.12, L, 0.10, 0.10, mat, coll, rot=ang)
    box(name + '_bot', mid[0], mid[1], z + 0.12, L, 0.10, 0.10, mat, coll, rot=ang)
    # 中花板（几块）
    for i in range(n):
        t = (i + 0.5) / n
        px, py = x0 + dx * t, y0 + dy * t
        box(f'{name}_panel{i}', px, py, z + 0.28, L / n * 0.62, 0.05, height - 0.46, mat, coll, rot=ang)


def steps(name, cx, cy, z_top, w, n, rise, run, mat, coll, rot=0.0, side=-1):
    """台阶：从平台 z_top 向南(-y) 或指定方向下行。"""
    for i in range(n):
        sy = side * (-(0.0) + (i + 0.5) * run)
        wx, wy = xf(0, sy, cx, cy, rot)
        box(f'{name}_step{i}', wx, wy, z_top - (i + 1) * rise, w, run + 0.04, rise + 0.01, mat, coll, rot=rot)


def main_gate(name, cx, cy, w, d, z0, M, coll, plaque_text='大观园'):
    """正门门楼：中开朱漆大门（门钉/铺首），两翼粉墙高窗，歇山门罩，官式匾额，红灯笼与抱鼓石。"""
    platform_h = 0.78
    col_h = 3.55
    bays = 3
    zf = z0 + platform_h
    wall_mat = M['plaster_ochre']; col_mat = M['column']; ridge_mat = M['roof_dark']
    box(name + '_plat', cx, cy, z0, w + 3.4, d + 3.2, platform_h, M['stone'], coll)
    box(name + '_platTop', cx, cy, zf - 0.07, w + 3.6, d + 3.4, 0.09, M['pave'], coll)
    steps(name + '_steps', cx, cy - d / 2 - 1.75, zf, 6.8, 4, platform_h / 4.0, 0.46, M['stone'], coll)
    xs = [-w / 2 + w * i / bays for i in range(bays + 1)]
    for ix, lx in enumerate(xs):
        for iy, ly in enumerate((-d / 2, d / 2)):
            wx, wy = xf(lx, ly, cx, cy, 0.0)
            cyl(f'{name}_col{ix}_{iy}', wx, wy, zf, 0.27, col_h, col_mat, coll, seg=12, r_top=0.23)
            cyl(f'{name}_colbase{ix}_{iy}', wx, wy, zf, 0.37, 0.20, M['stone'], coll, seg=10)
    for iy, ly in enumerate((-d / 2, d / 2)):
        wx, wy = xf(0, ly, cx, cy, 0.0)
        box(f'{name}_beam{iy}', wx, wy, zf + col_h - 0.40, w + 0.55, 0.30, 0.46, M['wood'], coll)
        box(f'{name}_beam2{iy}', wx, wy, zf + col_h - 0.86, w + 0.35, 0.18, 0.22, M['wood_warm'], coll)
    for i in range(bays * 2 + 1):
        lx = -w / 2 + w * i / (bays * 2)
        for ly in (-d / 2 - 0.12, d / 2 + 0.12):
            wx, wy = xf(lx, ly, cx, cy, 0.0)
            box(f'{name}_dgA{i}_{ly:.1f}', wx, wy, zf + col_h, 0.46, 0.38, 0.20, M['wood_warm'], coll)
            box(f'{name}_dgB{i}_{ly:.1f}', wx, wy, zf + col_h + 0.20, 0.72, 0.54, 0.17, M['wood'], coll)
    wall_h = col_h - 0.38
    wx, wy = xf(0, d / 2, cx, cy, 0.0)
    box(f'{name}_back', wx, wy, zf, w, 0.32, wall_h, wall_mat, coll)
    box(f'{name}_backbase', wx, wy, zf, w, 0.36, 0.72, M['stone_wall'], coll)
    for sx in (-1, 1):
        wx, wy = xf(sx * w / 2, 0, cx, cy, 0.0)
        box(f'{name}_gable{sx}', wx, wy, zf, 0.32, d, wall_h, wall_mat, coll)
        box(f'{name}_gablebase{sx}', wx, wy, zf, 0.36, d, 0.72, M['stone_wall'], coll)
    bay_w = w / bays
    door_w = bay_w * 0.72; door_h = wall_h - 0.60
    box(f'{name}_doorsill', *xf(0, -d / 2 + 0.04, cx, cy, 0.0), zf, door_w + 0.7, 0.34, 0.24, M['stone'], coll)
    for sx in (-1, 1):
        wx, wy = xf(sx * door_w / 2, -d / 2 + 0.02, cx, cy, 0.0)
        box(f'{name}_doorjamb{sx}', wx, wy, zf, 0.24, 0.36, wall_h, M['wood'], coll)
        lx = sx * (door_w / 4 + 0.02)
        wx, wy = xf(lx, -d / 2 - 0.02, cx, cy, 0.0)
        box(f'{name}_doorleaf{sx}', wx, wy, zf + 0.18, door_w / 2 - 0.06, 0.14, door_h, M['door_red'], coll)
        # 金线门心板边 + 门钉 4x5 + 铺首衔环
        box(f'{name}_doorpanel{sx}', *xf(lx, -d / 2 - 0.10, cx, cy, 0.0), zf + 1.15, door_w / 2 - 0.34, 0.03, door_h - 1.65, M['door_red'], coll)
        for c_ in range(4):
            for r_ in range(5):
                dxs = sx * (0.34 + c_ * (door_w / 4 - 0.56) / 3.0)
                wx2, wy2 = xf(dxs, -d / 2 - 0.095, cx, cy, 0.0)
                box(f'{name}_stud{sx}_{c_}_{r_}', wx2, wy2, zf + 0.64 + r_ * 0.40, 0.075, 0.05, 0.075, M['gold'], coll)
        ring_c = []
        for k in range(15):
            aa = 2 * PI * k / 14
            px, py = xf(sx * 0.46 + math.cos(aa) * 0.13, -d / 2 - 0.105, cx, cy, 0.0)
            ring_c.append((px, py, zf + 1.52 + math.sin(aa) * 0.13))
        tube(f'{name}_ring{sx}', ring_c, 0.026, M['gold'], coll, seg=6, caps=False)
    box(f'{name}_doorlintel', *xf(0, -d / 2 + 0.0, cx, cy, 0.0), zf + wall_h - 0.30, door_w + 0.5, 0.42, 0.36, M['wood'], coll)
    for sx in (-1, 1):
        lx = sx * (w / 2 - bay_w / 2)
        wx, wy = xf(lx, -d / 2, cx, cy, 0.0)
        box(f'{name}_wing{sx}', wx, wy, zf, bay_w - 0.1, 0.34, wall_h, wall_mat, coll)
        box(f'{name}_wingbase{sx}', wx, wy, zf, bay_w, 0.38, 0.86, M['stone_wall'], coll)
        box(f'{name}_wingband{sx}', wx, wy - 0.02, zf + 0.86, bay_w - 0.1, 0.38, 0.12, M['wood'], coll)
        box(f'{name}_wingcornice{sx}', wx, wy - 0.02, zf + wall_h - 0.26, bay_w - 0.1, 0.40, 0.26, M['wood'], coll)
        _window_auto(f'{name}_wingwin{sx}', *xf(lx, -d / 2 - 0.19, cx, cy, 0.0), zf + 1.60, bay_w * 0.54, 1.05, M['wood'], M['paper_dim'], coll, pattern='grid')
    _window_auto(f'{name}_transom', *xf(0, -d / 2 - 0.18, cx, cy, 0.0), zf + wall_h - 0.30, door_w * 0.86, 0.26, M['wood'], M['paper_dim'], coll, pattern='grid')
    plaque(name + '_plaque', plaque_text, cx, cy - d / 2 - 0.42, zf + col_h - 0.62, 3.1, 1.0, M['plaque'], M['gold'], coll)
    for sx in (-1, 1):
        lxp = cx + sx * (door_w / 2 + 0.60)
        lantern(f'{name}_lantern{sx}', lxp, cy - d / 2 - 0.60, zf + col_h - 0.32, 0.95, M['lantern_red'], coll, mat_cap=M['gold'])
        point_light(f'{name}_light{sx}', lxp, cy - d / 2 - 0.72, zf + col_h - 1.15, 26, (1.0, 0.45, 0.16), 0.5, coll)
    for sx in (-1, 1):
        bx, by = cx + sx * (door_w / 2 + 0.85), cy - d / 2 - 1.55
        box(f'{name}_drum_base{sx}', bx, by, z0 + 0.02, 0.62, 0.36, 0.52, M['stone'], coll)
        rp = []
        for k in range(13):
            aa = 2 * PI * k / 12
            rp.append((bx, by + math.sin(aa) * 0.42, z0 + 0.98 + math.cos(aa) * 0.42))
        tube(f'{name}_drum{sx}', rp, 0.15, M['stone'], coll, seg=8, caps=False)
        cyl(f'{name}_drum_hub{sx}', bx, by, z0 + 0.55, 0.22, 0.42, M['stone'], coll, seg=10)
    roof_overhang = 1.22
    rd = d / 2 + roof_overhang
    eave_hw = w / 2 + roof_overhang
    ridge_len = max(0.9, 2.0 * (eave_hw - 0.64 * rd))
    z_eave = zf + col_h + 0.38
    apex = hip_roof(name + '_roof', cx, cy, z_eave, ridge_len, rd, 2.75, M['roof'], ridge_mat, coll)
    return zf, apex


def hall(name, cx, cy, w, d, z0, rot, M, coll, bays=3, col_h=3.3, roof='hip', roof_h=None,
         wall_mat=None, col_mat=None, platform_h=0.45, open_front=True, plaque_text=None,
         lanterns=2, lit=True, double_eave=False, skirt_h=1.0, interior=False, steps_w=None,
         ridge_mat=None, roof_overhang=1.05, lattice_pattern='grid', back_windows=2, side_windows=1):
    """通用中式厅堂：台基、柱、墙、格扇门窗、斗拱、屋顶、匾额、灯笼。"""
    wall_mat = wall_mat or M['plaster']; col_mat = col_mat or M['column']
    ridge_mat = ridge_mat or M['roof_dark']
    zf = z0 + platform_h
    # 台基与压顶石
    box(name + '_plat', cx, cy, z0, w + 2.6, d + 2.6, platform_h, M['stone'], coll, rot=rot)
    box(name + '_platTop', cx, cy, zf - 0.06, w + 2.8, d + 2.8, 0.08, M['pave'], coll, rot=rot)
    steps_w = steps_w or min(w * 0.42, 6.0)
    steps(name + '_steps', cx, cy, zf, steps_w, 3, platform_h / 3.0, 0.42, M['stone'], coll, rot=rot)
    ns = 3 if platform_h > 0.3 else 2
    # 柱网
    xs = [-w / 2 + w * i / bays for i in range(bays + 1)]
    ys = [-d / 2, 0.0, d / 2] if d > 7 else [-d / 2, d / 2]
    for ix, lx in enumerate(xs):
        for iy, ly in enumerate(ys):
            # 前廊一排柱（含角柱）
            if iy == 0 and not (ix in (0, bays)):
                pass
            wx, wy = xf(lx, ly, cx, cy, rot)
            if iy == 1 and d > 7:
                continue
            cyl(f'{name}_col{ix}_{iy}', wx, wy, zf, 0.20 if col_h < 4.2 else 0.25, col_h, col_mat, coll, seg=12, r_top=0.17 if col_h < 4.2 else 0.21)
            cyl(f'{name}_base{ix}_{iy}', wx, wy, zf, 0.30, 0.18, M['stone'], coll, seg=10)
    # 柱顶额枋（前后）
    for iy, ly in enumerate((-d / 2, d / 2)):
        wx, wy = xf(0, ly, cx, cy, rot)
        box(f'{name}_beam{iy}', wx, wy, zf + col_h - 0.36, w + 0.5, 0.28, 0.42, M['wood'], coll, rot=rot)
        box(f'{name}_beam2{iy}', wx, wy, zf + col_h - 0.78, w + 0.3, 0.18, 0.20, M['wood_warm'], coll, rot=rot)
    # 斗拱（三层叠出 + 连续挑檐枋，远看有檐下阴影与节奏）
    for i in range(bays * 2 + 1):
        lx = -w / 2 + w * i / (bays * 2)
        for ly in (-d / 2 - 0.1, d / 2 + 0.1):
            wx, wy = xf(lx, ly, cx, cy, rot)
            box(f'{name}_dgA{i}_{ly:.1f}', wx, wy, zf + col_h, 0.36, 0.34, 0.16, M['wood_warm'], coll, rot=rot)
            box(f'{name}_dgB{i}_{ly:.1f}', wx, wy, zf + col_h + 0.16, 0.56, 0.44, 0.14, M['wood'], coll, rot=rot)
            box(f'{name}_dgC{i}_{ly:.1f}', wx, wy, zf + col_h + 0.30, 0.86, 0.62, 0.12, M['wood_warm'], coll, rot=rot)
    for ly in (-d / 2 - 0.12, d / 2 + 0.12):
        wx, wy = xf(0, ly, cx, cy, rot)
        box(f'{name}_eavepurlin{ly:.1f}', wx, wy, zf + col_h + 0.42, w + 0.88, 0.22, 0.14, M['wood'], coll, rot=rot)
    z_eave = zf + col_h + 0.34
    # 墙身：后墙与山墙（木骨板壁/粉墙，下碱石）
    wall_h = col_h - 0.36
    if interior:
        # 后墙：中间留两扇发光的格窗（背窗）
        seg_w = w / (back_windows * 2 + 1)
        for i in range(back_windows * 2 + 1):
            lx = -w / 2 + seg_w * (i + 0.5)
            wx, wy = xf(lx, d / 2, cx, cy, rot)
            if i % 2 == 1:
                box(f'{name}_backlow{i}', wx, wy, zf, seg_w, 0.28, 0.95, wall_mat, coll, rot=rot)
                _window_auto(f'{name}_backwin{i}', wx, wy - 0.15 * math.cos(rot), zf + 0.95, seg_w - 0.14, wall_h - 0.95,
                             M['wood'], M['paper_dim'] if not lit else M['paper_lit'], coll, rot=rot, pattern='grid')
                box(f'{name}_backtop{i}', wx, wy, zf + wall_h, seg_w, 0.28, col_h - wall_h, wall_mat, coll, rot=rot)
            else:
                box(f'{name}_backwall{i}', wx, wy, zf, seg_w, 0.28, wall_h, wall_mat, coll, rot=rot)
    else:
        for ly, tag in ((d / 2, 'back'),):
            wx, wy = xf(0, ly, cx, cy, rot)
            box(f'{name}_{tag}', wx, wy, zf, w, 0.30, wall_h, wall_mat, coll, rot=rot)
            box(f'{name}_{tag}_base', wx, wy, zf, w, 0.34, 0.55, M['stone'], coll, rot=rot)
    for sx in (-1, 1):
        wx, wy = xf(sx * (w / 2), 0, cx, cy, rot)
        box(f'{name}_gable{sx}', wx, wy, zf, 0.30, d, wall_h, wall_mat, coll, rot=rot)
        box(f'{name}_gablebase{sx}', wx, wy, zf, 0.34, d, 0.55, M['stone'], coll, rot=rot)
    # 前檐立面
    bay_w = w / bays
    door_bays = {bays // 2} if bays % 2 == 1 else {bays // 2 - 1, bays // 2}
    for b in range(bays):
        lx = -w / 2 + bay_w * (b + 0.5)
        if b in door_bays and open_front:
            # 敞开的大门：两侧各留半扇格扇门，中间露出室内暖光
            if interior:
                box(f'{name}_sill{b}', *xf(lx, -d / 2, cx, cy, rot), zf, bay_w, 0.16, 0.12, M['wood'], coll, rot=rot)
            else:
                # 门口用暗色内板封住并在中间挂灯
                box(f'{name}_doorback{b}', *xf(lx, -d / 2 + 0.12, cx, cy, rot), zf, bay_w, 0.10, wall_h, M['wood'], coll, rot=rot)
            # 两侧格扇（固定半开）
            pw = bay_w * 0.24
            for sx in (-1, 1):
                wx, wy = xf(lx + sx * (bay_w / 2 - pw / 2 - 0.04), -d / 2, cx, cy, rot)
                box(f'{name}_doorframe{b}{sx}', wx, wy, zf, pw, 0.10, wall_h, M['wood'], coll, rot=rot)
                _window_auto(f'{name}_doorwin{b}{sx}', wx, wy - 0.06, zf + 0.9, pw - 0.12, wall_h - 1.15,
                             M['wood'], M['paper_lit'] if lit else M['paper_dim'], coll, rot=rot)
        else:
            # 槛墙 + 格扇窗
            wx, wy = xf(lx, -d / 2, cx, cy, rot)
            box(f'{name}_sillwall{b}', wx, wy, zf, bay_w, 0.26, 0.95, wall_mat, coll, rot=rot)
            _window_auto(f'{name}_win{b}', wx, wy - 0.16, zf + 0.95, bay_w - 0.28, wall_h - 0.95,
                         M['wood'], M['paper_lit'] if lit else M['paper_dim'], coll, rot=rot, pattern=lattice_pattern)
    # 前檐回纹挂落 + 柱侧雀替（门开间做短挂落，其余做整幅）
    for b in range(bays):
        lx = -w / 2 + bay_w * (b + 0.5)
        q0 = xf(lx - bay_w / 2 + 0.15, -d / 2 - 0.06, cx, cy, rot)
        q1 = xf(lx + bay_w / 2 - 0.15, -d / 2 - 0.06, cx, cy, rot)
        fh = 0.16 if (b in door_bays and open_front) else 0.26
        fret_panel(f'{name}_fret{b}', q0, q1, zf + col_h - 0.52, fh, M['wood_warm'], coll, depth=0.05, cells=max(3, int(bay_w / 0.55)))
    for ix, lx in enumerate(xs):
        qx, qy = xf(lx, -d / 2 - 0.07, cx, cy, rot)
        if ix > 0:
            queti(f'{name}_queti{ix}L', qx, qy, zf + col_h - 0.52, rot, M['wood_warm'], coll, side=-1, L=0.42, H=0.21)
        if ix < bays:
            queti(f'{name}_queti{ix}R', qx, qy, zf + col_h - 0.52, rot, M['wood_warm'], coll, side=1, L=0.42, H=0.21)
    # 屋顶
    z_roof_base = z_eave
    rd = d / 2 + roof_overhang
    if roof == 'hip':
        rh = roof_h or max(2.4, d * 0.30)
        eave_hw = w / 2 + roof_overhang
        ridge_len = max(0.6, 2.0 * (eave_hw - 0.64 * rd))
        if double_eave:
            # 下檐腰檐
            skirt_roof(name + '_skirt', cx, cy, z_roof_base + skirt_h + 0.55, w / 2 - 0.1, d / 2 - 0.1,
                       w / 2 + roof_overhang + 0.6, d / 2 + roof_overhang + 0.6, 1.05, M['roof'], ridge_mat, coll, rot=rot)
            # 上层墙/窗（重檐之间）
            z_up = z_roof_base + skirt_h + 0.55
            box(name + '_upwall', cx, cy, z_up - 0.2, w - 1.4, d - 1.4, 2.35, wall_mat, coll, rot=rot)
            nwin = max(3, int(w / 3.2))
            for i in range(nwin):
                lx = -(w - 1.4) / 2 + (w - 1.4) * (i + 0.5) / nwin
                wx, wy = xf(lx, -(d - 1.4) / 2 - 0.02, cx, cy, rot)
                _window_auto(f'{name}_upwin{i}', wx, wy, z_up + 0.45, min(1.5, (w - 1.4) / nwin - 0.5), 1.25, M['wood'], M['paper_lit'] if lit else M['paper_dim'], coll, rot=rot)
            up_rd = rd - 0.7
            up_ew = (w - 1.4) / 2 + 0.95
            up_ridge = max(0.8, 2.0 * (up_ew - 0.64 * up_rd))
            apex = hip_roof(name + '_roofU', cx, cy, z_up + 2.15, up_ridge, up_rd, rh * 1.15, M['roof'], ridge_mat, coll, rot=rot, mat_rib=M.get('roof_rib'))
        else:
            apex = hip_roof(name + '_roof', cx, cy, z_roof_base, ridge_len, rd, rh, M['roof'], ridge_mat, coll, rot=rot, mat_rib=M.get('roof_rib'))
    elif roof == 'gable':
        rh = roof_h or max(1.6, d * 0.26)
        gable_strip_roof(name + '_roof', xf(-w / 2, 0, cx, cy, rot), xf(w / 2, 0, cx, cy, rot),
                         z_roof_base, d + roof_overhang, rh, M['roof'], ridge_mat, M['plaster'], coll, upturn=0.25)
        # 山墙三角
        for sx in (-1, 1):
            wx, wy = xf(sx * w / 2, 0, cx, cy, rot)
            verts = []
            for zz in (0, 1):
                verts += [(wx - 0.14 * math.cos(rot), wy - 0.14 * math.sin(rot), z_roof_base + zz * rh),
                          (wx + 0.14 * math.cos(rot), wy + 0.14 * math.sin(rot), z_roof_base + zz * rh)]
            # 简化：用薄三角楔块
            tri_x = w / 2
            c, s = math.cos(rot), math.sin(rot)
            pts = [(-d / 2, 0), (d / 2, 0), (0, rh)]
            vs = []
            for yy, zz in pts:
                lx, ly = sx * w / 2 - 0.15, yy
                vs.append((cx + lx * c - ly * s, cy + lx * s + ly * c, z_roof_base + zz))
            for yy, zz in pts:
                lx, ly = sx * w / 2 + 0.15, yy
                vs.append((cx + lx * c - ly * s, cy + lx * s + ly * c, z_roof_base + zz))
            fs = [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]
            mesh_obj(f'{name}_gabletri{sx}', vs, fs, wall_mat, coll)
    elif roof == 'thatch':
        rh = roof_h or max(1.8, d * 0.36)
        gable_strip_roof(name + '_roof', xf(-w / 2, 0, cx, cy, rot), xf(w / 2, 0, cx, cy, rot),
                         z_roof_base - 0.1, d + roof_overhang + 0.25, rh, M['roof_thatch'], M['roof_bark'], M['roof_thatch'], coll, upturn=0.16, thick=0.22)
        for sx in (-1, 1):
            c, s = math.cos(rot), math.sin(rot)
            vs = []
            for yy, zz in [(-d / 2, 0), (d / 2, 0), (0, rh)]:
                for lx in (sx * w / 2 - 0.16, sx * w / 2 + 0.16):
                    ly = yy
                    vs.append((cx + lx * c - ly * s, cy + lx * s + ly * c, z_roof_base + zz))
            fs = [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)]
            mesh_obj(f'{name}_gabletri{sx}', vs, fs, wall_mat, coll)
    # 匾额
    if plaque_text:
        pw = min(w * 0.5, max(2.0, len(plaque_text) * 0.75 + 0.7))
        px, py = xf(0, -d / 2 - 0.42, cx, cy, rot)
        plaque(name + '_plaque', plaque_text, px, py, z_roof_base - 0.52, pw, 0.78, M['plaque'], M['gold'], coll, rot=rot)
    # 灯笼
    if lanterns > 0:
        for i in range(lanterns):
            t = (i + 0.5) / lanterns
            lx = -w / 2 + w * t
            wx, wy = xf(lx, -d / 2 - 0.55, cx, cy, rot)
            mat = M['lantern_red'] if (i % 2 == 0) else M['lantern_amber']
            lantern(f'{name}_lan{i}', wx, wy, z_roof_base - 0.18, 0.52 if w < 12 else 0.62, mat, coll, M['wood'])
            if i % 2 == 0:
                point_light(f'L_{name}_{i}', wx, wy - 0.15, z_roof_base - 0.75, 70 if w < 12 else 110, (1.0, 0.42, 0.16), 0.3, coll)
    return zf, z_roof_base


def pavilion(name, cx, cy, z0, R, sides, M, coll, col_h=3.0, roof_h=None, plaque_text=None,
             railing=True, lantern_level=True, open_floor=True, plaque_rot=0.0):
    """亭：双层石台基、柱础、美人靠栏、回纹挂落与雀替、攒尖瓦顶、宝顶、匾额、四角灯笼与亭心主灯。"""
    zf = z0 + 0.32
    cyl(name + '_plat', cx, cy, z0, R + 1.12, 0.16, M['stone'], coll, seg=max(16, sides * 2), smooth=False)
    cyl(name + '_plat2', cx, cy, z0 + 0.16, R + 0.86, 0.16, M['stone'], coll, seg=max(16, sides * 2), smooth=False)
    cyl(name + '_plattop', cx, cy, z0 + 0.30, R + 0.86, 0.035, M['pave'], coll, seg=max(16, sides * 2), smooth=False)
    for k in range(sides):
        a = (k + 0.5) * 2 * PI / sides
        px, py = cx + R * math.cos(a), cy + R * math.sin(a)
        cyl(f'{name}_col{k}', px, py, zf, 0.19, col_h, M['column'], coll, seg=12)
        cyl(f'{name}_base{k}', px, py, zf, 0.30, 0.12, M['stone'], coll, seg=12)
        cyl(f'{name}_base2{k}', px, py, zf + 0.12, 0.245, 0.10, M['stone'], coll, seg=12)
    # 额枋、回纹挂落、雀替、美人靠
    for k in range(sides):
        a0 = (k + 0.5) * 2 * PI / sides; a1 = (k + 1.5) * 2 * PI / sides
        p0 = (cx + R * math.cos(a0), cy + R * math.sin(a0)); p1 = (cx + R * math.cos(a1), cy + R * math.sin(a1))
        mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
        ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
        box(f'{name}_beam{k}', mx, my, zf + col_h - 0.34, R * 1.05, 0.20, 0.34, M['wood'], coll, rot=ang)
        box(f'{name}_beam2{k}', mx, my, zf + col_h - 0.50, R * 0.98, 0.15, 0.12, M['wood_warm'], coll, rot=ang)
        fret_panel(f'{name}_fret{k}', p0, p1, zf + col_h - 0.48, 0.28, M['wood_warm'], coll, depth=0.055, cells=3)
        queti(f'{name}_queti{k}a', p0[0], p0[1], zf + col_h - 0.50, ang, M['wood_warm'], coll, side=1, L=0.40, H=0.20, thick=0.065)
        queti(f'{name}_queti{k}b', p1[0], p1[1], zf + col_h - 0.50, ang, M['wood_warm'], coll, side=-1, L=0.40, H=0.20, thick=0.065)
        if railing:
            box(f'{name}_seat{k}', mx, my, zf + 0.42, R * 0.92, 0.34, 0.10, M['wood_warm'], coll, rot=ang)
            box(f'{name}_back{k}', mx, my, zf + 0.94, R * 0.92, 0.09, 0.08, M['wood'], coll, rot=ang)
            box(f'{name}_back2{k}', mx, my, zf + 0.56, R * 0.92, 0.07, 0.06, M['wood'], coll, rot=ang)
            ns = 7
            for ii in range(ns):
                t = (ii + 0.5) / ns
                qx = p0[0] + (p1[0] - p0[0]) * t; qy = p0[1] + (p1[1] - p0[1]) * t
                box(f'{name}_spindle{k}_{ii}', qx, qy, zf + 0.52, 0.045, 0.05, 0.40, M['wood'], coll, rot=ang)
    z_eave = zf + col_h + 0.15
    rh = roof_h or R * 1.15
    pavilion_roof(name + '_roof', cx, cy, z_eave, R + 1.15, sides, rh, M['roof'], M['roof_dark'], coll, mat_rib=M.get('roof_rib'))
    # 亭内梁架：放射椽 + 八角藻井环 + 雷公柱，暗部透出木构层次
    hub_z = z_eave + rh * 0.66
    nrad = sides * 2
    for k in range(nrad):
        a = (k + 0.5) * 2 * PI / nrad
        pr = R * 0.92
        px, py = cx + pr * math.cos(a), cy + pr * math.sin(a)
        tube(f'{name}_raf{k}', [(px, py, z_eave - 0.03), (cx + math.cos(a) * R * 0.40, cy + math.sin(a) * R * 0.40, z_eave + rh * 0.30), (cx, cy, hub_z)],
             0.052, M['wood_warm'], coll, seg=5, caps=False)
    rr_ = R * 0.50
    ring_z = z_eave + rh * 0.32
    ring_pts = [(cx + rr_ * math.cos(2 * PI * k / 8), cy + rr_ * math.sin(2 * PI * k / 8), ring_z) for k in range(9)]
    tube(f'{name}_caisson', ring_pts, 0.052, M['wood_warm'], coll, seg=5, caps=False)
    rr2 = R * 0.78
    ring_pts2 = [(cx + rr2 * math.cos(2 * PI * k / 8), cy + rr2 * math.sin(2 * PI * k / 8), z_eave + rh * 0.12) for k in range(9)]
    tube(f'{name}_innerring', ring_pts2, 0.062, M['wood_warm'], coll, seg=5, caps=False)
    cyl(name + '_kingpost', cx, cy, hub_z - 0.08, 0.075, 0.82, M['wood'], coll, seg=8)
    # 顶部补光：从藻井内侧打亮放射椽与斗拱底面
    point_light(f'L_{name}_ceil', cx, cy, z_eave + rh * 0.52, 26, (1.0, 0.66, 0.40), 0.42, coll)
    if plaque_text:
        pw = min(2.2, len(plaque_text) * 0.75 + 0.6)
        px, py = xf(0, -(R + 0.88), cx, cy, plaque_rot)
        plaque(name + '_plaque', plaque_text, px, py, z_eave - 0.13, pw, 0.72, M['plaque'], M['gold'], coll, rot=plaque_rot)
    if lantern_level:
        for k in range(sides):
            a = (k + 0.5) * 2 * PI / sides
            px, py = cx + (R + 0.25) * math.cos(a), cy + (R + 0.25) * math.sin(a)
            lantern(f'{name}_lan{k}', px, py, z_eave - 0.08, 0.46, M['lantern_amber'], coll, M['wood'])
            point_light(f'L_{name}_{k}', px, py, z_eave - 0.78, 26, (1.0, 0.50, 0.20), 0.22, coll)
        # 亭心主灯：悬于攒尖顶下，解释并照亮木构与匾额
        lantern(f'{name}_lan_center', cx, cy, z_eave + 0.62, 0.60, M['lantern_amber'], coll, M['wood'])
        point_light(f'L_{name}', cx, cy, z_eave + 0.08, 118, (1.0, 0.52, 0.22), 0.35, coll)
    return zf


def arch_bridge(name, cx, cy, length, width, rise, z_end, M, coll, rot=0.0, steps_n=0, rails=True):
    """拱桥：桥面沿本地 Y 轴，从 -L/2 到 +L/2；z(t)=z_end + rise*sin(pi t)^0.9。"""
    nt, nx = 16, 4
    hw = width / 2
    rows_top, rows_side = [], []
    for it in range(nt):
        t = it / (nt - 1)
        ly = -length / 2 + length * t
        z = z_end + rise * (math.sin(PI * t) ** 0.85)
        row = []
        for ix in range(nx):
            lx = -hw + 2 * hw * ix / (nx - 1)
            wx, wy = xf(lx, ly, cx, cy, rot)
            row.append((wx, wy, z))
        rows_top.append(row)
    # 桥面板（带厚度的板）
    verts = []; faces = []
    for row in rows_top:
        verts.extend(row)
    for row in rows_top:
        verts.extend([(x, y, z - 0.22) for (x, y, z) in row])
    N = nt * nx
    for it in range(nt - 1):
        for ix in range(nx - 1):
            a = it * nx + ix; b = a + 1; c = a + nx + 1; d = a + nx
            faces.append((a, b, c, d)); faces.append((N + d, N + c, N + b, N + a))
    for ix in range(nx - 1):
        a = ix; faces.append((a + 1, a, N + a, N + a + 1))
        a = (nt - 1) * nx + ix; faces.append((a, a + 1, N + a + 1, N + a))
    for it in range(nt - 1):
        a = it * nx; faces.append((a + nx, a, N + a, N + a + nx))
        a = it * nx + nx - 1; faces.append((a, a + nx, N + a + nx, N + a))
    ob = mesh_obj(name + '_deck', verts, faces, M['pave'], coll)
    _recalc(ob)
    # 桥拱券石（两侧半圆拱墙）
    for sx in (-1, 1):
        nseg = 14
        ring_in, ring_out = [], []
        for i in range(nseg + 1):
            a = PI * i / nseg
            ly = -length * 0.30 * math.cos(a)
            zz = (z_end - 0.9) + rise * 0.55 * math.sin(a) + 0.55
            ring_in.append((sx * hw, ly, zz - 0.55)); ring_out.append((sx * hw, ly, zz + 0.4))
        vs = []
        for (_, ly, zz) in ring_in:
            wx, wy = xf(sx * hw, ly, cx, cy, rot); vs.append((wx, wy, zz))
        for (_, ly, zz) in ring_out:
            wx, wy = xf(sx * hw, ly, cx, cy, rot); vs.append((wx, wy, zz))
        fs = [(i, i + 1, nseg + 1 + i + 1, nseg + 1 + i) for i in range(nseg)]
        mesh_obj(f'{name}_arch{sx}', vs, fs, M['stone'], coll)
    # 桥墩
    for ly in (-length * 0.30, length * 0.30):
        wx, wy = xf(0, ly, cx, cy, rot)
        box(f'{name}_pier{ly:.1f}', wx, wy, z_end - 1.6, width * 0.7, 1.6, 1.9, M['stone_wall'], coll, rot=rot)
    if rails:
        for sx in (-1, 1):
            pts = []
            for i in range(11):
                t = i / 10.0
                ly = -length / 2 * 0.94 + length * 0.94 * t
                z = z_end + rise * (math.sin(PI * t) ** 0.85)
                wx, wy = xf(sx * (hw - 0.12), ly, cx, cy, rot)
                pts.append((wx, wy, z))
            for i, p in enumerate(pts):
                box(f'{name}_rpost{sx}_{i}', p[0], p[1], p[2], 0.14, 0.14, 0.86, M['stone'], coll, rot=rot)
                cyl(f'{name}_rhead{sx}_{i}', p[0], p[1], p[2] + 0.86, 0.10, 0.13, M['stone'], coll, seg=8, r_top=0.03)
                if i < len(pts) - 1:
                    q = pts[i + 1]
                    mx, my, mz = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2
                    ang = math.atan2(q[1] - p[1], q[0] - p[0])
                    L = math.hypot(q[0] - p[0], q[1] - p[1])
                    box(f'{name}_rtop{sx}_{i}', mx, my, mz + 0.62, L, 0.10, 0.10, M['stone'], coll, rot=ang)
                    box(f'{name}_rpanel{sx}_{i}', mx, my, mz + 0.18, L * 0.72, 0.05, 0.4, M['wood'], coll, rot=ang)
    return rows_top


def bridge_flat(name, p0, p1, z0, width, M, coll, thickness=0.28, mat=None):
    mat = mat or M['pave']
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy); ang = math.atan2(dy, dx)
    mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
    box(name, mx, my, z0 - thickness, L, width, thickness, mat, coll, rot=ang)
    return ang


def corridor(name, pts, M, coll, width=2.6, col_h=2.65, z=0.05, spacing=3.2, lanterns=True):
    """抄手游廊：沿折线布置柱、坐凳栏、廊顶，转折处自然相接。"""
    for i in range(len(pts) - 1):
        p0, p1 = pts[i], pts[i + 1]
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy)
        if L < 0.1:
            continue
        ang = math.atan2(dy, dx)
        ux, uy = dx / L, dy / L
        nx, ny = -uy, ux
        # 地面
        box(f'{name}_floor{i}', (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, z - 0.18, L, width, 0.18, M['pave'], coll, rot=ang)
        # 柱
        n = max(1, int(round(L / spacing)))
        for j in range(n + 1):
            t = j / n
            px, py = p0[0] + dx * t, p0[1] + dy * t
            for side in (-1, 1):
                qx, qy = px + nx * side * (width / 2 - 0.14), py + ny * side * (width / 2 - 0.14)
                cyl(f'{name}_col{i}_{j}_{side}', qx, qy, z, 0.13, col_h, M['column_dark'], coll, seg=8)
                # 坐凳栏（内侧两柱之间）
                if j < n:
                    t2 = (j + 0.5) / n
                    qx2, qy2 = p0[0] + dx * t2 + nx * side * (width / 2 - 0.14), p0[1] + dy * t2 + ny * side * (width / 2 - 0.14)
                    box(f'{name}_seat{i}_{j}_{side}', qx2, qy2, z + 0.42, L / n * 0.86, 0.28, 0.09, M['wood_warm'], coll, rot=ang)
                    box(f'{name}_seatback{i}_{j}_{side}', qx2, qy2, z + 0.56, L / n * 0.86, 0.07, 0.34, M['wood'], coll, rot=ang)
        # 额枋
        for side in (-1, 1):
            qx, qy = (p0[0] + p1[0]) / 2 + nx * side * (width / 2 - 0.14), (p0[1] + p1[1]) / 2 + ny * side * (width / 2 - 0.14)
            box(f'{name}_beam{i}_{side}', qx, qy, z + col_h - 0.20, L, 0.14, 0.24, M['wood'], coll, rot=ang)
        # 屋顶
        gable_strip_roof(f'{name}_roof{i}', (p0[0], p0[1], 0), (p1[0], p1[1], 0), z + col_h + 0.05, width + 0.2, 1.05,
                         M['roof'], M['roof_dark'], M['plaster'], coll, upturn=0.16, overhang=0.35, thick=0.09)
        # 灯笼
        if lanterns and L > 5:
            for j in range(max(1, int(L / 6))):
                t = (j + 0.5) / max(1, int(L / 6))
                px, py = p0[0] + dx * t, p0[1] + dy * t
                lantern(f'{name}_lan{i}_{j}', px, py, z + col_h - 0.12, 0.34, M['lantern_amber'], coll, M['wood'], tassel=False)


def moon_wall(name, cx, cy, z0, length, height, thick, r, M, coll, rot=0.0, hole_z=None,
              mat_wall=None, mat_cap=None, mat_rim=None, lattice_disc=False, mat_paper=None):
    """花墙月洞门：墙面沿本地 X 展开，圆洞居中；顶部黛瓦压顶。"""
    mat_wall = mat_wall or M['plaster']; mat_cap = mat_cap or M['roof']; mat_rim = mat_rim or M['stone']
    hz = hole_z if hole_z is not None else min(1.38, height - r - 0.28)
    n = 28
    c, s = math.cos(rot), math.sin(rot)
    verts, faces = [], []

    def W(lx, ly, lz):
        return (cx + lx * c - ly * s, cy + lx * s + ly * c, z0 + lz)
    # 圆环到矩形边界的径向网格（正反两面）
    for side in (-1, 1):
        base = len(verts)
        for k in range(n):
            a = 2 * PI * k / n
            ca, sa = math.cos(a), math.sin(a)
            r_in = r
            # 射线到矩形边界距离
            tx = (length / 2) / abs(ca) if abs(ca) > 1e-6 else 1e9
            tz = (height - hz) / abs(sa) if abs(sa) > 1e-6 else 1e9
            if sa < 0:
                tz = hz / abs(sa)
            t_out = min(tx, tz)
            verts.append(W(ca * r_in, side * thick / 2, hz + sa * r_in))
            verts.append(W(ca * t_out, side * thick / 2, hz + sa * t_out))
        for k in range(n):
            k2 = (k + 1) % n
            a0 = base + k * 2; a1 = base + k2 * 2; b0 = a0 + 1; b1 = a1 + 1
            faces.append((a0, a1, b1, b0) if side == -1 else (a0, b0, b1, a1))
    # 洞内缘（厚度面）
    for k in range(n):
        a = 2 * PI * k / n; a2 = 2 * PI * (k + 1) / n
        p0 = W(math.cos(a) * r, -thick / 2, hz + math.sin(a) * r)
        p1 = W(math.cos(a) * r, thick / 2, hz + math.sin(a) * r)
        q0 = W(math.cos(a2) * r, -thick / 2, hz + math.sin(a2) * r)
        q1 = W(math.cos(a2) * r, thick / 2, hz + math.sin(a2) * r)
        base = len(verts)
        verts.extend([p0, p1, q1, q0]); faces.append((base, base + 1, base + 2, base + 3))
    # 圆洞石券边：一圈细石环（tube），避免齿状凸块
    ring_pts = []
    for k in range(n + 1):
        aa = 2 * PI * k / n
        lx = math.cos(aa) * (r + 0.055); lz = hz + math.sin(aa) * (r + 0.055)
        ring_pts.append(W(lx, 0.0, lz))
    tube(name + '_ring', ring_pts, 0.08, mat_rim, coll, seg=8, caps=False)
    ob = mesh_obj(name + '_wall', verts, faces, mat_wall, coll)
    _recalc(ob)
    # 压顶瓦条
    box(name + '_cap', cx, cy, z0 + height - 0.02, length + 0.3, thick + 0.42, 0.18, mat_cap, coll, rot=rot)
    box(name + '_cap2', cx, cy, z0 + height + 0.16, length + 0.42, 0.22, 0.12, mat_cap, coll, rot=rot)
    if lattice_disc:
        # 圆洞内嵌圆形漏窗（不做穿越用）
        box(name + '_discpaper', cx, cy, z0 + hz - r * 0.7, r * 1.7, 0.06, r * 1.4, mat_paper or M['paper_dim'], coll, rot=rot)
    return hz


def wall_straight(name, p0, p1, z0, height, thick, M, coll, mat_wall=None, mat_cap=None, tile=True):
    mat_wall = mat_wall or M['plaster']; mat_cap = mat_cap or M['roof']
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy); ang = math.atan2(dy, dx)
    mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
    box(name, mx, my, z0, L, thick, height, mat_wall, coll, rot=ang)
    box(name + '_base', mx, my, z0, L, thick + 0.16, 0.42, M['stone_wall'], coll, rot=ang)
    if tile:
        box(name + '_cap', mx, my, z0 + height, L + 0.16, thick + 0.46, 0.16, mat_cap, coll, rot=ang)
        box(name + '_cap2', mx, my, z0 + height + 0.16, L + 0.06, 0.20, 0.13, mat_cap, coll, rot=ang)
        tube(name + '_waiji', [(p0[0], p0[1], z0 + height + 0.225), (p1[0], p1[1], z0 + height + 0.225)], 0.095, mat_cap, coll, seg=5)


def fence(name, pts, M, coll, h=1.25, mat=None):
    mat = mat or M['wood_warm']
    for i in range(len(pts) - 1):
        p0, p1 = pts[i], pts[i + 1]
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy); ang = math.atan2(dy, dx)
        n = max(1, int(L / 1.5))
        for j in range(n + 1):
            t = j / n
            box(f'{name}_st{i}_{j}', p0[0] + dx * t, p0[1] + dy * t, 0, 0.10, 0.10, h, mat, coll, rot=ang)
        for hz in (0.35, 0.72, h - 0.08):
            box(f'{name}_rl{i}_{hz}', (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, hz, L, 0.07, 0.07, mat, coll, rot=ang)


def well(name, cx, cy, z0, M, coll, r=0.75):
    lathe(name + '_ring', cx, cy, [(r, 0), (r, 0.85), (r + 0.16, 0.85), (r + 0.16, 0.0)], M['stone_wall'], coll, seg=18, smooth=True, cap_top=False, cap_bottom=False)
    lathe(name + '_rim', cx, cy, [(r - 0.05, 0.82), (r + 0.22, 0.82), (r + 0.22, 0.95), (r - 0.05, 0.95)], M['stone'], coll, seg=18, smooth=True, cap_top=True, cap_bottom=True)
    cyl(name + '_water', cx, cy, 0.25, r - 0.02, 0.02, M['water'], coll, seg=16)
    # 井架
    for sx in (-1, 1):
        box(f'{name}_post{sx}', cx + sx * (r + 0.18), cy, z0 + 0.9, 0.12, 0.12, 2.0, M['wood'], coll)
    box(name + '_bar', cx, cy, z0 + 2.85, 2 * (r + 0.3), 0.12, 0.12, M['wood'], coll)
    cyl(name + '_roller', cx, cy, z0 + 2.7, 0.11, 1.1, M['wood_warm'], coll, seg=10, rot=0)


def interior_yihong(cx, cy, zf, M, coll):
    """怡红院·绛芸轩内室：屏风、架子床、圆桌绣墩、书案、灯、地毯、字画、多宝格。房间近似 8.6m x 4.4m，位于厅内后部。"""
    w, d = 8.8, 4.2
    # 地板 & 地毯
    box('yh_int_floor', cx, cy, zf - 0.02, w, d, 0.05, M['floor_wood'], coll)
    box('yh_int_rug', cx - 0.25, cy - 0.2, zf + 0.015, 4.0, 2.3, 0.03, M['fabric_red'], coll)
    box('yh_int_rug_in', cx - 0.25, cy - 0.2, zf + 0.04, 3.4, 1.75, 0.02, M['fabric_cream'], coll)
    # 顶棚木梁
    for yy in (-d / 2 + 0.3, 0.0, d / 2 - 0.3):
        box(f'yh_int_beam{yy:.1f}', cx, cy + yy, zf + 2.85, w, 0.22, 0.26, M['wood'], coll)
    for xx in (-w / 2 + 1.2, 0, w / 2 - 1.2):
        box(f'yh_int_beamx{xx:.1f}', cx + xx, cy, zf + 2.78, 0.18, d, 0.22, M['wood'], coll)
    # 架子床（靠东侧墙）
    bx, by = cx + w / 2 - 1.55, cy + 0.35
    box('yh_bed_base', bx, by, zf, 2.25, 1.55, 0.42, M['wood'], coll)
    box('yh_bed_matt', bx, by, zf + 0.42, 2.05, 1.38, 0.16, M['fabric_cream'], coll)
    box('yh_bed_quilt', bx + 0.15, by, zf + 0.56, 1.35, 1.38, 0.14, M['fabric_red'], coll)
    box('yh_bed_pillow', bx - 0.72, by, zf + 0.58, 0.42, 0.75, 0.16, M['fabric_cream'], coll)
    # 床围与床顶（架子床）
    for sx in (-1, 1):
        box(f'yh_bed_post{sx}', bx + sx * 1.06, by + 0.68, zf, 0.10, 0.10, 2.0, M['wood_warm'], coll)
    box('yh_bed_canopy', bx, by + 0.02, zf + 1.98, 2.32, 1.62, 0.10, M['wood'], coll)
    # 床围屏板
    box('yh_bed_back', bx + 1.10, by, zf + 0.4, 0.08, 1.55, 1.2, M['wood_warm'], coll)
    box('yh_bed_carve', bx + 1.05, by, zf + 1.15, 0.04, 1.25, 0.55, M['wood_warm'], coll)
    # 床帐（两侧垂幔）
    for sx in (-1, 1):
        box(f'yh_curtain{sx}', bx + sx * 0.98, by - 0.70, zf + 0.62, 0.34, 0.05, 1.28, M['fabric_teal'], coll)
    # （撤去中部圆桌绣墩：前景不再被大件家具遮挡，留出地毯与床前过道）
    # 书案（北墙西侧，靠窗，上方挂画）
    dx0, dy0 = cx - 2.55, cy + d / 2 - 0.62
    box('yh_desk_top', dx0, dy0, zf + 0.76, 1.55, 0.62, 0.07, M['wood'], coll)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f'yh_desk_leg{sx}{sy}', dx0 + sx * 0.66, dy0 + sy * 0.24, zf, 0.08, 0.08, 0.76, M['wood'], coll)
    # 案上：展开书卷、笔筒、砚台、暖灯
    box('yh_scroll', dx0 - 0.1, dy0, zf + 0.80, 0.85, 0.34, 0.03, M['fabric_cream'], coll, rot=0.08)
    box('yh_scroll_rod1', dx0 - 0.54, dy0, zf + 0.80, 0.05, 0.40, 0.05, M['wood'], coll, rot=0.08)
    cyl('yh_brushpot', dx0 + 0.52, dy0 + 0.12, zf + 0.79, 0.09, 0.24, M['ceramic'], coll, seg=10)
    for k in range(3):
        tube(f'yh_brush{k}', [(dx0 + 0.52 + (k - 1) * 0.025, dy0 + 0.12, zf + 0.95), (dx0 + 0.52 + (k - 1) * 0.05, dy0 + 0.10, zf + 1.28)], 0.014, M['wood_warm'], coll, seg=5)
    box('yh_inkstone', dx0 - 0.55, dy0 - 0.1, zf + 0.79, 0.24, 0.18, 0.04, M['stone_wall'], coll)
    # 桌灯
    cyl('yh_lamp_base', dx0 + 0.42, dy0 - 0.16, zf + 0.79, 0.11, 0.05, M['wood_warm'], coll, seg=12)
    cyl('yh_lamp_stem', dx0 + 0.42, dy0 - 0.16, zf + 0.84, 0.035, 0.36, M['wood_warm'], coll, seg=8)
    lathe('yh_lamp_shade', dx0 + 0.42, dy0 - 0.16, [(0.14, zf + 1.16), (0.24, zf + 1.30), (0.16, zf + 1.46)], M['paper_lit'], coll, seg=14, smooth=True, cap_top=True)
    point_light('L_yh_desk', dx0 + 0.42, dy0 - 0.16, zf + 1.32, 15, (1.0, 0.56, 0.24), 0.2, coll)
    # （多宝格移除：内室取景更通透，避免大体量深色木格挡镜）
    # 折屏（北墙中部，书案与床之间）
    scx, scy = cx - 0.55, cy + d / 2 - 0.34
    for k in range(3):
        ox = scx + (k - 1) * 0.64
        box(f'yh_screen_frame{k}', ox, scy, zf + 0.1, 0.60, 0.07, 1.95, M['wood'], coll)
        box(f'yh_screen_panel{k}', ox, scy - 0.045, zf + 0.28, 0.48, 0.03, 1.34, M['fabric_cream'] if k == 1 else M['fabric_teal'], coll)
        box(f'yh_screen_top{k}', ox, scy - 0.05, zf + 1.70, 0.44, 0.02, 0.22, M['wood_warm'], coll)
    # 墙上挂画（北墙偏左）
    box('yh_painting_frame', cx - 2.55, cy + d / 2 - 0.20, zf + 1.55, 0.85, 0.05, 1.38, M['wood'], coll)
    box('yh_painting', cx - 2.55, cy + d / 2 - 0.235, zf + 1.62, 0.71, 0.02, 1.22, M['fabric_cream'], coll)
    box('yh_painting_ink', cx - 2.55, cy + d / 2 - 0.25, zf + 1.55, 0.36, 0.012, 0.80, M['fabric_teal'], coll)
    # 房间围合：东西木骨粉壁板 + 南侧隔扇（中留门洞），让内室更私密
    for sx in (-1, 1):
        wx = cx + sx * (w / 2 - 0.05)
        box(f'yh_intw_base{sx}', wx, cy, zf, 0.12, d, 0.55, M['wood'], coll)
        for yy in (-1.65, 0.0, 1.65):
            box(f'yh_intw_post{sx}{yy}', wx, cy + yy, zf, 0.14, 0.15, 2.72, M['wood'], coll)
        box(f'yh_intw_top{sx}', wx, cy, zf + 2.56, 0.14, d, 0.20, M['wood'], coll)
        for k, yy in enumerate((-0.82, 0.82)):
            box(f'yh_intw_panel{sx}{k}', wx, cy + yy, zf + 0.60, 0.08, 1.48, 1.90, M['fabric_teal'] if sx < 0 else M['fabric_cream'], coll)
            box(f'yh_intw_trim{sx}{k}', wx - sx * 0.02, cy + yy, zf + 2.28, 0.05, 1.52, 0.09, M['wood_warm'], coll)
    ys = cy - d / 2 + 0.06
    for sx in (-1, 1):
        box(f'yh_ints_base{sx}', cx + sx * (w / 2 - 1.42), ys, zf, 2.95, 0.12, 0.55, M['wood'], coll)
        box(f'yh_ints_panel{sx}', cx + sx * (w / 2 - 1.42), ys, zf + 0.55, 2.8, 0.09, 1.95, M['fabric_teal'] if sx < 0 else M['fabric_cream'], coll)
        for k in (-1, 1):
            box(f'yh_ints_post{sx}{k}', cx + sx * (w / 2 - 1.42) + k * 1.45, ys, zf, 0.14, 0.15, 2.72, M['wood'], coll)
        box(f'yh_ints_top{sx}', cx + sx * (w / 2 - 1.42), ys, zf + 2.56, 2.95, 0.15, 0.22, M['wood'], coll)
    box('yh_ints_lintel', cx, ys, zf + 2.42, 2.95, 0.14, 0.36, M['wood'], coll)
    # 吊灯两盏
    for sx in (-1.3, 1.2):
        lantern(f'yh_int_lan{sx}', cx + sx, cy - 0.6, zf + 2.55, 0.50, M['lantern_amber'], coll, M['wood'])
    point_light('L_yh_room', cx - 0.3, cy - 0.6, zf + 2.30, 58, (1.0, 0.56, 0.28), 0.8, coll)
    point_light('L_yh_bed', cx + 2.4, cy + 0.2, zf + 2.05, 18, (1.0, 0.52, 0.24), 0.5, coll)


# ================= 花墙细节（第四轮：月洞/漏窗/壁柱/墙帽瓦/潮湿勒脚） =================

def wall_leak_window(name, cx, cy, zc, r, M, coll, rot=0.0, thick=0.48, face=-1):
    """在直墙外侧贴一枚圆形漏窗：石圈 + 深色瓦格 + 苔绿底片，打破长墙的空与平。
    face=-1 表示本地 -Y 面（即世界东/南向外侧）。"""
    c, s = math.cos(rot), math.sin(rot)

    def W(lx, ly, lz):
        return (cx + lx * c - ly * s, cy + lx * s + ly * c, zc + lz)

    # 苔绿底片（略内凹），读作漏窗后的竹影
    rr = r * 0.92
    n = 20
    verts = [W(0.0, face * (thick * 0.5 + 0.012), 0.0)]
    for k in range(n):
        a = 2 * math.pi * k / n
        verts.append(W(math.cos(a) * rr, face * (thick * 0.5 + 0.012), math.sin(a) * rr))
    faces = []
    for k in range(n):
        a = 1 + k; b = 1 + (k + 1) % n
        faces.append((0, a, b) if face < 0 else (0, b, a))
    mesh_obj(name + '_disc', verts, faces, M['moss'], coll)
    # 石券外圈
    ly = face * (thick * 0.5 + 0.045)
    pts = [W(math.cos(2 * math.pi * k / 24) * (r + 0.035), ly, math.sin(2 * math.pi * k / 24) * (r + 0.035)) for k in range(25)]
    tube(name + '_ring', pts, 0.072, M['stone'], coll, seg=7, caps=False)
    # 瓦花格：横竖各三道，端部收在圆内
    bars = []
    for f in (-0.48, 0.0, 0.48):
        d = f * r
        h = math.sqrt(max(r * r - d * d, 0.01))
        bars.append((W(-h, ly + face * 0.022, d), W(h, ly + face * 0.022, d)))
        bars.append((W(d, ly + face * 0.022, -h), W(d, ly + face * 0.022, h)))
    for i, (a, b) in enumerate(bars):
        tube(f'{name}_bar{i}', [a, b], 0.030, M['roof'], coll, seg=5)
    # 内圈小菱花
    pts2 = [W(math.cos(2 * math.pi * k / 4 + math.pi / 4) * (r * 0.42), ly + face * 0.018, math.sin(2 * math.pi * k / 4 + math.pi / 4) * (r * 0.42)) for k in range(5)]
    tube(name + '_lozenge', pts2, 0.024, M['stone'], coll, seg=5, caps=False)


def wall_details(name, p0, p1, z0, height, thick, M, coll, pilaster_every=2.4, coping_every=0.34):
    """直墙附加层：潮湿勒脚、壁柱、墙帽筒瓦排。全部为浅层贴附，不改墙体拓扑。"""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy); ang = math.atan2(dy, dx)
    mx, my = (p0[0] + p1[0]) * 0.5, (p0[1] + p1[1]) * 0.5
    # 潮湿勒脚（石脚 + 苔线）
    box(name + '_damp', mx, my, z0 + 0.42, L, thick + 0.10, 0.52, M['stone_wall'], coll, rot=ang)
    box(name + '_mossline', mx, my, z0 + 0.46, L, thick + 0.13, 0.19, M['moss'], coll, rot=ang)
    # 壁柱（打破白墙连续平直）
    npil = max(1, int(round(L / pilaster_every)))
    for i in range(npil + 1):
        t = i / npil
        px = p0[0] + dx * t; py = p0[1] + dy * t
        box(f'{name}_pil{i}', px, py, z0 + 0.40, 0.17, thick + 0.15, height - 0.40, M['plaster'], coll, rot=ang)
        box(f'{name}_pilbase{i}', px, py, z0 + 0.42, 0.25, thick + 0.23, 0.46, M['stone_wall'], coll, rot=ang)
    # 墙帽筒瓦排：沿墙长密排横向短瓦筒，形成可辨识的瓦顶节奏
    nc = max(2, int(L / coping_every))
    for i in range(nc):
        t = (i + 0.5) / nc
        px = p0[0] + dx * t; py = p0[1] + dy * t
        hw = thick * 0.5 + 0.21
        nx, ny = -dy / L, dx / L
        a = (px - nx * hw, py - ny * hw, z0 + height + 0.245)
        b = (px + nx * hw, py + ny * hw, z0 + height + 0.245)
        tube(f'{name}_tile{i}', [a, b], 0.052, M['roof_rib'], coll, seg=5)
