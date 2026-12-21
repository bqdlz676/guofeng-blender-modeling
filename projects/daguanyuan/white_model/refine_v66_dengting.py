# -*- coding: utf-8 -*-
# v66：四面平台上的 4 盏立灯（*DeckLantern，142v 粗八角柱）原位升级为「庭院立式宫灯（灯亭）」：
#   八角须弥座 + 仰莲座 + 宝瓶灯柱 + 八角灯室（立柱、八面开光绢心团花、上下枋盘）+ 八角攒尖宝盖（八戗脊、八翘角、小风铃）+ 葫芦宝顶。
# 适用条件：名称含 DeckLantern 且 142v（DC_DeckLantern、ZL_DeckLantern_0..2）；世界 z 底≈0.95 落在台面上，总高≈2.0 保持原高。
import bpy, bmesh, math
from mathutils import Vector
PI = math.pi; PI2 = PI * 2

def ngonring(bm, n, rout, rin, z0, z1, phase):
    def pts(r, z): return [(r * math.cos(phase + PI2/n * k), r * math.sin(phase + PI2/n * k), z) for k in range(n)]
    ob = [bm.verts.new(p) for p in pts(rout, z0)]; ot = [bm.verts.new(p) for p in pts(rout, z1)]
    ib = [bm.verts.new(p) for p in pts(rin, z0)]; it = [bm.verts.new(p) for p in pts(rin, z1)]
    for k in range(n):
        j = (k + 1) % n
        bm.faces.new([ob[k], ob[j], ot[j], ot[k]]); bm.faces.new([ot[k], ot[j], it[j], it[k]])
        bm.faces.new([ib[k], ib[j], ob[j], ob[k]]); bm.faces.new([it[k], it[j], ib[j], ib[k]])

def ngonplate(bm, n, r, z0, z1, phase):
    def pts(r, z): return [(r * math.cos(phase + PI2/n * k), r * math.sin(phase + PI2/n * k), z) for k in range(n)]
    b = [bm.verts.new(p) for p in pts(r, z0)]; t = [bm.verts.new(p) for p in pts(r, z1)]
    for k in range(n):
        j = (k + 1) % n
        bm.faces.new([b[k], b[j], t[j], t[k]])
    bm.faces.new(b[::-1]); bm.faces.new(t)

def lathe_z(bm, cx, cy, zbase, prof, segs=12):
    rows = []
    for (r, dz) in prof:
        if r < 1e-6: rows.append(('c', bm.verts.new((cx, cy, zbase + dz))))
        else: rows.append(('r', [bm.verts.new((cx + r*math.cos(PI2*k/segs + PI/8), cy + r*math.sin(PI2*k/segs + PI/8), zbase + dz)) for k in range(segs)]))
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

def fbox(bm, th, u0, u1, r0, r1, z0, z1):
    cu, su = math.cos(th), math.sin(th)
    def P(u, r, z): return (r * cu - u * su, r * su + u * cu, z)
    vs = [bm.verts.new(P(u, r, z)) for (u, r, z) in [(u0, r0, z0), (u1, r0, z0), (u1, r1, z0), (u0, r1, z0), (u0, r0, z1), (u1, r0, z1), (u1, r1, z1), (u0, r1, z1)]]
    for f in [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]:
        bm.faces.new([vs[i] for i in f])

def fprism(bm, th, prof_uz, r0, r1):
    cu, su = math.cos(th), math.sin(th)
    def P(u, r, z): return (r * cu - u * su, r * su + u * cu, z)
    A = [bm.verts.new(P(u, r0, z)) for u, z in prof_uz]; B = [bm.verts.new(P(u, r1, z)) for u, z in prof_uz]
    n = len(prof_uz)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([A[i], A[j], B[j], B[i]])
    bm.faces.new(A[::-1]); bm.faces.new(B)

def prism_radial(bm, ak, prof_rz, t0, t1):
    ca, sa = math.cos(ak), math.sin(ak)
    def P(r, t, z): return (r * ca - t * sa, r * sa + t * ca, z)
    A = [bm.verts.new(P(r, t0, z)) for r, z in prof_rz]; B = [bm.verts.new(P(r, t1, z)) for r, z in prof_rz]
    n = len(prof_rz)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([A[i], A[j], B[j], B[i]])
    bm.faces.new(A[::-1]); bm.faces.new(B)

def build_dengting(bm, zf, H):
    # 基准高 2.0，按 s=H/2.0 缩放；中心轴 (0,0)，z 自 zf 起
    s = H / 2.0
    def Z(z): return zf + z * s
    def Rr(r): return r * s
    n = 8; ph = PI / 8
    # ---- 八角须弥座 ----
    ngonplate(bm, n, Rr(0.315), Z(0.0), Z(0.055), ph)
    ngonring(bm, n, Rr(0.300), Rr(0.205), Z(0.055), Z(0.10), ph)
    ngonplate(bm, n, Rr(0.232), Z(0.10), Z(0.20), ph)
    ngonring(bm, n, Rr(0.285), Rr(0.165), Z(0.20), Z(0.25), ph)
    # 壸门凹线（八面束腰中央小凸框）
    for k in range(n):
        th = PI2 / n * k
        cu, su = math.cos(th), math.sin(th)
        def P(u, r, z): return (r * cu - u * su, r * su + u * cu, z)
        for (u0, u1, z0, z1) in [(-0.060, 0.060, 0.118, 0.132), (-0.060, 0.060, 0.168, 0.182), (-0.060, -0.046, 0.118, 0.182), (0.046, 0.060, 0.118, 0.182)]:
            vs = [bm.verts.new(P(u*Rr(1.0), Rr(0.228), Z(z))) for (u, z) in [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]]
            vs2 = [bm.verts.new(P(u*Rr(1.0), Rr(0.242), Z(z))) for (u, z) in [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]]
            for i in range(4):
                j = (i + 1) % 4
                bm.faces.new([vs[i], vs[j], vs2[j], vs2[i]])
            bm.faces.new(vs2); bm.faces.new(vs[::-1])
    # 仰莲座
    lathe_z(bm, 0, 0, Z(0.24), [(Rr(0.205), 0), (Rr(0.265), Z(0.03)-Z(0.24)), (Rr(0.330), Z(0.085)-Z(0.24)), (Rr(0.345), Z(0.115)-Z(0.24)), (Rr(0.300), Z(0.138)-Z(0.24)), (Rr(0.160), Z(0.152)-Z(0.24)), (0, Z(0.153)-Z(0.24))], 16)
    # 八片莲瓣凸棱
    for k in range(n):
        ak = ph + PI2 / n * k
        prof = [(0.24, 0.245), (0.335, 0.305), (0.352, 0.352), (0.31, 0.372), (0.30, 0.33)]
        prism_radial(bm, ak, [(Rr(r), Z(z)) for r, z in prof], -Rr(0.028), Rr(0.028))
    # ---- 宝瓶灯柱 ----
    prof = [(0.150, 0.0), (0.156, 0.020), (0.126, 0.055), (0.146, 0.085), (0.156, 0.150), (0.146, 0.230), (0.106, 0.330),
            (0.086, 0.420), (0.086, 0.500), (0.102, 0.515), (0.102, 0.545), (0.086, 0.560), (0.078, 0.600), (0.076, 0.680)]
    lathe_z(bm, 0, 0, Z(0.40), [(Rr(r), dz*s) for r, dz in prof], 14)
    # ---- 灯室 ----
    Rb = Rr(0.20); A = Rb * math.cos(ph)          # 角柱半径 / 面心距
    ngonplate(bm, n, Rr(0.230), Z(1.078), Z(1.092), ph)
    ngonring(bm, n, Rr(0.228), Rr(0.150), Z(1.092), Z(1.130), ph)
    ngonring(bm, n, Rr(0.215), Rr(0.150), Z(1.580), Z(1.622), ph)
    # 八立柱
    for k in range(n):
        ak = ph + PI2 / n * k
        hw = Rr(0.012)
        prism_radial(bm, ak, [(Rb - hw, Z(1.125)), (Rb + hw, Z(1.125)), (Rb + hw, Z(1.585)), (Rb - hw, Z(1.585))], -hw, hw)
    # 八面开光绢心
    for k in range(n):
        th = PI2 / n * k
        fbox(bm, th, -Rr(0.068), Rr(0.068), A - Rr(0.010), A - Rr(0.003), Z(1.140), Z(1.572))
        fbox(bm, th, -Rr(0.0765), -Rr(0.058), A - Rr(0.014), A + Rr(0.010), Z(1.128), Z(1.582))   # 边梃
        fbox(bm, th, Rr(0.058), Rr(0.0765), A - Rr(0.014), A + Rr(0.010), Z(1.128), Z(1.582))
        fbox(bm, th, -Rr(0.0765), Rr(0.0765), A - Rr(0.014), A + Rr(0.010), Z(1.545), Z(1.582)) # 上抹头
        fbox(bm, th, -Rr(0.0765), Rr(0.0765), A - Rr(0.014), A + Rr(0.010), Z(1.128), Z(1.165)) # 下抹头
        # 亮框
        fbox(bm, th, -Rr(0.050), -Rr(0.041), A - Rr(0.010), A + Rr(0.004), Z(1.185), Z(1.525))
        fbox(bm, th, Rr(0.041), Rr(0.050), A - Rr(0.010), A + Rr(0.004), Z(1.185), Z(1.525))
        fbox(bm, th, -Rr(0.050), Rr(0.050), A - Rr(0.010), A + Rr(0.004), Z(1.516), Z(1.525))
        fbox(bm, th, -Rr(0.050), Rr(0.050), A - Rr(0.010), A + Rr(0.004), Z(1.185), Z(1.194))
        # 四角云牙
        for su in (-1, 1):
            for (zc, sz) in [(1.194, 1), (1.516, -1)]:
                prof = [(su*0.041, zc), (su*0.016, zc), (su*0.041, zc + sz*0.024)]
                fprism(bm, th, [(u*Rr(1.0), Z(z)) for u, z in prof], A - Rr(0.009), A + Rr(0.002))
        # 六瓣团花 + 花心
        zc = 1.355
        for i in range(6):
            a = PI2 * i / 6
            du, dz = math.cos(a), math.sin(a); pu, pz = math.sin(a), -math.cos(a)
            r0, r1, w = 0.013 * s, 0.036 * s, 0.008 * s
            prof = [(r0*du + w*pu, Z(zc) + r0*dz*s + w*pz), (r1*du, Z(zc) + r1*dz), (r0*du - w*pu, Z(zc) + r0*dz*s - w*pz), (0.008*s*du, Z(zc) + 0.008*s*dz)]
            fprism(bm, th, prof, A - Rr(0.009), A + Rr(0.002))
        c0 = 0.012 * s
        fprism(bm, th, [(c0, Z(zc)), (0, Z(zc) + c0), (-c0, Z(zc)), (0, Z(zc) - c0)], A - Rr(0.009), A + Rr(0.005))
    # ---- 八角攒尖宝盖 ----
    Re = Rr(0.335); za = 1.855; ze = 1.648
    apex = bm.verts.new((0, 0, Z(za)))
    mid = [bm.verts.new(p) for p in [(Re*0.56*math.cos(ph + PI2/n*k), Re*0.56*math.sin(ph + PI2/n*k), Z(1.745)) for k in range(n)]]
    eave = [bm.verts.new(p) for p in [(Re*math.cos(ph + PI2/n*k), Re*math.sin(ph + PI2/n*k), Z(ze)) for k in range(n)]]
    eave_b = [bm.verts.new(p) for p in [(Re*math.cos(ph + PI2/n*k), Re*math.sin(ph + PI2/n*k), Z(ze - 0.022)) for k in range(n)]]
    for k in range(n):
        j = (k + 1) % n
        bm.faces.new([apex, mid[k], mid[j]])
        bm.faces.new([mid[k], eave[k], eave[j], mid[j]])
        bm.faces.new([eave[k], eave_b[k], eave_b[j], eave[j]])
    ngonplate(bm, n, Rr(0.180), Z(1.620), Z(1.626), ph)
    ngonring(bm, n, Re + Rr(0.006), Rr(0.180), Z(ze - 0.034), Z(ze - 0.020), ph)
    for k in range(n):
        ak = ph + PI2 / n * k
        # 戗脊瓦垄
        px0, pz0 = 0.012 * s, Z(za - 0.004)
        px1, pz1 = Re - 0.004 * s, Z(ze + 0.002)
        dx, dz = px1 - px0, pz1 - pz0
        L = math.hypot(dx, dz); nx, nz = -dz / L, dx / L
        if nz < 0: nx, nz = -nx, -nz
        hw, hh = 0.009 * s, 0.014 * s
        prof = [(px0 - nx*hw, pz0 - nz*hw), (px1 - nx*hw, pz1 - nz*hw), (px1 + nx*hh, pz1 + nz*hh), (px0 + nx*hh, pz0 + nz*hh)]
        prism_radial(bm, ak, prof, -0.007 * s, 0.007 * s)
        # 翘角
        horn = [(Re - 0.050*s, ze - 0.024), (Re - 0.015*s, ze - 0.030), (Re + 0.018*s, ze - 0.012), (Re + 0.046*s, ze + 0.022),
                (Re + 0.056*s, ze + 0.062), (Re + 0.044*s, ze + 0.086), (Re + 0.028*s, ze + 0.074), (Re + 0.036*s, ze + 0.046),
                (Re + 0.024*s, ze + 0.020), (Re - 0.018*s, ze - 0.006)]
        prism_radial(bm, ak, [(r, Z(z)) for r, z in horn], -0.011 * s, 0.011 * s)
        # 小风铃（挂于翘角下）
        bx, by = (Re + 0.020*s) * math.cos(ak), (Re + 0.020*s) * math.sin(ak)
        lathe_z(bm, bx, by, Z(1.545), [(0, 0), (Rr(0.016), 0.004*s), (Rr(0.024), 0.018*s), (Rr(0.022), 0.034*s), (Rr(0.010), 0.046*s), (0, 0.050*s)], 8)
    # 葫芦宝顶
    lathe_z(bm, 0, 0, Z(1.845), [(Rr(0.050), 0), (Rr(0.068), 0.022*s), (Rr(0.052), 0.052*s), (Rr(0.028), 0.070*s), (Rr(0.042), 0.100*s), (Rr(0.030), 0.130*s), (0, 0.155*s)], 12)

def main():
    targets = [o for o in bpy.data.objects if o.type == 'MESH' and 'DeckLantern' in o.name and len(o.data.vertices) == 142]
    print('V66_TARGETS', len(targets))
    done = 0
    for o in targets:
        if o.get('wm_v66'): continue
        me = o.data; mw = o.matrix_world; mwi = mw.inverted()
        ws = [mw @ v.co for v in me.vertices]
        xmin = min(p.x for p in ws); xmax = max(p.x for p in ws); ymin = min(p.y for p in ws); ymax = max(p.y for p in ws)
        zmin = min(p.z for p in ws); zmax = max(p.z for p in ws)
        H = zmax - zmin
        c_local = mwi @ Vector(((xmin + xmax) / 2, (ymin + ymax) / 2, zmin))
        bm = bmesh.new()
        build_dengting(bm, c_local.z, H)
        for v in bm.verts:          # 平移到原灯局部中心（v65 教训）
            v.co.x += c_local.x; v.co.y += c_local.y
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me); bm.free(); me.update()
        o['wm_v66'] = 'dengting'
        done += 1
        w2 = [mw @ v.co for v in me.vertices]
        print('  %s v=%d world x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f (orig c=%.2f,%.2f z%.2f..%.2f)' % (
            o.name, len(me.vertices), min(p.x for p in w2), max(p.x for p in w2), min(p.y for p in w2), max(p.y for p in w2), min(p.z for p in w2), max(p.z for p in w2),
            (xmin + xmax) / 2, (ymin + ymax) / 2, zmin, zmax))
    print('V66_DONE', done)
    if done:
        bpy.ops.wm.save_mainfile(); print('V66_SAVED')

main()