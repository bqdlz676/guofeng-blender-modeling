# -*- coding: utf-8 -*-
# v68：怡红院两件粗屏整件换为「雕花折屏」（沿用 v63 折屏的屏叶构造：边梃/四抹头/上下开光绦环板/亮框/四角云牙/八瓣团花/墩脚/站牙/屏顶云头，按各屏宽高重新铺排）：
#   `YH_Interior_Screen`（864v，1.90×0.96×2.20）→ 四扇曲折大屏（W 形折线，四叶）；
#   `YHv2_Interior_BedScreen`（576v，3.73×0.44×2.05）→ 六扇炕屏（浅锯齿折线，六叶，带合页轴）。
# 适用条件：两对象均整体替换（含其上游小附件），新屏以原世界 bbox 中心 xy 与 zmin/zmax 锚定，世界→局部用 matrix_world.inverted()。
import bpy, bmesh, math
from mathutils import Vector
PI = math.pi; PI2 = PI * 2

def leaf_lbox(bm, A, u, n, u0, u1, w0, w1, z0, z1):
    pts = []
    for z in (z0, z1):
        for (uu, ww) in [(u0,w0),(u1,w0),(u1,w1),(u0,w1)]:
            pts.append((A[0] + u[0]*uu + n[0]*ww, A[1] + u[1]*uu + n[1]*ww, z))
    vs = [bm.verts.new(p) for p in pts]
    for f in [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]:
        bm.faces.new([vs[i] for i in f])

def leaf_prism(bm, A, u, n, prof_uz, w0, w1):
    Ppt = [(A[0] + u[0]*uu, A[1] + u[1]*uu, zz) for uu, zz in prof_uz]
    a = [bm.verts.new((p[0] + n[0]*w0, p[1] + n[1]*w0, p[2])) for p in Ppt]
    b = [bm.verts.new((p[0] + n[0]*w1, p[1] + n[1]*w1, p[2])) for p in Ppt]
    nn = len(Ppt)
    for i in range(nn):
        j = (i + 1) % nn
        bm.faces.new([a[i], a[j], b[j], b[i]])
    bm.faces.new(a[::-1]); bm.faces.new(b)

def lathe_z(bm, cx, cy, prof, zbase, segs=10):
    rows = []
    for (r, dz) in prof:
        if r < 1e-6: rows.append(('c', bm.verts.new((cx, cy, zbase + dz))))
        else: rows.append(('r', [bm.verts.new((cx + r*math.cos(PI2*k/segs), cy + r*math.sin(PI2*k/segs), zbase + dz)) for k in range(segs)]))
    for i in range(len(rows) - 1):
        a, b = rows[i], rows[i+1]
        if a[0] == 'r' and b[0] == 'r':
            for k in range(segs):
                k2 = (k + 1) % segs
                bm.faces.new([a[1][k], a[1][k2], b[1][k2], b[1][k]])
        elif a[0] == 'c' and b[0] == 'r':
            for k in range(segs): bm.faces.new([a[1], b[1][(k+1)%segs], b[1][k]])
        else:
            for k in range(segs): bm.faces.new([a[1][k], a[1][(k+1)%segs], b[1]])

def screen_leaf2(bm, A, B, H):
    # 屏叶以 z=0 为地；基准屏叶参数取 v63（叶长 0.5966、高 2.10），按实际叶长 L 与总高 H 缩放 u/z
    dx, dy = B[0] - A[0], B[1] - A[1]; L = math.hypot(dx, dy)
    u = (dx / L, dy / L); n = (-u[1], u[0])
    ku = L / 0.5966; kz = H / 2.10
    def U(x): return x * ku
    def Z(z): return z * kz
    tw = 0.026
    # 边梃
    leaf_lbox(bm, A, u, n, 0.0, U(0.052), -tw, tw, Z(0.060), Z(2.10))
    leaf_lbox(bm, A, u, n, L - U(0.052), L, -tw, tw, Z(0.060), Z(2.10))
    # 四抹头
    for (z0, z1) in [(0.060, 0.130), (0.492, 0.556), (1.505, 1.575), (2.030, 2.10)]:
        leaf_lbox(bm, A, u, n, U(0.052), L - U(0.052), -tw, tw, Z(z0), Z(z1))
    # 下绦环板 + 开光凸框
    leaf_lbox(bm, A, u, n, U(0.052), L - U(0.052), -0.011, 0.011, Z(0.130), Z(0.492))
    for (u0, u1, z0, z1) in [(U(0.095), L - U(0.095), Z(0.170), Z(0.192)), (U(0.095), L - U(0.095), Z(0.430), Z(0.452)),
                             (U(0.095), U(0.117), Z(0.170), Z(0.452)), (L - U(0.117), L - U(0.095), Z(0.170), Z(0.452))]:
        leaf_lbox(bm, A, u, n, u0, u1, -0.019, 0.019, z0, z1)
    # 上绦环板 + 开光凸框
    leaf_lbox(bm, A, u, n, U(0.052), L - U(0.052), -0.011, 0.011, Z(1.575), Z(2.030))
    for (u0, u1, z0, z1) in [(U(0.095), L - U(0.095), Z(1.610), Z(1.632)), (U(0.095), L - U(0.095), Z(1.966), Z(1.988)),
                             (U(0.095), U(0.117), Z(1.610), Z(1.988)), (L - U(0.117), L - U(0.095), Z(1.610), Z(1.988))]:
        leaf_lbox(bm, A, u, n, u0, u1, -0.019, 0.019, z0, z1)
    # 中屏心绢面 + 亮框 + 四角云牙
    leaf_lbox(bm, A, u, n, U(0.052), L - U(0.052), -0.008, 0.008, Z(0.556), Z(1.505))
    for (u0, u1, z0, z1) in [(U(0.085), L - U(0.085), Z(0.590), Z(0.616)), (U(0.085), L - U(0.085), Z(1.419), Z(1.445)),
                             (U(0.085), U(0.111), Z(0.590), Z(1.445)), (L - U(0.111), L - U(0.085), Z(0.590), Z(1.445))]:
        leaf_lbox(bm, A, u, n, u0, u1, -0.017, 0.017, z0, z1)
    for cu in [U(0.111), L - U(0.111)]:
        s = 1 if cu < L / 2 else -1
        leaf_prism(bm, A, u, n, [(cu, Z(0.616)), (cu + s*U(0.070), Z(0.616)), (cu + s*U(0.040), Z(0.640)), (cu + s*U(0.016), Z(0.675)), (cu, Z(0.705))], -0.016, 0.016)
        leaf_prism(bm, A, u, n, [(cu, Z(1.419)), (cu + s*U(0.070), Z(1.419)), (cu + s*U(0.040), Z(1.395)), (cu + s*U(0.016), Z(1.360)), (cu, Z(1.330))], -0.016, 0.016)
    # 屏心正中八瓣团花
    mid_u = L / 2; mid_z = Z(1.03)
    for k in range(8):
        a = PI2 * k / 8
        cu = mid_u + 0.085 * kz * math.cos(a); cz = mid_z + 0.085 * kz * math.sin(a)
        pts = []
        for j in range(4):
            b = a + PI2 / 4 * j
            pts.append((cu + 0.024 * kz * math.cos(b), cz + 0.024 * kz * math.sin(b)))
        leaf_prism(bm, A, u, n, pts, -0.015, 0.015)
    lathe_prof = [(0.0, -0.020), (0.034 * kz, -0.012), (0.040 * kz, 0.006), (0.032 * kz, 0.020), (0.0, 0.026)]
    # 花心圆钮（沿屏叶法向压在团花中心）：简化用极小八边凸台代替
    pts = [(mid_u + 0.036 * kz * math.cos(PI2 * j / 8), mid_z + 0.036 * kz * math.sin(PI2 * j / 8)) for j in range(8)]
    leaf_prism(bm, A, u, n, pts, -0.022, 0.022)
    # 墩脚与站牙
    leaf_lbox(bm, A, u, n, -U(0.030), L + U(0.030), -0.090, 0.090, Z(0.0), Z(0.062))
    leaf_lbox(bm, A, u, n, U(0.020), L - U(0.020), -0.070, 0.070, Z(0.062), Z(0.090))
    leaf_prism(bm, A, u, n, [(U(0.010), Z(0.090)), (U(0.010), Z(0.470)), (U(0.040), Z(0.360)), (U(0.085), Z(0.255)), (U(0.130), Z(0.180)), (U(0.195), Z(0.090))], -0.022, 0.022)
    leaf_prism(bm, A, u, n, [(L - U(0.010), Z(0.090)), (L - U(0.010), Z(0.470)), (L - U(0.040), Z(0.360)), (L - U(0.085), Z(0.255)), (L - U(0.130), Z(0.180)), (L - U(0.195), Z(0.090))], -0.022, 0.022)
    # 屏顶云头（正反两面）
    for ww in (-1, 1):
        leaf_prism(bm, A, u, n, [(L/2 - 0.055*ku, Z(2.10 - 0.010)), (L/2 + 0.055*ku, Z(2.10 - 0.010)), (L/2 + 0.030*ku, Z(2.10) + 0.035*kz), (L/2, Z(2.10) + 0.055*kz), (L/2 - 0.030*ku, Z(2.10) + 0.035*kz)], ww*0.026, ww*0.036)

def build_screen(bm, hinges, H):
    for i in range(len(hinges) - 1):
        screen_leaf2(bm, hinges[i], hinges[i+1], H)
    for (hx, hy) in hinges[1:-1]:
        lathe_z(bm, hx, hy, [(0, 0.085), (0.022, 0.085), (0.022, 1.93), (0, 1.93)], 0, 10)
        lathe_z(bm, hx, hy, [(0, 0.085), (0.030, 0.085), (0.030, 0.125), (0, 0.125)], 0, 10)
        lathe_z(bm, hx, hy, [(0, 1.89), (0.030, 1.89), (0.030, 1.93), (0, 1.93)], 0, 10)

def swap(o, hinges, H):
    mw = o.matrix_world; mwi = mw.inverted(); me = o.data
    ws = [mw @ v.co for v in me.vertices]
    cx = (min(p.x for p in ws) + max(p.x for p in ws)) / 2
    cy = (min(p.y for p in ws) + max(p.y for p in ws)) / 2
    zmin = min(p.z for p in ws); zmax = max(p.z for p in ws)
    bm = bmesh.new()
    build_screen(bm, hinges, H)
    for v in bm.verts:
        v.co = mwi @ Vector((cx + v.co.x, cy + v.co.y, zmin + v.co.z))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free(); me.update()
    ws2 = [mw @ v.co for v in me.vertices]
    print('  %s -> v=%d world x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f (orig z %.2f..%.2f)' % (
        o.name, len(ws2), min(p.x for p in ws2), max(p.x for p in ws2), min(p.y for p in ws2), max(p.y for p in ws2), min(p.z for p in ws2), max(p.z for p in ws2), zmin, zmax))

def main():
    o = bpy.data.objects.get('YH_Interior_Screen')
    if o and not o.get('wm_v68'):
        origH = 2.20; H = origH / 1.02619
        # 四扇 W 形：x 均分，y 前后起伏（两端靠后、中铰靠前、中央靠前最多）
        hinges = [(-0.88, 0.66), (-0.44, 0.30), (0.0, 0.06), (0.44, 0.30), (0.88, 0.66)]
        swap(o, hinges, H); o['wm_v68'] = 'qushe_4'
    o = bpy.data.objects.get('YHv2_Interior_BedScreen')
    if o and not o.get('wm_v68'):
        origH = 2.05; H = origH / 1.02619
        xs = [-1.865 + i * 0.62167 for i in range(7)]
        ys = [-0.06, 0.06, -0.06, 0.06, -0.06, 0.06, -0.06]
        hinges = list(zip(xs, ys))
        swap(o, hinges, H); o['wm_v68'] = 'kangping_6'
    bpy.ops.wm.save_mainfile(); print('V68_SAVED')

main()