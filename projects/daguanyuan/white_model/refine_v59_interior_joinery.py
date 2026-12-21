# -*- coding: utf-8 -*-
# v59：藕香榭室内两件盒体家具 → 真木作（可经 MCP 在实时 GUI 会话里执行）。
#   1) OXv2_Interior_Couch（原 264 顶点 11 个方盒）→ 清式罗汉床：
#      攒边坐板+束腰+壸门牙板+四条鼓腿彭牙马蹄腿+三面围子（下板开光 / 中段步步锦棂格 / 上罗锅枨挂海棠花心）+ 炕几 + 坐褥 + 小茶壶。
#   2) OXv2_Interior_Bookshelf（原 504 顶点 21 个方盒）→ 博古架（亮格书架）：
#      底座束腰 + 四角立柱 + 顶帽 + 五列错层格板 + 立梃 + 格角牙 + 格内线装书摞/卷轴/胆瓶。
# 适用条件：按原对象自身 matrix_world 与局部包围盒原位替换（长轴=局部 X，背面=局部 Y 远离坐面一侧，自动判别）；替换后对象名、父级、集合不变。
#   执行方式：blender GUI 里经 MCP execute_blender_code 跑；后台亦可。
import bpy, bmesh, math
from mathutils import Vector, Matrix

CLAY = bpy.data.materials.get('ClayGrey')

# ---------------- 通用几何 ----------------
def loft(bm, ringA, ringB):
    A = [bm.verts.new(p) for p in ringA]; B = [bm.verts.new(p) for p in ringB]; n = len(A)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([A[i], A[j], B[j], B[i]])
    bm.faces.new(A[::-1]); bm.faces.new(B)

def box(bm, x0, x1, y0, y1, z0, z1):
    if x1 < x0: x0, x1 = x1, x0
    if y1 < y0: y0, y1 = y1, y0
    if z1 < z0: z0, z1 = z1, z0
    loft(bm, [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0)], [(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)])

def prism_x(bm, prof, y0, y1):
    # 剖面 (x,z) 沿 Y 拉伸
    loft(bm, [(s, y0, z) for s, z in prof], [(s, y1, z) for s, z in prof])

def prism_y(bm, prof, x0, x1):
    # 剖面 (y,z) 沿 X 拉伸
    loft(bm, [(x0, s, z) for s, z in prof], [(x1, s, z) for s, z in prof])

def prism_z(bm, prof_xy, z0, z1):
    # 平面轮廓 (x,y) 沿 Z 拉伸
    loft(bm, [(x, y, z0) for x, y in prof_xy], [(x, y, z1) for x, y in prof_xy])

def ring_xz(bm, pts_prof, y0, y1):
    # 剖面在 XZ 平面的曲线棱柱：上下两条剖面线连成封闭环（适合牙板等单条轮廓）
    A = [bm.verts.new((x, y0, z)) for x, z in pts_prof]; B = [bm.verts.new((x, y1, z)) for x, z in pts_prof]
    n = len(pts_prof)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([A[i], A[j], B[j], B[i]])
    bm.faces.new(A[::-1]); bm.faces.new(B)

# ---------------- 罗汉床 ----------------
def build_luohan(bm, L, D, zref, zoff=0.0):
    Z = lambda z: zref + z + zoff
    # 坐板：底板 + 四边框 + 芯板
    box(bm, 0.0, L, 0.0, D, Z(0.44), Z(0.472))
    fw = 0.095
    for (x0,x1,y0,y1) in [(0,L,0,fw), (0,L,D-fw,D), (0,fw,fw,D-fw), (L-fw,L,fw,D-fw)]:
        box(bm, x0, x1, y0, y1, Z(0.472), Z(0.505))
    box(bm, fw, L-fw, fw, D-fw, Z(0.472), Z(0.498))
    # 束腰（四边内收 0.045）
    box(bm, 0.045, L-0.045, 0.045, D-0.045, Z(0.355), Z(0.44))
    # 牙板：四面壸门，厚 0.034，位于束腰外皮内缩 0.02
    def apron(length, x0, plane_y, vertical=False):
        n = 26
        top = 0.355; bot = []
        for i in range(n + 1):
            s = i / n; t = (s - 0.5) * 2.0
            d = 0.085 + 0.088 * (1 - t*t) ** 0.75                      # 中央深、两端浅
            cusp = 0.040 * max(0.0, 1 - abs(t) / 0.16)                  # 中央起尖（壸门）
            bot.append((x0 + s*length, top - d + cusp))
        prof = [(x0, top), (x0 + length, top)] + bot[::-1]
        # 剖面坐标是 canonical z，必须经 Z() 抬高到实际地面标高（zref），否则牙板掉到楼板下
        prof = [(x, Z(z)) for x, z in prof]
        ring_xz(bm, prof, plane_y, plane_y + 0.034)
    apron(L - 0.10, 0.05, 0.052)
    apron(L - 0.10, 0.05, D - 0.086)
    # 两侧牙板：用 YZ 剖面（借用 prism_y 生成后旋转不方便，直接写 ring_yz）
    def ring_yz(pts, x0, x1):
        A = [bm.verts.new((x0, y, z)) for y, z in pts]; B = [bm.verts.new((x1, y, z)) for y, z in pts]
        n = len(pts)
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new([A[i], A[j], B[j], B[i]])
        bm.faces.new(A[::-1]); bm.faces.new(B)
    n = 16; top = 0.355; bot = []
    for i in range(n + 1):
        s = i / n; t = (s - 0.5) * 2.0
        d = 0.085 + 0.080 * (1 - t*t) ** 0.75; cusp = 0.036 * max(0.0, 1 - abs(t) / 0.18)
        bot.append((0.05 + s*(D - 0.10), top - d + cusp))
    prof = [(0.05, top), (D - 0.05, top)] + bot[::-1]
    prof = [(y, Z(z)) for y, z in prof]   # 同上：侧牙板统一加地面标高
    ring_yz(prof, 0.052, 0.086); ring_yz(prof, L - 0.086, L - 0.052)
    # 四条鼓腿彭牙马蹄腿（沿对角外撇）
    leg_levels = [(0.365, 0.000, 0.052), (0.30, 0.026, 0.047), (0.21, 0.052, 0.042), (0.115, 0.066, 0.044), (0.050, 0.052, 0.056), (0.0, 0.046, 0.064)]
    for (cx, cy, sx, sy) in [(0.105, 0.105, -1, -1), (L-0.105, 0.105, 1, -1), (0.105, D-0.105, -1, 1), (L-0.105, D-0.105, 1, 1)]:
        rings = []
        for (zl, off, hw) in leg_levels:
            dx = sx * off * 0.7071; dy = sy * off * 0.7071
            rings.append((cx + dx, cy + dy, hw, zl))
        prev = None
        for (px, py, hw, zl) in rings:
            ring = [(px-hw, py-hw, Z(zl)), (px+hw, py-hw, Z(zl)), (px+hw, py+hw, Z(zl)), (px-hw, py+hw, Z(zl))]
            if prev is None:
                vs = [bm.verts.new(p) for p in ring]
                bm.faces.new(vs[::-1])
            else:
                loft(bm, prev, ring)
            prev = ring
        vs = [bm.verts.new(p) for p in prev]; bm.faces.new(vs)
    # 腿间横枨（前、后、左右，近底 0.10 高）
    for (y0, y1) in [(0.05, 0.075), (D-0.075, D-0.05)]:
        box(bm, 0.12, L-0.12, y0, y1, Z(0.095), Z(0.125))
    for (x0, x1) in [(0.05, 0.075), (L-0.075, L-0.05)]:
        box(bm, x0, x1, 0.12, D-0.12, Z(0.095), Z(0.125))
    # 围子立柱（后二 + 侧端）
    pst = 0.055
    for u in (0.02, L-0.02-pst):
        box(bm, u, u+pst, D-0.075, D-0.015, Z(0.505), Z(1.15))
    for u in (0.02, L-0.02-pst):
        box(bm, u, u+pst, 0.13, D-0.015, Z(0.505), Z(1.04))
    # 后围子（v = D-0.065..D-0.02）
    u0, u1 = 0.02 + pst, L - 0.02 - pst
    yb0, yb1 = D - 0.062, D - 0.022
    box(bm, u0, u1, yb0, yb1, Z(0.505), Z(0.56))                 # 下枨
    box(bm, u0, u1, yb0 + 0.012, yb1 - 0.012, Z(0.56), Z(0.75))    # 下绦环板
    # 开光框（凸起边框）
    bw = 0.022; fb0 = yb0 + 0.004; fb1 = yb1 - 0.004
    for (a, b, c, d) in [(u0+0.07, u1-0.07, 0.60, 0.60+bw), (u0+0.07, u1-0.07, 0.705-bw, 0.705),
                         (u0+0.07, u0+0.07+bw, 0.60, 0.705), (u1-0.07-bw, u1-0.07, 0.60, 0.705)]:
        box(bm, a, b, fb0, fb1, Z(c), Z(d))
    box(bm, u0, u1, yb0, yb1, Z(0.75), Z(0.795))                 # 中枨
    # 步步锦棂格区 z 0.795..1.055：灯笼框 12×3 格
    zl0, zl1 = 0.795, 1.055; nc = 12; nr = 3
    cw = (u1 - u0) / nc; ch = (zl1 - zl0) / nr; tb = 0.016; ly0, ly1 = yb0 + 0.006, yb1 - 0.006
    for k in range(nc + 1):
        if k % 3 == 0:
            box(bm, u0 + k*cw - tb/2, u0 + k*cw + tb/2, ly0, ly1, Z(zl0), Z(zl1))
    for j in range(nr + 1):
        box(bm, u0, u1, ly0, ly1, Z(zl0 + j*ch - tb*0.6), Z(zl0 + j*ch + tb*0.6))
    for k in range(nc):
        for j in range(nr):
            ax0 = u0 + k*cw + 0.042; ax1 = u0 + (k+1)*cw - 0.042
            az0 = zl0 + j*ch + 0.026; az1 = zl0 + (j+1)*ch - 0.026
            if ax1 - ax0 < 0.03 or az1 - az0 < 0.02: continue
            for (a, b, c, d) in [(ax0, ax1, az0, az0+tb), (ax0, ax1, az1-tb, az1), (ax0, ax0+tb, az0, az1), (ax1-tb, ax1, az0, az1)]:
                box(bm, a, b, ly0, ly1, Z(c), Z(d))
    box(bm, u0, u1, yb0, yb1, Z(1.055), Z(1.095))                # 上枨
    # 罗锅枨式上帽：中段拱起 0.03，两端出头收圆
    nseg = 12; prev = None
    for i in range(nseg + 1):
        s = i / nseg; xx = (u0 - 0.05) + s * (u1 - u0 + 0.10)
        arch = 0.035 * (1 - (2*s - 1)**2)
        zt = 1.105 + arch
        ring = [(xx - 0.005, yb0 + 0.012, Z(1.085)), (xx + 0.005, yb0 + 0.012, Z(1.085)), (xx + 0.005, yb1 - 0.012, Z(1.085)), (xx - 0.005, yb1 - 0.012, Z(1.085)),
                (xx - 0.005, yb0 + 0.012, Z(zt + 0.055)), (xx + 0.005, yb0 + 0.012, Z(zt + 0.055)), (xx + 0.005, yb1 - 0.012, Z(zt + 0.055)), (xx - 0.005, yb1 - 0.012, Z(zt + 0.055))]
        if prev is None:
            if i == 0: prev = ring; continue
        loft(bm, prev, ring); prev = ring
    # 海棠花心（顶帽正中菱形花牌，前后各一，凸出 0.014）
    cxm = (u0 + u1) / 2; zcm = 1.155; r = 0.075
    for (ya, yb) in [(yb0 - 0.012, yb0 + 0.006), (yb1 - 0.006, yb1 + 0.012)]:
        pts = [(cxm, zcm - r), (cxm + r*0.8, zcm), (cxm, zcm + r), (cxm - r*0.8, zcm)]
        loft(bm, [(x, ya, Z(z)) for x, z in pts], [(x, yb, Z(z)) for x, z in pts])
        pts2 = [(cxm, zcm - r*0.45), (cxm + r*0.36, zcm), (cxm, zcm + r*0.45), (cxm - r*0.36, zcm)]
        yy0, yy1 = (ya - 0.012, ya) if ya < yb0 else (yb, yb + 0.012)
        loft(bm, [(x, yy0, Z(z)) for x, z in pts2], [(x, yy1, Z(z)) for x, z in pts2])
    # 侧围子（左右各一，沿 Y）
    for (xa, xb) in [(0.02 + 0.004, 0.02 + pst - 0.004), (L - 0.02 - pst + 0.004, L - 0.02 - 0.004)]:
        v0, v1 = 0.13 + 0.02, D - 0.022
        box(bm, xa, xb, v0, v1, Z(0.505), Z(0.56))
        box(bm, xa + 0.012, xb - 0.012, v0 + 0.03, v1, Z(0.56), Z(0.70))
        # 侧棂格 5×2
        cz0, cz1 = 0.70, 0.905; sc = 5; sr = 2; scw = (v1 - v0) / sc; sch = (cz1 - cz0) / sr
        for k in range(sc + 1):
            box(bm, xa + 0.006, xb - 0.006, v0 + k*scw - 0.007, v0 + k*scw + 0.007, Z(cz0), Z(cz1))
        for j in range(sr + 1):
            box(bm, xa + 0.006, xb - 0.006, v0, v1, Z(cz0 + j*sch - 0.008), Z(cz0 + j*sch + 0.008))
        box(bm, xa, xb, v0, v1, Z(0.905), Z(0.955))
        # 侧帽：向背侧渐高（云头）
        box(bm, xa, xb, v0 - 0.02, v1, Z(0.955), Z(0.985))
        box(bm, xa + 0.004, xb - 0.004, (v0 + v1)/2, v1, Z(0.985), Z(1.03))
    # 炕几（座面小桌）
    kx0, kx1, ky0, ky1 = L/2 - 0.30, L/2 + 0.30, 0.30, 0.72
    box(bm, kx0, kx1, ky0, ky1, Z(0.635), Z(0.665))
    box(bm, kx0 + 0.03, kx1 - 0.03, ky0 + 0.03, ky1 - 0.03, Z(0.60), Z(0.635))
    for (lx, ly) in [(kx0+0.045, ky0+0.045), (kx1-0.045, ky0+0.045), (kx0+0.045, ky1-0.045), (kx1-0.045, ky1-0.045)]:
        box(bm, lx-0.022, lx+0.022, ly-0.022, ly+0.022, Z(0.505), Z(0.60))
    # 炕几上一把小茶壶（旋转体 + 嘴 + 把）
    tcx, tcy, tz = L/2 + 0.05, 0.51, 0.665
    rings = [(0.0, 0.045), (0.012, 0.062), (0.045, 0.072), (0.085, 0.066), (0.108, 0.045), (0.118, 0.030), (0.128, 0.036), (0.136, 0.022), (0.150, 0.012)]
    prev = None
    for (dz, r) in rings:
        ring = [(tcx + r*math.cos(2*math.pi*k/10), tcy + r*math.sin(2*math.pi*k/10), Z(tz + dz)) for k in range(10)]
        if prev is None:
            vs = [bm.verts.new(p) for p in ring]; bm.faces.new(vs[::-1])
        else: loft(bm, prev, ring)
        prev = ring
    vs = [bm.verts.new(p) for p in prev]; bm.faces.new(vs)
    prism_x(bm, [(tcx + 0.058, Z(tz + 0.060)), (tcx + 0.125, Z(tz + 0.115)), (tcx + 0.118, Z(tz + 0.135)), (tcx + 0.052, Z(tz + 0.090))], tcy - 0.016, tcy + 0.016)  # 壶嘴
    prism_x(bm, [(tcx - 0.052, Z(tz + 0.100)), (tcx - 0.052, Z(tz + 0.050)), (tcx - 0.098, Z(tz + 0.040)), (tcx - 0.108, Z(tz + 0.075)), (tcx - 0.085, Z(tz + 0.100))], tcy - 0.012, tcy + 0.012)  # 壶把
    # 两只坐褥（左右）
    for (cu0, cu1) in [(0.16, 0.72), (L - 0.72, L - 0.16)]:
        box(bm, cu0, cu1, 0.17, D - 0.14, Z(0.505), Z(0.553))
        box(bm, cu0 + 0.02, cu1 - 0.02, 0.19, D - 0.16, Z(0.553), Z(0.572))

# ---------------- 博古架 ----------------
def build_bogujia(bm, L, D, zref):
    Z = lambda z: zref + z
    # 底座 + 束腰
    box(bm, 0.0, L, 0.0, D, Z(0.0), Z(0.075))
    box(bm, 0.03, L-0.03, 0.03, D-0.03, Z(0.075), Z(0.135))
    box(bm, 0.0, L, 0.0, D, Z(0.135), Z(0.165))
    # 四角立柱 + 顶帽
    p = 0.048; zt = 2.50
    for (px, py) in [(0.01, 0.01), (L-0.01-p, 0.01), (0.01, D-0.01-p), (L-0.01-p, D-0.01-p)]:
        box(bm, px, px+p, py, py+p, Z(0.165), Z(zt))
        box(bm, px-0.008, px+p+0.008, py-0.008, py+p+0.008, Z(0.165), Z(0.20))   # 柱脚套
    box(bm, 0.0, L, 0.0, D, Z(zt), Z(zt+0.055))
    box(bm, 0.03, L-0.03, 0.03, D-0.03, Z(zt+0.055), Z(zt+0.085))
    # 背板（薄）
    box(bm, 0.05, L-0.05, D-0.035, D-0.022, Z(0.165), Z(zt))
    # 列与错层格板
    u0, u1 = 0.058, L - 0.058
    cols = [u0, u0 + (u1-u0)*0.21, u0 + (u1-u0)*0.43, u0 + (u1-u0)*0.64, u0 + (u1-u0)*0.82, u1]
    shelves = [
        [0.165, 0.52, 0.86, 1.22, 1.62, 2.02, zt],
        [0.165, 0.48, 1.06, 1.50, 2.02, zt],
        [0.165, 0.56, 0.90, 1.26, 1.66, 2.06, zt],
        [0.165, 0.60, 1.16, 1.62, 2.06, zt],
        [0.165, 0.50, 0.84, 1.24, 1.66, 2.04, zt],
    ]
    v0, v1 = 0.03, D - 0.035
    tb = 0.030
    for c in range(5):
        for z in shelves[c][1:-1]:
            box(bm, cols[c], cols[c+1], v0, v1, Z(z - tb), Z(z))
    # 立梃（列间竖板，带透空？用实板）
    for k in range(1, 5):
        box(bm, cols[k]-0.015, cols[k]+0.015, v0, v1, Z(0.165), Z(zt))
    # 格角牙（每块格板前沿两端的小卷牙）
    for c in range(5):
        for z in shelves[c][1:-1]:
            for ux in (cols[c] + 0.015, cols[c+1] - 0.015):
                s = 1 if ux < cols[c+1] - 0.02 else -1
                prof = [(ux, Z(z - tb)), (ux + s*0.085, Z(z - tb)), (ux + s*0.085, Z(z - tb - 0.016)), (ux + s*0.030, Z(z - tb - 0.05)), (ux, Z(z - tb - 0.06))]
                prism_x(bm, prof, 0.02, 0.055)
    # 格内陈设：线装书摞 / 卷轴 / 胆瓶
    def book_stack(cu, cv, cz, n, seed=0):
        for i in range(n):
            dz = i * 0.036
            ox = 0.012 * math.sin(seed + i * 1.7); oy = 0.008 * math.cos(seed + i * 2.3)
            box(bm, cu - 0.15 + ox, cu + 0.15 + ox, cv - 0.105 + oy, cv + 0.105 + oy, Z(cz + dz), Z(cz + dz + 0.032))
    def scrolls(cu, cv, cz, n=4):
        for i in range(n):
            ox = cu - 0.075 + (i % 2) * 0.095; oy = cv - 0.03 + (i // 2) * 0.062
            ring_pts = 8
            prof = [(ox, oy, Z(cz + 0.032)), (ox, oy, Z(cz + 0.032 + 0.30))]
            r = 0.032
            rings = []
            for (cx, cy, zz) in prof:
                rings.append([(cx + r*math.cos(2*math.pi*k/ring_pts), cy + r*math.sin(2*math.pi*k/ring_pts), zz) for k in range(ring_pts)])
            loft(bm, rings[0], rings[1])
    def vase(cu, cv, cz, h=0.42, s=1.0):
        prof = [(0.00, 0.060), (0.06, 0.080), (0.22, 0.104), (0.44, 0.092), (0.62, 0.055), (0.80, 0.040), (0.90, 0.050), (1.0, 0.058)]
        prev = None
        for (t, r) in prof:
            ring = [(cu + r*s*math.cos(2*math.pi*k/10), cv + r*s*math.sin(2*math.pi*k/10), Z(cz + t*h)) for k in range(10)]
            if prev is None:
                vs = [bm.verts.new(p_) for p_ in ring]; bm.faces.new(vs[::-1])
            else: loft(bm, prev, ring)
            prev = ring
        vs = [bm.verts.new(p_) for p_ in prev]; bm.faces.new(vs)
        # 瓶颈插一枝梅花（细杆 + 5 个小花苞球）
        box(bm, cu - 0.008, cu + 0.008, cv - 0.008, cv + 0.008, Z(cz + h), Z(cz + h + 0.24))
        for (dx, dz, rr) in [(-0.07, 0.10, 0.022), (0.08, 0.14, 0.022), (-0.03, 0.20, 0.020), (0.055, 0.235, 0.018)]:
            cx_ = cu + dx; cz_ = cz + h + dz
            prev = None
            for kk in range(4):
                lat = math.pi * kk / 3 - math.pi/2
                ring = [(cx_ + rr*math.cos(2*math.pi*j/6)*math.cos(lat), cv + rr*math.sin(2*math.pi*j/6), Z(cz_ + rr*math.cos(2*math.pi*j/6)*math.sin(lat)*0 + rr*math.sin(lat))) for j in range(6)]
                if prev is None: prev = ring
                else: loft(bm, prev, ring); prev = ring
    def mid(c, j):
        return ((cols[c] + cols[c+1]) / 2, cols[c+1] - cols[c] - 0.04, shelves[c][j], shelves[c][j+1] - shelves[c][j])
    cu, w, z, hh = mid(0, 1); book_stack(cu - 0.02, 0.26, z, 6, 0.3)
    cu, w, z, hh = mid(1, 2); scrolls(cu, 0.27, z, 4)
    cu, w, z, hh = mid(2, 1); book_stack(cu, 0.26, z, 4, 1.1)
    cu, w, z, hh = mid(2, 3); vase(cu, 0.28, z, 0.42, 1.0)
    cu, w, z, hh = mid(3, 1); scrolls(cu, 0.26, z, 3)
    cu, w, z, hh = mid(3, 2); book_stack(cu + 0.01, 0.26, z, 5, 2.2)
    cu, w, z, hh = mid(4, 1); vase(cu, 0.28, z, min(0.36, hh - 0.05), 0.85)
    cu, w, z, hh = mid(0, 3); book_stack(cu, 0.26, z, 5, 3.3)
    cu, w, z, hh = mid(1, 3); vase(cu, 0.27, z, 0.34, 0.8)

# ---------------- 替换流程 ----------------
def replace_object(old_name, build_fn, tag):
    old = bpy.data.objects.get(old_name)
    if old is None: print('V59_SKIP', old_name, 'missing'); return
    if old.get('wm_v59'): print('V59_SKIP', old_name, 'already'); return
    mw = old.matrix_world.copy()
    me = old.data
    lx = [v.co.x for v in me.vertices]; ly = [v.co.y for v in me.vertices]; lz = [v.co.z for v in me.vertices]
    lmin = Vector((min(lx), min(ly), min(lz))); lmax = Vector((max(lx), max(ly), max(lz)))
    L = lmax.x - lmin.x; D = lmax.y - lmin.y
    # 背面判别：高 z 顶点（> 0.7 高度带以上）的平均 y 靠近 lmin 还是 lmax
    zhi = lmin.z + (lmax.z - lmin.z) * 0.72
    ys = [v.co.y for v in me.vertices if v.co.z > zhi]
    back_at_max = (sum(ys) / max(1, len(ys))) > (lmin.y + lmax.y) / 2
    bm = bmesh.new()
    # 在 canonical (u∈[0,L], v∈[0,D], z) 里建；再映射回局部坐标
    build_fn(bm, L, D, lmin.z)
    # 映射：canonical -> local（必要时镜像 y）
    mirror = not back_at_max
    if mirror:
        for v in bm.verts:
            v.co.x = lmin.x + (v.co.x - 0.0)
            v.co.y = lmax.y - (v.co.y)
    else:
        for v in bm.verts:
            v.co.x = lmin.x + v.co.x
            v.co.y = lmin.y + v.co.y
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    nm_new = me.name + '_v59'
    newme = bpy.data.meshes.new(nm_new)
    bm.to_mesh(newme); bm.free()
    if CLAY: newme.materials.append(CLAY)
    colls = list(old.users_collection)
    ob = bpy.data.objects.new(old.name + '_v59tmp', newme)
    for c in colls: c.objects.link(ob)
    ob.matrix_world = mw
    ob['wm_v59'] = tag; ob['wm_v59_lwh'] = '%.2f/%.2f/%.2f' % (L, D, lmax.z - lmin.z)
    # 换名：先删旧对象再改名占回原名
    oldnm = old.name; oldme = old.data
    bpy.data.objects.remove(old, do_unlink=True)
    if oldme.users == 0: bpy.data.meshes.remove(oldme)
    ob.name = oldnm
    if ob.data.name.startswith(oldnm):
        pass
    print('V59_OK %-26s tag=%-8s L=%.2f D=%.2f H=%.2f mirror=%s verts=%d faces=%d' % (oldnm, tag, L, D, lmax.z - lmin.z, mirror, len(newme.vertices), len(newme.polygons)))

if __name__ == '__main__':
    # 直接执行本脚本时只处理藕香榭两件；v61 以模块方式 import 复用 build_luohan / build_bogujia / replace_object
    replace_object('OXv2_Interior_Couch', build_luohan, 'luohan')
    replace_object('OXv2_Interior_Bookshelf', build_bogujia, 'bogujia')
    bpy.ops.wm.save_mainfile()
    print('V59_SAVED')