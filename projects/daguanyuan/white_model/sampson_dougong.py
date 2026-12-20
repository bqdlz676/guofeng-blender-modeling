# -*- coding: utf-8 -*-
"""白模斗拱精修：删除九野的 5 块方盒式 Brackets，按原柱位重建带卷杀栱、栌斗/散斗、昂嘴的十字斗拱铺作。
为什么：九野 LOD0 的 Brackets 只是 5 个盒子叠放，近看没有斗、栱、昂的层次；这层构件只在屋面下沿出现，
用同一柱位替换成更细的斗拱不会改动柱网、墙面与屋顶，风险固定在檐下这一条带。
适用条件：九野 jiangnan louge / tingtang 生成的 *_Brackets 对象存在；若缺失则直接跳过不报错。
"""
import bpy, bmesh, os


def _box(bm, cx, cy, cz, sx, sy, sz):
    m = bmesh.new(); bmesh.ops.create_cube(m, size=1.0)
    bmesh.ops.scale(m, vec=(sx, sy, sz), verts=m.verts)
    bmesh.ops.translate(m, vec=(cx, cy, cz), verts=m.verts)
    me = bpy.data.meshes.new('tmp'); m.to_mesh(me); m.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)


def _taper_block(bm, cx, cy, z0, h, wb, wt, lip=1.10):
    m = bmesh.new(); bmesh.ops.create_cube(m, size=1.0)
    bmesh.ops.scale(m, vec=(wb, wb, h), verts=m.verts)
    for v in m.verts:
        if v.co.z > 0:
            v.co.x *= wt / wb; v.co.y *= wt / wb
    bmesh.ops.translate(m, vec=(cx, cy, z0 + h * 0.5), verts=m.verts)
    me = bpy.data.meshes.new('tmp'); m.to_mesh(me); m.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
    # 耳、平、欹：顶面再加一圈出檐薄板，形成斗口压边
    _box(bm, cx, cy, z0 + h + h * 0.12, wt * lip, wt * lip, h * 0.24)


def _stepped_arm(bm, cx, cy, z0, axis, length, width, thick, steps=3):
    # 栱身卷杀：底短、中长、顶最长，三层叠出宋式卷杀端头
    spans = [0.76, 0.88, 1.0] if steps == 3 else [0.82, 1.0]
    for k, fr in enumerate(spans):
        L = length * fr; zc = z0 + thick * (k + 0.5)
        if axis == 'x':
            _box(bm, cx, cy, zc, L, width, thick * 0.94)
        else:
            _box(bm, cx, cy, zc, width, L, thick * 0.94)


def _one_set(bm, x, y, z0, s=1.0):
    # 栌斗（坐斗）
    _taper_block(bm, x, y, z0, 0.15 * s, 0.30 * s, 0.46 * s)
    z = z0 + 0.15 * s + 0.018 * s
    t = 0.040 * s; w = 0.098 * s
    # 第一跳：泥道栱（顺面阔）+ 华栱（出跳）
    _stepped_arm(bm, x, y, z, 'x', 0.94 * s, w, t)
    _stepped_arm(bm, x, y, z, 'y', 0.84 * s, w, t)
    # 第一跳散斗：栱端与中心
    zb = z + t * 3
    for dx in (-0.39, 0.0, 0.39):
        _taper_block(bm, x + dx * s, y, zb, 0.075 * s, 0.14 * s, 0.205 * s)
    for dy in (-0.35, 0.35):
        _taper_block(bm, x, y + dy * s, zb, 0.075 * s, 0.14 * s, 0.205 * s)
    # 第二跳：慢栱 + 瓜子栱
    z2 = zb + 0.075 * s + 0.018 * s
    _stepped_arm(bm, x, y, z2, 'x', 1.22 * s, w, t)
    _stepped_arm(bm, x, y, z2, 'y', 1.06 * s, w, t)
    zb2 = z2 + t * 3
    for dx in (-0.51, 0.0, 0.51):
        _taper_block(bm, x + dx * s, y, zb2, 0.070 * s, 0.135 * s, 0.20 * s)
    for dy in (-0.44, 0.44):
        _taper_block(bm, x, y + dy * s, zb2, 0.070 * s, 0.135 * s, 0.20 * s)
    # 第三跳：令栱 + 耍头（出跳，端头削成批竹昂嘴）
    z3 = zb2 + 0.070 * s + 0.016 * s
    _stepped_arm(bm, x, y, z3, 'x', 1.42 * s, w * 0.95, t)
    _stepped_arm(bm, x, y, z3, 'y', 0.96 * s, w * 0.95, t)
    for dy in (-1, 1):
        # 昂嘴：斜切楔形，伸出耍头外端
        m = bmesh.new(); bmesh.ops.create_cube(m, size=1.0)
        bmesh.ops.scale(m, vec=(w * 0.82, 0.20 * s, 0.12 * s), verts=m.verts)
        for v in m.verts:
            if v.co.y * dy > 0 and v.co.z < 0:
                v.co.z -= 0.05 * s
        bmesh.ops.translate(m, vec=(x, y + dy * 0.48 * s, z3 + t * 1.35), verts=m.verts)
        me = bpy.data.meshes.new('tmp'); m.to_mesh(me); m.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
    zb3 = z3 + t * 3
    for dx in (-0.60, 0.0, 0.60):
        _taper_block(bm, x + dx * s, y, zb3, 0.065 * s, 0.13 * s, 0.19 * s)
    # 中心顶部小斗压顶（与九野原顶面高度对齐）
    _taper_block(bm, x, y, zb3, 0.060 * s, 0.15 * s, 0.21 * s)


TOWER = [(-8.5, 0.6), (-8.5, 9.4), (-5.36, 0.6), (-5.36, 9.4), (-1.91, 0.6), (-1.91, 9.4),
         (1.91, 0.6), (1.91, 9.4), (5.36, 0.6), (5.36, 9.4), (8.5, 0.6), (8.5, 9.4),
         (-8.5, 3.53), (8.5, 3.53), (-8.5, 6.47), (8.5, 6.47)]
HALL4 = [(-25.61, 0.5), (-25.61, 9.9), (-22.33, 0.5), (-22.33, 9.9), (-18.67, 0.5), (-18.67, 9.9),
         (-15.39, 0.5), (-15.39, 9.9), (-25.61, 3.63), (-15.39, 3.63), (-25.61, 6.77), (-15.39, 6.77)]
HALL6 = [(14.69, 0.19), (14.69, 10.21), (18.43, 0.19), (18.43, 10.21), (22.57, 0.19), (22.57, 10.21),
         (26.31, 0.19), (26.31, 10.21), (14.69, 3.53), (26.31, 3.53), (14.69, 6.87), (26.31, 6.87)]


def _replace(colname, bases, scale, clay):
    col = bpy.data.collections.get(colname)
    if col is None: return
    olds = [o for o in col.objects if o.type == 'MESH' and o.name.endswith('_Brackets')]
    if not olds: return
    old = olds[0]; name = old.name
    zmin = min((old.matrix_world @ v.co).z for v in old.data.vertices)
    bm = bmesh.new()
    for x, y in bases:
        _one_set(bm, x, y, zmin, scale)
    for o in olds:
        bpy.data.objects.remove(o, do_unlink=True)
    me = bpy.data.meshes.new(name + '_detailed'); bm.to_mesh(me); bm.free()
    me.materials.append(clay)
    ob = bpy.data.objects.new(name, me); col.objects.link(ob)
    print('DOUGONG', name, len(bases), 'sets verts', len(me.vertices), 'zmin', round(zmin, 2))


def _replace_tower_three_tiers(colname, bases, clay):
    # 楼阁三层檐下都要有斗拱：补齐中檐 z≈10.72 与下檐 z≈6.80 两重，顶层沿用原 16 套高度
    col = bpy.data.collections.get(colname)
    if col is None: return
    olds = [o for o in col.objects if o.type == 'MESH' and o.name.endswith('_Brackets')]
    if not olds: return
    old = olds[0]; name = old.name
    zmin = min((old.matrix_world @ v.co).z for v in old.data.vertices)
    bm = bmesh.new()
    levels = [(zmin, 1.0), (10.72, 0.92), (6.80, 0.82)]
    for z0, scale in levels:
        for x, y in bases:
            _one_set(bm, x, y, z0, scale)
    for o in olds:
        bpy.data.objects.remove(o, do_unlink=True)
    me = bpy.data.meshes.new(name + '_detailed'); bm.to_mesh(me); bm.free()
    me.materials.append(clay)
    ob = bpy.data.objects.new(name, me); col.objects.link(ob)
    print('DOUGONG', name, '3_tiers', len(bases)*3, 'sets verts', len(me.vertices), 'z', [round(z,2) for z,_ in levels])


def build_dougong(col, clay):
    # 楼阁斗拱尺度按原 16 套檐下铺作；配殿取 0.80 缩放匹配其 0.6m 高檐下带
    _replace_tower_three_tiers('Arch_Tower', TOWER, clay)
    _replace('Arch_LeftHall', HALL4, 0.80, clay)
    _replace('Arch_RightHall', HALL6, 0.80, clay)