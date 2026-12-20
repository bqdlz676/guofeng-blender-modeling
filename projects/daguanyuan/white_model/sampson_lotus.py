# -*- coding: utf-8 -*-
"""白模荷塘补全：重瓣荷花、花苞、莲蓬、出水立叶与岸边芦苇丛。
为什么：此前荷塘只有 104 片平铺睡莲叶，没有一朵花、没有立叶、岸边也没有芦苇，水面层次是空的；
本模块直接在已有睡莲叶之间布花茎、立叶，在岸线补芦苇丛，全部是新增物件，不改变原有水面与叶盘。
适用条件：Pad_/PadFg_ 睡莲叶对象已由 rebuild_sampson_wm.py 生成；shore_y/terrain_z 用于芦苇落地。
"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix


def _merge(src, dst):
    me = bpy.data.meshes.new('tmp'); src.to_mesh(me); src.free()
    dst.from_mesh(me); bpy.data.meshes.remove(me)


def _tube(bm, a, b, r1, r2, segs=6):
    a = Vector(a); b = Vector(b); d = b - a; L = d.length
    if L < 1e-5: return
    m = bmesh.new(); bmesh.ops.create_cone(m, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=L)
    rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
    mat = Matrix.Translation((a + b) * 0.5) @ rot
    bmesh.ops.transform(m, matrix=mat, verts=m.verts); _merge(m, bm)


def _sphere(bm, loc, radii, segs=8, rings=5):
    m = bmesh.new(); bmesh.ops.create_uvsphere(m, u_segments=segs, v_segments=rings, radius=1.0)
    bmesh.ops.scale(m, vec=radii, verts=m.verts); bmesh.ops.translate(m, vec=loc, verts=m.verts); _merge(m, bm)


def _add_petal(bm, base, az, tilt, L, W, cup=0.35, curl=0.10, ns=6, nt=4):
    """一片荷花花瓣：沿方位 az、从竖直向 tilt 倾斜展开，内凹带尖。"""
    ca, sa = math.cos(az), math.sin(az)
    verts = []
    for i in range(ns + 1):
        s = i / ns
        wid = 0.5 * W * (math.sin(math.pi * min(1.0, 0.08 + 0.9 * s)) ** 0.62) * (1.0 - 0.18 * s * s)
        rad = math.sin(tilt) * L * s + 0.035 * math.sin(math.pi * s)
        zz = math.cos(tilt) * L * s + curl * math.sin(math.pi * s) - 0.06 * s * s * (1 if tilt > 0.9 else 0.3)
        for j in range(nt + 1):
            u = -1.0 + 2.0 * j / nt
            lat = u * wid
            # 花瓣两侧向上兜起形成杯状，中脉略凹
            zc = zz + cup * (u * u) * wid * 1.5 * math.sin(math.pi * s)
            x = base[0] + ca * rad - sa * lat
            y = base[1] + sa * rad + ca * lat
            verts.append((x, y, base[2] + zc))
    faces = []
    for i in range(ns):
        for j in range(nt):
            a = i * (nt + 1) + j; b = a + 1; c = a + nt + 2; d = a + nt + 1
            faces.append((a, b, c, d))
    return verts, faces


def _merge_patch(bm, verts, faces):
    me = bpy.data.meshes.new('tmp'); me.from_pydata(verts, [], faces); me.update()
    for p in me.polygons: p.use_smooth = True
    bm.from_mesh(me); bpy.data.meshes.remove(me)


def _flower(bm, x, y, zwater, H, R, rng, kind='flower'):
    # 茎（三段微弯）
    top = Vector((x + rng.uniform(-.08, .08), y + rng.uniform(-.06, .06), zwater + H))
    p0 = Vector((x, y, zwater - 0.05)); p1 = Vector((x + rng.uniform(-.05, .05), y + rng.uniform(-.03, .03), zwater + H * 0.52))
    _tube(bm, p0, p1, 0.015, 0.012, 6); _tube(bm, p1, top, 0.012, 0.011, 6)
    if kind == 'pod':
        # 莲蓬：倒圆锥莲房＋顶面莲子凸起
        base = top
        _tube(bm, base, base + Vector((0, 0, 0.045)), 0.026, 0.060, 9)
        _sphere(bm, base + Vector((0, 0, 0.050)), (0.060, 0.060, 0.018), 10, 4)
        for k in range(7):
            a = math.tau * k / 7; rr = 0.034
            _sphere(bm, base + Vector((rr * math.cos(a), rr * math.sin(a), 0.068)), (0.011, 0.011, 0.010), 6, 4)
        # 残存花蕊围一圈
        for k in range(12):
            a = math.tau * k / 12
            _tube(bm, base + Vector((0.050 * math.cos(a), 0.050 * math.sin(a), 0.022)),
                  base + Vector((0.078 * math.cos(a), 0.078 * math.sin(a), 0.055)), 0.004, 0.002, 4)
        return
    if kind == 'bud':
        # 花苞：三层合拢花瓣＋外萼片
        base = top + Vector((0, 0, 0.015))
        for layer, (tilt, L, W, cnt, off) in enumerate([(0.32, 0.19, 0.10, 3, 0.0), (0.18, 0.22, 0.085, 3, math.pi / 3), (0.07, 0.24, 0.065, 3, 2 * math.pi / 3)]):
            for k in range(cnt):
                az = math.tau * k / cnt + off + rng.uniform(-.06, .06)
                v, f = _add_petal(bm, (base.x, base.y, base.z), az, tilt, L * R, W * R, cup=0.75, curl=0.03)
                _merge_patch(bm, v, f)
        for k in range(2):
            az = math.pi * k + rng.uniform(-0.2, 0.2)
            v, f = _add_petal(bm, (base.x, base.y, base.z - 0.02), az, 0.95, 0.13 * R, 0.075 * R, cup=0.5, curl=0.05)
            _merge_patch(bm, v, f)
        return
    # 盛开荷花：外、中、内三层花瓣 + 莲蓬 + 花蕊
    base = top + Vector((0, 0, 0.02))
    layers = [(1.18, 0.215, 0.135, 8, 0.0, 0.30, 0.10),
              (0.86, 0.225, 0.120, 8, math.pi / 8, 0.42, 0.12),
              (0.55, 0.200, 0.098, 7, 0.0, 0.60, 0.10),
              (0.28, 0.155, 0.072, 6, math.pi / 6, 0.80, 0.06)]
    for tilt, L, W, cnt, off, cup, curl in layers:
        for k in range(cnt):
            az = math.tau * k / cnt + off + rng.uniform(-.07, .07)
            v, f = _add_petal(bm, (base.x, base.y, base.z), az, tilt * (0.92 + rng.uniform(-.04, .06)), L * R, W * R, cup=cup, curl=curl)
            _merge_patch(bm, v, f)
    # 花心莲蓬
    _tube(bm, base, base + Vector((0, 0, 0.045)), 0.030 * R, 0.052 * R, 9)
    _sphere(bm, base + Vector((0, 0, 0.048)), (0.050 * R, 0.050 * R, 0.018 * R), 9, 4)
    for k in range(9):
        a = math.tau * k / 9; rr = 0.028 * R
        _sphere(bm, base + Vector((rr * math.cos(a), rr * math.sin(a), 0.064)), (0.010, 0.010, 0.009), 5, 3)
    for k in range(18):
        a = math.tau * k / 18 + rng.uniform(-.1, .1)
        _tube(bm, base + Vector((0.042 * R * math.cos(a), 0.042 * R * math.sin(a), 0.010)),
              base + Vector((0.088 * R * math.cos(a), 0.088 * R * math.sin(a), 0.085 + rng.uniform(-.01, .02))), 0.005 * R, 0.003 * R, 4)


def _raised_leaf(bm, x, y, zwater, H, R, rng):
    top = Vector((x + rng.uniform(-0.06, 0.06), y + rng.uniform(-0.05, 0.05), zwater + H))
    # 叶柄
    _tube(bm, (x, y, zwater - 0.04), (top.x, top.y, top.z), 0.016, 0.012, 6)
    # 叶面：圆盾形，中心微凹，边缘波状上卷，径向叶脉起伏
    ns, nt = 5, 28
    ph = rng.uniform(0, 6.28); tiltx = rng.uniform(-0.14, 0.14); tilty = rng.uniform(-0.14, 0.14)
    verts = [(top.x, top.y, top.z + 0.025)]
    for i in range(1, ns + 1):
        rr = i / ns
        for j in range(nt):
            a = math.tau * j / nt
            edgew = 1.0 + 0.055 * math.sin(5 * a + ph)
            r = R * rr * edgew
            z = 0.075 * (rr ** 2.4) + 0.035 * math.sin(7 * a + ph) * (rr ** 3) + 0.010 * math.cos(14 * a + ph) * rr
            px = r * math.cos(a) * math.cos(tilty); py = r * math.sin(a) * math.cos(tiltx)
            pz = z + r * (math.sin(tiltx) * math.sin(a) + math.sin(tilty) * math.cos(a))
            verts.append((top.x + px, top.y + py, top.z + pz))
    faces = []
    for j in range(nt):
        faces.append((0, 1 + j, 1 + (j + 1) % nt))
    for i in range(1, ns):
        a0 = 1 + (i - 1) * nt; b0 = 1 + i * nt
        for j in range(nt):
            k = (j + 1) % nt
            faces.append((a0 + j, b0 + j, b0 + k, a0 + k))
    _merge_patch(bm, verts, faces)


def _reed_clump(bm, x, y, zbase, rng, scale=1.0):
    n = rng.randint(8, 12)
    for i in range(n):
        bx = x + rng.uniform(-0.65, 0.65) * scale; by = y + rng.uniform(-0.45, 0.45) * scale
        H = rng.uniform(1.55, 2.45) * scale
        lean = Vector((rng.uniform(-0.28, 0.28), rng.uniform(-0.22, 0.22), 1.0)).normalized()
        p0 = Vector((bx, by, zbase - 0.05)); p1 = p0 + lean * H * 0.52; p2 = p0 + lean * H + Vector((lean.x * 0.28, lean.y * 0.28, 0))
        _tube(bm, p0, p1, 0.016 * scale, 0.011 * scale, 5)
        _tube(bm, p1, p2, 0.011 * scale, 0.006 * scale, 5)
        # 叶：每株 2 片长披针形叶，向外下垂
        for lf in range(2):
            a = rng.uniform(0, 6.28); t0 = rng.uniform(0.30, 0.58)
            base = p0 + lean * H * t0
            L = rng.uniform(0.55, 0.95) * scale; w = rng.uniform(0.045, 0.070) * scale
            dirv = Vector((math.cos(a), math.sin(a), 0.35 + rng.uniform(-0.2, .2))).normalized()
            side = Vector((-math.sin(a), math.cos(a), 0.0))
            segs = 7; verts = []; faces = []
            for s_i in range(segs + 1):
                s = s_i / segs
                ww = w * (math.sin(math.pi * (0.08 + 0.9 * s)) ** 0.55) * (1 - 0.25 * s)
                center = base + dirv * L * s + Vector((0, 0, 0.16 * s - 0.55 * L * s * s))
                for u in (-1.0, 0.0, 1.0):
                    # 中脉上拱，两侧下垂
                    p = center + side * (u * ww) + Vector((0, 0, 0.035 * (1 - abs(u)) * math.sin(math.pi * s)))
                    verts.append((p.x, p.y, p.z))
            for s_i in range(segs):
                a0 = s_i * 3; b0 = (s_i + 1) * 3
                faces.append((a0, b0, b0 + 1, a0 + 1)); faces.append((a0 + 1, b0 + 1, b0 + 2, a0 + 2))
            _merge_patch(bm, verts, faces)
        # 芦花：顶生羽状穗，5 股细枝带小穗
        if rng.random() < 0.78:
            tip = p2 + Vector((lean.x * 0.15, lean.y * 0.15, 0.0))
            axis = Vector((lean.x, lean.y, 1.0)).normalized()
            for st in range(5):
                a = math.tau * st / 5 + rng.uniform(-.4, .4)
                r = rng.uniform(0.06, 0.13) * scale
                e0 = p2 - axis * 0.03
                e2 = p2 + axis * rng.uniform(0.22, 0.34) * scale + Vector((math.cos(a) * r, math.sin(a) * r * 0.6, 0))
                e1 = (e0 + e2) * 0.5 + Vector((math.cos(a) * r * 0.5, math.sin(a) * r * 0.5, 0))
                _tube(bm, e0, e1, 0.010 * scale, 0.007 * scale, 4)
                _tube(bm, e1, e2, 0.007 * scale, 0.002 * scale, 4)
                _sphere(bm, e2, (0.022 * scale, 0.022 * scale, 0.045 * scale), 5, 3)


def build_lotus(col, clay, shore_y, terrain_z):
    # 1) 从已有睡莲叶对象取位置，花、苞、莲蓬、立叶错落插在叶间
    pads = [(o.location.x, o.location.y, o.location.z) for o in bpy.data.objects if o.name.startswith('Pad')]
    rng = random.Random(77)
    rng.shuffle(pads)
    used = []

    def pick(spacing=0.95):
        for i, p in enumerate(pads):
            if p[2] > 0.1: continue
            if any((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 < spacing * spacing for q in used): continue
            used.append(p); return p
        return None

    bm_l = bmesh.new()
    for k in range(16):
        p = pick(1.05)
        if not p: break
        _flower(bm_l, p[0] + rng.uniform(-.18, .18), p[1] + rng.uniform(-.18, .18), 0.015,
                rng.uniform(0.42, 0.86), rng.uniform(0.92, 1.12), rng, 'flower')
    for k in range(12):
        p = pick(0.85)
        if not p: break
        _flower(bm_l, p[0] + rng.uniform(-.15, .15), p[1] + rng.uniform(-.15, .15), 0.015,
                rng.uniform(0.45, 0.95), rng.uniform(0.85, 1.05), rng, 'bud')
    for k in range(8):
        p = pick(0.85)
        if not p: break
        _flower(bm_l, p[0] + rng.uniform(-.15, .15), p[1] + rng.uniform(-.15, .15), 0.015,
                rng.uniform(0.34, 0.64), rng.uniform(0.95, 1.15), rng, 'pod')
    for k in range(14):
        p = pick(0.95)
        if not p: break
        _raised_leaf(bm_l, p[0] + rng.uniform(-.25, .25), p[1] + rng.uniform(-.25, .25), 0.015,
                     rng.uniform(0.30, 0.68), rng.uniform(0.36, 0.56), rng)
    me = bpy.data.meshes.new('Lotus_Flowers_Leaves'); bm_l.to_mesh(me); bm_l.free(); me.materials.append(clay)
    col.objects.link(bpy.data.objects.new('Lotus_Flowers_Leaves', me))
    print('LOTUS bloom/bud/pod/leaf/ 50 + pads', len(pads), 'verts', len(me.vertices))

    # 2) 岸线芦苇丛
    bm_r = bmesh.new()
    clumps = 0
    for x in [-39.5, -33.5, -28.0, -22.5, -17.5, -13.0, 13.0, 17.5, 22.5, 28.0, 33.5, 39.5]:
        for rep in range(2):
            xx = x + rng.uniform(-1.6, 1.6)
            yy = shore_y(xx) + rng.uniform(0.45, 2.1)
            zz = terrain_z(xx, yy)
            if zz < 0.02: continue
            _reed_clump(bm_r, xx, yy, zz, rng, scale=rng.uniform(0.9, 1.15))
            clumps += 1
    # 前景两座树岛边缘也补小丛芦苇，压住画面左右下角
    for cx, cy in [(-19.0, -22.0), (19.5, -22.5)]:
        for dx, dy in [(-2.8, 1.1), (2.6, 0.8)]:
            xx, yy = cx + dx, cy + dy
            zz = terrain_z(xx, yy)
            if zz < 0.0: zz = 0.0
            _reed_clump(bm_r, xx, yy, zz, rng, scale=rng.uniform(0.72, 0.9)); clumps += 1
    me2 = bpy.data.meshes.new('Reed_Clumps'); bm_r.to_mesh(me2); bm_r.free(); me2.materials.append(clay)
    col.objects.link(bpy.data.objects.new('Reed_Clumps', me2))
    print('REEDS clumps', clumps, 'verts', len(me2.vertices))