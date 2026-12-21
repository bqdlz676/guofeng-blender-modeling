import bpy, bmesh, math, random
from mathutils import Vector, Matrix
V = Vector
o = bpy.data.objects['XX_Interior_Bookshelf']; me = o.data
me.clear_geometry()  # 整件重做：旧 226 个素盒（5,364v）清掉，原位重建精雕书架与陈设
mw = o.matrix_world; mwi = mw.inverted()
bm = bmesh.new()
R = random.Random(20261221)

def wbox(M, c, s):
    # 以矩阵 M（局部系）放一个轴对齐盒：c 局部中心，s 局部三边
    vs = []
    for dz in (-s[2]/2, s[2]/2):
        for dy in (-s[1]/2, s[1]/2):
            for dx in (-s[0]/2, s[0]/2):
                vs.append(bm.verts.new(mwi @ (M @ V((c[0]+dx, c[1]+dy, c[2]+dz)))))
    for f in ((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)):
        bm.faces.new([vs[i] for i in f])

def world_box(x0, x1, y0, y1, z0, z1):
    wbox(Matrix.Identity(4), ((x0+x1)/2, (y0+y1)/2, (z0+z1)/2), (x1-x0, y1-y0, z1-z0))

def lathe(prof, seg, M=None):
    # 旋转体，局部 z 轴；M 为局部→世界
    M = M or Matrix.Identity(4)
    rings = []
    for r, z in prof:
        if r <= 1e-7:
            rings.append([bm.verts.new(mwi @ (M @ V((0,0,z))))])
        else:
            rings.append([bm.verts.new(mwi @ (M @ V((r*math.cos(2*math.pi*k/seg), r*math.sin(2*math.pi*k/seg), z)))) for k in range(seg)])
    for i in range(len(rings)-1):
        A, B = rings[i], rings[i+1]
        if len(A) == 1 and len(B) > 1:
            for k in range(seg): bm.faces.new((A[0], B[k], B[(k+1)%seg]))
        elif len(B) == 1 and len(A) > 1:
            for k in range(seg): bm.faces.new((A[k], A[(k+1)%seg], B[0]))
        else:
            for k in range(seg): bm.faces.new((A[k], A[(k+1)%seg], B[(k+1)%seg], B[k]))

# ---------------- 一、书架体 ----------------
XB, XF = -53.86, -53.32       # 背板外皮 / 前脸平面
YB, YE = 26.40, 29.20         # 左右外皮
Z0, Z1 = 7.75, 10.52          # 落地 / 顶帽上皮
ZB = 7.96                      # 底座上 surface（第一层地板）
ZT = 10.40                     # 顶板下皮（第五层天花）
RH = (ZT - ZB - 4*0.035) / 5   # 每层净高 0.454
# 底座：须弥座式（下枋外挑 + 束腰内收 + 上枋外挑）
world_box(XB-0.025, XF+0.025, YB-0.02, YE+0.02, Z0, Z0+0.055)
world_box(XB+0.012, XF-0.012, YB+0.045, YE-0.045, Z0+0.055, Z0+0.155)
world_box(XB-0.015, XF+0.03, YB-0.015, YE+0.015, Z0+0.155, ZB)
# 束腰上的矮老（每开间 3 个，正面）
for yy in (26.83, 27.33, 27.80, 28.27, 28.77):
    world_box(XF-0.02, XF+0.012, yy-0.035, yy+0.035, Z0+0.06, Z0+0.15)
# 顶帽：挂檐牙条（带回纹方块）+ 上枋 + 顶盖
world_box(XF-0.05, XF+0.005, YB-0.005, YE+0.005, ZT, ZT+0.06)
world_box(XB-0.03, XF+0.045, YB-0.03, YE+0.03, ZT+0.06, Z1)
n_dent = 15
for i in range(n_dent):
    yy = YB + 0.05 + i * (YE - YB - 0.10) / (n_dent - 1)
    world_box(XF-0.022, XF+0.018, yy-0.048, yy+0.048, ZT-0.045, ZT)
# 四立柱 + 中二柱（方柱带倒角线脚：柱身 + 柱头/柱脚小箍）
for yy in (26.43, 27.3333, 28.2667, 29.17):
    world_box(XF-0.06, XF, yy-0.03, yy+0.03, ZB, ZT)
    world_box(XF-0.066, XF+0.008, yy-0.036, yy+0.036, ZB+0.02, ZB+0.05)
    world_box(XF-0.066, XF+0.008, yy-0.036, yy+0.036, ZT-0.05, ZT-0.02)
# 侧面山板（左右）：大边 + 二横档 + 凹心板
for ys in (YB, YE-0.05):
    world_box(XB, XF-0.01, ys, ys+0.05, ZB, ZT)
    for zs in (ZB+0.55, ZB+1.20, ZB+1.82):
        world_box(XB-0.004, XF-0.006, ys, ys+0.05, zs, zs+0.045)
    world_box(XB+0.02, XB+0.04, ys+0.006, ys+0.044, ZB, ZT)
# 背板：三段大板 + 穿带横档
for i in range(3):
    ya = YB + 0.06 + i * (YE - YB - 0.12) / 3
    yb = ya + (YE - YB - 0.12) / 3 - 0.006
    world_box(XB, XB+0.022, ya, yb, ZB, ZT)
for zz in (ZB+0.45, ZB+1.05, ZB+1.70, ZB+2.25):
    world_box(XB+0.022, XB+0.040, YB+0.06, YE-0.06, zz, zz+0.045)
# 搁板四道 + 底层板顶 + 顶板底：板面 + 前缘冰盘沿线脚
for r in range(1, 5):
    zs_top = ZB + r * (RH + 0.035)
    world_box(XB+0.04, XF-0.004, YB+0.055, YE-0.055, zs_top-0.035, zs_top)
    world_box(XF-0.018, XF+0.006, YB+0.06, YE-0.06, zs_top-0.041, zs_top+0.004)
world_box(XB+0.04, XF-0.004, YB+0.055, YE-0.055, ZB-0.0, ZB)  # 底板
# 每层中柱两侧的立梃小云牙（装饰角牙）
for r in range(5):
    zfl = ZB + r * (RH + 0.035)
    for yy in (26.493, 27.303, 27.393, 28.237, 28.327, 29.137):
        for diry in (-1, 1):
            if (yy < 27.0 and diry < 0) or (yy > 28.6 and diry > 0): continue
            ya = yy if diry > 0 else yy - 0.075
            world_box(XF-0.045, XF-0.012, ya, ya+0.075, zfl + 0.0, zfl + 0.045)
            world_box(XF-0.045, XF-0.012, (ya if diry > 0 else ya+0.05), (ya if diry > 0 else ya+0.05)+0.025, zfl + 0.045, zfl + 0.10)

# ---------------- 二、陈设构件 ----------------
def book(M, lx, ly, lz, bookmark=False):
    # 线装书（局部 x=书口/书脊方向，y=书长，z=书厚/叠放厚度）；由 M 摆放为平叠或竖插
    wbox(M, (0, 0, -lz/2 + 0.003), (lx+0.008, ly+0.010, 0.006))          # 下封皮
    wbox(M, (0, 0,  lz/2 - 0.003), (lx+0.008, ly+0.010, 0.006))          # 上封皮
    wbox(M, (-0.002, 0, 0), (lx-0.010, ly-0.008, lz-0.012))              # 书页芯
    wbox(M, ( lx/2 - 0.001, 0, 0), (0.007, ly+0.010, lz+0.001))          # 书脊包边（线装订口）
    for k in range(4):                                                    # 四眼订线凸点
        yv = (-0.5 + k/3.0) * (ly - 0.05)
        wbox(M, (lx/2 + 0.004, yv, 0), (0.005, 0.013, lz+0.004))
    if bookmark:                                                          # 题签
        wbox(M, (lx/2 - 0.065, 0.02, lz/2 + 0.003), (0.014, 0.070, 0.002))

def stack(cx, cy, zfl, n, wlen, dep, tbase, bookmark=False):
    z = zfl
    for i in range(n):
        t = tbase * R.uniform(0.86, 1.16)
        ang = math.radians(R.uniform(-5, 5))
        offy = R.uniform(-0.012, 0.012); offx = R.uniform(-0.010, 0.010)
        M = Matrix.Translation((cx + offx, cy + offy, z + t/2)) @ Matrix.Rotation(ang, 4, 'Z')
        book(M, dep, wlen * R.uniform(0.94, 1.04), t, bookmark=(bookmark and i == n-1))
        z += t

def stand_row(cx, ystart, zfl, count, hbase, dep, direction=1):
    y = ystart
    for i in range(count):
        t = R.uniform(0.026, 0.044)
        h = hbase * R.uniform(0.90, 1.10)
        jx = R.uniform(-0.012, 0.012)
        M = Matrix.Translation((cx + jx, y + t/2, zfl + h/2)) @ Matrix.Rotation(math.radians(-90), 4, 'X')
        book(M, dep, h, t, bookmark=False)
        y += t + 0.003

def scroll(cx, cy, z, r, L, axis_x=True):
    # 卷轴：外裹绫面圆柱 + 轴杆 + 两端轴头（轴沿 x 深度，端面朝外可见）
    M = Matrix.Translation((cx, cy, z)) @ Matrix.Rotation(math.pi/2, 4, 'Y')
    lathe([(0, -L/2), (r*0.9, -L/2), (r, -L/2+0.012), (r, L/2-0.012), (r*0.9, L/2), (0, L/2)], 14, M)
    # 轴头（两端）：小圆盘 + 宝珠
    for sgn in (-1, 1):
        Mt = Matrix.Translation((cx + sgn*(L/2+0.035), cy, z)) @ Matrix.Rotation(math.pi/2, 4, 'Y')
        lathe([(0, -0.045), (r*0.42, -0.045), (r*0.42, 0.012), (r*0.62, 0.018), (r*0.62, 0.032), (r*0.45, 0.042), (0, 0.046)], 12, Mt)

def scroll_pile(cx, cy, zfl, n_bot, n_top, r=0.032, L=0.30):
    for k in range(n_bot):
        y = cy - (n_bot-1)*r*1.02/2 + k*r*1.02
        scroll(cx + R.uniform(-0.01, 0.01), y, zfl + r, r * R.uniform(0.94, 1.06), L)
    for k in range(n_top):
        y = cy - (n_top-1)*r*0.92/2 + k*r*0.92
        scroll(cx + R.uniform(-0.008, 0.008), y, zfl + r*(2.55), r * R.uniform(0.92, 1.02), L)

def vase(cx, cy, zfl, scale=1.0, kind='meiping'):
    if kind == 'meiping':
        prof = [(0,0),(0.055,0),(0.062,0.018),(0.088,0.055),(0.105,0.14),(0.103,0.225),(0.078,0.30),(0.042,0.345),(0.033,0.365),(0.042,0.392),(0.047,0.412),(0.038,0.42),(0.027,0.414),(0.024,0.40),(0,0.40)]
    else:  # 小将军罐
        prof = [(0,0),(0.052,0),(0.058,0.015),(0.088,0.06),(0.098,0.11),(0.086,0.16),(0.062,0.185),(0.058,0.195),(0.068,0.205),(0.046,0.212),(0.020,0.216),(0.018,0.226),(0.026,0.236),(0,0.243)]
    M = Matrix.Translation((cx, cy, zfl)) @ Matrix.Diagonal((scale, scale, scale, 1))
    lathe(prof, 16, M)
    if kind != 'meiping':  # 罐盖小纽
        lathe([(0,0.236),(0.018,0.236),(0.020,0.245),(0.012,0.260),(0,0.265)], 12, M)

def censer(cx, cy, zfl):
    M = Matrix.Translation((cx, cy, zfl))
    lathe([(0,0.035),(0.045,0.032),(0.058,0.045),(0.096,0.078),(0.108,0.118),(0.114,0.130),(0.108,0.138),(0.096,0.136),(0.088,0.115),(0.048,0.068),(0,0.068)], 16, M)
    for k in range(3):
        a = math.radians(90 + k*120)
        Ml = M @ Matrix.Translation((0.078*math.cos(a), 0.078*math.sin(a), 0.020)) @ Matrix.Rotation(math.radians(8), 4, 'Z')
        lathe([(0,-0.02),(0.016,-0.018),(0.020,0.0),(0.015,0.025),(0,0.03)], 8, Ml)
    for sgn in (-1, 1):  # 双耳（几字形，三条块拼出拱耳）
        y = sgn * 0.106
        wbox(Matrix.Translation((cx, cy, zfl)), (-0.045, y, 0.148), (0.016, 0.020, 0.036))
        wbox(Matrix.Translation((cx, cy, zfl)), ( 0.045, y, 0.148), (0.016, 0.020, 0.036))
        wbox(Matrix.Translation((cx, cy, zfl)), ( 0.0, y, 0.168), (0.106, 0.020, 0.018))

def brushpot(cx, cy, zfl):
    M = Matrix.Translation((cx, cy, zfl))
    lathe([(0,0),(0.048,0),(0.052,0.008),(0.056,0.14),(0.058,0.155),(0.052,0.155),(0.050,0.14),(0.045,0.018),(0,0.018)], 16, M)
    for (dx, dy, tilt, L) in ((0.012, 0.01, 10, 0.27), (-0.018, 0.006, -8, 0.24), (0.004, -0.018, 5, 0.30)):
        # 笔杆沿斜向：先平移到筒口，再绕 y 轴倾斜
        B = Matrix.Translation((cx + dx, cy + dy, zfl + 0.10)) @ Matrix.Rotation(math.radians(tilt), 4, 'Y') @ Matrix.Translation((0, 0, L/2 - 0.06))
        lathe([(0,-L/2),(0.0075,-L/2),(0.0075,L/2-0.045),(0.011,L/2-0.045),(0.007,L/2-0.012),(0.002,L/2+0.012),(0,L/2+0.014)], 8, B)

# ---------------- 三、分格陈设（三开间 × 五层） ----------------
BAY = (26.8817, 27.80, 28.7183)
CX = -53.60
def zf(r): return ZB + r * (RH + 0.035) + (0.0 if r == 0 else 0.0)

# 第 0 层（底层，最厚）
r = 0; z = zf(r)
stand_row(CX, 26.49, z, 8, 0.32, 0.215)               # b0 左：竖插线装书一函
stack(CX, 27.13, z, 4, 0.30, 0.225, 0.042, bookmark=True)
stack(CX, 27.58, z, 5, 0.31, 0.235, 0.043)             # b1：三摞横叠
stack(CX, 27.85, z, 4, 0.29, 0.225, 0.041)
stack(CX, 28.07, z, 3, 0.24, 0.215, 0.040, bookmark=True)
censer(CX, 28.53, z)                                   # b2：三足炉 + 一摞书
stack(CX, 28.86, z, 4, 0.28, 0.225, 0.042)

# 第 1 层
r = 1; z = zf(r)
vase(CX, 26.655, z, 1.0, 'meiping')
stack(CX, 26.98, z, 3, 0.27, 0.215, 0.040)
stand_row(CX, 27.155, z, 4, 0.335, 0.21)
scroll_pile(CX, 27.575, z, 3, 2, 0.031, 0.30)          # b1：卷轴堆 + 立书 + 小摞
stand_row(CX, 27.86, z, 5, 0.325, 0.21)
stack(CX, 28.13, z, 3, 0.24, 0.21, 0.040)
stack(CX, 28.59, z, 5, 0.29, 0.225, 0.041, bookmark=True)  # b2
vase(CX, 28.90, z, 0.92, 'jar')

# 第 2 层
r = 2; z = zf(r)
stack(CX, 26.655, z, 6, 0.29, 0.23, 0.042)
stack(CX, 26.975, z, 4, 0.27, 0.22, 0.040, bookmark=True)
vase(CX, 27.21, z, 0.96, 'meiping')
stack(CX, 27.55, z, 4, 0.28, 0.22, 0.041)              # b1：三摞错落
stack(CX, 27.82, z, 5, 0.31, 0.235, 0.042)
stack(CX, 28.10, z, 3, 0.23, 0.21, 0.040, bookmark=True)
stack(CX, 28.55, z, 6, 0.30, 0.235, 0.041)             # b2：大摞 + 小卷轴
scroll_pile(CX, 28.88, z, 3, 0, 0.030, 0.29)

# 第 3 层
r = 3; z = zf(r)
scroll_pile(CX, 26.63, z, 3, 2, 0.031, 0.295)          # b0
stand_row(CX, 26.855, z, 6, 0.315, 0.21)
stack(CX, 27.19, z, 3, 0.21, 0.205, 0.039)
censer(CX, 27.53, z)                                   # b1：三足炉 + 二摞
stack(CX, 27.81, z, 4, 0.27, 0.22, 0.041)
stack(CX, 28.095, z, 3, 0.23, 0.21, 0.040, bookmark=True)
vase(CX, 28.52, z, 0.95, 'meiping')                    # b2
stack(CX, 28.83, z, 3, 0.24, 0.215, 0.040)

# 第 4 层（顶层：文房清供）
r = 4; z = zf(r)
brushpot(CX, 26.595, z)                                 # b0：笔筒 + 书 + 卷轴
stack(CX, 26.865, z, 3, 0.25, 0.21, 0.040, bookmark=True)
scroll_pile(CX, 27.15, z, 2, 1, 0.029, 0.28)
vase(CX, 27.52, z, 0.97, 'meiping')                     # b1
stack(CX, 27.83, z, 4, 0.27, 0.22, 0.041, bookmark=True)
vase(CX, 28.11, z, 0.86, 'jar')
stack(CX, 28.545, z, 4, 0.26, 0.215, 0.040)             # b2
stack(CX, 28.845, z, 3, 0.23, 0.21, 0.040, bookmark=True)

bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.to_mesh(me); bm.free(); me.update()
o['wm_v74'] = 'bookshelf'
ws = [mw @ v.co for v in me.vertices]
print('V74 verts', len(me.vertices), 'bbox x%.2f..%.2f y%.2f..%.2f z%.2f..%.2f' % (min(p.x for p in ws), max(p.x for p in ws), min(p.y for p in ws), max(p.y for p in ws), min(p.z for p in ws), max(p.z for p in ws)))
bpy.ops.wm.save_mainfile(); print('V74_SAVED')
