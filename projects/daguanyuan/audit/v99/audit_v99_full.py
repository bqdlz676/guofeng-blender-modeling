# v99 全量验收审计：单入口输出关键计数、缺项与覆盖矩阵（Blender 内执行）
import bpy, json, re, os
from mathutils import Vector
SC=bpy.context.scene
OUT_JSON='/home/user/Doubao/chats/38454122521460994/out_wm/v99_full_audit.json'
def bb(o):
    pts=[o.matrix_world@Vector(c) for c in o.bound_box]
    return [round(min(p[i] for p in pts),3) for i in range(3)], [round(max(p[i] for p in pts),3) for i in range(3)]
R={}
meshes=[o for o in SC.objects if o.type=='MESH']
cams=[o for o in SC.objects if o.type=='CAMERA']
R['counts']={'objects':len(SC.objects),'meshes':len(meshes),'mesh_data':len({o.data.name for o in meshes}),'vertices':sum(len(o.data.vertices) for o in meshes),'polygons':sum(len(o.data.polygons) for o in meshes),'collections':len(bpy.data.collections),'cameras':len(cams)}
R['materials']={'mat_names':sorted({m.name for o in meshes for m in o.data.materials if m}),'multi_mat_objects':[o.name for o in meshes if len([m for m in o.data.materials if m])!=1][:20]}
missing_uv=[o.name for o in meshes if len(o.data.uv_layers)==0]
missing_vg=[o.name for o in meshes if len(o.vertex_groups)==0]
missing_meta=[o.name for o in meshes if ('wm_material_slot' not in o or 'wm_lod' not in o)]
R['hygiene']={'no_uv':missing_uv[:20],'no_uv_count':len(missing_uv),'no_vg_count':len(missing_vg),'no_meta_count':len(missing_meta)}
tiny=[]; tiny_tot=0
for o in meshes:
    me=o.data; c=0
    for p in me.polygons:
        if p.area<1e-8: c+=1
    if c: tiny.append((o.name,c)); tiny_tot+=c
R['tiny']={'total':tiny_tot,'objects':tiny}
R['collections']={'total':len(bpy.data.collections),'empty':[c.name for c in bpy.data.collections if len(c.objects)==0 or len(c.all_objects)==0],'version_like':[c.name for c in bpy.data.collections if re.search(r'(?:v\d+$|V\d+$|\.\d{3}$)',c.name)],'names':sorted(c.name for c in bpy.data.collections)}
R['meta_counts']={'wm_v99':len([o for o in meshes if 'wm_v99' in o]),'wm_v94':len([o for o in meshes if 'wm_v94' in o]),'wm_material_slot':len([o for o in meshes if 'wm_material_slot' in o]),'wm_lod':len([o for o in meshes if 'wm_lod' in o])}
R['ridge_scrolls']=['Bld_LeftHall_RidgeScrolls','Bld_RightHall_RidgeScrolls','Bld_Tower_RidgeScrolls','厅堂_jiangnan_41_RidgeScrolls','厅堂_jiangnan_42_RidgeScrolls','厅堂_jiangnan_45_RidgeScrolls','厅堂_jiangnan_621_RidgeScrolls','厅堂_jiangnan_641_RidgeScrolls','厅堂_jiangnan_651_RidgeScrolls','厅堂_jiangnan_671_RidgeScrolls','厅堂_jiangnan_681_RidgeScrolls']
R['ridge_scrolls_present']={n:(n in bpy.data.objects) for n in R['ridge_scrolls']}
# C02 wing coverage
wings=[622,652,661,681,682,691,81]
cov={}
for w in wings:
    e=any(o.name.startswith('民居·厢房_jiangnan_%d'%w) or ('厅堂_jiangnan_%d'%w in o.name and False) for o in meshes)
    def has(sub):
        return any(('厢房_jiangnan_%d'%w) in o.name and sub in o.name for o in meshes)
    cov[str(w)]={'EaveDrips':has('EaveDrips'),'Queti':has('Queti'),'Chiwen':has('Chiwen'),'Pv39':any(o.name=='Pv39_ColumnBase_民居_厢房_jiangnan_%d'%w for o in meshes),'Openings':has('Openings')}
R['wing_coverage']=cov
# C04 gate hardware
gate_names=['QS_Gate_0_S','LC_Gate_0_S','TB_Gate_0_S','NX_Gate_0_S','NX_Gate_1_N','NX_Gate_2_E','AJ_Gate_0_E','LX_Gate_0_N','JY_Gate_0_S','Boundary_Gate_North','Boundary_Gate_East','Boundary_Gate_SouthWest','Boundary_Gate_West','Boundary_CornerGate_SE','Boundary_CornerGate_SW','Boundary_WaterGate','ZL_EastDeckGate','Gate_Yihong_S','Gate_Yihong_E','Gate_Hengwu_S','Gate_Hengwu_E','Gate_Daoxiang_S']
R['gate_hardware']={g:bool(bpy.data.objects.get(g+'_Hardware')) for g in gate_names}
# paths & tags
paths=[o for o in meshes if any(k in o.name for k in ('Path','Causeway','Stepping'))]
R['paths']={'count':len(paths),'wm_v94':sum(1 for o in paths if 'wm_v94' in o),'route_type':{o.name:o.get('wm_route_type') for o in paths if 'wm_route_type' in o}}
# lotus
lotus=[o for o in meshes if o.name.startswith('V99_LotusPatch_')]
R['lotus']={'patches':len(lotus),'verts':sum(len(o.data.vertices) for o in lotus),'polys':sum(len(o.data.polygons) for o in lotus),'collections':sorted({c.name for o in lotus for c in o.users_collection}),'old_left':[o.name for o in meshes if re.search(r'(QFv2_WaterLily|ZL_WaterLily|AJ_Lotus|XY_Lotus|DC_Lotus|V95_LotusPatch|V96_ZLLotusPatch)',o.name)]}
# cameras
R['cameras']={}
for c in cams:
    R['cameras'][c.name]={'loc':[round(x,2) for x in c.location],'lens':c.data.lens}
R['camera_max_target_dist']=[]
for c in cams:
    if 'wm_target' in c:
        t=Vector(c['wm_target']); R['camera_max_target_dist'].append((c.name,round((t-c.location).length,1)))
# scale ref
col=bpy.data.collections.get('验收_人尺度参照_临时'); ref=bpy.data.objects.get('ScaleRef_165cm_mannequin')
R['scale_ref']={'collection_exists':bool(col),'hidden':bool(col and col.hide_viewport and col.hide_render),'height':ref.dimensions.z if ref else None,'ground_z':SC.get('wm_v99_scale_ref_ground_z')}
# key object bounds
for nm in ('Archway_Shengqin','WM88_Causeway_ImperialWay','Path_WestMain','QS_Path_Axis','QS_Path_Study','EastBank_Path_YHLink','民居·厢房_jiangnan_681_EaveDrips','民居·厢房_jiangnan_682_EaveDrips','Pv39_ColumnBase_民居_厢房_jiangnan_681','Pv39_ColumnBase_民居_厢房_jiangnan_682','民居·厢房_jiangnan_681_Queti','民居·厢房_jiangnan_682_Queti','民居·厢房_jiangnan_81_Roof_Chiwen_v88'):
    o=bpy.data.objects.get(nm)
    if o and o.type=='MESH':
        mn,mx=bb(o); R.setdefault('key_objects',{})[nm]={'bbox_min':mn,'bbox_max':mx,'verts':len(o.data.vertices),'polys':len(o.data.polygons)}
with open(OUT_JSON,'w') as f: json.dump(R,f,ensure_ascii=False,indent=1)
print('V99_FULL_AUDIT_DONE',OUT_JSON)
print('V99_COUNTS',R['counts'])
print('V99_TINY',tiny_tot,tiny[:10])
print('V99_COV',cov)
print('V99_GATES',sum(1 for v in R['gate_hardware'].values() if v),len(R['gate_hardware']))
print('V99_CAMS',R['camera_max_target_dist'])
