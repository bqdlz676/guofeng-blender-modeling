import bpy, bmesh, re
from mathutils import Vector
def mesh_comps(me):
    n=len(me.vertices); adj=[[] for _ in range(n)]
    for e in me.edges:
        a,b=e.vertices; adj[a].append(b); adj[b].append(a)
    seen=[False]*n; comps=[]
    for i in range(n):
        if seen[i]: continue
        st=[i]; seen[i]=True; c=[]
        while st:
            k=st.pop(); c.append(k)
            for j in adj[k]:
                if not seen[j]: seen[j]=True; st.append(j)
        comps.append(c)
    return comps
def delete_verts(o, idxs):
    me=o.data; bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in idxs], context='VERTS')
    bm.to_mesh(me); bm.free(); me.update()
n_del=0
for o in list(bpy.context.scene.objects):
    if o.type!='MESH' or not re.match(r'^厅堂_jiangnan_\d+_Roof(\.\d+)?$', o.name): continue
    me=o.data; mw=o.matrix_world; wco=[mw@v.co for v in me.vertices]
    comps=mesh_comps(me); rem=[]
    for c in comps:
        pts=[wco[i] for i in c]
        x0=min(p.x for p in pts); x1=max(p.x for p in pts); y0=min(p.y for p in pts); y1=max(p.y for p in pts); z0=min(p.z for p in pts); z1=max(p.z for p in pts)
        dx=x1-x0; dy=y1-y0; dz=z1-z0; n=len(c)
        if 100<=n<=220 and dz>=1.0 and max(dx,dy)>=2.5 and min(dx,dy)<=1.2:
            rem.append(c)
    if rem:
        idx=[i for c in rem for i in c]
        print('BARGE',o.name,'isl',len(rem),'verts',len(idx))
        delete_verts(o, idx); n_del+=1
print('BARGE_DONE',n_del)
# report remaining small water plant objects in south water area
for o in bpy.context.scene.objects:
    if o.type!='MESH': continue
    nm=o.name
    if any(k in nm for k in ['Lotus','Pad','WLv','WaterLily','Reed','Flower','Leaf']):
        if any(k in nm for k in ['Balustrade','Boundary','Window','Wall','Roof','Floor','Ceiling']): continue
        mw=o.matrix_world
        pts=[mw@v.co for v in o.data.vertices]
        y0=min(p.y for p in pts); x0=min(p.x for p in pts); x1=max(p.x for p in pts); z1=max(p.z for p in pts)
        if y0<-24 and (x1<-11 or x0>11) and z1<1.5:
            print('WATEROBJ',nm,round(x0,1),round(x1,1),round(y0,1),len(o.data.vertices))
bpy.ops.wm.save_as_mainfile(filepath='/home/user/Doubao/chats/38454122521460994/blender-daguanyuan/daguanyuan_full_white.blend')
print('V88C_SAVED')
