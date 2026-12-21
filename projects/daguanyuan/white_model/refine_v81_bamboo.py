"""v81 竹丛精塑：补 v54 第24条——14 丛 Bamboo 原为脚本直竿+片叶（1.1k~13k v）。
   在各自原世界 bbox（同 zmin/zmax、同占地）内重建：分簇竹鞭生根、8 棱带节环鼓箍的弯垂竹竿、
   上部 7–9 枝互生斜升下垂侧枝+二级小枝、枝梢 4–6 片披针形折脊竹叶（3 列×5 行 15v/叶，弓弧下垂），
   单材质 ClayGrey，标签 wm_v81。叶柄/枝梢按同一曲线取点，杜绝悬空散叶。"""
import bpy, math, random
from mathutils import Vector

def culm_path(x0,y0,z0,h,bx,by,sx,sy):
    def path(t):
        x=x0 + bx*(t**1.65) + sx*0.035*h*math.sin(math.pi*t)
        y=y0 + by*(t**1.65) + sy*0.030*h*math.sin(math.pi*t)
        return x,y,z0+h*t
    return path

def add_culm(V,F,x0,y0,z0,h,r0,bx,by,sx,sy,rng):
    sides=8; path=culm_path(x0,y0,z0,h,bx,by,sx,sy)
    nn=max(6,int(h/rng.uniform(0.28,0.40)))
    stations=[]
    for k in range(nn+1):
        tk=k/nn
        if k>0:
            band=0.016/h
            stations.append((max(0,tk-band),1.0))
            stations.append((tk,1.22))
            stations.append((min(1,tk+band),1.10))
        if k<nn:
            stations.append(((k+0.5)/nn,0.97))
    stations.append((1.0,0.60)); stations.sort()
    rings=[]
    for t,rk in stations:
        cx,cy,cz=path(t); rr=max(0.006, r0*(1.0-0.60*t+0.20*math.sin(math.pi*t))*rk)
        ring=[]
        for j in range(sides):
            a=2*math.pi*j/sides
            ring.append(len(V)); V.append((cx+rr*math.cos(a),cy+rr*math.sin(a),cz))
        rings.append(ring)
    for i in range(len(rings)-1):
        A=rings[i]; B=rings[i+1]
        for j in range(sides):
            F.append((A[j],A[(j+1)%sides],B[(j+1)%sides],B[j]))
    ct=len(V); cx,cy,cz=path(1.0); V.append((cx,cy,cz)); A=rings[-1]
    for j in range(sides): F.append((A[j],A[(j+1)%sides],ct))
    cb=len(V); V.append((x0,y0,z0)); A=rings[0]
    for j in range(sides): F.append((A[(j+1)%sides],A[j],cb))
    return path,[k/nn for k in range(1,nn+1)]

def add_twig(V,F,p0,az,L,z_up,droop,r0=0.010,sides=4,seg=4):
    hx,hy=math.cos(az),math.sin(az)
    pts=[]; rings=[]; prev=None
    for i in range(seg+1):
        s=i/seg
        x=p0[0]+hx*L*s; y=p0[1]+hy*L*s; z=p0[2]+L*(z_up*s-droop*s*s)
        pts.append((x,y,z))
        rr=r0*(1.0-0.72*s)+0.0022
        ring=[]
        for j in range(sides):
            a=2*math.pi*j/sides+az
            ring.append(len(V)); V.append((x+rr*math.cos(a),y+rr*math.sin(a),z))
        if prev:
            for j in range(sides):
                F.append((prev[j],prev[(j+1)%sides],ring[(j+1)%sides],ring[j]))
        prev=ring
    return pts

def add_leaf(V,F,p,az,elev,L,W,droop=0.45,seg=4):
    hx,hy=math.cos(az),math.sin(az)
    sx,sy=-math.sin(az)*W*0.5, math.cos(az)*W*0.5
    rows=[]
    for i in range(seg+1):
        s=i/seg
        wf=(math.sin(math.pi*min(0.999,s*1.04))**0.72)*(0.35+0.65*min(1.0,s*3.2))
        cx=p[0]+hx*L*s; cy=p[1]+hy*L*s
        cz=p[2]+L*(math.tan(elev)*s - droop*s*s)
        l=(cx+sx*wf, cy+sy*wf, cz)
        c=(cx, cy, cz+0.014*math.sin(math.pi*s)+0.6*W*0.15*math.sin(math.pi*s))
        r=(cx-sx*wf, cy-sy*wf, cz)
        row=[len(V),len(V)+1,len(V)+2]; V.extend([l,c,r]); rows.append(row)
    for i in range(seg):
        A=rows[i]; B=rows[i+1]
        F.append((A[0],A[1],B[1],B[0]))
        F.append((A[1],A[2],B[2],B[1]))

def leaf_spray(V,F,p,az,rng,n=5,scale=1.0):
    for k in range(n):
        da=rng.uniform(-1.05,1.05)
        elev=math.radians(rng.uniform(2,32))
        L=rng.uniform(0.21,0.33)*scale; W=rng.uniform(0.038,0.056)*scale
        add_leaf(V,F,p,az+da,elev,L,W,droop=rng.uniform(0.32,0.62),seg=4)

def add_branch_system(V,F,p0,az,L,rng,scale):
    # main branch rises then arches; leaves anchored on actual curve stations
    z_up=rng.uniform(0.28,0.48); droop=rng.uniform(0.42,0.62)
    pts=add_twig(V,F,p0,az,L,z_up,droop,r0=0.0115,sides=4,seg=4)
    leaf_spray(V,F,pts[-1],az,rng,n=rng.randint(4,6),scale=scale)
    leaf_spray(V,F,pts[3],az+rng.uniform(-0.5,0.5),rng,n=rng.randint(3,4),scale=scale*0.94)
    leaf_spray(V,F,pts[2],az+rng.uniform(-0.7,0.7),rng,n=rng.randint(2,3),scale=scale*0.90)
    # secondary twigs
    for si in (2,3):
        if rng.random()<0.75:
            base=pts[si]
            saz=az+rng.choice((-1,1))*rng.uniform(0.55,1.05)
            sL=rng.uniform(0.24,0.48)*scale
            sp=add_twig(V,F,base,saz,sL,rng.uniform(0.15,0.38),rng.uniform(0.35,0.60),r0=0.0075,sides=3,seg=3)
            leaf_spray(V,F,sp[-1],saz,rng,n=rng.randint(3,4),scale=scale*0.92)
            leaf_spray(V,F,sp[2],saz+rng.uniform(-0.6,0.6),rng,n=2,scale=scale*0.88)

def build_clump(name,bmin,bmax,mat,seed):
    rng=random.Random(seed)
    x0,y0,z0=bmin; x1,y1,z1=bmax
    W=x1-x0; D=y1-y0; Hc=z1-z0
    area=W*D; nculm=max(12,min(26,int(area*1.0)))
    k=max(2,min(4,int(round(min(W,D)/1.6))+1))
    centers=[(rng.uniform(x0+0.18*W,x1-0.18*W),rng.uniform(y0+0.18*D,y1-0.18*D)) for _ in range(k)]
    sig=0.16*min(W,D); V=[]; F=[]
    for ci in range(nculm):
        cx,cy=centers[ci%k]
        px=max(x0+0.05*W,min(x1-0.05*W,rng.gauss(cx,sig)))
        py=max(y0+0.05*D,min(y1-0.05*D,rng.gauss(cy,sig)))
        h=Hc*rng.uniform(0.58,0.98)*(1.0 if ci%7 else 0.80)
        r0=rng.uniform(0.024,0.044)*(0.75+0.35*h/Hc)
        top_lean=(h/Hc)*0.085*W; top_lean2=(h/Hc)*0.085*D
        ang=rng.uniform(0,2*math.pi)
        bx=math.cos(ang)*top_lean*rng.uniform(0.3,1.0); by=math.sin(ang)*top_lean2*rng.uniform(0.3,1.0)
        sx=math.cos(ang+1.2)*rng.uniform(0.4,0.9); sy=math.sin(ang+1.2)*rng.uniform(0.4,0.9)
        path,node_ts=add_culm(V,F,px,py,z0,h,r0,bx,by,sx,sy,rng)
        scale=0.80+0.28*(h/Hc)
        nodes=[t for t in node_ts if t>=0.34]
        rng.shuffle(nodes)
        nb=min(len(nodes),rng.randint(7,9))
        selected=sorted(nodes[:nb])
        # terminal tip: 2 short branches + crown spray
        ctip=path(1.0)
        leaf_spray(V,F,ctip,rng.uniform(0,6.28),rng,n=4,scale=scale*0.9)
        for t in selected:
            cpos=path(t)
            az=rng.uniform(0,2*math.pi)
            L=rng.uniform(0.45,0.92)*scale*(0.65+0.5*(1.0-t))
            add_branch_system(V,F,(cpos[0],cpos[1],cpos[2]),az,L,rng,scale)
    me=bpy.data.meshes.new(name)
    me.from_pydata(V,[],F); me.update(calc_edges=True)
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    me.materials.append(mat); me['wm_v81']=name
    return me

def run():
    clay=bpy.data.materials.get('ClayGrey')
    bs=[o for o in bpy.data.objects if o.type=='MESH' and 'Bamboo' in o.name and not any(k in o.name for k in ('Blind','Bridge'))]
    print("V81_TARGETS",len(bs)); tots=0
    for idx,o in enumerate(sorted(bs,key=lambda q:q.name)):
        pts=[Vector(c) for c in o.bound_box]
        mn=(min(p.x for p in pts),min(p.y for p in pts),min(p.z for p in pts))
        mx=(max(p.x for p in pts),max(p.y for p in pts),max(p.z for p in pts))
        old=o.data
        me=build_clump('WM81_Bamboo_%02d'%idx,mn,mx,clay,8100+idx*101)
        o.data=me; o['wm_v81']='BambooClump'; old.use_fake_user=False
        if old.users==0: bpy.data.meshes.remove(old)
        tots+=len(me.vertices)
        print("  V81",o.name,"->",me.name,len(me.vertices),"v",len(me.polygons),"f")
    bpy.context.view_layer.update()
    print("V81_DONE clumps",len(bs),"newverts",tots,"TOTAL_OBJS",len(bpy.data.objects),"VERTS",sum(len(x.data.vertices) for x in bpy.data.objects if x.type=='MESH'))
    bpy.ops.wm.save_mainfile(); print("V81_SAVED")

run()
