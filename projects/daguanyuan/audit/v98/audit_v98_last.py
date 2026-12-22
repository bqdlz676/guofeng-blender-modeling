import bpy
OUT='/home/user/Doubao/chats/38454122521460994/out_wm/audit_v98_last.txt'
L=[]
def P(*a):
    s=' '.join(str(x) for x in a); L.append(s); print(s,flush=True)
objs=[o for o in bpy.context.scene.objects if o.type=='MESH']
P('NO_TAG_PATHS',[o.name for o in objs if o.name.startswith('Path_') or 'Path' in o.name and o.name not in ('x',)][:0])
P('PATHS_NO_V94',[(o.name,'wm_v94' in o, len(o.data.polygons)) for o in objs if ('Path' in o.name or 'path' in o.name or o.name.startswith('Pv44_')) and 'wm_v94' not in o])
for n in ['WM88_Causeway_Body','WM88_Causeway_Paving','WM88_Causeway_ImperialWay','WM88_Causeway_Balustrade']:
    o=bpy.data.objects.get(n)
    if o:
        P('WM88',n,'v',len(o.data.vertices),'p',len(o.data.polygons),'dims',tuple(round(x,2) for x in o.dimensions),'props',{k:o[k] for k in o.keys() if k not in ('_RNA_UI',)})
# search names with Bridge/Imperial/Ros
P('ROUNDELS',[o.name for o in objs if any(k in o.name for k in ['Rosette','Roset','Medallion','Medalion','Roundel','Imperial','Drum','Disk','Caisson'])])
# instancing counts for WM88
for n in ['WM88_Causeway_Paving','WM88_Causeway_ImperialWay']:
    o=bpy.data.objects.get(n)
    if o: P('WM88_CONN',n,'verts',len(o.data.vertices),'polys',len(o.data.polygons))
# find mesh with repeated round objects near causeway center x~0, y -20..0
# list nearby objects by bbox center in region x(-1.5,1.5) y(-25,0) z(0,2)
from mathutils import Vector
near=[]
for o in objs:
    if o.name.startswith(('WM88','Bridge','Path_Entry','Pv')) or 'Ros' in o.name:
        bb=[o.matrix_world @ Vector(c) for c in o.bound_box]
        cx=sum(p.x for p in bb)/8; cy=sum(p.y for p in bb)/8; cz=sum(p.z for p in bb)/8
        if abs(cx)<2.5 and -25<cy<0: near.append((o.name,round(cx,1),round(cy,1),round(cz,2),len(o.data.polygons)))
P('CAUSEWAY_NEAR',near[:50])
open(OUT,'w').write('\n'.join(L)+'\n'); P('LAST_DONE')
