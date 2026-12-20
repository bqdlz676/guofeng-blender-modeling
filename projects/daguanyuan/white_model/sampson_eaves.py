# -*- coding: utf-8 -*-
"""白模檐口滴水瓦：从已成形的屋面网格反采檐口曲线，在筒瓦瓦当之间补如意形滴水瓦。
为什么：九野 LOD0 只在檐口做了瓦当圆盘与椽头，没有滴水瓦，檐口边缘缺一层下垂的齿状剪影；
不重写屋面，只读取现有 Roof 顶点求前/后/左/右檐口最低外缘曲线，沿曲线每 0.27m 挂一枚滴水，
贴在檐口外皮下方，不改动瓦面与椽子。
适用条件：屋面使用九野 Roof 网格；按实测层高带分离三层楼阁屋面与单层配殿屋面。
"""
import bpy, bmesh, math


def _merge(src, dst):
    me = bpy.data.meshes.new('tmp'); src.to_mesh(me); src.free()
    dst.from_mesh(me); bpy.data.meshes.remove(me)


def _drip(bm, x, y, z, orient, out_sign, scale=1.0):
    # 如意形滴水轮廓（局部 u=沿檐方向，v=上下），挂在檐口外皮
    prof = [(-0.078, 0.035), (0.078, 0.035), (0.090, -0.015), (0.062, -0.070),
            (0.030, -0.105), (0.0, -0.145), (-0.030, -0.105), (-0.062, -0.070), (-0.090, -0.015)]
    hw = 0.030 * scale
    m = bmesh.new()
    v0 = []; v1 = []
    for u, v in prof:
        uu = u * scale; vv = v * scale
        if orient == 'x':      # 檐口沿 X 方向，厚度沿 Y
            v0.append(m.verts.new((x + uu, y - out_sign * hw, z + vv)))
            v1.append(m.verts.new((x + uu, y + out_sign * hw, z + vv)))
        else:                   # 檐口沿 Y 方向，厚度沿 X
            v0.append(m.verts.new((x - out_sign * hw, y + uu, z + vv)))
            v1.append(m.verts.new((x + out_sign * hw, y + uu, z + vv)))
    caps = [m.faces.new(v0), m.faces.new(list(reversed(v1)))]
    n = len(prof)
    for i in range(n):
        j = (i + 1) % n
        m.faces.new([v0[j], v0[i], v1[i], v1[j]])
    bmesh.ops.triangulate(m, faces=caps)
    bmesh.ops.recalc_face_normals(m, faces=m.faces)
    _merge(m, bm)


def _edge_curve(band_pts, axis, side, lo, hi, step=0.22):
    """把带内顶点按沿檐坐标分箱，取最外缘点，返回 [(u, out, z)] 曲线。"""
    bins = {}
    for p in band_pts:
        if axis == 'x':
            if side == 'front' and p.y > 4.8: continue
            if side == 'back' and p.y < 5.2: continue
            u = p.x; out = p.y if side == 'front' else -p.y
        else:
            if side == 'left' and p.x > 0: continue
            if side == 'right' and p.x < 0: continue
            u = p.y; out = p.x if side == 'left' else -p.x
        if u < lo or u > hi: continue
        k = round(u / step)
        if k not in bins or out < bins[k][0]:
            bins[k] = [out, p.z, p.z, 1]
        elif abs(out - bins[k][0]) < 0.09:
            bins[k][1] += p.z; bins[k][2] = max(bins[k][2], p.z); bins[k][3] += 1
    out = []
    for k in sorted(bins):
        b = bins[k]; u = k * step
        z = b[1] / b[3]
        # 用最高点与均值折中，避免取到瓦面内部
        out.append((u, b[0], z * 0.6 + b[2] * 0.4))
    return out


def _sample(curve, u):
    if not curve: return None
    for i in range(len(curve) - 1):
        a, b = curve[i], curve[i + 1]
        if a[0] <= u <= b[0]:
            t = (u - a[0]) / max(1e-6, b[0] - a[0])
            return (a[1] * (1 - t) + b[1] * t, a[2] * (1 - t) + b[2] * t)
    return None


def _add_edges(bm, roof_pts, zlo, zhi, sides, ylo=0.0, yhi=10.0, xlim=11.0, step=0.27):
    band = [p for p in roof_pts if zlo <= p.z <= zhi]
    if not band: return 0
    cnt = 0
    # 前/后檐：沿 X
    if 'front' in sides or 'back' in sides:
        xs = [p.x for p in band if ylo - 2.0 <= p.y <= yhi + 2.0]
        if xs:
            xmin, xmax = min(xs) + 0.35, max(xs) - 0.35
            for side in ('front', 'back'):
                if side not in sides: continue
                curve = _edge_curve(band, 'x', side, xmin - 0.2, xmax + 0.2)
                if not curve: continue
                u = xmin; k = 0
                while u <= xmax:
                    s = _sample(curve, u)
                    if s:
                        out, ze = s
                        if side == 'front':
                            _drip(bm, u, out - 0.015, ze - 0.025, 'x', -1.0)
                        else:
                            _drip(bm, u, -out + 0.015, ze - 0.025, 'x', 1.0)
                        cnt += 1
                    u += step; k += 1
    # 左/右檐：沿 Y
    if 'left' in sides or 'right' in sides:
        ys = [p.y for p in band if abs(p.x) <= xlim + 1.0]
        if ys:
            ymin, ymax = min(ys) + 0.35, max(ys) - 0.35
            for side in ('left', 'right'):
                if side not in sides: continue
                curve = _edge_curve(band, 'y', side, ymin - 0.2, ymax + 0.2)
                if not curve: continue
                u = ymin
                while u <= ymax:
                    s = _sample(curve, u)
                    if s:
                        out, ze = s
                        if side == 'left':
                            _drip(bm, out - 0.015, u, ze - 0.025, 'y', -1.0)
                        else:
                            _drip(bm, -out + 0.015, u, ze - 0.025, 'y', 1.0)
                        cnt += 1
                    u += step
    return cnt


def build_eave_drips(col, clay):
    total = 0
    for cname, bands, sides in [
        ('Arch_Tower', [(6.3, 8.2, ['front', 'back', 'left', 'right']),
                        (10.4, 12.2, ['front', 'back', 'left', 'right']),
                        (15.5, 17.8, ['front', 'back', 'left', 'right'])], None),
        ('Arch_LeftHall', [(5.8, 7.2, ['front', 'back'])], None),
        ('Arch_RightHall', [(5.8, 7.2, ['front', 'back'])], None),
    ]:
        c = bpy.data.collections.get(cname)
        if c is None: continue
        roofs = [o for o in c.objects if o.type == 'MESH' and o.name.endswith('_Roof')]
        if not roofs: continue
        roof_pts = [roofs[0].matrix_world @ v.co for v in roofs[0].data.vertices]
        bm = bmesh.new()
        cnt = 0
        for zlo, zhi, sd in bands:
            cnt += _add_edges(bm, roof_pts, zlo, zhi, sd)
        if len(bm.verts):
            me = bpy.data.meshes.new(cname.replace('Arch_', 'Bld_') + '_EaveDrips')
            bm.to_mesh(me); bm.free(); me.materials.append(clay)
            c.objects.link(bpy.data.objects.new(me.name, me))
            print('EARAVE_DRIPS', cname, cnt, 'verts', len(me.vertices))
            total += cnt
        else:
            bm.free()
    print('EAVE_DRIPS_TOTAL', total)