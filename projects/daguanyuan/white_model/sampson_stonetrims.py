# -*- coding: utf-8 -*-
"""白模台基石作线脚：高台与两翼低台前檐压顶下补须弥座式叠涩线脚与垂莲瓣浮雕。
为什么：台基砖墙虽逐块砌筑，但压顶石下仍直接露出平整砖面，缺中式台基的枭混线脚和莲瓣雕饰；
素模里这圈水平线脚能把高台/低台腰线压住，并给砖墙增加一层可读的明暗轮廓。
适用条件：沿实测压顶石下沿布置，避让中轴台阶开口；纯新增贴附几何，不修改砖块、压顶与台阶。
"""
import bpy, bmesh, math
from mathutils import Vector, Matrix


def _box(bm, loc, size):
    m = bmesh.new(); bmesh.ops.create_cube(m, size=1.0)
    bmesh.ops.scale(m, vec=size, verts=m.verts); bmesh.ops.translate(m, vec=loc, verts=m.verts)
    me = bpy.data.meshes.new('tmp'); m.to_mesh(me); m.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)


def _sphere(bm, loc, radii, segs=8, rings=5):
    m = bmesh.new(); bmesh.ops.create_uvsphere(m, u_segments=segs, v_segments=rings, radius=1.0)
    bmesh.ops.scale(m, vec=radii, verts=m.verts); bmesh.ops.translate(m, vec=loc, verts=m.verts)
    me = bpy.data.meshes.new('tmp'); m.to_mesh(me); m.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)


def _petal(bm, x, y, ztop, h=0.135, w=0.060, dep=0.042):
    # 垂莲瓣：上圆下尖的凸起瓣片，前面略鼓
    prof = [(-0.50, 0.00), (0.50, 0.00), (0.47, -0.34), (0.30, -0.66), (0.0, -1.0),
            (-0.30, -0.66), (-0.47, -0.34)]
    pts = [(x + u * w, ztop + v * h) for u, v in prof]
    n = len(pts)
    yf = y - dep; yb = y + 0.02
    m = bmesh.new()
    v0 = [m.verts.new((px, yf, pz)) for px, pz in pts]
    v1 = [m.verts.new((px, yb, pz)) for px, pz in pts]
    m.faces.new(v0); m.faces.new(tuple(reversed(v1)))
    for i in range(n):
        j = (i + 1) % n
        m.faces.new((v0[i], v0[j], v1[j], v1[i]))
    # 瓣面中脊一点隆起
    vm = m.verts.new((x, yf - dep * 0.45, ztop - h * 0.38))
    for i in range(n):
        j = (i + 1) % n
        m.faces.new((v0[i], v0[j], vm))
    bmesh.ops.recalc_face_normals(m, faces=list(m.faces))
    me = bpy.data.meshes.new('tmp'); m.to_mesh(me); m.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)


def _moulding_run(bm, x0, x1, y, ztop, scale=1.0, spacing=0.36):
    # ztop 为压顶石下沿近旁；三层叠涩：上压线、外凸圆混、下枭线
    s = scale
    _box(bm, ((x0 + x1) * 0.5, y, ztop - 0.035 * s), (x1 - x0, 0.115 * s, 0.070 * s))
    _box(bm, ((x0 + x1) * 0.5, y - 0.052 * s, ztop - 0.100 * s), (x1 - x0, 0.135 * s, 0.062 * s))
    _box(bm, ((x0 + x1) * 0.5, y - 0.012 * s, ztop - 0.156 * s), (x1 - x0, 0.110 * s, 0.052 * s))
    # 圆混线脚中带联珠
    n = int((x1 - x0) / (spacing * s))
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        _sphere(bm, (x, y - 0.122 * s, ztop - 0.100 * s), (0.032 * s, 0.030 * s, 0.032 * s), 8, 4)
    # 下层垂莲瓣，避开两端仅留整瓣
    m = int((x1 - x0 - 0.22) / (spacing * 1.05 * s))
    for i in range(m + 1):
        x = x0 + 0.11 + (x1 - x0 - 0.22) * i / max(1, m)
        _petal(bm, x, y - 0.006 * s, ztop - 0.168 * s, 0.145 * s, 0.064 * s, 0.044 * s)
        # 瓣心小珠
        _sphere(bm, (x, y - 0.050 * s, ztop - 0.235 * s), (0.017 * s, 0.014 * s, 0.017 * s), 6, 4)


def build_stone_trims(col, clay):
    bm = bmesh.new()
    # 高台前檐两段，避让中轴台阶 -5.3~5.3
    _moulding_run(bm, -12.88, -5.36, -8.425, 1.872, 1.0)
    _moulding_run(bm, 5.36, 12.88, -8.425, 1.872, 1.0)
    me = bpy.data.meshes.new('TerraceMouldings_HiFront'); bm.to_mesh(me); bm.free(); me.materials.append(clay)
    bpy.data.collections['Terrace'].objects.link(bpy.data.objects.new('TerraceMouldings_HiFront', me))
    print('STONE_TRIMS HiFront verts', len(me.vertices), 'faces', len(me.polygons))
    bm = bmesh.new()
    # 两翼低台前檐
    _moulding_run(bm, -28.78, -13.12, -7.925, 1.128, 0.72)
    _moulding_run(bm, 13.12, 28.78, -7.925, 1.128, 0.72)
    me = bpy.data.meshes.new('TerraceMouldings_LoFront'); bm.to_mesh(me); bm.free(); me.materials.append(clay)
    bpy.data.collections['Terrace'].objects.link(bpy.data.objects.new('TerraceMouldings_LoFront', me))
    print('STONE_TRIMS LoFront verts', len(me.vertices), 'faces', len(me.polygons))
