# -*- coding: utf-8 -*-
# 林黛玉纯手工雕刻（两尊）：六岁初进荣国府 / 十三岁海棠诗社
# 不依赖任何人物生成插件或外部人体资产：头面、五官、发髻、汉服、佩饰、底座全部由本脚本逐点塑形。
import bpy, bmesh, math, os, sys, random
from mathutils import Vector, Matrix, Euler

OUT_DIR = sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else '/tmp/daiyu_out'
os.makedirs(OUT_DIR, exist_ok=True)
RNG = random.Random(13)

# ---------------- 基础工具 ----------------
def srgb(c, a=1.0):
    return (c[0], c[1], c[2], a)

def make_mat(name, col, rough=0.6, metallic=0.0, sheen=0.0, spec=0.5):
    m = bpy.data.materials.new(name); m.use_nodes = True
    bsdf = m.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = srgb(col)
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = metallic
    if 'Specular IOR Level' in bsdf.inputs: bsdf.inputs['Specular IOR Level'].default_value = spec
    if sheen and 'Sheen Weight' in bsdf.inputs:
        bsdf.inputs['Sheen Weight'].default_value = sheen
    return m

def link(ob):
    bpy.context.scene.collection.objects.link(ob); return ob

def mesh_obj(name, verts, faces, mat=None, smooth=True, solidify=0.0, subsurf=0, col_attr=None, cols=None, mat2=None, face_mat=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    me.update()
    if mat: me.materials.append(mat)
    if mat2: me.materials.append(mat2)
    if face_mat is not None:
        for p, mi in zip(me.polygons, face_mat): p.material_index = mi
    if smooth:
        for p in me.polygons: p.use_smooth = True
    if col_attr and cols is not None:
        ca = me.color_attributes.new(name=col_attr, type='FLOAT_COLOR', domain='POINT')
        for i, c in enumerate(cols): ca.data[i].color = (c[0], c[1], c[2], 1.0)
    ob = link(bpy.data.objects.new(name, me))
    if solidify:
        md = ob.modifiers.new('Solidify', 'SOLIDIFY'); md.thickness = solidify; md.offset = -1.0
    if subsurf:
        md = ob.modifiers.new('Subsurf', 'SUBSURF'); md.levels = subsurf; md.render_levels = subsurf
    return ob

def ellipsoid(name, center, radii, mat, seg=40, rings=24, rot=None, col_fn=None, mat_attr=None):
    verts=[]; cols=[]
    for i in range(rings+1):
        ph = math.pi * i / rings; z = math.cos(ph); s = math.sin(ph)
        for j in range(seg):
            th = 2*math.pi*j/seg
            p = Vector((radii[0]*s*math.cos(th), radii[1]*s*math.sin(th), radii[2]*z))
            if rot: p = rot @ p
            p = p + Vector(center)
            verts.append(p)
            if col_fn: cols.append(col_fn(Vector((s*math.cos(th), s*math.sin(th), z)), p))
    faces=[]
    for i in range(rings):
        for j in range(seg):
            a=i*seg+j; b=i*seg+(j+1)%seg; c=(i+1)*seg+(j+1)%seg; d=(i+1)*seg+j
            if i==0: faces.append((a,c,d))
            elif i==rings-1: faces.append((a,b,d))
            else: faces.append((a,b,c,d))
    return mesh_obj(name, verts, faces, mat=mat, col_attr=('Col' if col_fn else None), cols=(cols if col_fn else None))

def lathe(name, prof, seg, mat, center=(0,0,0), rot=None, cap=True):
    # prof: [(r,z)] 自下而上
    verts=[]; rings=[]
    for r,z in prof:
        if r < 1e-7:
            rings.append([len(verts)]); verts.append(Vector((0,0,z)))
        else:
            idx=[]
            for k in range(seg):
                a=2*math.pi*k/seg; p=Vector((r*math.cos(a), r*math.sin(a), z))
                if rot: p = rot @ p
                verts.append(p + Vector(center)); idx.append(len(verts)-1)
            rings.append(idx)
    faces=[]
    for i in range(len(rings)-1):
        A,B=rings[i],rings[i+1]
        if len(A)==1 and len(B)>1:
            for k in range(seg): faces.append((A[0], B[(k+1)%seg], B[k]))
        elif len(B)==1 and len(A)>1:
            for k in range(seg): faces.append((A[k], A[(k+1)%seg], B[0]))
        else:
            for k in range(seg): faces.append((A[k], A[(k+1)%seg], B[(k+1)%seg], B[k]))
    return mesh_obj(name, verts, faces, mat=mat)

def ribbon(name, sections, mat, cap=True):
    # sections: list of (center, side_vec(half), normal_vec(thick)) -> 6面体条带
    verts=[]; faces=[]
    for c,s,n in sections:
        c=Vector(c); s=Vector(s); n=Vector(n)
        for a,b in ((-1,-1),(1,-1),(1,1),(-1,1)):
            verts.append(c + s*a + n*b)
    m=len(sections)
    for i in range(m-1):
        A=i*4; B=(i+1)*4
        for k in range(4):
            faces.append((A+k, A+(k+1)%4, B+(k+1)%4, B+k))
    if cap:
        faces.append((0,1,2,3)); faces.append(((m-1)*4+3,(m-1)*4+2,(m-1)*4+1,(m-1)*4))
    return mesh_obj(name, verts, faces, mat=mat)

def tube_path(name, pts, radii, mat, seg=12, cap=True, flat=1.0):
    # 沿折线做变径圆/椭圆管
    pts=[Vector(p) for p in pts]
    verts=[]; rings=[]
    for i,p in enumerate(pts):
        if i==0: t=(pts[1]-pts[0])
        elif i==len(pts)-1: t=(pts[-1]-pts[-2])
        else: t=(pts[i+1]-pts[i-1])
        t.normalize()
        ref=Vector((0,0,1)) if abs(t.z)<0.9 else Vector((0,1,0))
        u=t.cross(ref).normalized(); v=t.cross(u).normalized()
        r=radii[i] if isinstance(radii,(list,tuple)) else radii
        ring=[]
        for k in range(seg):
            a=2*math.pi*k/seg
            ring.append(len(verts)); verts.append(p + u*math.cos(a)*r + v*math.sin(a)*r*flat)
        rings.append(ring)
    faces=[]
    for i in range(len(rings)-1):
        for k in range(seg):
            faces.append((rings[i][k], rings[i][(k+1)%seg], rings[i+1][(k+1)%seg], rings[i+1][k]))
    if cap:
        faces.append(tuple(reversed(rings[0]))); faces.append(tuple(rings[-1]))
    return mesh_obj(name, verts, faces, mat=mat)

def gauss3(p, c, s):
    dx=(p[0]-c[0])/s[0]; dy=(p[1]-c[1])/s[1]; dz=(p[2]-c[2])/s[2]
    return math.exp(-0.5*(dx*dx+dy*dy+dz*dz))

def smoothstep(t):
    t=max(0.0,min(1.0,t)); return t*t*(3-2*t)

def lerp(a,b,t): return a+(b-a)*t

def interp_prof(prof, z):
    # prof: [(z, rx, ry, cy)] 按 z 升序
    if z <= prof[0][0]: return prof[0][1], prof[0][2], prof[0][3]
    if z >= prof[-1][0]: return prof[-1][1], prof[-1][2], prof[-1][3]
    for i in range(len(prof)-1):
        z0 = prof[i][0]; z1 = prof[i+1][0]
        if z0 <= z <= z1:
            t=(z-z0)/(z1-z0)
            return (lerp(prof[i][1],prof[i+1][1],t), lerp(prof[i][2],prof[i+1][2],t), lerp(prof[i][3],prof[i+1][3],t))
    return prof[-1][1], prof[-1][2], prof[-1][3]

# ---------------- 物料（精雕素模：单一暖白瓷土，靠粗糙度/光泽区分材质） ----------------
M_SKIN = make_mat('素模·瓷土肌', (0.70, 0.68, 0.63), rough=0.52, spec=0.35)
M_SKIN_VC = make_mat('素模·手塑赋彩', (0.70, 0.68, 0.63), rough=0.52, spec=0.35)
nt = M_SKIN_VC.node_tree; bs = nt.nodes.get('Principled BSDF')
attr = nt.nodes.new('ShaderNodeAttribute'); attr.attribute_type='GEOMETRY'; attr.attribute_name='Col'; attr.location = (-300, 100)
nt.links.new(attr.outputs['Color'], bs.inputs['Base Color'])
M_HAIR = make_mat('素模·发（缎光）', (0.62, 0.60, 0.56), rough=0.32, spec=0.5)
M_HAIR_HI = make_mat('素模·发丝高光', (0.82, 0.80, 0.75), rough=0.26)
M_SCLERA = make_mat('素模·眼白', (0.71, 0.70, 0.67), rough=0.18, spec=0.5)
M_IRIS = make_mat('素模·虹膜', (0.085, 0.075, 0.070), rough=0.10, spec=0.7)
M_PUPIL = make_mat('素模·瞳孔', (0.02, 0.02, 0.02), rough=0.10, spec=0.7)
M_GLINT = make_mat('素模·眼高光', (0.93,0.93,0.92), rough=0.05)
M_BROW = make_mat('素模·眉睫（哑光）', (0.22, 0.20, 0.19), rough=0.62)
M_ROBE_A = make_mat('素模·衣（细瓷胎）', (0.70, 0.69, 0.65), rough=0.68)
M_ROBE_B = make_mat('素模·衣B（细瓷胎）', (0.68, 0.67, 0.63), rough=0.70)
M_SKIRT_A = make_mat('素模·裙（细瓷胎）', (0.69, 0.68, 0.64), rough=0.72)
M_SKIRT_B = make_mat('素模·裙B（细瓷胎）', (0.79, 0.78, 0.74), rough=0.72)
M_TRIM_W = make_mat('素模·缘（缎光）', (0.78, 0.77, 0.73), rough=0.50)
M_TRIM_G = make_mat('素模·绣边（半光）', (0.76, 0.75, 0.71), rough=0.42)
M_SASH = make_mat('素模·绦（缎光）', (0.66, 0.65, 0.61), rough=0.48)
M_SASH_P = make_mat('素模·结（缎光）', (0.68, 0.67, 0.63), rough=0.46)
M_JADE = make_mat('素模·玉（抛光）', (0.76, 0.75, 0.70), rough=0.22, spec=0.6)
M_PEARL = make_mat('素模·珠（抛光）', (0.82, 0.81, 0.77), rough=0.18, spec=0.6)
M_GOLD = make_mat('素模·饰（哑光）', (0.84, 0.83, 0.78), rough=0.40)
M_PAPER = make_mat('素模·笺（素面）', (0.80, 0.79, 0.75), rough=0.78)
M_SHOE = make_mat('素模·履', (0.68, 0.67, 0.63), rough=0.6)
M_WOOD = make_mat('座·紫檀', (0.055, 0.030, 0.018), rough=0.42, spec=0.5)
M_WOOD_HI = make_mat('座·木纹高光', (0.11, 0.060, 0.032), rough=0.38)
M_BACKDROP = make_mat('幕·暖灰', (0.14, 0.13, 0.12), rough=0.9)

# ---------------- 头部雕刻 ----------------
def build_head(cfg):
    """按年龄段逐点塑形：颅骨椭球为坯，高斯笔触推出眉弓/鼻梁/鼻翼/唇珠/颏/颧颊，收下颌，刻人中与口裂。"""
    rx, ry, rz = cfg['hrx'], cfg['hry'], cfg['hrz']
    cz = cfg['head_cz']
    nlat, nlon = 104, 144
    eye_z = cfg['eye_z']; eye_x = cfg['eye_x']
    nose_tip_z = cfg['nose_tip_z']; mouth_z = cfg['mouth_z']; chin_z = cfg['chin_z']
    brow_z = eye_z + cfg['brow_up']
    jaw = cfg['jaw']; cheek = cfg['cheek']; brow_ridge = cfg['brow_ridge']
    ybase = cfg['face_y_flat']  # 面部前表面略平
    verts=[]; cols=[]
    skin = cfg['skin_rgb']; lip = cfg['lip_rgb']; blush = cfg['blush_rgb']; brow_col = cfg['brow_rgb']
    eye_cy = None
    for i in range(nlat+1):
        ph = math.pi*i/nlat; dz = math.cos(ph); sp = math.sin(ph)
        for j in range(nlon):
            th = 2*math.pi*j/nlon
            dx = sp*math.cos(th); dy = sp*math.sin(th)
            # 椭球坯
            x = rx*dx; y0 = ry*dy; z0 = rz*dz*(cfg.get('face_bottom_squash',1.0) if dz<0 else 1.0)
            # 下颌收分（下半脸向颏部收窄，颊侧柔化）
            tn = dz
            if tn < 0.05:
                f = smoothstep((0.05 - tn)/1.05)
                x *= (1.0 - jaw*f)
                # 颏部略向前送
                if dy < 0: y0 -= 0.004*f*abs(dy)
            # 前脸压平一点，便于五官起伏
            if dy < 0:
                y0 *= (1.0 - cfg['face_flat']*(-dy)**2)
            p = Vector((x, y0, z0))
            f = lambda cx,cy2,cz2,sx,sy,sz: gauss3((p.x,p.y,p.z),(cx,cy2,cz2),(sx,sy,sz))
            di = Vector((0,0,0))
            fy = -ry  # 局部前表面参考
            # 额头饱满
            g = f(0, fy, rz*0.62, rx*0.62, ry, rz*0.34); di.y -= cfg['forehead']*g
            # 颞部微收
            for sgn in (-1,1):
                g = f(sgn*rx*0.86, fy*0.25, eye_z+0.030, 0.020, 0.035, 0.030); di.x -= sgn*0.0022*g
            # 眼窝凹陷（上内深、外浅）
            for sgn in (-1,1):
                g = f(sgn*eye_x, fy*0.72, eye_z+0.002, eye_x*0.72, 0.030, cfg['eye_socket_h'])
                di.y += cfg['socket_depth']*g
                di.z -= 0.0006*g  # 眼窝下缘略退
            # 眉弓（黛玉两弯罥烟眉：内端蹙起微高）
            for sgn in (-1,1):
                g1 = f(sgn*(eye_x*0.55), fy*0.90, brow_z+0.002, 0.022, 0.020, 0.007)
                g2 = f(sgn*(eye_x*1.55), fy*0.78, brow_z+0.004, 0.018, 0.020, 0.006)
                di.y -= brow_ridge*(0.9*g1 + 0.6*g2)
            # 眉心微蹙（幼年淡、少年略明显）
            g = f(0, fy*0.92, brow_z-0.003, 0.0065, 0.012, 0.012); di.y -= cfg['glabella']*g
            # 鼻梁（山根低起→鼻尖圆润）
            for t in range(6):
                tt = t/5.0
                zz = lerp(brow_z-0.018, nose_tip_z, tt)
                yy = lerp(fy*0.86, fy*0.96, tt)
                g = f(0, yy, zz, cfg['nose_w']*(0.85+0.30*tt), 0.018, 0.013)
                di.y -= cfg['nose_h']*(0.40+0.60*tt)*g
            # 鼻尖
            g = f(0, fy*0.98, nose_tip_z, cfg['nose_tip_w'], 0.016, 0.010); di.y -= cfg['nose_tip_h']*g; di.z -= 0.0018*g
            # 鼻翼
            for sgn in (-1,1):
                g = f(sgn*cfg['nose_tip_w']*0.85, fy*0.86, nose_tip_z-0.003, 0.0075, 0.012, 0.0065)
                di.y -= cfg['ala_h']*g; di.x += sgn*0.0016*g
            # 鼻孔底微凹
            for sgn in (-1,1):
                g = f(sgn*0.0068, fy*0.85, nose_tip_z-0.0055, 0.0035, 0.008, 0.0028); di.y += 0.0022*g
            # 人中沟
            g = f(0, fy*0.93, lerp(nose_tip_z, mouth_z, 0.45), 0.0032, 0.010, 0.008); di.y += 0.0018*g
            # 颧颊（幼年婴儿肥更圆，少年清减）
            for sgn in (-1,1):
                g = f(sgn*rx*0.55, fy*0.55, eye_z-0.030, 0.026, 0.030, 0.022)
                di.y -= cheek*g; di.x += sgn*cheek*0.35*g
            # 颊脂（孩童苹果肌 / 少年薄腮）
            for sgn in (-1,1):
                g = f(sgn*rx*0.52, fy*0.62, mouth_z+0.010, 0.020, 0.024, 0.018)
                di.y -= cfg['cheek']*0.55*g
            # 面颊凹陷（少年清瘦）
            if cfg['hollow'] > 0:
                for sgn in (-1,1):
                    g = f(sgn*rx*0.62, fy*0.42, mouth_z+0.005, 0.016, 0.026, 0.018); di.y += cfg['hollow']*g; di.x -= sgn*0.0018*g
            # 上唇 / 下唇 / 唇峰 / 口裂 / 嘴角
            g = f(0, fy*0.90, mouth_z+0.0052, cfg['mouth_w']*0.78, 0.014, 0.0046); di.y -= cfg['lip_h']*g
            g = f(0, fy*0.90, mouth_z-0.0052, cfg['mouth_w']*0.68, 0.015, 0.0052); di.y -= cfg['lip_h']*1.12*g
            for sgn in (-1,1):
                g = f(sgn*cfg['mouth_w']*0.30, fy*0.90, mouth_z+0.0062, 0.0045, 0.010, 0.0030); di.y -= 0.0022*g  # 唇珠
            g = f(0, fy*0.91, mouth_z, cfg['mouth_w']*0.92, 0.012, 0.0018); di.y += 0.0046*g  # 口裂
            for sgn in (-1,1):
                g = f(sgn*cfg['mouth_w'], fy*0.80, mouth_z-0.001, 0.0045, 0.012, 0.0042); di.y += 0.0032*g  # 嘴角微陷
            # 下唇下方颏唇沟
            g = f(0, fy*0.90, mouth_z-0.012, 0.012, 0.012, 0.005); di.y += 0.0022*g
            # 下巴（秀气微尖）
            g = f(0, fy*0.86, chin_z, cfg['chin_w'], 0.020, 0.013); di.y -= cfg['chin_h']*g; di.z -= 0.0025*g
            p += di
            # 素模：不用色彩，只用极浅的暖灰明暗点出眼窝、鼻翼、口裂（精雕瓷塑的积釉感）
            col = Vector((0.74, 0.72, 0.68))
            for sgn in (-1,1):
                ws = gauss3((p.x,p.y,p.z),(sgn*eye_x, fy*0.78, eye_z+0.004),(0.018,0.03,0.011))
                col = col.lerp(Vector((0.60,0.58,0.54)), 0.42*ws)
            for sgn in (-1,1):
                wn = gauss3((p.x,p.y,p.z),(sgn*cfg['nose_tip_w']*0.9, fy*0.86, nose_tip_z-0.004), (0.0038,0.008,0.0028))
                wn_all = wn
            w_lip = 0.0
            if dy < 0:
                w_up = gauss3((p.x,p.y+0.005,p.z),(0, fy*0.90, mouth_z+0.0048), (cfg['mouth_w']*0.85,0.02,0.0036))
                w_lo = gauss3((p.x,p.y+0.005,p.z),(0, fy*0.90, mouth_z-0.0046), (cfg['mouth_w']*0.72,0.02,0.0040))
                w_lip = min(1.0, 1.15*(w_up+w_lo))
            col = col.lerp(Vector((0.52,0.50,0.47)), 0.92*min(1.0,w_lip*1.25))
            wc = gauss3((p.x,p.y,p.z),(0, fy*0.92, mouth_z),(cfg['mouth_w']*0.9,0.02,0.0012))
            col = col.lerp(Vector((0.06,0.055,0.05)), 0.95*wc)
            col = col.lerp(Vector((0.56,0.54,0.50)), 0.30*wn_all)
            verts.append((p.x, p.y, p.z+cz)); cols.append((col.x, col.y, col.z))
    faces=[]
    for i in range(nlat):
        for j in range(nlon):
            a=i*nlon+j; b=i*nlon+(j+1)%nlon; c=(i+1)*nlon+(j+1)%nlon; d=(i+1)*nlon+j
            if i==0: faces.append((a,c,d))
            elif i==nlat-1: faces.append((a,b,d))
            else: faces.append((a,b,c,d))
    ob = mesh_obj('面·手塑', verts, faces, mat=M_SKIN_VC, col_attr='Col', cols=cols)
    return ob, cfg

def front_y(cfg, x, z):
    rz=cfg['hrz']; rx=cfg['hrx']; ry=cfg['hry']; cz=cfg['head_cz']
    zz=(z-cz)/rz; xx=x/rx
    q=1.0-xx*xx-zz*zz
    if q<=0: q=0.0001
    return -ry*math.sqrt(q)

def build_ears(cfg):
    """耳：薄椭球贴颅侧微外张，耳轮为后上方卷边，正面只见薄缘不挡颊。"""
    cz=cfg['head_cz']; rx=cfg['hrx']; rz=cfg['hrz']; eye_z=cfg['eye_z']
    obs=[]
    for sgn in (-1,1):
        c=Vector((sgn*(rx*0.955), 0.019, cz+eye_z-0.010))
        rot=Matrix.Rotation(sgn*math.radians(-24), 3, 'Z') @ Matrix.Rotation(math.radians(9), 3, 'X')
        ob = ellipsoid('耳'+('左' if sgn>0 else '右'), c, (0.0062, 0.0145, 0.0255), M_SKIN, seg=24, rings=16, rot=rot)
        obs.append(ob)
        # 耳轮外缘：沿耳廓上、后一圈卷起
        pts=[]
        for k in range(24):
            a=2*math.pi*k/24
            loc=Vector((sgn*0.0035, 0.0135*math.cos(a)+0.0015, 0.0235*math.sin(a)))
            pts.append(c + rot @ loc)
        obs.append(tube_path('耳轮', pts, 0.0026, M_SKIN, seg=8))
        # 耳垂小珠
        obs.append(ellipsoid('耳垂', c + rot @ Vector((sgn*0.001, 0.004, -0.026)), (0.0048,0.0062,0.0062), M_SKIN, seg=14, rings=10))
    return obs

def build_eyes(cfg, gaze=(-0.10,-1.0,-0.10)):
    cz=cfg['head_cz']; eye_x=cfg['eye_x']; eye_z=cfg['eye_z']; r=cfg['eye_r']
    obs=[]
    for sgn in (-1,1):
        ex = sgn*eye_x; ez = cz+eye_z
        ey = front_y(cfg, ex, ez) + cfg['eye_inset']
        C = Vector((ex, ey, ez))
        obs.append(ellipsoid('眼球'+('左' if sgn>0 else '右'), C, (r, r, r), M_SCLERA, seg=40, rings=28))
        g = Vector((gaze[0], gaze[1], gaze[2])).normalized()
        if sgn > 0: g = Vector((g.x+0.05, g.y, g.z)).normalized()
        R = g.to_track_quat('Z','Y').to_matrix()
        ir = cfg['iris_r']
        obs.append(ellipsoid('虹膜', C + g*(r*0.985), (ir, ir, 0.0016), M_IRIS, seg=32, rings=16, rot=R))
        obs.append(ellipsoid('瞳孔', C + g*(r*0.995), (ir*0.44, ir*0.44, 0.0012), M_PUPIL, seg=24, rings=12, rot=R))
        gl = g + Vector((0.30, 0, 0.45)); gl.normalize()
        obs.append(ellipsoid('眼光', C + g*(r+0.0012) + gl*(ir*0.42), (ir*0.17, ir*0.17, 0.0008), M_GLINT, seg=12, rings=8, rot=R))
        # 上下眼睑：贴着眼球曲率的壳片，留出杏仁形睑裂
        Rl = r + 0.0017
        ew = cfg['eye_w']; up_h = cfg['lid_up']; lo_h = cfg['lid_lo']; tilt = cfg['eye_tilt']
        for upper in (True, False):
            nu, nv = 20, 8
            verts=[]; cols=[]
            for iu in range(nu+1):
                u = -1.0 + 2.0*iu/nu
                xl = u*ew
                base_z = (up_h*max(0.0,1.0-u*u) if upper else -lo_h*max(0.0,1.0-u*u)) + tilt*u*sgn
                for iv in range(nv+1):
                    v = iv/nv
                    if upper:
                        zl = base_z + v*(cfg['lid_band_up']*(1.0-0.35*u*u))
                        dz = zl - 0.0
                    else:
                        zl = base_z - v*cfg['lid_band_lo']
                        dz = zl
                    dx = xl
                    q = Rl*Rl - dx*dx - dz*dz
                    dy = -math.sqrt(max(q, 1e-8))
                    pos = C + Vector((dx, dy, dz))
                    # 睑缘微厚、外眼角略上挑
                    verts.append(pos)
                    # 素模：睑缘稍深（积釉阴影）
                    base = Vector((0.74, 0.72, 0.68))
                    if upper and v < 0.22:
                        base = base.lerp(Vector((0.56,0.54,0.50)), 0.38*(1.0-v/0.22))
                    if not upper and v < 0.2:
                        base = base.lerp(Vector((0.62,0.60,0.56)), 0.35*(1.0-v/0.2))
                    cols.append((base.x, base.y, base.z))
            faces=[]
            for iu in range(nu):
                for iv in range(nv):
                    a=iu*(nv+1)+iv; b=(iu+1)*(nv+1)+iv; c=(iu+1)*(nv+1)+iv+1; d=iu*(nv+1)+iv+1
                    faces.append((a,b,c,d) if upper else (a,d,c,b))
            obs.append(mesh_obj('上睑' if upper else '下睑', verts, faces, mat=M_SKIN_VC, col_attr='Col', cols=cols, solidify=0.0011))
            if upper:
                # 上睑缘睫线（细黛线）
                pts=[]
                for iu in range(nu+1):
                    u = -1.0 + 2.0*iu/nu
                    xl=u*ew
                    zl=up_h*max(0.0,1.0-u*u)+tilt*u*sgn
                    q=Rl*Rl-xl*xl-zl*zl; dy=-math.sqrt(max(q,1e-8))
                    pts.append(C+Vector((xl, dy-0.0008, zl)))
                rad=[0.0007+0.0007*math.sin(math.pi*i0/nu) for i0 in range(nu+1)]
                obs.append(tube_path('睫线', pts, rad, M_BROW, seg=6))
                # 外眼角两三根睫毛（微翘）
                for k in range(4):
                    u0=0.55+0.11*k; xl=u0*ew*sgn; zl=up_h*max(0.0,1.0-u0*u0)+tilt*u0*sgn
                    q=Rl*Rl-xl*xl-zl*zl; dy=-math.sqrt(max(q,1e-8))
                    p0=C+Vector((xl, dy-0.0008, zl))
                    p1=p0+Vector((sgn*0.0035, -0.0025, 0.0032))
                    obs.append(tube_path('睫', [p0, p1], [0.00055, 0.00015], M_BROW, seg=5))
    return obs

def build_brows(cfg):
    obs=[]
    cz=cfg['head_cz']; brow_z=cfg['eye_z']+cfg['brow_up']
    for sgn in (-1,1):
        pts=[]; widths=[]
        n=18
        x0=cfg['eye_x']*0.42; x1=cfg['eye_x']*1.95
        for i in range(n+1):
            t=i/n
            x=sgn*lerp(x0,x1,t)
            # 罥烟眉：内端蹙起略高，中段平缓下弯，外端轻垂收尖
            z = cz+brow_z + 0.0030*math.exp(-((t-0.18)/0.24)**2) - 0.0016*t
            y = front_y(cfg, x, z) - 0.0028
            pts.append((x,y,z))
            widths.append(0.00185*(0.35+0.85*math.sin(math.pi*min(1.0,t*0.85+0.15))))
        # 眉作为贴面薄带
        secs=[]
        for (p,w) in zip(pts,widths):
            secs.append((p, Vector((0,0,w)), Vector((0,-0.0008,0))))
        obs.append(ribbon('眉'+('左' if sgn>0 else '右'), secs, M_BROW))
    return obs

# ---------------- 发型 ----------------
def hair_lock(name, pts_xz, rads, cfg, offset=0.005, flat=1.9):
    """贴颅塑出的中分鬓发片：外扩半径压在皮面外，flat 展宽成片。"""
    pts=[]
    for (x,z) in pts_xz:
        xx=max(-cfg['hrx']*0.965, min(cfg['hrx']*0.965, x))
        y=front_y(cfg, xx, z) - offset
        pts.append((x,y,z))
    return tube_path(name, pts, rads, M_HAIR, seg=10, flat=flat)

def build_hair_cap(cfg, variant):
    """参数化发壳：经线自颅顶落到光滑发际线（前额经线按发际弧收束，耳后扫向项窝），边界无锯齿。"""
    rx, ry, rz, cz = cfg['hrx'], cfg['hry'], cfg['hrz'], cfg['head_cz']
    off = 0.0060 if variant=='child' else 0.0062
    nt, nv = 168, 44
    def phi_bound(a):
        # a: |方位角|，0=正前，pi/2=耳侧，pi=后脑；单一光滑曲线：额际→鬓角→耳上拱起→耳后落项窝
        a=abs(a)
        front_end=math.radians(74.0)
        ear_top=math.radians(70.0)
        back_end=math.radians(146.0)
        if a <= math.radians(60):
            tt=a/math.radians(60)
            zh = 0.60 - 0.36*smoothstep(max(0.0,(tt-0.10)/0.90))
            return math.acos(max(-0.02,min(0.995,zh)))
        if a <= math.radians(82):
            u=(a-math.radians(60))/(math.radians(82)-math.radians(60))
            return lerp(front_end, ear_top, smoothstep(u))
        if a <= math.radians(100):
            u=(a-math.radians(82))/(math.radians(100)-math.radians(82))
            return lerp(ear_top, math.radians(72.0), smoothstep(u))
        if a <= math.radians(136):
            u=(a-math.radians(100))/(math.radians(136)-math.radians(100))
            return lerp(math.radians(72.0), back_end, smoothstep(u))
        return back_end
    verts=[]; 
    # 顶点：先顶冠极点，再逐环
    verts.append(Vector((0,0,rz+off+cz)))
    ring_idx=[]
    for iv in range(1,nv+1):
        v=iv/nv
        idx=[]
        for it in range(nt):
            th = -math.pi + 2*math.pi*it/nt   # 方位角，0 正前
            pb = phi_bound(th)
            ph = max(1e-4, v*pb)
            sp=math.sin(ph); cp=math.cos(ph)
            dx = sp*math.sin(th); dy = -sp*math.cos(th); dz = cp
            p=Vector(((rx+off)*dx, (ry+off)*dy, (rz+off)*dz + cz))
            # 向量归一方向用于位移
            nrm=Vector((dx/rx, dy/ry, dz/rz)); nrm.normalize()
            r_off=0.0
            # 中分发沟（前额→顶）
            if dy < 0.12 and dz > 0.18:
                r_off -= 0.0032*math.exp(-((dx)/0.06)**2)
            # 发丝放射细纹
            edge_fade = smoothstep((1.0-v)/0.18)
            r_off += (0.00085*math.sin(26*th+0.4*v) + 0.00045*math.sin(53*th+1.1))*(0.25+0.75*edge_fade)
            # 额角与鬓边向髻收拢的浅脊
            r_off += 0.0006*math.sin(9*th+2.0)*smoothstep((dz-0.1)/0.5)
            p += nrm*r_off
            idx.append(len(verts)); verts.append(p)
        ring_idx.append(idx)
    faces=[]
    for it in range(nt):
        faces.append((0, ring_idx[0][it], ring_idx[0][(it+1)%nt]))
    for ir in range(len(ring_idx)-1):
        A=ring_idx[ir]; B=ring_idx[ir+1]
        for it in range(nt):
            faces.append((A[it], B[it], B[(it+1)%nt], A[(it+1)%nt]))
    return mesh_obj('发·顶', verts, faces, mat=M_HAIR, solidify=0.0050)

def build_back_hair(cfg, variant):
    cz=cfg['head_cz']; rx=cfg['hrx']; ry=cfg['hry']; rz=cfg['hrz']
    if variant=='child':
        zs=[cz+rz*0.20, cz-0.015, cz-0.060, cz-0.105, cz-0.150, cz-0.190, cz-0.225]
        wds=[0.074, 0.078, 0.078, 0.072, 0.062, 0.046, 0.020]
    else:
        zs=[cz+rz*0.20, cz-0.015, cz-0.060, cz-0.110, cz-0.170, cz-0.240, cz-0.320, cz-0.400, cz-0.470]
        wds=[0.072, 0.076, 0.076, 0.072, 0.066, 0.060, 0.052, 0.040, 0.018]
    nu=36
    verts=[]
    for iz,z in enumerate(zs):
        t=iz/(len(zs)-1); w=wds[iz]
        yfront = ry + 0.010 + 0.038*smoothstep(t*1.4) + 0.018*math.sin(t*math.pi*0.9)
        yfront = min(yfront, 0.145 if variant!='child' else 0.092)
        for iu in range(nu+1):
            u=-1+2*iu/nu; x=u*w
            bulge=0.014*(1-u*u)+0.0035*math.cos(9*math.pi*u)
            ridge=0.0016*math.sin(20*math.pi*u+0.4*t)+0.0009*math.sin(43*math.pi*u)
            y=yfront+bulge*0.4+ridge
            zz=z+0.005*(1-u*u)*math.sin(t*math.pi)
            verts.append((x,y,zz))
    faces=[]
    for iz in range(len(zs)-1):
        for iu in range(nu):
            a=iz*(nu+1)+iu; b=iz*(nu+1)+iu+1; c=(iz+1)*(nu+1)+iu+1; d=(iz+1)*(nu+1)+iu
            faces.append((a,b,c,d))
    return mesh_obj('发·垂发', verts, faces, mat=M_HAIR, solidify=0.018)

def hair_bun(name, center, radii, rot=None):
    return ellipsoid(name, center, radii, M_HAIR, seg=40, rings=24, rot=rot)

def build_hair_child(cfg):
    cz=cfg['head_cz']; rx=cfg['hrx']; rz=cfg['hrz']
    obs=[build_hair_cap(cfg,'child'), build_back_hair(cfg,'child')]
    # 双丫髻
    for sgn in (-1,1):
        C=Vector((sgn*0.057, 0.006, cz+rz*0.895))
        R=Matrix.Rotation(sgn*math.radians(-22),3,'Y') @ Matrix.Rotation(math.radians(10),3,'X')
        obs.append(hair_bun('丫髻', C, (0.030,0.034,0.033), rot=R))
        # 缠绕髻身的绞发（两条凸棱顺髻面绕过）
        for kk,(rr,zz,tub) in enumerate([(0.0288,-0.010,0.0046),(0.0282,0.010,0.0042)]):
            pts=[C + R @ Vector((rr*math.cos(2*math.pi*k/40), rr*0.95*math.sin(2*math.pi*k/40), zz+0.004*math.sin(2*2*math.pi*k/40+kk))) for k in range(40)]
            obs.append(tube_path('髻纹', pts, tub, M_HAIR, seg=8, cap=False))
        # 髻根丝带与双飘带
        obs.append(torus('髻带', C+Vector((0,0,-0.024)), 0.0285, 0.0042, M_SASH, axis='Z', seg=40, tseg=8))
        obs.append(ellipsoid('髻带结', C+Vector((sgn*0.029,-0.010,-0.019)), (0.010,0.008,0.009), M_SASH_P, seg=14, rings=10))
        for k in range(2):
            pts=[]
            for i in range(16):
                t=i/15
                sx=sgn*(0.028 + 0.016*math.sin(t*math.pi*0.95) - 0.008*t + 0.0035*k)
                sy=0.010 + 0.026*math.sin(t*1.8+0.6*k) + 0.020*t + 0.005*math.sin(t*8.0+k*2.0)
                sz=-0.026 - (0.190+0.014*k)*t
                pts.append(C+Vector((sx, sy, sz)))
            secs=[]
            for i,p in enumerate(pts):
                t=i/15
                secs.append((p, Vector((0.0042+0.0016*math.sin(math.pi*t),0.0014*math.cos(t*5+k),0.0)), Vector((0,0.0010,0))))
            obs.append(ribbon('髻飘带', secs, M_SASH))
        # 鬓边珠花（三瓣梅花 + 珠心）
        for k in range(5):
            a=2*math.pi*k/5 + math.pi/2
            pc=C+Vector((sgn*0.010+0.008*math.cos(a), -0.033, 0.008+0.008*math.sin(a)))
            obs.append(ellipsoid('珠花瓣', pc, (0.0055,0.0042,0.0055), M_PEARL, seg=14, rings=8))
        obs.append(ellipsoid('珠花心', C+Vector((sgn*0.010,-0.038,0.008)), (0.0038,0.0038,0.0038), M_JADE, seg=12, rings=8))
    # 后垂发分股收束（在披发外加两道束发带）
    for k,zt in enumerate([cz-0.11, cz-0.175]):
        yy=0.096 + 0.012*k
        obs.append(torus('束发带', (0, yy+0.012, zt), 0.072-0.012*k, 0.0042, M_SASH, axis='Y', seg=48, tseg=8, squash=0.32))
    return obs

def build_hair_teen(cfg):
    cz=cfg['head_cz']; rx=cfg['hrx']; rz=cfg['hrz']; ry=cfg['hry']
    obs=[build_hair_cap(cfg,'teen'), build_back_hair(cfg,'teen')]
    # 顶后垂鬟髻
    C=Vector((0.0, 0.028, cz+rz+0.020))
    obs.append(hair_bun('垂鬟髻', C, (0.034,0.040,0.032), rot=Matrix.Rotation(math.radians(-14),3,'X')))
    for kk,(rr,zz,tub) in enumerate([(0.0326,-0.006,0.0034),(0.0318,0.010,0.0030)]):
        pts=[C+Vector((rr*math.cos(2*math.pi*k/40), rr*1.18*math.sin(2*math.pi*k/40), zz+0.004*math.sin(2*2*math.pi*k/40+kk))) for k in range(40)]
        obs.append(tube_path('髻纹', pts, tub, M_HAIR, seg=8, cap=False))
    # 髻箍
    ring=[C+Vector((0.0335*math.cos(2*math.pi*k/36), 0.0395*math.sin(2*math.pi*k/36), -0.024)) for k in range(36)]
    obs.append(tube_path('髻箍', ring, 0.0036, M_TRIM_G, seg=8, cap=False))
    # 白玉兰花簪
    p0=C+Vector((-0.060,0.000,-0.004)); p1=C+Vector((0.066,0.010,0.028))
    obs.append(tube_path('玉簪', [p0, p0.lerp(p1,0.5), p1], [0.0034,0.0044,0.0022], M_JADE, seg=10))
    B=p1
    for k in range(5):
        a=2*math.pi*k/5
        pet=B+Vector((0.010*math.cos(a), 0.003*math.sin(a), 0.008*math.sin(a)))
        obs.append(ellipsoid('玉兰瓣', pet, (0.009,0.004,0.012), M_JADE, seg=16, rings=10, rot=Matrix.Rotation(a,3,'Y') @ Matrix.Rotation(math.radians(24),3,'X')))
    obs.append(ellipsoid('玉兰花心', B+Vector((0.003,-0.003,0.003)), (0.006,0.0055,0.0055), M_TRIM_G, seg=14, rings=8))
    # 眉心花钿：五瓣小珠花，贴额心（高眉上两指）
    zf=cz+rz*0.50
    yf=front_y(cfg,0.0,zf)
    obs.append(ellipsoid('花钿心', Vector((0,yf-0.0042,zf)), (0.0042,0.0020,0.0042), M_PEARL, seg=14, rings=8))
    for k in range(5):
        aa=2*math.pi*k/5 - math.pi/2
        obs.append(ellipsoid('花钿瓣', Vector((0.0070*math.cos(aa), yf-0.0040, zf+0.0070*math.sin(aa))), (0.0036,0.0018,0.0036), M_PEARL, seg=12, rings=8))
    # 脑后披发丝带
    for sgn in (-1,1):
        pts=[]
        for k in range(12):
            t=k/11
            pts.append((sgn*(0.040+0.010*t), 0.084+0.010*math.sin(t*2.4)+0.012*t, cz-0.02-0.28*t))
        secs=[]
        for i,p in enumerate(pts):
            w=0.009+0.004*math.sin(math.pi*i/11)
            secs.append((p, Vector((w,0,0)), Vector((0,0.002,0))))
        obs.append(ribbon('发带', secs, M_ROBE_B))
    return obs

# ---------------- 躯干与衣装 ----------------
def build_loft_ring(name, prof, zs, nseg, mat, fold_fn=None, solid=0.004, cap_top=False):
    verts=[]; faces=[]
    for z in zs:
        rx,ry,cy = interp_prof(prof, z)
        for j in range(nseg):
            th=2*math.pi*j/nseg
            ro = fold_fn(z, th, rx, ry) if fold_fn else 0.0
            verts.append(((rx+ro)*math.cos(th), cy+(ry+ro)*math.sin(th), z))
    for i in range(len(zs)-1):
        for j in range(nseg):
            a=i*nseg+j; b=i*nseg+(j+1)%nseg; c=(i+1)*nseg+(j+1)%nseg; d=(i+1)*nseg+j
            faces.append((a,b,c,d))
    ob = mesh_obj(name, verts, faces, mat=mat, solidify=solid)
    return ob

def torso_y(prof, x, z, inflate=0.0):
    rx,ry,cy = interp_prof(prof, z)
    rx=max(rx+inflate,1e-4); ry=max(ry+inflate,1e-4)
    q=1.0-(x/rx)**2
    if q<=0.0002: q=0.0002
    return cy - ry*math.sqrt(q)

def ribbon_on_torso(name, prof, xz_pts, width, thick, offset, mat):
    secs=[]
    pts=[Vector((x, torso_y(prof,x,z,offset)-0.002, z)) for x,z in xz_pts]
    n=len(pts)
    for i,p in enumerate(pts):
        if i==0: t=pts[1]-pts[0]
        elif i==n-1: t=pts[-1]-pts[-2]
        else: t=pts[i+1]-pts[i-1]
        t.normalize()
        side=Vector((-t.z, 0, t.x)); side.normalize()
        w=width*(0.5+0.5*math.sin(math.pi*min(1.0,0.15+0.8*i/(n-1)))) if False else width
        secs.append((p, side*(w*0.5), Vector((0,-thick*0.5,0))))
    return ribbon(name, secs, mat)

def build_collar(prof, cfg, variant):
    obs=[]
    sh=cfg['shoulder_z']; waist=cfg['waist_z']; chest=sh-0.085
    # 外领（右衽：观者左→右下斜掩）
    if variant=='child':
        pathA=[(0.032,sh-0.004),(0.027,sh-0.024),(0.017,sh-0.046),(0.000,chest+0.012),(-0.034,chest-0.030),(-0.070,waist+0.050),(-0.080,waist+0.030)]
        pathB=[(-0.032,sh-0.004),(-0.026,sh-0.026),(-0.012,sh-0.050),(-0.001,chest+0.008)]
        pathI1=[(0.025,sh+0.006),(0.018,sh-0.012),(0.007,sh-0.034),(0.000,chest+0.022)]
        pathI2=[(-0.025,sh+0.006),(-0.018,sh-0.012),(-0.007,sh-0.034),(0.002,chest+0.026)]
        wA,wB,wI=0.020,0.017,0.011
    else:
        pathA=[(0.033,sh-0.004),(0.028,sh-0.026),(0.017,sh-0.052),(0.000,chest+0.016),(-0.036,chest-0.032),(-0.072,waist+0.060),(-0.084,waist+0.036)]
        pathB=[(-0.033,sh-0.004),(-0.027,sh-0.028),(-0.012,sh-0.054),(0.001,chest+0.012)]
        pathI1=[(0.025,sh+0.008),(0.018,sh-0.012),(0.008,sh-0.036),(0.000,chest+0.028)]
        pathI2=[(-0.025,sh+0.008),(-0.018,sh-0.012),(-0.008,sh-0.036),(0.002,chest+0.032)]
        wA,wB,wI=0.021,0.018,0.011
    obs.append(ribbon_on_torso('领·内右', prof, pathB, wB, 0.0045, 0.0035, M_TRIM_W))
    obs.append(ribbon_on_torso('领·外右衽', prof, pathA, wA, 0.0045, 0.0055, M_TRIM_W))
    if variant!='child':
        obs.append(ribbon_on_torso('领·中衣左', prof, pathI1, wI, 0.0035, 0.0025, M_SASH))
        obs.append(ribbon_on_torso('领·中衣右', prof, pathI2, wI, 0.0035, 0.0025, M_SASH))
    # 后领圈
    secs=[]; yc_t, ry_n = 0.010, 0.042 if variant=='child' else 0.040
    rxn = 0.044 if variant=='child' else 0.042
    for i in range(23):
        a=math.pi*(0.08+0.84*i/22.0)  # 只取绕后一段，两端收细藏入领口
        x=rxn*math.cos(a); y=yc_t+ry_n*math.sin(a)
        hh=0.002+0.017*math.sin(math.pi*i/22.0)
        secs.append((Vector((x,y,sh+0.004)), Vector((0,0,hh)), Vector((math.cos(a)*0.003, math.sin(a)*0.003, 0))))
    obs.append(ribbon('后领', secs, M_TRIM_W))
    return obs

def build_upper_robe(prof, z_hem, z_top, mat, nseg=72):
    zs=[lerp(z_hem, z_top, i/44.0) for i in range(45)]
    def folds(z, th, rx, ry):
        # 衣身垂褶：下摆宽、腰间收，褶随垂坠减弱
        t=(z_top-z)/(z_top-z_hem)
        amp=0.0045*(0.35+0.65*t)
        return amp*(math.sin(7*th+0.4)*0.6 + math.sin(11*th+1.9)*0.4) * (0.4+0.6*math.sin(math.pi*min(1,t+0.2)))
    return build_loft_ring('衣身·上襦', prof, zs, nseg, mat, fold_fn=folds, solid=0.005)

def build_skirt(prof, z_hem, z_top, mat, nseg=160, nz=34, pleats=22, phase=0.0):
    zs=[lerp(z_hem, z_top, i/(nz-1)) for i in range(nz)]
    verts=[]; faces=[]
    for iz,z in enumerate(zs):
        rx,ry,cy=interp_prof(prof,z)
        t=(z_top-z)/(z_top-z_hem)  # 0腰 1摆
        amp=0.0018 + 0.0115*(t**1.35)
        for j in range(nseg):
            th=2*math.pi*j/nseg
            # 软褶：sin 的锐化波峰，褶脊圆润
            wave = 0.5+0.5*math.sin(pleats*th + phase + 0.35*math.sin(3*th))
            ro = amp*(wave**1.5 - 0.45) + 0.0022*math.sin(6*th+1.3+t*2.0)*t
            zz = z + 0.0035*(t**2)*math.sin(3*th+phase*1.7) + 0.0022*t*t*math.cos(9*th)
            verts.append(((rx+ro)*math.cos(th), cy+(ry+ro)*math.sin(th), zz))
    for i in range(nz-1):
        for j in range(nseg):
            a=i*nseg+j; b=i*nseg+(j+1)%nseg; c=(i+1)*nseg+(j+1)%nseg; d=(i+1)*nseg+j
            faces.append((a,b,c,d))
    return mesh_obj('裙·褶', verts, faces, mat=mat, solidify=0.005)

def build_sash(prof, z, height, mat, inflate=0.010):
    rx,ry,cy=interp_prof(prof,z)
    zs=[z-height*0.5, z-height*0.25, z+height*0.25, z+height*0.5]
    def folds(zz, th, rxx, ryy):
        return 0.0022*math.sin(5*th+0.7)+0.0012*math.sin(9*th)
    verts=[]; faces=[]
    nseg=96
    for zz in zs:
        rx,ry,cy=interp_prof(prof,zz)
        for j in range(nseg):
            th=2*math.pi*j/nseg
            ro=inflate+0.0022*math.sin(5*th+0.7)+0.0012*math.sin(9*th) - 0.0015*abs(zz-z)/(height*0.5)
            verts.append(((rx+ro)*math.cos(th), cy+(ry+ro)*math.sin(th), zz))
    for i in range(len(zs)-1):
        for j in range(nseg):
            a=i*nseg+j; b=i*nseg+(j+1)%nseg; c=(i+1)*nseg+(j+1)%nseg; d=(i+1)*nseg+j
            faces.append((a,b,c,d))
    return mesh_obj('腰带', verts, faces, mat=mat, solidify=0.006)

def build_sleeve(name, S, E, W, r0, cuff_h, cuff_v, bias_down, mat, n=30, seg=44, fold_seed=0.0):
    S=Vector(S); E=Vector(E); W=Vector(W)
    verts=[]; rings=[]
    def ring_at(t, shrink=1.0, back=0.0):
        c=(1-t)**2*S + 2*t*(1-t)*E + t*t*W
        tan=(2*(1-t)*(E-S)+2*t*(W-E)); tan.normalize()
        v=Vector((0,0,1)); v=(v - tan*v.dot(tan)); v.normalize()
        u=tan.cross(v); u.normalize()
        st=smoothstep(min(1.0,t*1.6))
        rh=lerp(r0, cuff_h, st)*shrink
        rv=lerp(r0*1.12, cuff_v, t**1.65)*shrink
        c = c - tan*back + v*(-bias_down*(t**1.8)*shrink)
        idx=[]
        for k in range(seg):
            a=2*math.pi*k/seg
            fold=0.0042*math.sin(6*a+fold_seed+2.4*t)*(0.25+0.75*t)*shrink
            # 袖口下缘垂坠拉长
            drop = 0.018*(t**2)*max(0.0,-math.sin(a))*shrink
            p = c + u*math.cos(a)*(rh+fold) + v*(math.sin(a)*(rv+fold) - drop)
            idx.append(len(verts)); verts.append(p)
        return idx
    for i in range(n+1):
        t=i/n
        rings.append(ring_at(t))
    # 袖口内腔：翻折回卷，形成袖筒厚度
    for k,(sh,back) in enumerate([(0.90,0.020),(0.80,0.045),(0.72,0.060)]):
        rings.append(ring_at(1.0, sh, back))
    faces=[]
    for i in range(len(rings)-1):
        for k in range(seg):
            faces.append((rings[i][k], rings[i][(k+1)%seg], rings[i+1][(k+1)%seg], rings[i+1][k]))
    faces.append(tuple(reversed(rings[0])))
    faces.append(tuple(rings[-1]))
    return mesh_obj(name, verts, faces, mat=mat)

def build_cape_cloud(prof, center_z, mat):
    """孩童云肩：贴肩坡披覆的八瓣如意云头。沿上襦肩部轮廓外扩，内环抱颈、外缘落肩，不穿胸不翘边。"""
    nseg, nr = 144, 12
    def lobe(th): return 0.68+0.075*math.cos(4*th)+0.035*math.cos(8*th)
    def surf(th, v):
        z=center_z + 0.022 - 0.070*(v**1.22)
        rx,ry,cy=interp_prof(prof, z)
        infl=0.009 + 0.006*v
        m=1.0 + (lobe(th)-0.68)*0.60*v
        zz=z + 0.006*(v**2)*math.cos(8*th)
        return ((rx+infl)*m*math.cos(th), cy+(ry+infl)*m*math.sin(th), zz)
    verts=[]; faces=[]
    for iv in range(nr+1):
        v=iv/nr
        for j in range(nseg):
            verts.append(surf(2*math.pi*j/nseg, v))
    for iv in range(nr):
        for j in range(nseg):
            a0=iv*nseg+j; b0=iv*nseg+(j+1)%nseg; c0=(iv+1)*nseg+(j+1)%nseg; d0=(iv+1)*nseg+j
            faces.append((a0,b0,c0,d0))
    ob=mesh_obj('云肩', verts, faces, mat=mat, solidify=0.0042)
    pts=[Vector(surf(2*math.pi*j/nseg, 1.0)) for j in range(nseg+1)]
    edge=tube_path('云肩缘线', pts, 0.0030, M_TRIM_G, seg=8, cap=False)
    return [ob, edge]

def _piecewise(x, xs, ys):
    if x<=xs[0]: return ys[0]
    if x>=xs[-1]: return ys[-1]
    for i in range(len(xs)-1):
        if x<=xs[i+1]:
            u=(x-xs[i])/(xs[i+1]-xs[i]); u=u*u*(3-2*u)
            return lerp(ys[i], ys[i+1], u)
    return ys[-1]

def build_bijia(prof, z_top, z_bot, mat, gap=0.085):
    """少年比甲：对襟无袖长背心。用高度场裁出领口弧、肩带与袖窿：绕后一整片，前开窄襟，下摆云头小波，缘边出线。"""
    nseg=132; nz=48
    th0=-math.pi*0.5+gap; span=2*math.pi-2*gap
    # 距前中角度 φ → 上缘高度：领口凹弧→肩上抬→袖窿落→后背抬→后领凹
    phi_k=[0.00,0.28,0.58,0.86,1.22,1.57,1.90,2.30,2.62,3.1416]
    top_k=[1.146,1.180,1.218,1.236,1.234,1.150,1.190,1.228,1.222,1.192]
    def top_at(theta):
        ph=abs(((theta+math.pi*0.5+math.pi)%(2*math.pi))-math.pi)
        return _piecewise(ph, phi_k, top_k)
    verts=[]
    for iz in range(nz+1):
        t=iz/nz
        for j in range(nseg+1):
            u=j/nseg; th=th0+span*u
            zt=top_at(th)
            z=lerp(zt, z_bot, t)
            rx,ry,cy=interp_prof(prof, z)
            infl=0.0060 + 0.0070*(t**1.5)
            zz=z + (0.010*(0.5+0.5*math.cos(10*math.pi*u)) if iz==nz else 0.0)
            ro=0.0028*math.sin(7*th+0.5)*t + 0.0014*math.sin(13*th)*t
            verts.append(((rx+infl+ro)*math.cos(th), cy+(ry+infl+ro)*math.sin(th), zz))
    W=nseg+1
    faces=[]
    for iz in range(nz):
        for j in range(nseg):
            a=iz*W+j; b=iz*W+j+1; c=(iz+1)*W+j+1; d=(iz+1)*W+j
            faces.append((a,b,c,d))
    ob=mesh_obj('比甲', verts, faces, mat=mat, solidify=0.0038)
    obs=[ob]
    # 对襟两条缘边（沿襟口曲线，贴衣面窄带）
    for u0 in (0.0,1.0):
        secs=[]
        th=th0+span*u0
        zt=top_at(th)
        for iz in range(nz+1):
            t=iz/nz; z=lerp(zt-0.003, z_bot+0.006, t)
            rx,ry,cy=interp_prof(prof, z)
            infl=0.0068+0.0070*(t**1.5)
            px=(rx+infl)*math.cos(th); py=cy+(ry+infl)*math.sin(th)
            tx=-math.sin(th)*(1 if u0==0 else -1); ty=math.cos(th)*(1 if u0==0 else -1)
            secs.append((Vector((px,py,z)), Vector((tx*0.008, ty*0.008, 0)), Vector((math.cos(th)*0.002, math.sin(th)*0.002, 0))))
        obs.append(ribbon('比甲缘'+('右' if u0==0 else '左'), secs, M_TRIM_W))
    return obs

def build_skirt_panel(prof, z_hem, z_top, mat, front=True, w_hem=0.075, w_top=0.045, offset=0.008):
    """裙门/蔽膝：前后平幅，压于褶裙之上，下缘起襕边。"""
    nz=20; nu=10
    verts=[]; faces=[]
    sgn=-1 if front else 1
    for iz in range(nz+1):
        t=iz/nz
        z=lerp(z_hem, z_top, t)
        rx,ry,cy=interp_prof(prof,z)
        w=lerp(w_hem, w_top, t)
        for iu in range(nu+1):
            u=-1+2*iu/nu
            x=u*w
            q=max(0.02, 1-(x/(rx+offset))**2)
            y=cy + sgn*((ry+offset)*math.sqrt(q) + 0.004*(1-u*u))
            zz=z + (0.005*math.sin(3*math.pi*u) if iz==0 else 0.0)
            verts.append((x,y,zz))
    W=nu+1
    for iz in range(nz):
        for iu in range(nu):
            a=iz*W+iu; b=iz*W+iu+1; c=(iz+1)*W+iu+1; d=(iz+1)*W+iu
            faces.append((a,b,c,d) if not front else (d,c,b,a))
    ob=mesh_obj('裙门'+('前' if front else '后'), verts, faces, mat=mat, solidify=0.004)
    # 襕边（下缘一横条 + 两侧细边）
    obs=[ob]
    # 下摆横襕
    secs=[]
    for iu in range(nu+1):
        u=-1+2*iu/nu; x=u*(w_hem-0.006); z=z_hem+0.018; rx,ry,cy=interp_prof(prof,z)
        q=max(0.02,1-(x/(rx+offset))**2); y=cy+sgn*((ry+offset+0.005)*math.sqrt(q))
        secs.append((Vector((x,y,z)), Vector((0,0,0.013)), Vector((0,-0.0025*sgn,0))))
    obs.append(ribbon('裙襕横边', secs, M_TRIM_G))
    return obs

def build_neck(cfg, variant):
    cz=cfg['head_cz']; sh=cfg['shoulder_z']
    r_top=0.0315 if variant=='child' else 0.0285
    r_bot=0.041 if variant=='child' else 0.037
    z_top=cz-0.050; z_bot=sh+0.006
    seg=40; nz=14
    verts=[]; faces=[]
    for iz in range(nz+1):
        t=iz/nz
        z=lerp(z_bot,z_top,t)
        r=lerp(r_bot,r_top,t**0.8)
        cy=lerp(0.012,0.018,t)
        for j in range(seg):
            th=2*math.pi*j/seg
            # 颈侧胸锁乳突肌微起
            m=0.0018*math.exp(-((abs(math.cos(th))-0.35)/0.3)**2)*smoothstep((t-0.15)/0.5)
            verts.append(((r+m)*math.cos(th), cy+(r*0.96+m)*math.sin(th), z))
    for iz in range(nz):
        for j in range(seg):
            a=iz*seg+j; b=iz*seg+(j+1)%seg; c=(iz+1)*seg+(j+1)%seg; d=(iz+1)*seg+j
            faces.append((a,b,c,d))
    return mesh_obj('颈', verts, faces, mat=M_SKIN)

def torus(name, center, R, r, mat, axis='Z', seg=48, tseg=10, squash=1.0):
    verts=[]; faces=[]
    for i in range(seg):
        a=2*math.pi*i/seg
        for j in range(tseg):
            b=2*math.pi*j/tseg
            if axis=='Z':
                p=Vector(((R+r*math.cos(b))*math.cos(a), (R+r*math.cos(b))*math.sin(a)*squash, r*math.sin(b)))
            elif axis=='Y':
                p=Vector(((R+r*math.cos(b))*math.cos(a), r*math.sin(b), (R+r*math.cos(b))*math.sin(a)*squash))
            else:
                p=Vector((r*math.sin(b), (R+r*math.cos(b))*math.cos(a), (R+r*math.cos(b))*math.sin(a)*squash))
            verts.append(p+Vector(center))
    for i in range(seg):
        for j in range(tseg):
            a=i*tseg+j; b=i*tseg+(j+1)%tseg; c=((i+1)%seg)*tseg+(j+1)%tseg; d=((i+1)%seg)*tseg+j
            faces.append((a,b,c,d))
    return mesh_obj(name, verts, faces, mat=mat)

def tapered_tassel(name, top, length, mat, nstr=9, spread=0.018, seed=0.0):
    obs=[]
    top=Vector(top)
    obs.append(ellipsoid('结珠', top+Vector((0,0,-0.006)), (0.010,0.010,0.011), mat, seg=16, rings=10))
    for k in range(nstr):
        a=2*math.pi*k/nstr+seed
        rr=0.004+0.003*(k%3)
        pts=[]
        n=7
        for i in range(n+1):
            t=i/n
            x=top.x + (spread*t + rr)*(math.cos(a))*smoothstep(t*1.4)
            y=top.y + (spread*t + rr)*(math.sin(a))*smoothstep(t*1.4)*0.65
            z=top.z - 0.010 - length*t
            pts.append((x,y,z))
        rad=[0.0026*(1-0.72*i/n) for i in range(n+1)]
        obs.append(tube_path('穗丝', pts, rad, mat, seg=6))
    return obs

def build_jade_pendant(knot_top, scale, mat_ring=M_JADE, mat_cord=M_SASH):
    """宫绦：结 + 双股绦带 + 玉璧/玉佩 + 流苏。"""
    obs=[]
    kt=Vector(knot_top)
    # 结
    obs.append(ellipsoid('绦结', kt, (0.022*scale,0.015*scale,0.018*scale), M_SASH_P, seg=20, rings=12))
    for sgn in (-1,1):
        obs.append(ellipsoid('绦耳', kt+Vector((sgn*0.032*scale, 0.0, 0.006*scale)), (0.026*scale,0.010*scale,0.015*scale), M_SASH_P, seg=18, rings=10, rot=Matrix.Rotation(sgn*0.35,3,'Y')))
    # 双股绦带
    for sgn in (-1,1):
        pts=[]
        for i in range(11):
            t=i/10
            pts.append((kt.x+ sgn*0.014*scale*(1-t) + 0.004*math.sin(t*3), kt.y-0.012-0.008*t, kt.z-0.008 - 0.205*scale*t))
        obs.append(tube_path('绦带', pts, [0.0065*scale*(1-0.25*i/10) for i in range(11)], mat_cord, seg=8, flat=0.5))
    # 玉环（璧形圆环）
    pz=kt.z-0.205*scale-0.030*scale
    obs.append(torus('玉璧', (kt.x, kt.y-0.012, pz), 0.026*scale, 0.007*scale, mat_ring, axis='Y', seg=40, tseg=10))
    # 玉璧上系绳
    obs.append(tube_path('系绳', [(kt.x,pz+0.020*scale, kt.z-0.20*scale),(kt.x,kt.y-0.014,pz+0.026*scale)], 0.004*scale, mat_cord, seg=6))
    # 流苏
    obs += tapered_tassel('流苏', (kt.x, kt.y-0.012, pz-0.030*scale), 0.105*scale, M_TRIM_W, nstr=9, spread=0.014*scale)
    return obs

def build_shoes(prof_skirt, z_hem, variant):
    obs=[]
    for sgn in (-1,1):
        rx,ry,cy=interp_prof(prof_skirt, max(z_hem,0.02))
        yy = cy - ry - 0.002
        rot=Matrix.Rotation(sgn*math.radians(10),3,'Z')
        zc=0.011 if variant=='child' else 0.013
        obs.append(ellipsoid('履', (sgn*0.040, yy+0.008, zc), (0.020,0.036,0.011), M_SHOE, seg=24, rings=14, rot=rot))
    return obs

# ---------------- 手、诗笺、手帕、佩饰 ----------------
def skirt_front_y(prof, z):
    rx,ry,cy=interp_prof(prof,z)
    return cy - ry

def build_pendant_follow(skirt_prof, z_attach, scale=1.0, mat_ring=M_JADE, mat_cord=M_SASH):
    obs=[]
    ya=skirt_front_y(skirt_prof, z_attach)
    kt=Vector((0.0, ya-0.016, z_attach))
    obs.append(ellipsoid('绦结', kt, (0.022*scale,0.015*scale,0.018*scale), M_SASH_P, seg=20, rings=12))
    for sgn in (-1,1):
        obs.append(ellipsoid('绦耳', kt+Vector((sgn*0.020*scale, 0.002, 0.008*scale)), (0.014*scale,0.007*scale,0.009*scale), M_SASH_P, seg=14, rings=8, rot=Matrix.Rotation(sgn*math.radians(28),3,'Y')))
    # 双股绦带：贴着裙面往下走
    for sgn in (-1,1):
        pts=[]
        for i in range(13):
            t=i/12
            z=kt.z-0.008 - 0.175*scale*t
            yy=skirt_front_y(skirt_prof, z)-0.020
            pts.append((kt.x*(1-t)+sgn*0.016*scale*(1-t)+0.002*math.sin(t*4), yy, z))
        obs.append(tube_path('绦带', pts, [0.0042*scale*(1-0.15*i/12) for i in range(13)], mat_cord, seg=8, flat=0.75))
    # 玉璧
    zr=kt.z-0.175*scale-0.032*scale
    yr=skirt_front_y(skirt_prof, zr)-0.024
    R=0.027*scale
    obs.append(torus('玉璧', (0, yr, zr), R, 0.0075*scale, mat_ring, axis='Y', seg=44, tseg=10))
    # 玉璧上雕螭纹小结（三粒微凸）
    for k in range(5):
        a=2*math.pi*k/6+0.4
        obs.append(ellipsoid('璧纹', (R*math.cos(a), yr-0.006, zr+R*math.sin(a)), (0.0045*scale,0.003*scale,0.0045*scale), mat_ring, seg=8, rings=6))
    # 系绳
    obs.append(tube_path('系绳', [(0, yr, zr+R),(0, yr-0.002, kt.z-0.19*scale)], 0.0038*scale, mat_cord, seg=6))
    # 流苏向下垂（贴裙前）
    zt=zr-R-0.010*scale
    yt=skirt_front_y(skirt_prof, zt)-0.028
    top=Vector((0,yt,zt))
    obs.append(ellipsoid('穗头', top+Vector((0,0,-0.006)), (0.010*scale,0.010*scale,0.011*scale), M_TRIM_W, seg=14, rings=10))
    for k in range(11):
        a=2*math.pi*k/11
        pts=[]
        L=0.095*scale+0.018*scale*RNG.random()
        for i in range(8):
            t=i/7
            z=top.z-0.012-L*t
            yy=skirt_front_y(skirt_prof, z)-0.024-0.004*t
            sp=0.014*scale*smoothstep(t*1.5)+0.003
            pts.append((sp*math.cos(a), yy+0.003*math.sin(a), z))
        obs.append(tube_path('穗丝', pts, [0.0026*scale*(1-0.72*i/7) for i in range(8)], M_TRIM_W, seg=5))
    return obs

def build_bow_simple(center, scale, mat):
    obs=[]
    c=Vector(center)
    obs.append(ellipsoid('小结', c, (0.022*scale,0.014*scale,0.018*scale), mat, seg=16, rings=10))
    for sgn in (-1,1):
        obs.append(ellipsoid('结翅', c+Vector((sgn*0.034*scale, 0.0, 0.010*scale)), (0.028*scale,0.010*scale,0.016*scale), mat, seg=16, rings=10, rot=Matrix.Rotation(sgn*math.radians(22),3,'Y')))
        pts=[]
        for i in range(9):
            t=i/8
            pts.append((c.x+sgn*(0.018+0.030*t)*scale, c.y-0.008-0.010*t, c.z-0.012-0.15*scale*t))
        obs.append(tube_path('垂带', pts, [0.0075*scale*(1-0.15*i/8) for i in range(9)], mat, seg=8, flat=0.35))
    return obs

def build_hanky(top, length=0.17, width=0.045):
    top=Vector(top)
    secs=[]
    n=14
    for i in range(n+1):
        t=i/n
        z=top.z-0.008-length*t
        x=0.012*math.sin(t*3.4)+0.006*math.sin(t*7.0)
        y=top.y - 0.010 - 0.012*math.sin(t*4.2) - 0.008*t
        w=width*(0.65+0.35*math.sin(math.pi*t*0.9+0.3))*(1-0.15*t)
        secs.append((Vector((x,y,z)), Vector((w,0.004*math.cos(t*5),0)), Vector((0,0.0025,0))))
    ob=ribbon('素帕', secs, M_TRIM_W)
    # 帕角小绣球
    ob2=ellipsoid('帕珠', (secs[-1][0].x, secs[-1][0].y-0.004, secs[-1][0].z-0.006), (0.008,0.008,0.008), M_PEARL, seg=12, rings=8)
    return [ob, ob2]

def build_scroll_and_hand(cuff_pt):
    """少年黛玉：袖口露出的右手，三指捻诗笺一卷；指节、拇指、腕、玉镯逐件雕出。"""
    obs=[]
    # 诗笺卷（斜持）
    A=Vector((-0.074,-0.145,0.915)); B=Vector((-0.114,-0.132,1.095))
    pts=[A.lerp(B,i/10) for i in range(11)]
    obs.append(tube_path('诗笺卷', pts, [0.0125+0.0012*math.sin(math.pi*i/10) for i in range(11)], M_PAPER, seg=20))
    for i in (0,10):
        obs.append(torus('卷轴头', pts[i], 0.0130, 0.0028, M_PAPER, axis='Z', seg=28, tseg=8))
    # 卷面覆页：薄纸一张绕卷
    secs=[]
    for i in range(9):
        t=i/8; c=A.lerp(B,0.05+0.9*t)
        secs.append((Vector((c.x-0.002,c.y-0.0135,c.z)), Vector((0.010,0.0,0.003)), Vector((0,0.0015,0))))
    obs.append(ribbon('笺页', secs, M_TRIM_W))
    # 系卷丝带
    cm=A.lerp(B,0.52)
    obs.append(torus('卷带', cm, 0.0145, 0.0032, M_SASH, axis='Z', seg=28, tseg=8))
    for sgn in (-1,1):
        tp=[cm+Vector((0.004*sgn, -0.015, 0.0)), cm+Vector((0.018*sgn, -0.020, -0.030)), cm+Vector((0.030*sgn, -0.018, -0.075))]
        obs.append(tube_path('带尾', tp, [0.0045,0.0045,0.0015], M_SASH, seg=6, flat=0.4))
    # 手：掌（在卷后）、四指（环卷前）、拇指
    palm=Vector((-0.086,-0.120,1.004))
    rot=Matrix.Rotation(math.radians(14),3,'Y') @ Matrix.Rotation(math.radians(-8),3,'X')
    obs.append(ellipsoid('掌', palm, (0.025,0.016,0.033), M_SKIN, seg=28, rings=18, rot=rot))
    # 腕（接入袖口）
    wp=[palm+Vector((0.006,0.014,0.010)), Vector((-0.100,-0.104,1.014)), Vector(cuff_pt)]
    obs.append(tube_path('腕', wp, [0.021,0.022,0.024], M_SKIN, seg=18, flat=0.88))
    # 玉镯（腕上）
    obs.append(torus('玉镯', (-0.093,-0.107,1.011), 0.026, 0.0046, M_JADE, axis='Y', seg=36, tseg=10))
    # 四指环握诗笺（指节有起有伏）
    zs=[1.032,1.016,1.000,0.985]
    xs=[0.018,0.022,0.020,0.014]
    for k,z in enumerate(zs):
        p0=Vector((palm.x+xs[k], palm.y+0.002, z))
        p1=Vector((palm.x+xs[k]-0.004, palm.y-0.016, z-0.002))
        p2=Vector((palm.x-0.004, palm.y-0.030, z-0.005))
        p3=Vector((palm.x-0.026, palm.y-0.030, z-0.008))
        p4=Vector((palm.x-0.036-k*0.001, palm.y-0.016, z-0.009))
        radii=[0.0060,0.0064,0.0060,0.0054,0.0046]
        obs.append(tube_path('指', [p0,p1,p2,p3,p4], radii, M_SKIN, seg=12))
        # 指节微凸
        obs.append(ellipsoid('指节', p1, (0.0062,0.0062,0.0062), M_SKIN, seg=10, rings=8))
    # 拇指
    t0=Vector((palm.x+0.010, palm.y+0.004, 1.034))
    t1=Vector((palm.x-0.008, palm.y-0.014, 1.040))
    t2=Vector((palm.x-0.026, palm.y-0.022, 1.032))
    obs.append(tube_path('拇指', [t0,t1,t2], [0.0072,0.0070,0.0058], M_SKIN, seg=12))
    return obs

# ---------------- 底座与棚拍 ----------------
def build_pedestal(R=0.30, mat=M_WOOD):
    obs=[]
    prof=[(0.0,-0.096),(R-0.012,-0.096),(R+0.002,-0.090),(R+0.004,-0.078),(R-0.004,-0.068),(R-0.020,-0.062),(R-0.036,-0.060),(R-0.052,-0.048),(R-0.060,-0.032),(R-0.044,-0.024),(R-0.028,-0.018),(R-0.026,-0.008),(R-0.032,-0.002),(R-0.040,0.002),(0.0,0.002)]
    obs.append(lathe('座·束腰须弥座', prof, 96, mat))
    # 起线圆弦与联珠
    obs.append(torus('座·上弦线', (0,0,-0.008), R-0.024, 0.006, M_WOOD_HI, axis='Z', seg=96, tseg=8))
    obs.append(torus('座·下弦线', (0,0,-0.064), R-0.010, 0.006, M_WOOD_HI, axis='Z', seg=96, tseg=8))
    nb=40; rb=R-0.056
    for k in range(nb):
        a=2*math.pi*k/nb
        obs.append(ellipsoid('座·联珠', (rb*math.cos(a), rb*math.sin(a), -0.036), (0.0085,0.0085,0.0085), M_WOOD_HI, seg=10, rings=6))
    # 莲瓣十六
    for k in range(16):
        a=2*math.pi*k/16
        rot=Matrix.Rotation(a+math.pi/2,3,'Z') @ Matrix.Rotation(math.radians(18),3,'X')
        c=Vector(((R-0.002)*math.cos(a), (R-0.002)*math.sin(a), -0.046))
        obs.append(ellipsoid('座·莲瓣', c, (0.026,0.008,0.016), M_WOOD_HI, seg=14, rings=8, rot=rot))
    return obs

def look_at(ob, target):
    d=Vector(target)-ob.location
    ob.rotation_euler=d.to_track_quat('-Z','Y').to_euler()

def studio(target, cam_loc, lens, res, name='棚拍', floor_z=-0.094):
    obs=[]
    # 背景：无缝地面 + 弧墙（用大平面近似）
    floor=mesh_obj('棚·地', [(-6,-6,floor_z),(6,-6,floor_z),(6,3.2,floor_z),(-6,3.2,floor_z)], [(0,1,2,3)], mat=M_BACKDROP, smooth=False)
    wall=mesh_obj('棚·墙', [(-6,3.2,floor_z),(6,3.2,floor_z),(6,3.2,6),(-6,3.2,6)], [(0,1,2,3)], mat=M_BACKDROP, smooth=False)
    obs += [floor, wall]
    world=bpy.data.worlds.new('棚·世界'); bpy.context.scene.world=world; world.use_nodes=True
    world.node_tree.nodes['Background'].inputs['Color'].default_value=(0.035,0.032,0.030,1)
    world.node_tree.nodes['Background'].inputs['Strength'].default_value=0.16
    def area(nm, loc, power, size, col):
        ld=bpy.data.lights.new(nm,'AREA'); ld.energy=power; ld.size=size; ld.color=col; ld.shape='DISK'
        lo=link(bpy.data.objects.new(nm, ld)); lo.location=loc; look_at(lo, target); return lo
    obs.append(area('主光·柔', (-1.8,-2.2,2.3), 165, 1.5, (1.0,0.955,0.90)))
    obs.append(area('辅光·冷', (1.9,-1.8,1.1), 14, 2.4, (0.86,0.91,1.0)))
    obs.append(area('轮廓光·暖', (0.9,1.8,2.1), 115, 1.2, (1.0,0.90,0.78)))
    obs.append(area('底光·反', (0.0,-1.2,0.05), 7, 1.6, (1.0,0.96,0.92)))
    cd=bpy.data.cameras.new('镜头'); cd.lens=lens; cd.sensor_width=36
    co=link(bpy.data.objects.new('Cam_'+name, cd)); co.location=cam_loc; look_at(co, target)
    obs.append(co)
    sc=bpy.context.scene
    sc.render.engine='BLENDER_EEVEE_NEXT'
    sc.eevee.taa_render_samples=int(os.environ.get('DAIYU_S','20'))
    sc.render.resolution_x=res[0]; sc.render.resolution_y=res[1]; sc.render.resolution_percentage=100
    sc.render.film_transparent=False
    sc.view_settings.view_transform='AgX' if 'AgX' in [i.identifier for i in bpy.types.ColorManagedViewSettings.bl_rna.properties['view_transform'].enum_items] else 'Filmic'
    try: sc.view_settings.look='AgX - Medium High Contrast'
    except Exception: pass
    sc.camera=co
    return co

def render_to(path, cam=None, res=None):
    sc=bpy.context.scene
    if cam: sc.camera=cam
    if res:
        sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath=path
    sc.render.image_settings.file_format='PNG'
    bpy.ops.render.render(write_still=True)

# ---------------- 两尊造像参数 ----------------
CFG_CHILD = dict(
    variant='child', head_cz=0.955, hrz=0.092, hrx=0.0805, hry=0.087, head_scale=1.07,
    eye_z=0.010, eye_x=0.0312, eye_r=0.0128, iris_r=0.0082, eye_inset=0.0135, eye_w=0.0128,
    lid_up=0.0052, lid_lo=0.0038, lid_band_up=0.0075, lid_band_lo=0.005, eye_tilt=0.0014,
    brow_up=0.0135, brow_h=0.0, nose_tip_z=-0.020, mouth_z=-0.039, chin_z=-0.060,
    jaw=0.175, cheek=0.0050, brow_ridge=0.0004, glabella=0.0006, forehead=0.0030, face_bottom_squash=0.88,
    face_flat=0.10, face_y_flat=0.0, socket_depth=0.0050, eye_socket_h=0.0115,
    nose_w=0.0050, nose_h=0.0064, nose_tip_w=0.0056, nose_tip_h=0.0104, ala_h=0.0056,
    hollow=0.0, mouth_w=0.0165, lip_h=0.0105, chin_w=0.019, chin_h=0.0040,
    skin_rgb=(0.74,0.72,0.68), lip_rgb=(0.78,0.76,0.72), blush_rgb=(0.76,0.74,0.70), brow_rgb=(0.4,0.4,0.4),
    shoulder_z=0.800, waist_z=0.635,
)
CFG_TEEN = dict(
    variant='teen', head_cz=1.382, hrz=0.099, hrx=0.0745, hry=0.087,
    eye_z=0.012, eye_x=0.0292, eye_r=0.0122, iris_r=0.0072, eye_inset=0.0130, eye_w=0.0124,
    lid_up=0.0050, lid_lo=0.0037, lid_band_up=0.0085, lid_band_lo=0.0055, eye_tilt=0.0018,
    brow_up=0.0145, brow_h=0.0, nose_tip_z=-0.033, mouth_z=-0.057, chin_z=-0.075,
    jaw=0.255, cheek=0.0033, brow_ridge=0.0015, glabella=0.0014, forehead=0.0028, face_bottom_squash=0.96,
    face_flat=0.12, face_y_flat=0.0, socket_depth=0.0056, eye_socket_h=0.0120,
    nose_w=0.0048, nose_h=0.0092, nose_tip_w=0.0056, nose_tip_h=0.0122, ala_h=0.0048,
    hollow=0.0013, mouth_w=0.0172, lip_h=0.0086, chin_w=0.0175, chin_h=0.0046,
    skin_rgb=(0.74,0.72,0.68), lip_rgb=(0.78,0.76,0.72), blush_rgb=(0.76,0.74,0.70), brow_rgb=(0.4,0.4,0.4),
    shoulder_z=1.238, waist_z=1.005,
)

PROF_U_CHILD = [(0.545,0.118,0.094,0.004),(0.58,0.116,0.093,0.004),(0.635,0.098,0.083,0.004),(0.70,0.102,0.088,0.005),(0.752,0.104,0.090,0.005),(0.778,0.100,0.086,0.005),(0.796,0.092,0.080,0.006),(0.810,0.074,0.064,0.006),(0.820,0.048,0.044,0.006),(0.828,0.034,0.034,0.006)]
PROF_S_CHILD = [(0.006,0.222,0.204,0.004),(0.10,0.206,0.188,0.004),(0.26,0.176,0.157,0.004),(0.42,0.148,0.129,0.004),(0.55,0.124,0.105,0.004),(0.655,0.102,0.085,0.004)]
PROF_U_TEEN = [(0.76,0.168,0.126,0.004),(0.82,0.160,0.121,0.004),(0.90,0.148,0.109,0.004),(1.005,0.108,0.087,0.004),(1.08,0.114,0.092,0.005),(1.14,0.124,0.097,0.005),(1.175,0.133,0.098,0.005),(1.195,0.138,0.097,0.005),(1.214,0.128,0.090,0.005),(1.230,0.110,0.078,0.006),(1.243,0.086,0.063,0.006),(1.254,0.060,0.050,0.006),(1.262,0.041,0.040,0.006)]
PROF_S_TEEN = [(0.008,0.238,0.222,0.004),(0.15,0.220,0.204,0.004),(0.45,0.185,0.166,0.004),(0.70,0.162,0.140,0.004),(0.90,0.142,0.120,0.004),(1.018,0.110,0.090,0.004)]

def reset_scene():
    # 不清工厂设置（会销毁模块级材质）；只清对象与孤立数据，材质库复用
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for m in list(bpy.data.meshes):
        if m.users == 0: bpy.data.meshes.remove(m)
    for c in list(bpy.data.cameras):
        if c.users == 0: bpy.data.cameras.remove(c)
    for l in list(bpy.data.lights):
        if l.users == 0: bpy.data.lights.remove(l)
    for w in list(bpy.data.worlds):
        if w.users == 0: bpy.data.worlds.remove(w)

def build_figure(variant, xoff=0.0, prefix=''):
    cfg = CFG_CHILD if variant=='child' else CFG_TEEN
    objs=[]
    def P(n): return prefix+n
    # 头、耳、目、眉、发
    head, _ = build_head(cfg); head.name=P('面'); objs.append(head)
    for o in (build_ears(cfg)+build_eyes(cfg)+build_brows(cfg)):
        o.name = P(o.name); objs.append(o)
    head_group = list(objs)
    hair_objs = build_hair_child(cfg) if variant=='child' else build_hair_teen(cfg)
    for o in hair_objs: o.name=P(o.name); objs.append(o); head_group.append(o)
    hs = cfg.get('head_scale', 1.0)
    if hs != 1.0:
        piv = Vector((0,0,cfg['head_cz']))
        Mh = Matrix.Translation(piv) @ Matrix.Scale(hs,4) @ Matrix.Translation(-piv)
        for o in head_group: o.data.transform(Mh)
    neck=build_neck(cfg, variant); neck.name=P('颈'); objs.append(neck)
    if variant=='child':
        profU, profS = PROF_U_CHILD, PROF_S_CHILD
        z_hem_sk, z_top_sk = 0.006, 0.655
        robe=build_upper_robe(profU, 0.555, 0.829, M_ROBE_A)
        skirt=build_skirt(profS, z_hem_sk, z_top_sk, M_SKIRT_A, pleats=24, phase=0.3)
    else:
        profU, profS = PROF_U_TEEN, PROF_S_TEEN
        z_hem_sk, z_top_sk = 0.008, 1.018
        robe=build_upper_robe(profU, 0.765, 1.25, M_ROBE_A)
        skirt=build_skirt(profS, z_hem_sk, z_top_sk, M_SKIRT_A, pleats=26, phase=0.6)
    robe.name=P('上襦'); skirt.name=P('褶裙'); objs += [robe, skirt]
    for o in build_collar(profU, cfg, variant): o.name=P(o.name); objs.append(o)
    # 腰带与结
    if variant=='child':
        sash=build_sash(profU, 0.640, 0.048, M_SASH)
        objs.append(sash)
    else:
        sash=build_sash(profU, 1.010, 0.054, M_SASH, inflate=0.012)
        objs.append(sash)
        for o in build_bijia(profU, 1.236, 0.50, M_ROBE_B): o.name=P(o.name); objs.append(o)
    for o in build_skirt_panel(profS, z_hem_sk, z_top_sk, M_TRIM_W if variant=='child' else M_ROBE_B, front=True, w_hem=0.080 if variant=='child' else 0.074, w_top=0.046):
        o.name=P(o.name); objs.append(o)
    for o in build_skirt_panel(profS, z_hem_sk, z_top_sk, M_TRIM_W if variant=='child' else M_ROBE_B, front=False, w_hem=0.080 if variant=='child' else 0.074, w_top=0.046):
        o.name=P(o.name); objs.append(o)
    # 宫绦玉佩
    if variant=='child':
        for o in build_pendant_follow(profS, 0.612, scale=0.66): o.name=P(o.name); objs.append(o)
    else:
        for o in build_pendant_follow(profS, 0.990, scale=1.02, mat_ring=M_JADE, mat_cord=M_SASH): o.name=P(o.name); objs.append(o)
    # 云肩 / 袖 / 手
    if variant=='child':
        for o in build_cape_cloud(profU, cfg['shoulder_z']+0.002, M_TRIM_W): o.name=P(o.name); objs.append(o)
        for sgn in (-1,1):
            S=Vector((sgn*0.088, 0.004, 0.764)); E=Vector((sgn*0.102, -0.036, 0.682)); W=Vector((sgn*0.034, -0.108, 0.648))
            sl=build_sleeve(P('袖'+('左' if sgn>0 else '右')), S, E, W, 0.033, 0.040, 0.062, 0.026, M_ROBE_A, fold_seed=1.3*sgn)
            objs.append(sl)
            objs.append(ellipsoid(P('袖扣'), (sgn*0.046, -0.146, 0.636), (0.0055,0.0055,0.0055), M_PEARL, seg=12, rings=8))
    else:
        for sgn in (-1,1):
            if sgn < 0:
                S=Vector((-0.104, 0.002, 1.168)); E=Vector((-0.156, -0.036, 1.078)); W=Vector((-0.106, -0.114, 1.022))
                sl=build_sleeve(P('袖·持笺'), S, E, W, 0.052, 0.042, 0.080, 0.030, M_ROBE_A, fold_seed=-1.1)
            else:
                S=Vector((0.104, 0.002, 1.168)); E=Vector((0.156, 0.012, 1.050)); W=Vector((0.148, -0.018, 0.880))
                sl=build_sleeve(P('袖·垂'), S, E, W, 0.052, 0.044, 0.088, 0.024, M_ROBE_A, fold_seed=1.7)
            objs.append(sl)
        for o in build_scroll_and_hand((-0.108,-0.112,1.020)): o.name=P(o.name); objs.append(o)
        # 垂袖内衬素帕角（微露）
        for o in build_hanky((0.130, -0.090, 0.860), length=0.11, width=0.034): o.name=P(o.name); objs.append(o)
    for o in build_shoes(profS, z_hem_sk, variant): o.name=P(o.name); objs.append(o)
    # 平移
    if xoff:
        for o in objs: o.location.x += xoff
    return objs

def _n(o, P):
    o.name = P + o.name
    return o

# ---------------- 主流程 ----------------
def main():
    mode = os.environ.get('DAIYU_MODE','all')
    # 单尊文件
    variants = ('child','teen') if mode in ('all','both') else (() if mode=='twin' else (mode,))
    for variant in variants:
        reset_scene()
        objs = build_figure(variant, 0.0, '林黛玉·六岁·' if variant=='child' else '林黛玉·十三岁·')
        ped = build_pedestal(0.30 if variant=='child' else 0.305)
        if variant=='child':
            tgt=(0,0,0.51); cloc=(0.18,-2.45,0.70); lens=72; res=(1000,1500)
        else:
            tgt=(0,0,0.80); cloc=(0.20,-3.40,1.02); lens=72; res=(1000,1500)
        cam = studio(tgt, cloc, lens, res, name='全')
        d=os.path.join(OUT_DIR, f'daiyu_{variant}.png')
        quick = os.environ.get('DAIYU_QUICK','0')=='1'
        cz = 0.955 if variant=='child' else 1.382
        cd=bpy.data.cameras.new('镜头·面'); cd.lens=95; cd.sensor_width=36
        co=link(bpy.data.objects.new('Cam_面', cd)); co.location=(0.12,-0.78,cz+0.014); look_at(co,(0,0,cz-0.008))
        if quick:
            bpy.context.scene.camera=co
            render_to(os.path.join(OUT_DIR, f'daiyu_{variant}_face_q.png'), co, (760,860))
            bpy.context.scene.camera=cam
        else:
            render_to(d, cam, res)
            bpy.context.scene.camera=co
            render_to(os.path.join(OUT_DIR, f'daiyu_{variant}_face.png'), co, (1000,1100))
            bpy.context.scene.camera=cam
        try:
            bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_DIR, f'daiyu_{variant}.blend'))
        except Exception as e:
            print('save err', e)
        print('DONE', variant, len(objs))
    if mode in ('all','twin'):
        reset_scene()
        o1=build_figure('child', -0.30, '林黛玉·六岁·')
        o2=build_figure('teen', 0.30, '林黛玉·十三岁·')
        # 双尊各承一座，并置同一地平线
        for xo in (-0.30, 0.30):
            for o in build_pedestal(0.27): o.location.x += xo
        cam=studio((0,0,0.775), (0.22,-5.02,0.965), 64, (1600,1100), name='双尊')
        # 双尊棚拍用横向画幅：地面墙已建，相机重设
        render_to(os.path.join(OUT_DIR,'daiyu_two.png'), cam, (1600,1100))
        try:
            bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_DIR,'daiyu_two_sculptures.blend'))
        except Exception as e:
            print('save err2', e)
    print('ALL_DONE')

if __name__ == '__main__':
    main()
