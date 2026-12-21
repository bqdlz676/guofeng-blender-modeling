# -*- coding: utf-8 -*-
# v70：蘅芜苑 `HW_Interior_Desk`（1256v 粗四腿桌+简单椅+两件杂物）整件 → 书房一组：
#   翘头书案（冰盘沿、束腰、前后长牙条壸门曲线、侧牙条、夹头榫四腿+托泥脚垫、前后枨、侧双枨）+ 南官帽椅（攒边软屉座、束腰壸门牙、鹅脖、扶手、联帮棍、S 弯靠背板、搭脑云头、后腿一木连做、踏脚枨、侧双枨）+ 文房陈设（山形笔架、笔筒插三笔、砚台墨锭、线装书四册、卷轴两卷、水盂）。
# 布局：书案长向沿 Y（1.86m），靠 +x 侧墙；南官帽椅在 −x 侧面向 +x。适用条件：整体替换，以原世界 bbox 中心 xy 与 zmin 锚定。
import bpy, bmesh, math
from mathutils import Vector
PI = math.pi; PI2 = PI * 2

def box(bm, x0, x1, y0, y1, z0, z1):
    if x1 < x0: x0, x1 = x1, x0
    if y1 < y0: y0, y1 = y1, y0
    if z1 < z0: z0, z1 = z1, z0
    vs = [bm.verts.new(p) for p in [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]]
    for f in [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]:
        bm.faces.new([vs[i] for i in f])

def prism_xz(bm, prof, y0, y1):
    A = [bm.verts.new((x, y0, z)) for x, z in prof]; B = [bm.verts.new((x, y1, z)) for x, z in prof]
    n = len(prof)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([A[i], A[j], B[j], B[i]])
    bm.faces.new(A[::-1]); bm.faces.new(B)

def prism_yz(bm, prof, x0, x1):
    A = [bm.verts.new((x0, y, z)) for y, z in prof]; B = [bm.verts.new((x1, y, z)) for y, z in prof]
    n = len(prof)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([A[i], A[j], B[j], B[i]])
    bm.faces.new(A[::-1]); bm.faces.new(B)

def lathe_z(bm, cx, cy, zbase, prof, segs=12):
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

def rod(bm, p0, p1, r0, r1, segs=7):
    p0 = Vector(p0); p1 = Vector(p1); ax = (p1 - p0).normalized()
    ref = Vector((0, 0, 1)) if abs(ax.z) < 0.9 else Vector((1, 0, 0))
    u = ax.cross(ref).normalized(); v = ax.cross(u).normalized()
    A = [bm.verts.new(p0 + (u*math.cos(PI2*k/segs) + v*math.sin(PI2*k/segs)) * r0) for k in range(segs)]
    B = [bm.verts.new(p1 + (u*math.cos(PI2*k/segs) + v*math.sin(PI2*k/segs)) * r1) for k in range(segs)]
    for k in range(segs):
        k2 = (k + 1) % segs
        bm.faces.new([A[k], A[k2], B[k2], B[k]])
    bm.faces.new(A[::-1]); bm.faces.new(B)

def bar_xz(bm, p0, p1, w, y0, y1):
    # XZ 面内斜杆（圆角扶手用），p=(x,z)
    dx, dz = p1[0] - p0[0], p1[1] - p0[1]; L = math.hypot(dx, dz)
    nx, nz = -dz / L * w / 2, dx / L * w / 2
    pts = [(p0[0]+nx, p0[1]+nz), (p0[0]-nx, p0[1]-nz), (p1[0]-nx, p1[1]-nz), (p1[0]+nx, p1[1]+nz)]
    prism_xz(bm, pts, y0, y1)

def cyl_y(bm, y0, y1, cx, cz, r, segs=12, knobs=0.0):
    ring0 = [bm.verts.new((cx + r*math.cos(PI2*k/segs), y0, cz + r*math.sin(PI2*k/segs))) for k in range(segs)]
    ring1 = [bm.verts.new((cx + r*math.cos(PI2*k/segs), y1, cz + r*math.sin(PI2*k/segs))) for k in range(segs)]
    for k in range(segs):
        k2 = (k + 1) % segs
        bm.faces.new([ring0[k], ring0[k2], ring1[k2], ring1[k]])
    if knobs > 0:
        for (ye, sgn, ring) in [(y0, -1, ring0), (y1, 1, ring1)]:
            rn = [bm.verts.new((cx + r*0.40*math.cos(PI2*k/segs), ye + sgn*knobs*0.5, cz + r*0.40*math.sin(PI2*k/segs))) for k in range(segs)]
            tip = bm.verts.new((cx, ye + sgn*knobs, cz))
            for k in range(segs):
                k2 = (k + 1) % segs
                if sgn > 0: bm.faces.new([ring[k], ring[k2], rn[k2], rn[k]])
                else: bm.faces.new([ring[k2], ring[k], rn[k], rn[k2]])
                bm.faces.new([rn[k], rn[k2], tip])
    else:
        bm.faces.new(ring0[::-1]); bm.faces.new(ring1)

# ================= 翘头书案 =================
def build_desk(bm):
    x0, x1 = 0.04, 0.70          # 案面深 0.66（x 向）
    y0, y1 = -0.90, 0.90         # 案长 1.80（y 向）
    zt = 0.80
    # 案面 + 冰盘沿 + 束腰
    box(bm, x0, x1, y0, y1, zt - 0.042, zt)
    box(bm, x0 + 0.03, x1 - 0.03, y0 + 0.03, y1 - 0.03, zt - 0.072, zt - 0.042)
    box(bm, x0 + 0.07, x1 - 0.07, y0 + 0.07, y1 - 0.07, zt - 0.095, zt - 0.072)
    # 两端翘头
    for s in (1, -1):
        yy0, yy1 = (y1 - 0.02, y1 + 0.085) if s > 0 else (y0 - 0.085, y0 + 0.02)
        prof = [(yy0, zt - 0.042), (yy1, zt - 0.042), (yy1, zt + 0.058), (yy1 - 0.022, zt + 0.082), (yy1 - 0.045, zt + 0.052), (yy1 - 0.070, zt + 0.024), (yy0, zt + 0.012)] if s > 0 else \
               [(yy0, zt - 0.042), (yy1, zt - 0.042), (yy1, zt + 0.012), (yy0 + 0.070, zt + 0.024), (yy0 + 0.045, zt + 0.052), (yy0 + 0.022, zt + 0.082), (yy0, zt + 0.058)]
        prism_yz(bm, prof, x0 + 0.015, x1 - 0.015)
    # 长牙条（前后两面，壸门曲线）+ 云头牙头
    ya, yb = -0.78, 0.78; n = 41
    for (xa, xb) in [(x0 + 0.010, x0 + 0.062), (x1 - 0.062, x1 - 0.010)]:
        prof = []
        for i in range(n):
            t = i / (n - 1); y = ya + t * (yb - ya)
            z = 0.590 + 0.052 * (math.sin(PI * t) ** 0.75)
            prof.append((y, z))
        prof += [(yb, zt - 0.095), (ya, zt - 0.095)]
        prism_yz(bm, prof, xa, xb)
        for s in (-1, 1):   # 云头牙头
            yc = s * 0.845
            pts = [(yc - 0.065, 0.52), (yc + 0.065, 0.52), (yc + 0.045, 0.575), (yc + 0.012, 0.545), (yc, 0.60), (yc - 0.012, 0.545), (yc - 0.045, 0.575)]
            prism_yz(bm, [(yc - s*0.065 + (p[0] - (yc - s*0.065)), p[1]) for p in pts] if s > 0 else pts, xa, xb) if False else None
    # 侧牙条
    for s in (-1, 1):
        yy = s * 0.83
        box(bm, x0 + 0.085, x0 + 0.145, yy - 0.022, yy + 0.022, 0.60, zt - 0.095)
        box(bm, x1 - 0.145, x1 - 0.085, yy - 0.022, yy + 0.022, 0.60, zt - 0.095)
    # 四腿（夹头榫）+ 脚垫
    lx_f, lx_b = x0 + 0.075, x1 - 0.075
    for sx in (lx_f, lx_b):
        for s in (-1, 1):
            yy = s * 0.83
            box(bm, sx - 0.028, sx + 0.028, yy - 0.028, yy + 0.028, 0.048, zt - 0.095)
            box(bm, sx - 0.040, sx + 0.040, yy - 0.040, yy + 0.040, 0.0, 0.048)       # 托泥脚垫
            box(bm, sx - 0.034, sx + 0.034, yy - 0.034, yy + 0.034, 0.40, 0.43)       # 腿中箍线
    # 前后长枨
    for sx in (lx_f, lx_b):
        box(bm, sx - 0.018, sx + 0.018, -0.80, 0.80, 0.255, 0.295)
    # 侧双枨 + 矮老
    for s in (-1, 1):
        yy = s * 0.83
        for zc in (0.165, 0.375):
            box(bm, lx_f, lx_b, yy - 0.017, yy + 0.017, zc, zc + 0.040)
        for xx in [lx_f + (lx_b - lx_f) * f for f in (0.30, 0.50, 0.70)]:
            box(bm, xx - 0.014, xx + 0.014, yy - 0.014, yy + 0.014, 0.205, 0.375)

# ================= 南官帽椅（面向 +x） =================
def build_chair(bm, xc, yc):
    zs = 0.50                       # 座高
    # 座框（攒边）+ 软屉
    hw_y = 0.255; xa, xb = xc - 0.255, xc + 0.255
    box(bm, xb - 0.055, xb, yc - hw_y, yc + hw_y, zs - 0.060, zs)               # 前大边
    box(bm, xa, xa + 0.055, yc - hw_y, yc + hw_y, zs - 0.060, zs)               # 后大边
    box(bm, xa + 0.055, xb - 0.055, yc - hw_y, yc - hw_y + 0.050, zs - 0.060, zs)
    box(bm, xa + 0.055, xb - 0.055, yc + hw_y - 0.050, yc + hw_y, zs - 0.060, zs)
    box(bm, xa + 0.050, xb - 0.050, yc - hw_y + 0.045, yc + hw_y - 0.045, zs - 0.052, zs - 0.014)   # 软屉
    # 束腰 + 牙条（四面）
    box(bm, xa + 0.045, xb - 0.045, yc - hw_y + 0.040, yc + hw_y - 0.040, zs - 0.105, zs - 0.060)
    box(bm, xb - 0.040, xb - 0.012, yc - hw_y + 0.035, yc + hw_y - 0.035, zs - 0.150, zs - 0.105)   # 前牙条
    box(bm, xa + 0.012, xa + 0.040, yc - hw_y + 0.035, yc + hw_y - 0.035, zs - 0.150, zs - 0.105)   # 后牙条
    for s in (-1, 1):
        box(bm, xa + 0.035, xb - 0.035, yc + s * hw_y - (0.038 if s > 0 else 0.0), yc + s * hw_y - (0.0 if s > 0 else -0.038), zs - 0.150, zs - 0.105)
        # 前角云头牙子
        px = xb - 0.026; py = yc + s * (hw_y - 0.030)
        prism_yz(bm, [(py - 0.034, zs - 0.150), (py + 0.034, zs - 0.150), (py + 0.020, zs - 0.185), (py, zs - 0.212), (py - 0.020, zs - 0.185)], px - 0.011, px + 0.011)
    # 前腿（鹅脖一木连做至扶手）
    for s in (-1, 1):
        y = yc + s * (hw_y - 0.030)
        box(bm, xb - 0.026, xb + 0.026, y - 0.026, y + 0.026, 0.0, 0.0 + 0.735)
        # 后腿：下部垂直，上部向后倾做靠背柱（斜盒）
        yb = yc + s * (hw_y - 0.030)
        box(bm, xa + 0.002, xa + 0.054, yb - 0.026, yb + 0.026, 0.0, zs)
        # 后腿上部后倾 0.055
        lo = [(xa + 0.002, yb - 0.026), (xa + 0.054, yb - 0.026), (xa + 0.054, yb + 0.026), (xa + 0.002, yb + 0.026)]
        hi = [(xa - 0.053, yb - 0.026), (xa - 0.001, yb - 0.026), (xa - 0.001, yb + 0.026), (xa - 0.053, yb + 0.026)]
        vl = [bm.verts.new((p[0], p[1], zs)) for p in lo]; vh = [bm.verts.new((p[0], p[1], 1.155)) for p in hi]
        for i in range(4):
            j = (i + 1) % 4
            bm.faces.new([vl[i], vl[j], vh[j], vh[i]])
        bm.faces.new(vh)
        # 扶手（后高前低斜杆）+ 鹅脖上端圆头 + 联帮棍
        bar_xz(bm, (xb - 0.005, 0.725), (xa - 0.030, 0.790), 0.044, y - 0.022, y + 0.022)
        lathe_z(bm, xb, y, 0.735, [(0.0, 0), (0.030, 0.004), (0.032, 0.020), (0.022, 0.034), (0.0, 0.040)], 8)
        lathe_z(bm, xc + 0.045, y, zs, [(0.0, 0), (0.020, 0.004), (0.026, 0.055), (0.033, 0.115), (0.028, 0.170), (0.034, 0.215), (0.0, 0.222)], 8)
        # 扶手前下角牙 + 后下角牙
        prism_xz(bm, [(xb - 0.026, 0.60), (xb - 0.026, 0.722), (xb - 0.075, 0.722), (xb - 0.055, 0.665), (xb - 0.042, 0.615)], y - 0.015, y + 0.015)
        prism_xz(bm, [(xa - 0.030, 0.62), (xa - 0.030, 0.788), (xa + 0.030, 0.770), (xa + 0.010, 0.70)], y - 0.015, y + 0.015)
        # 管脚枨：侧面前后双枨（低枨=踏脚高度，高枨在中）
        box(bm, xa + 0.030, xb - 0.030, y - 0.017, y + 0.017, 0.145, 0.187)    # 侧低枨
        box(bm, xa + 0.030, xb - 0.030, y - 0.015, y + 0.015, 0.305, 0.343)    # 侧高枨
        box(bm, xc + 0.10, xc + 0.13, y - 0.014, y + 0.014, 0.187, 0.305)       # 矮老? 仅一段
    # 前踏脚枨（连接两前腿，略高）
    yf0 = yc - (hw_y - 0.030); yf1 = yc + (hw_y - 0.030)
    box(bm, xb - 0.050, xb - 0.016, yf0, yf1, 0.145, 0.187)
    box(bm, xb - 0.046, xb - 0.020, yf0 + 0.084, yf1 - 0.084, 0.10, 0.145)     # 踏脚枨下垫枨
    # 后枨
    box(bm, xa + 0.016, xa + 0.050, yf0, yf1, 0.145, 0.187)
    # 靠背板（S 弯：路径点 (x,z) + 半宽 0.088 沿 y）
    path = [(xa + 0.012, 0.500), (xa - 0.020, 0.610), (xa - 0.016, 0.730), (xa + 0.004, 0.850), (xa - 0.006, 0.970), (xa - 0.042, 1.075)]
    hw = 0.088; th = 0.011
    rings = []
    for i, (px, pz) in enumerate(path):
        if i == 0: tx, tz = path[1][0] - px, path[1][1] - pz
        elif i == len(path) - 1: tx, tz = px - path[i-1][0], pz - path[i-1][1]
        else: tx, tz = path[i+1][0] - path[i-1][0], path[i+1][1] - path[i-1][1]
        L = math.hypot(tx, tz); nx, nz = -tz / L, tx / L
        ring = []
        for sy in (-1, 1):
            for sn in (-1, 1):
                ring.append(bm.verts.new((px + nx * th * sn, yc + sy * hw, pz + nz * th * sn)))
        rings.append(ring)   # order: (-y,-n),(-y,+n),(+y,-n),(+y,+n)
    for i in range(len(rings) - 1):
        a, b = rings[i], rings[i+1]
        bm.faces.new([a[0], a[1], b[1], b[0]]); bm.faces.new([a[2], a[3], b[3], b[2]])
        bm.faces.new([a[0], b[0], b[2], a[2]]); bm.faces.new([a[1], a[3], b[3], b[1]])
    # 靠背板小如意云纹凸牌（正反两面）
    rx, rz = xa - 0.016 + 0.012, 0.72
    for sx2 in (-1, 1):
        box(bm, rx - 0.020 + sx2 * 0.012, rx + 0.020 + sx2 * 0.012, yc - 0.050, yc + 0.050, 0.685, 0.755)
    # 搭脑（横梁 + 两端云头）
    box(bm, xa - 0.072, xa + 0.004, yc - hw_y, yc + hw_y, 1.115, 1.175)
    for s in (-1, 1):
        yb = yc + s * hw_y
        prism_xz(bm, [(xa - 0.075, 1.115), (xa + 0.010, 1.115), (xa + 0.014, 1.160), (xa - 0.008, 1.205), (xa - 0.050, 1.228), (xa - 0.082, 1.205)], yb - 0.028, yb + 0.028) if False else None
        box(bm, xa - 0.086, xa + 0.012, yb - 0.034, yb + 0.034, 1.145, 1.215)
        box(bm, xa - 0.070, xa - 0.004, yb - 0.024, yb + 0.024, 1.205, 1.238)

# ================= 文房陈设 =================
def build_items(bm):
    zt = 0.80
    # 笔架（五峰笔山）
    prof = [(-0.115, zt), (0.115, zt), (0.115, zt + 0.028), (0.090, zt + 0.062), (0.068, zt + 0.040), (0.044, zt + 0.086), (0.022, zt + 0.058), (0.0, zt + 0.104),
            (-0.022, zt + 0.058), (-0.044, zt + 0.086), (-0.068, zt + 0.040), (-0.090, zt + 0.062), (-0.115, zt + 0.028)]
    prism_yz(bm, [(0.01 + y, z) for y, z in prof], 0.545, 0.575)
    box(bm, 0.520, 0.600, -0.125, 0.145, zt, zt + 0.014)
    # 笔筒 + 三支毛笔
    lathe_z(bm, 0.575, 0.50, zt, [(0.0, 0), (0.060, 0), (0.066, 0.016), (0.066, 0.150), (0.074, 0.158), (0.074, 0.176), (0.060, 0.176), (0.060, 0.040), (0.0, 0.040)], 14)
    for (dx, dy, tx, ty, tz) in [(-0.02, 0.015, -0.075, 0.05, 0.32), (0.022, -0.02, 0.085, -0.06, 0.34), (0.005, 0.03, 0.01, 0.12, 0.30)]:
        p0 = (0.575 + dx, 0.50 + dy, zt + 0.06); p1 = (0.575 + dx + tx, 0.50 + dy + ty, zt + 0.06 + tz)
        d = Vector(p1) - Vector(p0); p2 = Vector(p1) + d.normalized() * 0.055
        rod(bm, p0, p1, 0.0085, 0.0075, 7)
        rod(bm, p1, p2, 0.014, 0.0015, 7)       # 笔头
        p3 = Vector(p1) + d.normalized() * 0.012
        rod(bm, Vector(p1) - d.normalized() * 0.010, p3, 0.0115, 0.0115, 8)   # 笔斗箍
    # 砚台 + 墨锭
    ox0, ox1, oy0, oy1 = 0.40, 0.62, -0.60, -0.43
    box(bm, ox0, ox1, oy0, oy1, zt, zt + 0.032)
    for (a0, a1, b0, b1) in [(ox0, ox1, oy0, oy0 + 0.024), (ox0, ox1, oy1 - 0.024, oy1), (ox0, ox0 + 0.024, oy0 + 0.024, oy1 - 0.024), (ox1 - 0.024, ox1, oy0 + 0.024, oy1 - 0.024)]:
        box(bm, a0, a1, b0, b1, zt + 0.032, zt + 0.050)
    box(bm, ox0 + 0.024, ox1 - 0.024, oy0 + 0.024, oy1 - 0.024, zt + 0.032, zt + 0.040)   # 砚池面
    box(bm, ox1 - 0.060, ox1 - 0.032, oy1 - 0.070, oy1 - 0.030, zt + 0.040, zt + 0.105)   # 墨锭立在砚边
    # 线装书四册
    z = zt
    for i, (dy, dx) in enumerate([(-0.012, 0.0), (0.010, 0.006), (-0.008, -0.004), (0.008, 0.004)]):
        bx0, bx1, by0, by1 = 0.235 + dx, 0.405 + dx, -0.14 + dy, 0.13 + dy
        box(bm, bx0, bx1, by0, by1, z, z + 0.026)
        box(bm, bx0 - 0.003, bx0 + 0.004, by0 + 0.01, by1 - 0.01, z + 0.004, z + 0.022)   # 书脊包角
        z += 0.026
    # 卷轴两卷（沿 Y 轴）
    cyl_y(bm, -0.86, -0.50, 0.46, zt + 0.031, 0.030, 12, 0.028)
    cyl_y(bm, -0.83, -0.53, 0.375, zt + 0.027, 0.026, 12, 0.024)
    # 水盂
    lathe_z(bm, 0.49, 0.255, zt, [(0.0, 0), (0.048, 0), (0.060, 0.016), (0.070, 0.052), (0.060, 0.082), (0.046, 0.090), (0.050, 0.100), (0.040, 0.106), (0.0, 0.106)], 14)

def main():
    o = bpy.data.objects.get('HW_Interior_Desk')
    if o is None or o.get('wm_v70'):
        print('V70_SKIP'); return
    me = o.data; mw = o.matrix_world; mwi = mw.inverted()
    ws = [mw @ v.co for v in me.vertices]
    cx = (min(p.x for p in ws) + max(p.x for p in ws)) / 2
    cy = (min(p.y for p in ws) + max(p.y for p in ws)) / 2
    zmin = min(p.z for p in ws); zmax = max(p.z for p in ws)
    bm = bmesh.new()
    build_desk(bm)
    build_chair(bm, -0.275, 0.0)
    build_items(bm)
    for v in bm.verts:
        v.co = mwi @ Vector((cx + v.co.x, cy + v.co.y, zmin + v.co.z))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free(); me.update()
    o['wm_v70'] = 'shufang_set'
    ws2 = [mw @ v.co for v in me.vertices]
    print('V70_OK v=%d polys=%d world x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f (orig x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f)' % (
        len(ws2), len(me.polygons), min(p.x for p in ws2), max(p.x for p in ws2), min(p.y for p in ws2), max(p.y for p in ws2), min(p.z for p in ws2), max(p.z for p in ws2),
        min(p.x for p in ws), max(p.x for p in ws), min(p.y for p in ws), max(p.y for p in ws), zmin, zmax))
    bpy.ops.wm.save_mainfile(); print('V70_SAVED')

main()