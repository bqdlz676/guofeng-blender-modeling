# -*- coding: utf-8 -*-
# v63：全园同族室内陈设三族一次升级（每族 9 件复制件）
#   A) `*_IncenseStand`（210 顶点高脚方几 + 素块香炉）→ 束腰三弯腿高香几（托泥、罗锅枨矮老、四面牙条云牙）＋双耳三足盖炉；
#   B) `*_Interior_Screen`（1320 顶点竖素板折屏）→ 五扇 V 形折屏（冰裂式攒框三段：上/下开光绦环板、中绢心亮框角牙、站牙云头、屏脚木墩、合页轴）；
#   C) `*_Interior_FloorVase`（522 顶点低面数瓶 + 球团花）→ 落地大梅瓶（圈足、鼓腹、短颈唇口、肩足弦纹）＋四主枝梅花（五瓣花 + 花蕊 + 花苞）。
# 适用条件：MCP 实时 GUI 会话内执行；按局部 bbox/连通域认领，对象名与 matrix_world 不变；已带 wm_v63 标签的跳过。
import bpy, bmesh, math
from mathutils import Vector

CLAY = bpy.data.materials.get('ClayGrey')
PI2 = math.pi * 2

# ---------------- 基础几何 ----------------
def box(bm, x0, x1, y0, y1, z0, z1):
    if x1 < x0: x0, x1 = x1, x0
    if y1 < y0: y0, y1 = y1, y0
    if z1 < z0: z0, z1 = z1, z0
    vs = [bm.verts.new(p) for p in [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]]
    for f in [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]:
        bm.faces.new([vs[i] for i in f])

def lathe(bm, cx, cy, prof, base, segs=24, ex=1.0, ey=1.0):
    # prof 为 [(r,z)] 相对 base 的高度；base 为底面世界/局部 z
    rows = []
    for (r, z) in prof:
        if r < 1e-6: rows.append(('c', bm.verts.new((cx, cy, base + z))))
        else: rows.append(('r', [bm.verts.new((cx + r*ex*math.cos(PI2*k/segs), cy + r*ey*math.sin(PI2*k/segs), base + z)) for k in range(segs)]))
    for i in range(len(rows) - 1):
        a, b = rows[i], rows[i+1]
        if a[0] == 'r' and b[0] == 'r':
            for k in range(segs):
                k2 = (k + 1) % segs
                bm.faces.new([a[1][k], a[1][k2], b[1][k2], b[1][k]])
        elif a[0] == 'c' and b[0] == 'r':
            for k in range(segs):
                bm.faces.new([a[1], b[1][(k+1)%segs], b[1][k]])
        else:
            for k in range(segs):
                bm.faces.new([a[1][k], a[1][(k+1)%segs], b[1]])

def lathe_ring(bm, cx, cy, section, base, segs=24):
    grid = [[bm.verts.new((cx + r*math.cos(PI2*k/segs), cy + r*math.sin(PI2*k/segs), base + z)) for (r, z) in section] for k in range(segs)]
    ns = len(section)
    for k in range(segs):
        k2 = (k + 1) % segs
        for j in range(ns):
            bm.faces.new([grid[k][j], grid[k][(j+1)%ns], grid[k2][(j+1)%ns], grid[k2][j]])

def prism_x(bm, prof, y0, y1):
    A = [bm.verts.new((x, y0, z)) for x, z in prof]; B = [bm.verts.new((x, y1, z)) for x, z in prof]
    n = len(prof)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([A[i], A[j], B[j], B[i]])
    bm.faces.new(A[::-1]); bm.faces.new(B)

def prism_y(bm, prof, x0, x1):
    A = [bm.verts.new((x0, y, z)) for y, z in prof]; B = [bm.verts.new((x1, y, z)) for y, z in prof]
    n = len(prof)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([A[i], A[j], B[j], B[i]])
    bm.faces.new(A[::-1]); bm.faces.new(B)

def rod(bm, p0, p1, w0, w1):
    # 空间两点的方截面细杆（梅枝/花梗），w0/w1 为起点/终点半宽
    P0 = Vector(p0); P1 = Vector(p1); d = P1 - P0
    ln = d.length or 1e-6; d = d / ln
    up = Vector((0, 0, 1)) if abs(d.z) < 0.92 else Vector((1, 0, 0))
    a = d.cross(up).normalized(); b = d.cross(a).normalized()
    vs = []
    for (P, w) in [(P0, w0), (P1, w1)]:
        for (sa, sb) in [(1,1),(1,-1),(-1,-1),(-1,1)]:
            vs.append(bm.verts.new(P + a*(sa*w) + b*(sb*w)))
    for f in [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]:
        bm.faces.new([vs[i] for i in f])

# ================= A. 高香几 + 双耳三足盖炉 =================
def xiangji(bm, cx, cy, zf, H=0.84):
    hx = 0.23
    # 几面（冰盘沿 + 边抹线）
    box(bm, cx-hx, cx+hx, cy-hx, cy+hx, zf+H-0.062, zf+H)
    box(bm, cx-hx+0.020, cx+hx-0.020, cy-hx+0.020, cy+hx-0.020, zf+H-0.082, zf+H-0.062)
    # 束腰（四面内收 0.035）
    box(bm, cx-hx+0.035, cx+hx-0.035, cy-hx+0.035, cy+hx-0.035, zf+H-0.145, zf+H-0.082)
    # 四面牙条 + 云头垂牙
    zt = H - 0.145; zb = H - 0.265
    for s in (-1, 1):
        # 前后
        y0 = cy + s*(hx-0.035); y1 = y0 - s*0.030
        box(bm, cx-0.165, cx+0.165, y0, y1, zf+zb, zf+zt)
        for sx in (-1, 1):
            xa = cx + sx*0.165
            prof = [(xa, zf+zb), (xa - sx*0.095, zf+zb), (xa - sx*0.085, zf+zb-0.022), (xa - sx*0.055, zf+zb-0.032),
                    (xa - sx*0.030, zf+zb-0.060), (xa, zf+zb-0.070)]
            prism_x(bm, prof, min(y0, y1), max(y0, y1))
        # 左右
        x0 = cx + s*(hx-0.035); x1 = x0 - s*0.030
        box(bm, x0, x1, cy-0.165, cy+0.165, zf+zb, zf+zt)
        for sy in (-1, 1):
            ya = cy + sy*0.165
            prof = [(ya, zf+zb), (ya - sy*0.095, zf+zb), (ya - sy*0.085, zf+zb-0.022), (ya - sy*0.055, zf+zb-0.032),
                    (ya - sy*0.030, zf+zb-0.060), (ya, zf+zb-0.070)]
            prism_y(bm, prof, min(x0, x1), max(x0, x1))
    # 四条三弯腿（对角外鼓，小马蹄）
    levels = [(H-0.085, 0.000, 0.030, 0.034), (H-0.18, 0.026, 0.028, 0.031), (H-0.32, 0.046, 0.026, 0.029),
              (H-0.46, 0.040, 0.026, 0.029), (H-0.58, 0.034, 0.028, 0.031), (H-0.70, 0.050, 0.034, 0.036), (H-0.78, 0.052, 0.038, 0.040), (H-0.805, 0.044, 0.040, 0.042)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx0 = cx + sx*(hx-0.070); cy0 = cy + sy*(hx-0.070)
            prev = None
            for (z, off, hw, ht) in levels:
                dx = sx*off*0.7071; dy = sy*off*0.7071
                px, py = cx0 + dx, cy0 + dy
                ring = [(px-hw, py-ht, zf+z), (px+hw, py-ht, zf+z), (px+hw, py+ht, zf+z), (px-hw, py+ht, zf+z)]
                vs = [bm.verts.new(p) for p in ring]
                if prev is None:
                    bm.faces.new(vs[::-1])
                else:
                    for i in range(4):
                        j = (i + 1) % 4
                        bm.faces.new([prev[i], prev[j], vs[j], vs[i]])
                prev = vs
            bm.faces.new(prev)
    # 托泥（方环底座）与四角小龟脚
    for s in (-1, 1):
        box(bm, cx-0.27, cx+0.27, cy+s*0.235-0.032, cy+s*0.235+0.032, zf+0.0, zf+0.062)
        box(bm, cx+s*0.235-0.032, cx+s*0.235+0.032, cy-0.27, cy+0.27, zf+0.0, zf+0.062)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(bm, cx+sx*0.245-0.045, cx+sx*0.245+0.045, cy+sy*0.245-0.045, cy+sy*0.245+0.045, zf+0.0, zf+0.025)
    # 四面罗锅枨（z≈0.18）+ 矮老
    for s in (-1, 1):
        box(bm, cx-0.175, cx+0.175, cy+s*0.185-0.016, cy+s*0.185+0.016, zf+0.175, zf+0.205)
        box(bm, cx+s*0.185-0.016, cx+s*0.185+0.016, cy-0.175, cy+0.175, zf+0.175, zf+0.205)
        box(bm, cx-0.014, cx+0.014, cy+s*0.185-0.013, cy+s*0.185+0.013, zf+0.205, zf+zb)
        box(bm, cx+s*0.185-0.013, cx+s*0.185+0.013, cy-0.014, cy+0.014, zf+0.205, zf+zb)
    # ---- 炉顶：双耳三足盖炉 ----
    z0 = zf + H
    # 三足
    for k in range(3):
        a = PI2*k/3 + math.pi/2
        lathe(bm, cx + 0.092*math.cos(a), cy + 0.092*math.sin(a), [(0,0),(0.020,0.0),(0.024,0.018),(0.020,0.055),(0,0.055)], z0, 8)
    # 炉身
    lathe(bm, cx, cy, [(0,0.024),(0.060,0.024),(0.100,0.044),(0.128,0.084),(0.133,0.128),(0.120,0.158),(0.134,0.170),(0.140,0.181),(0.123,0.181),(0.112,0.158),(0.117,0.124),(0.100,0.074),(0,0.054)], z0, 28)
    # 双耳（冲耳/朝天耳）
    for s in (-1, 1):
        box(bm, cx+s*0.126-0.014, cx+s*0.126+0.014, cy-0.020, cy+0.020, z0+0.165, z0+0.252)
        box(bm, cx+s*0.126-0.020, cx+s*0.126+0.020, cy-0.026, cy+0.026, z0+0.246, z0+0.262)
    # 炉盖（穹顶 + 宝珠钮）
    lathe(bm, cx, cy, [(0,0.176),(0.130,0.176),(0.126,0.192),(0.106,0.222),(0.070,0.247),(0.036,0.259),(0.022,0.264),(0.027,0.280),(0.020,0.292),(0,0.296)], z0, 28)
    # 盖顶六瓣云纹小脊
    lathe_ring(bm, cx, cy, [(0.088,0.226),(0.108,0.214),(0.114,0.228),(0.092,0.240)], z0, 28)

# ================= B. 五扇折屏 =================
def leaf_lbox(bm, A, u, n, u0, u1, w0, w1, z0, z1):
    # A: 屏叶左铰点 (x,y)；u: 沿屏叶单位向量；n: 法向；u0..u1 沿叶、w0..w1 法向厚度、z 绝对局部高度
    pts = []
    for z in (z0, z1):
        for (uu, ww) in [(u0,w0),(u1,w0),(u1,w1),(u0,w1)]:
            pts.append((A[0] + u[0]*uu + n[0]*ww, A[1] + u[1]*uu + n[1]*ww, z))
    vs = [bm.verts.new(p) for p in pts]
    for f in [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]:
        bm.faces.new([vs[i] for i in f])

def leaf_prism(bm, A, u, n, prof_uz, w0, w1):
    # 在屏叶平面 (u,z) 内的轮廓沿法向 w0..w1 挤出（站牙/角牙）
    def P(uu, zz): return (A[0] + u[0]*uu, A[1] + u[1]*uu, zz)
    Ppt = [P(uu, zz) for uu, zz in prof_uz]
    a = [bm.verts.new((p[0] + n[0]*w0, p[1] + n[1]*w0, p[2])) for p in Ppt]
    b = [bm.verts.new((p[0] + n[0]*w1, p[1] + n[1]*w1, p[2])) for p in Ppt]
    nn = len(Ppt)
    for i in range(nn):
        j = (i + 1) % nn
        bm.faces.new([a[i], a[j], b[j], b[i]])
    bm.faces.new(a[::-1]); bm.faces.new(b)

def screen_leaf(bm, A, B, zf):
    dx, dy = B[0] - A[0], B[1] - A[1]; L = math.hypot(dx, dy)
    u = (dx / L, dy / L); n = (-u[1], u[0])
    tw = 0.026; H = 2.10
    # 边梃
    leaf_lbox(bm, A, u, n, 0.0, 0.052, -tw, tw, zf+0.060, zf+H)
    leaf_lbox(bm, A, u, n, L-0.052, L, -tw, tw, zf+0.060, zf+H)
    # 抹头：下、中下、中上、上顶
    for (z0, z1) in [(0.060, 0.130), (0.492, 0.556), (1.505, 1.575), (2.030, H)]:
        leaf_lbox(bm, A, u, n, 0.052, L-0.052, -tw, tw, zf+z0, zf+z1)
    # 下绦环板（实板 + 开光凸框）
    leaf_lbox(bm, A, u, n, 0.052, L-0.052, -0.011, 0.011, zf+0.130, zf+0.492)
    for (u0, u1, z0, z1) in [(0.095, L-0.095, 0.170, 0.170+0.022), (0.095, L-0.095, 0.452-0.022, 0.452),
                             (0.095, 0.095+0.022, 0.170, 0.452), (L-0.117, L-0.095, 0.170, 0.452)]:
        leaf_lbox(bm, A, u, n, u0, u1, -0.019, 0.019, zf+z0, zf+z1)
    # 上绦环板
    leaf_lbox(bm, A, u, n, 0.052, L-0.052, -0.011, 0.011, zf+1.575, zf+2.030)
    for (u0, u1, z0, z1) in [(0.095, L-0.095, 1.610, 1.632), (0.095, L-0.095, 1.988-0.022, 1.988),
                             (0.095, 0.117, 1.610, 1.988), (L-0.117, L-0.095, 1.610, 1.988)]:
        leaf_lbox(bm, A, u, n, u0, u1, -0.019, 0.019, zf+z0, zf+z1)
    # 中屏心：绢面（略凹）+ 亮框 + 四角云牙
    leaf_lbox(bm, A, u, n, 0.052, L-0.052, -0.008, 0.008, zf+0.556, zf+1.505)
    for (u0, u1, z0, z1) in [(0.085, L-0.085, 0.590, 0.590+0.026), (0.085, L-0.085, 1.445-0.026, 1.445),
                             (0.085, 0.111, 0.590, 1.445), (L-0.111, L-0.085, 0.590, 1.445)]:
        leaf_lbox(bm, A, u, n, u0, u1, -0.017, 0.017, zf+z0, zf+z1)
    for (cu, cu2, cu3) in [(0.111, 0.185, 0.616), (L-0.111, L-0.185, 0.616)]:
        s = 1 if cu < L/2 else -1
        leaf_prism(bm, A, u, n, [(cu, zf+0.616), (cu + s*0.070, zf+0.616), (cu + s*0.040, zf+0.640), (cu + s*0.016, zf+0.675), (cu, zf+0.705)], -0.016, 0.016)
        leaf_prism(bm, A, u, n, [(cu, zf+1.419), (cu + s*0.070, zf+1.419), (cu + s*0.040, zf+1.395), (cu + s*0.016, zf+1.360), (cu, zf+1.330)], -0.016, 0.016)
    # 屏心正中团花（圆形开光：八瓣菱花环 + 圆心）
    mid_u = L / 2; mid_z = zf + 1.03
    for k in range(8):
        a = PI2 * k / 8
        cu = mid_u + 0.085*math.cos(a); cz = mid_z + 0.085*math.sin(a)
        pts = []
        for j in range(4):
            b = a + PI2/4*j + PI2/8
            pts.append((cu + 0.022*math.cos(b) if False else mid_u + 0.085*math.cos(a) + 0.024*math.cos(a + PI2/4*j), cz + 0.024*math.sin(a + PI2/4*j)))
        leaf_prism(bm, A, u, n, pts, -0.015, 0.015)
    # 墩脚（木墩 + 两端云头）与站牙
    leaf_lbox(bm, A, u, n, -0.030, L+0.030, -0.090, 0.090, zf+0.0, zf+0.062)
    leaf_lbox(bm, A, u, n, 0.020, L-0.020, -0.070, 0.070, zf+0.062, zf+0.090)
    leaf_prism(bm, A, u, n, [(0.010, zf+0.090), (0.010, zf+0.470), (0.040, zf+0.360), (0.085, zf+0.255), (0.130, zf+0.180), (0.195, zf+0.090)], -0.022, 0.022)
    leaf_prism(bm, A, u, n, [(L-0.010, zf+0.090), (L-0.010, zf+0.470), (L-0.040, zf+0.360), (L-0.085, zf+0.255), (L-0.130, zf+0.180), (L-0.195, zf+0.090)], -0.022, 0.022)
    # 屏叶上端小云头（正反两面）
    for ww in (-1, 1):
        leaf_prism(bm, A, u, n, [(L/2-0.055, zf+H-0.010), (L/2+0.055, zf+H-0.010), (L/2+0.030, zf+H+0.035), (L/2, zf+H+0.055), (L/2-0.030, zf+H+0.035)], ww*0.026, ww*0.036)

def folding_screen(bm, hinge_x, hinge_y, zf):
    pts = list(zip(hinge_x, hinge_y))
    for i in range(len(pts) - 1):
        screen_leaf(bm, pts[i], pts[i+1], zf)
    # 合页轴（相邻屏叶铰点竖轴）
    for (hx, hy) in pts[1:-1]:
        lathe(bm, hx, hy, [(0, 0.085),(0.022, 0.085),(0.022, 1.93),(0, 1.93)], zf, 10)
        lathe(bm, hx, hy, [(0, 0.085),(0.030, 0.085),(0.030, 0.125),(0, 0.125)], zf, 10)
        lathe(bm, hx, hy, [(0, 1.89),(0.030, 1.89),(0.030, 1.93),(0, 1.93)], zf, 10)

# ================= C. 落地大梅瓶 + 梅枝 =================
def blossom(bm, p, nrm, r, seed=0.0):
    # 五瓣梅花：以 nrm 为法线的平面内五枚椭圆花瓣 + 花蕊
    nv = Vector(nrm).normalized()
    ref = Vector((0, 0, 1)) if abs(nv.z) < 0.9 else Vector((1, 0, 0))
    u = nv.cross(ref).normalized(); v = nv.cross(u).normalized()
    P = Vector(p)
    for k in range(5):
        a = PI2 * k / 5 + seed
        d = (u * math.cos(a) + v * math.sin(a))
        t = (-u * math.sin(a) + v * math.cos(a))
        c = P + d * (r * 0.62)
        poly = [(-0.26, 0.0), (-0.30, 0.35), (-0.15, 0.82), (0.15, 0.82), (0.30, 0.35), (0.26, 0.0)]   # 沿 d（x）与 t（y）
        A = []; B = []
        for (x, y) in poly:
            q = c + d * (x * r) + t * (y * r * 0.92)
            A.append(bm.verts.new(q + nv * (0.006 + 0.008 * y)))
            B.append(bm.verts.new(q - nv * (0.006 + 0.008 * y)))
        nn = len(poly)
        for i in range(nn):
            j = (i + 1) % nn
            bm.faces.new([A[i], A[j], B[j], B[i]])
        bm.faces.new(A[::-1]); bm.faces.new(B)
    # 花蕊
    lathe(bm, P.x + nv.x*0.012, P.y + nv.y*0.012, [(0, -0.010),(0.014, -0.004),(0.013, 0.010),(0, 0.016)], P.z, 8)

def bud(bm, p, nrm, r):
    nv = Vector(nrm).normalized()
    # 小花苞：沿法线方向的水滴形
    P = Vector(p) + nv * 0.012
    rod(bm, (P.x, P.y, P.z), (P.x + nv.x*r*2.2, P.y + nv.y*r*2.2, P.z + nv.z*r*2.2), r*0.9, r*0.15)

def floor_vase(bm, cx, cy, zf, h=1.04):
    s = h / 1.04
    prof = [(0,0),(0.185,0),(0.200,0.018),(0.228,0.050),(0.255,0.100),(0.288,0.195),(0.318,0.330),(0.336,0.460),(0.332,0.565),
            (0.306,0.670),(0.262,0.760),(0.205,0.840),(0.158,0.895),(0.130,0.935),(0.122,0.972),(0.146,0.995),(0.156,1.018),(0.150,1.040),
            (0.128,1.040),(0.116,1.010),(0.112,0.985),(0,0.980)]
    lathe(bm, cx, cy, [(r*s, z*s) for r, z in prof], zf, 36)
    # 足部弦纹与肩部弦纹
    lathe_ring(bm, cx, cy, [(0.205*s, 0.062*s),(0.240*s, 0.062*s),(0.240*s, 0.090*s),(0.205*s, 0.090*s)], zf, 36)
    lathe_ring(bm, cx, cy, [(0.268*s, 0.800*s),(0.288*s, 0.800*s),(0.288*s, 0.830*s),(0.268*s, 0.830*s)], zf, 36)
    lathe_ring(bm, cx, cy, [(0.130*s, 0.958*s),(0.150*s, 0.958*s),(0.150*s, 0.978*s),(0.130*s, 0.978*s)], zf, 36)
    # 肩部八道如意云肩棱（浮雕凸条，竖贴肩弧）
    for k in range(8):
        a = PI2 * k / 8 + PI2/16
        ca, sa = math.cos(a), math.sin(a)
        tx, ty = -sa, ca
        prof_r = [(0.250, 0.790), (0.284, 0.735), (0.308, 0.660), (0.326, 0.580)]   # 半径比瓶肩外扩 0.012，保证棱浮出瓶面
        # 每段贴 4 点棱：底边左右 + 凸起顶边左右
        rings = []
        for i, (r, z) in enumerate(prof_r):
            xx = cx + r*s*ca; yy = cy + r*s*sa
            hw = 0.020
            rings.append([(xx - tx*hw, yy - ty*hw, zf + z*s), (xx + tx*hw, yy + ty*hw, zf + z*s),
                          (xx + ca*0.016 + tx*hw, yy + sa*0.016 + ty*hw, zf + z*s), (xx + ca*0.016 - tx*hw, yy + sa*0.016 - ty*hw, zf + z*s)])
        for i in range(len(rings) - 1):
            vs0 = [bm.verts.new(p) for p in rings[i]]; vs1 = [bm.verts.new(p) for p in rings[i+1]]
            for j in range(4):
                j2 = (j + 1) % 4
                bm.faces.new([vs0[j], vs0[j2], vs1[j2], vs1[j]])
            bm.faces.new(vs0[::-1]); bm.faces.new(vs1)
    # ---- 梅枝（从瓶口 zf+h 起） ----
    mouth = Vector((cx, cy, zf + h - 0.02))
    def mk(pts, w):
        for i in range(len(pts) - 1):
            rod(bm, pts[i], pts[i+1], w * (1 - 0.25*i/max(1,len(pts)-1)), w * (1 - 0.25*(i+1)/max(1,len(pts)-1)))
    # 主枝 1：左上
    b1 = [mouth + Vector((-0.02, 0.0, -0.04)), mouth + Vector((-0.10, 0.04, 0.20)), mouth + Vector((-0.24, 0.08, 0.44)), mouth + Vector((-0.38, 0.12, 0.68)), mouth + Vector((-0.46, 0.16, 0.90))]
    mk(b1, 0.018)
    mk([b1[2], b1[2] + Vector((-0.12, -0.08, 0.16)), b1[2] + Vector((-0.20, -0.14, 0.28))], 0.011)
    mk([b1[3], b1[3] + Vector((0.06, 0.10, 0.14)), b1[3] + Vector((0.10, 0.16, 0.26))], 0.010)
    # 主枝 2：右上
    b2 = [mouth + Vector((0.02, 0.02, -0.04)), mouth + Vector((0.12, -0.02, 0.22)), mouth + Vector((0.26, 0.0, 0.46)), mouth + Vector((0.38, -0.04, 0.70)), mouth + Vector((0.44, -0.08, 0.92))]
    mk(b2, 0.018)
    mk([b2[2], b2[2] + Vector((0.10, 0.10, 0.14)), b2[2] + Vector((0.16, 0.18, 0.26))], 0.010)
    mk([b2[3], b2[3] + Vector((-0.04, 0.10, 0.14)), b2[3] + Vector((-0.06, 0.15, 0.24))], 0.009)
    # 主枝 3：前伸（−y）
    b3 = [mouth + Vector((0.0, -0.03, -0.04)), mouth + Vector((-0.04, -0.14, 0.20)), mouth + Vector((-0.12, -0.28, 0.42)), mouth + Vector((-0.18, -0.40, 0.60)), mouth + Vector((-0.24, -0.46, 0.76))]
    mk(b3, 0.016)
    mk([b3[2], b3[2] + Vector((0.12, -0.10, 0.12)), b3[2] + Vector((0.20, -0.16, 0.22))], 0.010)
    mk([b3[1], b3[1] + Vector((0.10, -0.12, 0.12)), b3[1] + Vector((0.16, -0.20, 0.20))], 0.009)
    # 主枝 4：后上（+y）
    b4 = [mouth + Vector((0.0, 0.03, -0.04)), mouth + Vector((0.06, 0.14, 0.22)), mouth + Vector((0.04, 0.26, 0.46)), mouth + Vector((0.10, 0.34, 0.68)), mouth + Vector((0.16, 0.38, 0.84))]
    mk(b4, 0.015)
    mk([b4[2], b4[2] + Vector((-0.10, 0.08, 0.10)), b4[2] + Vector((-0.17, 0.13, 0.20))], 0.009)
    # 花与苞（位置在枝梢/枝节，法线取向外上方）
    blos = [(b1[4], (-0.5, 0.2, 0.8), 0.048), (b1[3] + Vector((-0.07, -0.03, 0.17)), (-0.4, -0.3, 0.8), 0.043),
            (b1[2] + Vector((-0.20, -0.14, 0.28)), (-0.6, -0.3, 0.6), 0.045), (b1[3] + Vector((0.10, 0.16, 0.27)), (0.2, 0.5, 0.8), 0.040),
            (b2[4], (0.5, -0.2, 0.8), 0.048), (b2[2] + Vector((0.16, 0.18, 0.27)), (0.4, 0.5, 0.7), 0.044),
            (b2[3] + Vector((-0.06, 0.15, 0.25)), (-0.2, 0.5, 0.8), 0.040),
            (b3[3] + Vector((0.05, -0.03, 0.10)), (0.1, -0.7, 0.7), 0.047), (b3[2] + Vector((0.20, -0.16, 0.23)), (0.6, -0.5, 0.6), 0.042),
            (b3[1] + Vector((0.16, -0.20, 0.21)), (0.6, -0.5, 0.5), 0.040),
            (b4[4], (0.3, 0.5, 0.8), 0.046), (b4[2] + Vector((-0.17, 0.13, 0.21)), (-0.4, 0.5, 0.7), 0.041)]
    for i, (p, nrm, r) in enumerate(blos):
        blossom(bm, p, nrm, r, seed=0.5 * i)
    buds = [(b1[4] + Vector((-0.03, -0.05, 0.06)), (-0.5, -0.2, 0.8), 0.016), (b2[4] + Vector((0.06, 0.05, 0.04)), (0.5, 0.3, 0.8), 0.015),
            (b3[4] + Vector((-0.05, 0.04, 0.05)), (-0.3, -0.5, 0.8), 0.015), (b4[4] + Vector((0.05, 0.02, 0.05)), (0.3, 0.5, 0.8), 0.015),
            (b1[1] + Vector((-0.05, 0.06, 0.10)), (-0.3, 0.4, 0.8), 0.014), (b2[1] + Vector((0.08, -0.06, 0.08)), (0.4, -0.3, 0.8), 0.014)]
    for (p, nrm, r) in buds:
        bud(bm, p, nrm, r)

# ---------------- 替换通用流程 ----------------
def size_local(o):
    xs = [v.co.x for v in o.data.vertices]; ys = [v.co.y for v in o.data.vertices]; zs = [v.co.z for v in o.data.vertices]
    return min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)

def swap_in(o, bm, tag):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = o.data; nm = o.name; mw = o.matrix_world.copy(); colls = list(o.users_collection)
    newme = bpy.data.meshes.new(me.name + '_v63')
    bm.to_mesh(newme); bm.free()
    if CLAY: newme.materials.append(CLAY)
    ob = bpy.data.objects.new(nm + '_v63tmp', newme)
    for c in colls: c.objects.link(ob)
    ob.matrix_world = mw
    ob['wm_v63'] = tag
    bpy.data.objects.remove(o, do_unlink=True)
    if me.users == 0: bpy.data.meshes.remove(me)
    ob.name = nm
    print('V63_OK %-32s tag=%-11s verts=%d faces=%d' % (nm, tag, len(newme.vertices), len(newme.polygons)))

def main():
    cnt = [0, 0, 0]
    for o in list(bpy.context.scene.objects):
        if o.type != 'MESH' or o.get('wm_v63'): continue
        nm = o.name
        xs0, xs1, ys0, ys1, zs0, zs1 = size_local(o)
        Lx = xs1 - xs0; Ly = ys1 - ys0; Lz = zs1 - zs0
        bm = None
        if 'IncenseStand' in nm and 0.55 < Lx < 0.70 and 0.55 < Ly < 0.70 and 1.05 < Lz < 1.25:
            zf = zs0; cx = (xs0 + xs1) / 2; cy = (ys0 + ys1) / 2   # 原几最低点 1.73 是压在毯面上的，直接沿用
            bm = bmesh.new(); xiangji(bm, cx, cy, zf, 0.84); cnt[0] += 1; tag = 'xiangji'
        elif 'Screen' in nm and not any(k in nm for k in ('RockScreen', 'TeaScreen', 'ChanScreen', 'BedScreen', 'YH_Interior')) and 2.85 < Lx < 3.10 and 0.75 < Ly < 0.98 and 2.05 < Lz < 2.25:
            # 名字含 Screen 的 5 扇折屏复制件：OX/HWv2/ArchLeft/ArchRight 带 Interior_，Tower_F1–F3/ZL/ZL_ZhuiJinIn/JY 不带；按局部 bbox 精确认领
            zf = zs0 - 0.01; c = (xs0 + xs1) / 2   # 原屏底座最低 1.71、厅堂地面 1.70 → 落地对齐
            # 五扇 V 形：铰点沿 x 对称，中央叶最靠前（−y），两翼向后斜展
            hx = [c - 1.45, c - 0.87, c - 0.29, c + 0.29, c + 0.87, c + 1.45]
            hy = [ys0 + 0.58, ys0 + 0.44, ys0 + 0.30, ys0 + 0.30, ys0 + 0.44, ys0 + 0.58]
            bm = bmesh.new(); folding_screen(bm, hx, hy, zf); cnt[1] += 1; tag = 'foldscreen'
        elif 'FloorVase' in nm and 1.15 < Lx < 1.45 and 0.95 < Ly < 1.25 and 2.10 < Lz < 2.45:
            # 用最大连通域认领瓶身（原 90 顶点旋转体），其余是枝与花球
            me = o.data; n = len(me.vertices); par = list(range(n))
            def find(a):
                while par[a] != a:
                    par[a] = par[par[a]]; a = par[a]
                return a
            for e in me.edges:
                a, b = find(e.vertices[0]), find(e.vertices[1])
                if a != b: par[a] = b
            comp = {}
            for i in range(n): comp.setdefault(find(i), []).append(i)
            big = max(comp.values(), key=len)
            xs = [me.vertices[i].co.x for i in big]; ys = [me.vertices[i].co.y for i in big]; zs = [me.vertices[i].co.z for i in big]
            cx = (min(xs) + max(xs)) / 2; cy = (min(ys) + max(ys)) / 2
            zf = min(zs); h = max(zs) - min(zs) + 0.01
            bm = bmesh.new(); floor_vase(bm, cx, cy, zf, h); cnt[2] += 1; tag = 'floorvase'
        if bm is not None:
            swap_in(o, bm, tag)
        else:
            bm = None
    print('V63_COUNTS xiangji=%d screen=%d vase=%d' % tuple(cnt))
    bpy.ops.wm.save_mainfile()
    print('V63_SAVED')

main()