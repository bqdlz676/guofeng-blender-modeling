# -*- coding: utf-8 -*-
"""白模屋面筒瓦垄与瓦当：在既有九野屋面表面按真实坡线铺出立体筒瓦行。
为什么：九野屋面只有高频细波纹和檐口滴水，远看仍是一整片瓦面，缺每垄筒瓦的强明暗节奏；
沿实际屋面做垂向采样的瓦垄，顺坡起伏且带瓦当端头，素模下能读出清晰的瓦垄条理。
做法：对每个屋面对象建 BVH，按层高带从上方垂直投射采样，沿 Y 方向按 0.42~0.46m 间距分垄，
逐垄生成贴坡半圆筒瓦（6 边截面），前后檐口加圆形瓦当；不重写、不删除原屋面。
适用条件：只覆盖正面/背面投影到屋面顶面的瓦垄，含屋面外露部分；原瓦面细波纹保留。
"""
import bpy, bmesh, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def _roof_bvh(roof):
    mw = roof.matrix_world
    vs = [mw @ v.co for v in roof.data.vertices]
    ps = [tuple(p.vertices) for p in roof.data.polygons]
    return BVHTree.FromPolygons(vs, ps)


def _ring_tube(bm, pts, radii, mat_norm=None, sides=6):
    """由点列直接生成共享顶点的管状体，端头留开口后用多边形封口。"""
    rings = []
    n = len(pts)
    for i, (p, r) in enumerate(zip(pts, radii)):
        a = pts[max(i - 1, 0)]; b = pts[min(i + 1, n - 1)]
        t = (b - a)
        if t.length < 1e-6: t = Vector((0, 1, 0))
        t.normalize()
        side = Vector((1, 0, 0))
        if abs(t.dot(side)) > 0.95: side = Vector((0, 1, 0))
        side = (side - t * t.dot(side)).normalized()
        up = t.cross(side).normalized()
        ring = []
        for k in range(sides):
            ang = math.tau * k / sides
            ring.append(bm.verts.new(p + side * (math.cos(ang) * r) + up * (math.sin(ang) * r)))
        rings.append(ring)
    for i in range(len(rings) - 1):
        r0 = rings[i]; r1 = rings[i + 1]
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new((r0[k], r0[j], r1[j], r1[k]))
    bm.faces.new(tuple(reversed(rings[0])))
    bm.faces.new(tuple(rings[-1]))


def _wadang(bm, p, out_dir, r, sides=12):
    """瓦当：檐口圆盘端头，带外沿、内凹和中心乳钉。"""
    out = out_dir.normalized()
    side = Vector((1, 0, 0))
    if abs(out.dot(side)) > 0.95: side = Vector((0, 1, 0))
    side = (side - out * out.dot(side)).normalized()
    up = out.cross(side).normalized()
    def ring(center, rad):
        return [bm.verts.new(center + side * (math.cos(math.tau * k / sides) * rad) + up * (math.sin(math.tau * k / sides) * rad)) for k in range(sides)]
    r0 = ring(p - out * 0.025, r * 1.05)
    r1 = ring(p + out * 0.035, r * 1.18)
    r2 = ring(p + out * 0.052, r * 0.86)
    r3 = ring(p + out * 0.032, r * 0.30)
    r4 = ring(p + out * 0.072, r * 0.24)
    for A, B in ((r0, r1), (r1, r2), (r2, r3), (r3, r4)):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new((A[k], A[j], B[j], B[k]))
    bm.faces.new(tuple(r4)); bm.faces.new(tuple(reversed(r0)))


def _scan_lane(bvh, zlo, zhi, x, ymin, ymax):
    """沿固定 x 逐点垂直投射，返回 (y,z) 连续段。"""
    step = 0.25
    hits = []
    y = ymin
    while y <= ymax + 1e-6:
        r = bvh.ray_cast(Vector((x, y, zhi + 1.2)), Vector((0, 0, -1)), zhi - zlo + 2.5)
        if r[0] is not None and zlo <= r[0].z <= zhi:
            if not hits or abs(hits[-1][1] - r[0].z) < 0.9:
                hits.append((y, r[0].z))
            else:
                if len(hits) >= 4: yield hits
                hits = [(y, r[0].z)]
        else:
            if len(hits) >= 4: yield hits
            hits = []
        y += step
    if len(hits) >= 4: yield hits


def _tile_lane(bm, bvh, zlo, zhi, x, ymin, ymax, spacing=0.44, radius=0.060, z_near_eave=None):
    made = 0
    for seg in _scan_lane(bvh, zlo, zhi, x, ymin, ymax):
        if seg[-1][0] - seg[0][0] < 1.1: continue
        zs = [z for _, z in seg]
        if max(zs) - min(zs) < 0.35: continue
        # 保留全部 0.25m 采样点：若按 0.5m 抽稀，跨正脊弦线会切进脊顶约 0.4m
        pts = [Vector((x, y, z + radius * 0.38)) for y, z in seg]
        if len(pts) < 3: continue
        radii = []
        for i in range(len(pts)):
            t = i / (len(pts) - 1)
            # 筒瓦中段略粗、檐口略收，端头稍加粗做瓦当颈
            r = radius * (0.88 + 0.20 * math.sin(math.pi * t))
            if i in (0, len(pts) - 1): r *= 1.10
            radii.append(r)
        _ring_tube(bm, pts, radii)
        # 两端檐口瓦当：末端处于该层檐口附近才挂
        for idx, out in ((0, (pts[0] - pts[1]).normalized()), (len(pts) - 1, (pts[-1] - pts[-2]).normalized())):
            p = pts[idx]
            if p.z <= zlo + (zhi - zlo) * 0.42:
                _wadang(bm, Vector((p.x, p.y, p.z - radius * 0.25)), Vector((0, out.y, out.z)), radius * 1.42)
        made += 1
    return made


def build_roof_tiles(clay):
    specs = [
        ('Arch_Tower', [(6.25, 8.05, 0.46, 0.062), (10.25, 12.15, 0.44, 0.060), (15.25, 20.78, 0.42, 0.062)]),
        ('Arch_LeftHall', [(5.80, 10.50, 0.44, 0.058)]),
        ('Arch_RightHall', [(5.76, 10.65, 0.44, 0.058)]),
    ]
    total = 0
    for cname, tiers in specs:
        col = bpy.data.collections.get(cname)
        if col is None: continue
        roofs = [o for o in col.objects if o.type == 'MESH' and o.name.endswith('_Roof')]
        if not roofs: continue
        roof = roofs[0]; bvh = _roof_bvh(roof)
        bm = bmesh.new(); n_lanes = 0
        for zlo, zhi, spacing, radius in tiers:
            # 沿前坡/后坡多点探测该层屋面的完整瓦面宽度（不能只探正脊，否则两翼斜坡漏铺）
            xs_valid = []
            for py in (-0.2, 1.0, 5.0, 9.0, 10.2):
                k = 0
                while k <= 300:
                    x = -30.0 + k * 0.2
                    r = bvh.ray_cast(Vector((x, py, zhi + 1.2)), Vector((0, 0, -1)), zhi - zlo + 2.5)
                    if r[0] is not None and zlo + (zhi - zlo) * 0.18 <= r[0].z <= zhi:
                        xs_valid.append(x)
                    k += 1
            if not xs_valid: continue
            x0, x1 = min(xs_valid) + 0.25, max(xs_valid) - 0.25
            n = max(2, int((x1 - x0) / spacing))
            for i in range(n + 1):
                x = x0 + (x1 - x0) * i / n
                n_lanes += _tile_lane(bm, bvh, zlo, zhi, x, -1.75, 11.75, spacing, radius)
        if n_lanes:
            bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
            name = cname.replace('Arch_', 'Bld_') + '_RoofTileRolls'
            me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(clay)
            col.objects.link(bpy.data.objects.new(name, me))
            print('ROOF_TILE_ROLLS', cname, n_lanes, 'lanes verts', len(me.vertices), 'faces', len(me.polygons))
            total += n_lanes
        else:
            bm.free()
    print('ROOF_TILE_ROLLS_TOTAL', total)


def _course_strip(bm, bvh, zlo, zhi, y, xmin, xmax, spacing=0.42, r=0.030):
    """在固定进深 y 上沿 X 投射，生成横跨屋面的板瓦叠压横棱（断在垂脊/缺面处）。"""
    xs = []; x = xmin
    while x <= xmax + 1e-6:
        h = bvh.ray_cast(Vector((x, y, zhi + 1.2)), Vector((0, 0, -1)), zhi - zlo + 2.5)
        if h[0] is not None and zlo <= h[0].z <= zhi:
            z = h[0].z
            if not xs or (abs(z - xs[-1][1]) < 0.55):
                xs.append([x, z])
            else:
                if len(xs) >= 3: yield xs
                xs = [[x, z]]
        else:
            if len(xs) >= 3: yield xs
            xs = []
        x += spacing
    if len(xs) >= 3: yield xs


def build_roof_tile_courses(clay):
    specs = [
        ('Arch_Tower', [(6.25, 8.05, 0.055), (10.25, 12.15, 0.052), (15.25, 20.78, 0.056)]),
        ('Arch_LeftHall', [(5.80, 10.50, 0.050)]),
        ('Arch_RightHall', [(5.76, 10.65, 0.050)]),
    ]
    total = 0
    for cname, tiers in specs:
        col = bpy.data.collections.get(cname)
        if not col: continue
        roofs = [o for o in col.objects if o.type == 'MESH' and o.name.endswith('_Roof')]
        if not roofs: continue
        roof = roofs[0]; bvh = _roof_bvh(roof)
        xs_all = [(roof.matrix_world @ v.co).x for v in roof.data.vertices]
        xmin, xmax = min(xs_all) + 0.12, max(xs_all) - 0.12
        bm = bmesh.new(); n_strips = 0
        for zlo, zhi, r in tiers:
            # 避开正脊区，前后坡分别按坡长排叠压横棱
            ys = []
            y = -1.25
            while y <= 11.35:
                if not (4.12 < y < 5.88): ys.append(y)
                y += 0.36
            for y in ys:
                for seg in _course_strip(bm, bvh, zlo, zhi, y, xmin, xmax, 0.42, r):
                    if seg[-1][0] - seg[0][0] < 0.85: continue
                    pts = [Vector((sx, y, sz + r * 0.30)) for sx, sz in seg]
                    radii = []
                    for i in range(len(pts)):
                        t = i / max(1, len(pts) - 1)
                        radii.append(r * (0.86 + 0.22 * math.sin(math.pi * t)))
                    _ring_tube(bm, pts, radii)
                    n_strips += 1
        if n_strips:
            bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
            name = cname.replace('Arch_', 'Bld_') + '_RoofTileCourses'
            me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(clay)
            col.objects.link(bpy.data.objects.new(name, me))
            print('ROOF_TILE_COURSES', cname, n_strips, 'strips verts', len(me.vertices), 'faces', len(me.polygons))
            total += n_strips
        else:
            bm.free()
    print('ROOF_TILE_COURSES_TOTAL', total)
