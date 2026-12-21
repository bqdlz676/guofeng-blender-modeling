# -*- coding: utf-8 -*-
# v62：全园 `*_Interior_TableChairs`（9 件复制件，原 728 顶点＝两只方盒椅＋平板桌）→ 南官帽椅一对 + 夹头榫云头牙长案 + 案上果盘/盖碗/胆瓶。
# 适用条件：MCP 实时 GUI 会话内执行；按局部 bbox（约 2.74×0.82×1.37）认领，椅/桌锚点取局部包围盒比例（0.125L / 0.5L），
#   默认背面为局部 +Y（原椅子靠背板在 y=0.68 一侧，全部复制件一致）；对象名、matrix_world、集合不变。
import bpy, bmesh, math
from mathutils import Vector

CLAY = bpy.data.materials.get('ClayGrey')
PI2 = math.pi * 2

def box(bm, x0, x1, y0, y1, z0, z1):
    if x1 < x0: x0, x1 = x1, x0
    if y1 < y0: y0, y1 = y1, y0
    if z1 < z0: z0, z1 = z1, z0
    vs = [bm.verts.new(p) for p in [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]]
    for f in [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]:
        bm.faces.new([vs[i] for i in f])

def lathe(bm, cx, cy, prof, zf, segs=20, ex=1.0, ey=1.0):
    rows = []
    for (r, z) in prof:
        if r < 1e-6: rows.append(('c', bm.verts.new((cx, cy, zf + z))))
        else: rows.append(('r', [bm.verts.new((cx + r*ex*math.cos(PI2*k/segs), cy + r*ey*math.sin(PI2*k/segs), zf + z)) for k in range(segs)]))
    for i in range(len(rows) - 1):
        a, b = rows[i], rows[i+1]
        if a[0] == 'r' and b[0] == 'r':
            for k in range(segs):
                k2 = (k + 1) % segs
                bm.faces.new([a[1][k], a[1][k2], b[1][k2], b[1][k]])
        elif a[0] == 'c' and b[0] == 'r':
            for k in range(segs):
                bm.faces.new([a[1], b[1][(k+1)%segs], b[1][k]])
        else:
            for k in range(segs):
                bm.faces.new([a[1][k], a[1][(k+1)%segs], b[1]])

def lathe_ring(bm, cx, cy, section, zf, segs=20):
    grid = [[bm.verts.new((cx + r*math.cos(PI2*k/segs), cy + r*math.sin(PI2*k/segs), zf + z)) for (r, z) in section] for k in range(segs)]
    ns = len(section)
    for k in range(segs):
        k2 = (k + 1) % segs
        for j in range(ns):
            bm.faces.new([grid[k][j], grid[k][(j+1)%ns], grid[k2][(j+1)%ns], grid[k2][j]])

def loft_rings(bm, rings):
    vs_prev = None
    for ring in rings:
        vs = [bm.verts.new(p) for p in ring]
        if vs_prev is None:
            bm.faces.new(vs[::-1])
        else:
            n = len(vs)
            for i in range(n):
                j = (i + 1) % n
                bm.faces.new([vs_prev[i], vs_prev[j], vs[j], vs[i]])
        vs_prev = vs
    bm.faces.new(vs_prev)

def prism_x(bm, prof, y0, y1):
    # 剖面 (x,z) 沿 y 挤出的板件
    A = [bm.verts.new((x, y0, z)) for x, z in prof]; B = [bm.verts.new((x, y1, z)) for x, z in prof]
    n = len(prof)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([A[i], A[j], B[j], B[i]])
    bm.faces.new(A[::-1]); bm.faces.new(B)

def prism_y(bm, prof, x0, x1):
    # 剖面 (y,z) 沿 x 挤出的板件
    A = [bm.verts.new((x0, y, z)) for y, z in prof]; B = [bm.verts.new((x1, y, z)) for y, z in prof]
    n = len(prof)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([A[i], A[j], B[j], B[i]])
    bm.faces.new(A[::-1]); bm.faces.new(B)

# ---------------- 南官帽椅（靠背在 +Y，面向 -Y） ----------------
def nan_guanmao_chair(bm, cx, cy, zf):
    sw = 0.27; sd = 0.23; zs = 0.42
    for sx in (-1, 1):
        X = cx + sx * 0.245
        # 前腿（出地面到座框）
        box(bm, X-0.020, X+0.020, cy-sd+0.018, cy-sd+0.058, zf+0.0, zf+zs+0.02)
        # 鹅脖（扶手前端立柱，略向后仰）
        box(bm, X-0.017, X+0.017, cy-sd+0.016, cy-sd+0.050, zf+zs+0.02, zf+0.645)
        # 角牙（鹅脖两侧小云牙）
        prism_y(bm, [(cy-sd+0.05, zf+zs), (cy-sd+0.05, zf+0.56), (cy-sd+0.12, zf+zs)], X-0.012, X+0.012)
        # 后腿连靠背柱
        box(bm, X-0.018, X+0.018, cy+sd-0.052, cy+sd-0.016, zf+0.0, zf+1.30)
        # 扶手（侧枨）
        box(bm, X-0.014, X+0.014, cy-sd+0.02, cy+sd-0.024, zf+0.622, zf+0.652)
        # 扶手后端角牙
        prism_y(bm, [(cy+sd-0.05, zf+0.622), (cy+sd-0.05, zf+0.55), (cy+sd-0.125, zf+0.622)], X-0.012, X+0.012)
        # 联帮棍（鹅脖与后柱之间小立柱）
        box(bm, X-0.012, X+0.012, cy-0.015, cy+0.012, zf+zs+0.035, zf+0.622)
        # 联帮棍底小墩
        box(bm, X-0.016, X+0.016, cy-0.02, cy+0.018, zf+zs+0.035, zf+0.482)
        # 侧管脚枨两道
        box(bm, X-0.013, X+0.013, cy-sd+0.05, cy+sd-0.042, zf+0.085, zf+0.107)
        box(bm, X-0.013, X+0.013, cy-sd+0.05, cy+sd-0.042, zf+0.145, zf+0.167)
    # 前踏脚枨（步步高：前低后高）
    box(bm, cx-0.245, cx+0.245, cy-sd+0.026, cy-sd+0.050, zf+0.085, zf+0.107)
    # 后枨
    box(bm, cx-0.245, cx+0.245, cy+sd-0.055, cy+sd-0.030, zf+0.205, zf+0.228)
    # 座框四边（攒边）
    box(bm, cx-sw, cx+sw, cy-sd, cy+sd, zf+zs, zf+zs+0.036)
    # 座心（软屉，略下陷）
    box(bm, cx-sw+0.045, cx+sw-0.045, cy-sd+0.045, cy+sd-0.045, zf+zs+0.022, zf+zs+0.040)
    # 束腰（内收）
    box(bm, cx-sw+0.010, cx+sw-0.010, cy-sd+0.010, cy+sd-0.010, zf+zs-0.048, zf+zs)
    # 前牙条（壸门曲线）
    n = 16; pts = [(cx-sw+0.01, zf+zs-0.048), (cx+sw-0.01, zf+zs-0.048)]
    for i in range(n + 1):
        s = 1.0 - i / n; t = (s - 0.5) * 2          # 底缘从右往左走，避免多边形自交（蝴蝶结）
        d = 0.028 + 0.042 * (1 - t*t) ** 0.8 - 0.018 * max(0.0, 1 - abs(t) / 0.22)
        pts.append((cx + (s - 0.5) * (2*sw - 0.02), zf + zs - 0.048 - d))
    prism_x(bm, pts, cy-sd+0.012, cy-sd+0.040)
    # 两侧牙条（带云牙）
    for sx in (-1, 1):
        X = cx + sx * (sw - 0.024)
        for yy in (cy-sd+0.06, cy+sd-0.075):
            s2 = 1 if yy < cy else -1
            prism_x(bm, [(X-0.014, zf+zs-0.048), (X-0.014, zf+zs-0.105), (X+0.014, zf+zs-0.105), (X+0.014, zf+zs-0.048)], yy, yy + s2*0.035)
    # 靠背板（S 弯板：y 向弓出，宽上窄下）
    yb = cy + sd - 0.060
    # dy 为向后的弓出量：顶段必须落在搭脑厚度带（+0.145..+0.208）内，否则靠背板会穿出搭脑
    secs = [(0.458, 0.000, 0.078, 0.010), (0.56, 0.004, 0.088, 0.011), (0.72, 0.010, 0.100, 0.012), (0.90, 0.018, 0.110, 0.012),
            (1.06, 0.026, 0.112, 0.013), (1.20, 0.032, 0.100, 0.013), (1.30, 0.036, 0.086, 0.014)]
    rings = []
    for (z, dy, hw, ht) in secs:
        yc = yb + dy
        rings.append([(cx - hw, yc - ht, zf + z), (cx + hw, yc - ht, zf + z), (cx + hw, yc + ht, zf + z), (cx - hw, yc + ht, zf + z)])
    loft_rings(bm, rings)
    # 搭脑（顶横梁，两端下弯包住后柱）
    box(bm, cx-0.300, cx+0.300, cy+sd-0.085, cy+sd-0.022, zf+1.275, zf+1.335)
    box(bm, cx-0.300, cx-0.262, cy+sd-0.075, cy+sd-0.012, zf+1.225, zf+1.295)
    box(bm, cx+0.262, cx+0.300, cy+sd-0.075, cy+sd-0.012, zf+1.225, zf+1.295)
    # 靠背板与搭脑交接处小云头
    for sx in (-1, 1):
        prism_y(bm, [(cy+sd-0.12, zf+1.275), (cy+sd-0.12, zf+1.19), (cy+sd-0.185, zf+1.275)], cx + sx*0.085 - 0.013, cx + sx*0.085 + 0.013)

# ---------------- 夹头榫云头牙长案 ----------------
def altar_table(bm, cx, cy, zf, L=1.18, D=0.78, H=0.81):
    hx = L / 2; hy = D / 2
    # 案面 + 冰盘沿
    box(bm, cx-hx, cx+hx, cy-hy, cy+hy, zf+H-0.055, zf+H)
    box(bm, cx-hx+0.022, cx+hx-0.022, cy-hy+0.018, cy+hy-0.018, zf+H-0.078, zf+H-0.055)
    # 牙条（前后通长）
    for sy in (-1, 1):
        y0 = cy + sy*(hy-0.085); y1 = y0 + sy*0.032
        box(bm, cx-hx+0.105, cx+hx-0.105, y0, y1, zf+H-0.175, zf+H-0.078)
        # 两端云头牙头（夹头榫）
        for sx in (-1, 1):
            xa = cx + sx*(hx - 0.105)
            # 牙头外轮廓：贴牙条下缘向腿内侧卷云下落
            prof = [(xa, zf+H-0.175), (xa + sx*(-0.215), zf+H-0.175), (xa + sx*(-0.195), zf+H-0.205), (xa + sx*(-0.150), zf+H-0.222),
                    (xa + sx*(-0.105), zf+H-0.268), (xa + sx*(-0.060), zf+H-0.280), (xa, zf+H-0.280)]
            prism_x(bm, prof, y0, y1)
    # 端头牙条（左右短牙板）
    for sx in (-1, 1):
        x0 = cx + sx*(hx-0.085); x1 = x0 + sx*0.032
        box(bm, x0, x1, cy-hy+0.075, cy+hy-0.075, zf+H-0.16, zf+H-0.078)
    # 四腿（夹头榫榫头穿过案面下的牙条）
    lx = hx - 0.145; ly = hy - 0.085
    for sx in (-1, 1):
        for sy in (-1, 1):
            X = cx + sx*lx; Y = cy + sy*ly
            box(bm, X-0.036, X+0.036, Y-0.036, Y+0.036, zf+0.030, zf+H-0.078)
            # 腿脚（略外撇的托泥薄垫）
            box(bm, X-0.046, X+0.046, Y-0.046, Y+0.046, zf+0.0, zf+0.035)
            # 腿与牙条交界的夹头小楔
            box(bm, X-0.040, X+0.040, Y-0.040, Y+0.040, zf+H-0.10, zf+H-0.078)
    # 前后枨（z 0.20）与左右双枨（z 0.20 / 0.58）
    for sy in (-1, 1):
        Y = cy + sy*ly
        box(bm, cx-lx+0.036, cx+lx-0.036, Y-0.016, Y+0.016, zf+0.195, zf+0.225)
    for sx in (-1, 1):
        X = cx + sx*lx
        box(bm, X-0.016, X+0.016, cy-ly+0.036, cy+ly-0.036, zf+0.195, zf+0.225)
        box(bm, X-0.018, X+0.018, cy-ly+0.036, cy+ly-0.036, zf+0.560, zf+0.592)
        # 侧面矮老（两枨之间）
        box(bm, X-0.014, X+0.014, cy-0.018, cy+0.018, zf+0.225, zf+0.592)
    # 案下前后枨间矮老 ×2
    for sx in (-1, 1):
        X = cx + sx*0.26
        box(bm, X-0.014, X+0.014, cy-ly-0.014, cy-ly+0.014, zf+0.225, zf+H-0.175)
        box(bm, X-0.014, X+0.014, cy+ly-0.014, cy+ly+0.014, zf+0.225, zf+H-0.175)
    # ---- 案上陈设 ----
    zt = H
    # 中央高足果盘（内盛佛手/香橼四枚）
    lathe(bm, cx, cy, [(0,zt),(0.060,zt),(0.072,zt+0.012),(0.040,zt+0.030),(0.030,zt+0.060),(0.036,zt+0.085),(0.115,zt+0.115),(0.135,zt+0.160),(0.128,zt+0.162),(0.104,zt+0.122),(0.030,zt+0.094),(0,zt+0.090)], zf, 22)
    for (ox, oy, rr) in [(0.0, 0.0, 0.050), (0.062, 0.025, 0.042), (-0.055, 0.030, 0.042), (-0.005, -0.052, 0.044)]:
        lathe(bm, cx+ox, cy+oy, [(0,zt+0.125),(rr*0.7,zt+0.132),(rr,zt+0.16),(rr*0.78,zt+0.205),(rr*0.3,zt+0.226),(0,zt+0.230)], zf, 12, 1.0, 1.12)
    # 左盖碗一对（茶盏 + 盖 + 托）
    for sx in (-1, 1):
        X = cx + sx*0.32; Y = cy - 0.02
        lathe(bm, X, Y, [(0,zt),(0.052,zt),(0.058,zt+0.008),(0.050,zt+0.012),(0.0,zt+0.012)], zf, 16)      # 茶托
        lathe(bm, X, Y, [(0,zt+0.012),(0.030,zt+0.012),(0.042,zt+0.030),(0.050,zt+0.062),(0.047,zt+0.064),(0.032,zt+0.036),(0,zt+0.030)], zf, 16)  # 盏
        lathe(bm, X, Y, [(0,zt+0.062),(0.050,zt+0.066),(0.040,zt+0.078),(0.020,zt+0.087),(0.012,zt+0.090),(0.012,zt+0.098),(0.018,zt+0.104),(0.010,zt+0.110),(0,zt+0.112)], zf, 16)  # 盖（底封口，避免开口壳法线乱翻）
    # 后侧小胆瓶插一枝（靠墙一侧）
    vx, vy = cx, cy + hy - 0.14
    lathe(bm, vx, vy, [(0,zt),(0.045,zt),(0.050,zt+0.008),(0.068,zt+0.050),(0.075,zt+0.105),(0.060,zt+0.160),(0.030,zt+0.200),(0.028,zt+0.235),(0.040,zt+0.252),(0.036,zt+0.258),(0.024,zt+0.252),(0.020,zt+0.235),(0,zt+0.235)], zf, 18)
    # 瓶口梅枝（三折细杆，带几粒花苞）
    def twig(x0, y0, z0, x1, y1, z1, w):
        dx, dy, dz = x1-x0, y1-y0, z1-z0
        ln = math.sqrt(dx*dx+dy*dy+dz*dz); px, py = -dy/(ln or 1), dx/(ln or 1)
        pts = []
        for (x, y, z, ww) in [(x0, y0, z0, w), (x1, y1, z1, w*0.55)]:
            pts.append([(x+px*ww, y+py*ww, z-ww), (x-px*ww, y-py*ww, z-ww), (x-px*ww, y-py*ww, z+ww), (x+px*ww, y+py*ww, z+ww)])
        vs = [bm.verts.new(p) for p in pts[0] + pts[1]]
        for f in [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]:
            bm.faces.new([vs[i] for i in f])
    z0 = zf + zt + 0.230   # v71 修正：梅枝 z 忘加落地标高 zf，首跑掉到 z1.03..1.46（厅内地下/楼下）
    twig(vx, vy, z0, vx-0.06, vy+0.02, z0+0.20, 0.007)
    twig(vx-0.06, vy+0.02, z0+0.20, vx-0.15, vy-0.02, z0+0.34, 0.006)
    twig(vx-0.06, vy+0.02, z0+0.20, vx+0.02, vy+0.02, z0+0.36, 0.005)
    twig(vx-0.15, vy-0.02, z0+0.34, vx-0.20, vy-0.05, z0+0.42, 0.004)
    for (bx, by, bz, rr) in [(-0.15,-0.02,0.35,0.016), (-0.20,-0.05,0.43,0.014), (0.02,0.02,0.375,0.015), (-0.105,0.0,0.29,0.014), (-0.245,-0.04,0.385,0.012)]:
        lathe(bm, vx+bx, vy+by, [(0,zt+bz-rr),(rr*0.72,zt+bz-rr*0.45),(rr,zt+bz),(rr*0.72,zt+bz+rr*0.45),(0,zt+bz+rr)], zf, 8)

# ---------------- 主流程 ----------------
def main():
    targets = []
    for o in list(bpy.context.scene.objects):
        if o.type != 'MESH' or o.name.endswith('_v62tmp') or o.get('wm_v62'): continue
        if 'TableChairs' not in o.name: continue
        xs = [v.co.x for v in o.data.vertices]; ys = [v.co.y for v in o.data.vertices]; zs = [v.co.z for v in o.data.vertices]
        lx, ly, lz = max(xs)-min(xs), max(ys)-min(ys), max(zs)-min(zs)
        if 2.65 < lx < 2.85 and 0.75 < ly < 0.90 and 1.30 < lz < 1.45:
            targets.append(o.name)
    print('V62_PLAN targets=%d %s' % (len(targets), sorted(targets)))
    for name in sorted(targets):
        o = bpy.data.objects[name]; me = o.data; mw = o.matrix_world.copy()
        xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]; zs = [v.co.z for v in me.vertices]
        xmin, xmax = min(xs), max(xs); ymin, ymax = min(ys), max(ys); zf = min(zs) + 0.01   # 原网格底面 z=1.69，厅堂地面 1.70
        L = xmax - xmin
        cy = (ymin + ymax) / 2
        cx1 = xmin + 0.125 * L; cx2 = xmax - 0.125 * L; cxt = (xmin + xmax) / 2
        bm = bmesh.new()
        nan_guanmao_chair(bm, cx1, cy, zf)
        nan_guanmao_chair(bm, cx2, cy, zf)
        altar_table(bm, cxt, cy, zf, 1.18, 0.78, 0.81)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        newme = bpy.data.meshes.new(me.name + '_v62')
        bm.to_mesh(newme); bm.free()
        if CLAY: newme.materials.append(CLAY)
        colls = list(o.users_collection)
        ob = bpy.data.objects.new(name + '_v62tmp', newme)
        for c in colls: c.objects.link(ob)
        ob.matrix_world = mw
        ob['wm_v62'] = 'chair_pair_altar_table'
        oldme = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if oldme.users == 0: bpy.data.meshes.remove(oldme)
        ob.name = name
        print('V62_OK %-30s verts=%d faces=%d' % (name, len(newme.vertices), len(newme.polygons)))
    bpy.ops.wm.save_mainfile()
    print('V62_SAVED')

main()