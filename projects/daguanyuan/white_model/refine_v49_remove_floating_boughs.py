# v49：删除 34 组悬空树冠（BoughWood_* + BoughLeaf_*）。
# 为什么：清点确认它们是漂浮在 z10~17m 的枝干+2m 大叶卡片簇，场景里没有任何树干与它们相连；
# 在俯视/鸟瞰里表现为牌坊、月台、大观楼前“塌掉的竹架与大芭蕉叶”，是用户指认的“房子不合理/乱”残余主因。
# 适用条件：仅删 BoughWood_/BoughLeaf_ 前缀网格对象，不触碰 Tree_* 实体树与 Shore_Willow*。
import bpy, re
pat = re.compile(r'^Bough(?:Wood|Leaf)_')
doomed = [o for o in bpy.data.objects if o.type == 'MESH' and pat.match(o.name)]
print('V49_CAND', len(doomed))
for o in doomed:
    bpy.data.objects.remove(o, do_unlink=True)
# 清理孤儿网格，防止文件里残留 2698 份叶子数据块
bpy.ops.outliner.orphans_purge(do_recursive=True)
left = [o.name for o in bpy.data.objects if pat.match(o.name)]
print('V49_LEFT', len(left))
bpy.ops.wm.save_mainfile()
print('V49_SAVED')
