import bpy, re
OUT='/home/user/Doubao/chats/38454122521460994/out_wm/audit_v98_misc.txt'
L=[]
def P(*a):
    s=' '.join(str(x) for x in a); L.append(s); print(s,flush=True)
names=[o.name for o in bpy.context.scene.objects if o.type=='MESH']
for key in ['Pv32_Apron','Pv36_Chishou','Gate_','Boundary_','Perch','ScaleFigure','Human','Cam_','Camera','LObj','dummy','Pv39_ColumnBase','Pv42_SlimBase','Pv41_','Pv38_','Pv37_']:
    hs=[n for n in names if key.lower() in n.lower()]
    P('BUCKET',key,len(hs),hs[:30])
cols=[c.name for c in bpy.data.collections]
P('COLS_VERSIONED',len([c for c in cols if re.search(r'V\d{2}',c)]),sorted([c for c in cols if re.search(r'V\d{2}',c)]))
P('DUP_COLS',[c for c in cols if '.00' in c])
P('DUP_OBJS',[n for n in names if re.search(r'\.\d{3}$',n)][:20])
# orphan mesh datablocks & lod prop missing
me=[o for o in bpy.context.scene.objects if o.type=='MESH']
P('NO_WMLOD',len([o for o in me if 'wm_lod' not in o]),[o.name for o in me if 'wm_lod' not in o][:25])
used={o.data for o in me}; P('ORPHAN_MESH',len([m for m in bpy.data.meshes if m.users==0 and m not in used]))
# cameras
P('CAMERAS',[(o.name,tuple(round(v,2) for v in o.location)) for o in bpy.context.scene.objects if o.type=='CAMERA'])
# WaterLake
o=bpy.data.objects.get('Water_Lake'); P('WATERLAKE',len(o.data.vertices) if o else None,len(o.data.polygons) if o else None, tuple(round(d,2) for d in o.dimensions) if o else None)
# interior base mesh usage count among names Bookshelf/Couch/Screen
for sub in ['Bookshelf','Couch','Screen']:
    hs=[o for o in me if sub in o.name]
    from collections import Counter
    c=Counter(o.data.name for o in hs)
    P('FAMILY',sub,'objs',len(hs),'unique',len(c),'top',c.most_common(8))
open(OUT,'w').write('\n'.join(L)+'\n'); P('MISC_DONE')
