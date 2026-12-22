# v93: EastBank_Path_YHLink 是环绕潇湘馆外圈的 U 形曲径，旧版按每块石板自身方向摆放，
# 在弧形段与转角处方向冲突、叠压成碎板；v91 因误判为“已密铺”跳过了它。
# 本脚本改为：按原石板足迹做形态学闭合+外扩 0.10m 生成连续曲径掩膜，统一顺砖错缝重铺，并重建连续薄台底床。
import bpy, bmesh, math, numpy as np

CLAY = bpy.data.materials.get('ClayGrey')
CELL = 0.05
NM = 'EastBank_Path_YHLink'
BED_NAMES = ('EastBank_Path_YHLink_Bed_v89', 'EastBank_Path_YHLink_Bed_v89f')

def world_verts(o):
    me = o.data; n = len(me.vertices)
    a = np.empty(n * 3, dtype=np.float32); me.vertices.foreach_get('co', a); a = a.reshape(-1, 3)
    m = np.array(o.matrix_world, dtype=np.float32)
    return a @ m[:3, :3].T + m[:3, 3]

def extract_boxes(o):
    w = world_verts(o); nb = len(w) // 8
    w = w[:nb * 8].reshape(nb, 8, 3)
    bot = w[:, :4, :]; top = w[:, 4:, :]
    cen = (bot.mean(1) + top.mean(1)) / 2
    u = (top[:, 1, :2] - top[:, 0, :2]) / 2
    v = (top[:, 2, :2] - top[:, 1, :2]) / 2
    tz = top[:, :, 2].mean(1)
    return cen, u, v, tz

def dilate(m, it):
    # 4 邻域膨胀；只用于 0.05m 足迹栅格，保持转角为干净直角
    for _ in range(it):
        p = np.pad(m, 1)
        m = p[1:-1, 1:-1] | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
    return m

def erode(m, it):
    return ~dilate(~m, it)

def build_paver_boxes(items):
    verts = []; faces = []
    for cx, cy, top, ang, hw, hl in items:
        c = math.cos(ang); s = math.sin(ang)
        cs = [(-hw, -hl), (hw, -hl), (hw, hl), (-hw, hl)]
        b = len(verts)
        for z in (top - 0.065, top):
            for lx, ly in cs:
                verts.append((cx + lx * c - ly * s, cy + lx * s + ly * c, z))
        faces.extend([(b, b + 3, b + 2, b + 1), (b + 4, b + 5, b + 6, b + 7),
                      (b, b + 1, b + 5, b + 4), (b + 1, b + 2, b + 6, b + 5),
                      (b + 2, b + 3, b + 7, b + 6), (b + 3, b, b + 4, b + 7)])
    return verts, faces

def mesh_from(name, verts, faces, recalc=True):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.validate(); me.update()
    if recalc:
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces)); bm.to_mesh(me); bm.free()
    me.materials.append(CLAY); return me

o = bpy.data.objects.get(NM)
assert o is not None, 'EastBank_Path_YHLink missing'
cen, u, v, tz = extract_boxes(o)
nb = len(cen)
ang = np.arctan2(v[:, 1], v[:, 0]); L2 = np.hypot(v[:, 0], v[:, 1]) * 2; W2 = np.hypot(u[:, 0], u[:, 1]) * 2
# 曲径整体走向：用双角均值取公共铺装轴，避免每块石板各转各的
phi = math.atan2(float(np.sin(2 * ang).mean()), float(np.cos(2 * ang).mean())) / 2.0
a = math.cos(phi); b = math.sin(phi)
pa = cen[:, 0] * a + cen[:, 1] * b; pb = -cen[:, 0] * b + cen[:, 1] * a
am = pa.min() - 1.0; bm_ = pb.min() - 1.0
na = int(math.ceil((pa.max() - pa.min() + 2.0) / CELL)) + 2
nbm = int(math.ceil((pb.max() - pb.min() + 2.0) / CELL)) + 2
mask = np.zeros((na, nbm), dtype=bool); zmap = np.zeros((na, nbm), dtype=np.float32)
# 精确把每块旧石板在 (pa,pb) 坐标里的旋转矩形栅格化（修正 v91 用全局角代替相对角的误差）
for i in range(nb):
    c = math.cos(ang[i]); s = math.sin(ang[i]); hw = W2[i] / 2; hl = L2[i] / 2
    ux, uy = c * hw, s * hw  # 半宽向量
    vx, vy = -s * hl, c * hl  # 半长向量
    ua = np.array([ux * a + uy * b, -ux * b + uy * a])
    va = np.array([vx * a + vy * b, -vx * b + vy * a])
    corners = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)]) @ np.vstack([ua, va])
    xs = pa[i] + corners[:, 0]; ys = pb[i] + corners[:, 1]
    ia0 = max(0, int((xs.min() - am) / CELL)); ia1 = min(na, int((xs.max() - am) / CELL) + 2)
    ib0 = max(0, int((ys.min() - bm_) / CELL)); ib1 = min(nbm, int((ys.max() - bm_) / CELL) + 2)
    if ia1 <= ia0 or ib1 <= ib0: continue
    ga = (np.arange(ia0, ia1) + 0.5) * CELL + am - pa[i]
    gb = (np.arange(ib0, ib1) + 0.5) * CELL + bm_ - pb[i]
    A = np.vstack([ua, va]).T
    if abs(np.linalg.det(A)) < 1e-9: continue
    inv = np.linalg.inv(A)
    pts = np.stack(np.meshgrid(ga, gb, indexing='ij'), -1) @ inv.T
    ins = (np.abs(pts[..., 0]) <= 1) & (np.abs(pts[..., 1]) <= 1)
    mask[ia0:ia1, ib0:ib1] |= ins
    zmap[ia0:ia1, ib0:ib1] = np.where(ins, tz[i], zmap[ia0:ia1, ib0:ib1])

# 闭合填缝 0.15m + 外扩 0.10m：既补原板间缝隙，又不把曲径膨胀到侵占院墙
foot = dilate(erode(dilate(mask, 3), 3), 2)
# 补齐外扩区标高：从原始石板逐圈向内传播最近 z，再做大窗口均值平滑，既贴合地形起伏又消除相邻叠压高差
zf = np.where(mask, zmap, 0.0); valid = mask.copy()
for _ in range(12):
    nv = valid.copy(); nz = zf.copy()
    for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        sv = np.roll(valid, (di, dj), axis=(0, 1)); sz = np.roll(zf, (di, dj), axis=(0, 1))
        take = (~nv) & sv & foot
        nz[take] = sz[take]; nv[take] = True
    valid = nv; zf = nz
zs = np.where(foot, np.median(tz), 0.0).astype(np.float32)
if True:
    num = np.zeros_like(zs); den = np.zeros_like(zs)
    # 0.45m 窗口均值：平滑旧板个别翘边，同时保留沿路缓坡
    for di in range(-5, 6):
        for dj in range(-5, 6):
            sv = np.roll(foot, (di, dj), axis=(0, 1))
            num += np.roll(zf, (di, dj), axis=(0, 1)) * sv
            den += sv
    zs = np.where(den > 0, num / np.maximum(den, 1e-6), float(np.median(tz))).astype(np.float32)

# 顺砖错缝：0.36m 行距、0.63m 步距、0.33×0.59m 砖，5×3 采样覆盖率≥45% 落砖
ROWh = 0.36; SL = 0.63; HW = 0.165; HL = 0.295
items = []
bmask = np.zeros_like(foot)  # 仅覆盖实际落砖范围的底床掩膜，杜绝底床探出砖边形成锯齿	abs
nrow = int((pb.max() - pb.min() + 0.6) // ROWh) + 2; b0 = pb.min() - 0.1
for r in range(nrow):
    tb = b0 + r * ROWh + ROWh / 2
    if tb < pb.min() - 0.05 or tb > pb.max() + 0.05: continue
    shift = (r % 2) * SL / 2.0; sa0 = pa.min() - SL + shift
    ns = int((pa.max() - pa.min() + 2 * SL) // SL) + 2
    for k in range(ns):
        ta = sa0 + k * SL + SL / 2
        if ta < pa.min() - 0.1 or ta > pa.max() + 0.1: continue
        fa = (np.linspace(-0.86, 0.86, 5) * HL)[:, None] + ta
        fb = (np.linspace(-0.86, 0.86, 3) * HW)[None, :] + tb
        ii = np.round((fa - am) / CELL - 0.5).astype(int); jj = np.round((fb - bm_) / CELL - 0.5).astype(int)
        ok = (ii >= 0) & (ii < na) & (jj >= 0) & (jj < nbm)
        cov = foot[np.clip(ii, 0, na - 1), np.clip(jj, 0, nbm - 1)] & ok
        if cov.mean() < 0.45: continue
        cxw = ta * a - tb * b; cyw = ta * b + tb * a
        ci = min(na - 1, max(0, int((ta - am) / CELL))); cj = min(nbm - 1, max(0, int((tb - bm_) / CELL)))
        zt = float(zs[ci, cj]) + 0.005
        # build_paver_boxes 的局部 X 对应 pa 轴向（长边），局部 Y 对应 pb 横向（短边）
        items.append((cxw, cyw, zt, phi, HL, HW))
        # 把这块砖的足迹写入底床掩膜（与砖同轮廓，不探边）
        ia0 = max(0, int(math.floor((ta - HL - am) / CELL))); ia1 = min(na, int(math.floor((ta + HL - am) / CELL)) + 1)
        ib0 = max(0, int(math.floor((tb - HW - bm_) / CELL))); ib1 = min(nbm, int(math.floor((tb + HW - bm_) / CELL)) + 1)
        bmask[ia0:ia1, ib0:ib1] = True
verts, faces = build_paver_boxes(items)
old = o.data
me = mesh_from(NM + '_v93_relay', verts, faces)
o.matrix_world.identity(); o.data = me
if old.users == 0: bpy.data.meshes.remove(old)
o['wm_v93'] = 'closed_mask_running_bond'

# 连续薄台底床：只在实际砖域下方生成，顶面随同一缓坡平面下沉到砖底以下，不露台阶边
na2 = na // 2; nb2 = nbm // 2
f2 = bmask[:na2 * 2, :nb2 * 2].reshape(na2, 2, nb2, 2).any(axis=(1, 3))
vs = []; fs = []
def bedxyz(i, j):
    pac = am + (2 * i + 1) * CELL; pbc = bm_ + (2 * j + 1) * CELL
    return pac * a - pbc * b, pac * b + pbc * a
for i in range(na2):
    for j in range(nb2):
        if not f2[i, j]: continue
        x0 = am + 2 * i * CELL; y0 = bm_ + 2 * j * CELL; x1 = x0 + 2 * CELL; y1 = y0 + 2 * CELL
        ci = min(na - 1, 2 * i + 1); cj = min(nbm - 1, 2 * j + 1)
        zt = float(zs[ci, cj]) - 0.095
        zb = zt - 0.12
        pts2 = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        wpts = [(p[0] * a - p[1] * b, p[0] * b + p[1] * a) for p in pts2]
        base = len(vs)
        for X, Y in wpts: vs.append((X, Y, zt))
        for X, Y in wpts: vs.append((X, Y, zb))
        fs.append((base, base + 1, base + 2, base + 3))
        nbrs = [(i - 1, j, (0, 1, 5, 4)), (i + 1, j, (1, 2, 6, 5)), (i, j - 1, (3, 2, 6, 7)), (i, j + 1, (0, 3, 7, 4))]
        for di, dj, q in nbrs:
            inside = (0 <= i + di < na2 and 0 <= j + dj < nb2 and f2[i + di, j + dj])
            if not inside:
                fs.append((base + q[0], base + q[1], base + q[2], base + q[3]))
bed = None
for bn in BED_NAMES:
    bed = bpy.data.objects.get(bn)
    if bed is not None: break
if bed is not None:
    obm = bed.data
    bed.data = mesh_from(bed.name + '_v93', vs, fs, recalc=False)
    if obm.users == 0: bpy.data.meshes.remove(obm)
    bed['wm_v93'] = 'continuous_thin_bed'
else:
    print('WARN no bed object found')

print('V93_STAT old_slabs', nb, 'foot_area', round(float(foot.sum()) * CELL * CELL, 2), 'new_bricks', len(items), 'bed_cells', int(f2.sum()))
print('V93_TOTAL', len([x for x in bpy.context.scene.objects if x.type == 'MESH']), sum(len(x.data.vertices) for x in bpy.context.scene.objects if x.type == 'MESH'), sum(len(x.data.polygons) for x in bpy.context.scene.objects if x.type == 'MESH'))
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print('V93_SAVED')