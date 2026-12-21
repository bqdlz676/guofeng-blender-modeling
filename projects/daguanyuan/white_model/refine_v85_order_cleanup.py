# -*- coding: utf-8 -*-
"""v85 全盛期秩序清理：重铺高层/低层台基前廊地砖、清除台基砖缝/台沿杂草与台面落叶、迁移 30 棵压石板/台基/建筑/道路的树。
只做几何整理，不做旧/风化/文字；材质 ClayGrey；标签 wm_v85。"""
import bpy, bmesh, json, math
from mathutils import Vector

TREES = {
    'AJ_Tree_0': (-36.500, -19.000, 1.030),
    'CY_WillowHi': (46.000, -21.000, 1.040),
    'DC_WillowTree': (37.000, -16.250, 1.750),
    'DX_Tree_0': (-63.500, 35.800, 6.880),
    'DX_Tree_1': (-32.500, 38.500, 6.390),
    'DX_Tree_2': (-68.000, 44.500, 7.300),
    'LC_PlumTree_1': (18.500, 32.500, 4.800),
    'QS_Tree_0': (51.490, -11.290, 2.640),
    'Shore_WillowHiB_0': (-63.090, -42.710, 0.300),
    'Shore_WillowHiB_2': (-39.000, -1.000, 2.830),
    'Shore_WillowHi_0': (-61.030, -36.510, 0.430),
    'Shore_WillowHi_3': (-33.000, 4.000, 2.340),
    'Tree_01': (-27.500, -11.200, 1.090),
    'Tree_03': (-31.500, -20.000, 0.410),
    'Tree_14': (36.000, -2.000, 2.840),
    'Tree_16': (38.000, 8.500, 2.970),
    'Tree_17': (23.500, 18.000, 1.900),
    'Tree_27': (-20.500, -18.000, 0.090),
    'Tree_30': (41.500, -16.250, 1.880),
    'V27_Tree_Apricot_01': (-56.300, -23.140, 0.930),
    'V27_Tree_Crabapple_15': (-59.000, 12.000, 2.720),
    'V27_Tree_Cypress_05': (-43.000, 6.000, 3.030),
    'V27_Tree_Elm_07': (-55.040, 9.140, 2.840),
    'V27_Tree_Locust_00': (-47.500, -11.500, 2.370),
    'V27_Tree_Maple_21': (64.000, -15.500, 2.110),
    'V27_Tree_Peach_08': (-62.810, 12.450, 2.680),
    'V27_Tree_Pine_22': (59.090, 10.670, 2.760),
    'V28_WillowHi_9': (-61.000, -32.000, 0.560),
    'YH_Tree_2': (64.500, -21.000, 1.420),
    'YH_Tree_3': (30.300, 2.750, 1.790),
}
PLANT_PREFIX = ('WallCreviceGrass_', 'WallPlant_', 'TerraceEdgePlant_')
LEAF_NAMES = set('FallenLeaf_%d' % i for i in range(56, 64))
CLAY = None

def _clay():
    global CLAY
    if CLAY is None:
        CLAY = bpy.data.materials.get('ClayGrey')
    return CLAY

def _remove(o):
    me = o.data if o.type == 'MESH' else None
    bpy.data.objects.remove(o, do_unlink=True)
    if me is not None and me.users == 0:
        bpy.data.meshes.remove(me)

def _make_slab(name, cx, cy, dx, dy, top_z, thickness, col):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= dx; v.co.y *= dy; v.co.z *= thickness
    edges = list(bm.edges)
    try:
        bmesh.ops.bevel(bm, geom=edges, offset=0.008, segments=1, profile=0.5, affect='EDGES')
    except Exception:
        pass
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    me.materials.append(_clay())
    ob = bpy.data.objects.new(name, me)
    ob.location = (cx, cy, top_z - thickness * 0.5)
    ob['wm_v85'] = 'order_cleanup'
    col.objects.link(ob)
    return ob

def _field(col, prefix, x0, x1, y0, y1, cols, rows, top_z, thickness=0.065, gap=0.015):
    pitch_x = (x1 - x0) / cols
    pitch_y = (y1 - y0) / rows
    bw = pitch_x - gap
    bd = pitch_y - gap
    n = 0
    for r in range(rows):
        cy = y0 + (r + 0.5) * pitch_y
        for c in range(cols):
            cx = x0 + (c + 0.5) * pitch_x
            nm = ('%s_R%d_C%02d' % (prefix, r, c)) if rows > 1 else ('%s_C%02d' % (prefix, c))
            _make_slab(nm, cx, cy, bw, bd, top_z, thickness, col)
            n += 1
    return n

def run():
    removed_pave = 0
    for o in list(bpy.data.objects):
        if o.name.startswith(('PaveHiF_', 'PaveLoF_')):
            _remove(o); removed_pave += 1
    removed_plant = 0
    for o in list(bpy.data.objects):
        if o.name.startswith(PLANT_PREFIX) or o.name in LEAF_NAMES:
            _remove(o); removed_plant += 1
    col = bpy.data.collections.get('Terrace') or bpy.context.scene.collection
    # 高层台面前廊：压栏石内侧 x+-12.63、前沿 -7.93、台明至 -4.85；22 列 x 4 行，等宽等深，无旋转
    n_hi = _field(col, 'PaveHiF', -12.62, 12.62, -7.92, -4.85, 22, 4, 1.937)
    # 低层西侧：按厅堂月台前缘分三段（两翼 -6.66，明间 -6.88），与月台、压沿石均留缝不压叠
    n_ll0 = _field(col, 'PaveLoF_L0', -28.84, -22.6475, -7.42, -6.66, 6, 1, 1.187)
    n_ll1 = _field(col, 'PaveLoF_L1', -22.6325, -18.7075, -7.42, -6.88, 4, 1, 1.187)
    n_ll2 = _field(col, 'PaveLoF_L2', -18.6925, -13.06, -7.42, -6.66, 5, 1, 1.187)
    # 低层东侧：14 列等宽，前沿 -7.42 至厅堂前 -6.65
    n_lr = _field(col, 'PaveLoF_R', 13.06, 28.84, -7.42, -6.65, 14, 1, 1.187)
    moved = 0
    for name, (nx, ny, nz) in TREES.items():
        ob = bpy.data.objects.get(name)
        if ob is None:
            print('MISSING_TREE', name); continue
        if ob.parent is not None:
            mw = ob.matrix_world.copy(); mw.translation = Vector((nx, ny, nz - 0.02)); ob.matrix_world = mw
        else:
            ob.location = (nx, ny, nz - 0.02)
        ob['wm_v85'] = 'relocated_to (%.2f,%.2f,%.2f)' % (nx, ny, nz)
        moved += 1
    new_pave = [o for o in bpy.data.objects if o.name.startswith(('PaveHiF_', 'PaveLoF_'))]
    xs = [o.matrix_world.translation.x for o in new_pave]; ys = [o.matrix_world.translation.y for o in new_pave]
    print('V85_REPORT', json.dumps({'removed_pave': removed_pave, 'removed_plant': removed_plant, 'created_pave': len(new_pave), 'hi': n_hi, 'lo_L': n_ll0 + n_ll1 + n_ll2, 'lo_R': n_lr, 'moved_trees': moved, 'pave_x': [round(min(xs), 3), round(max(xs), 3)], 'pave_y': [round(min(ys), 3), round(max(ys), 3)]}, ensure_ascii=False))
    bpy.ops.wm.save_mainfile()
    print('V85_SAVED')

run()
