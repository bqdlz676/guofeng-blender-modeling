# -*- coding: utf-8 -*-
"""白模脊饰精修：楼阁顶层正脊两端鸱吻、脊中宝珠，以及四条戗脊的蹲兽与骑凤仙人。
为什么：九野 LOD0 只在戗脊放 4 个 0.14m 的小长方体当蹲兽，正脊端头没有吻兽；素模远看屋脊是一条光板。
这里按实测顶层屋面脊线坐标补立体脊饰，只在顶层屋面以上加物件，不碰屋面瓦垄与檐下结构。
适用条件：坐标取自 daguanyuan_sampson.blend 实测；若楼阁 Roof 缺失则跳过。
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


def _sphere(bm, loc, radii, segs=8, rings=5):
    m = bmesh.new(); bmesh.ops.create_uvsphere(m, u_segments=segs, v_segments=rings, radius=1.0)
    bmesh.ops.scale(m, vec=radii, verts=m.verts); bmesh.ops.translate(m, vec=loc, verts=m.verts); _merge(m, bm)


def _tube(bm, a, b, r1, r2, segs=6):
    a = Vector(a); b = Vector(b); d = b - a; L = d.length
    if L < 1e-5: return
    m = bmesh.new(); bmesh.ops.create_cone(m, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=L)
    rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
    mat = Matrix.Translation((a + b) * 0.5) @ rot
    bmesh.ops.transform(m, matrix=mat, verts=m.verts); _merge(m, bm)


def _prism_xz(bm, pts, y0, y1):
    n = len(pts)
    m = bmesh.new()
    v0 = [m.verts.new((x, y0, z)) for x, z in pts]
    v1 = [m.verts.new((x, y1, z)) for x, z in pts]
    caps=[m.faces.new(v0), m.faces.new(list(reversed(v1)))]
    for i in range(n):
        j = (i + 1) % n
        m.faces.new([v0[j], v0[i], v1[i], v1[j]])
    bmesh.ops.triangulate(m, faces=caps)
    bmesh.ops.recalc_face_normals(m, faces=m.faces)
    _merge(m, bm)


def _beast(bm, x, y, z, yaw, s=1.0, leader=False):
    """面朝 +X 的蹲兽；yaw 绕 Z 旋转到戗脊下坡方向。"""
    R = Matrix.Rotation(yaw, 3, 'Z'); ox, oy, oz = x, y, z

    def P(lx, ly, lz): return (ox + lx, oy + ly, oz + lz)

    def W(lx, ly, lz):
        v = R @ Vector((lx * s, ly * s, lz * s)); return (ox + v.x, oy + v.y, oz + v.z)

    def B(lx, ly, lz, sx, sy, sz):
        v = R @ Vector((lx * s, ly * s, lz * s))
        _box(bm, (ox + v.x, oy + v.y, oz + v.z), (sx * s, sy * s, sz * s), yaw)

    def S(lx, ly, lz, rx, ry, rz):
        v = R @ Vector((lx * s, ly * s, lz * s))
        _sphere(bm, (ox + v.x, oy + v.y, oz + v.z), (rx * s, ry * s, rz * s), 8, 5)

    def T(a, b, r1, r2):
        _tube(bm, W(*a), W(*b), r1 * s, r2 * s, 6)

    # 须弥小座
    B(0, 0, 0.026, 0.22, 0.15, 0.052)
    B(0, 0, 0.060, 0.17, 0.12, 0.022)
    if leader:
        # 骑凤仙人：凤鸟 + 长袍仙人
        S(0.02, 0, 0.145, 0.115, 0.070, 0.070)          # 凤身
        T((-0.09, 0, 0.13), (-0.20, 0, 0.24), 0.030, 0.008)  # 凤尾
        T((-0.11, 0.03, 0.13), (-0.22, 0.07, 0.20), 0.022, 0.006)
        T((0.10, 0, 0.16), (0.19, 0, 0.26), 0.026, 0.014)   # 凤颈
        S(0.20, 0, 0.275, 0.038, 0.030, 0.030)              # 凤头
        B(0.232, 0, 0.268, 0.055, 0.024, 0.020)             # 凤喙
        for sy in (-1, 1):                                   # 双翼
            T((0.00, sy * 0.055, 0.175), (-0.08, sy * 0.15, 0.26), 0.028, 0.006)
            T((-0.01, sy * 0.05, 0.17), (0.07, sy * 0.12, 0.23), 0.024, 0.005)
        T((0.00, 0, 0.185), (0.00, 0, 0.30), 0.060, 0.040)  # 仙人袍身
        S(0.00, 0, 0.40, 0.052, 0.050, 0.055)                # 头
        S(0.00, 0, 0.455, 0.026, 0.026, 0.024)               # 发髻
        for sy in (-1, 1):
            T((0.02, sy * 0.045, 0.32), (0.08, sy * 0.075, 0.28), 0.020, 0.012)  # 袖手
        return
    # 蹲兽：后胯、胸、颈、头、吻、耳、角、四肢、卷尾
    S(-0.075, 0, 0.155, 0.105, 0.085, 0.085)     # 后胯
    S(0.020, 0, 0.185, 0.090, 0.078, 0.090)      # 胸
    S(0.070, 0, 0.255, 0.060, 0.058, 0.065)      # 颈
    S(0.108, 0, 0.315, 0.070, 0.064, 0.062)      # 头
    B(0.165, 0, 0.293, 0.075, 0.052, 0.042)      # 吻
    B(0.196, 0, 0.300, 0.026, 0.046, 0.020)      # 鼻头
    for sy in (-1, 1):
        _tube(bm, W(0.085, sy * 0.045, 0.355), W(0.070, sy * 0.060, 0.405), 0.017 * s, 0.005 * s, 5)  # 耳
        _tube(bm, W(0.112, sy * 0.040, 0.365), W(0.128, sy * 0.060, 0.435), 0.014 * s, 0.004 * s, 5) # 角
        S(0.148, sy * 0.032, 0.335, 0.014, 0.012, 0.014)  # 眼珠凸起
        # 前腿直立
        _tube(bm, W(0.075, sy * 0.050, 0.150), W(0.100, sy * 0.052, 0.085), 0.028 * s, 0.024 * s, 6)
        B(0.108, sy * 0.052, 0.070, 0.074, 0.052, 0.030)
        # 后腿蹲坐
        S(-0.060, sy * 0.062, 0.150, 0.050, 0.038, 0.060)
        B(-0.035, sy * 0.066, 0.080, 0.088, 0.050, 0.030)
    # 卷尾上扬：3 段弧线
    T((-0.145, 0, 0.185), (-0.205, 0, 0.255), 0.032, 0.026)
    T((-0.205, 0, 0.255), (-0.195, 0, 0.335), 0.026, 0.022)
    T((-0.195, 0, 0.335), (-0.150, 0, 0.375), 0.022, 0.014)
    S(-0.150, 0, 0.380, 0.030, 0.028, 0.030)
    # 背脊三个小棘
    for k in range(3):
        S(-0.075 + k * 0.048, 0, 0.242, 0.020, 0.022, 0.030)


def _chiwen(bm, xend, side, ybase=5.0, zbase=20.66):
    # side=+1 右端，尾朝外上卷；side=-1 左端镜像
    prof = [(0.00, 0.00), (0.20, 0.00), (0.25, 0.16), (0.23, 0.34), (0.31, 0.50),
            (0.36, 0.72), (0.30, 0.94), (0.17, 1.00), (0.08, 0.90), (0.09, 0.76),
            (0.15, 0.62), (0.05, 0.52), (-0.08, 0.58), (-0.01, 0.44), (-0.11, 0.37),
            (-0.05, 0.25), (-0.02, 0.12), (0.00, 0.00)]
    pts = [(xend + side * u, zbase + v) for u, v in prof]
    _prism_xz(bm, pts, ybase - 0.115, ybase + 0.115)
    # 外缘三道鳍脊：增强侧面厚度与受光层次
    for k, (u, v, h) in enumerate([(0.25, 0.44, 0.14), (0.33, 0.66, 0.13), (0.29, 0.88, 0.11)]):
        cx = xend + side * u; cz = zbase + v
        for sy in (-1, 1):
            _tube(bm, (cx, ybase + sy * 0.10, cz - 0.03), (cx + side * 0.05, ybase + sy * 0.16, cz + h),
                  0.036, 0.008, 5)
    # 眼睛与颊须
    for sy in (-1, 1):
        _sphere(bm, (xend + side * 0.09, ybase + sy * 0.118, zbase + 0.36), (0.034, 0.018, 0.034), 7, 4)
        _tube(bm, (xend + side * 0.10, ybase + sy * 0.115, zbase + 0.42),
              (xend + side * 0.02, ybase + sy * 0.15, zbase + 0.53), 0.020, 0.004, 5)
    # 底座压边
    _box(bm, (xend + side * 0.08, ybase, zbase + 0.035), (0.24, 0.27, 0.07))


def _ridge_pearl(bm, cx=0.0, cy=5.0, z0=20.68):
    # 须弥座 + 仰莲 + 宝瓶 + 摩尼珠 + 小火焰
    _box(bm, (cx, cy, z0 + 0.035), (0.55, 0.34, 0.07))
    _box(bm, (cx, cy, z0 + 0.095), (0.42, 0.26, 0.05))
    # 仰莲：8 瓣用扁球围一圈
    for k in range(8):
        a = math.tau * k / 8
        px = cx + 0.14 * math.cos(a); py = cy + 0.10 * math.sin(a)
        _sphere(bm, (px, py, z0 + 0.175), (0.075, 0.060, 0.095), 7, 4)
    _tube(bm, (cx, cy, z0 + 0.20), (cx, cy, z0 + 0.34), 0.095, 0.050, 10)
    _sphere(bm, (cx, cy, z0 + 0.36), (0.085, 0.085, 0.070), 10, 6)
    _tube(bm, (cx, cy, z0 + 0.41), (cx, cy, z0 + 0.49), 0.035, 0.060, 8)
    _sphere(bm, (cx, cy, z0 + 0.545), (0.078, 0.078, 0.078), 10, 6)
    _tube(bm, (cx, cy, z0 + 0.61), (cx, cy, z0 + 0.72), 0.045, 0.004, 7)


def _hip_row(bm, raw, lead, scale=1.0):
    for sx in (1, -1):
        for sy in (1, -1):
            pts = [(sx * x, 5.0 + sy * (y - 5.0), z) for x, y, z in raw]
            leadp = (sx * lead[0], 5.0 + sy * (lead[1] - 5.0), lead[2])
            for i, p in enumerate(pts):
                nxt = pts[i + 1] if i + 1 < len(pts) else leadp
                yaw = math.atan2(nxt[1] - p[1], nxt[0] - p[0])
                _beast(bm, p[0], p[1], p[2] - 0.015 * scale, yaw, scale, leader=False)
            yaw = math.atan2(leadp[1] - pts[-1][1], leadp[0] - pts[-1][0])
            _beast(bm, leadp[0], leadp[1], leadp[2] - 0.015 * scale, yaw, scale, leader=True)


def _scroll_finial(bm, xend, side, y, zbase, s=1.0):
    # 卷草纹头：从脊端起卷的螺旋卷云，立体管作 + 叶片背板
    p0 = (xend, y, zbase + 0.015)
    p1 = (xend + side * 0.06 * s, y, zbase + 0.20 * s)
    _tube(bm, p0, p1, 0.065 * s, 0.055 * s, 6)
    prev = p1
    for k in range(1, 15):
        t = k / 14.0
        ang = -1.75 + t * math.pi * 2.25
        r = 0.155 * s * (1.0 - 0.52 * t)
        cx = xend + side * 0.09 * s
        u = cx + side * r * math.cos(ang)
        v = zbase + 0.31 * s + r * math.sin(ang)
        p = (u, y, v)
        _tube(bm, prev, p, (0.055 - 0.038 * t) * s, (0.050 - 0.036 * t) * s, 5)
        prev = p
    _sphere(bm, prev, (0.022 * s, 0.022 * s, 0.022 * s), 6, 4)
    # 卷尾叶片背板：加固轮廓、遮住螺旋与屋脊接缝
    prof = [(0.0, 0.0), (0.30 * side, 0.00), (0.27 * side, 0.10), (0.16 * side, 0.19), (0.0, 0.17)]
    pts = [(xend + u, zbase + v) for u, v in prof]
    _prism_xz(bm, pts, y - 0.085 * s, y + 0.085 * s)


def _hall_scrolls(colname, clay):
    col = bpy.data.collections.get(colname)
    if col is None: return
    roofs = [o for o in col.objects if o.type == 'MESH' and o.name.endswith('_Roof')]
    if not roofs: return
    rp = [roofs[0].matrix_world @ v.co for v in roofs[0].data.vertices]
    zmx = max(p.z for p in rp); top = [p for p in rp if p.z > zmx - 0.22]
    if not top: return
    xmin = min(p.x for p in top); xmax = max(p.x for p in top); yc = sum(p.y for p in top) / len(top)
    bm = bmesh.new()
    _scroll_finial(bm, xmin, -1, yc, zmx - 0.02, 0.88)
    _scroll_finial(bm, xmax, +1, yc, zmx - 0.02, 0.88)
    me = bpy.data.meshes.new(colname.replace('Arch_', 'Bld_') + '_RidgeScrolls'); bm.to_mesh(me); bm.free()
    me.materials.append(clay)
    col.objects.link(bpy.data.objects.new(me.name, me))
    print('HALL_SCROLLS', colname, 'x', round(xmin, 2), round(xmax, 2), 'z', round(zmx, 2), 'verts', len(me.vertices))


def build_ridge_ornaments(col, clay):
    col = bpy.data.collections.get('Arch_Tower')
    if col is None: return
    if not any(o.name.endswith('_Roof') for o in col.objects): return
    bm = bmesh.new()
    # 顶层正脊两端鸱吻（实测正脊端 x=±6.30，脊顶 z=20.66）
    _chiwen(bm, 6.28, +1, 5.0, 20.64)
    _chiwen(bm, -6.28, -1, 5.0, 20.64)
    _ridge_pearl(bm, 0.0, 5.0, 20.68)
    # 顶层四条戗脊：按实测坡线从 x≈8.2 到角部 x≈10.3 布置 5 兽 + 仙人
    raw = [(8.25, 0.83, 17.30), (8.72, 0.40, 17.31), (9.19, -0.07, 17.34),
           (9.53, -0.40, 17.38), (9.85, -0.74, 17.43)]
    lead = (10.18, -1.08, 17.49)
    _hip_row(bm, raw, lead, 1.0)
    # 中层与底层檐口戗脊（实测角部 x≈10.38，z≈11.77 / 7.69）：较小比例的走兽 + 仙人
    raw_mid = [(8.78, 0.32, 11.83), (9.20, -0.08, 11.81), (9.68, -0.57, 11.79), (10.08, -0.96, 11.78)]
    lead_mid = (10.36, -1.24, 11.77)
    _hip_row(bm, raw_mid, lead_mid, 0.72)
    raw_gnd = [(8.78, 0.32, 7.75), (9.20, -0.08, 7.73), (9.68, -0.57, 7.71), (10.08, -0.96, 7.70)]
    lead_gnd = (10.36, -1.24, 7.69)
    _hip_row(bm, raw_gnd, lead_gnd, 0.72)
    me = bpy.data.meshes.new('楼阁_jiangnan_3_RidgeOrnaments'); bm.to_mesh(me); bm.free()
    me.materials.append(clay)
    ob = bpy.data.objects.new('楼阁_jiangnan_3_RidgeOrnaments', me); col.objects.link(ob)
    print('RIDGE_ORNAMENTS verts', len(me.vertices), 'polys', len(me.polygons))
    _hall_scrolls('Arch_LeftHall', clay)
    _hall_scrolls('Arch_RightHall', clay)