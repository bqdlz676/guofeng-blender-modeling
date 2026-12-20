# -*- coding: utf-8 -*-
"""白模挂落精修：在楼阁三层前檐/山面与两座配殿前廊檐梁下补万字回纹挂落。
为什么：九野的 Beams 只有光秃的额枋，柱间没有挂落，素模里檐下是一条空带；补上透空回纹挂落后
柱、枋、挂落形成完整的三层木构层次，且挂落是纯贴附在柱间开口内的薄构件，不改动墙、柱、屋顶。
适用条件：坐标按九野 jiangnan 生成结果实测柱位写入；若对应 Beams 对象不存在则跳过不报错。
"""
import bpy, bmesh


def _box(bm, cx, cy, cz, sx, sy, sz):
    m = bmesh.new(); bmesh.ops.create_cube(m, size=1.0)
    bmesh.ops.scale(m, vec=(sx, sy, sz), verts=m.verts)
    bmesh.ops.translate(m, vec=(cx, cy, cz), verts=m.verts)
    me = bpy.data.meshes.new('tmp'); m.to_mesh(me); m.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)


def _bar(bm, orient, plane, u0, u1, z0, z1, thick=0.052):
    cu = (u0 + u1) * 0.5; cz = (z0 + z1) * 0.5
    du = abs(u1 - u0); dz = abs(z1 - z0)
    if du < 1e-5 or dz < 1e-5: return
    if orient == 'x':
        _box(bm, cu, plane, cz, du, thick, dz)
    else:
        _box(bm, plane, cu, cz, thick, du, dz)


def _panel(bm, orient, plane, u_start, u_end, z_top, H):
    u0, u1 = u_start, u_end
    L = u1 - u0
    if L < 0.5: return
    H = min(H, 0.86)
    th = 0.052
    top = z_top
    bot = z_top - H
    # 上枋、下枋、两端抱柱立边
    _bar(bm, orient, plane, u0, u1, top - 0.060, top, th)
    _bar(bm, orient, plane, u0, u1, bot, bot + 0.048, th)
    _bar(bm, orient, plane, u0, u0 + 0.058, bot, top, th)
    _bar(bm, orient, plane, u1 - 0.058, u1, bot, top, th)
    ua = u0 + 0.058; ub = u1 - 0.058
    zi0 = bot + 0.048; zi1 = top - 0.060
    # 四等分竖棂与中横枋
    ncell = 4
    xs = [ua + (ub - ua) * k / ncell for k in range(ncell + 1)]
    for x in xs[1:-1]:
        _bar(bm, orient, plane, x - 0.017, x + 0.017, zi0, zi1, th * 0.82)
    zmid = (zi0 + zi1) * 0.5
    _bar(bm, orient, plane, ua, ub, zmid - 0.019, zmid + 0.019, th * 0.90)
    # 每格上下各做一圈回纹套框，形成透空灯笼锦
    for k in range(ncell):
        ca = xs[k] + 0.060; cb = xs[k + 1] - 0.060
        if cb - ca < 0.10: continue
        for za, zb in ((zi0 + 0.045, zmid - 0.055), (zmid + 0.055, zi1 - 0.045)):
            if zb - za < 0.08: continue
            m = 0.028
            _bar(bm, orient, plane, ca, cb, zb - m, zb, th * 0.72)
            _bar(bm, orient, plane, ca, cb, za, za + m, th * 0.72)
            _bar(bm, orient, plane, ca, ca + m, za, zb, th * 0.72)
            _bar(bm, orient, plane, cb - m, cb, za, zb, th * 0.72)
            # 套框中心小竖棂（两短竖），回纹更密
            cm = (ca + cb) * 0.5
            if cb - ca > 0.30:
                _bar(bm, orient, plane, cm - 0.016, cm + 0.016, za + m + 0.010, zb - m - 0.010, th * 0.66)
    # 下枋垂挂小云头（每个分格中心与两端竖棂下）
    for x in [xs[0] + 0.058] + xs[1:-1] + [xs[-1] - 0.058]:
        _bar(bm, orient, plane, x - 0.028, x + 0.028, bot - 0.068, bot, th * 0.90)


def _make(colname, name, panels, clay):
    col = bpy.data.collections.get(colname)
    if col is None: return
    bm = bmesh.new()
    for orient, plane, u0, u1, ztop, H in panels:
        _panel(bm, orient, plane, u0, u1, ztop, H)
    if len(bm.verts) == 0:
        bm.free(); return
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(clay)
    ob = bpy.data.objects.new(name, me); col.objects.link(ob)
    print('GUAHUO', name, len(panels), 'panels verts', len(me.vertices))


def build_guahuo(col, clay):
    # 楼阁：三层檐枋下（柱位实测：面阔 x = -8.5,-5.36,-1.91,1.91,5.36,8.5；进深 y = 0.6,3.53,6.47,9.4）
    xs = [-8.5, -5.36, -1.91, 1.91, 5.36, 8.5]
    ys = [0.6, 3.53, 6.47, 9.4]
    levels = [(6.80, 0.72), (10.72, 0.68), (14.62, 0.64)]
    tp = []
    for ztop, H in levels:
        # 前檐（含明间、次间、梢间五开间）
        for a, b in zip(xs[:-1], xs[1:]):
            tp.append(('x', 0.35, a + 0.20, b - 0.20, ztop, H))
        # 后檐五开间（与墙面平齐略外挑，补背立面密度）
        for a, b in zip(xs[:-1], xs[1:]):
            tp.append(('x', 9.65, a + 0.20, b - 0.20, ztop, H))
        # 左右山面各三开间
        for px in (-8.74, 8.74):
            for a, b in zip(ys[:-1], ys[1:]):
                tp.append(('y', px, a + 0.18, b - 0.18, ztop, H))
    _make('Arch_Tower', '楼阁_jiangnan_3_Guahuo', tp, clay)

    # 配殿：前廊外柱之间挂落（左厅前柱 y=-1.06 → 挂落平面 -1.29；右厅 y=-1.47 → -1.70）
    h4 = bpy.data.collections.get('Arch_LeftHall')
    if h4:
        beams = [o for o in h4.objects if o.name.endswith('_Beams')]
        ztop = (min((beams[0].matrix_world @ v.co).z for v in beams[0].data.vertices) if beams else 5.39)
        hx = [-25.61, -22.33, -18.67, -15.39]
        p = [('x', -1.29, a + 0.22, b - 0.22, ztop, 0.68) for a, b in zip(hx[:-1], hx[1:])]
        p += [('x', 10.16, a + 0.22, b - 0.22, ztop, 0.68) for a, b in zip(hx[:-1], hx[1:])]
        _make('Arch_LeftHall', '厅堂_jiangnan_4_Guahuo', p, clay)
    h6 = bpy.data.collections.get('Arch_RightHall')
    if h6:
        beams = [o for o in h6.objects if o.name.endswith('_Beams')]
        ztop = (min((beams[0].matrix_world @ v.co).z for v in beams[0].data.vertices) if beams else 5.36)
        hx = [14.69, 18.43, 22.57, 26.31]
        p = [('x', -1.70, a + 0.22, b - 0.22, ztop, 0.68) for a, b in zip(hx[:-1], hx[1:])]
        p += [('x', 10.47, a + 0.22, b - 0.22, ztop, 0.68) for a, b in zip(hx[:-1], hx[1:])]
        _make('Arch_RightHall', '厅堂_jiangnan_6_Guahuo', p, clay)