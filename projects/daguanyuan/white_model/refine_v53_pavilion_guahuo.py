# -*- coding: utf-8 -*-
# v53：给 3 座四角亭（亭·四角_jiangnan_43/44/49）四面柱间补花牙子挂落（楣子）。
# 为什么：三座亭四面透空、额枋下完全空着，柱枋关系单薄；江南亭榭常做倒挂楣子/花牙子，
#   与 v51/v52 厅堂的挂落同一套透空回纹语言，保持全园木构语汇统一。
# 适用条件：仅处理 43/44/49 三座四角亭；柱数必须为 4 且柱网近似矩形（LU、LV 各 2）；已存在 _Guahuo 则跳过。
#   亭子无门窗，四面全做；高度压到 0.46m 更接近亭榭楣子的比例，不挡坐槛视线。
import bpy, bmesh
from mathutils import Vector
import numpy as np

IDS = ['43', '44', '49']; PREF = '亭·四角_jiangnan_'; TH = 0.046; H = 0.46
clay = bpy.data.materials.get('ClayGrey')

def dedup(vals, tol=0.45):
    out = []
    for x in sorted(vals):
        if not out or x - out[-1] > tol: out.append(x)
    return out

for hid in IDS:
    pre = PREF + hid
    C = bpy.data.objects.get(pre + '_Columns'); B = bpy.data.objects.get(pre + '_Beams')
    if C is None or B is None: print('V53_SKIP', hid, 'no Columns/Beams'); continue
    if bpy.data.objects.get(pre + '_Guahuo') is not None: print('V53_SKIP', hid, 'exists'); continue
    mw = C.matrix_world; pts = [mw @ v.co for v in C.data.vertices]; n = len(pts)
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
    if len(cent) != 4: print('V53_SKIP', hid, 'cols=%d' % len(cent)); continue
    XY = np.array([[c.x, c.y] for c in cent]); mu = XY.mean(0)
    w, vv = np.linalg.eigh(np.cov((XY - mu).T))
    eL = Vector((float(vv[0, 1]), float(vv[1, 1]))).normalized(); eS = Vector((-eL.y, eL.x))
    pr = [((c.x - mu[0]) * eL.x + (c.y - mu[1]) * eL.y, (c.x - mu[0]) * eS.x + (c.y - mu[1]) * eS.y) for c in cent]
    LU = dedup([p[0] for p in pr], 0.55); LV = dedup([p[1] for p in pr], 0.55)
    if len(LU) != 2 or len(LV) != 2: print('V53_SKIP', hid, 'grid', LU, LV); continue
    cell = {}
    for i, (u, v) in enumerate(pr):
        k = (0 if abs(u - LU[0]) < abs(u - LU[1]) else 1, 0 if abs(v - LV[0]) < abs(v - LV[1]) else 1)
        cell.setdefault(k, []).append(cent[i])
    if len(cell) != 4: print('V53_SKIP', hid, 'cell missing'); continue
    WP = {k: Vector((sum(c.x for c in cs) / len(cs), sum(c.y for c in cs) / len(cs))) for k, cs in cell.items()}
    zs = [(B.matrix_world @ v.co).z for v in B.data.vertices]; ZTOP = min(zs) + 0.01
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
    def panel(pa, pb):
        d = pb - pa; Ln = d.length; t = d / Ln
        a = pa + t * 0.20; b = pb - t * 0.20
        dt = (b - a).length
        if dt < 0.75: return False
        top = ZTOP; bot = ZTOP - H
        P = lambda s: a + (b - a) * s
        bar(a - t * 0.10, b + t * 0.10, top - 0.050, top, TH)
        bar(a, b, bot, bot + 0.040, TH)
        bar(a, a + t * 0.046, bot, top - 0.050, TH)
        bar(b - t * 0.046, b, bot, top - 0.050, TH)
        zi0 = bot + 0.040; zi1 = top - 0.050
        nc = max(2, int(round(dt / 0.78))); xs = [i / nc for i in range(nc + 1)]
        for s in xs[1:-1]: bar(P(s) - t * 0.015, P(s) + t * 0.015, zi0, zi1, TH * 0.82)
        zm = (zi0 + zi1) * 0.5
        bar(a, b, zm - 0.016, zm + 0.016, TH * 0.9)
        m = 0.024
        for k in range(nc):
            ca = P(xs[k]) + t * 0.05; cb = P(xs[k + 1]) - t * 0.05
            if (cb - ca).length < 0.09: continue
            for za, zb in ((zi0 + 0.035, zm - 0.045), (zm + 0.045, zi1 - 0.035)):
                if zb - za < 0.06: continue
                bar(ca, cb, zb - m, zb, TH * 0.72); bar(ca, cb, za, za + m, TH * 0.72)
                bar(ca, ca + t * m, za, zb, TH * 0.72); bar(cb - t * m, cb, za, zb, TH * 0.72)
                cm = (ca + cb) * 0.5
                if (cb - ca).length > 0.26: bar(cm - t * 0.014, cm + t * 0.014, za + m + 0.007, zb - m - 0.007, TH * 0.66)
        # 花牙子：两下角各加 2 级小台阶雀替状托牙，衔接柱与下枋
        for sgn, edge in ((1, a), (-1, b)):
            for q in range(2):
                wq = 0.16 - q * 0.06; hq = 0.10 - q * 0.03
                bar(edge + sgn * t * (0.046 + q * 0.05), edge + sgn * t * (0.046 + q * 0.05 + wq), bot - 0.03 - hq, bot - 0.03, TH * 0.8)
        return True
    made = 0
    for ka, kb in [((0, 0), (1, 0)), ((0, 1), (1, 1)), ((0, 0), (0, 1)), ((1, 0), (1, 1))]:
        if panel(WP[ka], WP[kb]): made += 1
    me = bpy.data.meshes.new(pre + '_Guahuo'); bm.to_mesh(me); bm.free()
    if clay: me.materials.append(clay)
    ob = bpy.data.objects.new(pre + '_Guahuo', me); C.users_collection[0].objects.link(ob)
    print('V53_PAV %-4s ztop=%.2f made=%d verts=%d' % (hid, ZTOP, made, len(me.vertices)))
bpy.ops.wm.save_mainfile(); print('V53_SAVED')
