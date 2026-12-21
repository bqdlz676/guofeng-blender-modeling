# -*- coding: utf-8 -*-
"""v85g 全盛期秩序清理（二轮）：将首轮严格复检中确属压石板/石岛/建筑台基/侧墙/门墙/正路/园路的 15 棵树立回开阔地，
并统一根部落到地形面下 0.02m（与 v85 迁树同一口径）。只做几何整理，不做旧/风化/文字；标签 wm_v85g。"""
import bpy, json
from mathutils import Vector

TREES = {
    'AJ_Tree_1': (-52.17, -15.85, 1.85),        # 离 AJ_Gate_0_E 门座 0.54m -> 西岸开阔地
    'Tree_04': (-44.25, -14.00, 2.04),          # 贴 AJ_Wall_E0 0.54m -> 墙外草地
    'Tree_07': (-37.25, 13.50, 2.89),           # 压 Path_WestMain -> 路北草坡
    'Tree_09': (31.75, -9.00, 1.83),            # 压 Path_OuxiangAccess -> 路旁开阔地
    'Tree_10': (27.50, -12.75, 0.81),           # 压在 MossSlab_06 石板上 -> 石板北侧草地
    'Tree_12': (35.25, -12.50, 2.25),           # 压在 MossSlab_06 石板上 -> 东南坡地开阔处
    'Tree_15': (32.00, -5.00, 2.01),            # 压 Path_YihongCourtW -> 怡红院西南草地
    'Tree_29': (-26.00, -16.00, 0.52),          # 长在湖心 IsletBoulder 上 -> 西岸临湖草地
    'V27_Tree_Cypress_17': (-63.01, -3.53, 3.00), # 压 Entry_FlankWalls -> 门外西侧草地
    'V27_Tree_Ginkgo_04': (-62.97, -19.95, 1.44), # 压 Entry_FlankWalls -> 门外西南草地
    'V27_Tree_Locust_12': (-48.92, -6.55, 2.77),  # 压 Path_EntryNorth -> 路南草地
    'V28_WillowHi_7': (52.65, -25.08, 0.72),      # 压 EastBank_Path_S -> 东岸草地
    'XXv2_CourtTree_0': (-63.57, 31.90, 6.19),    # 压在厢房 SlimBase 台基上 -> 厢房西墙外草地
    'NX_FlowerTree_1': (-10.57, 27.96, 3.78),     # 贴 NX_Wall_S1 -> 暖香坞南坡草地
    'Shore_WillowHiB_3': (18.96, -11.49, 0.79),   # 压在 Path_YihongMain 上 -> 怡红院东岸太湖石旁草地
}

def run():
    moved = 0
    for name, (nx, ny, nz) in TREES.items():
        ob = bpy.data.objects.get(name)
        if ob is None:
            print('MISSING_TREE', name); continue
        if ob.parent is not None:
            mw = ob.matrix_world.copy(); mw.translation = Vector((nx, ny, nz - 0.02)); ob.matrix_world = mw
        else:
            ob.location = (nx, ny, nz - 0.02)
        ob['wm_v85g'] = 'relocated_to (%.2f,%.2f,%.2f)' % (nx, ny, nz)
        moved += 1
    print('V85G_REPORT', json.dumps({'moved_trees_round2': moved, 'total_v85g': len(TREES)}, ensure_ascii=False))
    bpy.ops.wm.save_mainfile()
    print('V85G_SAVED')

run()
