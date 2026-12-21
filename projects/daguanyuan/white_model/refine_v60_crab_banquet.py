# -*- coding: utf-8 -*-
# v60：藕香榭蟹宴 OX_CrabBanquet（原 4,604 顶点 / 139 个平板+方腿桌凳与素盘）→ 真木作圆桌 + 绣墩 + 蟹宴席面 + 风炉铜锅 + 酒坛。
# 适用条件：在 MCP 实时 GUI 会话内执行；先在原网格里按连通域自动认领「两张桌面」「八只坐垫」锚点（世界坐标→对象局部坐标），
#   再按原对象 matrix_world 原位生成；对象名/集合/旋转不变；执行完 save_mainfile。
import bpy, bmesh, math
from mathutils import Vector

CLAY = bpy.data.materials.get('ClayGrey')
PI2 = math.pi * 2

# ---------------- 基础几何 ----------------
def lathe(bm, cx, cy, prof, zf, segs=28, ex=1.0, ey=1.0):
    # 旋转体：prof = [(r,z)] 自下而上；r≈0 处落单顶点做轴心盖；ex/ey 可压成椭圆
    rows = []
    for (r, z) in prof:
        if r < 1e-6:
            rows.append(('c', bm.verts.new((cx, cy, zf + z))))
        else:
            rows.append(('r', [bm.verts.new((cx + r*ex*math.cos(PI2*k/segs), cy + r*ey*math.sin(PI2*k/segs), zf + z)) for k in range(segs)]))
    for i in range(len(rows) - 1):
        a, b = rows[i], rows[i+1]
        if a[0] == 'r' and b[0] == 'r':
            for k in range(segs):
                k2 = (k + 1) % segs
                bm.faces.new([a[1][k], a[1][k2], b[1][k2], b[1][k]])
        elif a[0] == 'c' and b[0] == 'r':
            for k in range(segs):
                k2 = (k + 1) % segs
                bm.faces.new([a[1], b[1][k2], b[1][k]])
        elif a[0] == 'r' and b[0] == 'c':
            for k in range(segs):
                k2 = (k + 1) % segs
                bm.faces.new([a[1][k], a[1][k2], b[1]])

def lathe_ring(bm, cx, cy, section, zf, segs=28):
    # 环形构件：section 为 (r,z) 封闭截面绕轴一周，用于束腰/牙条/弦纹/枨圈
    grid = [[bm.verts.new((cx + r*math.cos(PI2*k/segs), cy + r*math.sin(PI2*k/segs), zf + z)) for (r, z) in section] for k in range(segs)]
    ns = len(section)
    for k in range(segs):
        k2 = (k + 1) % segs
        for j in range(ns):
            j2 = (j + 1) % ns
            bm.faces.new([grid[k][j], grid[k][j2], grid[k2][j2], grid[k2][j]])

def box(bm, x0, x1, y0, y1, z0, z1):
    if x1 < x0: x0, x1 = x1, x0
    if y1 < y0: y0, y1 = y1, y0
    if z1 < z0: z0, z1 = z1, z0
    vs = [bm.verts.new(p) for p in [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]]
    for f in [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]:
        bm.faces.new([vs[i] for i in f])

def obox(bm, cx, cy, cz, hx, hy, hz, yaw):
    ca, sa = math.cos(yaw), math.sin(yaw)
    pts = []
    for dz in (-hz, hz):
        for (sx, sy) in [(-1,-1),(1,-1),(1,1),(-1,1)]:
            x = sx * hx; y = sy * hy
            pts.append((cx + x*ca - y*sa, cy + x*sa + y*ca, cz + dz))
    vs = [bm.verts.new(p) for p in pts]
    for f in [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]:
        bm.faces.new([vs[i] for i in f])

def stick(bm, x0, y0, x1, y1, z, w0, w1, h, yaw_ref=None):
    # 平面内一根从 (x0,y0) 到 (x1,y1) 的锥形细杆（蟹腿/钳/筷），矩形截面
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy) or 1e-6
    px, py = -dy / ln, dx / ln
    pts = []
    for dz in (0.0, h):
        for (x, y, w) in [(x0, y0, w0), (x1, y1, w1)]:
            pts.append([(x + px*w, y + py*w, z + dz), (x - px*w, y - py*w, z + dz)])
    vs = [bm.verts.new(p) for quad in pts for p in quad]
    # vs: 0,1=start bottom; 2,3=end bottom; 4,5=start top; 6,7=end top
    for f in [(0,1,3,2),(7,6,4,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]:
        bm.faces.new([vs[i] for i in f])

def prism(bm, prof, z0, z1, yaw=0.0, ox=0.0, oy=0.0):
    # 平面轮廓 prof=[(x,y)] 沿 z 拉伸，可整体绕 (ox,oy) 旋转 yaw（默认纯平移）
    ca, sa = math.cos(yaw), math.sin(yaw)
    def tr(x, y): return (ox + x*ca - y*sa, oy + x*sa + y*ca)
    A = [bm.verts.new((*tr(x, y), z0)) for x, y in prof]
    B = [bm.verts.new((*tr(x, y), z1)) for x, y in prof]
    n = len(prof)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([A[i], A[j], B[j], B[i]])
    bm.faces.new(A[::-1]); bm.faces.new(B)

# ---------------- 圆桌 ----------------
def round_table(bm, cu, cv, zf):
    # 冰盘沿桌面 r=0.63，顶面 z=0.766，底面 0.70，中心起鼓边
    lathe(bm, cu, cv, [(0,0.700),(0.560,0.700),(0.592,0.686),(0.614,0.694),(0.630,0.716),(0.630,0.750),(0.620,0.762),(0.600,0.766),(0,0.766)], zf, 48)
    # 束腰与牙条（上/下两道环）
    lathe_ring(bm, cu, cv, [(0.510,0.628),(0.590,0.628),(0.590,0.700),(0.510,0.700)], zf, 48)
    lathe_ring(bm, cu, cv, [(0.520,0.545),(0.592,0.545),(0.592,0.628),(0.520,0.628)], zf, 48)
    # 牙条下沿一圈卷云牙子（12 枚小垂牙）
    for k in range(12):
        a = PI2 * (k + 0.5) / 12
        ca, sa = math.cos(a), math.sin(a)
        # 径向-切向小三角板：外缘贴牙条，向下出云头
        pts_r = [(0.575, 0.545), (0.575, 0.505), (0.540, 0.500), (0.522, 0.520), (0.500, 0.545)]
        prof = [(cu + (r*ca), cv + (r*sa)) for r, z in pts_r]
        # 需要厚度：沿切向挤 0.028，简化为两层平行轮廓
        tx, ty = -sa, ca
        A = [bm.verts.new((x + tx*0.014, y + ty*0.014, zf + z)) for (x, y), (r, z) in zip(prof, pts_r)]
        B = [bm.verts.new((x - tx*0.014, y - ty*0.014, zf + z)) for (x, y), (r, z) in zip(prof, pts_r)]
        n = len(pts_r)
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new([A[i], A[j], B[j], B[i]])
        bm.faces.new(A[::-1]); bm.faces.new(B)
    # 桌面心镶边双弦线
    lathe_ring(bm, cu, cv, [(0.545,0.764),(0.563,0.764),(0.563,0.773),(0.545,0.773)], zf, 48)
    lathe_ring(bm, cu, cv, [(0.470,0.764),(0.480,0.764),(0.480,0.770),(0.470,0.770)], zf, 48)
    # 四条三弯腿（45°/135°/225°/315°）
    levels = [(0.640, 0.530, 0.048, 0.050),(0.560, 0.545, 0.046, 0.047),(0.440, 0.567, 0.042, 0.043),(0.320, 0.555, 0.040, 0.041),
              (0.200, 0.538, 0.042, 0.043),(0.110, 0.556, 0.048, 0.048),(0.040, 0.572, 0.054, 0.052),(0.0, 0.566, 0.058, 0.058)]
    for q in range(4):
        a = PI2 * (q + 0.5) / 4
        ca, sa = math.cos(a), math.sin(a); tx, ty = -sa, ca
        prev = None
        for (z, rc, hr, ht) in levels:
            ring = []
            for (sr, st) in [(1,1),(1,-1),(-1,-1),(-1,1)]:
                rr = rc + sr * hr
                ring.append((cu + rr*ca + st*ht*tx, cv + rr*sa + st*ht*ty, zf + z))
            if prev is None:
                vs = [bm.verts.new(p) for p in ring]; bm.faces.new(vs[::-1])
            else:
                A = [bm.verts.new(p) for p in prev]; B = [bm.verts.new(p) for p in ring]
                for i in range(4):
                    j = (i + 1) % 4
                    bm.faces.new([A[i], A[j], B[j], B[i]])
            prev = ring
        vs = [bm.verts.new(p) for p in prev]; bm.faces.new(vs)
        # 腿顶角牙（贴牙条下，三弯腿上方过渡）
        pts2 = [(0.590, 0.545), (0.590, 0.500), (0.555, 0.512), (0.520, 0.545)]
        A = [bm.verts.new((cu + r*ca + s*0.016*tx, cv + r*sa + s*0.016*ty, zf + z)) for (r, z) in pts2 for s in (1,)]
        B = [bm.verts.new((cu + r*ca - 0.016*tx, cv + r*sa - 0.016*ty, zf + z)) for (r, z) in pts2]
        n = len(pts2)
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new([A[i], A[j], B[j], B[i]])
        bm.faces.new(A[::-1]); bm.faces.new(B)
    # 腿间罗锅枨圈（z 0.19..0.225）
    lathe_ring(bm, cu, cv, [(0.495,0.190),(0.562,0.190),(0.562,0.222),(0.495,0.222)], zf, 40)

# ---------------- 绣墩（鼓凳） ----------------
def drum_stool(bm, cu, cv, zf):
    lathe(bm, cu, cv, [(0,0.0),(0.175,0.0),(0.192,0.018),(0.205,0.075),(0.214,0.150),(0.218,0.228),(0.214,0.305),(0.204,0.375),
                        (0.190,0.425),(0.172,0.446),(0.165,0.452),(0,0.452)], zf, 28)
    # 鼓钉两圈（每圈 14 枚六棱小圆钉）
    for (z, rbody) in [(0.115, 0.2095), (0.335, 0.2095)]:
        for k in range(14):
            a = PI2 * k / 14
            ca, sa = math.cos(a), math.sin(a)
            bx, by = cu + rbody*ca, cv + rbody*sa
            base = []
            tip = bm.verts.new((bx + 0.014*ca, by + 0.014*sa, zf + z))
            for j in range(6):
                b = PI2 * j / 6
                base.append(bm.verts.new((bx + 0.012*math.cos(b)*(-sa) + 0.003*ca, by + 0.012*math.cos(b)*ca + 0.003*sa, zf + z + 0.012*math.sin(b))))
            for j in range(6):
                bm.faces.new([base[j], base[(j+1)%6], tip])
    # 上下两道弦纹箍
    lathe_ring(bm, cu, cv, [(0.186,0.060),(0.213,0.060),(0.213,0.082),(0.186,0.082)], zf, 28)
    lathe_ring(bm, cu, cv, [(0.180,0.372),(0.212,0.372),(0.212,0.392),(0.180,0.392)], zf, 28)

# ---------------- 餐具 ----------------
def plate(bm, cx, cy, r, z, zf, h=0.014):
    lathe(bm, cx, cy, [(0,z),(r*0.55,z),(r*0.60,z+0.004),(r,z+0.001),(r,z+h),(r*0.90,z+h+0.008),(r*0.84,z+0.006),(0,z+0.006)], zf, 20)

def bowl(bm, cx, cy, r, z, zf, h=0.055):
    lathe(bm, cx, cy, [(0,z),(r*0.42,z),(r*0.44,z+0.006),(r*0.72,z+h*0.42),(r,z+h),(r*0.93,z+h),(r*0.62,z+h*0.62),(0,z+h*0.52)], zf, 20)

def cup(bm, cx, cy, z, zf, r=0.030, h=0.040):
    lathe(bm, cx, cy, [(0,z),(r*0.55,z),(r*0.60,z+0.006),(r*0.92,z+h*0.78),(r*1.04,z+h),(r*0.95,z+h),(r*0.72,z+h*0.70),(0,z+h*0.62)], zf, 14)

def crab(bm, cx, cy, z, zf, yaw=0.0, sc=1.0):
    ca, sa = math.cos(yaw), math.sin(yaw)
    def T(x, y): return (cx + (x*ca - y*sa)*sc, cy + (x*sa + y*ca)*sc)
    # 蟹壳：横椭圆旋转体（背甲略拱）
    prof = [(0.0, 0.000), (0.052, 0.004), (0.060, 0.018), (0.052, 0.034), (0.032, 0.045), (0.0, 0.049)]
    segs = 14
    rows = []
    for (r, h) in prof:
        if r < 1e-6: rows.append(('c', bm.verts.new((cx, cy, zf + z + h*sc))))
        else: rows.append(('r', [bm.verts.new((*T(r*math.cos(PI2*k/segs), r*0.76*math.sin(PI2*k/segs)), zf + z + h*sc)) for k in range(segs)]))
    for i in range(len(rows) - 1):
        a, b = rows[i], rows[i+1]
        if a[0] == 'r' and b[0] == 'r':
            for k in range(segs):
                k2 = (k + 1) % segs
                bm.faces.new([a[1][k], a[1][k2], b[1][k2], b[1][k]])
        elif a[0] == 'c' and b[0] == 'r':
            for k in range(segs):
                bm.faces.new([rows[i][1], b[1][(k+1)%segs], b[1][k]])
        else:
            for k in range(segs):
                bm.faces.new([a[1][k], a[1][(k+1)%segs], b[1]])
    def seg(x0, y0, x1, y1, w0, w1, h=0.014, dz=0.008):
        p0 = T(x0, y0); p1 = T(x1, y1)
        stick(bm, p0[0], p0[1], p1[0], p1[1], zf + z + dz*sc, w0*sc, w1*sc, h*sc)
    # 一对螯足（前伸后再内合钳）
    for s in (1, -1):
        seg(0.040, s*0.022, 0.082, s*0.052, 0.010, 0.013)
        seg(0.082, s*0.052, 0.118, s*0.030, 0.013, 0.009)
        seg(0.118, s*0.030, 0.142, s*0.012, 0.012, 0.004)
        seg(0.118, s*0.030, 0.138, s*0.044, 0.009, 0.004)
    # 八条步足（每侧四条，外展再弯下）
    for s in (1, -1):
        for (bx, by, ex, ey, tx, ty) in [(0.030, s*0.040, 0.050, s*0.080, 0.030, s*0.098),
                                         (0.008, s*0.044, 0.012, s*0.090, -0.014, s*0.102),
                                         (-0.016, s*0.042, -0.036, s*0.084, -0.058, s*0.088),
                                         (-0.036, s*0.032, -0.066, s*0.064, -0.080, s*0.060)]:
            seg(bx, by, ex, ey, 0.009, 0.008, h=0.012, dz=0.006)
            seg(ex, ey, tx, ty, 0.008, 0.003, h=0.012, dz=0.002)
    # 双眼（两粒小方块）
    for s in (1, -1):
        p = T(0.055, s*0.012)
        obox(bm, p[0], p[1], zf + z + 0.030*sc, 0.007*sc, 0.007*sc, 0.007*sc, yaw)

def crab_shell(bm, cx, cy, z, zf, yaw=0.0, sc=1.0):
    # 吃过的蟹壳：倒扣的凹弧小拱
    ca, sa = math.cos(yaw), math.sin(yaw)
    prof = [(0.0, 0.024), (0.034, 0.018), (0.055, 0.006), (0.058, 0.0), (0.050, 0.0), (0.030, 0.010), (0.0, 0.015)]
    segs = 12; rows = []
    for (r, h) in prof:
        if r < 1e-6:
            v = bm.verts.new((cx, cy, zf + z + h*sc)); rows.append(('c', v))
        else:
            rows.append(('r', [bm.verts.new((cx + (r*math.cos(PI2*k/segs))*ca*sc - (r*0.78*math.sin(PI2*k/segs))*sa*sc, cy + (r*math.cos(PI2*k/segs))*sa*sc + (r*0.78*math.sin(PI2*k/segs))*ca*sc, zf + z + h*sc)) for k in range(segs)]))
    for i in range(len(rows) - 1):
        a, b = rows[i], rows[i+1]
        if a[0] == 'r' and b[0] == 'r':
            for k in range(segs):
                k2 = (k + 1) % segs
                bm.faces.new([a[1][k], a[1][k2], b[1][k2], b[1][k]])
        elif a[0] == 'c' and b[0] == 'r':
            for k in range(segs):
                bm.faces.new([a[1], b[1][(k+1)%segs], b[1][k]])
        elif a[0] == 'r' and b[0] == 'c':
            for k in range(segs):
                bm.faces.new([a[1][k], a[1][(k+1)%segs], b[1]])

def wine_pot(bm, cx, cy, z, zf, sc=1.0, yaw=0.0):
    # 菊花酒壶：鼓腹、细颈、带盖钮、长弯嘴、环把
    lathe(bm, cx, cy, [(0,z),(0.042*sc,z),(0.048*sc,z+0.006*sc),(0.070*sc,z+0.035*sc),(0.078*sc,z+0.070*sc),(0.068*sc,z+0.105*sc),(0.040*sc,z+0.128*sc),(0.036*sc,z+0.140*sc),(0.044*sc,z+0.146*sc),(0.038*sc,z+0.152*sc),(0.014*sc,z+0.156*sc),(0.014*sc,z+0.164*sc),(0.020*sc,z+0.172*sc),(0.0,z+0.176*sc)], zf, 18)
    ca, sa = math.cos(yaw), math.sin(yaw)
    def P(x, y): return (cx + (x*ca - y*sa)*sc, cy + (x*sa + y*ca)*sc)
    # 壶嘴（两段折线细杆，45° 上翘）
    p0 = P(0.072, 0); p1 = P(0.125, 0); p2 = P(0.150, 0)
    stick(bm, p0[0], p0[1], p1[0], p1[1], zf + z + 0.055*sc, 0.013*sc, 0.010*sc, 0.022*sc)
    stick(bm, p1[0], p1[1], p2[0], p2[1], zf + z + 0.085*sc, 0.010*sc, 0.006*sc, 0.016*sc)
    # 环把（三小段窄条）
    q0 = P(-0.070, 0); q1 = P(-0.105, 0); q2 = P(-0.105, 0); q3 = P(-0.060, 0)
    stick(bm, q0[0], q0[1], q1[0], q1[1], zf + z + 0.115*sc, 0.012*sc, 0.012*sc, 0.012*sc)
    stick(bm, q1[0], q1[1], q2[0], q2[1], zf + z + 0.040*sc, 0.012*sc, 0.012*sc, 0.075*sc)
    stick(bm, q2[0], q2[1], q3[0], q3[1], zf + z + 0.040*sc, 0.012*sc, 0.012*sc, 0.012*sc)

def chopsticks(bm, cx, cy, z, zf, yaw, side=0.02):
    ca, sa = math.cos(yaw), math.sin(yaw)
    for i in (-1, 1):
        ox = -sa * side * 0.5 * i * 2 * 0.5; oy = ca * side * 0.5 * i * 2 * 0.5
        x0 = cx + ox - ca*0.12; y0 = cy + oy - sa*0.12
        x1 = cx + ox + ca*0.12; y1 = cy + oy + sa*0.12
        stick(bm, x0, y0, x1, y1, zf + z + 0.012, 0.0035, 0.0025, 0.006)
    # 筷架
    obox(bm, cx, cy, zf + z + 0.008, 0.026, 0.010, 0.008, yaw)

def set_table(bm, cu, cv, zf, seat_dirs):
    ztop = 0.766
    # 中心汤盆（大瓷海碗）
    bowl(bm, cu, cv, 0.165, ztop, zf, 0.105)
    lathe_ring(bm, cu, cv, [(0.100,0.766),(0.126,0.766),(0.126,0.878),(0.100,0.878)], zf, 28)  # 汤盆口沿弦纹
    # 汤勺柄（插在盆内，斜出）
    stick(bm, cu + 0.06, cv + 0.02, cu + 0.17, cv + 0.10, zf + ztop + 0.10, 0.010, 0.014, 0.012)
    # 酒壶（中心右下）
    wine_pot(bm, cu + 0.17, cv - 0.27, ztop, zf, 1.0, 0.6)
    # 姜醋碟两只（中心左右）
    for s in (-1, 1):
        plate(bm, cu + s*0.30, cv + 0.02, 0.064, ztop, zf)
        # 一小撮姜丝（三棱小堆）
        lathe(bm, cu + s*0.30, cv + 0.02, [(0,0.780),(0.028,0.780),(0.018,0.792),(0.008,0.800),(0,0.802)], zf, 8)
    # 蟹壳盘（中心偏后）
    plate(bm, cu - 0.30, cv + 0.24, 0.10, ztop, zf)
    for (ox, oy, yw, dz) in [(0.00, 0.00, 0.3, 0.006), (0.045, 0.02, 1.4, 0.012), (-0.04, -0.01, 2.3, 0.018)]:
        crab_shell(bm, cu - 0.30 + ox, cv + 0.24 + oy, ztop + 0.012 + dz, zf, yw, 0.72)
    # 每席一位
    for (dx, dy) in seat_dirs:
        px, py = cu + dx*0.455, cv + dy*0.455
        plate(bm, px, py, 0.088, ztop, zf)
        # 蟹（放在碟心，朝向座位）
        crab(bm, px, py, ztop + 0.012, zf, math.atan2(dy, dx) + math.pi, 0.82)
        # 酒杯（位右前方）
        tx, ty = -dy, dx   # 座位左向
        cup(bm, px + tx*0.135 - dx*0.045, py + ty*0.135 - dy*0.045, ztop, zf)
        # 汤碗（位左前方，搁调羹）
        bowl(bm, px - tx*0.145 - dx*0.03, py - ty*0.145 - dy*0.03, 0.052, ztop, zf, 0.042)
        # 筷子（位右侧，横放）
        chopsticks(bm, px + tx*0.19 + dx*0.02, py + ty*0.19 + dy*0.02, ztop, zf, math.atan2(dy, dx) + math.pi/2)

# ---------------- 风炉铜锅 + 酒坛 ----------------
def brazier_pot(bm, cu, cv, zf):
    # 风炉：三足 + 束腰圆筒 + 口沿
    lathe(bm, cu, cv, [(0,0.030),(0.150,0.030),(0.185,0.050),(0.205,0.110),(0.212,0.180),(0.205,0.240),(0.215,0.265),(0.225,0.280),(0.225,0.300),(0.190,0.300),(0.185,0.270),
                        (0.190,0.235),(0.196,0.170),(0.185,0.105),(0.160,0.070),(0,0.070)], zf, 28)
    for k in range(3):
        a = PI2 * k / 3 + 0.4
        ca, sa = math.cos(a), math.sin(a)
        obox(bm, cu + 0.150*ca, cv + 0.150*sa, zf + 0.018, 0.020, 0.020, 0.018, a)
    # 铜锅（坐在炉口上）：鼓腹 + 盖 + 钮 + 嘴 + 提梁
    zt = 0.300
    lathe_ring(bm, cu, cv, [(0.150,0.268),(0.165,0.272),(0.165,0.300),(0.150,0.300)], zf, 28)   # 炉口垫圈
    lathe(bm, cu, cv, [(0,zf*0+zt+0.000),(0.120,zt+0.000),(0.155,zt+0.020),(0.162,zt+0.065),(0.150,zt+0.100),(0.120,zt+0.125),(0.118,zt+0.135),
                        (0.132,zt+0.140),(0.132,zt+0.152),(0.100,zt+0.172),(0.060,zt+0.182),(0.030,zt+0.186),(0.020,zt+0.196),(0.028,zt+0.204),(0,zt+0.208)], zf, 28)
    # 壶嘴
    stick(bm, cu + 0.150, cv + 0.02, cu + 0.225, cv + 0.06, zf + zt + 0.070, 0.020, 0.012, 0.030)
    stick(bm, cu + 0.225, cv + 0.06, cu + 0.262, cv + 0.075, zf + zt + 0.115, 0.012, 0.006, 0.020)
    # 提梁（拱形三段）
    for (x0, z0, x1, z1) in [(-0.130, 0.060, -0.115, 0.205), (-0.115, 0.205, 0.115, 0.205), (0.115, 0.205, 0.130, 0.060)]:
        stick(bm, cu + x0, cv, cu + x1, cv, zf + zt + z0, 0.011, 0.011, 0.014)

def wine_jar(bm, cu, cv, zf, h=0.52):
    lathe(bm, cu, cv, [(0,0.0),(0.110,0.0),(0.132,0.022),(0.152,0.070),(0.170,0.170),(0.172,0.250),(0.158,0.330),(0.126,0.400),(0.100,0.445),(0.094,0.478),(0.104,0.492),(0.106,0.502)], zf, 26)
    # 泥封布盖 + 扎绳
    lathe(bm, cu, cv, [(0.108,0.498),(0.122,0.512),(0.100,0.540),(0.060,0.566),(0.025,0.578),(0,0.580)], zf, 26)
    lathe_ring(bm, cu, cv, [(0.092,0.482),(0.112,0.482),(0.112,0.506),(0.092,0.506)], zf, 26)
    # 坛肩双耳（两小方耳）
    for s in (1, -1):
        obox(bm, cu + s*0.118, cv, zf + 0.435, 0.022, 0.030, 0.034, 0.0)
    # 坛身弦纹
    lathe_ring(bm, cu, cv, [(0.150,0.330),(0.172,0.330),(0.172,0.352),(0.150,0.352)], zf, 26)

# ---------------- 主流程 ----------------
def main():
    o = bpy.data.objects.get('OX_CrabBanquet')
    if o is None or o.get('wm_v60'):
        print('V60_SKIP', o); return
    mw = o.matrix_world.copy(); inv = mw.inverted()
    me = o.data
    n = len(me.vertices)
    par = list(range(n))
    def find(a):
        while par[a] != a:
            par[a] = par[par[a]]; a = par[a]
        return a
    for e in me.edges:
        a, b = find(e.vertices[0]), find(e.vertices[1])
        if a != b: par[a] = b
    comp = {}
    for i in range(n):
        comp.setdefault(find(i), []).append(i)
    tables_w = []; stools_w = []
    for r, vs in comp.items():
        ps = [mw @ me.vertices[i].co for i in vs]
        xs = [p.x for p in ps]; ys = [p.y for p in ps]; zs = [p.z for p in ps]
        dx = max(xs) - min(xs); dy = max(ys) - min(ys); dz = max(zs) - min(zs)
        cx = (max(xs) + min(xs)) / 2; cy = (max(ys) + min(ys)) / 2
        # 桌面只有 2 块（约 2.0×1.17）；牙板板条也有 1.66×0.97，必须用更严阈值排掉
        if dx > 1.9 and dy > 1.0 and dz < 0.15:
            tables_w.append((cx, cy, max(zs)))
        elif 0.40 < dx < 0.75 and 0.40 < dy < 0.75 and 0.03 < dz < 0.09 and 2.05 < min(zs) < 2.20:
            stools_w.append((cx, cy))
    print('V60_ANCHORS tables=%d stools=%d' % (len(tables_w), len(stools_w)))
    if len(tables_w) != 2 or len(stools_w) != 8:
        print('V60_ABORT anchor mismatch'); return
    zf = (inv @ Vector((tables_w[0][0], tables_w[0][1], 1.70))).z
    tables_l = []
    for (tx, ty, tz) in tables_w:
        p = inv @ Vector((tx, ty, tz)); tables_l.append((p.x, p.y))
    stools_l = []
    for (sx, sy) in stools_w:
        p = inv @ Vector((sx, sy, 1.70)); stools_l.append((p.x, p.y))
    bm = bmesh.new()
    for (cu, cv) in tables_l:
        round_table(bm, cu, cv, zf)
        # 归属本桌的四个座位方向
        dirs = []
        for (sx, sy) in stools_l:
            d = math.hypot(sx - cu, sy - cv)
            if d < 1.35:
                dirs.append(((sx - cu) / d, (sy - cv) / d))
        print('V60_TABLE (%.2f,%.2f) seats=%d' % (cu, cv, len(dirs)))
        set_table(bm, cu, cv, zf, dirs)
    for (sx, sy) in stools_l:
        drum_stool(bm, sx, sy, zf)
    # 风炉铜锅：原暖炉世界中心 (36.80, -34.57) → 局部
    p = inv @ Vector((36.80, -34.57, 1.70)); brazier_pot(bm, p.x, p.y, zf)
    # 两只酒坛：原两件 126 顶点坛子的世界中心
    for (wx, wy) in [(35.13, -34.36), (35.58, -34.27)]:
        p = inv @ Vector((wx, wy, 1.70)); wine_jar(bm, p.x, p.y, zf)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    newme = bpy.data.meshes.new(me.name + '_v60')
    bm.to_mesh(newme); bm.free()
    if CLAY: newme.materials.append(CLAY)
    colls = list(o.users_collection)
    ob = bpy.data.objects.new('OX_CrabBanquet_v60tmp', newme)
    for c in colls: c.objects.link(ob)
    ob.matrix_world = mw
    ob['wm_v60'] = 'crab_banquet_roundtables'
    oldnm = o.name; oldme = o.data
    bpy.data.objects.remove(o, do_unlink=True)
    if oldme.users == 0: bpy.data.meshes.remove(oldme)
    ob.name = oldnm
    print('V60_OK %s verts=%d faces=%d' % (oldnm, len(newme.vertices), len(newme.polygons)))
    bpy.ops.wm.save_mainfile()
    print('V60_SAVED')

main()