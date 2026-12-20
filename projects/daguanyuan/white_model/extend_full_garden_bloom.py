# -*- coding: utf-8 -*-
"""全园补齐第二批：全盛期植被与水面花事。为什么：新增院落只有建筑与稀疏植被会显得荒疏；
本脚本只在已有全园白模上加盛花灌木、丰叶芭蕉与亭榭周边荷叶荷花，不做任何做旧/残缺。
适用条件：在 daguanyuan_full_white.blend 上增量运行并原地保存；不渲染。"""
import bpy,bmesh,math,random,sys,time
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
T0=time.time(); ROOT='/home/user/Doubao/chats/38454122521460994/blender-daguanyuan'
WHITE='/home/user/Doubao/chats/38454122521460994/guofeng-blender-modeling/projects/daguanyuan/white_model'
sys.path.insert(0,WHITE)
clay=bpy.data.materials['ClayGrey']
ter=bpy.data.objects['Terrain_Main']; mw=ter.matrix_world
TBVH=BVHTree.FromPolygons([mw@v.co for v in ter.data.vertices],[tuple(p.vertices) for p in ter.data.polygons])
def gz(x,y):
    h=TBVH.ray_cast(Vector((x,y,60)),Vector((0,0,-1)),120); return h[0].z if h[0] else -0.45
def newcol(name):
    c=bpy.data.collections.new(name); bpy.data.scenes[0].collection.children.link(c); return c
def _merge(m,dst):
    me=bpy.data.meshes.new('tmp'); m.to_mesh(me); m.free(); dst.from_mesh(me); bpy.data.meshes.remove(me)
def _cyl(bm,a,b,r1,r2,segs=6):
    a=Vector(a); b=Vector(b); d=b-a; L=d.length
    if L<1e-5: return
    m=bmesh.new(); bmesh.ops.create_cone(m,cap_ends=True,cap_tris=False,segments=segs,radius1=r1,radius2=r2,depth=L)
    rot=Vector((0,0,1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
    bmesh.ops.transform(m,matrix=Matrix.Translation((a+b)*0.5)@rot,verts=m.verts); _merge(m,bm)
def finish(bm,col,name):
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces)); me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(clay)
    ob=bpy.data.objects.new(name,me); col.objects.link(ob); print('BLOOM',name,'verts',len(me.vertices),flush=True); return ob

def petal(bm,p,d,side,L,W,curl=0.35):
    d=d.normalized(); side=side.normalized(); up=side.cross(d).normalized(); rows=[]
    for k in range(4):
        t=k/3.0; pos=p+d*(L*t)+up*(curl*L*t*t)
        hw=W*0.5*math.sin(math.pi*min(1.0,0.12+0.86*t))**0.62
        rows.append([bm.verts.new(pos-side*hw-up*0.25*hw),bm.verts.new(pos),bm.verts.new(pos+side*hw+up*0.25*hw)])
    for k in range(3):
        a,b=rows[k],rows[k+1]; bm.faces.new((a[0],a[1],b[1],b[0])); bm.faces.new((a[1],a[2],b[2],b[1]))
def peony_bloom(bm,center,R,rng):
    c=Vector(center)
    for ri,(n,tilt,rr) in enumerate([(6,0.55,0.62),(8,0.80,0.84),(10,1.05,1.0),(7,1.28,0.66)]):
        for j in range(n):
            a=2*math.pi*j/n+rng.uniform(-.18,.18)+ri*0.33
            d=Vector((math.cos(a)*math.sin(tilt),math.sin(a)*math.sin(tilt),math.cos(tilt)))
            side=Vector((-math.sin(a),math.cos(a),0))
            petal(bm,c+d*R*0.08,d,side,R*rr*rng.uniform(.85,1.05),R*0.62,curl=rng.uniform(.45,.8))
    # 花心
    m=bmesh.new(); bmesh.ops.create_icosphere(m,subdivisions=1,radius=R*0.20); bmesh.ops.translate(m,vec=c+Vector((0,0,R*0.18)),verts=m.verts); _merge(m,bm)
def leaflet(bm,p,d,L,W,side):
    d=d.normalized(); side=side.normalized(); up=side.cross(d).normalized(); rows=[]
    for k in range(3):
        t=k/2.0; pos=p+d*(L*t)-Vector((0,0,0.12*L*t*t)); hw=W*0.5*math.sin(math.pi*min(1.0,0.14+0.84*t))**0.7
        rows.append([bm.verts.new(pos-side*hw),bm.verts.new(pos),bm.verts.new(pos+side*hw)])
    for k in range(2):
        a,b=rows[k],rows[k+1]; bm.faces.new((a[0],a[1],b[1],b[0])); bm.faces.new((a[1],a[2],b[2],b[1]))

def peony_bed(col,name,cx,cy,sx,sy,n,seed=1,scale=1.0):
    rng=random.Random(seed); bm=bmesh.new()
    for i in range(n):
        a=rng.uniform(0,6.283); rr=math.sqrt(rng.random()); x=cx+math.cos(a)*sx*rr; y=cy+math.sin(a)*sy*rr; z=gz(x,y)
        H=rng.uniform(.55,.95)*scale; p0=Vector((x,y,z)); p1=Vector((x+rng.uniform(-.06,.06),y+rng.uniform(-.06,.06),z+H))
        _cyl(bm,p0,p1,0.018*scale,0.012*scale,5)
        # 复叶三出
        for k in range(max(3,int(4*scale))):
            t=rng.uniform(.25,.78); q=p0.lerp(p1,t); az=rng.uniform(0,6.283); d=Vector((math.cos(az),math.sin(az),rng.uniform(.05,.35))).normalized(); side=d.cross(Vector((0,0,1))).normalized()
            for s in (-1,0,1):
                dd=(d+side*s*0.55).normalized(); leaflet(bm,q,dd,rng.uniform(.13,.20)*scale,rng.uniform(.065,.10)*scale,side)
        nb=rng.choice([2,2,3]) if scale>0.8 else rng.choice([1,2])
        for j in range(nb):
            q=p1+Vector((rng.uniform(-.10,.10),rng.uniform(-.10,.10),rng.uniform(-.06,.10)))*scale
            peony_bloom(bm,q,rng.uniform(.10,.145)*scale,rng)
    return finish(bm,col,name)

def lush_banana(col,name,cx,cy,seed=1,s=1.0):
    rng=random.Random(seed); bm=bmesh.new(); z0=gz(cx,cy)
    for st in range(3):
        ox=rng.uniform(-.28,.28)*s; oy=rng.uniform(-.28,.28)*s; base=Vector((cx+ox,cy+oy,z0)); H=1.45*s*rng.uniform(.8,1.1)
        pts=[base+Vector((0,0,H*k/5)) for k in range(6)]
        from sampson_rooftiles import _ring_tube
        _ring_tube(bm,pts,[0.105*s,0.095*s,0.085*s,0.075*s,0.062*s,0.048*s],sides=8)
        for li in range(11):
            az=2*math.pi*li/11+rng.uniform(-.15,.15)+st*0.6; tilt=rng.uniform(0.62,1.25); L=rng.uniform(1.25,1.85)*s; W=rng.uniform(.34,.46)*s
            d=Vector((math.cos(az)*math.sin(tilt),math.sin(az)*math.sin(tilt),math.cos(tilt))).normalized()
            side=d.cross(Vector((0,0,1)))
            if side.length<.1: side=Vector((1,0,0))
            side.normalize(); up=side.cross(d).normalized(); p=base+Vector((0,0,H*rng.uniform(.62,.92)))
            rows=[]
            for k in range(10):
                t=k/9.0; pos=p+d*(L*t)+Vector((0,0,-0.62*s*t*t)); hw=W*.5*math.sin(math.pi*min(1.0,0.10+0.90*t))**0.58
                rows.append([bm.verts.new(pos-side*hw-up*0.16*hw),bm.verts.new(pos),bm.verts.new(pos+side*hw+up*0.16*hw)])
            for k in range(9):
                a,b=rows[k],rows[k+1]; bm.faces.new((a[0],a[1],b[1],b[0])); bm.faces.new((a[1],a[2],b[2],b[1]))
    return finish(bm,col,name)

def lotus_cluster(col,name,cx,cy,pads,seed=1,npads=8,rad0=5.2,rad1=7.6):
    rng=random.Random(seed)
    for i in range(npads):
        a=2*math.pi*i/npads+rng.uniform(-.18,.18); r=rng.uniform(rad0,rad1); x=cx+math.cos(a)*r; y=cy+math.sin(a)*r
        src=pads[i%len(pads)]; ob=bpy.data.objects.new(f'{name}_Pad_{i:02d}',src.data); ob.location=(x,y,0.02); ob.rotation_euler=(0,0,rng.uniform(0,6.28)); ob.scale=src.scale*rng.uniform(.62,.95); col.objects.link(ob)
    bm=bmesh.new()
    for i in range(5):
        a=rng.uniform(0,6.283); r=rng.uniform(rad0+0.1,rad1-0.2); x=cx+math.cos(a)*r; y=cy+math.sin(a)*r; z=gz(x,y); z=z if z<0 else -0.30
        top=Vector((x,y,z+0.26)) if z<0 else Vector((x,y,0.34))
        _cyl(bm,(x,y,-0.4),(top.x,top.y,top.z-0.02),0.028,0.022,6)
        peony_bloom(bm,top,0.16,rng)
    return finish(bm,col,name+'_Blooms')

def main():
    col=newcol('Garden_Blooms')
    peony_bed(col,'XX_PeonyFrontW',-55.5,15.2,2.2,1.1,16,101,0.95)
    peony_bed(col,'XX_PeonyFrontE',-44.0,15.2,2.0,1.0,14,102,0.92)
    peony_bed(col,'YH_PeonyFrontA',42.4,12.4,3.3,1.7,22,103,1.08)
    peony_bed(col,'YH_PeonyFrontB',53.8,12.2,4.0,1.8,24,104,1.12)
    peony_bed(col,'YH_PeonyWing',32.6,25.8,2.4,2.2,14,105,1.0)
    peony_bed(col,'HW_FlowerFront',43.2,35.9,3.0,0.65,14,106,0.90)
    peony_bed(col,'HW_FlowerEast',60.9,42.8,1.8,4.4,18,107,0.96)
    peony_bed(col,'DX_PumpkinFlower',-50.8,37.8,2.8,1.15,14,108,1.12)
    # 替换旧芭蕉为三茎十一叶丰叶版
    for o in list(bpy.data.objects):
        if o.name.startswith('YH_Bajiao_'): bpy.data.objects.remove(o,do_unlink=True)
    for i,(x,y,s) in enumerate([(39.0,12.2,1.05),(56.6,11.8,1.0),(62.6,27.6,1.05),(33.5,28.2,0.95)]):
        lush_banana(col,f'YH_BajiaoLush_{i}',x,y,201+i,s)
    pads=[o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('Pad_') and '.' not in o.name][:72]
    lotus_cluster(col,'QF_Lotus',-35.0,-31.8,pads,301,9,5.2,7.4)
    lotus_cluster(col,'OX_Lotus',35.0,-31.8,pads,302,10,7.6,9.5)
    print('BLOOM_DONE t=%.1fs'%(time.time()-T0),flush=True)
    bpy.ops.wm.save_mainfile()
    print('BLOOM_SAVED',flush=True)

main()
