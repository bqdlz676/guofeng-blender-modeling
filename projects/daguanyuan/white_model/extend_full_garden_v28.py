# -*- coding: utf-8 -*-
"""v28 清单补齐（四）：秋爽斋、紫菱洲缀锦楼专属室内与平台石桌，服务房外部生活器物与补充种植。
只 ClayGrey；不渲染；不做旧；无匾额文字；可重复执行。
为什么：清单44/45/50仍为空壳或通用陈设，补成原著可辨识的阔朗书房与缀锦楼棋局妆台。
"""
import bpy,bmesh,math,random,time,sys
from mathutils import Vector,Matrix
ROOT='/home/user/Doubao/chats/38454122521460994/blender-daguanyuan'
WHITE='/home/user/Doubao/chats/38454122521460994/guofeng-blender-modeling/projects/daguanyuan/white_model'
sys.path.insert(0,WHITE)
from extend_full_garden_details import _boxb,_boxm,_cyl,_ball as _ball0,finish,newcol,gz,place_asset,asset_list,ensure_wm
def _ball(bm,*a):
    if a and not hasattr(a[0],'__len__'):
        x,y,z,r=a[0],a[1],a[2],a[3]; seg=a[4] if len(a)>4 else 10; sc=a[5] if len(a)>5 else (1,1,1)
        return _ball0(bm,(x,y,z),r,seg,sc)
    return _ball0(bm,*a)
import extend_full_garden as g1
import extend_full_garden_spatial as sp
import extend_full_garden_v27b as b
from garden_sites import SITES,P,RZ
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

def remove_pref(pref):
    for o in list(bpy.data.objects):
        if o.name.startswith(pref): bpy.data.objects.remove(o,do_unlink=True)

def coll_center(cn):
    c=bpy.data.collections.get(cn); xs=[];ys=[];zs=[]
    for o in c.all_objects:
        if o.type=='MESH':
            for bb in o.bound_box:
                w=o.matrix_world@Vector(bb);xs.append(w.x);ys.append(w.y);zs.append(w.z)
    return ((min(xs)+max(xs))/2,(min(ys)+max(ys))/2,min(zs),max(zs))

def books_row(bm,x,y,z,n,ang=0.0,w=.30,h=.045,d=.22):
    for k in range(n):
        _boxb(bm,x,y,z+k*h,w,d,h*.8,ang,0.008)

def scroll_pile(bm,x,y,z,n,ang=0.0):
    for k in range(n):
        bm0=bm
        _cyl(bm,(x-.28*math.cos(ang),y-.28*math.sin(ang),z+.03+k*.058),(x+.28*math.cos(ang),y+.28*math.sin(ang),z+.03+k*.058),.022,.022,8)

# ================= 秋爽斋 =================
def build_qiushuang(col):
    remove_pref('QS_MainIn_'); remove_pref('QS_StudyIn_')
    wx,wy=coll_center('GB_QS_MainHall')[:2]; z=3.82; rot=RZ('qiushuang')
    bm=bmesh.new()
    # 阔朗大案（正对南门，案上法帖、笔筒、笔架、砚台、镇纸、水盂、印章盒）
    b.table(bm,0,0.85,0,2.45,1.00,.82,.09)
    b.chair(bm,0,1.72,0,math.pi,back=1.10)
    # 法帖摊开（两册经折装）
    for k,(px,py,ang) in enumerate([(-0.72,0.90,-0.08),(0.48,0.92,0.12)]):
        _boxb(bm,px,py,0.825,.46,.32,.025,ang,0.008)
        for j in range(3):
            _boxb(bm,px-.14+.14*j,py,0.842,.12,.285,.012,ang,0.003)
    b.brushpot(bm,0.92,0.62,0.82,6)
    b.inkstone(bm,0.22,0.58,0.82,0.05)
    # 笔架：五峰笔山 + 悬笔四支
    _boxb(bm,-0.18,1.12,0.855,.40,.10,.055,0,0.02)
    for k in range(5):
        _ball(bm,-0.34+k*0.08,1.12,0.90+0.045*math.sin(k*1.3),0.035,8,(1,1,1.4))
    for k in range(4):
        px=-0.32+k*0.08
        _cyl(bm,(px,1.135,0.91),(px+.28,1.08,0.99),.011,.010,7)
        _cyl(bm,(px+.28,1.08,0.99),(px+.34,1.07,1.00),.017,.014,7)
    # 铜镇纸两枚、水盂、印盒
    for k in (-1,1): _boxb(bm,0.62+k*0.17,1.14,0.84,.28,.05,.028,0.05*k,0.012)
    b.lathe(bm,-0.86,0.58,0.82,[(0.08,0),(0.12,0.04),(0.115,0.10),(0.085,0.13),(0.05,0.15)],14)
    b.lathe(bm,-0.48,0.55,0.82,[(0.10,0),(0.12,0.04),(0.12,0.09),(0.10,0.10)],14)
    # 两叠线装书、卷轴
    books_row(bm,1.08,0.95,0.82,5,0.10); b.scroll(bm,-1.08,0.18,0.83,0.25,.72)
    # 书架：靠北墙，双联，多层藏书、函套、卷轴
    for ix in (-2.05,2.05):
        _boxb(bm,ix,2.72,1.08,1.30,.42,2.16,0,0.025)
        for k in range(4):
            zz=0.15+k*.52
            _boxb(bm,ix,2.50,zz,.05,.05,.52,0,0.01); _boxb(bm,ix,2.94,zz,.05,.05,.52,0,0.01)
        for k in range(4):
            zz=0.34+k*.52
            _boxb(bm,ix,2.64,zz,1.18,.04,.44,0,0.01)
            n=6 if k%2==0 else 9
            for j in range(n):
                px=ix-0.50+1.0*j/(n-1)
                _boxb(bm,px,2.56,zz+.23,.055,.28,.40,0.0,0.006)
        for k in range(3): _boxb(bm,ix-0.35+0.35*k,2.52,1.46,.26,.28,.32,0,0.01)
    # 香几与三足铜炉
    b.table(bm,2.85,1.55,0,.78,.72,.92,.06)
    b.incense_burner(bm,2.85,1.55,.92,.48,.24,3,True)
    # 琴桌与古琴、琴凳（西侧）
    b.table(bm,-2.85,0.35,0,.78,1.72,.76,.065,math.radians(90))
    # 古琴（曲体）：面板、底板、七弦、岳山、雁足
    gx,gy=-2.85,0.35
    _boxm(bm,(0,0,0),(.34,1.42,.075),Matrix.Translation((gx,gy,0.82)),0.05)
    _boxm(bm,(0,0,0),(.10,.16,.035),Matrix.Translation((gx,gy+.66,0.87)),0.015)
    for k in range(7):
        px=gx-.10+k*.033; _cyl(bm,(px,gy-.62,0.865),(px,gy+.66,0.875),.006,.006,4)
    for k in range(2): _cyl(bm,(gx-.09+k*.18,gy-.48,0.76),(gx-.09+k*.18,gy-.48,0.80),.02,.02,7)
    b.stool(bm,-2.30,0.35,0,.44,.38)
    # 棋桌与棋盘棋子、两只棋罐、鼓凳两把
    b.table(bm,2.65,-0.65,0,1.0,.86,.76,.07)
    _boxb(bm,2.65,-0.65,0.80,.68,.68,.055,0.06,0.015)
    for k in range(9):
        off=-.28+k*.07
        _boxb(bm,2.65+off,-0.65,0.832,.012,.58,.008,0.06,0.002)
        _boxb(bm,2.65,-0.65+off,0.832,.58,.012,.008,0.06,0.002)
    for k in range(4):
        b.lathe(bm,2.31+k*.21,-0.63+0.20*(k%2),0.833,[(0.065,0),(0.08,0.03),(0.07,0.075),(0.045,0.09)],12)
        _ball(bm,2.31+k*.21,-0.63+0.20*(k%2),0.92,0.035,8)
    for a in (0.2,2.6):
        b.stool(bm,2.65+math.cos(a)*.82,-0.65+math.sin(a)*.82,0,.42,.38)
    # 茶桌与茶具（东前角）
    b.table(bm,2.75,-2.05,0,.82,.62,.68,.06)
    b.lathe(bm,2.75,-2.05,0.68,[(0.08,0),(0.12,0.05),(0.115,0.14),(0.08,0.18),(0.05,0.21)],14)
    _cyl(bm,(2.63,-2.05,0.80),(2.48,-2.05,0.86),0.024,0.018,8); _ball(bm,(2.75,-2.05,0.91),0.03,8)
    for k in range(3): b.lathe(bm,2.75+0.15*math.cos(k*2.1),-2.05+0.15*math.sin(k*2.1),0.68,[(0.03,0),(0.052,0.03),(0.046,0.07)],10,False)
    # 竹石盆景：大盆、土、湖石立峰、三竿竹、竹叶层
    px,py=0.0,-1.15
    b.lathe(bm,px,py,0,[(0.42,0),(0.50,0.08),(0.48,0.30),(0.52,0.34),(0.50,0.38)],22,False)
    _cyl(bm,(px,py,0.24),(px,py,0.32),0.46,0.45,20)
    # 湖石立峰：孔洞用大小球拼接轮廓
    for k,(sx,sy,sz,r) in enumerate([(0.0,0.0,0.78,.24),(0.12,0.02,0.96,.18),(-0.08,0.03,1.12,.14),(0.04,0.0,1.27,.10),(-0.20,0.02,0.64,.16),(0.22,-0.02,0.62,.13)]):
        _ball(bm,(px+sx,py+sy,sz),r,12,(1.0,0.86,1.25))
    for k in range(3):
        bx=px-0.22+k*0.22; by=py+0.17; bh=1.55+0.18*(k%2)
        _cyl(bm,(bx,by,0.30),(bx+0.06*(k-1),by,0.30+bh),0.026,0.018,8)
        for j in range(3):
            zz=0.56+j*0.26
            _cyl(bm,(bx,by,zz),(bx,by,zz+0.02),0.032,0.032,8)
        for j in range(4):
            lx=bx+0.12*(j-1.5); lz=0.30+bh-0.15-0.1*(j%2)
            _boxb(bm,lx,by+0.02,lz,.22,.02,.012,0.25*(j-1.5),0.004)
            _boxb(bm,lx,by-0.05,lz-0.09,.20,.02,.012,-0.22*(j-1.5),0.004)
    # 青花大鱼缸（门口西侧）与水、鱼
    vx,vy=-2.85,-2.05
    b.lathe(bm,vx,vy,0,[(0.42,0),(0.50,0.10),(0.56,0.45),(0.54,0.72),(0.60,0.78),(0.58,0.82)],24,False)
    _cyl(bm,(vx,vy,0.69),(vx,vy,0.705),0.53,0.53,24)
    for k in range(4):
        a=k*1.6+0.4; fx=vx+math.cos(a)*.26; fy=vy+math.sin(a)*.24
        _ball(bm,(fx,fy,0.72),0.045,8,(1.0,1.9,0.45)); _boxb(bm,fx+math.cos(a)*.09,fy+math.sin(a)*.09,0.725,.07,.03,.02,a,0.006)
    # 宫灯/落地灯、地毯
    for sx in (-1,1): b.hanging_lantern(bm,sx*1.9,-1.55,3.25,.66,.48,.48)
    for sx in (-1,1):
        lx=sx*3.15; ly=-1.8
        b.lathe(bm,lx,ly,0,[(0.24,0),(0.27,0.04),(0.15,0.08),(0.09,0.13)],14)
        _cyl(bm,(lx,ly,0.10),(lx,ly,1.48),0.035,0.04,9)
        for j in range(4):
            a=j*math.pi/2+.78
            _boxb(bm,lx+math.cos(a)*.19,ly+math.sin(a)*.19,1.55,.025,.025,.64,a,0.008)
        _boxb(bm,lx,ly,1.23,.27,.27,.46,0,0.05); _boxb(bm,lx,ly,1.74,.36,.36,.06,0,0.02); _boxb(bm,lx,ly,0.93,.36,.36,.06,0,0.02)
    finish(bm,col,'QS_MainKuoLangInterior',loc=(wx,wy),rot=rot,elev=z)

    # 小书房（东厢）：画案、书柜、榻、棋桌、卷轴架、盆景
    wx2,wy2=coll_center('GB_QS_Study')[:2]; z2=3.24
    bm=bmesh.new()
    b.table(bm,-0.55,0.35,0,1.65,.82,.76,.07)
    b.chair(bm,-0.55,1.05,0,math.pi,back=1.04)
    _boxb(bm,-0.68,0.42,0.765,.56,.34,.014,0.03,0.004)
    _boxb(bm,-0.68,0.42,0.776,.50,.29,.012,-0.02,0.003)
    b.brushpot(bm,-0.02,0.24,0.76,4); b.inkstone(bm,0.14,0.12,0.76,0.04)
    _boxb(bm,-0.12,0.60,0.80,.32,.08,.04,0,0.012)
    for k in range(3): _ball(bm,-0.24+k*.12,0.60,0.835+0.03*math.sin(k*1.6),0.025,7,(1,1,1.5))
    b.scroll(bm,-1.12,0.05,0.78,0.3,.60)
    # 书柜
    _boxb(bm,1.95,1.62,1.05,.95,.36,2.05,0,0.025)
    for k in range(4):
        zz=0.15+k*.48; _boxb(bm,1.95,1.45,zz,.04,.04,.48,0,0.008); _boxb(bm,1.95,1.79,zz,.04,.04,.48,0,0.008); _boxb(bm,1.95,1.55,zz,.86,.04,.42,0,0.008)
        for j in range(6): _boxb(bm,1.55+j*.15,1.46,zz+.22,.045,.24,.38,0,0.006)
    # 榻（东侧）
    _boxb(bm,2.05,0.35,.26,.98,1.90,.38,0,0.05)
    _boxb(bm,2.05,0.35,.48,.92,1.82,.12,0,0.06)
    _boxb(bm,2.05,1.26,.84,.92,.10,.62,0,0.05)
    _boxb(bm,2.05,0.35,.58,.84,1.70,.035,0,0.02)
    for k in range(2):
        _boxb(bm,1.72+.62*k,1.34,.86,.10,.10,.58,0,0.02)
    _boxb(bm,1.58,0.35,.66,.22,.56,.16,0,0.05)
    # 棋桌小几
    b.table(bm,-2.0,-0.65,0,.72,.72,.68,.06)
    _boxb(bm,-2.0,-0.65,0.72,.50,.50,.045,0.05,0.012)
    for k in range(2): b.lathe(bm,-2.0+(-1)**k*.22,-0.65,0.72,[(0.05,0),(0.065,0.03),(0.055,0.07)],10)
    # 卷轴架
    _boxb(bm,-2.15,1.35,0.55,.92,.30,.06,0,0.02); _boxb(bm,-2.58,1.35,0.33,.06,.30,.44,0,0.015); _boxb(bm,-1.72,1.35,0.33,.06,.30,.44,0,0.015)
    for k in range(4): scroll_pile(bm,-2.42+k*.18,1.35,0.58,3)
    # 竹石小盆景
    b.lathe(bm,-0.45,-1.05,0,[(0.20,0),(0.24,0.05),(0.22,0.18),(0.25,0.20)],16,False)
    for k in range(3): _ball(bm,-0.45+.08*(k-1),-1.05,0.32+0.18*k,0.14-0.03*k,10,(1.0,0.85,1.35))
    for k in range(2):
        _cyl(bm,(-0.52+0.15*k,-1.0,0.18),(-0.50+0.15*k,-1.0,1.0+0.12*k),.018,.013,7)
        _boxb(bm,-0.42+0.15*k,-0.99,0.88+0.12*k,.18,.018,.012,0.3-0.6*k,0.004)
    b.hanging_lantern(bm,0.0,0.1,2.95,.55,.42,.42)
    finish(bm,col,'QS_StudyInterior',loc=(wx2,wy2),rot=rot,elev=z2)
    print('V28_QS done',round(time.time()-T0,1),flush=True)

# ================= 紫菱洲缀锦楼 =================
def build_ziling(col):
    wx,wy=coll_center('GB_ZL_ZhuiJinLou')[:2]; z=1.85; rot=RZ('ziling')
    bm=bmesh.new()
    # 中央棋桌与围棋盘、棋罐、四鼓凳
    b.table(bm,0,0.0,0,1.18,1.02,.78,.085)
    _boxb(bm,0,0.0,0.83,.78,.78,.065,0.0,0.015)
    for k in range(11):
        off=-.34+k*.068
        _boxb(bm,off,0,0.868,.012,.68,.009,0,0.002); _boxb(bm,0,off,0.868,.68,.012,.009,0,0.002)
    for k in range(5):
        a=0.4+k*1.25; px=.34*math.cos(a)*.9; py=.34*math.sin(a)*.9
        b.lathe(bm,px,py,0.868,[(0.075,0),(0.095,0.035),(0.085,0.085),(0.055,0.10)],12)
        _ball(bm,px,py,0.985,0.045,8)
        if k<4: _ball(bm,px+.13,py-.05,0.878,0.025,7)
    for a in (0.3,1.85,3.4,4.95):
        b.stool(bm,math.cos(a)*.88,math.sin(a)*.88,0,.43,.40,ang=a)
    # 西侧书案、文房、书册、烛台、椅
    b.table(bm,-2.85,0.65,0,1.95,.90,.80,.08,math.radians(90))
    b.chair(bm,-3.48,0.65,0,math.radians(90),back=1.06)
    _boxb(bm,-2.88,0.55,0.81,.34,.46,.018,0.1,0.004)
    b.brushpot(bm,-2.86,1.12,0.80,4); b.inkstone(bm,-2.76,0.30,0.80,0.03)
    b.bookstack(bm,-3.02,0.94,0.80,5,0.1)
    b.scroll(bm,-3.05,0.18,0.82,1.2,.56)
    b.candlestick(bm,-2.78,1.38,0.80,.34)
    books_row(bm,-2.55,1.40,0.80,3,0.0)
    # 东侧妆台：长案、镜架椭圆铜镜、妆奁盒、粉盒、胭脂、梳篦、花瓶、绣凳
    b.table(bm,2.85,0.65,0,1.90,.86,.80,.08,math.radians(-90))
    b.stool(bm,3.38,0.65,0,.46,.40)
    _boxb(bm,2.94,0.65,0.86,.16,.76,.56,0,0.035)
    # 椭圆立镜
    for k in range(18):
        a0=k*2*math.pi/18; a1=(k+1)*2*math.pi/18
        _cyl(bm,(2.90,0.65+math.cos(a0)*.30,1.44+math.sin(a0)*.40),(2.90,0.65+math.cos(a1)*.30,1.44+math.sin(a1)*.40),.025,.025,8)
    for k in range(9):
        a0=k*2*math.pi/9; a1=(k+1)*2*math.pi/9
        _cyl(bm,(2.96,0.65+math.cos(a0)*.27,1.44+math.sin(a0)*.36),(2.96,0.65+math.cos(a1)*.27,1.44+math.sin(a1)*.36),.012,.012,6)
    _cyl(bm,(2.91,0.65,0.80),(2.91,0.65,1.08),.035,.03,9)
    # 妆奁箱（带盖、抽屉、铜饰）
    _boxb(bm,2.88,1.12,0.955,.34,.46,.24,0,0.025); _boxb(bm,2.86,1.12,1.095,.40,.50,.06,0,0.03)
    for k in range(2): _boxb(bm,2.71,1.12,0.91+.09*k,.015,.10,.025,0,0.008)
    for k in range(3): b.lathe(bm,2.92,0.38+0.18*k,0.80,[(0.075,0),(0.09,0.03),(0.085,0.06),(0.055,0.07)],12)
    _boxb(bm,2.84,1.42,0.825,.24,.16,.035,0.1,0.01)
    b.vase(bm,2.95,0.06,0.80,.42,.13,14); b.flower_head(bm,2.95,.06,1.26,.11,12)
    # 北侧架子床（带帐架、床围、枕被、脚踏）、床头小几
    bx,by=1.20,2.55
    _boxb(bm,bx,by,.28,1.62,2.18,.34,0,0.05)
    _boxb(bm,bx,by,.48,1.50,2.05,.12,0,0.05)
    # 四柱、顶架、楣子、挂帐（静态褶皱）
    for sx in (-1,1):
        for sy in (-1,1): _cyl(bm,(bx+sx*.76,by+sy*1.01,.42),(bx+sx*.76,by+sy*1.01,2.35),.07,.06,10)
    for sy in (-1,1): _boxb(bm,bx,by+sy*1.01,2.38,1.66,.12,.12,0,0.025)
    for sx in (-1,1): _boxb(bm,bx+sx*.76,by,2.38,.12,2.16,.12,0,0.025)
    for k in range(5):
        _boxb(bm,bx-.68+k*.34,by-1.02,2.17,.26,.045,.26,0,0.012); _boxb(bm,bx-.68+k*.34,by+1.02,2.17,.26,.045,.26,0,0.012)
    # 帐幔两幅自顶垂下，褶皱
    for sx in (-1,1):
        for k in range(5):
            px=bx+sx*(.66+.02*k); _boxm(bm,(0,0,0),(.10,.22,1.72),Matrix.Translation((px,by-.38-.16*k,1.40))@Matrix.Rotation(0.10*(k-2)*(1 if sx<0 else -1),4,'Z'),.035)
    # 床围（三面矮栏）、被褥、枕
    for sy in (-1,1): _boxb(bm,bx,by+sy*1.04,.68,1.55,.07,.40,0,0.025)
    _boxb(bm,bx,by,.58,1.38,1.86,.12,0,0.08)
    _boxb(bm,bx,by-.55,.67,1.28,1.05,.10,0,0.07)
    _boxb(bm,bx,by+.78,.72,.92,.38,.16,0,0.07); _boxb(bm,bx-0.48,by+.78,.75,.42,.34,.15,0,0.06)
    _boxb(bm,bx,by-1.28,.22,1.05,.36,.10,0,0.025)  # 脚踏
    # 床头小几与茶具
    b.table(bm,-0.10,2.85,0,.62,.50,.72,.055)
    b.lathe(bm,-.10,2.85,.72,[(0.07,0),(0.105,0.045),(0.10,0.13),(0.07,0.16),(0.045,0.19)],14); _ball(bm,-.10,2.85,.93,0.028,8)
    # 西后侧衣柜（双门、铜环、顶箱）
    _boxb(bm,-2.20,2.88,1.05,1.28,.52,2.08,0,0.03); _boxb(bm,-2.20,2.88,2.20,1.36,.60,.26,0,0.035)
    _boxb(bm,-2.20,2.61,1.10,.02,.025,1.74,0,0.006)
    for sx in (-1,1):
        _boxb(bm,-2.20+sx*.30,2.60,1.10,.50,.02,1.56,0,0.015)
        for k in (-1,1): _ball(bm,-2.20+sx*.10,2.56,1.18+k*.06,.035,8)
    # 窗扇四扇（东西内壁装饰棂格）
    for sx in (-1,1):
        for k in range(2):
            px=sx*3.62; py=-0.75-k*1.22
            _boxm(bm,(0,0,0),(.05,1.12,2.24),Matrix.Translation((px,py,1.48)),0.03)
            for j in range(4):
                _boxb(bm,px-sx*.03,py-.42+.28*j,1.56,.016,.035,1.55,0,0.004)
            for j in range(6):
                _boxb(bm,px-sx*.03,py,0.84+.25*j,.016,.90,.035,0,0.004)
            _boxb(bm,px-sx*.03,py,0.62,.02,.98,.34,0,0.01)
    # 地毯、宫灯四盏、落地灯两座、香炉
    _boxb(bm,0,0.0,0.02,4.2,3.6,.035,0,0.02)
    for sx in (-1,1):
        for sy in (-1,1): b.hanging_lantern(bm,sx*2.15,0.15+sy*2.25,3.45,.66,.50,.50)
    for sx in (-1,1):
        lx=sx*3.05; ly=-2.25
        b.lathe(bm,lx,ly,0,[(0.23,0),(0.26,0.04),(0.14,0.09),(0.09,0.13)],14)
        _cyl(bm,(lx,ly,0.10),(lx,ly,1.55),.035,.04,9)
        _boxb(bm,lx,ly,1.16,.26,.26,.44,0,0.05); _boxb(bm,lx,ly,1.65,.34,.34,.06,0,0.02)
    b.incense_burner(bm,2.20,1.95,.0,.46,.23,3,True)
    finish(bm,col,'ZL_ZhuiJinLouInterior',loc=(wx,wy),rot=rot,elev=z)

    # 平台石桌与四石墩（南侧临水平台）
    bm=bmesh.new(); z2=1.14; tx,ty=37.8,-28.12
    b.lathe(bm,tx,ty,z2,[(0.46,0),(0.50,0.06),(0.22,0.14),(0.18,0.22),(0.26,0.72),(0.58,0.78),(0.66,0.84),(0.60,0.88)],20)
    _cyl(bm,(tx,ty,z2+0.74),(tx,ty,z2+0.84),0.62,0.62,24)
    for k in range(4):
        a=k*math.pi/2+0.4; px=tx+math.cos(a)*1.02; py=ty+math.sin(a)*1.02
        b.stool(bm,px,py,z2,.46,.42,ang=a)
    # 石桌上一局残棋、茶壶、茶杯
    _boxb(bm,tx,ty,z2+0.875,.60,.60,.045,0.04,0.012)
    for k in range(7):
        off=-.24+k*.08
        _boxb(bm,tx+off,ty,z2+0.90,.01,.50,.006,0.04,0.001); _boxb(bm,tx,ty+off,z2+0.90,.50,.01,.006,0.04,0.001)
    for k in range(5): _ball(bm,tx-.2+.1*k,ty-.12+.07*(k%2),z2+0.915,0.022,7)
    b.lathe(bm,tx+.38,ty+.18,z2+.88,[(0.065,0),(0.10,0.045),(0.095,0.13),(0.065,0.16),(0.04,0.19)],14); _ball(bm,tx+.38,ty+.18,z2+1.08,.026,8)
    finish(bm,col,'ZL_DeckStoneTable',rot=0,elev=0)
    print('V28_ZL done',round(time.time()-T0,1),flush=True)

# ================= 服务房外部生活器物 =================
def build_service_extras(col):
    # 夹道北排厨房外：水缸、柴垛、菜筐、灶台烟囱旁边的加工桌；茶房外茶炉、水桶
    basex=23.0; z=3.91 if False else None
    # 取 SV_Row_North 室内地面高度：对象包围盒底面
    ob=bpy.data.objects.get('SV_Row_North_Interior'); gz0=min((ob.matrix_world@Vector(c)).z for c in ob.bound_box) if ob else 6.0
    # 外部东侧夹道 x=26.85 两侧留 0.7m 通道，器物贴墙根
    bm=bmesh.new()
    # 水缸两只（东南角、厨房外）
    for i,(px,py) in enumerate([(26.25,43.3),(26.25,44.1)]):
        b.lathe(bm,px,py,gz0,[(0.28,0),(0.34,0.06),(0.37,0.30),(0.35,0.48),(0.39,0.52),(0.37,0.55)],18,False)
        _cyl(bm,(px,py,gz0+0.45),(px,py,gz0+0.465),0.335,0.335,20)
    # 柴垛（贴墙，两层交错）
    for j in range(3):
        for k in range(5):
            px=22.95+k*.23; py=38.55; zz=gz0+0.09+j*.17
            if j==2 and (k==0 or k==4): continue
            _cyl(bm,(px-.28,py,zz),(px+.28,py,zz),.085,.085,10)
    # 菜筐、木桶
    for i,(px,py,rr,hh) in enumerate([(26.35,45.0,.25,.32),(26.35,45.55,.22,.28)]):
        b.lathe(bm,px,py,gz0,[(rr*.7,0),(rr,0.04),(rr*.86,hh*.8),(rr*.98,hh)],14,False)
        for k in range(3): _cyl(bm,(px,py,gz0+.06+k*hh*.24),(px,py,gz0+.075+k*hh*.24),rr*.85,rr*.9,14)
    # 木桶带提梁
    tx,ty=26.25,41.1
    b.lathe(bm,tx,ty,gz0,[(0.22,0),(0.25,0.05),(0.23,0.34),(0.25,0.37)],16,False)
    for k in range(10):
        a=k*2*math.pi/10
        _cyl(bm,(tx+math.cos(a)*.24,ty+math.sin(a)*.24,gz0+.02),(tx+math.cos(a)*.24,ty+math.sin(a)*.24,gz0+.35),.015,.015,5)
    _cyl(bm,(tx-.22,ty,gz0+.35),(tx,ty,gz0+.56),.018,.018,7); _cyl(bm,(tx,ty,gz0+.56),(tx+.22,ty,gz0+.35),.018,.018,7)
    # 外置洗碗木盆架与挂布
    px,py=22.95,41.4
    _boxb(bm,px,py,gz0+.55,.55,.42,.06,0,0.015)
    for sx in (-1,1):
        for sy in (-1,1): _cyl(bm,(px+sx*.22,py+sy*.16,gz0),(px+sx*.22,py+sy*.16,gz0+.86),.025,.022,7)
    b.lathe(bm,px,py,gz0+.58,[(0.20,0),(0.25,0.06),(0.23,0.20),(0.25,0.23)],16,False)
    _boxb(bm,px+.27,py,gz0+.78,.03,.34,.62,0,0.01)
    # 值房外灯笼挑杆、石阶旁扫帚
    sx,sy=26.35,48.2
    _cyl(bm,(sx,sy,gz0),(sx,sy,gz0+2.2),.04,.03,8); _cyl(bm,(sx,sy,gz0+2.1),(sx+.6,sy,gz0+2.1),.025,.02,7)
    b.hanging_lantern(bm,sx+.45,sy,gz0+2.08,.42,.3,.3)
    # 扫帚两把
    for k in range(2):
        bx=26.25; by=40.4+k*.28
        _cyl(bm,(bx,by,gz0+.04),(bx-.09,by-.08,gz0+1.35),.022,.018,7)
        for j in range(6):
            _cyl(bm,(bx-.09,by-.08,gz0+1.28),(bx-.16+j*.025,by-.12+j*.014,gz0+.02),.012,.006,5)
    finish(bm,col,'SV_ServiceExtras',rot=0,elev=0)
    print('V28_SV done',round(time.time()-T0,1),flush=True)

# ================= 补充种植：垂柳、菊花、藤蔓/灌木 =================
def build_more_plants(col):
    # 用集合占位避免与建筑冲突；只放在空岸/林缘
    obst=[]
    for cn in list(bpy.data.collections):
        if cn.name.startswith(('GB_','Arch_','Entry_')) or cn.name in ('ZL_Balustrade','QS_MainBase'):
            try:
                xs=[];ys=[];zs=[]
                for o in cn.all_objects:
                    if o.type=='MESH':
                        for bv in o.bound_box:
                            w=o.matrix_world@Vector(bv); xs.append(w.x);ys.append(w.y);zs.append(w.z)
                if xs: obst.append((min(xs),max(xs),min(ys),max(ys),min(zs),max(zs)))
            except Exception: pass
    # 岸线垂柳候选点（沿湖岸内圈）
    cand=[(-24,-26.0),(-12,-29.5),(0,-38.8),(8,-31.5),(18,-27.5),(27,-24.5),(45,-27.0),(52,-25.0),(-52,-28.5),(-58,-26.0),(-10,-44.5),(20,-44.0),(58,-30.0),(-36,-42.0)]
    def free(x,y,hi=1.3):
        g=gz(x,y)
        if g is None or g<0.02 or g>hi: return False
        for x0,x1,y0,y1,z0,z1 in obst:
            if x0-1.3<x<x1+1.3 and y0-1.3<y<y1+1.3 and z0<g+3 and z1>g+0.3: return False
        return True
    placed=[]
    for i,(x,y) in enumerate(cand):
        if not free(x,y): continue
        if any((x-px)**2+(y-py)**2<5.0**2 for px,py in placed): continue
        placed.append((x,y)); sp.build_willow(col,f'V28_Willow_{i}',x,y,h=7.4+0.4*(i%3),seed=3100+i)
    # 菊花丛：暖香坞、栊翠庵、蘅芜苑、稻香村附近，避开障碍与既有
    rng=random.Random(3107); spots=[(-16.5,26.0),(-24.5,27.5),(-13.0,29.0),(17.0,38.5),(14.5,40.0),(21.0,40.5),(52.0,44.5),(55.0,42.0),(53.5,48.0),(-60.0,43.0),(-59.0,47.0),(-62.0,48.5),(44.5,-9.2),(47.5,-9.8)]
    ci=0
    for sx,sy in spots:
        if not free(sx,sy,9.0): continue
        bm=bmesh.new(); g=gz(sx,sy); okc=0
        for k in range(5):
            px=rng.uniform(-.7,.7); py=rng.uniform(-.5,.5)
            if not free(sx+px,sy+py,9.0): continue
            b.chrysanthemum(bm,px,py,gz(sx+px,sy+py)-g,0.44+rng.uniform(-.05,.08),rng.randint(1,3)); okc+=1
        if okc:
            finish(bm,col,f'V28_ChrysCluster_{ci}',loc=(sx,sy),rot=0,elev=g); ci+=1
        else: bm.free()
    # 林缘灌木/藤蔓斑块：贴墙根与石隙，低矮花叶球
    sh=0; rng=random.Random(3111)
    for sx,sy in [(-65.0,-12.0),(-64.0,-6.0),(-63.0,2.0),(66.5,12.0),(65.5,20.0),(64.0,34.0),(0,-46.0),(15,-46.5),(-28,-34.0),(24,-33.5),(-40,-34.5),(54,-38.0),(-27.5,25.5),(-22.0,24.5),(12.5,40.5),(20.0,41.5),(53.5,38.0),(-62.0,41.0),(-46.0,41.0),(-42.0,48.0)]:
        if not free(sx,sy,9.0): continue
        g=gz(sx,sy); bm=bmesh.new()
        for k in range(8):
            a=k*1.9; rr=rng.uniform(.28,.46); px=rng.uniform(-.9,.9); py=rng.uniform(-.6,.6)
            _ball(bm,(px,py,rr*.55),rr,10,(1.25,1.15,0.78)); _ball(bm,(px+.2*rng.uniform(-1,1),py+.2*rng.uniform(-1,1),rr*1.1),rr*.68,9,(1.1,1.0,0.9))
        finish(bm,col,f'V28_ShrubPatch_{sh}',loc=(sx,sy),rot=0,elev=g); sh+=1
    print('V28_PLANTS willows',len(placed),'chrys',ci,'shrubs',sh,'obst',len(obst),'t',round(time.time()-T0,1),flush=True)

def main():
    col=clean_col('Meta_InteriorV28')
    build_qiushuang(col)
    build_ziling(col)
    build_service_extras(col)
    colp=clean_col('Meta_PlantV28')
    build_more_plants(colp)
    clay=bpy.data.materials.get('ClayGrey')
    for o in bpy.context.scene.objects:
        if o.type=='MESH':
            if len(o.material_slots)==0: o.data.materials.append(clay)
            for slot in o.material_slots:
                if slot.material!=clay: slot.material=clay
    bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/daguanyuan_full_white.blend')
    print('V28_SAVED t=%.1f'%(time.time()-T0),flush=True)

if __name__=='__main__': main()