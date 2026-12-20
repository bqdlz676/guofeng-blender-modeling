# -*- coding: utf-8 -*-
"""大观园全场景整修（v9）：重造画舫（弧面木壳+高模厅堂舱体+寻杖栏杆+宫灯+船橹）、
重造荷塘（圆盾荷叶无裂口/真叶脉贴图与法线/真实花叶比例/花苞莲蓬老叶浮瓣）、
补青石驳岸与月洞门下水埠、墙头垂藤、粉墙基座植被与太湖石、近景汉白玉栏杆与垂枝、主亭匾额缩位。"""
import bpy, bmesh, os, math, random, numpy as np
from mathutils import Vector, Matrix, Quaternion
ROOT = os.path.dirname(os.path.abspath(__file__)); PROC = os.path.join(ROOT, 'assets_proc')
coll = bpy.context.scene.collection
rng = random.Random(20261221)
WZ = -0.340
BZ = 0.0

def ensure_mat(name, uv=False):
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
    if uv:
        m['mi_uv'] = 1
    return m

# ---------------------------------------------------------------- 基础网格构造器
class MB:
    def __init__(self):
        self.v = []; self.f = []; self.uv = []
    def face(self, pts, uv=None):
        b = len(self.v)
        for p in pts: self.v.append((float(p[0]), float(p[1]), float(p[2])))
        self.f.append(tuple(range(b, b + len(pts))))
        if uv is not None: self.uv.append(list(uv))
        else: self.uv.append([(0.0, 0.0)] * len(pts))
    def quad(self, p0, p1, p2, p3, uv=None): self.face([p0, p1, p2, p3], uv)
    def tri(self, p0, p1, p2, uv=None): self.face([p0, p1, p2], uv)
    def add_tube(self, pts, radii, seg=8, caps=True):
        n = len(pts); P = [Vector(p) for p in pts]
        if not isinstance(radii, (list, tuple)): radii = [radii] * n
        rings = []
        for i in range(n):
            if i == 0: tan = (P[1] - P[0])
            elif i == n - 1: tan = (P[-1] - P[-2])
            else: tan = (P[i + 1] - P[i - 1])
            if tan.length < 1e-8: tan = Vector((0, 0, 1))
            tan.normalize()
            ref = Vector((0, 0, 1)) if abs(tan.z) < 0.92 else Vector((0, 1, 0))
            side = tan.cross(ref); side.normalize()
            up = side.cross(tan); up.normalize()
            ring = []
            for k in range(seg):
                a = 2 * math.pi * k / seg
                ring.append(P[i] + side * (math.cos(a) * radii[i]) + up * (math.sin(a) * radii[i]))
            rings.append(ring)
        b0 = len(self.v)
        for ring in rings:
            self.v.extend((float(p.x), float(p.y), float(p.z)) for p in ring)
        for i in range(n - 1):
            a = b0 + i * seg; b = a + seg
            for k in range(seg):
                k2 = (k + 1) % seg
                self.f.append((a + k, a + k2, b + k2, b + k)); self.uv.append([(0, 0)] * 4)
        if caps:
            for ring_i, rev in [(0, True), (n - 1, False)]:
                c = P[ring_i]; ci = len(self.v); self.v.append((c.x, c.y, c.z))
                base = b0 + ring_i * seg
                for k in range(seg):
                    k2 = (k + 1) % seg
                    if rev: self.f.append((ci, base + k2, base + k))
                    else: self.f.append((ci, base + k, base + k2))
                    self.uv.append([(0, 0)] * 3)
    def add_sphere(self, center, r, scale=(1, 1, 1), seg=12, rings=7):
        c = Vector(center); b0 = len(self.v)
        for i in range(rings + 1):
            phi = math.pi * i / rings
            for k in range(seg):
                th = 2 * math.pi * k / seg
                self.v.append((c.x + r * scale[0] * math.sin(phi) * math.cos(th),
                               c.y + r * scale[1] * math.sin(phi) * math.sin(th),
                               c.z + r * scale[2] * math.cos(phi)))
        for i in range(rings):
            for k in range(seg):
                k2 = (k + 1) % seg
                a = b0 + i * seg + k; b = b0 + i * seg + k2
                cc = b0 + (i + 1) * seg + k2; dd = b0 + (i + 1) * seg + k
                self.f.append((a, dd, cc, b)); self.uv.append([(0, 0)] * 4)
    def add_cyl(self, p0, p1, r0, r1=None, seg=10, caps=True):
        if r1 is None: r1 = r0
        self.add_tube([p0, p1], [r0, r1], seg=seg, caps=caps)
    def add_box(self, center, size, rotz=0.0, uvscale=None, uv_world=False):
        cx, cy, cz = center; sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2
        cs, sn = math.cos(rotz), math.sin(rotz)
        def P(x, y, z):
            return (cx + x * cs - y * sn, cy + x * sn + y * cs, cz + z)
        faces_def = [
            [(-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)],   # top
            [(-1, -1, -1), (-1, 1, -1), (1, 1, -1), (1, -1, -1)],  # bottom
            [(-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)],  # -y
            [(1, 1, -1), (-1, 1, -1), (-1, 1, 1), (1, 1, 1)],   # +y
            [(1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)],   # +x
            [(-1, 1, -1), (-1, -1, -1), (-1, -1, 1), (-1, 1, 1)],  # -x
        ]
        for fd in faces_def:
            pts = [P(x * sx, y * sy, z * sz) for (x, y, z) in fd]
            if uv_world:
                # 世界/局部平面投影 UV
                nos = Vector(pts[1]) - Vector(pts[0]); 
                if abs(fd[0][2]) == 1: uv = [(p[0] / (uvscale or 1.0), p[1] / (uvscale or 1.0)) for p in pts]
                elif abs(fd[0][0]) == 1: uv = [(p[1] / (uvscale or 1.0), p[2] / (uvscale or 1.0)) for p in pts]
                else: uv = [(p[0] / (uvscale or 1.0), p[2] / (uvscale or 1.0)) for p in pts]
            else:
                uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
            self.face(pts, uv=uv)
    def add_lathe(self, profile, center, seg=16, uvscale=None):
        """profile: [(r,z)...] 自下而上；绕 Z 旋转。"""
        c = Vector(center); b0 = len(self.v); n = len(profile)
        for (rad, zz) in profile:
            for k in range(seg):
                th = 2 * math.pi * k / seg
                self.v.append((c.x + rad * math.cos(th), c.y + rad * math.sin(th), c.z + zz))
        for i in range(n - 1):
            for k in range(seg):
                k2 = (k + 1) % seg
                a = b0 + i * seg + k; b = b0 + i * seg + k2
                cc = b0 + (i + 1) * seg + k2; dd = b0 + (i + 1) * seg + k
                self.f.append((a, b, cc, dd))
                if uvscale:
                    self.uv.append([(k / seg * uvscale, profile[i][1] / uvscale * 2), ((k + 1) / seg * uvscale, profile[i][1] / uvscale * 2),
                                    ((k + 1) / seg * uvscale, profile[i + 1][1] / uvscale * 2), (k / seg * uvscale, profile[i + 1][1] / uvscale * 2)])
                else:
                    self.uv.append([(0, 0)] * 4)
        # caps
        for idx, rev in [(0, True), (n - 1, False)]:
            ci = len(self.v); rad, zz = profile[idx]; self.v.append((c.x, c.y, c.z + zz)); base = b0 + idx * seg
            for k in range(seg):
                k2 = (k + 1) % seg
                if rev: self.f.append((ci, base + k2, base + k))
                else: self.f.append((ci, base + k, base + k2))
                self.uv.append([(0, 0)] * 3)
    def to_obj(self, name, matname, smooth=True, recalc=False):
        me = bpy.data.meshes.new(name); me.from_pydata(self.v, [], self.f); me.update()
        me.materials.append(ensure_mat(matname))
        uvl = me.uv_layers.new(name='UVMap')
        li = 0
        for fi, poly in enumerate(me.polygons):
            uvs = self.uv[fi] if fi < len(self.uv) else []
            for ci in range(len(poly.loop_indices)):
                uvl.data[poly.loop_indices[ci]].uv = uvs[ci] if ci < len(uvs) else (0, 0)
            poly.use_smooth = smooth
        ob = bpy.data.objects.new(name, me); coll.objects.link(ob)
        if recalc:
            bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()
            for p in me.polygons: p.use_smooth = smooth
        return ob

def smoothstep(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a) if b != a else 0.0)); return t * t * (3 - 2 * t)

def link_mesh(name, verts, faces, uvs, matname, smooth=True, recalc=False):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    me.materials.append(ensure_mat(matname))
    uvl = me.uv_layers.new(name='UVMap')
    for fi, poly in enumerate(me.polygons):
        fu = uvs[fi] if fi < len(uvs) else None
        for ci, lp in enumerate(poly.loop_indices):
            uvl.data[lp].uv = fu[ci] if fu and ci < len(fu) else (0, 0)
        poly.use_smooth = smooth
    ob = bpy.data.objects.new(name, me); coll.objects.link(ob)
    if recalc:
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = smooth
    return ob

# ---------------------------------------------------------------- 清理旧对象
for ob in list(bpy.data.objects):
    n = ob.name
    if n.startswith(('Huafang_', 'HuafangPlaqueV7', 'RealLotusV7_', 'RealBK_slantern_')):
        bpy.data.objects.remove(ob, do_unlink=True)
print('CLEANED old boat/lotus/slantern')

# ---------------------------------------------------------------- 主亭匾额缩小、下移，去掉灯箱感
piv = Vector((-19.40, 15.20, 3.045))
M_plq = Matrix.Translation((0, 0, -0.19)) @ Matrix.Translation(piv) @ Matrix.Diagonal((0.64, 0.64, 0.64, 1.0)) @ Matrix.Translation(-piv)
for ob in bpy.data.objects:
    if ob.name.startswith('ZilingPlaqueV7'):
        ob.matrix_world = M_plq @ ob.matrix_world
        # 字用稍暗的实体鎏金，框用 regular
        if ob.name.endswith('_Text'):
            if ob.data.materials: ob.data.materials[0] = ensure_mat('plaque_gold_soft')
print('PLAQUE shrunk & lowered')

# ================================================================ 画舫（v9）
BX, BY, BYAW = -4.85, 25.05, math.radians(-13.5)
M_boat = Matrix.Translation((BX, BY, 0.0)) @ Matrix.Rotation(BYAW, 4, 'Z')
HL = 4.10  # half length
def Bx(t):  # half beam at t in [-1,1]
    at = min(1.0, abs(t)); p = 2.05 if t >= 0 else 2.95
    return max(0.008, 1.10 * max(0.0, 1.0 - at ** p) ** 0.58)
def sheer(t):
    return 0.205 + 0.58 * smoothstep(0.32, 1.0, t) + 0.30 * smoothstep(0.35, 1.0, -t)
def bottom(t):
    at = abs(t); return -0.47 + 0.36 * at ** 3 + 0.14 * max(t, 0.0) ** 4
def deck_z(y):
    t = max(-1.0, min(1.0, y / HL)); return sheer(t) - 0.055

# ---- 1) 船壳：弧面延展，双端起翘，不再是平板驳船
NS, NP = 101, 28
hv, hf, huv = [], [], []
for i in range(NS):
    t = -1.0 + 2.0 * i / (NS - 1); y = t * HL
    B = Bx(t); sd = sheer(t); bt = bottom(t)
    for j in range(NP):
        ph = math.pi * j / (NP - 1)
        cx = math.cos(ph)
        x = B * (1 if cx >= 0 else -1) * abs(cx) ** 0.62
        z = sd - (sd - bt) * (math.sin(ph) ** 0.88)
        hv.append((x, y, z))
for i in range(NS - 1):
    for j in range(NP - 1):
        a = i * NP + j; b = (i + 1) * NP + j; c = (i + 1) * NP + j + 1; d = i * NP + j + 1
        hf.append((a, b, c, d))
        u0 = (i / (NS - 1)) * 2.0; u1 = ((i + 1) / (NS - 1)) * 2.0
        v0 = j / (NP - 1); v1 = (j + 1) / (NP - 1)
        huv.append([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
hull = link_mesh('HuafangV9_Hull', hv, hf, huv, 'hf_hull_plank', smooth=True, recalc=True)
hull.matrix_world = M_boat
print('HULL verts', len(hv))

# ---- 2) 甲板
NY, NX = 81, 8
dv, df, duv = [], [], []
for i in range(NY):
    t = -0.955 + 1.91 * i / (NY - 1); y = t * HL; B = Bx(t) * 0.982; z = deck_z(y)
    for j in range(NX):
        fx = -1.0 + 2.0 * j / (NX - 1)
        dv.append((fx * B, y, z))
for i in range(NY - 1):
    for j in range(NX - 1):
        a = i * NX + j; b = (i + 1) * NX + j; c = (i + 1) * NX + j + 1; d = i * NX + j + 1
        df.append((a, b, c, d))
        u0 = (i / (NY - 1)) * 3.4; u1 = ((i + 1) / (NY - 1)) * 3.4
        v0 = j / (NX - 1) * 1.1; v1 = (j + 1) / (NX - 1) * 1.1
        duv.append([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
deck = link_mesh('HuafangV9_Deck', dv, df, duv, 'hf_deck2', smooth=True)
deck.matrix_world = M_boat
print('DECK verts', len(dv))

# ---- 3) 舷边护木 / 金线 / 栏杆 / 首尾翘柱 / 橹 / 灯笼
mb_dark = MB(); mb_red = MB(); mb_gold = MB(); mb_wood = MB(); mb_lant = MB(); mb_silk = MB(); mb_tassel = MB(); mb_bamboo = MB()
# 3a 舷顶压条 + 船壳金线
for side in (-1, 1):
    pts = []; ptsg = []
    for i in range(75):
        t = -0.965 + 1.93 * i / 74; y = t * HL; B = Bx(t); s = sheer(t)
        pts.append((side * B, y, s + 0.015))
        ptsg.append((side * (B + 0.016), y, s - 0.075))
    mb_dark.add_tube(pts, 0.062, seg=8, caps=True)
    mb_gold.add_tube(ptsg, 0.016, seg=6, caps=True)

# 3b 首尾翘起木柱 + 鎏金卷草
def bez(p0, p1, p2, n=18):
    p0, p1, p2 = Vector(p0), Vector(p1), Vector(p2); out = []
    for i in range(n):
        t = i / (n - 1); out.append((1 - t) ** 2 * p0 + 2 * t * (1 - t) * p1 + t * t * p2)
    return out
# 船首（+y）：前伸上卷
bow_pts = bez((0, HL - 0.20, sheer(1.0) - 0.20), (0, HL + 0.72, sheer(1.0) + 0.12), (0, HL + 0.48, sheer(1.0) + 0.86), 20)
mb_dark.add_tube(bow_pts, [0.095 - 0.055 * i / 19 for i in range(20)], seg=10, caps=True)
mb_gold.add_tube(bow_pts[2:], [0.018] * 18, seg=6, caps=True)
# 卷草螺旋（YZ 平面）
c0 = Vector((0, HL + 0.44, sheer(1.0) + 0.88)); sp = []
for i in range(26):
    th = i / 25 * 2.25 * math.pi; rad = 0.20 * (1 - i / 30)
    sp.append((0.0, c0.y - 0.10 + rad * math.cos(th) * 0.9, c0.z + 0.10 + rad * math.sin(th)))
mb_gold.add_tube(sp, [0.036 - 0.020 * i / 25 for i in range(26)], seg=8, caps=True)
# 船尾（-y）：短翘尾 + 铜环
st_pts = bez((0, -HL + 0.18, sheer(-1.0) - 0.16), (0, -HL - 0.55, sheer(-1.0) + 0.05), (0, -HL - 0.32, sheer(-1.0) + 0.55), 16)
mb_dark.add_tube(st_pts, [0.075 - 0.040 * i / 15 for i in range(16)], seg=8, caps=True)
mb_gold.add_tube(st_pts[3:], [0.015] * 13, seg=6, caps=True)
mb_gold.add_sphere((0, -HL - 0.34, sheer(-1.0) + 0.56), 0.055, seg=10, rings=6)

# 3c 栏杆：前后甲板两侧，寻杖式（立柱+上下两道横杆+细棂）
def rail_span(side, y0, y1, npost=5):
    ys = [y0 + (y1 - y0) * i / (npost - 1) for i in range(npost)]
    def xr(y):
        t = max(-1.0, min(1.0, y / HL)); return side * max(0.10, Bx(t) * 0.93 - 0.04)
    # 立柱
    for y in ys:
        x = xr(y); zb = deck_z(y); zt = zb + 0.54
        mb_red.add_tube([(x, y, zb - 0.02), (x, y, zt)], 0.026, seg=8, caps=True)
        mb_gold.add_sphere((x, y, zt + 0.035), 0.045, scale=(1, 1, 0.9), seg=10, rings=6)
        mb_dark.add_tube([(x, y, zb), (x, y, zb + 0.08)], 0.045, seg=8, caps=True)
    # 横杆：圆润顺船形
    for h, rad, builder in [(0.50, 0.030, mb_red), (0.29, 0.020, mb_dark), (0.10, 0.024, mb_red)]:
        pts = []
        for i in range(21):
            y = y0 + (y1 - y0) * i / 20; x = xr(y); z = deck_z(y) + h
            pts.append((x, y, z))
        builder.add_tube(pts, rad, seg=8, caps=True)
    # 每跨两根细棂 + 小如意节点
    for k in range(npost - 1):
        ya, yb = ys[k], ys[k + 1]
        for frac in (0.34, 0.66):
            y = ya + (yb - ya) * frac; x = xr(y); zb = deck_z(y)
            mb_red.add_tube([(x, y, zb + 0.10), (x, y, zb + 0.29)], 0.011, seg=6, caps=True)
        ym = 0.5 * (ya + yb); x = xr(ym); zb = deck_z(ym)
        mb_gold.add_sphere((x, ym, zb + 0.40), 0.030, scale=(1, 1, 1.4), seg=8, rings=5)

for side in (-1, 1):
    rail_span(side, -3.72, -2.28, 4)
    rail_span(side, 2.44, 3.78, 4)

# 3d 船橹（橹杆+橹板），架在船尾
oar_pts = [(0.55, -2.9, 1.05), (0.86, -4.1, 0.66), (1.18, -5.35, 0.10)]
mb_bamboo.add_tube(oar_pts, [0.032, 0.036, 0.045], seg=8, caps=True)
# 橹板
blade_c = Vector((1.24, -5.62, -0.10))
mb_wood.add_box((blade_c.x, blade_c.y, blade_c.z), (0.035, 0.72, 0.20), rotz=math.radians(-14))
mb_dark.add_tube([(0.55, -2.86, 0.95), (0.55, -2.86, 1.15)], 0.045, seg=8)  # 橹门桩
# 竹篙斜靠舱顶后侧
mb_bamboo.add_tube([(0.86, -2.0, 0.24), (0.70, 2.9, 2.30)], 0.028, seg=8, caps=True)

# 3e 灯笼：舱前檐下两盏红纱灯（支架+灯体+金盖+流苏）
def add_lantern(yc, xc, ztop):
    # 从舱檐伸出的曲臂
    arm = bez((0.92, yc, ztop + 0.05), (1.20, yc, ztop + 0.20), (xc, yc, ztop + 0.02), 10)
    mb_gold.add_tube(arm, 0.018, seg=6, caps=True)
    zc = ztop - 0.33
    mb_gold.add_cyl((xc, yc, ztop + 0.02), (xc, yc, zc + 0.22), 0.008, seg=6, caps=True)
    mb_lant.add_sphere((xc, yc, zc), 1.0, scale=(0.155, 0.155, 0.205), seg=14, rings=9)
    mb_gold.add_cyl((xc, yc, zc + 0.185), (xc, yc, zc + 0.245), 0.070, 0.058, seg=12)
    mb_gold.add_cyl((xc, yc, zc - 0.245), (xc, yc, zc - 0.185), 0.058, 0.070, seg=12)
    mb_gold.add_cyl((xc, yc, zc - 0.31), (xc, yc, zc - 0.24), 0.008, seg=6)
    mb_tassel.add_tube([(xc, yc, zc - 0.30), (xc + 0.015, yc, zc - 0.62)], [0.026, 0.010], seg=7, caps=True)
add_lantern(1.40, 1.26, 1.62)
add_lantern(-1.35, 1.26, 1.62)

# 3f 船头酒瓮两只 + 缆绳盘
for (jx, jy, sz) in [(0.42, 2.70, 0.17), (-0.55, 2.58, 0.14)]:
    prof = [(0.0, 0.0), (0.50, 0.0), (0.68, 0.10), (0.78, 0.34), (0.72, 0.58), (0.50, 0.76), (0.52, 0.84), (0.60, 0.88)]
    prof = [(r * sz, z * sz * 1.45) for r, z in prof]
    mb_dark.add_lathe(prof, (jx, jy, deck_z(jy) + 0.005), seg=14)
    mb_silk.add_lathe([(0.0, 0.0), (0.58 * sz * 1.05, 0.02)], (jx, jy, deck_z(jy) + 0.005 + 0.88 * sz * 1.45), seg=12)
# 缆绳盘
for k in range(3):
    rr = 0.14 - 0.025 * k
    pts = [(0.45 + rr * math.cos(a * 2 * math.pi / 18), 3.28 + rr * math.sin(a * 2 * math.pi / 18), deck_z(3.28) + 0.02 + 0.035 * k) for a in range(19)]
    mb_bamboo.add_tube(pts, 0.018, seg=6, caps=True)

for name, mb, matn in [('HuafangV9_DarkWood', mb_dark, 'hf_lacquer_dark'), ('HuafangV9_RedLacquer', mb_red, 'hf_lacquer'),
                       ('HuafangV9_Gold', mb_gold, 'hf_gold'), ('HuafangV9_Oar', mb_wood, 'hf_wood'),
                       ('HuafangV9_Bamboo', mb_bamboo, 'hf_deck2'), ('HuafangV9_Lanterns', mb_lant, 'hf_lantern'),
                       ('HuafangV9_Silk', mb_silk, 'silk_red'), ('HuafangV9_Tassel', mb_tassel, 'silk_red')]:
    ob = mb.to_obj(name, matn, smooth=True, recalc=True); ob.matrix_world = M_boat

# 3g 舱体：复用 BlenderKit 高模中式厅堂（裁掉石台基），压扁成狭长画舫舱，单层卷棚歇山屋顶
src = bpy.data.objects['RealBK_ochouse2_Back']; sme = src.data
bm = bmesh.new(); bm.from_mesh(sme)
# 删除石台基与台阶（局部 z <= 0.47）和空面
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z <= 0.47], context='FACES')
xs = [v.co.x for v in bm.verts]; ys = [v.co.y for v in bm.verts]; zs = [v.co.z for v in bm.verts]
cx0 = 0.5 * (min(xs) + max(xs)); cy0 = 0.5 * (min(ys) + max(ys)); zmin0 = min(zs)
sx0 = max(xs) - min(xs); sy0 = max(ys) - min(ys); sz0 = max(zs) - zmin0
for v in bm.verts:
    v.co.x -= cx0; v.co.y -= cy0; v.co.z -= zmin0
cme = bpy.data.meshes.new('HuafangV9_CabinMesh'); bm.to_mesh(cme); bm.free()
for m in sme.materials: cme.materials.append(m)
for uvl in sme.uv_layers:
    pass
cab = bpy.data.objects.new('HuafangV9_Cabin', cme); coll.objects.link(cab)
# 原始 x 长 11.7 -> 船长向 4.35m；原始 y 宽 7.9 -> 船宽 1.86m；原 z 高 7.47 -> 2.16m
scx = 1.86 / sy0; scy = 4.35 / sx0; scz = 2.16 / sz0
M_loc = Matrix.Translation((0.0, 0.12, 0.135)) @ Matrix.Rotation(math.pi / 2, 4, 'Z') @ Matrix.Diagonal((scx, scy, scz, 1.0))
cab.matrix_world = M_boat @ M_loc
# 舱底木台
mb_base = MB(); mb_base.add_box((0, 0.12, 0.115), (2.00, 4.42, 0.10), uvscale=1.8, uv_world=True)
ob = mb_base.to_obj('HuafangV9_CabinPlinth', 'hf_lacquer_dark', smooth=False); ob.matrix_world = M_boat
print('BOAT built cabin_top=%.2f' % (0.135 + 2.16))

# ================================================================ 荷塘（v9）
def ensure_lotus_meshes():
    out = {}
    S, RINGS = 64, 10
    for key in ('deep', 'sun', 'old'):
        verts = [(0.0, 0.0, -0.048)]
        for i in range(1, RINGS + 1):
            u = i / RINGS
            for k in range(S):
                th = 2 * math.pi * k / S
                # 圆盾形荷叶：中心微凹，叶面缓起，边缘仅 3~5 个大波，绝不皱成塑料网
                z = -0.048 + 0.086 * u ** 1.9 - 0.036 * u ** 4.0 \
                    + (0.030 * math.sin(3 * th + 0.9) + 0.017 * math.sin(5 * th + 0.2) + 0.006 * math.sin(8 * th + 1.7)) * u ** 3.2
                # 轻微不对称：一侧稍低，像真实承水叶片
                z -= 0.018 * math.sin(th - 0.4) * u ** 2.4
                rho = u * 0.5 * (1.0 + 0.035 * math.sin(2 * th + 0.8) * u)
                verts.append((rho * math.cos(th), rho * math.sin(th), z))
        faces = [(0, 1 + k, 1 + (k + 1) % S) for k in range(S)]
        for i in range(1, RINGS):
            a0 = 1 + (i - 1) * S; b0 = 1 + i * S
            for k in range(S):
                k2 = (k + 1) % S; faces.append((a0 + k, b0 + k, b0 + k2, a0 + k2))
        me = bpy.data.meshes.new('LotusV8Leaf_' + key); me.from_pydata(verts, [], faces); me.update()
        me.materials.append(ensure_mat('lotus_v8_' + key, uv=True))
        uvl = me.uv_layers.new(name='UVMap')
        for poly in me.polygons:
            for li in poly.loop_indices:
                vi = me.loops[li].vertex_index; vv = verts[vi]
                uvl.data[li].uv = (0.5 + vv[0] * 0.94, 0.5 + vv[1] * 0.94)
            poly.use_smooth = True
        out[key] = me
    return out
leaf_meshes = ensure_lotus_meshes()

with bpy.data.libraries.load(os.path.join(PROC, 'lotus_flower.blend'), link=False) as (df, dt):
    dt.objects = ['MASTER_lotus_flower']
fm = dt.objects[0].data.copy(); fm.name = 'LotusV8FlowerMesh'; fm.materials.clear(); fm.materials.append(ensure_mat('lotus_white', uv=True))
fzs = [v.co.z for v in fm.vertices]; fzmin, fzmax = min(fzs), max(fzs)

# 花苞/莲蓬/浮瓣模板
def bud_mesh():
    S, R = 14, 12; verts = []; faces = []
    for i in range(R + 1):
        u = i / R; th0 = math.pi * u
        rad = 0.052 * (math.sin(th0) ** 0.78) * (0.25 + 0.75 * u)
        z = 0.20 * u
        for k in range(S):
            th = 2 * math.pi * k / S
            rr = rad * (1.0 + 0.15 * math.cos(10 * th + 0.3 * i))
            verts.append((rr * math.cos(th), rr * math.sin(th), z))
    for i in range(R):
        for k in range(S):
            k2 = (k + 1) % S; a = i * S + k; b = i * S + k2; c = (i + 1) * S + k2; d = (i + 1) * S + k
            faces.append((a, b, c, d))
    me = bpy.data.meshes.new('LotusV8BudMesh'); me.from_pydata(verts, [], faces); me.update()
    me.materials.append(ensure_mat('lotus_bud')); 
    for p in me.polygons: p.use_smooth = True
    return me
budme = bud_mesh()
def pod_obj(name, pos, scale=1.0, tilt=0.0):
    mb = MB()
    prof = [(0.012, 0.0), (0.024, 0.022), (0.060, 0.048), (0.105, 0.068), (0.118, 0.080), (0.108, 0.086), (0.060, 0.082), (0.0, 0.082)]
    mb.add_lathe(prof, (0, 0, 0), seg=18)
    ob = mb.to_obj(name, 'lotus_pod2', smooth=True, recalc=True)
    rot = (tilt, rng.uniform(-0.12, 0.12), rng.uniform(0, 6.28))
    ob.location = pos; ob.scale = (scale,) * 3; ob.rotation_euler = rot
    # 莲孔（独立对象，用完全相同的变换，避免父子缩放叠加）
    mbh = MB()
    for k in range(7):
        a = 2 * math.pi * k / 7; rr = 0.062
        mbh.add_cyl((rr * math.cos(a), rr * math.sin(a), 0.082), (rr * math.cos(a), rr * math.sin(a), 0.089), 0.014, seg=8)
    ho = mbh.to_obj(name + '_holes', 'hf_wood', smooth=False, recalc=False)
    ho.location = pos; ho.scale = (scale,) * 3; ho.rotation_euler = rot
    return ob

# 相机投影工具（Cam_Lake 44mm）
FWD = Vector((15.591 - 25.2, 12.749 - 10.0)); FWD.normalize()
RGT = Vector((0.2752, 0.9612, 0)); RGT.normalize()
HALF_X = 18.0 / 44.0
def gpos(sx, dep):
    lat = (sx - 0.5) * 2 * HALF_X * dep
    return 25.2 + FWD.x * dep + RGT.x * lat, 10.0 + FWD.y * dep + RGT.y * lat

stem_v = []; stem_f = []
def add_stem(bx, by, tx, ty, tz, r0=0.010, r1=0.0055, n=6, seg=7):
    bendx = rng.uniform(-0.07, 0.07); bendy = rng.uniform(-0.06, 0.06); b0 = len(stem_v)
    for i in range(n):
        t = i / (n - 1); a = (1 - t) ** 2; b = 2 * t * (1 - t); c = t * t
        px = a * bx + b * (0.5 * (bx + tx) + bendx) + c * tx
        py = a * by + b * (0.5 * (by + ty) + bendy) + c * ty
        pz = WZ - 0.04 + (tz - (WZ - 0.04)) * t
        rr = r0 + (r1 - r0) * t
        for k in range(seg):
            ang = 2 * math.pi * k / seg; stem_v.append((px + rr * math.cos(ang), py + rr * math.sin(ang), pz))
    for i in range(n - 1):
        for k in range(seg):
            k2 = (k + 1) % seg; stem_f.append((b0 + i * seg + k, b0 + i * seg + k2, b0 + (i + 1) * seg + k2, b0 + (i + 1) * seg + k))

def leaf_quat(lean, rnd, yaw, up=1.0, az=1.0):
    n = Vector((az * lean + rng.uniform(-rnd, rnd), -0.25 * lean + rng.uniform(-rnd, rnd), up)).normalized()
    return n.to_track_quat('Z', 'Y') @ Quaternion((0, 0, 1), yaw)

Lidx = 0; Fidx = 0
def add_leaf(x, y, h, scale, key='deep', lean=0.32, rnd=0.16, flat=False, label='clump'):
    global Lidx
    ob = bpy.data.objects.new('LotusV8_Leaf_%02d_%s' % (Lidx, label), leaf_meshes[key]); coll.objects.link(ob)
    ob.location = (x, y, WZ + h); ob.scale = (scale, scale, scale * (0.35 if flat else 1.0))
    ob.rotation_mode = 'QUATERNION'
    if flat:
        n = Vector((rng.uniform(-0.04, 0.04), rng.uniform(-0.04, 0.04), 1.0)).normalized()
        ob.rotation_quaternion = n.to_track_quat('Z', 'Y') @ Quaternion((0, 0, 1), rng.uniform(0, 6.283))
    else:
        ob.rotation_quaternion = leaf_quat(lean, rnd, rng.uniform(0, 6.283))
        add_stem(x + rng.uniform(-0.06, 0.06), y + rng.uniform(-0.05, 0.05), x, y, WZ + h - 0.03 * scale,
                 r0=0.0085 + 0.0025 * rng.random(), r1=0.0045 + 0.001 * rng.random())
    Lidx += 1
    return ob

def add_flower(x, y, h, scale, label='clump', tilt_amt=0.10):
    global Fidx
    ob = bpy.data.objects.new('LotusV8_Flower_%02d_%s' % (Fidx, label), fm); coll.objects.link(ob)
    ob.location = (x, y, WZ + h - 0.5 * (fzmin + fzmax) * scale); ob.scale = (scale,) * 3
    tilt = Vector((rng.uniform(-tilt_amt, tilt_amt) + 0.10, rng.uniform(-tilt_amt, tilt_amt), 1.0)).normalized()
    ob.rotation_mode = 'QUATERNION'
    ob.rotation_quaternion = tilt.to_track_quat('Z', 'Y') @ Quaternion((0, 0, 1), rng.uniform(0, 6.283))
    add_stem(x + rng.uniform(-0.035, 0.035), y + rng.uniform(-0.03, 0.03), x, y, WZ + h - 0.07 * scale,
             r0=0.0075 + 0.002 * rng.random(), r1=0.005)
    Fidx += 1
    return ob

def add_bud(x, y, h, scale, label='clump'):
    ob = bpy.data.objects.new('LotusV8_Bud_%s_%d' % (label, Fidx), budme); coll.objects.link(ob)
    ob.location = (x, y, WZ + h); ob.scale = (scale, scale, scale)
    ob.rotation_euler = (rng.uniform(-0.12, 0.10) + 0.08, rng.uniform(-0.10, 0.10), rng.uniform(0, 6.28))
    add_stem(x + rng.uniform(-0.03, 0.03), y + rng.uniform(-0.03, 0.03), x, y, WZ + h - 0.02,
             r0=0.007 + 0.002 * rng.random(), r1=0.0045)
    return ob

def add_pod(x, y, h, scale, label='clump'):
    global Fidx
    ob = pod_obj('LotusV8_Pod_%s_%d' % (label, Fidx), (x, y, WZ + h), scale, tilt=0.16 + rng.uniform(-0.12, 0.12))
    add_stem(x + rng.uniform(-0.03, 0.03), y + rng.uniform(-0.03, 0.03), x, y, WZ + h - 0.01,
             r0=0.0065 + 0.002 * rng.random(), r1=0.0048)
    Fidx += 1
    return ob

def add_petal(x, y, size=0.06):
    # 浮在水面的落瓣：微卷小舟形
    yaw = rng.uniform(0, 6.283); c = math.cos(yaw); s = math.sin(yaw)
    pts = [(-size, 0, -0.003), (-size * 0.35, size * 0.42, 0.010), (size * 0.55, size * 0.30, 0.012), (size, 0, 0.004),
           (size * 0.5, -size * 0.28, 0.006), (-size * 0.4, -size * 0.40, 0.002)]
    mb = MB(); vv = [(x + px * c - py * s, y + px * s + py * c, WZ + 0.012 + pz) for px, py, pz in pts]
    mb.face([vv[0], vv[1], vv[2]]); mb.face([vv[0], vv[2], vv[3]]); mb.face([vv[0], vv[3], vv[4]]); mb.face([vv[0], vv[4], vv[5]])
    mb.to_obj('LotusV8_Petal_%d' % int(x * 1000 + y * 7), 'lotus_petal', smooth=True)

# ---- 布局：左中景主丛 / 左下近水低丛 / 右下角小丛 / 船前低丛 / 水面浮叶与落瓣 / 亭边岸丛
def clump(label, sx0, dep0, spx, spd, nleaf, nflower=1, nbud=1, npod=0, nold=1,
          hr=(0.08, 0.55), sr=(0.30, 0.56), fh=(0.38, 0.76), fs=(0.10, 0.14), avoid_boat=True):
    for j in range(nleaf):
        ang = rng.uniform(0, 6.283); rr = math.sqrt(rng.random())
        sx = sx0 + math.cos(ang) * spx * rr; dep = dep0 + math.sin(ang) * spd * rr
        if sx < 0.015 or sx > 1.04: sx = min(1.03, max(0.02, sx))
        if dep < 4.5: dep = 4.5 + rng.random() * 1.5
        x, y = gpos(sx, dep)
        key = rng.choices(['deep', 'sun', 'old'], weights=[0.56, 0.34, 0.10])[0]
        hh = rng.uniform(*hr)
        add_leaf(x, y, hh, rng.uniform(*sr), key, lean=rng.uniform(0.18, 0.48), rnd=0.14, label=label)
    # 老叶单独放低、歪斜
    for j in range(nold):
        ang = rng.uniform(0, 6.283); rr = math.sqrt(rng.random())
        sx = sx0 + math.cos(ang) * spx * rr; dep = dep0 + math.sin(ang) * spd * rr
        x, y = gpos(sx, dep)
        add_leaf(x, y, rng.uniform(0.05, 0.28), rng.uniform(0.30, 0.46), 'old', lean=rng.uniform(0.55, 0.95), rnd=0.22, label=label + 'old')
    for j in range(nflower):
        ang = rng.uniform(0, 6.283); rr = math.sqrt(rng.random()) * 0.92
        sx = sx0 + math.cos(ang) * spx * rr; dep = dep0 + math.sin(ang) * spd * rr
        x, y = gpos(sx, dep)
        add_flower(x, y, rng.uniform(*fh), rng.uniform(*fs), label)
    for j in range(nbud):
        ang = rng.uniform(0, 6.283); rr = math.sqrt(rng.random())
        sx = sx0 + math.cos(ang) * spx * rr; dep = dep0 + math.sin(ang) * spd * rr
        x, y = gpos(sx, dep); add_bud(x, y, rng.uniform(0.30, 0.62), rng.uniform(0.75, 1.05), label)
    for j in range(npod):
        ang = rng.uniform(0, 6.283); rr = math.sqrt(rng.random())
        sx = sx0 + math.cos(ang) * spx * rr; dep = dep0 + math.sin(ang) * spd * rr
        x, y = gpos(sx, dep); add_pod(x, y, rng.uniform(0.36, 0.62), rng.uniform(0.62, 0.86), label)

# 左中景主荷丛（不要再顶天立地，不遮匾额和粉墙）
clump('left', 0.105, 23.0, 0.095, 3.2, 26, nflower=4, nbud=3, npod=2, nold=2, hr=(0.07, 0.56), sr=(0.30, 0.56), fh=(0.36, 0.72), fs=(0.10, 0.135))
# 左下近景低丛（压左角，低矮，不挡画面）
clump('leftlow', 0.075, 12.5, 0.085, 2.2, 10, nflower=2, nbud=1, npod=0, nold=1, hr=(0.03, 0.26), sr=(0.28, 0.46), fh=(0.22, 0.42), fs=(0.095, 0.12))
# 右下角小丛（避免巨型叶片切边）
clump('rightcorner', 0.955, 8.0, 0.06, 1.4, 5, nflower=1, nbud=2, npod=1, nold=1, hr=(0.03, 0.28), sr=(0.26, 0.42), fh=(0.28, 0.42), fs=(0.092, 0.108))
# 船前（前景）低丛：与船底留出干净水面，不贴船生长
clump('frontmid', 0.66, 15.5, 0.055, 1.6, 9, nflower=1, nbud=1, npod=1, nold=1, hr=(0.03, 0.34), sr=(0.28, 0.44), fh=(0.26, 0.40), fs=(0.095, 0.115))
# 中景靠左岸小丛（位于亭与画舫之间的远水，起到层次衔接）
clump('midgap', 0.365, 30.5, 0.035, 1.8, 10, nflower=1, nbud=2, npod=1, nold=1, hr=(0.06, 0.42), sr=(0.30, 0.48), fh=(0.30, 0.50), fs=(0.10, 0.125))

# 水面浮叶（圆盾，大小错落，不聚成一片）
for j in range(15):
    sx = rng.uniform(0.20, 0.83); dep = rng.uniform(7.5, 19.5)
    # 避开船体下方（船在 dep≈32 左右，已越界）
    x, y = gpos(sx, dep)
    add_leaf(x, y, 0.010, rng.uniform(0.22, 0.42), rng.choices(['deep', 'sun', 'old'], weights=[0.55, 0.35, 0.10])[0], flat=True, label='float')
# 落瓣（在左中/右前花丛周围与空水面）
for (sx, dep, n) in [(0.11, 22.5, 6), (0.66, 15.0, 4), (0.50, 12.0, 3), (0.93, 8.5, 3)]:
    for _ in range(n):
        x, y = gpos(sx + rng.uniform(-0.05, 0.05), dep + rng.uniform(-1.2, 1.2))
        add_petal(x, y, size=rng.uniform(0.045, 0.075))

# 亭边岸丛（世界坐标，贴着主亭石基前后，遮住突兀的墙水交界）
for (x, y, h, sc, key, fl) in [(-18.6, 12.2, 0.28, 0.45, 'deep', 0), (-19.1, 13.6, 0.38, 0.42, 'sun', 1),
                              (-18.7, 17.9, 0.26, 0.44, 'deep', 0), (-20.4, 18.7, 0.34, 0.40, 'sun', 0),
                              (-24.8, 11.6, 0.30, 0.46, 'deep', 0), (-25.4, 19.0, 0.24, 0.40, 'old', 0)]:
    add_leaf(x, y, h, sc, key, lean=0.42, label='pavbank')
    if fl: add_flower(x + 0.25, y - 0.2, 0.42, 0.105, 'pavbank')

stems = bpy.data.meshes.new('LotusV8_Stems'); stems.from_pydata(stem_v, [], stem_f); stems.update()
stems.materials.append(ensure_mat('lotus_stem'))
so = bpy.data.objects.new('LotusV8_Stems', stems); coll.objects.link(so)
print('LOTUS8_DONE leaves=%d flowers=%d stems_faces=%d' % (Lidx, Fidx, len(stem_f)))

# ================================================================ 青石驳岸 + 月洞门水埠
# ① 沿内园粉墙（x=-28.45）前做青石驳岸，贴住墙脚并压入水中
y0e, y1e = 20.5, 37.5; NSe = 65; zbot, ztop = -0.44, 0.34
ev, ef, euv = [], [], []
for i in range(NSe):
    y = y0e + (y1e - y0e) * i / (NSe - 1)
    wob = 0.05 * math.sin(y * 0.9) + 0.03 * math.sin(y * 2.3 + 1.0)
    xf = -27.96 + wob; zt = ztop + 0.025 * math.sin(y * 1.7)
    ev.extend([(xf, y, zt), (xf + 0.035, y, zbot)])
for i in range(NSe - 1):
    a = i * 2; ef.append((a, a + 2, a + 3, a + 1))
    u0 = (y0e + (y1e - y0e) * i / (NSe - 1)) / 2.4; u1 = (y0e + (y1e - y0e) * (i + 1) / (NSe - 1)) / 2.4
    euv.append([(u0, 1.0), (u1, 1.0), (u1, 0.0), (u0, 0.0)])
embank = link_mesh('EmbankV9_BackWall', ev, ef, euv, 'embank', smooth=True)
# 压顶石（条石顶面）
tv, tf, tuv = [], [], []
for i in range(NSe):
    y = y0e + (y1e - y0e) * i / (NSe - 1); wob = 0.05 * math.sin(y * 0.9) + 0.03 * math.sin(y * 2.3 + 1.0)
    xf = -27.96 + wob; zt = ztop + 0.025 * math.sin(y * 1.7)
    tv.extend([(xf - 0.02, y, zt + 0.06), (xf + 0.06, y, zt + 0.06), (-28.46, y, zt + 0.08)])
for i in range(NSe - 1):
    b = i * 3
    for k in range(2):
        tf.append((b + k, b + 3 + k, b + 4 + k, b + 1 + k))
        u0 = (y0e + (y1e - y0e) * i / (NSe - 1)) / 2.4; u1 = (y0e + (y1e - y0e) * (i + 1) / (NSe - 1)) / 2.4
        tuv.append([(u0, 0.08 * k), (u1, 0.08 * k), (u1, 0.08 * (k + 1)), (u0, 0.08 * (k + 1))])
embtop = link_mesh('EmbankV9_Top', tv, tf, tuv, 'embank', smooth=True)

# ② 月洞门下石阶（四级入水，两侧垂带石）
steps = MB()
for k in range(5):
    zt_k = 0.25 - 0.145 * k; xfront = -27.9 + 0.38 * k; depth = 0.42; wdt = 2.45 + 0.12 * k
    steps.add_box(((xfront - 0.19), 28.45, zt_k - 0.07), (depth, wdt, 0.14), uvscale=1.6, uv_world=True)
steps_ob = steps.to_obj('EmbankV9_Steps', 'stone_base', smooth=False)

# ================================================================ 墙头垂藤 / 岸边蕨草石
def clone_obj(src_name, new_name, loc, rotz, scale, zscale=None):
    src = bpy.data.objects.get(src_name)
    if src is None: return None
    ob = bpy.data.objects.new(new_name, src.data); coll.objects.link(ob)
    ob.location = loc; ob.rotation_euler = (0, 0, rotz)
    sc = scale if not isinstance(scale, tuple) else scale
    if isinstance(sc, (int, float)): ob.scale = (sc, sc, sc if zscale is None else zscale)
    else: ob.scale = sc
    return ob

# 墙体平面 x≈-28.45，藤蔓挂在 x=-28.15 前后
src_vine_names = ['MidWallVine_0', 'MidWallVine_1', 'MidWallVine_2', 'MidWallVine_3', 'MidWallVine_4', 'MidWallVine_5']
vt = 0
for yy in [21.3, 22.2, 23.1, 24.0, 25.1, 26.2, 26.9, 30.3, 31.0, 31.9, 32.8, 33.7, 35.0, 36.3]:
    # 顶部垂挂 + 半腰攀附
    for j in range(2):
        zc = 3.34 - 0.62 * j * rng.uniform(0.5, 1.25) - rng.uniform(0, 0.25)
        sx = -28.26 + 0.10 * j + rng.uniform(-0.05, 0.05)
        clone_obj(src_vine_names[(vt) % len(src_vine_names)], 'MidWallVineV9_%02d' % vt,
                  (sx, yy + rng.uniform(-0.35, 0.35), zc), rng.uniform(0, 6.28), rng.uniform(1.15, 1.95), zscale=None)
        vt += 1
# 墙顶攀援大簇
for k, yy in enumerate([22.0, 25.0, 29.95, 32.5, 34.8]):
    clone_obj(src_vine_names[(k + 1) % 6], 'MidWallVineV9_top%d' % k, (-28.05, yy, 3.48), k * 1.1, 2.1)

# 驳岸压顶上的蕨、草、低矮灌木
fern_m = ['RealFern_00', 'RealFern_03', 'RealFern_06', 'RealFern_10', 'RealFern_20']
fern_i = 0
for yy in [22.0, 23.2, 24.6, 25.7, 26.8, 30.0, 31.1, 32.4, 33.7, 35.2, 36.6]:
    clone_obj(fern_m[fern_i % len(fern_m)], 'EmbankV9_Fern_%02d' % fern_i,
              (-27.72 + rng.uniform(-0.10, 0.10), yy + rng.uniform(-0.3, 0.3), 0.27 + rng.uniform(0, 0.04)),
              rng.uniform(0, 6.28), rng.uniform(0.75, 1.18)); fern_i += 1
for k, yy in enumerate([23.6, 25.2, 31.5, 34.2, 36.0]):
    clone_obj(['RealGrass_01', 'RealGrass_07', 'RealGrass_09', 'RealGrass_13', 'RealGrass_19'][k % 5], 'EmbankV9_Grass_%02d' % k,
              (-27.70, yy, 0.30), rng.uniform(0, 6.28), rng.uniform(0.65, 0.95)); 
# 景石：月洞门两侧与驳岸转角，太湖石高模
for k, (lx, ly, lz, sc, rz) in enumerate([(-27.55, 25.9, 0.22, 0.85, 0.4), (-27.6, 31.0, 0.20, 0.68, 2.1),
                                          (-27.45, 29.6, 0.05, 0.45, 1.2), (-27.5, 27.2, 0.08, 0.42, 3.0),
                                          (-18.15, 12.35, 0.02, 0.72, 0.8), (-18.3, 17.7, 0.04, 0.60, 1.9),
                                          (-24.9, 18.6, 0.05, 0.55, 2.7), (-25.2, 11.4, 0.02, 0.62, 1.3)]):
    clone_obj(['RealBK_taihu1_A', 'RealBK_taihu2_B'][k % 2], 'RockV9_%02d' % k, (lx, ly, lz), rz, sc * 4.2 / 4.2)
# 亭基四周再压几丛蕨与草，柔化墙水交界
for k, (lx, ly, rz, sc) in enumerate([(-24.3, 18.4, 0.4, 0.85), (-19.6, 18.2, 2.0, 0.8), (-19.2, 12.6, 1.2, 0.9),
                                       (-25.0, 12.1, 2.8, 0.75), (-21.6, 19.2, 3.5, 0.65)]):
    clone_obj(fern_m[k % len(fern_m)], 'PavBankFernV9_%02d' % k, (lx, ly, 0.18 + rng.uniform(0, 0.08)), rz, sc)

# ================================================================ 近景汉白玉栏杆 + 左上垂枝（景深压角）
mb_marble = MB()
# 近景石栏：从画面左下向左侧画外延伸
A = Vector((20.88, 9.83, 0.0)); Bp = Vector((25.2 - 4.62 * 0.9415 - 2.48 * 0.2752, 10 + 4.62 * 0.2692 - 2.48 * 0.9612, 0.0))
# 保证栏杆沿左侧画外方向
dirv = (Bp - A); dirv.z = 0; dirv.normalize()
# 立柱（望柱）：A 处一根在画内，再向左画外一根
def marble_post(p, h=1.02, w=0.16):
    mb_marble.add_box((p.x, p.y, 0.05 + h * 0.5), (w, w, h), rotz=math.atan2(dirv.y, dirv.x), uvscale=1.0)
    # 柱头：方座+仰莲球
    mb_marble.add_box((p.x, p.y, 0.05 + h + 0.06), (w * 1.22, w * 1.22, 0.12), rotz=math.atan2(dirv.y, dirv.x))
    mb_marble.add_lathe([(0.0, 0.0), (0.095, 0.015), (0.125, 0.075), (0.10, 0.14), (0.055, 0.19), (0.0, 0.22)], (p.x, p.y, 0.05 + h + 0.12), seg=14)
post_pts = [A, A - dirv * 1.85, A + dirv * 0.9]
for i, p in enumerate(post_pts):
    marble_post(p)
# 横梁（寻杖）：两根横档，沿 A 向左画外
for zr, rad in [(0.05 + 0.83, 0.055), (0.05 + 0.40, 0.035), (0.05 + 0.10, 0.045)]:
    pts = [A - dirv * (1.7 * t) + Vector((0, 0, zr)) for t in [-0.45, 0, 0.4, 0.75, 1.12]]
    mb_marble.add_tube(pts, rad, seg=8, caps=True)
# 望柱之间的花瓶形栏板（用圆柱+鼓腹近似）
for k in range(3):
    p = A - dirv * (0.35 + 0.55 * k) + Vector((0, 0, 0.05))
    mb_marble.add_lathe([(0.0, 0.10), (0.07, 0.12), (0.10, 0.32), (0.068, 0.45), (0.05, 0.62), (0.085, 0.74), (0.06, 0.78)], (p.x, p.y, p.z), seg=10)
ob = mb_marble.to_obj('ForeV9_MarbleRail', 'marble_white', smooth=True, recalc=True)

# 左上角垂枝（近景虚化，压住空天）
mb_branch = MB(); mb_leaves = MB()
br_pts = bez((22.2, 8.3, 2.45), (21.7, 9.0, 1.95), (21.45, 9.55, 1.55), 14)
mb_branch.add_tube(br_pts, [0.045 - 0.035 * i / 13 for i in range(14)], seg=7, caps=True)
br2 = bez(br_pts[6], (21.9, 9.35, 1.72), (22.1, 9.75, 1.38), 10)
mb_branch.add_tube(br2, [0.020 - 0.012 * i / 9 for i in range(10)], seg=6, caps=True)
mb_branch.to_obj('ForeV9_Branch', 'hf_wood', smooth=True, recalc=True)
# 用现成叶片团挂在枝上
for k, (pp, sc) in enumerate([(br_pts[5], 1.15), (br_pts[9], 1.35), (br_pts[12], 1.05), (br2[4], 0.95), (br2[8], 1.1), (br2[9], 0.9)]):
    clone_obj(src_vine_names[k % len(src_vine_names)], 'ForeV9_Leaf_%02d' % k, (pp.x, pp.y, pp.z), k * 1.3 + 0.5, sc)

# 删除过像日本石灯的两个 slantern 已在上方清理；补两盏挂灯到月洞门两侧
for k, yy in enumerate([26.3, 30.5]):
    mbp = MB(); mbp.add_cyl((-28.22, yy, 2.95), (-27.82, yy, 2.95), 0.022, seg=6)
    mbp.add_cyl((-27.82, yy, 2.95), (-27.82, yy, 2.70), 0.010, seg=6)
    mbp.to_obj('MidWallLampV9_arm%d' % k, 'hf_gold', smooth=True)
    ml = MB(); ml.add_sphere((-27.82, yy, 2.55), 1.0, scale=(0.12, 0.12, 0.16), seg=12, rings=7)
    ml.to_obj('MidWallLampV9_lamp%d' % k, 'hf_lantern', smooth=True)
    mg = MB(); mg.add_cyl((-27.82, yy, 2.70), (-27.82, yy, 2.73), 0.055, seg=10); mg.add_cyl((-27.82, yy, 2.40), (-27.82, yy, 2.38), 0.05, seg=10)
    mg.to_obj('MidWallLampV9_cap%d' % k, 'hf_gold', smooth=True)

# 保存
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'daguanyuan.blend'))
print('OVERHAUL_V9_DONE objects=%d' % len(bpy.data.objects))
