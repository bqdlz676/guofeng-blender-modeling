# v94: 园路终极重铺——弃用旧板长宽/全局栅格，按旧石板中心点云重建路径带，
# 提骨架中心线，沿局部切线方向顺砖错缝；砖顶=max(旧面平滑标高, 地形峰+85mm)；底床全内缩贴地。
import bpy, bmesh, math, json, os, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

CLAY = bpy.data.materials.get('ClayGrey')
COLBED = bpy.data.collections.get('V89_园路连续慢床')
CELL = 0.05
ROOT = '/home/user/Doubao/chats/38454122521460994/out_wm/v89_orig'
LAYOUT = '/home/user/Doubao/chats/38454122521460994/out_wm/v94_layout_final'

def mesh_from(name, verts, faces, recalc=True):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.validate(); me.update()
    if recalc:
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces)); bm.to_mesh(me); bm.free()
    if CLAY is not None: me.materials.append(CLAY)
    return me

def find_bed(nm):
    for cand in (nm + '_Bed_v89f', nm + '_Bed_v89', nm + '_Bed_v93c', nm + '_Bed_v94'):
        b = bpy.data.objects.get(cand)
        if b is not None: return b
    return None

manifest = json.load(open(os.path.join(ROOT, 'manifest.json'), encoding='utf-8'))
dg = bpy.context.evaluated_depsgraph_get()
terr_obj = bpy.data.objects.get('Terrain_Main')
terr_bvh = BVHTree.FromObject(terr_obj, dg) if terr_obj else None
DOWN = Vector((0, 0, -1)); UPZ = 500.0

def terr_z(x, y):
    if terr_bvh is None: return None
    hit = terr_bvh.ray_cast(Vector((float(x), float(y), UPZ)), DOWN)
    return float(hit[0].z) if hit[0] is not None else None

def erode(m, it):
    for _ in range(it):
        p = np.pad(m, 1)
        m = p[1:-1, 1:-1] & p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]
    return m

stats = []; skipped = []
for nm, info in sorted(manifest.items()):
    o = bpy.data.objects.get(nm)
    lf = os.path.join(LAYOUT, nm + '.npz')
    if o is None or o.type != 'MESH' or not os.path.exists(lf):
        skipped.append((nm, 'missing')); continue
    lay = np.load(lf); tiles = lay['tiles'].astype(np.float64)
    if len(tiles) < 1:
        # 去重后整条支路被主干覆盖：清空网格与底床，不能残留旧砖
        old = o.data; o.data = mesh_from(nm + '_v94_empty', [], [])
        if old.users == 0: bpy.data.meshes.remove(old)
        bed = find_bed(nm)
        if bed is not None:
            obm = bed.data; bed.data = mesh_from(bed.name + '_v94_empty', [], [])
            if obm.users == 0: bpy.data.meshes.remove(obm)
        o['wm_v94'] = 'covered_by_primary_path'; skipped.append((nm, 'covered_no_tiles')); continue
    od = np.load(os.path.join(ROOT, info['file']))
    ocen = od['cen'].astype(np.float64); otz = od['tz'].astype(np.float64)
    M = len(tiles); centers = tiles.mean(axis=1)
    # 旧面标高：取最近 4 个旧石板中心的 tz 距离反比加权，保持坡度平滑
    d2 = ((centers[:, None, :] - ocen[None, :, :2]) ** 2).sum(-1)
    kk = min(4, len(ocen))
    idx = np.argpartition(d2, kk - 1, axis=1)[:, :kk]
    dd = np.take_along_axis(d2, idx, axis=1)
    ww = 1.0 / (dd + 0.05)
    zbase = (otz[idx] * ww).sum(1) / ww.sum(1)
    # 砖顶：地形峰 + 85mm 覆盖，或平滑旧面 +8mm 取大
    us = (0.06, 0.28, 0.5, 0.72, 0.94); vs = (0.08, 0.5, 0.92)
    topp = []
    for bi in range(M):
        c = tiles[bi]
        tmax = None
        for u in us:
            for v in vs:
                x = (1 - u) * (1 - v) * c[0, 0] + u * (1 - v) * c[1, 0] + u * v * c[2, 0] + (1 - u) * v * c[3, 0]
                y = (1 - u) * (1 - v) * c[0, 1] + u * (1 - v) * c[1, 1] + u * v * c[2, 1] + (1 - u) * v * c[3, 1]
                z = terr_z(x, y)
                if z is not None and (tmax is None or z > tmax): tmax = z
        zt = max(float(zbase[bi]) + 0.008, (tmax + 0.085) if tmax is not None else -1e9)
        topp.append(zt)
    # 组砖块盒子
    verts = []; faces = []
    for bi in range(M):
        c = tiles[bi]; zt = topp[bi]; zb = zt - 0.065; b = len(verts)
        for x, y in c: verts.append((float(x), float(y), zt))
        for x, y in c: verts.append((float(x), float(y), zb))
        faces.extend([(b, b + 1, b + 2, b + 3), (b + 4, b + 7, b + 6, b + 5),
                      (b, b + 4, b + 5, b + 1), (b + 1, b + 5, b + 6, b + 2),
                      (b + 2, b + 6, b + 7, b + 3), (b + 3, b + 7, b + 4, b)])
    old = o.data; me = mesh_from(nm + '_v94_relay', verts, faces)
    o.matrix_world.identity(); o.data = me
    if old.users == 0: bpy.data.meshes.remove(old)
    o['wm_v94'] = 'centerline_local_tangent_running_bond'
    # ---- 底床：砖域栅格 -> 内缩1格 -> 0.10m 2x2全在砖域内 -> 贴地薄台，绝不探出砖边 ----
    pxall = tiles[:, :, 0]; pyall = tiles[:, :, 1]
    x0 = float(pxall.min()) - 0.25; y0 = float(pyall.min()) - 0.25
    x1 = float(pxall.max()) + 0.25; y1 = float(pyall.max()) + 0.25
    nx = int(math.ceil((x1 - x0) / CELL)) + 1; ny = int(math.ceil((y1 - y0) / CELL)) + 1
    bmask = np.zeros((nx, ny), dtype=bool)
    for bi in range(M):
        c = tiles[bi]
        xmin = int(max(0, math.floor((c[:, 0].min() - x0) / CELL))); xmax = int(min(nx, math.ceil((c[:, 0].max() - x0) / CELL) + 1))
        ymin = int(max(0, math.floor((c[:, 1].min() - y0) / CELL))); ymax = int(min(ny, math.ceil((c[:, 1].max() - y0) / CELL) + 1))
        gx = x0 + (np.arange(xmin, xmax) + 0.5) * CELL; gy = y0 + (np.arange(ymin, ymax) + 0.5) * CELL
        GX, GY = np.meshgrid(gx, gy, indexing='ij')
        # 凸四边形同侧叉积
        area = sum(c[i, 0] * c[(i + 1) % 4, 1] - c[(i + 1) % 4, 0] * c[i, 1] for i in range(4))
        sgn = 1.0 if area > 0 else -1.0
        inside = np.ones(GX.shape, dtype=bool)
        for e in range(4):
            ax, ay = c[e]; bx, by = c[(e + 1) % 4]
            cross = (bx - ax) * (GY - ay) - (by - ay) * (GX - ax)
            inside &= (sgn * cross >= -1e-6)
        bmask[xmin:xmax, ymin:ymax] |= inside
    bedmask = erode(bmask, 1)
    if not bedmask.any(): bedmask = bmask
    na2 = nx // 2; nb2 = ny // 2
    f2 = bedmask[:na2 * 2, :nb2 * 2].reshape(na2, 2, nb2, 2).all(axis=(1, 3))
    vs = []; fs = []; bcells = 0
    for i in range(na2):
        for j in range(nb2):
            if not f2[i, j]: continue
            xa = x0 + 2 * i * CELL; ya = y0 + 2 * j * CELL; xb = xa + 2 * CELL; yb = ya + 2 * CELL
            tc = terr_z((xa + xb) / 2, (ya + yb) / 2)
            if tc is None: tc = float(np.median(zbase)) - 0.06
            zt = tc + 0.006; zb = tc - 0.24
            b = len(vs); bcells += 1
            vs.extend([(xa, ya, zt), (xb, ya, zt), (xb, yb, zt), (xa, yb, zt),
                       (xa, ya, zb), (xb, ya, zb), (xb, yb, zb), (xa, yb, zb)])
            fs.extend([(b, b + 1, b + 2, b + 3), (b + 4, b + 7, b + 6, b + 5),
                       (b, b + 4, b + 5, b + 1), (b + 1, b + 5, b + 6, b + 2),
                       (b + 2, b + 6, b + 7, b + 3), (b + 3, b + 7, b + 4, b)])
    bed = find_bed(nm)
    if bed is None:
        meb = mesh_from(nm + '_Bed_v94', vs, fs)
        bed = bpy.data.objects.new(nm + '_Bed_v94', meb); (COLBED or bpy.context.scene.collection).objects.link(bed)
    else:
        obm = bed.data; bed.data = mesh_from(bed.name + '_v94', vs, fs)
        if obm.users == 0: bpy.data.meshes.remove(obm)
    bed['wm_v94'] = 'centerline_inset_ground_follow_bed'
    stats.append((nm, M, bcells, round(float(np.min(topp)), 2), round(float(np.max(topp)), 2)))

print('V94_STAT', len(stats), 'skipped', len(skipped), 'total_tiles', sum(s[1] for s in stats), 'total_bedcells', sum(s[2] for s in stats))
for s in stats: print('  PATH94', s)
for s in skipped: print('  SKIP94', s)
print('V94_TOTAL', len([x for x in bpy.context.scene.objects if x.type == 'MESH']), sum(len(x.data.vertices) for x in bpy.context.scene.objects if x.type == 'MESH'), sum(len(x.data.polygons) for x in bpy.context.scene.objects if x.type == 'MESH'))
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print('V94_SAVED')