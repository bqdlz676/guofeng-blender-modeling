# -*- coding: utf-8 -*-
"""v29 清单补齐（五）：正门铺首门簪、石狮、稻香村稻草人与谷捆、各院铺装补片。
只 ClayGrey；不渲染；不做旧；无匾额文字；可重复执行。
为什么：清单36正门仪制还缺铺首门簪与门前石狮；清单43稻香村缺稻草人与稻禾麦捆；清单54铺装只做了嘉荫堂。
"""
import bpy,bmesh,math,random,time,sys
from mathutils import Vector,Matrix
ROOT='/home/user/Doubao/chats/38454122521460994/blender-daguanyuan'
WHITE='/home/user/Doubao/chats/38454122521460994/guofeng-blender-modeling/projects/daguanyuan/white_model'
sys.path.insert(0,WHITE)
import extend_full_garden_details as d
from extend_full_garden_details import _boxb,_boxm,_cyl,_ball,finish,newcol,gz
T0=time.time(); mainroot=bpy.data.collections.get('FullGarden') or bpy.context.scene.collection

def clean_col(name):
    def purge(c):
        for ch in list(c.children): purge(ch)
        for o in list(c.all_objects):
            if o.name in bpy.data.objects: bpy.data.objects.remove(o,do_unlink=True)
        if c.name in bpy.data.collections: bpy.data.collections.remove(c)
    c=bpy.data.collections.get(name)
    if c: purge(c)
    return newcol(name,mainroot)

def ring_torus(bm,cx,cy,cz,plane,R,r,seg=20,sub=8):
    # plane='YZ' or 'XZ' etc
    for i in range(seg):
        a0=2*math.pi*i/seg; a1=2*math.pi*(i+1)/seg
        for k in range(sub):
            b0=2*math.pi*k/sub; b1=2*math.pi*(k+1)/sub
            def pt(a,b):
                rr=R+r*math.cos(b); off=r*math.sin(b)
                if plane=='YZ': return (cx+off,cy+rr*math.cos(a),cz+rr*math.sin(a))
                return (cx+rr*math.cos(a),cy+rr*math.sin(a),cz+off)
            _cyl(bm,pt(a0,b0),pt(a1,b1),r*.72,r*.72,5,False)

# ================= 1. 正门铺首、门簪、石狮 =================
def build_gate_rites(col):
    # 铺首衔环两只（东向门扇面 x≈-58.3）
    doorx=-58.26; ys=(-13.18,-12.02); zc=5.02
    for yi,y in enumerate(ys):
        # 云纹铜座：中心圆盘+八瓣云瓣
        _cyl(bm0,(doorx,y,zc),(doorx+.07,y,zc),.16,.13,16) if False else None
    bm=bmesh.new()
    for y in ys:
        _cyl(bm,(doorx,y,zc),(doorx+.055,y,zc),.17,.14,16)
        # 云瓣 8 枚围绕
        for k in range(8):
            a=k*math.pi/4+.2
            _ball(bm,(doorx+.07,y+math.cos(a)*.20,zc+math.sin(a)*.20),.075,10,(.45,1.05,1.05))
        # 兽面鼻梁、双眼、眉
        _ball(bm,(doorx+.10,y,zc+.02),.085,12,(.55,1.0,1.1))
        for sx in (-1,1):
            _ball(bm,(doorx+.11,y+sx*.068,zc+.075),.032,8,(.45,1,1)); _ball(bm,(doorx+.10,y+sx*.10,zc+.14),.045,8,(.4,1.4,.7))
        _boxb(bm,doorx+.11,y,zc-.06,.065,.11,.035,0,.01)
        # 衔环：上小环扣 + 下垂大圆环
        ring_torus(bm,doorx+.17,y,zc-.22,'YZ',.145,.028,24,8)
        ring_torus(bm,doorx+.14,y,zc-.04,'YZ',.055,.022,16,7)
    finish(bm,col,'Entry_DoorKnockers')

    # 门簪四枚（六角素面，云纹端头，无字）
    bm=bmesh.new(); zt=6.78
    for k,y in enumerate((-13.34,-12.86,-12.34,-11.86)):
        _cyl(bm,(-58.75,y,zt),(-58.02,y,zt),.115,.105,6)
        _cyl(bm,(-58.02,y,zt),(-57.94,y,zt),.135,.13,6)
        for j in range(6):
            a=j*math.pi/3
            _ball(bm,(-57.91,y+math.cos(a)*.10,zt+math.sin(a)*.10),.035,8)
        _ball(bm,(-57.88,y,zt),.045,9)
        _boxb(bm,-58.00,y,zt+.16,.10,.26,.07,0,.015)
    finish(bm,col,'Entry_MenZan')

    # 石狮一对（东向，雄在西球、雌在东幼）
    for idx,(lx,ly,z0,male) in enumerate([(-57.70,-16.20,3.06,True),(-57.70,-9.00,3.06,False)]):
        bm=bmesh.new()
        # 须弥座：下枋、圭角、束腰、上枋、莲瓣
        _boxb(bm,0,0,0.16,.96,1.06,.32,0,.045)
        _boxb(bm,0,0,0.42,.78,.88,.34,0,.04)
        _boxb(bm,0,0,0.72,.90,1.00,.20,0,.04)
        _boxb(bm,0,0,0.86,1.02,1.12,.10,0,.035)
        for sy in (-1,1):
            for k in range(7):
                px=-0.39+k*.13
                _ball(bm,(px,sy*.48,0.94),.075,9,(1.0,0.75,0.55))
            _boxb(bm,0,sy*.54,0.74,.72,.05,.10,0,.02)
        for sx in (-1,1):
            for k in range(7):
                py=-0.39+k*.13
                _ball(bm,(sx*.46,py,0.94),.075,9,(0.75,1.0,0.55))
        # 狮身坐姿（面向 +x）
        base=0.99
        # 后胯、腰、胸
        _ball(bm,(-.08,0,base+.44),.35,14,(1.05,0.95,1.18))
        _ball(bm,(.13,0,base+.72),.32,14,(1.0,0.95,1.12))
        _ball(bm,(.26,0,base+1.02),.29,14,(1.0,1.0,1.05))
        # 前腿、爪
        for sy in (-1,1):
            _cyl(bm,(.30,sy*.18,base+.82),(.38,sy*.19,base+.10),.095,.11,10)
            _ball(bm,(.43,sy*.19,base+.07),.12,10,(1.3,1.0,0.65))
        # 后腿收拢
        for sy in (-1,1):
            _ball(bm,(-.05,sy*.30,base+.22),.21,12,(1.25,0.75,0.95)); _ball(bm,(.18,sy*.33,base+.08),.12,10,(1.25,1.0,0.6))
        # 头、吻、眼、眉、耳、张口
        _ball(bm,(.42,0,base+1.26),.24,14,(1.0,1.0,0.98))
        _ball(bm,(.60,0,base+1.18),.125,12,(1.12,1.15,0.82))  # 鼻吻
        _boxb(bm,.67,0,base+1.06,.17,.24,.07,0,.025)          # 上颚
        _boxb(bm,.63,0,base+.96,.16,.20,.055,0,.02)           # 下颚
        _ball(bm,(.72,0,base+1.03),.045,8,(1.1,1,0.8))
        for sy in (-1,1):
            _ball(bm,(.53,sy*.13,base+1.33),.040,9)            # 眼
            _ball(bm,(.50,sy*.14,base+1.39),.050,8,(1.0,1.35,.55))  # 眉
            _ball(bm,(.26,sy*.25,base+1.37),.075,10,(.55,0.8,1.3))   # 耳
            # 鬃毛螺髻 5 圈
            for j in range(5):
                a=j*1.25+sy*.3
                _ball(bm,(.33+.12*math.cos(a),sy*(.24+.04*math.sin(a)),base+1.14+.12*math.sin(a)),.062,8,(1,1,1))
            for j in range(3):
                _ball(bm,(.08+j*.085,sy*.27,base+1.27-j*.04),.060,8)
        # 背脊鬃毛
        for j in range(4):
            _ball(bm,(-.16-j*.07,0,base+1.15-j*.06),.065,8,(1.0,0.75,0.9))
        # 尾卷
        for j in range(5):
            a=j*1.25
            _ball(bm,(-.40-.04*j,math.sin(a)*.09,base+.72+math.cos(a)*.10),.075,8)
        # 雄性按绣球（带绶带纹），雌性按幼狮
        if male:
            _ball(bm,(.52,.22,base+.13),.155,14)
            for j in range(8):
                a=j*math.pi/4
                _ball(bm,(.52+.145*math.sin(a)*.0,.22+.16*math.cos(a),base+.13+.16*math.sin(a)),.032,7)
            _boxb(bm,.60,.22,base+.26,.12,.22,.025,0,.008)
        else:
            _ball(bm,(.48,.22,base+.15),.10,10,(1.1,0.95,1.15)); _ball(bm,(.57,.22,base+.21),.075,10)
            _boxb(bm,.63,.22,base+.15,.07,.10,.035,0,.01)
            for sy in (-1,1): _ball(bm,(.47,sy*.08+0.22,base+.11),.035,7)
        # 颈圈与铃铛
        for k in range(18):
            a=k*2*math.pi/18
            _ball(bm,(.33+.03*math.cos(a),.24*math.sin(a),base+1.02+.04*math.cos(a)),.038,7)
        _ball(bm,(.45,0,base+.93),.055,9)
        finish(bm,col,f'Entry_StoneLion_{"E" if male else "W"}',loc=(lx,ly),rot=0,elev=z0)
    print('V29_GATE done',round(time.time()-T0,1),flush=True)

# ================= 2. 稻香村稻草人与谷捆 =================
def build_scarecrow_fields(col):
    # 稻草人：位于东侧田垄（FL_FieldPlots_Crops 附近）(-29.2,46.2)
    sx,sy=-29.6,45.9; z0=gz(sx,sy)
    bm=bmesh.new()
    # 木桩十字架
    _cyl(bm,(0,0,0),(0,0,2.25),.055,.04,9)
    _cyl(bm,(-.05,0,1.65),(.95,0,1.65),.04,.035,8)
    # 稻草躯干（束腰、下摆散草、肩披）
    # 躯干骨架
    for k in range(11):
        a=k*2*math.pi/11
        _cyl(bm,(.0,0,1.15),(math.cos(a)*.22,math.sin(a)*.18,1.84),.026,.030,6)
    # 草束横纹三层
    for zz,rr in ((1.26,.23),(1.48,.26),(1.72,.28)):
        for k in range(22):
            a=k*2*math.pi/22
            _ball(bm,(math.cos(a)*rr,math.sin(a)*rr*.82,zz+.035*math.sin(a*3)),.055,7,(1.0,0.72,1.25))
    # 下摆散草裙 24 根
    for k in range(24):
        a=k*2*math.pi/24
        _cyl(bm,(math.cos(a)*.20,math.sin(a)*.16,1.12),(math.cos(a)*.34,math.sin(a)*.27,.52),.020,.010,5)
    # 两袖草束（左垂、右举）
    for k in range(8):
        a=k*2*math.pi/8
        _cyl(bm,(.38,0,1.63),(.95,0,1.57+math.sin(a)*.09),.03,.018,5)
        _cyl(bm,(-.05-.30,0,1.63),(-.55,0,1.35+math.sin(a)*.09),.03,.018,5)
        for j in range(3):
            _cyl(bm,(.86,0,1.57),(.99,0.04*math.sin(a),1.30+.05*j),.017,.008,5)
            _cyl(bm,(-.55,0,1.35),(-.68,0.04*math.sin(a),1.10+.05*j),.017,.008,5)
    # 头部麻布球与草帽、墨点眼（纯几何小球眼）
    _ball(bm,(0,0,2.02),.20,14,(1.0,1.0,1.06))
    # 斗笠：大锥面+帽檐、草编环
    for seg in range(28):
        a0=seg*2*math.pi/28; a1=(seg+1)*2*math.pi/28
        _cyl(bm,(math.cos(a0)*.46,math.sin(a0)*.46,2.10),(0,0,2.50),.012,.012,5)
    for rr,zr in ((.46,2.10),(.34,2.26),(.20,2.40)):
        for k in range(26):
            a=k*2*math.pi/26
            _ball(bm,(math.cos(a)*rr,math.sin(a)*rr,zr),.020,6,(1,1,1))
    for k in range(18):
        a=k*2*math.pi/18
        _cyl(bm,(math.cos(a)*.20,math.sin(a)*.20,2.17),(math.cos(a)*.46,math.sin(a)*.46,2.10),.014,.012,5)
    for sx2 in (-1,1):
        _ball(bm,(sx2*.075,.17,2.02),.024,8,(0.55,0.6,1.0)); _ball(bm,(sx2*.07,.18,2.02),.012,7)
        _boxb(bm,sx2*.075,.19,2.075,.08,.02,.016,sx2*.25,.005)
    _boxb(bm,0,.20,1.95,.07,.02,.025,0,.006)
    # 系腰草绳、挂葫芦/布条
    for k in range(20):
        a=k*2*math.pi/20
        _ball(bm,(math.cos(a)*.215,math.sin(a)*.18,1.60),.025,6,(1,1,1))
    _ball(bm,(.08,.22,1.45),.075,10,(1,1,1.2)); _cyl(bm,(.08,.22,1.51),(.10,.22,1.58),.02,.015,6)
    # 脚边木棍、草束
    _cyl(bm,(-.12,.14,0),(-.05,.1,.55),.028,.025,7)
    for k in range(6):
        _cyl(bm,(-.34+k*.12,.16,0),(.05*(k-2),.22,.45+.04*(k%3)),.018,.012,5)
    finish(bm,col,'DX_Scarecrow',loc=(sx,sy),rot=0.4,elev=z0)

    # 田垄旁稻禾/麦捆十捆（收割后立捆+平放穗束）
    rng=random.Random(2921); bm=bmesh.new()
    for k in range(10):
        px=.8+rng.uniform(-.1,.1)+ (k%5)*.48; py=-.4+(k//5)*.55+rng.uniform(-.08,.08)
        if k in (2,7):
            # 平放穗束
            for j in range(16):
                a=j*2*math.pi/16
                _cyl(bm,(px,py,0.08),(px+.95*math.cos(a),py+.16*math.sin(a),0.07+.03*math.sin(a*2)),.014,.009,5)
                _ball(bm,(px+.95*math.cos(a),py+.16*math.sin(a),0.12),.04,6,(1,1,2.1))
            continue
        # 立捆：腰部紧、上下散开
        for j in range(18):
            a=j*2*math.pi/18
            _cyl(bm,(px+.13*math.cos(a),py+.12*math.sin(a),0.02),(px+.20*math.cos(a),py+.17*math.sin(a),1.04),.014,.010,5)
            _ball(bm,(px+.20*math.cos(a),py+.17*math.sin(a),1.10),.035,6,(1,1,1.9))
        for zz in (.46,.72):
            for j in range(14):
                a=j*2*math.pi/14
                _ball(bm,(px+.145*math.cos(a),py+.13*math.sin(a),zz),.024,6,(1,1,1.3))
    finish(bm,col,'DX_GrainSheaves',loc=(-28.0,43.8),rot=-0.2,elev=gz(-28.0,43.8))
    print('V29_DX done',round(time.time()-T0,1),flush=True)

# ================= 3. 各院铺装补片 =================
def build_paving(col):
    jobs=[
        ('QSv29_CourtIce','qiushuang',0.0,-5.15,5.2,1.95,22,291),
        ('XXv29_CourtIce','xiaoxiang',0.0,-4.20,5.0,1.70,20,293),
        ('YHv29_CourtIce','yihong',0.0,-3.45,5.4,1.75,22,295),
        ('HWv29_CourtIce','hengwu',0.0,-3.30,5.2,1.70,20,297),
        ('DXv29_CourtIce','daoxiang',0.0,-3.50,4.8,1.70,19,299),
        ('NXv29_CourtIce','nuanxiang',0.0,-3.20,3.8,1.30,15,300),
        ('LCv29_CourtIce','longcui',0.0,-4.50,4.2,1.50,17,301),
    ]
    for name,site,cx,cy,w,h,n,seed in jobs:
        try:
            d.build_icecrack_patch(col,name,site,cx,cy,w,h,n,seed=seed)
        except Exception as ex:
            print('PAVE_SKIP',name,ex,flush=True)
    for name,site,cx,cy,r,seed in [('QSv29_Pearl','qiushuang',0.0,-4.95,.62,292),('YHv29_Pearl','yihong',0.0,-3.30,.62,296)]:
        try: d.build_pebble_medallion(col,name,site,cx,cy,r,seed=seed)
        except Exception as ex: print('MED_SKIP',name,ex,flush=True)
    for name,site,cx,cy,w,h,seed in [('XXv29_Weave','xiaoxiang',0.0,-4.15,2.15,.95,294),('HWv29_Weave','hengwu',0.0,-3.20,2.15,.95,298)]:
        try: d.build_weave_brick_patch(col,name,site,cx,cy,w,h,seed=seed)
        except Exception as ex: print('WEAVE_SKIP',name,ex,flush=True)
    print('V29_PAVE done',round(time.time()-T0,1),flush=True)

def main():
    col=clean_col('Meta_GateRitesV29')
    build_gate_rites(col)
    colp=clean_col('Meta_PavingV29')
    build_paving(colp)
    cold=clean_col('Meta_DXFieldsV29')
    build_scarecrow_fields(cold)
    clay=bpy.data.materials.get('ClayGrey')
    for o in bpy.context.scene.objects:
        if o.type=='MESH':
            if len(o.material_slots)==0: o.data.materials.append(clay)
            for slot in o.material_slots:
                if slot.material!=clay: slot.material=clay
    bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/daguanyuan_full_white.blend')
    print('V29_SAVED t=%.1f'%(time.time()-T0),flush=True)

if __name__=='__main__': main()