# -*- coding: utf-8 -*-
"""v33 清单49全园通用陈设补齐（大观楼三层+东西配殿）：桌围、坐垫、脚凳、卷轴缸、瓶花、
盆景、帷幔、拨浪鸟笼、五供烛台等无字几何陈设。全 ClayGrey，不渲染，不做旧，可重复执行。"""
import bpy,bmesh,math,random,time,sys
from mathutils import Vector,Matrix
WHITE='/home/user/Doubao/chats/38454122521460994/guofeng-blender-modeling/projects/daguanyuan/white_model'
sys.path.insert(0,WHITE)
import extend_full_garden_details as d
from extend_full_garden_details import _boxb,_cyl,_ball,_rt,finish,newcol,gz
T0=time.time(); mainroot=bpy.data.collections.get('FullGarden') or bpy.context.scene.collection
clay=bpy.data.materials['ClayGrey']

def clean_col(name):
    def purge(c):
        for ch in list(c.children): purge(ch)
        for o in list(c.all_objects):
            if o.name in bpy.data.objects: bpy.data.objects.remove(o,do_unlink=True)
        if c.name in bpy.data.collections: bpy.data.collections.remove(c)
    c=bpy.data.collections.get(name)
    if c: purge(c)
    return newcol(name,mainroot)

def rnd_bez(p0,p1,p2,p3,n=9):
    out=[]
    for i in range(n):
        t=i/(n-1); u=1-t
        out.append(u*u*u*p0+3*u*u*t*p1+3*u*t*t*p2+t*t*t*p3)
    return out

def table_skirt(bm,cx,yf,ztop,w,seed=1):
    """桌围：沿桌前沿垂挂的锦缎围幔，顶褶边、竖褶、底浪边、中心团花与流苏。"""
    rng=random.Random(seed)
    _boxb(bm,cx,yf-0.025,ztop-0.035,w+0.06,0.065,0.075,0,0.02)
    _boxb(bm,cx,yf,ztop-0.30,w-0.02,0.028,0.50,0,0.012)
    # 竖褶：每 0.12m 一条凸起褶裥
    n=max(7,int(w/0.115))
    for i in range(n):
        px=cx-w/2+0.08+(w-0.16)*i/(n-1)
        r=0.022+0.006*math.sin(i*1.7+seed)
        _cyl(bm,(px,yf-0.022,ztop-0.09),(px+rng.uniform(-0.01,0.01),yf-0.020,ztop-0.56),r,r*0.7,7)
        _ball(bm,(px,yf-0.018,ztop-0.58-rng.uniform(0,0.025)),0.030,7,(0.75,0.7,1.15))
    # 底边云头波浪与流苏
    for i in range(n):
        px=cx-w/2+0.08+(w-0.16)*i/(n-1)
        _ball(bm,(px+0.045,yf-0.018,ztop-0.59+0.018*math.sin(i*2.1)),0.036,7,(1.15,0.55,0.55))
    # 中心团花（莲瓣）
    zc=ztop-0.33
    _cyl(bm,(cx,yf-0.035,zc),(cx,yf-0.050,zc),0.125,0.110,20)
    for k in range(10):
        a=2*math.pi*k/10
        _ball(bm,(cx+math.cos(a)*0.155,yf-0.043,zc+math.sin(a)*0.155),0.045,8,(1.1,0.55,0.7))
    _ball(bm,(cx,yf-0.060,zc),0.072,10,(1.0,0.60,1.0))
    # 两侧垂穗
    for sx in (-1,1):
        _boxb(bm,cx+sx*(w/2+0.015),yf-0.01,ztop-0.25,0.065,0.060,0.36,0,0.015)
        for k in range(3):
            _cyl(bm,(cx+sx*(w/2+0.015),yf-0.005,ztop-0.43),(cx+sx*(w/2+0.015)+sx*0.02,yf-0.005,ztop-0.61-k*0.02),0.016,0.008,6)

def cushion(bm,cx,cy,z,w=0.82,d=0.64,rot=0.0,seed=1):
    """坐垫：圆角垫体、绗缝压边、中心结、四角小流苏。"""
    _boxb(bm,cx,cy,z+0.046,w,d,0.092,rot,0.036)
    _boxb(bm,cx,cy,z+0.094,w*0.86,d*0.84,0.018,rot,0.018)
    _ball(bm,(cx,cy,z+0.108),0.036,8,(1.0,1.0,0.65))
    c,s=math.cos(rot),math.sin(rot)
    for sx in (-1,1):
        for sy in (-1,1):
            lx=sx*w*0.42; ly=sy*d*0.42
            px=cx+lx*c-ly*s; py=cy+lx*s+ly*c
            _ball(bm,(px,py,z+0.05),0.028,7)
            _cyl(bm,(px,py,z+0.04),(px+lx*0.12,py+ly*0.12,z-0.015),0.018,0.010,6)

def footstool(bm,cx,cy,zf,w=0.78,d=0.44,h=0.26,rot=0.0):
    """脚凳：卷云牙板、束腰、四弯腿托泥、藤面压边。"""
    _boxb(bm,cx,cy,zf+h,0.0,0,0,0,0) if False else None
    _boxb(bm,cx,cy,zf+h,w,d,0.075,rot,0.028)
    _boxb(bm,cx,cy,zf+h+0.045,w*0.86,d*0.78,0.030,rot,0.022)
    c,s=math.cos(rot),math.sin(rot)
    for sx in (-1,1):
        for sy in (-1,1):
            lx=sx*(w/2-0.075); ly=sy*(d/2-0.065); px=cx+lx*c-ly*s; py=cy+lx*s+ly*c
            _cyl(bm,(px+sx*0.02,py+sy*0.015,zf+0.015),(px,py,zf+h-0.035),0.040,0.052,8)
            _ball(bm,(px+sx*0.035,py+sy*0.03,zf+h-0.045),0.050,8,(1.1,0.9,0.8))
            _ball(bm,(px+sx*0.025,py+sy*0.02,zf+0.045),0.035,7,(1.0,0.9,0.8))
    for sx in (-1,1):
        px=cx+sx*(w/2-0.10)*c; py=cy+sx*(w/2-0.10)*s
        _boxb(bm,px,py,zf+h-0.075,0.11,d*0.68,0.055,rot,0.018)
        _ball(bm,(px,py,zf+h-0.060),0.052,8,(0.85,1.4,0.55))

def scroll_pot(bm,cx,cy,zf,seed=1):
    """卷轴缸：莲瓣瓷缸内插五支卷轴，轴头可见、丝带扎结。"""
    rng=random.Random(seed)
    # 缸身鼓腹、口沿、圈足、莲瓣凸起
    _cyl(bm,(cx,cy,zf),(cx,cy,zf+0.055),0.17,0.19,18)
    _cyl(bm,(cx,cy,zf+0.055),(cx,cy,zf+0.23),0.19,0.25,18)
    _cyl(bm,(cx,cy,zf+0.23),(cx,cy,zf+0.38),0.25,0.225,18)
    _cyl(bm,(cx,cy,zf+0.38),(cx,cy,zf+0.415),0.25,0.27,18)
    _cyl(bm,(cx,cy,zf+0.415),(cx,cy,zf+0.44),0.225,0.205,18)
    for k in range(12):
        a=2*math.pi*k/12
        _ball(bm,(cx+math.cos(a)*0.245,cy+math.sin(a)*0.245,zf+0.20),0.040,7,(0.8,0.8,1.35))
    for k in range(5):
        a=2*math.pi*k/5+0.3; rr=0.075+0.025*(k%2)
        px=cx+math.cos(a)*rr; py=cy+math.sin(a)*rr; lean=0.11*rng.uniform(0.5,1.1)
        topx=px+math.cos(a)*lean; topy=py+math.sin(a)*lean; h=0.66+0.10*(k%3)
        dx,dy=topx-px,topy-py; L=math.hypot(dx,dy); norm=math.sqrt(L*L+h*h)
        # 卷轴纸筒
        _cyl(bm,(px,py,zf+0.33),(topx,topy,zf+0.33+h),0.040,0.040,10)
        _cyl(bm,(topx,topy,zf+0.33+h-0.03),(topx,topy,zf+0.33+h+0.075),0.050,0.050,12)
        _ball(bm,(topx,topy,zf+0.33+h+0.095),0.035,8)
        # 轴带绕圈与小垂带
        for zz in (0.48,0.64):
            tt=zz/h
            qx=px+dx*tt; qy=py+dy*tt
            _cyl(bm,(qx,qy,zf+0.33+zz-0.012),(qx+dx*0.02,qy+dy*0.02,zf+0.33+zz+0.012),0.047,0.047,10)
        qx=px+dx*0.7; qy=py+dy*0.7
        _cyl(bm,(qx,qy,zf+0.33+0.60),(qx+0.05,qy+0.02,zf+0.33+0.44),0.014,0.020,6)
        _ball(bm,(qx+0.05,qy+0.02,zf+0.33+0.43),0.027,7)

def vase_flowers(bm,cx,cy,zmouth,seed=1,hmax=0.55):
    """瓶花：花口以上插梅枝/玉兰，主枝、侧枝、花头花苞与芽点。"""
    rng=random.Random(seed)
    branches=[(0.10,hmax,0.22),( -0.16,hmax*0.88,-0.20),(0.34,hmax*0.78,0.10),(-0.32,hmax*0.70,0.16),(0.05,hmax*1.02,-0.28)]
    for bi,(dx,dz,dy) in enumerate(branches):
        p0=Vector((cx,cy,zmouth-0.19)); p3=Vector((cx+dx,cy+dy,zmouth+dz))
        p1=Vector((cx+dx*0.15,cy+dy*0.15,zmouth+dz*0.42)); p2=Vector((cx+dx*0.72,cy+dy*0.72,zmouth+dz*0.78))
        pts=rnd_bez(p0,p1,p2,p3,10)
        rad=[0.030-0.020*i/9 for i in range(10)]
        _rt(bm,pts,rad,sides=7)
        # 主枝花头
        for k,(t,rr) in enumerate([(0.55,0.070),(0.78,0.060),(1.0,0.075)]):
            idx=min(9,int(t*9)); pp=pts[idx]
            _ball(bm,(pp.x+rng.uniform(-.025,.025),pp.y+rng.uniform(-.025,.025),pp.z+0.015),rr,8,(1.0,1.0,0.80))
            for j in range(5):
                a=j*2*math.pi/5+bi
                _ball(bm,(pp.x+math.cos(a)*rr*0.78,pp.y+math.sin(a)*rr*0.78,pp.z+0.02),rr*0.56,7,(1.05,1.05,0.62))
            _ball(bm,(pp.x,pp.y,pp.z+0.045),rr*0.36,7)
        # 侧枝小花苞
        for k,t in enumerate((0.36,0.66,0.88)):
            idx=min(9,int(t*9)); pp=pts[idx]
            off=(0.09 if k%2==0 else -0.085)
            q=pp+Vector((off,off*0.4,(k-1)*0.05))
            _cyl(bm,(pp.x,pp.y,pp.z),(q.x,q.y,q.z),0.014,0.008,6)
            _ball(bm,(q.x,q.y,q.z+0.025),0.034,7,(0.9,0.9,1.18))
    # 瓶口塞枝处小石块/苔点
    _cyl(bm,(cx,cy,zmouth-0.005),(cx,cy,zmouth+0.025),0.14,0.12,14)

def bonsai(bm,cx,cy,zf,rot=0.0,seed=1):
    """盆景：长方圆角浅盆、主石、盘曲主干、三层云片叶团、苔点小石。"""
    rng=random.Random(seed); c,s=math.cos(rot),math.sin(rot)
    _boxb(bm,cx,cy,zf+0.075,0.56,0.34,0.15,rot,0.035)
    _boxb(bm,cx,cy,zf+0.165,0.49,0.27,0.035,rot,0.015)
    for sx in (-1,1):
        for sy in (-1,1):
            lx=sx*0.19; ly=sy*0.10; _boxb(bm,cx+lx*c-ly*s,cy+lx*s+ly*c,zf+0.025,0.08,0.07,0.055,rot,0.015)
    # 主石
    _ball(bm,(cx-0.10,cy+0.02,zf+0.27),0.10,9,(0.85,0.8,1.35))
    _ball(bm,(cx-0.16,cy+0.05,zf+0.22),0.060,8,(0.85,0.75,0.9))
    # 主干：S 形从盆右侧升起
    p0=Vector((cx+0.07,cy,zf+0.16)); p1=Vector((cx+0.15,cy-0.02,zf+0.36)); p2=Vector((cx-0.03,cy+0.02,zf+0.56)); p3=Vector((cx+0.06,cy,zf+0.82))
    pts=rnd_bez(p0,p1,p2,p3,12); _rt(bm,pts,[0.040-0.024*i/11 for i in range(12)],sides=8)
    # 侧枝与云片
    for bi,(bx,by,bz,r) in enumerate([(0.03,0.0,0.84,0.21),(-0.15,0.01,0.71,0.17),(0.20,-0.02,0.65,0.16),(-0.02,0.04,0.96,0.16)]):
        q0=Vector((cx+0.02,cy,zf+0.56)); q1=Vector((cx+bx,cy+by,zf+bz))
        _rt(bm,[q0,(q0+q1)*0.5+Vector((0.03,0,0.03)),q1],[0.026,0.018,0.012],sides=7)
        for k in range(3):
            a=2*math.pi*k/3+bi
            _ball(bm,(q1.x+math.cos(a)*r*0.55,q1.y+math.sin(a)*r*0.45,q1.z+0.045),r*0.62,9,(1.05,0.95,0.36))
        _ball(bm,(q1.x,q1.y,q1.z+0.085),r*0.62,9,(1.0,0.95,0.36))
    # 苔藓小点
    for k in range(7):
        a=k*1.7; _ball(bm,(cx+0.18*math.cos(a),cy+0.10*math.sin(a),zf+0.19),0.030,6,(1.3,1.0,0.5))

def birdcage_world(col,name,cx,cy,zf,ceil_dz=2.85):
    # 直接复用函数但通过临时偏移修正：将上面对象定位归零
    o=bpy.data.objects.get(name)
    if o: pass
    bm=bmesh.new(); ztop=zf+ceil_dz; zcage=ztop-0.24; h=0.45; R=0.19
    _cyl(bm,(cx,cy,ztop-0.22),(cx,cy,ztop+0.02),0.024,0.024,8)
    _cyl(bm,(cx,cy,ztop-0.22),(cx,cy,zcage+0.12),0.014,0.014,7)
    _ball(bm,(cx,cy,ztop-0.10),0.036,8)
    _cyl(bm,(cx,cy,zcage+0.06),(cx,cy,zcage+0.13),0.12,0.07,14)
    _cyl(bm,(cx,cy,zcage+0.13),(cx,cy,zcage+0.18),0.07,0.04,12)
    _ball(bm,(cx,cy,zcage+0.205),0.048,9)
    _cyl(bm,(cx,cy,zcage-0.02),(cx,cy,zcage+0.055),R,0.06,20)
    _cyl(bm,(cx,cy,zcage-h-0.055),(cx,cy,zcage-h),R*1.08,R,22)
    _cyl(bm,(cx,cy,zcage-h-0.085),(cx,cy,zcage-h-0.055),R*0.80,R*1.08,22)
    for k in range(24):
        a=2*math.pi*k/24; pts=[]
        for j in range(7):
            u=j/6; rr=R*(1.03-0.05*math.sin(math.pi*u))
            pts.append(Vector((cx+math.cos(a)*rr,cy+math.sin(a)*rr,zcage-h+u*h)))
        _rt(bm,pts,[0.0125]*7,sides=6)
    for u in (0.18,0.5,0.82):
        rr=R*(1.03-0.05*math.sin(math.pi*u))
        _rt(bm,[Vector((cx+math.cos(a)*rr,cy+math.sin(a)*rr,zcage-h+u*h)) for a in [2*math.pi*k/28 for k in range(29)]],[0.016]*29,sides=6)
    for sx in (-1,1):
        _cyl(bm,(cx+sx*0.08,cy+R*1.055,zcage-h+0.10),(cx+sx*0.08,cy+R*1.02,zcage-h+0.38),0.013,0.013,7)
    _cyl(bm,(cx-0.17,cy,zcage-h+0.23),(cx+0.17,cy,zcage-h+0.23),0.016,0.016,8)
    for sx in (-1,1):
        _cyl(bm,(cx+sx*0.27,cy,zcage-h+0.15),(cx+sx*0.27,cy,zcage-h+0.23),0.055,0.075,10)
        _cyl(bm,(cx+sx*0.27,cy,zcage-h+0.23),(cx+sx*0.27,cy,zcage-h+0.245),0.075,0.068,10)
    bz=zcage-h+0.27
    _ball(bm,(cx,cy,bz+0.06),0.072,10,(1.35,0.9,0.95))
    _ball(bm,(cx+0.075,cy,bz+0.12),0.045,9,(1.0,0.95,1.0))
    _cyl(bm,(cx+0.115,cy,bz+0.115),(cx+0.145,cy,bz+0.108),0.020,0.004,7)
    _ball(bm,(cx+0.085,cy+0.025,bz+0.135),0.011,6)
    _rt(bm,[Vector((cx-0.085,cy,bz+0.055)),Vector((cx-0.15,cy,bz+0.025)),Vector((cx-0.19,cy,bz-0.03))],[0.030,0.022,0.010],sides=6)
    _ball(bm,(cx-0.02,cy+0.055,bz+0.06),0.042,8,(1.0,0.40,0.95))
    _ball(bm,(cx-0.02,cy-0.055,bz+0.06),0.042,8,(1.0,0.40,0.95))
    finish(bm,col,name)

def curtains(col,name,cx,cy,ztop,side=1.6,drop=2.10,seed=1):
    """帷幔：门洞两侧束带垂幔+顶部横幔，褶裥立体、束带流苏。"""
    rng=random.Random(seed); bm=bmesh.new()
    # 帘杆与两端云头杆头，保证帷幔有承托
    _cyl(bm,(cx-side-0.28,cy,ztop+0.045),(cx+side+0.28,cy,ztop+0.045),0.032,0.032,12)
    for sx in (-1,1):
        _ball(bm,(cx+sx*(side+0.30),cy,ztop+0.045),0.055,9,(1.2,1.0,1.0))
        _ball(bm,(cx+sx*(side+0.34),cy,ztop+0.045),0.032,8)
    for sx in (-1,1):
        x0=cx+sx*side
        # 每侧 7 条波褶：从上宽圆弧收至束腰再散开
        for k in range(7):
            off=(k-3)*0.095
            pts=[]; rad=[]
            for j in range(11):
                u=j/10; z=ztop-drop*u
                # 上端宽、0.55处束紧、下端略散
                pinch=math.sin(math.pi*min(1,u*0.95))**1.4
                xx=x0+off*(1-0.60*pinch)+sx*0.02*pinch
                yy=cy+0.055*math.sin(k*1.2+u*2.4)+0.045*pinch*(0.5 if k%2 else -0.5)
                pts.append(Vector((xx,yy,z))); rad.append(0.044-0.012*abs(off)/0.3)
            _rt(bm,pts,rad,sides=7)
        # 顶部帘头
        for k in range(9):
            off=(k-4)*0.105
            _ball(bm,(x0+off,cy+0.04,ztop-0.01),0.070,8,(0.68,0.92,1.25))
            _ball(bm,(x0+off,cy+0.02,ztop-0.10),0.052,7,(0.9,0.75,0.95))
        # 束带与流苏
        ztie=ztop-drop*0.52
        _cyl(bm,(x0,cy-0.10,ztie),(x0,cy+0.095,ztie),0.046,0.046,12)
        _ball(bm,(x0+sx*0.10,cy+0.01,ztie),0.052,9)
        _cyl(bm,(x0+sx*0.10,cy+0.01,ztie-0.02),(x0+sx*0.10,cy+0.01,ztie-0.30),0.022,0.038,8)
        _cyl(bm,(x0+sx*0.10,cy+0.01,ztie-0.30),(x0+sx*0.10,cy+0.01,ztie-0.40),0.050,0.022,8)
    # 横幔：两道弧形垂弧与中心花结
    w=side*2+0.30
    for row,(zz,sag) in enumerate([(ztop-0.02,0.20),(ztop-0.30,0.16)]):
        for seg in range(18):
            t0=seg/18; t1=(seg+1)/18
            def pt(t): return Vector((cx-side-0.12+w*t,cy-0.05,zz-sag*math.sin(math.pi*t)))
            _cyl(bm,pt(t0),pt(t1),0.030,0.030,10)
            _ball(bm,pt((t0+t1)/2)+Vector((0,0,-0.06)),0.040,8,(0.75,0.72,1.15))
    _ball(bm,(cx,cy-0.07,ztop-0.28),0.095,10,(1.0,0.62,1.0))
    for k in range(8):
        a=2*math.pi*k/8
        _ball(bm,(cx+math.cos(a)*0.115,cy-0.07,ztop-0.28+math.sin(a)*0.115),0.040,7,(1.1,0.55,0.72))
    _cyl(bm,(cx,cy-0.07,ztop-0.40),(cx,cy-0.07,ztop-0.64),0.025,0.050,8)
    finish(bm,col,name)

def candle_cluster(bm,cx,cy,ztop,seed=1):
    """烛台一组：三足云纹座、立杆竹节、承盘、蜡烛与火焰形灯芯。"""
    rng=random.Random(seed)
    _cyl(bm,(cx,cy,ztop),(cx,cy,ztop+0.045),0.095,0.085,14)
    for k in range(3):
        a=2*math.pi*k/3+0.5
        _ball(bm,(cx+math.cos(a)*0.065,cy+math.sin(a)*0.065,ztop+0.018),0.042,8,(1.0,0.45,0.65))
    _cyl(bm,(cx,cy,ztop+0.045),(cx,cy,ztop+0.30),0.024,0.018,10)
    for zz in (0.12,0.20):
        _ball(bm,(cx,cy,ztop+zz),0.032,8,(1.0,1.0,0.65))
    _cyl(bm,(cx,cy,ztop+0.30),(cx,cy,ztop+0.335),0.032,0.082,14)
    _cyl(bm,(cx,cy,ztop+0.335),(cx,cy,ztop+0.36),0.082,0.072,14)
    _cyl(bm,(cx,cy,ztop+0.36),(cx,cy,ztop+0.52),0.036,0.030,10)
    _ball(bm,(cx,cy,ztop+0.56),0.038,8,(0.72,0.72,1.55))

def furnish_floor(col,floor,zf,seed):
    # 桌围：桌前沿 y≈10.19（F1），随层一致
    table_skirt_obj=f'V33_Tower_F{floor}_TableSkirt'; bm=bmesh.new()
    table_skirt(bm,-1.35+(floor-1)*(-0.08),10.19,zf+0.86,1.40,seed+floor); finish(bm,col,table_skirt_obj)
    # 桌上烛台一对
    bm=bmesh.new(); candle_cluster(bm,-1.78,10.58,zf+0.82,seed+floor*3); candle_cluster(bm,-0.92,10.58,zf+0.82,seed+floor*3+1); finish(bm,col,f'V33_Tower_F{floor}_Candlesticks')
    # 榻上坐垫两只 + 脚凳
    bm=bmesh.new(); cushion(bm,-5.95,11.44,zf+0.45,0.86,0.62,0.0,seed+floor); cushion(bm,-4.92,11.44,zf+0.45,0.86,0.62,0.0,seed+floor+5); finish(bm,col,f'V33_Tower_F{floor}_Cushions')
    bm=bmesh.new(); footstool(bm,-5.45,10.72,zf,0.86,0.44,0.27,0.0); finish(bm,col,f'V33_Tower_F{floor}_Footstool')
    # 卷轴缸放在书架旁
    bm=bmesh.new(); scroll_pot(bm,1.98,12.02,zf,seed+floor); finish(bm,col,f'V33_Tower_F{floor}_ScrollPot')
    # 瓶花插于 FloorVase 口上（保证与 v25 花瓶 z 对齐）
    bm=bmesh.new(); vase_flowers(bm,-6.31,12.60,zf+2.31,seed+floor,0.56); finish(bm,col,f'V33_Tower_F{floor}_VaseFlowers')
    # 盆景置书架东侧高几上（含小几）
    bm=bmesh.new(); _boxb(bm,2.15,11.05,zf+0.34,0.54,0.46,0.68,0,0.035); _boxb(bm,2.15,11.05,zf+0.71,0.62,0.54,0.055,0,0.025)
    bonsai(bm,2.15,11.05,zf+0.72,0.35*floor,seed+floor); finish(bm,col,f'V33_Tower_F{floor}_BonsaiStand')
    # 帷幔（入口内侧两侧；F1挂于一层长窗柱间，F2/F3同轴）
    curtains(col,f'V33_Tower_F{floor}_Curtains',0.0,1.62,{1:6.20,2:10.78,3:14.54}[floor],1.45,2.55,seed+floor)
    # 鸟笼：三层分别挂于西侧梁下不同位
    birdcage_world(col,f'V33_Tower_F{floor}_Birdcage',-7.05+0.35*floor,2.75+0.3*floor,zf,2.72)

def furnish_side_hall(col,tag,sgn,xoff,seed):
    # 配殿：桌面 y≈4.59 前沿，桌面高约 0.82 => floor z 2.01
    zf=2.01 if sgn<0 else 2.06
    cx_table = -19.25 if sgn<0 else 20.86
    cx_couch = -23.35 if sgn<0 else 17.65
    cx_vase = -24.22 if sgn<0 else 16.78
    cy_vase = 7.0
    # 桌围
    bm=bmesh.new(); table_skirt(bm,cx_table,4.59,zf+0.84,2.30,seed); finish(bm,col,f'V33_{tag}_TableSkirt')
    # 坐垫两只 + 脚凳
    bm=bmesh.new(); cushion(bm,cx_couch-0.25,5.84,zf+0.43,0.85,0.64,0.0,seed+1); cushion(bm,cx_couch+0.80,5.84,zf+0.43,0.85,0.64,0.0,seed+2); finish(bm,col,f'V33_{tag}_Cushions')
    bm=bmesh.new(); footstool(bm,cx_couch+0.27,5.05,zf,0.84,0.44,0.27,0.0); finish(bm,col,f'V33_{tag}_Footstool')
    # 卷轴缸在书架前侧
    bsx = -16.95 if sgn<0 else 24.05
    bm=bmesh.new(); scroll_pot(bm,bsx,6.12,zf,seed+3); finish(bm,col,f'V33_{tag}_ScrollPot')
    # 瓶花（FloorVase 顶 z4.32; 瓶口中心约 cy 7.0）
    bm=bmesh.new(); vase_flowers(bm,cx_vase,cy_vase,4.32,seed+4,0.58); finish(bm,col,f'V33_{tag}_VaseFlowers')
    # 盆景高几在书架另一侧
    bbx = -17.0 if sgn<0 else 24.0
    bm=bmesh.new(); _boxb(bm,bbx,5.15,zf+0.34,0.54,0.46,0.68,0,0.035); _boxb(bm,bbx,5.15,zf+0.71,0.62,0.54,0.055,0,0.025); bonsai(bm,bbx,5.15,zf+0.72,0.55*sgn,seed+5); finish(bm,col,f'V33_{tag}_BonsaiStand')
    # 入口内侧帷幔（配殿前檐 y≈0.45；左右对称）
    curtains(col,f'V33_{tag}_Curtains',(cx_table+cx_couch)/2,0.62,4.55,2.15,2.02,seed+6)
    # 鸟笼挂配殿前廊梁下
    birdcage_world(col,f'V33_{tag}_Birdcage',(cx_table+cx_couch)/2+sgn*2.2,2.45,zf,2.70)

def main():
    col=clean_col('Meta_UniFurnV33')
    for fl in (1,2,3):
        zf=3.28+(fl-1)*4.59
        furnish_floor(col,fl,zf,330+fl*10)
    furnish_side_hall(col,'ArchL',-1,0,360)
    furnish_side_hall(col,'ArchR',1,0,380)
    for o in col.all_objects:
        if o.type=='MESH':
            o.data.materials.clear(); o.data.materials.append(clay)
    bpy.ops.wm.save_mainfile()
    print('V33_DONE objects',len([o for o in col.all_objects if o.type=='MESH']),'verts',sum(len(o.data.vertices) for o in col.all_objects if o.type=='MESH'),round(time.time()-T0,1),flush=True)

if __name__=='__main__': main()
