# -*- coding: utf-8 -*-
# v52：把 v51 藕香榭的透空回纹挂落推广到其余 7 座尚无挂落的厅堂（jiangnan 41/42/45/621/641/651/671）。
# 为什么：v51 只有楼阁 3、配殿 4/6、水榭 50 有挂落，L3 左后景那栋厅堂（641）檐下仍是光额枋空带；
#   全园其余厅堂在俯视与走位镜头里同样缺这一层木构。
# 方法（与 v51 同）：柱顶点并查集聚柱心 → 对柱心 PCA 拟合旋转局部柱网 (P0,eL,eS) → 取外圈四条柱网线上的柱间 →
#   门窗/墙 BVH 挡住的柱间跳过 → 在额枋底 z0 以下 0.6m 生成透空回纹挂落（格数随间宽 0.8m/格自适应）。
# 适用条件：仅处理列出的 7 个厅堂，且要求柱数==外圈柱位+内部柱 且网格规整；柱网异常（柱数≠唯一格点）自动跳过不保存该栋。
#   民居·厢房/茅屋 不做（等级不够、无前廊），四角亭留待以后单独做花牙子。
import bpy, bmesh, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np

IDS = ['41', '42', '45', '621', '641', '651', '671']
PREF = '厅堂_jiangnan_'
TH = 0.050; H = 0.60
clay = bpy.data.materials.get('ClayGrey')

def cluster_columns(o):
    mw = o.matrix_world; pts = [mw @ v.co for v in o.data.vertices]; n = len(pts)
    par = list(range(n))
    def find(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for i in range(n):
        for j in range(i + 1, n):
            if abs(pts[i].x - pts[j].x) < 0.25 and abs(pts[i].y - pts[j].y) < 0.25:
                a, b = find(i), find(j)
                if a != b: par[a] = b
    cl = {}
    for i, p in enumerate(pts): cl.setdefault(find(i), []).append(p)
    cent = []
    for v in cl.values():
        c = Vector((sum(q.x for q in v) / len(v), sum(q.y for q in v) / len(v)))
        if not any((c - c2).length < 0.2 for c2 in cent): cent.append(c)
    return cent

def dedup(vals, tol=0.45):
    out = []
    for x in sorted(vals):
        if not out or x - out[-1] > tol: out.append(x)
    return out

def build_hall(hid):
    pre = PREF + hid
    C = bpy.data.objects.get(pre + '_Columns'); B = bpy.data.objects.get(pre + '_Beams')
    if C is None or B is None: print('V52_SKIP', hid, 'no Columns/Beams'); return
    if bpy.data.objects.get(pre + '_Guahuo') is not None: print('V52_SKIP', hid, 'already has Guahuo'); return
    cent = cluster_columns(C)
    XY = np.array([[c.x, c.y] for c in cent]); mu = XY.mean(0)
    w, vv = np.linalg.eigh(np.cov((XY - mu).T))
    eL = Vector((float(vv[0, 1]), float(vv[1, 1]))).normalized(); eS = Vector((-eL.y, eL.x))
    pr = [((c.x - mu[0]) * eL.x + (c.y - mu[1]) * eL.y, (c.x - mu[0]) * eS.x + (c.y - mu[1]) * eS.y) for c in cent]
    LU = dedup([p[0] for p in pr], 0.55); LV = dedup([p[1] for p in pr], 0.55)
    # 唯一格点映射（缺失的格点 = 内部无柱）
    def snap(val, arr): return min(range(len(arr)), key=lambda i: abs(arr[i] - val))
    grid = set()
    for p in pr: grid.add((snap(p[0], LU), snap(p[1], LV)))
    nper = 2 * len(LU) + 2 * len(LV) - 4
    if len(grid) < nper or len(grid) > len(LU) * len(LV):
        print('V52_SKIP', hid, 'irregular grid', len(grid), LU, LV); return
    # 把局部 (i,j) 格点换成真实柱心世界坐标均值（减少拟合残差）
    cell = {}
    for i, (u, v) in enumerate(pr):
        k = (snap(u, LU), snap(v, LV)); cell.setdefault(k, []).append(cent[i])
    WP = {}
    for k, cs in cell.items():
        WP[k] = Vector((sum(c.x for c in cs) / len(cs), sum(c.y for c in cs) / len(cs)))
    # 额枋底 z0
    zs = [(B.matrix_world @ v.co).z for v in B.data.vertices]; ZTOP = min(zs) + 0.01
    # 门窗/墙 BVH
    tos = [bpy.data.objects.get(pre + '_' + s) for s in ('Openings', 'Walls')]
    verts = []; polys = []
    for o in tos:
        if o is None: continue
        m = o.matrix_world; base = len(verts)
        verts += [m @ v.co for v in o.data.vertices]
        polys += [[base + i for i in p.vertices] for p in o.data.polygons]
    bvh = BVHTree.FromPolygons(verts, polys) if polys else None
    cen_w = Vector((np.mean([c.x for c in cent]), np.mean([c.y for c in cent])))
    bm = bmesh.new()
    def bar(pa, pb, z0, z1, th=TH):
        d = pb - pa; Ln = d.length
        if Ln < 1e-4: return
        t = d / Ln; nrm = Vector((-t.y, t.x)); zc = (z0 + z1) * 0.5; hz = abs(z1 - z0)
        cs = []
        for s in (0, 1):
            for sg in (-0.5, 0.5):
                for sgz in (-0.5, 0.5):
                    p = pa + t * (Ln * s) + nrm * (th * sg)
                    cs.append(bm.verts.new((p.x, p.y, zc + hz * sgz)))
        for q in [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]:
            bm.faces.new([cs[i] for i in q])
    def blocked(pa, pb):
        mid = (pa + pb) * 0.5
        if bvh is None: return False
        inw = Vector((cen_w.x - mid.x, cen_w.y - mid.y))
        if inw.length < 1e-4: return False
        inw.normalize()
        for off in (0.10, 0.30, 0.55):
            p = Vector((mid.x + inw.x * off, mid.y + inw.y * off, ZTOP - 1.3))
            r = bvh.find_nearest(p)
            if r[0] is not None and (r[0] - p).length < 0.16: return True
        return False
    def panel(pa, pb):
        d = pb - pa; Ln = d.length; t = d / Ln
        a = pa + t * 0.20; b = pb - t * 0.20
        if (b - a).length < 0.75: return False
        top = ZTOP; bot = ZTOP - min(H, max(0.42, Ln * 0.22))
        P = lambda s: a + (b - a) * s
        dt = (b - a).length
        bar(a - t * 0.10, b + t * 0.10, top - 0.055, top, TH)
        bar(a, b, bot, bot + 0.045, TH)
        bar(a, a + t * 0.050, bot, top - 0.055, TH)
        bar(b - t * 0.050, b, bot, top - 0.055, TH)
        zi0 = bot + 0.045; zi1 = top - 0.055
        nc = max(2, int(round(dt / 0.82)))
        xs = [i / nc for i in range(nc + 1)]
        for s in xs[1:-1]: bar(P(s) - t * 0.016, P(s) + t * 0.016, zi0, zi1, TH * 0.82)
        zm = (zi0 + zi1) * 0.5
        bar(a, b, zm - 0.018, zm + 0.018, TH * 0.9)
        m = 0.026
        for k in range(nc):
            ca = P(xs[k]) + t * 0.055; cb = P(xs[k + 1]) - t * 0.055
            if (cb - ca).length < 0.10: continue
            for za, zb in ((zi0 + 0.04, zm - 0.05), (zm + 0.05, zi1 - 0.04)):
                if zb - za < 0.07: continue
                bar(ca, cb, zb - m, zb, TH * 0.72); bar(ca, cb, za, za + m, TH * 0.72)
                bar(ca, ca + t * m, za, zb, TH * 0.72); bar(cb - t * m, cb, za, zb, TH * 0.72)
                cm = (ca + cb) * 0.5
                if (cb - ca).length > 0.28: bar(cm - t * 0.015, cm + t * 0.015, za + m + 0.008, zb - m - 0.008, TH * 0.66)
        for s in [xs[0] + 0.05 / max(dt, 0.1)] + xs[1:-1] + [xs[-1] - 0.05 / max(dt, 0.1)]:
            q = P(s); bar(q - t * 0.026, q + t * 0.026, bot - 0.062, bot, TH * 0.9)
        return True
    made = 0; skip = 0
    def try_bay(ka, kb):
        nonlocal made, skip
        if ka not in WP or kb not in WP: return
        pa, pb = WP[ka], WP[kb]
        if blocked(pa, pb): skip += 1
        elif panel(pa, pb): made += 1
    nU, nV = len(LU), len(LV)
    for i in range(nU - 1):
        try_bay((i, 0), (i + 1, 0)); try_bay((i, nV - 1), (i + 1, nV - 1))
    for j in range(nV - 1):
        try_bay((0, j), (0, j + 1)); try_bay((nU - 1, j), (nU - 1, j + 1))
    if made == 0:
        bm.free(); print('V52_SKIP', hid, 'no open bay; made=0 skip=%d' % skip); return
    me = bpy.data.meshes.new(pre + '_Guahuo'); bm.to_mesh(me); bm.free()
    if clay: me.materials.append(clay)
    ob = bpy.data.objects.new(pre + '_Guahuo', me); C.users_collection[0].objects.link(ob)
    print('V52_HALL %-6s grid=%dx%d ztop=%.2f made=%d skip=%d verts=%d' % (hid, nU, nV, ZTOP, made, skip, len(me.vertices)))

for hid in IDS: build_hall(hid)
bpy.ops.wm.save_mainfile(); print('V52_SAVED')
