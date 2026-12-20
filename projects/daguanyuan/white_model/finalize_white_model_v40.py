# -*- coding: utf-8 -*-
"""v40 清单6/65：全场景预留 UV、顶点组、LOD/材质槽元数据收口（不改几何）。
- 缺失 UV 的网格补 UVMap 预留层（源资产已有 UV 保留不覆盖）；
- 缺失顶点组的对象建 WM_All 预留组，本次 v35-v39 新增模块全顶点赋 1.0；
- 每个网格对象写 wm_lod='HIGH'、wm_material_slot='ClayGrey' 自定义属性；
- 最后输出对象/顶点/UV/顶点组统计。"""
import bpy,time
T0=time.time()
mods=('Meta_ChishouV36','Meta_BaseTrimV37','Meta_BaseLotusV38','Meta_ColumnPlinthV39','Meta_RoadV35','Meta_BaseBeadV41','Meta_SecondaryTrimV42','Meta_PathGapV44')
newobj=set()
for n in mods:
    c=bpy.data.collections.get(n)
    if c: newobj.update(o.name for o in c.all_objects)
added_uv=0; added_vg=0; weighted_obj=0; weighted_v=0; total=0; uv_have=0; vg_have=0
for o in bpy.data.objects:
    if o.type!='MESH' or not len(o.data.vertices): continue
    total+=1; me=o.data
    if len(me.uv_layers)==0:
        me.uv_layers.new(name='UVMap'); added_uv+=1
    else: uv_have+=1
    if len(o.vertex_groups)==0:
        o.vertex_groups.new(name='WM_All'); added_vg+=1
    else: vg_have+=1
    if o.name in newobj:
        vg=o.vertex_groups.get('WM_All') or o.vertex_groups.new(name='WM_All')
        vg.add(list(range(len(me.vertices))),1.0,'REPLACE')
        weighted_obj+=1; weighted_v+=len(me.vertices)
    o['wm_lod']='HIGH'; o['wm_material_slot']='ClayGrey'
print('V40_UV added',added_uv,'had',uv_have,'total',total,flush=True)
print('V40_VG added',added_vg,'had',vg_have,'weighted_obj',weighted_obj,'weighted_v',weighted_v,flush=True)
bpy.ops.wm.save_mainfile(); print('V40_DONE',round(time.time()-T0,1),flush=True)
