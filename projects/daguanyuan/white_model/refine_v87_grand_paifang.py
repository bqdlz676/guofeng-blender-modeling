# v87 大观园省亲牌坊重做：四柱三间三楼主楼牌坊（汉白玉/玉石牌坊形制，纯几何素模，无字、不做旧）
# 为什么：原 Archway_Shengqin 仅 9.25m 宽 8.42m 高、屋面为叠平板，柱矮间窄，在 17m 宽省亲广场上像门框。
# 新制：四柱（内柱 x±2.80，外柱 x±6.75）三间，主楼高 14m 级、重斗拱、飞檐翼角、瓦垄瓦当、五错层屋脊、
#       蟠龙石柱（孔庙式盘龙柱）、抱鼓石、夹杆石云纹、透雕如意云花板、双龙戏珠额枋浮雕、回纹边饰、宝顶与鸱吻；
#       四柱独立须弥座落在御路两侧，不覆盖中央丹陛御路。单材质 ClayGrey，挂原集合，标签 wm_v87。
import bpy, bmesh, math, time, sys
from math import sin, cos, pi, sqrt, atan2
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon

T0 = time.time()
BASE_Z = 0.45
CY = -21.60
bm = bmesh.new()

# ---------------- primitives ----------------
def V(x, y, z):
    return Vector((x, y, z))

def addf(vs, smooth=False):
    try:
        f = bm.faces.new(vs)
        f.smooth = smooth
        return f
    except ValueError:
        return None

def prism_z(cx, cy, z0, z1, hx, hy, ch=0.0, smooth=False):
    if ch > 1e-6:
        pts = [(-hx + ch, -hy), (hx - ch, -hy), (hx, -hy + ch), (hx, hy - ch),
               (hx - ch, hy), (-hx + ch, hy), (-hx, hy - ch), (-hx, -hy + ch)]
    else:
        pts = [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)]
    lo = [bm.verts.new((cx + x, cy + y, z0)) for x, y in pts]
    hi = [bm.verts.new((cx + x, cy + y, z1)) for x, y in pts]
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        addf((lo[i], lo[j], hi[j], hi[i]), smooth)
    addf(tuple(reversed(lo)), smooth)
    addf(tuple(hi), smooth)

def prism_x(cx, cy, cz, sx, sy, sz, ch=0.0, smooth=False):
    hy, hz = sy * 0.5, sz * 0.5
    if ch > 1e-6:
        pts = [(-hy + ch, -hz), (hy - ch, -hz), (hy, -hz + ch), (hy, hz - ch),
               (hy - ch, hz), (-hy + ch, hz), (-hy, hz - ch), (-hy, -hz + ch)]
    else:
        pts = [(-hy, -hz), (hy, -hz), (hy, hz), (-hy, hz)]
    x0, x1 = cx - sx * 0.5, cx + sx * 0.5
    lo = [bm.verts.new((x0, cy + y, cz + z)) for y, z in pts]
    hi = [bm.verts.new((x1, cy + y, cz + z)) for y, z in pts]
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        addf((lo[i], lo[j], hi[j], hi[i]), smooth)
    addf(tuple(reversed(lo)), smooth)
    addf(tuple(hi), smooth)

def prism_y(cx, cy, cz, sx, sy, sz, ch=0.0, smooth=False):
    hx, hz = sx * 0.5, sz * 0.5
    if ch > 1e-6:
        pts = [(-hx + ch, -hz), (hx - ch, -hz), (hx, -hz + ch), (hx, hz - ch),
               (hx - ch, hz), (-hx + ch, hz), (-hx, hz - ch), (-hx, -hz + ch)]
    else:
        pts = [(-hx, -hz), (hx, -hz), (hx, hz), (-hx, hz)]
    y0, y1 = cy - sy * 0.5, cy + sy * 0.5
    lo = [bm.verts.new((cx + x, y0, cz + z)) for x, z in pts]
    hi = [bm.verts.new((cx + x, y1, cz + z)) for x, z in pts]
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        addf((lo[i], lo[j], hi[j], hi[i]), smooth)
    addf(tuple(reversed(lo)), smooth)
    addf(tuple(hi), smooth)

def tube(points, radii, sides=8, caps=True, smooth=True):
    pts = [Vector(p) for p in points]
    n = len(pts)
    if n < 2:
        return
    if not isinstance(radii, (list, tuple)):
        radii = [radii] * n
    tans = []
    for i in range(n):
        if i == 0:
            t = pts[1] - pts[0]
        elif i == n - 1:
            t = pts[-1] - pts[-2]
        else:
            t = pts[i + 1] - pts[i - 1]
        if t.length < 1e-9:
            t = Vector((0, 0, 1))
        tans.append(t.normalized())
    t0 = tans[0]
    ref = Vector((0, 0, 1)) if abs(t0.z) < 0.9 else Vector((1, 0, 0))
    nrm = t0.cross(ref).normalized()
    rings = []
    prev_t = t0
    for i in range(n):
        t = tans[i]
        if i > 0:
            q = prev_t.rotation_difference(t)
            nrm = (q @ nrm)
            nrm = (nrm - t * nrm.dot(t)).normalized()
        b = t.cross(nrm).normalized()
        r = radii[i]
        ring = []
        for k in range(sides):
            a = 2 * pi * k / sides
            ring.append(bm.verts.new(pts[i] + nrm * (cos(a) * r) + b * (sin(a) * r)))
        rings.append(ring)
        prev_t = t
    for i in range(n - 1):
        ra, rb = rings[i], rings[i + 1]
        for k in range(sides):
            k2 = (k + 1) % sides
            addf((ra[k], ra[k2], rb[k2], rb[k]), smooth)
    if caps:
        addf(tuple(reversed(rings[0])), False)
        addf(tuple(rings[-1]), False)

def cyl(p1, p2, r1, r2=None, seg=10, caps=True):
    if r2 is None:
        r2 = r1
    tube([p1, p2], [r1, r2], sides=seg, caps=caps)

def ellipsoid(c, sx, sy, sz, seg=12, rings=7, smooth=True):
    cx, cy, cz = c
    vs = []
    # rings lat -pi/2..pi/2
    step = pi / (rings + 1)
    for j in range(rings):
        lat = -pi / 2 + step * (j + 1)
        rr = cos(lat)
        zz = sin(lat)
        row = []
        for k in range(seg):
            a = 2 * pi * k / seg
            row.append(bm.verts.new((cx + cos(a) * rr * sx, cy + sin(a) * rr * sy, cz + zz * sz)))
        vs.append(row)
    pb = bm.verts.new((cx, cy, cz - sz))
    pt = bm.verts.new((cx, cy, cz + sz))
    for k in range(seg):
        k2 = (k + 1) % seg
        addf((pb, vs[0][k2], vs[0][k]), smooth)
        addf((pt, vs[-1][k], vs[-1][k2]), smooth)
    for j in range(rings - 1):
        for k in range(seg):
            k2 = (k + 1) % seg
            addf((vs[j][k], vs[j][k2], vs[j + 1][k2], vs[j + 1][k]), smooth)

def lathe_axis(center, axis_vec, profile, seg=20, smooth=True):
    """profile: list of (radius, along) ; revolve about arbitrary axis."""
    center = Vector(center)
    az = Vector(axis_vec).normalized()
    ref = Vector((0, 0, 1)) if abs(az.z) < 0.9 else Vector((1, 0, 0))
    ax = az.cross(ref).normalized()
    ay = az.cross(ax).normalized()
    rows = []
    pole_lo = pole_hi = None
    for idx, (r, h) in enumerate(profile):
        cen = center + az * h
        if r < 1e-6:
            v = bm.verts.new(cen)
            if idx == 0:
                pole_lo = v
            else:
                pole_hi = v
            rows.append(('p', v))
        else:
            row = []
            for k in range(seg):
                a = 2 * pi * k / seg
                row.append(bm.verts.new(cen + ax * (cos(a) * r) + ay * (sin(a) * r)))
            rows.append(('r', row))
    for i in range(len(rows) - 1):
        ta, va = rows[i]
        tb, vb = rows[i + 1]
        if ta == 'r' and tb == 'r':
            for k in range(seg):
                k2 = (k + 1) % seg
                addf((va[k], va[k2], vb[k2], vb[k]), smooth)
        elif ta == 'p' and tb == 'r':
            for k in range(seg):
                k2 = (k + 1) % seg
                addf((va, vb[k2], vb[k]), smooth)
        elif ta == 'r' and tb == 'p':
            for k in range(seg):
                k2 = (k + 1) % seg
                addf((va[k], va[k2], vb), smooth)
    # caps if ends are rings
    if rows[0][0] == 'r':
        addf(tuple(reversed(rows[0][1])), False)
    if rows[-1][0] == 'r':
        addf(tuple(rows[-1][1]), False)

def disc_axis(center, axis_vec, R, t, bevel=0.03, seg=24):
    prof = [(max(R - bevel, 0.001), -t / 2), (R, -t / 2 + bevel), (R, t / 2 - bevel), (max(R - bevel, 0.001), t / 2)]
    lathe_axis(center, axis_vec, prof, seg=seg, smooth=True)

def extrude_xz(profile, y0, y1, smooth=False):
    pts = list(profile)
    n = len(pts)
    fa = [bm.verts.new((x, y0, z)) for x, z in pts]
    fb = [bm.verts.new((x, y1, z)) for x, z in pts]
    for i in range(n):
        j = (i + 1) % n
        addf((fa[i], fa[j], fb[j], fb[i]), smooth)
    tris = tessellate_polygon([[Vector((x, 0, z)) for x, z in pts]])
    for tri in tris:
        try:
            addf(tuple(fa[i] for i in tri), smooth)
            addf(tuple(fb[i] for i in reversed(tri)), smooth)
        except Exception:
            pass

def spiral_pts(cx, cz, r0, r1, a0, turns, steps, y=0.0, direction=1):
    out = []
    for i in range(steps + 1):
        t = i / steps
        r = r0 + (r1 - r0) * t
        a = a0 + direction * turns * 2 * pi * t
        out.append(V(cx + r * cos(a), y, cz + r * sin(a)))
    return out

def bez2(p0, p1, p2, steps=12):
    p0, p1, p2 = Vector(p0), Vector(p1), Vector(p2)
    return [(1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t ** 2 * p2 for t in [i / steps for i in range(steps + 1)]]

def cloud_curl(cx, cz, y, r0, r1, a0, turns, tube_r, direction=1, steps=22):
    pts = spiral_pts(cx, cz, r0, r1, a0, turns, steps, y, direction)
    tube(pts, tube_r, sides=7, caps=True)

def ruyi_cloud(cx, cz, y, s=1.0, tube_r=0.045):
    """carved ruyi cloud head in XZ plane at fixed y"""
    # central lobe: circle loop
    pts = [V(cx + 0.10 * s * cos(a), y, cz + 0.075 * s + 0.10 * s * sin(a)) for a in [2 * pi * i / 16 for i in range(17)]]
    tube(pts, tube_r * s, sides=7)
    # two side lobes spirals
    cloud_curl(cx - 0.20 * s, cz + 0.02 * s, y, 0.165 * s, 0.035 * s, pi * 0.15, 1.35, tube_r * s, direction=1)
    cloud_curl(cx + 0.20 * s, cz + 0.02 * s, y, 0.165 * s, 0.035 * s, pi * 0.85, 1.35, tube_r * s, direction=-1)
    # lower drop spiral
    cloud_curl(cx, cz - 0.10 * s, y, 0.125 * s, 0.02 * s, pi / 2, 1.25, tube_r * s, direction=1)

def cloud_tracery(x0, x1, z0, z1, y, n_motifs, s=0.95, tube_r=0.05):
    """openwork 透雕 cloud band (no board) between beams"""
    zc = (z0 + z1) * 0.5
    cx = (x0 + x1) * 0.5
    margin = 0.62 if n_motifs > 1 else 0.0
    spacing = (x1 - x0 - 2 * margin) / (n_motifs - 1) if n_motifs > 1 else 0
    centers = [cx + (i - (n_motifs - 1) / 2) * spacing for i in range(n_motifs)]
    for xk in centers:
        ruyi_cloud(xk, zc + 0.02, y, s=s, tube_r=tube_r)
    # connecting S vines between motifs
    for a, b in zip(centers[:-1], centers[1:]):
        xa, xb = a + 0.46 * s, b - 0.46 * s
        if xb - xa < 0.05:
            continue
        pts = []
        for i in range(13):
            t = i / 12
            x = xa + (xb - xa) * t
            z = zc - 0.03 + 0.13 * s * sin(2 * pi * t) * (0.7 + 0.3 * sin(t * pi))
            pts.append(V(x, y, z))
        tube(pts, tube_r * 0.85, sides=7)
        # small leaf curl at midpoint
        cloud_curl((a + b) * 0.5, zc + 0.03, y, 0.10 * s, 0.015 * s, pi * 0.5, 1.1, tube_r * 0.7, direction=1 if (b - a) > 0 else -1, steps=14)
    # end scrolls near columns
    for side, xe in ((-1, x0), (1, x1)):
        cloud_curl(xe + side * 0.24, zc - 0.02, y, 0.14 * s, 0.025 * s, (pi * 0.5 if side > 0 else -pi * 0.5), 1.35, tube_r, direction=side, steps=18)

def scroll_tracery(x0, x1, z0, z1, y, n_waves=2.5, tube_r=0.052):
    """透雕卷云纹：一条连续波浪主藤 + 波峰/波谷处粗壮内卷云头，留净空，不做细碎缠线。"""
    zc = (z0 + z1) * 0.5
    half = (z1 - z0) * 0.5
    amp = min(0.075, half * 0.20)
    curl_r = min(0.132, max(0.055, (half - tube_r - amp + 0.02) * 0.5 + 0.015))
    # 连续波浪主藤
    N = 80
    pts = []
    for i in range(N + 1):
        t = i / N
        x = x0 + (x1 - x0) * t
        z = zc + amp * sin(2 * pi * n_waves * t)
        pts.append(V(x, y, z))
    tube(pts, tube_r, sides=8)
    # 波峰/波谷卷云头
    n_ext = int(round(2 * n_waves))
    for k in range(n_ext):
        t = (0.25 + 0.5 * k) / n_waves
        if t < -0.001 or t > 1.001:
            continue
        x = x0 + (x1 - x0) * t
        sgn = 1 if k % 2 == 0 else -1
        zext = zc + sgn * amp
        cz = zext + sgn * (curl_r - 0.018)
        a0 = -sgn * pi / 2
        # 内卷方向：顶部云头向开间中心一侧收卷，底部反向，左右对称成对
        direction = (1 if k % 2 == 0 else -1) * (1 if k < (n_ext - 1) * 0.5 else -1)
        pts_c = spiral_pts(x, cz, curl_r, 0.022, a0, 1.28, 20, y=y, direction=direction)
        tube(pts_c, tube_r * 0.92, sides=7)
        # 云眼小珠
        ellipsoid((x, y, cz), 0.038, 0.038, 0.038, seg=8, rings=4)
    # 两端小卷云收头
    for side, xe in ((-1, x0), (1, x1)):
        pts_e = spiral_pts(xe + side * 0.10, zc, 0.095, 0.018, pi * 0.5, 1.15, 14, y=y, direction=side)
        tube(pts_e, tube_r * 0.85, sides=6)

def bead_line(x0, x1, y, z, r=0.034, spacing=0.19):
    n = max(2, int(abs(x1 - x0) / spacing) + 1)
    for i in range(n):
        x = x0 + (x1 - x0) * i / (n - 1)
        ellipsoid((x, y, z), r, r * 0.95, r, seg=8, rings=5)

def meander_line(x0, x1, zbase, y, unit=0.34, h=0.17, r=0.027):
    path = []
    x = x0
    direction = 1
    while x + unit <= x1 + 1e-6:
        if direction > 0:
            rel = [(0, 0), (0.150, 0), (0.150, h), (0.060, h), (0.060, h * 0.42), (0.105, h * 0.42)]
        else:
            rel = [(0, 0), (0.150, 0), (0.150, h), (0.060, h), (0.060, h * 0.42), (0.105, h * 0.42)]
        for dx, dz in rel:
            path.append(V(x + dx * unit / 0.34, y, zbase + dz))
        # shift unit origin to next motif and reverse orientation by mirroring vertical
        x += unit * 0.50
        direction *= -1
        if direction < 0:
            # mirrored motif continues top/bottom swapped
            pass
        if len(path) > 2000:
            break
        # alternate path offset; stop if too long
        if x + unit * 0.50 > x1:
            break
        # build mirrored motif manually
        rel2 = [(0.150, h), (0.150, 0), (0.060, 0), (0.060, h * 0.58), (0.105, h * 0.58), (0.105, h)]
        for dx, dz in rel2:
            path.append(V(x + dx * unit / 0.34, y, zbase + dz))
        x += unit * 0.50
        direction *= -1
    if len(path) > 1:
        tube(path, r, sides=6)

# ---------------- column bases / columns ----------------
def cloud_motif_face(cx, cz, y, out, s=0.55, tube_r=0.034):
    # small ruyi cloud + two cloud curl tendrils on a vertical face
    ruyi_cloud(cx, cz, y + out * 0.005, s=s, tube_r=tube_r)
    for sx in (-1, 1):
        pts = []
        for i in range(11):
            t = i / 10
            x = cx + sx * (0.40 * s + 0.48 * s * t)
            z = cz + 0.05 * s * sin(t * 2 * pi)
            pts.append(V(x, y + out * 0.005, z))
        tube(pts, tube_r * 0.85, sides=6)
        cloud_curl(cx + sx * 0.94 * s, cz + 0.02 * s, y + out * 0.005, 0.13 * s, 0.02 * s,
                   (0 if sx > 0 else pi), 1.25, tube_r * 0.85, direction=sx, steps=15)

def drum_stone(cx, ysign, zc=1.03):
    # 抱鼓石：底座 + 鼓身 + 外圈弦纹 + 鼓钉 + 团云
    sxn = 1 if cx >= 0 else -1
    yc = ysign * 1.14
    # saddle base (local coordinates, world y via CY)
    prism_z(cx, yc, 0.0, 0.34, 0.56, 0.44, ch=0.07)
    prism_z(cx, yc, 0.32, 0.40, 0.50, 0.38, ch=0.06)
    # saddle blocks under drum
    prism_x(cx, yc, 0.47, 0.46, 0.44, 0.18, ch=0.04)
    # drum body (axis y), center world y = yc, local z in world coordinates => subtract BASE_Z later? build in world z already base offset 0? We build coords with local z=0 as ground at BASE_Z -> z arguments are local height
    center = V(cx, yc, zc)
    disc_axis(center, (0, 1, 0), 0.585, 0.34, bevel=0.055, seg=28)
    # raised rim ring
    y_out = yc + ysign * 0.19
    lathe_axis(V(cx, y_out, zc), (0, ysign, 0), [(0.44, 0.0), (0.47, 0.022), (0.52, 0.022), (0.55, 0.0)], seg=28)
    # central boss
    ellipsoid((cx, y_out + ysign * 0.02, zc), 0.17, 0.07, 0.17, seg=16, rings=7)
    # tiny cloud swirl on boss face
    cloud_curl(cx - 0.05, zc + 0.02, y_out + ysign * 0.085, 0.085, 0.012, pi * 0.3, 1.2, 0.018, direction=1, steps=12)
    cloud_curl(cx + 0.05, zc + 0.02, y_out + ysign * 0.085, 0.085, 0.012, pi * 0.7, 1.2, 0.018, direction=-1, steps=12)
    # drum studs ring
    for k in range(12):
        a = 2 * pi * k / 12
        ex = cx + cos(a) * 0.49
        ez = zc + sin(a) * 0.49
        ellipsoid((ex, y_out + ysign * 0.015, ez), 0.038, 0.045, 0.038, seg=8, rings=5)
    # scroll cloud tail from collar toward drum top (side volute)
    cloud_curl(cx - sxn * 0.28, zc - 0.28, y_out - ysign * 0.02, 0.14, 0.025, pi * 0.5, 1.3, 0.032, direction=-sxn, steps=16)
    cloud_curl(cx + sxn * 0.28, zc - 0.28, y_out - ysign * 0.02, 0.14, 0.025, pi * 0.5, 1.3, 0.032, direction=sxn, steps=16)

def build_column_base(cx, is_inner):
    # 须弥座
    prism_z(cx, 0, -0.03, 0.15, 0.86, 0.86, ch=0.10)
    prism_z(cx, 0, 0.15, 0.36, 0.72, 0.72, ch=0.08)
    prism_z(cx, 0, 0.36, 0.50, 0.84, 0.84, ch=0.10)
    prism_z(cx, 0, 0.47, 0.54, 0.88, 0.88, ch=0.10)
    # waist lotus-petal bosses on 4 faces (front/back/left/right)
    for face_axis in range(4):
        for k in (-1, 0, 1):
            if face_axis == 0:  # south face
                p = (cx + k * 0.30, -0.725, 0.255)
                ellipsoid(p, 0.085, 0.035, 0.125, seg=8, rings=5)
            elif face_axis == 1:
                p = (cx + k * 0.30, 0.725, 0.255)
                ellipsoid(p, 0.085, 0.035, 0.125, seg=8, rings=5)
            elif face_axis == 2:
                p = (cx - 0.725, k * 0.30, 0.255)
                ellipsoid(p, 0.035, 0.085, 0.125, seg=8, rings=5)
            else:
                p = (cx + 0.725, k * 0.30, 0.255)
                ellipsoid(p, 0.035, 0.085, 0.125, seg=8, rings=5)
    # 夹杆石 collar
    prism_z(cx, 0, 0.54, 0.68, 0.64, 0.64, ch=0.08)
    prism_z(cx, 0, 0.68, 2.12, 0.59, 0.59, ch=0.065)
    prism_z(cx, 0, 2.12, 2.23, 0.66, 0.66, ch=0.09)
    prism_z(cx, 0, 2.23, 2.31, 0.62, 0.62, ch=0.08)
    # side vertical bead/corner ribs on collar? small cloud medallions on front/back
    for ys in (-1, 1):
        cloud_motif_face(cx, 1.42, ys * 0.596, ys, s=0.55, tube_r=0.033)
    # sides (left/right faces)
    for xs in (-1, 1):
        # build flat cloud on side by temporarily using x-z plane? use ellipsoid bosses + curls in y-z
        yface = 0.0
        # simple raised ruyi: 3 lobes as ellipsoids on side face
        ellipsoid((cx + xs * 0.60, 0, 1.42), 0.04, 0.16, 0.115, seg=10, rings=5)
        ellipsoid((cx + xs * 0.60, -0.19, 1.42), 0.035, 0.11, 0.09, seg=8, rings=5)
        ellipsoid((cx + xs * 0.60, 0.19, 1.42), 0.035, 0.11, 0.09, seg=8, rings=5)
    # drums front/back
    for ys in (-1, 1):
        drum_stone(cx, ys)

def build_shaft(cx, z0, z1, r_bot, r_top, seg=18):
    # round shaft with slight entasis
    prof = []
    steps = 6
    for i in range(steps + 1):
        t = i / steps
        r = r_bot + (r_top - r_bot) * (t ** 1.15)
        prof.append((r, z0 + (z1 - z0) * t))
    lathe_axis(V(cx, 0, 0), (0, 0, 1), prof, seg=seg, smooth=True)
    # base ring torus-ish at top of collar
    lathe_axis(V(cx, 0, 0), (0, 0, 1), [(0.46, z0 - 0.01), (0.54, z0 + 0.02), (0.55, z0 + 0.09), (0.50, z0 + 0.12)], seg=seg)

def shaft_radius(z, z0, z1, r_bot, r_top):
    t = max(0.0, min(1.0, (z - z0) / (z1 - z0)))
    return r_bot + (r_top - r_bot) * (t ** 1.15)

def coil_dragon(cx, z0, z1, zc0, zc1, turns, scale=1.0):
    """蟠龙柱：绕圆石柱盘旋的浮雕龙，龙头在柱前上方，带角、须、鬃、四爪、背鳍、尾焰。"""
    steps = 40
    pts = []
    radii = []
    for i in range(steps + 1):
        t = i / steps
        z = zc0 + (zc1 - zc0) * t
        theta = -pi / 2 + 0.12 + (t - 1.0) * turns * 2 * pi
        rad = shaft_radius(z, z0, z1, 0.50, 0.44) + 0.055 * scale
        p = V(cx + cos(theta) * rad, sin(theta) * rad, z)
        pts.append(p)
        # head/neck thick, tail taper
        if t < 0.12:
            r = (0.115 - 0.02 * t) * scale
        elif t > 0.82:
            r = (0.115 * (1 - t) / 0.18 + 0.032) * scale
        else:
            r = 0.108 * scale
        radii.append(r)
    tube(pts, radii, sides=10, caps=True)
    # 龙身鳞脊：沿龙身外侧面逐节布横向弧形鳞棱（叠压瓦状），让盘龙不是一根光管
    for i in range(2, steps - 1):
        p = pts[i]
        t = i / steps
        theta = -pi / 2 + 0.12 + (t - 1.0) * turns * 2 * pi
        n = V(cos(theta), sin(theta), 0)
        tang = pts[i + 1] - pts[i - 1]
        if tang.length < 1e-8:
            continue
        tang.normalize()
        lat = tang.cross(n)
        if lat.length < 1e-6:
            continue
        lat.normalize()
        r = radii[i]
        rib = []
        for uu in (-0.80, -0.55, -0.28, 0.0, 0.28, 0.55, 0.80):
            c = sqrt(max(0.0, 1.0 - uu * uu))
            rib.append(p + n * (r * c + 0.012 * scale) + lat * (r * uu * 0.92))
        tube(rib, 0.021 * scale, sides=6, caps=True)
    # dorsal fins + scale ridges
    for i in range(4, steps - 2, 2):
        p = pts[i]
        t = (i / steps)
        theta = -pi / 2 + 0.12 + (t - 1.0) * turns * 2 * pi
        n = V(cos(theta), sin(theta), 0)
        # dorsal fins on outer side, pointing slightly upward/back
        if i % 4 == 0:
            b = p + n * (0.08 * scale) + V(0, 0, 0.055 * scale)
            tip = b + n * (0.10 * scale) + V(0, 0, 0.065 * scale)
            tube([b, (b + tip) * 0.5 + n * 0.015 * scale, tip], [0.055 * scale, 0.04 * scale, 0.012 * scale], sides=6)
        # small scale beads on body outward
        if i % 2 == 0:
            ellipsoid(p + n * (0.085 * scale), 0.042 * scale, 0.042 * scale, 0.042 * scale, seg=7, rings=4)
    # four limbs with 3 claws each, alternating along body
    limb_s = [0.22, 0.42, 0.62, 0.80]
    for li, ts in enumerate(limb_s):
        idx = int(ts * steps)
        p = pts[idx]
        theta = -pi / 2 + 0.12 + (ts - 1.0) * turns * 2 * pi
        n = V(cos(theta), sin(theta), 0)
        tang = V(-sin(theta), cos(theta), 0)
        # limb reaches around column surface sideways/up, grips shaft
        dirz = 1 if li % 2 == 0 else -1
        elbow = p + tang * (0.20 * scale * (1 if li % 2 == 0 else -1)) + n * (0.06 * scale) + V(0, 0, dirz * 0.11 * scale)
        paw = elbow + tang * (0.10 * scale * (1 if li % 2 == 0 else -1)) - n * (0.09 * scale) + V(0, 0, dirz * 0.05 * scale)
        tube([p, elbow, paw], [0.058 * scale, 0.050 * scale, 0.038 * scale], sides=7)
        ellipsoid(paw, 0.060 * scale, 0.060 * scale, 0.052 * scale, seg=8, rings=5)
        # three claws curling back into shaft
        for ck in (-1, 0, 1):
            cl0 = paw + tang * (0.03 * scale * ck) + V(0, 0, dirz * 0.03 * scale)
            cl1 = cl0 - n * (0.085 * scale) + V(0, 0, -dirz * 0.035 * scale) + tang * (0.035 * scale * ck)
            cl2 = cl1 - n * (0.035 * scale) + V(0, 0, -dirz * 0.055 * scale)
            tube([cl0, cl1, cl2], [0.032 * scale, 0.026 * scale, 0.010 * scale], sides=6)
    # tail flame curls near bottom
    p_tail = pts[0]
    th0 = -pi / 2 + 0.12 - turns * 2 * pi
    n0 = V(cos(th0), sin(th0), 0)
    tang0 = V(-sin(th0), cos(th0), 0)
    for ck in (-1, 0, 1):
        base = p_tail + tang0 * (0.04 * scale * ck)
        pts_c = spiral_pts(base.x, base.z, 0.13 * scale, 0.02 * scale, th0 + ck * 0.4, 1.15, 16, 0.0, direction=ck if ck != 0 else 1)
        # map spiral x/z into local radial plane using n0/tang0 orientation
        pp = []
        for j, q in enumerate(pts_c):
            t = j / 16
            off_n = 0.06 * scale + 0.05 * scale * t * ck
            pp.append(V(base.x, base.y, base.z) + tang0 * ((q.x - base.x)) + V(0, 0, (q.z - base.z)) + n0 * off_n)
        tube(pp, [0.042 * scale, 0.024 * scale, 0.008 * scale], sides=6) if False else tube(pp, 0.032 * scale, sides=6)
    # ---------------- dragon head at top (front facing) ----------------
    p = pts[-1]
    theta = -pi / 2 + 0.12
    n = V(cos(theta), sin(theta), 0)   # ~ (0.12, -0.99, 0)
    up = V(0, 0, 1)
    # neck continues upward/outward
    neck = pts[-1] + n * (0.10 * scale) + up * (0.10 * scale)
    # skull
    skull = neck + n * (0.07 * scale) + up * (0.10 * scale)
    ellipsoid(skull, 0.17 * scale, 0.14 * scale, 0.125 * scale, seg=14, rings=8)
    # muzzle/snout projecting forward out of column (n) and slightly up: front view shows snout
    snout = skull + n * (0.19 * scale) + up * (0.04 * scale)
    tube([skull + n * 0.08 * scale, snout], [0.115 * scale, 0.085 * scale], sides=9)
    ellipsoid(snout + n * 0.05 * scale, 0.085 * scale, 0.085 * scale, 0.075 * scale, seg=10, rings=6)
    # lower jaw
    jaw = skull + n * (0.15 * scale) - up * (0.085 * scale)
    ellipsoid(jaw, 0.11 * scale, 0.075 * scale, 0.045 * scale, seg=10, rings=5)
    # eyes (left/right relative to outward n: lateral axis = up x n)
    lat = up.cross(n).normalized()
    for ls in (-1, 1):
        eye = snout - n * (0.03 * scale) + lat * (0.075 * scale * ls) + up * (0.065 * scale)
        ellipsoid(eye, 0.042 * scale, 0.042 * scale, 0.042 * scale, seg=8, rings=5)
        # brow ridge
        b0 = eye + lat * (0.075 * scale * ls) + up * 0.035 * scale - n * 0.02 * scale
        b1 = eye + up * 0.075 * scale + n * 0.01 * scale
        tube([b0, b1], [0.032 * scale, 0.022 * scale], sides=6)
        # nostril bumps
        ellipsoid(snout + n * (0.075 * scale) + lat * (0.038 * scale * ls) + up * 0.028 * scale, 0.028 * scale, 0.028 * scale, 0.022 * scale, seg=7, rings=4)
        # horns sweeping back/up in the N-UP plane
        h0 = skull + lat * (0.085 * scale * ls) + up * (0.08 * scale)
        pts_h = [h0,
                 h0 - n * (0.08 * scale) + up * (0.15 * scale) + lat * (0.03 * scale * ls),
                 h0 - n * (0.20 * scale) + up * (0.24 * scale) + lat * (0.055 * scale * ls),
                 h0 - n * (0.32 * scale) + up * (0.22 * scale) + lat * (0.075 * scale * ls),
                 h0 - n * (0.38 * scale) + up * (0.31 * scale) + lat * (0.085 * scale * ls)]
        tube(pts_h, [0.045 * scale, 0.040 * scale, 0.032 * scale, 0.022 * scale, 0.010 * scale], sides=7)
        # whiskers: long S sweep from snout sides down/out
        w0 = snout + n * (0.08 * scale) + lat * (0.07 * scale * ls) + up * 0.01 * scale
        pts_w = [w0,
                 w0 + n * (0.14 * scale) + lat * (0.13 * scale * ls) - up * 0.03 * scale,
                 w0 + n * (0.20 * scale) + lat * (0.25 * scale * ls) - up * 0.14 * scale,
                 w0 + n * (0.14 * scale) + lat * (0.33 * scale * ls) - up * 0.24 * scale,
                 w0 + n * (0.03 * scale) + lat * (0.31 * scale * ls) - up * 0.34 * scale,
                 w0 - n * (0.02 * scale) + lat * (0.24 * scale * ls) - up * 0.36 * scale]
        tube(pts_w, [0.026 * scale, 0.024 * scale, 0.020 * scale, 0.016 * scale, 0.011 * scale, 0.006 * scale], sides=6)
    # mane flames behind skull
    for mk in (-1, 0, 1):
        m0 = skull - n * (0.07 * scale) + lat * (0.11 * scale * mk) + up * (0.02 * scale)
        pts_m = [m0,
                 m0 - n * (0.15 * scale) + lat * (0.06 * scale * mk) + up * (0.09 * scale),
                 m0 - n * (0.26 * scale) + lat * (0.12 * scale * mk) + up * (0.05 * scale),
                 m0 - n * (0.33 * scale) + lat * (0.17 * scale * mk) + up * (0.12 * scale),
                 m0 - n * (0.36 * scale) + lat * (0.12 * scale * mk) + up * (0.21 * scale)]
        tube(pts_m, [0.05 * scale, 0.042 * scale, 0.032 * scale, 0.022 * scale, 0.008 * scale], sides=6)
    # forehead pearl/crest
    ellipsoid(skull + n * (0.09 * scale) + up * (0.13 * scale), 0.045 * scale, 0.045 * scale, 0.06 * scale, seg=8, rings=5)

# ---------------- beams & reliefs ----------------
def catmull_chain(pts, n_per=6):
    out = []
    ext = [pts[0]] + list(pts) + [pts[-1]]
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        for j in range(n_per):
            t = j / n_per
            t2 = t * t
            t3 = t2 * t
            out.append(tuple(0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t +
                                    (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2 +
                                    (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3) for k in (0, 1)))
    out.append(tuple(pts[-1]))
    return out


def dragon_lintel_relief(sx, yface, out, cz, half_span):
    """双龙戏珠高浮雕（半幅，v90 重做）：大龙首、粗躯干、整鳞脊、双粗腿三爪、鹿角长须。
    v87c 版仍是细管盘绕+小头细腿，远看像蜥蜴/虫；此版把龙首放大到近 0.9m 长、躯干加粗一倍、
    只保留前后两条粗腿避免蜈蚣感，竖向吃满额枋浮雕带。"""
    sgn = sx

    def P(px, dz, dy=0.0):
        return Vector((sgn * px, yface + out * dy, cz + dz))

    def L3(path, radii, sides=10):
        tube([P(a[0], a[1], a[2] if len(a) > 2 else 0.05) for a in path], radii, sides=sides)

    def ell(px, dz, sxv, syv, szv, dy=0.045, seg=12, rings=7):
        ellipsoid(P(px, dz, dy), sxv, syv, szv, seg=seg, rings=rings)

    def curl(cx, czv, r0, r1, a0, turns, tr, dy, direction=1, steps=16):
        pts = spiral_pts(cx, czv, r0, r1, a0, turns, steps, y=0.0, direction=direction)
        tube([P(q.x, q.z, dy) for q in pts], tr, sides=7)

    # ---------------- 躯干：一条贯通的大 S / 弓背，粗管 -0.145 -> 0.075 ----------------
    yb = 0.035
    ctrl = [(0.98, 0.04), (1.12, 0.15), (1.32, 0.11), (1.52, -0.03),
            (1.72, -0.14), (1.93, -0.10), (2.11, 0.03), (2.27, 0.15), (2.38, 0.10)]
    spine = catmull_chain(ctrl, 6)
    N = len(spine) - 1
    body_pts, radii = [], []
    for i, (px, dz) in enumerate(spine):
        t = i / N
        r = 0.148 * (1.0 - 0.50 * t)
        radii.append(r)
        body_pts.append(P(px, dz, yb))
    tube(body_pts, radii, sides=14, caps=True)

    def frame_at(i):
        i0 = max(0, min(N - 1, i))
        dx = spine[i0 + 1][0] - spine[i0][0]
        dz = spine[i0 + 1][1] - spine[i0][1]
        ln = sqrt(dx * dx + dz * dz) or 1.0
        tx, tz = dx / ln, dz / ln
        nx, nz = -tz, tx
        if nz < 0:
            nx, nz = -nx, -nz
        return tx, tz, nx, nz

    # 粗鳞棱：沿躯干叠瓦状弧带（向观者面鼓起，不再只是细线）
    for i in range(3, N - 2, 2):
        px, dz = spine[i]
        r = radii[i]
        tx, tz, nx, nz = frame_at(i)
        rib = []
        for u in (-0.84, -0.58, -0.30, 0.0, 0.30, 0.58, 0.84):
            c = sqrt(max(0.0, 1.0 - u * u))
            dy = yb + r * c * 0.92 + 0.012
            wx = px + nx * (u * r) + tx * (0.030 * c)
            wz = dz + nz * (u * r) + tz * (0.030 * c)
            rib.append(P(wx, wz, dy))
        tube(rib, 0.024, sides=6, caps=True)
    # 腹甲横带（躯干下缘）
    for i in range(4, N - 2, 3):
        px, dz = spine[i]
        r = radii[i]
        tx, tz, nx, nz = frame_at(i)
        a = (px - nx * r * 0.92 + tx * 0.022, dz - nz * r * 0.92 + tz * 0.022, yb + r * 0.42)
        b = (px - nx * r * 1.06 - tx * 0.006, dz - nz * r * 1.06 - tz * 0.006, yb + r * 0.55)
        c = (px - nx * r * 0.92 - tx * 0.030, dz - nz * r * 0.92 - tz * 0.030, yb + r * 0.42)
        tube([P(*a), P(*b), P(*c)], [0.018, 0.022, 0.014], sides=5)

    # 背鳍：8 枚大焰齿
    for ts in (0.16, 0.26, 0.36, 0.46, 0.56, 0.66, 0.76, 0.86):
        i = int(round(ts * N))
        px, dz = spine[i]
        r = radii[i]
        tx, tz, nx, nz = frame_at(i)
        b1 = (px + nx * r * 0.86 - tx * 0.065, dz + nz * r * 0.86 - tz * 0.065, yb + 0.012)
        b2 = (px + nx * r * 0.86 + tx * 0.065, dz + nz * r * 0.86 + tz * 0.065, yb + 0.012)
        tip = (px + nx * (r + 0.115) + tx * 0.045, dz + nz * (r + 0.115) + tz * 0.045, 0.055)
        tube([P(*b1), P(*tip), P(*b2)], [0.034, 0.010, 0.034], sides=6)

    # ---------------- 粗壮前后双足三爪（不做四对小细腿） ----------------
    def leg(s_attach, elbow, wrist, paw, claws, r0=0.088, r1=0.074, r2=0.062):
        i = int(round(s_attach * N))
        px, dz = spine[i]
        tube([P(px, dz, 0.040), P(elbow[0], elbow[1], 0.050), P(wrist[0], wrist[1], 0.060), P(paw[0], paw[1], 0.068)],
             [r0, r1, r2, r2 * 0.92], sides=10)
        ell(paw[0], paw[1], 0.095, 0.065, 0.062, dy=0.070, seg=12, rings=6)
        for (ux, uz, curlk, ln) in claws:
            nl = math.hypot(ux, uz) or 1.0
            ux, uz = ux / nl, uz / nl
            p0 = (paw[0] + ux * 0.045, paw[1] + uz * 0.045, 0.078)
            p1 = (paw[0] + ux * (0.045 + ln * 0.48), paw[1] + uz * (0.045 + ln * 0.48), 0.084)
            p2 = (paw[0] + ux * (0.045 + ln * 0.86) - uz * 0.035 * curlk,
                  paw[1] + uz * (0.045 + ln * 0.86) + ux * 0.035 * curlk, 0.082)
            p3 = (paw[0] + ux * (0.045 + ln * 0.80) - uz * 0.090 * curlk,
                  paw[1] + uz * (0.045 + ln * 0.80) + ux * 0.090 * curlk, 0.074)
            tube([P(*p0), P(*p1), P(*p2), P(*p3)], [0.040, 0.034, 0.024, 0.007], sides=7)

    leg(0.10, (0.96, -0.050), (0.90, -0.115), (0.86, -0.150),
        [(-0.85, -0.52, 1, 0.120), (-0.45, -0.80, 1, 0.100), (0.30, -0.72, 1, 0.115)])
    leg(0.68, (1.88, -0.140), (1.85, -0.170), (1.82, -0.155),
        [(-0.90, -0.25, 1, 0.115), (0.05, -0.55, 1, 0.090), (0.90, -0.28, 1, 0.120)])

    # ---------------- 龙首：近 0.9m 长，占满浮雕带高度 ----------------
    # 颈接躯干
    tube([P(1.03, 0.045, 0.042), P(0.90, 0.040, 0.045), P(0.78, 0.035, 0.048)], [0.140, 0.132, 0.112], sides=12)
    # 颅骨 / 颊 / 眉弓
    ell(0.68, 0.035, 0.205, 0.105, 0.175, dy=0.048, seg=14, rings=8)
    ell(0.70, -0.035, 0.145, 0.085, 0.095, dy=0.056, seg=12, rings=6)
    ell(0.62, 0.115, 0.140, 0.090, 0.090, dy=0.062, seg=12, rings=6)
    # 眼：大凸珠眼 + 眉棱
    ell(0.615, 0.112, 0.064, 0.058, 0.064, dy=0.108, seg=12, rings=6)
    tube([P(0.50, 0.152, 0.082), P(0.60, 0.176, 0.092), P(0.71, 0.150, 0.086), P(0.78, 0.108, 0.072)],
         [0.030, 0.036, 0.030, 0.018], sides=7)
    # 上吻 / 鼻头 / 鼻卷
    tube([P(0.56, 0.090, 0.046), P(0.44, 0.095, 0.052), P(0.33, 0.100, 0.058), P(0.265, 0.112, 0.060)],
         [0.118, 0.110, 0.098, 0.088], sides=12)
    ell(0.36, 0.103, 0.100, 0.060, 0.080, dy=0.086, seg=12, rings=6)
    ell(0.255, 0.122, 0.102, 0.078, 0.080, dy=0.062, seg=12, rings=6)
    curl(0.205, 0.158, 0.050, 0.013, 0.2, 1.15, 0.028, 0.086, direction=1, steps=14)
    # 上唇
    tube([P(0.50, 0.030, 0.070), P(0.36, 0.043, 0.078), P(0.235, 0.062, 0.078)], [0.044, 0.040, 0.032], sides=8)
    # 下吻 / 下颌 / 下巴
    tube([P(0.58, -0.035, 0.042), P(0.45, -0.085, 0.050), P(0.33, -0.118, 0.055), P(0.255, -0.125, 0.055)],
         [0.090, 0.076, 0.060, 0.050], sides=11)
    ell(0.255, -0.128, 0.078, 0.062, 0.048, dy=0.058, seg=12, rings=6)
    tube([P(0.55, -0.065, 0.072), P(0.41, -0.112, 0.078), P(0.27, -0.142, 0.074)], [0.042, 0.036, 0.028], sides=8)
    # 舌 / 牙
    tube([P(0.53, -0.045, 0.080), P(0.41, -0.042, 0.086), P(0.30, -0.062, 0.086), P(0.245, -0.040, 0.080)],
         [0.034, 0.030, 0.024, 0.010], sides=7)
    for tx, tz0, tz1, rr in ((0.47, 0.032, -0.032, 0.028), (0.37, 0.036, -0.028, 0.025), (0.28, 0.048, -0.006, 0.022)):
        tube([P(tx, tz0, 0.088), P(tx - 0.008, tz1, 0.090)], [rr, 0.006], sides=6)
    for tx, tz0, tz1, rr in ((0.49, -0.070, -0.004, 0.026), (0.39, -0.095, -0.022, 0.024), (0.30, -0.112, -0.052, 0.020)):
        tube([P(tx, tz0, 0.090), P(tx - 0.006, tz1, 0.092)], [rr, 0.006], sides=6)

    # 双鹿角：粗主枝 + 分叉，贴 z<=0.28
    L3([(0.78, 0.145, 0.052), (0.92, 0.215, 0.062), (1.06, 0.245, 0.062), (1.16, 0.195, 0.056)],
       [0.054, 0.047, 0.036, 0.014], sides=9)
    L3([(0.99, 0.235, 0.062), (1.02, 0.278, 0.062), (1.09, 0.262, 0.056)], [0.031, 0.022, 0.008], sides=7)
    L3([(0.80, 0.105, 0.022), (0.95, 0.170, 0.022), (1.10, 0.192, 0.018), (1.20, 0.145, 0.014)],
       [0.044, 0.037, 0.027, 0.010], sides=9)
    # 耳
    L3([(0.70, 0.092, 0.022), (0.84, 0.100, 0.022), (0.89, 0.060, 0.022)], [0.050, 0.041, 0.012], sides=8)
    # 鬃焰（从头后扫向颈部，粗焰舌）
    L3([(0.80, 0.105, 0.032), (0.94, 0.170, 0.042), (1.04, 0.158, 0.042), (1.10, 0.090, 0.038)],
       [0.058, 0.050, 0.035, 0.010], sides=9)
    L3([(0.80, 0.000, 0.030), (0.95, -0.020, 0.040), (1.06, 0.012, 0.036), (1.10, -0.040, 0.032)],
       [0.056, 0.046, 0.031, 0.010], sides=9)
    L3([(0.80, -0.080, 0.026), (0.93, -0.120, 0.032), (1.02, -0.100, 0.032), (1.06, -0.160, 0.026)],
       [0.050, 0.041, 0.028, 0.008], sides=9)
    L3([(0.72, -0.110, 0.050), (0.82, -0.160, 0.056), (0.90, -0.142, 0.054)], [0.042, 0.032, 0.010], sides=8)
    # 长须：上下各一条，粗而有回卷，避开中央宝珠
    L3([(0.31, 0.132, 0.078), (0.275, 0.205, 0.084), (0.215, 0.255, 0.084), (0.160, 0.228, 0.080), (0.172, 0.190, 0.076)],
       [0.034, 0.030, 0.023, 0.015, 0.006], sides=7)
    L3([(0.30, 0.025, 0.074), (0.315, -0.075, 0.080), (0.275, -0.160, 0.082), (0.195, -0.215, 0.080), (0.140, -0.190, 0.074)],
       [0.032, 0.028, 0.022, 0.014, 0.006], sides=7)
    # 颌须
    L3([(0.42, -0.128, 0.060), (0.405, -0.205, 0.066), (0.345, -0.258, 0.062)], [0.034, 0.024, 0.007], sides=6)
    L3([(0.36, -0.140, 0.056), (0.312, -0.215, 0.062), (0.238, -0.250, 0.056)], [0.030, 0.021, 0.006], sides=6)

    # ---------------- 尾焰卷云 ----------------
    L3([(2.34, 0.09, 0.040), (2.44, 0.14, 0.048), (2.47, 0.21, 0.048), (2.40, 0.245, 0.042), (2.35, 0.215, 0.036)],
       [0.068, 0.060, 0.044, 0.025, 0.007], sides=8)
    L3([(2.30, -0.03, 0.036), (2.40, -0.07, 0.042), (2.44, -0.13, 0.040), (2.37, -0.165, 0.034), (2.31, -0.135, 0.030)],
       [0.054, 0.046, 0.032, 0.018, 0.006], sides=8)
    L3([(2.18, 0.01, 0.030), (2.24, 0.08, 0.034), (2.22, 0.145, 0.032), (2.17, 0.135, 0.028)],
       [0.040, 0.032, 0.018, 0.006], sides=7)
    # 配景粗卷云（填角但避开龙首）
    curl(1.56, -0.200, 0.075, 0.018, pi * 0.25, 1.2, 0.030, 0.024, direction=1, steps=16)
    curl(1.44, 0.215, 0.070, 0.016, pi * 0.55, 1.15, 0.028, 0.024, direction=-1, steps=14)
    curl(2.02, -0.205, 0.058, 0.014, pi * 0.45, 1.15, 0.026, 0.022, direction=1, steps=14)

    # ---------------- 中央火焰宝珠（仅 sx>0 生成一次，避免重叠噪点） ----------------
    if sx > 0:
        pc = P(0.0, 0.020, 0.078)
        ellipsoid(pc, 0.155, 0.090, 0.165, seg=18, rings=10)
        ring = [P(0.172 * cos(a), 0.020 + 0.172 * sin(a), 0.084) for a in [2 * pi * k / 28 for k in range(29)]]
        tube(ring, 0.028, sides=8)
        ellipsoid(P(0.0, 0.020, 0.155), 0.070, 0.044, 0.068, seg=12, rings=6)
        for fs in (-1, 1):
            tube([P(*q) for q in [(fs * 0.045, 0.160, 0.070), (fs * 0.085, 0.220, 0.076),
                                  (fs * 0.145, 0.255, 0.076), (fs * 0.175, 0.215, 0.072)]],
                 [0.040, 0.034, 0.024, 0.007], sides=7)
            tube([P(*q) for q in [(fs * 0.145, 0.085, 0.068), (fs * 0.215, 0.112, 0.074),
                                  (fs * 0.245, 0.172, 0.074), (fs * 0.215, 0.212, 0.070)]],
                 [0.034, 0.029, 0.020, 0.006], sides=7)
            tube([P(*q) for q in [(fs * 0.108, -0.085, 0.066), (fs * 0.175, -0.130, 0.072),
                                  (fs * 0.198, -0.190, 0.072), (fs * 0.150, -0.215, 0.066)]],
                 [0.032, 0.027, 0.018, 0.006], sides=7)
        tube([P(*q) for q in [(0.0, -0.168, 0.066), (0.020, -0.225, 0.072), (0.0, -0.255, 0.068)]],
             [0.032, 0.022, 0.006], sides=7)


def cloud_band_relief(xc, cz, width, yface, out, n=3, s=0.62, tube_r=0.036):
    yb = yface + out * 0.012
    margin = width * 0.5 - 0.55
    centers = [xc + (i - (n - 1) / 2) * ((2 * margin) / max(1, n - 1)) for i in range(n)] if n > 1 else [xc]
    for xk in centers:
        ruyi_cloud(xk, cz + 0.02, yb, s=s, tube_r=tube_r)
    for a, b in zip(centers[:-1], centers[1:]):
        pts = []
        for i in range(13):
            t = i / 12
            x = a + 0.40 * s + (b - a - 0.80 * s) * t
            z = cz + 0.07 * sin(2 * pi * t)
            pts.append(V(x, yb, z))
        tube(pts, tube_r * 0.8, sides=6)

def cloud_bracket(x_edge, z_top, inward_sx, depth, width, y0, y1):
    """雀替：云翼形托木，x_edge 为柱边，inward_sx 为伸入开间方向符号"""
    if inward_sx > 0:
        prof = [(x_edge, z_top), (x_edge + width, z_top), (x_edge + width * 0.86, z_top - depth * 0.18),
                (x_edge + width * 0.60, z_top - depth * 0.27), (x_edge + width * 0.42, z_top - depth * 0.45),
                (x_edge + width * 0.25, z_top - depth * 0.68), (x_edge + width * 0.10, z_top - depth * 0.86),
                (x_edge, z_top - depth)]
    else:
        prof = [(x_edge, z_top), (x_edge - width, z_top), (x_edge - width * 0.86, z_top - depth * 0.18),
                (x_edge - width * 0.60, z_top - depth * 0.27), (x_edge - width * 0.42, z_top - depth * 0.45),
                (x_edge - width * 0.25, z_top - depth * 0.68), (x_edge - width * 0.10, z_top - depth * 0.86),
                (x_edge, z_top - depth)]
    extrude_xz(prof, y0, y1)
    # raised cloud curls on outer faces
    for yf, out in ((y0, -1), (y1, 1)):
        yy = yf + out * 0.004
        for k, (fx, fz, rr) in enumerate([(0.15, 0.74, 0.12), (0.36, 0.76, 0.13), (0.62, 0.86, 0.09)]):
            cx = x_edge + inward_sx * width * fx
            cz = z_top - depth * fz
            cloud_curl(cx, cz, yy, rr * depth / 0.78, 0.015, pi * 0.5, 1.3, 0.028, direction=inward_sx, steps=14)

# ---------------- roof ----------------
class RoofSpec:
    def __init__(self, cx, cy, a, b, c, ze, H, U, thk=0.24, p=1.62):
        self.cx, self.cy = cx, cy
        self.a, self.b, self.c = a, b, c
        self.ze, self.H, self.U = ze, H, U
        self.thk = thk
        self.p = p

def roof_pt(sp, face, u, v, dz=0.0):
    if face == 0:   # front y-
        x = sp.cx + u * (sp.a * (1 - v) + sp.c * v)
        y = sp.cy - sp.b * (1 - v)
    elif face == 1: # back y+
        x = sp.cx + u * (sp.a * (1 - v) + sp.c * v)
        y = sp.cy + sp.b * (1 - v)
    elif face == 2: # left x-
        x = sp.cx - (sp.a * (1 - v) + sp.c * v)
        y = sp.cy + u * sp.b * (1 - v)
    else:           # right x+
        x = sp.cx + (sp.a * (1 - v) + sp.c * v)
        y = sp.cy + u * sp.b * (1 - v)
    uu = min(1.0, abs(u))
    lift = sp.U * (uu ** 3) * ((1 - v) ** 2)
    z = sp.ze + lift + (sp.H - lift) * (v ** sp.p)
    return V(x, y, z + dz)

def build_roof_shell(sp, nu=20, nv=9):
    for face in range(4):
        top = {}
        bot = {}
        for i in range(nu + 1):
            u = -1 + 2 * i / nu
            for j in range(nv + 1):
                v = j / nv
                top[(i, j)] = bm.verts.new(roof_pt(sp, face, u, v))
                bot[(i, j)] = bm.verts.new(roof_pt(sp, face, u, v, dz=-sp.thk))
        for i in range(nu):
            for j in range(nv):
                addf((top[(i, j)], top[(i + 1, j)], top[(i + 1, j + 1)], top[(i, j + 1)]), True)
                addf((bot[(i, j)], bot[(i, j + 1)], bot[(i + 1, j + 1)], bot[(i + 1, j)]), True)
        # eave fascia wall (v=0)
        for i in range(nu):
            addf((top[(i, 0)], bot[(i, 0)], bot[(i + 1, 0)], top[(i + 1, 0)]), False)
        # ridge wall for front/back (v=1)
        if face < 2:
            for i in range(nu):
                addf((top[(i, nv)], top[(i + 1, nv)], bot[(i + 1, nv)], bot[(i, nv)]), False)

def roof_hip_path(sp, sx, sy, v, dz=0.0):
    p = roof_pt(sp, 0 if sy < 0 else 1, sx, v, dz)
    return p

def build_roof_ornaments(sp, main=False):
    # tile rows
    n_front = max(10, int(round(2 * sp.a / 0.27)))
    for face in (0, 1):
        for i in range(n_front):
            u = -1 + (i + 0.5) * 2 / n_front
            vv = [0.035 + (0.925 - 0.035) * j / 10 for j in range(11)]
            pts = [roof_pt(sp, face, u, v, dz=0.012) for v in vv]
            tube(pts, [0.046 - 0.006 * (j / 10) for j in range(11)], sides=6, caps=True)
            # 瓦当 at eave
            pe = roof_pt(sp, face, u, 0.022, dz=-0.012)
            axis = (0, -1, 0) if face == 0 else (0, 1, 0)
            disc_axis(pe + Vector(axis) * 0.015, axis, 0.070, 0.075, bevel=0.016, seg=12)
            # 滴水 (flattened drop between tiles)
            if i < n_front - 1:
                u2 = u + 1 / n_front
                pd = roof_pt(sp, face, u2, 0.014, dz=-0.085)
                ellipsoid(pd, 0.055, 0.035, 0.085, seg=8, rings=5)
    n_side = max(8, int(round(2 * sp.b / 0.27)))
    for face in (2, 3):
        for i in range(n_side):
            u = -1 + (i + 0.5) * 2 / n_side
            vv = [0.035 + (0.925 - 0.035) * j / 10 for j in range(11)]
            pts = [roof_pt(sp, face, u, v, dz=0.012) for v in vv]
            tube(pts, [0.046 - 0.006 * (j / 10) for j in range(11)], sides=6, caps=True)
            pe = roof_pt(sp, face, u, 0.022, dz=-0.012)
            axis = (-1, 0, 0) if face == 2 else (1, 0, 0)
            disc_axis(pe + Vector(axis) * 0.015, axis, 0.070, 0.075, bevel=0.016, seg=12)
            if i < n_side - 1:
                u2 = u + 1 / n_side
                pd = roof_pt(sp, face, u2, 0.014, dz=-0.085)
                ellipsoid(pd, 0.035, 0.055, 0.085, seg=8, rings=5)
    # hip ridges + upturned corner tips + ridge beasts
    for sx in (-1, 1):
        for sy in (-1, 1):
            vv = [j / 12 for j in range(13)]
            pts = [roof_pt(sp, 0 if sy < 0 else 1, sx, v, dz=0.055) for v in vv]
            tube(pts, [0.090 - 0.012 * (j / 12) for j in range(13)], sides=8)
            # corner upturn (飞檐翼角)
            corner = roof_pt(sp, 0 if sy < 0 else 1, sx, 0.0, dz=0.04)
            tip_pts = [corner,
                       corner + V(sx * 0.16, sy * 0.16, 0.06),
                       corner + V(sx * 0.32, sy * 0.32, 0.15),
                       corner + V(sx * 0.42, sy * 0.42, 0.27),
                       corner + V(sx * 0.46, sy * 0.46, 0.42)]
            tube(tip_pts, [0.095, 0.085, 0.065, 0.042, 0.012], sides=8)
            # ridge beasts (3 on main, 2 on side), seated on hip ridge near eave
            nbeast = 3 if main else 2
            for bi in range(nbeast):
                vb = 0.10 + bi * 0.09
                pb = roof_pt(sp, 0 if sy < 0 else 1, sx, vb, dz=0.145)
                # facing outward along hip direction
                out = V(sx, sy, 0).normalized()
                ellipsoid(pb, 0.10, 0.085, 0.095, seg=9, rings=5)
                ellipsoid(pb + out * 0.075 + V(0, 0, 0.11), 0.075, 0.065, 0.075, seg=8, rings=5)
                # ears/horns
                tube([pb + out * 0.075 + V(0, 0, 0.15), pb + out * 0.065 + V(0, 0, 0.24)], [0.028, 0.008], sides=5)
                # tail curl
                cloud_curl(pb.x - out.x * 0.10, pb.z + 0.04, pb.y - out.y * 0.10, 0.06, 0.01, pi * 0.5, 1.1, 0.02, direction=sx, steps=10)
    # 正脊
    rtop = sp.ze + sp.H
    rlen = 2 * sp.c
    prism_x(sp.cx, sp.cy, rtop + 0.10, rlen + 0.26, 0.36, 0.30, ch=0.07)
    prism_x(sp.cx, sp.cy, rtop + 0.275, rlen + 0.48, 0.50, 0.10, ch=0.035)
    prism_x(sp.cx, sp.cy, rtop - 0.04, rlen + 0.34, 0.44, 0.08, ch=0.03)
    # small ridge bosses along 正脊
    nb = max(3, int(rlen / 0.38))
    for i in range(nb):
        x = sp.cx - rlen * 0.42 + rlen * 0.84 * i / max(1, nb - 1)
        ellipsoid((x, sp.cy, rtop + 0.345), 0.075, 0.060, 0.060, seg=8, rings=4)
    # 鸱吻 at both ends of ridge (curling inward)
    for sx in (-1, 1):
        z0 = rtop + 0.27
        xb = sp.cx + sx * (sp.c + 0.08)
        k = 1.0 if main else 0.72
        pts = [V(xb, sp.cy, z0),
               V(xb + sx * 0.10 * k, sp.cy, z0 + 0.15 * k),
               V(xb + sx * 0.20 * k, sp.cy, z0 + 0.34 * k),
               V(xb + sx * 0.16 * k, sp.cy, z0 + 0.52 * k),
               V(xb + sx * 0.02 * k, sp.cy, z0 + 0.62 * k),
               V(xb - sx * 0.10 * k, sp.cy, z0 + 0.54 * k),
               V(xb - sx * 0.08 * k, sp.cy, z0 + 0.43 * k)]
        tube(pts, [0.115 * k, 0.11 * k, 0.095 * k, 0.075 * k, 0.050 * k, 0.032 * k, 0.012 * k], sides=8)
        # lower jaw/base ornament
        ellipsoid((xb + sx * 0.02, sp.cy, z0 + 0.03 * k), 0.13 * k, 0.11 * k, 0.09 * k, seg=9, rings=5)
        # secondary fin behind curl
        pf = [V(xb + sx * 0.18 * k, sp.cy, z0 + 0.12 * k), V(xb + sx * 0.30 * k, sp.cy, z0 + 0.26 * k), V(xb + sx * 0.26 * k, sp.cy, z0 + 0.40 * k)]
        tube(pf, [0.05 * k, 0.035 * k, 0.010 * k], sides=6)
    # 宝顶 at center of ridge
    if main:
        zb = rtop + 0.34
        lathe_axis(V(sp.cx, sp.cy, 0), (0, 0, 1),
                   [(0.34, zb), (0.34, zb + 0.06), (0.27, zb + 0.10), (0.31, zb + 0.17),
                    (0.22, zb + 0.24), (0.14, zb + 0.30), (0.15, zb + 0.36),
                    (0.23, zb + 0.46), (0.245, zb + 0.57), (0.22, zb + 0.68),
                    (0.13, zb + 0.78), (0.075, zb + 0.86), (0.045, zb + 0.96), (0.02, zb + 1.06)], seg=18)
        # flame finial curls around top
        for k in range(4):
            a = pi * 0.5 * k + 0.4
            cx = sp.cx + 0.10 * cos(a)
            cy = sp.cy + 0.10 * sin(a)
            pts = [V(cx, cy, zb + 0.62), V(cx + 0.10 * cos(a), cy + 0.10 * sin(a), zb + 0.78),
                   V(cx + 0.04 * cos(a), cy + 0.04 * sin(a), zb + 0.90), V(cx - 0.04 * cos(a), cy - 0.04 * sin(a), zb + 0.97)]
            tube(pts, [0.048, 0.038, 0.024, 0.008], sides=6)
    else:
        zb = rtop + 0.27
        lathe_axis(V(sp.cx, sp.cy, 0), (0, 0, 1),
                   [(0.22, zb), (0.22, zb + 0.05), (0.15, zb + 0.10), (0.19, zb + 0.18),
                    (0.20, zb + 0.28), (0.15, zb + 0.38), (0.08, zb + 0.46), (0.025, zb + 0.55)], seg=14)

# ---------------- dougong ----------------
def dougong_cluster(x, y_base, z0, out, main=True):
    y = y_base + out * 0.0
    # base 坐斗
    prism_z(x, y + out * 0.03, z0, z0 + 0.19, 0.16, 0.16, ch=0.035)
    if main:
        # tier 1 arm along x
        prism_x(x, y + out * 0.10, z0 + 0.275, 0.80, 0.155, 0.15, ch=0.025)
        for dx in (-0.30, 0.0, 0.30):
            prism_z(x + dx, y + out * 0.10, z0 + 0.35, z0 + 0.48, 0.085, 0.09, ch=0.02)
        # vertical cross arm along y (翘)
        prism_y(x, y + out * 0.28, z0 + 0.275, 0.155, 0.46, 0.15, ch=0.025)
        # tier 2
        prism_x(x, y + out * 0.34, z0 + 0.50, 1.08, 0.16, 0.15, ch=0.025)
        for dx in (-0.42, 0.0, 0.42):
            prism_z(x + dx, y + out * 0.34, z0 + 0.575, z0 + 0.70, 0.085, 0.09, ch=0.02)
        prism_y(x, y + out * 0.57, z0 + 0.50, 0.16, 0.62, 0.15, ch=0.025)
        # tier 3
        prism_x(x, y + out * 0.60, z0 + 0.72, 1.34, 0.165, 0.155, ch=0.025)
        for dx in (-0.55, 0.0, 0.55):
            prism_z(x + dx, y + out * 0.60, z0 + 0.795, z0 + 0.92, 0.085, 0.092, ch=0.02)
        prism_y(x, y + out * 0.83, z0 + 0.72, 0.165, 0.66, 0.155, ch=0.025)
        prism_z(x, y + out * 0.83, z0 + 0.80, z0 + 0.98, 0.10, 0.11, ch=0.025)
        # 昂尖 (sloping beak) at outermost tip
        prism_y(x, y + out * 1.02, z0 + 0.60, 0.13, 0.36, 0.13, ch=0.03)
    else:
        # 2-tier compact for side roofs
        prism_x(x, y + out * 0.08, z0 + 0.235, 0.72, 0.145, 0.13, ch=0.022)
        for dx in (-0.26, 0.0, 0.26):
            prism_z(x + dx, y + out * 0.08, z0 + 0.30, z0 + 0.415, 0.075, 0.08, ch=0.018)
        prism_y(x, y + out * 0.24, z0 + 0.235, 0.14, 0.36, 0.13, ch=0.022)
        prism_x(x, y + out * 0.28, z0 + 0.43, 1.02, 0.15, 0.135, ch=0.022)
        for dx in (-0.40, 0.0, 0.40):
            prism_z(x + dx, y + out * 0.28, z0 + 0.497, z0 + 0.63, 0.075, 0.082, ch=0.018)
        prism_y(x, y + out * 0.50, z0 + 0.43, 0.15, 0.48, 0.135, ch=0.022)
        prism_z(x, y + out * 0.50, z0 + 0.50, z0 + 0.68, 0.09, 0.10, ch=0.02)
        prism_y(x, y + out * 0.70, z0 + 0.34, 0.12, 0.34, 0.115, ch=0.025)

def dougong_row(x0, x1, n, y_base, z0, out, main=True):
    for i in range(n):
        x = x0 + (x1 - x0) * i / max(1, n - 1)
        dougong_cluster(x, y_base, z0, out, main=main)

def rafters_row(sp, face, ys, z, n, length=0.42, r=0.036):
    # short round rafter tails under eaves
    for i in range(n):
        a = -1 + (i + 0.5) * 2 / n
        if face in (0, 1):
            x = sp.cx + a * (sp.a - 0.10)
            p_in = roof_pt(sp, face, a * 0.96, 0.17, dz=-sp.thk - 0.015)
            p_out = roof_pt(sp, face, a * 0.99, 0.012, dz=-sp.thk - 0.015)
            tube([p_in, p_out], [r, r * 0.92], sides=6)
        else:
            y = sp.cy + a * (sp.b - 0.10)
            p_in = roof_pt(sp, face, a * 0.96, 0.17, dz=-sp.thk - 0.015)
            p_out = roof_pt(sp, face, a * 0.99, 0.012, dz=-sp.thk - 0.015)
            tube([p_in, p_out], [r, r * 0.92], sides=6)

# =====================================================================
# 1. columns + bases
# =====================================================================
INNER_X = 2.80
OUTER_X = 6.75
INNER_TOP = 10.05
OUTER_TOP = 7.32
INNER_SHAFT_Z0 = 2.31

for sx in (-1, 1):
    cx = sx * INNER_X
    build_column_base(cx, True)
    build_shaft(cx, INNER_SHAFT_Z0, INNER_TOP, 0.50, 0.44)
    coil_dragon(cx, INNER_SHAFT_Z0, INNER_TOP, 2.48, 4.60, 1.28, scale=1.05)
    cx = sx * OUTER_X
    build_column_base(cx, False)
    build_shaft(cx, INNER_SHAFT_Z0, OUTER_TOP, 0.49, 0.45)
    coil_dragon(cx, INNER_SHAFT_Z0, OUTER_TOP, 2.48, 3.70, 1.05, scale=0.84)

print('V87_COLS', round(time.time() - T0, 1), flush=True)

# =====================================================================
# 2. central bay beams, tracery, reliefs, brackets
# =====================================================================
# 大额枋 5.45–6.15, 双龙戏珠 front/back
prism_x(0, 0, 5.80, 6.06, 0.78, 0.70, ch=0.06)
for ys, out in ((-1, -1), (1, 1)):
    dragon_lintel_relief(1, ys * 0.39, out, 5.80, 2.62)
    dragon_lintel_relief(-1, ys * 0.39, out, 5.80, 2.62)
    bead_line(-2.32, 2.32, ys * 0.395, 6.122, r=0.024, spacing=0.19)
    bead_line(-2.32, 2.32, ys * 0.395, 5.478, r=0.024, spacing=0.19)
# 花板透雕 openwork band 6.15–6.90
scroll_tracery(-2.32, 2.32, 6.15, 6.90, 0.0, n_waves=2.5, tube_r=0.052)
# 小额枋 6.90–7.45
prism_x(0, 0, 7.175, 6.06, 0.86, 0.55, ch=0.055)
for ys, out in ((-1, -1), (1, 1)):
    meander_line(-2.28, 2.28, 7.02, ys * 0.432, unit=0.36, h=0.17, r=0.025)
    bead_line(-2.32, 2.32, ys * 0.438, 7.41, r=0.033, spacing=0.19)
    bead_line(-2.32, 2.32, ys * 0.438, 6.94, r=0.033, spacing=0.19)
# 平板枋 7.45–7.72
prism_x(0, 0, 7.585, 7.30, 0.98, 0.27, ch=0.045)
# dougong main x±3.62, front/back
for out in (-1, 1):
    dougong_row(-3.62, 3.62, 15, 0.42 * out, 7.72, out, main=True)
    # 挑檐枋 & purlin
    prism_x(0, out * 1.02, 9.00, 7.50, 0.26, 0.52, ch=0.05)
    cyl((-3.72, out * 1.05, 9.405), (3.72, out * 1.05, 9.405), 0.125, 0.125, seg=12)
# 雀替 central bay at inner columns (front & back halves)
COL_FACE = 0.50
for sx in (-1, 1):
    for (ya, yb) in ((-0.42, -0.14), (0.14, 0.42)):
        cloud_bracket(sx * (INNER_X - COL_FACE + 0.02), 5.45, -sx, 0.80, 1.00, ya, yb)

print('V87_CENTRAL', round(time.time() - T0, 1), flush=True)

# =====================================================================
# 3. side bays beams, tracery, brackets
# =====================================================================
SIDE_CX = (INNER_X + OUTER_X) * 0.5  # 4.775
SIDE_W = OUTER_X - INNER_X             # 3.95
for sx in (-1, 1):
    cx = sx * SIDE_CX
    # 大额枋 4.35–4.90
    prism_x(cx, 0, 4.625, SIDE_W + 0.28, 0.74, 0.55, ch=0.055)
    for ys, out in ((-1, -1), (1, 1)):
        cloud_band_relief(cx, 4.625, SIDE_W - 0.3, ys * 0.37, out, n=3, s=0.62, tube_r=0.034)
        bead_line(cx - 1.82, cx + 1.82, ys * 0.375, 4.885, r=0.030, spacing=0.19)
        bead_line(cx - 1.82, cx + 1.82, ys * 0.375, 4.365, r=0.030, spacing=0.19)
    # 透雕花板 4.90–5.40
    scroll_tracery(cx - 1.85, cx + 1.85, 4.90, 5.40, 0.0, n_waves=2.5, tube_r=0.042)
    # 小额枋 5.40–5.82
    prism_x(cx, 0, 5.61, SIDE_W + 0.26, 0.82, 0.42, ch=0.05)
    for ys, out in ((-1, -1), (1, 1)):
        meander_line(cx - 1.80, cx + 1.80, 5.515, ys * 0.412, unit=0.34, h=0.13, r=0.022)
        bead_line(cx - 1.82, cx + 1.82, ys * 0.416, 5.79, r=0.028, spacing=0.19)
        bead_line(cx - 1.82, cx + 1.82, ys * 0.416, 5.43, r=0.028, spacing=0.19)
    # 平板枋 5.82–6.06 (span supports brackets)
    prism_x(sx * 5.16, 0, 5.94, 4.34, 0.92, 0.24, ch=0.042)
    for out in (-1, 1):
        dougong_row(sx * 3.68, sx * 7.16, 9, 0.38 * out, 6.06, out, main=False)
        prism_x(sx * 5.42, out * 0.90, 6.815, 4.56, 0.22, 0.29, ch=0.04)
        cyl((sx * 3.35, out * 0.92, 7.01), (sx * 7.50, out * 0.92, 7.01), 0.088, 0.088, seg=10)
    # 雀替 under side 大额枋 at inner & outer columns
    for colx, inward in ((INNER_X, 1), (OUTER_X, -1)):
        wx = sx * colx
        inw = inward * sx
        for (ya, yb) in ((-0.40, -0.14), (0.14, 0.40)):
            cloud_bracket(wx + inw * (COL_FACE - 0.01), 4.35, inw, 0.62, 0.80, ya, yb)

print('V87_SIDES', round(time.time() - T0, 1), flush=True)

# =====================================================================
# 4. roofs
# =====================================================================
MAIN_ROOF = RoofSpec(0.0, 0.0, 4.15, 2.10, 2.05, 9.15, 3.00, 0.42, thk=0.24, p=1.62)
build_roof_shell(MAIN_ROOF, nu=24, nv=10)
build_roof_ornaments(MAIN_ROOF, main=True)
for face in range(4):
    n = 34 if face < 2 else 18
    rafters_row(MAIN_ROOF, face, None, None, n)
# corner support beams (角梁) from bracket zone up to eave corners
for sx in (-1, 1):
    for sy in (-1, 1):
        p0 = V(sx * (MAIN_ROOF.a - 1.0), sy * (MAIN_ROOF.b - 1.0), 8.95)
        p1 = roof_pt(MAIN_ROOF, 0 if sy < 0 else 1, sx, 0.0, dz=-0.22)
        tube([p0, (p0 + p1) * 0.5 + V(0, 0, 0.10), p1], [0.10, 0.085, 0.065], sides=8)

for sx in (-1, 1):
    SIDE_ROOF = RoofSpec(sx * 5.70, 0.0, 2.25, 1.70, 0.55, 6.85, 1.68, 0.30, thk=0.20, p=1.62)
    build_roof_shell(SIDE_ROOF, nu=18, nv=8)
    build_roof_ornaments(SIDE_ROOF, main=False)
    for face in range(4):
        n = 20 if face < 2 else 14
        rafters_row(SIDE_ROOF, face, None, None, n)
    for sxs in (-1, 1):
        for sy in (-1, 1):
            p0 = V(sx * 5.70 + sxs * (SIDE_ROOF.a - 0.75), sy * (SIDE_ROOF.b - 0.75), 6.72)
            p1 = roof_pt(SIDE_ROOF, 0 if sy < 0 else 1, sxs, 0.0, dz=-0.18)
            tube([p0, (p0 + p1) * 0.5 + V(0, 0, 0.08), p1], [0.075, 0.060, 0.045], sides=7)

print('V87_ROOFS', round(time.time() - T0, 1), flush=True)

# ---------------- finalize ----------------
bm.normal_update()
bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
me = bpy.data.meshes.new('Archway_Shengqin_Mesh_v87')
bm.to_mesh(me)
bm.free()
me.update()

# replace old archway object
old = bpy.data.objects.get('Archway_Shengqin')
col = old.users_collection[0] if old else bpy.data.collections.get('Meta_NodesV27')
if old is not None:
    old_me = old.data
    bpy.data.objects.remove(old, do_unlink=True)
    if old_me and old_me.users == 0:
        bpy.data.meshes.remove(old_me)

ob = bpy.data.objects.new('Archway_Shengqin', me)
ob.location = (0.0, CY, BASE_Z)
col.objects.link(ob)
mat = bpy.data.materials.get('ClayGrey')
if mat is not None:
    me.materials.append(mat)
ob['wm_v87'] = 'grand_paifang_4col3bay'
ob['wm_v87_cy'] = CY
ob['wm_v87_note'] = '四柱三间三楼玉石牌坊：蟠龙柱/抱鼓石/透雕云花板/双龙戏珠额枋/重斗拱/飞檐瓦垄/宝顶鸱吻，无字素模'

xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]; zs = [v.co.z for v in me.vertices]
print('V87_BUILT', 'verts', len(me.vertices), 'polys', len(me.polygons), 'time', round(time.time() - T0, 1), flush=True)
print('V87_LOCAL_BBOX', round(min(xs), 2), round(max(xs), 2), round(min(ys), 2), round(max(ys), 2), round(min(zs), 2), round(max(zs), 2), flush=True)
print('V87_WORLD_BBOX', round(min(xs), 2), round(max(xs), 2), round(CY + min(ys), 2), round(CY + max(ys), 2), round(BASE_Z + min(zs), 2), round(BASE_Z + max(zs), 2), flush=True)
objs_mesh = [o for o in bpy.context.scene.objects if o.type == 'MESH']
print('V87_SCENE', 'objs_total', len(bpy.context.scene.objects), 'mesh', len(objs_mesh),
      'verts', sum(len(o.data.vertices) for o in objs_mesh), 'polys', sum(len(o.data.polygons) for o in objs_mesh), flush=True)

if '--dry' not in sys.argv:
    bpy.ops.wm.save_as_mainfile(filepath='/home/user/Doubao/chats/38454122521460994/blender-daguanyuan/daguanyuan_full_white.blend')
    print('V87_SAVED', flush=True)