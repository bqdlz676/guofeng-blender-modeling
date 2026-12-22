import bpy, numpy as np, collections, json, os, re, time
T0=time.time()
OUT='/home/user/Doubao/chats/38454122521460994/out_wm/audit_v98_full.txt'
lines=[]
def P(*a):
    s=' '.join(str(x) for x in a); lines.append(s); print(s, flush=True)
scene=bpy.context.scene
objs=list(scene.objects)
mos=[o for o in objs if o.type=='MESH']
P('AUDIT_V98_TIME', time.strftime('%Y-%m-%d %H:%M:%S'))
P('AUDIT_TOTAL objects',len(objs),'meshes',len(mos))
tv=tp=te=0; empties=[]; dups=[]; mats=collections.Counter(); nouv=[]; novg=[]; badscale=[]; nan_o=[]; zeroarea=[]; negarea=0; global_min=np.array([1e30]*3); global_max=np.array([-1e30]*3)
area_tot=0.0; area_tiny=0; high_poly=[]
for o in mos:
    me=o.data
    nv=len(me.vertices); nf=len(me.polygons); tv+=nv; tp+=nf
    if nv==0 or nf==0: empties.append((o.name,nv,nf))
    if re.search(r'\.\d{3}$',o.name): dups.append(o.name)
    for s in o.material_slots:
        mats[s.material.name if s.material else 'NONE']+=1
    if not me.uv_layers: nouv.append(o.name)
    if len(o.vertex_groups)==0: novg.append(o.name)
    sc=o.matrix_world.to_scale()
    if abs(sc.x)<1e-6 or abs(sc.y)<1e-6 or abs(sc.z)<1e-6 or sc.x<0 or sc.y<0 or sc.z<0: badscale.append((o.name,tuple(round(v,3) for v in sc)))
    # arrays
    a=np.empty(nv*3,dtype=np.float32)
    me.vertices.foreach_get('co',a); a=a.reshape(-1,3)
    if not np.isfinite(a).all(): nan_o.append(o.name)
    # world bbox from local bbox via matrix world on corners is enough for finite stats; but global extents from local*matrix not accurate; use bound_box transformed
    if nv:
        bb=np.empty(len(me.vertices)*0,dtype=np.float32)
    ar=np.empty(nf,dtype=np.float32)
    me.polygons.foreach_get('area',ar)
    if not np.isfinite(ar).all(): nan_o.append(o.name+':area')
    tiny=int((ar<1e-12).sum())
    if tiny: area_tiny+=tiny; zeroarea.append((o.name,nf,tiny))
    if nf>200000: high_poly.append((o.name,nf,nv))
    area_tot+=float(ar.sum())
P('AUDIT_GEOM verts',tv,'polys',tp,'total_area_m2',round(area_tot,1))
P('AUDIT_EMPTY',len(empties),empties[:30])
P('AUDIT_DOTSUFFIX',len(dups),dups[:30])
P('AUDIT_MATERIALS',dict(mats))
P('AUDIT_NO_UV',len(nouv),nouv[:25])
P('AUDIT_NO_VG',len(novg),novg[:25])
P('AUDIT_BAD_SCALE',len(badscale),badscale[:15])
P('AUDIT_NONFINITE',len(nan_o),nan_o[:20])
P('AUDIT_TINY_AREA_FACES',area_tiny,'objs',len(zeroarea),'top',sorted(zeroarea,key=lambda x:-x[2])[:15])
P('AUDIT_HIGH_POLY',sorted(high_poly,key=lambda x:-x[1])[:15])

# collections
cols=list(bpy.data.collections)
empty_cols=[c.name for c in cols if len(c.objects)==0 and len(c.children)==0]
ver_cols=[c.name for c in cols if re.search(r'(V\d{2}|V29|V27|V28|V30|V31|V32|V33|V34|V35|V36|V37|V38|V39|V41|V42|V44|V89)',c.name)]
P('AUDIT_COLLECTIONS',len(cols),'empty',len(empty_cols),empty_cols)
P('AUDIT_VERSIONED_COLS',len(ver_cols),ver_cols)
P('AUDIT_TOP_COLLECTIONS',[(c.name,len(c.all_objects)) for c in scene.collection.children])
# mesh datablocks and shared
mds=collections.Counter()
for o in mos: mds[o.data.name]+=1
P('AUDIT_MESH_DATABLOCKS',len(bpy.data.meshes),'used',len(mds),'shared_users',sum(v for v in mds.values() if v>1),'top',mds.most_common(15))

# buckets
def hasword(n,ws): return any(w.lower() in n.lower() for w in ws)
kw={
 'Window':['Window','窗','隔扇','Door'],
 'Lotus':['Lotus','Pad','荷','water_lily'],
 'Tree':['Tree','树'],
 'Willow':['Willow','柳'],
 'Bamboo':['Bamboo','竹'],
 'BambooBlossom':['Blossom','花'],
 'Rock':['Taihu','Rock','Boulder','Moss','石'],
 'Shore':['Shore'],
 'Path':['Path','Stepping'],
 'Pave':['Pave','LandingSlab'],
 'Bridge':['Bridge','桥'],
 'Interior':['Interior','Furnish','Couch','Bookshelf','Banquet','Screen','Table','Chair','Bed','Cabinet'],
 'Roof':['Roof','Chiwen','Eave','Ridge','Tile','瓦'],
 'Brackets':['Brackets','Queti','Guahuo','Dougong'],
 'Gate':['Gate','Door','Knocker','Stud','MenZan'],
 'Archway':['Archway'],
}
for k,ws in kw.items():
    sel=[o.name for o in mos if hasword(o.name,ws)]
    P('AUDIT_BUCKET',k,len(sel),'sample',sel[:12])

# building coverage
roofs=[o.name for o in mos if o.name.endswith('_Roof') or '_Roof_' in o.name or o.name.endswith('_RoofEast')]
base_set=set()
for n in objs:
    n=re.sub(r'_(Brackets|EaveDrips|Queti|Guahuo|Openings|Roof|RoofEast|RoofWest|RoofMain|Columns|Platform|Stairs|Doors|Doorway|Chuang|Beams|RidgeScrolls|Chiwen|Windows|Wall|Base).*$','',n.name)
    if any(k in n for k in ['厅堂_','民居·厢房_','茅屋_','亭·四角_','楼阁_','门屋_','水榭_','游廊_','廊_']):
        base_set.add(n)
P('AUDIT_BUILDING_BASES',len(base_set),sorted(base_set))
for suf in ['Brackets','EaveDrips','Queti','Guahuo','Openings','RidgeScrolls','Chiwen','Roof','RoofEast','RoofWest','RoofMain','Platform','Columns']:
    hit=[o.name for o in mos if suf.lower() in o.name.lower()]
    P('AUDIT_SUFFIX',suf,len(hit))

# specific objects
for n in ['QSv29_Pearl','QS_Gate_0_S','EastGate_Path','EastGate_Path_Bed_v89f','Path_WestMain','Path_WestMain_Bed_v94','Path_WestMain_Bed_v89','Path_EntryNorth','Path_EntrySouth','Path_LakeWest','Path_EastLoop','QS_Path_Axis','QS_Path_Study','LC_Path_Axis','TB_Path_Axis','NX_Path_Axis','AJ_Path_In','AJ_Path_Gate','LX_Path_In','FL_Path_Main','SouthEntry_Path','EastGate_Path_Bed_v94','V95_LotusPatch_00','V95_LotusPatch_01','V95_LotusPatch_15','ZL_Lotus_0','QS_Wall_E0_Lattice_v88','QS_Wall_S0_Lattice_v88','QS_Wall_S1_Lattice_v88']:
    o=bpy.data.objects.get(n)
    if not o: P('OBJ_MISSING',n); continue
    if o.type=='MESH':
        bb=[o.matrix_world @ __import__('mathutils').Vector(c) for c in o.bound_box]
        mn=[round(min(p[i] for p in bb),2) for i in range(3)]; mx=[round(max(p[i] for p in bb),2) for i in range(3)]
        P('OBJ',n,'verts',len(o.data.vertices),'polys',len(o.data.polygons),'bbox',mn,mx,'col',[c.name for c in o.users_collection],'hide',o.hide_get(),o.hide_render)
    else: P('OBJ',n,o.type)

# lotus stats
lotus=[o for o in mos if hasword(o.name,['Lotus','water_lily','LilyPad','Pad_'])]
P('AUDIT_LOTUS objects',len(lotus),'verts',sum(len(o.data.vertices) for o in lotus),'polys',sum(len(o.data.polygons) for o in lotus))
for o in [o for o in lotus if 'V95_LotusPatch' in o.name][:3]:
    bb=[o.matrix_world @ __import__('mathutils').Vector(c) for c in o.bound_box]
    mn=[round(min(p[i] for p in bb),2) for i in range(3)]; mx=[round(max(p[i] for p in bb),2) for i in range(3)]
    P('LOTUS_PATCH',o.name,'v',len(o.data.vertices),'bb',mn,mx)

# tree names/data
trees=[o for o in mos if re.search(r'Tree|Willow',o.name)]
tm=collections.defaultdict(collections.Counter)
for o in trees:
    sp=re.sub(r'^.*?(Tree_|Willow|WillowHi)[^_]*',r'\1',o.name) if False else o.name.split('_')[-1]
    tm[sp][o.data.name]+=1
# simpler list unique pairs
pairs=collections.Counter((o.data.name, len([x for x in trees if x.data.name==o.data.name])) for o in trees)
# species prefix summary
def spname(n):
    for k in ['Apricot','Peach','Plum','Crabapple','Pear','Persimmon','Maple','Ginkgo','Wutong','Locust','Pine','Cypress','Elm','Willow','Tree']:
        if k in n: return k
    return 'Other'
spm=collections.defaultdict(set)
for o in trees: spm[spname(o.name)].add(o.data.name)
P('AUDIT_TREES objects',len(trees),'datablocks',len(set(o.data.name for o in trees)),'species->data', {k:sorted(v) for k,v in spm.items()})

# cameras / markers
cams=[o.name for o in objs if o.type=='CAMERA']
P('AUDIT_CAMERAS',cams)
P('AUDIT_RENDER_ENGINE',scene.render.engine,'res',scene.render.resolution_x,scene.render.resolution_y)
# all collections names
P('AUDIT_COLLECTION_NAMES',sorted([c.name for c in cols]))
# top object names by verts
big=sorted(mos,key=lambda o:-len(o.data.vertices))[:25]
P('AUDIT_BIG_OBJS',[(o.name,len(o.data.vertices),len(o.data.polygons),o.data.name) for o in big])
open(OUT,'w').write('\n'.join(lines)+'\n')
P('AUDIT_WROTE',OUT,'ellapsed',round(time.time()-T0,1))
