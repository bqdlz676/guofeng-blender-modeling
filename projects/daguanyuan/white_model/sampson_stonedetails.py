# -*- coding: utf-8 -*-
"""白模石作补全：主台阶脚两侧抱鼓石（须弥座、鼓身、鼓钉圈、螺旋云纹、鼓顶小狮）。
为什么：台阶下端只有两根望柱，缺少传统宅门/厅堂踏步两侧压脚的抱鼓石；它是近景中轴两侧最容易读到的石雕件，
补在平台面 z=0.28、底角望柱外侧（实测望柱 x=±5.10, y=-12.17），不挪动台阶、栏杆与平台。
适用条件：台阶宽 W=9.4、落脚平台顶 z=0.28；若需改台阶级数，本模块只依赖这两个常量。
"""
import bpy, bmesh, math
from mathutils import Vector, Matrix


def _merge(src, dst):
    me = bpy.data.meshes.new('tmp'); src.to_mesh(me); src.free()
    dst.from_mesh(me); bpy.data.meshes.remove(me)


def _box(bm, loc, size, rotz=0.0):
    m = bmesh.new(); bmesh.ops.create_cube(m, size=1.0)
    bmesh.ops.scale(m, vec=size, verts=m.verts)
    if rotz: bmesh.ops.rotate(m, cent=(0, 0, 0), matrix=Matrix.Rotation(rotz, 3, 'Z'), verts=m.verts)
    bmesh.ops.translate(m, vec=loc, verts=m.verts); _merge(m, bm)


def _sphere(bm, loc, radii, segs=10, rings=6):
    m = bmesh.new(); bmesh.ops.create_uvsphere(m, u_segments=segs, v_segments=rings, radius=1.0)
    bmesh.ops.scale(m, vec=radii, verts=m.verts); bmesh.ops.translate(m, vec=loc, verts=m.verts); _merge(m, bm)


def _tube(bm, a, b, r1, r2, segs=8):
    a = Vector(a); b = Vector(b); d = b - a; L = d.length
    if L < 1e-5: return
    m = bmesh.new(); bmesh.ops.create_cone(m, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=L)
    rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
    bmesh.ops.transform(m, matrix=Matrix.Translation((a + b) * 0.5) @ rot, verts=m.verts); _merge(m, bm)


def _drum_stone(bm, x, y, z0, mirror=1.0):
    # 须弥座两层
    _box(bm, (x, y, z0 + 0.060), (0.76, 0.52, 0.12))
    _box(bm, (x, y, z0 + 0.12 + 0.045), (0.64, 0.43, 0.09))
    _box(bm, (x, y, z0 + 0.21 + 0.030), (0.58, 0.38, 0.06))
    zc = z0 + 0.21 + 0.265
    # 鼓身：沿 Y 轴的扁圆柱
    _tube(bm, (x, y - 0.095, zc), (x, y + 0.095, zc), 0.300, 0.300, 24)
    for sy in (-1, 1):
        yy = y + sy * 0.105
        _tube(bm, (x, yy - sy * 0.014, zc), (x, yy + sy * 0.014, zc), 0.258, 0.258, 22)  # 外圈弦纹
        _sphere(bm, (x, yy + sy * 0.016, zc), (0.145, 0.022, 0.145), 14, 6)               # 鼓面中心
    # 鼓钉两圈（每圈 14 颗）
    for sy in (-1, 1):
        yy = y + sy * 0.102
        for rr in (0.215, 0.180):
            for k in range(14):
                a = math.tau * k / 14 + (0.12 if rr > 0.2 else 0.0)
                _sphere(bm, (x + rr * math.cos(a), yy + sy * 0.012, zc + rr * math.sin(a)),
                        (0.017, 0.013, 0.017), 6, 4)
    # 正面螺旋云纹（卷云鼓面浮雕），tube 凸起
    pts = []
    for k in range(26):
        t = k / 25.0
        ang = t * math.tau * 1.75
        rr = 0.020 + 0.155 * t
        pts.append((x + mirror * rr * math.cos(ang), y - 0.128 - 0.004 * t, zc + rr * math.sin(ang)))
    prev = pts[0]
    for k in range(1, len(pts)):
        _tube(bm, prev, pts[k], 0.024 * (1 - 0.55 * k / len(pts)) + 0.008, 0.024 * (1 - 0.55 * (k + 1) / len(pts)) + 0.008, 6)
        prev = pts[k]
    # 鼓托：两侧卷云承重
    for sx in (-1, 1):
        bx = x + sx * 0.225
        _sphere(bm, (bx, y, zc - 0.215), (0.070, 0.120, 0.115), 8, 5)
        _tube(bm, (bx, y - 0.10, zc - 0.23), (x + sx * 0.32, y - 0.10, zc - 0.09), 0.045, 0.030, 6)
    # 鼓顶小狮：身、头、吻、耳、前爪
    bz = zc + 0.300
    _sphere(bm, (x, y, bz + 0.085), (0.105, 0.088, 0.095), 10, 6)
    _sphere(bm, (x + mirror * 0.030, y, bz + 0.185), (0.070, 0.068, 0.066), 10, 6)
    _sphere(bm, (x + mirror * 0.080, y, bz + 0.170), (0.040, 0.045, 0.035), 8, 5)
    for sy in (-1, 1):
        _sphere(bm, (x + mirror * 0.010, y + sy * 0.050, bz + 0.235), (0.024, 0.026, 0.026), 7, 4)
        _sphere(bm, (x + mirror * 0.070, y + sy * 0.042, bz + 0.060), (0.034, 0.032, 0.028), 7, 4)
    _sphere(bm, (x - mirror * 0.095, y, bz + 0.085), (0.036, 0.040, 0.042), 7, 4)  # 尾球


def build_stone_details(col, clay):
    bm = bmesh.new()
    _drum_stone(bm, -5.42, -13.02, 0.28, -1.0)
    _drum_stone(bm, 5.42, -13.02, 0.28, 1.0)
    me = bpy.data.meshes.new('BaoGuShi_StairFoot'); bm.to_mesh(me); bm.free(); me.materials.append(clay)
    col.objects.link(bpy.data.objects.new('BaoGuShi_StairFoot', me))
    print('BAOGUSHI verts', len(me.vertices), 'polys', len(me.polygons))