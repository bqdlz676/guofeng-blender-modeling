# -*- coding: utf-8 -*-
"""v34 清单23水景补齐：沿浅岸与湖湾新增菖蒲丛（剑形叶/肉穗花序/根茎鞘）与挺水草丛，
补足荷叶睡莲芦苇之外的菖蒲、水生草丛层次与盛期密度。全 ClayGrey，不渲染，不做旧，可重复执行。"""
import bpy,bmesh,math,random,time,sys
from mathutils import Vector,Matrix
WHITE='/home/user/Doubao/chats/38454122521460994/guofeng-blender-modeling/projects/daguanyuan/white_model'
sys.path.insert(0,WHITE)
import extend_full_garden_details as d
from extend_full_garden_details import _cyl,_ball,_rt,finish,newcol,gz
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

def smooth_curve(p0,p1,p2,p3,n=7):
    out=[]
    for i in range(n):
        t=i/(n-1); u=1-t
        out.append(p0*u*u*u+p1*3*u*u*t+p2*3*u*t*t+p3*t*t*t)
    return out

def calamus_clump(bm,x,y,zb,seed,h=0.9):
    """菖蒲一丛：扇形剑叶 9~12 片（中脉/收尖/叶尖下弯），2 根肉穗花序（佛焰苞叶+密生小花苞），根基鞘。"""
    rng=random.Random(seed)
    nl=rng.randint(9,12)
    for k in range(nl):
        a=k*2.399+rng.uniform(-0.28,0.28); rr=rng.uniform(0.02,0.16)*((k%3)+1)/2
        hh=h*rng.uniform(0.58,1.05); lean=rng.uniform(0.22,0.50); wid=rng.uniform(0.020,0.032)
        p0=Vector((x+math.cos(a)*rr*0.3,y+math.sin(a)*rr*0.3,zb+0.015))
        p1=Vector((x+math.cos(a)*rr,y+math.sin(a)*rr,zb+hh*0.55))
        p2=Vector((x+math.cos(a)*(rr+lean*0.30),y+math.sin(a)*(rr+lean*0.30),zb+hh*0.66))
        p3=Vector((x+math.cos(a)*(rr+lean),y+math.sin(a)*(rr+lean),zb+hh*0.34))
        pts=smooth_curve(p0,p1,p2,p3,7)
        rad=[]
        for i in range(7):
            t=i/6; rad.append(wid*(1.0-0.82*t**1.4))
        _rt(bm,pts,rad,sides=6)
        # 叶片中脉与叶鞘基部
        if k<4:
            _cyl(bm,(p0.x,p0.y,zb),(p0.x+math.cos(a)*0.07,p0.y+math.sin(a)*0.07,zb+0.16),0.035,0.018,6)
    # 肉穗花序 2~3 枝
    for s in range(rng.randint(2,3)):
        a=s*2.2+rng.uniform(-0.4,0.4); hh=h*rng.uniform(0.78,1.08); lean=rng.uniform(0.08,0.20)
        base=Vector((x+math.cos(a)*0.035,y+math.sin(a)*0.035,zb+0.02))
        top=Vector((x+math.cos(a)*(0.05+lean),y+math.sin(a)*(0.05+lean),zb+hh))
        mid=Vector(((base.x+top.x)/2+math.cos(a)*0.04,(base.y+top.y)/2+math.sin(a)*0.04,zb+hh*0.62))
        _rt(bm,[base,mid,top],[0.014,0.012,0.008],sides=6)
        # 佛焰苞叶（花序基部剑叶状）
        bp0=mid-Vector((0,0,0.05)); bp3=top+Vector((math.cos(a)*0.10,math.sin(a)*0.10,0.03))
        _rt(bm,smooth_curve(bp0,mid,top,bp3,5),[0.018,0.016,0.012,0.008,0.005],sides=5)
        # 肉穗花序密生小花苞：沿上段螺旋排列
        for j in range(9):
            u=0.55+0.45*j/8; px=base.x+(top.x-base.x)*u; py=base.y+(top.y-base.y)*u; pz=base.z+(top.z-base.z)*u
            aa=j*2.4
            _ball(bm,(px+math.cos(aa)*0.022,py+math.sin(aa)*0.022,pz),0.017,6,(1.0,1.0,1.25))
        _ball(bm,(top.x,top.y,top.z+0.025),0.022,7,(0.85,0.85,1.35))
    # 根部小鳞茎团
    _ball(bm,(x,y,zb+0.03),0.10,8,(1.5,1.5,0.55))

def water_grass_clump(bm,x,y,zb,seed,h=0.42):
    """水生草丛：细叶莎草/水葱状，18~26 根弧线茎叶+少量小穗。"""
    rng=random.Random(seed); n=rng.randint(18,26)
    for k in range(n):
        a=k*2.399+rng.uniform(-0.5,0.5); rr=rng.uniform(0.02,0.22)
        hh=h*rng.uniform(0.5,1.15); lean=rng.uniform(0.10,0.32)
        p0=Vector((x+math.cos(a)*rr*0.25,y+math.sin(a)*rr*0.25,zb+0.005))
        p1=Vector((x+math.cos(a)*rr,y+math.sin(a)*rr,zb+hh*0.56))
        p2=Vector((x+math.cos(a)*(rr+lean*0.15),y+math.sin(a)*(rr+lean*0.15),zb+hh))
        p3=p2+Vector((math.cos(a)*lean*0.55,math.sin(a)*lean*0.55,-hh*0.10))
        pts=smooth_curve(p0,p1,p2,p3,5)
        _rt(bm,pts,[0.013,0.012,0.010,0.007,0.004],sides=5)
        if k%6==0:
            _ball(bm,(p2.x,p2.y,p2.z+0.018),0.028,6,(0.72,0.72,1.35))

def sample_sites():
    """扫描浅水/浅滩带并避开桥榭栈台核心区，按间距挑选菖蒲和草丛落点。"""
    bridges=[(-31.0,-29.0,5.2),(-34.0,-27.0,4.0),(-29.5,-31.0,4.0),(36.7,-25.0,4.4),(36.8,-27.0,3.6),(34.5,-29.5,3.0),(31.0,-22.0,3.0),(35.0,-38.0,2.4)]
    def free(x,y,c,fac=1.0):
        for bx,by,r in bridges:
            if (x-bx)**2+(y-by)**2 < (r*max(1.0,fac))**2: return False
        # 排除陆地建筑区：只放在湖区水岸或浅水
        if y>-14.2 and not (-38<x<39 and -14.0>y>-36): return False
        return True
    cal=[]; gr=[]
    for iy in range(0,44):
        for ix in range(0,86):
            x=-69.0+ix*1.62; y=-46.2+iy*0.72
            if not free(x,y,None,1.0): continue
            z=gz(x,y)
            if -0.27<=z<=-0.045:
                if all((x-a)**2+(y-b)**2>3.6**2 for a,b,_ in cal): cal.append((x,y,z))
            elif -0.04<z<=0.085 and -41.0<y<-17.0:
                if all((x-a)**2+(y-b)**2>2.8**2 for a,b,_ in gr): gr.append((x,y,z))
    # 限制数量并沿湖区均匀取样：排序后按步长抽稀
    rng=random.Random(3423); rng.shuffle(cal); rng.shuffle(gr)
    cal=cal[:42]; gr=gr[:32]
    # 再保证两两距离>2m
    def thin(lst,mind):
        out=[]
        for p in lst:
            if all((p[0]-q[0])**2+(p[1]-q[1])**2>=mind*mind for q in out): out.append(p)
        return out
    return thin(cal,2.1)[:34], thin(gr,1.8)[:26]

def main():
    col=clean_col('Meta_AquaticV34')
    cals,grs=sample_sites()
    for i,(x,y,z) in enumerate(cals):
        bm=bmesh.new(); zb=max(z,-0.22)+0.025
        calamus_clump(bm,x,y,zb,3400+i,0.86+0.05*(i%4)); finish(bm,col,f'Aq34_Calamus_{i:02d}')
    for i,(x,y,z) in enumerate(grs):
        bm=bmesh.new(); zb=max(z,-0.12)+0.015
        water_grass_clump(bm,x,y,zb,3500+i,0.36+0.035*(i%5)); finish(bm,col,f'Aq34_WaterGrass_{i:02d}')
    # 补充几丛近景可读的菖蒲于沁芳亭桥南北两岸与藕香榭曲桥边（确保岸线层次）
    extra=[(-40.2,-22.8),(-38.6,-22.7),(-26.7,-22.7),(-23.2,-23.0),(31.0,-22.6),(28.4,-23.2),(32.0,-19.4)]
    st=0
    for i,(x,y) in enumerate(extra):
        z=gz(x,y)
        if z>0.12 or z<-0.5: continue
        bm=bmesh.new(); calamus_clump(bm,x,y,max(z,-0.16)+0.025,3600+i,0.95)
        finish(bm,col,f'Aq34_ShoreCalamus_{st:02d}'); st+=1
    for o in col.all_objects:
        if o.type=='MESH':
            o.data.materials.clear(); o.data.materials.append(clay)
    bpy.ops.wm.save_mainfile()
    print('V34_DONE calamus',len(cals),'grass',len(grs),'extra',st,'verts',sum(len(o.data.vertices) for o in col.all_objects if o.type=='MESH'),round(time.time()-T0,1),flush=True)

if __name__=='__main__': main()
