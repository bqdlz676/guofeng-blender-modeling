# v95: 重做湖面荷叶——尺寸收敛到叶半径 0.20~0.38m（直径 0.40~0.76m），
# 不再用大尺度星形放射盘：改为微凹浅碗圆叶 + 细茎，增密成片带状分布、留出弯曲水道，少量花苞/开放莲花。
import bpy, bmesh, math, random, numpy as np
CLAY = bpy.data.materials.get('ClayGrey')
COL = bpy.data.collections.get('V89_水生植物')
if COL is None:
    COL = bpy.data.collections.new('V89_水生植物'); bpy.context.scene.collection.children.link(COL)

def in_lake(x, y, margin=0.0):
    ymin = -46.35 + 0.75 * (0.5 + 0.5 * math.sin(0.17 * x + 0.6)) + 0.28 * math.sin(0.41 * x + 1.4)
    xmin = -61.8 + 1.4 * (0.5 + 0.5 * math.sin(0.23 * y))
    xmax = 61.8 - 1.4 * (0.5 + 0.5 * math.sin(0.19 * y + 1.2))
    return (xmin + margin <= x <= xmax - margin) and (ymin + margin <= y <= -4.35 - margin)

def blocked(cx, cy):
    if -5.8 < cx < 5.8: return True
    if 28.0 < cx < 44.0 and -42.5 < cy < -30.5: return True
    return False

def add_disk(verts, faces, cx, cy, z, r, rng):
    """浅碗圆叶：中心微凹、边缘微微上翘；16 段径向脉棱，7 瓣缓波；单面薄叶+背光也显示灰面。"""
    seg = 16; rings = 3; cup = r * rng.uniform(0.12, 0.26)
    warp = rng.uniform(0.0, 6.28); tiltx = rng.uniform(-0.11, 0.11) * r; tilty = rng.uniform(-0.11, 0.11) * r
    top = len(verts); verts.append((cx, cy, z - r * 0.035))
    for ri in range(1, rings + 1):
        u = ri / rings
        for si in range(16):
            th = 2 * math.pi * si / 16
            rr = r * u * (1.0 + 0.035 * math.sin(7 * th + warp) * (u ** 2))
            zz = z + cup * (u ** 1.7) + 0.006 * math.sin(14 * th + 0.3 * warp) * (u ** 1.2) + 0.010 * math.sin(2 * th + warp) * (u ** 2)
            zz += (tiltx * math.cos(th) + tilty * math.sin(th)) * u
            verts.append((cx + rr * math.cos(th), cy + rr * math.sin(th), zz))
    for si in range(16):
        faces.append((top, top + 1 + si, top + 1 + (si + 1) % 16))
    for ri in range(rings - 1):
        a0 = top + 1 + ri * 16; b0 = top + 1 + (ri + 1) * 16
        for si in range(16):
            faces.append((a0 + si, a0 + (si + 1) % 16, b0 + (si + 1) % 16, b0 + si))

def add_tube(verts, faces, pts, radii, sides=6):
    base = len(verts); n = len(pts)
    for k in range(n):
        px, py, pz = pts[k]; rad = radii[k]
        for s in range(sides):
            a = 2 * math.pi * s / sides
            verts.append((px + rad * math.cos(a), py + rad * math.sin(a), pz))
    for k in range(n - 1):
        for s in range(sides):
            a = base + k * sides + s; b = base + k * sides + (s + 1) % sides
            c = base + (k + 1) * sides + (s + 1) % sides; d = base + (k + 1) * sides + s
            faces.append((a, b, c, d))

def add_bud(verts, faces, x, y, zbase, height, rng):
    # 茎
    pts = [(x, y, zbase + height * t) for t in (0, .35, .7, 1.0)]
    add_tube(verts, faces, pts, [0.015, 0.013, 0.011, 0.010])
    # 闭合花苞：细长卵形
    sides = 8; prof = [(0.0, 0.012), (0.16, 0.050), (0.45, 0.072), (0.72, 0.055), (0.90, 0.030), (1.0, 0.006)]
    base = len(verts)
    for tt, rad in prof:
        z = zbase + height + 0.02 + tt * height * 0.32
        for s in range(sides):
            a = 2 * math.pi * s / sides
            verts.append((x + rad * math.cos(a), y + rad * math.sin(a), z))
    for k in range(len(prof) - 1):
        for s in range(sides):
            a = base + k * sides + s; b = base + k * sides + (s + 1) % sides
            c = base + (k + 1) * sides + (s + 1) % sides; d = base + (k + 1) * sides + s
            faces.append((a, b, c, d))
    faces.append(tuple(base + (len(prof) - 1) * sides + s for s in range(sides)))

def add_flower(verts, faces, x, y, zbase, height, rng):
    pts = [(x, y, zbase + height * t) for t in (0, .4, .75, 1.0)]
    add_tube(verts, faces, pts, [0.014, 0.012, 0.011, 0.010])
    cz = zbase + height + 0.025
    pet = 9
    for ring in range(2):
        npet = pet if ring == 0 else pet - 1
        tilt = 0.55 if ring == 0 else 0.88
        length = 0.155 if ring == 0 else 0.135
        for p in range(npet):
            th = 2 * math.pi * p / npet + ring * 0.35 + rng.uniform(-0.08, 0.08)
            ca, sa = math.cos(th), math.sin(th)
            wdir = (-sa, ca); W = 0.052 if ring == 0 else 0.045
            segs_l = 4; segs_w = 2; base = len(verts)
            for k in range(segs_l + 1):
                t = k / segs_l
                # 半径方向先水平后上翘，花瓣尖收窄
                rad = length * t
                zz = cz + math.sin(t * tilt * 1.15) * length * 0.70 + 0.025 * math.sin(t * 3.14159)
                ww = W * math.sin(math.pi * min(1.0, t * 1.08)) ** 0.65 * (1.0 - 0.25 * t * ring)
                cx = x + ca * rad; cy = y + sa * rad
                for sw in (0, 1, 2):
                    f = (sw - 1.0)
                    # 花瓣内凹：两侧上翘
                    zz2 = zz + 0.020 * (f * f) * math.sin(math.pi * t)
                    verts.append((cx + wdir[0] * ww * f, cy + wdir[1] * ww * f, zz2))
            for k in range(segs_l):
                for sw in range(segs_w):
                    a = base + k * 3 + sw; b = a + 1; c = b + 3; d = a + 3
                    faces.append((a, b, c, d))

# 1. 删除旧 458 丛星形大盘荷叶（以及其余旧 Lotus 对象）
old = [o for o in list(bpy.context.scene.objects) if o.name.startswith('V89_Lotus_') or o.name.startswith('V95_LotusPatch_')]
for o in old:
    me = o.data; bpy.data.objects.remove(o, do_unlink=True)
    if me.users == 0: bpy.data.meshes.remove(me)
print('V95_REMOVED_LOTUS', len(old))

# 2. 生成更密、成片且留水道的新莲丛位置（4 区，5~6 叶一丛，叶径 0.40~0.76m）
zones = [(-27.0, -31.0, 21.0, 11.0, 220), (25.0, -31.5, 21.0, 11.5, 230), (-49.0, -23.0, 8.0, 11.0, 58), (49.0, -22.0, 7.0, 10.0, 58)]
pts = []
for zi, (cx, cy, rx, ry, target) in enumerate(zones):
    # 成片莲荡：先布 18~20 个荡心，每个荡心 10~15 丛，丛间 0.72~1.05m，丛团间留水道与亮水
    rng = random.Random(20261224 + zi * 197)
    colonies = []; made = 0; attempts = 0
    ncol = max(8, target // 11)
    while len(colonies) < ncol and attempts < ncol * 120:
        attempts += 1
        rr = math.sqrt(rng.random()); ang = rng.uniform(0, 2 * math.pi)
        edge = 1.0 + 0.18 * math.sin(3 * ang + zi * 1.7) + 0.09 * math.sin(5 * ang + 0.6)
        x = cx + rx * rr * edge * math.cos(ang); y = cy + ry * rr * edge * math.sin(ang)
        if not in_lake(x, y, 1.8) or blocked(x, y): continue
        chan = abs(math.sin(x * 0.13 + 0.5 * math.sin(y * 0.21) + zi * 1.1))
        if chan < 0.20: continue
        if any((x - ax) ** 2 + (y - ay) ** 2 < 3.1 ** 2 for ax, ay in colonies): continue
        colonies.append((x, y))
    for (ax, ay) in colonies:
        sub = 0; tries = 0
        while sub < 11 and tries < 160:
            tries += 1
            ang = rng.uniform(0, 2 * math.pi); rad = rng.uniform(0.25, 2.05) * (0.6 + 0.4 * rng.random())
            x = ax + rad * math.cos(ang) * 1.15; y = ay + rad * math.sin(ang) * 0.85
            if not in_lake(x, y, 1.4) or blocked(x, y): continue
            chan = abs(math.sin(x * 0.13 + 0.5 * math.sin(y * 0.21) + zi * 1.1))
            if chan < 0.16: continue
            if any((x - px) ** 2 + (y - py) ** 2 < 0.74 ** 2 for px, py in pts): continue
            pts.append((x, y)); sub += 1; made += 1
print('V95_LOTUS_CLUMPS', len(pts))

# 3. 分 16 个 Patch 输出（每片 ~40 丛，避免单对象过大也便于集合管理）
PATCH = 16
buckets = [[] for _ in range(PATCH)]
for k, p in enumerate(pts): buckets[k % PATCH].append((k, p))
for pi, bucket in enumerate(buckets):
    if not bucket: continue
    verts = []; faces = []
    for k, (x, y) in bucket:
        rng = random.Random(950000 + k)
        nleaf = rng.randint(7, 9)
        for li in range(nleaf):
            ang = rng.uniform(0, 2 * math.pi); rad = rng.uniform(0.04, 0.56)
            lx = x + math.cos(ang) * rad; ly = y + math.sin(ang) * rad
            z0 = 0.02 + rng.uniform(0.0, 0.02)
            floating = (li == 0 or rng.random() < 0.38)
            if floating:
                lz = z0 + rng.uniform(0.0, 0.045)
            else:
                lz = z0 + rng.uniform(0.09, 0.42)
            lr = rng.uniform(0.18, 0.34)
            # 叶片下细茎，随高度微弯
            pts_st = [(lx, ly, z0), (lx + rng.uniform(-.025, .025), ly + rng.uniform(-.025, .025), z0 + (lz - z0) * .55), (lx, ly, lz - 0.012)]
            add_tube(verts, faces, pts_st, [0.016, 0.013, 0.010])
            add_disk(verts, faces, lx, ly, lz, lr, rng)
        r = rng.random()
        if r < 0.14:
            add_bud(verts, faces, x + rng.uniform(-.2, .2), y + rng.uniform(-.2, .2), 0.02, rng.uniform(0.38, 0.64), rng)
        elif r < 0.26:
            add_flower(verts, faces, x + rng.uniform(-.2, .2), y + rng.uniform(-.2, .2), 0.02, rng.uniform(0.30, 0.48), rng)
    nm = 'V95_LotusPatch_%02d' % pi
    me = bpy.data.meshes.new(nm); me.from_pydata(verts, [], faces); me.validate(); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces)); bm.to_mesh(me); bm.free()
    for poly in me.polygons: poly.use_smooth = True
    if CLAY is not None: me.materials.append(CLAY)
    ob = bpy.data.objects.new(nm, me); COL.objects.link(ob); ob['wm_v95'] = 'natural_lotus_bed_small_pads'
meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
print('V95_TOTAL', len(meshes), sum(len(o.data.vertices) for o in meshes), sum(len(o.data.polygons) for o in meshes))
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print('V95_SAVED')