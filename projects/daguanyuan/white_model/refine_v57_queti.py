# -*- coding: utf-8 -*-
# v57：柱—枋交角补雀替（含卷杀底缘 + 三幅云凸饰 + 上口压条）——厅堂/水榭/亭/厢房/门屋 20 栋。
# 为什么：v54 第 4 条——除配殿 4/6 与楼阁 3，其余 7+1 座厅堂、水榭 50、3 亭均无雀替，额枋下只有光柱和挂落，转角缺受力木构的视觉收头。
# 方法：与 v52/v55 同源的柱心聚类 → 凸包取外圈柱 → 绕质心排序 → 每条檐柱间（间宽≥1.2m）在两端柱内侧各生成 1 枚雀替：
#   剖面上口贴 _Beams 底面（嵌入 2cm），沿檐方向伸出 Lq=clamp(0.24×间宽, 0.36, 0.62)m，下垂 Dq 按建筑等级取 0.42/0.36/0.30/0.26；
#   底缘由外梢向柱根用 4 点凹弧收进（卷杀），再叠三幅云小斗饰与上口压条；整件沿檐外偏 0.055m，让开挂落厚度中线，避免共面闪烁。
# 适用条件：白名单 20 栋；_Roof 无梁/柱缺失的跳过；间宽 <1.2m 不装；681/682 厢房 _Columns 只有 3 个离散点（墙板式）跳过并留档。
import bpy, bmesh, math
from mathutils import Vector

CLAY = bpy.data.materials.get('ClayGrey')
HALLS = ['厅堂_jiangnan_41','厅堂_jiangnan_42','厅堂_jiangnan_45','厅堂_jiangnan_621','厅堂_jiangnan_641','厅堂_jiangnan_651','厅堂_jiangnan_671','厅堂_jiangnan_681']
XIE = ['水榭_jiangnan_50']
TING = ['亭·四角_jiangnan_43','亭·四角_jiangnan_44','亭·四角_jiangnan_49','亭·四角_jiangnan_631']
XF = ['民居·厢房_jiangnan_622','民居·厢房_jiangnan_652','民居·厢房_jiangnan_661','民居·厢房_jiangnan_691','民居·厢房_jiangnan_81']
MEN = ['门屋/大门_ming_71']
CFG = {'hall': dict(Dq=0.42, Lmin=0.36, Lmax=0.62, th=0.09, ratio=0.24),
       'xie':  dict(Dq=0.36, Lmin=0.34, Lmax=0.56, th=0.085, ratio=0.24),
       'ting': dict(Dq=0.30, Lmin=0.32, Lmax=0.48, th=0.08, ratio=0.20),
       'xf':   dict(Dq=0.26, Lmin=0.28, Lmax=0.40, th=0.075, ratio=0.22),
       'men':  dict(Dq=0.36, Lmin=0.34, Lmax=0.52, th=0.085, ratio=0.22)}

def find_sub(bname, suf):
    for cand in ('%s_%s' % (bname, suf), '%s_%s.001' % (bname, suf)):
        o = bpy.data.objects.get(cand)
        if o is not None: return o
    return None

def cluster_columns(o):
    mw = o.matrix_world; pts = [mw @ v.co for v in o.data.vertices]; n = len(pts); par = list(range(n))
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

def hull_ccw(P):
    P = sorted(set((round(p.x, 3), round(p.y, 3)) for p in P))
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

def dist_seg(p, a, b):
    dx = b[0]-a[0]; dy = b[1]-a[1]; L2 = dx*dx + dy*dy
    t = 0.0 if L2 < 1e-12 else max(0.0, min(1.0, ((p.x-a[0])*dx + (p.y-a[1])*dy) / L2))
    return math.hypot(p.x - (a[0]+t*dx), p.y - (a[1]+t*dy))

def prism(V, bm, prof, origin, t, n, th, zref):
    # prof: [(s, dz)]; 平面由切向 t 与竖直 z 张成；厚度沿水平法向 n
    def pt(s, dz, sg):
        q = origin + t*s + n*(sg*th/2)
        return Vector((q.x, q.y, zref + dz))
    A = [V(pt(s, dz, 1.0)) for s, dz in prof]
    B = [V(pt(s, dz, -1.0)) for s, dz in prof]
    k = len(prof)
    for i in range(k):
        j = (i+1) % k
        bm.faces.new([A[i], A[j], B[j], B[i]])
    bm.faces.new(A[::-1]); bm.faces.new(B)

def process(bname, cfg):
    cols = find_sub(bname, 'Columns'); beams = find_sub(bname, 'Beams'); root = bpy.data.objects.get(bname)
    if cols is None or beams is None:
        print('V57_SKIP', bname, 'no Columns/Beams'); return
    nm = '%s_Queti' % bname
    if bpy.data.objects.get(nm) is not None: print('V57_SKIP', bname, 'exists'); return
    raw = [Vector((p.x, p.y)) for p in cluster_columns(cols)]
    if len(raw) < 4: print('V57_SKIP', bname, 'cols<4', len(raw)); return
    hull = hull_ccw(raw)
    def on_hull(p): return min(dist_seg(p, hull[i], hull[(i+1) % len(hull)]) for i in range(len(hull))) < 0.2
    P = [p for p in raw if on_hull(p)]
    if len(P) < 4: print('V57_SKIP', bname, 'perimeter<4'); return
    cen = Vector((sum(p.x for p in P)/len(P), sum(p.y for p in P)/len(P)))
    P.sort(key=lambda p: math.atan2(p.y - cen.y, p.x - cen.x))
    z_beam_bot = min((beams.matrix_world @ v.co).z for v in beams.data.vertices)
    bm = bmesh.new()
    def V(p): return bm.verts.new(p)
    Dq = cfg['Dq']; th = cfg['th']
    nQ = 0
    for i in range(len(P)):
        a = P[i]; b = P[(i+1) % len(P)]
        d = b - a; L = d.length
        if L < 1.2: continue
        t = d / L
        n_out = Vector((t.y, -t.x))
        if n_out.dot((a + b) * 0.5 - cen) < 0: n_out = -n_out
        Lq = max(cfg['Lmin'], min(cfg['Lmax'], L * cfg['ratio']))
        for origin, tt in ((a, t), (b, -t)):
            # 法向：朝外（离开质心）
            no = Vector((tt.y, -tt.x))
            if no.dot(origin - cen) < 0: no = -no
            s0 = 0.125
            # 主轮廓（s 沿檐离柱心，dz 相对梁底向上为正）
            prof = [(s0, 0.02), (s0 + Lq, 0.02), (s0 + Lq, -0.15*Dq), (s0 + 0.58*Lq, -0.18*Dq),
                    (s0 + 0.30*Lq, -0.40*Dq), (s0 + 0.13*Lq, -0.74*Dq), (s0, -Dq)]
            prism(V, bm, prof, origin + no*0.055, tt, no, th, z_beam_bot)
            # 上口压条（略宽略厚，收头）
            prism(V, bm, [(s0, 0.035), (s0 + Lq + 0.02, 0.035), (s0 + Lq + 0.02, -0.055), (s0, -0.055)], origin + no*0.055, tt, no, th + 0.035, z_beam_bot)
            # 三幅云小斗饰：柱根处一个倒方台 + 外梢一个菱形小卷头
            q1 = origin + no*(0.055 + th/2 + 0.03) + tt*(s0 + 0.17*Lq)
            c1 = Vector((q1.x, q1.y, z_beam_bot - 0.26*Dq))
            a1 = Vector((tt.x*0.085, tt.y*0.085, 0.0)); b1 = Vector((0, 0, 0.07)); dvec = Vector((no.x*0.075, no.y*0.075, 0.0))
            ra = [c1 - a1 - b1, c1 + a1 - b1, c1 + a1 + b1, c1 - a1 + b1]
            rb = [c1 - a1*0.62 - b1*0.62 + dvec, c1 + a1*0.62 - b1*0.62 + dvec, c1 + a1*0.62 + b1*0.62 + dvec, c1 - a1*0.62 + b1*0.62 + dvec]
            VA = [V(p) for p in ra]; VB = [V(p) for p in rb]
            for k in range(4):
                j = (k+1) % 4
                bm.faces.new([VA[k], VA[j], VB[j], VB[k]])
            bm.faces.new(VA[::-1]); bm.faces.new(VB)
            q2 = origin + no*(0.055 + th/2 + 0.022) + tt*(s0 + 0.82*Lq)
            c2 = Vector((q2.x, q2.y, z_beam_bot - 0.135*Dq))
            a2 = Vector((tt.x*0.055, tt.y*0.055, 0.0)); b2 = Vector((0, 0, 0.05)); dv2 = Vector((no.x*0.05, no.y*0.05, 0.0))
            ra = [c2 - a2 - b2, c2 + a2 - b2, c2 + a2 + b2, c2 - a2 + b2]
            rb = [c2 - a2*0.55 - b2*0.55 + dv2, c2 + a2*0.55 - b2*0.55 + dv2, c2 + a2*0.55 + b2*0.55 + dv2, c2 - a2*0.55 + b2*0.55 + dv2]
            VA = [V(p) for p in ra]; VB = [V(p) for p in rb]
            for k in range(4):
                j = (k+1) % 4
                bm.faces.new([VA[k], VA[j], VB[j], VB[k]])
            bm.faces.new(VA[::-1]); bm.faces.new(VB)
            nQ += 1
    if nQ == 0:
        bm.free(); print('V57_SKIP', bname, 'no bay'); return
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nm + '_mesh'); bm.to_mesh(me); bm.free()
    if CLAY: me.materials.append(CLAY)
    ob = bpy.data.objects.new(nm, me)
    (cols.users_collection[0] if cols.users_collection else root.users_collection[0]).objects.link(ob)
    par = root or cols.parent
    if par is not None:
        ob.parent = par; ob.matrix_parent_inverse = par.matrix_world.inverted()
    ob['wm_v57'] = cfg['Dq']; ob['wm_v57_n'] = nQ
    print('V57_OK %-28s queti=%d verts=%d zbeam=%.2f Dq=%.2f' % (bname, nQ, len(me.vertices), z_beam_bot, Dq))

for b in HALLS: process(b, CFG['hall'])
for b in XIE:  process(b, CFG['xie'])
for b in TING: process(b, CFG['ting'])
for b in XF:   process(b, CFG['xf'])
for b in MEN:  process(b, CFG['men'])
bpy.ops.wm.save_mainfile(); print('V57_SAVED')