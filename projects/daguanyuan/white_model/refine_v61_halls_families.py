# -*- coding: utf-8 -*-
# v61：全园同族室内家具批量升级 —— 把各厅堂复制件（HWv2/Tower_F1-F3/ArchLeft/ArchRight/ZL_ZhuiJinIn/JY_MainIn）的
#   264 顶点方盒榻 → 罗汉床，504~576 顶点素板柜 → 博古架；复用 v59 的 build_luohan / build_bogujia / replace_object。
# 适用条件：MCP 实时 GUI 会话内执行；只认局部包围盒 2.10×0.98×1.15 的床与 1.33×0.43×2.58 的柜（XX_Interior_Bookshelf 0.56×2.80 是大书架，不在其列）；
#   其余物件（TableChairs/IncenseStand/Screen/FloorVase）由后续 v62+ 处理。
import bpy, sys
DIR = '/home/user/Doubao/chats/38454122521460994/guofeng-blender-modeling/projects/daguanyuan/white_model'
if DIR not in sys.path: sys.path.insert(0, DIR)
import refine_v59_interior_joinery as lib

def local_size(o):
    xs = [v.co.x for v in o.data.vertices]; ys = [v.co.y for v in o.data.vertices]; zs = [v.co.z for v in o.data.vertices]
    return (max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs))

couch = []; shelf = []
for o in list(bpy.context.scene.objects):
    if o.type != 'MESH' or o.get('wm_v59'): continue
    if 'Couch' in o.name:
        lx, ly, lz = local_size(o)
        if abs(lx - 2.10) < 0.08 and abs(ly - 0.98) < 0.08 and abs(lz - 1.15) < 0.06: couch.append(o.name)
    elif 'Bookshelf' in o.name:
        lx, ly, lz = local_size(o)
        if abs(lx - 1.33) < 0.08 and abs(ly - 0.43) < 0.08 and abs(lz - 2.58) < 0.06: shelf.append(o.name)
print('V61_PLAN couch=%d shelf=%d' % (len(couch), len(shelf)))
for nm in sorted(couch): lib.replace_object(nm, lib.build_luohan, 'luohan')
for nm in sorted(shelf): lib.replace_object(nm, lib.build_bogujia, 'bogujia')
bpy.ops.wm.save_mainfile()
print('V61_SAVED')
