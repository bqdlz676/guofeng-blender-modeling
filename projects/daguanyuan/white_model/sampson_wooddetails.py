# -*- coding: utf-8 -*-
"""白模木作细部续补：檐下雀替（云卷托角）与配殿明间隔扇门裙板、门环。
为什么：挂落补完后，柱与额枋交接的阴角仍是空的直角；配殿槛窗从地面直起像落地窗，
补雀替与隔扇门裙板后，前廊木构层次和门窗可读性都更像真实厅堂。
做法：雀替沿挂落平面 y 布置，每根柱两侧做卷云剖面挤出件；配殿明间四扇槛窗下部叠实体裙板、浮雕与铜环。
适用条件：柱位、挂落高度取实测值；纯新增独立对象，不改挂落、槛窗、柱梁网格。
"""
import bpy, bmesh, math
from mathutils import Vector, Matrix
from sampson_dougong import TOWER, HALL4, HALL6
from sampson_hall_screens import HALLS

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

def _cyl(bm, a, b, r1, r2, segs=8):
    a=Vector(a); b=Vector(b); d=b-a; L=d.length
    if L<1e-5: return
    m=bmesh.new(); bmesh.ops.create_cone(m, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=L)
    rot=Vector((0,0,1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
    bmesh.ops.transform(m, matrix=Matrix.Translation((a+b)*0.5)@rot, verts=m.verts); _merge(m,bm)

def _sphere(bm, loc, radii, segs=8, rings=5):
    m=bmesh.new(); bmesh.ops.create_uvsphere(m, u_segments=segs, v_segments=rings, radius=1.0)
    bmesh.ops.scale(m, vec=radii, verts=m.verts); bmesh.ops.translate(m, vec=loc, verts=m.verts); _merge(m,bm)

def _extrude_xz(bm, pts, y, thick):
    # 把 XZ 平面多边形沿 Y 挤出成薄木雕件
    front=[bm.verts.new((x, y-thick*0.5, z)) for x,z in pts]
    back=[bm.verts.new((x, y+thick*0.5, z)) for x,z in pts]
    bm.faces.new(front); bm.faces.new(tuple(reversed(back)))
    n=len(pts)
    for i in range(n):
        j=(i+1)%n; bm.faces.new((front[i],back[i],back[j],front[j]))

def _qiaoti(bm, x, y, ztop, side=1.0, scale=1.0):
    # 云卷雀替轮廓：贴柱一侧深、向开间外端收薄，底缘做卷云起伏
    u=side; s=scale
    prof=[(0.00, 0.00), (0.44*s, 0.00), (0.43*s, -0.055*s), (0.35*s, -0.085*s),
          (0.33*s, -0.155*s), (0.25*s, -0.135*s), (0.27*s, -0.235*s),
          (0.19*s, -0.205*s), (0.15*s, -0.32*s), (0.09*s, -0.27*s),
          (0.06*s, -0.38*s), (0.00, -0.395*s)]
    pts=[(x+u*du, ztop+dz) for du,dz in prof]
    _extrude_xz(bm, pts, y, 0.075)
    # 外表面再加一道卷云浅浮雕线脚与云头圆泡
    yf = y - 0.045 if True else y
    for sy in (-0.045, 0.045):
        yy=y+sy
        _cyl(bm, (x+u*0.055*s, yy, ztop-0.30*s), (x+u*0.07*s, yy, ztop-0.20*s), 0.036*s, 0.028*s, 8)
        _cyl(bm, (x+u*0.11*s, yy, ztop-0.17*s), (x+u*0.26*s, yy, ztop-0.10*s), 0.024*s, 0.018*s, 7)
        _sphere(bm, (x+u*0.34*s, yy, ztop-0.065*s), (0.040*s, 0.025*s, 0.040*s), 8, 5)

def build_qiaoti(col, clay):
    specs=[('Arch_Tower','楼阁_jiangnan_3_Qiaoti',[-8.5,-5.36,-1.91,1.91,5.36,8.5],[(0.35,6.80,1.0),(0.35,10.72,0.94),(0.35,14.62,0.88),(9.65,6.80,1.0),(9.65,10.72,0.94),(9.65,14.62,0.88)]),
           ('Arch_LeftHall','厅堂_jiangnan_4_Qiaoti',[-25.61,-22.33,-18.67,-15.39], [(-1.29,5.39,0.82),(10.16,5.39,0.82)]),
           ('Arch_RightHall','厅堂_jiangnan_6_Qiaoti',[14.69,18.43,22.57,26.31], [(-1.70,5.36,0.82),(10.47,5.36,0.82)])]
    for colname,name,xs,frames in specs:
        c=bpy.data.collections.get(colname)
        if c is None: continue
        bm=bmesh.new()
        for y,ztop,scale in frames:
            for x in xs:
                _qiaoti(bm, x, y, ztop, +1.0, scale)
                _qiaoti(bm, x, y, ztop, -1.0, scale)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(clay)
        c.objects.link(bpy.data.objects.new(name, me))
        print('QIAOTI', name, len(xs)*len(frames)*2, 'brackets verts', len(me.vertices))

def _door_ring(bm, x, y, z, face_sign):
    # 门环：面叶圆盘 + 十节圆环
    yy = y + face_sign*0.032
    _cyl(bm, (x, yy, z), (x, yy+face_sign*0.028, z), 0.070, 0.060, 14)
    R=0.078
    prev=None
    for k in range(11):
        a=math.tau*k/10.0
        p=Vector((x+R*math.cos(a), yy+face_sign*0.035, z-R*math.sin(a)))
        if prev is not None:
            _cyl(bm, prev, p, 0.012, 0.012, 6)
        prev=p

def build_hall_door_skirts(col, clay):
    bm=bmesh.new(); n=0
    for side,cfg in HALLS.items():
        xs=cfg['xcols']; z0=cfg['zfloor']; z1=cfg['ztop']; H=z1-z0; zc=(z0+z1)/2.0
        a,b=xs[1],xs[2]  # 明间
        usable=(b-a)-0.36-0.10; W=usable/2.0-0.04
        centers=(a+0.18+W/2.0+0.02, b-0.18-W/2.0-0.02)
        for face,y,nvec,tag in (('F',cfg['yfront'],-1,'Front'),('B',cfg['yback'],1,'Back')):
            yout = y + nvec*0.055
            for cx in centers:
                # 下裙板：外框 + 内起线 + 云纹/如意圆泡
                _box(bm, (cx, yout, z0+0.33), (W-0.10, 0.040, 0.56), 0.0, 0.012)
                _box(bm, (cx, yout+nvec*0.022, z0+0.33), (W-0.24, 0.026, 0.38), 0.0, 0.010)
                _sphere(bm, (cx, yout+nvec*0.042, z0+0.33), (0.07, 0.022, 0.07), 10, 5)
                for sx in (-1,1):
                    _sphere(bm, (cx+sx*0.14, yout+nvec*0.042, z0+0.33), (0.04, 0.018, 0.04), 8, 4)
                    _cyl(bm, (cx+sx*0.06, yout+nvec*0.040, z0+0.21), (cx+sx*0.19, yout+nvec*0.040, z0+0.44), 0.014, 0.010, 6)
                # 门环放在中缝两侧、距地约 1.35m
                _door_ring(bm, cx + (-1 if cx < (a+b)/2 else 1)*0.09, yout, z0+1.42, nvec)
                n+=1
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    me=bpy.data.meshes.new('HallDoorSkirts_Knockers'); bm.to_mesh(me); bm.free(); me.materials.append(clay)
    col.objects.link(bpy.data.objects.new('HallDoorSkirts_Knockers', me))
    print('HALL_DOOR_SKIRTS', n, 'verts', len(me.vertices))

def build_wood_details(col, clay):
    build_qiaoti(col, clay)
    build_hall_door_skirts(col, clay)
