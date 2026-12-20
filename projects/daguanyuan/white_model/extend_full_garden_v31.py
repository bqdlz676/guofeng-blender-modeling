# -*- coding: utf-8 -*-
"""v31 清单补齐（七）：五座分院园门/夹道门的门洞统一收口（清单51）。
对 v24 的 build_garden_gate 四座砖木门补：石木门槛、四枚六角门簪、门扇裙板/绦环板、门钉、
铺首衔环；对稻香村木门补原木门槛、门簪木楔与门闩横木。只 ClayGrey；不渲染；可重复执行。
"""
import bpy,bmesh,math,time,sys
from mathutils import Vector,Matrix
ROOT='/home/user/Doubao/chats/38454122521460994/blender-daguanyuan'
WHITE='/home/user/Doubao/chats/38454122521460994/guofeng-blender-modeling/projects/daguanyuan/white_model'
sys.path.insert(0,WHITE)
from extend_full_garden_details import _boxb,_boxm,_cyl,_ball as _ball0,finish,newcol,gz
from garden_sites import SITES,P,RZ
COL=None
T0=time.time(); mainroot=bpy.data.collections.get('FullGarden') or bpy.context.scene.collection

def _ball(bm,*a):
    if a and not hasattr(a[0],'__len__'):
        x,y,z,r=a[0],a[1],a[2],a[3]; seg=a[4] if len(a)>4 else 10; sc=a[5] if len(a)>5 else (1,1,1)
        return _ball0(bm,(x,y,z),r,seg,sc)
    return _ball0(bm,*a)

def clean_col(name):
    def purge(c):
        for ch in list(c.children): purge(ch)
        for o in list(c.all_objects):
            if o.name in bpy.data.objects: bpy.data.objects.remove(o,do_unlink=True)
        if c.name in bpy.data.collections: bpy.data.collections.remove(c)
    c=bpy.data.collections.get(name)
    if c: purge(c)
    return newcol(name,mainroot)

def torus(bm,center,basis_x,basis_y,basis_n,R,r,seg=20,sub=8):
    c=Vector(center)
    for i in range(seg):
        a0=2*math.pi*i/seg; a1=2*math.pi*(i+1)/seg
        for k in range(sub):
            b0=2*math.pi*k/sub; b1=2*math.pi*(k+1)/sub
            def pt(a,b):
                return c + basis_x*(R*math.cos(a)+r*math.cos(b)*math.cos(a)) + basis_y*(R*math.sin(a)+r*math.cos(b)*math.sin(a)) + basis_n*(r*math.sin(b))
            _cyl(bm,pt(a0,b0),pt(a1,b1),r*.7,r*.7,5,False)

def nonrustic(name,site,lx,ly,width,extra_rot=0.0):
    gx,gy=P(site,lx,ly); rot=RZ(site)+extra_rot; base=gz(gx,gy)
    bm=bmesh.new()
    # 门槛：加高木石槛（中间略磨圆，铜包角）
    _boxb(bm,0,0,0.21,width-0.10,0.17,0.15,0,0.03)
    for sx in (-1,1): _boxb(bm,sx*(width/2-0.11),0,0.21,0.12,0.20,0.17,0,0.025)
    # 门簪四枚
    for k in range(4):
        px=(-0.34+k*0.226)*width
        zz=2.56
        _cyl(bm,(px,-0.12,zz),(px,-0.30,zz),.085,.075,6)
        _cyl(bm,(px,-0.30,zz),(px,-0.35,zz),.105,.095,6)
        for j in range(6):
            a=j*math.pi/3
            _ball(bm,(px+math.cos(a)*.075,-.37,zz+math.sin(a)*.075),.030,8)
        _ball(bm,(px,-.385,zz),.034,8)
    # 两扇门
    for sgn in (-1,1):
        hinge=Vector((sgn*(width/2-0.02),0.12,0.18)); ang=(-1 if sgn>0 else 1)*math.radians(68)
        Rm=Matrix.Rotation(ang,4,'Z'); pw=width/2-0.06
        def gp(u,v=0.0,w=0.0): return hinge+Rm@Vector((-sgn*u,v,w))
        ex=Rm@Vector((-sgn,0,0)); ez=Vector((0,0,1)); en=Rm@Vector((0,1,0))
        # 裙板（下）与绦环板（上），中层留棂格
        _boxm(bm,(0,0,0),(pw-.12,0.042,0.24),Matrix.Translation(gp(pw/2,0,0.31))@Rm,0.012)
        _boxm(bm,(0,0,0),(pw-.12,0.042,0.30),Matrix.Translation(gp(pw/2,0,1.55))@Rm,0.012)
        # 裙板浮雕小云纹/花心
        for zc in (0.31,1.55):
            _ball(bm,gp(pw/2,-0.04,zc),0.065,10,(1.0,0.35,1.0))
            for j in range(4):
                a=j*math.pi/2+.4
                _ball(bm,gp(pw/2+math.cos(a)*.11,-0.035,zc+math.sin(a)*.06),.032,8,(1.2,.35,.8))
        # 门钉：上下横档各 4 枚，面板四角各 1 枚
        for zz,uu in [(0.085,None),(2.065,None),(0.205,None),(0.425,None),(1.425,None),(1.675,None)]:
            if uu is None:
                for k in range(4):
                    u=(0.14+k*(pw-0.28)/3)
                    _ball(bm,gp(u,-0.045,zz),.033,8,(.55,1.0,1.0))
        # 铺首衔环：外侧面
        c0=gp(pw*0.5,-0.060,1.07)
        nout=-en
        _cyl(bm,c0+en*.03,c0+nout*.045,.105,.085,14)
        for j in range(8):
            a=j*math.pi/4+.2
            _ball(bm,c0+nout*.03+ex*(math.cos(a)*.115)+ez*(math.sin(a)*.115),.036,8,(1,1,1))
        _ball(bm,c0+nout*.06,.055,10)
        # 圆环
        rc=c0+nout*.075-ez*.11
        torus(bm,rc,ex,ez,nout,.090,.022,20,8)
        # 门轴铜箍
        for zz in (0.42,1.96):
            _cyl(bm,gp(.055,0,zz)-ez*.03,gp(.055,0,zz)+ez*.03,.070,.070,10)
    finish(bm,COL,name+'_Hardware',loc=(gx,gy),rot=rot,elev=base)

def rustic(name,site,lx,ly,width,extra_rot=0.0):
    gx,gy=P(site,lx,ly); rot=RZ(site)+extra_rot; base=gz(gx,gy)
    bm=bmesh.new()
    # 原木门槛
    _cyl(bm,(-(width/2-.12),0,0.21),((width/2-.12),0,0.21),.105,.095,12)
    for sx in (-1,1): _cyl(bm,(sx*(width/2-.02),0,0.05),(sx*(width/2-.02),0,0.38),.13,.12,10)
    # 门簪木楔四枚
    for k in range(4):
        px=(-0.34+k*0.226)*width
        _cyl(bm,(px,-0.08,2.25),(px,-0.28,2.25),.065,.055,7)
        _ball(bm,(px,-.30,2.25),.065,9,(1,0.85,0.9))
    # 门闩横木与木插销
    _boxb(bm,0,-0.16,1.12,width-.34,.10,.13,0,.035)
    for sx in (-1,1):
        _boxb(bm,sx*(width/2-.26),-0.20,1.12,.14,.16,.20,0,.025)
        _cyl(bm,(sx*(width/2-.26),-.20,1.28),(sx*(width/2-.26),-.20,1.45),.022,.02,7)
    # 木门板局部补强横档（下/上）
    for sgn in (-1,1):
        for zz in (0.48,1.55):
            _cyl(bm,(sgn*(0.22),0.06,zz),(sgn*(width/2-.12),0.22,zz+.05),.028,.026,7)
    finish(bm,COL,name+'_Hardware',loc=(gx,gy),rot=rot,elev=base)

def main():
    global COL
    col=clean_col('Meta_GateHardwareV31'); COL=col
    nonrustic('Gate_Yihong_S','yihong',0,-11.5,3.0,0.0)
    nonrustic('Gate_Yihong_E','yihong',18.5,3.2,2.4,math.pi/2)
    nonrustic('Gate_Hengwu_S','hengwu',0,-9.8,2.9,0.0)
    nonrustic('Gate_Hengwu_E','hengwu',15.5,-3.5,2.4,math.pi/2)
    rustic('Gate_Daoxiang_S','daoxiang',0,-6.0,2.4,0.0)
    clay=bpy.data.materials.get('ClayGrey')
    for o in bpy.context.scene.objects:
        if o.type=='MESH':
            if len(o.material_slots)==0: o.data.materials.append(clay)
            for slot in o.material_slots:
                if slot.material!=clay: slot.material=clay
    bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/daguanyuan_full_white.blend')
    print('V31_SAVED t=%.1f'%(time.time()-T0),flush=True)

if __name__=='__main__': main()