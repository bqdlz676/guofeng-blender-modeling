# -*- coding: utf-8 -*-
# v56：檐口瓦作层（瓦当 + 滴水）自动铺设——给没有 Bld_* 补充层的 19 座瓦顶建筑补齐檐口。
# 为什么：v54 实测只有 LeftHall/RightHall/Tower 三栋有独立 EaveDrips/RoofTileRolls/RoofTileCourses；
#   水榭、8 厅堂、4 四角亭、5 厢房、门屋共 19 座瓦顶檐口直接裸到屋面边，近景 H5/L3 檐口是一条光边。
# 方法（全部从 _Roof 实测网格取线，不猜尺寸）：
#   1) 屋面顶点 xy 凸包 → 取最长边为 u 轴、垂直为 v 轴（自动适配约 7° 的斜置建筑）；
#   2) 四条边各取靠外 0.08m 带内的顶点，沿边 2.5cm 分箱，每箱取“最靠外且最高”的顶点 → 真实檐口线（含翼角起翘的 z 变化）；
#   3) 沿檐口按 0.27m 弧长设站：每站放 1 枚 8 边圆柱瓦当（r=0.085m，凸出檐口 0.05m）；
#      相邻两站之间挂 1 枚滴水（五边形垂舌板，宽 0.17m，垂 0.115m），对准两瓦当缝；
#   4) 坐标全部转回世界系，合成一个对象 <建筑>_EaveDrips，父级/集合同该栋 _Roof。
# 适用条件：仅白名单 19 座瓦顶；茅屋（茅草顶无瓦作）不做；已有 Bld_* 或已存在 <建筑>_EaveDrips 的跳过。
#   滴水/瓦当只做外挑不深入屋面，避免与原生屋面共面闪烁。
import bpy, bmesh, math
from mathutils import Vector

CLAY = bpy.data.materials.get('ClayGrey')
ROOFS = ['厅堂_jiangnan_41','厅堂_jiangnan_42','厅堂_jiangnan_45','厅堂_jiangnan_621','厅堂_jiangnan_641','厅堂_jiangnan_651','厅堂_jiangnan_671','厅堂_jiangnan_681',
         '水榭_jiangnan_50','亭·四角_jiangnan_43','亭·四角_jiangnan_44','亭·四角_jiangnan_49','亭·四角_jiangnan_631',
         '民居·厢房_jiangnan_622','民居·厢房_jiangnan_652','民居·厢房_jiangnan_661','民居·厢房_jiangnan_691','民居·厢房_jiangnan_81',
         '门屋/大门_ming_71']

def find_sub(bname, suf):
    for cand in ('%s_%s' % (bname, suf), '%s_%s.001' % (bname, suf)):
        o = bpy.data.objects.get(cand)
        if o is not None: return o
    return None

def hull2d(P):
    P = sorted(set(P))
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

def add_disc(bm, c, n, r, half, seg=8):
    # 轴向 n（水平单位向量）的圆片：c 为中心；用沿 n 的两圈 n-gon 环 loft
    t = Vector((-n.y, n.x, 0.0)); z = Vector((0, 0, 1))
    A = []; B = []
    for i in range(seg):
        a = 2*math.pi*i/seg
        off = t*(r*math.cos(a)) + z*(r*math.sin(a))
        A.append(bm.verts.new(c - n*half + off)); B.append(bm.verts.new(c + n*half + off))
    for i in range(seg):
        j = (i+1) % seg
        bm.faces.new([A[i], A[j], B[j], B[i]])
    bm.faces.new(A[::-1]); bm.faces.new(B)

def add_drip(bm, c, t, n, w=0.17, hgt=0.115, th=0.03):
    # 滴水垂舌：五边形板，宽沿切向 t，厚沿外法 n
    prof = [(-w/2, 0.02), (w/2, 0.02), (w/2, -0.035), (0.0, -hgt + 0.02), (-w/2, -0.035)]
    z = Vector((0, 0, 1))
    A = [bm.verts.new(c - n*(th/2) + t*s + z*zz) for s, zz in prof]
    B = [bm.verts.new(c + n*(th/2) + t*s + z*zz) for s, zz in prof]
    k = len(prof)
    for i in range(k):
        j = (i+1) % k
        bm.faces.new([A[i], A[j], B[j], B[i]])
    bm.faces.new(A[::-1]); bm.faces.new(B)

def process(bname):
    roof = find_sub(bname, 'Roof')
    if roof is None: print('V56_SKIP', bname, 'no Roof'); return
    nm = '%s_EaveDrips' % bname
    if bpy.data.objects.get(nm) is not None: print('V56_SKIP', bname, 'exists'); return
    root = bpy.data.objects.get(bname)
    mw = roof.matrix_world
    W = [mw @ v.co for v in roof.data.vertices]
    H = hull2d([(round(p.x, 3), round(p.y, 3)) for p in W])
    if len(H) < 4: print('V56_SKIP', bname, 'hull<4'); return
    # 最长凸包边 → u 轴
    best = None
    for i in range(len(H)):
        a = H[i]; b = H[(i+1) % len(H)]
        L = math.hypot(b[0]-a[0], b[1]-a[1])
        if best is None or L > best[0]: best = (L, a, b)
    _, a, b = best
    u = Vector(((b[0]-a[0])/best[0], (b[1]-a[1])/best[0]))
    v = Vector((-u.y, u.x))
    U = [p.x*u.x + p.y*u.y for p in W]; V = [p.x*v.x + p.y*v.y for p in W]
    umin, umax, vmin, vmax = min(U), max(U), min(V), max(V)
    def to_world(uu, vv, zz): return Vector((uu*u.x + vv*v.x, uu*u.y + vv*v.y, zz))
    band = 0.08; step = 0.025
    sides = [('vmax', Vector((v.x, v.y, 0))), ('vmin', -Vector((v.x, v.y, 0))), ('umax', Vector((u.x, u.y, 0))), ('umin', -Vector((u.x, u.y, 0)))]
    bm = bmesh.new(); n_disc = 0; n_drip = 0
    for kind, nrm in sides:
        bins = {}
        for i, p in enumerate(W):
            if kind == 'vmax' and V[i] > vmax - band: key = int(math.floor(U[i] / step)); score = V[i]; coord = U[i]
            elif kind == 'vmin' and V[i] < vmin + band: key = int(math.floor(U[i] / step)); score = -V[i]; coord = U[i]
            elif kind == 'umax' and U[i] > umax - band: key = int(math.floor(V[i] / step)); score = U[i]; coord = V[i]
            elif kind == 'umin' and U[i] < umin + band: key = int(math.floor(V[i] / step)); score = -U[i]; coord = V[i]
            else: continue
            cur = bins.get(key)
            # 同箱：优先最靠外；靠外程度差 <0.03m 时取更高 z（上棱而不是底面）
            if cur is None or score > cur[0] + 0.03 or (abs(score - cur[0]) <= 0.03 and p.z > cur[3]):
                bins[key] = (score, p.copy(), coord, p.z)
        pts = [bins[k][1] for k in sorted(bins)]
        if len(pts) < 3: continue
        # 沿弧长重采样 0.27m
        acc = 0.0; stations = []
        stations.append((pts[0], (pts[1]-pts[0]).normalized()))
        for i in range(1, len(pts)):
            seg = pts[i] - pts[i-1]; d = seg.length
            acc += d
            while acc >= 0.27:
                acc -= 0.27
                back = acc
                p = pts[i] - seg.normalized()*back if d > 1e-6 else pts[i]
                stations.append((p, seg.normalized() if d > 1e-6 else Vector((1, 0, 0))))
        for k, (p, tg) in enumerate(stations):
            # 去掉太贴两端的（角部留给相邻边）
            if (p - pts[0]).length < 0.12 or (p - pts[-1]).length < 0.12: continue
            tg = Vector((tg.x, tg.y, 0)); 
            if tg.length < 1e-6: continue
            tg.normalize()
            c = Vector((p.x, p.y, p.z - 0.015)) + nrm*0.020
            add_disc(bm, c, nrm, 0.085, 0.028); n_disc += 1
    # 滴水在下一轮由相邻瓦当站点推：改为对每条边重新采一次站位（与瓦当同位相错半步）
    for kind, nrm in sides:
        bins = {}
        for i, p in enumerate(W):
            if kind == 'vmax' and V[i] > vmax - band: key = int(math.floor(U[i] / step)); score = V[i]
            elif kind == 'vmin' and V[i] < vmin + band: key = int(math.floor(U[i] / step)); score = -V[i]
            elif kind == 'umax' and U[i] > umax - band: key = int(math.floor(V[i] / step)); score = U[i]
            elif kind == 'umin' and U[i] < umin + band: key = int(math.floor(V[i] / step)); score = -U[i]
            else: continue
            cur = bins.get(key)
            if cur is None or score > cur[0] + 0.03 or (abs(score - cur[0]) <= 0.03 and p.z > cur[2]):
                bins[key] = (score, p.copy(), p.z)
        pts = [bins[k][1] for k in sorted(bins)]
        if len(pts) < 3: continue
        acc = 0.135; stations = []
        for i in range(1, len(pts)):
            seg = pts[i] - pts[i-1]; d = seg.length
            acc += d
            while acc >= 0.27:
                acc -= 0.27
                p = pts[i] - seg.normalized()*acc if d > 1e-6 else pts[i]
                stations.append((p, seg.normalized() if d > 1e-6 else Vector((1, 0, 0))))
        for p, tg in stations:
            if (p - pts[0]).length < 0.15 or (p - pts[-1]).length < 0.15: continue
            tg = Vector((tg.x, tg.y, 0))
            if tg.length < 1e-6: continue
            tg.normalize()
            c = Vector((p.x, p.y, p.z - 0.02)) + nrm*0.012
            add_drip(bm, c, tg, nrm); n_drip += 1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nm + '_mesh')
    bm.to_mesh(me); bm.free()
    if CLAY: me.materials.append(CLAY)
    ob = bpy.data.objects.new(nm, me)
    (roof.users_collection[0] if roof.users_collection else root.users_collection[0]).objects.link(ob)
    par = root or roof.parent
    if par is not None:
        ob.parent = par; ob.matrix_parent_inverse = par.matrix_world.inverted()
    ob['wm_v56'] = 'eave_drips'; ob['wm_v56_cnt'] = '%d/%d' % (n_disc, n_drip)
    print('V56_OK %-28s discs=%d drips=%d verts=%d umax=%.1f vmax=%.1f' % (bname, n_disc, n_drip, len(me.vertices), umax-umin, vmax-vmin))

for b in ROOFS: process(b)
bpy.ops.wm.save_mainfile(); print('V56_SAVED')