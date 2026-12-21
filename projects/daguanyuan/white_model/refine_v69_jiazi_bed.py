# -*- coding: utf-8 -*-
# v69：蘅芜苑 `HW_Interior_PlainBed`（980v 方板架子床）整件 → 精雕架子床：
#   须弥座床台（托泥、束腰矮老、冰盘沿大边、三壸门牙板、四马蹄角足）、踏脚凳、四柱顶架（上下四边横枨）、三面挂檐垂云牙子（前 8 齿/侧后 6 齿）、
#   三面围子（后 4 间、左右各 3 间，每间：边梃抹头 + 三根竖棂 + 三根横棂 + 套方菱形棂格）、床褥、叠被两床、引枕（带端钮）、方枕。
# 适用条件：对象整体替换；以原世界 bbox 中心 xy、zmin/zmax 锚定（原 2.24×2.03×2.37，新宽 2.18、总深 2.02、总高 2.37）。
import bpy, bmesh, math
from mathutils import Vector
PI = math.pi; PI2 = PI * 2

def box(bm, x0, x1, y0, y1, z0, z1):
    if x1 < x0: x0, x1 = x1, x0
    if y1 < y0: y0, y1 = y1, y0
    if z1 < z0: z0, z1 = z1, z0
    vs = [bm.verts.new(p) for p in [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]]
    for f in [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]:
        bm.faces.new([vs[i] for i in f])

def prism_xz(bm, prof, y0, y1):
    A = [bm.verts.new((x, y0, z)) for x, z in prof]; B = [bm.verts.new((x, y1, z)) for x, z in prof]
    n = len(prof)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([A[i], A[j], B[j], B[i]])
    bm.faces.new(A[::-1]); bm.faces.new(B)

def prism_yz(bm, prof, x0, x1):
    A = [bm.verts.new((x0, y, z)) for y, z in prof]; B = [bm.verts.new((x1, y, z)) for y, z in prof]
    n = len(prof)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([A[i], A[j], B[j], B[i]])
    bm.faces.new(A[::-1]); bm.faces.new(B)

def cushion(bm, x0, x1, y0, y1, z0, z1, ch=0.04):
    # 软垫：上下两圈倒角（底/顶内收 ch），中段外鼓
    def ring(inset, z):
        return [(x0+inset, y0+inset, z), (x1-inset, y0+inset, z), (x1-inset, y1-inset, z), (x0+inset, y1-inset, z)]
    rings = [ring(ch, z0), ring(0.0, z0+ch), ring(0.0, z1-ch), ring(ch, z1)]
    vr = [[bm.verts.new(p) for p in r] for r in rings]
    for k in range(3):
        for i in range(4):
            j = (i + 1) % 4
            bm.faces.new([vr[k][i], vr[k][j], vr[k+1][j], vr[k+1][i]])
    bm.faces.new(vr[0][::-1]); bm.faces.new(vr[3])

def cyl_x(bm, x0, x1, cy, cz, r, segs=12, knobs=0.0):
    # 轴线沿 X 的圆柱（引枕），可带两端圆钮
    ring0 = [bm.verts.new((x0, cy + r*math.cos(PI2*k/segs), cz + r*math.sin(PI2*k/segs))) for k in range(segs)]
    ring1 = [bm.verts.new((x1, cy + r*math.cos(PI2*k/segs), cz + r*math.sin(PI2*k/segs))) for k in range(segs)]
    for k in range(segs):
        k2 = (k + 1) % segs
        bm.faces.new([ring0[k], ring0[k2], ring1[k2], ring1[k]])
    # 端面 + 圆钮
    if knobs > 0:
        for (xe, sgn, ring) in [(x0, -1, ring0), (x1, 1, ring1)]:
            rn = [bm.verts.new((xe + sgn*knobs*0.5, cy + r*0.42*math.cos(PI2*k/segs), cz + r*0.42*math.sin(PI2*k/segs))) for k in range(segs)]
            tip = bm.verts.new((xe + sgn*knobs, cy, cz))
            for k in range(segs):
                k2 = (k + 1) % segs
                if sgn > 0: bm.faces.new([ring[k], ring[k2], rn[k2], rn[k]])
                else: bm.faces.new([ring[k2], ring[k], rn[k], rn[k2]])
                bm.faces.new([rn[k], rn[k2], tip])
        # 端面用钮封住
    else:
        bm.faces.new(ring0[::-1]); bm.faces.new(ring1)

def bar(bm, plane, p0, p1, w, fixed, thick):
    # 棂条：平面 'xz'（a=x）或 'yz'（a=y）内从 p0=(a,z) 到 p1=(a,z)，宽 w（面内法向），厚 thick（沿 fixed 轴）
    da, dz = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(da, dz)
    if L < 1e-9: return
    na, nz = -dz / L * w / 2, da / L * w / 2
    corners = [(p0[0] + na, p0[1] + nz), (p0[0] - na, p0[1] - nz), (p1[0] - na, p1[1] - nz), (p1[0] + na, p1[1] + nz)]
    if plane == 'xz':
        A = [bm.verts.new((a, fixed - thick/2, z)) for a, z in corners]; B = [bm.verts.new((a, fixed + thick/2, z)) for a, z in corners]
    else:
        A = [bm.verts.new((fixed - thick/2, a, z)) for a, z in corners]; B = [bm.verts.new((fixed + thick/2, a, z)) for a, z in corners]
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new([A[i], A[j], B[j], B[i]])
    bm.faces.new(A[::-1]); bm.faces.new(B)

def lattice_panel(bm, plane, a0, a1, z0, z1, fixed, nb):
    # 围子一面：底部 横枨/顶部横枨 + 间柱 + 每间三竖三横 + 套方菱形
    th = 0.034; rb = 0.068; rt = 0.078
    def bx(pa, pb, za, zb, thick=th):
        if plane == 'xz': box(bm, pa, pb, fixed - thick/2, fixed + thick/2, za, zb)
        else: box(bm, fixed - thick/2, fixed + thick/2, pa, pb, za, zb)
    bx(a0, a1, z0, z0 + rb); bx(a0, a1, z1 - rt, z1)
    bay = (a1 - a0) / nb
    for i in range(nb + 1):
        ac = a0 + i * bay
        sw = 0.046
        lo = max(a0, ac - sw/2); hi = min(a1, ac + sw/2)
        bx(lo, hi, z0 + rb, z1 - rt)
        if i == nb: break
        c = a0 + (i + 0.5) * bay; bw = bay / 2 - sw / 2
        zl = z0 + rb; zh = z1 - rt; Hm = zh - zl
        # 三竖
        for ox in (-bw * 0.58, 0.0, bw * 0.58):
            bx(c + ox - 0.012, c + ox + 0.012, zl, zh, 0.028)
        # 三横
        for fz in (0.27, 0.5, 0.73):
            zz = zl + Hm * fz
            bx(c - bw, c + bw, zz - 0.012, zz + 0.012, 0.028)
        # 套方菱形
        cz = zl + Hm * 0.5; d = bw * 0.52
        pts = [(c - d, cz), (c, cz + d), (c + d, cz), (c, cz - d)]
        for k in range(4):
            bar(bm, plane, pts[k], pts[(k + 1) % 4], 0.024, fixed, 0.024)

def build_bed(bm):
    half = 1.09            # 床沿半宽（含线脚外挑）
    yF = -0.65; yB = 1.01  # 床身前后
    # ---- 托泥（底框） ----
    box(bm, -half + 0.02, half - 0.02, yF, yF + 0.10, 0.0, 0.10)
    box(bm, -half + 0.02, half - 0.02, yB - 0.10, yB, 0.0, 0.10)
    box(bm, -half + 0.02, -half + 0.12, yF, yB, 0.0, 0.10)
    box(bm, half - 0.12, half - 0.02, yF, yB, 0.0, 0.10)
    # ---- 束腰 + 矮老 ----
    box(bm, -half + 0.085, half - 0.085, yF + 0.085, yB - 0.085, 0.10, 0.27)
    for i in range(9):
        xc = -half + 0.25 + i * (2 * half - 0.50) / 8
        box(bm, xc - 0.028, xc + 0.028, yF + 0.070, yF + 0.095, 0.10, 0.27)   # 前矮老
        box(bm, xc - 0.028, xc + 0.028, yB - 0.095, yB - 0.070, 0.10, 0.27)   # 后矮老
    for i in range(7):
        yc = yF + 0.28 + i * (yB - yF - 0.56) / 6
        box(bm, -half + 0.070, -half + 0.095, yc - 0.028, yc + 0.028, 0.10, 0.27)
        box(bm, half - 0.095, half - 0.070, yc - 0.028, yc + 0.028, 0.10, 0.27)
    # ---- 大边 + 冰盘沿 ----
    box(bm, -half + 0.01, half - 0.01, yF + 0.01, yB - 0.01, 0.27, 0.385)
    box(bm, -half, half, yF, yB, 0.385, 0.425)
    box(bm, -half - 0.012, half + 0.012, yF - 0.012, yB + 0.012, 0.398, 0.425)   # 线脚外挑
    box(bm, -half + 0.03, half - 0.03, yF + 0.03, yB - 0.03, 0.425, 0.47)        # 床屉面
    # ---- 四角马蹄足 ----
    for sx in (-1, 1):
        for (yc, hw) in [(yF + 0.075, 0.070), (yB - 0.075, 0.070)]:
            xc = sx * (half - 0.10)
            box(bm, xc - hw - 0.012, xc + hw + 0.012, yc - hw - 0.012, yc + hw + 0.012, 0.0, 0.045)  # 马蹄外撇
            box(bm, xc - hw, xc + hw, yc - hw, yc + hw, 0.045, 0.27)
    # ---- 前壸门牙板（三壸门） ----
    prof = [(-0.86, 0.27)]
    for i in range(37):
        x = -0.86 + i * (1.72 / 36)
        t = ((x + 0.86) / (1.72 / 3)) % 1.0
        z = 0.085 + 0.145 * (math.sin(PI * t) ** 0.75)
        prof.append((x, z))
    prof.append((0.86, 0.27))
    prism_xz(bm, prof, yF + 0.012, yF + 0.062)
    # 左右侧牙板（两壸门）
    for sx in (-1, 1):
        ya, yb = -0.50, 0.88
        prof = [(ya, 0.27)]
        for i in range(33):
            y = ya + i * (yb - ya) / 32
            t = ((y - ya) / ((yb - ya) / 2)) % 1.0
            prof.append((y, 0.09 + 0.14 * (math.sin(PI * t) ** 0.75)))
        prof.append((yb, 0.27))
        if sx < 0: prism_yz(bm, prof, -half + 0.012, -half + 0.062)
        else: prism_yz(bm, prof, half - 0.062, half - 0.012)
    # 后牙板（直素板带线）
    box(bm, -0.86, 0.86, yB - 0.062, yB - 0.012, 0.16, 0.27)
    # ---- 踏脚凳 ----
    sx0, sx1 = -0.54, 0.54
    box(bm, sx0, sx1, -1.005, yF + 0.0, 0.165, 0.215)
    box(bm, sx0 - 0.015, sx1 + 0.015, -1.015, yF, 0.185, 0.205)
    for sx in (-1, 1):
        for yy in (-0.955, -0.695):
            box(bm, sx*0.46 - 0.032, sx*0.46 + 0.032, yy - 0.032, yy + 0.032, 0.0, 0.165)
    prism_xz(bm, [(sx0 + 0.05, 0.165), (sx1 - 0.05, 0.165), (sx1 - 0.15, 0.115), (sx0 + 0.15, 0.115)], -0.995, -0.965)  # 前牙条
    # ---- 四柱 ----
    post_x = 1.025; post_yf = -0.605; post_yb = 0.965
    for sx in (-1, 1):
        for yc in (post_yf, post_yb):
            box(bm, sx*post_x - 0.035, sx*post_x + 0.035, yc - 0.035, yc + 0.035, 0.44, 2.37)
            box(bm, sx*post_x - 0.052, sx*post_x + 0.052, yc - 0.052, yc + 0.052, 0.46, 0.50)   # 柱础线脚
    # ---- 顶架：上下四边横枨 ----
    for (z0, z1, ex, ey) in [(2.14, 2.215, 0.050, 0.036), (2.295, 2.37, 0.085, 0.045)]:
        box(bm, -post_x - ex, post_x + ex, post_yf - ey, post_yf + ey, z0, z1)
        box(bm, -post_x - ex, post_x + ex, post_yb - ey, post_yb + ey, z0, z1)
        box(bm, -post_x - ey, -post_x + ey, post_yf, post_yb, z0, z1)
        box(bm, post_x - ey, post_x + ey, post_yf, post_yb, z0, z1)
    # ---- 挂檐垂云牙子（前/后/左右） ----
    def valance_a(a0, a1, nt, ztop, zbase_tip):
        pts = []
        pitch = (a1 - a0) / nt
        for i in range(nt):
            x0 = a0 + i * pitch
            pts += [(x0, ztop - 0.005), (x0 + pitch*0.14, zbase_tip + 0.055), (x0 + pitch*0.30, zbase_tip + 0.022), (x0 + pitch*0.50, zbase_tip),
                    (x0 + pitch*0.70, zbase_tip + 0.022), (x0 + pitch*0.86, zbase_tip + 0.055), (x0 + pitch, ztop - 0.005)]
        return [(a0, ztop)] + pts[0:] + [(a1, ztop)]
    vf = valance_a(-1.03, 1.03, 8, 2.142, 2.028)
    prism_xz(bm, vf, post_yf - 0.045, post_yf - 0.012)
    vb = valance_a(-1.03, 1.03, 8, 2.142, 2.028)
    prism_xz(bm, vb, post_yb + 0.012, post_yb + 0.045)
    for sx in (-1, 1):
        vs = valance_a(post_yf, post_yb, 6, 2.142, 2.028)
        if sx < 0: prism_yz(bm, vs, -post_x - 0.045, -post_x - 0.012)
        else: prism_yz(bm, vs, post_x + 0.012, post_x + 0.045)
    # ---- 三面围子 ----
    lattice_panel(bm, 'xz', -0.99, 0.99, 0.47, 1.66, post_yb, 4)
    lattice_panel(bm, 'yz', post_yf + 0.035, post_yb - 0.035, 0.47, 1.66, -post_x, 3)
    lattice_panel(bm, 'yz', post_yf + 0.035, post_yb - 0.035, 0.47, 1.66, post_x, 3)
    # ---- 床上陈设 ----
    cushion(bm, -0.96, 0.96, -0.56, 0.92, 0.47, 0.575, 0.045)     # 床褥
    cushion(bm, 0.14, 0.88, 0.30, 0.88, 0.575, 0.705, 0.040)      # 叠被下床
    cushion(bm, 0.17, 0.85, 0.33, 0.86, 0.705, 0.825, 0.036)      # 叠被上床
    # 被头翻卷（沿 X 半圆柱感：用细长软垫条压在叠被前沿）
    cushion(bm, 0.12, 0.90, 0.24, 0.34, 0.575, 0.74, 0.035)
    cyl_x(bm, -0.76, 0.06, 0.80, 0.575 + 0.085, 0.085, 14, 0.055) # 引枕
    cushion(bm, -0.60, -0.16, 0.44, 0.68, 0.575, 0.695, 0.040)    # 方枕

def main():
    o = bpy.data.objects.get('HW_Interior_PlainBed')
    if o is None or o.get('wm_v69'):
        print('V69_SKIP'); return
    me = o.data; mw = o.matrix_world; mwi = mw.inverted()
    ws = [mw @ v.co for v in me.vertices]
    cx = (min(p.x for p in ws) + max(p.x for p in ws)) / 2
    cy = (min(p.y for p in ws) + max(p.y for p in ws)) / 2
    zmin = min(p.z for p in ws); zmax = max(p.z for p in ws)
    bm = bmesh.new()
    build_bed(bm)
    for v in bm.verts:
        v.co = mwi @ Vector((cx + v.co.x, cy + v.co.y, zmin + v.co.z))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free(); me.update()
    o['wm_v69'] = 'jiazi_chuang'
    ws2 = [mw @ v.co for v in me.vertices]
    print('V69_OK v=%d polys=%d world x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f (orig %.2f..%.2f, %.2f..%.2f, %.2f..%.2f)' % (
        len(ws2), len(me.polygons), min(p.x for p in ws2), max(p.x for p in ws2), min(p.y for p in ws2), max(p.y for p in ws2), min(p.z for p in ws2), max(p.z for p in ws2),
        min(p.x for p in ws), max(p.x for p in ws), min(p.y for p in ws), max(p.y for p in ws), zmin, zmax))
    bpy.ops.wm.save_mainfile(); print('V69_SAVED')

main()