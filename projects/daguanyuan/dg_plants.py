# -*- coding: utf-8 -*-
"""大观园植物：垂柳、苍松、竹丛、海棠/梨花、芭蕉、荷塘、岸边芦苇、灌木、蝴蝶与荷灯。"""
import bpy, bmesh, math, random
from mathutils import Vector, Euler, Matrix
from dg_core import mesh_obj, cyl, lathe, tube, inst_obj, register_tpl, STATS, rng
from dg_nature import ground_z, is_water, water_metric, WATER_Z, n2, terrain_info

PI = math.pi
PLANT_TPL = {}


def _leaf_geo(verts, faces, mids, center, R, L, W, fold=0.16, droop=0.32, segs=3, mat_idx=0, curl=0.0):
    """向 verts/faces 追加一片叶子（3 列 × segs+1 行，尖梢）。"""
    base = len(verts)
    cols = (-1.0, 0.0, 1.0)
    for k in range(segs + 1):
        t = k / segs
        w = W * (math.sin(PI * min(1.0, (t ** 0.85) * 0.92 + 0.05)) ** 0.85) if k > 0 else W * 0.10
        if k == segs:
            w = 0.002
        zl = -droop * L * t * t
        for ci, s in enumerate(cols):
            x = (t - 0.06) * L
            y = s * w
            z = zl + fold * W * abs(s) + (0.05 * L if ci == 1 else 0.0) + curl * L * t * t
            q = R @ Vector((x, y, z)) + Vector(center)
            verts.append((q.x, q.y, q.z))
    for k in range(segs):
        for ci in range(2):
            a = base + k * 3 + ci
            b = a + 1
            c = base + (k + 1) * 3 + ci + 1
            d = base + (k + 1) * 3 + ci
            faces.append((a, b, c, d))
            mids.append(mat_idx)


def _leaf_cluster_mesh(seed, mat_primary, mat_secondary=None, n=110, n_secondary=0, leaf_len=0.20, leaf_w=0.105,
                       spread=1.0, squash=0.78, needle=False):
    """一簇真实几何叶片（非球团）：用于所有阔叶树、花树、松针与灌木。"""
    rr = random.Random(seed)
    verts, faces, mids = [], [], []
    total = n + (n_secondary if mat_secondary is not None else 0)
    for i in range(total):
        d = Vector((rr.gauss(0, 1), rr.gauss(0, 1), rr.gauss(0, 1)))
        if d.length < 1e-4:
            d = Vector((0, 0, 1))
        d.normalize()
        r = spread * (0.30 + 0.70 * (rr.random() ** 0.58))
        c = Vector((d.x * r, d.y * r, d.z * r * squash))
        prim = i < n
        if needle:
            # 松针：绕中心放射，略向上
            dd = (d + Vector((0, 0, 0.45))).normalized()
            R = dd.to_track_quat('X', 'Z').to_matrix()
            L = leaf_len * rr.uniform(0.7, 1.3); W = leaf_w * rr.uniform(0.8, 1.2)
            _leaf_geo(verts, faces, mids, c, R, L, W, fold=0.04, droop=0.10, segs=1, mat_idx=0)
        else:
            yaw = rr.uniform(0, 2 * PI); pitch = rr.uniform(-0.85, 0.75); roll = rr.uniform(-0.9, 0.9)
            R = Euler((pitch, roll, yaw), 'XYZ').to_matrix()
            L = leaf_len * rr.uniform(0.70, 1.25)
            W = leaf_w * rr.uniform(0.72, 1.28)
            if prim:
                _leaf_geo(verts, faces, mids, c, R, L, W, fold=0.17, droop=0.38, segs=3, mat_idx=0, curl=rr.uniform(-0.08, 0.10))
            else:
                _leaf_geo(verts, faces, mids, c, R, L * 0.85, W * 0.86, fold=0.16, droop=0.32, segs=2, mat_idx=1)
    me = bpy.data.meshes.new('leaf_cluster_tpl')
    me.from_pydata(verts, [], faces); me.update()
    me.materials.append(mat_primary)
    if mat_secondary is not None:
        me.materials.append(mat_secondary)
    for pi, poly in enumerate(me.polygons):
        poly.material_index = mids[pi] if mat_secondary is not None else 0
        poly.use_smooth = True
    return me


def _willow_curtain_leaves(mat):
    """垂柳枝条：11 缕垂丝，每缕 19 片窄长小叶（加密并加大叶面，远看是垂丝绿帘而非星点）。"""
    rr = random.Random(917)
    verts, faces, mids = [], [], []
    strands = [(-0.44, 0.05, 1.14, 0.3), (-0.35, -0.07, 1.32, 1.1), (-0.27, 0.08, 1.04, 2.0), (-0.19, -0.09, 1.42, 0.7),
               (-0.10, 0.06, 1.20, 1.6), (-0.01, -0.08, 1.36, 2.6), (0.08, 0.07, 1.06, 0.9), (0.17, -0.06, 1.30, 1.9),
               (0.26, 0.05, 1.16, 0.1), (0.35, -0.05, 1.26, 2.3), (0.43, 0.04, 1.12, 1.4)]
    for (ox, oy, ln, ph) in strands:
        nleaf = 19
        for k in range(nleaf):
            t = (k + 0.5) / nleaf
            x = ox + 0.11 * math.sin(t * 2.4 + ph) * t + rr.uniform(-0.035, 0.035)
            y = oy + 0.09 * math.sin(t * 1.9 + ph * 1.3) * t + rr.uniform(-0.035, 0.035)
            z = -ln * t
            yaw = rr.uniform(0, 2 * PI)
            R = Euler((rr.uniform(-0.35, 0.25), -PI / 2 + rr.uniform(-0.50, 0.50), yaw), 'XYZ').to_matrix()
            side = 0.026 * (1 if k % 2 else -1)
            _leaf_geo(verts, faces, mids, (x + side, y, z), R, 0.086 * rr.uniform(0.78, 1.25), 0.022 * rr.uniform(0.80, 1.22),
                      fold=0.10, droop=0.28, segs=2, mat_idx=0)
    me = bpy.data.meshes.new('willow_leaves_tpl')
    me.from_pydata(verts, [], faces); me.update()
    me.materials.append(mat)
    for poly in me.polygons:
        poly.use_smooth = True
    return me


def _willow_curtain_fine(mat):
    """近景垂柳细帘：13 缕细丝，每缕 24 片窄小叶（供镜头前压框，1080p 下仍纤细分丝）。"""
    rr = random.Random(1931)
    verts, faces = [], []
    strands = [(-0.42, 0.03, 1.30), (-0.36, -0.05, 1.12), (-0.30, 0.07, 1.22), (-0.235, -0.08, 1.00), (-0.17, 0.04, 1.34),
               (-0.105, -0.06, 1.16), (-0.04, 0.08, 1.38), (0.03, -0.05, 1.08), (0.095, 0.06, 1.28), (0.16, -0.07, 1.02),
               (0.225, 0.05, 1.26), (0.295, -0.04, 1.14), (0.375, 0.06, 1.32)]
    for (ox, oy, ln) in strands:
        nleaf = 28
        for k in range(nleaf):
            t = (k + 0.5) / nleaf
            x = ox + 0.085 * math.sin(t * 2.6 + ox * 9.0) * t + rr.uniform(-0.03, 0.03)
            y = oy + 0.07 * math.sin(t * 2.0 + ox * 7.0) * t + rr.uniform(-0.03, 0.03)
            z = -ln * t
            yaw = rr.uniform(0, 2 * PI)
            R = Euler((rr.uniform(-0.30, 0.20), -PI / 2 + rr.uniform(-0.55, 0.55), yaw), 'XYZ').to_matrix()
            side = 0.022 * (1 if k % 2 else -1)
            _leaf_geo(verts, faces, [], (x + side, y, z), R, 0.050 * rr.uniform(0.75, 1.25), 0.016 * rr.uniform(0.8, 1.2),
                      fold=0.08, droop=0.30, segs=3, mat_idx=0)
    me = bpy.data.meshes.new('willow_leaves_fine_tpl')
    me.from_pydata(verts, [], faces); me.update()
    me.materials.append(mat)
    for poly in me.polygons:
        poly.use_smooth = True
    return me


def _grass_tuft_mesh(mat, n=42, radius=0.34, h=0.36, seed=44, width=0.030):
    rr = random.Random(seed)
    verts, faces, mids = [], [], []
    for i in range(n):
        a = rr.uniform(0, 2 * PI); r = radius * math.sqrt(rr.random())
        bx, by = math.cos(a) * r, math.sin(a) * r
        yaw = rr.uniform(0, 2 * PI)
        tilt = rr.uniform(-0.15, 0.62)  # 从竖直向外倒
        Rz = Matrix.Rotation(yaw, 3, 'Z')
        Ry = Matrix.Rotation(-PI / 2 + tilt, 3, 'Y')
        R = Rz @ Ry
        L = h * rr.uniform(0.55, 1.30)
        _leaf_geo(verts, faces, mids, (bx, by, 0.0), R, L, width * rr.uniform(0.7, 1.2), fold=0.06, droop=0.55, segs=3, mat_idx=0, curl=rr.uniform(-0.2, 0.1))
    me = bpy.data.meshes.new('grass_tuft_tpl')
    me.from_pydata(verts, [], faces); me.update()
    me.materials.append(mat)
    for poly in me.polygons:
        poly.use_smooth = True
    return me


def _flower_tuft_mesh(mat_petal, mat_core):
    """小野花一丛：3 朵五瓣小花 + 细茎叶。"""
    rr = random.Random(551)
    verts, faces, mids = [], [], []
    for f in range(3):
        a0 = rr.uniform(0, 2 * PI); r0 = rr.uniform(0.08, 0.26)
        fx, fy, fz = math.cos(a0) * r0, math.sin(a0) * r0, rr.uniform(0.18, 0.34)
        tilt = Matrix.Rotation(rr.uniform(-0.25, 0.25), 3, 'X') @ Matrix.Rotation(rr.uniform(-0.25, 0.25), 3, 'Y')
        for k in range(5):
            a = 2 * PI * k / 5 + rr.uniform(-0.12, 0.12)
            R = tilt @ Matrix.Rotation(a, 3, 'Z') @ Matrix.Rotation(-PI / 2, 3, 'Z')
            _leaf_geo(verts, faces, mids, (fx, fy, fz), R, rr.uniform(0.055, 0.075), 0.030, fold=0.18, droop=-0.2, segs=2, mat_idx=0)
        base = len(verts)
        for dz, rr_ in ((0.0, 0.022), (0.015, 0.010)):
            for k in range(6):
                a = 2 * PI * k / 6
                verts.append((fx + math.cos(a) * rr_, fy + math.sin(a) * rr_, fz + 0.012 + dz))
        for k in range(6):
            faces.append((base + k, base + (k + 1) % 6, base + 6 + (k + 1) % 6, base + 6 + k)); mids.append(1)
    me = bpy.data.meshes.new('flower_tuft_tpl')
    me.from_pydata(verts, [], faces); me.update()
    me.materials.append(mat_petal); me.materials.append(mat_core)
    for pi, poly in enumerate(me.polygons):
        poly.material_index = mids[pi]; poly.use_smooth = True
    return me


def _canopy_mesh(seed, mat, squash=0.74, amp=0.22):
    """一簇叶团：由十几片小叶面（菱形叶）在椭球内错落组合，透光带缝隙，避免球团感。"""
    rr = random.Random(int(seed * 97 + 13))
    verts, faces = [], []
    nleaf = 20
    for k in range(nleaf):
        # 位置：外壳偏多 + 内部少量填心
        r = 0.30 + 0.72 * (rr.random() ** 0.55)
        az = rr.uniform(0, 2 * PI); el = rr.uniform(-1.05, 1.05)
        cx = math.cos(az) * math.cos(el) * r
        cy = math.sin(az) * math.cos(el) * r * 0.92
        cz = math.sin(el) * r * squash
        L = rr.uniform(0.42, 0.66) * (1.05 - 0.25 * r)
        Wd = L * rr.uniform(0.46, 0.66)
        # 随机朝向的叶面法线
        na = rr.uniform(0, 2 * PI); nb = rr.uniform(-1.1, 1.1)
        n = Vector((math.cos(na) * math.cos(nb), math.sin(na) * math.cos(nb), math.sin(nb)))
        # 叶长轴：与法线正交的随机方向
        ta = rr.uniform(0, 2 * PI)
        t0 = Vector((math.cos(ta), math.sin(ta), rr.uniform(-0.5, 0.5)))
        t = (t0 - n * t0.dot(n))
        if t.length < 1e-4:
            t = Vector((1, 0, 0))
        t.normalize()
        b_ = n.cross(t); b_.normalize()
        c = Vector((cx, cy, cz))
        p_tip = c + t * L * 0.55
        p_base = c - t * L * 0.42
        p_s1 = c + b_ * Wd * 0.5 - n * Wd * 0.10 + t * L * 0.04
        p_s2 = c - b_ * Wd * 0.5 - n * Wd * 0.10 + t * L * 0.04
        base = len(verts)
        verts += [tuple(p_base), tuple(p_s1), tuple(p_tip), tuple(p_s2)]
        faces += [(base, base + 1, base + 2), (base, base + 2, base + 3)]
    me = bpy.data.meshes.new('canopy_tpl')
    me.from_pydata(verts, [], faces); me.update()
    me.materials.append(mat)
    for poly in me.polygons:
        poly.use_smooth = False
    return me


def _willow_curtain_mesh(mat):
    """一束下垂柳条：5 根细长渐尖的垂丝（共享模板）。"""
    verts, faces = [], []
    strands = [(-0.30, 0.05, 0.90), (-0.14, -0.10, 1.08), (0.02, 0.08, 1.0), (0.18, -0.05, 0.94), (0.32, 0.10, 0.84)]
    seg = 5
    for (ox, oy, ln) in strands:
        base = len(verts)
        for k in range(seg + 1):
            t = k / seg
            x = ox + 0.10 * math.sin(t * 2.4 + ox * 9) * t
            y = oy + 0.08 * math.sin(t * 1.8 + ox * 5) * t
            r = 0.045 * (1.0 - 0.72 * t)
            for q in range(4):
                a = 2 * PI * q / 4
                verts.append((x + r * math.cos(a), y + r * math.sin(a), -ln * t))
        for k in range(seg):
            for q in range(4):
                q2 = (q + 1) % 4
                a = base + k * 4 + q; b = base + k * 4 + q2; c = base + (k + 1) * 4 + q2; d = base + (k + 1) * 4 + q
                faces.append((a, b, c, d))
    me = bpy.data.meshes.new('willow_curtain_tpl')
    me.from_pydata(verts, [], faces); me.update()
    me.materials.append(mat)
    for poly in me.polygons:
        poly.use_smooth = True
    return me


def _bamboo_spray_mesh(mat, n_blades=15, spread=0.85, length=0.95, width=0.052):
    verts, faces = [], []
    rr = random.Random(77)
    for b in range(n_blades):
        a = 2 * PI * b / n_blades + rr.uniform(-0.3, 0.3)
        el = rr.uniform(0.15, 0.72)
        L = length * rr.uniform(0.75, 1.2)
        w = width * rr.uniform(0.8, 1.15)
        dx, dy = math.cos(a), math.sin(a)
        px, py = -dy, dx
        base = len(verts)
        for k, (t, wk) in enumerate([(0.0, 0.12), (0.35, 0.95), (0.7, 0.7), (1.0, 0.0)]):
            cx = dx * L * t * math.cos(el); cy = dy * L * t * math.cos(el)
            cz = L * (math.sin(el) * t - 0.32 * t * t)
            ww = w * wk
            if wk == 0.0:
                verts.append((cx, cy, cz))
            else:
                verts.append((cx - px * ww, cy - py * ww, cz - ww * 0.25))
                verts.append((cx, cy, cz + ww * 0.10))
                verts.append((cx + px * ww, cy + py * ww, cz - ww * 0.25))
        # 3 列顶点 → 两片四边形条
        for k in range(2):
            o = base + (0 if k == 0 else 1)
            a0 = base + 3 * k; a1 = base + 3 * (k + 1)
            if k == 1:
                faces.append((base + 3, base + 7, base + 6, base + 2))
            else:
                faces.append((base + 0, base + 4, base + 5, base + 3))
                faces.append((base + 2, base + 3, base + 5, base + 1))
            # 最后一排收成单点
            break
        # 简化：用 4*3 顶点铺 2 列 * 3 段，末行退化
        faces.append((base + 4, base + 7, base + 8, base + 5))
        faces.append((base + 3, base + 5, base + 8, base + 6))
    me = bpy.data.meshes.new('bamboo_spray_tpl')
    me.from_pydata(verts, [], faces); me.update()
    me.materials.append(mat)
    return me


def _reed_spray_mesh(mat, n=10):
    """芦苇丛：弯垂芦茎 + 披针叶 + 顶生羽状芦花，剪影有层次而非一排细棍。"""
    rr = random.Random(91)
    verts, faces = [], []
    def quad_strip(pts_w, widths, px, py):
        base = len(verts)
        for (cx_, cy_, cz, ww) in pts_w:
            verts.append((cx_ - px * ww, cy_ - py * ww, cz))
            verts.append((cx_ + px * ww, cy_ + py * ww, cz))
        for k in range(len(pts_w) - 1):
            a0 = base + 2 * k
            faces.append((a0, a0 + 1, a0 + 3, a0 + 2))
    for b in range(n):
        a = rr.uniform(0, 2 * PI); r = rr.uniform(0.0, 0.38)
        dx, dy = math.cos(a), math.sin(a)
        px, py = -dy, dx
        h = rr.uniform(0.95, 1.75); w = rr.uniform(0.028, 0.048)
        bx, by = dx * r, dy * r
        lean = rr.uniform(0.10, 0.42)
        pts = []
        for k in range(5):
            t = k / 4.0
            cx_ = bx + dx * lean * t * t; cy_ = by + dy * lean * t * t; cz = h * t
            pts.append((cx_, cy_, cz, w * (1 - 0.78 * t) + 0.004))
        quad_strip(pts, None, px, py)
        # 侧生叶片（每茎 2 片下垂长叶）
        for li in range(2):
            t0 = rr.uniform(0.30, 0.62)
            la = rr.uniform(0, 2 * PI)
            lx_, ly_ = math.cos(la), math.sin(la)
            lpx, lpy = -ly_, lx_
            L = rr.uniform(0.35, 0.62)
            b0x = bx + dx * lean * t0 * t0; b0y = by + dy * lean * t0 * t0
            lp = []
            for k in range(4):
                t = k / 3.0
                lp.append((b0x + lx_ * L * t, b0y + ly_ * L * t, h * t0 + 0.10 * t - 0.42 * t * t, 0.022 * (1 - 0.8 * t) + 0.003))
            quad_strip(lp, None, lpx, lpy)
        # 顶生芦花：5 缕短絮向上散开
        topz = h
        for k in range(5):
            fa = 2 * PI * k / 5 + rr.uniform(-0.4, 0.4)
            fx, fy = math.cos(fa), math.sin(fa)
            fpx, fpy = -fy, fx
            L = rr.uniform(0.20, 0.34)
            fpts = []
            for j in range(4):
                t = j / 3.0
                fpts.append((bx + dx * lean + fx * L * 0.35 * t, by + dy * lean + fy * L * 0.35 * t,
                             topz + L * t * 0.85 - 0.03 * t * t, 0.030 * math.sin(t * PI * 0.95) + 0.004))
            quad_strip(fpts, None, fpx, fpy)
    me = bpy.data.meshes.new('reed_tpl')
    me.from_pydata(verts, [], faces); me.update()
    me.materials.append(mat)
    me.materials.append(mat)
    return me


def _lotus_pad_mesh(mat):
    """荷叶：28 段双环 + 内凹叶心 + 波状卷边 + 放射叶脉微棱 + 缺口。"""
    seg = 28
    verts = [(0.0, 0.0, -0.015)]
    faces = []
    radii_in = []
    radii_out = []
    for k in range(seg):
        a = 2 * PI * k / seg
        deg = a * 180 / PI
        gap = 1.0
        if 22 <= deg <= 44:
            gap = 0.38 + 0.34 * min(abs(deg - 33) / 11.0, 1.0)
        rr = (1.0 + 0.075 * math.sin(a * 5) + 0.035 * math.sin(a * 9 + 1.0)) * gap
        z_rim = 0.055 + 0.035 * rr * rr + 0.055 * math.sin(a * 4 + 0.8) + 0.025 * math.sin(a * 7)
        z_in = 0.018 + 0.012 * math.sin(a * 4 + 0.8)
        radii_in.append((0.52 * rr * math.cos(a), 0.52 * rr * math.sin(a), z_in))
        radii_out.append((rr * math.cos(a), rr * math.sin(a), z_rim))
    # 内环
    for k in range(seg):
        verts.append(radii_in[k])
    # 外环
    for k in range(seg):
        verts.append(radii_out[k])
    for k in range(seg):
        k2 = (k + 1) % seg
        a = 1 + k; b = 1 + k2
        bi = 1 + seg + k; bj = 1 + seg + k2
        faces.append((0, a, b)); faces.append((a, bi, bj, b))
    me = bpy.data.meshes.new('lotus_pad_tpl')
    me.from_pydata(verts, [], faces); me.update()
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    return me


def _lotus_flower_mesh(mat, mat_core):
    """重瓣荷花：外圈舒展略垂 + 中圈半开 + 内圈抱蕊（内瓣用浅色材质），花心加莲蓬。"""
    verts, faces, mids = [], [], []
    def petal(a, r0, r1, w, h, droop, mat_idx):
        base = len(verts)
        dx, dy = math.cos(a), math.sin(a)
        px, py = -dy, dx
        rows = 6
        for k in range(rows + 1):
            t = k / rows
            rad = r0 + (r1 - r0) * t
            z = h * math.sin(t * 1.34) - droop * (t ** 2.3)
            prof = math.sin(min(1.0, 0.10 + t * 0.92) * PI)
            # 圆头花瓣：尖端保留 15% 宽度，避免五角星式尖刺
            ww = w * (0.64 * max(0.0, prof) + 0.36 * (1.0 - 0.85 * t ** 4.2))
            cx, cy = dx * rad, dy * rad
            cup = ww * 0.34
            for q, zf in ((-1.0, 0.94), (-0.52, 0.22), (0.0, 0.0), (0.52, 0.22), (1.0, 0.94)):
                verts.append((cx + px * ww * q, cy + py * ww * q, z + cup * (1.0 - q * q) + ww * (1.0 - abs(q)) * 0.06 * zf))
        for k in range(rows):
            b0 = base + 5 * k; b1 = base + 5 * (k + 1)
            for q in range(4):
                faces.append((b0 + q, b0 + q + 1, b1 + q + 1, b1 + q)); mids.append(mat_idx)
    layers = [(12, 0.05, 0.50, 0.215, 0.15, 0.10, 0.0, 0),
              (10, 0.04, 0.36, 0.168, 0.29, 0.035, 0.28, 0),
              (8, 0.025, 0.21, 0.115, 0.37, 0.0, 0.52, 1)]
    for (n, r0, r1, w, h, droop, off, mi) in layers:
        for k in range(n):
            petal(2 * PI * k / n + off, r0, r1, w, h, droop, mi)
    # 莲蓬（小花心）：八边小台 + 顶面
    base = len(verts)
    seg = 8
    for zz, rr in ((0.035, 0.045), (0.22, 0.060)):
        for k in range(seg):
            aa = 2 * PI * k / seg
            verts.append((rr * math.cos(aa), rr * math.sin(aa), zz))
    for k in range(seg):
        k2 = (k + 1) % seg
        faces.append((base + k, base + k2, base + seg + k2, base + seg + k)); mids.append(1)
    faces.append(tuple(base + seg + k for k in range(seg))); mids.append(1)
    faces.append(tuple(base + k for k in range(seg))[::-1]); mids.append(1)
    me = bpy.data.meshes.new('lotus_flower_tpl')
    me.from_pydata(verts, [], faces); me.update()
    me.materials.append(mat); me.materials.append(mat_core)
    for pi, p in enumerate(me.polygons):
        p.material_index = mids[pi]; p.use_smooth = True
    return me


def init_plant_templates(M):
    global PLANT_TPL
    PLANT_TPL = {}
    # 阔叶树冠：真实几何叶片簇（主叶 + 少量深色衬叶）
    PLANT_TPL['canopy_green'] = _leaf_cluster_mesh(11, M['leaf_green_l'], M['leaf_green_l'], n=138, n_secondary=32, leaf_len=0.240, leaf_w=0.130, squash=0.70)
    PLANT_TPL['canopy_green_sun'] = _leaf_cluster_mesh(31, M['leaf_sun_l'], M['leaf_green_l'], n=128, n_secondary=40, leaf_len=0.232, leaf_w=0.122, squash=0.68)
    PLANT_TPL['canopy_deep'] = _leaf_cluster_mesh(21, M['leaf_deep_l'], M['leaf_deep_l'], n=90, leaf_len=0.205, leaf_w=0.118, squash=0.72)
    PLANT_TPL['canopy_pine'] = _leaf_cluster_mesh(12, M['pine_needle_l'], None, n=420, leaf_len=0.215, leaf_w=0.026, squash=0.72, needle=True)
    PLANT_TPL['canopy_willow'] = _leaf_cluster_mesh(13, M['leaf_willow_l'], M['leaf_willow_l'], n=175, n_secondary=46, leaf_len=0.142, leaf_w=0.058, squash=0.68)
    PLANT_TPL['canopy_willow_fine'] = _leaf_cluster_mesh(19, M['leaf_willow_l'], M['leaf_willow_l'], n=540, n_secondary=140, leaf_len=0.043, leaf_w=0.015, squash=0.58)
    PLANT_TPL['canopy_pink'] = _leaf_cluster_mesh(14, M['leaf_pink_l'], M['leaf_green_l'], n=150, n_secondary=36, leaf_len=0.205, leaf_w=0.140, squash=0.74)
    PLANT_TPL['canopy_white'] = _leaf_cluster_mesh(15, M['leaf_white_l'], M['leaf_green_l'], n=150, n_secondary=36, leaf_len=0.205, leaf_w=0.138, squash=0.74)
    PLANT_TPL['canopy_maple'] = _leaf_cluster_mesh(16, M['leaf_maple_l'], M['leaf_green_l'], n=148, n_secondary=28, leaf_len=0.235, leaf_w=0.150, squash=0.72)
    PLANT_TPL['canopy_shrub'] = _leaf_cluster_mesh(17, M['shrub_l'], M['shrub_l'], n=100, n_secondary=26, leaf_len=0.180, leaf_w=0.100, squash=0.66)
    PLANT_TPL['canopy_shrub2'] = _leaf_cluster_mesh(18, M['leaf_green_l'], M['leaf_green_l'], n=100, n_secondary=26, leaf_len=0.185, leaf_w=0.102, squash=0.68)
    PLANT_TPL['willow_curtain'] = _willow_curtain_leaves(M['leaf_willow_l'])
    PLANT_TPL['willow_curtain_fine'] = _willow_curtain_fine(M['leaf_willow_l'])
    PLANT_TPL['grass_tuft'] = _grass_tuft_mesh(M['grass_l'])
    PLANT_TPL['flower_tuft'] = _flower_tuft_mesh(M['leaf_white_l'], M['lantern_amber'])
    PLANT_TPL['bamboo_spray'] = _bamboo_spray_mesh(M['bamboo_leaf'])
    PLANT_TPL['reed'] = _reed_spray_mesh(M['reed'])
    PLANT_TPL['lotus_pad'] = _lotus_pad_mesh(M['lotus_leaf'])
    PLANT_TPL['lotus_pad_sun'] = _lotus_pad_mesh(M['lotus_leaf_sun'])
    PLANT_TPL['lotus_flower'] = _lotus_flower_mesh(M['lotus_flower'], M['lotus_flower_inner'])
    # 竹竿：细长渐尖圆柱 × 竹节
    bm = bmesh.new()
    seg = 6; rings = 10
    vs = []
    for j in range(rings + 1):
        t = j / rings
        r = 0.048 * (1.0 - 0.42 * t) * (1.0 + (0.06 if j in (2, 5, 8) else 0.0))
        for k in range(seg):
            a = 2 * PI * k / seg
            vs.append(bm.verts.new((r * math.cos(a), r * math.sin(a), t)))
    for j in range(rings):
        for k in range(seg):
            k2 = (k + 1) % seg
            bm.faces.new((vs[j * seg + k], vs[j * seg + k2], vs[(j + 1) * seg + k2], vs[(j + 1) * seg + k]))
    me = bpy.data.meshes.new('bamboo_culm_tpl'); bm.to_mesh(me); bm.free()
    me.materials.append(M['bamboo_culm'])
    for p in me.polygons:
        p.use_smooth = True
    PLANT_TPL['culm'] = me
    # 小发光点 / 花瓣 / 荷灯
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
    me = bpy.data.meshes.new('firefly_tpl'); bm.to_mesh(me); bm.free(); me.materials.append(M['firefly'])
    for p in me.polygons: p.use_smooth = True
    PLANT_TPL['firefly'] = me
    me = bpy.data.meshes.new('petal_tpl')
    me.from_pydata([(-1, 0, 0), (0, -0.55, 0.08), (1, 0, 0), (0, 0.55, 0.08)], [], [(0, 1, 2, 3)])
    me.update(); me.materials.append(M['leaf_blossom'])
    PLANT_TPL['petal'] = me
    me = bpy.data.meshes.new('petal_w_tpl')
    me.from_pydata([(-1, 0, 0), (0, -0.55, 0.08), (1, 0, 0), (0, 0.55, 0.08)], [], [(0, 1, 2, 3)])
    me.update(); me.materials.append(M['leaf_blossom_w'])
    PLANT_TPL['petal_w'] = me


def _branch(name, pts, r, mat, coll, seg=6):
    tube(name, pts, r, mat, coll, seg=seg, caps=True)


def tree_broad(name, x, y, M, coll, kind='green', height=7.0, spread=3.3, clusters=11, lean=0.18, trunk_r=0.27, seed=None):
    rr = random.Random(seed if seed is not None else rr_global.randrange(1 << 30))
    z0 = ground_z(x, y) - 0.18
    la = rr.uniform(0, 2 * PI); lv = rr.uniform(-lean, lean)
    lx, ly = math.cos(la) * lv, math.sin(la) * lv
    top_z = z0 + height * 0.66
    tpts = []
    for k in range(7):
        t = k / 6.0
        tpts.append((x + lx * height * t + 0.20 * math.sin(t * 3.1 + seed or 0) * t,
                     y + ly * height * t + 0.16 * math.sin(t * 2.3 + 1.2) * t,
                     z0 + height * 0.68 * t))
    _branch(name + '_trunk', tpts, [trunk_r * (1.0 - 0.62 * k / 6.0) for k in range(7)], M['trunk'] if kind != 'willow' else M['willow_trunk'], coll, seg=7)
    # 主枝
    nb = 6 if kind != 'pine' else 0
    anchors = []
    for b in range(nb):
        t = rr.uniform(0.45, 0.95)
        base = (x + lx * height * 0.68 * t, y + ly * height * 0.68 * t, z0 + height * 0.68 * t)
        a = rr.uniform(0, 2 * PI)
        L = spread * rr.uniform(0.72, 1.05)
        end = (base[0] + math.cos(a) * L, base[1] + math.sin(a) * L, base[2] + height * rr.uniform(0.16, 0.32))
        mid = ((base[0] + end[0]) / 2 + rr.uniform(-0.3, 0.3), (base[1] + end[1]) / 2 + rr.uniform(-0.3, 0.3), (base[2] + end[2]) / 2 + 0.3)
        _branch(f'{name}_br{b}', [base, mid, end], [trunk_r * 0.42, trunk_r * 0.28, trunk_r * 0.10], M['trunk'], coll, seg=6)
        anchors.append(end)
        # 次级小枝
        a2 = a + rr.uniform(-0.9, 0.9)
        e2 = (end[0] + math.cos(a2) * L * 0.5, end[1] + math.sin(a2) * L * 0.5, end[2] + height * rr.uniform(0.05, 0.16))
        _branch(f'{name}_br{b}b', [mid, e2], [trunk_r * 0.22, trunk_r * 0.07], M['trunk'], coll, seg=5)
        anchors.append(e2)
        # 三级细枝：从主枝中段与次枝端再分两叉，树冠边缘可见细枝骨架
        for q in range(2):
            aq = a + rr.uniform(-1.3, 1.3)
            Lq = L * rr.uniform(0.26, 0.42)
            if q == 0:
                qb = mid
            else:
                qb = (e2[0], e2[1], e2[2])
            qe = (qb[0] + math.cos(aq) * Lq, qb[1] + math.sin(aq) * Lq, qb[2] + height * rr.uniform(0.04, 0.12))
            qm = ((qb[0] + qe[0]) / 2 + rr.uniform(-0.12, 0.12), (qb[1] + qe[1]) / 2 + rr.uniform(-0.12, 0.12), (qb[2] + qe[2]) / 2 + 0.14)
            _branch(f'{name}_tw{b}_{q}', [qb, qm, qe], [trunk_r * 0.085, trunk_r * 0.055, trunk_r * 0.018], M['trunk'], coll, seg=4)
            anchors.append(qe)
    tpl = PLANT_TPL['canopy_' + ({'pink': 'pink', 'white': 'white', 'maple': 'maple', 'green': 'green', 'willow': 'willow'}.get(kind, 'green'))]
    # 内膛暗叶团：填住树冠内部空隙，逆光时形成体积阴影而不是透出天空
    n_core = max(7, int(clusters * 0.85))
    for k in range(n_core):
        a = rr.uniform(0, 2 * PI); r = spread * rr.uniform(0.10, 0.54)
        px = x + lx * height * 0.25 + math.cos(a) * r
        py = y + ly * height * 0.25 + math.sin(a) * r
        pz = z0 + height * rr.uniform(0.60, 0.82) - r * 0.10
        s = spread * rr.uniform(0.165, 0.245)
        inst_obj(f'{name}_core{k}', PLANT_TPL['canopy_deep'], (px, py, pz),
                 (s * rr.uniform(1.0, 1.4), s * rr.uniform(0.9, 1.25), s * rr.uniform(0.62, 0.86)),
                 (rr.uniform(-0.25, 0.25), rr.uniform(-0.25, 0.25), rr.uniform(0, 2 * PI)), coll)
    # 树冠簇：枝端锚点 + 多层椭球 + 外缘小碎团，打破球形轮廓
    n_cl = max(34, int(clusters * 2.5))
    for k in range(n_cl):
        use_anchor = (k < len(anchors) * 2 and rr.random() < 0.66)
        fringe = (not use_anchor) and (rr.random() < 0.34)
        if use_anchor:
            ax, ay, az = anchors[k % len(anchors)]
            px = ax + rr.uniform(-0.55, 0.55); py = ay + rr.uniform(-0.55, 0.55); pz = az + rr.uniform(-0.30, 0.40)
        else:
            a = rr.uniform(0, 2 * PI)
            r = spread * (rr.uniform(0.55, 1.08) if fringe else math.sqrt(rr.random()) * 0.86)
            layer = rr.uniform(0.0, 1.0)
            px = x + math.cos(a) * r; py = y + math.sin(a) * r
            pz = z0 + height * (0.56 + 0.38 * layer) + rr.uniform(-0.22, 0.28) - r * 0.14
        if fringe:
            s = spread * rr.uniform(0.085, 0.145)
        else:
            s = spread * rr.uniform(0.155, 0.245) * (1.0 - 0.10 * math.hypot(px - x, py - y) / max(spread, 0.1))
        use_tpl = PLANT_TPL['canopy_green_sun'] if (kind == 'green' and rr.random() < 0.40 and not fringe) else tpl
        inst_obj(f'{name}_can{k}', use_tpl, (px, py, pz), (s * rr.uniform(1.0, 1.45), s * rr.uniform(0.88, 1.30), s * rr.uniform(0.58, 0.86)), (rr.uniform(-0.32, 0.32), rr.uniform(-0.32, 0.32), rr.uniform(0, 2 * PI)), coll)
    return anchors


def tree_pine(name, x, y, M, coll, height=10.0, spread=3.6, seed=None, trunk_r=0.34):
    rr = random.Random(seed if seed is not None else rr_global.randrange(1 << 30))
    z0 = ground_z(x, y) - 0.22
    lean = rr.uniform(-0.07, 0.07)
    tpts = []
    for k in range(8):
        t = k / 7.0
        tpts.append((x + lean * height * t + 0.35 * math.sin(t * 4.2 + (seed or 0)) * t, y + 0.25 * math.sin(t * 3.3 + (seed or 2)) * t, z0 + height * t))
    _branch(name + '_trunk', tpts, [trunk_r * (1.0 - 0.68 * k / 7.0) for k in range(8)], M['trunk'], coll, seg=7)
    tpl = PLANT_TPL['canopy_pine']
    tiers = 5
    for ti in range(tiers):
        t = 0.40 + 0.56 * ti / (tiers - 1)
        cz = z0 + height * t
        cx = x + lean * height * t; cy = y
        n_br = 5 if ti < tiers - 1 else 4
        for b in range(n_br):
            a = 2 * PI * b / n_br + ti * 0.7 + rr.uniform(-0.28, 0.28)
            L = spread * (0.90 - 0.56 * ti / (tiers - 1)) * rr.uniform(0.86, 1.12)
            end = (cx + math.cos(a) * L, cy + math.sin(a) * L, cz + rr.uniform(-0.1, 0.22))
            mid = ((cx + end[0]) / 2, (cy + end[1]) / 2, cz + 0.14)
            _branch(f'{name}_t{ti}_b{b}', [(cx, cy, cz - 0.1), mid, end],
                    [trunk_r * 0.32, trunk_r * 0.20, trunk_r * 0.06], M['trunk'], coll, seg=5)
            # 松云团：主团 + 侧团，体积更小、更圆润不扁
            s = L * rr.uniform(0.42, 0.56)
            inst_obj(f'{name}_pad{ti}_{b}', tpl, (end[0], end[1], end[2] + 0.10), (s, s * rr.uniform(0.78, 0.95), s * rr.uniform(0.48, 0.62)), (rr.uniform(-0.12, 0.12), rr.uniform(-0.12, 0.12), rr.uniform(0, 2 * PI)), coll)
            a2 = a + rr.uniform(-0.5, 0.5)
            s2 = s * rr.uniform(0.58, 0.75)
            inst_obj(f'{name}_pad2{ti}_{b}', tpl, (mid[0] + math.cos(a2) * s2 * 0.7, mid[1] + math.sin(a2) * s2 * 0.7, mid[2] + 0.16), (s2, s2 * rr.uniform(0.8, 1.0), s2 * rr.uniform(0.52, 0.68)), (0, 0, rr.uniform(0, 2 * PI)), coll)
            a3 = a - rr.uniform(0.35, 0.75)
            s3 = s * rr.uniform(0.38, 0.55)
            p3 = (end[0] + math.cos(a3) * s * 0.55, end[1] + math.sin(a3) * s * 0.55, end[2] + rr.uniform(0.10, 0.32))
            _branch(f'{name}_tw{ti}_{b}', [(end[0], end[1], end[2] + 0.04), ((end[0] + p3[0]) / 2, (end[1] + p3[1]) / 2, p3[2] - 0.02), p3],
                    [trunk_r * 0.07, trunk_r * 0.045, trunk_r * 0.018], M['trunk'], coll, seg=4)
            inst_obj(f'{name}_pad3{ti}_{b}', tpl, p3,
                     (s3, s3 * rr.uniform(0.82, 1.02), s3 * rr.uniform(0.58, 0.74)), (rr.uniform(-0.1, 0.1), rr.uniform(-0.1, 0.1), rr.uniform(0, 2 * PI)), coll)
        # 中心补片
        s0 = spread * (0.34 - 0.13 * ti / (tiers - 1))
        inst_obj(f'{name}_padc{ti}', tpl, (cx, cy, cz + 0.32), (s0, s0 * 0.90, s0 * 0.62), (0, 0, rr.uniform(0, 2 * PI)), coll)
    inst_obj(name + '_tip', tpl, (tpts[-1][0], tpts[-1][1], z0 + height + 0.22), (spread * 0.16, spread * 0.16, spread * 0.24), (0, 0, 0), coll)


def tree_willow(name, x, y, M, coll, height=6.4, spread=3.6, seed=None, lean=(0.28, 0.0), curtains=26, trunk_r=0.30):
    rr = random.Random(seed if seed is not None else rr_global.randrange(1 << 30))
    z0 = ground_z(x, y) - 0.20
    # 斜干向水
    tpts = []
    for k in range(7):
        t = k / 6.0
        tpts.append((x + lean[0] * height * (t ** 1.25) + 0.25 * math.sin(t * 3.7 + (seed or 0)) * t,
                     y + lean[1] * height * (t ** 1.25) + 0.25 * math.sin(t * 2.9 + 1.0) * t,
                     z0 + height * 0.70 * t))
    _branch(name + '_trunk', tpts, [trunk_r * (1.0 - 0.62 * k / 6.0) for k in range(7)], M['willow_trunk'], coll, seg=7)
    cx, cy, cz = tpts[-1]
    tpl_c = PLANT_TPL['canopy_willow']; tpl_s = PLANT_TPL['willow_curtain']
    # 4-6 主枝呈伞骨形伸展
    anchors = []
    nb = 5
    for b in range(nb):
        a = 2 * PI * b / nb + rr.uniform(-0.35, 0.35)
        L = spread * rr.uniform(0.75, 1.12)
        end = (cx + math.cos(a) * L, cy + math.sin(a) * L, cz + rr.uniform(0.5, 1.5))
        mid = ((cx + end[0]) / 2, (cy + end[1]) / 2, cz + rr.uniform(0.5, 1.0))
        _branch(f'{name}_br{b}', [tpts[-2], mid, end], [trunk_r * 0.42, trunk_r * 0.28, trunk_r * 0.09], M['willow_trunk'], coll, seg=6)
        anchors.append(end)
        # 柳树二级侧枝：增加树冠内细枝层次
        for q in range(2):
            aq = a + rr.uniform(-1.1, 1.1)
            Lq = L * rr.uniform(0.32, 0.52)
            qb = mid if q == 0 else end
            qe = (qb[0] + math.cos(aq) * Lq, qb[1] + math.sin(aq) * Lq, qb[2] + rr.uniform(-0.1, 0.55))
            _branch(f'{name}_wbr{b}_{q}', [qb, qe], [trunk_r * 0.12, trunk_r * 0.03], M['willow_trunk'], coll, seg=4)
        # 冠云
        s = spread * rr.uniform(0.34, 0.46)
        inst_obj(f'{name}_can{b}', tpl_c, (end[0], end[1], end[2] + 0.1), (s, s * 0.9, s * 0.62), (0, 0, rr.uniform(0, 6.28)), coll)
    inst_obj(name + '_cantop', tpl_c, (cx, cy, cz + 1.35), (spread * 0.42, spread * 0.40, spread * 0.30), (0, 0, 0), coll)
    # 垂帘：挂点沿树冠外缘
    for k in range(curtains):
        a = rr.uniform(0, 2 * PI); r = spread * rr.uniform(0.32, 1.02)
        px = cx + math.cos(a) * r; py = cy + math.sin(a) * r
        pz = cz + rr.uniform(0.55, 1.55) - 0.15 * r
        ln = rr.uniform(0.95, 1.55)  # 模板本身 ~1.1m，纵向缩放后 1.1-2.4m，叶片不再被拉成长带
        inst_obj(f'{name}_cur{k}', tpl_s, (px, py, pz + 0.3), (rr.uniform(0.85, 1.20), rr.uniform(0.85, 1.20), ln),
                 (rr.uniform(-0.08, 0.08), rr.uniform(-0.08, 0.08), rr.uniform(0, 2 * PI)), coll)


rr_global = random.Random(4242)


def bamboo_grove(name, cx, cy, rx, ry, n, M, coll, hmin=4.8, hmax=8.6, density_noise=True, seed=7):
    rr = random.Random(seed)
    tpl_c = PLANT_TPL['culm']; tpl_s = PLANT_TPL['bamboo_spray']
    placed = 0; tries = 0
    while placed < n and tries < n * 12:
        tries += 1
        a = rr.uniform(0, 2 * PI)
        # 聚丛：中心更密
        r = (rr.random() ** 0.72)
        x = cx + math.cos(a) * r * rx + rr.uniform(-0.9, 0.9)
        y = cy + math.sin(a) * r * ry + rr.uniform(-0.9, 0.9)
        if is_water(x, y):
            continue
        z = ground_z(x, y) - 0.12
        h = rr.uniform(hmin, hmax) * (1.0 - 0.18 * rr.random())
        inst_obj(f'{name}_c{placed}', tpl_c, (x, y, z), (rr.uniform(0.78, 1.25), rr.uniform(0.78, 1.25), h),
                 (rr.uniform(-0.10, 0.10), rr.uniform(-0.10, 0.10), rr.uniform(0, 2 * PI)), coll)
        # 顶部与上部竹叶簇（4-6 簇）
        ns = rr.randint(4, 6)
        for s in range(ns):
            t = rr.uniform(0.48, 1.0)
            sx = x + rr.uniform(-1.15, 1.15); sy = y + rr.uniform(-1.15, 1.15); sz = z + h * t + rr.uniform(-0.2, 0.2)
            inst_obj(f'{name}_l{placed}_{s}', tpl_s, (sx, sy, sz),
                     (rr.uniform(0.7, 1.15), rr.uniform(0.7, 1.15), rr.uniform(0.7, 1.15)),
                     (rr.uniform(-0.35, 0.35), rr.uniform(-0.35, 0.35), rr.uniform(0, 6.28)), coll)
        placed += 1
    return placed


def banana_clump(name, x, y, s, M, coll, n_leaves=7):
    rr = random.Random(int(x * 13 + y * 7) & 0xffff)
    z0 = ground_z(x, y) - 0.05
    cyl(name + '_stem', x, y, z0, 0.12 * s, 1.1 * s, M['bamboo_culm'], coll, seg=7)
    for b in range(n_leaves):
        a = 2 * PI * b / n_leaves + rr.uniform(-0.3, 0.3)
        L = s * rr.uniform(1.45, 2.0); W = s * rr.uniform(0.36, 0.48)
        dx, dy = math.cos(a), math.sin(a)
        px, py = -dy, dx
        verts, faces = [], []
        rows = 7
        for k in range(rows + 1):
            t = k / rows
            rad = 0.08 * s + L * t
            zz = z0 + 1.1 * s + 0.55 * s * t - 1.55 * s * t * t * (0.8 + 0.2 * rr.random())
            ww = W * math.sin(min(1.0, t * 1.6 + 0.12) * PI * 0.96) * (0.55 + 0.45 * t)
            droop = ww * 0.5
            cx_, cy_ = x + dx * rad, y + dy * rad
            # 中脉 + 两侧下折
            verts.append((cx_, cy_, zz + ww * 0.06))
            verts.append((cx_ + px * ww, cy_ + py * ww, zz - droop * 0.75))
            verts.append((cx_ - px * ww, cy_ - py * ww, zz - droop * 0.75))
        for k in range(rows):
            a0 = 3 * k
            faces.append((a0, a0 + 1, a0 + 4, a0 + 3))
            faces.append((a0 + 2, a0 + 5, a0 + 4, a0))
        ob = mesh_obj(f'{name}_leaf{b}', verts, faces, M['leaf_green'] if b % 2 == 0 else M['leaf_green'], coll, smooth=True)


def lotus_cluster(name, cx, cy, rx, ry, n_pads, n_flowers, coll, M, seed=11, pad_scale=(0.34, 0.78)):
    rr = random.Random(seed)
    tpl_p = PLANT_TPL['lotus_pad']; tpl_ps = PLANT_TPL['lotus_pad_sun']; tpl_f = PLANT_TPL['lotus_flower']
    pads = 0; tries = 0
    while pads < n_pads and tries < n_pads * 10:
        tries += 1
        a = rr.uniform(0, 2 * PI); r = rr.random() ** 0.6
        x = cx + math.cos(a) * r * rx; y = cy + math.sin(a) * r * ry
        if not is_water(x, y):
            continue
        s = rr.uniform(*pad_scale)
        inst_obj(f'{name}_p{pads}', (tpl_ps if rr.random() < 0.38 else tpl_p), (x, y, WATER_Z + 0.035 + rr.uniform(0, 0.03)), (s, s * rr.uniform(0.85, 1.1), s * rr.uniform(0.8, 1.2)),
                 (rr.uniform(-0.04, 0.04), rr.uniform(-0.04, 0.04), rr.uniform(0, 6.28)), coll)
        pads += 1
    fl = 0; tries = 0
    while fl < n_flowers and tries < n_flowers * 16:
        tries += 1
        a = rr.uniform(0, 2 * PI); r = rr.random() ** 0.7
        x = cx + math.cos(a) * r * rx; y = cy + math.sin(a) * r * ry
        if not is_water(x, y):
            continue
        s = rr.uniform(0.62, 1.0)
        z = WATER_Z + rr.uniform(0.10, 0.30)
        cyl(f'{name}_fs{fl}', x, y, WATER_Z - 0.1, 0.022, z - WATER_Z + 0.12, M['bamboo_culm'], coll, seg=5)
        inst_obj(f'{name}_f{fl}', tpl_f, (x, y, z + 0.10), (s, s, s), (rr.uniform(-0.15, 0.15), rr.uniform(-0.15, 0.15), rr.uniform(0, 6.28)), coll)
        # 约四成花旁配一枚紧闭小花苞（同一花模板缩到 0.42，低挺出水面），丰富荷塘阶段感
        if rr.random() < 0.42:
            bx = x + rr.uniform(-0.45, 0.45); by = y + rr.uniform(-0.45, 0.45)
            if is_water(bx, by):
                bs = s * rr.uniform(0.38, 0.50)
                cyl(f'{name}_bs{fl}', bx, by, WATER_Z - 0.1, 0.015, rr.uniform(0.26, 0.46), M['bamboo_culm'], coll, seg=5)
                inst_obj(f'{name}_b{fl}', tpl_f, (bx, by, WATER_Z + 0.30), (bs * 0.72, bs * 0.72, bs * 1.35), (rr.uniform(-0.08, 0.08), rr.uniform(-0.08, 0.08), rr.uniform(0, 6.28)), coll)
        fl += 1
    # 莲蓬：每丛 4–7 枚，成熟莲蓬的平顶剪影是荷塘辨识度很高的细节
    for pd in range(rr.randint(3, 5)):
        for _ in range(20):
            a = rr.uniform(0, 2 * PI); r = rr.random() ** 0.7
            x = cx + math.cos(a) * r * rx; y = cy + math.sin(a) * r * ry
            if is_water(x, y):
                h = rr.uniform(0.24, 0.52)
                cyl(f'{name}_podst{pd}', x, y, WATER_Z - 0.1, 0.016, h + 0.1, M['bamboo_culm'], coll, seg=5)
                lathe(f'{name}_pod{pd}', x, y, [(0.016, WATER_Z + h), (0.060, WATER_Z + h + 0.03), (0.108, WATER_Z + h + 0.085),
                                                (0.122, WATER_Z + h + 0.112), (0.096, WATER_Z + h + 0.136), (0.045, WATER_Z + h + 0.132)],
                      M['lotus_pod'], coll, seg=12, smooth=True)
                break


def reeds_cluster(name, cx, cy, rx, ry, n, coll, seed=33):
    rr = random.Random(seed)
    tpl = PLANT_TPL['reed']
    for k in range(n):
        a = rr.uniform(0, 2 * PI); r = rr.random()
        x = cx + math.cos(a) * r * rx; y = cy + math.sin(a) * r * ry
        m = water_metric(x, y)
        if m < -0.05 or m > 0.35:
            continue
        z = max(ground_z(x, y), WATER_Z - 0.15)
        s = rr.uniform(0.7, 1.35)
        inst_obj(f'{name}_{k}', tpl, (x, y, z), (s, s, s * rr.uniform(0.85, 1.2)), (0, 0, rr.uniform(0, 6.28)), coll)


def shrub(name, x, y, s, coll, moss=True):
    z = ground_z(x, y) + s * 0.28
    inst_obj(name, PLANT_TPL['canopy_shrub2' if not moss else 'canopy_shrub'], (x, y, z), (s, s * rng.uniform(0.85, 1.1), s * 0.68), (0, 0, rng.uniform(0, 6.28)), coll)


def scatter_groundcover(M, coll, n_grass=520, n_flower=180, seed=1219):
    """草坡/水岸地被：野草一丛丛 + 零星小白花，把裸露草皮打散成有生气的植被。"""
    rr = random.Random(seed)
    tpl_g = PLANT_TPL['grass_tuft']; tpl_f = PLANT_TPL['flower_tuft']
    placed = 0; tries = 0
    while placed < n_grass and tries < n_grass * 25:
        tries += 1
        x = rr.uniform(-72, 72); y = rr.uniform(-56, 72)
        gz = ground_z(x, y)
        if gz < WATER_Z + 0.05:
            continue
        m = water_metric(x, y)
        # 偏爱水岸、林下与墙根，别铺满路中
        w_prob = 0.35 + 0.65 * math.exp(-((m - 0.10) / 0.16) ** 2)
        if rr.random() > w_prob:
            continue
        s = rr.uniform(0.75, 1.55)
        inst_obj(f'Grass_{placed}', tpl_g, (x, y, gz - 0.015), (s, s, s * rr.uniform(0.8, 1.35)), (0, 0, rr.uniform(0, 2 * PI)), coll)
        placed += 1
    placed = 0; tries = 0
    while placed < n_flower and tries < n_flower * 30:
        tries += 1
        x = rr.uniform(-66, 66); y = rr.uniform(-52, 66)
        gz = ground_z(x, y); m = water_metric(x, y)
        if gz < WATER_Z + 0.06 or m < 0.02 or m > 0.33:
            continue
        s = rr.uniform(0.9, 1.5)
        inst_obj(f'WildFlower_{placed}', tpl_f, (x, y, gz - 0.01), (s, s, s), (0, 0, rr.uniform(0, 2 * PI)), coll)
        placed += 1
    return n_grass + n_flower


def fireflies_and_petals(M, coll, lantern_spots=None):
    rr = random.Random(808)
    tpl = PLANT_TPL['firefly']
    # 萤火：近水岸、竹林、荷塘
    placed = 0; tries = 0
    while placed < 64 and tries < 2600:
        tries += 1
        x = rr.uniform(-58, 58); y = rr.uniform(-34, 56)
        m = water_metric(x, y)
        if not (-0.06 < m < 0.32):
            continue
        if (x - 25.2) ** 2 + (y - 10.0) ** 2 < 42.0:
            continue
        z = max(ground_z(x, y), WATER_Z) + rr.uniform(0.35, 2.2)
        s = rr.uniform(0.010, 0.019)
        inst_obj(f'firefly_{placed}', tpl, (x, y, z), s, (0, 0, 0), coll)
        placed += 1
    # 水面花瓣（海棠/梨花）
    for i, (tplk, cx, cy, rx, ry, n) in enumerate([('petal', 8, -9, 7, 2.0, 26), ('petal_w', -66.5, 22, 4.5, 4.5, 26), ('petal', 16, 20, 4.5, 3.0, 20)]):
        cnt = 0; tries = 0
        while cnt < n and tries < n * 40:
            tries += 1
            a = rr.uniform(0, 2 * PI); r = rr.random() ** 0.5
            x = cx + math.cos(a) * r * rx; y = cy + math.sin(a) * r * ry
            if not is_water(x, y):
                continue
            inst_obj(f'petal_{i}_{cnt}', PLANT_TPL[tplk], (x, y, WATER_Z + 0.05), rr.uniform(0.055, 0.10), (0, 0, rr.uniform(0, 6.28)), coll)
            cnt += 1
    # 荷灯：桥边与藕香榭湖面
    spots = lantern_spots or [(0, 8), (-8, 14), (10, 10), (16, 22), (-25, 42), (-31, 43.5), (-38, 44), (-36, 39.5), (-28, 40), (4, -8.2)]
    for i, (x, y) in enumerate(spots):
        s = 0.42
        lathe(f'floating_lantern{i}', x, y, [(0.02, WATER_Z + 0.04), (0.30, WATER_Z + 0.08), (0.34, WATER_Z + 0.18), (0.22, WATER_Z + 0.22), (0.10, WATER_Z + 0.26)], M['lotus_flower'], coll, seg=12, smooth=True)
        lathe(f'floating_lantern_glow{i}', x, y, [(0.07, WATER_Z + 0.20), (0.16, WATER_Z + 0.30), (0.11, WATER_Z + 0.42), (0.03, WATER_Z + 0.48)], M['lantern_amber'], coll, seg=10, smooth=True)
