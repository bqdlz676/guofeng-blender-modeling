import bpy, bmesh, math
from mathutils import Vector, Matrix
V = Vector
o = bpy.data.objects['LC_ChanScreenPlum']
me = o.data
me.clear_geometry()  # 整件重做：清掉旧简模（1766v），不再依赖备份加载（防 4GB 机器 OOM）
mw = o.matrix_world; mwi = mw.inverted()
bm = bmesh.new()
SEG16 = 16

# ---------- 基础构件 ----------
def lathe(prof, seg, M=None, cx=0.0, cy=0.0):
    # 旋转体：prof=[(r,z)]，r=0 处放极点；M 为局部朝向矩阵
    M = M or Matrix.Identity(4)
    rings = []
    for r, z in prof:
        if r <= 1e-6:
            rings.append([bm.verts.new(mwi @ (M @ V((0,0,z)) + V((cx,cy,0))))])
        else:
            ring = []
            for k in range(seg):
                a = 2*math.pi*k/seg
                ring.append(bm.verts.new(mwi @ (M @ V((r*math.cos(a), r*math.sin(a), z)) + V((cx,cy,0)))))
            rings.append(ring)
    for i in range(len(rings)-1):
        A, B = rings[i], rings[i+1]
        if len(A) == 1 and len(B) > 1:
            for k in range(seg): bm.faces.new((A[0], B[k], B[(k+1)%seg]))
        elif len(B) == 1 and len(A) > 1:
            for k in range(seg): bm.faces.new((A[k], A[(k+1)%seg], B[0]))
        else:
            for k in range(seg): bm.faces.new((A[k], A[(k+1)%seg], B[(k+1)%seg], B[k]))

def box(c, sx, sy, sz, M=None):
    # 世界轴对齐盒；M 提供绕 z 旋转/平移（局部 x,y,z 中心）
    M = M or Matrix.Identity(4)
    vs = []
    for dz in (-sz/2, sz/2):
        for dy in (-sy/2, sy/2):
            for dx in (-sx/2, sx/2):
                vs.append(bm.verts.new(mwi @ (M @ V((c[0]+dx, c[1]+dy, c[2]+dz)))))
    for f in ((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)):
        bm.faces.new([vs[i] for i in f])

def bez(pts, t):
    q = [V(p) for p in pts]
    while len(q) > 1: q = [q[i].lerp(q[i+1], t) for i in range(len(q)-1)]
    return q[0]

def tube(samples, radii, seg=5, sx=0.0, sy=0.0):
    # 折线变径管（世界坐标，sx/sy 为整体偏移），端头加锥帽/底帽
    rings = []
    for i, (p0, r) in enumerate(zip(samples, radii)):
        p = V((p0.x+sx, p0.y+sy, p0.z))
        if i == 0: tan = V((samples[1].x-p0.x, samples[1].y-p0.y, samples[1].z-p0.z))
        elif i == len(samples)-1: tan = V((p0.x-samples[-2].x, p0.y-samples[-2].y, p0.z-samples[-2].z))
        else: tan = V((samples[i+1].x-samples[i-1].x, samples[i+1].y-samples[i-1].y, samples[i+1].z-samples[i-1].z))
        tan.normalize()
        ref = V((0,0,1)) if abs(tan.z) < 0.9 else V((1,0,0))
        u = tan.cross(ref).normalized(); w = tan.cross(u).normalized()
        ring = [bm.verts.new(mwi @ (p + u*math.cos(2*math.pi*k/seg)*r + w*math.sin(2*math.pi*k/seg)*r)) for k in range(seg)]
        rings.append(ring)
    for i in range(len(rings)-1):
        for k in range(seg):
            bm.faces.new((rings[i][k], rings[i][(k+1)%seg], rings[i+1][(k+1)%seg], rings[i+1][k]))
    p_end = V(samples[-1]); p_prev = V(samples[-2])
    d = V((p_end.x-p_prev.x, p_end.y-p_prev.y, p_end.z-p_prev.z)).normalized()
    tip = bm.verts.new(mwi @ (V((p_end.x+sx, p_end.y+sy, p_end.z)) + d*radii[-1]*2.0))
    bot = bm.verts.new(mwi @ (V((samples[0].x+sx, samples[0].y+sy, samples[0].z))))
    for k in range(seg):
        bm.faces.new((rings[-1][k], rings[-1][(k+1)%seg], tip))
        bm.faces.new((rings[0][(k+1)%seg], rings[0][k], bot))

def blossom(c, nrm, sc=1.0):
    # 五瓣梅花：5 片扁椭球花瓣环绕 + 花心；法向 nrm 为正面朝向
    n = V(nrm).normalized(); R = n.to_track_quat('Z','Y').to_matrix().to_4x4()
    for k in range(5):
        M = Matrix.Translation(c) @ R @ Matrix.Rotation(2*math.pi*k/5, 4, 'Z') @ Matrix.Translation((0.021*sc, 0, 0.004*sc)) @ Matrix.Diagonal((0.020*sc, 0.0135*sc, 0.005*sc, 1))
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0, matrix=mwi @ M)
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0, matrix=mwi @ (Matrix.Translation(c) @ Matrix.Diagonal((0.0105*sc,0.0105*sc,0.008*sc,1))))

def bud(c, nrm, sc=1.0):
    n = V(nrm).normalized(); R = n.to_track_quat('Z','Y').to_matrix().to_4x4()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0, matrix=mwi @ (Matrix.Translation(c) @ R @ Matrix.Diagonal((0.011*sc,0.012*sc,0.019*sc,1))))

# ---------- A. 三扇雕梅折屏（原位 x14.83..16.53 y47.15..47.43 z6.71..9.10） ----------
W = 0.618; H = 2.05; T = 0.05; TH = math.radians(29.0)
BX = 15.68; BY = 47.16; BZ = 6.71
# 三扇的局部基：中心扇沿 +x；左扇向 +y 折 29°；右扇同理对称
leafM = []
leafM.append(Matrix.Translation((BX - W/2, BY + W*math.sin(TH), 0)) @ Matrix.Rotation(-TH, 4, 'Z'))  # 左扇：从铰链向 −x 延伸，用局部 -u？用 u∈[0,W] 从右端往左放
# 用统一定义：leafM 的局部 u 轴方向 = 该扇从其一端到另一端；左扇方向 (−cosθ, +sinθ)，起点 = 左外端
dL = V((-math.cos(TH), math.sin(TH), 0))
originL = V((BX - W/2 - W*math.cos(TH), BY + W*math.sin(TH), BZ))
angL = math.atan2(dL.y, dL.x)
ML = Matrix.Translation((originL.x, originL.y, BZ)) @ Matrix.Rotation(angL, 4, 'Z')
MC = Matrix.Translation((BX - W/2, BY, BZ))
MR = Matrix.Translation((BX + W/2, BY, BZ)) @ Matrix.Rotation(-TH, 4, 'Z')
for li, LM in enumerate((ML, MC, MR)):
    # 每扇：边框（边梃 0.05×T×H，抹头 4 道）、凹心屏心、上下绦环板开光、亮框云牙、前脸折枝梅浮雕
    for sx in (0.027, W-0.027):
        box((sx, 0, H/2), 0.054, T, H, LM)
    for sz, hh in ((0.04, 0.08), (0.37, 0.05), (H-0.22, 0.05), (H-0.025, 0.05)):
        box((W/2, 0, sz), W-0.108, T*0.96, hh, LM)
    # 屏心板：略退进（正反两面都做，厚 0.018）
    box((W/2, 0, 0.395 + (H-0.22-0.395)/2), W-0.108, 0.018, H-0.22-0.395, LM)
    # 上下开光绦环板略凸起边框（山字/回纹感）：四面细条围出开光
    for zc, hgt in ((0.205, 0.27), (H-0.345+0.12, 0.11)):
        wz = W - 0.30
        box((W/2, 0, zc+hgt/2-0.012), wz, 0.022, 0.024, LM)
        box((W/2, 0, zc-hgt/2+0.012), wz, 0.022, 0.024, LM)
        box((W/2-wz/2+0.012, 0, zc), 0.024, 0.022, hgt, LM)
        box((W/2+wz/2-0.012, 0, zc), 0.024, 0.022, hgt, LM)
    # 亮框云牙：屏心四角小云头（前后两面）
    for fy in (-1, 1):
        for cx in (0.11, W-0.11):
            for cz in (0.46, H-0.28):
                box((cx, fy*(T/2+0.010), cz), 0.10, 0.016, 0.055, LM)
                box((cx, fy*(T/2+0.010), cz), 0.055, 0.016, 0.10, LM)
    # 前脸折枝梅浮雕（−y 为正面）：S 形枝干 + 3 朵浮雕梅花
    L3 = LM.to_3x3()  # 屏叶局部→世界旋转；浮雕必须随扇面一起折转，不能留在原点局部系（v73 二次修正）
    def rp(u, z): return LM @ V((u, -(T/2 - 0.004), z))
    if li == 1:
        ctrl = [rp(W*0.18, 0.62), rp(W*0.34, 0.98), rp(W*0.62, 1.22), rp(W*0.48, 1.56), rp(W*0.74, 1.76)]
    else:
        ctrl = [rp(W*0.20, 1.68), rp(W*0.42, 1.35), rp(W*0.30, 1.08), rp(W*0.55, 0.86), rp(W*0.74, 0.66)]
    pts = [bez(ctrl, t/10.0) for t in range(11)]
    tube(pts, [0.012 - 0.006*i/10 for i in range(11)], 5)
    # 侧枝
    for t0, off in ((0.45, V((0.10, 0, 0.06))), (0.68, V((-0.11, 0, 0.05)))):
        base = bez(ctrl, t0)
        offw = L3 @ off
        side = [base, base + offw*0.5 + V((0,0,0.02)), base + offw]
        tube([bez(side, t/4.0) for t in range(5)], [0.008, 0.006, 0.005, 0.004, 0.003], 5)
    # 浮雕梅花（花面朝 −y）
    fpos = [(bez(ctrl, 0.10)+V((0.02,0,0))), bez(ctrl, 0.40)+V((-0.02,0,0.03)), bez(ctrl, 0.66)+V((0.03,0,0)), bez(ctrl, 0.92)+V((0.0,0,0.02))]
    FN = (L3 @ V((0, -1, 0))).normalized()
    for fp in fpos:
        fw = fp + FN * 0.012  # fp 已经过 rp() 含 LM 变换，勿再乘 LM（v73 最终修正：此前双旋导致花飘到 (-21,13)）
        blossom(fw, FN, 0.62)
    # 底部抱鼓墩（左右各一）与站牙
    for sx in (0.065, W-0.065):
        MD = LM @ Matrix.Translation((sx, 0, 0.07)) @ Matrix.Rotation(math.pi/2, 4, 'X')
        lathe([(0,-0.036),(0.062,-0.036),(0.082,-0.026),(0.088,0),(0.082,0.026),(0.062,0.036),(0,0.036)], 16, MD)
        box((sx, 0, 0.20), 0.03, 0.05, 0.22, LM)  # 站牙
        box((sx, 0, 0.34), 0.05, 0.056, 0.08, LM)
# 合页轴（三个扇轴：左外、两铰链、右外）
for hx, hy in ((BX-W/2, BY), (BX+W/2, BY), (BX-W/2-W*math.cos(TH), BY+W*math.sin(TH)), (BX+W/2+W*math.cos(TH), BY+W*math.sin(TH))):
    lathe([(0,BZ+0.28),(0.022,BZ+0.28),(0.024,BZ+0.30),(0.024,BZ+H-0.28),(0.022,BZ+H-0.26),(0,BZ+H-0.26)], 10, None, hx, hy)  # 铰链轴必须加落地标高 BZ，否则被 potlift 误抬（v73 终修）
# 屏帽：中扇上方如意云头（三卷云 + 宝珠），位于中心扇 LM 局部系
for (u, z, r, th) in ((W/2, H+0.13, 0.165, 0.036), (W/2-0.175, H+0.055, 0.105, 0.032), (W/2+0.175, H+0.055, 0.105, 0.032), (W/2-0.075, H+0.235, 0.085, 0.030), (W/2+0.075, H+0.235, 0.085, 0.030)):
    M = MC @ Matrix.Translation((u, 0, z)) @ Matrix.Rotation(math.pi/2, 4, 'X')
    lathe([(0,-th),(r*0.82,-th),(r,-th*0.5),(r,th*0.5),(r*0.82,th),(0,th)], 20, M)
for k in range(6):
    a = 2*math.pi*k/6
    MU = MC @ Matrix.Translation((W/2+0.07*math.cos(a), 0, H+0.13+0.07*math.sin(a))) @ Matrix.Rotation(math.pi/2, 4, 'X')
    lathe([(0,-0.041),(0.014,-0.041),(0.016,0),(0.014,0.041),(0,0.041)], 10, MU)
M = MC @ Matrix.Translation((W/2, 0, H+0.345)) @ Matrix.Rotation(math.pi/2, 4, 'X')
lathe([(0,-0.045),(0.026,-0.04),(0.040,-0.012),(0.040,0.012),(0.026,0.04),(0,0.045)], 14, M)

# ---------- B. 两盆古梅桩盆景（原位中心 (14.86,46.60) 与 (19.68,44.05)，落地 z6.65） ----------
def plum_bonsai(px, py, zf, rot_deg, sc=1.0):
    # 花盆：鼓腹折沿圈足，18 边旋转体，内腔填土
    R = Matrix.Rotation(math.radians(rot_deg), 4, 'Z')
    prof = [(0,0),(0.125,0),(0.138,0.035),(0.165,0.06),(0.19,0.17),(0.198,0.27),(0.186,0.35),(0.205,0.40),(0.214,0.432),(0.196,0.44),(0.178,0.428),(0.176,0.39),(0,0.39)]
    lathe(prof, 18, None, px, py)
    # 弦纹两道（腹部凸环）
    for zz, rr in ((0.20, 0.196), (0.30, 0.200)):
        M = Matrix.Translation((px, py, zf+zz))
        lathe([(0,-0.009),(rr*0.985,-0.009),(rr+0.008,0),(rr*0.985,0.009),(0,0.009)], 18, M)
    # 把花盆移到落地高度：上面 lathe 以局部 z 从 0 起，需要整体抬 zf —— 通过再平移所有本函数新顶点实现（记录起点）
    soil_z = zf + 0.405
    def W2(v):  # 树体系：以盆心土面为原点，绕 z 旋转 rot，缩放 sc
        p = R @ (V(v) * sc)
        return V((px + p.x, py + p.y, soil_z + p.z))
    # 提根与主干（苍劲 S 弯）
    tr = [W2(p) for p in [(0,0,-0.03),(0.025,0.015,0.12),(-0.055,0.035,0.26),(0.02,-0.02,0.44),(-0.06,0.04,0.64),(0.04,0.01,0.82),(0.11,0.03,0.98)]]
    tr_c = [bez(tr, t/13.0) for t in range(14)]
    tube(tr_c, [0.050 - 0.030*i/13 for i in range(14)], 6)
    # 三条露根
    for a in (0.4, 2.5, 4.6):
        b = W2((0,0,0.02)); dv = R @ (V((math.cos(a), math.sin(a), 0)) * 0.15 * sc)
        tube([b, b + dv*0.5 + V((0,0,-0.025)), b + dv + V((0,0,-0.035))], [0.030, 0.022, 0.010], 5)
    def node(i): return tr_c[i]
    # 四条主枝（从主干节上斜出，再收梢）
    # 由于 W2 含旋转平移，直接用绝对点构造各枝控制点（单位：米）：
    def branch(ctrl, r0, r1, nseg=9):
        seg = [V(p) for p in ctrl]  # v73 修正：ctrl 已是世界绝对坐标，不可再过 W2 绕原点旋转
        pts = [bez(seg, t/nseg) for t in range(nseg+1)]
        tube(pts, [r0 + (r1-r0)*i/nseg for i in range(nseg+1)], 5)
        return pts
    # 主枝方位（相对盆心，x/y 为世界偏移）：左低、右高、后探、顶梢
    P = lambda x, y, z: (px + x*sc, py + y*sc, soil_z + z*sc)
    b1 = branch([P(-0.04,0.02,0.30), P(-0.16,0.00,0.40), P(-0.28,0.02,0.44), P(-0.40,0.08,0.55)], 0.026, 0.008)
    b2 = branch([P(0.00,-0.01,0.46), P(0.12,0.06,0.58), P(0.28,0.07,0.64), P(0.38,0.00,0.78)], 0.024, 0.007)
    b3 = branch([P(-0.05,0.04,0.66), P(-0.15,-0.06,0.78), P(-0.25,-0.12,0.86), P(-0.35,-0.18,0.99)], 0.020, 0.006)
    b4 = branch([P(0.05,0.01,0.86), P(0.15,0.08,0.95), P(0.26,0.04,1.00), P(0.34,-0.04,1.08)], 0.018, 0.005)
    # 副梢（从主枝中段分叉）
    t1 = branch([b1[4], b1[4]+V((-0.05,-0.07,0.07))*sc, b1[4]+V((-0.12,-0.12,0.12))*sc], 0.010, 0.004, 5)
    t2 = branch([b2[5], b2[5]+V((0.02,0.02,0.13))*sc, b2[5]+V((0.00,-0.03,0.24))*sc], 0.010, 0.004, 5)
    t3 = branch([b3[4], b3[4]+V((0.09,0.03,0.08))*sc, b3[4]+V((0.17,0.00,0.17))*sc], 0.009, 0.003, 5)
    t4 = branch([b4[5], b4[5]+V((-0.03,0.06,0.12))*sc, b4[5]+V((-0.09,0.10,0.20))*sc], 0.008, 0.003, 5)
    t5 = branch([b1[7], b1[7]+V((0.04,-0.05,0.12))*sc, b1[7]+V((0.04,-0.09,0.23))*sc], 0.008, 0.003, 5)
    # 花与苞：着生于主枝梢头/节、副梢梢头/节，花面朝上略向镜头（−y）
    def cl(v): return V((v.x, v.y, v.z))
    fl = [
        (b1[-1]+V((0,0,0.012)), V((-0.5,-0.5,0.7))), (b1[6]+V((-0.02,-0.02,0.02)), V((-0.7,-0.5,0.5))),
        (b2[-1]+V((0,0,0.012)), V((0.5,-0.5,0.7))), (b2[6]+V((0.02,-0.03,0.02)), V((0.7,-0.5,0.5))),
        (b3[-1]+V((0,0,0.012)), V((-0.5,0.3,0.8))), (b3[5]+V((-0.03,-0.02,0.02)), V((-0.6,-0.6,0.5))),
        (b4[-1]+V((0,0,0.012)), V((0.5,0.3,0.8))), (b4[5]+V((0.02,0.02,0.02)), V((0.4,-0.7,0.6))),
        (tr_c[11]+V((0.05,-0.03,0.0)), V((0.3,-0.8,0.5))),
        (t1[-1]+V((0,0,0.008)), V((-0.3,-0.7,0.6))), (t1[2]+V((-0.02,-0.03,0.01)), V((-0.6,-0.7,0.4))),
        (t2[-1]+V((0,0,0.008)), V((0.2,-0.7,0.7))), (t2[2]+V((0.01,0.02,0.01)), V((0.5,0.5,0.7))),
        (t3[-1]+V((0,0,0.008)), V((-0.6,0.2,0.7))), (t3[2]+V((0.03,0.01,0.01)), V((-0.4,-0.7,0.6))),
        (t4[-1]+V((0,0,0.008)), V((0.2,0.4,0.8))), (t4[2]+V((-0.02,0.03,0.01)), V((-0.1,-0.8,0.6))),
        (t5[-1]+V((0,0,0.008)), V((0.4,-0.5,0.7))), (t5[2]+V((0.01,-0.03,0.01)), V((0.5,-0.8,0.4))),
        (b1[3]+V((0.01,-0.04,0.0)), V((0.2,-0.8,0.5))), (b2[3]+V((-0.02,0.04,0.0)), V((-0.2,-0.7,0.6))),
    ]
    for i, (p, nm) in enumerate(fl):
        blossom(p, nm, 1.0 if i % 3 else 1.15)
    buds_pos = [(b1[2]+V((-0.03,0.03,0.04)), V((-0.5,-0.6,0.6))), (b2[4]+V((0.03,0.04,0.05)), V((0.5,0.5,0.6))),
                (b3[3]+V((-0.04,-0.04,0.04)), V((-0.5,-0.4,0.7))), (b4[3]+V((0.03,0.04,0.04)), V((0.5,0.4,0.7))),
                (t1[4]+V((-0.03,-0.04,0.03)), V((-0.4,-0.7,0.6))), (t2[4]+V((0.02,-0.02,0.05)), V((0.2,-0.7,0.7))),
                (t3[3]+V((0.04,0.01,0.04)), V((0.1,-0.6,0.8))), (t4[3]+V((-0.02,0.04,0.04)), V((0.0,0.4,0.9))),
                (tr_c[9]+V((-0.05,0.04,0.02)), V((-0.5,0.4,0.7))), (tr_c[6]+V((0.06,-0.03,0.0)), V((0.6,-0.6,0.5)))]
    for p, nm in buds_pos:
        bud(p, nm, 1.0)
plum_bonsai(14.86, 46.60, 6.65, 20, 1.00)
plum_bonsai(19.68, 44.05, 6.65, 145, 0.94)

# 花盆是绕 (px,py,0) 局部建后整体应当抬 zf：统一把 z<zf+0.001 的花盆顶点抬到 zf —— 改在 lathe 外不现实，这里直接后处理：
# 记录：lathe 的盆体/弦纹建在 z=0 起，需整体上移 6.65；判断依据为“盆体轮廓顶点 z 落在 0..0.45 且不属于树（树 z≥6.62）”
cnt = 0
for v in bm.verts:
    w = mw @ v.co
    if w.z < 1.0:
        w.z += 6.65; v.co = mwi @ w; cnt += 1

bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.to_mesh(me); bm.free(); me.update()
o['wm_v73'] = 'screen_plum'
ws = [mw @ v.co for v in me.vertices]
print('V73 verts', len(me.vertices), 'potlift', cnt, 'bbox x%.2f..%.2f y%.2f..%.2f z%.2f..%.2f' % (min(p.x for p in ws), max(p.x for p in ws), min(p.y for p in ws), max(p.y for p in ws), min(p.z for p in ws), max(p.z for p in ws)))
bpy.ops.wm.save_mainfile(); print('V73_SAVED')
