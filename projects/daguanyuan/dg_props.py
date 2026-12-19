# -*- coding: utf-8 -*-
"""大观园点景陈设：乌篷船、船夫、船灯。"""
import math
from mathutils import Vector
from dg_core import mesh_obj, box, cyl, lathe, tube, inst_obj
from dg_nature import WATER_Z


def wupeng_boat(M, coll, cx, cy, rot=1.25, L=4.7, W=1.42, name='WupengBoat'):
    cr, sr = math.cos(rot), math.sin(rot)
    z0 = WATER_Z + 0.0

    def P(lx, ly, lz):
        return (cx + lx * cr - ly * sr, cy + lx * sr + ly * cr, z0 + lz)

    # ---------- 船壳 ----------
    ns = 15
    fracs = [-1.0, -0.93, -0.74, -0.42, 0.0, 0.42, 0.74, 0.93, 1.0]
    zf = [1.0, 0.74, 0.33, 0.04, -0.05, 0.04, 0.33, 0.74, 1.0]
    verts = []
    for i in range(ns):
        u = -1.0 + 2.0 * i / (ns - 1)
        x = u * L * 0.5
        hw = 0.5 * W * max(1.0 - u * u, 0.0) ** 0.52 + 0.065
        gun = 0.36 + 0.12 * u * u
        for f, q in zip(fracs, zf):
            z = -0.17 + (gun + 0.17) * q if q >= 0 else q * 0.4
            if q < 0:
                z = -0.17 + q
            verts.append(P(x, f * hw, z))
    faces = []
    nr = len(fracs)
    for i in range(ns - 1):
        for j in range(nr - 1):
            a = i * nr + j; b = (i + 1) * nr + j; c = (i + 1) * nr + j + 1; d = i * nr + j + 1
            faces.append((a, b, c, d))
    mesh_obj(name + '_hull', verts, faces, M['wood'], coll, smooth=True)

    # 舷边扶手（沿两舷的细木条）
    for sgn in (-1, 1):
        pts = []
        for i in range(ns):
            u = -1.0 + 2.0 * i / (ns - 1)
            hw = 0.5 * W * max(1.0 - u * u, 0.0) ** 0.52 + 0.065
            gun = 0.36 + 0.12 * u * u
            pts.append(P(u * L * 0.5, sgn * hw, gun + 0.015))
        tube(f'{name}_gun{sgn}', pts, 0.035, M['wood_warm'], coll, seg=6)

    # 船舱底板（局部四边形）
    fl = [P(-0.46 * L, -0.46 * W, 0.06), P(0.50 * L, -0.42 * W, 0.06),
          P(0.50 * L, 0.42 * W, 0.06), P(-0.46 * L, 0.46 * W, 0.06)]
    mesh_obj(name + '_deck', fl, [(0, 1, 2, 3)], M['wood_warm'], coll, smooth=False)

    # ---------- 乌篷（半圆竹席篷） ----------
    x0, x1 = -1.05, 0.62
    nx, na = 9, 11
    R = 0.56 * W * 0.86
    Hc = 0.82
    cverts = []
    for i in range(nx):
        t = i / (nx - 1)
        x = x0 + (x1 - x0) * t
        taper = 1.0 - 0.10 * abs(2 * t - 1) ** 2
        for j in range(na):
            th = math.pi * j / (na - 1)
            y = -R * taper * math.cos(th)
            z = 0.08 + Hc * taper * (math.sin(th) ** 0.85)
            cverts.append(P(x, y, z))
    cfaces = []
    for i in range(nx - 1):
        for j in range(na - 1):
            a = i * na + j; b = (i + 1) * na + j; c = (i + 1) * na + j + 1; d = i * na + j + 1
            cfaces.append((a, b, c, d))
    mesh_obj(name + '_canopy', cverts, cfaces, M['roof_thatch'], coll, smooth=True)
    # 篷骨（三道拱肋 + 顶脊）
    for xi in (x0 + 0.02, 0.5 * (x0 + x1), x1 - 0.02):
        pts = []
        tt = (xi - x0) / (x1 - x0)
        taper = 1.0 - 0.10 * abs(2 * tt - 1) ** 2
        for j in range(na):
            th = math.pi * j / (na - 1)
            pts.append(P(xi, -R * taper * math.cos(th), 0.085 + Hc * taper * (math.sin(th) ** 0.85)))
        tube(f'{name}_rib{xi:.2f}', pts, 0.024, M['wood_warm'], coll, seg=5)
    tube(name + '_ridge', [P(x0, 0, 0.085 + Hc * 0.95), P(0.5 * (x0 + x1), 0, 0.085 + Hc * 1.0), P(x1, 0, 0.085 + Hc * 0.95)], 0.020, M['wood_warm'], coll, seg=5)

    # ---------- 船头灯 ----------
    bx, by, bz = P(1.58, 0.0, 0.34)
    lathe(name + '_lantern', bx, by, [(0.035, bz + 0.02), (0.13, bz + 0.10), (0.15, bz + 0.24), (0.11, bz + 0.36), (0.04, bz + 0.40), (0.01, bz + 0.44)],
          M['lantern_amber'], coll, seg=10, smooth=True)
    tube(name + '_lanternpost', [P(1.58, 0, 0.30), P(1.58, 0, bz + 0.02 - z0 + 0.0)], 0.022, M['wood_warm'], coll, seg=5)

    # ---------- 船夫（斗笠、蓑衣、竹篙） ----------
    sx, sy, sz = P(-1.42, 0.10, 0.10)
    cyl(name + '_man_robe', sx, sy, sz, 0.165, 1.02, M['fabric_teal'], coll, seg=10, r_top=0.115)
    cyl(name + '_man_head', sx, sy, sz + 1.02, 0.095, 0.20, M['fabric_cream'], coll, seg=10, r_top=0.082)
    lathe(name + '_man_hat', sx, sy, [(0.36, sz + 1.30), (0.22, sz + 1.36), (0.10, sz + 1.42), (0.02, sz + 1.50)], M['roof_thatch'], coll, seg=14, smooth=True)
    tube(name + '_man_pole', [P(-1.25, 0.26, 1.55), P(-1.9, 0.42, 0.75), P(-2.7, 0.62, -0.26)], 0.020, M['wood'], coll, seg=6)
    return name


def hero_canopy(M, coll, cam_loc, cam_tgt, lens=44.0, aspect=16.0 / 9.0, tag='A', seed=9127):
    """主角机位前景垂柳压框：老枝横斜于画外上方，柳叶团与垂帘从画顶垂下约 1/4，两角垂得更低。"""
    import random
    from dg_plants import PLANT_TPL
    rng = random.Random(seed)
    L = Vector(cam_loc); T = Vector(cam_tgt)
    f = (T - L).normalized()
    up0 = Vector((0, 0, 1))
    r = f.cross(up0).normalized()
    u = r.cross(f).normalized()
    tanx = 0.5 * 36.0 / lens
    tany = tanx / aspect

    def W(d, sx, sy):
        return L + f * d + r * (sx * tanx * d) + u * (sy * tany * d)

    # 老枝：右上方横贯，左上角与右上角各垂一枝（都在 7-9m 外，叶影细碎不成大块）
    pts1 = [W(8.8, 1.36, 1.42), W(8.5, 0.92, 1.26), W(8.3, 0.36, 1.19), W(8.35, -0.18, 1.20), W(8.6, -0.76, 1.28), W(8.9, -1.16, 1.40)]
    pts2 = [W(7.8, -1.28, 1.22), W(7.5, -1.04, 0.98), W(7.2, -0.90, 0.78), W(7.0, -0.82, 0.60)]
    tube(f'HeroBough_{tag}_l', [tuple(p) for p in pts2], [0.058, 0.046, 0.035, 0.022], M['willow_trunk'], coll, seg=6)
    pts3 = [W(7.6, 1.26, 1.12), W(7.3, 1.04, 0.90), W(7.0, 0.90, 0.70)]
    tube(f'HeroBough_{tag}_r', [tuple(p) for p in pts3], [0.054, 0.040, 0.023], M['willow_trunk'], coll, seg=6)

    # 叶团：疏排沿画顶（中心在画外上方），两角补团，保证画面中心与亭顶通透
    tpl_c = PLANT_TPL['canopy_willow_fine']
    top = [(-1.10, 1.12, 8.0), (-0.74, 1.15, 7.9), (-0.37, 1.11, 8.1), (0.0, 1.16, 8.25),
           (0.37, 1.12, 8.1), (0.74, 1.14, 7.95), (1.10, 1.11, 8.0)]
    for i, (sx, sy, d) in enumerate(top):
        p = W(d, sx, sy)
        sc = rng.uniform(0.68, 0.86) if abs(sx) < 0.9 else rng.uniform(0.82, 0.98)
        inst_obj(f'HeroLeafT_{tag}_{i}', tpl_c, tuple(p), (sc * 1.20, sc * 1.05, sc * 0.64),
                 (rng.uniform(-0.25, 0.25), rng.uniform(-0.2, 0.2), rng.uniform(0, 6.28)), coll)
    corners = [(-1.06, 0.78, 6.8), (-1.14, 0.50, 6.9), (1.04, 0.80, 6.7), (1.12, 0.52, 6.9)]
    for i, (sx, sy, d) in enumerate(corners):
        p = W(d, sx, sy)
        sc = rng.uniform(0.50, 0.62)
        inst_obj(f'HeroLeafC_{tag}_{i}', tpl_c, tuple(p), (sc * 1.25, sc * 1.05, sc * 0.70),
                 (rng.uniform(-0.3, 0.3), rng.uniform(-0.2, 0.2), rng.uniform(0, 6.28)), coll)

    # 短垂帘：中段短、渐向两侧加长，最外两缕长垂作侧框
    tpl_s = PLANT_TPL['willow_curtain_fine']
    xs = [-1.02, -0.88, -0.70, -0.48, -0.22, 0.0, 0.22, 0.48, 0.70, 0.88, 1.02]
    for i, sx in enumerate(xs):
        edge = abs(sx)
        d = 7.9 + rng.uniform(-0.3, 0.3) + (0.45 if edge < 0.8 else 0.0)
        sy = 1.17 - 0.04 * rng.random()
        p = W(d, sx + rng.uniform(-0.03, 0.03), sy)
        if edge < 0.6:
            zs = rng.uniform(0.46, 0.66)
        elif edge < 0.85:
            zs = rng.uniform(0.80, 1.10)
        else:
            zs = rng.uniform(1.30, 1.70)
        inst_obj(f'HeroCurtain_{tag}_{i}', tpl_s, tuple(p), (rng.uniform(0.95, 1.18), rng.uniform(0.95, 1.18), zs),
                 (rng.uniform(-0.06, 0.06), rng.uniform(-0.06, 0.06), rng.uniform(0, 6.28)), coll)
        # 细枝梗：只在两侧长垂帘处补极细枝梗，避免悬浮叶串（中段不挂黑线）
        if edge > 0.7:
            clen = 1.40 * zs
            tw = [tuple(p), tuple(p + Vector((0.04, -0.02, -0.38 * clen))), tuple(p + Vector((-0.03, 0.02, -0.72 * clen))), tuple(p + Vector((0.02, 0.0, -clen)))]
            tube(f'HeroTwig_{tag}_{i}', tw, [0.0055, 0.0042, 0.003, 0.0018], M['willow_trunk'], coll, seg=4)
    return len(top) + len(corners) + len(xs)
