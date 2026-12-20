# -*- coding: utf-8 -*-
"""白模藤蔓精修：楼阁角柱/次间柱与配殿前廊柱上的爬山藤，含主藤、卷须、侧枝与心形叶片。
为什么：参考竞赛图的建筑不是孤立摆件，柱脚与檐下有攀援植物软化硬边；白模此前只有乔木与岸边草，
建筑立面完全干净。藤蔓只贴着柱外皮走，不进入门窗洞口、不遮挡挂落，纯新增几何。
适用条件：柱位取自九野 jiangnan 楼阁/厅堂实测；按柱中心与半径外偏 0.24m 贴附。
"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix


def _merge(src, dst):
    me = bpy.data.meshes.new('tmp'); src.to_mesh(me); src.free()
    dst.from_mesh(me); bpy.data.meshes.remove(me)


def _tube(bm, a, b, r1, r2, segs=5):
    a = Vector(a); b = Vector(b); d = b - a; L = d.length
    if L < 1e-5: return
    m = bmesh.new(); bmesh.ops.create_cone(m, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=L)
    rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
    bmesh.ops.transform(m, matrix=Matrix.Translation((a + b) * 0.5) @ rot, verts=m.verts); _merge(m, bm)


def _leaf_quad(bm, pos, normal, up, L, W, roll=0.0):
    # 心形叶片：4×3 网格，带中脉折与叶尖
    n = Vector(normal).normalized(); u = Vector(up).normalized()
    s = n.cross(u)
    if s.length < 1e-4: s = Vector((1, 0, 0))
    s.normalize(); u = s.cross(n).normalized()
    cr, sr = math.cos(roll), math.sin(roll)
    s2 = s * cr + u * sr; u2 = -s * sr + u * cr
    verts = []
    for i in range(4):
        t = i / 3.0
        w = W * math.sin(math.pi * (0.12 + 0.86 * t)) ** 0.72 * (1.0 - 0.35 * t * t)
        if i == 3: w = 0.012
        for j in (-1, 0, 1):
            p = Vector(pos) + u2 * (L * t) + s2 * (j * w * 0.5)
            p += n * (0.10 * W * (1 - abs(j)) + 0.05 * W * t)
            verts.append(tuple(p))
    faces = []
    for i in range(3):
        for j in range(2):
            a = i * 3 + j; b = a + 1; c = a + 4; d = a + 3
            faces.append((a, b, c, d))
    me = bpy.data.meshes.new('tmp'); me.from_pydata(verts, [], faces); me.update()
    for p in me.polygons: p.use_smooth = True
    bm.from_mesh(me); bpy.data.meshes.remove(me)


def _vine(bm, x, y, z0, z1, face_dir, rng, leaf_density=1.0, lean=0.28):
    # face_dir: 法向朝外的水平单位向量（前檐= (0,-1)，山面=(±1,0)）
    fd = Vector((face_dir[0], face_dir[1], 0.0)).normalized()
    sd = Vector((-fd.y, fd.x, 0.0))  # 沿柱面的切向
    H = z1 - z0; nseg = max(8, int(H / 0.45))
    prev = None; pts = []
    for i in range(nseg + 1):
        t = i / nseg
        # 螺旋绕柱 + 轻微摆动
        ang = t * math.pi * 3.2 + rng.uniform(-0.25, 0.25)
        rad = 0.255 + 0.035 * math.sin(t * 9.0 + rng.random() * 6)
        px = x + sd.x * rad * math.sin(ang) + fd.x * (rad * math.cos(ang) + lean)
        py = y + sd.y * rad * math.sin(ang) + fd.y * (rad * math.cos(ang) + lean)
        p = Vector((px, py, z0 + H * t + rng.uniform(-0.04, 0.04)))
        pts.append(p)
        if prev is not None:
            r = 0.030 * (1 - 0.72 * t) + 0.008
            _tube(bm, prev, p, r, r * 0.97, 5)
        prev = p
        # 主藤叶片，沿茎每 0.28m 一簇
        if t > 0.04 and rng.random() < 0.95 * leaf_density:
            n = (fd + sd * rng.uniform(-0.9, 0.9) + Vector((0, 0, rng.uniform(-0.25, 0.35)))).normalized()
            up = (Vector((0, 0, 1)) + sd * rng.uniform(-0.8, 0.8)).normalized()
            _leaf_quad(bm, p + n * 0.04, n, up, rng.uniform(0.15, 0.24), rng.uniform(0.12, 0.19), rng.uniform(-0.7, 0.7))
        # 侧枝：在若干节点伸向两侧并下垂
        if i in (2, nseg // 3, nseg // 2, 2 * nseg // 3, nseg - 2) and t < 0.88:
            for side in (-1, 1):
                if rng.random() < 0.35: continue
                L = rng.uniform(0.45, 0.95) * (1.0 - 0.35 * t)
                d = (sd * side * rng.uniform(0.8, 1.25) + fd * rng.uniform(0.05, 0.3) + Vector((0, 0, rng.uniform(-0.55, 0.15)))).normalized()
                b0 = p; b1 = p + d * L * 0.5 + Vector((0, 0, 0.06)); b2 = p + d * L + Vector((0, 0, -0.10 * L))
                _tube(bm, b0, b1, 0.015, 0.010, 4); _tube(bm, b1, b2, 0.010, 0.004, 4)
                for k in range(3):
                    tk = 0.35 + 0.65 * k / 2.0
                    q = b0.lerp(b1, tk * 2) if tk < 0.5 else b1.lerp(b2, (tk - 0.5) * 2)
                    nn = (fd * 0.7 + sd * side * 0.4 + Vector((0, 0, rng.uniform(-0.2, 0.3)))).normalized()
                    _leaf_quad(bm, q + nn * 0.03, nn, Vector((0, 0, 1)) + sd * rng.uniform(-.6, .6), rng.uniform(0.14, 0.22), rng.uniform(0.11, 0.17), rng.uniform(-.6, .6))


def build_vines(col, clay):
    rng = random.Random(303)
    bm = bmesh.new()
    # 楼阁前檐角柱与次间柱（朝外 -Y）：柱位 x=-8.5,-5.36, 5.36, 8.5，y=0.6
    for xc, z1, dens in [(-8.5, 15.2, 0.95), (-5.36, 8.7, 0.85), (5.36, 9.6, 0.85), (8.5, 14.6, 0.95)]:
        _vine(bm, xc, 0.6, 2.02, z1, (0, -1), rng, leaf_density=dens, lean=0.22)
    # 楼阁右山面一根（朝 +X，柱位 x=8.5,y=3.53）
    _vine(bm, 8.5, 3.53, 2.02, 12.2, (1, 0), rng, leaf_density=0.9, lean=0.22)
    _vine(bm, -8.5, 6.47, 2.02, 11.4, (-1, 0), rng, leaf_density=0.88, lean=0.22)
    # 配殿前廊柱（左厅前柱 y=-1.06；右厅 y=-1.47），选外侧两柱
    for xc, yc in [(-25.61, -1.06), (-18.67, -1.06), (18.43, -1.47), (26.31, -1.47)]:
        _vine(bm, xc, yc, 1.30, 5.25, (0, -1), rng, leaf_density=0.95, lean=0.20)
    me = bpy.data.meshes.new('Climbing_Vines'); bm.to_mesh(me); bm.free(); me.materials.append(clay)
    col.objects.link(bpy.data.objects.new('Climbing_Vines', me))
    print('VINES verts', len(me.vertices), 'polys', len(me.polygons))