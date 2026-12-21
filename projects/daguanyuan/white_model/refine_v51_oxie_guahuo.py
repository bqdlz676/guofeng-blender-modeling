# -*- coding: utf-8 -*-
# v51：给藕香榭（水榭_jiangnan_50）外圈柱间补透空回纹挂落。
# 为什么：九野 jiangnan 资产只有额枋没有挂落，近景檐下柱间是一条空带；前几版挂落只补了楼阁/配殿，
#   藕香榭是两张近景（L3/H5）主角，同样需要“柱—枋—挂落”层次。
# 为什么不是世界轴对齐：实测柱网整体旋转约 7°（沿 (0.992,-0.121)），先把柱顶点并查集聚成柱心，
#   再拟合局部坐标 (P0, eL, eS) 建挂落，最后映射回世界。
# 适用条件：仅依赖 水榭_jiangnan_50_Columns 实测柱位（4×3 柱网缺中排两柱 → 10 柱、外圈 10 个柱间）；
#   门窗/墙挡住的柱间用 BVH 自动跳过；若列缺失或柱尺寸变化会打印 SANITY 并中止不保存。
import bpy, bmesh, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree

COL = bpy.data.objects['水榭_jiangnan_50_Columns']
mw = COL.matrix_world
pts = [mw @ v.co for v in COL.data.vertices]
# 1) 并查集聚柱心（同一根柱上下两圈各 12 点，xy 相同）
n = len(pts); par = list(range(n))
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
# 2) 拟合局部坐标系：对柱心做 PCA 取主方向 eL（柱网长向 9.73m），垂向 eS；原点取 (u+v) 最小的角柱
import numpy as np
XY = np.array([[c.x, c.y] for c in cent]); mu = XY.mean(0)
w, v = np.linalg.eigh(np.cov((XY - mu).T))
eL = Vector((float(v[0, 1]), float(v[1, 1]))).normalized()
eS = Vector((-eL.y, eL.x))
proj = [((c.x - mu[0]) * eL.x + (c.y - mu[1]) * eL.y, (c.x - mu[0]) * eS.x + (c.y - mu[1]) * eS.y) for c in cent]
if max(p[0] for p in proj) - min(p[0] for p in proj) < max(p[1] for p in proj) - min(p[1] for p in proj):
    eL, eS = eS, -eL
    proj = [(p[1], -p[0]) for p in proj]
imin = min(range(len(cent)), key=lambda i: proj[i][0] + proj[i][1])
P0 = cent[imin]
def loc(c): return Vector(((c - P0).dot(eL), (c - P0).dot(eS)))
L = [loc(c) for c in cent]
def dedup(vals, tol=0.45):
    out = []
    for x in sorted(vals):
        if not out or x - out[-1] > tol: out.append(x)
    return out
LU = dedup([p.x for p in L]); LV = dedup([p.y for p in L])
print('V51_FRAME P0=(%.2f,%.2f) eL=(%.3f,%.3f) eS=(%.3f,%.3f) cols=%d LU=%s LV=%s' % (P0.x, P0.y, eL.x, eL.y, eS.x, eS.y, len(cent), [round(x, 2) for x in LU], [round(x, 2) for x in LV]))
if len(cent) != 10 or len(LU) != 4 or len(LV) != 3:
    print('V51_SANITY_FAIL 柱网与 v51 实测不符，中止不保存'); sys.exit(0)

# 3) 门窗/墙 BVH：柱间中点内侧查询，被挡的柱间不加挂落
tos = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('水榭_jiangnan_50_') and (o.name.endswith('_Openings') or o.name.endswith('_Walls'))]
verts = []; polys = []
for o in tos:
    m = o.matrix_world; base = len(verts)
    verts += [m @ v.co for v in o.data.vertices]
    polys += [[base + i for i in p.vertices] for p in o.data.polygons]
bvh = BVHTree.FromPolygons(verts, polys)
def W(lu_, lv_): return P0 + eL * lu_ + eS * lv_
def blocked(mid, plane, axis):
    if axis == 'u':
        n_in = Vector((-eS.x, -eS.y)) * (1 if plane > 2.8 else -1)
        pt = W(mid, plane)
    else:
        n_in = Vector((-eL.x, -eL.y)) * (1 if plane > 4.9 else -1)
        pt = W(plane, mid)
    for off in (0.10, 0.28, 0.5):
        p = Vector((pt.x + n_in.x * off, pt.y + n_in.y * off, 3.0))
        r = bvh.find_nearest(p)
        if r[0] is not None and (r[0] - p).length < 0.16: return True
    return False

ZTOP = 4.40; H = 0.62; TH = 0.050
bm = bmesh.new()
def bar(pa, pb, z0, z1, th=TH):
    d = pb - pa; Ln = d.length
    if Ln < 1e-4: return
    t = d / Ln; nrm = Vector((-t.y, t.x))
    zc = (z0 + z1) * 0.5; hz = abs(z1 - z0)
    cs = []
    for s in (0, 1):
        for sg in (-0.5, 0.5):
            for sgz in (-0.5, 0.5):
                p = pa + t * (Ln * s) + nrm * (th * sg)
                cs.append(bm.verts.new((p.x, p.y, zc + hz * sgz)))
    for q in [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]:
        bm.faces.new([cs[i] for i in q])

def panel(ca, cb, plane, axis):
    top = ZTOP; bot = ZTOP - H
    a = min(ca, cb); b = max(ca, cb)
    u0 = a + 0.22; u1 = b - 0.22          # 两端让开柱径
    if u1 - u0 < 0.75: return False
    def P(x): return W(x, plane) if axis == 'u' else W(plane, x)
    bar(P(a + 0.08), P(b - 0.08), top - 0.055, top, TH)           # 上枋
    bar(P(u0), P(u1), bot, bot + 0.045, TH)                       # 下枋
    bar(P(u0), P(u0 + 0.050), bot, top - 0.055, TH)               # 抱柱立边
    bar(P(u1 - 0.050), P(u1), bot, top - 0.055, TH)
    zi0 = bot + 0.045; zi1 = top - 0.055
    nc = 4; xs = [u0 + (u1 - u0) * k / nc for k in range(nc + 1)]
    for x in xs[1:-1]: bar(P(x - 0.016), P(x + 0.016), zi0, zi1, TH * 0.82)
    zm = (zi0 + zi1) * 0.5
    bar(P(u0), P(u1), zm - 0.018, zm + 0.018, TH * 0.9)
    m = 0.026
    for k in range(nc):
        a2 = xs[k] + 0.055; b2 = xs[k + 1] - 0.055
        if b2 - a2 < 0.10: continue
        for za, zb in ((zi0 + 0.04, zm - 0.05), (zm + 0.05, zi1 - 0.04)):
            if zb - za < 0.07: continue
            bar(P(a2), P(b2), zb - m, zb, TH * 0.72); bar(P(a2), P(b2), za, za + m, TH * 0.72)
            bar(P(a2), P(a2 + m), za, zb, TH * 0.72); bar(P(b2 - m), P(b2), za, zb, TH * 0.72)
            cm = (a2 + b2) * 0.5
            if b2 - a2 > 0.28: bar(P(cm - 0.015), P(cm + 0.015), za + m + 0.008, zb - m - 0.008, TH * 0.66)
    for x in [u0 + 0.05] + xs[1:-1] + [u1 - 0.05]:           # 下枋垂挂小云头
        bar(P(x - 0.026), P(x + 0.026), bot - 0.062, bot, TH * 0.9)
    return True

made = []; skipped = []
for lv_ in (LV[0], LV[-1]):
    for a, b in zip(LU[:-1], LU[1:]):
        if blocked((a + b) * 0.5, lv_, 'u'): skipped.append(('u', round(lv_, 2), round(a, 2), round(b, 2)))
        elif panel(a, b, lv_, 'u'): made.append(('u', round(lv_, 2), round(a, 2), round(b, 2)))
for lu_ in (LU[0], LU[-1]):
    for a, b in zip(LV[:-1], LV[1:]):
        if blocked((a + b) * 0.5, lu_, 'v'): skipped.append(('v', round(lu_, 2), round(a, 2), round(b, 2)))
        elif panel(a, b, lu_, 'v'): made.append(('v', round(lu_, 2), round(a, 2), round(b, 2)))
print('V51_PANELS made=%d skipped=%d' % (len(made), len(skipped)))
print('V51_MADE', made); print('V51_SKIP', skipped)
me = bpy.data.meshes.new('水榭_jiangnan_50_Guahuo'); bm.to_mesh(me); bm.free()
clay = bpy.data.materials.get('ClayGrey')
if clay: me.materials.append(clay)
ob = bpy.data.objects.new('水榭_jiangnan_50_Guahuo', me)
COL.users_collection[0].objects.link(ob)
print('V51_VERTS', len(me.vertices))
bpy.ops.wm.save_mainfile(); print('V51_SAVED')
