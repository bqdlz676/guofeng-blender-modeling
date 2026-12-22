import bpy, numpy as np, collections, re, math, time
from mathutils import Vector
OUT='/home/user/Doubao/chats/38454122521460994/out_wm/audit_v98_part2.txt'
L=[]
def P(*a):
    s=' '.join(str(x) for x in a); L.append(s); print(s, flush=True)
mos=[o for o in bpy.context.scene.objects if o.type=='MESH']
# ---- building coverage from explicit building list ----
bases = ['楼阁_jiangnan_3','厅堂_jiangnan_4','厅堂_jiangnan_6','厅堂_jiangnan_41','厅堂_jiangnan_42','厅堂_jiangnan_45','厅堂_jiangnan_621','厅堂_jiangnan_641','厅堂_jiangnan_651','厅堂_jiangnan_671','厅堂_jiangnan_681','水榭_jiangnan_50','亭·四角_jiangnan_43','亭·四角_jiangnan_44','亭·四角_jiangnan_49','亭·四角_jiangnan_631','民居·厢房_jiangnan_622','民居·厢房_jiangnan_652','民居·厢房_jiangnan_661','民居·厢房_jiangnan_681','民居·厢房_jiangnan_682','民居·厢房_jiangnan_691','民居·厢房_jiangnan_81','茅屋_north_folk_46','茅屋_north_folk_47','茅屋_north_folk_48','茅屋_north_folk_701','门屋_大门_ming_71']
names=[o.name for o in bpy.context.scene.objects]
P('BUILDING_COVERAGE header: base | Brackets EaveDrips Queti Guahuo Openings RidgeScrolls Chiwen Roof Columns Platform Windows')
for b in bases:
    key=b.replace('·','·')
    hits=[n for n in names if n.startswith(b)]
    def has(*subs): return sum(1 for n in hits if any(s.lower() in n.lower() for s in subs))
    P('BLD',b,'|',has('Brackets'),has('EaveDrips'),has('Queti'),has('Guahuo'),has('Openings'),has('RidgeScrolls'),has('Chiwen'),has('Roof'),has('Columns'),has('Platform'),has('Window','Chuang'))
# ---- windows ----
wins=[n for n in names if 'Window' in n or '窗' in n or '隔扇' in n]
pref=collections.Counter(re.sub(r'_\d+$','',n) for n in wins)
P('WINDOWS total',len(wins),'groups',len(pref),sorted(pref.items()))
# ---- gate hardware ----
for kw in ['Knocker','Stud','MenZan','GateHardware','Hitching','上马','拴马','BaoGuShi','Door']:
    hs=[n for n in names if kw.lower() in n.lower()]
    P('GATE_KW',kw,len(hs),hs[:30])
# ---- paths ----
paths=[o for o in mos if re.search(r'(^|_)Path|Stepping|SouthEntry',o.name) or 'Path' in o.name]
P('PATHS_COUNT',len(paths))
propct=collections.Counter(str(o.get('wm_v94','-')) for o in paths)
P('PATH_TAGS',dict(propct))
rows=[]
for o in paths:
    bb=[o.matrix_world @ Vector(c) for c in o.bound_box]
    mn=[min(p[i] for p in bb) for i in range(3)]; mx=[max(p[i] for p in bb) for i in range(3)]
    rows.append((o.name,len(o.data.vertices),len(o.data.polygons),round(max(mx[i]-mn[i] for i in range(3)),1),tuple(round(v,1) for v in mn),tuple(round(v,1) for v in mx),str(o.get('wm_v94','-')),o.users_collection[0].name if o.users_collection else '-'))
for r in sorted(rows,key=lambda x:x[2]):
    if 'Bed' not in r[0]:
        P('PATH',r)
# ---- zero area objs ----
za=[]
for o in mos:
    ar=np.empty(len(o.data.polygons),dtype=np.float32); o.data.polygons.foreach_get('area',ar)
    t=int((ar<1e-12).sum())
    if t: za.append((o.name,len(o.data.polygons),t,round(float(ar.sum()),3)))
P('ZERO_AREA_OBJECTS',len(za))
for r in sorted(za,key=lambda x:-x[2]): P('ZA',r)
# ---- QS local objects around gate/yellow circle area ----
P('QS_LOCAL around x 52..62 y -12..-6')
for o in bpy.context.scene.objects:
    if o.type!='MESH': continue
    bb=[o.matrix_world @ Vector(c) for c in o.bound_box]
    mn=[min(p[i] for p in bb) for i in range(3)]; mx=[max(p[i] for p in bb) for i in range(3)]
    if mn[0] < 62 and mx[0] > 52 and mn[1] < -6 and mx[1] > -12 and mx[2] < 8:
        P('QSLOC',o.name,'v',len(o.data.vertices),'bb',tuple(round(v,2) for v in mn),tuple(round(v,2) for v in mx),'col',[c.name for c in o.users_collection])
# ---- QS pearl connected comps ----
o=bpy.data.objects.get('QSv29_Pearl')
if o:
    me=o.data; nv=len(me.vertices); parent=list(range(nv))
    def find(a):
        while parent[a]!=a:
            parent[a]=parent[parent[a]]; a=parent[a]
        return a
    for e in me.edges:
        a,b=find(e.vertices[0]),find(e.vertices[1])
        if a!=b: parent[a]=b
    roots=set(find(i) for i in range(nv))
    P('QS_PEARL_COMPONENTS',len(roots),'verts',nv,'polys',len(me.polygons))
# ---- interior furniture list ----
furn=[o for o in mos if hasattr(o,'users_collection') and any(c.name in ('Meta_InteriorV28','Meta_UniFurnV33','Spatial_YihongInterior') for c in o.users_collection)]
P('INTERIOR_COLL_OBJS',len(furn),'verts',sum(len(o.data.vertices) for o in furn))
# all objects whose name suggests furniture
fn=[o for o in mos if re.search(r'Furnish|Interior|Bookshelf|Couch|Banquet|Bed|Table|Chair|Screen|Cabinet|Desk|Shelf|Lantern',o.name)]
P('FURNISH_OBJS',len(fn),'unique_mesh',len(set(o.data.name for o in fn)))
rows=[]
for o in fn:
    if re.search(r'Bookshelf|Couch|Banquet|Table|Chair|Bed|Cabinet|Desk|Screen|Shelf',o.name):
        d=o.dimensions; rows.append((o.name,len(o.data.vertices),len(o.data.polygons),round(d.x,2),round(d.y,2),round(d.z,2),o.data.name))
for r in sorted(rows,key=lambda x:x[1])[:50]: P('FURN',r)
# ---- plants/rocks stats ----
trees=[o for o in mos if re.search(r'Tree',o.name) and 'Study' not in o.name]
willows=[o for o in mos if 'Willow' in o.name and re.search(r'Willow(Hi|Tree)|WillowHi',o.name) and 'Rock' not in o.name and 'Grass' not in o.name]
P('TREES total',len(trees),'unique_mesh',len(set(o.data.name for o in trees)),'WILLOWS total',len(willows),'unique_mesh',len(set(o.data.name for o in willows)))
rocks=[o for o in mos if re.search(r'Taihu|Rock|Boulder|Moss',o.name)]
P('ROCKS total',len(rocks),'unique_mesh',len(set(o.data.name for o in rocks)),'top',collections.Counter(o.data.name for o in rocks).most_common(15))
bamboo=[o for o in mos if 'Bamboo' in o.name]
P('BAMBOO',[(o.name,len(o.data.vertices),len(o.data.polygons),o.data.name) for o in bamboo])
lotus=[o for o in mos if re.search(r'Lotus|Lily|water_lily',o.name,re.I)]
P('LOTUS',len(lotus),'verts',sum(len(o.data.vertices) for o in lotus),'names',[(o.name,len(o.data.vertices)) for o in lotus][:5], 'rest', len(lotus)-5)
P('LOTUS_HEIGHT_RANGE', round(min((o.matrix_world @ Vector(c)).z for o in lotus for c in o.bound_box),2), round(max((o.matrix_world @ Vector(c)).z for o in lotus for c in o.bound_box),2))
# water bbox
w=bpy.data.objects.get('Water_Lake')
if w:
    bb=[w.matrix_world @ Vector(c) for c in w.bound_box]
    P('WATER_LAKE_BBOX',tuple(round(min(p[i] for p in bb),1) for i in range(3)),tuple(round(max(p[i] for p in bb),1) for i in range(3)))
# path names containing WestMain/Entry
for nm in ['Path_WestMain','Path_EntryNorth','Path_EntrySouth','Path_LakeWest','Path_EastLoop','QS_Path_Axis','QS_Path_Study']:
    hs=[n for n in names if nm in n]
    P('PATH_GROUP',nm,hs)
# all collections with duplicate-ish names
dupcols=[c.name for c in bpy.data.collections if re.search(r'\.\d{3}$',c.name)]
P('DUP_COLLECTIONS',dupcols)
# cameras + custom props
P('CAMERAS',[(o.name,tuple(round(v,1) for v in o.location)) for o in bpy.context.scene.objects if o.type=='CAMERA'])
# object counts by collection
cc=collections.Counter()
for o in mos:
    for c in o.users_collection: cc[c.name]+=1
P('COLL_TOP',cc.most_common(30))
open(OUT,'w').write('\n'.join(L)+'\n')
P('PART2_DONE',len(L))
