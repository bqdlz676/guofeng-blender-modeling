# v99 C02: wing 681/682 EaveDrips, Pv39_ColumnBase, Queti; wing 81 Chiwen
import bpy, bmesh, math, numpy as np
from mathutils import Vector
SC=bpy.context.scene; CLAY=bpy.data.materials.get('ClayGrey')
def mesh_from(name, verts, faces, smooth=False):
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.validate(); me.update()
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces)); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth=smooth
    if CLAY: me.materials.append(CLAY)
    return me
def uv_vg(ob):
    me=ob.data
    if len(me.uv_layers)==0 and len(me.polygons)>0:
        uv=me.uv_layers.new(name='UVMap')
        for poly in me.polygons:
            n=poly.normal; ax=max(range(3),key=lambda i:abs(n[i]))
            for li in poly.loop_indices:
                co=me.vertices[me.loops[li].vertex_index].co
                if ax==0: uv.data[li].uv=(co.y*.5,co.z*.5)
                elif ax==1: uv.data[li].uv=(co.x*.5,co.z*.5)
                else: uv.data[li].uv=(co.x*.5,co.y*.5)
    if len(ob.vertex_groups)==0:
        vg=ob.vertex_groups.new(name='WM_All'); vg.add(list(range(len(me.vertices))),1.0,'REPLACE')
    ob['wm_material_slot']='ClayGrey'; ob['wm_lod']=1.0; ob['wm_gen']='v99'
def getbb(o_or_name):
    o=bpy.data.objects.get(o_or_name) if isinstance(o_or_name,str) else o_or_name
    if o is None: return None
    pts=[o.matrix_world @ Vector(c) for c in o.bound_box]
    return Vector((min(p.x for p in pts),min(p.y for p in pts),min(p.z for p in pts))), Vector((max(p.x for p in pts),max(p.y for p in pts),max(p.z for p in pts)))
def col_of(o): return o.users_collection[0] if o and o.users_collection else SC.collection
def add_boxv(verts,faces,x0,x1,y0,y1,z0,z1):
    b=len(verts); verts += [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
    faces += [(b,b+1,b+2,b+3),(b+7,b+6,b+5,b+4),(b,b+4,b+5,b+1),(b+1,b+5,b+6,b+2),(b+2,b+6,b+7,b+3),(b+3,b+7,b+4,b)]

def build_eave_drips(wing, roofname, refname):
    ref=bpy.data.objects.get(refname); roof=bpy.data.objects.get(roofname)
    if roof is None: print('C02_NO_ROOF',wing); return
    mn,mx=getbb(roof); zmin=mn.z
    # roofs 681/682 ridge along y, long eave edges at x=mn.x (west) and x=mx.x (east)
    verts=[]; faces=[]; n=0
    for side in (-1,1):
        xe=(mn.x-0.025 if side<0 else mx.x+0.025)
        y0=mn.y+0.08; y1=mx.y-0.08; cnt=max(8,int((y1-y0)/0.17)+1)
        for k in range(cnt):
            yc=y0+(y1-y0)*(k+0.5)/cnt; rad=0.058; zc=zmin+0.005
            # semicircular drip plate in YZ plane (facing outward x), thickness 0.035
            b=len(verts); seg=6
            for ix in (xe-0.018, xe+0.018):
                verts.append((ix,yc-rad,zc+0.045)) # top-left
                verts.append((ix,yc+rad,zc+0.045)) # top-right
                for s in range(seg+1):
                    ang=math.pi*(s/seg)  # lower half
                    verts.append((ix,yc+rad*math.cos(ang), zc+0.045-rad*math.sin(ang)))
            # faces: front/back fan
            cntv=2+seg+1
            for ixbase in (b, b+cntv):
                for s in range(seg):
                    faces.append((ixbase, ixbase+1+s, ixbase+2+s))
            # rim quads front-back perimeter
            per=[0,2]+[2+s for s in range(1,seg+1)]+[1]
            loop=[(0,2)]+[(2+s,3+s) for s in range(seg)]+[(1+seg+1,1)]
            # simpler side walls for top edge and arc
            faces.append((b,b+1,b+cntv+1,b+cntv))
            for s in range(seg+1):
                a1=b+2+s; a2=b+cntv+2+s
                if s<seg:
                    faces.append((a1,a1+1,a2+1,a2))
            # top connector into roof
            add_boxv(verts,faces,xe-0.03,xe+0.03,yc-0.04,yc+0.04,zc+0.03,zc+0.12)
            n+=1
    me=mesh_from('民居·厢房_jiangnan_%d_EaveDrips_v99'%wing, verts, faces, smooth=False)
    ob=bpy.data.objects.new('民居·厢房_jiangnan_%d_EaveDrips'%wing, me); col_of(ref).objects.link(ob)
    uv_vg(ob); ob['wm_v99']='c02_eave_drips_rebuilt'; ob['wm_source']='procedural eave drip from Roof bbox'
    print('C02_DRIPS', wing, 'drops', n, 'verts', len(verts))

for wing,roofname in [(681,'民居·厢房_jiangnan_681_Roof'),(682,'民居·厢房_jiangnan_682_Roof')]:
    if bpy.data.objects.get('民居·厢房_jiangnan_%d_EaveDrips'%wing) is None:
        build_eave_drips(wing,roofname,'民居·厢房_jiangnan_622_EaveDrips')

def comps_of(me):
    bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); seen=set(); out=[]
    for v in bm.verts:
        if v.index in seen: continue
        st=[v]; seen.add(v.index); comp=[]
        while st:
            cur=st.pop(); comp.append((cur.co.x, cur.co.y, cur.co.z))
            for e in cur.link_edges:
                nb=e.other_vert(cur)
                if nb.index not in seen: seen.add(nb.index); st.append(nb)
        out.append(comp)
    bm.free(); return out

def build_colbases(wing):
    cname='民居·厢房_jiangnan_%d_Columns'%wing; cols=bpy.data.objects.get(cname)
    if cols is None: print('C02_NO_COLS',wing); return
    comps=comps_of(cols.data); mw=np.array(cols.matrix_world)
    pts=[]
    for comp in comps:
        cs=np.array(comp, dtype=np.float64)
        w=cs@mw[:3,:3].T+mw[:3,3]
        mn=w.min(0); mx=w.max(0); pts.append((mn,mx,len(comp)))
    # columns should be tall comps (height > 1.2m)
    tall=[p for p in pts if p[1][2]-p[0][2]>1.2]
    print('C02_COLS', wing, 'comps', len(pts), 'tall', len(tall), [(round((p[0][0]+p[1][0])/2,2),round((p[0][1]+p[1][1])/2,2),round(p[0][2],2),round(p[1][2]-p[0][2],2)) for p in tall[:12]])
    verts=[]; faces=[]
    for mn,mx,_ in tall:
        cx=(mn[0]+mx[0])/2; cy=(mn[1]+mx[1])/2; zb=mn[2]; w=max(mx[0]-mn[0], mx[1]-mn[1]); r=max(0.16, w*0.62); h=0.18; sides=12
        # square plinth + 12-sided drum with bead
        add_boxv(verts,faces,cx-r*1.25,cx+r*1.25,cy-r*1.25,cy+r*1.25,zb,zb+0.055)
        rings=[(zb+0.055, r*1.10),(zb+0.055+0.085, r*1.0),(zb+0.055+0.105, r*1.13),(zb+0.055+0.125, r*1.13)]
        base=len(verts)
        for zz,rr in rings:
            for s in range(sides):
                a=2*math.pi*s/sides; verts.append((cx+rr*math.cos(a),cy+rr*math.sin(a),zz))
        for ri in range(len(rings)-1):
            for s in range(sides):
                a=base+ri*sides+s; b=base+ri*sides+(s+1)%sides; c=b+sides; d=a+sides; faces.append((a,b,c,d))
        faces.append(tuple(base+(len(rings)-1)*sides+s for s in range(sides)))
    nm='Pv39_ColumnBase_民居_厢房_jiangnan_%d'%wing
    if bpy.data.objects.get(nm) is not None: print('C02_EXISTS',nm); return
    me=mesh_from(nm+'_v99', verts, faces, smooth=True)
    ob=bpy.data.objects.new(nm, me); col_of(bpy.data.objects.get('Pv39_ColumnBase_民居_厢房_jiangnan_622')).objects.link(ob)
    uv_vg(ob); ob['wm_v99']='c02_columnbases_rebuilt'; ob['wm_source']='procedural from Columns comps'
    print('C02_PV39', wing, 'bases', len(tall), 'verts', len(verts))
for wing in (681,682):
    if bpy.data.objects.get('Pv39_ColumnBase_民居_厢房_jiangnan_%d'%wing) is None:
        build_colbases(wing)

def build_queti(wing):
    bname='民居·厢房_jiangnan_%d_Beams'%wing; beams=bpy.data.objects.get(bname)
    if beams is None: print('C02_NO_BEAM',wing); return
    mn,mx=getbb(beams); verts=[]; faces=[]; xc=(mn.x+mx.x)/2; ztop=mn.z+0.02; y0=mn.y+0.15; y1=mx.y-0.15; n=0
    stations=[y0+0.18, y0+(y1-y0)*0.34, y0+(y1-y0)*0.66, y1-0.18]
    for yc in stations:
        for sx in (-1,1):
            x0=xc+sx*0.17; x1=xc+sx*0.235
            # stepped cloud bracket profile in YZ (like 雀替): top wider, step down to narrower foot
            prof=[(-0.23,0.0),(0.23,0.0),(0.23,-0.06),(0.11,-0.08),(0.15,-0.14),(0.07,-0.17),(0.09,-0.24),(-0.09,-0.24),(-0.07,-0.17),(-0.15,-0.14),(-0.11,-0.08),(-0.23,-0.06)]
            b=len(verts)
            for xx in (x0,x1):
                for dy,dz in prof: verts.append((xx,yc+dy,ztop+dz))
            m=len(prof)
            # side caps front/back triangulate fan via ngon
            faces.append(tuple(b+i for i in range(m))); faces.append(tuple(b+m+i for i in reversed(range(m))))
            for i in range(m):
                j=(i+1)%m; faces.append((b+i,b+j,b+m+j,b+m+i))
            n+=1
    nm='民居·厢房_jiangnan_%d_Queti'%wing
    if bpy.data.objects.get(nm) is not None: print('C02_EXISTS',nm); return
    me=mesh_from(nm+'_v99', verts, faces, smooth=False); ob=bpy.data.objects.new(nm, me)
    col_of(bpy.data.objects.get('民居·厢房_jiangnan_622_Queti')).objects.link(ob); uv_vg(ob)
    ob['wm_v99']='c02_queti_rebuilt'; ob['wm_source']='procedural cloud bracket from Beams bbox'
    print('C02_QUETI', wing, 'brackets', n, 'verts', len(verts))
for wing in (681,682):
    if bpy.data.objects.get('民居·厢房_jiangnan_%d_Queti'%wing) is None:
        build_queti(wing)

# wing 81 Chiwen clone from 622 rotated to long ridge along Y
nm='民居·厢房_jiangnan_81_Roof_Chiwen_v88'
if bpy.data.objects.get(nm) is None:
    src=bpy.data.objects.get('民居·厢房_jiangnan_622_Roof_Chiwen_v88'); roof_src=bpy.data.objects.get('民居·厢房_jiangnan_622_Roof')
    roof_dst=bpy.data.objects.get('民居·厢房_jiangnan_81_Roof')
    smn,smx=getbb(src); srmn,srmx=getbb(roof_src); dmn,dmx=getbb(roof_dst)
    # source ridge along X; rotate 90 deg to target ridge along Y; center lateral on target roof center x
    scx=(smn.x+smx.x)/2; scy=(smn.y+smx.y)/2; scz=(srmx.z) # compute relative to source roof top
    verts=[]; faces=[]
    me=src.data; Sm=np.array(src.matrix_world)
    X=np.empty(len(me.vertices)*3, dtype=np.float32); me.vertices.foreach_get('co',X); X=X.reshape(-1,3)@Sm[:3,:3].T+Sm[:3,3]
    # rotate (x,y) around center: x'=-dy*scaleY, y'=dx*scaleX
    scaleLen=(dmx.y-dmn.y+0.50)/(smx.x-smn.x); scaleWid=(dmx.x-dmn.x+0.50)/(smx.y-smn.y)
    cx=(dmn.x+dmx.x)/2; cy=(dmn.y+dmx.y)/2; toff=dmx.z-srmx.z
    W=np.empty_like(X)
    W[:,0]=cx-(X[:,1]-scy)*scaleWid; W[:,1]=cy+(X[:,0]-scx)*scaleLen; W[:,2]=X[:,2]+toff
    f0=np.empty(len(me.polygons), dtype=np.int32)
    # copy faces via loops
    ls=np.empty(len(me.polygons), dtype=np.int32); lt=np.empty(len(me.polygons), dtype=np.int32)
    me.polygons.foreach_get('loop_start', ls); me.polygons.foreach_get('loop_total', lt)
    lv=np.empty(len(me.loops), dtype=np.int32); me.loops.foreach_get('vertex_index', lv)
    for i in range(len(ls)):
        s=ls[i]; n=lt[i]; faces.append(tuple(int(lv[s+k]) for k in range(n)))
    me2=mesh_from(nm+'_mesh', [tuple(p) for p in W], faces, smooth=True)
    ob=bpy.data.objects.new(nm, me2); col_of(src).objects.link(ob); uv_vg(ob)
    ob['wm_v99']='c02_chiwen_cloned_from_622'; ob['wm_source']='derived from 622 Chiwen'
    print('C02_CHIWEN81', len(W), 'faces', len(faces), 'src_roof', [round(x,2) for x in srmx], 'dst_roof', [round(x,2) for x in dmx])
bpy.ops.wm.save_mainfile()
print('C02_SAVED objects', len(SC.objects), 'meshes', len([o for o in SC.objects if o.type=='MESH']))
