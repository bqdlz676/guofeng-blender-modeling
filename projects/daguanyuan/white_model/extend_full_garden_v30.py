# -*- coding: utf-8 -*-
"""v30 清单补齐（六）：正门门房值房（清单36）。
把原来两个 0.76m 高的占位盒子换成两间可用的小门房：抬板地面、木柱木楣、下槛墙、上棂格窗、
内开木门、无字木牌位/门帘、瓦顶，室内配值房案椅书册茶具与门房条凳、灯、水火棍、铜锣。
只 ClayGrey；不渲染；不做旧；可重复执行。
"""
import bpy,bmesh,math,time,sys
from mathutils import Vector,Matrix
ROOT='/home/user/Doubao/chats/38454122521460994/blender-daguanyuan'
WHITE='/home/user/Doubao/chats/38454122521460994/guofeng-blender-modeling/projects/daguanyuan/white_model'
sys.path.insert(0,WHITE)
from extend_full_garden_details import _boxb,_boxm,_cyl,_ball as _ball0,finish,newcol
def _ball(bm,*a):
    if a and not hasattr(a[0],'__len__'):
        x,y,z,r=a[0],a[1],a[2],a[3]; seg=a[4] if len(a)>4 else 10; sc=a[5] if len(a)>5 else (1,1,1)
        return _ball0(bm,(x,y,z),r,seg,sc)
    return _ball0(bm,*a)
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

def lattice_window(bm,x,y,z0,w,h,axis='x',depth=0.045):
    # 棂格窗：外框 + 步步锦棂条，axis 为窗面朝向（x 表示平面 y-z）
    if axis=='x':
        # 外框
        for sy in (-1,1): _boxb(bm,x,y+sy*w/2,z0+h/2,.055,.06,h+.10,0,.012)
        for sz in (-1,1): _boxb(bm,x,y,z0+h/2+sz*h/2,.055,w+.10,.06,0,.012)
        _boxb(bm,x,y,z0+h/2,.025,w-.06,h-.06,0,.004)
        # 步步锦
        for k in range(4):
            yy=y-w/2+.10+k*(w-.20)/3
            _boxb(bm,x-.02,yy,z0+h/2,.035,.035,h-.12,0,.006)
        for k in range(3):
            zz=z0+.10+k*(h-.20)/2
            _boxb(bm,x-.02,y,zz,.035,w-.12,.035,0,.006)
        # 回纹小角花
        for sy in (-1,1):
            for sz in (-1,1):
                yy=y+sy*(w/2-.20); zz=z0+h/2+sz*(h/2-.20)
                _boxb(bm,x-.03,yy,zz,.03,.20,.03,0,.005); _boxb(bm,x-.03,yy+sy*.07,zz,.03,.025,.24,0,.005)
    else:
        for sx in (-1,1): _boxb(bm,x+sx*w/2,y,z0+h/2,.06,.055,h+.10,0,.012)
        for sz in (-1,1): _boxb(bm,x,y,z0+h/2+sz*h/2,w+.10,.055,.06,0,.012)
        _boxb(bm,x,y,z0+h/2,.025,w-.06,h-.06,0,.004)
        for k in range(4):
            xx=x-w/2+.10+k*(w-.20)/3
            _boxb(bm,xx,y,z0+h/2,.035,.05,h-.12,0,.006)
        for k in range(3):
            zz=z0+.10+k*(h-.20)/2
            _boxb(bm,x,y,zz,w-.12,.05,.035,0,.006)
    # 上方横披小格（无字）
    if axis=='y':
        _boxb(bm,x,y,z0+h+.16,w-.02,.05,.30,0,.012)
        for k in range(5):
            xx=x-w/2+.09+k*(w-.18)/4
            _boxb(bm,xx,y,z0+h+.16,.03,.05,.26,0,.004)
    if axis=='x':
        _boxb(bm,x,y,z0+h+.16,.05,w-.02,.30,0,.012)
        for k in range(5):
            yy=y-w/2+.09+k*(w-.18)/4
            _boxb(bm,x-.03,yy,z0+h+.16,.03,.03,.26,0,.004)

def build_room(col,name,cx,cy,floor,kind='duty'):
    bm=bmesh.new()
    w,d=2.20,1.50   # x 宽（东西进深），y 面阔
    z0=floor+0.02
    # 抬板地面与石柱础
    _boxb(bm,cx,cy,z0+.06,w+.20,d+.20,.12,0,.025)
    for sx in (-1,1):
        for sy in (-1,1):
            px=cx+sx*(w/2-.10); py=cy+sy*(d/2-.10)
            _boxb(bm,px,py,z0+.15,.28,.28,.12,0,.04)
            _cyl(bm,(px,py,z0+.18),(px,py,z0+2.18),.085,.075,10)
    # 柱顶额枋、平板枋
    for sy in (-1,1): _boxb(bm,cx,cy+sy*(d/2-.10),z0+2.12,w+.16,.12,.17,0,.025)
    for sx in (-1,1): _boxb(bm,cx+sx*(w/2-.10),cy,z0+2.12,.12,d+.16,.17,0,.025)
    top=z0+2.13
    # 槛墙（南、北、西三面）+ 上部棂窗；东面朝院内开门窗
    def wall_panel(x0,y0,x1,y1,zlo,zhi,th=.12):
        mx=(x0+x1)/2; my=(y0+y1)/2; ln=math.hypot(x1-x0,y1-y0); ang=math.atan2(y1-y0,x1-x0)
        _boxb(bm,mx,my,(zlo+zhi)/2,ln,th,zhi-zlo,ang,.025)
    # 下槛砖墙 0.86m
    wall_panel(cx-w/2,cy-d/2,cx-w/2,cy+d/2,z0+.10,z0+.95)   # 西
    wall_panel(cx-w/2,cy-d/2,cx+w/2,cy-d/2,z0+.10,z0+.95)   # 南
    wall_panel(cx-w/2,cy+d/2,cx+w/2,cy+d/2,z0+.10,z0+.95)   # 北
    # 槛墙压面和裙肩线脚
    _boxb(bm,cx-w/2,cy,z0+.97,.14,d,.07,0,.015)
    _boxb(bm,cx,cy-d/2,z0+.97,w,.14,.07,0,.015)
    _boxb(bm,cx,cy+d/2,z0+.97,w,.14,.07,0,.015)
    # 上棂窗：三面
    lattice_window(bm,cx-w/2,cy,z0+1.02,d-.34,0.98,axis='x')
    lattice_window(bm,cx,cy-d/2,z0+1.02,w-.34,0.98,axis='y')
    # 北墙实板（值房靠北可挂衣/靠放），南墙做窗
    wall_panel(cx-w/2,cy+d/2,cx+w/2,cy+d/2,z0+1.02,z0+2.06,.09)
    # 东立面：两侧短窗 + 中央门洞（门宽0.72）
    door_w=.72
    # 门框
    for sy in (-1,1): _boxb(bm,cx+w/2,cy+sy*door_w/2,z0+1.12,.14,.10,2.02,0,.02)
    _boxb(bm,cx+w/2,cy,z0+2.09,.16,door_w+.20,.13,0,.02)
    _boxb(bm,cx+w/2,cy,z0+.06,.16,door_w+.16,.08,0,.02)
    # 门扇：内开 65°，格心裙板
    hinge=Vector((cx+w/2-.02,cy-door_w/2+.04,z0+.10))
    ang=math.radians(58)
    # 门扇局部：沿 y 方向宽 .72，高1.9，厚 .04；绕 z 转 -ang 向室内
    R=Matrix.Translation(hinge)@Matrix.Rotation(ang,4,'Z')
    _boxm(bm,(0,0,0),(.05,.72,1.88),R@Matrix.Translation((0,.36,1.0)),.015)
    for k in range(3):
        _boxm(bm,(0,0,0),(.06,.015,1.60),R@Matrix.Translation((0,.16+.20*k,.98)),.004)
    for k in range(4):
        _boxm(bm,(0,0,0),(.06,.58,.015),R@Matrix.Translation((0,.36,.38+.30*k)),.004)
    _boxm(bm,(0,0,0),(.06,.56,.36),R@Matrix.Translation((0,.36,.32)),.015)
    _ball(bm,(hinge.x+.05,hinge.y+.55,z0+1.05),.04,8,(.7,1,1))
    # 门两侧上棂格小窗
    for sy in (-1,1):
        # 用竖框加棂条（沿 y 窄窗）
        wy=cy+sy*(door_w/2+.34)
        for sz in (-1,1): _boxb(bm,cx+w/2,wy,z0+1.02+0.98/2+sz*.49,.06,.42,.055,0,.012)
        for sx in (-1,1): _boxb(bm,cx+w/2,wy+sx*.19,z0+1.51,.06,.05,.98,0,.012)
        for k in range(2): _boxb(bm,cx+w/2,wy-.09+.18*k,z0+1.51,.035,.03,.90,0,.006)
        for k in range(3): _boxb(bm,cx+w/2-.02,wy,z0+1.18+.28*k,.035,.34,.03,0,.006)
    # 无字门帘杆与半卷竹帘
    _cyl(bm,(cx+w/2+.09,cy-door_w/2-.08,z0+2.02),(cx+w/2+.09,cy+door_w/2+.08,z0+2.02),.018,.018,8)
    for k in range(9):
        yy=cy-door_w/2+.04+k*(door_w-.08)/8
        _cyl(bm,(cx+w/2+.09,yy,z0+1.96),(cx+w/2+.09,yy,z0+1.60),.010,.010,5)
    # 小瓦顶：双坡卷棚感（两段折坡+瓦垄），落在四柱之上，低于门屋额枋
    roof_z=top+.03
    for side in (-1,1):
        # 屋面两坡：从屋脊 y=cy 到檐口 y=cy±(d/2+.34)
        eave=cy+side*(d/2+.34); ridge=cy+side*.12
        # 椽板
        M=Matrix.Translation((cx,(eave+ridge)/2,roof_z+.22))@Matrix.Rotation(-side*.34,4,'X')
        _boxm(bm,(0,0,0),(w+.66,abs(eave-ridge)+.03,.07),M,.02)
        # 瓦垄顺坡
        for k in range(11):
            xx=cx-w/2-.27+k*(w+.54)/10
            _cyl(bm,(xx,ridge,roof_z+.38),(xx,eave,roof_z+.055),.048,.042,8)
        # 檐口封檐板与瓦当
        _boxm(bm,(0,0,0),(w+.70,.06,.10),Matrix.Translation((cx,eave,roof_z+.055)),.015)
        for k in range(6):
            xx=cx-w/2-.24+k*(w+.48)/5
            _cyl(bm,(xx,eave,roof_z+.05),(xx,eave+side*.045,roof_z+.05),.070,.066,10)
    # 屋脊
    _boxb(bm,cx,cy,roof_z+.41,w+.72,.16,.15,0,.035)
    for sx in (-1,1): _ball(bm,(cx+sx*(w/2+.36),cy,roof_z+.47),.09,9,(1,1,1.25))
    # 山墙封板（东西山面尖）
    for sx in (-1,1):
        _boxm(bm,(0,0,0),(.06,d+.08,.90),Matrix.Translation((cx+sx*(w/2+.02),cy,roof_z+.02)),.02)

    # ---------------- 室内陈设 ----------------
    # 值房：条纹小案靠西墙、圈椅、帐册、笔砚、茶具、烛台、条凳、被褥卷、灯
    # 门房：交椅、长凳、水火棍、铜锣、水桶、雨伞/蓑衣、火盆
    if kind=='duty':
        b.table(bm,cx-.55,cy+.10,z0+.02,0.72,1.02,.76,.06,math.radians(90))
        b.chair(bm,cx-.12,cy+.10,z0+.02,math.radians(-90),back=1.02)
        # 案上：三本册子、笔筒、砚台、茶壶茶杯、烛台
        b.bookstack(bm,cx-.55,cy+.36,z0+.80,4,math.radians(90))
        b.bookstack(bm,cx-.55,cy+.05,z0+.80,3,math.radians(86))
        b.brushpot(bm,cx-.55,cy-.22,z0+.80,4); b.inkstone(bm,cx-.50,cy-.36,z0+.80,0.02)
        b.lathe(bm,cx-.63,cy+.10,z0+.80,[(0.06,0),(0.10,0.045),(0.095,0.13),(0.065,0.16),(0.04,0.19)],12)
        _cyl(bm,(cx-.67,cy+.10,z0+.90),(cx-.50,cy+.10,z0+.95),.02,.015,7)
        for k in range(2):
            b.lathe(bm,cx-.55,cy-.05+.20*k,z0+.80,[(0.028,0),(0.048,0.028),(0.042,0.066)],9,False)
        b.candlestick(bm,cx-.55,cy+.55,z0+.80,.32)
        # 条凳与行囊被卷
        b.stool(bm,cx+.42,cy+.66,z0+.02,.44,.40)
        _boxb(bm,cx+.42,cy+.66,z0+.48,.34,.58,.13,0,.05)
        _ball(bm,cx+.42,cy+.94,z0+.53,.11,10,(1.4,.85,.9))
        # 洗手盆架
        px,py=cx+.55,cy-.70
        for sx in (-1,1):
            for sy in (-1,1): _cyl(bm,(px+sx*.18,py+sy*.16,z0+.02),(px+sx*.18,py+sy*.16,z0+.82),.022,.02,7)
        b.lathe(bm,px,py,z0+.56,[(0.17,0),(0.24,0.07),(0.21,0.24),(0.25,0.27)],16,False)
        _boxb(bm,px,py,z0+.80,.42,.36,.04,0,.012)
        # 墙上挂小木牌（无字）
        _boxb(bm,cx+.02,cy+d/2-.05,z0+1.52,.42,.045,.58,0,.02)
    else:
        # 门房：长凳、交椅、水火棍架、铜锣、雨具、火盆
        b.stool(bm,cx+.25,cy+.45,z0+.02,.46,.42)
        b.stool(bm,cx+.25,cy+.0,z0+.02,.46,.42)
        b.chair(bm,cx-.15,cy-.25,z0+.02,math.radians(-70),back=1.04)
        # 水火棍四根靠北墙
        for k in range(4):
            px=cx-.7+k*.15; _cyl(bm,(px,cy+d/2-.18,z0+.05),(px+.02,cy+d/2-.25,z0+1.75),.035,.03,8)
            _boxb(bm,px+.02,cy+d/2-.25,z0+1.78,.07,.07,.20,0,.015)
        # 铜锣架
        gx,gy=cx-.65,cy-.45
        for sx in (-1,1): _cyl(bm,(gx+sx*.28,gy,z0+.02),(gx+sx*.28,gy,z0+1.35),.035,.03,8)
        _boxb(bm,gx,gy,z0+1.38,.68,.08,.08,0,.02)
        _cyl(bm,(gx,gy+.05,z0+1.05),(gx,gy+.11,z0+1.05),.30,.31,24)
        _cyl(bm,(gx,gy+.11,z0+1.05),(gx,gy+.135,z0+1.05),.24,.24,24)
        _ball(bm,(gx,gy+.16,z0+1.05),.07,10,(1,0.55,1))
        # 雨具桶：雨伞三把、蓑衣、水桶
        tx,ty=cx+.75,cy+.55
        b.lathe(bm,tx,ty,z0+.02,[(0.15,0),(0.18,0.05),(0.17,0.42),(0.20,0.46),(0.18,0.48)],16,False)
        for k in range(3):
            _cyl(bm,(tx+.05*(k-1),ty,z0+.10),(tx+.11*(k-1),ty+.04,z0+1.02),.02,.015,7)
            _ball(bm,(tx+.01*(k-1),ty+.02,z0+.98),.07,9,(0.65,1.0,2.2))
        _boxb(bm,tx-.02,ty,z0+.42,.30,.30,.28,0,.08)
        # 火盆
        fx,fy=cx-.45,cy+.40
        b.lathe(bm,fx,fy,z0+.02,[(0.24,0),(0.30,0.05),(0.27,0.20),(0.31,0.24)],20,False)
        for k in range(8):
            a=k*2.3; rr=.10+.06*(k%3); _ball(bm,(fx+math.cos(a)*rr,fy+math.sin(a)*rr,z0+.22),.045,8,(1,1,.8))
        for k in range(3):
            a=k*2.1; _cyl(bm,(fx+math.cos(a)*.20,fy+math.sin(a)*.20,z0+.02),(fx+math.cos(a)*.16,fy+math.sin(a)*.16,z0+.20),.03,.025,7)
    # 门前踏级石与门灯
    for k in range(2): _boxb(bm,cx+w/2+.18+.22*k,cy,z0+.06-.06*k,.30,.92,.12-.06*k,0,.02)
    # 檐下小灯笼
    b.hanging_lantern(bm,cx+w/2+.30,cy+.55,z0+2.02,.40,.26,.26)
    finish(bm,col,name)

def main():
    col=clean_col('Meta_GateRoomsV30')
    for nm in ('Entry_GateRoom_N','Entry_GateRoom_S'):
        o=bpy.data.objects.get(nm)
        if o: bpy.data.objects.remove(o,do_unlink=True)
    build_room(col,'Entry_DutyRoom_N',-61.65,-10.18,3.82,'duty')
    build_room(col,'Entry_GateRoom_S',-61.65,-15.02,3.82,'gate')
    clay=bpy.data.materials.get('ClayGrey')
    for o in bpy.context.scene.objects:
        if o.type=='MESH':
            if len(o.material_slots)==0: o.data.materials.append(clay)
            for slot in o.material_slots:
                if slot.material!=clay: slot.material=clay
    bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/daguanyuan_full_white.blend')
    print('V30_SAVED t=%.1f'%(time.time()-T0),flush=True)

if __name__=='__main__': main()