import bpy, bmesh, math, numpy as np
from mathutils import Vector
CLAY=bpy.data.materials.get('ClayGrey')
path_specs=['Path_EntryNorth','Path_EntrySouth','Path_LakeWest','Path_WestMain','Path_XiaoxiangDaoxiang','Path_YihongMain','Path_EastLoop','Path_HengwuBeidao','Path_HengwuCourtyardEast','Path_OuxiangAccess','EastBank_Path_YHLink','WestBank_Path_LX_AJ','EastRing_Path_S','JY_Path_EastLink','SV_Path_Lane']
def world_verts(o):
    me=o.data; n=len(me.vertices)
    a=np.empty(n*3,dtype=np.float32); me.vertices.foreach_get('co',a); a=a.reshape(-1,3)
    m=np.array(o.matrix_world,dtype=np.float32); return a@m[:3,:3].T+m[:3,3]
def get_comps(o):
    me=o.data; n=len(me.vertices); parent=list(range(n))
    def find(a):
        while parent[a]!=a:
            parent[a]=parent[parent[a]]; a=parent[a]
        return a
    ev=np.empty(len(me.edges)*2,dtype=np.int32); me.edges.foreach_get('vertices',ev)
    for i in range(0,len(ev),2):
        a,b=find(int(ev[i])),find(int(ev[i+1]))
        if a!=b: parent[b]=a
    w=world_verts(o); g={}
    for i in range(n): g.setdefault(find(i),[]).append(i)
    return [(w[v]) for v in g.values()]
verts=[]; faces=[]
def add_flat_paver(cx,cy,top,L,W,th,ang):
    # oriented flat box: L along local y? use local x=width direction, y=length direction then rotate by ang (angle of long axis from +x)
    c=math.cos(ang); s=math.sin(ang)
    hx=W/2; hy=L/2
    corners=[(-hx,-hy),(hx,-hy),(hx,hy),(-hx,hy)]
    b=len(verts)
    for z in (top-th, top):
        for lx,ly in corners:
            wx=cx + lx*c - ly*s; wy=cy + lx*s + ly*c
            verts.append((wx,wy,z))
    faces.extend([(b,b+3,b+2,b+1),(b+4,b+5,b+6,b+7),(b,b+1,b+5,b+4),(b+1,b+2,b+6,b+5),(b+2,b+3,b+7,b+6),(b+3,b,b+4,b+7)])
for pn in path_specs:
    o=bpy.data.objects.get(pn)
    if o is None: print('MISS',pn); continue
    comps=get_comps(o)
    verts=[]; faces=[]
    for pts in comps:
        mn=pts.min(0); mx=pts.max(0)
        cx=float((mn[0]+mx[0])/2); cy=float((mn[1]+mx[1])/2); top=float(mx[2])
        dz=float(mx[2]-mn[2]); dx=float(mx[0]-mn[0]); dy=float(mx[1]-mn[1])
        # PCA on xy to get long axis
        q=pts[:,:2]-np.array([cx,cy],dtype=np.float32)
        cov=q.T@q
        vals,vecs=np.linalg.eigh(cov)
        longv=vecs[:,int(np.argmax(vals))]
        ang=math.atan2(float(longv[1]),float(longv[0]))
        extent_long=float(np.ptp(q@longv))
        perp=np.array([-longv[1],longv[0]],dtype=np.float32)
        extent_perp=float(np.ptp(q@perp))
        L=max(extent_long,0.55)
        # old block height (0.39) becomes paver width, slightly under
        W=max(0.26,min(0.44,dz*0.88))
        th=0.065
        add_flat_paver(cx,cy,top,L,W,th,ang)
    # replace mesh data with world-space geometry and identity transform
    old=bpy.data.meshes.get(o.data.name)
    me=bpy.data.meshes.new(pn+'_v89_pavers')
    me.from_pydata(verts,[],faces); me.validate(); me.update()
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces)); bm.to_mesh(me); bm.free()
    me.materials.append(CLAY)
    o.matrix_world.identity()
    o.data=me
    if old and old.users==0: bpy.data.meshes.remove(old)
    o['wm_v89c']='flat_pavers_on_continuous_bed'
    print('PAVER',pn,'comps',len(comps),'verts',len(me.vertices))
# audit remaining flat pad-like objects
print('=== REMAIN WATER/PAD OBJECTS ===')
for o in bpy.context.scene.objects:
    if o.type!='MESH': continue
    nm=o.name
    if any(k in nm for k in ['Pad','Lily','Lotus','Reed','Shore']):
        w=world_verts(o)
        if len(w)==0: continue
        mn=w.min(0); mx=w.max(0)
        if mx[1] < -4 and mn[1] > -60 and abs((mn[0]+mx[0])/2) < 65:
            # skip our V89 objects
            if nm.startswith('V89_'): continue
            print('WATREM',nm,'v',len(w),'bbox',np.round(mn,2).tolist(),np.round(mx,2).tolist())
print('V89C_TOTAL',len([o for o in bpy.context.scene.objects if o.type=='MESH']),sum(len(o.data.vertices) for o in bpy.context.scene.objects if o.type=='MESH'))
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print('V89C_SAVED')
