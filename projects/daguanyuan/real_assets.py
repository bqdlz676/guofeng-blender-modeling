# -*- coding: utf-8 -*-
"""第五轮：停用脚本拼装植被，改用 Poly Haven CC0 高模真实资产（树/灌木/蕨/草/苔石）。
真实资产只做导入、减面、布点与贴图映射，不再程序化生成几何体。"""
import bpy, os, math, re, sys, time
ROOT = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(ROOT, 'assets_real')

# 旧脚本植被/石块的名称前缀（整类移除，避免残留塑料卡片叶与方块树）
DROP = ['BGTree', 'OuterTree', 'CuizhangPine', 'TowerPine', 'QSWutong', 'Willow',
        'MidPeach', 'MidPear', 'GardenShrub', 'ShoreRock', 'ShoreFlora', 'WildFlower',
        'Grass', 'XXBamboo', 'MidGateBamboo', 'GardenRock']

def import_join(asset):
    """导入 glTF 并合并为单个主本网格，返回对象。"""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(ASSETS, asset, asset + '.gltf'))
    new = [o for o in bpy.data.objects if o not in before and o.type == 'MESH']
    for o in bpy.data.objects:
        o.select_set(False)
    for o in new:
        o.select_set(True)
    bpy.context.view_layer.objects.active = new[0]
    if len(new) > 1:
        bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    return ob

def decimate(ob, ratio):
    if ratio >= 0.999: return
    mod = ob.modifiers.new('real_dec', 'DECIMATE')
    mod.decimate_type = 'COLLAPSE'
    mod.ratio = ratio
    mod.use_collapse_triangulate = True
    bpy.context.view_layer.objects.active = ob
    for o in bpy.context.selected_objects: o.select_set(False)
    ob.select_set(True)
    bpy.ops.object.modifier_apply(modifier=mod.name)

def ground_z(x, y, dg):
    ok, loc, nrm, idx, ob, mat = bpy.context.scene.ray_cast(dg, (x, y, 40.0), (0, 0, -1.0))
    return loc.z if ok else 0.0

def main():
    t0 = time.time()
    # 1) 清理旧脚本植被/石块
    removed = 0
    for ob in list(bpy.data.objects):
        for p in DROP:
            if ob.name.startswith(p):
                bpy.data.objects.remove(ob, do_unlink=True); removed += 1
                break
    # 清理旧材质/网格数据块，降低内存
    for _ in range(3):
        bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=False, do_recursive=True)
    print('CLEAN_REMOVED', removed, 'remain', len(bpy.data.objects), flush=True)

    coll = bpy.context.scene.collection
    m = bpy.data.materials.new('REALS')
    # 2) 导入主本并减面（每株均为真实高模资产，减面仅降面数不改造型）
    tree_specs = {
        'island_tree_01': 0.115,
        'island_tree_02': 0.235,
        'island_tree_03': 0.105,
        'tree_small_02': 0.105,
    }
    trees = {}
    for aid, ratio in tree_specs.items():
        ob = import_join(aid)
        decimate(ob, ratio)
        trees[aid] = ob
        n = sum(len(p.vertices) - 2 for p in ob.data.polygons)
        print('MASTER', aid, 'tris', n, 'mats', [s.material.name for s in ob.material_slots], flush=True)

    # 3) 大树布点：(资产, x, y, 缩放, 绕Z弧度)。按机位视线方位安排：左框景/匾额后方/围墙后/右亭后/远天际线
    tree_places = [
        # 左侧框景（不挡紫菱洲匾额）
        ('island_tree_01', -33.5, 6.8, 1.55, 0.8),
        ('island_tree_02', -35.5, 11.0, 2.05, 2.1),
        ('island_tree_03', -40.5, 14.5, 2.55, 1.7),
        # 紫菱洲之后更深处
        ('island_tree_02', -46.0, 17.0, 2.30, 4.4),
        ('island_tree_01', -48.0, 22.5, 1.80, 3.4),
        # 中景月洞墙之后（树干藏于墙后，树冠越出墙头）
        ('island_tree_01', -34.5, 26.5, 1.60, 3.6),
        ('island_tree_03', -39.5, 29.5, 2.65, 0.3),
        ('island_tree_02', -36.0, 32.8, 2.15, 5.2),
        ('tree_small_02', -32.5, 34.5, 1.70, 0.5),
        # 右亭后与右侧画框
        ('island_tree_02', -26.5, 39.0, 2.25, 0.9),
        ('island_tree_01', -21.0, 38.5, 1.70, 4.9),
        ('island_tree_03', -16.5, 35.5, 2.60, 2.6),
        ('tree_small_02', -11.5, 39.5, 1.75, 2.2),
        ('island_tree_02', -8.0, 44.0, 2.20, 3.6),
        # 远天际线（更暗更高，撑住背景冠层）
        ('island_tree_03', -50.0, 34.0, 3.00, 1.1),
        ('island_tree_02', -45.0, 41.0, 2.55, 2.8),
        ('island_tree_01', -35.0, 46.0, 2.00, 0.2),
        ('tree_small_02', -24.0, 48.5, 2.10, 4.1),
        ('island_tree_03', -6.0, 50.0, 3.10, 0.7),
    ]
    dg = bpy.context.evaluated_depsgraph_get()
    for i, (aid, x, y, s, rz) in enumerate(tree_places):
        src = trees[aid]
        c = bpy.data.objects.new('RealTree_%s_%02d' % (aid, i), src.data)
        coll.objects.link(c)
        z = ground_z(x, y, dg)
        c.location = (x, y, z - 0.06)
        c.rotation_euler = (0.0, 0.0, rz)
        c.scale = (s, s, s)
    for ob in list(trees.values()):
        bpy.data.objects.remove(ob, do_unlink=True)

    # 4) 灌木/蕨/草/苔石主本
    def master(aid, ratio=1.0):
        ob = import_join(aid); decimate(ob, ratio); return ob
    sh02 = master('shrub_02', 1.0)
    sh03 = master('shrub_03', 1.0)
    sh04 = master('shrub_04', 1.0)
    fern = master('fern_02', 1.0)
    gr1 = master('grass_medium_01', 1.0)
    gr2 = master('grass_medium_02', 1.0)
    rk1 = master('rock_moss_set_01', 0.6)
    rk2 = master('rock_moss_set_02', 0.6)
    rkb = master('boulder_01', 0.7)

    # 4a) 远处/林下灌木与岸边草丛（沿湖岸与墙根手动成组布点，坐标经地形落地）
    shrub_places = [
        ('sh02', -29.5, 10.8, 1.25, 0.4), ('sh04', -28.2, 9.6, 1.8, 1.6),
        ('sh03', -30.6, 12.4, 1.3, 2.2), ('sh02', -31.8, 21.0, 1.45, 3.0),
        ('sh04', -30.2, 22.6, 1.9, 0.7), ('sh03', -32.4, 23.4, 1.4, 1.1),
        ('sh02', -27.0, 25.8, 1.35, 4.2), ('sh04', -26.0, 24.6, 1.7, 2.9),
        ('sh03', -29.8, 29.8, 1.35, 0.2), ('sh02', -30.5, 31.6, 1.5, 5.0),
        ('sh04', -25.0, 35.8, 1.8, 1.8), ('sh03', -23.6, 33.2, 1.3, 3.6),
        ('sh02', -19.5, 34.6, 1.4, 2.0), ('sh04', -17.0, 33.0, 1.75, 0.9),
        ('sh03', -14.0, 31.5, 1.3, 4.8), ('sh02', -12.0, 36.0, 1.45, 1.3),
        ('sh04', -9.5, 38.0, 1.8, 3.3), ('sh03', -7.0, 41.0, 1.35, 2.4),
    ]
    shmap = {'sh02': sh02, 'sh03': sh03, 'sh04': sh04}
    for i, (k, x, y, s, rz) in enumerate(shrub_places):
        src = shmap[k]
        c = bpy.data.objects.new('RealShrub_%02d' % i, src.data)
        coll.objects.link(c)
        c.location = (x, y, ground_z(x, y, dg) - 0.03)
        c.rotation_euler = (0, 0, rz); c.scale = (s, s, s)

    # 蕨类：沿墙根、石旁与林下（4 组 × 3 株）
    fern_places = [
        (-27.9, 24.8, 1.5, 0.2), (-27.6, 25.8, 1.3, 1.9), (-28.2, 27.0, 1.6, 3.7),
        (-28.0, 29.0, 1.4, 0.8), (-27.7, 30.4, 1.55, 2.6), (-28.3, 31.8, 1.3, 4.4),
        (-26.6, 12.6, 1.4, 1.1), (-27.4, 14.0, 1.6, 3.2), (-25.9, 16.2, 1.35, 5.1),
        (-23.2, 29.4, 1.5, 0.5), (-21.8, 31.0, 1.35, 2.0), (-20.2, 32.2, 1.5, 3.9),
        (-17.8, 30.4, 1.45, 1.5), (-15.2, 29.2, 1.3, 4.0), (-13.2, 28.0, 1.5, 0.9),
        (-10.5, 33.0, 1.4, 2.7), (-9.0, 35.2, 1.55, 1.2), (-12.5, 34.5, 1.35, 3.5),
        (-31.2, 8.2, 1.5, 0.4), (-32.4, 20.0, 1.4, 2.9), (-33.2, 24.0, 1.45, 1.7),
        (-18.0, 36.0, 1.4, 4.1), (-22.5, 37.0, 1.5, 0.6), (-25.5, 36.8, 1.35, 2.3),
    ]
    for i, (x, y, s, rz) in enumerate(fern_places):
        c = bpy.data.objects.new('RealFern_%02d' % i, fern.data)
        coll.objects.link(c)
        c.location = (x, y, ground_z(x, y, dg) - 0.02)
        c.rotation_euler = (0, 0, rz); c.scale = (s, s, s)

    # 草丛：岸线与石缝
    grass_places = []
    base_g = [(-26.8, 10.4), (-27.6, 11.8), (-26.2, 13.2), (-25.0, 14.6), (-29.2, 14.8),
              (-28.4, 17.0), (-27.0, 18.8), (-26.2, 20.4), (-25.2, 22.2), (-24.0, 23.4),
              (-22.4, 26.0), (-21.0, 27.6), (-19.4, 29.0), (-17.8, 28.2), (-16.0, 27.4),
              (-14.2, 26.6), (-12.6, 25.8), (-10.8, 27.2), (-9.2, 29.0), (-8.0, 31.0),
              (-29.6, 20.4), (-30.6, 22.8), (-28.8, 26.4), (-28.6, 28.8), (-28.5, 30.8),
              (-23.5, 31.0), (-21.5, 32.6), (-19.0, 34.0), (-16.4, 34.8), (-14.6, 33.6)]
    for i, (x, y) in enumerate(base_g):
        k = gr1 if i % 2 == 0 else gr2
        c = bpy.data.objects.new('RealGrass_%02d' % i, k.data)
        coll.objects.link(c)
        c.location = (x, y, ground_z(x, y, dg) - 0.01)
        c.rotation_euler = (0, 0, (i * 1.37) % 6.28); c.scale = (1.8, 1.8, 1.8)

    # 苔石与巨石：替换旧 ShoreRock，沿左岸/亭基/月洞墙前/右岸布置
    rock_places = [
        ('rk1', -30.4, 9.2, 0.95, 0.3), ('rk2', -28.8, 13.8, 0.75, 2.1),
        ('rk1', -27.2, 16.8, 0.85, 1.2), ('rk2', -26.0, 19.6, 0.70, 4.3),
        ('rk1', -24.5, 22.4, 0.80, 5.1), ('rk2', -26.6, 23.6, 0.72, 0.7),
        ('rk1', -27.4, 26.4, 0.75, 2.9), ('rk2', -27.8, 28.6, 0.65, 3.8),
        ('rk1', -27.5, 31.2, 0.80, 1.5), ('rk2', -22.6, 30.2, 0.72, 5.4),
        ('rk1', -20.2, 31.6, 0.78, 4.1), ('rk2', -17.2, 30.4, 0.70, 2.5),
        ('rk1', -14.0, 27.4, 0.82, 0.9), ('rk2', -11.8, 26.2, 0.74, 3.1),
        ('rk1', -9.4, 28.2, 0.85, 1.9), ('rk2', -7.8, 30.6, 0.72, 4.7),
        ('rkb', -29.6, 11.4, 0.95, 0.6), ('rkb', -25.6, 21.2, 0.85, 2.4),
        ('rkb', -27.0, 25.0, 0.90, 3.9), ('rkb', -23.4, 28.4, 0.80, 1.3),
        ('rkb', -16.0, 29.6, 0.85, 5.2), ('rkb', -10.6, 25.6, 0.78, 2.0),
    ]
    rkmap = {'rk1': rk1, 'rk2': rk2, 'rkb': rkb}
    for i, (k, x, y, s, rz) in enumerate(rock_places):
        src = rkmap[k]
        c = bpy.data.objects.new('RealRock_%02d' % i, src.data)
        coll.objects.link(c)
        c.location = (x, y, ground_z(x, y, dg) - 0.12)
        c.rotation_euler = (0, 0, rz); c.scale = (s, s, s)

    for ob in [sh02, sh03, sh04, fern, gr1, gr2, rk1, rk2, rkb]:
        try: bpy.data.objects.remove(ob, do_unlink=True)
        except Exception: pass
    for _ in range(2):
        try: bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=False, do_recursive=True)
        except Exception: pass
    print('REAL_DONE objects=%d %.1fs' % (len(bpy.data.objects), time.time() - t0), flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'daguanyuan.blend'))

if __name__ == '__main__':
    main()
