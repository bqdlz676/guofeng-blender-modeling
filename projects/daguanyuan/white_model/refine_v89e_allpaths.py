import bpy, bmesh, math, numpy as np
from mathutils import Vector
CLAY=bpy.data.materials.get('ClayGrey')
col_bed=bpy.data.collections.get('V89_园路连续慢床')
if col_bed is None:
    col_bed=bpy.data.collections.new('V89_园路连续慢床'); bpy.context.scene.collection.children.link(col_bed)
def world_verts(o):
    me=o.data; n=len(me.vertices)
    a=np.empty(n*3,dtype=np.float32); me.vertices.foreach_get('co',a); a=a.reshape(-1,3)
    m=np.array(o.matrix_world,dtype=np.float32); return a@m[:3,:3].T+m[:3,3]
def get_comps_pts(o):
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
    return [w[v] for v in g.values()]
def make_flat_pavers(comps):
    verts=[]; faces=[]
    for pts in comps:
        mn=pts.min(0); mx=pts.max(0)
        cx=float((mn[0]+mx[0])/2); cy=float((mn[1]+mx[1])/2); top=float(mx[2])
        dz=float(mx[2]-mn[2]); dx=float(mx[0]-mn[0]); dy=float(mx[1]-mn[1])
        q=pts[:,:2]-np.array([cx,cy],dtype=np.float32)
        cov=q.T@q; vals,vecs=np.linalg.eigh(cov)
        longv=vecs[:,int(np.argmax(vals))]
        ang=math.atan2(float(longv[1]),float(longv[0]))
        perp=np.array([-longv[1],longv[0]],dtype=np.float32)
        extent_long=float(np.ptp(q@longv)); extent_perp=float(np.ptp(q@perp))
        L=max(extent_long,0.55); W=max(0.26,min(0.44,dz*0.88)); th=0.065
        c=math.cos(ang); s=math.sin(ang); hx=W/2; hy=L/2
        corners=[(-hx,-hy),(hx,-hy),(hx,hy),(-hx,hy)]
        b=len(verts)
        for z in (top-th, top):
            for lx,ly in corners:
                verts.append((cx + lx*c - ly*s, cy + lx*s + ly*c, z))
        faces.extend([(b,b+3,b+2,b+1),(b+4,b+5,b+6,b+7),(b,b+1,b+5,b+4),(b+1,b+2,b+6,b+5),(b+2,b+3,b+7,b+6),(b+3,b,b+4,b+7)])
    return verts,faces
def make_bed(comps,name):
    verts=[]; faces=[]
    pad=0.30; h=0.16
    for pts in comps:
        mn=pts.min(0); mx=pts.max(0); top=float(mx[2])-0.02
        x0=float(mn[0])-pad; x1=float(mx[0])+pad; y0=float(mn[1])-pad; y1=float(mx[1])+pad
        b=len(verts)
        for z in (top-h, top):
            for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1)):
                verts.append((x,y,z))
        faces.extend([(b,b+3,b+2,b+1),(b+4,b+5,b+6,b+7),(b,b+1,b+5,b+4),(b+1,b+2,b+6,b+5),(b+2,b+3,b+7,b+6),(b+3,b,b+4,b+7)])
    return verts,faces
conv=[]
for o in list(bpy.context.scene.objects):
    if o.type!='MESH': continue
    nm=o.name
    if 'Path' not in nm or nm.endswith('_Bed_v89') or o.get('wm_v89c') or 'SteppingStones' in nm: continue
    nv=len(o.data.vertices)
    if nv<48: continue
    comps=get_comps_pts(o)
    ok=0; tot=0; hs=[]
    for pts in comps:
        mn=pts.min(0); mx=pts.max(0); dz=float(mx[2]-mn[2]); dx=float(mx[0]-mn[0]); dy=float(mx[1]-mn[1])
        tot+=1
        if 0.28<=dz<=0.55 and 0.45<=max(dx,dy)<=1.5 and min(dx,dy)<=0.65: ok+=1
        hs.append(dz)
    if tot==0 or ok/tot<0.8:
        print('SKIP',nm,'comps',tot,'ok',ok); continue
    # bed first from original comps
    bv,bf=make_bed(comps,nm)
    bed=bpy.data.objects.new(nm+'_Bed_v89e',None)
    bme=bpy.data.meshes.new(nm+'_Bed_v89e'); bme.from_pydata(bv,[],bf); bme.validate(); bme.update()
    bm=bmesh.new(); bm.from_mesh(bme); bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces)); bm.to_mesh(bme); bm.free()
    bme.materials.append(CLAY); bed.data=bme; col_bed.objects.link(bed)
    # convert path
    v,f=make_flat_pavers(comps)
    old=o.data
    me=bpy.data.meshes.new(nm+'_v89e_pavers'); me.from_pydata(v,[],f); me.validate(); me.update()
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces)); bm.to_mesh(me); bm.free()
    me.materials.append(CLAY)
    o.matrix_world.identity(); o.data=me
    if old.users==0: bpy.data.meshes.remove(old)
    o['wm_v89c']='flat_pavers_on_continuous_bed'
    conv.append((nm,tot))
print('CONVERTED',len(conv),conv)
print('V89E_TOTAL',len([o for o in bpy.context.scene.objects if o.type=='MESH']),sum(len(o.data.vertices) for o in bpy.context.scene.objects if o.type=='MESH'),sum(len(o.data.polygons) for o in bpy.context.scene.objects if o.type=='MESH'))
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print('V89E_SAVED')
