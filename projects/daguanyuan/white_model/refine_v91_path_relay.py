import bpy, bmesh, math, numpy as np
from mathutils import Vector
CLAY=bpy.data.materials.get('ClayGrey')
col_bed=bpy.data.collections.get('V89_园路连续慢床')
CELL=0.05
def world_verts(o):
    me=o.data; n=len(me.vertices)
    a=np.empty(n*3,dtype=np.float32); me.vertices.foreach_get('co',a); a=a.reshape(-1,3)
    m=np.array(o.matrix_world,dtype=np.float32); return a@m[:3,:3].T+m[:3,3]
def extract_boxes(o):
    w=world_verts(o); nb=len(w)//8
    w=w[:nb*8].reshape(nb,8,3)
    bot=w[:,:4,:]; top=w[:,4:,:]
    cen=(bot.mean(1)+top.mean(1))/2
    u=(top[:,1,:2]-top[:,0,:2])/2          # half width vector
    v=(top[:,2,:2]-top[:,1,:2])/2          # half length vector
    tz=top[:,:,2].mean(1)
    return cen,u,v,tz
def build_paver_boxes(items):
    # items: list of (cx,cy,top, ang, hw, hl)
    verts=[]; faces=[]
    for cx,cy,top,ang,hw,hl in items:
        c=math.cos(ang); s=math.sin(ang)
        cs=[(-hw,-hl),(hw,-hl),(hw,hl),(-hw,hl)]
        b=len(verts)
        for z in (top-0.065, top):
            for lx,ly in cs:
                verts.append((cx+lx*c-ly*s, cy+lx*s+ly*c, z))
        faces.extend([(b,b+3,b+2,b+1),(b+4,b+5,b+6,b+7),(b,b+1,b+5,b+4),(b+1,b+2,b+6,b+5),(b+2,b+3,b+7,b+6),(b+3,b,b+4,b+7)])
    return verts,faces
def mesh_from(name,verts,faces,recalc=True):
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.validate(); me.update()
    if recalc:
        bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces)); bm.to_mesh(me); bm.free()
    me.materials.append(CLAY); return me

stat=[]; skipped=[]
for o in list(bpy.context.scene.objects):
    if o.type!='MESH' or not o.get('wm_v89c') or o.get('wm_v91'): continue
    nm=o.name
    if nm in ('EastBank_Path_YHLink','JY_Path_EastLink'):
        skipped.append((nm,'keep_orig_dense')); continue
    cen,u,v,tz=extract_boxes(o)
    nb=len(cen)
    ang=np.arctan2(v[:,1],v[:,0]); L2=np.hypot(v[:,0],v[:,1])*2; W2=np.hypot(u[:,0],u[:,1])*2
    # dominant long-axis direction (double-angle mean)
    c2=float(np.cos(2*ang).mean()); s2=float(np.sin(2*ang).mean())
    phi=math.atan2(s2,c2)/2.0
    a=math.cos(phi); b=math.sin(phi)
    pa=cen[:,0]*a+cen[:,1]*b; pb=-cen[:,0]*b+cen[:,1]*a
    span_a=float(pa.max()-pa.min()); span_b=float(pb.max()-pb.min())
    if nb<8 or (nb>30 and span_b>0.80*span_a):
        skipped.append((nm,nb,round(span_b/max(span_a,1e-6),2))); continue
    # rasterize original footprint mask in (a,b) frame, cell 0.05
    am=pa.min()-0.6; bm_=pb.min()-0.6
    na=int(math.ceil((span_a+1.2)/CELL))+1; nbm=int(math.ceil((span_b+1.2)/CELL))+1
    mask=np.zeros((na,nbm),dtype=bool); zmap=np.zeros((na,nbm),dtype=np.float32)
    for i in range(nb):
        c=math.cos(ang[i]); s=math.sin(ang[i]); hw=W2[i]/2; hl=L2[i]/2
        R=max(hw,hl)+CELL
        ia0=max(0,int((pa[i]-R-am)//CELL)); ia1=min(na-1,int((pa[i]+R-am)//CELL)+1)
        ib0=max(0,int((pb[i]-R-bm_)//CELL)); ib1=min(nbm-1,int((pb[i]+R-bm_)//CELL)+1)
        ga=(np.arange(ia0,ia1+1)+0.5)*CELL+am-pa[i]; gb=(np.arange(ib0,ib1+1)+0.5)*CELL+bm_-pb[i]
        du=ga[:,None]*c+gb[None,:]*s; dv=-ga[:,None]*s+gb[None,:]*c
        ins=(np.abs(du)<=hw)&(np.abs(dv)<=hl)
        mask[ia0:ia1+1,ib0:ib1+1]|=ins
        zmap[ia0:ia1+1,ib0:ib1+1]=np.where(ins,tz[i],zmap[ia0:ia1+1,ib0:ib1+1])
    # running-bond re-lay along a
    ROWh=0.36; SL=0.63; HW=0.165; HL=0.295
    items=[]; nrow=int((span_b+0.5)//ROWh)+2; b0=pb.min()-0.1
    offv=0.14
    for r in range(nrow):
        tb=b0+r*ROWh+ROWh/2
        if tb<pb.min()-0.05 or tb>pb.max()+0.05: continue
        shift=(r%2)*SL/2.0
        sa0=pa.min()-SL+shift
        ns=int((span_a+2*SL)//SL)+1
        for k in range(ns):
            ta=sa0+k*SL+SL/2
            if ta<pa.min()-0.1 or ta>pa.max()+0.1: continue
            # sample 5x3 interior points in the paver rect (in a,b coords)
            fa=(np.linspace(-0.86,0.86,5)*HL)[:,None]+ta
            fb=(np.linspace(-0.86,0.86,3)*HW)[None,:]+tb
            ii=np.round((fa-am)/CELL-0.5).astype(int); jj=np.round((fb-bm_)/CELL-0.5).astype(int)
            ok=(ii>=0)&(ii<na)&(jj>=0)&(jj<nbm)
            ii2=np.clip(ii,0,na-1); jj2=np.clip(jj,0,nbm-1)
            cov=mask[ii2,jj2]&ok
            frac=cov.mean()
            if frac<0.58: continue
            zs=zmap[ii2,jj2][cov]; zt=float(np.median(zs)) if len(zs) else float(np.median(tz))
            items.append((ta*a - tb*b, ta*b + tb*a, zt, phi, HW, HL))
    exp=float(mask.sum())*CELL*CELL/(0.36*0.63)
    if len(items)<4 or len(items)<0.5*exp:
        skipped.append((nm,'few',len(items),round(exp,1),round(float(mask.sum())*CELL*CELL,1))); continue
    # rebuild paver mesh
    verts,faces=build_paver_boxes(items)
    old=o.data
    me=mesh_from(nm+'_v91_relay',verts,faces)
    o.matrix_world.identity(); o.data=me
    if old.users==0: bpy.data.meshes.remove(old)
    o['wm_v91']='running_bond_mask_relay'
    # rebuild bed from 0.10 m cells (downsample of 0.05 mask)
    BCELL=0.10
    na2=na//2; nb2=nbm//2
    m2=mask[:na2*2,:nb2*2].reshape(na2,2,nb2,2)
    z2=zmap[:na2*2,:nb2*2].reshape(na2,2,nb2,2)
    m2=m2.any(axis=(1,3)); z2=np.where(m2, z2.mean(axis=(1,3)), 0.0)
    vs=[]; fs=[]
    def gz(i,j):
        return (float(z2[i,j]) if m2[i,j] else float(tz.mean()))-0.025
    for i in range(na2):
        for j in range(nb2):
            if not m2[i,j]: continue
            x0=am+2*i*CELL; y0=bm_+2*j*CELL; x1=x0+2*CELL; y1=y0+2*CELL; zt=gz(i,j); zb=zt-0.12
            pts2=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
            wpts=[(p[0]*a-p[1]*b, p[0]*b+p[1]*a) for p in pts2]
            base=len(vs)
            for X,Y in wpts: vs.append((X,Y,zt))
            for X,Y in wpts: vs.append((X,Y,zb))
            fs.append((base,base+1,base+2,base+3))  # top (recalc later)
            nbrs=[(i-1,j,(0,1,5,4)),(i+1,j,(1,2,6,5)),(i,j-1,(3,2,6,7)),(i,j+1,(0,3,7,4))]
            for di,dj,(q0,q1,q2,q3) in nbrs:
                inside = (0<=i+di<na2 and 0<=j+dj<nb2 and m2[i+di,j+dj])
                if not inside:
                    fs.append((base+q0,base+q1,base+q2,base+q3))
    bed=bpy.data.objects.get(nm+'_Bed_v89f')
    if bed is not None:
        obm=bed.data
        bed.data=mesh_from(nm+'_Bed_v91',vs,fs,recalc=False)
        if obm.users==0: bpy.data.meshes.remove(obm)
    stat.append((nm,nb,len(items)))
print('V91_STAT',len(stat),'skipped',len(skipped))
for s in stat: print('  RELAY',s[0],'old',s[1],'new',s[2])
for s in skipped: print('  SKIP91',s)
print('V91_TOTAL',len([o for o in bpy.context.scene.objects if o.type=='MESH']),sum(len(o.data.vertices) for o in bpy.context.scene.objects if o.type=='MESH'),sum(len(o.data.polygons) for o in bpy.context.scene.objects if o.type=='MESH'))
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print('V91_SAVED')