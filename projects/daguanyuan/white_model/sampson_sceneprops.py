# -*- coding: utf-8 -*-
"""白模院落陈设与石作压顶：石灯笼一对、高台石花盆两座、石鼓凳四只、檐下宫灯六盏、栏杆望柱莲蕾压顶。
为什么：v16 场景只有建筑、树石、荷花，缺竞赛环境的中小尺度道具与栏杆顶部收头，画面显空且栏杆望柱秃。
做法：全部用多段真实几何（须弥座、莲瓣、六角灯室、窗格、鼓腹、瓦顶、流苏）拼装，不依赖贴图；
位置取实测高台顶 z=1.90、台阶脚平台与栏杆望柱顶点，按实测自动避让。
适用条件：仅新增独立对象，不改既有建筑、台阶与栏杆网格；石灯笼底部落地高度由 terrain_z 传入。
"""
import bpy, bmesh, math
from mathutils import Vector, Matrix

def _merge(src, dst):
    me = bpy.data.meshes.new('tmp'); src.to_mesh(me); src.free()
    dst.from_mesh(me); bpy.data.meshes.remove(me)

def _box(bm, loc, size, rotz=0.0, bev=0.0):
    m = bmesh.new(); bmesh.ops.create_cube(m, size=1.0)
    bmesh.ops.scale(m, vec=size, verts=m.verts)
    if rotz: bmesh.ops.rotate(m, cent=(0,0,0), matrix=Matrix.Rotation(rotz,3,'Z'), verts=m.verts)
    bmesh.ops.translate(m, vec=loc, verts=m.verts)
    if bev > 0: bmesh.ops.bevel(m, geom=list(m.edges), offset=bev, segments=1, affect='EDGES')
    _merge(m, bm)

def _cyl(bm, a, b, r1, r2, segs=12):
    a = Vector(a); b = Vector(b); d = b - a; L = d.length
    if L < 1e-5: return
    m = bmesh.new(); bmesh.ops.create_cone(m, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=L)
    rot = Vector((0,0,1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
    bmesh.ops.transform(m, matrix=Matrix.Translation((a+b)*0.5) @ rot, verts=m.verts); _merge(m, bm)

def _sphere(bm, loc, radii, segs=12, rings=7):
    m = bmesh.new(); bmesh.ops.create_uvsphere(m, u_segments=segs, v_segments=rings, radius=1.0)
    bmesh.ops.scale(m, vec=radii, verts=m.verts); bmesh.ops.translate(m, vec=loc, verts=m.verts); _merge(m, bm)

def _finish(bm, name, col, clay, smooth=False):
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons: p.use_smooth = True
    me.materials.append(clay)
    ob = bpy.data.objects.new(name, me); col.objects.link(ob); return ob

def _stone_lantern(bm, x, y, z0):
    # 六角须弥座 + 束腰 + 仰莲 + 柱身 + 莲台 + 六角灯室 + 翘角瓦顶 + 宝珠
    _cyl(bm, (x,y,z0), (x,y,z0+0.16), 0.44, 0.42, 6)
    _cyl(bm, (x,y,z0+0.16), (x,y,z0+0.27), 0.36, 0.30, 6)
    _cyl(bm, (x,y,z0+0.27), (x,y,z0+0.42), 0.25, 0.26, 6)
    _cyl(bm, (x,y,z0+0.42), (x,y,z0+0.52), 0.36, 0.30, 12)  # 下莲台
    _cyl(bm, (x,y,z0+0.52), (x,y,z0+1.48), 0.135, 0.115, 12)  # 柱身
    for zz in (z0+0.78, z0+1.10):
        _cyl(bm, (x,y,zz), (x,y,zz+0.06), 0.155, 0.155, 12)
    _cyl(bm, (x,y,z0+1.48), (x,y,z0+1.62), 0.28, 0.36, 12)  # 上莲台
    # 灯室六角框架：六根角柱 + 上下箍 + 六个窗框（留透空）
    r = 0.27; zc0 = z0+1.62; zc1 = zc0+0.54
    for k in range(6):
        ang = math.tau * k / 6.0 + math.pi/6
        px = x + r*math.cos(ang); py = y + r*math.sin(ang)
        _box(bm, (px,py,(zc0+zc1)/2), (0.055,0.055,zc1-zc0), rotz=ang+math.pi/2)
    for zz in (zc0, zc1-0.04):
        _cyl(bm, (x,y,zz), (x,y,zz+0.045), 0.31, 0.31, 6)
    # 六个窗框：每面上下横档 + 中央竖棂 + 斜角花牙
    ap = r*math.cos(math.pi/6.0)
    for k in range(6):
        ang = math.tau * k / 6.0
        nx, ny = math.cos(ang), math.sin(ang)
        cx, cy = x + nx*ap*0.96, y + ny*ap*0.96
        # 横档
        for dz in (0.07, 0.44):
            px = x + nx*ap; py = y + ny*ap
            _box(bm, (px,py,zc0+dz), (0.035,0.46,0.045), rotz=ang+math.pi/2)
        # 窗棂两根
        for off in (-0.105, 0.105):
            px = x + nx*ap + (-ny)*off; py = y + ny*ap + nx*off
            _box(bm, (px,py,zc0+0.27), (0.032,0.035,0.38), rotz=ang+math.pi/2)
        # 窗纸内缩薄板
        _box(bm, (x+nx*(ap-0.055), y+ny*(ap-0.055), zc0+0.27), (0.018,0.38,0.34), rotz=ang+math.pi/2)
    # 六角攒尖瓦顶（两层翘檐）
    _cyl(bm, (x,y,zc1), (x,y,zc1+0.10), 0.42, 0.46, 6)
    _cyl(bm, (x,y,zc1+0.10), (x,y,zc1+0.34), 0.46, 0.11, 6)
    for k in range(6):  # 戗脊翘角
        ang = math.tau*k/6.0
        px = x + 0.43*math.cos(ang); py = y + 0.43*math.sin(ang)
        _sphere(bm, (px,py,zc1+0.13), (0.065,0.065,0.08), 8, 5)
    _sphere(bm, (x,y,zc1+0.42), (0.09,0.09,0.12), 10, 6)
    _cyl(bm, (x,y,zc1+0.50), (x,y,zc1+0.64), 0.035, 0.006, 8)

def build_stone_lanterns(col, clay, terrain_z):
    bm = bmesh.new()
    pos = []
    for x in (-7.4, 7.4):
        # 找到台阶脚平台外侧最近的非台阶落脚面
        z = max(terrain_z(x, -12.6), 0.18)
        _stone_lantern(bm, x, -12.6, z); pos.append((round(x,1), -12.6, round(z,2)))
    _finish(bm, 'StoneLantern_Pair', col, clay, False)
    print('STONE_LANTERNS', pos)

def _stone_planter(bm, x, y, z0):
    # 须弥座方形石盆：底座、束腰、盆身、沿口、四角铺首、土面
    _box(bm, (x,y,z0+0.07), (0.82,0.82,0.14), 0.02, 0.02)
    _box(bm, (x,y,z0+0.19), (0.68,0.68,0.10), 0.02, 0.015)
    _box(bm, (x,y,z0+0.42), (0.74,0.74,0.38), 0.02, 0.03)
    _box(bm, (x,y,z0+0.63), (0.84,0.84,0.06), 0.02, 0.02)
    _box(bm, (x,y,z0+0.64), (0.68,0.68,0.02), 0.02, 0.0)
    # 四面浮雕牌心 + 四角兽首圆泡
    for sx in (-1,1):
        _box(bm, (x+sx*0.375, y, z0+0.42), (0.035,0.46,0.24), 0.02, 0.02)
        _box(bm, (x, y+sx*0.375, z0+0.42), (0.46,0.035,0.24), 0.02, 0.02)
        for sy in (-1,1):
            _sphere(bm, (x+sx*0.37, y+sy*0.37, z0+0.58), (0.06,0.06,0.055), 8, 5)
    # 内盆土面略高
    _cyl(bm, (x,y,z0+0.64), (x,y,z0+0.67), 0.29, 0.29, 16)

def build_planters(col, clay):
    bm = bmesh.new()
    # 高台顶 z=1.90，楼阁台阶口两侧 x=±6.4, y=-7.0，避开望柱、柱列与挂落
    for x in (-6.4, 6.4):
        _stone_planter(bm, x, -7.0, 1.90)
    _finish(bm, 'StonePlanter_Pair', col, clay, False)
    print('STONE_PLANTERS 2 at x=+-6.4 y=-7.0 z=1.90')

def _drum_stool(bm, x, y, z0):
    # 石鼓凳：鼓腹、上下鼓钉圈、顶面圆板、底部小云足
    _cyl(bm, (x,y,z0), (x,y,z0+0.07), 0.33, 0.31, 20)
    _cyl(bm, (x,y,z0+0.07), (x,y,z0+0.39), 0.27, 0.30, 20)
    _cyl(bm, (x,y,z0+0.39), (x,y,z0+0.46), 0.31, 0.31, 20)
    _cyl(bm, (x,y,z0+0.46), (x,y,z0+0.50), 0.28, 0.24, 20)
    for zz in (z0+0.12, z0+0.38):
        for k in range(12):
            a = math.tau*k/12.0
            _sphere(bm, (x+0.295*math.cos(a), y+0.295*math.sin(a), zz), (0.022,0.022,0.022), 6, 4)

def build_drum_stools(col, clay):
    bm = bmesh.new()
    pts = [(-9.8,-6.9),(-9.8,-5.4),(9.8,-6.9),(9.8,-5.4)]
    for x,y in pts:
        _drum_stool(bm, x, y, 1.90)
    _finish(bm, 'StoneDrumStools_4', col, clay, True)
    print('STONE_STOOLS 4')

def _palace_lantern(bm, x, y, z_top, drop=0.55):
    # 吊绳、六角灯帽、灯身六框、双层灯檐、莲托与流苏
    zt = z_top - drop
    _cyl(bm, (x,y,z_top), (x,y,zt+0.30), 0.012, 0.012, 6)
    _sphere(bm, (x,y,zt+0.30), (0.055,0.055,0.07), 8, 5)   # 上宝珠
    _cyl(bm, (x,y,zt+0.24), (x,y,zt+0.08), 0.08, 0.27, 6)  # 灯帽
    _cyl(bm, (x,y,zt+0.08), (x,y,zt+0.02), 0.27, 0.29, 6)
    zc0 = zt - 0.36; zc1 = zt + 0.02; r = 0.22
    for k in range(6):
        ang = math.tau*k/6.0 + math.pi/6
        px = x + r*math.cos(ang); py = y + r*math.sin(ang)
        _box(bm, (px,py,(zc0+zc1)/2), (0.03,0.03,zc1-zc0), rotz=ang+math.pi/2)
    for zz in (zc0, zc1-0.025):
        _cyl(bm, (x,y,zz), (x,y,zz+0.03), 0.245, 0.245, 6)
    # 灯身窗棂与薄纸面
    ap = r*math.cos(math.pi/6.0)
    for k in range(6):
        ang = math.tau*k/6.0; nx, ny = math.cos(ang), math.sin(ang)
        _box(bm, (x+nx*(ap-0.02), y+ny*(ap-0.02), (zc0+zc1)/2), (0.012,0.25,0.30), rotz=ang+math.pi/2)
        _box(bm, (x+nx*(ap-0.04), y+ny*(ap-0.04), (zc0+zc1)/2), (0.018,0.025,0.32), rotz=ang+math.pi/2)
    _cyl(bm, (x,y,zc0-0.035), (x,y,zc0), 0.27, 0.18, 6)  # 下灯托
    _cyl(bm, (x,y,zc0-0.13), (x,y,zc0-0.035), 0.05, 0.09, 8)
    _sphere(bm, (x,y,zc0-0.16), (0.05,0.05,0.06), 8, 5)
    for k in range(5):  # 五股流苏
        a = math.tau*k/5
        dx,dy = 0.035*math.cos(a), 0.035*math.sin(a)
        _cyl(bm, (x+dx*0.5,y+dy*0.5,zc0-0.18), (x+dx,y+dy,zc0-0.52), 0.014, 0.018, 6)
        _sphere(bm, (x+dx,y+dy,zc0-0.54), (0.026,0.026,0.045), 6, 4)

def build_hanging_lanterns(col, clay):
    bm = bmesh.new()
    # 楼阁底层前檐角部四盏（从檐下木基层 z=6.25 垂下），配殿前檐外角各一盏
    pts = [(-8.9,-1.0,6.22),(8.9,-1.0,6.22),(-4.2,-1.0,6.22),(4.2,-1.0,6.22),
           (-25.2,-0.8,5.72),(25.2,-0.8,5.72)]
    for x,y,zt in pts:
        _palace_lantern(bm, x, y, zt)
    _finish(bm, 'HangingPalaceLanterns_6', col, clay, False)
    print('HANGING_LANTERNS', len(pts))

def build_balustrade_finials(col, clay):
    # 在所有实际栏杆望柱、台阶望柱顶端续接莲蕾压顶，位置从原网格包围盒实测
    posts = [o for o in bpy.data.objects if o.type == 'MESH' and
             ('_Post' in o.name or o.name.startswith('StairNewel_'))]
    bm = bmesh.new(); n = 0
    for o in posts:
        # 不触发全场景 depsgraph 重算，直接由局部包围盒和 matrix_basis 求世界位置
        xs = [v.co.x for v in o.data.vertices]; ys = [v.co.y for v in o.data.vertices]; zs = [v.co.z for v in o.data.vertices]
        lc = Vector((0.5*(min(xs)+max(xs)), 0.5*(min(ys)+max(ys)), max(zs)))
        wc = o.matrix_basis @ lc
        cx, cy, ztop = wc.x, wc.y, wc.z
        # 仰莲座 + 莲瓣一圈 + 莲蕾 + 尖
        _cyl(bm, (cx,cy,ztop-0.015), (cx,cy,ztop+0.075), 0.115, 0.065, 12)
        for k in range(8):
            a = math.tau*k/8
            px = cx + 0.085*math.cos(a); py = cy + 0.085*math.sin(a)
            _sphere(bm, (px,py,ztop+0.075), (0.045,0.045,0.075), 7, 5)
        _sphere(bm, (cx,cy,ztop+0.17), (0.075,0.075,0.115), 10, 6)
        _cyl(bm, (cx,cy,ztop+0.26), (cx,cy,ztop+0.34), 0.032, 0.006, 8)
        n += 1
    _finish(bm, 'Balustrade_LotusFinials', col, clay, True)
    print('BALUSTRADE_FINIALS', n)

def build_column_bases(col, clay):
    """给楼阁首层与两配殿所有落地柱加石柱础：方须弥座 + 鼓形础身 + 上压环。
    为什么：九野 Columns 只是从台面直接起圆柱，柱脚与台面硬插；石柱础是木构柱脚最需要的收头。
    位置取自斗拱同源实测柱位；楼阁台面顶 z=3.0，配殿柱脚落于 z≈1.85 平台内。"""
    from sampson_dougong import TOWER, HALL4, HALL6
    specs=[('Arch_Tower','ColumnBases_Tower',TOWER,3.00),('Arch_LeftHall','ColumnBases_HallL',HALL4,1.82),('Arch_RightHall','ColumnBases_HallR',HALL6,1.82)]
    for colname, name, bases, z0 in specs:
        c = bpy.data.collections.get(colname)
        if c is None: continue
        bm = bmesh.new()
        for x, y in bases:
            _box(bm, (x,y,z0+0.06), (0.64,0.64,0.12), 0.0, 0.025)
            _cyl(bm, (x,y,z0+0.12), (x,y,z0+0.21), 0.33, 0.28, 16)
            _cyl(bm, (x,y,z0+0.21), (x,y,z0+0.30), 0.29, 0.25, 16)
            _cyl(bm, (x,y,z0+0.30), (x,y,z0+0.325), 0.27, 0.24, 16)
        _finish(bm, name, c, clay, False)
        print('COLUMN_BASES', name, len(bases), 'z0', z0)

def build_water_ripples(col, clay, terrain_z):
    """水面局部细涟漪：在几处开阔水面做 2-3 圈同心细水纹，补静水表面变化。"""
    centers=[(-13.8,-15.2),(13.9,-14.8),(-18.5,-16.0),(18.2,-15.6),(-10.2,-18.8),(10.4,-19.2)]
    bm = bmesh.new(); nring=0
    for cx, cy in centers:
        if terrain_z(cx, cy) > -0.05: continue
        for rr in (0.46, 0.82, 1.22):
            seg=30; z=0.032; tube=0.014
            for k in range(seg):
                a0=math.tau*k/seg; a1=math.tau*(k+1)/seg
                p0=(cx+rr*math.cos(a0), cy+rr*math.sin(a0), z)
                p1=(cx+rr*math.cos(a1), cy+rr*math.sin(a1), z)
                _cyl(bm, p0, p1, tube, tube, 5)
            nring+=1
    if nring:
        _finish(bm, 'Water_RippleRings', col, clay, True)
    print('WATER_RIPPLES', nring)

def build_scene_props(col, clay, terrain_z):
    # 石灯笼改由重建脚本直接实例化来源库扫描高模 RealBK_slantern_A/B，不再用脚本石灯
    build_column_bases(col, clay)
    build_planters(col, clay)
    build_drum_stools(col, clay)
    build_hanging_lanterns(col, clay)
    build_balustrade_finials(col, clay)
    build_water_ripples(col, clay, terrain_z)
    build_ripple_field(col, clay, terrain_z)


def build_ripple_field(col, clay, terrain_z):
    """近景开阔水面补大圈同心涟漪：原六组中心多落在岸上未成，这里按 y<-17 的实际水域重布。"""
    centers=[(-12.2,-21.0,1.0),(-5.4,-18.2,0.86),(0.2,-17.6,0.9),(6.2,-19.4,0.94),(11.8,-21.4,0.92),(8.2,-23.6,0.80)]
    bm=bmesh.new(); nring=0
    def wz(x,y):
        return 0.018*math.sin(0.62*x+0.48*y)+0.010*math.sin(1.45*x-0.92*y+1.3)+0.005*math.sin(2.6*x+1.9*y+0.4)+0.020
    for cx,cy,sc in centers:
        if terrain_z(cx,cy) > -0.05: continue
        for rr in (0.78*sc,1.55*sc,2.45*sc):
            seg=44; tube=0.017
            prev=None
            for k in range(seg+1):
                a=math.tau*k/seg; x=cx+rr*math.cos(a); y=cy+rr*math.sin(a)
                p=(x,y,wz(x,y))
                if prev is not None: _cyl(bm,prev,p,tube,tube,5)
                prev=p
            nring+=1
    if nring:
        _finish(bm,'Water_RippleField',col,clay,True)
    print('WATER_RIPPLE_FIELD',nring)
