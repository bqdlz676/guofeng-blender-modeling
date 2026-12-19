# 清理旧脚本植被/石块，另存干净底场景（不在此进程导入大资产，避免 4GB 内存峰值）
import bpy, os
ROOT = os.path.dirname(os.path.abspath(__file__))
DROP = ['BGTree', 'OuterTree', 'CuizhangPine', 'TowerPine', 'QSWutong', 'Willow',
        'MidPeach', 'MidPear', 'GardenShrub', 'ShoreRock', 'ShoreFlora', 'WildFlower',
        'Grass', 'XXBamboo', 'MidGateBamboo', 'GardenRock',
        # 第二轮补漏：Hero 垂枝/柳帘、枫/杏/梨/海棠/塔枫、蕉叶、芦苇与旧灌木全部为脚本卡片叶
        'Hero', 'CuizhangMaple', 'DXApricot', 'DXWillow', 'QinfangWillow', 'QinfangReeds',
        'Reeds_', 'HWShrub', 'QSBajiao', 'XXBajiao', 'YihongBajiao', 'TowerMaple',
        'XXPear', 'YihongHaitang', 'yh_curtain', 'yh_bed_canopy', 'DXCrop', 'Real', 'Lotus', 'petal', 'Koi']
removed = 0
for ob in list(bpy.data.objects):
    for p in DROP:
        if ob.name.startswith(p):
            bpy.data.objects.remove(ob, do_unlink=True); removed += 1; break
for _ in range(4):
    try: bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=False, do_recursive=True)
    except Exception: pass
print('CLEAN_REMOVED', removed, 'remain', len(bpy.data.objects), 'meshes', len(bpy.data.meshes), flush=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'daguanyuan_clean.blend'))
