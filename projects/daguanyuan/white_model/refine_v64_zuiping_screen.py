# -*- coding: utf-8 -*-
# v64：缀锦楼整套室内 `ZL_ZhuiJinLouInterior`（419 连通域 10,040 顶点）中那面「整块竖素板」→ 独扇山水浮雕大座屏。
#   只删该座屏的 9 个连通域（局部 x −2.88..−1.52, y 2.52..3.18, z 0.01..2.33, 共 288 顶点），其余 410 个连通域原样保留；
#   在原位（局部盆围内）追加：底座横木+束腰、四枚抱鼓墩、四片云纹站牙、屏框（边梃/四抹头）、上下开光绦环板、亮框屏心、
#   前脸浅浮雕山水（三层远山、云带、松、亭、日、水纹）、云头屏帽；整体写入同一 mesh，不新建对象。
# 适用条件：MCP 实时 GUI 会话内执行（对象 rotation=0，底面 local z=0.01 即厅面）；已带 wm_v64 标签跳过。
import bpy, bmesh, math

CLAY = bpy.data.materials.get('ClayGrey')
PI2 = math.pi * 2

def prism_xz(bm, prof, y0, y1):
    # (x,z) 平面轮廓沿 y 挤出
    A = [bm.verts.new((x, y0, z)) for x, z in prof]; B = [bm.verts.new((x, y1, z)) for x, z in prof]
    n = len(prof)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([A[i], A[j], B[j], B[i]])
    bm.faces.new(A[::-1]); bm.faces.new(B)

def box(bm, x0, x1, y0, y1, z0, z1):
    if x1 < x0: x0, x1 = x1, x0
    if y1 < y0: y0, y1 = y1, y0
    if z1 < z0: z0, z1 = z1, z0
    vs = [bm.verts.new(p) for p in [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]]
    for f in [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]:
        bm.faces.new([vs[i] for i in f])

def lathe_y(bm, cx, cy, cz, prof, segs=16):
    # 轴线沿 Y 的旋转体（旭日/抱鼓墩），prof=[(r, dy)]
    rows = []
    for (r, dy) in prof:
        if r < 1e-6: rows.append(('c', bm.verts.new((cx, cy + dy, cz))))
        else: rows.append(('r', [bm.verts.new((cx + r*math.cos(PI2*k/segs), cy + dy, cz + r*math.sin(PI2*k/segs))) for k in range(segs)]))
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

def lathe_z(bm, cx, cy, zbase, prof, segs=14):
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

def scroll_sx(bm, cx, cy, cz, r, thickness, turns=2.2, n=18):
    # 在 XZ 平面里的阿基米德螺线卷云（小圆管沿 (x,z) 盘绕），沿 y 厚 thickness；用于云气/卷云牙头
    ca, sa = 0, 0
    prev = None
    for i in range(n + 1):
        t = i / n
        a = t * PI2 * turns
        rr = r * (0.16 + 0.84 * t)
        px = cx + rr * math.cos(a); pz = cz + rr * math.sin(a)
        # 截面 4 点：径向 + y 向
        ux, uz = math.cos(a), math.sin(a)
        hw = r * 0.075
        ring = [(px - ux*hw, cy - thickness/2, pz - uz*hw), (px + ux*hw, cy - thickness/2, pz + uz*hw),
                (px + ux*hw, cy + thickness/2, pz + uz*hw), (px - ux*hw, cy + thickness/2, pz - uz*hw)]
        vs = [bm.verts.new(p) for p in ring]
        if prev is None:
            bm.faces.new(vs[::-1])
        else:
            for j in range(4):
                j2 = (j + 1) % 4
                bm.faces.new([prev[j], prev[j2], vs[j2], vs[j]])
        prev = vs
    bm.faces.new(prev)

def build_screen(bm, cx, y0, zf):
    # ---- 底座 ----
    box(bm, cx-0.70, cx+0.70, y0-0.115, y0+0.115, zf+0.02, zf+0.15)          # 底座横木
    box(bm, cx-0.66, cx+0.66, y0-0.085, y0+0.085, zf+0.15, zf+0.19)          # 底座束腰线
    # 四枚抱鼓墩（前后各二，轴线沿 X 的扁鼓 + 小方足）
    for sx in (-1, 1):
        for sy in (-1, 1):
            bx = cx + sx*0.535; by = y0 + sy*0.115
            lathe_y(bm, bx, by, zf + 0.175, [(0, -0.055), (0.085, -0.055), (0.105, -0.035), (0.105, 0.035), (0.085, 0.055), (0, 0.055)], 14)
            lathe_y(bm, bx, by, zf + 0.175, [(0, -0.068), (0.036, -0.068), (0.036, 0.068), (0, 0.068)], 10)   # 鼓心凸钮
            box(bm, bx-0.06, bx+0.06, by-0.07, by+0.07, zf+0.02, zf+0.085)   # 方足
    # 四片云纹站牙（前后各二，贴边梃外侧向上卷起）
    for sx in (-1, 1):
        xo = cx + sx*0.67
        prof = [(xo, zf+0.19), (xo - sx*0.115, zf+0.19), (xo - sx*0.105, zf+0.27), (xo - sx*0.085, zf+0.36),
                (xo - sx*0.075, zf+0.47), (xo - sx*0.060, zf+0.58), (xo - sx*0.035, zf+0.66), (xo, zf+0.70)]
        for sy in (-1, 1):
            yy = y0 + sy*0.055
            prism_xz(bm, prof, yy - 0.018, yy + 0.018)
            # 卷云头（小螺线）
            scroll_sx(bm, xo - sx*0.085, yy, zf+0.30, 0.050, 0.036, 1.6, 12)
    # ---- 屏框 ----
    tw = 0.036
    box(bm, cx-0.665, cx-0.595, y0-tw, y0+tw, zf+0.10, zf+2.31)     # 左边梃
    box(bm, cx+0.595, cx+0.665, y0-tw, y0+tw, zf+0.10, zf+2.31)     # 右边梃
    for (z0, z1) in [(0.16, 0.26), (0.60, 0.665), (1.84, 1.905), (2.21, 2.31)]:
        box(bm, cx-0.595, cx+0.595, y0-tw, y0+tw, zf+z0, zf+z1)
    # ---- 下/上绦环板（实板 + 开光凸框 + 中央如意云） ----
    for (z0, z1) in [(0.26, 0.60), (1.905, 2.21)]:
        box(bm, cx-0.595, cx+0.595, y0-0.022, y0+0.022, zf+z0, zf+z1)
        u0, u1 = z0 + 0.055, z1 - 0.055
        fw = 0.024
        for (x0, x1, a0, a1) in [(cx-0.54, cx+0.54, u0, u0+fw), (cx-0.54, cx+0.54, u1-fw, u1), (cx-0.54, cx-0.54+fw, u0, u1), (cx+0.54-fw, cx+0.54, u0, u1)]:
            box(bm, x0, x1, y0-0.036, y0+0.036, zf+a0, zf+a1)
        # 中央菱形花心 + 两侧卷云
        zc = (u0 + u1) / 2
        prism_xz(bm, [(cx-0.085, zf+zc), (cx, zf+zc-0.052), (cx+0.085, zf+zc), (cx, zf+zc+0.052)], y0-0.040, y0+0.040)
        for sx in (-1, 1):
            scroll_sx(bm, cx + sx*0.20, y0 - 0.030, zf + zc, 0.048, 0.030, 1.5, 12)
            scroll_sx(bm, cx + sx*0.20, y0 + 0.030, zf + zc, 0.048, 0.030, 1.5, 12)
    # ---- 屏心（凹板 + 亮框） ----
    box(bm, cx-0.595, cx+0.595, y0-0.014, y0+0.014, zf+0.665, zf+1.84)
    for (x0, x1, z0, z1) in [(cx-0.565, cx+0.565, 0.700, 0.732), (cx-0.565, cx+0.565, 1.773, 1.805),
                             (cx-0.565, cx-0.533, 0.700, 1.805), (cx+0.533, cx+0.565, 0.700, 1.805)]:
        box(bm, x0, x1, y0-0.034, y0+0.034, zf+z0, zf+z1)
    # 四角云牙
    for sx in (-1, 1):
        for (zt, sgn) in [(0.732, 1), (1.773, -1)]:
            prof = [(cx + sx*0.533, zf+zt), (cx + sx*0.440, zf+zt), (cx + sx*0.480, zf+zt + sgn*0.024), (cx + sx*0.510, zf+zt + sgn*0.048), (cx + sx*0.533, zf+zt + sgn*0.070)]
            prism_xz(bm, prof, y0-0.030, y0-0.010)
    # ---- 前脸山水浅浮雕（向 −y 凸出；远/中/近三层 + 云日松亭水） ----
    yr = y0 - 0.012      # 浮雕背面（贴屏心）
    def relief(prof, depth):
        prism_xz(bm, [(cx + x, zf + z) for x, z in prof], yr - depth, yr)
    # 远山
    ridge1 = [(-0.545,1.10),(-0.50,1.20),(-0.42,1.30),(-0.34,1.24),(-0.24,1.40),(-0.14,1.31),(-0.04,1.46),(0.06,1.34),(0.16,1.42),(0.26,1.28),(0.36,1.35),(0.46,1.21),(0.545,1.27),(0.545,1.02),(-0.545,1.02)]
    relief(ridge1, 0.030)
    # 中景
    ridge2 = [(-0.545,0.98),(-0.46,1.08),(-0.36,1.00),(-0.26,1.14),(-0.14,1.03),(-0.02,1.16),(0.10,1.04),(0.22,1.12),(0.34,1.00),(0.44,1.06),(0.545,0.98),(0.545,0.86),(-0.545,0.86)]
    relief(ridge2, 0.044)
    # 近景坡岸
    ridge3 = [(-0.545,0.80),(-0.42,0.88),(-0.26,0.82),(-0.10,0.92),(0.06,0.84),(0.22,0.90),(0.38,0.82),(0.545,0.86),(0.545,0.70),(-0.545,0.70)]
    relief(ridge3, 0.056)
    # 水纹两道（波状细带）
    for (zb, amp, ph, dep) in [(0.742, 0.010, 0.0, 0.050), (0.772, 0.008, 1.2, 0.046)]:
        prof = []
        for i in range(25):
            x = -0.50 + i * 0.0417
            prof.append((x, zb + amp * math.sin(i * 0.9 + ph)))
        for i in range(24, -1, -1):
            x = -0.50 + i * 0.0417
            prof.append((x, zb + amp * math.sin(i * 0.9 + ph) - 0.008))
        relief(prof, dep)
    # 旭日：圆盘（轴线沿 Y 凸出）
    lathe_y(bm, cx + 0.25, yr, zf + 1.565, [(0, 0.0), (0.072, 0.0), (0.072, -0.020), (0.060, -0.028), (0, -0.030)], 20)
    # 三缕流云（卷云 + 云尾带）
    for (qx, qz, r, turns) in [(-0.32, 1.545, 0.048, 1.9), (-0.015, 1.62, 0.042, 1.8), (0.36, 1.42, 0.040, 1.7)]:
        scroll_sx(bm, cx + qx, yr - 0.040, zf + qz, r, 0.032, turns, 16)
        tail = [(qx - r*0.2, qz - r*0.55)]
        for i in range(7):
            t = i / 6.0
            tail.append((qx - r*0.3 - t*0.16, qz - r*0.55 - 0.020*math.sin(t*4.0)))
        for i in range(6, -1, -1):
            t = i / 6.0
            tail.append((qx - r*0.3 - t*0.16, qz - r*0.75 - 0.020*math.sin(t*4.0)))
        relief([(cx + x, z) for x, z in tail], 0.036)
    # 松树（左岸）：主干 + 三层松针盘 + 枝
    trunk = [(cx-0.41, zf+0.70), (cx-0.395, zf+0.88), (cx-0.365, zf+1.02), (cx-0.340, zf+1.14), (cx-0.325, zf+1.26)]
    for i in range(len(trunk) - 1):
        x0, z0 = trunk[i]; x1, z1 = trunk[i+1]
        prism_xz(bm, [(x0-0.016, z0), (x0+0.016, z0), (x1+0.011, z1), (x1-0.011, z1)], yr - 0.048, yr)
    for (px, pz, rx, rz, dep) in [(cx-0.33, 1.275, 0.115, 0.030, 0.052), (cx-0.375, 1.155, 0.130, 0.032, 0.050), (cx-0.42, 1.035, 0.105, 0.028, 0.048)]:
        prof = []
        for i in range(15):
            a = math.pi * i / 14
            prof.append((px - rx*math.cos(a), pz + rz*math.sin(a)))
        for i in range(14, -1, -1):
            a = math.pi * i / 14
            prof.append((px - rx*0.92*math.cos(a), pz - rz*0.45*math.sin(a)))
        prism_xz(bm, [(x, zf+z) for x, z in prof], yr - dep, yr)
    # 亭（右岸）：三层檐小亭
    tx, tz = cx + 0.31, zf + 0.845
    box(bm, tx-0.050, tx+0.050, yr-0.060, yr, tz, tz+0.025)       # 台基
    for i, (w, yy) in enumerate([(0.042, 0.022), (0.054, 0.050), (0.068, 0.074)]):
        zb = tz + 0.025 + i*0.040
        box(bm, tx-w*0.42, tx+w*0.42, yr-yy+0.02, yr, zb, zb+0.026)            # 柱身
        prism_xz(bm, [(tx-w, zb+0.026), (tx+w, zb+0.026), (tx+w*0.60, zb+0.044), (tx, zb+0.056), (tx-w*0.60, zb+0.044)], yr-yy, yr-yy+0.020)   # 檐
    box(bm, tx-0.006, tx+0.006, yr-0.050, yr-0.040, tz+0.145, tz+0.185)   # 刹顶
    # ---- 屏帽 ----
    box(bm, cx-0.745, cx+0.745, y0-0.048, y0+0.048, zf+2.31, zf+2.365)     # 横脊
    box(bm, cx-0.760, cx+0.760, y0-0.036, y0+0.036, zf+2.295, zf+2.325)
    # 两端翘头卷云
    for sx in (-1, 1):
        xo = cx + sx*0.745
        prof = [(xo, zf+2.365), (xo + sx*0.040, zf+2.390), (xo + sx*0.052, zf+2.430), (xo + sx*0.030, zf+2.450), (xo, zf+2.420)]
        prism_xz(bm, prof, y0-0.036, y0+0.036)
        scroll_sx(bm, xo + sx*0.005, y0, zf+2.385, 0.040, 0.072, 1.4, 12)
    # 中央云头（前后各一 + 芯板）
    for sy in (-1, 1):
        yy = y0 + sy*0.040
        prof = [(cx-0.24, zf+2.365), (cx-0.15, zf+2.365), (cx-0.115, zf+2.425), (cx-0.060, zf+2.470), (cx, zf+2.490),
                (cx+0.060, zf+2.470), (cx+0.115, zf+2.425), (cx+0.15, zf+2.365), (cx+0.24, zf+2.365)]
        prism_xz(bm, prof, yy - sy*0.022, yy)
        scroll_sx(bm, cx - 0.155, yy - sy*0.018, zf+2.415, 0.036, 0.030, 1.4, 12)
        scroll_sx(bm, cx + 0.155, yy - sy*0.018, zf+2.415, 0.036, 0.030, 1.4, 12)
    box(bm, cx-0.24, cx+0.24, y0-0.040, y0+0.040, zf+2.31, zf+2.40)
    # 中央宝珠
    lathe_z(bm, cx, y0, zf+2.430, [(0, 0), (0.040, 0.010), (0.050, 0.040), (0.036, 0.072), (0.014, 0.090), (0.018, 0.108), (0, 0.125)], 12)

def main():
    o = bpy.data.objects.get('ZL_ZhuiJinLouInterior')
    if o is None or o.get('wm_v64'):
        print('V64_SKIP'); return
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
    for i in range(n): comp.setdefault(find(i), []).append(i)
    del_idx = []
    ncomp = 0
    for r, vs in comp.items():
        xs = [me.vertices[i].co.x for i in vs]; ys = [me.vertices[i].co.y for i in vs]; zs = [me.vertices[i].co.z for i in vs]
        if min(xs) >= -2.95 and max(xs) <= -1.45 and min(ys) >= 2.50 and max(ys) <= 3.20 and min(zs) >= -0.05 and max(zs) <= 2.40:
            del_idx.extend(vs); ncomp += 1
    print('V64_DELETE comps=%d verts=%d' % (ncomp, len(del_idx)))
    if ncomp != 9 or len(del_idx) != 288:
        print('V64_ABORT unexpected cluster'); return
    bm = bmesh.new(); bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in del_idx], context='VERTS')
    build_screen(bm, -2.20, 2.78, 0.01)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free(); me.update()
    o['wm_v64'] = 'zuoping_relief'
    print('V64_OK ZL_ZhuiJinLouInterior verts=%d polys=%d' % (len(me.vertices), len(me.polygons)))
    bpy.ops.wm.save_mainfile()
    print('V64_SAVED')

main()