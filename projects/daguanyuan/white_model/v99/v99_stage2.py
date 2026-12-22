# v99 stage 2: geometry hygiene, UV/VG, family instancing, metadata, collections, medallions, cameras
import bpy, bmesh, math, numpy as np
from mathutils import Vector
SC = bpy.context.scene
OUT='/home/user/Doubao/chats/38454122521460994/out_wm/v99_stage2_log.txt'
LOG=[]
def P(*a):
    s=' '.join(str(x) for x in a); LOG.append(s); print(s,flush=True)

def tiny_stats(o):
    me=o.data; n=len(me.polygons)
    if n==0: return 0
    areas=np.empty(n, dtype=np.float32); me.polygons.foreach_get('area', areas)
    return int((areas < 1e-8).sum())

# --- 1. tiny-area cleanup on affected objects ---
ms=[o for o in SC.objects if o.type=='MESH']
before_total=0; cleaned=[]; cleaned_after=[]
for o in ms:
    k=tiny_stats(o)
    if k<=0: continue
    before_total+=k; cleaned.append(o.name)
    me=o.data
    bm=bmesh.new(); bm.from_mesh(me)
    # collapse degenerate edges/faces
    bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=list(bm.edges))
    # any remaining tiny faces: delete faces only then remove loose verts
    rem=[f for f in bm.faces if f.calc_area() < 1e-8]
    if rem:
        bmesh.ops.delete(bm, geom=rem, context='FACES_ONLY')
        loose=[v for v in bm.verts if not v.link_faces]
        if loose: bmesh.ops.delete(bm, geom=loose, context='VERTS')
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(me); bm.free(); me.update()
    cleaned_after.append(o.name)
P('V99_TINY_BEFORE', before_total, 'objects', len(cleaned), cleaned[:12])

# --- 2. UV / vertex group backfill for all meshes (fast numpy box-projection) ---
def ensure_uv_vg_fast(ob):
    me=ob.data
    if len(me.polygons)==0: return False,False
    changed_uv=False; changed_vg=False
    if len(me.uv_layers)==0:
        uvl=me.uv_layers.new(name='UVMap')
        nl=len(me.loops)
        loops_idx=np.empty(nl, dtype=np.int32); me.loops.foreach_get('vertex_index', loops_idx)
        co=np.empty(len(me.vertices)*3, dtype=np.float32); me.vertices.foreach_get('co', co); co=co.reshape(-1,3)
        pn=np.empty(len(me.polygons)*3, dtype=np.float32); me.polygons.foreach_get('normal', pn); pn=pn.reshape(-1,3)
        pt=np.empty(len(me.polygons), dtype=np.int32); me.polygons.foreach_get('loop_total', pt)
        pn_rep=np.repeat(pn, pt, axis=0) if len(pt) else np.zeros((nl,3),np.float32)
        ax=np.abs(pn_rep).argmax(1)
        v=co[loops_idx]
        uv=np.empty((nl,2), dtype=np.float32)
        m0=ax==0; m1=ax==1; m2=ax==2
        uv[m0]=v[m0][:,[1,2]]*0.5; uv[m1]=v[m1][:,[0,2]]*0.5; uv[m2]=v[m2][:,[0,1]]*0.5
        # true loops may not be sorted by polygon if foreach order; mesh loops order is contiguous polygons
        try:
            uvl.data.foreach_set('uv', uv.ravel())
        except Exception as e:
            P('UV_FALLBACK', ob.name, e)
            for poly in me.polygons:
                n=poly.normal; a=max(range(3),key=lambda i:abs(n[i]))
                for li in poly.loop_indices:
                    p=me.vertices[me.loops[li].vertex_index].co
                    uvl.data[li].uv=(p.y*.5,p.z*.5) if a==0 else ((p.x*.5,p.z*.5) if a==1 else (p.x*.5,p.y*.5))
        changed_uv=True
    if len(ob.vertex_groups)==0:
        vg=ob.vertex_groups.new(name='WM_All')
        vg.add(list(range(len(me.vertices))), 1.0, 'REPLACE')
        changed_vg=True
    return changed_uv, changed_vg

uv_fixed=[]; vg_fixed=[]
for o in ms:
    cu,cv=ensure_uv_vg_fast(o)
    if cu: uv_fixed.append(o.name)
    if cv: vg_fixed.append(o.name)
P('V99_UV_FIXED', len(uv_fixed), uv_fixed[:15])
P('V99_VG_FIXED', len(vg_fixed), vg_fixed[:15])

# --- 3. Bookshelf family: clean mother + instance sharing ---
bs=[o for o in SC.objects if o.type=='MESH' and 'Bookshelf' in o.name]
bs_sorted=sorted(bs, key=lambda o: (-len(o.data.polygons), o.name))
if bs_sorted:
    mother=bs_sorted[0]; mme=mother.data
    # ensure legacy-ish bookshelf meshes only (same family size ~1322 polys)
    fam=[o for o in bs if 1100 <= len(o.data.polygons) <= 1600]
    shared=0; uniq_before=len(set(o.data.name for o in fam))
    for o in fam:
        old=o.data
        if old is not mme:
            o.data=mme; shared+=1
            if old.users==0: bpy.data.meshes.remove(old)
    P('V99_BOOKSHELF_INSTANCE', 'family', len(fam), 'unique_before', uniq_before, 'relinked', shared, 'mother', mother.name, 'mother_tiny', tiny_stats(mother))

# --- 4. metadata backfill for all meshes ---
lod_fill=0; mat_fill=0
for o in ms:
    if 'wm_lod' not in o:
        n=o.name.lower()
        if any(k in n for k in ['tree','willow','bamboo','plant','fern','grass','shrub']): val=0.30
        elif any(k in n for k in ['rock','taihu','boulder','shore']): val=0.30
        else: val=1.0
        o['wm_lod']=val; lod_fill+=1
    if 'wm_material_slot' not in o:
        o['wm_material_slot']='ClayGrey'; mat_fill+=1
P('V99_META_FILL', 'lod', lod_fill, 'mat', mat_fill)

# --- 5. collections: merge duplicate GB_Service_h.001 & rename versioned collections ---
col_main=bpy.data.collections.get('GB_Service_h'); col_dup=bpy.data.collections.get('GB_Service_h.001')
if col_main and col_dup:
    n0=len(col_main.objects)
    for o in list(col_dup.objects):
        if o.name not in col_main.objects: col_main.objects.link(o)
    for c in list(col_dup.users_scene):
        for ch in list(c.collection.children):
            if ch == col_dup: c.collection.children.unlink(col_dup)
    bpy.data.collections.remove(col_dup)
    P('V99_COL_MERGE', 'GB_Service_h.001 -> GB_Service_h', n0, len(col_main.objects))

rename_map={
 'Meta_AquaticV34':'水生_旧补种','Meta_BaseBeadV41':'台基_连珠','Meta_BaseLotusV38':'台基_莲瓣',
 'Meta_BaseTrimV37':'台基_线脚','Meta_ChishouV36':'台基_螭首','Meta_ColumnPlinthV39':'柱础',
 'Meta_DXFieldsV29':'稻香村_田畴','Meta_GateHardwareV31':'院门_门仪','Meta_GateRitesV29':'门仪_节点',
 'Meta_GateRoomsV30':'门房值房','Meta_InteriorV28':'室内_床榻','Meta_NodesV27':'构筑_节点',
 'Meta_OutdoorV27':'室外_陈设','Meta_PathGapV44':'园路_补段','Meta_PavingV29':'铺装_院面',
 'Meta_PavingV32':'铺装_散水','Meta_PlantV28':'植物_花木','Meta_RoadV35':'园路_接驳',
 'Meta_SecondaryTrimV42':'配殿_线脚','Meta_ServiceAlleyV27':'服务巷','Meta_SiteLifeV27':'生活陈设',
 'Meta_UniFurnV33':'家具_通用'}
renamed=[]; skipped=[]
for old,new in rename_map.items():
    c=bpy.data.collections.get(old)
    if not c: continue
    nn=new
    if bpy.data.collections.get(nn) is not None: nn=new+'_补'
    c.name=nn; renamed.append((old,nn))
P('V99_COL_RENAMED', len(renamed), [r[1] for r in renamed])
P('V99_COL_STILL_VER', [c.name for c in bpy.data.collections if any(tag in c.name for tag in ['V27','V28','V29','V30','V31','V32','V33','V34','V35','V36','V37','V38','V39','V41','V42','V44'])])
P('V99_COL_DUP', [c.name for c in bpy.data.collections if '.00' in c.name])

# --- 6. remove repeated circular medallions on WM88_Causeway_ImperialWay ---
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
                if nb.index not in seen:
                    seen.add(nb.index); stack.append(nb)
        comps.append(comp)
    kill=[]; kept=0
    for comp in comps:
        xs=[v.co.x for v in comp]; ys=[v.co.y for v in comp]; zs=[v.co.z for v in comp]
        xmax=max(abs(x) for x in xs); yspan=max(ys)-min(ys)+0.4; # cushion for 0.4m ring
        if xmax < 0.70 and (max(ys)-min(ys)) < 2.8 and max(zs) > 0.60 and len(comp) <= 260:
            kill.extend(comp)
        else: kept+=1
    P('V99_MEDALLION_COMPS', len(comps), 'kill_verts', len(kill), 'kept_comps', kept)
    if kill:
        bmesh.ops.delete(bm, geom=kill, context='VERTS')
        bm.to_mesh(me); bm.free(); me.update()
    else: bm.free()
    P('V99_MEDALLION_AFTER', len(me.vertices), len(me.polygons), [round(x,2) for x in o.dimensions])

# --- 7. Path metadata labels for 5 legacy special routes ---
for nm,typ in [('CZv2_CavePath','special_cave_path'),('Path_SteppingStones_West','stepping_stones'),
               ('Pv44_Path_NXAxis_North','legacy_path'),('Pv44_Path_NXN_Farm','legacy_path'),
               ('OX_ArchSteppingBridge','stepping_bridge')]:
    ob=bpy.data.objects.get(nm)
    if ob:
        ob['wm_v99']='legacy_route_reviewed'; ob['wm_route_type']=typ

# --- 8. 15 fixed inspection cameras ---
COL_CAM = bpy.data.collections.get('验收机位') or bpy.data.collections.new('验收机位')
if bpy.data.collections.get('验收机位') is None: SC.collection.children.link(COL_CAM)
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
    return (mn,mx)
def obj_bbox(name):
    ob=bpy.data.objects.get(name)
    if ob is None: return None
    pts=[ob.matrix_world @ Vector(cc) for cc in ob.bound_box]
    return (Vector((min(p.x for p in pts),min(p.y for p in pts),min(p.z for p in pts))),
            Vector((max(p.x for p in pts),max(p.y for p in pts),max(p.z for p in pts))))
def make_cam(name, target, pos, lens=35):
    cd=bpy.data.cameras.new(name+'_data'); cd.lens=lens
    cam=bpy.data.objects.new(name, cd); COL_CAM.objects.link(cam)
    cam.location=pos
    d=(Vector(target)-Vector(pos)); cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    cam['wm_v99']='fixed_inspection_camera'
    return cam
def cam_for_bbox(name, bbox, direction=(0,-1,0.34), dist_scale=1.55, lens=35, zextra=3.0):
    mn,mx=bbox; c=(mn+mx)*0.5
    size=max(mx.x-mn.x, mx.y-mn.y, (mx.z-mn.z)*1.4)
    dist=size*dist_scale+8.0
    di=Vector(direction); di.normalize()
    pos=Vector((c.x+di.x*dist, c.y+di.y*dist, c.z+di.z*dist+zextra))
    return make_cam(name, c, pos, lens)
# clear existing generated cams except Cam_Hero
for ob in list(SC.objects):
    if ob.type=='CAMERA' and ob.name!='Cam_Hero' and ob.name.startswith('Cam_'):
        cd=ob.data; bpy.data.objects.remove(ob, do_unlink=True); bpy.data.cameras.remove(cd)
# paifang & tower custom
make_cam('Cam_01_Paifang', Vector((0,-19.8,6.2)), Vector((0,-43.0,7.5)), 38)
if obj_bbox('楼阁_jiangnan_3'):
    bb=obj_bbox('楼阁_jiangnan_3'); c=(bb[0]+bb[1])*0.5
    make_cam('Cam_02_DaguanTower', Vector((c.x,c.y,c.z+1.5)), Vector((0,-42.0,8.2)), 40)
cams_spec=[('Cam_03_Yihong','GD_Yihong'),('Cam_04_Xiaoxiang','GD_Xiaoxiang'),('Cam_05_Hengwu','GD_Hengwu'),
 ('Cam_06_Daoxiang','GD_Daoxiang'),('Cam_07_Ouxiang','GD_Ouxiang'),('Cam_08_Qiushuang','Meta_Qiushuang'),
 ('Cam_09_LongcuiAn','Meta_LongCuiAn'),('Cam_10_TuBiShan','Meta_TuBiShanZhuang'),('Cam_11_AoJingXiGuan','Meta_AoJingXiGuan'),
 ('Cam_12_LuXueGuang','Meta_LuXueGuang'),('Cam_13_NuanXiangWu','Meta_NuanXiangWu'),('Cam_14_QinfangTing','GD_Qinfang'),
 ('Cam_15_ZilingZhou','Meta_Ziling')]
for cname,colname in cams_spec:
    bb=coll_bbox(colname)
    if bb:
        try: cam_for_bbox(cname,bb)
        except Exception as e: P('CAM_FAIL', cname, e)
    else: P('CAM_NOCOL', cname, colname)
P('V99_CAMERAS', sorted(o.name for o in SC.objects if o.type=='CAMERA'))

# save
bpy.ops.wm.save_mainfile()
open(OUT,'w').write('\n'.join(LOG)+'\n')
P('V99_STAGE2_SAVED objects', len(SC.objects), 'meshes', len([o for o in SC.objects if o.type=='MESH']))
