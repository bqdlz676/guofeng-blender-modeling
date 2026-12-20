# -*- coding: utf-8 -*-
"""第六轮调整：右侧改水榭古屋、匾额落到新亭檐下、河船放大前移、太湖石移到可见岸际并提亮。"""
import bpy, os, math
ROOT = os.path.dirname(os.path.abspath(__file__)); PROC = os.path.join(ROOT, 'assets_proc'); coll = bpy.context.scene.collection
def append_master(tag):
    with bpy.data.libraries.load(os.path.join(PROC, 'bk_%s.blend' % tag), link=False) as (df, dt):
        dt.objects = ['MASTER_bk_' + tag]
    ob = dt.objects[0]; coll.objects.link(ob); return ob
# 1 右亭：重檐大殿太隐蔽 → 换成粉墙木构水榭（真实古屋高模）
o = bpy.data.objects.get('RealBK_ctemple_Back')
if o: bpy.data.objects.remove(o, do_unlink=True)
m = append_master('ochouse2')
c = bpy.data.objects.new('RealBK_ochouse2_Back', m.data); coll.objects.link(c)
c.location = (-35.4, 31.9, -0.06); c.rotation_euler = (0, 0, math.radians(-14)); c.scale = (0.58, 0.58, 0.58)
bpy.data.objects.remove(m, do_unlink=True)
# 2 匾额：从亭前空中收回檐下
for o in bpy.data.objects:
    if o.name.startswith(('ZilingPav_plaque_board', 'ZilingPav_plaque_gold', 'ZilingPav_plaque_txt')):
        o.location.x -= 1.10; o.location.z -= 0.52
# 3 河船：主船放大 1.45 并沿视线前移 5.5m，出水更多
b = bpy.data.objects.get('RealBK_boat_Main')
if b:
    b.location = (3.89, 12.75, -0.33); b.scale = (1.45, 1.45, 1.45)
# 4 太湖石：靠左岸水际、面向镜头，错落三块
for nm, loc, sc, rz in [('RealBK_taihu1_A', (-27.25, 22.7, 0.10), 4.9, 0.55),
                        ('RealBK_taihu2_B', (-26.45, 23.85, 0.10), 3.6, -0.62),
                        ('RealBK_taihu1_C', (-26.95, 21.35, 0.12), 2.3, 2.0)]:
    o = bpy.data.objects.get(nm)
    if o: o.location = loc; o.scale = (sc, sc, sc); o.rotation_euler = (0, 0, rz)
# 5 石灯前移到岸线亮处
for nm, loc, sc, rz in [('RealBK_slantern_A', (-26.55, 20.85, 0.26), 1.55, 0.3),
                        ('RealBK_slantern_B', (-26.05, 24.65, 0.20), 1.25, -0.4)]:
    o = bpy.data.objects.get(nm)
    if o: o.location = loc; o.scale = (sc, sc, sc); o.rotation_euler = (0, 0, rz)
# 6 红灯笼挂到新亭前檐两侧
for nm, loc in [('RealBK_redlamp_L', (-19.55, 14.10, 3.02)), ('RealBK_redlamp_R', (-19.55, 16.30, 3.02))]:
    o = bpy.data.objects.get(nm)
    if o: o.location = loc
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'daguanyuan.blend'))
print('ADJUST_DONE')
