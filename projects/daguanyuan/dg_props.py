# -*- coding: utf-8 -*-
"""大观园点景陈设：乌篷船、船夫、船灯。"""
import math
from mathutils import Vector
from dg_core import mesh_obj, box, cyl, lathe, tube, inst_obj
from dg_nature import WATER_Z


def wupeng_boat(M, coll, cx, cy, rot=1.25, L=4.7, W=1.42, name='WupengBoat'):
    """乌篷画舫：壳板+舷板压条+龙骨肋+竹编篷+卷帘+船头灯+桨橹+鱼篓陶罐+细致船夫。
    尺度单位米；局部 x 沿船身，+x 为船头。"""
    cr, sr = math.cos(rot), math.sin(rot)
    z0 = WATER_Z + 0.0

    def P(lx, ly, lz):
        return (cx + lx * cr - ly * sr, cy + lx * sr + ly * cr, z0 + lz)

    def hull_hw(u):
        return 0.5 * W * max(1.0 - u * u, 0.0) ** 0.72 + 0.040

    def hull_pt(u, f, q):
        gun = 0.31 + 0.30 * u ** 4          # 船腰低、首尾高翘的江南画舫侧影
        return P(u * L * 0.5, f * hull_hw(u), -0.17 + (gun + 0.17) * q)

    # ---------- 船壳 ----------
    ns = 21
    fracs = [-1.0, -0.93, -0.74, -0.42, 0.0, 0.42, 0.74, 0.93, 1.0]
    zf = [1.0, 0.74, 0.33, 0.04, -0.05, 0.04, 0.33, 0.74, 1.0]
    verts = []
    for i in range(ns):
        u = -1.0 + 2.0 * i / (ns - 1)
        x = u * L * 0.5
        hw = hull_hw(u)
        gun = 0.31 + 0.30 * u ** 4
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
    mesh_obj(name + '_hull', verts, faces, M['wood_warm'], coll, smooth=True)

    # 舷边扶手（沿两舷的细木条）+ 壳板压条（水线/舷侧两道）
    for sgn in (-1, 1):
        pts = [hull_pt(-1.0 + 2.0 * i / (ns - 1), sgn * 1.0, 1.0) for i in range(ns)]
        tube(f'{name}_gun{sgn}', [(p[0], p[1], p[2] + 0.015) for p in pts], 0.038, M['wood_warm'], coll, seg=7)
        for si, q in enumerate((0.20, 0.56)):
            pts2 = [hull_pt(-1.0 + 2.0 * i / (ns - 1), sgn * 0.78, q) for i in range(ns)]
            tube(f'{name}_strake{sgn}_{si}', pts2, 0.020, M['wood_warm'] if si == 1 else M['wood'], coll, seg=5)
    # 舷侧横向木板缝（浅色细线，让侧影在逆光里读出船板而非黑盒）
    for si, q in enumerate((0.34, 0.48, 0.62, 0.76)):
        for sgn in (-1, 1):
            pts3 = [hull_pt(-1.0 + 2.0 * i / (ns - 1), sgn * 0.995, q) for i in range(ns)]
            tube(f'{name}_plank{si}_{sgn}', [(p[0], p[1], p[2] + 0.012) for p in pts3], 0.010,
                 M['wood_warm'] if si % 2 else M['wood'], coll, seg=4)
    # 首尾翘起的雕花船桩（小弯柱）
    for uu, nn in ((0.985, 'bow'), (-0.985, 'stern')):
        tube(f'{name}_{nn}post', [P(uu * L * 0.5, 0.0, 0.22), P(uu * L * 0.53, 0.0, 0.55), P(uu * L * 0.56, 0.0, 0.80)],
             [0.048, 0.036, 0.020], M['wood_warm'], coll, seg=6)
    # 肋骨（船壳内侧五道横材，自舷边压到船底）
    for i, u in enumerate((-0.62, -0.30, 0.0, 0.28, 0.55)):
        pts = [P(u * L * 0.5, -1.02 * hull_hw(u), 0.31 + 0.24 * u ** 4),
               P(u * L * 0.5, -0.62 * hull_hw(u), 0.06),
               P(u * L * 0.5, 0.0, 0.035),
               P(u * L * 0.5, 0.62 * hull_hw(u), 0.06),
               P(u * L * 0.5, 1.02 * hull_hw(u), 0.31 + 0.24 * u ** 4)]
        tube(f'{name}_rib{i}', pts, 0.026, M['wood'], coll, seg=5)

    # 船舱底板 + 板缝
    fl = [P(-0.46 * L, -0.46 * W, 0.06), P(0.50 * L, -0.42 * W, 0.06),
          P(0.50 * L, 0.42 * W, 0.06), P(-0.46 * L, 0.46 * W, 0.06)]
    mesh_obj(name + '_deck', fl, [(0, 1, 2, 3)], M['wood'], coll, smooth=False)
    for k, fy in enumerate((-0.30, -0.15, 0.0, 0.15, 0.30)):
        tube(f'{name}_deckseam{k}', [P(-0.45 * L, fy * W, 0.068), P(0.49 * L, fy * W, 0.068)], 0.011, M['wood'], coll, seg=4)
    # 座板/矮几与茶具
    box(name + '_bench', *P(0.55, 0.0, 0.065)[:2], z0 + 0.065, 0.34, 0.72, 0.050, M['wood'], coll, rot=rot)
    lathe(name + '_teapot', *P(0.55, -0.10, 0.12)[:2], [(0.065, z0 + 0.12), (0.085, z0 + 0.19), (0.070, z0 + 0.26), (0.035, z0 + 0.30), (0.018, z0 + 0.315)], M['ceramic'], coll, seg=9, smooth=True)
    cyl(name + '_cup1', P(0.52, 0.14, 0.12)[0], P(0.52, 0.14, 0.12)[1], z0 + 0.12, 0.036, 0.055, M['fabric_cream'], coll, seg=8)

    # ---------- 乌篷（半圆竹席篷，更加密实的肋与编条） ----------
    x0, x1 = -1.02, 0.58
    nx, na = 11, 15
    R = 0.56 * W * 0.82
    Hc = 0.72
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
    # 篷骨（七道拱肋）
    for ri, xi in enumerate([x0 + (x1 - x0) * k / 6.0 for k in range(7)]):
        pts = []
        tt = (xi - x0) / (x1 - x0)
        taper = 1.0 - 0.10 * abs(2 * tt - 1) ** 2
        for j in range(na):
            th = math.pi * j / (na - 1)
            pts.append(P(xi, -R * taper * math.cos(th) * 1.012, 0.085 + Hc * taper * (math.sin(th) ** 0.85) * 1.012))
        tube(f'{name}_arc{ri}', pts, 0.023, M['wood_warm'], coll, seg=5)
    # 纵向编条（竹篾压条五道）
    for th in (0.18 * math.pi, 0.34 * math.pi, 0.5 * math.pi, 0.66 * math.pi, 0.82 * math.pi):
        pts = []
        for k in range(11):
            tt = k / 10.0; x = x0 + (x1 - x0) * tt
            taper = 1.0 - 0.10 * abs(2 * tt - 1) ** 2
            pts.append(P(x, -R * taper * math.cos(th) * 1.02, 0.085 + Hc * taper * (math.sin(th) ** 0.85) * 1.02))
        tube(f'{name}_weave{th:.2f}', pts, 0.014, M['wood_warm'], coll, seg=5)
    tube(name + '_ridge', [P(x0, 0, 0.085 + Hc * 0.95), P(0.5 * (x0 + x1), 0, 0.085 + Hc * 1.0), P(x1, 0, 0.085 + Hc * 0.95)], 0.024, M['wood_warm'], coll, seg=6)
    # 船头卷起的竹帘（米色卷轴，给画面一点亮色）
    tube(name + '_roll', [P(x1 + 0.06, -R * 0.66, 0.60), P(x1 + 0.06, 0.0, 0.65), P(x1 + 0.06, R * 0.66, 0.60)], 0.055, M['fabric_cream'], coll, seg=8)

    # ---------- 船头灯：弯挑杆 + 灯笼 + 红穗 ----------
    bx, by, bz = P(1.62, 0.0, 0.36)
    tube(name + '_lanternpost', [P(1.52, 0.0, 0.26), P(1.62, 0.0, 0.72), P(1.58, 0.0, 1.00), P(1.42, 0.0, 1.18), P(1.30, 0.0, 1.17)], 0.024, M['wood_warm'], coll, seg=6)
    lx, ly, lz = P(1.30, 0.0, 0.72)
    tube(name + '_lantie', [P(1.30, 0.0, 1.17), P(1.30, 0.0, 1.03)], 0.009, M['wood'], coll, seg=4)
    lathe(name + '_lantern', lx, ly, [(0.040, lz + 0.02), (0.120, lz + 0.08), (0.160, lz + 0.19), (0.145, lz + 0.31), (0.098, lz + 0.40), (0.044, lz + 0.44)],
          M['lantern_amber'], coll, seg=14, smooth=True)
    cyl(name + '_lancap_t', lx, ly, lz + 0.44, 0.048, 0.030, M['wood'], coll, seg=10)
    cyl(name + '_lancap_b', lx, ly, lz + 0.01, 0.050, 0.030, M['wood'], coll, seg=10)
    tube(name + '_tassel', [(lx, ly - 0.01, lz + 0.00), (lx - 0.01, ly - 0.02, lz - 0.17)], [0.017, 0.030], M['fabric_red'], coll, seg=6)

    # ---------- 船尾橹 / 桨 ----------
    tube(name + '_oar', [P(-1.15, 0.46, 0.86), P(-2.05, 0.64, 0.42), P(-3.0, 0.82, -0.18)], [0.030, 0.026, 0.022], M['wood_warm'], coll, seg=6)
    # 橹板（扁平叶片）
    blade = [P(-2.72, 0.78, 0.02), P(-2.74, 0.92, 0.03), P(-3.34, 0.96, -0.28), P(-3.30, 0.80, -0.30)]
    mesh_obj(name + '_oarblade', blade, [(0, 1, 2, 3)], M['wood_warm'], coll, smooth=False)
    cyl(name + '_oarpin', P(-1.25, 0.48, 0.36)[0], P(-1.25, 0.48, 0.36)[1], z0 + 0.36, 0.045, 0.34, M['wood'], coll, seg=7)

    # ---------- 鱼篓与陶罐（生活道具） ----------
    px, py, pz = P(0.86, -0.36, 0.07)
    lathe(name + '_basket', px, py, [(0.13, pz), (0.19, pz + 0.10), (0.20, pz + 0.26), (0.17, pz + 0.36), (0.18, pz + 0.40)], M['roof_thatch'], coll, seg=12, smooth=True)
    px2, py2, pz2 = P(0.82, 0.40, 0.07)
    lathe(name + '_jar', px2, py2, [(0.08, pz2), (0.13, pz2 + 0.10), (0.14, pz2 + 0.22), (0.09, pz2 + 0.30), (0.10, pz2 + 0.34)], M['ceramic'], coll, seg=12, smooth=True)
    # 斗笠一顶搁在船板
    hx, hy, hz = P(0.30, 0.38, 0.07)
    lathe(name + '_sparehat', hx, hy, [(0.30, hz + 0.01), (0.20, hz + 0.09), (0.09, hz + 0.15), (0.015, hz + 0.20)], M['roof_thatch'], coll, seg=14, smooth=True)

    # ---------- 船夫：长衫、腰带、双臂握篙、斗笠、布鞋 ----------
    bx0, by0, bz0 = P(-1.34, 0.06, 0.10)
    # 袍身（带下摆外张与腰带收束）
    lathe(name + '_man_robe', bx0, by0, [(0.235, bz0 + 0.00), (0.215, bz0 + 0.16), (0.185, bz0 + 0.46), (0.165, bz0 + 0.78),
                                          (0.175, bz0 + 0.94), (0.215, bz0 + 1.04), (0.150, bz0 + 1.13), (0.085, bz0 + 1.18)],
          M['fabric_teal'], coll, seg=14, smooth=True)
    # 腰带
    cyl(name + '_man_belt', bx0, by0, bz0 + 0.80, 0.176, 0.075, M['fabric_cream'], coll, seg=14)
    # 脖颈与头
    cyl(name + '_man_neck', bx0, by0, bz0 + 1.15, 0.060, 0.10, M['fabric_cream'], coll, seg=10)
    lathe(name + '_man_head', bx0, by0, [(0.070, bz0 + 1.22), (0.105, bz0 + 1.29), (0.108, bz0 + 1.38), (0.090, bz0 + 1.45), (0.045, bz0 + 1.50)], M['fabric_cream'], coll, seg=12, smooth=True)
    lathe(name + '_man_hair', bx0 - 0.01, by0 - 0.015, [(0.090, bz0 + 1.445), (0.078, bz0 + 1.495), (0.040, bz0 + 1.53), (0.02, bz0 + 1.55)], M['wood'], coll, seg=10, smooth=True)
    # 斗笠两层（帽檐微垂 + 顶锥）
    lathe(name + '_man_hat', bx0, by0, [(0.48, bz0 + 1.405), (0.38, bz0 + 1.47), (0.26, bz0 + 1.55), (0.12, bz0 + 1.63), (0.02, bz0 + 1.69)], M['roof_thatch'], coll, seg=18, smooth=True)
    lathe(name + '_man_hatrim', bx0, by0, [(0.50, bz0 + 1.385), (0.455, bz0 + 1.43), (0.39, bz0 + 1.475)], M['wood_warm'], coll, seg=18, smooth=True)
    # 双臂：宽袖筒从肩斜向前握篙
    sh_l = P(-1.24, 0.22, 0.10 + 1.02); sh_r = P(-1.42, 0.22, 1.02)
    hd_l = P(-1.18, 0.34, 0.96); hd_r = P(-1.42, 0.34, 0.88)
    tube(name + '_sleeveL', [sh_l, P(-1.20, 0.29, 1.02), hd_l], [0.095, 0.086, 0.062], M['fabric_teal'], coll, seg=8)
    tube(name + '_sleeveR', [sh_r, P(-1.37, 0.29, 0.96), hd_r], [0.095, 0.086, 0.062], M['fabric_teal'], coll, seg=8)
    lathe(name + '_handL', *hd_l[:2], [(0.050, hd_l[2] - 0.02), (0.056, hd_l[2] + 0.02), (0.040, hd_l[2] + 0.07)], M['fabric_cream'], coll, seg=8, smooth=True)
    lathe(name + '_handR', *hd_r[:2], [(0.050, hd_r[2] - 0.02), (0.056, hd_r[2] + 0.02), (0.040, hd_r[2] + 0.07)], M['fabric_cream'], coll, seg=8, smooth=True)
    # 竹篙穿过双手插入水中
    tube(name + '_man_pole', [P(-1.05, 0.28, 1.62), P(-1.20, 0.33, 1.05), P(-1.48, 0.35, 0.0), P(-1.86, 0.50, -0.62)], 0.024, M['bamboo_culm'], coll, seg=6)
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
    # 第四轮：中央留出天窗（露晚霞与云层），只保留两角与左侧一小团压顶，主镜上方不再糊满叶子
    top = [(-1.10, 1.12, 8.0), (-0.74, 1.16, 7.9), (-0.30, 1.27, 8.25),
           (0.74, 1.15, 7.95), (1.10, 1.11, 8.0)]
    for i, (sx, sy, d) in enumerate(top):
        p = W(d, sx, sy)
        sc = rng.uniform(0.52, 0.62) if sx == -0.30 else (rng.uniform(0.68, 0.86) if abs(sx) < 0.9 else rng.uniform(0.82, 0.98))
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
    xs = [-1.02, -0.88, -0.70, -0.48, 0.48, 0.70, 0.88, 1.02]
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


def add_koi(M, coll, spots, name='Koi'):
    """水面锦鲤：细长纺锤身 + 分叉尾鳍，橙白两色，贴水面游动（第四轮）。"""
    import random
    rng = random.Random(5151)
    for i, (x, y, ang) in enumerate(spots):
        mat = M['koi_orange'] if i % 3 != 1 else M['koi_white']
        L = rng.uniform(0.56, 0.78)
        bend = rng.uniform(-0.55, 0.55)
        ca, sa = math.cos(ang), math.sin(ang)
        pts = []
        for k in range(7):
            t = k / 6.0
            lx = (t - 0.5) * L
            ly = math.sin(t * math.pi) * bend * L * 0.16
            pts.append((x + lx * ca - ly * sa, y + lx * sa + ly * ca, WATER_Z + 0.060 + 0.040 * math.sin(t * math.pi)))
        radii = [0.012, 0.048, 0.072, 0.068, 0.052, 0.030, 0.010]
        tube(f'{name}_{i}_body', pts, radii, mat, coll, seg=7)
        # 尾鳍：尾端后两片薄三角
        tx, ty = pts[-1][0], pts[-1][1]
        zt = WATER_Z + 0.064
        tail = [(tx, ty, zt),
                (tx + (0.15 * L) * ca - (0.17 * L) * sa, ty + (0.15 * L) * sa + (0.17 * L) * ca, zt - 0.004),
                (tx + (0.24 * L) * ca, ty + (0.24 * L) * sa, zt),
                (tx + (0.15 * L) * ca + (0.17 * L) * sa, ty + (0.15 * L) * sa - (0.17 * L) * ca, zt - 0.004)]
        mesh_obj(f'{name}_{i}_tail', tail, [(0, 1, 2, 3)], mat, coll)
        # 背鳍小三角
        mx, my, mz = pts[3]
        fin = [(mx - 0.14 * ca, my - 0.14 * sa, mz + 0.03), (mx + 0.18 * ca, my + 0.18 * sa, mz + 0.03),
               (mx + 0.02 * ca, my + 0.02 * sa, mz + 0.14)]
        mesh_obj(f'{name}_{i}_fin', fin, [(0, 1, 2)], mat, coll)


def add_birds(M, coll, specs, name='Bird'):
    """远处归鸟：几笔 V 形剪影掠过晚霞，为静态山水添一口气（第四轮）。"""
    for i, (x, y, z, span, ang, tilt) in enumerate(specs):
        c, s = math.cos(ang), math.sin(ang)
        # 两翼各两段折线，形成有弯度的 V
        w = [(-span * 0.5, 0.0, 0.0), (-span * 0.22, 0.0, span * 0.14), (0.0, 0.0, 0.0),
             (span * 0.22, 0.0, span * 0.14), (span * 0.5, 0.0, 0.0)]
        pts = [(x + px * c, y + px * s, z + pz + px * tilt) for px, py, pz in w]
        # 每段做细长三角（宽度向两端收尖），用两片翼面
        for sgn in (-1, 1):
            verts = []
            for k, (px, py, pz) in enumerate(w):
                off = (0.035 * span) * math.sin(math.pi * k / 4.0)
                verts.append((px * c - sgn * off * s, px * s + sgn * off * c, pz - abs(px) * tilt))
            vs = [(x + vx, y + vy, z + vz) for vx, vy, vz in verts]
            faces = [(0, 1, 2), (2, 3, 4)]
            mesh_obj(f'{name}_{i}_{sgn}', vs, faces, M['bird'], coll)
