# -*- coding: utf-8 -*-
# v65：全园 39 盏室内挂灯（236v 粗六柱灯）原位升级为「六方宫灯」：挂环、宝珠、攒尖宝盖（六脊瓦垄 + 六翘角）、上下六角枋、
#   六角立柱、六面绢心开光（边梃/抹头/亮框/四角云牙/八瓣团花）、须弥底托、六角小流苏、中央珠结大流苏。
# 适用条件：名称含 Lantern 且顶点数==236 的挂灯（挂于梁下，zmax 为挂点，zmin 为原流苏底）；保持世界 bbox 中心 xy、顶底 z 不变，只换形体。
import bpy, bmesh, math
from mathutils import Vector

PI = math.pi
PI2 = PI * 2
def rad(d): return d * PI / 180.0

def hexpts(r, z, phase):
    return [(r * math.cos(phase + PI/3 * k), r * math.sin(phase + PI/3 * k), z) for k in range(6)]

def hexring(bm, rout, rin, z0, z1, phase):
    ob = [bm.verts.new(p) for p in hexpts(rout, z0, phase)]; ot = [bm.verts.new(p) for p in hexpts(rout, z1, phase)]
    ib = [bm.verts.new(p) for p in hexpts(rin, z0, phase)]; it = [bm.verts.new(p) for p in hexpts(rin, z1, phase)]
    for k in range(6):
        j = (k + 1) % 6
        bm.faces.new([ob[k], ob[j], ot[j], ot[k]])          # 外壁
        bm.faces.new([ot[k], ot[j], it[j], it[k]])          # 顶环
        bm.faces.new([ib[k], ib[j], ob[j], ob[k]])          # 底环
        bm.faces.new([it[k], it[j], ib[j], ib[k]])          # 内壁

def hexplate(bm, r, z0, z1, phase):
    b = [bm.verts.new(p) for p in hexpts(r, z0, phase)]; t = [bm.verts.new(p) for p in hexpts(r, z1, phase)]
    for k in range(6):
        j = (k + 1) % 6
        bm.faces.new([b[k], b[j], t[j], t[k]])
    bm.faces.new(b[::-1]); bm.faces.new(t)

def lathe_z(bm, cx, cy, zbase, prof, segs=10):
    rows = []
    for (r, dz) in prof:
        if r < 1e-6: rows.append(('c', bm.verts.new((cx, cy, zbase + dz))))
        else: rows.append(('r', [bm.verts.new((cx + r*math.cos(PI2*k/segs), cy + r*math.sin(PI2*k/segs), zbase + dz)) for k in range(segs)]))
    for i in range(len(rows) - 1):
        a, b = rows[i], rows[i+1]
        if a[0] == 'r' and b[0] == 'r':
            for k in range(segs):
                k2 = (k + 1) % segs
                bm.faces.new([a[1][k], a[1][k2], b[1][k2], b[1][k]])
        elif a[0] == 'c' and b[0] == 'r':
            for k in range(segs): bm.faces.new([a[1], b[1][(k+1)%segs], b[1][k]])
        else:
            for k in range(segs): bm.faces.new([a[1][k], a[1][(k+1)%segs], b[1]])

def torus_xz(bm, cy_center, cz, R, tube, nu=12, nv=5):
    rings = []
    for i in range(nu):
        a = PI2 * i / nu
        ca, sa = math.cos(a), math.sin(a)
        ring = []
        for j in range(nv):
            b = PI2 * j / nv
            rr = R + tube * math.cos(b)
            ring.append(bm.verts.new((rr * ca, cy_center + tube * math.sin(b), cz + rr * sa)))
        rings.append(ring)
    for i in range(nu):
        i2 = (i + 1) % nu
        for j in range(nv):
            j2 = (j + 1) % nv
            bm.faces.new([rings[i][j], rings[i][j2], rings[i2][j2], rings[i2][j]])

def fbox(bm, th, u0, u1, r0, r1, z0, z1):
    # 面坐标 (u 切向, r 沿法向半径, z) 的六面体
    cu, su = math.cos(th), math.sin(th)
    def P(u, r, z): return (r * cu - u * su, r * su + u * cu, z)
    vs = [bm.verts.new(P(u, r, z)) for (u, r, z) in [(u0, r0, z0), (u1, r0, z0), (u1, r1, z0), (u0, r1, z0), (u0, r0, z1), (u1, r0, z1), (u1, r1, z1), (u0, r1, z1)]]
    for f in [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]:
        bm.faces.new([vs[i] for i in f])

def fprism(bm, th, prof_uz, r0, r1):
    # (u,z) 轮廓沿 r 挤出（薄浮雕：团花、云牙）
    cu, su = math.cos(th), math.sin(th)
    def P(u, r, z): return (r * cu - u * su, r * su + u * cu, z)
    A = [bm.verts.new(P(u, r0, z)) for u, z in prof_uz]; B = [bm.verts.new(P(u, r1, z)) for u, z in prof_uz]
    n = len(prof_uz)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([A[i], A[j], B[j], B[i]])
    bm.faces.new(A[::-1]); bm.faces.new(B)

def prism_radial(bm, ak, prof_rz, t0, t1):
    # (径向 r, z) 轮廓沿切向挤出，t 为切向坐标（正方向 = ak+90°）
    ca, sa = math.cos(ak), math.sin(ak)
    def P(r, t, z): return (r * ca - t * sa, r * sa + t * ca, z)
    A = [bm.verts.new(P(r, t0, z)) for r, z in prof_rz]; B = [bm.verts.new(P(r, t1, z)) for r, z in prof_rz]
    n = len(prof_rz)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([A[i], A[j], B[j], B[i]])
    bm.faces.new(A[::-1]); bm.faces.new(B)

def build_gongdeng(bm, zf, H):
    # 以 zf 为底（0）、H 为总高，中心轴 (0,0)；H=1.34 为基准，整体按 s 缩放
    s = H / 1.34
    def Z(z): return zf + z * s
    R = 0.212 * s           # 角柱所在六角外接半径
    A = R * math.cos(PI / 6)  # 内切半径（面心距）
    ph = 0.0
    # ---- 挂环 + 宝珠 ----
    torus_xz(bm, 0.0, Z(1.297), 0.034 * s, 0.0085 * s, 12, 5)   # 环顶 ≈ ztop
    lathe_z(bm, 0, 0, Z(1.215), [(0, 0), (0.030*s, 0.006*s), (0.040*s, 0.022*s), (0.032*s, 0.042*s), (0.018*s, 0.052*s), (0.012*s, 0.058*s), (0, 0.060*s)], 10)
    # ---- 攒尖宝盖 ----
    ze = 1.036; za = 1.232
    Re = R + 0.072 * s
    apex = bm.verts.new((0, 0, Z(za)))
    midr = Re * 0.56; midz = 1.128
    mid = [bm.verts.new(p) for p in hexpts(midr, Z(midz), ph)]
    eave = [bm.verts.new(p) for p in hexpts(Re, Z(ze), ph)]
    for k in range(6):
        j = (k + 1) % 6
        bm.faces.new([apex, mid[k], mid[j]])
        bm.faces.new([mid[k], eave[k], eave[j], mid[j]])
    # 檐口下缘 + 封底
    rim_in = R - 0.004 * s
    eave_b = [bm.verts.new(p) for p in hexpts(Re, Z(ze - 0.022), ph)]
    for k in range(6):
        j = (k + 1) % 6
        bm.faces.new([eave[k], eave_b[k], eave_b[j], eave[j]])
    hexplate(bm, rim_in * 1.0, Z(ze - 0.024), Z(ze - 0.020), ph)   # 檐下封板
    hexring(bm, Re + 0.006, R - 0.006, Z(ze - 0.036), Z(ze - 0.020), ph)  # 檐口线脚
    # 瓦垄（六条戗脊）
    for k in range(6):
        ak = ph + PI / 3 * k
        ca, sa = math.cos(ak), math.sin(ak)
        px0, pz0 = 0.012 * s, Z(za - 0.004)
        px1, pz1 = Re - 0.004 * s, Z(ze + 0.002)
        dx, dz = px1 - px0, pz1 - pz0
        L = math.hypot(dx, dz)
        nx, nz = -dz / L, dx / L            # 轮廓法向（向外上）
        if nz < 0: nx, nz = -nx, -nz
        hw = 0.010 * s; hh = 0.015 * s
        prof = [(px0 - nx*hw, pz0 - nz*hw), (px1 - nx*hw, pz1 - nz*hw), (px1 + nx*hh, pz1 + nz*hh), (px0 + nx*hh, pz0 + nz*hh)]
        prism_radial(bm, ak, prof, -0.007 * s, 0.007 * s)
        # 翘角（卷尾）
        horn = [(Re - 0.050*s, ze - 0.024), (Re - 0.015*s, ze - 0.030), (Re + 0.018*s, ze - 0.012), (Re + 0.046*s, ze + 0.024),
                (Re + 0.056*s, ze + 0.066), (Re + 0.043*s, ze + 0.090), (Re + 0.028*s, ze + 0.078), (Re + 0.036*s, ze + 0.050),
                (Re + 0.024*s, ze + 0.022), (Re - 0.018*s, ze - 0.006)]
        prism_radial(bm, ak, [(r, Z(z)) for r, z in horn], -0.011 * s, 0.011 * s)
    # ---- 上枋（六角环） ----
    hexring(bm, R + 0.016*s, R - 0.014*s, Z(0.956), Z(1.014), ph)
    hexring(bm, R + 0.020*s, R - 0.014*s, Z(0.944), Z(0.956), ph)   # 上枋下线脚
    # 上枋下六角挂牙如意云头
    for k in range(6):
        ak = ph + PI / 3 * k
        prof = [(R + 0.020*s, 0.944), (R - 0.020*s, 0.944), (R - 0.018*s, 0.922), (R + 0.002*s, 0.908), (R + 0.016*s, 0.916), (R + 0.024*s, 0.906), (R + 0.034*s, 0.926)]
        prism_radial(bm, ak, [(r, Z(z)) for r, z in prof], -0.016*s, 0.016*s)
    # ---- 六角立柱 ----
    for k in range(6):
        ak = ph + PI / 3 * k
        ca, sa = math.cos(ak), math.sin(ak)
        hw = 0.013 * s
        prism_radial(bm, ak, [(R - hw, Z(0.532)), (R + hw, Z(0.532)), (R + hw, Z(0.956)), (R - hw, Z(0.956))], -hw, hw)   # 注意：z 必须过 Z() 抬到地面标高，v65 首跑漏写导致立柱掉到 z0.53
    # ---- 六面绢心开光 ----
    for k in range(6):
        th = ph + PI / 3 * (k + 0.5)
        # 绢心（内凹薄板）
        fbox(bm, th, -0.099*s, 0.099*s, A - 0.012*s, A - 0.004*s, Z(0.542), Z(0.946))
        # 边梃
        fbox(bm, th, -0.100*s, -0.078*s, A - 0.016*s, A + 0.011*s, Z(0.540), Z(0.948))
        fbox(bm, th, 0.078*s, 0.100*s, A - 0.016*s, A + 0.011*s, Z(0.540), Z(0.948))
        # 抹头（上/下）
        fbox(bm, th, -0.100*s, 0.100*s, A - 0.016*s, A + 0.011*s, Z(0.906), Z(0.948))
        fbox(bm, th, -0.100*s, 0.100*s, A - 0.016*s, A + 0.011*s, Z(0.540), Z(0.582))
        # 亮框（内开光线脚，凸出绢面）
        fbox(bm, th, -0.072*s, -0.060*s, A - 0.012*s, A + 0.004*s, Z(0.602), Z(0.886))
        fbox(bm, th, 0.060*s, 0.072*s, A - 0.012*s, A + 0.004*s, Z(0.602), Z(0.886))
        fbox(bm, th, -0.072*s, 0.072*s, A - 0.012*s, A + 0.004*s, Z(0.874), Z(0.886))
        fbox(bm, th, -0.072*s, 0.072*s, A - 0.012*s, A + 0.004*s, Z(0.602), Z(0.614))
        # 四角云牙（亮框内四角小三角）
        for su in (-1, 1):
            for (zc, sz) in [(0.614, 1), (0.874, -1)]:
                prof = [(su*0.060*s, zc), (su*0.022*s, zc), (su*0.060*s, zc + sz*0.030*s)]
                fprism(bm, th, [(u, Z(z)) for u, z in prof], A - 0.011*s, A + 0.001*s)
        # 八瓣团花（中央）
        zc = 0.744 * s
        for i in range(8):
            a = PI2 * i / 8
            du, dz = math.cos(a), math.sin(a)
            pu, pz = math.sin(a), -math.cos(a)
            r0, r1 = 0.020 * s, 0.052 * s
            w = 0.011 * s
            prof = [(r0*du + w*pu, zc + r0*dz + w*pz), (r1*du, zc + r1*dz), (r0*du - w*pu, zc + r0*dz - w*pz), (0.012*s*du, zc + 0.012*s*dz)]
            fprism(bm, th, [(u, Z(z)) for u, z in prof], A - 0.011*s, A + 0.002*s)
        lathe_z(bm, 0, 0, 0, [], 3) if False else None
        # 花心（菱形凸起）
        c0 = 0.016 * s
        fprism(bm, th, [(c0, Z(zc)), (0, Z(zc + c0)), (-c0, Z(zc)), (0, Z(zc - c0))], A - 0.011*s, A + 0.006*s)
    # ---- 下枋 + 底托（须弥座） ----
    hexring(bm, R + 0.020*s, R - 0.014*s, Z(0.470), Z(0.532), ph)
    hexring(bm, R + 0.014*s, R - 0.010*s, Z(0.458), Z(0.470), ph)
    hexring(bm, R - 0.006*s, R - 0.030*s, Z(0.420), Z(0.458), ph)   # 束腰
    hexplate(bm, R + 0.030*s, Z(0.392), Z(0.420), ph)               # 底盘
    hexplate(bm, R + 0.014*s, Z(0.378), Z(0.392), ph)               # 底沿线脚
    # ---- 六角小流苏（挂于底托六角） ----
    for k in range(6):
        ak = ph + PI / 3 * k
        tx, ty = (R - 0.004*s) * math.cos(ak), (R - 0.004*s) * math.sin(ak)
        lathe_z(bm, tx, ty, Z(0.346), [(0, 0), (0.014*s, 0.004*s), (0.019*s, 0.017*s), (0.015*s, 0.029*s), (0.006*s, 0.035*s), (0, 0.038*s)], 8)
        lathe_z(bm, tx, ty, Z(0.248), [(0, 0), (0.024*s, 0.002*s), (0.021*s, 0.020*s), (0.015*s, 0.060*s), (0.011*s, 0.088*s), (0, 0.096*s)], 8)
    # ---- 中央珠结大流苏 ----
    lathe_z(bm, 0, 0, Z(0.350), [(0, 0), (0.022*s, 0.004*s), (0.030*s, 0.018*s), (0.026*s, 0.034*s), (0.014*s, 0.043*s), (0, 0.046*s)], 12)   # 挂珠
    lathe_z(bm, 0, 0, Z(0.314), [(0, 0), (0.016*s, 0.002*s), (0.028*s, 0.012*s), (0.035*s, 0.026*s), (0.038*s, 0.036*s), (0.032*s, 0.048*s), (0, 0.050*s)], 12)  # 穗帽
    lathe_z(bm, 0, 0, Z(0.100), [(0, 0), (0.018*s, 0.004*s), (0.028*s, 0.020*s), (0.033*s, 0.060*s), (0.039*s, 0.130*s), (0.046*s, 0.200*s), (0.041*s, 0.213*s), (0.022*s, 0.214*s), (0, 0.213*s)], 14)  # 流苏身
    lathe_z(bm, 0, 0, Z(0.190), [(0, 0), (0.036*s, 0.004*s), (0.043*s, 0.014*s), (0.043*s, 0.026*s), (0.036*s, 0.036*s), (0, 0.040*s)], 14)  # 束带
    lathe_z(bm, 0, 0, Z(0.046), [(0, 0), (0.018*s, 0.006*s), (0.025*s, 0.020*s), (0.018*s, 0.038*s), (0.008*s, 0.050*s), (0.005*s, 0.056*s), (0, 0.056*s)], 12)  # 坠珠
    lathe_z(bm, 0, 0, Z(0.012), [(0, 0), (0.020*s, 0.002*s), (0.013*s, 0.012*s), (0.004*s, 0.034*s), (0, 0.034*s)], 10)   # 穗尖

def main():
    targets = []
    for o in bpy.data.objects:
        if o.type == 'MESH' and 'Lantern' in o.name and len(o.data.vertices) == 236:
            targets.append(o)
    print('V65_TARGETS', len(targets))
    done = 0; skipped = 0
    for o in targets:
        if o.get('wm_v65'):
            skipped += 1; continue
        me = o.data; mw = o.matrix_world; mwi = mw.inverted()
        ws = [mw @ v.co for v in me.vertices]
        xmin = min(p.x for p in ws); xmax = max(p.x for p in ws)
        ymin = min(p.y for p in ws); ymax = max(p.y for p in ws)
        zmin = min(p.z for p in ws); zmax = max(p.z for p in ws)
        H = zmax - zmin
        cx = (xmin + xmax) / 2; cy = (ymin + ymax) / 2
        c_local = mwi @ Vector((cx, cy, zmin))
        bm = bmesh.new()
        build_gongdeng(bm, c_local.z, H)
        # 灯体建在局部原点，必须平移到原灯局部中心 (c_local.x, c_local.y)，否则会跑到对象原点
        for v in bm.verts:
            v.co.x += c_local.x; v.co.y += c_local.y
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        # 清空旧 mesh 并写入（不新建 datablock，内存最省）
        bm.to_mesh(me); bm.free()
        me.update()
        o['wm_v65'] = 'liufang_gongdeng'
        done += 1
    s = [o.name for o in targets if not o.get('wm_v65')]
    print('V65_DONE', done, 'skipped', skipped, 'fail', len(s))
    if done:
        bpy.ops.wm.save_mainfile(); print('V65_SAVED')

main()