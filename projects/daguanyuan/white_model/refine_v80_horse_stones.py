"""v80 门仪升级：补 v54 第8条余项——`Entry_HorseStones` 原仅 10 个 24 顶点素盒（240v），
   原地重塑为 2 组×1 对（4 尊）雕云纹两级上马石（须弥座、冰盘沿、抱鼓石鼓、卷云浮雕、踏面倒角），
   并在两组外侧新增 4 根石雕拴马桩（方柱、束腰、仰莲柱头、铁环铺首），ClayGrey 标签 wm_v80。"""
import bpy, bmesh, math
from mathutils import Vector, Matrix

def box(bm, c, s, bevel=0.025):
    res=bmesh.ops.create_cube(bm, size=1.0); vs=res['verts']
    bmesh.ops.scale(bm, vec=s, verts=vs)
    bmesh.ops.translate(bm, vec=c, verts=vs)
    es=[e for e in bm.edges if e.verts[0] in vs and e.verts[1] in vs]
    if bevel>0:
        bmesh.ops.bevel(bm, geom=es, offset=bevel, segments=1, affect='EDGES')

def torus(bm, center, R, r, axis='X', maj=20, mnr=8):
    rings=[]
    for i in range(maj):
        a=2*math.pi*i/maj
        if axis=='X':
            cxy=(center[1]+R*math.cos(a), center[2]+R*math.sin(a)); n=(0,math.cos(a),math.sin(a)); radial=(0,math.cos(a),math.sin(a))
            # ring lies in YZ plane, ring normal X
            vals=[]
            for j in range(mnr):
                b=2*math.pi*j/mnr
                y=cxy[0]+r*math.cos(b)*math.cos(a); z=cxy[1]+r*math.cos(b)*math.sin(a)
                x=center[0]+r*math.sin(b)
                vals.append(bm.verts.new((x,y,z)))
        else:  # 'Z' axis horizontal ring in XY plane
            vals=[]
            for j in range(mnr):
                b=2*math.pi*j/mnr
                rad=R+r*math.cos(b)
                vals.append(bm.verts.new((center[0]+rad*math.cos(a), center[1]+rad*math.sin(a), center[2]+r*math.sin(b))))
        rings.append(vals)
    for i in range(maj):
        A=rings[i]; B=rings[(i+1)%maj]
        for j in range(mnr):
            bm.faces.new((A[j],B[j],B[(j+1)%mnr],A[(j+1)%mnr]))

def spiral(bm, center, R0, turns, start_ang, face_x, thick=0.03, n=26, r=0.022, sign=1.0):
    # volute relief on a vertical YZ face, protruding by thick along X
    prev=None
    for i in range(n+1):
        t=i/n
        ang=start_ang + sign*turns*2*math.pi*t
        rad=R0*(1.0-0.72*t)
        y=center[1]+rad*math.cos(ang); z=center[2]+rad*math.sin(ang)
        # tangent in YZ
        dy=-rad*math.sin(ang)*sign; dz=rad*math.cos(ang)*sign
        L=max(math.hypot(dy,dz),1e-6); ty,tz=dy/L,dz/L
        # cross-section: offsets along X (half thickness) and along in-plane normal (r)
        ring=[]
        for k in range(6):
            b=2*math.pi*k/6
            ox=face_x + sign*thick + r*math.cos(b)
            oy=y - r*math.sin(b)*tz; oz=z + r*math.sin(b)*ty
            ring.append(bm.verts.new((ox,oy,oz)))
        if prev:
            for k in range(6):
                bm.faces.new((prev[k],ring[k],ring[(k+1)%6],prev[(k+1)%6]))
        prev=ring

def add_horse_stone(bm, cx, cy, z0, toward):
    """one 2-step mounting stone. 'toward'=+1/-1: which x direction the lower tread faces (road side)."""
    # 须弥座 plinth
    box(bm,(cx,cy,z0+0.07),(0.92,0.90,0.14),0.03)
    # 下枋/束腰/上枋
    box(bm,(cx,cy,z0+0.16),(0.84,0.82,0.07),0.02)
    box(bm,(cx,cy,z0+0.225),(0.78,0.76,0.06),0.02)
    box(bm,(cx,cy,z0+0.285),(0.86,0.84,0.06),0.02)
    # 两级踏面：lower step (wide, extends toward road), upper step (narrow, outer side)
    lo_x=cx+toward*0.12
    box(bm,(lo_x,cy,z0+0.40),(0.78,0.78,0.24),0.035)
    hi_x=cx-toward*0.10
    box(bm,(hi_x,cy,z0+0.62),(0.56,0.74,0.22),0.04)
    # 冰盘沿线脚 on both treads
    box(bm,(lo_x,cy,z0+0.53),(0.82,0.82,0.035),0.012)
    box(bm,(hi_x,cy,z0+0.745),(0.60,0.78,0.04),0.012)
    # 抱鼓石鼓 on both X faces of upper step (drum radius .21)
    for sg in (-1,1):
        dx=hi_x+sg*0.30
        M=Matrix.Translation((dx,cy,z0+0.50)) @ Matrix.Rotation(math.radians(90),4,'Y')
        bmesh.ops.create_cone(bm,cap_ends=True,cap_tris=False,segments=22,radius1=0.215,radius2=0.215,depth=0.075,matrix=M)
        torus(bm,(dx+sg*0.042,cy,z0+0.50),0.215,0.028,'X',20,7)
        # boss sphere
        res=bmesh.ops.create_icosphere(bm,subdivisions=2,radius=0.065,matrix=Matrix.Translation((dx+sg*0.055,cy,z0+0.50)))
        # 4 cloud volutes around drum on outward face
        fx=dx+sg*0.04
        for k,ang in enumerate((0.3,1.6,3.1,4.5)):
            spiral(bm,(0,cy+0.13*math.cos(ang),z0+0.50+0.13*math.sin(ang)),0.095,1.15,ang+0.6,fx,thick=0.022,n=16,r=0.017,sign=1.0 if sg>0 else -1.0)
    # 云头卷草 relief on front/back Y faces of upper step
    for sg in (-1,1):
        fy=cy+sg*0.385
        for k in (-1,1):
            # simplified spiral lying in XZ plane: emulate with 3 small rings + curved tube along X? use torus small scroll as arc of beads
            pass
    # 压面石 top optional small raised edge along outer y sides
    for sg in (-1,1):
        box(bm,(hi_x,cy+sg*0.335,z0+0.762),(0.54,0.05,0.035),0.01)

def add_hitch_post(bm, cx, cy, z0):
    """拴马桩：方座+方柱+束腰+仰莲柱头+宝珠+铁环"""
    box(bm,(cx,cy,z0+0.10),(0.46,0.46,0.20),0.035)
    box(bm,(cx,cy,z0+0.20),(0.36,0.36,0.06),0.02)
    box(bm,(cx,cy,z0+1.10),(0.215,0.215,1.78),0.028)
    box(bm,(cx,cy,z0+1.02),(0.255,0.255,0.075),0.02)
    box(bm,(cx,cy,z0+1.72),(0.26,0.26,0.065),0.02)
    # 柱头仰莲座：倒梯形 3 层叠涩
    box(bm,(cx,cy,z0+2.02),(0.36,0.36,0.07),0.025)
    box(bm,(cx,cy,z0+2.085),(0.31,0.31,0.055),0.02)
    box(bm,(cx,cy,z0+2.14),(0.26,0.26,0.055),0.02)
    # 莲瓣：8 片外翻小椭球
    for k in range(8):
        a=2*math.pi*k/8
        px=cx+0.145*math.cos(a); py=cy+0.145*math.sin(a)
        M=Matrix.Translation((px,py,z0+2.20)) @ Matrix.Rotation(a,4,'Z') @ Matrix.Diagonal((0.065,0.035,0.115,1.0))
        res=bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1.0,matrix=M)
    # 宝珠（仰莲上葫芦顶）
    bmesh.ops.create_uvsphere(bm,u_segments=16,v_segments=10,radius=0.115,matrix=Matrix.Translation((cx,cy,z0+2.345)))
    bmesh.ops.create_cone(bm,cap_ends=True,cap_tris=False,segments=12,radius1=0.055,radius2=0.015,depth=0.14,matrix=Matrix.Translation((cx,cy,z0+2.52)))
    # 铁环（torus in XZ plane? axis Y -> ring hangs vertical plane XZ）
    torus(bm,(cx+0.125,cy,z0+1.42),0.095,0.017,'X',18,7)  # oriented in YZ by our X-axis torus; shift x face
    torus(bm,(cx+0.126,cy-0.0,z0+1.32),0.085,0.016,'X',18,7)
    # 铺首鼻钮
    box(bm,(cx+0.105,cy,z0+1.52),(0.07,0.12,0.12),0.02)

def build_mesh(name, groups, mat):
    bm=bmesh.new()
    # group1 z0 from old bbox 1.60; group2 z0 3.00 (old base bottoms)
    for (cx,cy,z0) in groups:
        add_horse_stone(bm, cx-0.88, cy, z0, +1)
        add_horse_stone(bm, cx+0.88, cy, z0, -1)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    me.materials.append(mat); me["wm_v80"]=name
    return me

def build_posts(name, posts, mat):
    bm=bmesh.new()
    for (cx,cy,z0) in posts:
        add_hitch_post(bm,cx,cy,z0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    me.materials.append(mat); me["wm_v80"]=name
    return me

def run():
    clay=bpy.data.materials.get('ClayGrey')
    o=bpy.data.objects['Entry_HorseStones']
    old=o.data
    groups=[(-55.07,-18.25,1.58),(-54.07,-5.25,2.97)]
    me=build_mesh('WM80_HorseStones',groups,clay)
    o.data=me; o["wm_v80"]='HorseStones'
    old.use_fake_user=False
    if old.users==0: bpy.data.meshes.remove(old)
    posts=[(-56.55,-18.25+0.85,1.58),(-56.55,-18.25-0.45,1.58),(-55.55,-5.25+0.80,2.97),(-55.55,-5.25-0.45,2.97)]
    pme=build_posts('WM80_HitchingPosts',posts,clay)
    coll=bpy.data.collections.get('Meta_GateRitesV29') or bpy.data.collections.get('Spatial_Entry') or bpy.context.scene.collection
    po=bpy.data.objects.new('Entry_HitchingPosts',pme); po["wm_v80"]='HitchingPosts'; coll.objects.link(po)
    bpy.context.view_layer.update()
    print("V80 HorseStones verts", len(me.vertices), "faces", len(me.polygons), "posts", len(pme.vertices), "faces", len(pme.polygons), "coll", coll.name, "posts_loc", [tuple(round(v,1) for v in p) for p in posts])
    print("V80_TOTAL", len(bpy.data.objects), "VERTS", sum(len(x.data.vertices) for x in bpy.data.objects if x.type=='MESH'))
    bpy.ops.wm.save_mainfile(); print("V80_SAVED")

run()
