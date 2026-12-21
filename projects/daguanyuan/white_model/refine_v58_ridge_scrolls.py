# -*- coding: utf-8 -*-
# v58：正脊卷草——楼阁 3 补 Bld_Tower_RidgeScrolls（v54 第 3 条），8 座厅堂正脊两端补卷草对卷（v54 第 12 条屋脊兽件补充层的脊饰部分）。
# 为什么：实测 Bld_* 只有 LeftHall/RightHall 有 RidgeScrolls（两端各一簇小球），楼阁 3 只有 RidgeOrnaments（吻兽等），正脊中段光秃；
#   8 座厅堂正脊端头直接收在屋面，没有卷草收头。
# 方法（全实测锚点）：取 _Roof 顶点中 z > zmax-0.20 的脊顶带 → PCA 主轴 = 正脊方向 u，端点=正脊两端；
#   以脊顶 z 为坐落面，生成“对卷草”单元：两枚阿基米德螺线管（6 边圆管，r=0.035m）+ 底横梗 + 中心宝珠（六棱台）。
#   楼阁 3：正脊长 12.36m（x ±6.18, y≈5.0, z 20.43–20.67），在两端 + 中段对称 5 组（x=0, ±3.0, ±6.0）；厅堂：正脊两端口 2 组。
# 适用条件：白名单 9 栋；已存在同名对象跳过；脊顶带点数 <8 的跳过并打印。
import bpy, bmesh, math
from mathutils import Vector
import numpy as np

CLAY = bpy.data.materials.get('ClayGrey')
TOWER = '楼阁_jiangnan_3'
HALLS = ['厅堂_jiangnan_41','厅堂_jiangnan_42','厅堂_jiangnan_45','厅堂_jiangnan_621','厅堂_jiangnan_641','厅堂_jiangnan_651','厅堂_jiangnan_671','厅堂_jiangnan_681']

def find_sub(bname, suf):
    for cand in ('%s_%s' % (bname, suf), '%s_%s.001' % (bname, suf)):
        o = bpy.data.objects.get(cand)
        if o is not None: return o
    return None

def tube(bm, pts, r, pn, seg=6):
    # 沿 pts 折线扫 6 边圆管；pn = 平面法向（水平单位向量）
    rings = []
    n = len(pts)
    for i, p in enumerate(pts):
        if i == 0: T = (pts[1] - pts[0])
        elif i == n - 1: T = (pts[-1] - pts[-2])
        else: T = (pts[i+1] - pts[i-1])
        if T.length < 1e-9: continue
        T.normalize()
        e1 = pn.cross(T)
        if e1.length < 1e-6: e1 = Vector((1, 0, 0))
        e1.normalize()
        ring = []
        for k in range(seg):
            a = 2*math.pi*k/seg
            ring.append(bm.verts.new(p + e1*(r*math.cos(a)) + pn*(r*math.sin(a))))
        rings.append(ring)
    for i in range(len(rings) - 1):
        A = rings[i]; B = rings[i+1]
        for k in range(seg):
            j = (k+1) % seg
            bm.faces.new([A[k], A[j], B[j], B[k]])
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])

def scroll_pair(bm, c, u, w, R=0.17, r=0.034):
    # c: 脊顶基点(3D)；u: 沿脊方向；w: 水平法向（竖直平面法向 = 同时垂直于 u 与 z）
    up = Vector((0, 0, 1))
    # 底横梗
    p0 = c - u*(1.55*R) + up*(0.9*r); p1 = c + u*(1.55*R) + up*(0.9*r)
    tube(bm, [p0, (p0+p1)*0.5 + up*(0.03), p1], r*1.15, w, seg=6)
    # 中心宝珠（六棱台 + 顶珠）
    zc = c + up*(0.10)
    rb = []
    for k in range(6):
        a = 2*math.pi*k/6
        rb.append(Vector((c.x, c.y, c.z + 0.06)) + u*(R*0.38*math.cos(a)) + w*(R*0.38*math.sin(a)))
    rt = [Vector((p.x*0.72 + zc.x*0.28, p.y*0.72 + zc.y*0.28, zc.z + 0.16)) for p in [rb[k] for k in range(6)]]
    vb = [bm.verts.new(p) for p in rb]; vt = [bm.verts.new(p) for p in rt]
    for k in range(6):
        j = (k+1) % 6
        bm.faces.new([vb[k], vb[j], vt[j], vt[k]])
    bm.faces.new(vt)
    # 左右对卷：阿基米德螺线，从底部起卷向内
    for sg in (-1.0, 1.0):
        cx = c + u*(sg*0.62*R) + up*(R + 0.55*R)
        path = []
        turns = 1.55
        for i in range(30):
            t = i / 29.0
            th = math.pi + sg * (2*math.pi*turns) * t          # 起始朝中心底，向卷心旋入
            rad = R * (1.0 - 0.84*t)
            path.append(Vector((cx.x + u.x*(rad*math.cos(th)), cx.y + u.y*(rad*math.cos(th)), cx.z + rad*math.sin(th))))
        # 尾巴：从螺线起点接到底横梗
        tail_end = Vector((c.x + u.x*(sg*0.86*R), c.y + u.y*(sg*0.86*R), c.z + up.z*0.10))
        path = [tail_end] + path
        tube(bm, path, r, w, seg=6)

def process(bname, nm=None, positions=None):
    roof = find_sub(bname, 'Roof'); root = bpy.data.objects.get(bname)
    if roof is None: print('V58_SKIP', bname, 'no Roof'); return
    nm = nm or ('%s_RidgeScrolls' % bname)
    if bpy.data.objects.get(nm) is not None: print('V58_SKIP', bname, 'exists'); return
    mw = roof.matrix_world
    W = [mw @ v.co for v in roof.data.vertices]
    zmax = max(p.z for p in W)
    top = [p for p in W if p.z > zmax - 0.20]
    if len(top) < 8: print('V58_SKIP', bname, 'ridge pts', len(top)); return
    XY = np.array([[p.x, p.y] for p in top]); mu = XY.mean(0)
    wv, vv = np.linalg.eigh(np.cov((XY - mu).T))
    u2 = Vector((float(vv[0, 1]), float(vv[1, 1]))); 
    if u2.length < 1e-6: print('V58_SKIP', bname, 'degenerate'); return
    u2.normalize(); w2 = Vector((-u2.y, u2.x))
    s = [(p.x - mu[0])*u2.x + (p.y - mu[1])*u2.y for p in top]
    smin, smax = min(s), max(s); L = smax - smin
    if L < 1.2: print('V58_SKIP', bname, 'ridge too short', round(L, 2)); return
    ymid = float((XY[:, 0]*w2.x + XY[:, 1]*w2.y).mean())
    base = lambda ss: Vector((mu[0] + u2.x*ss + w2.x*ymid, mu[1] + u2.y*ss + w2.y*ymid, zmax - 0.01))
    u3 = Vector((u2.x, u2.y, 0.0)); w3 = Vector((w2.x, w2.y, 0.0))
    bm = bmesh.new()
    if positions is None:
        ins = 0.32
        positions = [smin + ins, smax - ins]
    for ss in positions:
        scroll_pair(bm, base(ss), u3, w3)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nm + '_mesh'); bm.to_mesh(me); bm.free()
    if CLAY: me.materials.append(CLAY)
    ob = bpy.data.objects.new(nm, me)
    (roof.users_collection[0] if roof.users_collection else root.users_collection[0]).objects.link(ob)
    par = root or roof.parent
    if par is not None:
        ob.parent = par; ob.matrix_parent_inverse = par.matrix_world.inverted()
    ob['wm_v58'] = 'scroll_pair'; ob['wm_v58_n'] = len(positions); ob['wm_v58_ridge'] = round(L, 2)
    print('V58_OK %-30s ridge=%.2f m groups=%d zmax=%.2f verts=%d' % (nm, L, len(positions), zmax, len(me.vertices)))

# 楼阁 3：正脊 12.36m，五组（中 + 两翼 + 两端）
process(TOWER, nm='Bld_Tower_RidgeScrolls', positions=[-5.55, -3.0, 0.0, 3.0, 5.55])
for b in HALLS: process(b)
bpy.ops.wm.save_mainfile(); print('V58_SAVED')