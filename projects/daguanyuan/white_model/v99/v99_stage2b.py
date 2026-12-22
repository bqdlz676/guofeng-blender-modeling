import bpy, bmesh, math
from mathutils import Vector
SC=bpy.context.scene
OUT='/home/user/Doubao/chats/38454122521460994/out_wm/v99_stage2b_log.txt'
LOG=[]
def P(*a):
    s=' '.join(str(x) for x in a); LOG.append(s); print(s,flush=True)

def unlink_child(c, child):
    for i in range(len(c.children)-1, -1, -1):
        if c.children[i] == child: c.children.unlink(child); return
# recursive search for parent collection references via all collections + scene master
col_main=bpy.data.collections.get('GB_Service_h'); col_dup=bpy.data.collections.get('GB_Service_h.001')
if col_main and col_dup:
    n0=len(col_main.objects); names={o.name for o in col_main.objects}; moved=0
    for o in list(col_dup.objects):
        if o.name not in names:
            col_main.objects.link(o); names.add(o.name); moved+=1
    for c in [SC.collection]+list(bpy.data.collections):
        try: unlink_child(c, col_dup)
        except Exception: pass
    try: bpy.data.collections.remove(col_dup)
    except Exception as e: P('COLMERGE_WARN', e)
    P('V99_COL_MERGE', n0, len(col_main.objects), 'moved', moved, 'dup_exists', bpy.data.collections.get('GB_Service_h.001') is not None)

rename_map={
 'Meta_AquaticV34':'水生_旧补种','Meta_BaseBeadV41':'台基_连珠','Meta_BaseLotusV38':'台基_莲瓣',
 'Meta_BaseTrimV37':'台基_线脚','Meta_ChishouV36':'台基_螭首','Meta_ColumnPlinthV39':'柱础',
 'Meta_DXFieldsV29':'稻香村_田畴','Meta_GateHardwareV31':'院门_门仪','Meta_GateRitesV29':'门仪_节点',
 'Meta_GateRoomsV30':'门房值房','Meta_InteriorV28':'室内_床榻','Meta_NodesV27':'构筑_节点',
 'Meta_OutdoorV27':'室外_陈设','Meta_PathGapV44':'园路_补段','Meta_PavingV29':'铺装_院面',
 'Meta_PavingV32':'铺装_散水','Meta_PlantV28':'植物_花木','Meta_RoadV35':'园路_接驳',
 'Meta_SecondaryTrimV42':'配殿_线脚','Meta_ServiceAlleyV27':'服务巷','Meta_SiteLifeV27':'生活陈设',
 'Meta_UniFurnV33':'家具_通用'}
renamed=[]
for old,new in rename_map.items():
    c=bpy.data.collections.get(old)
    if not c: continue
    nn=new
    if bpy.data.collections.get(nn) is not None: nn=new+'_补'
    c.name=nn; renamed.append((old,nn))
P('V99_COL_RENAMED', len(renamed), [r[1] for r in renamed])
ver_tags=['V27','V28','V29','V30','V31','V32','V33','V34','V35','V36','V37','V38','V39','V41','V42','V44']
P('V99_COL_STILL_VER', [c.name for c in bpy.data.collections if any(t in c.name for t in ver_tags)])
P('V99_COL_DUP', [c.name for c in bpy.data.collections if '.00' in c.name])

# medallions
o=bpy.data.objects.get('WM88_Causeway_ImperialWay')
if o:
    me=o.data; bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    seen=set(); comps=[]
    for v in bm.verts:
        if v.index in seen: continue
        stack=[v]; seen.add(v.index); comp=[]
        while stack:
            cur=stack.pop(); comp.append(cur)
            for e in cur.link_edges:
                nb=e.other_vert(cur)
                if nb.index not in seen: seen.add(nb.index); stack.append(nb)
        comps.append(comp)
    kill=[]; kept=0; samples=[]
    for comp in comps:
        ys=[v.co.y for v in comp]; zs=[v.co.z for v in comp]; xs=[v.co.x for v in comp]
        xmax=max(abs(x) for x in xs); ysp=max(ys)-min(ys); zmax=max(zs)
        if xmax < 0.80 and ysp < 3.2 and zmax > 0.50 and len(comp) <= 320:
            kill.extend(comp); samples.append((round(sum(xs)/len(xs),2), round(sum(ys)/len(ys),2), round(zmax,2), len(comp)))
        else: kept+=1
    P('V99_MEDALLION_COMPS', len(comps), 'kill_verts', len(kill), 'kept_comps', kept, 'killed_sample', len(samples), samples[:12])
    if kill:
        bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(me); bm.free(); me.update()
    else: bm.free()
    P('V99_MEDALLION_AFTER', len(me.vertices), len(me.polygons), [round(x,2) for x in o.dimensions])

for nm,typ in [('CZv2_CavePath','special_cave_path'),('Path_SteppingStones_West','stepping_stones'),
               ('Pv44_Path_NXAxis_North','legacy_path'),('Pv44_Path_NXN_Farm','legacy_path'),
               ('OX_ArchSteppingBridge','stepping_bridge')]:
    ob=bpy.data.objects.get(nm)
    if ob: ob['wm_v99']='legacy_route_reviewed'; ob['wm_route_type']=typ

COL_CAM=bpy.data.collections.get('验收机位')
if COL_CAM is None:
    COL_CAM=bpy.data.collections.new('验收机位'); SC.collection.children.link(COL_CAM)
def coll_bbox(cname):
    c=bpy.data.collections.get(cname)
    if not c: return None
    pts=[]
    for ob in c.all_objects:
        if ob.type=='MESH':
            for cc in ob.bound_box: pts.append(ob.matrix_world @ Vector(cc))
    if not pts: return None
    mn=Vector((min(p.x for p in pts),min(p.y for p in pts),min(p.z for p in pts)))
    mx=Vector((max(p.x for p in pts),max(p.y for p in pts),max(p.z for p in pts)))
    return mn,mx
def obj_bbox(name):
    ob=bpy.data.objects.get(name)
    if ob is None: return None
    pts=[ob.matrix_world @ Vector(cc) for cc in ob.bound_box]
    return (Vector((min(p.x for p in pts),min(p.y for p in pts),min(p.z for p in pts))),
            Vector((max(p.x for p in pts),max(p.y for p in pts),max(p.z for p in pts))))
def make_cam(name, target, pos, lens=35):
    cd=bpy.data.cameras.new(name+'_data'); cd.lens=lens
    cam=bpy.data.objects.new(name,cd); COL_CAM.objects.link(cam)
    cam.location=pos; cam.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    cam['wm_v99']='fixed_inspection_camera'; return cam
def cam_for_bbox(name,bbox,direction=(0,-1,0.34),dist_scale=1.55,lens=35,zextra=3.0):
    mn,mx=bbox; c=(mn+mx)*0.5; size=max(mx.x-mn.x,mx.y-mn.y,(mx.z-mn.z)*1.4); dist=size*dist_scale+8.0
    di=Vector(direction).normalized(); pos=Vector((c.x+di.x*dist,c.y+di.y*dist,c.z+di.z*dist+zextra))
    return make_cam(name,c,pos,lens)
for ob in list(SC.objects):
    if ob.type=='CAMERA' and ob.name.startswith('Cam_') and ob.name!='Cam_Hero':
        cd=ob.data; bpy.data.objects.remove(ob,do_unlink=True); bpy.data.cameras.remove(cd)
make_cam('Cam_01_Paifang', Vector((0,-19.8,6.2)), Vector((0,-43.0,7.5)), 38)
bb=obj_bbox('楼阁_jiangnan_3')
if bb:
    c=(bb[0]+bb[1])*0.5; make_cam('Cam_02_DaguanTower', Vector((c.x,c.y,c.z+1.5)), Vector((0,-42.0,8.2)), 40)
cams_spec=[('Cam_03_Yihong','GD_Yihong'),('Cam_04_Xiaoxiang','GD_Xiaoxiang'),('Cam_05_Hengwu','GD_Hengwu'),
 ('Cam_06_Daoxiang','GD_Daoxiang'),('Cam_07_Ouxiang','GD_Ouxiang'),('Cam_08_Qiushuang','Meta_Qiushuang'),
 ('Cam_09_LongcuiAn','Meta_LongCuiAn'),('Cam_10_TuBiShan','Meta_TuBiShanZhuang'),('Cam_11_AoJingXiGuan','Meta_AoJingXiGuan'),
 ('Cam_12_LuXueGuang','Meta_LuXueGuang'),('Cam_13_NuanXiangWu','Meta_NuanXiangWu'),('Cam_14_QinfangTing','GD_Qinfang'),
 ('Cam_15_ZilingZhou','Meta_Ziling')]
for cname,colname in cams_spec:
    bb=coll_bbox(colname)
    if bb:
        try:
            cam_for_bbox(cname,bb); P('CAM_OK',cname,colname,[round(x,1) for x in bb[0]],[round(x,1) for x in bb[1]])
        except Exception as e: P('CAM_FAIL',cname,e)
    else: P('CAM_NOCOL',cname,colname)
P('V99_CAMERAS', sorted(o.name for o in SC.objects if o.type=='CAMERA'))
bpy.ops.wm.save_mainfile()
open(OUT,'w').write('\n'.join(LOG)+'\n')
P('V99_STAGE2B_SAVED objects', len(SC.objects), 'meshes', len([o for o in SC.objects if o.type=='MESH']), 'cols', len(bpy.data.collections), 'cams', len([o for o in SC.objects if o.type=='CAMERA']))
