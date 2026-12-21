# -*- coding: utf-8 -*-
# v55：斗拱盒体占位 → 真斗拱模板（斗欹/卷杀拱/昂嘴/耍头/升齐全），并给缺层建筑补斗拱。
# 为什么：v54 实测——水榭 50 与 8 座厅堂的 _Brackets 只是 5 盒/柱（160–640 顶点），3 座四角亭各 4 盒×5，
#   5 座厢房 + 2 座厢房(.001) + 门屋/大门 完全无斗拱；仰视檐下是空腔叠小方块。
# 方法：按建筑等级做 5 套模板（全在 canonical 局部坐标里参数化生成，bmesh 一次成网）：
#   tang  = 殿堂级十字重拱两跳（坐斗+四耳+瓜拱+翘+升+万拱+昂+升+耍头），总高 0.62m（斗口≈0.10）
#   xie   = 榭轩级单跳（坐斗+瓜拱+翘+升+耍头+承檐枋）
#   jiao  = 角科（两根沿墙瓜拱+对角翘/昂/耍头，给四角亭与大厅转角）
#   xfang = 厢房级一斗三升（坐斗+瓜拱+三升+替木）
# 定位：有占位 _Brackets 的建筑直接复用它每柱盒群中心（不依赖柱网拟合）；没有的用 _Columns 顶点聚柱心 + 凸包取外圈。
#   z 底 = _Beams 顶；z 顶 = 从底向上对 _Roof 做 BVH 射线取檐底最小净高；统一按 k=H/模板高 缩放（限幅 0.80–1.15）。
#   每两条外圈柱之间按间距插平身科（n=max(1, round(w/1.35)-1)），转角柱用角科。
# 适用条件：只处理下列白名单建筑；凸包折角<25° 视为直边；净高 H<0.28 的建筑跳过并打印原因（不硬塞避免穿模）。
import bpy, bmesh, math
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

CLAY = bpy.data.materials.get('ClayGrey')

TANG = ['厅堂_jiangnan_41','厅堂_jiangnan_42','厅堂_jiangnan_45','厅堂_jiangnan_621','厅堂_jiangnan_641','厅堂_jiangnan_651','厅堂_jiangnan_671','厅堂_jiangnan_681']
TING = ['亭·四角_jiangnan_43','亭·四角_jiangnan_44','亭·四角_jiangnan_49','亭·四角_jiangnan_631']
XIE  = ['水榭_jiangnan_50']
XF   = ['民居·厢房_jiangnan_622','民居·厢房_jiangnan_652','民居·厢房_jiangnan_661','民居·厢房_jiangnan_691','民居·厢房_jiangnan_681','民居·厢房_jiangnan_682','民居·厢房_jiangnan_81']
MEN  = ['门屋/大门_ming_71']

def find_sub(bname, suf):
    for cand in ('%s_%s' % (bname, suf), '%s_%s.001' % (bname, suf)):
        o = bpy.data.objects.get(cand)
        if o is not None: return o
    return None

# ---------------- 模板零件（canonical 米制坐标，原点=柱心，z=0 在斗底；+X 沿檐，+Y 朝内） ----------------
def loft(V, bm, ringA, ringB):
    A = [V(*p) for p in ringA]; B = [V(*p) for p in ringB]; n = len(A)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([A[i], A[j], B[j], B[i]])
    bm.faces.new(A[::-1]); bm.faces.new(B)

def box(V, bm, x0, x1, y0, y1, z0, z1):
    loft(V, bm, [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0)], [(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)])

def frustum(V, bm, wb, wt, hb, ht, z0, z1, cx=0.0, cy=0.0):
    # 方斗/升：下小上大的方台（斗欹）
    loft(V, bm, [(cx-wb/2,cy-wb/2,z0),(cx+wb/2,cy-wb/2,z0),(cx+wb/2,cy+wb/2,z0),(cx-wb/2,cy+wb/2,z0)],
                [(cx-wt/2,cy-wt/2,z1),(cx+wt/2,cy-wt/2,z1),(cx+wt/2,cy+wt/2,z1),(cx-wt/2,cy+wt/2,z1)])

def dou_block(V, bm, cx, cy, z0, wb, wt, h_frus, h_blk, h_ears=0.0):
    # 坐斗/升：斗欹方台 + 斗平方块（+可选四角斗耳，只给坐斗用）
    frustum(V, bm, wb, wt, wb, wt, z0, z0 + h_frus, cx, cy)
    box(V, bm, cx-wt/2, cx+wt/2, cy-wt/2, cy+wt/2, z0 + h_frus, z0 + h_frus + h_blk)
    if h_ears > 0:
        e = wt * 0.30; off = wt/2 - e/2; z1 = z0 + h_frus + h_blk
        for sx in (-1, 1):
            for sy in (-1, 1):
                box(V, bm, cx+sx*off-e/2, cx+sx*off+e/2, cy+sy*off-e/2, cy+sy*off+e/2, z1 - 0.005, z1 + h_ears)

def gong_prof(L, z0, z1, r=None):
    # 拱剖面（s,z）：顶平、底平，两端卷杀四分之一圆弧收进
    h = z1 - z0
    r = min(r if r is not None else h * 0.85, L * 0.22)
    pts = [(-L/2, z1), (L/2, z1), (L/2, z0 + r)]
    for k in range(1, 4):
        a = math.radians(-90.0 * k / 4)
        pts.append((L/2 - r + r * math.cos(a), z0 + r + r * math.sin(a)))
    pts.append((L/2 - r, z0)); pts.append((-L/2 + r, z0))
    for k in range(1, 4):
        a = math.radians(-90.0 - 90.0 * k / 4)
        pts.append((-L/2 + r + r * math.cos(a), z0 + r + r * math.sin(a)))
    pts.append((-L/2, z0 + r))
    return pts

def gong_x(V, bm, z0, z1, L, w=0.10, cx=0.0, cy=0.0, r=None):
    # 沿 X 的拱（正心瓜拱/万拱）：剖面在 XZ 平面，厚 w 沿 Y
    prof = gong_prof(L, z0, z1, r)
    loft(V, bm, [(cx+s, cy-w/2, z) for s, z in prof], [(cx+s, cy+w/2, z) for s, z in prof])

def gong_y(V, bm, z0, z1, L, w=0.10, cx=0.0, cy=0.0, r=None):
    # 沿 Y 的拱/翘：剖面在 YZ 平面，厚 w 沿 X
    prof = gong_prof(L, z0, z1, r)
    loft(V, bm, [(cx-w/2, cy+s, z) for s, z in prof], [(cx+w/2, cy+s, z) for s, z in prof])

def prism_y(V, bm, prof, w, cx=0.0):
    # 沿 Y 的异形梁（昂嘴/耍头）：剖面 (y,z)，厚 w 沿 X
    loft(V, bm, [(cx-w/2, s, z) for s, z in prof], [(cx+w/2, s, z) for s, z in prof])

def prism_x(V, bm, prof, w, cy=0.0):
    # 沿 X 的异形梁：剖面 (x,z)，厚 w 沿 Y
    loft(V, bm, [(s, cy-w/2, z) for s, z in prof], [(s, cy+w/2, z) for s, z in prof])

def sheng(V, bm, cx, cy, z0, wb=0.14, wt=0.18, hf=0.05, hb=0.04, zdir=1.0):
    # 升（散斗）：小方台+方块；zdir=-1 时倒挂
    if zdir > 0:
        dou_block(V, bm, cx, cy, z0, wb, wt, hf, hb)
    else:
        frustum(V, bm, wb, wt, wb, wt, z0 - hf, z0, cx, cy)
        box(V, bm, cx-wt/2, cx+wt/2, cy-wt/2, cy+wt/2, z0 - hf - hb, z0 - hf)

def build_tang(V, bm):
    # 殿堂级：十字重拱两跳，总高 0.62m
    dou_block(V, bm, 0, 0, 0.0, 0.25, 0.36, 0.075, 0.048, h_ears=0.05)      # 坐斗 0→0.173
    gong_y(V, bm, 0.115, 0.24, 0.86, 0.10)                                  # 翘（沿进深，外挑）
    gong_x(V, bm, 0.115, 0.24, 0.74, 0.10, cy=0.0)                          # 正心瓜拱
    for sx in (-1, 1): sheng(V, bm, sx*0.31, 0.0, 0.24)
    for sy in (-1, 1): sheng(V, bm, 0.0, sy*0.37, 0.24)
    gong_x(V, bm, 0.315, 0.44, 1.08, 0.10)                                  # 正心万拱
    prism_y(V, bm, [(0.44,0.315),(0.44,0.44),(-0.16,0.44),(-0.60,0.36),(-0.44,0.315)], 0.10)  # 昂嘴外挑
    for sx in (-1, 1): sheng(V, bm, sx*0.49, 0.0, 0.44)
    sheng(V, bm, 0.0, 0.36, 0.44); sheng(V, bm, 0.0, -0.34, 0.44)           # 昂上两升
    prism_y(V, bm, [(0.40,0.50),(0.40,0.62),(-0.44,0.62),(-0.60,0.555),(-0.46,0.50)], 0.095)   # 耍头/蚂蚱头
    box(V, bm, -0.55, 0.55, -0.055, 0.055, 0.55, 0.62)                      # 替木压顶

def build_xie(V, bm):
    # 榭轩级：单跳单昂，总高 0.52m
    dou_block(V, bm, 0, 0, 0.0, 0.23, 0.33, 0.07, 0.045, h_ears=0.045)      # 坐斗
    gong_y(V, bm, 0.11, 0.23, 0.84, 0.095)                                  # 翘
    gong_x(V, bm, 0.11, 0.23, 0.72, 0.095)                                  # 瓜拱
    for sx in (-1, 1): sheng(V, bm, sx*0.30, 0.0, 0.23, wb=0.13, wt=0.17, hf=0.045, hb=0.04)
    for sy in (-1, 1): sheng(V, bm, 0.0, sy*0.36, 0.23, wb=0.13, wt=0.17, hf=0.045, hb=0.04)
    prism_y(V, bm, [(0.36,0.30),(0.36,0.41),(-0.12,0.41),(-0.54,0.345),(-0.40,0.30)], 0.09)    # 昂
    prism_y(V, bm, [(0.34,0.445),(0.34,0.52),(-0.42,0.52),(-0.56,0.475),(-0.42,0.445)], 0.085) # 耍头
    box(V, bm, -0.50, 0.50, -0.05, 0.05, 0.455, 0.52)                       # 承檐枋

def build_jiao(V, bm):
    # 角科：原点在角柱，+X/+Y 沿两条墙枋向内；对角翘/昂/耍头朝外（-X-Y 方向）
    s2 = math.sqrt(0.5)
    dou_block(V, bm, 0, 0, 0.0, 0.24, 0.34, 0.072, 0.046, h_ears=0.048)     # 坐斗
    # 沿墙两拱：从角外挑 0.18 到内 0.55（中心 0.185，L 0.73）
    for ang in (0.0, 90.0):
        prof = gong_prof(0.73, 0.112, 0.235, 0.085)
        cx, cy = (0.185, 0.0) if ang == 0.0 else (0.0, 0.185)
        if ang == 0.0: gong_x(V, bm, 0.112, 0.235, 0.73, 0.095, cx=0.185)
        else: gong_y(V, bm, 0.112, 0.235, 0.73, 0.095, cy=0.185)
        if ang == 0.0: sheng(V, bm, 0.44, 0.0, 0.235, wb=0.13, wt=0.17, hf=0.045, hb=0.04)
        else: sheng(V, bm, 0.0, 0.44, 0.235, wb=0.13, wt=0.17, hf=0.045, hb=0.04)
    # 对角翘：从内 s=+0.22 到外 s=-0.62（中心 -0.20，L 0.84）
    def diag_gong(z0, z1, L, sc, w=0.10, r=None):
        prof = gong_prof(L, z0, z1, r)
        loft(V, bm, [((sc+s)*s2 - w/2*s2, (sc+s)*s2 + w/2*s2, z) for s, z in prof],
                     [((sc+s)*s2 + w/2*s2, (sc+s)*s2 - w/2*s2, z) for s, z in prof])
    diag_gong(0.112, 0.235, 0.84, -0.20, 0.095)
    sheng(V, bm, -0.46*s2, -0.46*s2, 0.235, wb=0.13, wt=0.17, hf=0.045, hb=0.04)
    # 对角昂
    prof = [(0.30,0.30),(0.30,0.40),(-0.10,0.40),(-0.66,0.345),(-0.52,0.30)]
    loft(V, bm, [((s)*s2 - 0.045*s2, (s)*s2 + 0.045*s2, z) for s, z in prof],
                 [((s)*s2 + 0.045*s2, (s)*s2 - 0.045*s2, z) for s, z in prof])
    # 对角耍头
    prof = [(0.28,0.445),(0.28,0.52),(-0.50,0.52),(-0.68,0.475),(-0.52,0.445)]
    loft(V, bm, [((s)*s2 - 0.042*s2, (s)*s2 + 0.042*s2, z) for s, z in prof],
                 [((s)*s2 + 0.042*s2, (s)*s2 - 0.042*s2, z) for s, z in prof])

def build_xfang(V, bm):
    # 厢房级：一斗三升，总高 0.34m
    dou_block(V, bm, 0, 0, 0.0, 0.20, 0.28, 0.06, 0.04, h_ears=0.035)       # 坐斗 0→0.135
    gong_x(V, bm, 0.10, 0.205, 0.66, 0.09, r=0.06)                          # 瓜拱
    for cx in (-0.27, 0.0, 0.27):
        sheng(V, bm, cx, 0.0, 0.205, wb=0.115, wt=0.15, hf=0.04, hb=0.035)
    box(V, bm, -0.40, 0.40, -0.045, 0.045, 0.28, 0.34)                      # 替木

TPL = {
    'tang': (build_tang, 0.62, 'jiao'),
    'xie':  (build_xie, 0.52, None),
    'jiao': (build_jiao, 0.52, None),
    'xfang': (build_xfang, 0.34, None),
}

# ---------------- 几何辅助 ----------------
def world_verts(o):
    mw = o.matrix_world
    return [mw @ v.co for v in o.data.vertices]

def cluster_sets(o):
    # 占位 _Brackets：每柱 = 5 个互不相连的盒子（连通分量），按 0.65m 半径聚成柱组，取组内 bbox 中心 xy
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
    seen = set(); cents = []
    mw = o.matrix_world
    for v in bm.verts:
        if v.index in seen: continue
        st = [v]; seen.add(v.index); pts = []
        while st:
            a = st.pop(); pts.append(a)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b.index not in seen: seen.add(b.index); st.append(b)
        wp = [mw @ p.co for p in pts]
        cents.append(Vector(((min(p.x for p in wp)+max(p.x for p in wp))/2, (min(p.y for p in wp)+max(p.y for p in wp))/2)))
    bm.free()
    parent = list(range(len(cents)))
    def find(i):
        while parent[i] != i: parent[i] = parent[parent[i]]; i = parent[i]
        return i
    for i in range(len(cents)):
        for j in range(i+1, len(cents)):
            if (cents[i]-cents[j]).length < 0.65:
                a, b = find(i), find(j)
                if a != b: parent[a] = b
    grp = {}
    for i, c in enumerate(cents): grp.setdefault(find(i), []).append(c)
    return [Vector((sum(c.x for c in g)/len(g), sum(c.y for c in g)/len(g))) for g in grp.values()]

def cluster_columns(o):
    pts = world_verts(o); n = len(pts); par = list(range(n))
    def find(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for i in range(n):
        for j in range(i+1, n):
            if abs(pts[i].x-pts[j].x) < 0.25 and abs(pts[i].y-pts[j].y) < 0.25:
                a, b = find(i), find(j)
                if a != b: par[a] = b
    cl = {}
    for i, p in enumerate(pts): cl.setdefault(find(i), []).append(p)
    cent = []
    for v in cl.values():
        c = Vector((sum(q.x for q in v)/len(v), sum(q.y for q in v)/len(v)))
        if not any((c-c2).length < 0.2 for c2 in cent): cent.append(c)
    return cent

def hull_ccw(pts):
    P = sorted(set((round(p.x, 3), round(p.y, 3)) for p in pts))
    if len(P) <= 2: return P
    def cross(o, a, b): return (a[0]-o[0])*(b[1]-o[1]) - (a[1]-o[1])*(b[0]-o[0])
    lo = []
    for p in P:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    up = []
    for p in reversed(P):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]

def roof_bvh(o):
    vs = world_verts(o); polys = [list(p.vertices) for p in o.data.polygons]
    return BVHTree.FromPolygons(vs, polys)

def process(bname, tpl_key, use_placeholder, corner_tpl=True, mid_tpl=None, spacing=1.35):
    tag = bname
    old = find_sub(bname, 'Brackets')
    root = bpy.data.objects.get(bname)
    cols = find_sub(bname, 'Columns'); beams = find_sub(bname, 'Beams'); roof = find_sub(bname, 'Roof')
    if roof is None or cols is None or beams is None:
        print('V55_SKIP', tag, 'missing base objects', cols is not None, beams is not None, roof is not None); return
    if old is not None and use_placeholder and old.get('wm_v55'):
        print('V55_SKIP', tag, 'already v55'); return
    if old is not None and not use_placeholder:
        print('V55_SKIP', tag, 'already has Brackets (keep)'); return
    # 柱位：有占位则取占位盒群（每柱一簇），否则取 _Columns 柱心
    if use_placeholder:
        raw = cluster_sets(old)
    else:
        raw = cluster_columns(cols)
    raw = [Vector((p.x, p.y)) for p in raw]
    if len(raw) < 4:
        print('V55_SKIP', tag, 'sets<4', len(raw)); return
    cen = Vector((sum(p.x for p in raw)/len(raw), sum(p.y for p in raw)/len(raw)))
    # 按绕质心极角排序成外圈序列（占位/柱心都只在外圈；内柱若存在会被检出不规整并剔除）
    raw.sort(key=lambda p: math.atan2(p.y - cen.y, p.x - cen.x))
    # 只保留凸包顶点（在凸包边上的柱位也算外圈；真内柱剔除并打印）
    hull = hull_ccw(raw)
    def dist_seg(p, a, b):
        dx = b[0]-a[0]; dy = b[1]-a[1]; L2 = dx*dx + dy*dy
        t = 0.0 if L2 < 1e-12 else max(0.0, min(1.0, ((p.x-a[0])*dx + (p.y-a[1])*dy) / L2))
        return math.hypot(p.x - (a[0]+t*dx), p.y - (a[1]+t*dy))
    def on_hull(p):
        # 外圈判定：到凸包任一条边的距离 < 0.2m（凸包顶点与边上共线柱位都算外圈）
        return min(dist_seg(p, hull[i], hull[(i+1) % len(hull)]) for i in range(len(hull))) < 0.2
    cleaned = [p for p in raw if on_hull(p)]
    for p in raw:
        if not on_hull(p): print('V55_NOTE', tag, 'drop interior col', round(p.x, 2), round(p.y, 2))
    P = cleaned; nP = len(P)
    if nP < 4: print('V55_SKIP', tag, 'perimeter<4'); return
    def turn(a, b, c):
        v1 = b - a; v2 = c - b
        if v1.length < 1e-6 or v2.length < 1e-6: return 0.0
        cs = v1.dot(v2) / (v1.length * v2.length)
        return math.degrees(math.acos(max(-1.0, min(1.0, cs))))
    is_corner = [turn(P[i-1] - P[i], P[(i+1) % nP] - P[i], P[(i+2) % nP] - P[(i+1) % nP]) if False else turn(P[i-1], P[i], P[(i+1) % nP]) > 25.0 for i in range(nP)]
    # z 底：Beams 顶；檐底净高用 _Roof BVH 自下而上打射线
    z_bot = max(v.z for v in world_verts(beams))
    rbvh = roof_bvh(roof)
    def underside(x, y):
        hit = rbvh.ray_cast(Vector((x, y, z_bot + 0.015)), Vector((0, 0, 1)))
        return hit[0].z if hit[0] is not None else None
    hs = []
    for p in P:
        u = underside(p.x, p.y)
        if u is not None: hs.append(u - z_bot)
    for i in range(nP):
        m = (P[i] + P[(i+1) % nP]) * 0.5
        u = underside(m.x, m.y)
        if u is not None: hs.append(u - z_bot)
    Hm = min(hs) if hs else None
    if Hm is None or Hm < 0.28:
        print('V55_SKIP', tag, 'low headroom (eave sits on beam; 无斗拱净高)', None if Hm is None else round(Hm, 3)); return
    tpl_fn, tpl_top, _ = TPL[tpl_key]
    mtpl = mid_tpl or tpl_key
    Huse = min(Hm - 0.012, TPL[mtpl][1] * 1.15)
    k = max(0.80, min(1.15, Huse / TPL[mtpl][1]))
    kc = max(0.80, min(1.15, min(Hm - 0.012, TPL[tpl_key][1] * 1.15) / TPL[tpl_key][1]))
    bm = bmesh.new()
    def place(tkey, px, py, u_along, n_in, kk):
        fn, top, _ = TPL[tkey]
        det = u_along.x * n_in.y - u_along.y * n_in.x
        R = Matrix(((u_along.x, n_in.x, 0, px), (u_along.y, n_in.y, 0, py), (0, 0, 1, z_bot), (0, 0, 0, 1)))
        Xf = R @ Matrix.Scale(kk, 4)
        def V(x, y, z): return bm.verts.new(Xf @ Vector((x, y, z)))
        fn(V, bm)
    n_col = 0; n_ping = 0; n_corner = 0; bays = []
    for i in range(nP):
        cur = P[i]; prev = P[i-1]; nxt = P[(i+1) % nP]
        if is_corner[i] and corner_tpl:
            u1 = (nxt - cur).normalized(); u2 = (prev - cur).normalized()
            place('jiao', cur.x, cur.y, u1, u2, kc); n_corner += 1
        else:
            t = (nxt - prev).normalized(); nin = Vector((-t.y, t.x))
            if nin.dot(cen - cur) < 0: nin = -nin; t = -t
            place(mtpl, cur.x, cur.y, t, nin, k); n_col += 1
        # 与下一柱之间插平身科
        nxt2 = P[(i+1) % nP]
        d = nxt2 - cur; L = d.length; bays.append(L)
        n = 0 if L < 2.2 else max(1, int(round(L / spacing)) - 1)
        tt = d.normalized(); nn = Vector((-tt.y, tt.x))
        if nn.dot(cen - (cur + nxt2) * 0.5) < 0: nn = -nn; tt = -tt
        for q in range(1, n + 1):
            f = q / (n + 1); p = cur + d * f
            u = underside(p.x, p.y)
            if u is not None and (u - z_bot) < TPL[mtpl][1] * k * 0.92: continue
            # 太靠近两端柱头科的不插（避免叠挤）
            if min((p - cur).length, (p - nxt2).length) < 0.55: continue
            place(mtpl, p.x, p.y, tt, nn, k); n_ping += 1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    nm = old.name if old is not None else '%s_Brackets' % bname
    me = bpy.data.meshes.new(nm + '_mesh')
    bm.to_mesh(me); bm.free()
    if CLAY: me.materials.append(CLAY)
    coll = (old.users_collection[0] if old is not None else (root.users_collection[0] if root is not None else cols.users_collection[0]))
    par = old.parent if (old is not None and old.parent is not None) else root
    if old is not None:
        ome = old.data
        bpy.data.objects.remove(old, do_unlink=True)
        if ome.users == 0: bpy.data.meshes.remove(ome)
    ob = bpy.data.objects.new(nm, me)
    coll.objects.link(ob)
    if par is not None:
        ob.parent = par
        ob.matrix_parent_inverse = par.matrix_world.inverted()
    ob['wm_v55'] = tpl_key; ob['wm_v55_sets'] = '%d+%d+%d' % (n_col, n_ping, n_corner); ob['wm_v55_k'] = round(k, 3)
    print('V55_OK %-28s tpl=%-5s sets col=%d ping=%d corner=%d k=%.2f kc=%.2f Hm=%.3f bay=%.1f..%.1f verts=%d' % (bname, tpl_key, n_col, n_ping, n_corner, k, kc, Hm, min(bays), max(bays), len(me.vertices)))

for b in TANG: process(b, 'tang', True)
for b in TING: process(b, 'jiao', True, corner_tpl=True, mid_tpl='xie', spacing=1.7)
for b in XIE:  process(b, 'xie', True)
for b in XF:   process(b, 'xfang', False)
for b in MEN:  process(b, 'xie', False)

bpy.ops.wm.save_mainfile()
print('V55_SAVED')