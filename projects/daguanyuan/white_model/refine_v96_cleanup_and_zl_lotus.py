# v96: 残件与数据卫生清理 + 紫菱洲旧莲替换 + 园路底床改名 + 全网格补 UV/顶点组
# 1) 删除旧桥壳 V89_Causeway_Bridge、6 个元数据标记柱、旧圆片/星叶 QFv2_Lotus*/DC_Pad*；
# 2) 以 ZL_Lotus_* 旧莲位置为荡心，改用 v95 风格浅碗小圆叶重建 6 个 Patch；
# 3) 清除两个空网格、6 个空集合；重命名 _Bed_v89/_v89f→_Bed_v94 与 V89 集合语义名；
# 4) 缺失 UV 的网格补盒式投影 UV，缺失顶点组的对象补 WM_All。
import bpy, bmesh, math, random, re, numpy as np
from mathutils import Vector
sc = bpy.context.scene
CLAY = bpy.data.materials.get('ClayGrey')
COL = bpy.data.collections.get('V89_水生植物')

def add_disk(verts, faces, cx, cy, z, r, rng):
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
    for si in range(16): faces.append((top, top + 1 + si, top + 1 + (si + 1) % 16))
    for ri in range(rings - 1):
        a0 = top + 1 + ri * 16; b0 = top + 1 + (ri + 1) * 16
        for si in range(16): faces.append((a0 + si, a0 + (si + 1) % 16, b0 + (si + 1) % 16, b0 + si))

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
    add_tube(verts, faces, [(x, y, zbase + height * t) for t in (0, .35, .7, 1.0)], [0.015, 0.013, 0.011, 0.010])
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

# ---------- 1. 旧 ZL 莲位置采样 ----------
zl_old = [o for o in sc.objects if o.name.startswith('ZL_Lotus_')]
centers = []; mins = []
for o in zl_old:
    xs = [(o.matrix_world @ v.co) for v in o.data.vertices]
    if not xs: continue
    mn = [min(p[i] for p in xs) for i in range(3)]; mx = [max(p[i] for p in xs) for i in range(3)]
    centers.append(((mn[0]+mx[0])/2, (mn[1]+mx[1])/2)); mins.append(mn[2])
zbase = (min(mins) - 0.02) if mins else 1.1
print('V96_ZL_OLD', len(zl_old), 'zbase', round(zbase, 3), 'minmax', (round(min(mins),3), round(max(mins),3)) if mins else None)

# 删除杂物
del_prefix = ['V89_Causeway_Bridge', 'Meta_RouteMarker_', 'QFv2_Lotus', 'DC_Pad_', 'ZL_Lotus_']
deleted = []
for o in list(sc.objects):
    if o.type == 'MESH' and any(o.name.startswith(p) for p in del_prefix):
        me = o.data; deleted.append(o.name); bpy.data.objects.remove(o, do_unlink=True)
        if me.users == 0: bpy.data.meshes.remove(me)
print('V96_DELETED_OBJS', len(deleted), {p: sum(1 for n in deleted if n.startswith(p)) for p in del_prefix})

# ---------- 2. ZL 新莲丛 ----------
pts = []
for ci, (cx, cy) in enumerate(centers):
    rngc = random.Random(9600 + ci)
    for _ in range(rngc.randint(4, 6)):
        for _try in range(40):
            a = rngc.uniform(0, 2*math.pi); rad = rngc.uniform(0.25, 1.15)
            x = cx + rad * math.cos(a); y = cy + rad * math.sin(a)
            if any((x-px)**2 + (y-py)**2 < 0.68**2 for px, py in pts): continue
            pts.append((x, y)); break
print('V96_ZL_CLUMPS', len(pts))
for pi in range(6):
    bucket = [(k, p) for k, p in enumerate(pts) if k % 6 == pi]
    if not bucket: continue
    verts = []; faces = []
    for k, (x, y) in bucket:
        rng = random.Random(960000 + k)
        for li in range(rng.randint(7, 9)):
            ang = rng.uniform(0, 2*math.pi); rad = rng.uniform(0.04, 0.50)
            lx = x + math.cos(ang) * rad; ly = y + math.sin(ang) * rad
            z0 = zbase + rng.uniform(0.0, 0.015)
            floating = (li == 0 or rng.random() < 0.38)
            lz = z0 + (rng.uniform(0.0, 0.04) if floating else rng.uniform(0.09, 0.40))
            lr = rng.uniform(0.17, 0.30)
            add_tube(verts, faces, [(lx, ly, z0), (lx + rng.uniform(-.025, .025), ly + rng.uniform(-.025, .025), z0 + (lz-z0)*.55), (lx, ly, lz - .012)], [0.016, 0.013, 0.010])
            add_disk(verts, faces, lx, ly, lz, lr, rng)
        r = rng.random()
        if r < 0.14: add_bud(verts, faces, x + rng.uniform(-.2, .2), y + rng.uniform(-.2, .2), zbase, rng.uniform(0.35, 0.58), rng)
    nm = 'V96_ZLLotusPatch_%02d' % pi
    me = bpy.data.meshes.new(nm); me.from_pydata(verts, [], faces); me.validate(); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces)); bm.to_mesh(me); bm.free()
    for poly in me.polygons: poly.use_smooth = True
    if CLAY: me.materials.append(CLAY)
    ob = bpy.data.objects.new(nm, me); COL.objects.link(ob); ob['wm_v96'] = 'zilianzhou_lotus_bed'

# ---------- 3. 空网格、空集合、命名 ----------
for o in list(sc.objects):
    if o.type == 'MESH' and (len(o.data.vertices) == 0 or len(o.data.polygons) == 0):
        nm = o.name; me = o.data; bpy.data.objects.remove(o, do_unlink=True)
        if me.users == 0: bpy.data.meshes.remove(me)
        print('V96_DEL_EMPTY', nm)
for c in list(bpy.data.collections):
    if len(c.objects) == 0 and len(c.children) == 0:
        print('V96_RM_EMPTYCOL', c.name); bpy.data.collections.remove(c)
renamed_bed = 0
for o in sc.objects:
    n = o.name
    if re.search(r'_Bed_v89f?$', n):
        nn = re.sub(r'_Bed_v89f?$', '_Bed_v94', n)
        if nn not in bpy.data.objects:
            o.name = nn; renamed_bed += 1
print('V96_RENAMED_BED', renamed_bed)
for old, new in [('V89_园路连续慢床', '园路_连续底床'), ('V89_水生植物', '水生植物'), ('V89_湖岸水体', '湖岸水体')]:
    c = bpy.data.collections.get(old)
    if c:
        c.name = new

# ---------- 4. 补 UV 与顶点组 ----------
meshes = [o for o in sc.objects if o.type == 'MESH']
uv_added = 0; vg_added = 0
for o in meshes:
    me = o.data
    if len(me.uv_layers) == 0 and len(me.polygons) > 0:
        uv = me.uv_layers.new(name='UVMap')
        nl = len(me.loops); npoly = len(me.polygons)
        co = np.empty(len(me.vertices) * 3, dtype=np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
        vi = np.empty(nl, dtype=np.int32); me.loops.foreach_get('vertex_index', vi)
        pn = np.empty(npoly * 3, dtype=np.float32); me.polygons.foreach_get('normal', pn); pn = pn.reshape(-1, 3)
        lt = np.empty(npoly, dtype=np.int32); me.polygons.foreach_get('loop_total', lt)
        normals = np.repeat(pn, lt, axis=0)
        axis = np.argmax(np.abs(normals), axis=1)
        c = co[vi]
        uvarr = np.empty((nl, 2), dtype=np.float32)
        m0 = axis == 0; m1 = axis == 1; m2 = axis == 2
        uvarr[m0] = c[m0][:, [1, 2]]; uvarr[m1] = c[m1][:, [0, 2]]; uvarr[m2] = c[m2][:, [0, 1]]
        uvarr *= 0.25  # 4m 平铺尺度，仅作交接用途
        uv.data.foreach_set('uv', uvarr.ravel())
        uv_added += 1
    if len(o.vertex_groups) == 0:
        vg = o.vertex_groups.new(name='WM_All'); vg.add(list(range(len(me.vertices))), 1.0, 'REPLACE'); vg_added += 1
print('V96_UV_ADDED', uv_added, 'VG_ADDED', vg_added)
print('V96_TOTAL', len([o for o in sc.objects if o.type == 'MESH']), sum(len(o.data.vertices) for o in meshes), sum(len(o.data.polygons) for o in meshes))
print('V96_COLS', len(bpy.data.collections))
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print('V96_SAVED')