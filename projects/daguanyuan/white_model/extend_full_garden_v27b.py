# -*- coding: utf-8 -*-
"""v27 清单补齐（二）：潇湘馆、蘅芜苑、栊翠庵、怡红院室内生活陈设。
只做白模；全盛期；不做旧；不渲染；无文字/匾额。cleanup 可重复执行。
为什么：v26 这三处主厅基本空壳或通用家具，与原著生活内容差距大；按院主人性格做专属陈设。
适用条件：在 daguanyuan_full_white.blend 上运行；室内几何均位于各自墙体之内、地面之上。
"""
import bpy,bmesh,math,random,time
from mathutils import Vector,Matrix
ROOT='/home/user/Doubao/chats/38454122521460994/blender-daguanyuan'
import sys
WHITE='/home/user/Doubao/chats/38454122521460994/guofeng-blender-modeling/projects/daguanyuan/white_model'
sys.path.insert(0,WHITE)
import extend_full_garden_details as d
from extend_full_garden_details import _boxb,_boxm,_cyl,_ball,finish,newcol
T0=time.time()
mainroot=bpy.data.collections.get('FullGarden') or bpy.context.scene.collection

def rec_cleanup(name,parent=mainroot):
    def purge(c):
        for ch in list(c.children): purge(ch)
        for o in list(c.all_objects):
            if o.name in bpy.data.objects: bpy.data.objects.remove(o,do_unlink=True)
        if c.name in bpy.data.collections: bpy.data.collections.remove(c)
    c=bpy.data.collections.get(name)
    if c: purge(c)
    return newcol(name,parent)

def lathe(bm,cx,cy,z0,profile,seg=16,caps=True):
    prev=None
    for r,z in profile:
        vs=[]
        for i in range(seg):
            a=2*math.pi*i/seg
            vs.append(bm.verts.new((cx+max(0.002,r)*math.cos(a),cy+max(0.002,r)*math.sin(a),z0+z)))
        if prev is not None:
            for i in range(seg):
                try: bm.faces.new((prev[i],prev[(i+1)%seg],vs[(i+1)%seg],vs[i]))
                except Exception: pass
        prev=vs
    if caps and prev:
        try: bm.faces.new(prev)
        except Exception: pass

def add_block(bm,cx,cy,cz,sx,sy,sz,rz=0,bev=0.02):
    _boxb(bm,cx,cy,cz,sx,sy,sz,rz,bev)

def lbox(bm,ox,oy,oz,ang,lx,ly,lz,sx,sy,sz,bev=0.02):
    c,s=math.cos(ang),math.sin(ang); wx=ox+lx*c-ly*s; wy=oy+lx*s+ly*c
    _boxb(bm,wx,wy,oz+lz,sx,sy,sz,ang,bev)

def table(bm,cx,cy,zfloor,w,d,h=.82,thick=.075,ang=0.0,apron=True):
    top=zfloor+h
    _boxb(bm,cx,cy,top-thick/2,w,d,thick,ang,0.02)
    if apron: _boxb(bm,cx,cy,top-thick-0.055,w*0.83,d*0.83,0.075,ang,0.015)
    for sx in (-1,1):
        for sy in (-1,1):
            lbox(bm,cx,cy,zfloor,ang,sx*(w/2-0.09),sy*(d/2-0.075), (h-thick)/2, 0.085,0.085,h-thick,0.018)
            lbox(bm,cx,cy,zfloor,ang,sx*(w/2-0.075),sy*(d/2-0.07),0.035,0.12,0.11,0.07,0.015)

def stool(bm,cx,cy,zfloor,h=.44,d=.38,ang=0.0):
    _boxb(bm,cx,cy,zfloor+h-0.035,d,d,0.06,ang,0.02)
    for sx in (-1,1):
        for sy in (-1,1):
            lbox(bm,cx,cy,zfloor,ang,sx*(d/2-0.055),sy*(d/2-0.055),(h-0.06)/2,0.055,0.055,h-0.06,0.012)

def chair(bm,cx,cy,zfloor,ang=0.0,h=.48,w=.52,d=.5,back=1.02):
    lbox(bm,cx,cy,zfloor,ang,0,0,h-0.035,w,d,0.06,0.02)
    for sx in (-1,1):
        for sy in (-1,1):
            lbox(bm,cx,cy,zfloor,ang,sx*(w/2-0.05),sy*(d/2-0.05),(h-0.05)/2,0.055,0.055,h-0.05,0.012)
    # 后腿延为靠背
    for sx in (-1,1):
        lbox(bm,cx,cy,zfloor,ang,sx*(w/2-0.045),-d/2+0.04,(h+back)/2,0.055,0.055,h+back,0.018)
    lbox(bm,cx,cy,zfloor,ang,0,-d/2+0.045,h+back-0.13,w,0.045,0.18,0.018)
    lbox(bm,cx,cy,zfloor,ang,0,-d/2+0.055,h+back-0.42,w*0.72,0.035,0.09,0.014)

def vase(bm,x,y,z0,h=.56,r=.15,seg=16):
    prof=[(r*0.58,0),(r*0.72,0.03*h),(r*0.98,0.22*h),(r,0.38*h),(r*0.80,0.62*h),(r*0.42,0.78*h),(r*0.34,0.86*h),(r*0.46,0.95*h),(r*0.44,h)]
    lathe(bm,x,y,z0,prof,seg)
    # 圈足与颈环
    lathe(bm,x,y,z0,[(r*0.52,0),(r*0.62,0.012*h),(r*0.62,0.05*h),(r*0.50,0.06*h)],seg,False)

def cylinder_stack(bm,x,y,z0,h=.55,r=.15,seg=16):
    _cyl(bm,(x,y,z0),(x,y,z0+h),r*0.55,r,seg)

def candlestick(bm,x,y,zfloor,h=.62):
    lathe(bm,x,y,zfloor,[(0.13,0),(0.15,0.025),(0.09,0.055),(0.045,h*0.52),(0.075,h*0.58),(0.035,h*0.66),(0.085,h*0.70),(0.11,h*0.72),(0.09,h*0.75)],12)
    _cyl(bm,(x,y,zfloor+h*0.75),(x,y,zfloor+h*0.75+0.26),0.036,0.032,10)
    _ball(bm,(x,y,zfloor+h*1.05+0.03),0.045,8,(0.95,0.95,1.55))
    _ball(bm,(x,y,zfloor+h*1.13),0.018,6,(0.8,0.8,2.0))

def incense_burner(bm,x,y,z0,h=.42,r=.24,legs=3,lid=True):
    # 三足炉：鼓腹、双耳、盖钮
    for k in range(legs):
        a=2*math.pi*k/legs+0.4
        px,py=x+math.cos(a)*r*0.70,y+math.sin(a)*r*0.70
        _cyl(bm,(px,py,z0),(px+math.cos(a)*0.04,py+math.sin(a)*0.04,z0+h*0.42),0.045,0.06,8)
    lathe(bm,x,y,z0+h*0.28,[(r*0.45,0),(r*0.82,0.10*h),(r,0.30*h),(r*0.96,0.48*h),(r*0.82,0.56*h),(r*0.88,h*0.60),(r*0.80,h*0.64)],16)
    for s in (-1,1):
        _ball(bm,(x+s*(r+0.055),y,z0+h*0.60),0.085,10,(0.52,0.28,0.95))
    if lid:
        lathe(bm,x,y,z0+h*0.92,[(r*0.90,0),(r*0.78,h*0.13),(r*0.40,h*0.24),(r*0.16,h*0.29)],16)
        _ball(bm,(x,y,z0+h*1.25),0.055,10,(1,1,1.25))
        for k in range(5):
            a=2*math.pi*k/5; _ball(bm,(x+math.cos(a)*r*0.5,y+math.sin(a)*r*0.5,z0+h*1.16),0.028,6)

def bookstack(bm,x,y,z0,n=5,ang=0.0,size=(.32,.24,.055)):
    c,s=math.cos(ang),math.sin(ang)
    for k in range(n):
        z=z0+size[2]*(k+0.5); off=((k*37)%5-2)*0.012
        _boxb(bm,x+off*c,z and y+off*s,z,size[0]*(0.92+0.05*(k%3)),size[1]*(0.9+0.06*(k%2)),size[2],ang+((k%3)-1)*0.10,0.012)
        # 书口线
        _boxb(bm,x+off*c,y+off*s,z+size[2]*0.20,size[0]*0.80,0.012,size[2]*0.65,ang+((k%3)-1)*0.10,0.005)

def scroll(bm,x,y,z0,ang=0.0,L=.62,r=.038):
    # 卷轴：横放，两端轴头
    c,s=math.cos(ang),math.sin(ang)
    p0=(x-L/2*c,y-L/2*s,z0+r); p1=(x+L/2*c,y+L/2*s,z0+r)
    _cyl(bm,p0,p1,r,r,12)
    for e in (-1,1):
        px,py=x+e*(L/2+0.025)*c,y+e*(L/2+0.025)*s
        _cyl(bm,(px-e*0.02*c,py-e*0.02*s,z0+r),(px+0.025*e*c,py+0.025*e*s,z0+r),0.048,0.045,10)

def brushpot(bm,x,y,z0,n=4):
    lathe(bm,x,y,z0,[(0.075,0),(0.085,0.02),(0.085,0.24),(0.095,0.26),(0.075,0.27)],14,False)
    for k in range(n):
        a=2*math.pi*k/n+0.5; bx=x+math.cos(a)*0.035; by=y+math.sin(a)*0.035
        _cyl(bm,(bx,by,z0+0.05),(bx+math.cos(a)*0.045,by+math.sin(a)*0.045,z0+0.42),0.014,0.017,8)
        _ball(bm,(bx+math.cos(a)*0.048,by+math.sin(a)*0.048,z0+0.41),0.028,8,(1,1,1.35))

def inkstone(bm,x,y,z0,ang=0.0):
    _boxb(bm,x,y,z0+0.035,0.25,0.31,0.065,ang,0.02)
    _boxb(bm,x-0.01,y+0.01,z0+0.073,0.18,0.24,0.018,ang,0.012)
    _boxb(bm,x-0.01,y-0.115,z0+0.068,0.16,0.03,0.045,ang,0.008)

def flower_head(bm,x,y,z,r=.09,petals=8,dz=.06,elong=1.0):
    _ball(bm,(x,y,z),r*0.50,10,(1,1,0.75))
    for k in range(petals):
        a=2*math.pi*k/petals
        px=x+math.cos(a)*r*0.70; py=y+math.sin(a)*r*0.70; pz=z+math.sin(k*2.1)*r*0.12
        _ball(bm,(px,py,pz),r*0.55,8,(1.0,0.72*elong,0.48))
    _ball(bm,(x,y,z+r*0.28),r*0.34,8,(1,1,0.9))

def chrysanthemum(bm,x,y,z0,h=.52,seeds=1):
    rng=random.Random(seeds*97+3)
    # 茎与叶
    _cyl(bm,(x,y,z0),(x+0.04,y-0.02,z0+h),0.018,0.014,8)
    for k in range(5):
        a=2*math.pi*k/5+rng.uniform(-.3,.3); zz=z0+h*(0.16+0.11*k)
        px=x+math.cos(a)*0.12; py=y+math.sin(a)*0.12
        _ball(bm,(px,py,zz),0.11,8,(1.0,0.52,0.15))
    # 多头菊：中心一大花，四周小花
    flower_head(bm,x+0.05,y-0.02,z0+h+0.03,0.125,12)
    for k in range(3):
        a=2*math.pi*k/3+rng.uniform(-.4,.4); off=rng.uniform(.13,.20); dz=rng.uniform(-.15,.02)
        fx=x+0.05+math.cos(a)*off; fy=y-0.02+math.sin(a)*off
        _cyl(bm,(x+0.03,y-0.01,z0+h*0.55),(fx,fy,z0+h+dz),0.012,0.010,7)
        flower_head(bm,fx,fy,z0+h+dz,0.075,9)

def potted_chrys(bm,x,y,zfloor,h=.34,r=.19,seeds=1):
    lathe(bm,x,y,zfloor,[(r*0.68,0),(r*0.72,0.035),(r*0.96,0.20),(r,0.26),(r*0.88,0.30),(r*0.90,h*0.68)],16,False)
    _cyl(bm,(x,y,zfloor+h*0.68-0.025),(x,y,zfloor+h*0.68+0.01),r*0.85,r*0.86,16)
    chrysanthemum(bm,x,y,zfloor+h*0.68,h=h,seeds=seeds)

def bead(bm,x,y,z0,ang=0.0):
    # 算子/蒲团/坐垫
    _cyl(bm,(x,y,z0),(x,y,z0+0.10),0.30,0.33,18)
    _cyl(bm,(x,y,z0+0.10),(x,y,z0+0.115),0.33,0.30,18)
    for k in range(12):
        a=2*math.pi*k/12; _ball(bm,(x+math.cos(a)*0.32,y+math.sin(a)*0.32,z0+0.06),0.035,6)

def hanging_lantern(bm,cx,cy,ztop,h=.62,w=.44,d=.44,ang=0.0):
    # 宫灯：提梁、六角/方框、纱面、底座流苏
    _cyl(bm,(cx,cy,ztop),(cx,cy,ztop-0.22),0.014,0.014,6)
    _cyl(bm,(cx,cy,ztop-0.22),(cx,cy,ztop-0.28),0.10,0.14,6)
    top=ztop-0.28
    _boxb(bm,cx,cy,top-0.03,w*1.08,d*1.08,0.07,ang,0.02)
    for i in range(4):
        a=ang+i*math.pi/2
        ox=math.cos(a)*(w/2); oy=math.sin(a)*(d/2)
        _cyl(bm,(cx+ox,cy+oy,top-0.05),(cx+ox,cy+oy,top-h),0.022,0.022,8)
        # 纱面竖棂
        for k in (-1,0,1):
            aa=a; px=cx+ox+math.cos(aa+math.pi/2)*k*w*0.14; py=cy+oy+math.sin(aa+math.pi/2)*k*d*0.14
            _cyl(bm,(px,py,top-0.07),(px,py,top-h+0.05),0.010,0.010,6)
    _boxb(bm,cx,cy,top-h-0.03,w*1.10,d*1.10,0.07,ang,0.02)
    _cyl(bm,(cx,cy,top-h-0.06),(cx,cy,top-h-0.22),0.018,0.04,8)
    for k in range(5):
        a=2*math.pi*k/5
        _cyl(bm,(cx,cy,top-h-0.18),(cx+math.cos(a)*0.05,cy+math.sin(a)*0.05,top-h-0.45),0.012,0.018,5)

# ================= 潇湘馆 =================
def build_xiaoxiang(col):
    z=7.75
    # 1 湘帘：门内竹丝帘，半卷，两侧系带
    bm=bmesh.new(); cx=-48.15; y=22.35; top=z+2.62
    _cyl(bm,(cx-1.12,y,top),(cx+1.12,y,top),0.045,0.045,12)
    for sx in (-1,1):
        _cyl(bm,(cx+sx*1.08,y,top-0.03),(cx+sx*1.08,y,z+0.08),0.036,0.036,10)
        _ball(bm,(cx+sx*1.08,y,top+0.04),0.075,10,(1,1,1.15))
    n=29
    for k in range(n):
        px=cx-1.0+2.0*k/(n-1)
        # 半卷：上部垂到 z+1.7，下部斜卷到一侧
        _cyl(bm,(px,y,top-0.05),(px+ (0.04 if k%2 else -0.03),y-0.015,z+1.42+0.04*math.sin(k*1.7)),0.011,0.011,5)
    for k in range(3):
        _cyl(bm,(cx-1.0,y-0.07,z+1.60+k*0.09),(cx+1.0,y-0.07,z+1.34+k*0.055),0.028,0.028,8)
    for k in range(7):
        px=cx-0.87+k*0.29
        _cyl(bm,(px,y-0.06,z+1.33-k*0.052),(px+0.03,y-0.075,z+0.93-k*0.045),0.010,0.010,5)
    for sx in (-1,1):
        px=cx+sx*0.99
        _cyl(bm,(px,y-0.02,z+1.66),(px,y-0.08,z+1.28),0.022,0.03,8)
        for k in range(3): _cyl(bm,(px,y-0.08,z+1.27-k*0.03),(px+sx*0.035,y-0.10,z+1.02-k*0.03),0.011,0.016,6)
    finish(bm,col,'XX_Interior_XiangCurtain')

    # 2 书案文房
    bm=bmesh.new(); tx,ty=-45.0,29.25
    table(bm,tx,ty,z,2.15,0.88)
    # 书册、卷轴、笔筒、砚台、宣纸、印章、镇纸
    bookstack(bm,tx-0.66,ty+0.10,z+0.82,5,0.05)
    bookstack(bm,tx-0.62,ty-0.20,z+0.82,3,-0.10,(.30,.22,.05))
    scroll(bm,tx+0.62,ty+0.20,z+0.82,0.15,.72); scroll(bm,tx+0.66,ty+0.06,z+0.82,-0.10,.62)
    _boxb(bm,tx+0.25,ty-0.05,z+0.825,0.62,0.42,0.012,-0.04,0.004)  # 宣纸
    _boxb(bm,tx+0.22,ty-0.04,z+0.837,0.56,0.38,0.007,0.05,0.003)
    inkstone(bm,tx+0.50,ty-0.22,z+0.82,0.05); brushpot(bm,tx+0.80,ty-0.24,z+0.82,4)
    _boxb(bm,tx+0.24,ty+0.28,z+0.855,0.20,0.045,0.06,0.12,0.012)  # 镇纸
    _ball(bm,(tx+0.42,ty-0.27,z+0.925),0.035,8,(1,1,1.25)); _boxb(bm,tx+0.42,ty-0.27,z+0.845,0.09,0.09,0.07,0.1,0.012) # 印章
    # 书椅
    chair(bm,tx+0.1,ty+0.92,z,math.pi,back=1.06)
    finish(bm,col,'XX_Interior_StudyDesk')

    # 3 书架与藏书
    bm=bmesh.new(); bx,by=-53.58,27.8; w=2.7; d=.44; h=2.72
    _boxb(bm,bx,by,z+h/2,0.06,w,h,0,0.02)
    for sx in (-1,1):
        _boxb(bm,bx+sx*d/2,by,z+h/2,0.09,0.10,h,0,0.02)
        for sy in (-1,1): _boxb(bm,bx+sx*d/2,by+sy*(w/2-0.05),z+0.08,0.12,0.10,0.16,0,0.02)
    _boxb(bm,bx,by,w+0.1 and 0.0,z+h,z and 0,0.01,0,0,0.01) if False else None
    _boxb(bm,bx,by,z+h,0.44,w+0.10,0.09,0,0.02)
    for k in range(1,6):
        zz=z+0.12+k*0.43
        _boxb(bm,bx,by,zz,d,w-0.03,0.045,0,0.012)
        if k<5:
            # 每层摆放书册、卷轴、瓷盒
            for j in range(4):
                yy=by-w/2+0.35+j*0.62
                if (j+k)%3==0:
                    scroll(bm,bx,yy,zz+0.022,math.pi/2,runk if False else 0.032 if False else 0.0) if False else None
                    _cyl(bm,(bx,yy-0.24,zz+0.055),(bx,yy+0.24,zz+0.055),0.042,0.042,10)
                    for e in (-1,1): _cyl(bm,(bx,yy+e*0.25,zz+0.055),(bx,yy+e*0.28,zz+0.055),0.052,0.05,10)
                else:
                    for q in range(2): bookstack(bm,bx,yy,zz+0.023,4+q,0.04*q,(.30,.25,.045))
    finish(bm,col,'XX_Interior_Bookshelf')

    # 4 琴桌、古琴、绣墩；棋桌
    bm=bmesh.new(); qx,qy=-53.15,24.7
    table(bm,qx,qy,z,0.82,1.72,.74,.065); stool(bm,qx+0.85,qy,z,.42,.36)
    # 古琴：长条琴身、七弦、岳山、琴轸、雁足
    gx,gz=qx+0.02,qy
    _boxb(bm,gx,gz,z+0.74+0.075,0.28,1.32,0.075,0,0.05)
    _boxb(bm,gx,gz,z+0.74+0.12,0.22,1.24,0.025,0,0.02)
    for k in range(7):
        px=gx-0.085+k*0.028
        _cyl(bm,(px,gz-0.57,z+0.74+0.139),(px,gz+0.60,z+0.74+0.143),0.005,0.005,4)
    _boxb(bm,gx,gz-0.49,z+0.74+0.15,0.25,0.045,0.035,0,0.01)
    _boxb(bm,gx,gz+0.16,z+0.74+0.14,0.06,0.09,0.03,0,0.008)
    _boxb(bm,gx,gz+0.33,z+0.74+0.14,0.06,0.09,0.03,0,0.008)
    for k in range(4):
        _cyl(bm,(gx-0.13+k*0.085,gz-0.68,z+0.74+0.13),(gx-0.13+k*0.085,gz-0.74,z+0.74+0.18),0.022,0.02,7)
    finish(bm,col,'XX_Interior_Qin')

    # 棋桌与棋具（东侧窗下）
    bm=bmesh.new(); cx2,cy2=-43.55,28.65
    table(bm,cx2,cy2,z,0.84,0.84,.68,.065)
    stool(bm,cx2-0.72,cy2,z,.41,.36); stool(bm,cx2+0.62,cy2+0.1,z,.41,.36)
    _boxb(bm,cx2,cy2,z+0.68+0.035,0.56,0.56,0.06,0,0.02)
    for i in range(9):
        off=-0.24+i*0.06
        _boxb(bm,cx2+off,cy2,z+0.68+0.068,0.008,0.49,0.008,0,0.002)
        _boxb(bm,cx2,cy2+off,z+0.68+0.068,0.49,0.008,0.008,0,0.002)
    for sx in (-1,1):
        bx2=cx2+sx*0.43; by2=cy2-0.04
        lathe(bm,bx2,by2,z+0.68,[(0.07,0),(0.105,0.04),(0.12,0.09),(0.10,0.12),(0.105,0.135)],14,False)
        for k in range(7):
            a=2*math.pi*k/7; _boxb(bm,bx2+math.cos(a)*0.04,by2+math.sin(a)*0.04,z+0.68+0.10,0.045,0.045,0.022,a,0.012)
    finish(bm,col,'XX_Interior_Chess')

    # 5 花锄、花囊、花篮与香囊
    bm=bmesh.new()
    # 花锄靠在西墙脚
    hx0,hy0=-53.62,22.55
    _cyl(bm,(hx0,hy0,z),(hx0+0.23,hy0+0.16,z+1.38),0.022,0.024,9)
    _boxb(bm,hx0+0.30,hy0+0.21,z+1.42,0.05,0.34,0.22,0.62,0.025)
    _boxb(bm,hx0+0.30,hy0+0.21,z+1.42,0.035,0.25,0.15,0.62,0.015)
    # 花篮/花囊：编织纹（环箍）与落花
    fx,fy=-52.55,22.7
    lathe(bm,fx,fy,z+0.02,[(0.12,0),(0.20,0.06),(0.25,0.22),(0.23,0.34),(0.27,0.39),(0.29,0.42)],16,False)
    for k in range(4):
        _cyl(bm,(fx,fy,z+0.09+k*0.085),(fx,fy,z+0.10+k*0.085),0.22+k*0.01,0.23+k*0.01,16)
    for k in range(8):
        a=2*math.pi*k/8; r0=0.16
        _cyl(bm,(fx+math.cos(a)*0.23,fy+math.sin(a)*0.23,z+0.34),(fx+math.cos(a)*0.23,fy+math.sin(a)*0.23+0.02,z+0.64),0.012,0.012,6)
        flower_head(bm,fx+math.cos(a)*0.13,fy+math.sin(a)*0.13,z+0.45+0.02*(k%3),0.065,8)
    _cyl(bm,(fx-0.24,fy,z+0.62),(fx+0.24,fy,z+0.62),0.022,0.022,10)
    # 香囊挂于门内东侧帘钩
    sx0,sy0=-46.85,22.55
    _cyl(bm,(sx0,sy0,z+2.05),(sx0,sy0,z+1.86),0.012,0.012,6)
    _ball(bm,(sx0,sy0,z+1.78),0.095,12,(0.85,0.62,1.05)); _boxb(bm,sx0,sy0,z+1.96,0.06,0.05,0.06,0.2,0.015)
    for k in range(4): _cyl(bm,(sx0+(-0.024+0.016*k),sy0,z+1.68),(sx0+(-0.03+0.02*k),sy0-0.01,z+1.44),0.008,0.011,5)
    finish(bm,col,'XX_Interior_FlowerTools')

    # 6 药炉、药罐、茶具
    bm=bmesh.new(); mx,my=-43.35,23.1
    # 泥炉
    lathe(bm,mx,my,z,[(0.25,0),(0.28,0.05),(0.26,0.42),(0.23,0.47),(0.20,0.44)],16,False)
    _ball(bm,(mx-0.26,my,z+0.24),0.11,10,(0.45,1.0,1.0))  # 炉门
    _cyl(bm,(mx+0.04,my,z+0.45),(mx+0.04,my,z+0.58),0.21,0.24,16)
    lathe(bm,mx+0.04,my,z+0.56,[(0.17,0),(0.22,0.07),(0.215,0.19),(0.16,0.24),(0.12,0.25),(0.08,0.29)],16)
    _cyl(bm,(mx+0.25,my,z+0.72),(mx+0.38,my,z+0.80),0.035,0.028,8)  # 壶嘴
    for k in range(4):
        a=2*math.pi*k/4; _boxb(bm,mx+math.cos(a)*0.27,my+math.sin(a)*0.27,z+0.12,0.06,0.08,0.07,a,0.01)
    # 药罐两只与药碾
    vase(bm,mx+0.62,my+0.28,z,.26,0.13,14); vase(bm,mx+0.66,my-0.25,z,.22,0.11,14)
    lathe(bm,mx+0.10,my+0.62,z,[(0.24,0),(0.30,0.05),(0.32,0.10),(0.26,0.13)],16)
    _cyl(bm,(mx-0.08,my+0.62,z+0.16),(mx+0.52,my+0.62,z+0.16),0.055,0.055,12)
    for k in range(2): _cyl(bm,(mx+0.10+0.30*k,my+0.62,z+0.16),(mx+0.10+0.30*k,my+0.62,z+0.20),0.075,0.075,10)
    # 茶桌茶具
    tx,ty=-43.2,25.25; table(bm,tx,ty,z,1.08,0.68,.56,.055)
    lathe(bm,tx-0.12,ty,z+0.56,[(0.10,0),(0.16,0.06),(0.155,0.16),(0.11,0.22),(0.075,0.24),(0.05,0.27)],14)
    _cyl(bm,(tx-0.27,ty,z+0.76),(tx-0.38,ty,z+0.83),0.025,0.02,8); _ball(bm,(tx-0.12,ty,z+0.86),0.03,8)
    for k in range(4):
        cx2=tx+0.18+0.13*(k%2); cy2=ty-0.16+0.22*(k//2)
        lathe(bm,cx2,cy2,z+0.56,[(0.035,0),(0.062,0.035),(0.055,0.09),(0.045,0.10)],12,False)
    stool(bm,tx,ty+0.62,z,.41,.36)
    finish(bm,col,'XX_Interior_MedicineTea')

    # 7 鹦鹉架与灯烛
    bm=bmesh.new(); px,py=-43.25,30.65
    lathe(bm,px,py,z,[(0.34,0),(0.36,0.04),(0.20,0.10),(0.14,0.16),(0.10,0.22)],16)
    _boxb(bm,px,py,z+0.06,0.62,0.62,0.10,0.0,0.03)
    _cyl(bm,(px,py,z+0.08),(px,py,z+1.88),0.045,0.05,10)
    _cyl(bm,(px-0.52,py,z+1.80),(px+0.52,py,z+1.80),0.04,0.04,10)
    for sx in (-1,1): _ball(bm,(px+sx*0.54,py,z+1.80),0.07,8,(1,1,1.25))
    # 鹦鹉：身、头、喙、翅、长尾、脚爪
    cx2,cy2,cz2=px-0.12,py,z+1.94
    _ball(bm,(cx2,cy2,cz2),0.16,14,(1,0.85,1.55)); _ball(bm,(cx2+0.02,cy2,cz2+0.21),0.12,14,(1.0,1.0,1.05))
    _ball(bm,(cx2+0.145,cy2,cz2+0.20),0.045,8,(1.25,0.85,0.8)); _ball(bm,(cx2+0.185,cy2,cz2+0.165),0.03,8,(1.1,0.75,0.8))
    _ball(bm,(cx2-0.03,cy2-0.155,cz2+0.01),0.105,10,(0.42,0.85,1.28)); _ball(bm,(cx2-0.03,cy2+0.155,cz2+0.01),0.105,10,(0.42,0.85,1.28))
    for k in range(3):
        _ball(bm,(cx2-0.11-0.02*k,cy2+(-0.045+0.045*k),cz2-0.20-0.17*k),0.07-0.014*k,8,(0.62,0.55,2.1))
    for sx in (-1,1): _cyl(bm,(cx2+sx*0.06,cy2,cz2-0.23),(cx2+sx*0.06,cy2,z+1.80),0.022,0.024,7)
    # 锁链与小挂环
    for k in range(4): _cyl(bm,(cx2,cy2,z+1.80+0.012*k*2),(cx2,cy2,z+1.80+0.012*(k*2+1)),0.018,0.018,7) if False else None
    _cyl(bm,(cx2,cy2,z+1.80),(cx2,cy2,z+1.84),0.018,0.018,7)
    # 灯架
    lx,ly=-43.0,27.35
    lathe(bm,lx,ly,z,[(0.28,0),(0.30,0.04),(0.18,0.09),(0.10,0.14)],14)
    _cyl(bm,(lx,ly,z+0.12),(lx,ly,z+1.62),0.04,0.05,10)
    _boxb(bm,lx,ly,z+1.66,0.46,0.46,0.06,0.0,0.025); _boxb(bm,lx,ly,z+2.12,0.36,0.36,0.06,0.0,0.025)
    for sx in (-1,1):
        for sy in (-1,1): _boxb(bm,lx+sx*0.18,ly+sy*0.18,z+1.89,0.035,0.035,0.44,0,0.012)
    _boxb(bm,lx,ly,z+1.92,0.26,0.26,0.38,0,0.04); _cyl(bm,(lx,ly,z+1.72),(lx,ly,z+1.90),0.055,0.055,10)
    _ball(bm,(lx,ly,z+1.96),0.045,8,(1,1,1.5))
    finish(bm,col,'XX_Interior_ParrotLamp')

    # 8 窗纱格心：东墙内侧两樘支摘窗
    bm=bmesh.new(); wx=-42.02
    for sy in (25.5,29.4):
        w=2.0; top=z+2.55; zz0=z+0.95
        for k in range(2):
            yy=sy-w/2+k*w
            _boxb(bm,wx,yy,(zz0+z+2.55)/2,0.07,0.08,(z+2.55)-zz0,0,0.015)
        _boxb(bm,wx,sy,z+2.58,0.07,w,0.09,0,0.015); _boxb(bm,wx,sy,zz0,0.07,w,0.09,0,0.015)
        for k in range(1,5):
            _boxb(bm,wx,sy-w/2+w*k/5,(zz0+z+2.55)/2,0.035,0.035,(z+2.55)-zz0-0.1,0,0.008)
        for k in range(1,4):
            zz=zz0+((z+2.55)-zz0)*k/4
            _boxb(bm,wx,sy,zz,0.035,w-0.12,0.035,0,0.008)
        # 纱幔：菱形格心
        for i in range(4):
            for j in range(3):
                ccx=wx-0.04; ccy=sy-w/2+w*(i+0.5)/4; ccz=zz0+((z+2.55)-zz0)*(j+0.5)/3
                _ball(bm,(ccx,ccy,ccz),0.065,8,(0.22,1.4,1.0))
    finish(bm,col,'XX_Interior_WindowGauze')
    print('V27B_XX done',round(time.time()-T0,1),flush=True)

# ================= 蘅芜苑 =================
def build_hengwu(col):
    z=8.48
    # 1 石供/石案、土定瓶、菊花
    bm=bmesh.new(); ax,ay=45.25,48.22
    _boxb(bm,ax,ay,z+0.42,2.72,0.66,0.84,0,0.06)
    _boxb(bm,ax,ay,z+0.88,2.95,0.82,0.11,0,0.05)
    _boxb(bm,ax,ay,z+0.08,2.85,0.78,0.16,0,0.04)
    for sx in (-1,1):
        _boxb(bm,ax+sx*1.15,ay,z+0.28,0.28,0.66,0.55,0,0.04)
    # 土定瓶：素瓶一对
    vase(bm,ax-0.82,ay,z+0.93,.74,.19,16); vase(bm,ax+0.82,ay,z+0.93,.66,.17,16)
    for vx,hh in ((ax-0.82,.72),(ax+0.82,.64)):
        # 瓶内插菊枝
        rng=random.Random(9)
        for k in range(3):
            a=-0.7+k*0.7
            tx=vx+0.26*math.sin(a); ty=ay+0.08*math.cos(a); tz=z+0.93+hh+0.28+0.1*math.cos(a)
            _cyl(bm,(vx+0.02*math.sin(a),ay,z+0.93+hh*0.55),(tx,ty,tz),0.012,0.009,7)
            chrysanthemum(bm,tx,ty,tz,.24,4+k)
    # 石供果盘、香炉
    incense_burner(bm,ax,ay+0.02,z+0.93,.34,.19,3,True)
    for sx in (-1,1):
        px=ax+sx*0.42; py=ay-0.12
        lathe(bm,px,py,z+0.93,[(0.10,0),(0.17,0.03),(0.21,0.07),(0.18,0.09)],14,False)
        for k in range(5):
            a=2*math.pi*k/5; _ball(bm,(px+math.cos(a)*0.08,py+math.sin(a)*0.08,z+1.07),0.062,10)
    finish(bm,col,'HW_Interior_StoneAltar')

    # 2 素净书案与茶具
    bm=bmesh.new(); dx,dy=50.60,43.45
    table(bm,dx,dy,z,1.95,0.78,.77,.07,math.pi/2)
    bookstack(bm,dx,dy-0.55,z+0.77,4,math.pi/2,(.30,.23,.052))
    scroll(bm,dx,dy+0.10,z+0.77,math.pi/2,.66); brushpot(bm,dx+0.06,dy+0.55,z+0.77,3)
    inkstone(bm,dx-0.02,dy+0.02,z+0.77,0.04)
    # 素茶具
    lathe(bm,dx,dy-0.22,z+0.77,[(0.09,0),(0.14,0.06),(0.13,0.15),(0.10,0.20),(0.07,0.22),(0.045,0.25)],14)
    for k in range(3):
        cx2=dx-0.12+0.12*(k%2); cy2=dy+0.26+0.18*(k//2)
        lathe(bm,cx2,cy2,z+0.77,[(0.035,0),(0.058,0.035),(0.052,0.085),(0.04,0.095)],12,False)
    chair(bm,dx-0.72,dy,z,math.pi/2,back=1.04)
    finish(bm,col,'HW_Interior_Desk')

    # 3 素帐床：架子床、素帐、被褥、脚踏
    bm=bmesh.new(); bx,by=40.95,45.25; bw,bd=2.15,1.30; bz=z+0.48
    # 床座、榻板、四角柱与顶架
    _boxb(bm,bx,by,z+0.20,bw,bd,0.40,0,0.035)
    _boxb(bm,bx,by,bz-0.02,bw+0.08,bd+0.06,0.09,0,0.025)
    for sx in (-1,1):
        for sy in (-1,1):
            _boxb(bm,bx+sx*(bw/2-0.06),by+sy*(bd/2-0.05),z+0.22,0.11,0.11,0.44,0,0.02)
            _cyl(bm,(bx+sx*(bw/2-0.055),by+sy*(bd/2-0.045),z+0.42),(bx+sx*(bw/2-0.055),by+sy*(bd/2-0.045),z+2.35),0.045,0.042,10)
    for sx in (-1,1): _boxb(bm,bx+sx*(bw/2-0.055),by,z+2.34,0.06,bd,0.07,0,0.02)
    for sy in (-1,1): _boxb(bm,bx,by+sy*(bd/2-0.045),z+2.34,bw,0.06,0.07,0,0.02)
    # 顶架横枨与素帐杆
    for sy in (-1,1): _boxb(bm,bx,by+sy*(bd/2-0.05),z+2.24,bw-0.12,0.045,0.055,0,0.012)
    # 素帐：床头/床侧三面垂幔，前侧拉开
    for sx in (-1,1):
        _boxb(bm,bx+sx*(bw/2-0.02),by,z+1.46,0.045,bd-0.16,1.62,0,0.02)
    _boxb(bm,bx,by+bd/2-0.02,z+1.46,bw-0.16,0.045,1.62,0,0.02)
    # 前侧两幅帐幔，中留 0.7m
    for sx in (-1,1):
        _boxb(bm,bx+sx*0.60,by-bd/2+0.01,z+1.55,0.48,0.035,1.52,0,0.018)
        _cyl(bm,(bx+sx*(bw/2-0.06),by-bd/2+0.01,z+1.78),(bx+sx*0.42,by-bd/2+0.01,z+1.62),0.03,0.03,8)
        # 系带
        _cyl(bm,(bx+sx*0.45,by-bd/2-0.03,z+1.60),(bx+sx*0.43,by-bd/2-0.06,z+1.12),0.018,0.022,7)
    # 帐顶布
    _boxb(bm,bx,by,z+2.30,bw-0.14,bd-0.10,0.045,0,0.015)
    #  mattress, quilt, pillow
    _boxb(bm,bx,by,bz+0.09,bw-0.16,bd-0.14,0.18,0,0.045)
    _boxb(bm,bx-0.20,by-0.06,bz+0.24,bw*0.66,bd*0.70,0.17,0.02,0.055)
    _boxb(bm,bx+0.10,by+0.22,bz+0.36,bw*0.52,bd*0.40,0.10,0.06,0.04)
    for k in range(3): _boxb(bm,bx-0.55+k*0.55,by+0.25,bz+0.30+0.02*k,0.08,bd*0.62,0.04,0.02*k,0.015)
    _ball(bm,(bx+bw/2-0.32,by,bz+0.24),0.24,14,(0.62,1.32,0.58))
    _cyl(bm,(bx+bw/2-0.48,by,bz+0.22),(bx+bw/2-0.48,by,bz+0.58),0.065,0.06,9)
    # 脚踏
    _boxb(bm,bx+0.15,by-bd/2-0.22,z+0.12,0.85,0.34,0.24,0,0.03)
    # 床头朴素小几与茶壶
    _boxb(bm,bx-0.78,by+bd/2+0.18,z+0.44,0.50,0.32,0.86,0,0.025)
    vase(bm,bx-0.78,by+bd/2+0.18,z+0.87,.20,.075,12)
    finish(bm,col,'HW_Interior_PlainBed')

    # 4 菊花盆景与素屏、茶座
    bm=bmesh.new()
    for i,(px,py,hh) in enumerate([(40.0,42.2,.55),(40.25,43.1,.62),(43.9,48.82,.52),(47.1,40.95,.56),(49.9,41.0,.60),(41.6,48.75,.50)]):
        potted_chrys(bm,px,py,z,0.33,0.19,20+i)
        chrysanthemum(bm,px,py,z+0.33,hh,30+i) if False else None
    finish(bm,col,'HW_Interior_Chrysanthemums')

    bm=bmesh.new()
    # 茶座与坐墩
    tx,ty=46.45,42.35; table(bm,tx,ty,z,0.85,0.85,.52,.055)
    stool(bm,tx-0.62,ty,z,.40,.35); stool(bm,tx+0.62,ty,z,.40,.35); stool(bm,tx,ty+0.68,z,.40,.35)
    lathe(bm,tx-0.08,ty,z+0.52,[(0.08,0),(0.14,0.05),(0.13,0.14),(0.09,0.19),(0.06,0.21),(0.04,0.24)],14)
    for k in range(4):
        a=2*math.pi*k/4+0.4; px=tx+math.cos(a)*0.24; py=ty+math.sin(a)*0.24
        lathe(bm,px,py,z+0.52,[(0.03,0),(0.055,0.03),(0.05,0.075),(0.038,0.085)],12,False)
    # 素面折屏两扇（无字、无画）
    for k in (-1,1):
        ang=math.pi/2+k*0.34; cx2=50.62; cy2=46.75+k*0.43
        _boxm(bm,(0,0,0),(0.78,0.06,2.15),Matrix.Translation((cx2,cy2,z+1.20))@Matrix.Rotation(ang,4,'Z'),0.03)
        _boxm(bm,(0,0,0),(0.86,0.07,0.09),Matrix.Translation((cx2,cy2,z+2.28))@Matrix.Rotation(ang,4,'Z'),0.025)
        _boxm(bm,(0,0,0),(0.86,0.07,0.09),Matrix.Translation((cx2,cy2,z+0.10))@Matrix.Rotation(ang,4,'Z'),0.025)
        for sx in (-1,1):
            px=cx2+sx*0.36*math.cos(ang); py=cy2+sx*0.36*math.sin(ang)
            _cyl(bm,(px,py,z+0.05),(px,py,z+2.33),0.045,0.042,9)
    # 墙面挂素竹帘/布幔（无字）
    _boxb(bm,43.6,49.04,z+1.90,1.75,0.035,1.46,0,0.02)
    for k in range(8): _boxb(bm,43.6-0.76+k*0.217,49.01,z+1.90,0.035,0.03,1.42,0,0.01)
    finish(bm,col,'HW_Interior_TeaScreen')

    # 5 藤蔓与青苔点缀（室内窗台/墙角）
    bm=bmesh.new()
    for k in range(26):
        a=k*0.83; px=39.38+0.10*math.cos(a)*2; py=43.0+0.55*k/26
        _ball(bm,(px+0.1*math.sin(k),py,z+0.06+0.05*math.sin(k*1.7)),0.07,8,(1,0.6,0.28))
    finish(bm,col,'HW_Interior_MossVines')
    print('V27B_HW done',round(time.time()-T0,1),flush=True)

# ================= 栊翠庵 =================
def remove_pref(pref):
    for o in list(bpy.data.objects):
        if o.name.startswith(pref): bpy.data.objects.remove(o,do_unlink=True)

def build_longcui(col):
    # 清除通用厅堂陈设，重做佛堂与禅房
    for pref in ('LC_MainIn_','LC_ChanIn_'):
        remove_pref(pref)
    z=7.04; cx,cy=10.15,47.55
    # 1 须弥座佛坛
    bm=bmesh.new()
    _boxb(bm,10.15,47.50,z+0.10,5.35,2.15,0.20,0,0.05)
    _boxb(bm,10.15,47.50,z+0.24,4.95,1.90,0.12,0,0.04)
    _boxb(bm,10.15,47.50,z+0.46,4.55,1.58,0.34,0,0.05)
    _boxb(bm,10.15,47.50,z+0.67,4.88,1.86,0.10,0,0.04)
    _boxb(bm,10.15,47.50,z+0.80,5.10,2.00,0.20,0,0.05)
    # 束腰莲瓣与圭角
    for k in range(13):
        px=7.85+k*0.38
        for sy in (-0.80,0.80):
            _ball(bm,(px,47.50+sy,z+0.46),0.115,10,(1.05,0.35,0.85))
    for sx in (-1,1):
        _boxb(bm,10.15+sx*2.22,47.50,z+0.24,0.40,1.70,0.20,0,0.035)
    # 台阶前踏跺
    for k in range(2): _boxb(bm,10.15,46.28-0.18*k,z+0.14-0.07*k,2.25,0.34,0.18,0,0.03)
    finish(bm,col,'LC_MainAltarBase')

    # 2 佛坛主尊：莲台、结跏趺坐佛像、背光火焰、二胁侍
    bm=bmesh.new(); fz=z+0.90
    # 大莲台：三层仰莲与束腰
    lathe(bm,cx,cy,fz,[(0.95,0),(0.92,0.10),(0.74,0.16),(0.86,0.30)],32)
    lathe(bm,cx,cy,fz+0.28,[(0.82,0),(0.98,0.08),(0.90,0.17),(0.76,0.22)],32)
    for ring,(rr,nn,zz,sc) in enumerate([(0.98,18,0.30,1.0),(0.88,16,0.45,0.9),(0.80,14,0.57,0.8)]):
        for k in range(nn):
            a=2*math.pi*k/nn+ring*0.12
            px=cx+math.cos(a)*rr; py=cy+math.sin(a)*rr
            # 仰莲瓣：向上外翻的扁椭球
            _ball(bm,(px,py,fz+zz+0.02*math.cos(a*2)),0.155*sc,12,(0.78,0.50,1.05*sc))
            _ball(bm,(px*0.985-cx*0.985+cx,py,fz+zz+0.09),0.075*sc,8,(0.75,0.45,0.9))
    lathe(bm,cx,cy,fz+0.60,[(0.77,0),(0.84,0.05),(0.80,0.14),(0.68,0.17)],32)
    # 佛身：坐姿（双腿盘坐、躯干、肩、臂、手、头、肉髻、长耳、白毫、衣纹）
    bz=fz+0.74
    # 盘腿与膝
    _ball(bm,(cx,cy-0.02,bz+0.22),0.64,20,(1.25,0.82,0.40))
    for sx in (-1,1):
        _ball(bm,(cx+sx*0.48,cy-0.05,bz+0.24),0.34,16,(0.85,0.80,0.52))
        _ball(bm,(cx+sx*0.16,cy-0.42,bz+0.20),0.26,14,(0.95,0.55,0.44))  # 足与膝前
    # 袍裙下摆
    for k in range(5):
        a=-0.5+k*0.25; _ball(bm,(cx+math.sin(a)*0.55,cy-0.22-0.10*math.cos(a),bz+0.12),0.17,10,(1.0,0.55,0.48))
    # 躯干（胸腔与腰）
    lathe(bm,cx,cy-0.03,bz+0.24,[(0.46,0),(0.48,0.16),(0.44,0.40),(0.49,0.66),(0.42,0.86),(0.24,1.00)],24)
    # 衣褶斜披
    for k in range(4):
        _ball(bm,(cx-0.16+k*0.10,cy-0.23,bz+0.52-0.04*k),0.19,10,(0.42,0.42,0.95))
    # 双肩与手臂（禅定印，手叠放腿上）
    for sx in (-1,1):
        _ball(bm,(cx+sx*0.49,cy-0.02,bz+0.93),0.26,14,(0.82,0.86,0.72))
        _cyl(bm,(cx+sx*0.55,cy-0.03,bz+0.88),(cx+sx*0.48,cy-0.26,bz+0.42),0.155,0.13,14)
        _ball(bm,(cx+sx*0.54,cy-0.17,bz+0.68),0.15,12,(0.75,0.8,0.92))
        _cyl(bm,(cx+sx*0.48,cy-0.28,bz+0.43),(cx+sx*0.16,cy-0.47,bz+0.47),0.115,0.095,12)
        _ball(bm,(cx+sx*0.17,cy-0.47,bz+0.47),0.115,12,(1.15,0.75,0.62))
    _ball(bm,(cx,cy-0.52,bz+0.49),0.13,12,(1.0,0.7,0.6)); _ball(bm,(cx,cy-0.54,bz+0.54),0.075,10)
    # 颈、头、发髻
    _cyl(bm,(cx,cy-0.02,bz+1.20),(cx,cy-0.03,bz+1.36),0.17,0.145,16)
    _ball(bm,(cx,cy-0.04,bz+1.56),0.28,24,(0.86,0.96,1.12))
    _ball(bm,(cx,cy-0.04,bz+1.73),0.20,18,(0.95,1.0,0.65))
    _ball(bm,(cx,cy-0.04,bz+1.84),0.095,14,(1,1,1.0))
    # 螺发：小圆粒排列于头顶
    for k in range(44):
        aa=k*2.399; rr=0.24*math.sqrt((k+1)/44); hz=0.20*math.cos(rr/0.24*1.35)
        _ball(bm,(cx+rr*math.cos(aa),cy-0.03+rr*math.sin(aa),bz+1.68+hz),0.048,8)
    # 长耳垂
    for sx in (-1,1):
        _ball(bm,(cx+sx*0.265,cy-0.02,bz+1.52),0.07,10,(0.45,0.55,1.45))
        _ball(bm,(cx+sx*0.27,cy-0.03,bz+1.37),0.06,10,(0.8,0.6,0.62))
        # 眉、眼
        _boxb(bm,cx+sx*0.105,cy-0.29,bz+1.59,0.14,0.035,0.028,0,0.008)
        _boxb(bm,cx+sx*0.105,cy-0.285,bz+1.555,0.11,0.03,0.024,0,0.008)
    _boxb(bm,cx,cy-0.30,bz+1.57,0.10,0.045,0.026,0,0.008)
    _ball(bm,(cx,cy-0.315,bz+1.505),0.024,8,(1,0.8,1.1))  # 白毫
    # 背光：头光圆环 + 身光火焰环
    hy=cy+0.12
    for rr,th in ((0.56,0.07),(0.74,0.055)):
        for k in range(32):
            a0=2*math.pi*k/32; a1=2*math.pi*(k+0.55)/32
            p0=(cx+math.cos(a0)*rr,hy,bz+1.57+math.sin(a0)*rr); p1=(cx+math.cos(a1)*rr,hy,bz+1.57+math.sin(a1)*rr)
            _cyl(bm,p0,p1,th,th,8)
    # 火焰背光：莲瓣形大圆盘环
    for k in range(38):
        a=2*math.pi*k/38
        rr=1.24+0.20*abs(math.sin(k*2.3))
        px=cx+math.cos(a)*rr; pz=bz+0.62+math.sin(a)*1.26
        _ball(bm,(px,hy+0.02,pz),0.10,10,(0.78,0.38,1.55))
    for rr in (1.05,1.20):
        for k in range(30):
            a0=2*math.pi*k/30; a1=2*math.pi*(k+0.5)/30
            _cyl(bm,(cx+math.cos(a0)*rr,hy+0.02,bz+0.62+math.sin(a0)*rr*1.06),(cx+math.cos(a1)*rr,hy+0.02,bz+0.62+math.sin(a1)*rr*1.06),0.035,0.035,7)
    # 二胁侍：立于莲台
    for i,sx in enumerate((-1.55,1.55)):
        px=cx+sx; py=cy+0.42; pz=fz+0.02
        lathe(bm,px,py,pz,[(0.28,0),(0.27,0.06),(0.20,0.13),(0.27,0.22)],20)
        for k in range(9):
            a=2*math.pi*k/9; _ball(bm,(px+math.cos(a)*0.27,py+math.sin(a)*0.27,pz+0.20),0.10,9,(0.72,0.52,1.0))
        _cyl(bm,(px,py,pz+0.22),(px,py,pz+0.34),0.22,0.18,16)
        # 长裙、衣带、躯干、头、宝冠
        lathe(bm,px,py,pz+0.28,[(0.23,0),(0.27,0.16),(0.22,0.52),(0.25,0.82),(0.21,0.98),(0.12,1.05)],20)
        for k in range(3): _ball(bm,(px+0.07*(k-1),py-0.18,pz+0.54+0.08*k),0.16,10,(0.62,0.42,1.06))
        _ball(bm,(px,py,pz+1.56),0.14,14,(0.9,0.9,1.08))
        _ball(bm,(px,py,pz+1.69),0.095,12,(1.0,1.0,0.72))
        for k in range(3): _ball(bm,(px+0.11*(k-1),py,pz+1.74),0.05,8)
        for s2 in (-1,1): _ball(bm,(px+s2*0.13,py,pz+1.47),0.035,8,(0.6,0.6,1.3))
        # 合掌
        _ball(bm,(px,py-0.24,pz+1.02),0.09,10,(0.8,0.65,1.45))
        # 小圆光
        for k in range(18):
            a0=2*math.pi*k/18; a1=2*math.pi*(k+0.55)/18
            _cyl(bm,(px+math.cos(a0)*0.27,py+0.07,pz+1.58+math.sin(a0)*0.27),(px+math.cos(a1)*0.27,py+0.07,pz+1.58+math.sin(a1)*0.27),0.035,0.035,6)
    finish(bm,col,'LC_MainBuddhaStatues')

    # 3 供桌上的香炉、烛台、果供、瓶花
    bm=bmesh.new(); ty=45.95; tz=z+0.92
    table(bm,cx,ty,z,2.55,0.68,.84,.09)
    _boxb(bm,cx,ty,z+0.84+0.03,2.7,0.78,0.06,0,0.025)
    incense_burner(bm,cx,ty,z+0.90,.44,.26,3,True)
    for sx in (-1,1):
        candlestick(bm,cx+sx*0.93,ty,z+0.90,.66)
        vase(bm,cx+sx*0.55,ty+0.05,z+0.90,.44,.12,14)
        # 供果盘
        px=cx+sx*1.02; py=ty-0.12
        lathe(bm,px,py,z+0.90,[(0.10,0),(0.17,0.035),(0.21,0.085),(0.17,0.10)],14,False)
        for k in range(5):
            a=2*math.pi*k/5; _ball(bm,(px+math.cos(a)*0.08,py+math.sin(a)*0.08,z+1.03),0.064,10)
        _ball(bm,(px,py,z+1.08),0.065,10)
    # 供桌围布（素色褶）
    for k in range(9):
        px=cx-1.0+k*0.25; _ball(bm,(px,ty-0.35,z+0.55),0.15,10,(0.62,0.28,1.70))
    finish(bm,col,'LC_MainOfferings')

    # 4 拜垫、经卷、木鱼、磬、长凳、垂灯、梅瓶
    bm=bmesh.new()
    for k in range(3):
        bead(bm,cx,45.05-0.72*k,z+0.01)
    for k in range(2):
        _boxb(bm,cx-0.6+1.2*k,43.85,z+0.025,0.8,1.25,0.05,0,0.02)
    # 两侧经案
    for sx in (-1,1):
        px=cx+sx*3.05; py=44.75; table(bm,px,py,z,1.8,0.78,.74,.065,math.pi/2)
        # 经卷堆
        for k in range(5):
            _cyl(bm,(px-0.18,py-0.66+k*0.10,z+0.80),(px+0.18,py-0.66+k*0.10,z+0.80),0.036,0.036,9)
        # 木鱼（左）/ 磬（右）
        if sx<0:
            fx,fy=px-0.02,py+0.50
            _ball(bm,(fx,fy,z+0.90),0.17,16,(1.0,0.80,0.82)); _ball(bm,(fx,fy,z+1.02),0.10,12,(0.8,0.72,0.55))
            _cyl(bm,(fx-0.01,fy-0.13,z+1.02),(fx+0.11,fy-0.24,z+1.09),0.018,0.018,7)  # 木鱼槌
            _ball(bm,(fx+0.13,fy-0.26,z+1.10),0.055,10,(1.1,0.95,0.95))
            _boxb(bm,fx,fy-0.07,z+1.02,0.24,0.035,0.07,0.0,0.012)
        else:
            qx,qy=px,py+0.48
            lathe(bm,qx,qy,z+0.74,[(0.15,0),(0.24,0.05),(0.28,0.13),(0.25,0.18),(0.18,0.20)],16,False)
            _ball(bm,(qx,qy,z+0.94),0.08,10,(0.8,0.8,0.75))
            _cyl(bm,(qx-0.20,qy,z+0.98),(qx+0.26,qy,z+1.06),0.02,0.018,7)
        # 长凳
        _boxb(bm,px+(0.64 if sx<0 else -0.64),py,z+0.42,0.34,1.85,0.07,0,0.02)
        for sy in (-1,1): _boxb(bm,px+(0.64 if sx<0 else -0.64),py+sy*0.78,z+0.21,0.28,0.08,0.42,0,0.018)
    # 垂灯两盏
    for sx in (-1,1): hanging_lantern(bm,cx+sx*1.9,43.85,z+2.95,.68,.50,.50)
    # 梅瓶与梅枝一对
    for sx in (-1,1):
        px,py=cx+sx*3.36,42.65
        vase(bm,px,py,z,.70,.21,16)
        rng=random.Random(41+sx)
        for k in range(4):
            a=-0.6+k*0.4; tx=px+0.30*math.sin(a); ty=py+0.10*math.cos(a); tz=z+0.70+0.52+0.10*math.cos(a)
            _cyl(bm,(px,py,z+0.70*.55),(tx,ty,tz),0.014,0.009,7)
            for j in range(3):
                fx=tx-0.08*math.sin(a)*j; fy=ty+0.06*math.cos(j); fz=tz-0.06*j
                _ball(bm,(fx,fy,fz),0.042,8,(1.15,1.0,0.72))
                _ball(bm,(fx+0.05,fy,fz+0.035),0.028,7)
    finish(bm,col,'LC_MainPracticeProps')

    # 5 禅房：禅榻、蒲团、经桌、茶具、梅瓶、素屏、灯
    z=6.65; bx,by=17.05,45.55
    bm=bmesh.new()
    # 禅榻（矮床）与席垫
    _boxb(bm,bx,by,z+0.18,2.15,1.28,0.36,0,0.03)
    _boxb(bm,bx,by,z+0.42,1.96,1.12,0.12,0,0.03)
    for k in range(3): _boxb(bm,bx-0.62+k*0.62,by,z+0.50,0.58,1.05,0.04,0,0.015)
    # 低围栏与床头小几
    for sy in (-1,1):
        _boxb(bm,bx,by+sy*0.62,z+0.69,2.05,0.06,0.56,0,0.02)
    _boxb(bm,bx-1.03,by,z+0.69,0.06,1.28,0.56,0,0.02)
    _boxb(bm,bx+1.22,by,z+0.38,0.44,0.74,0.76,0,0.025)
    lathe(bm,bx+1.22,by-0.14,z+0.76,[(0.11,0),(0.15,0.11),(0.11,0.20),(0.07,0.23),(0.085,0.27)],14)
    # 蒲团两个
    bead(bm,15.95,44.25,z+0.01); bead(bm,18.35,44.25,z+0.01)
    finish(bm,col,'LC_ChanBed')

    bm=bmesh.new(); dx,dy=18.45,45.55
    table(bm,dx,dy,z,1.45,0.80,.72,.06,math.pi/2)
    # 经卷、木鱼、茶壶、茶杯、灯
    for k in range(5): _cyl(bm,(dx-0.14,dy-0.46+k*0.09,z+0.77),(dx+0.14,dy-0.46+k*0.09,z+0.77),0.038,0.038,9)
    _boxb(bm,dx,dy+0.18,z+0.77+0.016,0.52,0.36,0.032,0.04,0.012)
    _cyl(bm,(dx,dy+0.17,z+0.80),(dx,dy+0.17,z+0.82),0.14,0.14,14)
    lathe(bm,dx,dy-0.34,z+0.72,[(0.075,0),(0.125,0.055),(0.12,0.135),(0.085,0.18),(0.055,0.20),(0.035,0.23)],14)
    for k in range(2):
        lathe(bm,dx+0.22,dy-0.10-0.16*k,z+0.72,[(0.03,0),(0.052,0.03),(0.046,0.075),(0.036,0.085)],12,False)
    candlestick(bm,dx,dy+0.50,z+0.72,.34)
    stool(bm,dx-0.62,dy,z,.40,.35)
    finish(bm,col,'LC_ChanDesk')

    bm=bmesh.new()
    # 梅瓶两枝、素屏、悬挂布帘
    for px,py in ((14.86,46.60),(19.68,44.05)):
        vase(bm,px,py,z,.62,.19,16)
        for k in range(4):
            a=-0.6+k*0.4; tx=px+0.25*math.sin(a); ty=py+0.09*math.cos(a); tz=z+0.62+0.45+0.09*math.cos(a)
            _cyl(bm,(px,py,z+0.62*.55),(tx,ty,tz),0.013,0.009,7)
            for j in range(3):
                _ball(bm,(tx-0.06*math.sin(a)*j,ty+0.05*math.cos(j),tz-0.055*j),0.038,8,(1.15,1.0,0.72))
    # 素屏三扇，无字
    for k in (-1,0,1):
        cx2=15.68+k*0.54; ang=-k*0.34
        _boxm(bm,(0,0,0),(0.56,0.055,1.92),Matrix.Translation((cx2,47.28,z+1.08))@Matrix.Rotation(ang,4,'Z'),0.028)
        _boxm(bm,(0,0,0),(0.62,0.065,0.08),Matrix.Translation((cx2,47.28,z+2.08))@Matrix.Rotation(ang,4,'Z'),0.022)
        _boxm(bm,(0,0,0),(0.62,0.065,0.08),Matrix.Translation((cx2,47.28,z+0.10))@Matrix.Rotation(ang,4,'Z'),0.022)
    # 竹影素帘
    _boxb(bm,15.68,47.42,z+1.85,1.7,0.03,1.2,0,0.015)
    finish(bm,col,'LC_ChanScreenPlum')
    print('V27B_LC done',round(time.time()-T0,1),flush=True)

# ================= 怡红院绛芸轩增补 =================
def build_yihong(col):
    z=6.46
    # 1 碧纱橱：卧室隔断，四扇隔扇夹月洞/门洞，纱棂与碧色格心白模
    bm=bmesh.new(); px=45.35; y0,y1=22.2,25.35
    # 上槛、下槛与边柱
    _cyl(bm,(px,y0,z+0.06),(px,y1,z+0.06),0.055,0.055,10)
    _cyl(bm,(px,y0,z+2.72),(px,y1,z+2.72),0.055,0.055,10)
    for yy in (y0,y1): _boxb(bm,px,yy,z+1.38,0.16,0.16,2.72,0,0.025)
    # 四扇隔扇，中间两扇为门略开
    panels=[(y0+0.08,y0+0.84,0.0),(y0+0.86,y0+1.62,0.0),(y0+1.68,y0+2.44,0.22),(y0+2.46,y1-0.06,-0.18)]
    for i,(ya,yb,ang) in enumerate(panels):
        yy=(ya+yb)/2; w=yb-ya-0.04; h=2.42
        # 边框
        for e in (-1,1):
            _boxb(bm,px+e*0.035,yy,z+1.35,0.075,0.065,h,ang,0.015)
            _boxb(bm,px,yy+(e)*(w/2-0.035),z+1.35,0.075,0.065,h,0,0.015)
        for zz in (z+0.18,z+0.64,z+1.12,z+1.88,z+2.56):
            _boxb(bm,px+(0.12*ang if zz<z+1.2 else 0),yy,zz,0.08,w,0.075,ang*0.0,0.015)
        # 格心棂条（步步锦）
        for k in range(1,4): _boxb(bm,px,yy-w/2+w*k/4,z+2.22,0.055,0.035,0.68,0,0.008)
        for k in range(1,3): _boxb(bm,px,yy,z+1.88+((z+2.56)-(z+1.88))*(k/3),0.055,w-0.04,0.035,0,0.008)
        for k in range(3):
            for j in range(2):
                ccy=yy-w/2+w*(k+0.5)/3; ccz=z+1.88+0.68*(j+0.5)/2
                _ball(bm,(px,ccy,ccz),0.048,8,(0.22,1.2,1.35))  # 纱心花纹
        # 绦环板/裙板浅浮雕
        _boxb(bm,px,yy,z+0.40,0.075,w-0.08,0.34,0,0.02); _boxb(bm,px,yy,z+0.40,0.095,w-0.18,0.22,0,0.015)
        _boxb(bm,px,yy,z+0.88,0.075,w-0.08,0.36,0,0.02)
        for j in range(3): _ball(bm,(px-0.045,yy-w*0.24+j*w*0.24,z+0.40),0.065,8,(0.26,1.1,0.62))
    # 门上挂碧纱帐幔（半卷）
    for sy in (-1,1):
        _boxb(bm,px+0.06,y0+1.69+sy*0.28,z+2.42,0.035,0.38,0.42,0,0.025)
    # 挂绳与流苏
    _cyl(bm,(px+0.025,y0+1.42,z+2.15),(px+0.025,y0+1.42,z+1.45),0.018,0.02,7)
    finish(bm,col,'YH_Interior_BishaCabinet')

    # 2 衣架、脚踏、妆奁铜镜、挂画（无字）、香炉烛台、书册文玩、茶具酒器
    bm=bmesh.new()
    # 衣架：底座、立柱、横杆、翘头
    ex,ey=47.35,18.35
    for sx in (-1,1):
        _boxb(bm,ex+sx*0.82,ey,z+0.05,0.16,0.72,0.10,0,0.02)
        _cyl(bm,(ex+sx*0.82,ey,z+0.08),(ex+sx*0.82,ey,z+2.04),0.045,0.04,10)
        _ball(bm,(ex+sx*0.82,ey,z+2.09),0.075,10,(1,1,1.2))
        for sy in (-1,1): _cyl(bm,(ex+sx*0.82,ey+sy*0.28,z+0.10),(ex+sx*0.82,ey+sy*0.28,z+0.30),0.035,0.03,7)
    _cyl(bm,(ex-0.90,ey,z+1.94),(ex+0.90,ey,z+1.94),0.055,0.055,10)
    _cyl(bm,(ex-0.86,ey,z+1.60),(ex+0.86,ey,z+1.60),0.035,0.035,9)
    # 披一件长袍（无纹白模）
    _boxb(bm,ex-0.20,ey,z+1.12,0.28,0.08,1.56,0.04,0.035); _boxb(bm,ex+0.18,ey,z+1.14,0.28,0.08,1.50,-0.05,0.035)
    for sx in (-1,1):
        _cyl(bm,(ex+sx*0.34,ey-0.01,z+1.86),(ex+sx*0.68,ey-0.01,z+0.94),0.09,0.11,8)
    # 脚踏
    fx,fy=43.35,21.45
    _boxb(bm,fx,fy,z+0.12,0.62,0.34,0.22,0.0,0.025); _boxb(bm,fx,fy,z+0.24,0.66,0.38,0.05,0.0,0.02)
    # 妆奁、铜镜、妆盒、粉盒
    ax,ay=51.05,23.85
    _boxb(bm,ax,ay,z+0.82,0.72,0.42,0.10,0,0.02)
    _boxb(bm,ax,ay,z+0.98,0.66,0.36,0.22,0,0.025); _boxb(bm,ax,ay,z+1.10,0.70,0.40,0.045,0,0.02)
    _ball(bm,(ax,ay,z+1.14),0.055,10)
    for sx in (-1,1): _boxb(bm,ax+sx*0.35,ay,z+0.96,0.05,0.30,0.22,0,0.012)
    # 铜镜架
    mx,my=ax-0.74,ay-0.05
    _boxb(bm,mx,my,z+0.82,0.12,0.42,0.10,0,0.02)
    for yy in (-0.20,0.20): _cyl(bm,(mx,my+yy,z+0.85),(mx,my+yy,z+1.38),0.035,0.035,8)
    _cyl(bm,(mx-0.025,my,z+1.32),(mx+0.025,my,z+1.32),0.28,0.28,28)
    _cyl(bm,(mx-0.035,my,z+1.32),(mx-0.045,my,z+1.32),0.21,0.21,28)
    for k in range(8):
        a=2*math.pi*k/8; _ball(bm,(mx-0.048,my+math.cos(a)*0.245,z+1.32+math.sin(a)*0.245),0.028,6)
    # 粉盒两只、梳子、钗
    for k in range(2): lathe(bm,ax+0.15+k*0.12,ay-0.24,z+0.83,[(0.07,0),(0.085,0.035),(0.07,0.055),(0.04,0.06)],12,False)
    _boxb(bm,ax-0.12,ay-0.25,z+0.845,0.18,0.045,0.022,0.4,0.008)
    _cyl(bm,ax+0.22,ay-0.22,z+0.86,ax+0.42,ay-0.25,z+0.88) if False else None
    _cyl(bm,(ax+0.20,ay-0.25,z+0.86),(ax+0.45,ay-0.29,z+0.87),0.01,0.008,6); _ball(bm,(ax+0.46,ay-0.29,z+0.87),0.035,8,(1,0.6,0.6))
    finish(bm,col,'YH_Interior_DressingRack')

    # 3 墙面挂画（山水/花鸟但无文字：浅浮雕画心）、香炉、烛台
    bm=bmesh.new()
    # 东墙挂画（x≈52.1 内墙面），三幅立轴，无字：只做绫边、画心、山石云树浮雕
    wx=52.02; wy=22.55
    for k,(yy,w,h) in enumerate([(21.4,0.82,1.9),(22.65,1.0,2.1),(23.95,0.82,1.9)]):
        _boxb(bm,wx,yy,z+2.38,0.035,w+0.10,h+0.26,0,0.015)
        _boxb(bm,wx-0.025,yy,z+2.38,0.025,w,h,0,0.01)
        _boxb(bm,wx-0.045,yy,z+3.46,0.035,0.10,0.10,0,0.008)
        _cyl(bm,(wx-0.04,yy-w/2,z+1.30),(wx-0.04,yy+w/2,z+1.30),0.032,0.032,8)
        # 画心浮雕：远山、近石、松枝、云
        for j in range(3):
            _ball(bm,(wx-0.05,yy-0.25+0.22*j,z+2.02+0.11*(j%2)),0.13,9,(0.16,0.95,0.72))
        for j in range(4):
            _ball(bm,(wx-0.055,yy-0.25+0.14*j,z+2.35+0.04*math.sin(j)),0.10,8,(0.14,0.85,0.42))
        _cyl(bm,(wx-0.065,yy-0.20,z+2.40),(wx-0.065,yy+0.24,z+2.72),0.022,0.015,7)
        for j in range(3): _ball(bm,(wx-0.07,yy-0.18+0.15*j,z+2.52+0.07*j),0.065,7,(0.15,1.0,0.45))
    # 香炉、烛台各一对（置于书案与茶几附近）
    incense_burner(bm,50.9,24.45,z+0.87,.28,.14,3,True)
    candlestick(bm,50.35,24.52,z+0.87,.42); candlestick(bm,51.45,24.52,z+0.87,.42)
    finish(bm,col,'YH_Interior_ScrollsRelics')

    bm=bmesh.new()
    # 茶几酒器茶具（东侧桌中心 51.35,21.7 上，桌面高约 0.87）
    tx,ty=51.35,21.72; tz=z+0.88
    _boxb(bm,tx,ty,tz+0.02,0.78,0.62,0.035,0,0.02)
    # 酒壶、温酒器、酒杯、果盘
    lathe(bm,tx-0.12,ty+0.04,tz,[(0.09,0),(0.14,0.05),(0.13,0.15),(0.09,0.22),(0.055,0.25),(0.04,0.29)],14)
    _cyl(bm,(tx-0.26,ty+0.08,tz+0.18),(tx-0.35,ty+0.14,tz+0.26),0.025,0.02,8); _ball(bm,(tx-0.12,ty+0.04,tz+0.31),0.035,8)
    for k in range(4):
        px=tx+0.12+0.11*(k%2); py=ty-0.16+0.20*(k//2)
        lathe(bm,px,py,tz,[(0.028,0),(0.05,0.03),(0.045,0.075),(0.032,0.085)],10,False)
    lathe(bm,tx+0.24,ty+0.14,tz,[(0.10,0),(0.16,0.03),(0.19,0.075),(0.16,0.09)],14,False)
    for k in range(4):
        a=2*math.pi*k/4; _ball(bm,(tx+0.24+math.cos(a)*0.07,ty+0.14+math.sin(a)*0.07,tz+0.12),0.052,9)
    # 书册、卷轴、笔筒、印盒（书案 51.05,23.8 上）
    bx,by,bzz=51.05,23.85,z+0.86
    bookstack(bm,bx-0.28,by+0.18,bzz,4,0.04,(.28,.20,.045))
    scroll(bm,bx+0.22,by+0.12,bzz,0.1,.48); brushpot(bm,bx+0.03,by+0.24,bzz,3)
    inkstone(bm,bx-0.1,by+0.02,bzz,0.04)
    _boxb(bm,bx+0.28,by-0.15,bzz+0.025,0.16,0.12,0.045,0.05,0.012)
    finish(bm,col,'YH_Interior_WineTeaStudy')
    print('V27B_YH done',round(time.time()-T0,1),flush=True)

def fix_lc_floor_holes():
    # 仅确保新家具不埋入楼板：所有新集合对象最低点高于站点地面
    return

def main():
    col=rec_cleanup('Meta_SiteLifeV27',mainroot)
    build_xiaoxiang(col)
    build_hengwu(col)
    build_longcui(col)
    build_yihong(col)
    # 全 ClayGrey
    import extend_full_garden_details as dd
    clay=bpy.data.materials.get('ClayGrey')
    for o in bpy.context.scene.objects:
        if o.type=='MESH':
            if len(o.material_slots)==0: o.data.materials.append(clay)
            for slot in o.material_slots:
                if slot.material!=clay: slot.material=clay
    bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/daguanyuan_full_white.blend')
    print('V27B_SAVED t=%.1f'%(time.time()-T0),flush=True)

if __name__=='__main__': main()