import bpy, collections, re
from mathutils import Vector
OUT='/home/user/Doubao/chats/38454122521460994/out_wm/audit_v98_parts.txt'
L=[]
def P(*a):
    s=' '.join(str(x) for x in a); L.append(s); print(s,flush=True)
objs=[o for o in bpy.context.scene.objects if o.type=='MESH']
names=[o.name for o in objs]
for key,subs in [('Brackets',['Brackets']),('EaveDrips',['EaveDrips']),('Queti',['Queti']),('Guahuo',['Guahuo']),('RidgeScrolls',['RidgeScrolls']),('Chiwen',['Chiwen']),('Openings',['Openings']),('RidgeOrnaments',['RidgeOrnaments'])]:
    hs=[n for n in names if any(s.lower() in n.lower() for s in subs)]
    P(key,len(hs),hs)
# windows by collection & center
wc=collections.Counter(); wb=collections.defaultdict(list)
for o in objs:
    if 'Window' in o.name:
        for c in o.users_collection: wc[c.name]+=1
        bb=[o.matrix_world @ Vector(c) for c in o.bound_box]
        cen=[round(sum(p[i] for p in bb)/8,1) for i in range(3)]
        wb[re.sub(r'_\d+$','',o.name)].append(cen)
P('WINDOW_COLLS',dict(wc))
for k,v in wb.items():
    P('WGROUP',k,'n',len(v),'centeravg',tuple(round(sum(c[i] for c in v)/len(v),1) for i in range(3)))
# Gate names
P('GATES',[n for n in names if n.startswith('Gate_') or 'Gate' in n][:80])
# Hall door skirts etc
P('DOORITEMS',[n for n in names if re.search(r'Door|门',n) and not re.search(r'Doorway|Windows',n)][:80])
# objects tagged V88/V89 etc names maybe Bld alias
P('BLD_PREFIX',[n for n in names if n.startswith('Bld_') or n.startswith('Tower_')][:120])
# windows per building? count of Window_ objects in major coordinate zones maybe no; just list object count categories
# lotus actual categories
lots=[o.name for o in objs if re.search(r'Lotus|WaterLily|Lily|water_lily',o.name,re.I)]
P('LOTUS_CAT','total',len(lots),'sample',lots[:120])
# get dimensions per V96 patch and QFv2/ZL waterlily counts
for pref in ['V95_LotusPatch_','V96_ZLLotusPatch_','QFv2_WaterLily_','ZL_WaterLily_','AJ_Lotus_','XY_Lotus_','DC_Lotus_']:
    hs=[o for o in objs if o.name.startswith(pref)]
    P('LOTUS_GROUP',pref,len(hs),'verts',sum(len(o.data.vertices) for o in hs),'polys',sum(len(o.data.polygons) for o in hs))
# object count by prefix (non-path)
pref=collections.Counter()
for n in names:
    pref[re.split(r'[_\d]',n)[0]]+=1
P('PREFIX_TOP',pref.most_common(40))
# check hidden objects
hid=[o.name for o in bpy.context.scene.objects if o.hide_get() or o.hide_render]
P('HIDDEN_OBJS',len(hid),hid[:30])
# custom props summary on objects
props=collections.Counter()
for o in objs:
    for k in o.keys(): props[k]+=1
P('OBJ_PROPS',props.most_common(30))
open(OUT,'w').write('\n'.join(L)+'\n'); P('DONE')
