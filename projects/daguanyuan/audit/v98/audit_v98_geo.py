import bpy, numpy as np, collections
from mathutils import Vector
OUT='/home/user/Doubao/chats/38454122521460994/out_wm/audit_v98_geo.txt'
L=[]
def P(*a):
    s=' '.join(str(x) for x in a); L.append(s); print(s,flush=True)
def comps(o):
    me=o.data; nv=len(me.vertices); par=list(range(nv))
    def find(a):
        while par[a]!=a: par[a]=par[par[a]]; a=par[a]
        return a
    for e in me.edges:
        a,b=find(e.vertices[0]),find(e.vertices[1])
        if a!=b: par[a]=b
    d=collections.defaultdict(list)
    for i in range(nv): d[find(i)].append(i)
    mw=o.matrix_world
    cs=[]
    for root,vs in d.items():
        pts=[mw @ me.vertices[i].co for i in vs]
        mn=[min(p[k] for p in pts) for k in range(3)]; mx=[max(p[k] for p in pts) for k in range(3)]
        cs.append((mn,mx,len(vs)))
    return cs
for nm in ['Path_WestMain','Path_Huazhong','QS_Path_Axis','QS_Path_Study','Path_EntryNorth']:
    o=bpy.data.objects.get(nm)
    if not o: P('MISSING',nm); continue
    cs=comps(o)
    P('COMP',nm,'islands',len(cs))
    # print centers of first/some sorted along largest axis
    ctr=[(round((a[0]+b[0])/2,1),round((a[1]+b[1])/2,1),round((a[2]+b[2])/2,2),len(cs)) for a,b,_ in cs]
    # actually include verts count separately
    ctr2=[]
    for a,b,nv in cs: ctr2.append((round((a[0]+b[0])/2,1),round((a[1]+b[1])/2,1),round((a[2]+b[2])/2,2),nv))
    if len(ctr2)<=70:
        ctr2.sort()
        P('ISLAND_CTRS',ctr2)
    # gap stats between sorted centers along dominant axis
    arr=np.array([(c[0],c[1]) for c in ctr2])
    if len(arr)>1:
        dim=0 if (arr[:,0].max()-arr[:,0].min())>(arr[:,1].max()-arr[:,1].min()) else 1
        s=np.sort(arr[:,dim]); gaps=np.diff(s)
        P('ISLAND_AXIS',dim,'range',round(float(s.max()-s.min()),1),'max_gap',round(float(gaps.max()),1),'median_gap',round(float(np.median(gaps)),2),'n',len(s))
# gate bboxes
for nm in ['Boundary_Gate_East','Boundary_WaterGate','Boundary_Gate_North','Boundary_Gate_SouthWest','Boundary_Gate_West','Boundary_CornerGate_SE','Boundary_CornerGate_SW','Entry_GatePodium','门屋/大门_ming_71_Roof','QS_Gate_0_S','QSv29_Pearl','Pv32_QS_ApronKerb']:
    o=bpy.data.objects.get(nm)
    if not o: P('NOBJ',nm); continue
    bb=[o.matrix_world @ Vector(c) for c in o.bound_box]
    mn=tuple(round(min(p[i] for p in bb),2) for i in range(3)); mx=tuple(round(max(p[i] for p in bb),2) for i in range(3))
    P('BBOX',nm,mn,mx,'v',len(o.data.vertices) if o.type=='MESH' else '-')
# interiors per group collection count
for cname in ['Spatial_YihongInterior','Meta_InteriorV28','Meta_UniFurnV33']:
    c=bpy.data.collections.get(cname)
    if c: P('COL_INT',cname,len(c.all_objects),sum(len(o.data.vertices) for o in c.all_objects if o.type=='MESH'))
# GB interior counts
for c in bpy.data.collections:
    if c.name.startswith('GB_'):
        ins=[o for o in c.all_objects if 'Interior' in o.name or 'Furnish' in o.name or 'Furn' in o.name]
        if ins: P('GB_INTERIOR',c.name,len(ins),sum(len(o.data.vertices) for o in ins if o.type=='MESH'))
# check names for interior objects across scene count
P('INT_OBJS',len([o for o in bpy.context.scene.objects if o.type=='MESH' and ('Interior' in o.name or 'Furnish' in o.name)]))
open(OUT,'w').write('\n'.join(L)+'\n'); P('GEO_DONE')
