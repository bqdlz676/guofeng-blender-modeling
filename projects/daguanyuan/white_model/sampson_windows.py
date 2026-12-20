"""手作槛窗模块：给主楼阁二、三、四层门窗洞口补上真实窗扇、灯笼框窗棂、角牙与窗纸背板。
v11 新增。只建素模几何，不引入新材质；窗纸用同一灰泥材质作实体背板，避免渲染成透空黑洞。
"""
import bpy, bmesh, math
from mathutils import Matrix, Vector

Z = Vector((0.0, 0.0, 1.0))


def _add_box(bm, sx, sy, sz, cx, cy, cz, bev=None):
    """在窗本地坐标 (x 水平, y 竖直, z 朝外) 加一个倒角木条盒。"""
    if bev is None:
        bev = min(0.006, 0.22 * min(sx, sy, sz))
    tmp = bmesh.new()
    bmesh.ops.create_cube(tmp, size=1.0)
    bmesh.ops.scale(tmp, vec=(sx, sy, sz), verts=tmp.verts)
    if bev >= 0.0015:
        bmesh.ops.bevel(tmp, geom=list(tmp.edges), offset=bev, segments=1, affect='EDGES')
    bmesh.ops.translate(tmp, vec=(cx, cy, cz), verts=tmp.verts)
    me = bpy.data.meshes.new('tmp_win'); tmp.to_mesh(me); tmp.free()
    bm.from_mesh(me); bpy.data.meshes.remove(me)


def _add_prism(bm, pts, zc, thick):
    """把 2D 多边形沿本地 z 挤出为角牙木片。pts 为 [(x,y)...]。"""
    zf = zc + thick * 0.5; zb = zc - thick * 0.5
    vf = [bm.verts.new((x, y, zf)) for x, y in pts]
    vb = [bm.verts.new((x, y, zb)) for x, y in pts]
    n = len(pts)
    bm.faces.new(vf)
    bm.faces.new(list(reversed(vb)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((vf[i], vb[i], vb[j], vf[j]))


def _corner_bracket(bm, corner_x, corner_y, sx, sy, a, b, zc, thick):
    """在窗扇灯笼框内角加一枚弧边角牙；sx/sy 指向窗洞内部。"""
    # 从长边端点 (a,0) 沿二次贝塞尔弧到 (0,b)，控制点靠近转角形成柔和凹弧
    pts = [(0.0, 0.0), (a, 0.0)]
    ctrl = (0.52 * a, 0.52 * b)
    for k in range(1, 7):
        t = k / 7.0
        x = (1 - t) ** 2 * a + 2 * (1 - t) * t * ctrl[0]
        y = 2 * (1 - t) * t * ctrl[1] + t ** 2 * b
        pts.append((x, y))
    pts.append((0.0, b))
    wpts = [(corner_x + sx * px, corner_y + sy * py) for px, py in pts]
    _add_prism(bm, wpts, zc, thick)


def _build_leaf(bm, cx_leaf, W, H, depth_mid):
    """一扇竖长槛窗扇：外框 + 灯笼框格心 + 步步锦边棂 + 四角角牙。"""
    stile_w = 0.052; rail_h = 0.052
    dpt = 0.050
    # 窗扇四边框（竖梃通高，横档夹在竖梃之间）
    for sx in (-1, 1):
        _add_box(bm, stile_w, H, dpt, cx_leaf + sx * (W / 2 - stile_w / 2), 0.0, depth_mid)
    inner_w = W - 2 * stile_w
    for sy in (-1, 1):
        _add_box(bm, inner_w, rail_h, dpt, cx_leaf, sy * (H / 2 - rail_h / 2), depth_mid)
    # 内圈细压边线（仔边），给窗扇正面增加一道阴影线脚
    bead = 0.016
    for sx in (-1, 1):
        _add_box(bm, bead, H - 2 * rail_h, 0.018,
                 cx_leaf + sx * (W / 2 - stile_w - bead / 2), 0.0, depth_mid + dpt / 2 + 0.002, 0.003)
    for sy in (-1, 1):
        _add_box(bm, inner_w - 2 * bead, bead, 0.018, cx_leaf,
                 sy * (H / 2 - rail_h - bead / 2), depth_mid + dpt / 2 + 0.002, 0.003)

    iw = inner_w - 2 * bead
    ih = H - 2 * rail_h - 2 * bead
    # 灯笼框：距格心边缘留出一圈边棂带
    band_x = min(0.118, iw * 0.20)
    band_y = min(0.142, ih * 0.17)
    ring_w = 0.036; ring_d = 0.042
    ring_ow = iw - 2 * band_x
    ring_oh = ih - 2 * band_y
    lan_w = ring_ow - 2 * ring_w
    lan_h = ring_oh - 2 * ring_w
    rz = depth_mid - 0.004
    for sy in (-1, 1):
        _add_box(bm, ring_ow, ring_w, ring_d, cx_leaf,
                 sy * (ring_oh / 2 - ring_w / 2), rz, 0.006)
    for sx in (-1, 1):
        _add_box(bm, ring_w, ring_oh - 2 * ring_w, ring_d,
                 cx_leaf + sx * (ring_ow / 2 - ring_w / 2), 0.0, rz, 0.006)
    # 边棂带：上下各三根竖棂，左右各三根横棂，分成小方格
    strut_w = 0.026; strut_d = 0.034; sz = depth_mid + 0.002
    for sy in (-1, 1):
        for fx in (-1 / 3.0, 0.0, 1 / 3.0):
            _add_box(bm, strut_w, band_y, strut_d,
                     cx_leaf + fx * lan_w, sy * (ring_oh / 2 + band_y / 2), sz, 0.004)
    for sx in (-1, 1):
        for fy in (-0.30, 0.0, 0.30):
            _add_box(bm, band_x, strut_w, strut_d,
                     cx_leaf + sx * (ring_ow / 2 + band_x / 2), fy * lan_h, sz, 0.004)
    # 四角角牙：落于灯笼框内角，进深 0.022
    a = min(0.108, lan_w * 0.27)
    b = min(0.132, lan_h * 0.20)
    for sx in (-1, 1):
        for sy in (-1, 1):
            _corner_bracket(bm, cx_leaf + sx * lan_w / 2, sy * lan_h / 2,
                            -sx, -sy, a, b, depth_mid + 0.004, 0.022)
    # 中缝面叶：左右扇交接处一小块包铜页与拉手，灰模里只做几何层次
    return lan_w, lan_h


def _frame_top_floor(bm, W, H):
    """四层原先只有墙体洞口、没有窗框，这里补一圈带披水窗台的外框。"""
    fw = 0.085; fd = 0.12; dc = -0.040  # 正面向外挑出 0.02
    for sx in (-1, 1):
        _add_box(bm, fw, H, fd, sx * (W / 2 - fw / 2), 0.0, dc, 0.012)
    for sy in (-1, 1):
        _add_box(bm, W - 2 * fw, fw, fd, 0.0, sy * (H / 2 - fw / 2), dc, 0.012)
    # 窗台披水石/木台板
    _add_box(bm, W + 0.12, 0.062, 0.075, 0.0, -(H / 2) - 0.031, -0.028, 0.014)
    _add_box(bm, W + 0.06, 0.034, 0.045, 0.0, (H / 2) + 0.017, -0.050, 0.010)


def _finish_window(name, col, mat, bm, origin, Hvec, Nvec):
    """把窗本地坐标 (u, z, 朝外深度) 映射到世界坐标并输出对象。"""
    cx, cy, cz = origin
    M = Matrix((
        (Hvec.x, 0.0, Nvec.x, cx),
        (Hvec.y, 0.0, Nvec.y, cy),
        (0.0, 1.0, 0.0, cz),
        (0.0, 0.0, 0.0, 1.0),
    ))
    bm.transform(M)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me); col.objects.link(ob)
    return ob


def _make_window(col, mat, name, center, Nvec, W, H, clear_inset=0.0, has_frame=False):
    """center 为立面外表面上的洞口中心；W,H 为外框外沿尺寸；clear_inset 为已有旧框每边占宽。"""
    Nvec = Vector((Nvec[0], Nvec[1], 0.0)).normalized()
    Hvec = Z.cross(Nvec)
    bm = bmesh.new()
    frame_border = 0.085
    if has_frame:
        _frame_top_floor(bm, W, H)
        leaf_W_zone = W - 2 * frame_border - 0.020
        leaf_H_zone = H - 2 * frame_border - 0.020
    else:
        leaf_W_zone = W - 2 * clear_inset - 0.008
        leaf_H_zone = H - 2 * clear_inset - 0.008
    gap = 0.014
    leaf_w = (leaf_W_zone - gap) / 2.0
    leaf_h = leaf_H_zone
    leaf_depth_mid = -0.023
    for sx in (-1, 1):
        cx_leaf = sx * (gap / 2.0 + leaf_w / 2.0)
        _build_leaf(bm, cx_leaf, leaf_w, leaf_h, leaf_depth_mid)
    # 窗纸背板：一整张薄板落在窗扇后，挡住墙体空腔，灰模中承接漫反射
    if has_frame:
        pw, ph = leaf_W_zone + 0.04, leaf_H_zone + 0.04
        pd = -0.052
    else:
        pw, ph = leaf_W_zone + 0.025, leaf_H_zone + 0.025
        pd = -0.064
    _add_box(bm, pw, ph, 0.016, 0.0, 0.0, pd, 0.003)
    # 中缝上下各一块小面叶/合页片，点到即止
    for sy in (-1, 1):
        _add_box(bm, 0.052, 0.036, 0.010, 0.0, sy * (leaf_h * 0.27), leaf_depth_mid + 0.030, 0.003)
    return _finish_window(name, col, mat, bm, center, Hvec, Nvec)



def _remove_wall_plugs():
    """jiuye 的 Walls 对象在每个窗洞里留了一块封死的实体方盒（面板），会挡住新窗扇与窗纸。
    这里把落在各窗洞包围盒内的封口面删掉，让洞口真正贯通，后面的窗扇和窗纸才能被看见。"""
    import bmesh as _bm
    walls = bpy.data.objects.get('楼阁_jiangnan_3_Walls')
    if not walls:
        return 0
    front_old_x = [(-7.87, -6.00), (-4.64, -2.64), (-1.00, 1.00), (2.64, 4.64), (6.00, 7.87)]
    top_x = [(-7.77, -6.10), (-4.54, -2.74), (-0.90, 0.90), (2.74, 4.54), (6.10, 7.77)]
    boxes = []
    # 前后立面旧框三层 + 顶层洞
    for x0, x1 in front_old_x:
        for z0, z1 in [(3.00, 4.40), (7.60, 9.00), (11.68, 13.08)]:
            boxes.append((x0 - 0.03, x1 + 0.03, 0.45, 0.75, z0 - 0.03, z1 + 0.08))
            boxes.append((x0 - 0.03, x1 + 0.03, 9.25, 9.55, z0 - 0.03, z1 + 0.08))
        boxes.append((x0 - 0.03, x1 + 0.03, 0.45, 0.75, 14.40, 15.56))
        boxes.append((x0 - 0.03, x1 + 0.03, 9.25, 9.55, 14.40, 15.56))
    # 左右山面三层旧框 + 顶层洞
    for y0, y1 in [(1.20, 2.94), (7.06, 8.80)]:
        for z0, z1 in [(3.00, 4.40), (7.60, 9.00), (11.68, 13.08)]:
            boxes.append((-8.66, -8.34, y0 - 0.03, y1 + 0.03, z0 - 0.03, z1 + 0.08))
            boxes.append((8.34, 8.66, y0 - 0.03, y1 + 0.03, z0 - 0.03, z1 + 0.08))
    for y0, y1 in [(1.30, 2.84), (7.16, 8.70)]:
        boxes.append((-8.66, -8.34, y0 - 0.04, y1 + 0.04, 14.40, 15.56))
        boxes.append((8.34, 8.66, y0 - 0.04, y1 + 0.04, 14.40, 15.56))
    me = walls.data
    bm = _bm.new(); bm.from_mesh(me)
    mw = walls.matrix_world
    kill = []
    for f in bm.faces:
        cs = [mw @ v.co for v in f.verts]
        cx = sum(v.x for v in cs) / len(cs); cy = sum(v.y for v in cs) / len(cs); cz = sum(v.z for v in cs) / len(cs)
        for x0, x1, y0, y1, z0, z1 in boxes:
            if x0 <= cx <= x1 and y0 <= cy <= y1 and z0 <= cz <= z1 and all(
                    x0 - 0.01 <= v.x <= x1 + 0.01 and y0 - 0.01 <= v.y <= y1 + 0.01 and z0 - 0.01 <= v.z <= z1 + 0.01 for v in cs):
                kill.append(f); break
    if kill:
        _bm.ops.delete(bm, geom=kill, context='FACES')
    bm.to_mesh(me); bm.free()
    print('WINDOW_PLUGS_REMOVED', len(kill))
    return len(kill)


def build_window_screens(col, clay):
    """按实测洞口给楼阁四面补窗：前立面二三层 10 扇 + 四层 5 扇；背面 20 扇；左右山面各 8 扇。"""
    import time; t0 = time.time()
    _remove_wall_plugs()
    # 前后立面 x 开间中心/宽度
    front_old_x = [(-7.87, -6.00), (-4.64, -2.64), (-1.00, 1.00), (2.64, 4.64), (6.00, 7.87)]
    front_old_z = [(3.00, 4.40), (7.60, 9.00), (11.68, 13.08)]
    top_x = [(-7.77, -6.10), (-4.54, -2.74), (-0.90, 0.90), (2.74, 4.54), (6.10, 7.77)]
    top_z = (14.43, 15.49)
    side_y = [(1.20, 2.94), (7.06, 8.80)]
    side_z_old = [(3.00, 4.40), (7.60, 9.00), (11.68, 13.08)]
    side_top_y = [(1.30, 2.84), (7.16, 8.70)]
    n = 0
    # 前立面已有框：二、三层（旧框每边占 0.10）
    for zi, (z0, z1) in enumerate(front_old_z):
        zc = (z0 + z1) / 2.0; H = z1 - z0
        for xi, (x0, x1) in enumerate(front_old_x):
            W = x1 - x0; xc = (x0 + x1) / 2.0
            _make_window(col, clay, f'Window_Front_Old_L{zi+1}_{xi}', (xc, 0.52, zc), (0, -1),
                         W, H, clear_inset=0.10, has_frame=False); n += 1
    # 前立面四层：墙洞无框，自补外框
    z0, z1 = top_z; zc = (z0 + z1) / 2.0; H = z1 - z0
    for xi, (x0, x1) in enumerate(top_x):
        W = x1 - x0; xc = (x0 + x1) / 2.0
        _make_window(col, clay, f'Window_Front_Top_{xi}', (xc, 0.52, zc), (0, -1),
                     W, H, has_frame=True); n += 1
    # 墙体在二三层窗上方还各留了一排 1.3m 高的敞口（原画面里最扎眼的五个黑方块），
    # 没有窗框、直接透到楼内。按同一开间补上带外框的横披式槛窗，把透空黑洞封成窗。
    extra_z = [(9.05, 10.35), (13.13, 14.43)]
    for zi, (z0, z1) in enumerate(extra_z):
        zc = (z0 + z1) / 2.0; H = z1 - z0
        for xi, (x0, x1) in enumerate(top_x):
            W = x1 - x0; xc = (x0 + x1) / 2.0
            _make_window(col, clay, f'Window_Front_Extra_{zi}_{xi}', (xc, 0.52, zc), (0, -1),
                         W, H, has_frame=True); n += 1
    # 背面：原有框三层 + 顶层
    back_old_z = [(3.00, 4.40), (7.60, 9.00), (11.68, 13.08)]
    for zi, (z0, z1) in enumerate(back_old_z):
        zc = (z0 + z1) / 2.0; H = z1 - z0
        for xi, (x0, x1) in enumerate(front_old_x):
            W = x1 - x0; xc = (x0 + x1) / 2.0
            _make_window(col, clay, f'Window_Back_Old_L{zi+1}_{xi}', (xc, 9.48, zc), (0, 1),
                         W, H, clear_inset=0.10, has_frame=False); n += 1
    zc = (top_z[0] + top_z[1]) / 2.0; H = top_z[1] - top_z[0]
    for xi, (x0, x1) in enumerate(top_x):
        W = x1 - x0; xc = (x0 + x1) / 2.0
        _make_window(col, clay, f'Window_Back_Top_{xi}', (xc, 9.48, zc), (0, 1),
                     W, H, has_frame=True); n += 1
    for zi, (z0, z1) in enumerate(extra_z):
        zc = (z0 + z1) / 2.0; H = z1 - z0
        for xi, (x0, x1) in enumerate(top_x):
            W = x1 - x0; xc = (x0 + x1) / 2.0
            _make_window(col, clay, f'Window_Back_Extra_{zi}_{xi}', (xc, 9.48, zc), (0, 1),
                         W, H, has_frame=True); n += 1
    # 左右山面：三层旧框 + 顶层墙洞
    for sgn, side in ((-1, 'L'), (1, 'R')):
        xface = sgn * 8.58; nvec = (sgn, 0)
        for zi, (z0, z1) in enumerate(side_z_old):
            zc = (z0 + z1) / 2.0; H = z1 - z0
            for yi, (y0, y1) in enumerate(side_y):
                W = y1 - y0; yc = (y0 + y1) / 2.0
                _make_window(col, clay, f'Window_Side{side}_Old_L{zi+1}_{yi}', (xface, yc, zc), nvec,
                             W, H, clear_inset=0.10, has_frame=False); n += 1
        zc = (top_z[0] + top_z[1]) / 2.0; H = top_z[1] - top_z[0]
        for yi, (y0, y1) in enumerate(side_top_y):
            W = y1 - y0; yc = (y0 + y1) / 2.0
            _make_window(col, clay, f'Window_Side{side}_Top_{yi}', (xface, yc, zc), nvec,
                         W, H, has_frame=True); n += 1
        for zi, (z0, z1) in enumerate(extra_z):
            zc = (z0 + z1) / 2.0; H = z1 - z0
            for yi, (y0, y1) in enumerate(side_top_y):
                W = y1 - y0; yc = (y0 + y1) / 2.0
                _make_window(col, clay, f'Window_Side{side}_Extra_{zi}_{yi}', (xface, yc, zc), nvec,
                             W, H, has_frame=True); n += 1
    print(f'WINDOW_SCREENS {n} windows t={time.time()-t0:.1f}s')