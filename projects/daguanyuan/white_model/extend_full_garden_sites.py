# -*- coding: utf-8 -*-
"""v26 原著新增组团与完整围墙系统：秋爽斋、紫菱洲、栊翠庵、凸碧山庄、凹晶溪馆、
芦雪广、暖香坞、稻香村外围田园；全园闭合园墙、角门/随墙门、漏窗花墙、水门、爬山廊与园路。"""
import bpy,bmesh,math,random,sys,time
from mathutils import Vector,Matrix
ROOT='/home/user/Doubao/chats/38454122521460994/blender-daguanyuan'
WHITE='/home/user/Doubao/chats/38454122521460994/guofeng-blender-modeling/projects/daguanyuan/white_model'
sys.path.insert(0,WHITE)
import extend_full_garden_details as d
from extend_full_garden_details import (_boxb,_boxm,_cyl,_ball,finish,newcol,gz,clay,plat_floor,_rt,
    build_wall_windows,build_hall_furnish,new_corridor,build_stone_lantern,place_asset,ensure_wm,asset_list)
import extend_full_garden as g1
import extend_full_garden_spatial as sp
from garden_sites import SITES,P,RZ,C
T0=time.time(); mainroot=bpy.data.collections.get('FullGarden') or bpy.context.scene.collection

def floor_of(coll):
    zs=[]
    for o in coll.all_objects:
        if o.type=='MESH' and ('Platform' in o.name or 'platform' in o.name):
            zs += [(o.matrix_world@Vector(b)).z for b in o.bound_box]
    if not zs:
        for o in coll.all_objects:
            if o.type=='MESH': zs += [(o.matrix_world@Vector(b)).z for b in o.bound_box]
    return max(zs) if zs else 0.0

def _add_wall_cap(bm,mx,my,ztop,ang,L,thick=0.44):
    M=Matrix.Translation((mx,my,0))@Matrix.Rotation(ang,4,'Z')
    for s in (-1,1):
        _boxm(bm,(0,0,0),(L+0.07,0.39,0.085),M@Matrix.Translation((0,s*(thick*0.5-0.06),ztop-0.02))@Matrix.Rotation(-s*0.42,4,'X'),0.02)
        _boxm(bm,(0,0,0),(L+0.09,0.055,0.095),M@Matrix.Translation((0,s*(thick*0.5+0.13),ztop-0.095)),0.014)
        nr=max(1,int(L/0.56))
        for k in range(nr):
            ux=-L/2+(k+0.5)*L/nr
            _boxm(bm,(0,0,0),(0.06,0.31,0.05),M@Matrix.Translation((ux,s*(thick*0.5-0.05),ztop+0.045))@Matrix.Rotation(-s*0.42,4,'X'),0.012)
    p0=M@Vector((-L/2-0.03,0,ztop+0.115)); p1=M@Vector((L/2+0.03,0,ztop+0.115))
    _cyl(bm,p0,p1,0.085,0.085,7)
    for sx in (-1,1):
        p=M@Vector((sx*(L/2+0.04),0,ztop+0.12)); _ball(bm,p,0.105,8,(0.85,1.1,1.05))

def _add_gate_roof(bm,L,ztop,depth=0.54,pitch=0.50,ridge_h=0.46):
    M=Matrix.Translation((0,0,0))
    for s in (-1,1):
        _boxm(bm,(0,0,0),(L,depth+0.12,0.085),M@Matrix.Translation((0,s*depth*0.40,ztop+ridge_h-0.06))@Matrix.Rotation(-s*pitch,4,'X'),0.022)
        _boxm(bm,(0,0,0),(L+0.04,0.055,0.09),M@Matrix.Translation((0,s*(depth*0.90),ztop+ridge_h-0.23)),0.014)
        nr=max(2,int(L/0.42))
        for k in range(nr):
            ux=-L/2+(k+0.5)*L/nr
            _boxm(bm,(0,0,0),(0.06,depth+0.06,0.05),M@Matrix.Translation((ux,s*depth*0.40,ztop+ridge_h))@Matrix.Rotation(-s*pitch,4,'X'),0.012)
    # 正脊与两端吻兽/宝珠
    _boxm(bm,(0,0,0),(L+0.12,0.14,0.13),M@Matrix.Translation((0,0,ztop+ridge_h+0.05)),0.025)
    _cyl(bm,(-L/2-0.04,0,ztop+ridge_h+0.12),(L/2+0.04,0,ztop+ridge_h+0.12),0.07,0.07,7)
    for sx in (-1,1):
        px=sx*(L/2+0.02)
        _boxm(bm,(0,0,0),(0.20,0.16,0.24),M@Matrix.Translation((px,0,ztop+ridge_h+0.18))@Matrix.Rotation(sx*0.25,4,'Y'),0.035)
        _ball(bm,(px+sx*0.02,0,ztop+ridge_h+0.34),0.085,8,(1,0.9,1.25))
    # 檐下椽头
    for s in (-1,1):
        nr=max(2,int(L/0.34))
        for k in range(nr):
            ux=-L/2+(k+0.5)*L/nr
            _cyl(bm,(ux,s*(depth*0.8),ztop+ridge_h-0.25),(ux,s*(depth*0.8+0.10),ztop+ridge_h-0.29),0.032,0.03,6)

def build_gate_world(col,name,gx,gy,ang,width=2.2,kind='rect',wall_H=2.72,doors=True,roof=True):
    """随墙门洞：local x 沿墙，local y 为进深方向；自动取墙顶与地面。"""
    ca,sa=math.cos(ang),math.sin(ang)
    def Wp(lx,ly): return (gx+lx*ca-ly*sa, gy+lx*sa+ly*ca)
    pts=[Wp(lx,ly) for lx in (-width/2-0.3,0,width/2+0.3) for ly in (-0.35,0,0.35)]
    zs=[gz(x,y) for x,y in pts]; zmin=min(zs); zmax=max(zs); bott=zmin-0.35; ztop=zmax+wall_H
    if kind=='moon':
        w=width
        # 带圆洞的墙板：单块实体 + 圆柱布尔，结果稳定
        bm=bmesh.new(); _boxb(bm,0,0,(bott+ztop)/2,w,0.44,ztop-bott,0,0.025)
        me=bpy.data.meshes.new(name+'_panel'); bm.to_mesh(me); bm.free(); me.materials.append(clay)
        panel=bpy.data.objects.new(name+'_panel',me); col.objects.link(panel); panel.location=(gx,gy,0); panel.rotation_euler=(0,0,ang)
        R=min(1.02,w/2-0.24); zc=zmax+0.25+R
        bm=bmesh.new(); _cyl(bm,(0,-1.3,zc),(0,1.3,zc),R,R,40)
        me2=bpy.data.meshes.new(name+'_cut'); bm.to_mesh(me2); bm.free()
        cut=bpy.data.objects.new(name+'_cut',me2); col.objects.link(cut); cut.location=(gx,gy,0); cut.rotation_euler=(0,0,ang)
        vl=bpy.context.view_layer; vl.update(); vl.objects.active=panel
        for o in vl.objects: o.select_set(False)
        panel.select_set(True); vl.update()
        try:
            md=panel.modifiers.new('moon','BOOLEAN'); md.operation='DIFFERENCE'; md.solver='EXACT'; md.object=cut; md.use_self=True
            bpy.ops.object.modifier_apply(modifier=md.name)
        except Exception as e: print('GATE_MOON_WARN',name,repr(e),flush=True)
        bpy.data.objects.remove(cut,do_unlink=True); panel.data.materials.clear(); panel.data.materials.append(clay)
        # 券脸石圈
        bm=bmesh.new(); nr=20; rr=R+0.115
        for k in range(nr):
            a=2*math.pi*k/nr; c=math.cos(a); s=math.sin(a)
            M=Matrix.Translation((c*rr,0,zc+s*rr))@Matrix(((c,0,-s,0),(0,1,0,0),(s,0,c,0),(0,0,0,1)))
            _boxm(bm,(0,0,0),(0.235,0.56,2*math.pi*rr/nr*0.97),M,0.028)
        # 上方锁石与门槛、两侧踏步
        _boxm(bm,(0,0,0),(0.44,0.62,0.33),Matrix.Translation((0,0,zc+R+0.14)),0.045)
        _boxb(bm,0,0,zmax+0.25,1.0,0.58,0.14,0,0.03)
        for sy in (-1,1): _boxb(bm,0,sy*0.53,zmax+0.11,1.28,0.42,0.16,0,0.03)
        # 墙顶小瓦帽
        if roof: _add_gate_roof(bm,w+0.42,ztop,depth=0.64,pitch=0.46,ridge_h=0.36)
        ob=finish(bm,col,name,loc=(gx,gy,0),rot=ang,elev=0)
        return ob
    # ---------- 矩形随墙门 ----------
    w=width; bm=bmesh.new()
    # 石门槛与前后踏步
    _boxb(bm,0,0,zmax+0.075,w+0.16,0.56,0.15,0,0.03)
    for sy in (-1,1):
        _boxb(bm,0,sy*0.50,zmax-0.01,w+0.5,0.50,0.17,0,0.03)
        _boxb(bm,0,sy*0.86,max(zmax-0.12,zmin+0.05),w+0.8,0.50,0.18,0,0.03)
    # 门框石/砖垛
    for sx in (-1,1):
        px=sx*(w/2+0.22)
        _boxb(bm,px,0,bott+0.26,0.52,0.78,0.52,0,0.04)
        _boxb(bm,px,0,(zmax+2.42+bott+0.5)/2,0.44,0.62,zmax+2.42-(bott+0.5),0,0.025)
        _boxb(bm,px,0,zmax+0.95,0.50,0.70,0.10,0,0.02)
    # 门楣、走马板、额枋与雀替
    _boxb(bm,0,0,zmax+2.47,w+0.94,0.67,0.30,0,0.03)
    _boxb(bm,0,0,zmax+2.72,w+0.52,0.50,(ztop-(zmax+2.58)),0,0.02) if ztop>zmax+2.62 else None
    for sx in (-1,1):
        _boxb(bm,sx*(w/2-0.11),0,zmax+2.20,0.20,0.50,0.12,0,0.02)
        for s2 in (-1,1):
            _boxm(bm,(0,0,0),(0.46,0.055,0.085),Matrix.Translation((sx*(w/2-0.32),s2*0.32,zmax+2.16))@Matrix.Rotation(sx*0.55,4,'Y'),0.014)
    # 门扇（向内/外开启 90°，不挡通行）
    if doors:
        leaf=w/2-0.05
        for sx in (-1,1):
            hx=sx*(w/2-0.05)
            _boxb(bm,hx,leaf/2,zmax+0.16+1.10,0.06,leaf,2.20,0,0.012)
            # 门板攒边与门钉/铺首
            for yy in (0.04,leaf-0.04): _boxb(bm,hx+0.0,yy,zmax+1.26,0.085,0.075,2.12,0,0.01)
            for zz in (zmax+0.22,zmax+2.30): _boxb(bm,hx,leaf/2,zz,0.085,leaf,0.075,0,0.01)
            for zz in (zmax+0.72,zmax+1.18,zmax+1.64): _boxb(bm,hx,leaf/2,zz,0.068,leaf-0.12,0.075,0,0.008)
            for zz in (0.55,0.92,1.30,1.68,2.04):
                for k in range(3):
                    yy=leaf*(0.25+0.25*k); _ball(bm,(hx+ (0.042 if sx>0 else -0.042) if False else hx, yy, zmax+zz),0.032,6,(0.5,1,1))
            # 铺首
            yy=leaf*0.55; zz=zmax+1.48
            _cyl(bm,(hx-0.05,yy,zz),(hx+0.05,yy,zz),0.105,0.085,12)
        # 门轴
        for sx in (-1,1):
            _cyl(bm,(sx*(w/2-0.06),0.02,zmax+0.10),(sx*(w/2-0.06),0.02,zmax+2.36),0.055,0.055,8)
    # 门头瓦檐
    if roof: _add_gate_roof(bm,w+1.05,ztop+0.06,depth=0.58,pitch=0.50,ridge_h=0.44)
    return finish(bm,col,name,loc=(gx,gy,0),rot=ang,elev=0)

def site_gate(col,name,site,side,tc,width,kind='rect',doors=True,roof=True,H=2.72):
    s=SITES[site]; cx,cy=s['cx'],s['cy']; rot=s['rot']; hx,hy=HALF[site]
    if side in ('S','N'):
        ly=(-hy if side=='S' else hy); lx=tc; ang=rot
    else:
        lx=(hx if side=='E' else -hx); ly=tc; ang=rot+math.pi/2
    gx,gy=P(site,lx,ly)
    return build_gate_world(col,name,gx,gy,ang,width=width,kind=kind,wall_H=H,doors=doors,roof=roof)

HALF={}   # site -> (halfx,halfy)

def build_enclosure(col,prefix,site,hx,hy,gates=None,H=2.72,windows=True,omit=(),margin=0.95,step=2.55):
    HALF[site]=(hx,hy); gates=gates or [('S',0.0,2.3)]; rot=RZ(site)
    styles=['round','hex','diamond','quatrefoil','step','round']
    for si,side in enumerate(('S','E','N','W')):
        if side in omit: continue
        if side in ('S','N'):
            axis='x'; fixed=(-hy if side=='S' else hy); a=-hx; b=hx
        else:
            axis='y'; fixed=(-hx if side=='W' else hx); a=-hy; b=hy
        gs=[g for g in gates if g[0]==side]; cuts=[]
        for g in gs:
            tc,w=g[1],g[2]
            cuts.append((max(a,min(b,tc-w/2-0.02)),max(a,min(b,tc+w/2+0.02))))
        cuts.sort(); spans=[]; cur=a
        for c0,c1 in cuts:
            if c0>cur+0.05: spans.append((cur,c0))
            cur=max(cur,c1)
        if cur<b-0.05: spans.append((cur,b))
        for k,(s0,s1) in enumerate(spans):
            L=s1-s0; wins=[]
            if windows and L>2.2:
                n=max(1,int((L-2*margin)//step))
                n=min(n,8)
                if n==1: centers=[(s0+s1)/2]
                else: centers=[s0+margin+(L-2*margin)*i/(n-1) for i in range(n)]
                # 端部距最近洞口边缘至少 0.55
                centers=[c for c in centers if c-margin+0.15>=s0-0.1]
                for ci,c in enumerate(centers):
                    wins.append((round(c,3),styles[(si+k+ci)%len(styles)]))
            build_wall_windows(col,f'{prefix}_Wall_{side}{k}',site,axis,fixed,s0,s1,wins,H=H,thick=0.42,win_w=1.28,win_h=1.38)
    for gi,g in enumerate(gates):
        side,tc,w=g[0],g[1],g[2]; kind=(g[3] if len(g)>3 else 'rect'); doors=(g[4] if len(g)>4 else True)
        site_gate(col,f'{prefix}_Gate_{gi}_{side}',site,side,tc,w,kind=kind,doors=doors,H=H)

def small_room_furnish(col,prefix,site,clx,cly,f,seed=1,w=3.6,d=2.6):
    rng=random.Random(seed)
    def out(bm,name): return finish(bm,col,prefix+'_'+name,loc=C(site),rot=RZ(site),elev=0.0)
    bm=bmesh.new(); _boxb(bm,clx,cly,f+0.015,w*0.72,d*0.62,0.028,0,0.008)
    for s in (-1,1): _boxb(bm,clx+s*w*0.31,cly,f+0.033,0.06,d*0.60,0.012,0,0.004); _boxb(bm,clx,cly+s*d*0.28,f+0.033,w*0.66,0.06,0.012,0,0.004)
    out(bm,'Rug'); bm=bmesh.new()
    # 翘头书案
    bx,by=clx-0.2,cly+0.15; _boxb(bm,bx,by,f+0.80,1.62,0.62,0.075,0,0.02); _boxb(bm,bx,by,f+0.86,1.74,0.07,0.06,0,0.015)
    for sx in (-1,1):
        _boxb(bm,bx+sx*0.70,by,f+0.42,0.09,0.52,0.78,0,0.018); _boxb(bm,bx+sx*0.70,by,f+0.82,0.13,0.62,0.035,0,0.012)
    _boxb(bm,bx,by-0.24,f+0.68,1.42,0.08,0.16,0,0.012)
    # 案上：书册、笔筒、砚台、香炉
    for k in range(4): _boxb(bm,bx-0.35+k*0.09,by+0.02,f+0.885,0.24,0.34,0.055,0.08*k,0.01)
    _cyl(bm,(bx+0.45,by+0.14,f+0.84),(bx+0.45,by+0.14,f+1.02),0.07,0.06,10)
    for k in range(4): _cyl(bm,(bx+0.42+k*0.025,by+0.13,f+1.02),(bx+0.47+k*0.02,by+0.22,f+1.34),0.012,0.008,5)
    _boxb(bm,bx+0.27,by-0.12,f+0.85,0.34,0.24,0.055,0.05,0.018); _ball(bm,(bx+0.27,by-0.12,f+0.895),0.075,8,(1.1,0.9,0.38))
    # 圈椅两把
    for sx in (-0.85,0.85):
        px,py=clx+sx*1.35,cly+0.2
        _boxb(bm,px,py,f+0.48,0.62,0.58,0.06,0,0.02)
        for dx in (-0.25,0.25):
            for dy in (-0.24,0.24): _cyl(bm,(px+dx,py+dy,f+0.02),(px+dx,py+dy,f+0.46),0.032,0.03,7)
        _boxb(bm,px,py+0.26,f+0.86,0.62,0.07,0.74,0,0.018)
        for dx in (-0.25,0.25): _cyl(bm,(px+dx,py+0.25,f+0.50),(px+dx,py+0.25,f+1.08),0.035,0.032,7)
        _cyl(bm,(px-0.27,py+0.22,f+1.08),(px+0.27,py+0.22,f+1.08),0.045,0.045,8)
        for dx in (-0.24,0.24): _cyl(bm,(px+dx,py-0.22,f+0.50),(px+dx,py-0.22,f+0.74),0.028,0.026,7); _cyl(bm,(px+dx,py-0.22,f+0.74),(px+dx,py+0.22,f+0.78),0.035,0.035,7)
    # 后墙书架（沿 x 排开）
    bx2=clx+1.05; by2=cly+d*0.34
    _boxb(bm,bx2,by2,f+0.98,1.45,0.36,1.92,0,0.025)
    for k in range(5):
        zz=f+0.16+k*0.38
        _boxb(bm,bx2,by2-0.17,zz,1.34,0.07,0.05,0,0.01)
        if k<4:
            for j in range(7):
                hh=rng.uniform(0.20,0.33); _boxb(bm,bx2-0.55+j*0.17,by2-0.17,zz+0.05+hh*0.5,0.12,0.18,hh,0,0.012)
    # 小屏与挂轴
    _boxb(bm,clx-w*0.36,cly+d*0.30,f+1.08,0.045,0.95,1.55,0,0.012)
    _boxb(bm,clx-w*0.36,cly+d*0.28,f+1.08,0.03,0.72,1.20,0,0.008)
    # 宫灯
    lx,ly=clx,cly-0.2; ztop=f+2.65; zc=ztop-0.55
    _cyl(bm,(lx,ly,ztop),(lx,ly,zc+0.28),0.015,0.015,6); _cyl(bm,(lx,ly,zc+0.25),(lx,ly,zc+0.08),0.22,0.17,6); _cyl(bm,(lx,ly,zc-0.08),(lx,ly,zc-0.24),0.17,0.22,6)
    for k in range(6):
        a=k*math.pi/3; _cyl(bm,(lx+math.cos(a)*0.19,ly+math.sin(a)*0.19,zc-0.18),(lx+math.cos(a)*0.19,ly+math.sin(a)*0.19,zc+0.25),0.012,0.012,5)
    for k in range(4): _cyl(bm,(lx-0.03+k*0.02,ly,zc-0.60),(lx-0.03+k*0.02,ly,zc-0.28),0.009,0.007,5)
    out(bm,'Furnish')

# ================= 1. 秋爽斋 =================
def build_qiushuang(meta):
    col=newcol('Meta_Qiushuang',meta); site='qiushuang'; rot=RZ(site); hx=7.6; hy=6.4
    HALF[site]=(hx,hy)
    # 晓翠堂三间与西侧小书斋
    lx,ly=-1.95,0.55; wx,wy=P(site,lx,ly); z=g1.podium_foot(col,'QS_MainBase',wx,wy,rot,-3.9,3.9,-4.5,4.5,0.38)
    c1=g1.gen_bld(col,'tingtang','jiangnan',621,wx,wy,z,{'bays':3,'bay_w':1.95,'jia_len':0.65},name='GB_QS_MainHall',rot=rot)
    f1=floor_of(c1); print('META_QS main floor',round(f1,2),flush=True)
    build_hall_furnish(col,'QS_MainIn',site,lx,ly,f1,seed=621)
    lx2,ly2=4.75,0.85; wx,wy=P(site,lx2,ly2); z2=g1.podium_foot(col,'QS_StudyBase',wx,wy,rot,-2.5,2.5,-3.2,3.2,0.32)
    c2=g1.gen_bld(col,'xiangfang','jiangnan',622,wx,wy,z2,{'bays':2,'bay_w':1.7,'jia_len':0.55},name='GB_QS_Study',rot=rot)
    f2=floor_of(c2); print('META_QS study floor',round(f2,2),flush=True)
    small_room_furnish(col,'QS_StudyIn',site,lx2,ly2,f2,seed=622,w=3.4,d=2.5)
    # 院墙：南墙正门，三面漏窗
    build_enclosure(col,'QS',site,hx,hy,gates=[('S',0.0,2.5,'rect',True)],H=2.72,windows=True)
    # 院内甬路、花木、石灯、芭蕉
    gxy=P(site,0,-hy); hfront=P(site,lx,-3.9)
    sp.build_path(col,'QS_Path_Axis',[gxy,P(site,0,-4.8),hfront],width=1.65,slab=0.8)
    sp.build_path(col,'QS_Path_Study',[P(site,0.6,-4.4),P(site,3.2,-3.9),P(site,lx2,-2.6)],width=1.25,slab=0.75)
    for i,(ax,ay) in enumerate([(-5.7,-4.7),(4.8,-4.9)]):
        x,y=P(site,ax,ay); g1.copy_asset(g1.TREE_TEMPL[10+i],col,f'QS_Tree_{i}',x,y,0.24,0.7*i,0.0)
    g1.bamboo_grove(col,'QS_Bamboo_N',0,0,5.4,0.55,20,624,site=site,clx=-0.5,cly=5.7)
    g1.bamboo_grove(col,'QS_Bamboo_W',0,0,0.5,2.6,14,625,site=site,clx=-6.8,cly=2.4)
    for i,(ax,ay) in enumerate([(-3.1,-5.35),(2.7,-5.35)]): build_stone_lantern(col,f'QS_StoneLantern_{i}',site,ax,ay)
    d.build_peony_fence(col,'QS_PeonyFence_W',site,-4.8,-4.6,1.25,0.85,seed=626)
    for i,(ax,ay,sc) in enumerate([(-5.5,-3.1,0.54),(4.2,-3.6,0.48),(-4.8,3.5,0.42)]):
        x,y=P(site,ax,ay); g1.copy_asset(g1.ROCK_TEMPL[i%len(g1.ROCK_TEMPL)],col,f'QS_Rock_{i}',x,y,sc,0.5*i+rot,0.0)
    # 西山墙芭蕉大丛
    for i,(ax,ay) in enumerate([(5.6,-4.2),(6.2,-3.4),(-5.9,-4.0)]):
        x,y=P(site,ax,ay); g1.copy_asset(g1.SHRUB_TEMPL[i%len(g1.SHRUB_TEMPL)],col,f'QS_BananaShrub_{i}',x,y,0.55,0.4*i,0.0)
    print('META_QIU_SHUANG done',round(time.time()-T0,1),flush=True)

def _deck_gate(col,name,site,lx,ly,deck_top,along='y',width=1.7):
    gx,gy=P(site,lx,ly); ang=RZ(site)+(math.pi/2 if along=='y' else 0.0); bm=bmesh.new()
    for sx in (-1,1):
        px=sx*(width/2+0.12)
        _boxb(bm,px,0,deck_top+0.18,0.45,0.56,0.36,0,0.035); _boxb(bm,px,0,deck_top+1.27,0.28,0.34,2.0,0,0.02)
        _boxb(bm,px,0,deck_top+0.62,0.34,0.40,0.10,0,0.018); _boxb(bm,px,0,deck_top+2.12,0.36,0.42,0.12,0,0.02)
        # 雀替
        _boxm(bm,(0,0,0),(0.42,0.05,0.10),Matrix.Translation((sx*(width/2-0.22),0,deck_top+2.02))@Matrix.Rotation(sx*0.5,4,'Y'),0.014)
    _boxb(bm,0,0,deck_top+2.34,width+0.94,0.42,0.26,0,0.03)
    _boxb(bm,0,0,deck_top+2.55,width+0.36,0.28,0.14,0,0.02)
    _add_gate_roof(bm,width+0.96,deck_top+2.62,depth=0.56,pitch=0.48,ridge_h=0.38)
    return finish(bm,col,name,loc=(gx,gy,0),rot=ang,elev=0)

def build_ziling_platform(col,site,top=0.95):
    cx,cy=0,0.15; bm=bmesh.new()
    # 三层石台：压边、主台、入水基座
    _boxb(bm,cx,cy,top-0.11,12.35,8.55,0.22,0,0.05)
    _boxb(bm,cx,cy,top-0.03,12.55,8.75,0.12,0,0.04)
    _boxb(bm,cx,cy,top-0.28,11.95,8.15,0.22,0,0.04)
    _boxb(bm,cx,cy,top-0.55,11.55,7.75,0.36,0,0.05)
    _boxb(bm,cx,cy,-0.18,11.15,7.35,1.05,0,0.06)
    # 压边石分块缝与转角抱鼓
    for yy in (-3.74,4.04):
        for k in range(9): _boxb(bm,-5.6+k*1.4,yy,top-0.025,1.30,0.34,0.06,0,0.012)
    for xx in (-5.72,5.72):
        for k in range(6): _boxb(bm,xx,-3.65+k*1.48,top-0.025,0.34,1.38,0.06,0,0.012)
    # 入水木桩/石桩与水下承台
    for ix in range(-3,4):
        for iy in range(-2,3):
            px,py=ix*1.95,0.15+iy*1.95
            _boxb(bm,px,py,-0.85,0.55,0.55,1.05,0,0.05)
    for ix in range(-5,6):
        for yy in (-3.95,4.25):
            if ix==0 and yy<-3: continue
            _boxb(bm,ix*1.1,yy,-0.25,0.62,0.68,1.15,0,0.045)
    for iy in range(-3,4):
        _boxb(bm,-5.75,0.15+iy*1.18,-0.32,0.58,0.74,1.20,0,0.045)
        _boxb(bm,5.75,0.15+iy*1.18,-0.32,0.58,0.74,1.20,0,0.045)
    # 南侧入水石阶（不设船，仅作临水石阶）
    for k in range(6):
        zz=top-0.12-(k+1)*0.165; yy=-4.34-k*0.28
        _boxb(bm,0,yy,zz,2.25,0.34,0.20,0,0.025)
    for sx in (-1,1):
        for k in range(5):
            zz=top-0.04-k*0.19; yy=-4.22-k*0.28
            _boxb(bm,sx*1.30,yy,zz,0.30,0.34,0.46,0,0.03)
    # 台面席纹砖：主台周边细密青砖带
    for k in range(24): _boxb(bm,-5.45+k*0.47,4.02,top+0.012,0.40,0.30,0.028,0,0.008)
    for sx in (-1,1):
        for k in range(16): _boxb(bm,sx*5.98,-3.55+k*0.48,top+0.012,0.28,0.40,0.028,0,0.008)
    return finish(bm,col,'ZL_IslandPlatform',loc=C(site),rot=RZ(site),elev=0)

def build_ziling_balustrade(col,site,top=0.95):
    bm=bmesh.new(); hx,hy=6.12,4.20; cy=0.15
    # 四边栏板：东侧留桥口（y -0.6..1.2），南侧留石阶口（x -1.25..1.25）
    def post(x,y): _boxb(bm,x,y,top+0.52,0.16,0.16,1.02,0,0.022); _boxb(bm,x,y,top+1.05,0.24,0.24,0.10,0,0.025); _ball(bm,(x,y,top+1.15),0.085,8,(1,1,1.25))
    def panel(x0,y0,x1,y1):
        L=math.hypot(x1-x0,y1-y0); ang=math.atan2(y1-y0,x1-x0); mx,my=(x0+x1)/2,(y0+y1)/2
        _boxb(bm,mx,my,top+0.15,L,0.22,0.22,ang,0.025)
        _boxb(bm,mx,my,top+0.88,L+0.02,0.16,0.10,ang,0.02)
        _boxb(bm,mx,my,top+0.66,L*0.86,0.075,0.36,ang,0.015)
        _boxb(bm,mx,my,top+0.50,L*0.36,0.09,0.26,ang,0.02) if False else None
    # 南北两边
    for yy,tag in [(-hy+0.05,'S'),(hy+cy+0.05,'N')]:
        xs=[-hx+0.06+k*(2*hx-0.12)/8 for k in range(9)]
        for k in range(8):
            x0,x1=xs[k],xs[k+1]
            if tag=='S' and x0>=-1.25 and x1<=1.25: continue
            post(x0,yy); panel(x0,yy,x1,yy)
        post(xs[-1],yy)
    # 西边
    ys=[-hy+0.1+k*(2*hy+cy-0.3)/6 for k in range(7)]
    for k in range(6): post(-hx,ys[k]); panel(-hx,ys[k],-hx,ys[k+1])
    post(-hx,ys[-1])
    # 东边留桥口 y[-0.6,1.2]
    for (y0,y1) in [(-hy+0.05,-0.6),(1.2,hy+cy+0.05)]:
        n=max(1,int(round((y1-y0)/1.35))); pts=[y0+(y1-y0)*k/n for k in range(n+1)]
        for k in range(n): post(hx,pts[k]); panel(hx,pts[k],hx,pts[k+1])
        post(hx,pts[-1])
    # 抱鼓石与望柱头
    for yy in (-0.75,1.35):
        _boxb(bm,hx-0.15,yy,top+0.36,0.40,0.62,0.62,0,0.04); _cyl(bm,(hx-0.05,yy,top+0.64),(hx+0.06,yy,top+0.64),0.26,0.26,18)
    for xx in (-1.4,1.4):
        _boxb(bm,xx,-hy+0.05,top+0.36,0.55,0.38,0.58,0,0.04)
    return finish(bm,col,'ZL_Balustrade',loc=C(site),rot=RZ(site),elev=0)

def build_ziling(meta):
    col=newcol('Meta_Ziling',meta); site='ziling'; rot=RZ(site); hx,hy=6.1,4.2; HALF[site]=(hx,hy)
    # 原位一棵古树占压洲岛，移除以保证新组团落地
    for nm in ('Tree_13',):
        o=bpy.data.objects.get(nm)
        if o: bpy.data.objects.remove(o,do_unlink=True); print('META_ZL removed',nm,flush=True)
    top=0.95
    build_ziling_platform(col,site,top); build_ziling_balustrade(col,site,top)
    # 缀锦楼：三间厅堂坐在岛台上
    lx,ly=0.0,1.15; wx,wy=P(site,lx,ly); z=top
    c1=g1.gen_bld(col,'tingtang','jiangnan',641,wx,wy,z,{'bays':3,'bay_w':2.15,'jia_len':0.85},name='GB_ZL_ZhuiJinLou',rot=rot)
    f1=floor_of(c1); print('META_ZL floor',round(f1,2),flush=True)
    build_hall_furnish(col,'ZL_ZhuiJinIn',site,lx,ly,f1,seed=641)
    _deck_gate(col,'ZL_EastDeckGate',site,6.12,0.3,top,along='y',width=1.75)
    # 东桥接岸
    p0=P(site,6.22,0.30); p1=(48.4,-23.0); z1=gz(*p1)+0.12
    g1.bridge_water(col,'ZL_StoneBridgeE',p0,p1,top-0.02,z1,width=1.68)
    # 岛台石桌石凳、石灯、盆栽
    bm=bmesh.new()
    tx,ty=-4.4,-2.25; _cyl(bm,(tx,ty,top+0.02),(tx,ty,top+0.20),0.34,0.28,12); _cyl(bm,(tx,ty,top+0.20),(tx,ty,top+0.68),0.18,0.24,12); _cyl(bm,(tx,ty,top+0.68),(tx,ty,top+0.78),0.62,0.60,18)
    for k in range(4):
        a=math.pi/4+k*math.pi/2; px,py=tx+math.cos(a)*0.95,ty+math.sin(a)*0.95; _cyl(bm,(px,py,top+0.01),(px,py,top+0.46),0.24,0.20,12); _cyl(bm,(px,py,top+0.46),(px,py,top+0.50),0.26,0.24,12)
    finish(bm,col,'ZL_StoneTableSet',loc=C(site),rot=rot,elev=0)
    for i,(ax,ay) in enumerate([(-3.3,-3.5),(3.3,-3.5),(5.35,-2.8)]):
        x,y=P(site,ax,ay); build_stone_lantern(col,f'ZL_StoneLantern_{i}',site,ax,ay) if False else None
        # 台上石灯（以岛台面为地面）
        bm=bmesh.new(); _boxb(bm,ax,ay,top+0.16,0.54,0.54,0.32,0.1,0.03); _cyl(bm,(ax,ay,top+0.32),(ax,ay,top+1.18),0.12,0.10,8); _boxb(bm,ax,ay,top+1.40,0.46,0.46,0.44,0.1,0.03); _boxb(bm,ax,ay,top+1.40,0.24,0.24,0.30,0.1,0.015); _cyl(bm,(ax,ay,top+1.64),(ax,ay,top+1.86),0.34,0.10,6); _ball(bm,(ax,ay,top+1.92),0.075,8)
        finish(bm,col,f'ZL_DeckLantern_{i}',loc=C(site),rot=rot,elev=0)
    # 临水石阶口铺红灯座/系缆石
    bm=bmesh.new()
    for sx in (-1,1): _boxb(bm,sx*1.55,-4.0,top+0.13,0.32,0.36,0.26,0,0.03); _ball(bm,(sx*1.55,-4.0,top+0.30),0.12,8,(1,1,1.25))
    finish(bm,col,'ZL_WaterStepStones',loc=C(site),rot=rot,elev=0)
    # 环岛真实扫描荷花/睡莲/芦苇
    leaves=asset_list('WmLotus_Leaf_'); flowers=asset_list('WmLotus_Flower_'); buds=asset_list('WmLotus_Bud_'); pods=asset_list('WmLotus_Pod_'); pads=asset_list('WmWaterLily_Pad_'); reeds=asset_list('WmReed_')+asset_list('WmReedFern_')
    rng=random.Random(641); idx=0
    for k in range(20):
        a=2*math.pi*k/20+rng.uniform(-.12,.12); rx=rng.uniform(7.6,10.8); ry=rng.uniform(5.6,8.6)
        lx=math.cos(a)*rx; ly=0.3+math.sin(a)*ry
        if lx>5.0 and -1.2<ly<1.9: continue
        x,y=P(site,lx,ly); zbase=max(gz(x,y)+0.015,0.012); nm=None
        if k%5==0 and flowers: nm=flowers[k%len(flowers)]
        elif k%5==1 and buds: nm=buds[k%len(buds)]
        elif k%5==2 and pods: nm=pods[k%len(pods)]
        elif leaves: nm=leaves[k%len(leaves)]
        if nm: place_asset(nm,col,f'ZL_Lotus_{idx}',x,y,zbase,rng.uniform(.78,1.18),rng.uniform(0,6.28)); idx+=1
    for k in range(18):
        a=2*math.pi*k/18+rng.uniform(-.2,.2); rx=rng.uniform(5.9,7.2); ry=rng.uniform(4.5,5.8)
        lx=math.cos(a)*rx; ly=0.3+math.sin(a)*ry
        if lx>4.8 and -1.3<ly<2.0: continue
        x,y=P(site,lx,ly); zbase=max(gz(x,y)+0.012,0.008)
        if pads: place_asset(pads[k%len(pads)],col,f'ZL_WaterLily_{k}',x,y,zbase,rng.uniform(.7,1.15),rng.uniform(0,6.28))
    for k in range(10):
        a=2*math.pi*k/10+rng.uniform(-.25,.25); rx=rng.uniform(9.3,11.2); ry=rng.uniform(6.6,8.2)
        lx=math.cos(a)*rx; ly=0.3+math.sin(a)*ry
        if lx>4.8 and -1.5<ly<2.2: continue
        x,y=P(site,lx,ly); zbase=max(gz(x,y)+0.01,0.01)
        if reeds: place_asset(reeds[k%len(reeds)],col,f'ZL_Reed_{k}',x,y,zbase,rng.uniform(.7,1.05),rng.uniform(0,6.28))
    # 盆栽/灌木置在台面四角
    for i,(ax,ay) in enumerate([(5.0,-2.9),(-5.0,3.1),(4.9,3.1)]):
        bm=bmesh.new(); _rt(bm,[Vector((ax,ay,top+0.04)),Vector((ax,ay,top+0.42)),Vector((ax,ay,top+0.66)),Vector((ax,ay,top+0.72))],[0.24,0.36,0.33,0.38],sides=16)
        _cyl(bm,(ax,ay,top+0.72),(ax,ay,top+0.80),0.40,0.42,18); _cyl(bm,(ax,ay,top+0.80),(ax,ay,top+0.84),0.38,0.38,18)
        finish(bm,col,f'ZL_PlanterPot_{i}',loc=C(site),rot=rot,elev=0)
        x,y=P(site,ax,ay); sp.place_copy(g1.SHRUB_TEMPL[i%len(g1.SHRUB_TEMPL)],col,f'ZL_PottedShrub_{i}',x,y,0.28,0.4*i,base_z=top+0.78,zadd=0.0)
    print('META_ZILING done',round(time.time()-T0,1),flush=True)

def add_burner(col,name,site,lx,ly,floor=None,big=1.0):
    x,y=P(site,lx,ly); z=(gz(x,y) if floor is None else floor)
    bm=bmesh.new()
    # 须弥石座
    _boxb(bm,x,y,z+0.18*big,1.15*big,1.15*big,0.34*big,0.1,0.04); _boxb(bm,x,y,z+0.44*big,0.88*big,0.88*big,0.18*big,0.1,0.035); _boxb(bm,x,y,z+0.58*big,0.70*big,0.70*big,0.12*big,0.1,0.025)
    # 三足鼎身与双耳、盖
    z0=z+0.64*big
    _ball(bm,(x,y,z0+0.48*big),0.34*big,16,(1.05,1.05,0.88))
    _cyl(bm,(x,y,z0+0.68*big),(x,y,z0+0.86*big),0.31*big,0.25*big,18); _cyl(bm,(x,y,z0+0.86*big),(x,y,z0+0.92*big),0.25*big,0.38*big,18)
    _cyl(bm,(x,y,z0+0.92*big),(x,y,z0+0.98*big),0.38*big,0.34*big,16); _cyl(bm,(x,y,z0+0.98*big),(x,y,z0+1.08*big),0.34*big,0.14*big,16)
    _ball(bm,(x,y,z0+1.14*big),0.10*big,10,(1,1,1.15)); _cyl(bm,(x,y,z0+1.18*big),(x,y,z0+1.28*big),0.07*big,0.04*big,8)
    for k in range(3):
        a=2*math.pi*k/3+0.4; px=x+math.cos(a)*0.20*big; py=y+math.sin(a)*0.20*big
        _cyl(bm,(px,py,z0+0.02),(px,py,z0+0.25*big),0.065*big,0.10*big,10)
    for sx in (-1,1):
        pts=[Vector((x+sx*0.28*big,y,z0+0.72*big)),Vector((x+sx*0.46*big,y,z0+0.88*big)),Vector((x+sx*0.47*big,y,z0+0.62*big)),Vector((x+sx*0.31*big,y,z0+0.52*big))]
        _rt(bm,pts,[0.045*big]*4,sides=7)
    # 六角炉罩/回纹箍
    for zz in (z0+0.42*big,z0+0.76*big):
        _cyl(bm,(x,y,zz),(x,y,zz+0.055*big),0.35*big,0.35*big,24)
    return finish(bm,col,name)

def build_longcui(meta):
    col=newcol('Meta_LongCuiAn',meta); site='longcui'; rot=RZ(site); hx=9.0; hy=6.3; HALF[site]=(hx,hy)
    lx,ly=-1.85,1.0; wx,wy=P(site,lx,ly); z=g1.podium_foot(col,'LC_MainBase',wx,wy,rot,-4.1,4.1,-4.8,4.8,0.36)
    c1=g1.gen_bld(col,'tingtang','jiangnan',651,wx,wy,z,{'bays':3,'bay_w':2.15,'jia_len':0.75},name='GB_LC_MainHall',rot=rot)
    f1=floor_of(c1); print('META_LC main floor',round(f1,2),flush=True)
    build_hall_furnish(col,'LC_MainIn',site,lx,ly,f1,seed=651)
    # 禅房：妙玉起居小轩
    lx2,ly2=5.2,0.85; wx,wy=P(site,lx2,ly2); z2=g1.podium_foot(col,'LC_ChanBase',wx,wy,rot,-2.7,2.7,-3.3,3.4,0.32)
    c2=g1.gen_bld(col,'xiangfang','jiangnan',652,wx,wy,z2,{'bays':2,'bay_w':1.75,'jia_len':0.58},name='GB_LC_ChanRoom',rot=rot)
    f2=floor_of(c2); print('META_LC chan floor',round(f2,2),flush=True)
    small_room_furnish(col,'LC_ChanIn',site,lx2,ly2,f2,seed=652,w=3.4,d=2.55)
    build_enclosure(col,'LC',site,hx,hy,gates=[('S',-1.2,2.4,'rect',True)],H=2.78,windows=True,step=2.45)
    # 院中香炉、经幢一对、石灯、梅树、竹丛、山石
    add_burner(col,'LC_IncenseBurner',site,-1.4,-2.85,big=1.02)
    for i,(ax,ay) in enumerate([(-2.9,-4.9),(0.3,-4.9)]): build_stone_lantern(col,f'LC_StoneLantern_{i}',site,ax,ay)
    # 石经幢
    bm=bmesh.new()
    for i,(ax,ay) in enumerate([(-5.2,-4.1),(3.4,-3.9)]):
        _boxb(bm,ax,ay,gz(*P(site,ax,ay))+0.28,0.82,0.82,0.56,0.1,0.045)
        _cyl(bm,(ax,ay,gz(*P(site,ax,ay))+0.56),(ax,ay,gz(*P(site,ax,ay))+0.74),0.34,0.42,8)
        _cyl(bm,(ax,ay,gz(*P(site,ax,ay))+0.74),(ax,ay,gz(*P(site,ax,ay))+2.20),0.23,0.20,8)
        for zz in (1.00,1.28,1.84):
            _cyl(bm,(ax,ay,gz(*P(site,ax,ay))+zz),(ax,ay,gz(*P(site,ax,ay))+zz+0.10),0.30,0.30,8)
        _cyl(bm,(ax,ay,gz(*P(site,ax,ay))+2.20),(ax,ay,gz(*P(site,ax,ay))+2.52),0.40,0.08,8); _ball(bm,(ax,ay,gz(*P(site,ax,ay))+2.58),0.09,8)
    finish(bm,col,'LC_SutraPillars',loc=C(site),rot=rot,elev=0)
    for i,(ax,ay,sc) in enumerate([(-7.2,-3.7,0.22),(7.5,-3.4,0.20)]):
        x,y=P(site,ax,ay); g1.copy_asset(g1.TREE_TEMPL[(4+i)%len(g1.TREE_TEMPL)],col,f'LC_PlumTree_{i}',x,y,sc,0.5*i+rot,0.0)
        d.add_blossom_cloud(col,f'LC_PlumBlossoms_{i}',x,y,gz(x,y)+2.6+0.8*i,gz(x,y)+6.8+0.6*i,2.8,2.8,660+i,110,0.085)
    g1.bamboo_grove(col,'LC_Bamboo_E',0,0,0.5,3.5,18,653,site=site,clx=8.2,cly=1.0)
    g1.bamboo_grove(col,'LC_Bamboo_N',0,0,2.4,0.5,16,654,site=site,clx=-7.2,cly=5.6)
    for i,(ax,ay,sc) in enumerate([(-7.6,-4.8,0.52),(6.9,-4.9,0.46),(-6.9,4.5,0.52)]):
        x,y=P(site,ax,ay); g1.copy_asset(g1.ROCK_TEMPL[i%len(g1.ROCK_TEMPL)],col,f'LC_Rock_{i}',x,y,sc,0.6*i+rot,0.0)
    # 甬路
    sp.build_path(col,'LC_Path_Axis',[P(site,-1.2,-hy),P(site,-1.3,-4.1),P(site,lx,-3.8)],width=1.6,slab=0.8)
    sp.build_path(col,'LC_Path_Chan',[P(site,-0.9,-4.0),P(site,2.0,-3.8),P(site,lx2,-2.8)],width=1.2,slab=0.72)
    print('META_LONG_CUI done',round(time.time()-T0,1),flush=True)

def build_tubi(meta):
    col=newcol('Meta_TuBiShanZhuang',meta); site='tubi'; rot=RZ(site); hx=7.5; hy=6.0; HALF[site]=(hx,hy)
    lx,ly=0.0,0.75; wx,wy=P(site,lx,ly); z=g1.podium_foot(col,'TB_MainBase',wx,wy,rot,-4.3,4.3,-4.9,4.9,0.38)
    c1=g1.gen_bld(col,'tingtang','jiangnan',671,wx,wy,z,{'bays':3,'bay_w':2.25,'jia_len':0.85},name='GB_TB_Zhuang',rot=rot)
    f1=floor_of(c1); print('META_TB floor',round(f1,2),flush=True)
    build_hall_furnish(col,'TB_MainIn',site,lx,ly,f1,seed=671)
    build_enclosure(col,'TB',site,hx,hy,gates=[('S',0.0,2.5,'rect',True)],H=2.80,windows=True,step=2.45)
    # 庄前大石阶（14级，自南门向下，两侧望柱栏板）
    gx0,gy0=P(site,0,-hy); x_end,y_end=P(site,0,-hy-4.6)
    ztop=gz(*P(site,0,-hy-0.25))+0.10; zbot=gz(x_end,y_end)+0.06; n=14
    bm=bmesh.new()
    for k in range(n):
        t=(k+0.5)/n; yy=-hy-0.28-4.15*k/(n-1); zz=ztop+(zbot-ztop)*(k/(n-1))
        _boxb(bm,0,yy,zz-0.08,3.25,0.34,0.20,0,0.028)
        for sx in (-1,1): _boxb(bm,sx*1.72,yy,zz+0.02,0.26,0.34,0.38,0,0.028)
    # 两侧斜栏板与望柱（分四段）
    for sx in (-1,1):
        for k in range(6):
            t=k/5; yy=-hy-0.25-4.35*t; zz=ztop+(zbot-ztop)*t+0.44
            _boxb(bm,sx*1.70,yy,zz+0.50,0.20,0.20,0.96,0,0.03)
            _boxb(bm,sx*1.70,yy,zz+1.03,0.28,0.28,0.10,0,0.025); _ball(bm,(sx*1.70,yy,zz+1.13),0.095,8,(1,1,1.25))
            if k<5:
                y2=-hy-0.25-4.35*(k+1)/5; z2=ztop+(zbot-ztop)*((k+1)/5)+0.44
                _boxb(bm,sx*1.70,(yy+y2)/2,(zz+0.86+z2+0.86)/2,0.12,math.hypot(y2-yy,z2-zz),0.10,math.atan2(z2-zz,y2-yy)+math.pi/2,0.018)
                _boxb(bm,sx*1.70,(yy+y2)/2,(zz+0.60+z2+0.60)/2,0.17,math.hypot(y2-yy,z2-zz)*0.82,0.32,math.atan2(z2-zz,y2-yy)+math.pi/2,0.03)
    finish(bm,col,'TB_GrandStairs',loc=C(site),rot=rot,elev=0)
    # 院内古松两株、太湖石、石灯、石桌
    for i,(ax,ay,sc) in enumerate([(-5.4,-3.6,0.25),(5.4,-3.6,0.24)]):
        x,y=P(site,ax,ay); g1.copy_asset(g1.TREE_TEMPL[(6+i)%len(g1.TREE_TEMPL)],col,f'TB_AncientPine_{i}',x,y,sc,0.7*i+rot,0.0)
    for i,(ax,ay,sc) in enumerate([(-5.8,3.6,0.62),(5.7,3.5,0.55),(-5.6,-4.7,0.42)]):
        x,y=P(site,ax,ay); g1.copy_asset(g1.ROCK_TEMPL[i%len(g1.ROCK_TEMPL)],col,f'TB_Rock_{i}',x,y,sc,0.4*i+rot,0.0)
    for i,(ax,ay) in enumerate([(-2.7,-4.8),(2.7,-4.8)]): build_stone_lantern(col,f'TB_StoneLantern_{i}',site,ax,ay)
    sp.build_path(col,'TB_Path_Axis',[P(site,0,-hy),P(site,0,-4.2),P(site,0,-3.9)],width=1.8,slab=0.82)
    print('META_TU_BI done',round(time.time()-T0,1),flush=True)

def build_nuanxiang(meta):
    col=newcol('Meta_NuanXiangWu',meta); site='nuanxiang'; rot=RZ(site); hx=6.3; hy=5.0; HALF[site]=(hx,hy)
    lx,ly=0.0,0.35; wx,wy=P(site,lx,ly); z=g1.podium_foot(col,'NX_MainBase',wx,wy,rot,-3.9,3.9,-3.6,3.7,0.35)
    c1=g1.gen_bld(col,'xiangfang','jiangnan',661,wx,wy,z,{'bays':3,'bay_w':1.75,'jia_len':0.78},name='GB_NX_WarmXuan',rot=rot)
    f1=floor_of(c1); print('META_NX floor',round(f1,2),flush=True)
    small_room_furnish(col,'NX_In',site,lx,ly,f1,seed=661,w=4.4,d=2.9)
    build_enclosure(col,'NX',site,hx,hy,gates=[('S',0.0,2.15,'rect',True),('N',0.6,1.75,'rect',True),('E',-0.4,1.65,'rect',False)],H=2.72,windows=True,step=2.3)
    # 前院两畦暖香花圃与花树、石灯
    for i,(cx,cy,sx,sy) in enumerate([(-3.85,-3.35,1.25,0.8),(3.85,-3.35,1.25,0.8)]):
        d.build_peony_fence(col,f'NX_FlowerFence_{i}',site,cx,cy,sx,sy,seed=662+i)
        bm=bmesh.new(); rng=random.Random(662+i)
        for k in range(12):
            px=cx+rng.uniform(-sx+0.25,sx-0.25); py=cy+rng.uniform(-sy+0.22,sy-0.22); x,y=P(site,px,py); zz=gz(x,y)
            _cyl(bm,(px,py,zz),(px,py,zz+rng.uniform(.22,.38)),0.035,0.025,6)
            _ball(bm,(px,py,zz+0.46),rng.uniform(.13,.20),8,(1,1,0.85)); _ball(bm,(px+0.1,py+0.06,zz+0.42),rng.uniform(.09,.14),7,(1,1,0.9))
        finish(bm,col,f'NX_Flowers_{i}',loc=C(site),rot=rot,elev=0)
    for i,(ax,ay,sc) in enumerate([(-5.25,-3.85,0.20),(5.2,-3.8,0.19)]):
        x,y=P(site,ax,ay); g1.copy_asset(g1.TREE_TEMPL[(8+i)%len(g1.TREE_TEMPL)],col,f'NX_FlowerTree_{i}',x,y,sc,0.6*i+rot,0.0)
        d.add_blossom_cloud(col,f'NX_BlossomCloud_{i}',x,y,gz(x,y)+2.3,gz(x,y)+5.8,2.2,2.2,666+i,70,0.08)
    build_stone_lantern(col,'NX_StoneLantern',site,2.15,-4.55)
    g1.bamboo_grove(col,'NX_Bamboo_E',0,0,0.45,2.8,14,663,site=site,clx=5.75,cly=1.5)
    sp.build_path(col,'NX_Path_Axis',[P(site,0,-hy),P(site,0,-4.0),P(site,0,-3.4)],width=1.55,slab=0.78)
    sp.build_path(col,'NX_Path_North',[P(site,0.6,hy),P(site,0.6,3.8)],width=1.35,slab=0.75)
    print('META_NUAN_XIANG done',round(time.time()-T0,1),flush=True)

def _water_deck(col,prefix,site,top_w,front_depth,center_w=2.3,steps=7,rail=True):
    """随地形架设临水石台：返回 (deck_top, front_edge_local_y)。局部 x 沿正面，局部 -y 朝水。"""
    hx,hy=HALF[site]; rot=RZ(site)
    ys=-hy; ye=-hy-front_depth; xw=top_w/2
    pts=[P(site,lx,ly) for lx in (-xw,-xw*0.5,0,xw*0.5,xw) for ly in (ys,ye)]
    zg=[gz(*p) for p in pts]; zmax=max(zg); zdeck=max(zmax+0.22,0.46); zbot=min(min(zg)-0.85,-0.9)
    bm=bmesh.new()
    # 石台面三层
    _boxb(bm,0,(ys+ye)/2,zdeck-0.10,top_w,front_depth,0.20,0,0.045)
    _boxb(bm,0,(ys+ye)/2,zdeck-0.28,top_w+0.34,front_depth+0.28,0.20,0,0.04)
    for k in range(7):
        yy=ye+0.24+k*(front_depth-0.4)/6; _boxb(bm,0,yy,zdeck-0.018,top_w-0.12,0.035,0.018,0,0.006)
    # 桩与承台
    for ix in (-2.4,-1.2,0,1.2,2.4):
        for yy in (ys-0.30,ye+0.28):
            if abs(ix)<center_w/2+0.1 and yy<ye+0.5: continue
            _boxb(bm,ix,yy,zbot/2+(zdeck-0.4)/2,0.48,0.48,max(0.6,zdeck-0.38-zbot),0,0.04)
    for ix in (-xw+0.28,xw-0.28):
        for yy in (ye+0.9,ye+front_depth*0.45,ys-0.6):
            _boxb(bm,ix,yy,(zbot+zdeck-0.4)/2,0.42,0.42,max(0.6,zdeck-0.36-zbot),0,0.04)
    # 临水石阶
    zlow=max(min(gz(*P(site,0,ye-0.45-steps*0.28))+0.10,0.08),-0.02); rise=(zdeck-0.12-zlow)/steps
    for k in range(steps):
        yy=ye-0.22-k*0.28; zz=zdeck-0.06-(k+1)*rise
        _boxb(bm,0,yy,zz,center_w,0.32,0.20,0,0.028)
    for sx in (-1,1):
        _boxb(bm,sx*(center_w/2+0.15),ye-0.22-steps*0.14,(zdeck+zlow)/2-0.15,0.28,steps*0.28+0.35,0.62,0,0.035)
        _boxb(bm,sx*(center_w/2+0.15),ye-0.42-steps*0.28,zlow+0.08,0.34,0.64,0.34,0,0.03)
        _ball(bm,(sx*(center_w/2+0.15),ye-0.1,zdeck+0.38),0.14,8,(1,1,1.2))
    # 栏杆：三面围合，临水正中留阶梯口
    if rail:
        def post(x,y):
            _boxb(bm,x,y,zdeck+0.48,0.16,0.16,0.95,0,0.022); _boxb(bm,x,y,zdeck+0.98,0.24,0.24,0.09,0,0.024); _ball(bm,(x,y,zdeck+1.08),0.08,8,(1,1,1.25))
        def panel(x0,y0,x1,y1):
            L=math.hypot(x1-x0,y1-y0); ang=math.atan2(y1-y0,x1-x0); mx,my=(x0+x1)/2,(y0+y1)/2
            _boxb(bm,mx,my,zdeck+0.16,L,0.20,0.20,ang,0.022); _boxb(bm,mx,my,zdeck+0.84,L+0.02,0.15,0.10,ang,0.02)
            _boxb(bm,mx,my,zdeck+0.61,L*0.85,0.07,0.32,ang,0.014)
        # 两侧边
        n=3; ys2=[ys-0.05+(ye-ys)*k/n for k in range(n+1)]
        for sx in (-1,1):
            for k in range(n): post(sx*(xw-0.06),ys2[k]); panel(sx*(xw-0.06),ys2[k],sx*(xw-0.06),ys2[k+1])
            post(sx*(xw-0.06),ys2[-1])
        # 外沿
        segs=[(-xw+0.06,-center_w/2),(center_w/2,xw-0.06)]; 
        for x0,x1 in segs:
            m=max(1,int(round((x1-x0)/1.3))); xs=[x0+(x1-x0)*k/m for k in range(m+1)]
            for k in range(m): post(xs[k],ye-0.05); panel(xs[k],ye-0.05,xs[k+1],ye-0.05)
            post(xs[-1],ye-0.05)
    finish(bm,col,prefix+'_WaterDeck',loc=C(site),rot=rot,elev=0)
    return zdeck,ye

def _waterside_flora(col,prefix,site,zone_pts,seed,n_lotus=12,n_reed=16):
    rng=random.Random(seed); leaves=asset_list('WmLotus_Leaf_'); flowers=asset_list('WmLotus_Flower_'); buds=asset_list('WmLotus_Bud_'); pads=asset_list('WmWaterLily_Pad_'); reeds=asset_list('WmReed_')+asset_list('WmReedFern_')
    il=ip=ir=0; tries=0
    while (il<n_lotus or ir<n_reed) and tries<(n_lotus+n_reed)*6:
        tries+=1; k=il+ir
        lx=rng.uniform(zone_pts[0],zone_pts[1]); ly=rng.uniform(zone_pts[2],zone_pts[3]); x,y=P(site,lx,ly); g=gz(x,y)
        if g>0.14: continue
        if il<n_lotus and (ir>=n_reed or k%2==0):
            nm=None
            if il%4==0 and flowers: nm=flowers[il%len(flowers)]
            elif il%4==1 and buds: nm=buds[il%len(buds)]
            elif leaves: nm=leaves[il%len(leaves)]
            elif pads: nm=pads[il%len(pads)]
            if nm: place_asset(nm,col,f'{prefix}_Lotus_{il}',x,y,max(g+0.015,0.012),rng.uniform(.75,1.15),rng.uniform(0,6.28)); il+=1
        elif ir<n_reed:
            if reeds: place_asset(reeds[ir%len(reeds)],col,f'{prefix}_Reed_{ir}',x,y,max(g+0.01,0.01),rng.uniform(.72,1.05),rng.uniform(0,6.28)); ir+=1
    print('META_FLORA',prefix,'lotus',il,'reed',ir,'tries',tries,flush=True)

def build_aojing(meta):
    col=newcol('Meta_AoJingXiGuan',meta); site='aojing'; rot=RZ(site); hx=7.2; hy=4.8; HALF[site]=(hx,hy)
    # 三面院墙，临湖一面敞开接水台
    build_enclosure(col,'AJ',site,hx,hy,gates=[('E',0.0,2.0,'rect',True)],H=2.72,windows=True,omit=('S',),step=2.35)
    lx,ly=0.0,1.15; wx,wy=P(site,lx,ly); z=g1.podium_foot(col,'AJ_MainBase',wx,wy,rot,-3.9,3.9,-3.5,3.5,0.35)
    c1=g1.gen_bld(col,'xiangfang','jiangnan',691,wx,wy,z,{'bays':3,'bay_w':1.86,'jia_len':0.80},name='GB_AJ_WatersideHall',rot=rot)
    f1=floor_of(c1); print('META_AJ floor',round(f1,2),flush=True)
    small_room_furnish(col,'AJ_In',site,lx,ly,f1,seed=691,w=4.7,d=3.0)
    zdeck,ye=_water_deck(col,'AJ',site,top_w=8.8,front_depth=3.6,center_w=2.2,steps=7)
    # 门洞序列：临水台侧低墙留月洞门小入口（两段短墙+石灯笼）
    for i,(ax,ay) in enumerate([(-3.3,ye+0.45),(3.3,ye+0.45)]):
        x,y=P(site,ax,ay); build_stone_lantern(col,f'AJ_DeckLantern_{i}',site,ax,ay) if False else None
        bm=bmesh.new(); _boxb(bm,ax,ay,zdeck+0.18,0.5,0.5,0.36,0.1,0.03); _cyl(bm,(ax,ay,zdeck+0.36),(ax,ay,zdeck+1.2),0.11,0.095,8); _boxb(bm,ax,ay,zdeck+1.42,0.42,0.42,0.42,0.1,0.03); _boxb(bm,ax,ay,zdeck+1.42,0.22,0.22,0.28,0.1,0.014); _cyl(bm,(ax,ay,zdeck+1.64),(ax,ay,zdeck+1.84),0.32,0.09,6)
        finish(bm,col,f'AJ_DeckLamp_{i}',loc=C(site),rot=rot,elev=0)
    sp.build_path(col,'AJ_Path_In',[P(site,0,-6.8),P(site,0,-4.0),P(site,0,-2.1)],width=1.75,slab=0.8)
    sp.build_path(col,'AJ_Path_Gate',[P(site,5.9,0.0),P(site,3.2,-1.7),P(site,0.6,-3.5)],width=1.3,slab=0.78)
    # 院内小池/石渠，对应“凹晶”
    bm=bmesh.new(); bx,by=-3.8,-3.35
    _boxb(bm,bx,by,gz(*P(site,bx,by))+0.10,2.7,1.45,0.22,0,0.05); _boxb(bm,bx,by,gz(*P(site,bx,by))+0.23,2.35,1.12,0.08,0,0.04)
    _boxb(bm,bx,by,gz(*P(site,bx,by))+0.275,2.05,0.84,0.025,0,0.04)
    for k in range(5): _boxb(bm,bx-0.95+k*0.46,by-0.5,gz(*P(site,bx,by))+0.27,0.36,0.22,0.24,0.2*k,0.04)
    finish(bm,col,'AJ_CourtyardBasin',loc=C(site),rot=rot,elev=0)
    for i,(ax,ay,sc) in enumerate([(-5.9,-2.4,0.50),(5.8,-1.8,0.46),(-4.8,3.2,0.5)]):
        x,y=P(site,ax,ay); g1.copy_asset(g1.ROCK_TEMPL[i%len(g1.ROCK_TEMPL)],col,f'AJ_Rock_{i}',x,y,sc,0.5*i+rot,0.0)
    g1.bamboo_grove(col,'AJ_Bamboo_W',0,0,0.45,2.4,14,692,site=site,clx=-6.5,cly=2.2)
    for i,(ax,ay,sc) in enumerate([(-5.4,-3.4,0.19),(5.6,1.0,0.17)]):
        x,y=P(site,ax,ay); g1.copy_asset(g1.TREE_TEMPL[(2+i)%len(g1.TREE_TEMPL)],col,f'AJ_Tree_{i}',x,y,sc,0.8*i+rot,0.0)
    _waterside_flora(col,'AJ',site,(-5.4,5.4,-hy-7.8,-hy-0.5),seed=693,n_lotus=14,n_reed=14)
    print('META_AO_JING done',round(time.time()-T0,1),flush=True)

def build_luxue(meta):
    col=newcol('Meta_LuXueGuang',meta); site='luxue'; rot=RZ(site); hx=6.4; hy=4.8; HALF[site]=(hx,hy)
    build_enclosure(col,'LX',site,hx,hy,gates=[('N',0.0,1.95,'rect',True)],H=2.64,windows=True,omit=('S',),step=2.3)
    lx,ly=0.0,0.95; wx,wy=P(site,lx,ly); z=g1.podium_foot(col,'LX_MainBase',wx,wy,rot,-3.8,3.8,-3.5,3.6,0.36)
    c1=g1.gen_bld(col,'maowu','north_folk',701,wx,wy,z,{},name='GB_LX_SnowCottage',rot=rot)
    f1=floor_of(c1); print('META_LX floor',round(f1,2),flush=True)
    small_room_furnish(col,'LX_In',site,lx,ly,f1,seed=701,w=4.1,d=2.7)
    # 临水大台与入水石阶（东向，原址无船）
    zdeck,ye=_water_deck(col,'LX',site,top_w=9.2,front_depth=4.2,center_w=2.3,steps=8)
    for i,(ax,ay) in enumerate([(-3.8,ye+0.45),(3.8,ye+0.45)]):
        bm=bmesh.new(); _boxb(bm,ax,ay,zdeck+0.18,0.5,0.5,0.36,0.1,0.03); _cyl(bm,(ax,ay,zdeck+0.36),(ax,ay,zdeck+1.2),0.11,0.095,8); _boxb(bm,ax,ay,zdeck+1.42,0.42,0.42,0.42,0.1,0.03); _boxb(bm,ax,ay,zdeck+1.42,0.22,0.22,0.28,0.1,0.014); _cyl(bm,(ax,ay,zdeck+1.64),(ax,ay,zdeck+1.84),0.32,0.09,6)
        finish(bm,col,f'LX_DeckLamp_{i}',loc=C(site),rot=rot,elev=0)
    sp.build_path(col,'LX_Path_In',[P(site,0,-6.0),P(site,0,-3.0),P(site,0,-1.8)],width=1.65,slab=0.8)
    for i,(ax,ay) in enumerate([(-4.6,1.0),(4.6,1.0)]): build_stone_lantern(col,f'LX_StoneLantern_{i}',site,ax,ay)
    # 芦雪广周边大面积芦苇与菖蒲、少量残荷转盛期密荷
    reeds=asset_list('WmReed_')+asset_list('WmReedFern_'); rng=random.Random(702); ir=0
    for k in range(46):
        lx=rng.uniform(-6.5,6.5); ly=rng.uniform(-hy-12.5,-hy-0.3); x,y=P(site,lx,ly); g=gz(x,y)
        if g>0.10: continue
        if not reeds: break
        place_asset(reeds[k%len(reeds)],col,f'LX_Reeds_{ir}',x,y,max(g+0.01,0.01),rng.uniform(.8,1.25),rng.uniform(0,6.28)); ir+=1
    _waterside_flora(col,'LX',site,(-6.2,6.2,-hy-11.0,-hy-3.5),seed=703,n_lotus=10,n_reed=8)
    # 入口侧：茅草亭/柴垛/篱笆、扫雪石径边的山石与老梅
    for i,(ax,ay,sc) in enumerate([(-5.7,2.8,0.48),(5.8,-0.5,0.5),(-5.2,-3.3,0.42)]):
        x,y=P(site,ax,ay); g1.copy_asset(g1.ROCK_TEMPL[i%len(g1.ROCK_TEMPL)],col,f'LX_Rock_{i}',x,y,sc,0.4*i+rot,0.0)
    x,y=P(site,-5.4,3.2); g1.copy_asset(g1.TREE_TEMPL[5],col,'LX_OldPlum',x,y,0.21,rot+0.4,0.0)
    d.add_blossom_cloud(col,'LX_PlumBlossoms',x,y,gz(x,y)+2.5,gz(x,y)+6.2,2.4,2.4,704,70,0.085)
    g1.bamboo_grove(col,'LX_Bamboo_S',0,0,0.5,3.1,14,705,site=site,clx=5.75,cly=1.0)
    print('META_LU_XUE done',round(time.time()-T0,1),flush=True)

# ================= 8. 稻香村外围田园 =================
def _wattle_fence(col,name,p0,p1,gap=None,H=1.12):
    ax,ay=p0; bx,by=p1; L=math.hypot(bx-ax,by-ay); ux,uy=(bx-ax)/L,(by-ay)/L; px,py=-uy,ux
    segs=[(0,L)]
    if gap:
        gc,gw=gap; cuts=[(max(0,gc-gw/2),min(L,gc+gw/2))]; segs=[]
        if cuts[0][0]>0.05: segs.append((0,cuts[0][0]))
        if cuts[0][1]<L-0.05: segs.append((cuts[0][1],L))
    bm=bmesh.new()
    for sa,sb in segs:
        n=max(1,int(math.ceil((sb-sa)/1.05)))
        for i in range(n+1):
            t=sa+(sb-sa)*i/n; x=ax+ux*t; y=ay+uy*t; z=gz(x,y)
            _cyl(bm,(x,y,z-0.12),(x,y,z+H+0.06),0.075,0.06,7)
            _ball(bm,(x,y,z+H+0.11),0.08,7,(1,1,1.15))
        # 横向三档木条与斜编篱条
        for hh in (0.32,0.68,1.0):
            zm=(gz(ax+ux*sa,ay+uy*sa)+gz(ax+ux*sb,ay+uy*sb))*0.5+hh-0.05
            z0=gz(ax+ux*sa,ay+uy*sa)+hh-0.05; z1=gz(ax+ux*sb,ay+uy*sb)+hh-0.05
            _boxm(bm,(0,0,0),(sb-sa,0.055,0.07),Matrix.Translation((ax+ux*(sa+sb)/2,ay+uy*(sa+sb)/2,(z0+z1)/2))@Matrix.Rotation(math.atan2(uy*(sb-sa),ux*(sb-sa)),4,'Z')@Matrix.Rotation(math.atan2(z1-z0,sb-sa),4,'Y'),0.01)
        n2=max(1,int((sb-sa)/0.34))
        for i in range(n2):
            t=sa+(i+0.5)*(sb-sa)/n2; x=ax+ux*t; y=ay+uy*t; z=gz(x,y)
            sgn=1 if i%2==0 else -1
            mat=Matrix.Translation((x,y,z+H*0.52))@Matrix.Rotation(math.atan2(uy,ux),4,'Z')@Matrix.Rotation(sgn*0.42,4,'Y')
            _boxm(bm,(0,0,0),(0.035,0.04,H*0.86),mat,0.008)
    return finish(bm,col,name)

def build_daoxiang_fields(meta):
    col=newcol('Meta_DaoxiangFields',meta)
    # 篱笆围合：南门、北门各留口
    x0,x1,y0,y1=-27.8,-18.2,40.2,51.8; gc_x=-23.0
    _wattle_fence(col,'FL_Fence_S',(x0,y0),(x1,y0),gap=((gc_x-x0),1.45))
    _wattle_fence(col,'FL_Fence_N',(x0,y1),(x1,y1),gap=((gc_x-x0),1.45))
    _wattle_fence(col,'FL_Fence_W',(x0,y0),(x0,y1))
    _wattle_fence(col,'FL_Fence_E',(x1,y0),(x1,y1))
    # 篱门木柱与横楣
    bm=bmesh.new()
    for yy in (y0,y1):
        for sx in (-0.86,0.86):
            _cyl(bm,(gc_x+sx,yy,gz(gc_x+sx,yy)-0.12),(gc_x+sx,yy,gz(gc_x+sx,yy)+1.85),0.085,0.07,8); _ball(bm,(gc_x+sx,yy,gz(gc_x+sx,yy)+1.92),0.095,8)
        zz=gz(gc_x,yy)+1.72; _boxb(bm,gc_x,yy,zz,2.1,0.10,0.11,0,0.02); _boxb(bm,gc_x,yy,zz-0.28,1.7,0.06,0.07,0,0.015)
    finish(bm,col,'FL_GateFrames')
    sp.build_path(col,'FL_Path_Main',[(gc_x,39.85),(gc_x,40.5),(gc_x,51.5),(gc_x,52.55)],width=1.15,slab=0.72,curb=True)
    # 左右两列 × 三排 = 6 块田畦：水田稻禾、菜畦圆菜、麦田麦穗
    bm=bmesh.new(); rng=random.Random(711); tag=0
    rows=[42.25,45.75,49.25]
    for side,xc in [(-1, -25.45),(1,-20.55)]:
        for r,yc in enumerate(rows):
            w=3.65; d=2.72; tag+=1
            # 田埂四边与进水口
            for sy in (-1,1): _boxb(bm,xc,yc+sy*(d/2+0.06),gz(xc,yc)+0.10,w+0.34,0.24,0.24,0,0.045)
            for sx in (-1,1): _boxb(bm,xc+sx*(w/2+0.06),yc,gz(xc,yc)+0.10,0.24,d+0.10,0.24,0,0.045)
            for cx in (-1,1):
                for cy in (-1,1): _boxb(bm,xc+cx*(w/2+0.06),yc+cy*(d/2+0.06),gz(xc,yc)+0.15,0.36,0.36,0.32,0.1,0.045)
            # 畦面浅土垄
            for k in range(7):
                yy=yc-d/2+0.28+k*(d-0.50)/6
                _boxb(bm,xc,yy,gz(xc,yc)+0.10,w-0.46,0.13,0.10,0,0.03)
            kind=(r+ (0 if side<0 else 3))%3
            for k in range(6):
                yy=yc-d/2+0.34+k*(d-0.62)/5
                for j in range(8):
                    xx=xc-w/2+0.36+j*(w-0.72)/7+rng.uniform(-.04,.04); zz=gz(xx,yy)+0.15
                    if kind==0:
                        # 稻禾：一丛 6 片弯垂叶 + 穗
                        for q in range(6):
                            a=q*math.pi/3+rng.uniform(-.2,.2); dx=math.cos(a); dy=math.sin(a)
                            pts=[Vector((xx,yy,zz)),Vector((xx+dx*0.10,yy+dy*0.10,zz+0.34)),Vector((xx+dx*0.27,yy+dy*0.27,zz+0.48)),Vector((xx+dx*0.42,yy+dy*0.42,zz+0.34))]
                            _rt(bm,pts,[0.026,0.022,0.018,0.012],sides=5)
                        _boxm(bm,(0,0,0),(0.055,0.16,0.075),Matrix.Translation((xx+0.11,yy+0.06,zz+0.44))@Matrix.Rotation(0.55,4,'Y'),0.012)
                    elif kind==1:
                        # 叶菜：外叶 + 菜心
                        for q in range(6):
                            a=q*math.pi/3; pts=[Vector((xx,yy,zz)),Vector((xx+math.cos(a)*0.12,yy+math.sin(a)*0.12,zz+0.22)),Vector((xx+math.cos(a)*0.18,yy+math.sin(a)*0.18,zz+0.14))]
                            _rt(bm,pts,[0.048,0.055,0.012],sides=5)
                        _ball(bm,(xx,yy,zz+0.17),0.115,9,(1,1,0.85)); _ball(bm,(xx,yy,zz+0.25),0.055,7,(1,1,0.8))
                    else:
                        # 麦/黍：高秆带穗
                        for q in range(5):
                            a=q*math.pi*2/5+rng.uniform(-.3,.3); bx=xx+math.cos(a)*0.07; by=yy+math.sin(a)*0.07; hh=rng.uniform(.55,.78)
                            _cyl(bm,(bx,by,zz),(bx+math.cos(a)*0.05,by+math.sin(a)*0.05,zz+hh),0.016,0.012,5)
                            _ball(bm,(bx+math.cos(a)*0.06,by+math.sin(a)*0.06,zz+hh+0.07),0.045,6,(0.8,0.8,1.9))
    finish(bm,col,'FL_FieldPlots_Crops')
    # 农具与场院小品：灌溉水缸、粪箕、草垛、竹筐、稻草人、小茅棚
    bm=bmesh.new()
    # 水缸
    vx,vy=-22.15,40.85; vz=gz(vx,vy); pts=[Vector((vx,vy,vz)),Vector((vx,vy,vz+0.35)),Vector((vx,vy,vz+0.72)),Vector((vx,vy,vz+0.86))]
    _rt(bm,pts,[0.24,0.42,0.36,0.30],sides=16); _cyl(bm,(vx,vy,vz+0.86),(vx,vy,vz+0.91),0.32,0.27,16)
    # 草垛一对
    for i,(hx,hy) in enumerate([(-26.8,50.9),(-18.9,50.9)]):
        hz=gz(hx,hy); _rt(bm,[Vector((hx,hy,hz)),Vector((hx,hy,hz+0.55)),Vector((hx,hy,hz+1.05)),Vector((hx,hy,hz+1.55))],[0.55,0.62,0.42,0.06],sides=14)
        for k in range(3): _cyl(bm,(hx,hy,hz+0.20+k*0.34),(hx,hy,hz+0.26+k*0.34),0.58-k*0.06,0.58-k*0.06,14)
    # 竹筐/簸箕/木桶
    for (bx,by) in [(-23.7,41.1),(-22.2,45.1),(-22.3,49.1)]:
        bz=gz(bx,by); _cyl(bm,(bx,by,bz),(bx,by,bz+0.38),0.24,0.32,12); _cyl(bm,(bx,by,bz+0.38),(bx,by,bz+0.42),0.34,0.33,12); _cyl(bm,(bx,by,bz+0.03),(bx,by,bz+0.06),0.25,0.25,12)
    # 稻草人
    sx,sy=-25.3,45.7; sz=gz(sx,sy); _cyl(bm,(sx,sy,sz),(sx,sy,sz+1.75),0.045,0.035,7); _cyl(bm,(sx-0.62,sy,sz+1.28),(sx+0.62,sy,sz+1.28),0.035,0.035,7)
    _rt(bm,[Vector((sx,sy,sz+0.85)),Vector((sx,sy,sz+1.50))],[0.27,0.18],sides=10)
    _ball(bm,(sx,sy,sz+1.78),0.16,10,(1,1,1.05)); _cyl(bm,(sx,sy,sz+1.90),(sx,sy,sz+2.05),0.42,0.04,14)
    # 小茅草棚（四柱单坡，置田角）
    px,py=-20.2,50.8; pz=gz(px,py)
    for dx in (-0.9,0.9):
        for dy in (-0.6,0.6): _cyl(bm,(px+dx,py+dy,pz),(px+dx,py+dy,pz+2.05),0.07,0.06,7)
    for k in range(3): _boxm(bm,(0,0,0),(2.5-k*0.12,1.75-k*0.06,0.13),Matrix.Translation((px,py,pz+2.06+k*0.11))@Matrix.Rotation(-0.28,4,'X'),0.04)
    finish(bm,col,'FL_FarmProps')
    # 田间补几丛田埂草/野花与两株田边小树
    for i,(tx,ty) in enumerate([(-28.0,39.6),(-17.7,39.7)]):
        x,y=tx,ty; g1.copy_asset(g1.TREE_TEMPL[(i+2)%len(g1.TREE_TEMPL)],col,f'FL_Tree_{i}',x,y,0.18,0.7*i,0.0)
    for i,(ax,ay) in enumerate([(-27.9,44.2),(-17.8,46.8),(-27.9,49.8)]):
        zz=gz(ax,ay); bm=bmesh.new(); rng=random.Random(715+i)
        for k in range(9):
            px=ax+rng.uniform(-0.32,0.32); py=ay+rng.uniform(-0.32,0.32); h=rng.uniform(.28,.52)
            _rt(bm,[Vector((px,py,zz)),Vector((px+0.05,py,zz+h*0.7)),Vector((px+0.10,py+0.04,zz+h))],[0.022,0.018,0.008],sides=5)
        finish(bm,col,f'FL_WildGrass_{i}')
    print('META_DAOXIANG_FIELDS done',round(time.time()-T0,1),flush=True)

# ================= 全园闭合园墙、角门、花墙、水门 =================
def _g_eff(x,y): return max(gz(x,y),-0.15)

def _lattice_bar(bm,M,xc,zc,length,theta,thick=0.085,width=0.045):
    _boxm(bm,(0,0,0),(length,thick,width),M@Matrix.Translation((xc,0,zc))@Matrix.Rotation(-theta,4,'Y'),0.012)

def _solid_wall_seg(bm,a,b):
    x0,y0=a; x1,y1=b; L=math.hypot(x1-x0,y1-y0)
    if L<0.02: return
    ang=math.atan2(y1-y0,x1-x0); mx=(x0+x1)/2; my=(y0+y1)/2
    g0=_g_eff(x0,y0); g1=_g_eff(x1,y1); gmin=min(g0,g1); gmax=max(g0,g1)
    zbot=gmin-0.24; ztop=gmax+2.68; h=ztop-zbot
    # 石勒脚（加深入水/入土）、粉墙墙身、压顶石与筒瓦墙帽
    _boxb(bm,mx,my,zbot+0.27,L+0.03,0.72,0.54,ang,0.04)
    _boxb(bm,mx,my,zbot+0.56,L+0.035,0.54,0.11,ang,0.026)
    _boxb(bm,mx,my,(zbot+0.58+ztop-0.22)/2,L+0.015,0.43,ztop-0.22-(zbot+0.58),ang,0.022)
    _add_wall_cap(bm,mx,my,ztop,ang,L,0.44)
    # 每隔 4 段留一道凹缝线，打破长墙单调
    for u in (-L/4,L/4):
        if L>1.4:
            px=x0+(x1-x0)*(0.5+u/L); py=y0+(y1-y0)*(0.5+u/L)
            _boxb(bm,px,py,zbot+0.58+(ztop-0.22-zbot-0.58)/2,0.045,0.46,ztop-0.22-zbot-0.58-0.22,ang,0.012)

def _flower_wall_seg(bm,a,b):
    x0,y0=a; x1,y1=b; L=math.hypot(x1-x0,y1-y0)
    if L<0.25: return
    ang=math.atan2(y1-y0,x1-x0); mx=(x0+x1)/2; my=(y0+y1)/2
    g0=_g_eff(x0,y0); g1=_g_eff(x1,y1); gmin=min(g0,g1); gmax=max(g0,g1)
    zbot=gmin-0.24; ztop=gmax+2.68; zb=gmax
    o0=zb+1.06; o1=zb+1.80
    # 勒脚与下槛墙
    _boxb(bm,mx,my,zbot+0.25,L+0.03,0.72,0.50,ang,0.04); _boxb(bm,mx,my,zbot+0.52,L+0.04,0.54,0.10,ang,0.022)
    _boxb(bm,mx,my,(zbot+0.56+o0)/2,L+0.015,0.43,o0-(zbot+0.56),ang,0.02)
    # 漏窗带上下枋
    _boxb(bm,mx,my,o0-0.045,L+0.03,0.48,0.10,ang,0.02); _boxb(bm,mx,my,o1+0.045,L+0.03,0.48,0.10,ang,0.02)
    # 上腰墙与压顶
    _boxb(bm,mx,my,(o1+0.09+ztop-0.22)/2,L+0.015,0.43,(ztop-0.22)-(o1+0.09),ang,0.02)
    _add_wall_cap(bm,mx,my,ztop,ang,L,0.44)
    # 两端及中段花窗砖柱
    for px in (-L/2+0.13,0.0,L/2-0.13):
        if abs(px)<L/2-0.05:
            _boxb(bm,mx+math.cos(ang)*px,my+math.sin(ang)*px,(o0+o1)/2,0.22,0.46,o1-o0+0.20,ang,0.02)
    M=Matrix.Translation((mx,my,0))@Matrix.Rotation(ang,4,'Z')
    xa=-L/2+0.20; xb=L/2-0.20
    if L>0.65:
        # 两个菱形/六角棂花单元（菱花格）
        for sx in (-1,1):
            cx=sx*(L/4-0.02); ww=min(0.42,(L/2-0.24)*0.48); hh=(o1-o0)*0.34
            for th in (math.pi/4,-math.pi/4):
                _lattice_bar(bm,M,cx,(o0+o1)/2,min(ww*2.6,hh*2.6),th,0.10,0.048)
            # 中心铜钱小环（简化八角环）
            for j in range(8):
                a0=j*math.pi/4+math.pi/8; rr=hh*0.55
                px=cx+math.cos(a0)*rr; pz=(o0+o1)/2+math.sin(a0)*rr
                _lattice_bar(bm,M,px,pz,rr*0.80,a0+math.pi/2,0.09,0.042)
        # 角部回纹小撑
        for sx in (-1,1):
            cx=sx*(L/2-0.34); zc=(o0+o1)/2
            _boxb(bm,mx+math.cos(ang)*cx,my+math.sin(ang)*cx,zc,0.06,0.10,o1-o0-0.16,ang,0.012)

def build_water_gate(col,name,gx,gy,ang,width=5.8):
    bm=bmesh.new(); R=width/2-0.18; zc=0.32; deckz=3.42
    # 两侧分水石墩
    for sx in (-1,1):
        px=sx*(width/2+0.50)
        _boxb(bm,px,0,-0.35,0.98,1.10,2.40,0,0.05); _boxb(bm,px,0,1.25,1.10,1.22,0.14,0,0.04)
        _boxb(bm,px,0,2.60,0.92,1.04,2.05,0,0.05); _boxb(bm,px,0,3.52,1.10,1.20,0.22,0,0.045)
        # 分水尖
        _boxm(bm,(0,0,0),(0.72,1.55,1.65),Matrix.Translation((px,0,-0.20))@Matrix.Rotation(math.pi/4,4,'Z'),0.06)
        for sy in (-1,1): _boxb(bm,px,sy*0.72,-0.20,0.52,0.52,1.55,math.pi/4,0.055)
    # 半圆拱券石
    nr=21; rr=R+0.20
    for k in range(nr):
        a=math.pi*(k+0.5)/nr; c=math.cos(a); s=math.sin(a)
        M=Matrix.Translation((c*rr,0,zc+s*rr))@Matrix(((c,0,-s,0),(0,1,0,0),(s,0,c,0),(0,0,0,1)))
        _boxm(bm,(0,0,0),(0.40,1.14,math.pi*rr/nr*0.96),M,0.035)
    # 拱上填料与桥面
    for sx in (-1,1):
        _boxb(bm,sx*R*0.62,0,2.86,R*0.75,1.02,0.92,0,0.035)
    _boxb(bm,0,0,3.24,width+1.70,1.10,0.30,0,0.04)
    _boxb(bm,0,0,deckz,width+2.10,1.32,0.22,0,0.04); _boxb(bm,0,0,deckz+0.12,width+2.20,1.40,0.08,0,0.03)
    # 桥面条石分缝
    for k in range(11): _boxb(bm,-width/2-0.7+k*(width+1.4)/10,0,deckz+0.165,0.055,1.22,0.016,0,0.008)
    # 两侧望柱栏板
    for sy in (-1,1):
        py=sy*0.56
        for k in range(9):
            px=-width/2-0.70+k*(width+1.4)/8
            _boxb(bm,px,py,deckz+0.55,0.20,0.20,1.00,0,0.025); _boxb(bm,px,py,deckz+1.07,0.28,0.28,0.10,0,0.025); _ball(bm,(px,py,deckz+1.17),0.09,8,(1,1,1.28))
            if k<8:
                px2=-width/2-0.70+(k+1)*(width+1.4)/8; cx=(px+px2)/2; L=abs(px2-px)
                _boxb(bm,cx,py,deckz+0.88,L,0.14,0.09,0,0.02); _boxb(bm,cx,py,deckz+0.68,L*0.86,0.085,0.30,0,0.016); _boxb(bm,cx,py,deckz+0.26,L,0.16,0.18,0,0.022)
    # 拱洞两侧水兽头
    for sx in (-1,1):
        for sy in (-1,1):
            _ball(bm,(sx*(width/2+0.52),sy*0.60,1.38),0.20,10,(0.75,1.2,0.8)); _ball(bm,(sx*(width/2+0.52),sy*0.74,1.31),0.13,8,(0.7,1.3,0.65))
    return finish(bm,col,name,loc=(gx,gy,0),rot=ang,elev=0)

def build_boundary(meta):
    col=newcol('Meta_Enclosure',meta)
    xw,xe,yN,yS=-70.3,70.3,52.6,-47.6
    # 每条边：起点、终点、开口（中心t,宽）、花墙区(t0,t1)
    edges=[
      ('N',(xw,yN),(xe,yN),[(47.3,2.0)],[(56.0,69.5),(72.0,88.5)]),
      ('E',(xe,yN),(xe,yS),[(30.0,2.2),(95.6,1.36)],[(49.4,64.8)]),
      ('S',(xe,yS),(xw,yS),[(70.3,5.8),(131.3,2.4)],[]),
      ('W',(xw,yS),(xw,yN),[(4.2,1.36),(74.6,1.9)],[(37.4,55.4)]),
    ]
    bm_s=bmesh.new(); bm_f=bmesh.new(); nseg=0; nflo=0
    for nm,p0,p1,ops,zones in edges:
        L=math.hypot(p1[0]-p0[0],p1[1]-p0[1]); ux=(p1[0]-p0[0])/L; uy=(p1[1]-p0[1])/L
        cuts=sorted([(max(0,c-w/2-0.05),min(L,c+w/2+0.05)) for c,w in ops])
        spans=[]; cur=0.0
        for c0,c1 in cuts:
            if c0>cur+0.04: spans.append((cur,c0))
            cur=max(cur,c1)
        if cur<L-0.04: spans.append((cur,L))
        for sa,sb in spans:
            n=max(1,int(math.ceil((sb-sa)/2.12))); step=(sb-sa)/n
            for k in range(n):
                ta=sa+k*step; tb=ta+step; tm=(ta+tb)/2
                a=(p0[0]+ux*ta,p0[1]+uy*ta); b=(p0[0]+ux*tb,p0[1]+uy*tb)
                inzone=any(z0-0.1<=tm<=z1+0.1 for z0,z1 in zones)
                if inzone: _flower_wall_seg(bm_f,a,b); nflo+=1
                else: _solid_wall_seg(bm_s,a,b); nseg+=1
    finish(bm_s,col,'Boundary_Wall_Solid'); finish(bm_f,col,'Boundary_Wall_FlowerLattice')
    print('META_BOUNDARY segments',nseg,'flower',nflo,flush=True)
    # 四角角柱/抱角石
    bm=bmesh.new()
    for (cx,cy) in [(xw,yN),(xe,yN),(xe,yS),(xw,yS)]:
        zg=_g_eff(cx,cy); zt=zg+3.08; zb=zg-0.35
        _boxb(bm,cx,cy,zb+0.35,1.28,1.28,0.70,0,0.055); _boxb(bm,cx,cy,(zb+0.70+zt-0.25)/2,1.02,1.02,zt-0.25-(zb+0.70),0,0.04)
        _boxb(bm,cx,cy,zt-0.12,1.32,1.32,0.24,0,0.05); _boxb(bm,cx,cy,zt+0.10,1.12,1.12,0.20,0,0.045)
        # 四坡小瓦顶 + 宝珠
        for sx in (-1,1):
            for sy in (-1,1):
                _boxm(bm,(0,0,0),(0.78,0.78,0.06),Matrix.Translation((cx+sx*0.28,cy+sy*0.28,zt+0.24))@Matrix.Rotation(-sy*0.42,4,'X')@Matrix.Rotation(sx*0.42,4,'Y'),0.025)
        _ball(bm,(cx,cy,zt+0.50),0.18,10,(1,1,1.1)); _cyl(bm,(cx,cy,zt+0.56),(cx,cy,zt+0.80),0.07,0.025,8)
    finish(bm,col,'Boundary_CornerPiers')
    # 水门、随墙门与角门
    build_water_gate(col,'Boundary_WaterGate',0.0,yS,math.pi,width=5.8)
    build_gate_world(col,'Boundary_Gate_North',-23.0,yN,0.0,width=2.0,kind='rect',wall_H=2.78,doors=True,roof=True)
    build_gate_world(col,'Boundary_Gate_East',xe,22.6,-math.pi/2,width=2.2,kind='rect',wall_H=2.78,doors=True,roof=True)
    build_gate_world(col,'Boundary_Gate_SouthWest',-61.0,yS,math.pi,width=2.4,kind='rect',wall_H=2.78,doors=True,roof=True)
    build_gate_world(col,'Boundary_Gate_West',xw,27.0,math.pi/2,width=1.9,kind='rect',wall_H=2.72,doors=True,roof=True)
    build_gate_world(col,'Boundary_CornerGate_SE',xe,-43.0,-math.pi/2,width=1.36,kind='rect',wall_H=2.62,doors=True,roof=True)
    build_gate_world(col,'Boundary_CornerGate_SW',xw,-43.4,math.pi/2,width=1.36,kind='rect',wall_H=2.62,doors=True,roof=True)
    print('META_BOUNDARY done',round(time.time()-T0,1),flush=True)

# ================= 园路闭合系统、爬山廊、角门联络 =================
def build_network(meta):
    col=newcol('Meta_Routes',meta)
    # 爬山廊：暖香坞东门 → 凸碧山庄东南角，沿坡逐间找平
    d.new_corridor(col,'Hill_ClimbCorridor',(-12.3,31.5),(-2.8,37.2),width=1.56,height=2.86,bay=1.78,bench=(1,-1),bench_back=True)
    # 凸碧山庄庄前石阶底平台与四向园路
    bm=bmesh.new(); gz0=gz(-6,33.25)
    _boxb(bm,-6.0,33.22,gz0+0.06,5.6,1.25,0.20,0,0.04); _boxb(bm,-6.0,33.22,gz0+0.165,5.1,0.92,0.035,0,0.02)
    for sx in (-1,1): _boxb(bm,-6.0+sx*2.72,33.22,gz0+0.22,0.20,1.25,0.42,0,0.03)
    finish(bm,col,'Hill_StairApron')
    routes=[
      ('Hill_Path_NW',[P('nuanxiang',0.6,5.0),(-20.6,37.7),(-22.2,39.1),(-23.0,40.1)],1.28),
      ('Hill_Path_Spine',[(-20.6,37.7),(-15.2,37.4),(-11.2,36.4),(-8.5,34.6),(-8.2,33.3)],1.25),
      ('Hill_Path_East',[(-3.8,33.3),(-2.0,34.8),(0.8,36.7),(4.6,38.1),(8.0,38.2),(10.8,38.2)],1.25),
      ('Hill_Path_ClimbLink',[(-2.8,37.2),(-2.0,35.4),(-3.7,33.5)],1.12),
      ('EastBank_Path_S',[(48.55,-36.0),(49.9,-33.0),(49.4,-29.5),(48.9,-26.5),(48.4,-23.2)],1.55),
      ('EastBank_Path_N',[(48.4,-22.8),(50.8,-19.8),(53.2,-16.0),(55.6,-12.4),(57.05,-9.75)],1.55),
      ('EastBank_Path_YHLink',[P('yihong',0,-11.5),(49.4,4.55),(55.0,4.85),(62.0,5.0),(67.5,4.2),(67.5,-1.5),(67.5,-7.5),(67.2,-12.5),(62.0,-11.6),(57.5,-10.1),(57.05,-9.88)],1.32),
      ('EastGate_Path',[(70.3,22.6),(68.3,22.6),P('yihong',18.5,3.2)],1.75),
      ('SouthEntry_Path',[(-61.0,-47.4),(-60.2,-44.0),(-59.5,-40.0),(-58.82,-38.1)],1.65),
      ('WestBank_Path_LX_AJ',[(-58.82,-37.5),(-59.2,-34.0),(-58.0,-30.0),(-55.2,-25.8),(-51.2,-20.4),P('aojing',10.2,-0.3),P('aojing',7.2,0.0)],1.45),
      ('WestRing_Path',[(-69.3,27.0),(-69.2,15.0),(-69.0,0.0),(-68.8,-15.0),(-68.5,-30.0),(-67.5,-43.0),(-61.5,-46.6)],1.32),
      ('WestCorner_Path',[(-70.3,-43.4),(-68.7,-43.2),(-67.5,-43.0)],1.20),
      ('EastRing_Path_S',[(70.3,-43.0),(68.4,-36.0),(68.0,-28.0),(67.8,-20.0),(67.5,-15.0),(67.2,-12.8)],1.22),
    ]
    for nm,pts,w in routes:
        sp.build_path(col,nm,pts,width=w,slab=0.86,curb=True,smooth=1)
    # 园路节点指示石/里程小石灯：主要交会点放 6 座无字石标
    for i,(x,y) in enumerate([(48.4,-23.0),(57.05,-9.88),(-23.0,40.1),(-6.0,33.22),(-58.82,-37.5),(-13.7,31.48)]):
        zg=gz(x,y)+0.08; bm=bmesh.new(); _boxb(bm,x,y,zg+0.26,0.42,0.42,0.52,0.2*i,0.04); _boxb(bm,x,y,zg+0.56,0.52,0.52,0.10,0.2*i,0.03); _rt(bm,[Vector((x,y,zg+0.60)),Vector((x,y,zg+1.02))],[0.18,0.10],sides=7); _ball(bm,(x,y,zg+1.08),0.075,8)
        finish(bm,col,f'Meta_RouteMarker_{i}')
    print('META_NETWORK done routes',len(routes),'t=%.1f'%(time.time()-T0),flush=True)

def main():
    meta=newcol('Garden_Meta',mainroot)
    # 清除同名旧集合（若在当前会话重跑）
    for nm in ('Meta_Qiushuang','Meta_Ziling','Meta_LongCuiAn','Meta_TuBiShanZhuang','Meta_NuanXiangWu','Meta_AoJingXiGuan','Meta_LuXueGuang','Meta_DaoxiangFields','Meta_Enclosure','Meta_Routes'):
        c=bpy.data.collections.get(nm)
        if c:
            for o in list(c.all_objects):
                if o.name in bpy.data.objects: bpy.data.objects.remove(o,do_unlink=True)
            if nm in meta.children: meta.children.unlink(c)
    ensure_wm(('WmLotus_','WmWaterLily_Pad_','WmReed_','WmReedFern_'))
    build_qiushuang(meta)
    build_ziling(meta)
    build_longcui(meta)
    build_tubi(meta)
    build_nuanxiang(meta)
    build_aojing(meta)
    build_luxue(meta)
    build_daoxiang_fields(meta)
    build_boundary(meta)
    build_network(meta)
    # 全部网格统一 ClayGrey；有限性、NaN 与计数
    cnt=0; verts=0; tris=0; bad=0; nonclay=0
    for o in bpy.context.scene.objects:
        if o.type=='MESH':
            if len(o.material_slots)==0: o.data.materials.append(clay)
            for slot in o.material_slots:
                if slot.material!=clay: slot.material=clay; nonclay+=1
            cnt+=1; verts+=len(o.data.vertices); o.data.calc_loop_triangles(); tris+=len(o.data.loop_triangles)
            for v in o.data.vertices:
                if not all(math.isfinite(c) for c in v.co): bad+=1; break
    print('META_ALL mesh',cnt,'verts',verts,'tris',tris,'bad',bad,'nonclay_fixed',nonclay,'t=%.1f'%(time.time()-T0),flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/daguanyuan_full_white.blend')
    print('META_SAVED',flush=True)

if __name__=='__main__':
    main()
