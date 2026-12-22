# v93c: 在 v93b 全量重铺基础上抬高被地形切穿的砖面，并将底床改为砖域内缩实体。
# 根因：v91 虽按公共轴重排，但 build_paver_boxes 把长边/短边参数传反，导致砖块横向重叠、纵向拉稀；
# 且底床顶面只降 0.025m、高过部分砖顶，形成假缺口。另有多条被跳过的曲径仍是乱向旧板。
# 本脚本从 v91 前备份导出的原始石板足迹重算：精确旋转栅格 → 闭合+外扩 → 顺砖错缝 → 同砖域连续薄床。
import bpy, bmesh, math, json, os, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

CLAY = bpy.data.materials.get('ClayGrey')
COLBED = bpy.data.collections.get('V89_园路连续慢床')
CELL = 0.05
ROOT = '/home/user/Doubao/chats/38454122521460994/out_wm/v89_orig'

def dilate(m, it):
    # 4 邻域膨胀：保持转角方正，不引入斜毛边
    for _ in range(it):
        p = np.pad(m, 1)
        m = p[1:-1, 1:-1] | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
    return m

def erode(m, it):
    return ~dilate(~m, it)

def build_paver_boxes(items):
    verts = []; faces = []
    for cx, cy, top, ang, half_x, half_y in items:
        c = math.cos(ang); s = math.sin(ang)
        cs = [(-half_x, -half_y), (half_x, -half_y), (half_x, half_y), (-half_x, half_y)]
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

def find_bed(nm):
    for cand in (nm + '_Bed_v89f', nm + '_Bed_v89', nm + '_Bed_v93', nm + '_Bed_v93c'):
        b = bpy.data.objects.get(cand)
        if b is not None: return b
    return None

manifest = json.load(open(os.path.join(ROOT, 'manifest.json'), encoding='utf-8'))
# 地形 BVH：实测地形三角面常切进旧石板，新砖必须逐块抬到局部地形峰之上
dg = bpy.context.evaluated_depsgraph_get()
terr_obj = bpy.data.objects.get('Terrain_Main')
terr_bvh = BVHTree.FromObject(terr_obj, dg) if terr_obj else None
DOWN = Vector((0, 0, -1)); UPZ = 500.0
def terr_z(x, y):
    if terr_bvh is None: return None
    hit = terr_bvh.ray_cast(Vector((float(x), float(y), UPZ)), DOWN)
    return float(hit[0].z) if hit[0] is not None else None
stat = []; skipped = []
for nm, info in sorted(manifest.items()):
    o = bpy.data.objects.get(nm)
    if o is None or o.type != 'MESH':
        skipped.append((nm, 'object_missing')); continue
    d = np.load(os.path.join(ROOT, info['file']))
    cen = d['cen'].astype(np.float64); u = d['u'].astype(np.float64); v = d['v'].astype(np.float64); tz = d['tz'].astype(np.float64)
    nb = len(cen)
    if nb < 3:
        skipped.append((nm, 'too_few_orig')); continue
    ang = np.arctan2(v[:, 1], v[:, 0]); L2 = np.hypot(v[:, 0], v[:, 1]) * 2; W2 = np.hypot(u[:, 0], u[:, 1]) * 2
    # 公共铺装轴：双角均值，兼容互相垂直的转角段
    phi = math.atan2(float(np.sin(2 * ang).mean()), float(np.cos(2 * ang).mean())) / 2.0
    a = math.cos(phi); b = math.sin(phi)
    pa = cen[:, 0] * a + cen[:, 1] * b; pb = -cen[:, 0] * b + cen[:, 1] * a
    span_a = float(pa.max() - pa.min()); span_b = float(pb.max() - pb.min())
    am = pa.min() - 1.0; bm_ = pb.min() - 1.0
    na = int(math.ceil((span_a + 2.0) / CELL)) + 2; nbm = int(math.ceil((span_b + 2.0) / CELL)) + 2
    # 栅格上限：大环 25x37m 约 500x740，内存仍可控；异常超大对象写日志后跳过
    if na * nbm > 1200000:
        skipped.append((nm, 'grid_too_big', na, nbm)); continue
    mask = np.zeros((na, nbm), dtype=bool); zmap = np.zeros((na, nbm), dtype=np.float32)
    for i in range(nb):
        c = math.cos(ang[i]); s = math.sin(ang[i]); hw = W2[i] / 2; hl = L2[i] / 2
        ux, uy = c * hw, s * hw; vx, vy = -s * hl, c * hl
        ua = np.array([ux * a + uy * b, -ux * b + uy * a]); va = np.array([vx * a + vy * b, -vx * b + vy * a])
        corners = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)]) @ np.vstack([ua, va])
        xs = pa[i] + corners[:, 0]; ys = pb[i] + corners[:, 1]
        ia0 = max(0, int((xs.min() - am) / CELL)); ia1 = min(na, int((xs.max() - am) / CELL) + 2)
        ib0 = max(0, int((ys.min() - bm_) / CELL)); ib1 = min(nbm, int((ys.max() - bm_) / CELL) + 2)
        if ia1 <= ia0 or ib1 <= ib0: continue
        ga = (np.arange(ia0, ia1) + 0.5) * CELL + am - pa[i]; gb = (np.arange(ib0, ib1) + 0.5) * CELL + bm_ - pb[i]
        A = np.vstack([ua, va]).T
        if abs(np.linalg.det(A)) < 1e-9: continue
        inv = np.linalg.inv(A)
        pts = np.stack(np.meshgrid(ga, gb, indexing='ij'), -1) @ inv.T
        ins = (np.abs(pts[..., 0]) <= 1) & (np.abs(pts[..., 1]) <= 1)
        mask[ia0:ia1, ib0:ib1] |= ins
        zmap[ia0:ia1, ib0:ib1] = np.where(ins, tz[i], zmap[ia0:ia1, ib0:ib1])
    # 闭合 0.15m 补板缝、外扩 0.10m 保证窄径至少 3~4 砖宽
    foot = dilate(erode(dilate(mask, 3), 3), 2)
    # 标高从原石板最近邻传播后做 0.45m 均值平滑：贴合地形且相邻砖不打架
    zf = np.where(mask, zmap, 0.0); valid = mask.copy()
    for _ in range(14):
        nv = valid.copy(); nz = zf.copy()
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            sv = np.roll(valid, (di, dj), axis=(0, 1)); sz = np.roll(zf, (di, dj), axis=(0, 1))
            take = (~nv) & sv & foot
            nz[take] = sz[take]; nv[take] = True
        valid = nv; zf = nz
    zbase = float(np.median(tz))
    num = np.zeros_like(zf, dtype=np.float32); den = np.zeros_like(zf, dtype=np.float32)
    for di in range(-5, 6):
        for dj in range(-5, 6):
            sv = np.roll(foot, (di, dj), axis=(0, 1))
            num += np.roll(zf, (di, dj), axis=(0, 1)) * sv; den += sv
    zs = np.where(den > 0, num / np.maximum(den, 1e-6), zbase).astype(np.float32)
    # 顺砖错缝铺设
    ROWh = 0.36; SL = 0.63; HW = 0.165; HL = 0.295
    b0 = pb.min() - 0.1; nrow = int((span_b + 0.6) // ROWh) + 2
    for th in (0.45, 0.35, 0.25):
        items = []
        for r in range(nrow):
            tb = b0 + r * ROWh + ROWh / 2
            if tb < pb.min() - 0.05 or tb > pb.max() + 0.05: continue
            shift = (r % 2) * SL / 2.0; sa0 = pa.min() - SL + shift
            ns = int((span_a + 2 * SL) // SL) + 2
            for k in range(ns):
                ta = sa0 + k * SL + SL / 2
                if ta < pa.min() - 0.1 or ta > pa.max() + 0.1: continue
                fa = (np.linspace(-0.86, 0.86, 5) * HL)[:, None] + ta
                fb = (np.linspace(-0.86, 0.86, 3) * HW)[None, :] + tb
                ii = np.round((fa - am) / CELL - 0.5).astype(int); jj = np.round((fb - bm_) / CELL - 0.5).astype(int)
                ok = (ii >= 0) & (ii < na) & (jj >= 0) & (jj < nbm)
                cov = foot[np.clip(ii, 0, na - 1), np.clip(jj, 0, nbm - 1)] & ok
                if cov.mean() < th: continue
                cxw = ta * a - tb * b; cyw = ta * b + tb * a
                ci = min(na - 1, max(0, int((ta - am) / CELL))); cj = min(nbm - 1, max(0, int((tb - bm_) / CELL)))
                # 砖顶 = max(旧板面平滑标高+5mm, 砖足迹内地形峰值+85mm)
                # 85mm = 65mm 砖厚 + 20mm 净空，杜绝地形三角面把砖切成碎三角
                tmax = None
                for dx in (-0.86, -0.43, 0.0, 0.43, 0.86):
                    for dy in (-0.86, 0.0, 0.86):
                        sa = ta + dx * HL; sb = tb + dy * HW
                        tz_ = terr_z(sa * a - sb * b, sa * b + sb * a)
                        if tz_ is not None and (tmax is None or tz_ > tmax): tmax = tz_
                zt = float(zs[ci, cj]) + 0.005
                if tmax is not None and tmax + 0.085 > zt: zt = tmax + 0.085
                items.append((cxw, cyw, zt, phi, cxw, cyw))
        if len(items) >= 4: break
    if len(items) < 1:
        skipped.append((nm, 'no_bricks', nb)); continue
    # 二次构建实际砖域掩膜（按每块砖中心与厚宽，防底床越界露边）
    bmask = np.zeros_like(foot)
    boxes = []
    for cxw, cyw, zt, _, _, _ in items:
        ta = cxw * a + cyw * b; tb = -cxw * b + cyw * a
        boxes.append((cxw, cyw, zt, phi, HL, HW))
        ia0 = max(0, int(math.floor((ta - HL - am) / CELL))); ia1 = min(na, int(math.floor((ta + HL - am) / CELL)) + 1)
        ib0 = max(0, int(math.floor((tb - HW - bm_) / CELL))); ib1 = min(nbm, int(math.floor((tb + HW - bm_) / CELL)) + 1)
        bmask[ia0:ia1, ib0:ib1] = True
    verts, faces = build_paver_boxes(boxes)
    old = o.data
    me = mesh_from(nm + '_v93c_relay', verts, faces)
    o.matrix_world.identity(); o.data = me
    if old.users == 0: bpy.data.meshes.remove(old)
    o['wm_v93'] = 'closed_mask_raised_above_terrain_v93c'
    # 底床：砖域内缩 0.10m 后降到 0.10m 单元，床顶低于砖底 3cm
    # 底床：砖域内缩 1 格后，0.10m 单元必须 2x2 全在砖域内（all），保证床边绝不探出砖轮廓
    bedmask = erode(bmask, 1)
    if not bedmask.any(): bedmask = bmask
    na2 = na // 2; nb2 = nbm // 2
    f2 = bedmask[:na2 * 2, :nb2 * 2].reshape(na2, 2, nb2, 2).all(axis=(1, 3))
    vs = []; fs = []
    for i in range(na2):
        for j in range(nb2):
            if not f2[i, j]: continue
            x0 = am + 2 * i * CELL; y0 = bm_ + 2 * j * CELL; x1 = x0 + 2 * CELL; y1 = y0 + 2 * CELL
            ci = min(na - 1, 2 * i + 1); cj = min(nbm - 1, 2 * j + 1)
            wpts = [(p[0] * a - p[1] * b, p[0] * b + p[1] * a) for p in [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]]
            mxw = sum(p[0] for p in wpts) / 4.0; myw = sum(p[1] for p in wpts) / 4.0
            tc = terr_z(mxw, myw)
            # 床顶贴地+6mm（低于砖底 14mm 以上），床底向下 0.22m 埋入地形防悬空
            zt = (tc + 0.006) if tc is not None else (float(zs[ci, cj]) - 0.095)
            zb = (tc - 0.22) if tc is not None else (zt - 0.22)
            base = len(vs)
            for X, Y in wpts: vs.append((X, Y, zt))
            for X, Y in wpts: vs.append((X, Y, zb))
            fs.append((base, base + 1, base + 2, base + 3))
            for di, dj, q in [(i - 1, j, (0, 1, 5, 4)), (i + 1, j, (1, 2, 6, 5)), (i, j - 1, (3, 2, 6, 7)), (i, j + 1, (0, 3, 7, 4))]:
                inside = (0 <= i + di < na2 and 0 <= j + dj < nb2 and f2[i + di, j + dj])
                if not inside: fs.append((base + q[0], base + q[1], base + q[2], base + q[3]))
    bed = find_bed(nm)
    if bed is None:
        meb = mesh_from(nm + '_Bed_v93c', vs, fs, recalc=False)
        bed = bpy.data.objects.new(nm + '_Bed_v93c', meb)
        (COLBED or bpy.context.scene.collection).objects.link(bed)
    else:
        obm = bed.data; bed.data = mesh_from(bed.name + '_v93c', vs, fs, recalc=False)
        if obm.users == 0: bpy.data.meshes.remove(obm)
    bed['wm_v93'] = 'inset_ground_follow_bed_v93c'
    stat.append((nm, nb, len(boxes), int(f2.sum())))

print('V93B_STAT', len(stat), 'skipped', len(skipped))
for s in stat: print('  PATH', s)
for s in skipped: print('  SKIP', s)
print('V93B_TOTAL', len([x for x in bpy.context.scene.objects if x.type == 'MESH']), sum(len(x.data.vertices) for x in bpy.context.scene.objects if x.type == 'MESH'), sum(len(x.data.polygons) for x in bpy.context.scene.objects if x.type == 'MESH'))
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print('V93B_SAVED')