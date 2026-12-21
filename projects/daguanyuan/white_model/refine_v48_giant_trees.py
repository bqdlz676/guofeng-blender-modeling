# -*- coding: utf-8 -*-
"""v48 白模精修：把 31 棵被放大到 4.4–8.2 倍的 MASTER_island_tree/tree_small_02 收回到园林尺度（高约 7–9m）。
为什么：v47 三张成图的“全园俯视”里树冠 27–34m、高 20–28m，把楼阁厅堂整片埋住，呈荒园/遗址感；
      本地复核（隔离 Cycles 出图）证实建筑本体完好，画面被扫平的是这批巨树。按原生网格高度反算缩放，
      统一目标树高 8m，位置/朝向不动（原点在树根，缩放不改变落地高度）。
适用条件：场景 daguanyuan_full_white.blend 中存在名为 Tree_00..Tree_30 的巨树；对同一网格的其他已正常尺寸对象（AJ_Tree_* 等）不动。
"""
import bpy, re
import numpy as np

TARGET_H = 8.0
TREES = [o for o in bpy.data.objects if o.type == 'MESH' and re.match(r'^Tree_\d+$', o.name)]
print('FOUND', len(TREES))
rows = []
for o in TREES:
    me = o.data; nv = len(me.vertices)
    co = np.empty(nv * 3, dtype=np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    nz = float(co[:, 2].max() - co[:, 2].min())
    cur = o.scale.x
    tgt = TARGET_H / max(nz, 1e-3)
    # 现状远大于目标的才改（避免误伤正常尺寸的）
    if cur > tgt * 1.15:
        k = tgt / cur
        o.scale = (o.scale.x * k, o.scale.y * k, o.scale.z * k)
        rows.append((o.name, me.name, round(cur, 2), round(tgt, 2), round(nz * tgt, 1)))
    else:
        rows.append((o.name, me.name, round(cur, 2), round(cur, 2), 'skip'))
for r in rows: print('TREE %-9s %-24s %.2f -> %.2f  h=%.1f' % r)
bpy.context.view_layer.update()
from mathutils import Vector
for o in TREES:
    zz=[(o.matrix_world @ Vector(c)).z for c in o.bound_box]
    print('CHK %-9s world_z %.1f..%.1f' % (o.name, min(zz), max(zz)))
OUT = '/home/user/Doubao/chats/38454122521460994/blender-daguanyuan/daguanyuan_full_white.blend'
bpy.ops.wm.save_mainfile()
print('SAVED', OUT)
