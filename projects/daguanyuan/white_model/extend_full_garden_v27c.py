# -*- coding: utf-8 -*-
"""v27 清单补齐（三）：省亲牌坊月台广场、各院专属陈设/室外生活器物、铺装、植物加密。
全盛期干净白模；只 ClayGrey；不渲染；不做旧；无匾额文字。可重复执行。
为什么：补齐省亲别墅中轴仪典空间、凸碧/暖香/凹晶/芦雪/藕香/稻香村生活内容与林缘植物层次。
适用条件：在已运行 v27/v27b 的 daguanyuan_full_white.blend 上运行。
"""
import bpy,bmesh,math,random,time,sys
from mathutils import Vector,Matrix
ROOT='/home/user/Doubao/chats/38454122521460994/blender-daguanyuan'
WHITE='/home/user/Doubao/chats/38454122521460994/guofeng-blender-modeling/projects/daguanyuan/white_model'
sys.path.insert(0,WHITE)
import extend_full_garden_details as d
from extend_full_garden_details import _boxb,_boxm,_cyl,_ball,finish,newcol,place_asset,asset_list,ensure_wm
import extend_full_garden as g1
import extend_full_garden_spatial as sp
import extend_full_garden_sites as ss
from garden_sites import SITES,P,RZ,C
import extend_full_garden_v27b as b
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
                w=o.matrix_world@Vector(bb); xs.append(w.x);ys.append(w.y);zs.append(w.z)
    return ((min(xs)+max(xs))/2,(min(ys)+max(ys))/2,min(zs),max(zs))

def gz_safe(x,y):
    try: return ss.gz(x,y)
    except Exception: return 0.0

# ================= 1. 省亲牌坊广场（大观楼南轴水上石台） =================
def build_shengqin_plaza(col):
    # 修正牌坊落地高度（finish 的 loc 不接收 z）
    pf=bpy.data.objects.get('Archway_Shengqin')
    if pf: pf.location.z=0.35
    top=0.35; x0,x1=-8.4,8.4; y0,y1=-25.6,-14.9
    bm=bmesh.new(); cx=(x0+x1)/2; cy=(y0+y1)/2; w=x1-x0; d=y1-y0
    # 承台、分水尖、水下桩基
    _boxb(bm,cx,cy,top-0.55,w,d,1.10,0,0.08)
    _boxb(bm,cx,cy,top-0.06,w+0.22,d+0.22,0.12,0,0.05)
    _boxb(bm,cx,cy,-1.15,w-1.0,d-0.8,1.25,0,0.06)
    for k in range(7):
        px=x0-0.16; py=y0+0.8+(d-1.6)*k/6
        _ball(bm,(px,py,top-0.55),0.42,10,(0.85,1.25,1.25))
    for sx in (-1,1):
        for k in range(5):
            px=x0+(w)*(k+0.5)/5; py=cy+sx*(d/2-0.02)
            _boxb(bm,px,py,top-0.30,0.55,0.22,0.72,0,0.035)
    # 广场铺面：冰裂大板 + 中央御路浮雕带（莲纹云纹无字）
    _boxb(bm,cx,cy,top+0.01,w-0.55,d-0.55,0.06,0,0.015)
    # 中央甬道：条石错缝
    for k in range(11):
        yy=y0+0.55+k*0.94
        _boxb(bm,cx,yy,top+0.06,3.15,0.88,0.08,0,0.02)
        _boxb(bm,cx-1.12+0.0,yy,top+0.075,0.10,0.80,0.035,0,0.01)
        _boxb(bm,cx+1.12,yy,top+0.075,0.10,0.80,0.035,0,0.01)
    # 中央丹陛浮雕：云龙/莲瓣浅浮雕（无文字），牌坊前后各一组
    for yy in (y1-1.2,y0+1.25):
        for k in range(5):
            px=cx-0.9+k*0.45
            _boxb(bm,px,yy,top+0.10,0.34,0.70,0.07,0,0.02)
            _ball(bm,(px,yy,top+0.145),0.11,8,(1.0,0.9,0.28)); _ball(bm,(px+0.12,yy+0.12,top+0.15),0.06,7,(1.1,0.85,0.24))
    # 两侧冰裂纹大块石（等分拼版感）
    rng=random.Random(2701)
    for sx in (-1,1):
        for i in range(5):
            for j in range(9):
                px=cx+sx*(2.1+(w/2-2.75)*(i+0.5)/5); py=y0+0.75+j*(d-1.5)/9
                _boxb(bm,px+rng.uniform(-.08,.08),py+rng.uniform(-.08,.08),top+0.045,rng.uniform(.78,1.05),rng.uniform(.72,.96),0.065,rng.uniform(-.08,.08),0.02)
    # 两侧栏板望柱：北侧中间留大台阶口（x±5.0），南侧中间留牌坊前通道
    for sx in (-1,1):
        for xa,xb in ([(x0+0.15,-5.0),(-5.0,x0+0.15)] if False else [(x0+0.2,-5.0) if sx<0 else (5.0,x1-0.2)]):
            pass
    for side_x in (x0+0.2,x1-0.2):
        for k in range(11):
            py=y0+0.35+k*(d-0.70)/10
            _boxb(bm,side_x,py,top+0.52,0.22,0.22,1.04,0,0.03)
            _ball(bm,(side_x,py,top+1.10),0.10,8,(1,1,1.28))
            if k<10:
                py2=py+(d-0.70)/10/2
                _boxb(bm,side_x,py2,top+0.58,0.10,(d-0.70)/10-0.16,0.42,0,0.02)
                _boxb(bm,side_x,py2,top+0.91,0.16,(d-0.70)/10-0.05,0.09,0,0.02)
    # 南北两侧栏板/望柱，中间留口
    for yy in (y0+0.22,y1-0.22):
        gap=4.9 if yy>cy else 3.1
        for sx in (-1,1):
            xa,xb=(x0+0.25,-gap) if sx<0 else (gap,x1-0.25)
            n=max(2,int((xb-xa)/1.15))
            for k in range(n+1):
                px=xa+(xb-xa)*k/n
                _boxb(bm,px,yy,top+0.52,0.22,0.22,1.04,0,0.03); _ball(bm,(px,yy,top+1.10),0.10,8,(1,1,1.28))
                if k<n:
                    xm=px+(xb-xa)/n/2
                    _boxb(bm,xm,yy,top+0.58,(xb-xa)/n-0.16,0.10,0.42,0,0.02)
                    _boxb(bm,xm,yy,top+0.91,(xb-xa)/n-0.05,0.16,0.09,0,0.02)
    # 北端接大观楼大阶：平台口三级踏跺（大阶底端原高约 0.0）
    for k in range(3):
        _boxb(bm,cx,y1-0.22+0.30*k,top+0.24-0.11*k,9.6,0.34,0.24,0,0.03)
    # 南端下水踏步（水面下），两侧抱鼓
    for k in range(5):
        _boxb(bm,cx,y0-0.16-0.30*k,top-0.10-0.14*k,4.4,0.32,0.24,0,0.03)
    # 广场四角石灯与铜鼎（无字）
    for sx in (-1,1):
        for sy in (-1,1):
            px=cx+sx*6.55; py=cy+sy*3.75
            _boxb(bm,px,py,top+0.22,0.62,0.62,0.44,0,0.04); _cyl(bm,(px,py,top+0.44),(px,py,top+1.30),0.12,0.10,9)
            _boxb(bm,px,py,top+1.54,0.48,0.48,0.48,0,0.035); _boxb(bm,px,py,top+1.55,0.24,0.24,0.32,0,0.02)
            _cyl(bm,(px,py,top+1.80),(px,py,top+2.04),0.36,0.10,6); _ball(bm,(px,py,top+2.10),0.08,8)
    finish(bm,col,'ShengqinPlaza')

    # 广场石栏外缘系缆石与荷叶
    ring={'cx':cx,'cy':y0-0.6}
    # 南侧水面围栏外留出水口，不封闭
    print('V27C_PLAZA done',round(time.time()-T0,1),flush=True)

# ================= 2. 凸碧山庄赏月厅（替换通用陈设） =================
def build_tubi_moon(col):
    remove_pref('TB_MainIn_')
    wx,wy=HALF_TB_CENTER; z=6.82; rot=RZ('tubi')
    bm=bmesh.new(); b.table(bm,0,0.15,0,2.05,1.05,.80,.09)
    # 圆月桌 preferable round: overwrite? 用圆桌替换方桌：我们另建圆桌而不做方桌
    bm.free(); bm=bmesh.new()
    # 圆桌
    b.lathe(bm,0,0.15,0,[(0.44,0),(0.48,0.06),(0.26,0.14),(0.14,0.22),(0.16,0.72),(0.30,0.80),(0.82,0.82),(0.86,0.88),(0.82,0.90)],28)
    # 八张圆凳/椅：四把官帽椅+四绣墩
    for k in range(4):
        a=k*math.pi/2+0.72; px=math.cos(a)*1.12; py=0.15+math.sin(a)*1.12
        ang=a+math.pi/2; b.chair(bm,px,py,0,ang+math.pi,back=1.06)
    for k in range(4):
        a=k*math.pi/2+0.0; px=math.cos(a)*1.02; py=0.15+math.sin(a)*1.02
        b.stool(bm,px,py,0,.46,.40,ang=a)
    # 月饼盘、果盘、酒壶、酒杯、茶壶、茶具
    for k in range(3):
        px=-0.38+k*0.38; py=-0.05+0.10*(k%2)
        b.lathe(bm,px,py,0.90,[(0.10,0),(0.16,0.025),(0.18,0.05),(0.15,0.06)],14,False)
        for j in range(4):
            a=j*math.pi/2+0.3; _ball(bm,(px+math.cos(a)*0.075,py+math.sin(a)*0.075,0.975),0.055,10,(1,1,0.55))
    b.lathe(bm,0.12,0.28,0.90,[(0.075,0),(0.11,0.05),(0.105,0.15),(0.075,0.21),(0.05,0.24),(0.038,0.28)],14)
    _cyl(bm,(0.0,0.32,1.08),(0.09,0.38,1.16),0.024,0.02,8); _ball(bm,(0.12,0.28,1.21),0.032,8)
    for k in range(5):
        a=2*math.pi*k/5+0.2; px=0.12+math.cos(a)*0.34; py=0.28+math.sin(a)*0.30
        b.lathe(bm,px,py,0.90,[(0.026,0),(0.048,0.03),(0.042,0.075),(0.03,0.085)],10,False)
    # 宫灯四盏悬于厅中
    for sx in (-1,1):
        for sy in (-1,1): b.hanging_lantern(bm,sx*2.25,0.15+sy*2.15,3.35,.72,.52,.52)
    # 折屏六扇在北侧
    for k in range(5):
        px=-2.2+k*1.1; ang=(k-2)*(-0.10)
        _boxm(bm,(0,0,0),(1.06,0.07,2.40),Matrix.Translation((px,3.25,1.28))@Matrix.Rotation(ang,4,'Z'),0.035)
        _boxm(bm,(0,0,0),(1.14,0.08,0.11),Matrix.Translation((px,3.25,2.50))@Matrix.Rotation(ang,4,'Z'),0.025)
        _boxm(bm,(0,0,0),(1.14,0.08,0.11),Matrix.Translation((px,3.25,0.10))@Matrix.Rotation(ang,4,'Z'),0.025)
        for j in range(3):
            _ball(bm,(px-0.25+0.25*j,3.30,1.55+0.28*math.sin(j*1.7)),0.15,10,(0.85,0.28,0.95))
    # 两盆桂花与赏月酒坛
    for sx in (-1,1):
        px=sx*3.15; py=2.5
        b.vase(bm,px,py,0,.58,.22,16)
        for k in range(4):
            a=k*1.7; tx=px+0.26*math.sin(a); tz=1.22+0.12*math.cos(a)
            _cyl(bm,(px,py,0.55),(tx,py+0.06*math.cos(a),tz),0.015,0.012,7)
            b.flower_head(bm,tx,py+0.06*math.cos(a),tz,0.09,10)
    finish(bm,col,'TB_MainMoonInterior',loc=(wx,wy),rot=rot,elev=z)
    print('V27C_TB done',round(time.time()-T0,1),flush=True)

# ================= 3. 暖香坞画案/熏笼/制灯（替换通用陈设） =================
def build_nuanxiang_atelier(col):
    remove_pref('NX_In_Furnish'); remove_pref('NX_In_Rug')
    wx,wy=HALF_NX_CENTER; z=5.94; rot=RZ('nuanxiang')
    bm=bmesh.new()
    # 画案：长桌、画毡、宣纸、笔筒、砚台、颜料碟、画轴
    b.table(bm,-0.4,0.65,0,2.1,0.95,.80,.085)
    _boxb(bm,-0.4,0.65,0.815,1.75,0.72,0.03,0,0.015)
    _boxb(bm,-0.52,0.64,0.84,0.92,0.56,0.015,0.04,0.004)
    _boxb(bm,-0.50,0.64,0.852,0.86,0.50,0.010,0.02,0.003)
    b.brushpot(bm,0.28,0.82,0.82,5); b.inkstone(bm,0.05,0.38,0.82,0.04)
    for k in range(4):
        px=-1.0+k*0.2; b.lathe(bm,px,0.92,0.82,[(0.055,0),(0.075,0.03),(0.07,0.045)],12,False); _ball(bm,(px,0.92,0.885),0.032,7)
    b.scroll(bm,-0.9,0.25,0.83,0.1,.64); b.chair(bm,-0.45,1.42,0,math.pi,back=1.08)
    # 制灯工作台：竹骨、纱面、灯架半成品
    b.table(bm,1.65,-0.35,0,1.25,0.72,.72,.065,math.radians(-10))
    for k in range(4):
        _cyl(bm,(1.15,-0.65+0.12*k,0.75),(1.15,-0.65+0.12*k,1.32),0.018,0.014,7)
        _cyl(bm,(1.15,-0.65+0.12*k,1.32),(1.65,-0.45+0.09*k,1.65),0.014,0.012,7)
    _boxb(bm,1.42,-0.45,1.62,0.58,0.42,0.035,0.15,0.012)
    b.lathe(bm,1.92,-0.18,0.72,[(0.14,0),(0.16,0.03),(0.14,0.33),(0.16,0.36),(0.14,0.39)],14,False)
    for k in range(5):
        a=2*math.pi*k/5; _cyl(bm,(1.92+math.cos(a)*0.15,-0.18+math.sin(a)*0.15,0.75),(1.92+math.cos(a)*0.15,-0.18+math.sin(a)*0.15,1.08),0.012,0.012,6)
    # 针线筐：藤篮、线团、剪刀、绣绷
    px,py=2.15,0.85
    b.lathe(bm,px,py,0.02,[(0.24,0),(0.28,0.10),(0.26,0.22),(0.30,0.25),(0.31,0.27)],16,False)
    for k in range(5):
        a=2*math.pi*k/5; _ball(bm,(px+math.cos(a)*0.14,py+math.sin(a)*0.14,0.20),0.065,10)
    # 绣绷圆架
    ox,oy=px+0.05,py+0.55
    for k in range(20):
        a0=2*math.pi*k/20; a1=2*math.pi*(k+0.7)/20
        _cyl(bm,(ox+math.cos(a0)*0.28,oy+math.sin(a0)*0.28,1.02),(ox+math.cos(a1)*0.28,oy+math.sin(a1)*0.28,1.02),0.026,0.026,7)
    _cyl(bm,(ox,oy,0.02),(ox,oy,0.80),0.035,0.04,9)
    _cyl(bm,(ox,oy,0.78),(ox-0.16,oy,1.02),0.024,0.022,7)
    _boxb(bm,ox,oy,1.02,0.48,0.42,0.016,0.15,0.006)
    # 熏笼：竹/铜取暖笼
    cx2,cy2=2.15,2.1
    b.lathe(bm,cx2,cy2,0,[(0.30,0),(0.34,0.04),(0.16,0.10),(0.12,0.16)],14)
    b.lathe(bm,cx2,cy2,0.12,[(0.30,0),(0.32,0.36),(0.28,0.66),(0.33,0.70),(0.30,0.74)],18,False)
    for k in range(10):
        a=k*2*math.pi/10; _cyl(bm,(cx2+math.cos(a)*0.315,cy2+math.sin(a)*0.315,0.14),(cx2+math.cos(a)*0.315,cy2+math.sin(a)*0.315,0.84),0.018,0.016,5)
    for zz in (0.30,0.55):
        _cyl(bm,(cx2,cy2,zz),(cx2,cy2,zz+0.025),0.33,0.33,20)
    _boxb(bm,cx2,cy2,0.865,0.44,0.44,0.05,0.0,0.02)
    # 灯架两座
    for lx,ly in ((-2.15,-0.65),(2.55,-1.45)):
        b.lathe(bm,lx,ly,0,[(0.26,0),(0.28,0.04),(0.16,0.09),(0.10,0.14)],14)
        _cyl(bm,(lx,ly,0.12),(lx,ly,1.65),0.04,0.048,10)
        _boxb(bm,lx,ly,1.69,0.46,0.46,0.06,0,0.025); _boxb(bm,lx,ly,2.15,0.36,0.36,0.06,0,0.025)
        for s1 in (-1,1):
            for s2 in (-1,1): _boxb(bm,lx+s1*0.18,ly+s2*0.18,1.92,0.034,0.034,0.44,0,0.012)
        _boxb(bm,lx,ly,1.95,0.25,0.25,0.36,0,0.04); _ball(bm,(lx,ly,1.99),0.04,8,(1,1,1.5))
    finish(bm,col,'NX_MainAtelierInterior',loc=(wx,wy),rot=rot,elev=z)
    print('V27C_NX done',round(time.time()-T0,1),flush=True)

# ================= 4. 其他院/水榭室陈设 =================
def build_other_accents(col):
    # 凹晶溪馆临水联诗案（水上平台）
    deck=bpy.data.objects.get('AJ_WaterDeck')
    if deck:
        xs=[];ys=[];zs=[]
        for c in deck.bound_box:
            w=deck.matrix_world@Vector(c); xs.append(w.x);ys.append(w.y);zs.append(w.z)
        cx=(min(xs)+max(xs))/2; cy=(min(ys)+max(ys))/2+1.5; z=1.70
        bm=bmesh.new(); b.table(bm,0,0,0,1.55,0.72,.74,.07)
        b.chair(bm,-0.25,0.68,0,math.pi,back=1.02); b.chair(bm,0.35,-0.66,0,0,back=1.02)
        # 诗笺、笔砚、灯、茶具、酒壶
        _boxb(bm,-0.15,0,0.775,0.58,0.36,0.012,0.04,0.004); _boxb(bm,0.20,0.05,0.782,0.30,0.24,0.012,-0.1,0.004)
        b.brushpot(bm,0.53,0.15,0.74,3); b.inkstone(bm,-0.52,0.05,0.74,0.03)
        b.lathe(bm,0.0,0.18,0.74,[(0.07,0),(0.105,0.05),(0.10,0.13),(0.07,0.17),(0.045,0.20),(0.032,0.23)],14)
        for k in range(2):
            px=-0.46+0.32*k; b.lathe(bm,px,-0.20,0.74,[(0.035,0),(0.055,0.03),(0.048,0.075),(0.035,0.085)],11,False)
        b.candlestick(bm,0.58,-0.25,0.74,.30)
        finish(bm,col,'AJ_DeckPoetrySet',loc=(cx+0.3,cy),rot=0.15,elev=z)
    # 芦雪广：火盆、烤架、酒坛、鹿肉盘（雪水温酒）
    if True:
        wx,wy=P('luxue',-0.4,-4.9)  # 水阁平台处
        z=0.71
        bm=bmesh.new()
        # 火盆三足+炭火+铁丝烤架
        b.lathe(bm,0,0,0,[(0.42,0),(0.48,0.05),(0.40,0.24),(0.46,0.34),(0.42,0.38),(0.45,0.42)],24,False)
        for k in range(3):
            a=k*2.1; _cyl(bm,(math.cos(a)*0.34,math.sin(a)*0.34,0),(math.cos(a)*0.28,math.sin(a)*0.28,0.35),0.05,0.045,8)
        for k in range(13):
            a=k*2.4; rr=0.08+0.20*((k*7)%5)/5
            _ball(bm,(math.cos(a)*rr,math.sin(a)*rr,0.33+0.02*(k%3)),0.055,8,(1,1,0.8))
        for k in range(7): _boxb(bm,-0.34+k*0.115,0,0.50,0.018,0.78,0.022,0,0.006)
        for k in range(7): _boxb(bm,0,-0.34+k*0.115,0.505,0.78,0.018,0.022,0,0.006)
        for k in range(4):
            _ball(bm,(0.26*(k-1.5),0.10*(k%2),0.55),0.075,9,(1.4,0.65,0.48))
        # 烫酒炉、酒坛、长凳、碗盘
        b.lathe(bm,1.15,-0.10,0,[(0.26,0),(0.29,0.06),(0.25,0.40),(0.21,0.44),(0.19,0.41)],16,False)
        b.lathe(bm,1.15,-0.10,0.36,[(0.16,0),(0.20,0.05),(0.19,0.15),(0.15,0.19),(0.10,0.21)],14)
        for k in range(3):
            b.lathe(bm,1.75+0.42*(k%2),-0.52+0.42*(k//2),0,[(0.15,0),(0.21,0.10),(0.20,0.34),(0.13,0.46),(0.10,0.50),(0.12,0.53)],14)
            _cyl(bm,(1.75+0.42*(k%2)-0.10,-0.52+0.42*(k//2),0.52),(1.75+0.42*(k%2)-0.10,-0.52+0.42*(k//2),0.55),0.12,0.13,12)
        b.table(bm,0,-1.05,0,1.55,0.62,.52,.06)
        for k in range(3):
            px=-0.45+0.45*k; b.lathe(bm,px,-1.05,0.52,[(0.10,0),(0.17,0.03),(0.20,0.05),(0.16,0.06)],14,False); _ball(bm,(px,-1.05,0.60),0.08,9,(1.3,0.75,0.55))
        for px in (-1.05,1.05): b.stool(bm,px,-1.05,0,.42,.36)
        finish(bm,col,'LX_SnowBrazierSet',loc=(wx,wy),rot=RZ('luxue'),elev=z)
    # 藕香榭：蟹宴（室内-floor 1.68）两桌 + 竹椅 + 茶炉 + 酒具 + 荷灯座
    z=1.68; wx,wy=36.5,-37.0; rot=RZ('ouxiang')
    bm=bmesh.new()
    for cx2 in (-2.7,2.7):
        b.table(bm,cx2,0.3,0,1.9,0.95,.78,.075)
        for k in range(4):
            a=k*math.pi/2+0.35; px=cx2+math.cos(a)*1.05; py=0.3+math.sin(a)*1.05
            # 竹椅简化：座框、四腿、靠背横档
            b.chair(bm,px,py,0,a+math.pi/2+math.pi,back=0.98,w=.48,d=.46)
        # 蒸笼、蟹盘、姜醋碟、酒壶酒杯、茶壶
        for k in (-1,0,1):
            px=cx2+k*0.55
            b.lathe(bm,px,0.55,0.78,[(0.24,0),(0.25,0.06),(0.24,0.16),(0.25,0.18)],20)
            for j in range(3):
                a=j*2*math.pi/3; _ball(bm,(px+math.cos(a)*0.10,0.55+math.sin(a)*0.10,0.98),0.07,10,(1.25,0.95,0.62))
        for k in range(4):
            px=cx2-0.6+0.4*k; b.lathe(bm,px,0.05,0.78,[(0.035,0),(0.052,0.02),(0.045,0.03)],10,False)
        b.lathe(bm,cx2+0.72,0.12,0.78,[(0.07,0),(0.11,0.05),(0.105,0.14),(0.07,0.18),(0.045,0.21)],14)
        for k in range(3):
            px=cx2-0.45+0.3*k; py=0.10+0.1*k; b.lathe(bm,px,py,0.78,[(0.028,0),(0.05,0.03),(0.045,0.075),(0.03,0.085)],10,False)
    # 茶炉与酒具角
    b.lathe(bm,0,2.45,0,[(0.29,0),(0.33,0.05),(0.29,0.42),(0.25,0.48),(0.22,0.44)],16,False)
    b.lathe(bm,0,2.45,0.40,[(0.17,0),(0.22,0.07),(0.21,0.17),(0.16,0.22),(0.10,0.24)],16)
    _cyl(bm,(0.21,2.45,0.58),(0.34,2.45,0.66),0.035,0.028,8)
    b.vase(bm,-1.25,2.6,0,0.52,0.18,14); b.vase(bm,-1.68,2.45,0,0.44,0.15,14)
    finish(bm,col,'OX_CrabBanquet',loc=(wx,wy),rot=rot,elev=z)
    # 荷灯座：水榭外平台/水边
    ensure_wm(('WmLotus_',))
    bm=bmesh.new()
    for i,(lx,ly) in enumerate([(-4.4,-3.3),(4.2,-3.5),(-3.8,3.7),(4.0,3.5),(0,-4.45)]):
        wx,wy=P('ouxiang',lx,ly); zz=max(gz_safe(wx,wy)+0.10,0.28)
        _cyl(bm,(wx,wy,zz),(wx,wy,zz+0.10),0.24,0.30,14); _cyl(bm,(wx,wy,zz+0.10),(wx,wy,zz+0.16),0.13,0.11,12)
        for k in range(6):
            a=k*math.pi/3; _ball(bm,(wx+math.cos(a)*0.20,wy+math.sin(a)*0.20,zz+0.14),0.10,9,(1.0,0.72,0.52))
        _ball(bm,(wx,wy,zz+0.26),0.10,10,(0.95,0.95,1.25)); _cyl(bm,(wx,wy,zz+0.34),(wx,wy,zz+0.42),0.03,0.015,8)
    finish(bm,col,'OX_LotusLampBases')
    # 稻香村：石碾、鸡犬、草垛、箩筐、蓑衣斗笠、无字酒幌
    wx,wy=P('daoxiang',-5.3,-4.1); g0=gz_safe(wx,wy)
    bm=bmesh.new()
    # 石碾：圆槽、碾盘、碾磙、木架
    _cyl(bm,(0,0,0),(0,0,0.12),0.95,1.02,24); _cyl(bm,(0,0,0.12),(0,0,0.20),0.76,0.80,24); _cyl(bm,(0,0,0.20),(0,0,0.24),0.76,0.76,24)
    _cyl(bm,(0.36,0,0.38),(0.36,0,0.72),0.25,0.25,18); _cyl(bm,(-0.36,0,0.38),(-0.36,0,0.72),0.25,0.25,18)
    _cyl(bm,(-0.36,0,0.55),(0.36,0,0.55),0.055,0.055,10); _cyl(bm,(0,0,0.22),(0,0,0.90),0.045,0.045,8)
    _cyl(bm,(-0.82,-0.48,0.18),(-0.82,-0.48,1.10),0.045,0.045,8); _cyl(bm,(-0.82,-0.48,0.95),(1.3,-0.48,0.95),0.04,0.04,8)
    finish(bm,col,'DX_StoneMill',loc=(wx,wy),rot=RZ('daoxiang'),elev=g0)
    # 鸡、犬、草垛、箩筐、蓑衣斗笠、酒幌
    wx,wy=P('daoxiang',4.2,-3.5); g0=gz_safe(wx,wy); bm=bmesh.new()
    # 鸡两只（母鸡/公鸡），朝相反方向
    for ci,(cx2,cy2,face) in enumerate([(-0.6,0.2,1.4),(0.4,0.55,-0.5)]):
        ang=face; c,s=math.cos(ang),math.sin(ang)
        # 身体、胸、尾羽、头、冠、肉垂、喙、脚
        _ball(bm,(cx2,cy2,0.36),0.22,12,(1.10,1.28,0.92))
        _ball(bm,(cx2+0.20*c,cy2+0.20*s,0.50),0.13,10,(1.0,1.0,1.05))
        _ball(bm,(cx2+0.30*c,cy2+0.30*s,0.48),0.055,8,(1.3,0.55,0.60))
        _ball(bm,(cx2+0.20*c,cy2+0.20*s,0.61),0.065,8,(1.0,0.55,1.0))
        _ball(bm,(cx2+0.27*c,cy2+0.27*s,0.43),0.038,7,(0.7,0.6,1.15))
        for k in range(3):
            _ball(bm,(cx2-0.27*c-0.03*k,cy2-0.27*s,0.48+0.07*k),0.085-0.015*k,8,(0.65,0.55,1.75))
        for sx in (-1,1):
            _cyl(bm,(cx2+0.03*c+sx*0.07*s,cy2+0.03*s-sx*0.07*c,0),(cx2+0.03*c+sx*0.07*s,cy2+0.03*s-sx*0.07*c,0.24),0.022,0.022,7)
        _ball(bm,(cx2+0.38*c,cy2+0.38*s,0.46),0.028,7,(1.2,0.5,0.5))
    # 犬一只蹲坐
    dx,dy=1.15,0.15; ang=-0.8; c,s=math.cos(ang),math.sin(ang)
    _ball(bm,(dx,dy,0.34),0.22,12,(0.95,1.10,1.20)); _ball(bm,(dx+0.12*c,dy+0.12*s,0.64),0.16,12,(0.92,0.95,1.0))
    _ball(bm,(dx+0.24*c,dy+0.24*s,0.60),0.09,10,(1.2,0.85,0.78)); _ball(bm,(dx+0.31*c,dy+0.31*s,0.60),0.04,8)
    _ball(bm,(dx+0.24*c,dy+0.24*s,0.68),0.035,7,(1.1,1.0,0.85))
    for s2 in (-1,1):
        _ball(bm,(dx+0.07*c-s2*0.14*s,dy+0.07*s+s2*0.14*c,0.77),0.07,9,(0.35,0.65,1.25))
        _cyl(bm,(dx+0.06*c-s2*0.10*s,dy+0.06*s+s2*0.10*c,0),(dx+0.06*c-s2*0.10*s,dy+0.06*s+s2*0.10*c,0.28),0.05,0.06,8)
    for k in range(3):
        _ball(bm,(dx-0.20*c-0.04*k*c,dy-0.20*s-0.04*k*s,0.18+0.07*k),0.07,9,(0.55,0.55,1.5))
    finish(bm,col,'DX_ChickenDog',loc=(wx,wy),rot=0,elev=g0)
    # 草垛、箩筐、蓑衣斗笠
    wx,wy=P('daoxiang',-4.0,4.2); g0=gz_safe(wx,wy); bm=bmesh.new()
    for i,(px,py,rr,hh) in enumerate([(0,0,.72,1.38),(1.35,.35,.56,1.05),(-0.9,.85,.5,.95)]):
        b.lathe(bm,px,py,0,[(rr*0.96,0),(rr*1.05,hh*0.25),(rr*0.98,hh*0.62),(rr*0.72,hh*0.88),(rr*0.12,hh*1.02)],18)
        for k in range(12):
            a=k*2*math.pi/12; _cyl(bm,(px+math.cos(a)*rr*0.92,py+math.sin(a)*rr*0.92,0.02),(px+math.cos(a)*rr*0.56,py+math.sin(a)*rr*0.56,hh*0.86),0.018,0.012,5)
    finish(bm,col,'DX_Haystacks',loc=(wx,wy),rot=0,elev=g0)
    wx,wy=P('daoxiang',3.8,3.0); g0=gz_safe(wx,wy); bm=bmesh.new()
    # 箩筐三只叠放
    for i,(px,py,zz,rr) in enumerate([(0,0,0,.34),(.55,.2,0,.28),(-.1,.42,0,.25),(.12,.08,.46,.28)]):
        b.lathe(bm,px,py,zz,[(rr*0.72,0),(rr,0.05),(rr*0.88,0.36),(rr*1.04,0.42),(rr*1.08,0.46)],16,False)
        for k in range(4): _cyl(bm,(px,py,zz+0.08+k*0.09),(px,py,zz+0.085+k*0.09),rr*(0.85+0.04*k),rr*(0.88+0.04*k),16)
    # 蓑衣（挂在木架）与斗笠
    _cyl(bm,(-0.95,0.25,0),(-0.95,0.25,1.75),0.05,0.045,9); _cyl(bm,(-1.35,0.25,1.62),(-0.55,0.25,1.62),0.035,0.035,8)
    _boxb(bm,-0.95,0.20,1.22,0.75,0.10,0.92,0.0,0.04)
    for k in range(16):
        py=-0.36+0.07*k; _boxb(bm,-0.95,0.13,1.14-0.10*abs(k-8)/8,0.06,0.06,0.96-0.14*abs(k-8)/8,0.12*(k-8)/8,0.02)
    for i,(px,py) in enumerate([(-1.55,.1),(-1.35,.52)]):
        b.lathe(bm,px,py,1.22 if i==0 else 0.02,[(0.42,0),(0.36,0.05),(0.24,0.12),(0.08,0.21),(0.02,0.24)],20)
        for k in range(18):
            a=k*math.pi/9; _cyl(bm,(px+math.cos(a)*0.40,py+math.sin(a)*0.40,(1.22 if i==0 else 0.02)+0.01),(px,py,(1.22 if i==0 else 0.02)+0.22),0.018,0.012,5)
    finish(bm,col,'DX_BasketsRainGear',loc=(wx,wy),rot=0,elev=g0)
    # 无字酒幌：木杆、横挑、幌布（纯色，无文字）
    wx,wy=P('daoxiang',1.2,-5.1); g0=gz_safe(wx,wy); bm=bmesh.new()
    _cyl(bm,(0,0,0),(0,0,2.85),0.065,0.05,10); _cyl(bm,(0,0,2.72),(0.95,0,2.72),0.04,0.045,9)
    _cyl(bm,(0.93,0,2.68),(0.93,0,2.35),0.014,0.014,6)
    _boxb(bm,0.93,0,1.92,0.52,0.035,0.96,0,0.02)
    _boxb(bm,0.93,0,1.44,0.58,0.05,0.065,0,0.018)
    for k in range(4): _ball(bm,(0.72+k*0.14,0,1.82+0.10*math.sin(k*1.7)),0.045,7,(0.32,0.45,0.9))
    finish(bm,col,'DX_WineBannerBlank',loc=(wx,wy),rot=RZ('daoxiang'),elev=g0)
    print('V27C_ACCENTS done',round(time.time()-T0,1),flush=True)

# ================= 5. 铺装补齐 =================
def build_paving(col):
    d.build_icecrack_patch(col,'JYv27_CourtyardPaving','jiayin',0.0,-2.05,3.60,1.85,20,seed=271)
    d.build_icecrack_patch(col,'JYv27_FrontPaving','jiayin',0.0,-5.45,2.75,1.35,15,seed=272)
    d.build_pebble_medallion(col,'JYv27_PebbleMedallion','jiayin',0.0,-4.35,0.72,seed=273)
    d.build_weave_brick_patch(col,'JYv27_BrickWeaveDoor','jiayin',0.0,-4.75,2.15,1.05,seed=274)
    print('V27C_PAVING done',round(time.time()-T0,1),flush=True)

# ================= 6. 植物加密与品种 =================
def build_plants(col):
    # 障碍盒：主要建筑、院墙、新增节点的外包盒；避免树冠穿建筑主体；空隙用林缘小乔木/花树/灌木
    obs=[]
    for cn in list(bpy.data.collections):
        if cn.name.startswith(('GB_','Arch_','Entry_','JY_','Meta_NodesV27','Meta_ServiceAlleyV27','Meta_SiteLifeV27','Meta_OutdoorV27')):
            try:
                xs=[];ys=[];zs=[]
                for o in cn.all_objects:
                    if o.type=='MESH':
                        for bbv in o.bound_box:
                            w=o.matrix_world@Vector(bbv); xs.append(w.x);ys.append(w.y);zs.append(w.z)
                if xs: obs.append((min(xs),max(xs),min(ys),max(ys),min(zs),max(zs)))
            except Exception: pass
    # 已占院区矩形
    rects=[]
    HALF_MAN={'xiaoxiang':(7.5,5.5),'yihong':(7.6,5.4),'hengwu':(7.4,5.2),'daoxiang':(8.6,6.4),'qinfang':(11.0,8.5),'ouxiang':(9.5,8.0),'qiushuang':(7.6,6.4),'ziling':(6.1,4.2),'longcui':(9.0,6.3),'tubi':(7.5,6.0),'aojing':(7.2,4.8),'luxue':(6.4,4.8),'nuanxiang':(6.3,5.0),'jiayin':(4.45,3.65)}
    for st,dct in SITES.items():
        hx,hy=HALF_MAN.get(st,(5.5,4.5))
        rects.append((dct['cx'],dct['cy'],hx+1.4,hy+1.4))
    def ok(x,y,r=0.9):
        g=gz_safe(x,y)
        if g is None or g<-0.02: return False
        if not (-67<x<67 and -46<y<51): return False
        for cx,cy,hx,hy in rects:
            if abs(x-cx)<hx+r and abs(y-cy)<hy+r: return False
        for x0,x1,y0,y1,z0,z1 in obs:
            if x0-r<x<x1+r and y0-r<y<y1+r and z0<g+2.6 and z1>g+0.2: return False
        return True
    rng=random.Random(2799)
    # 林缘与空地点位：以若干景观焦点周围环带撒点；花树配花云
    zones=[(-44,-26,20,13,16),(-60,4,10,12,6),(-30,-12,14,10,8),(30,-12,14,10,8),(46,10,16,10,8),(0,-42,32,5,10),(-30,25,8,8,5),(20,30,10,8,5)]
    placed=[]; idx=0; blossoms=[]
    species=['Pine','Cypress','Locust','Elm','Wutong','Maple','Ginkgo','Pear','Persimmon','Apricot','Peach','Crabapple']
    for zx,zy,zrx,zry,cnt in zones:
        for _ in range(cnt*14):
            if sum(1 for p in placed if (p[0]-zx)**2+(p[1]-zy)**2<zrx*zrx and False): pass
            x=zx+rng.uniform(-zrx,zrx); y=zy+rng.uniform(-zry,zry)
            if not ok(x,y,1.1): continue
            if any((x-px)**2+(y-py)**2<4.6**2 for px,py in placed): continue
            if gz_safe(x,y)<0.08: continue
            placed.append((x,y))
            si=(idx*5+3)%len(g1.TREE_TEMPL); spn=species[(idx*7+2)%len(species)]
            sc=rng.uniform(.15,.24)*(0.9 if spn in ('Maple','Ginkgo','Crabapple') else 1.0)
            ob=g1.copy_asset(g1.TREE_TEMPL[si],col,f'V27_Tree_{spn}_{idx:02d}',x,y,sc,rng.uniform(0,6.28),0.0)
            if spn in ('Peach','Apricot','Crabapple','Pear') or idx%6==0:
                blossoms.append((x,y,spn))
            idx+=1
            if len(placed)>=(cnt*0+sum(c for *_,c in zones)): break
    # 滨水垂柳：空缺岸线补植，避开已有
    willow_pts=[(-34,-28.5),(-29,-30),(-18,-31),(2,-42.5),(14,-38),(24,-34),(48,-33),(52,-29),(-48,-33),(-56,-30)]
    wi=0
    for wx,wy in willow_pts:
        if not ok(wx,wy,1.0): continue
        if any((wx-px)**2+(wy-py)**2<4.0**2 for px,py in placed): continue
        sp.build_willow(col,f'V27_Willow_{wi}',wx,wy,h=7.2+0.3*(wi%3),seed=2800+wi); placed.append((wx,wy)); wi+=1
    # 花云：与花树冠配合，不新增树干；每株 70 枚花瓣
    for bi,(x,y,spn) in enumerate(blossoms[:12]):
        try:
            g=gz_safe(x,y); d.add_blossom_cloud(col,f'V27_Blossom_{spn}_{bi}',x,y,g+2.4,g+5.4,2.3,2.2,2900+bi,70,0.07)
        except Exception as ex: print('BLOSSOM_SKIP',bi,ex,flush=True)
    print('V27C_PLANTS trees',idx,'willows',wi,'blossoms',len(blossoms),'obstacles',len(obs),'rects',len(rects),'t',round(time.time()-T0,1),flush=True)

def main():
    global HALF_TB_CENTER,HALF_NX_CENTER
    HALF_TB_CENTER=coll_center('GB_TB_Zhuang')[:2]; HALF_NX_CENTER=coll_center('GB_NX_WarmXuan')[:2]
    col=clean_col('Meta_OutdoorV27')
    build_shengqin_plaza(col)
    build_tubi_moon(col)
    build_nuanxiang_atelier(col)
    build_other_accents(col)
    build_paving(col)
    build_plants(col)
    clay=bpy.data.materials.get('ClayGrey')
    for o in bpy.context.scene.objects:
        if o.type=='MESH':
            if len(o.material_slots)==0: o.data.materials.append(clay)
            for slot in o.material_slots:
                if slot.material!=clay: slot.material=clay
    bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/daguanyuan_full_white.blend')
    print('V27C_SAVED t=%.1f'%(time.time()-T0),flush=True)

if __name__=='__main__': main()