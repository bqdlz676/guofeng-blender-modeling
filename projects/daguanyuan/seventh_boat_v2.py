# -*- coding: utf-8 -*-
"""第七轮画舫 v2：拆掉过宽甲板/橙色围栏/大灯笼，按船体局部坐标重建修长画舫——
贴近船壳的窄甲板 + 拉长重檐亭阁舱体 + 低矮朱漆细栏杆（仅首尾甲板）+ 小纱灯 + 3D 金漆字匾额。
同时把紫菱洲匾额文字改为 3D 金漆浮雕字 + 深孔雀蓝大漆底。"""
import bpy, os, math
from mathutils import Vector, Matrix, Euler
ROOT = os.path.dirname(os.path.abspath(__file__)); coll = bpy.context.scene.collection
BX, BY, BRZ = 5.20, 18.50, -0.34
C, S = math.cos(BRZ), math.sin(BRZ)
DECK_Z = 0.305
def L2W(x, y, z):
    return Vector((BX + x*C - y*S, BY + x*S + y*C, z))
def ldir(x, y, z):
    return Vector((x*C - y*S, x*S + y*C, z))
def get_mat(name):
    m = bpy.data.materials.get(name)
    if m is None: m = bpy.data.materials.new(name)
    return m
def mesh_from(name, verts, faces, mats, uvs=None):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    for mn in mats: me.materials.append(get_mat(mn))
    if uvs is not None:
        uv = me.uv_layers.new(name='UVMap')
        for pi, poly in enumerate(me.polygons):
            for j, li in enumerate(poly.loop_indices):
                uv.data[li].uv = uvs[pi][j]
    return me
class Acc:
    def __init__(self): self.v=[]; self.f=[]
    def tube(self, p0, p1, r, seg=8):
        p0=Vector(p0); p1=Vector(p1); ax=(p1-p0); L=ax.length
        if L<1e-6: return
        az=ax/L
        up=Vector((0,0,1)) if abs(az.z)<0.95 else Vector((1,0,0))
        ux=az.cross(up).normalized(); uy=az.cross(ux).normalized()
        b=len(self.v)
        for P in (p0,p1):
            for k in range(seg):
                a=2*math.pi*k/seg; self.v.append(tuple(P + (ux*math.cos(a)+uy*math.sin(a))*r))
        for k in range(seg):
            k2=(k+1)%seg; self.f.append((b+k,b+k2,b+seg+k2,b+seg+k))
    def sphere(self, c, rx, ry, rz, seg=14, rings=8):
        c=Vector(c); b=len(self.v)
        self.v.append(tuple(c+Vector((0,0,rz))))
        for i in range(1,rings):
            ph=math.pi*i/rings
            for k in range(seg):
                th=2*math.pi*k/seg
                self.v.append(tuple(c+Vector((rx*math.sin(ph)*math.cos(th), ry*math.sin(ph)*math.sin(th), rz*math.cos(ph)))))
        self.v.append(tuple(c-Vector((0,0,rz))))
        top=b; bot=b+1+(rings-1)*seg
        for k in range(seg):
            k2=(k+1)%seg; self.f.append((top, b+1+k, b+1+k2))
        for i in range(rings-2):
            a0=b+1+i*seg; a1=b+1+(i+1)*seg
            for k in range(seg):
                k2=(k+1)%seg; self.f.append((a0+k,a1+k,a1+k2,a0+k2))
        last=b+1+(rings-2)*seg
        for k in range(seg):
            k2=(k+1)%seg; self.f.append((last+k,bot,last+k2))
    def obj(self, name, mat):
        me=mesh_from(name,self.v,self.f,[mat])
        for p in me.polygons: p.use_smooth=True
        ob=bpy.data.objects.new(name,me); coll.objects.link(ob); return ob

# 1) 清除旧画舫与旧匾额（保留布置好的新荷塘与建筑）
for o in list(bpy.data.objects):
    if o.name.startswith(('Huafang', 'ZilingPlaqueV7')) or o.name in ('RealBK_boat_Main',):
        bpy.data.objects.remove(o, do_unlink=True)
for me in list(bpy.data.meshes):
    if me.users == 0: bpy.data.meshes.remove(me)

# 2) 船壳：修长木船壳（2.16m 宽 × 6.23m 长），吃水 -0.53，舷顶约 0.18
boat_mesh = bpy.data.objects['RealBK_boat_Far'].data.copy(); boat_mesh.name = 'Huafang_HullMesh'
hull = bpy.data.objects.new('Huafang_Hull', boat_mesh); coll.objects.link(hull)
hull.location = (BX, BY, -0.41); hull.rotation_euler = (0, 0, BRZ); hull.scale = (1.72, 1.38, 1.50)
for i in range(len(boat_mesh.materials)): boat_mesh.materials[i] = get_mat('hf_hull')

# 3) 甲板：贴着船壳内沿的窄甲板（菱形八边），避免旧版 4m 宽浮空木板
hw = [(0.00, 0.95), (0.85, 0.94), (1.65, 0.88), (2.25, 0.80), (2.65, 0.64), (2.90, 0.40), (3.00, 0.22)]
outline = []
for y, x in hw: outline.append((x, y))
for y, x in reversed(hw[1:]): outline.append((-x, y))
for y, x in reversed(hw): outline.append((x, -y)) if False else None
# 直接镜像：先 +y 半边（从船中到船首），再从船尾回到船中
poly = [(hw[0][1], 0.0)]
for y, x in hw[1:]: poly.append((x, y))
poly.append((0.0, 3.0))
for y, x in reversed(hw[1:]): poly.append((-x, y))
poly.append((-hw[0][1], 0.0))
for y, x in reversed(hw[1:]): poly.append((-x, -y))
poly.append((0.0, -3.0))
for y, x in hw[1:]: poly.append((x, -y))
verts = [tuple(L2W(x, y, DECK_Z)) for x, y in poly] + [tuple(L2W(0, 0, DECK_Z))]
ci = len(verts)-1; faces = [(ci, i, (i+1) % len(poly)) for i in range(len(poly))]
deck = bpy.data.objects.new('Huafang_Deck', mesh_from('Huafang_DeckMesh', verts, faces, ['hf_deck'])); coll.objects.link(deck)
# 舷边描金压条：沿甲板外缘一圈细金线，让船壳与甲板收口精致
sheer = Acc()
for i in range(len(poly)):
    x0,y0 = poly[i]; x1,y1 = poly[(i+1)%len(poly)]
    sheer.tube(L2W(x0*1.015, y0, DECK_Z+0.008), L2W(x1*1.015, y1, DECK_Z+0.008), 0.022, 8)
sheer.obj('Huafang_GunwaleGold', 'hf_gold')

# 4) 舱体：拉长重檐亭阁（宽2.32 × 长3.73 × 高2.52），略偏船尾，前留观景前甲板
cpav_mesh = bpy.data.objects['RealBK_cpav_Ziling'].data.copy(); cpav_mesh.name = 'Huafang_CabinMesh'
# 材质去重名检查（防止 .001 导致渲染器跳过）
for i, m in enumerate(list(cpav_mesh.materials)):
    if m and m.name.endswith('.001'):
        base = m.name[:-4]; mb = bpy.data.materials.get(base)
        if mb: cpav_mesh.materials[i] = mb
cabin = bpy.data.objects.new('Huafang_Cabin', cpav_mesh); coll.objects.link(cabin)
CAB_LC = Vector((0.0, -0.18, 0.275)); CAB_S = (0.325, 0.60, 0.335)
cabin.location = tuple(L2W(*CAB_LC)); cabin.rotation_euler = (0, 0, BRZ); cabin.scale = CAB_S
CAB_TOP = CAB_LC.z + 7.532 * CAB_S[2]   # ≈2.68

# 4b) 舱内暖光窗棂屏风：在舱内靠后立一道三开间木格纸窗，打破空亭感，提供层次与暖光
scr = Acc(); paper_v=[]; paper_f=[]
sy0, sy1 = -1.26, 1.26; sz0, sz1 = 0.74, 1.38
# 纸面（单面大四边形）
px = -0.52
paper_v = [tuple(L2W(px, sy0, sz0)), tuple(L2W(px, sy1, sz0)), tuple(L2W(px, sy1, sz1)), tuple(L2W(px, sy0, sz1))]
paper_f = [(0,1,2,3)]
po = bpy.data.objects.new('Huafang_CabinScreen_Paper', mesh_from('Huafang_CabinScreen_PaperMesh', paper_v, paper_f, ['huafang_paper'])); coll.objects.link(po)
# 木框与棂条（略在纸面前）
fx = -0.47
for z in (sz0, sz1):
    scr.tube(L2W(fx, sy0-0.04, z), L2W(fx, sy1+0.04, z), 0.030, 8)
for y in (sy0, -0.42, 0.42, sy1):
    scr.tube(L2W(fx, y, sz0-0.02), L2W(fx, y, sz1+0.02), 0.028 if y in (sy0,sy1) else 0.020, 8)
for z in (sz0 + (sz1-sz0)*0.34, sz0 + (sz1-sz0)*0.68):
    scr.tube(L2W(fx, sy0, z), L2W(fx, sy1, z), 0.011, 6)
ybar = sy0 + 0.11
while ybar < sy1 - 0.04:
    scr.tube(L2W(fx, ybar, sz0), L2W(fx, ybar, sz1), 0.009, 6)
    ybar += 0.115
scr.obj('Huafang_CabinScreen_Frame', 'hf_wood')

# 5) 首尾低栏：细朱漆圆柱 + 深漆扶手 + 金柱头；只围首尾甲板，不做箱形围栏
lac = Acc(); dark = Acc(); gold = Acc()
def rail_side(sign_y, ys_xs, h=0.32, r=0.020):
    tops = []
    for y, x in ys_xs:
        x *= 1.0
        p0 = L2W(x, sign_y*y, DECK_Z + 0.005); p1 = L2W(x, sign_y*y, DECK_Z + h)
        lac.tube(p0, p1, 0.024, seg=8)
        gold.sphere(L2W(x, sign_y*y, DECK_Z + h + 0.025), 0.034, 0.034, 0.038, 10, 6)
        tops.append((x, sign_y*y))
    for i in range(len(tops)-1):
        x0,y0 = tops[i]; x1,y1 = tops[i+1]
        lac.tube(L2W(x0,y0,DECK_Z+h), L2W(x1,y1,DECK_Z+h), r, 10)
        dark.tube(L2W(x0,y0,DECK_Z+h*0.50), L2W(x1,y1,DECK_Z+h*0.50), r*0.65, 8)
ys_xs = [(1.95, 0.86), (2.45, 0.76), (2.90, 0.48)]
for sy in (1, -1):
    rail_side(sy, ys_xs)
# 首尾横栏：连接左右舷
for sy in (1, -1):
    y = 2.93
    lac.tube(L2W(-0.48, sy*y, DECK_Z+0.32), L2W(0.48, sy*y, DECK_Z+0.32), 0.020, 10)
    dark.tube(L2W(-0.48, sy*y, DECK_Z+0.16), L2W(0.48, sy*y, DECK_Z+0.16), 0.013, 8)
    for x in (-0.48, 0.0, 0.48):
        lac.tube(L2W(x, sy*y, DECK_Z+0.005), L2W(x, sy*y, DECK_Z+0.32), 0.020, 8)
        gold.sphere(L2W(x, sy*y, DECK_Z+0.345), 0.028, 0.028, 0.032, 10, 6)
lac.obj('Huafang_Rail_Lacquer', 'hf_lacquer')
dark.obj('Huafang_Rail_Dark', 'hf_lacquer_dark')
gold.obj('Huafang_Rail_Gold', 'hf_gold')

# 6) 四盏小纱灯：船首柱头悬灯 2 + 舱前檐下悬灯 2（椭圆红纱，细金杆）
lan = Acc(); fit = Acc()
def lantern(lx, ly, lz, rod_top_z, rx=0.058, ry=0.058, rz=0.080):
    c = L2W(lx, ly, lz)
    lan.sphere(c, rx, ry, rz, 12, 8)
    fit.tube(L2W(lx, ly, lz+rz*0.9), L2W(lx, ly, rod_top_z), 0.008, 6)
    fit.tube(L2W(lx, ly, lz+rz*0.98), L2W(lx, ly, lz+rz*1.12), 0.030, 8)
    fit.tube(L2W(lx, ly, lz-rz*1.12), L2W(lx, ly, lz-rz*0.98), 0.028, 8)
    fit.tube(L2W(lx, ly, lz-rz*1.28), L2W(lx, ly, lz-rz*1.12), 0.008, 6)
lantern(-0.48, 2.93, DECK_Z+0.24, DECK_Z+0.31)
lantern( 0.48, 2.93, DECK_Z+0.24, DECK_Z+0.31)
lantern(-1.04, 1.50, 1.08, 1.42)
lantern( 1.04, 1.50, 1.08, 1.42)
lan.obj('Huafang_Lanterns', 'hf_lantern'); fit.obj('Huafang_LanternFittings', 'hf_gold')

# 7) 匾额：贴图大漆底 + 独立金色背板/立体框 + 3D 金漆行书浮雕字
def make_plaque(name, center, u, v, w, h, tex_mat, frame_mat='plaque_gold', thick=0.055):
    n = u.cross(v).normalized(); c = Vector(center); u = Vector(u).normalized(); v = Vector(v).normalized()
    # 面板（单面，UV 左下→右上）
    fc = c + n*0.004
    pv = [fc - u*w/2 - v*h/2, fc + u*w/2 - v*h/2, fc + u*w/2 + v*h/2, fc - u*w/2 + v*h/2]
    me = mesh_from(name+'_Face', [tuple(p) for p in pv], [(0,1,2,3)], [tex_mat], uvs=[[(0,0),(1,0),(1,1),(0,1)]])
    fo = bpy.data.objects.new(name+'_Face', me); coll.objects.link(fo)
    # 立体背板
    nv = [tuple(p - n*thick) for p in pv] + [tuple(p) for p in pv]
    nf = [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    bo = bpy.data.objects.new(name+'_Back', mesh_from(name+'_BackMesh', nv, nf, ['hf_wood'])); coll.objects.link(bo)
    # 立体描金框条（上下左右四根）：上下横条宽沿 u、细沿 v；左右竖条细沿 u、高沿 v
    acc = Acc(); bw = 0.085*min(1.0, h/0.8)
    bars = []
    # (中心偏移 u, v, 半长 u, 半长 v)
    bars.append((0.0,  (h/2 + bw*0.55), w/2 + bw*1.15, bw*0.55))    # 上
    bars.append((0.0, -(h/2 + bw*0.55), w/2 + bw*1.15, bw*0.55))    # 下
    bars.append(( (w/2 + bw*0.55), 0.0, bw*0.55, h/2 + bw*1.15))    # 右
    bars.append((-(w/2 + bw*0.55), 0.0, bw*0.55, h/2 + bw*1.15))    # 左
    for cu, cv, ha, hb in bars:
        cc = c + u*cu + v*cv + n*0.022
        bs=[]
        for sn in (-1,1):
            for sa in (-1,1):
                for sb in (-1,1):
                    bs.append(tuple(cc + n*(sn*0.05) + u*(sa*ha) + v*(sb*hb)))
        bf=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
        base=len(acc.v); acc.v.extend(bs); acc.f.extend([tuple(base+k for k in q) for q in bf])
    # 四角金饰球（点缀，不做俗气大装饰）
    for sa in (-1,1):
        for sb in (-1,1):
            gold_c = c + u*(sa*(w/2+bw*0.35)) + v*(sb*(h/2+bw*0.35)) + n*0.03
            acc.sphere(gold_c, 0.045, 0.045, 0.045, 10, 6)
    acc.obj(name+'_Frame', frame_mat)
    return c, u, v, n

FONT_PATH = os.path.join(ROOT, 'assets_real/fonts/MaShanZheng-Regular.ttf')
def make_text(name, text, size, extrude, mat, center, u, v, n, spacing=1.0, total_w=None):
    cu = bpy.data.curves.new(name+'_cu', 'FONT'); cu.body = text; cu.font = bpy.data.fonts.load(FONT_PATH)
    cu.size = size; cu.extrude = extrude; cu.bevel_depth = 0.0022; cu.bevel_resolution = 1
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.space_character = spacing
    tmp = bpy.data.objects.new(name+'_tmp', cu); coll.objects.link(tmp)
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp, do_unlink=True)
    xs=[vv.co.x for vv in me.vertices]; ys=[vv.co.y for vv in me.vertices]; zs=[vv.co.z for vv in me.vertices]
    cx=(min(xs)+max(xs))/2; cy=(min(ys)+max(ys))/2
    sx=(max(xs)-min(xs)); sy=(max(ys)-min(ys))
    scale=1.0
    if total_w is not None and sx>0: scale = total_w/sx
    for vv in me.vertices:
        vv.co.x = (vv.co.x-cx)*scale; vv.co.y = (vv.co.y-cy)*scale
    me.materials.clear(); me.materials.append(get_mat(mat))
    ob=bpy.data.objects.new(name, me); coll.objects.link(ob)
    # 基向量矩阵：局部 X→u, 局部 Y→v, 局部 Z→n
    M = Matrix(((u.x, v.x, n.x, center.x), (u.y, v.y, n.y, center.y), (u.z, v.z, n.z, center.z), (0,0,0,1)))
    ob.matrix_world = M
    return ob

# 紫菱洲匾：位置在亭前檐下，面朝东（+X），字加大加厚
zc = Vector((-19.40, 15.20, 3.045))
zu = Vector((0,1,0)); zv = Vector((0,0,1)); zn = Vector((1,0,0))
make_plaque('ZilingPlaqueV7', zc, zu, zv, 2.42, 0.84, 'plaque_ziling', 'plaque_gold', thick=0.07)
make_text('ZilingPlaqueV7_Text', '紫菱洲', 0.66, 0.022, 'plaque_gold', zc + zn*0.038, zu, zv, zn, spacing=1.10, total_w=1.98)

# 画舫“沁芳”小匾：挂在舱前 +X 侧檐下（面朝镜头）
hc = L2W(1.00, -0.10, 1.44)
hu = ldir(0,1,0).normalized(); hv = Vector((0,0,1)); hn = ldir(1,0,0).normalized()
make_plaque('HuafangPlaqueV7', hc, hu, hv, 0.80, 0.30, 'plaque_huafang', 'plaque_gold', thick=0.045)
make_text('HuafangPlaqueV7_Text', '沁芳', 0.225, 0.015, 'plaque_gold', hc + hn*0.030, hu, hv, hn, spacing=1.10, total_w=0.50)

print('BOAT_V2_DONE cabin_top=%.2f' % CAB_TOP)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'daguanyuan.blend'))
