# -*- coding: utf-8 -*-
"""v32 清单54铺装收口：七院冰裂铺装外圈补散水过渡砖带与错缝条石路缘石，
并补回 v25 build_apron 四条零长度空边导致的缺失散水。全 ClayGrey，不渲染，不做旧，可重复执行。"""
import bpy,bmesh,math,random,time,sys
from mathutils import Vector,Matrix
WHITE='/home/user/Doubao/chats/38454122521460994/guofeng-blender-modeling/projects/daguanyuan/white_model'
sys.path.insert(0,WHITE)
import extend_full_garden_details as d
from extend_full_garden_details import _boxb,finish,newcol,gz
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

def seg_boxes(bm,site,rot,ax,ay,bx,by,width,thick,length=0.44,top=0.050,seed=1,rngjit=0.10,joint=0.018):
    """沿站点局部直线 ax,ay->bx,by 铺错缝条石/砖：逐块独立盒体，长度与端缝轻微自然变化。"""
    rng=random.Random(seed); dx=bx-ax; dy=by-ay; L=math.hypot(dx,dy)
    if L<0.05: return
    ux,uy=dx/L,dy/L; ang=math.atan2(uy,ux); t=0.0; k=0
    while t<L-0.05:
        ln=min(length*(1+rng.uniform(-rngjit,rngjit)),L-t)
        if L-t-ln<0.18: ln=L-t
        tc=t+ln*0.5; lx=ax+ux*tc; ly=ay+uy*tc
        wx,wy=d.P(site,lx,ly); zt=gz(wx,wy)+top+rng.uniform(-0.007,0.004)
        _boxb(bm,wx,wy,zt-thick*0.5,max(0.08,ln-joint),width+rng.uniform(-0.015,0.015),thick,ang,0.012)
        t+=ln; k+=1

def build_edging(col):
    # (site, cx, cy, w, h, seed) 与前 v29 冰裂铺装完全同参数；条石路缘比砖带再外扩 0.10m
    jobs=[
        ('QS','qiushuang',0.0,-5.15,5.2,1.95,291),
        ('XX','xiaoxiang',0.0,-4.20,5.0,1.70,293),
        ('YH','yihong',0.0,-3.45,5.4,1.75,295),
        ('HW','hengwu',0.0,-3.30,5.2,1.70,297),
        ('DX','daoxiang',0.0,-3.50,4.8,1.70,299),
        ('NX','nuanxiang',0.0,-3.20,3.8,1.30,300),
        ('LC','longcui',0.0,-4.50,4.2,1.50,301),
    ]
    for tag,site,cx,cy,w,h,seed in jobs:
        rot=d.RZ(site); bm=bmesh.new()
        # 1) 散水过渡带：细砖双排错缝，宽 0.42，沿四边外包（上下含转角，左右不重叠）
        bw=0.20
        for row in (0,1):
            off=0.05+bw*0.5+row*bw
            for s in (-1,1):
                y=cy+s*(h/2+off)
                seg_boxes(bm,site,rot,cx-w/2-0.46,y,cx+w/2+0.46,y,bw-0.012,0.055,0.41,0.043,seed+row*7+(s+2)*3,0.09)
                x=cx+s*(w/2+off)
                seg_boxes(bm,site,rot,x,cy-h/2+0.02,x,cy+h/2-0.02,bw-0.012,0.055,0.41,0.043,seed+50+row*7+(s+2)*3,0.09)
        # 2) 错缝条石路缘石：宽 0.22，顶高 0.095，长 0.46~0.68 自然变化，转角连续
        kw=0.22; koff=0.47+kw*0.5
        for s in (-1,1):
            y=cy+s*(h/2+koff)
            seg_boxes(bm,site,rot,cx-w/2-0.58,y,cx+w/2+0.58,y,kw,0.12,0.58,0.095,seed+100+(s+2)*5,0.16,0.020)
            x=cx+s*(w/2+koff)
            seg_boxes(bm,site,rot,x,cy-h/2-0.02,x,cy+h/2+0.02,kw,0.12,0.58,0.095,seed+200+(s+2)*5,0.16,0.020)
        finish(bm,col,f'Pv32_{tag}_ApronKerb')
        print('V32_EDGE',tag,'verts',len(bpy.data.objects[f'Pv32_{tag}_ApronKerb'].data.vertices),flush=True)

def build_missing_aprons(col):
    # v25 build_apron 东西向两边因四点重复产生零顶点对象；v32 用非退化四边重新补齐三院散水。
    for site,tag,hx,y0,y1 in [('yihong','YH',11.45,-4.2,9.2),('hengwu','HW',7.65,-4.8,7.9),('daoxiang','DX',4.4,-0.45,1.45)]:
        for x in (-hx,hx):
            # 东西各一条，沿南北起伏贴地
            bm=bmesh.new(); n=max(2,int(abs(y1-y0)/0.42))
            for k in range(n):
                ya=y0+(y1-y0)*k/n; yb=y0+(y1-y0)*(k+1)/n; ym=(ya+yb)*0.5
                wx,wy=d.P(site,x,ym); zt=gz(wx,wy)+0.058
                _boxb(bm,wx,wy,zt-0.03,0.50,abs(yb-ya)-0.018,0.06,d.RZ(site),0.012)
            finish(bm,col,f'Pv32_Apron_{tag}_{"W" if x<0 else "E"}')
    print('V32_APRON done',round(time.time()-T0,1),flush=True)

def main():
    col=clean_col('Meta_PavingV32')
    build_edging(col)
    build_missing_aprons(col)
    for o in col.all_objects:
        if o.type=='MESH':
            o.data.materials.clear(); o.data.materials.append(clay)
    bpy.ops.wm.save_mainfile()
    print('V32_DONE objects',len([o for o in col.all_objects if o.type=='MESH']),round(time.time()-T0,1),flush=True)

if __name__=='__main__': main()
