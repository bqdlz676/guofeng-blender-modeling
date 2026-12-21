"""v86c: 清出两座低层厅堂正面台阶的入户轴线。
背景：v86b 已将叠石与台基互穿的几何切净，但两厅堂台阶正前方仍被叠石/太湖石/蕨丛堵死，
与全盛期秩序井然、阶前通畅不符。做法：删掉压在台阶正前方轴线内的叠石、立石与蕨丛，
保留两翼叠石与太湖石对景；左侧 TierRockery_18 向左让 1.2m 作为左翼立石，不删。
运行: blender -b daguanyuan_full_white.blend --python clear_stair_axis_v86c.py
"""
import bpy, sys
try: sys.stdout.reconfigure(line_buffering=True)
except Exception: pass
DELETE = [
    # 右侧厅堂台阶轴线 x≈18.7..22.25
    'Taihu_12', 'TierRockery_21', 'BankRockery_22', 'TierRockery_19',
    'BankRockery_21', 'TierRockery_20', 'RockPlant_12_1.4', 'RockPlant_12_-1.3',
    # 左侧厅堂台阶轴线 x≈-22.3..-18.75
    'Taihu_03', 'BankRockery_15', 'BankRockery_14', 'TierRockery_16',
    'RockPlant_4_1.4', 'BankPlant_14_-0.9',
]
removed = []
for nm in DELETE:
    o = bpy.data.objects.get(nm)
    if o is None:
        print('MISSING', nm); continue
    v = len(o.data.vertices) if o.type == 'MESH' else 0
    removed.append((nm, v))
    bpy.data.objects.remove(o, do_unlink=True)
print('REMOVED', len(removed), removed)
t18 = bpy.data.objects.get('TierRockery_18')
if t18 is not None:
    before = tuple(round(c, 3) for c in t18.location)
    t18.location.x -= 1.20
    t18['wm_v86c'] = 'shift_left_flank_stone'
    print('MOVED TierRockery_18', before, '->', tuple(round(c, 3) for c in t18.location))
else:
    print('MISSING TierRockery_18')
# 统计
m = sum(1 for o in bpy.context.scene.objects if o.type == 'MESH')
v = sum(len(o.data.vertices) for o in bpy.context.scene.objects if o.type == 'MESH')
f = sum(len(o.data.polygons) for o in bpy.context.scene.objects if o.type == 'MESH')
print('TOTAL', m, v, f)
bpy.ops.wm.save_mainfile(); print('V86C_SAVED')
