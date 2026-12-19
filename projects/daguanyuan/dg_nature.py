# -*- coding: utf-8 -*-
"""大观园山水骨架：地形起伏、沁芳水系、曲径、太湖石数字堆叠、远山。"""
import bpy, bmesh, math
from mathutils import Vector, noise as mnoise
from dg_core import (mesh_obj, box, cyl, tube, inst_obj, register_tpl, get_coll, STATS, rng, _bsdf, _set)

PI = math.pi

# ---------------- 水系定义（论文：以水为骨） ----------------
LAKES = [
    # cx, cy, rx, ry, rot   (沁芳湖 / 藕香榭湖 / 西汀小塘 / 溪尾潭)
    (2.0, 16.0, 22.0, 11.5, -0.12),
    (-34.0, 44.0, 12.0, 7.6, 0.10),
    (-68.0, 22.0, 5.8, 6.0, 0.20),
    (29.0, -17.0, 3.4, 2.2, -0.30),
]
STREAMS = [
    # (points, width)
    ([(-6, 49), (-2, 38), (-8, 28), (-8, 22)], 4.6),                                      # 北溪
    ([(-34, 45), (-26, 41), (-18, 32), (-12, 24), (-8, 21)], 3.6),                        # 藕香榭—沁芳湖
    ([(-18, 12), (-25, 4), (-26, -4), (-28, -11), (-36, -12), (-46, -11), (-56, -9), (-63, -3), (-66, 5), (-67, 14), (-68, 18)], 3.0),  # 西溪—潇湘馆南
    ([(20, 14), (32, 11.5), (42, 12), (50, 14), (56, 21)], 3.4),                          # 东溪
    ([(-28, -11), (-20, -11.5), (-12, -10), (-6, -9), (0, -8.2), (8, -9), (16, -11), (22, -14), (28, -17)], 5.2),  # 沁芳溪（正门下横溪）
]
WATER_Z = -0.34
WATER_M = {}


def n2(x, y, sc=1.0, seed=0.0):
    return mnoise.noise(Vector((x * sc + seed * 13.7, y * sc - seed * 7.3, seed * 3.17)))


def smoothstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def _seg_dist(px, py, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay
    wx, wy = px - ax, py - ay
    L2 = vx * vx + vy * vy
    t = 0.0 if L2 < 1e-9 else max(0.0, min(1.0, (wx * vx + wy * vy) / L2))
    dx, dy = px - (ax + vx * t), py - (ay + vy * t)
    return math.hypot(dx, dy)


def water_metric(x, y):
    w = 0.20 * n2(x, y, 0.10, 3.0) + 0.08 * n2(x, y, 0.35, 7.0)
    m = -1e9
    for (cx, cy, rx, ry, rot) in LAKES:
        c, s = math.cos(rot), math.sin(rot)
        dx, dy = x - cx, y - cy
        lx, ly = dx * c + dy * s, -dx * s + dy * c
        d = 1.0 - math.sqrt((lx / rx) ** 2 + (ly / ry) ** 2)
        m = max(m, d + w * 0.55)
    for pts, wd in STREAMS:
        md = 1e9
        for i in range(len(pts) - 1):
            d = _seg_dist(x, y, pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1])
            if d < md:
                md = d
        m = max(m, 1.0 - md / (wd * 0.5) + w * 0.35)
    return m


def terrain_info(x, y):
    """返回 (地表高度, 水体度量, 无水陆地基准高度)。"""
    m = water_metric(x, y)
    land = 0.08 + 0.30 * n2(x, y, 0.048, 1.0) + 0.10 * n2(x, y, 0.21, 2.0)
    # 大观楼台地
    land += 3.45 * math.exp(-((x - 0.0) / 27.0) ** 2 - ((y - 66.0) / 14.5) ** 2)
    # 蘅芜苑缓坡
    land += 0.95 * math.exp(-((x - 48.0) / 19.0) ** 2 - ((y - 40.0) / 15.0) ** 2)
    # 稻香村坡地
    land += 0.75 * math.exp(-((x + 61.0) / 22.0) ** 2 - ((y - 54.0) / 18.0) ** 2)
    # 潇湘馆低台
    land += 0.35 * math.exp(-((x + 48.0) / 16.0) ** 2 - ((y - 2.0) / 16.0) ** 2)
    # 北面远坡（园墙外的山势）
    if y > 82:
        t = (y - 82.0) / 34.0
        land += t * t * 14.0 * (0.62 + 0.38 * n2(x, y, 0.028, 5.0)) + t * 2.0 * n2(x, y, 0.09, 6.0)
    # 东西两侧缓坡
    ax = abs(x)
    if ax > 78:
        t = (ax - 78.0) / 50.0
        land += t * t * 5.0 * (0.6 + 0.4 * n2(x, y, 0.04, 8.0))
    w = smoothstep(0.0, 0.46, m)
    z = land * (1.0 - w) + (-2.05) * w
    return z, m, land


def ground_z(x, y):
    return terrain_info(x, y)[0]


def is_water(x, y):
    return water_metric(x, y) > 0.12


# ---------------- 地形网格与水 ----------------
def terrain_mat():
    mat = bpy.data.materials.new('terrain_relief')
    mat.use_nodes = True
    nt = mat.node_tree; bsdf = _bsdf(mat)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.4; nz.inputs['Detail'].default_value = 8.0; nz.inputs['Roughness'].default_value = 0.62
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.32; ramp.color_ramp.elements[0].color = (0.62, 0.62, 0.56, 1)
    ramp.color_ramp.elements[1].position = 0.68; ramp.color_ramp.elements[1].color = (1.15, 1.08, 0.92, 1)
    nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac'])
    mx = nt.nodes.new('ShaderNodeMixRGB'); mx.blend_type = 'MULTIPLY'; mx.inputs['Fac'].default_value = 1.0
    nt.links.new(vc.outputs['Color'], mx.inputs['Color1']); nt.links.new(ramp.outputs['Color'], mx.inputs['Color2'])
    nt.links.new(mx.outputs['Color'], bsdf.inputs['Base Color'])
    _set(bsdf, ['Roughness'], 0.93); _set(bsdf, ['Specular IOR Level', 'Specular'], 0.08)
    nz2 = nt.nodes.new('ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value = 7.0; nz2.inputs['Detail'].default_value = 6.0
    nt.links.new(tc.outputs['Object'], nz2.inputs['Vector'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.30; bp.inputs['Distance'].default_value = 0.25
    nt.links.new(nz2.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


def build_terrain(M, coll):
    X0, X1, Y0, Y1 = -118.0, 118.0, -108.0, 132.0
    nx, ny = 178, 180
    verts, cols = [], []
    for j in range(ny):
        y = Y0 + (Y1 - Y0) * j / (ny - 1)
        for i in range(nx):
            x = X0 + (X1 - X0) * i / (nx - 1)
            z, m, land = terrain_info(x, y)
            verts.append((x, y, z))
            # 顶点色：水底深墨、岸线湿石、低地苔青、高地赭石、北坡青灰
            if z < WATER_Z - 0.05:
                c = (0.028, 0.040, 0.040)
            else:
                h01 = smoothstep(0.3, 7.0, z)
                moss = (0.046, 0.066, 0.048)   # 苔青
                ochre = (0.155, 0.132, 0.092)  # 赭石
                sand = (0.112, 0.112, 0.092)   # 近水湿砂
                wet = 1.0 - smoothstep(0.0, 0.75, z)
                c = [moss[k] * (1 - h01) + ochre[k] * h01 for k in range(3)]
                c = [c[k] * (1 - wet * 0.55) + sand[k] * (wet * 0.55) for k in range(3)]
                v = 0.74 + 0.42 * n2(x, y, 0.12, 11.0)
                c = tuple(max(0.0, min(1.0, v_ * v)) for v_ in c)
            cols.append(c)
    faces = []
    for j in range(ny - 1):
        for i in range(nx - 1):
            a = j * nx + i; b = a + 1; c = a + nx + 1; d = a + nx
            faces.append((a, b, c, d))
    mat = terrain_mat()
    ob = mesh_obj('Terrain', verts, faces, mat, coll, smooth=True)
    me = ob.data
    ca = me.color_attributes.new(name='Col', type='BYTE_COLOR', domain='CORNER')
    for li, loop in enumerate(me.loops):
        c = cols[loop.vertex_index]
        ca.data[li].color = (c[0], c[1], c[2], 1.0)
    # 水面：细分起伏网格（细波纹扰动法线），镜面反射被水波打碎成波光
    wx0, wx1, wy0, wy1, ws = -48.0, 42.0, -26.0, 58.0, 0.38
    wnx = int((wx1 - wx0) / ws) + 1; wny = int((wy1 - wy0) / ws) + 1
    wv = []; wf = []
    for j in range(wny):
        y = wy0 + (wy1 - wy0) * j / (wny - 1)
        for i in range(wnx):
            x = wx0 + (wx1 - wx0) * i / (wnx - 1)
            dz = (0.022 * math.sin(0.9 * x + 0.55 * y + 1.3) + 0.016 * math.sin(1.7 * x - 1.1 * y + 0.4)
                  + 0.018 * math.sin(0.5 * x + 1.3 * y) + 0.010 * math.sin(2.6 * x + 2.1 * y))
            wv.append((x, y, WATER_Z + dz))
    for j in range(wny - 1):
        for i in range(wnx - 1):
            a = j * wnx + i; b = a + 1; c = a + wnx + 1; d = a + wnx
            wf.append((a, b, c, d))
    mesh_obj('Water_plane', wv, wf, M['water'], coll, smooth=True)
    # 外圈暗色地台，接住远处雾
    ov = [(-600, -600, -0.8), (600, -600, -0.8), (600, 600, -0.8), (-600, 600, -0.8)]
    mesh_obj('Outer_ground', ov, [(0, 1, 2, 3)], M['soil'], coll)


# ---------------- 曲径（论文：沿水探索性曲径，忌直忌对称） ----------------
def _catmull(pts, step=1.2):
    out = []
    P = [pts[0]] + list(pts) + [pts[-1]]
    for i in range(len(P) - 3):
        p0, p1, p2, p3 = P[i], P[i + 1], P[i + 2], P[i + 3]
        n = max(2, int(math.dist(p1, p2) / step))
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((x, y))
    out.append(pts[-1])
    return out


def path_ribbon(name, pts, width, M, coll, mat=None, step=1.2, lift=0.055, skip_water=False):
    mat = mat or M['pave']
    dense = _catmull(pts, step)
    L, R, C = [], [], []
    for i, (x, y) in enumerate(dense):
        if i == 0:
            dx, dy = dense[1][0] - x, dense[1][1] - y
        elif i == len(dense) - 1:
            dx, dy = x - dense[i - 1][0], y - dense[i - 1][1]
        else:
            dx, dy = dense[i + 1][0] - dense[i - 1][0], dense[i + 1][1] - dense[i - 1][1]
        dl = math.hypot(dx, dy) or 1.0
        nx_, ny_ = -dy / dl, dx / dl
        hw = width / 2.0 * (1.0 + 0.10 * n2(x, y, 0.3, 21.0))
        lx, ly = x + nx_ * hw, y + ny_ * hw
        rx, ry = x - nx_ * hw, y - ny_ * hw
        zc = max(terrain_info(x, y)[0], terrain_info(lx, ly)[0], terrain_info(rx, ry)[0])
        L.append((lx, ly, zc + lift)); R.append((rx, ry, zc + lift)); C.append((x, y, zc))
    verts, faces = [], []
    for i in range(len(dense)):
        verts.append(L[i]); verts.append(R[i])
    for i in range(len(dense) - 1):
        a = i * 2
        faces.append((a, a + 1, a + 3, a + 2))
    ob = mesh_obj(name, verts, faces, mat, coll, smooth=True)
    # 路缘压石（深一档的窄边）
    for side, arr in ((1, L), (-1, R)):
        ev, ef = [], []
        for i in range(len(dense)):
            px, py, pz = arr[i]
            cx_, cy_, _ = C[i]
            dx, dy = px - cx_, py - cy_
            dl = math.hypot(dx, dy) or 1.0
            ex, ey = px + dx / dl * 0.16, py + dy / dl * 0.16
            ix, iy = px - dx / dl * 0.04, py - dy / dl * 0.04
            ev.append((ix, iy, pz + 0.012)); ev.append((ex, ey, pz - 0.02))
        for i in range(len(dense) - 1):
            a = i * 2
            ef.append((a, a + 1, a + 3, a + 2))
        mesh_obj(f'{name}_curb{side}', ev, ef, M['stone_wall'], coll, smooth=True)
    return dense


def plaza(name, cx, cy, w, d, M, coll, rot=0.0, mat=None):
    mat = mat or M['pave']
    z = max(terrain_info(cx + dx, cy + dy)[0] for dx in (-w / 2, 0, w / 2) for dy in (-d / 2, 0, d / 2)) + 0.085
    box(name, cx, cy, z - 0.12, w, d, 0.12, mat, coll, rot=rot)
    return z


# ---------------- 太湖石数字堆叠（Digital Stacking 简化：约束高度场 + 由大到小层叠） ----------------
ROCK_TPL = []


def _make_rock_mesh(seed, kind='ico', mat=None, moss=False):
    rr = __import__('random').Random(seed)
    bm = bmesh.new()
    if kind == 'torus':
        Rmaj, rmin, nseg, nring = 0.50, 0.27, 20, 10
        vs = []
        for i in range(nseg):
            a = 2 * PI * i / nseg
            for j in range(nring):
                b = 2 * PI * j / nring
                rad = Rmaj + rmin * math.cos(b) * (1 + 0.35 * math.sin(a * 2 + seed))
                x = rad * math.cos(a); y = rad * math.sin(a) * 0.70; z = rmin * math.sin(b) * 1.55
                nz_ = 1.0 + 0.16 * n2(x * 2.2 + seed, y * 2.2, 1.0, seed + 0.3) + 0.08 * n2(x * 5 + seed, z * 5, 1.0, seed + 0.7)
                vs.append(bm.verts.new((x * nz_, y * nz_, z * nz_)))
        for i in range(nseg):
            i2 = (i + 1) % nseg
            for j in range(nring):
                j2 = (j + 1) % nring
                bm.faces.new((vs[i * nring + j], vs[i2 * nring + j], vs[i2 * nring + j2], vs[i * nring + j2]))
    else:
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
    bm.verts.ensure_lookup_table()
    cav = []
    for k in range(rr.randint(3, 5)):
        a = rr.uniform(0, 2 * PI); b_ = rr.uniform(-0.3, 0.85)
        c = Vector((math.cos(a) * math.cos(b_), math.sin(a) * math.cos(b_), math.sin(b_)))
        cav.append((c, rr.uniform(0.40, 0.58), rr.uniform(0.15, 0.23)))
    for v in bm.verts:
        p = v.co.copy()
        d = p.normalized()
        # 太湖石：低频圆厚体量 + 中频溶蚀起伏 + 少量棱脊，不再用强脊线尖刺
        low = n2(p.x * 1.25 + seed, p.y * 1.25, 1.0, seed + 3)
        med = n2(p.x * 2.9 + seed, p.y * 2.9, 1.0, seed + 4)
        rid2 = 1.0 - abs(n2(p.x * 3.8, p.y * 3.8 + seed, 1.0, seed + 1))
        disp = 0.20 * low + 0.12 * med + 0.11 * (rid2 ** 2.2)
        p *= (0.96 + disp)
        # 溶蚀孔洞（更深的凹窝，形成透漏与阴阳面）
        for (c, depth, sig) in cav:
            ang = d.angle(c) if d.length > 0 else 0
            p -= p.normalized() * depth * math.exp(-(ang / (sig * 1.15)) ** 2) * 1.05
        taper = 1.0 - 0.22 * max(0.0, p.z)
        p.x *= 0.72 * taper; p.y *= 0.60 * taper; p.z *= 0.90
        if p.z < -0.56:
            p.z = -0.56 + (p.z + 0.56) * 0.22
        v.co = p
    me = bpy.data.meshes.new('rock_tpl')
    bm.to_mesh(me); bm.free()
    if mat is not None:
        me.materials.append(mat)
    for poly in me.polygons:
        poly.use_smooth = True
    return me


def init_rock_templates(M):
    global ROCK_TPL
    ROCK_TPL = []
    for k in range(7):
        moss = k >= 5
        mat = M['rock_moss'] if moss else (M['rock_dark'] if k == 4 else M['rock'])
        kind = 'torus' if k in (2, 5) else 'ico'
        ROCK_TPL.append(_make_rock_mesh(100 + k * 17, kind, mat, moss))


def _rock_inst(name, x, y, z, s, coll, variant=None, rot_z=None, lean=(0, 0), sy=None):
    v = rng.randrange(len(ROCK_TPL)) if variant is None else variant % len(ROCK_TPL)
    rz = rng.uniform(0, 2 * PI) if rot_z is None else rot_z
    leanx = rng.uniform(-0.22, 0.22) + lean[0]; leany = rng.uniform(-0.22, 0.22) + lean[1]
    sz = s if sy is None else sy
    return inst_obj(name, ROCK_TPL[v], (x, y, z), (s, sy if sy is not None else s * rng.uniform(0.8, 1.1), s * rng.uniform(0.85, 1.15)),
                    (leanx, leany, rz), coll)


def stack_mound(name, cx, cy, rx, ry, peaks, coll, layers=12, fill=0.66, base_z=None, cave=None, seed=1, big_first=True, layer_step=0.62):
    """按高度场约束层叠太湖石：先大后小、层间压叠、留洞与曲径。"""
    global rng
    rr = __import__('random').Random(3000 + seed * 31)
    old_rng = rng; rng = rr
    z0 = ground_z(cx, cy) if base_z is None else base_z

    def hfield(x, y):
        h = -1e9
        for (px, py, ph, pr) in peaks:
            d2 = ((x - px) / pr) ** 2 + ((y - py) / (pr * 0.82)) ** 2
            h = max(h, ph * math.exp(-d2 * 1.15) * (1.0 - 0.12 * d2))
        edge = 1.0 - ((x / rx) ** 2 + (y / ry) ** 2)
        if edge <= 0:
            return 0.0
        return max(0.0, h) * smoothstep(0.0, 0.35, edge) + 0.35 * smoothstep(0.0, 0.35, edge)

    # 层叠：自下而上，每层抖动格点
    step = max(rx, ry) / 4.6
    count = 0
    for il in range(layers):
        lz = 0.35 + il * layer_step
        # 每层选石头尺寸：底部大、上部小
        base_s = (1.02 - 0.44 * il / max(1, layers - 1)) * (0.85 + 0.3 * (rx / 10.0))
        gx0, gy0 = -rx, -ry
        nyc = int(2 * ry / step) + 1; nxc = int(2 * rx / step) + 1
        for iy in range(nyc):
            for ix in range(nxc):
                jx = (ix + 0.5) * step - rx + rr.uniform(-0.46, 0.46) * step
                jy = (iy + 0.5) * step - ry + rr.uniform(-0.46, 0.46) * step
                if (jx / rx) ** 2 + (jy / ry) ** 2 > 0.98:
                    continue
                H = hfield(jx, jy)
                if H < lz + 0.15:
                    continue
                if rr.random() > fill:
                    continue
                # 洞/通道留白：中心通道不放石头（拱顶另加过梁石）
                if cave is not None:
                    cxm, cyv, cw, ch = cave[0], cave[1], cave[2], cave[3]
                    if abs(jx - cxm) < cw and abs(jy - cyv) < 5.0 and lz < ch:
                        continue
                s = base_s * rr.uniform(0.72, 1.26)
                # 顶部收尖：越靠顶尺寸越小
                s *= 0.72 + 0.42 * (1 - min(1.0, lz / max(1.0, max(p[2] for p in peaks))))
                zc = z0 + lz + s * 0.35 - 0.30 * s
                # 向峰心微倾
                wx_, wy_ = cx + jx, cy + jy
                lean = leany = 0.0
                _rock_inst(f'{name}_r{count}', wx_, wy_, zc, s, coll, lean=(lean, leany))
                count += 1
    # 顶部压峰石：几块竖立的瘦石
    if big_first:
        for k, (px, py, ph, pr) in enumerate(peaks[:3]):
            wx_, wy_ = cx + px, cy + py
            _rock_inst(f'{name}_peak{k}', wx_, wy_, z0 + ph * 0.72, 0.62 + 0.16 * pr, coll, variant=(k * 3) % len(ROCK_TPL), lean=(0.05, 0.04))
            _rock_inst(f'{name}_peakb{k}', wx_ + 0.5, wy_ - 0.3, z0 + ph * 0.60, 0.5, coll, variant=(k * 3 + 1) % len(ROCK_TPL), lean=(-0.08, 0.05))
    if cave is not None:
        # 洞顶过梁大石：横跨通道形成天然石门
        cxm, cyv, cw, ch = cave[0], cave[1], cave[2], cave[3]
        for k, (ox, oy, oz, sx, sy) in enumerate([
            (0.0, 0.0, ch + 0.15, 1.75, 1.05), (-0.9, 0.7, ch + 0.55, 1.25, 0.9),
            (0.9, -0.6, ch + 0.5, 1.15, 0.85), (0.1, 1.6, ch + 0.35, 1.35, 0.95),
            (-0.2, -1.7, ch + 0.3, 1.40, 1.0), (0.35, 2.4, ch + 0.75, 1.1, 0.8)]):
            _rock_inst(f'{name}_lintel{k}', cx + cxm + ox, cy + cyv + oy, z0 + oz, sx, coll, variant=2 if k % 2 == 0 else 0, sy=sy, lean=(0.0, 0.0))
    rng = old_rng
    return count


def shore_rocks(name, coll, n=150, seed=5):
    """沿水岸散布的驳岸石（含半浸水石），参考自然水岸。"""
    rr = __import__('random').Random(seed)
    placed = 0; tries = 0
    while placed < n and tries < n * 30:
        tries += 1
        x = rr.uniform(-66, 66); y = rr.uniform(-52, 64)
        m = water_metric(x, y)
        if not (0.02 < m < 0.22):
            continue
        # 近景左下角留空水域：避免黑石顶在镜头角落挡水景（第四轮主镜构图）
        if 14.2 < x < 21.0 and 7.5 < y < 11.2:
            continue
        s = rr.uniform(0.32, 0.95) * (1.0 + 0.5 * max(0, m))
        z = ground_z(x, y) + s * rr.uniform(0.02, 0.22) - 0.15
        _rock_inst(f'{name}_{placed}', x, y, z, s, coll, variant=(5 + placed) % len(ROCK_TPL) if rr.random() < 0.55 else rr.randrange(5))
        placed += 1
    return placed


def rocks_cluster(name, cx, cy, coll, n=12, spread=4.5, size=(0.5, 1.4), moss_ratio=0.5, z_fn=None):
    for k in range(n):
        ang = rng.uniform(0, 2 * PI); r = rng.uniform(0, spread)
        x = cx + math.cos(ang) * r; y = cy + math.sin(ang) * r
        s = rng.uniform(*size) * (1.0 - 0.45 * r / max(spread, 0.1))
        z = (z_fn(x, y) if z_fn else ground_z(x, y)) + s * 0.18
        _rock_inst(f'{name}_{k}', x, y, z, s, coll, variant=5 + (k % 2) if rng.random() < moss_ratio else rng.randrange(5))


def mist_cards(M, coll):
    """低空岚雾片：透明渐变 + 噪声撕裂，叠在湖面、园墙与远山之间。"""
    mat = bpy.data.materials.new('mist_haze')
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    # 底浓顶淡
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.clamp = True
    mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 0.92
    mr.inputs['To Min'].default_value = 0.42; mr.inputs['To Max'].default_value = 0.0
    nt.links.new(sep.outputs['Z'], mr.inputs['Value'])
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.55, 0.55, 1.3)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.18; nz.inputs['Detail'].default_value = 4.0
    nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].position = 0.38; cr.color_ramp.elements[0].color = (0, 0, 0, 1)
    cr.color_ramp.elements[1].position = 0.72; cr.color_ramp.elements[1].color = (1, 1, 1, 1)
    nt.links.new(nz.outputs['Fac'], cr.inputs['Fac'])
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
    nt.links.new(mr.outputs[0], mul.inputs[0]); nt.links.new(cr.outputs['Color'], mul.inputs[1])
    nt.links.new(mul.outputs[0], bsdf.inputs['Alpha'])
    bsdf.inputs['Base Color'].default_value = (0.32, 0.40, 0.38, 1)
    bsdf.inputs['Roughness'].default_value = 1.0
    bsdf.inputs['Specular IOR Level'].default_value = 0.0
    bsdf.inputs['Emission Color'].default_value = (0.36, 0.46, 0.43, 1)
    bsdf.inputs['Emission Strength'].default_value = 0.42
    nt.links.new(bsdf.outputs[0], out.inputs['Surface'])
    # 雾片：底部贴近水面/地面，竖直朝南
    cards = [
        (-16, 0, 34, 5.0, 0.12, 0.40),   # 沁芳湖南侧薄雾
        (2, 34, 70, 8.0, 0.02, 0.52),    # 湖后/大观楼前
        (-20, 52, 110, 11.0, 0.0, 0.68), # 大观楼两侧与山脚
        (10, 79, 170, 16.0, -0.5, 0.9),  # 北墙外山岚
        (-58, 44, 70, 9.0, 0.0, 0.60),   # 稻香村/藕香榭外
        (54, 28, 60, 8.0, 0.0, 0.5),     # 蘅芜苑侧
        (0, -45, 60, 5.5, -0.2, 0.34),   # 翠嶂后
        (-70, 5, 55, 8.0, 0.0, 0.52),
        (72, 5, 55, 8.0, 0.0, 0.52),
    ]
    for i, (x, y, w, h, z0, strength) in enumerate(cards):
        vs = [(x - w / 2, y, z0), (x + w / 2, y, z0), (x + w / 2, y, z0 + h), (x - w / 2, y, z0 + h)]
        ob = mesh_obj(f'MistCard_{i}', vs, [(0, 1, 2, 3)], mat, coll, smooth=False)
        ob.visible_shadow = False


def build_paths(M, coll):
    P = path_ribbon
    # 正门 → 翠嶂石洞 → 沁芳桥南
    P('path_axis_s', [(0, -72), (0, -64), (0, -55), (0, -47), (0, -39), (0, -30), (0, -22), (0, -14.6)], 3.4, M, coll, mat=M['pave_wet'])
    # 沁芳桥北 → 分岔广场
    P('path_axis_n', [(0, -1.4), (0, 0.5), (3.6, 0.3)], 3.0, M, coll)
    # 东线：怡红院（沁芳溪北岸）
    P('path_east', [(4, 0.2), (12, 0.0), (22, -4), (32, -8), (40, -16), (44, -23.5)], 3.0, M, coll)
    # 东北线：小桥 → 蘅芜苑
    P('path_ne_s', [(6, 0.2), (18, -2), (28, 4), (34, 10.4)], 2.7, M, coll)
    P('path_ne_n', [(37.4, 18.2), (41, 23), (45, 27), (48, 27.6)], 2.7, M, coll)
    # 西线：潇湘馆东墙月洞门
    P('path_west', [(2, 0.8), (-8, 1.4), (-18, 1.0), (-27, 2.0), (-33, 3.2), (-37, 3.6)], 2.9, M, coll)
    # 北线：绕沁芳湖西岸 → 大观楼
    P('path_north', [(2, 0.8), (-8, 1.4), (-17, 3.0), (-22, 7.0), (-26.5, 13.0), (-27.0, 20.0), (-23, 27), (-17, 32), (-10, 38), (-2, 46), (0, 51), (0, 53.2)], 3.1, M, coll)
    # 东岸：秋爽斋
    # 东岸石板路拆为两段：跳过主镜左下近景（原 (14,3)-(15.5,10) 石板在画面左下角形成突兀斜板）
    P('path_lake_east', [(4, 0.2), (10, -2), (13.2, 1.6)], 2.6, M, coll)
    P('path_lake_east_n', [(17.2, 14.0), (18, 18), (22, 27), (24, 36), (24, 39.6)], 2.6, M, coll)
    # 稻香村线
    P('path_daoxiang', [(-10, 38), (-16, 50), (-28, 55.5), (-43, 57), (-53, 56.7), (-57.5, 56.6)], 2.6, M, coll)
    # 藕香榭支路
    P('path_ouxiang', [(-17, 32), (-21, 32), (-24.8, 32.8)], 2.3, M, coll)
    # 芦雪广支路
    P('path_luxue', [(-41, 57), (-41.5, 55.2), (-41.0, 54.4)], 1.9, M, coll)
    # 紫菱洲支路
    P('path_ziling', [(-26.5, 13.0), (-25.2, 14.3), (-23.6, 15.0)], 1.9, M, coll)
    # 潇湘馆院内
    P('path_xiaoxiang_in', [(-37.0, 3.6), (-40.5, 4.0), (-43.5, 6.2), (-45.5, 9.2), (-48, 11.3)], 1.8, M, coll)
    # 怡红院院内
    P('path_yihong_in', [(44, -25.0), (44, -21), (44, -17), (44, -13.6)], 2.8, M, coll)
    P('path_yihong_w', [(44, -21), (40, -19), (38.4, -14.2)], 1.5, M, coll)
    P('path_yihong_e', [(44, -21), (48, -19), (49.6, -14.2)], 1.5, M, coll)
    # 蘅芜苑院内绕石屏
    P('path_hengwu_w', [(48, 31.5), (45.0, 33.5), (42.5, 36.5), (44.5, 40.0), (48, 42.2)], 1.6, M, coll)
    P('path_hengwu_e', [(48, 31.5), (51.0, 33.5), (53.5, 36.5), (51.5, 40.0), (48, 42.2)], 1.6, M, coll)
    # 稻香村院内
    P('path_daoxiang_in', [(-57.5, 57.0), (-58.5, 58.6), (-60.5, 60.4), (-62, 61.5)], 1.8, M, coll)
    # 秋爽斋院内
    P('path_qiushuang_in', [(24, 40), (24, 45.2)], 2.0, M, coll)
    # 广场
    plaza('plaza_gate', 0, -67.0, 12, 6.0, M, coll)
    plaza('plaza_fork', 3.8, 0.0, 6.2, 4.0, M, coll)
    plaza('plaza_yihong', 44, -24.2, 9, 4.6, M, coll)
    plaza('plaza_xiaoxiang', -37, 3.6, 6.2, 6.0, M, coll)
    plaza('plaza_hengwu', 48, 27.6, 8, 4.6, M, coll)
    plaza('plaza_daoxiang', -57.5, 55.8, 6.8, 4.2, M, coll)
    plaza('plaza_ouxiang', -24.8, 32.6, 5.2, 3.8, M, coll)
    plaza('plaza_qiushuang', 24, 39.4, 6, 3.8, M, coll)


def build_far_mountains(M, coll):
    """北/东/西三面远山剪影，层叠入雾。"""
    def ridge(name, y_base, depth, x0, x1, hmax, seed, mat):
        nx, ny = 56, 8
        verts = []
        for j in range(ny):
            t = j / (ny - 1)
            y = y_base + depth * t
            for i in range(nx):
                x = x0 + (x1 - x0) * i / (nx - 1)
                # 山脊线：多峰 + 噪声；向背面下降
                env = math.sin(PI * min(1.0, max(0.0, t * 1.15))) ** 0.8
                hline = 0.45 + 0.55 * (0.5 + 0.5 * n2(x, y_base * 0.01, 0.012, seed)) + 0.35 * abs(n2(x, y_base * 0.01, 0.03, seed + 2))
                hline += 0.5 * math.exp(-((x - 12) / 42.0) ** 2) + 0.35 * math.exp(-((x + 70) / 36.0) ** 2) + 0.3 * math.exp(-((x - 90) / 40.0) ** 2)
                z = -1.0 + hmax * hline * env + 0.6 * n2(x, y, 0.05, seed + 4) * env
                verts.append((x, y, z))
        faces = []
        for j in range(ny - 1):
            for i in range(nx - 1):
                a = j * nx + i
                faces.append((a, a + 1, a + nx + 1, a + nx))
        mesh_obj(name, verts, faces, mat, coll, smooth=True)
    ridge('FarRidge_1', 118, 48, -190, 190, 18, 21, M['mountain'])
    ridge('FarRidge_2', 168, 55, -260, 260, 30, 22, M['mountain'])
    ridge('FarRidge_3', 218, 65, -330, 330, 44, 23, M['mountain'])
    # 东西远丘
    def side_hill(name, x_base, depth, y0, y1, hmax, seed, sign):
        nx, ny = 8, 40
        verts = []
        for j in range(ny):
            y = y0 + (y1 - y0) * j / (ny - 1)
            for i in range(nx):
                t = i / (nx - 1)
                x = x_base + sign * depth * t
                env = math.sin(PI * min(1.0, t)) ** 0.85
                h = 0.4 + 0.6 * (0.5 + 0.5 * n2(x * 0.01, y, 0.02, seed)) + 0.25 * math.exp(-((y + 10) / 40.0) ** 2)
                verts.append((x, y, -1.0 + hmax * h * env))
        faces = []
        for j in range(ny - 1):
            for i in range(nx - 1):
                a = j * nx + i
                faces.append((a, a + nx, a + nx + 1, a + 1))
        mesh_obj(name, verts, faces, M['mountain'], coll, smooth=True)
    side_hill('WestHill', -100, 60, -120, 130, 20, 31, -1)
    side_hill('EastHill', 100, 60, -120, 130, 20, 32, 1)
