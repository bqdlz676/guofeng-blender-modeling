# -*- coding: utf-8 -*-
"""v48 渲染用 LOD 副本：从 daguanyuan_full_white.blend 按数据块减面（树 0.25 / 山石 0.30 / 植物 0.35），
另存为 render_lod_v48.blend 供 render_wm_cycles_v48.py 反复直接加载。
为什么：4GB 内存机器上整场景 55M 顶点直接进 Cycles 会 OOM；减面在单独进程里做完再退出，渲染进程只背 LOD 几何。
不修改 daguanyuan_full_white.blend。
用法：blender -b daguanyuan_full_white.blend -P make_render_lod_v48.py
"""
import bpy, os, time
from collections import defaultdict
t0 = time.time()
R_T = float(os.environ.get('WM_R_TREE', '0.25')); R_R = float(os.environ.get('WM_R_ROCK', '0.30')); R_P = float(os.environ.get('WM_R_PLANT', '0.35'))

def ratio(mn):
    s = mn.lower()
    if any(k in s for k in ['tree', 'pine', 'willow', 'peach', 'plum', 'begonia', 'maple', 'cypress', 'wutong', 'persimmon', 'apricot']): return R_T
    if any(k in s for k in ['boulder', 'taihu', 'rock', 'moss', 'pebble', 'shoal']): return R_R
    if any(k in s for k in ['grass', 'shrub', 'fern', 'lily', 'lotus', 'reed', 'bamboo', 'flower', 'crop', 'vine']): return R_P
    return 1.0

groups = defaultdict(list)
for ob in bpy.data.objects:
    if ob.type == 'MESH' and not ob.hide_render: groups[ob.data.name].append(ob)
todo = []
for mn, obs in groups.items():
    wv = len(bpy.data.meshes[mn].vertices) * len(obs); r = ratio(mn)
    if r < 1.0 and wv >= 120000: todo.append((wv, mn, obs, r))
todo.sort(key=lambda x: -x[0])
for wv, mn, obs, r in todo:
    o = obs[0]; me = o.data
    if me.users > 1: o.data = me.copy()
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    mod = o.modifiers.new('LOD', 'DECIMATE'); mod.decimate_type = 'COLLAPSE'; mod.ratio = r; mod.use_collapse_triangulate = True
    bpy.ops.object.modifier_apply(modifier=mod.name)
    for x in obs[1:]: x.data = o.data
bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
out = os.environ.get('WM_LOD_OUT', '/home/user/Doubao/chats/38454122521460994/blender-daguanyuan/render_lod_v48.blend')
bpy.ops.wm.save_as_mainfile(filepath=out, copy=True)
print('LOD_SAVED', out, os.path.getsize(out) // 1048576, 'MB t=%.1f' % (time.time() - t0))