# -*- coding: utf-8 -*-
"""第六轮：撤掉紫菱洲亭/后院亭/乌篷船等旧脚本主景，改用 BlenderKit 高模资产（亭/殿/木船/太湖石/石灯）。"""
import bpy, os, math, shutil, time
from mathutils import Vector
ROOT = os.path.dirname(os.path.abspath(__file__))
PROC = os.path.join(ROOT, 'assets_proc')
t0 = time.time()
coll = bpy.context.scene.collection
if not os.path.exists(os.path.join(ROOT, 'daguanyuan_v5.blend')):
    shutil.copyfile(os.path.join(ROOT, 'daguanyuan.blend'), os.path.join(ROOT, 'daguanyuan_v5.blend'))

# 1) 删除旧脚本主景：保留紫菱洲匾额（board/gold/txt），其余 ZilingPav_* 全删
KEEP_PLAQUE = ('ZilingPav_plaque_board', 'ZilingPav_plaque_gold', 'ZilingPav_plaque_txt')
removed = 0
for o in list(bpy.data.objects):
    nm = o.name
    if nm.startswith('ZilingPav'):
        if nm.startswith(('ZilingPav_plaque_board', 'ZilingPav_plaque_gold', 'ZilingPav_plaque_txt')):
            continue
        bpy.data.objects.remove(o, do_unlink=True); removed += 1
    elif nm.startswith(('BackCourtPav', 'WupengBoat_', 'WupengBoat2_')):
        bpy.data.objects.remove(o, do_unlink=True); removed += 1
print('REMOVED', removed, flush=True)

# 2) 牌匾移动到新高模亭前檐下（新亭略高、略靠前）
dx, dz = 0.60, 0.36
for o in bpy.data.objects:
    if o.name.startswith(('ZilingPav_plaque_board', 'ZilingPav_plaque_gold', 'ZilingPav_plaque_txt')):
        o.location.x += dx; o.location.z += dz
        print('PLAQUE_MOVED', o.name, [round(v,2) for v in o.location], flush=True)

def append_master(tag):
    with bpy.data.libraries.load(os.path.join(PROC, 'bk_%s.blend' % tag), link=False) as (df, dt):
        dt.objects = ['MASTER_bk_' + tag]
    ob = dt.objects[0]
    coll.objects.link(ob)
    return ob

def place(master, tag, role, loc, scale, rz=0.0, rx=0.0, ry=0.0):
    c = bpy.data.objects.new('RealBK_%s_%s' % (tag, role), master.data)
    coll.objects.link(c)
    c.location = loc
    c.rotation_euler = (rx, ry, rz)
    c.scale = (scale, scale, scale) if not isinstance(scale, tuple) else scale
    print('PLACED', c.name, [round(v,2) for v in loc], 's', scale, 'rz', round(rz,2), flush=True)
    return c

# 3) 紫菱洲主亭：中式重檐六角凉亭（高模，2048 贴图）替换旧脚本亭
m = append_master('cpav')
place(m, 'cpav', 'Ziling', (-22.2, 15.2, 0.34), 0.94, rz=math.radians(-12))
bpy.data.objects.remove(m, do_unlink=True)

# 4) 后院水榭/殿：重檐大殿替换旧脚本右亭，藏在月洞墙后、树隙间形成第二重檐天际线
m = append_master('ctemple')
place(m, 'ctemple', 'Back', (-35.6, 32.1, -0.02), 0.48, rz=math.radians(10))
bpy.data.objects.remove(m, do_unlink=True)

# 5) 河船：真实木质乌篷船位（剥去旧乌篷），主船 + 远船
m = append_master('boat')
place(m, 'boat', 'Main', (-1.58, 13.46, -0.365), 1.18, rz=-0.374)
place(m, 'boat', 'Far', (-33.13, 43.46, -0.365), 1.0, rz=0.60)
bpy.data.objects.remove(m, do_unlink=True)

# 6) 太湖石假山：月洞墙左端水际（z 约 0.2–0.3 的岸上）
m1 = append_master('taihu1'); m2 = append_master('taihu2')
place(m1, 'taihu1', 'A', (-27.55, 22.15, 0.10), 5.6, rz=math.radians(20))
place(m2, 'taihu2', 'B', (-26.85, 23.25, 0.08), 4.1, rz=math.radians(-35))
place(m1, 'taihu1', 'C', (-26.55, 24.15, 0.08), 2.6, rz=math.radians(110))
bpy.data.objects.remove(m1, do_unlink=True); bpy.data.objects.remove(m2, do_unlink=True)

# 7) 石灯：岸上两点，补灯笼暖光层次
m = append_master('slantern')
place(m, 'slantern', 'A', (-27.9, 20.6, 0.22), 1.45, rz=math.radians(15))
place(m, 'slantern', 'B', (-25.6, 23.1, 0.25), 1.30, rz=math.radians(-25))
bpy.data.objects.remove(m, do_unlink=True)

# 8) 挂红灯笼：新亭前檐左右各一盏（真实灯笼贴图高模）
m = append_master('redlamp')
place(m, 'redlamp', 'L', (-19.62, 14.02, 3.05), 1.05, rz=math.radians(10))
place(m, 'redlamp', 'R', (-19.62, 16.38, 3.05), 1.05, rz=math.radians(-10))
bpy.data.objects.remove(m, do_unlink=True)

for _ in range(2):
    try: bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=False, do_recursive=True)
    except Exception: pass
print('SWAP_DONE objects=%d %.1fs' % (len(bpy.data.objects), time.time()-t0), flush=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'daguanyuan.blend'))
