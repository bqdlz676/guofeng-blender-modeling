"""v84 御路丹陛浮雕不合理要素清理（替换 v83，补 v54 第35条）。
   问题（v82 实拍）：龙身像竹节梯、龙首像虫（球眼+直天线角+细管肢）、云纹像铁丝螺旋、浪头单薄、山崖像平三角板、边框素。
   重做（同 2.38x10.14m 板位 z0.478）：厚浮雕体量——饱满龙身 12 棱圆脊 + 重叠鳞弧 + 飘鬃火焰；俯视龙首大改
   （宽颅颊鳍、卷鼻阔吻、唇瓣、V 颌舌牙、怒眉压眼、分叉大角、长须、披肩鬃）；如意云改实心云头叠瓣+旋纹；
   海水江崖改层叠浪丘+粗浪卷+三层退台山崖；边框外卷边+内细线+回纹带+四角云头。单材质 ClayGrey，标签 wm_v84。"""
import bpy, bmesh, math, random
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

YC=-20.35; Z0=0.478; CL=0.002; BOT=0.410

def tx(x,y,tf):
    ox,oy,a=tf; c=math.cos(a); s=math.sin(a)
    return (ox+x*c-y*s, oy+x*s+y*c)

def add_tube(V,F,pts,ws,hs,tf=(0,YC,0),sides=8,cap=True,closed=False,zs=None,flat=True):
    n=len(pts)
    if n<2: return
    if not isinstance(ws,(list,tuple)): ws=[ws]*n
    if not isinstance(hs,(list,tuple)): hs=[hs]*n
    if zs is None: zs=[Z0+CL]*n
    W=[tx(p[0],p[1],tf)+(zs[i],) for i,p in enumerate(pts)]
    rings=[]
    for i in range(n):
        if closed: a=W[(i-1)%n]; b=W[(i+1)%n]
        else: a=W[max(0,i-1)]; b=W[min(n-1,i+1)]
        dx=b[0]-a[0]; dy=b[1]-a[1]; L=math.hypot(dx,dy)
        sx,sy=(-dy/L,dx/L) if L>1e-7 else (1.0,0.0)
        ring=[]
        for j in range(sides):
            th=2*math.pi*j/sides
            px=W[i][0]+sx*ws[i]*math.cos(th); py=W[i][1]+sy*ws[i]*math.cos(th)
            pz=W[i][2]+(hs[i]*math.sin(th) if flat else hs[i]*math.sin(th))
            ring.append(len(V)); V.append((px,py,pz))
        rings.append(ring)
    m=n if closed else n-1
    for i in range(m):
        A=rings[i]; B=rings[(i+1)%n]
        for j in range(sides):
            F.append((A[j],A[(j+1)%sides],B[(j+1)%sides],B[j]))
    if cap and not closed:
        for idx,fl in ((0,True),(n-1,False)):
            c=len(V); V.append(W[idx]); A=rings[idx]
            for j in range(sides):
                F.append((A[(j+1)%sides],A[j],c) if fl else (A[j],A[(j+1)%sides],c))

def add_ellipsoid(V,F,cx,cy,cz,rx,ry,rz,tf=(0,YC,0),seg=14,rings=8,zrot=0.0):
    base=len(V)
    for i in range(rings+1):
        phi=-math.pi/2+math.pi*i/rings; cp=math.cos(phi); sp=math.sin(phi)
        for j in range(seg):
            th=2*math.pi*j/seg
            lx0=rx*cp*math.cos(th); ly0=ry*cp*math.sin(th)
            lx=lx0*math.cos(zrot)-ly0*math.sin(zrot); ly=lx0*math.sin(zrot)+ly0*math.cos(zrot)
            wx,wy=tx(cx+lx,cy+ly,tf); V.append((wx,wy,cz+rz*sp))
    for i in range(rings):
        for j in range(seg):
            a=base+i*seg+j; b=base+i*seg+(j+1)%seg; c=base+(i+1)*seg+j; d=base+(i+1)*seg+(j+1)%seg
            F.append((a,b,d,c))

def spiral_pts(cx,cy,r1,r0,turns,start,dr=1,n=34):
    out=[]
    for i in range(n+1):
        t=i/n; th=start+dr*2*math.pi*turns*t; r=r1+(r0-r1)*t
        out.append((cx+r*math.cos(th),cy+r*math.sin(th)))
    return out

def add_prism(V,F,outline2d,zbot,ztop,tf,cap_bottom=True):
    n=len(outline2d); W2=[tx(p[0],p[1],tf) for p in outline2d]; base=len(V)
    for (x,y) in W2: V.append((x,y,zbot))
    for (x,y) in W2: V.append((x,y,ztop))
    for i in range(n):
        j=(i+1)%n; F.append((base+i,base+j,base+n+j,base+n+i))
    tri=tessellate_polygon([[Vector((x,y,0)) for (x,y) in W2]])
    for a,b,c in tri:
        F.append((base+n+a,base+n+b,base+n+c))
        if cap_bottom: F.append((base+c,base+b,base+a))

# ============ 龙 ============
CTRL=[(0.05,0.54),(0.36,0.78),(0.50,1.14),(0.20,1.46),(-0.30,1.68),(-0.50,2.02),(-0.28,2.34),(0.16,2.48),(0.42,2.74),(0.24,3.02),(-0.04,3.16)]

def catmull_chain(pts,sub=16):
    P=[pts[0]]+list(pts)+[pts[-1]]; out=[]
    for i in range(len(pts)-1):
        p0,p1,p2,p3=P[i],P[i+1],P[i+2],P[i+3]
        for k in range(sub):
            t=k/sub; t2=t*t; t3=t2*t
            x=0.5*((2*p1[0])+(-p0[0]+p2[0])*t+(2*p0[0]-5*p1[0]+4*p2[0]-p3[0])*t2+(-p0[0]+3*p1[0]-3*p2[0]+p3[0])*t3)
            y=0.5*((2*p1[1])+(-p0[1]+p2[1])*t+(2*p0[1]-5*p1[1]+4*p2[1]-p3[1])*t2+(-p0[1]+3*p1[1]-3*p2[1]+p3[1])*t3)
            out.append((x,y))
    out.append(pts[-1]); return out

CHAIN=catmull_chain(CTRL,18)
CUM=[0.0]
for i in range(1,len(CHAIN)):
    CUM.append(CUM[-1]+math.hypot(CHAIN[i][0]-CHAIN[i-1][0],CHAIN[i][1]-CHAIN[i-1][1]))
TOTLEN=CUM[-1]

def body_pt(t):
    s=max(0.0,min(1.0,t))*TOTLEN
    lo=0; hi=len(CUM)-1
    while lo+1<hi:
        mid=(lo+hi)//2
        if CUM[mid]<=s: lo=mid
        else: hi=mid
    f=(s-CUM[lo])/max(1e-9,CUM[hi]-CUM[lo])
    return (CHAIN[lo][0]+(CHAIN[hi][0]-CHAIN[lo][0])*f, CHAIN[lo][1]+(CHAIN[hi][1]-CHAIN[lo][1])*f)

def body_tan(t):
    e=0.004; a=body_pt(max(0.0,t-e)); b=body_pt(min(1.0,t+e))
    dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy) or 1.0
    return dx/L,dy/L

def body_w(t):
    base=0.112+0.042*math.exp(-((t-0.18)/0.15)**2)
    taper=1.0-0.94*max(0.0,(t-0.60)/0.40)**1.4
    return max(0.009, base*taper)

def body_h(t):
    return 0.010+0.052*(body_w(t)/0.154)**0.65

def add_limb(V,F,t,side,tf,z):
    x,y=body_pt(t); dx,dy=body_tan(t); w=body_w(t)
    nx,ny=-dy*side,dx*side
    p0=(x+nx*w*0.62, y+ny*w*0.62)
    p1=(p0[0]+nx*0.205-dx*0.02, p0[1]+ny*0.205-dy*0.02)
    p2=(p1[0]+nx*0.055+dx*0.175, p1[1]+ny*0.055+dy*0.175)
    path=[p0,((p0[0]+p1[0])/2-nx*0.015,(p0[1]+p1[1])/2-ny*0.015),p1,((p1[0]+p2[0])/2+dx*0.035,(p1[1]+p2[1])/2+dy*0.035),p2]
    add_tube(V,F,path,[0.082,0.078,0.066,0.056,0.048],0.040,tf,sides=8,zs=[z+0.014]*5)
    # 肩甲鼓包
    add_ellipsoid(V,F,p0[0],p0[1],Z0+0.008,0.088,0.080,0.044,tf,seg=10,rings=6)
    # 掌垫
    add_ellipsoid(V,F,p2[0],p2[1],Z0+0.014,0.060,0.056,0.036,tf,seg=10,rings=6)
    # 肘后 3 缕火焰
    for sb,lf in ((0.22,1.05),(0.0,0.90),(-0.26,0.72)):
        a0=p1
        pts=[a0,
             (a0[0]+nx*sb*0.13-dx*0.045, a0[1]+ny*sb*0.13-dy*0.045),
             (a0[0]+nx*sb*0.165-dx*0.14*lf, a0[1]+ny*sb*0.165-dy*0.14*lf),
             (a0[0]+nx*sb*0.08-dx*0.215*lf, a0[1]+ny*sb*0.08-dy*0.215*lf)]
        add_tube(V,F,pts,[0.036,0.032,0.022,0.006],0.026,tf,sides=7,zs=[z+0.024, z+0.028, z+0.030, z+0.020])
    # 五爪：五段短粗内扣镰刀（皇家五爪龙，非四爪）
    for ci in range(5):
        ang=(ci-2.0)*0.32
        cdx=dx*math.cos(ang)-dy*math.sin(ang); cdy=dx*math.sin(ang)+dy*math.cos(ang)
        gx=cdx*0.86+nx*0.32; gy=cdy*0.86+ny*0.32; gL=math.hypot(gx,gy) or 1.0; gx/=gL; gy/=gL
        L=0.160 if ci in (1,2,3) else 0.128
        pts=[(p2[0]+nx*0.018*(ci-2)-0.026*(ci-2)*ny,p2[1]+ny*0.018*(ci-2)+0.026*(ci-2)*nx)]
        for k in range(1,5):
            s=k/4.0; bend=0.55*s*s
            pts.append((pts[0][0]+gx*L*s*math.cos(bend)-gy*L*s*math.sin(bend)*0.35, pts[0][1]+gy*L*s*math.cos(bend)+gx*L*s*math.sin(bend)*0.35))
        add_tube(V,F,pts,[0.030,0.027,0.022,0.015,0.006],0.025,tf,sides=7,zs=[z+0.016]*5)

def add_dragon(V,F,tf):
    z=Z0+CL+0.001; N=96
    pts=[]; ws=[]; hs=[]; zs=[]
    for i in range(N+1):
        t=i/N; x,y=body_pt(t); w=body_w(t); h=body_h(t)
        pts.append((x,y)); ws.append(w); hs.append(h); zs.append(z+0.004)
    add_tube(V,F,pts,ws,hs,tf,sides=12,zs=zs)
    # 背脊飘鬃：20 缕火焰贴脊后掠
    for i in range(20):
        t=0.12+0.80*i/19; x,y=body_pt(t); dx,dy=body_tan(t); w=body_w(t); h=body_h(t)
        L=0.14+0.11*math.sin(math.pi*t)
        sway=0.035*math.sin(i*2.3)
        sx,sy=-dy,dx
        b0=(x+sway*sx, y+sway*sy)
        pts2=[(x,y),
              (x+dx*L*0.35+sx*sway, y+dy*L*0.35+sy*sway),
              (x+dx*L*0.75+sx*(sway+0.025)*(-1 if i%2 else 1), y+dy*L*0.75+sy*(sway+0.025)*(-1 if i%2 else 1)),
              (x+dx*L*1.05+sx*sway*0.4, y+dy*L*1.05+sy*sway*0.4)]
        add_tube(V,F,pts2,[0.040,0.034,0.022,0.006],0.028,tf,sides=7,zs=[z+0.004+h*0.80, z+0.004+h*0.98, z+0.006+h*0.98, z+0.004+h*0.62])
    # 鳞片：错缝叠压鱼鳞瓦（偶行 3 枚、奇行 2 枚，逐片小弧沿体表曲率），不再用整圈箍肋
    for r in range(84):
        t=0.155+0.715*r/83; x,y=body_pt(t); dx,dy=body_tan(t); w=body_w(t); h=body_h(t)
        sx,sy=-dy,dx
        cols=(-0.62,0.0,0.62) if r%2==0 else (-0.31,0.31)
        for lat0 in cols:
            arc=[]; zarc=[]
            for k in range(5):
                u=(k/4.0-0.5)*0.80
                lat=max(-0.92,min(0.92,lat0+u))
                bulge=0.050*(1.0-(2*k/4.0-1.0)**2)
                arc.append((x+sx*lat*w-dx*bulge, y+sy*lat*w-dy*bulge))
                zarc.append(z+0.004+h*math.sqrt(max(0.08,1.0-lat*lat))*0.96+0.002)
            add_tube(V,F,arc,[0.009,0.010,0.011,0.010,0.009],[0.008]*5,tf,sides=5,zs=zarc)
    # 四足：两前肢同近肩、两后肢同近胯（左右各一，不再沿身等距排成蜈蚣足）
    for t,side in ((0.180,1),(0.235,-1),(0.585,1),(0.645,-1)):
        add_limb(V,F,t,side,tf,z)
    # 尾梢：主卷云焰 + 双副焰（卷草式收束）
    x,y=body_pt(1.0); dx,dy=body_tan(1.0); sx0,sy0=-dy,dx
    main=[(x,y),
          (x+dx*0.10+sx0*0.02, y+dy*0.10+sy0*0.02),
          (x+dx*0.21+sx0*0.07, y+dy*0.21+sy0*0.07),
          (x+dx*0.27+sx0*0.16, y+dy*0.27+sy0*0.16),
          (x+dx*0.23+sx0*0.25, y+dy*0.23+sy0*0.25),
          (x+dx*0.14+sx0*0.29, y+dy*0.14+sy0*0.29),
          (x+dx*0.06+sx0*0.25, y+dy*0.06+sy0*0.25)]
    add_tube(V,F,main,[0.062,0.058,0.050,0.040,0.029,0.018,0.006],0.032,tf,sides=8,zs=[z+0.014, z+0.018, z+0.020, z+0.020, z+0.018, z+0.016, z+0.014])
    for sg,LL in ((-1,0.21),(1,0.18)):
        sub=[(x+sx0*sg*0.01,y+sy0*sg*0.01),
             (x+dx*LL*0.42+sx0*sg*0.085, y+dy*LL*0.42+sy0*sg*0.085),
             (x+dx*LL*0.82+sx0*sg*0.13, y+dy*LL*0.82+sy0*sg*0.13),
             (x+dx*LL*0.90+sx0*sg*0.205, y+dy*LL*0.90+sy0*sg*0.205)]
        add_tube(V,F,sub,[0.032,0.027,0.017,0.005],0.024,tf,sides=7,zs=[z+0.014]*4)
    add_head(V,F,tf,z)

def add_head(V,F,tf,z):
    hx,hy=0.05,0.535
    def P(u,v): return (hx+u, hy-v)   # v>0 朝前(珠心 -Y)
    def Q(u,v,s=0.70): return P(u*s, -0.05+(v+0.05)*s)   # 冠角鬃须整体收束，避免放射成羽冠
    def WQ(u,v): return P(0.10+(u-0.10)*0.78, 0.33+(v-0.33)*0.72)
    def E(u,v,dz,rx,ry,rz,seg=14,rings=8,zrot=0.0):
        px,py=P(u,v); add_ellipsoid(V,F,px,py,Z0+dz,rx,ry,rz,tf,seg=seg,rings=rings,zrot=zrot)
    # 宽颅、额丘、腮颊、阔吻、鼻头
    E(0,-0.005,0.016,0.155,0.160,0.064,seg=16,rings=9)
    E(0,0.020,0.038,0.075,0.085,0.040,seg=10,rings=6)
    for sx in (-1,1): E(sx*0.105,0.085,0.014,0.085,0.105,0.052,seg=12,rings=7)
    E(0,0.185,0.020,0.105,0.095,0.050,seg=14,rings=8)
    E(0,0.275,0.022,0.086,0.052,0.042,seg=12,rings=7)
    # 鼻梁
    nb=[P(0,0.055),P(0.004,0.14),P(0,0.225)]
    add_tube(V,F,nb,[0.048,0.046,0.052],0.030,tf,sides=8,zs=[Z0+0.045]*3)
    # 上唇外翻 + 鼻翼卷涡 + 上牙
    for sx in (-1,1):
        lip=[P(sx*0.080,0.10),P(sx*0.155,0.16),P(sx*0.165,0.23),P(sx*0.135,0.30),P(sx*0.075,0.34)]
        add_tube(V,F,lip,[0.042,0.042,0.036,0.028,0.016],0.038,tf,sides=8,zs=[Z0+0.018, Z0+0.020, Z0+0.020, Z0+0.017, Z0+0.014])
        px,py=P(sx*0.048,0.262)
        sp=spiral_pts(px,py,0.030,0.009,1.15,0.2,sx,20)
        add_tube(V,F,sp,[0.015*(1.0-0.22*i/20) for i in range(21)],0.013,tf,sides=6,zs=[Z0+0.056]*21)
        for ti,tv in enumerate((0.20,0.25,0.29)):
            b=P(sx*(0.112-ti*0.010),tv); tip=P(sx*(0.065-ti*0.008),tv+0.025)
            add_tube(V,F,[b,tip],[0.018,0.005],0.016,tf,sides=5,zs=[Z0+0.034,Z0+0.036])
    # 下颌宽 U 弧 + 下牙 + 舌卷
    jaw=[P(-0.095,0.07),P(-0.115,0.15),P(-0.095,0.235),P(-0.050,0.295),P(0,0.315),P(0.050,0.295),P(0.095,0.235),P(0.115,0.15),P(0.095,0.07)]
    add_tube(V,F,jaw,[0.034,0.040,0.038,0.034,0.032,0.034,0.038,0.040,0.034],0.032,tf,sides=8,zs=[Z0+0.010]*9)
    for sx in (-1,1):
        for tv in (0.225,0.265):
            b=P(sx*0.075,tv); tip=P(sx*0.045,tv+0.025)
            add_tube(V,F,[b,tip],[0.014,0.004],0.013,tf,sides=5,zs=[Z0+0.024,Z0+0.026])
    tongue=[P(0,0.11),P(0.020,0.18),P(-0.015,0.24),P(0.018,0.285),P(0.004,0.315)]
    add_tube(V,F,tongue,[0.030,0.028,0.024,0.016,0.006],0.022,tf,sides=7,zs=[Z0+0.022]*5)
    # 眼 + 瞳 + 压眼怒眉
    for sx in (-1,1):
        E(sx*0.104,0.096,0.058,0.033,0.047,0.022,seg=10,rings=6,zrot=sx*0.40)
        E(sx*0.101,0.102,0.070,0.013,0.017,0.009,seg=8,rings=5)
        brow=[P(sx*0.025,0.155),P(sx*0.070,0.145),P(sx*0.130,0.120),P(sx*0.195,0.070),P(sx*0.235,0.000),P(sx*0.225,-0.075)]
        add_tube(V,F,brow,[0.032,0.038,0.036,0.030,0.020,0.008],0.036,tf,sides=8,zs=[Z0+0.052, Z0+0.060, Z0+0.060, Z0+0.056, Z0+0.046, Z0+0.034])
    # 主角：粗主干 + 单分叉（不清洗成羽冠）
    for sx in (-1,1):
        horn=[Q(sx*0.072,-0.090),Q(sx*0.140,-0.185),Q(sx*0.205,-0.300),Q(sx*0.245,-0.425),Q(sx*0.220,-0.515)]
        add_tube(V,F,horn,[0.046,0.044,0.038,0.026,0.009],0.040,tf,sides=8,zs=[Z0+0.036, Z0+0.040, Z0+0.040, Z0+0.036, Z0+0.026])
        tine=[Q(sx*0.165,-0.235),Q(sx*0.115,-0.335),Q(sx*0.080,-0.440),Q(sx*0.105,-0.505)]
        add_tube(V,F,tine,[0.030,0.026,0.016,0.006],0.032,tf,sides=7,zs=[Z0+0.038, Z0+0.040, Z0+0.036, Z0+0.028])
    # 披肩鬃：3 缕/侧贴颈后掠 + 2 缕顶脊
    for sx in (-1,1):
        lockA=[Q(sx*0.120,-0.010),Q(sx*0.200,-0.085),Q(sx*0.265,-0.190),Q(sx*0.290,-0.310),Q(sx*0.265,-0.420)]
        add_tube(V,F,lockA,[0.056,0.052,0.044,0.032,0.010],0.036,tf,sides=8,zs=[Z0+0.034, Z0+0.038, Z0+0.036, Z0+0.030, Z0+0.018])
        lockB=[Q(sx*0.100,-0.060),Q(sx*0.165,-0.150),Q(sx*0.225,-0.260),Q(sx*0.240,-0.380),Q(sx*0.210,-0.480)]
        add_tube(V,F,lockB,[0.050,0.046,0.038,0.028,0.009],0.032,tf,sides=8,zs=[Z0+0.030, Z0+0.034, Z0+0.032, Z0+0.026, Z0+0.016])
        lockC=[Q(sx*0.075,-0.095),Q(sx*0.120,-0.190),Q(sx*0.165,-0.300),Q(sx*0.170,-0.400)]
        add_tube(V,F,lockC,[0.042,0.038,0.028,0.008],0.028,tf,sides=7,zs=[Z0+0.026, Z0+0.030, Z0+0.026, Z0+0.016])
        fin=[Q(sx*0.150,0.035),Q(sx*0.210,-0.020),Q(sx*0.245,-0.090),Q(sx*0.235,-0.160)]
        add_tube(V,F,fin,[0.040,0.036,0.026,0.007],0.030,tf,sides=7,zs=[Z0+0.020, Z0+0.026, Z0+0.024, Z0+0.012])
    for sx in (-1,1):
        tl=[Q(sx*0.025,-0.075),Q(sx*0.040,-0.160),Q(sx*0.050,-0.270),Q(sx*0.045,-0.370)]
        add_tube(V,F,tl,[0.040,0.036,0.026,0.008],0.028,tf,sides=7,zs=[Z0+0.036, Z0+0.036, Z0+0.030, Z0+0.020])
    # 长须：外展后 S 卷回
    for sx in (-1,1):
        wh=[P(sx*0.105,0.330),WQ(sx*0.215,0.335),WQ(sx*0.310,0.285),WQ(sx*0.355,0.195),WQ(sx*0.330,0.100),WQ(sx*0.375,0.020),WQ(sx*0.340,-0.065)]
        add_tube(V,F,wh,[0.024,0.022,0.019,0.016,0.012,0.008,0.004],0.018,tf,sides=6,zs=[Z0+0.026, Z0+0.028, Z0+0.026, Z0+0.024, Z0+0.020, Z0+0.018, Z0+0.016])
    # 额顶云冠
    E(0,-0.085,0.044,0.055,0.060,0.032,seg=10,rings=6)
    for sx in (-1,1):
        px,py=P(sx*0.035,-0.092)
        sp=spiral_pts(px,py,0.030,0.009,1.0,1.2,sx,16)
        add_tube(V,F,sp,[0.011]*17,0.010,tf,sides=5,zs=[Z0+0.070]*17)

# ============ 如意云（实心叠瓣云头） ============
def add_cloud_filled(V,F,cx,cy,sc,mir,ang=0.0):
    tf=(cx,YC+cy,ang); z=Z0+0.002
    # 云瓣：中瓣 + 左右瓣 + 下拖瓣
    add_ellipsoid(V,F,0.0,0.030*sc,Z0+0.001,0.118*sc,0.120*sc,0.030*sc,tf,seg=14,rings=6)
    add_ellipsoid(V,F,-0.115*sc,-0.015*sc,Z0+0.001,0.098*sc,0.090*sc,0.025*sc,tf,seg=12,rings=6)
    add_ellipsoid(V,F,0.115*sc,-0.015*sc,Z0+0.001,0.098*sc,0.090*sc,0.025*sc,tf,seg=12,rings=6)
    add_ellipsoid(V,F,0.025*sc*mir,-0.105*sc,Z0+0.001,0.100*sc,0.078*sc,0.022*sc,tf,seg=12,rings=5)
    # 云瓣旋纹（刻线感）
    for cxy,r1,r0,turns,start,dr in (((0.0,0.03*sc),0.082*sc,0.024*sc,1.2,2.1,-1),((-0.115*sc,-0.005*sc),0.066*sc,0.020*sc,1.05,0.4,1),((0.115*sc,-0.005*sc),0.066*sc,0.020*sc,1.05,2.7,-1)):
        sp=spiral_pts(cxy[0],cxy[1],r1,r0,turns,start,dr*1,28)
        add_tube(V,F,sp,[0.013*sc*(1.0-0.30*i/28) for i in range(29)],0.011*sc,tf,sides=6,zs=[Z0+0.024*sc+0.004]*29)
    # 云尾厚带向 mir 方向卷出
    tail=[(0.06*sc*mir,-0.125*sc),(0.19*sc*mir,-0.185*sc),(0.31*sc*mir,-0.175*sc),(0.39*sc*mir,-0.105*sc),(0.405*sc*mir,-0.025*sc)]
    add_tube(V,F,tail,[0.044*sc,0.040*sc,0.034*sc,0.026*sc,0.014*sc],0.022*sc,tf,sides=8,zs=[Z0+0.006]*5)
    # 尾梢小卷
    sp=spiral_pts(0.385*sc*mir,-0.055*sc,0.052*sc,0.016*sc,0.95,0.3 if mir>0 else 2.8,mir,20)
    add_tube(V,F,sp,[0.016*sc*(1.0-0.35*i/20) for i in range(21)],0.015*sc,tf,sides=6,zs=[Z0+0.008]*21)

# ============ 海水江崖 ============
def add_wave_hump(V,F,cx,cy,rx,ry,rz,ang=0.0):
    tf=(cx,YC+cy,ang)
    add_ellipsoid(V,F,0,0,Z0+0.001,rx,ry,rz,tf,seg=12,rings=5)

def add_wave_crest2(V,F,cx,cy,sc,mir=1):
    tf=(cx,YC+cy,0.0); z=Z0+0.016
    r1=0.115*sc; r0=0.028*sc; start=-2.25 if mir>0 else -0.89
    spiral=spiral_pts(0,0,r1,r0,1.30,start,mir*1,34)
    p0=spiral[0]; txv=(-math.sin(start))*mir; tyv=math.cos(start)*mir
    lead=[(p0[0]-txv*0.33*sc,p0[1]-tyv*0.33*sc),(p0[0]-txv*0.20*sc,p0[1]-tyv*0.20*sc),(p0[0]-txv*0.09*sc,p0[1]-tyv*0.09*sc)]
    pts=lead+spiral; n=len(pts)
    wl=[(0.032 if i<2 else 0.044-0.016*(i-2)/(n-3))*sc for i in range(n)]
    hl=[(0.020 if i<2 else 0.032-0.010*(i-2)/(n-3))*sc for i in range(n)]
    add_tube(V,F,pts,wl,hl,tf,sides=8,zs=[z+0.004]*n)
    # 浪心珠
    add_ellipsoid(V,F,0.0,0.0,Z0+0.026,0.030*sc,0.030*sc,0.024*sc,tf,seg=8,rings=5)
    # 副浪指
    sp2=spiral_pts(0.105*sc*mir,0.06*sc,0.072*sc,0.018*sc,1.0,0.3,mir,22)
    add_tube(V,F,sp2,[0.022*sc*(1.0-0.35*i/22) for i in range(23)],0.018*sc,tf,sides=6,zs=[z+0.004]*23)
    # 浪肩厚脊
    arc=[]
    for k in range(12):
        u=k/11.0; th=math.pi*u
        arc.append((-0.32*sc*math.cos(th)*mir, -0.025*sc+0.085*sc*math.sin(th)))
    add_tube(V,F,arc,[0.028*sc*(0.5+0.5*math.sin(math.pi*k/11)) for k in range(12)],0.022*sc,tf,sides=7,zs=[z+0.002]*12)

def add_mountain2(V,F,base_x,base_y,length,width,rot,tf_center):
    ox,oy=tx(base_x,base_y,tf_center); tf0=(ox,oy,rot+tf_center[2])
    w=width/2; L=length
    def outline(sc,dy):
        pts=[(-1.0,0.0),(-0.86,0.10),(-0.98,0.23),(-0.66,0.35),(-0.72,0.47),(-0.40,0.59),(-0.27,0.74),(-0.08,0.88),(0.0,1.0),
             (0.10,0.85),(0.24,0.71),(0.42,0.55),(0.56,0.45),(0.70,0.33),(0.88,0.21),(0.93,0.09),(1.0,0.0)]
        return [(p[0]*w*sc, (dy+p[1]*L*sc)) for p in pts]
    layers=((1.0,0.0,0.030),(0.80,0.055*L,0.046),(0.56,0.11*L,0.062))
    for li,(sc,dy,zt) in enumerate(layers):
        ol=outline(sc,dy)
        add_prism(V,F,ol,Z0-0.006,Z0+zt,tf0)
        # 层沿压边
        rim=ol+[ol[0]]
        add_tube(V,F,rim,0.013,0.009,tf0,sides=5,zs=[Z0+zt-0.003]*len(rim))
    # 顶层只留一条折面棱线，去掉放射状皴线避免扇形/贝壳感
    zr=Z0+0.062+0.002
    rib=[(-0.30*w,0.16*L),(-0.16*w,0.30*L),(-0.02*w,0.44*L),(0.06*w,0.56*L)]
    add_tube(V,F,rib,[0.018,0.016,0.012,0.007],0.010,tf0,sides=5,zs=[zr]*4)

# ============ 回纹边框 ============
def add_fret(V,F):
    tf=(0,YC,0)
    # 外卷边
    rim=[(-1.132,-5.012),(1.132,-5.012),(1.132,5.012),(-1.132,5.012)]
    add_tube(V,F,rim,0.027,0.018,tf=tf,sides=10,closed=True,zs=[Z0+0.010]*4)
    # 内细线
    fil=[(-1.010,-4.895),(1.010,-4.895),(1.010,4.895),(-1.010,4.895)]
    add_tube(V,F,fil,0.011,0.010,tf=tf,sides=6,closed=True,zs=[Z0+0.005]*4)
    # 回纹：沿左右侧 y 每 0.20m 一格；上下每 0.20m 一格
    def module(ox,oy,rot,b):
        # 局部：u across [-.030,.030], v along [-.085,.085]
        p=[(-0.030,-0.085),(0.030,-0.085),(0.030,0.085),(-0.030,0.085),(-0.030,-0.028),(0.012,-0.028),(0.012,0.050)]
        c=math.cos(rot); s=math.sin(rot)
        q=[(ox+p[i][0]*c-p[i][1]*s, oy+p[i][0]*s+p[i][1]*c) for i in range(len(p))]
        add_tube(V,F,q,0.0085,0.011,tf=tf,sides=6,zs=[Z0+0.010]*len(q))
    # 竖向：左右各 48 格
    y_c=4.72; n=49; step=9.44/(n-1)
    for sx in (-1,1):
        for k in range(n):
            cy=-4.72+k*step
            if abs(abs(cy)-4.955)<0.10: continue
            module(sx*1.061, cy, math.pi/2 * (1 if sx>0 else -1), 0)
    # 横向：上下各 9 格
    x_c=0.86; n2=9; step2=1.72/(n2-1)
    for sy in (-1,1):
        for k in range(n2):
            cx=-x_c+k*step2
            if abs(abs(cx)-1.01)<0.10: continue
            module(cx, sy*4.955, 0.0, 0)
    # 四角云头
    for sx in (-1,1):
        for sy in (-1,1):
            cx,cy=sx*1.058,sy*4.952
            add_ellipsoid(V,F,cx,cy,Z0+0.002,0.040,0.040,0.020,tf,seg=10,rings=5)
            sp=spiral_pts(cx,cy,0.026,0.008,1.0,0.5 if sy>0 else 3.6,sx*sy,16)
            add_tube(V,F,sp,[0.008]*17,0.008,tf,sides=5,zs=[Z0+0.022]*17)

def remove_old():
    for nm in ('WM82_ImperialRoadRelief','WM83_ImperialRoadRelief','WM84_ImperialRoadRelief'):
        o=bpy.data.objects.get(nm)
        if o:
            me=o.data; bpy.data.objects.remove(o,do_unlink=True)
            if me.users==0: bpy.data.meshes.remove(me)

def build():
    V=[]; F=[]
    # 石板主体
    hx=1.15; hy=5.03; ch=0.045
    outline=[(-hx+ch,-hy),(hx-ch,-hy),(hx,-hy+ch),(hx,hy-ch),(hx-ch,hy),(-hx+ch,hy),(-hx,hy-ch),(-hx,-hy+ch)]
    add_prism(V,F,outline,BOT,Z0,(0,YC,0))
    add_fret(V,F)
    # 双龙
    add_dragon(V,F,(0,YC,0)); add_dragon(V,F,(0,YC,math.pi))
    # 宝珠：大珠 + 宝顶 + 珠面旋纹 + 托焰
    add_ellipsoid(V,F,0,0,Z0+0.018,0.092,0.092,0.062,(0,YC,0),seg=18,rings=9)
    add_ellipsoid(V,F,0,0,Z0+0.068,0.032,0.032,0.020,(0,YC,0),seg=10,rings=5)
    sp=spiral_pts(0,0,0.082,0.030,1.55,0.5,1,26)
    # 珠面旋纹贴合球面高度
    zs=[Z0+0.018+0.062*math.sqrt(max(0.05,1.0-min(0.96,math.hypot(p[0],p[1])/0.092)**2))+0.002 for p in sp]
    # 旋纹在珠面靠外；改为顶面小圆环线
    ring=[]
    for k in range(22):
        a=2*math.pi*k/22; ring.append((0.050*math.cos(a),0.050*math.sin(a)))
    add_tube(V,F,ring,0.007,0.007,tf=(0,YC,0),sides=5,closed=True,zs=[Z0+0.018+0.062*math.sqrt(1-(0.050/0.092)**2)+0.003]*22)
    for k in range(8):
        a=2*math.pi*k/8+0.32
        r1=0.100; L=0.22 if k%2==0 else 0.16
        pts=[]
        for j in range(8):
            t=j/7.0; rr=r1+L*0.48*t; th=a+0.60*t*(1 if k%2==0 else -1)
            pts.append((rr*math.cos(th),rr*math.sin(th)+0.0))
        add_tube(V,F,pts,[0.034*(1.0-0.82*j/7.0) for j in range(8)],0.026,tf=(0,YC,0),sides=7,zs=[Z0+0.016+0.022*(j/7.0) for j in range(8)])
    # 云纹 7 组上 + 旋转 180 对称 7 组下
    clouds=[(-0.58,0.26,0.70,-1),(0.70,0.78,0.60,1),(-0.64,1.06,0.74,-1),(0.56,1.62,0.78,1),(-0.60,2.32,0.72,-1),(0.64,2.28,0.66,1),(-0.58,2.95,0.68,-1),(-0.10,0.95,0.44,-1),(0.16,2.00,0.46,1)]
    angs=(0.00,0.10,-0.09,0.07,-0.07,0.11,0.04,-0.12,0.08)
    for ci,(cx,cy,sc,mi) in enumerate(clouds):
        sc2=sc*(0.94+0.06*((ci*5)%3)/2.0)
        add_cloud_filled(V,F,cx,cy,sc2,mi,ang=angs[ci])
        add_cloud_filled(V,F,-cx,-cy,sc2,-mi,ang=angs[ci])
    # 两端海水江崖：平行起伏水纹 + 4 朵大浪卷 + 五峰叠压江崖
    for end in (-1,1):
        # 海水纹 8 道：等波长的平行起伏水带，越靠山脚越密
        for ri in range(8):
            ya=3.30+ri*0.158
            pts=[]
            n=31
            for j in range(n):
                xx=-0.92+1.84*j/(n-1)
                yy=ya+0.036*math.sin(xx*math.pi/0.46+ri*0.85)+0.014*math.sin(xx*math.pi/0.23+ri*1.7+0.6)
                pts.append((xx,end*yy))
            zz=Z0+0.014+0.002*(ri%3)
            ww=0.022*(0.75+0.25*(ri%2))
            add_tube(V,F,pts,[ww]*n,0.020,tf=(0,YC,0),sides=6,zs=[zz]*n)
        # 大浪卷 4 朵：两侧各两朵，相向翻卷
        for cx,cy,sc,mi in ((-0.76,3.55,1.10,1),(0.76,3.55,1.10,-1),(-0.78,4.22,1.04,-1),(0.78,4.22,1.04,1)):
            add_wave_crest2(V,F,cx,end*cy,sc,mi)
        # 江崖：五峰叠压（中峰 + 内二峰 + 外二峰），峰尖略向中峰收拢
        by=end*4.98
        rot=0.0 if end<0 else math.pi
        add_mountain2(V,F,0,by,1.26,0.60,rot,(0,YC,0))
        peaks=[(-0.34,0.90,0.48,0.070),(0.34,0.86,0.46,-0.070),(-0.63,0.52,0.38,0.040),(0.63,0.48,0.36,-0.040)]
        for sx,ln,wd,da in peaks:
            if end<0:
                add_mountain2(V,F,sx,by,ln,wd,rot-da,(0,YC,0))
            else:
                add_mountain2(V,F,-sx,by,ln,wd,rot+da,(0,YC,0))
    return V,F

def run():
    remove_old()
    V,F=build()
    me=bpy.data.meshes.new('WM84_ImperialRoadRelief'); me.from_pydata(V,[],F); me.update(calc_edges=True)
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    clay=bpy.data.materials.get('ClayGrey'); me.materials.append(clay); me['wm_v84']='ImperialRoadV3'
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces)); bm.to_mesh(me); bm.free()
    ob=bpy.data.objects.new('WM84_ImperialRoadRelief',me)
    col=bpy.data.collections.get('FullGarden') or bpy.context.scene.collection
    col.objects.link(ob); ob['wm_v84']='ImperialRoadV3'
    bpy.context.view_layer.update()
    xs=[v.co.x for v in me.vertices]; ys=[v.co.y for v in me.vertices]; zs=[v.co.z for v in me.vertices]
    print("V84_DONE verts",len(me.vertices),"polys",len(me.polygons),"bbox",(round(min(xs),2),round(min(ys),2),round(min(zs),2)),(round(max(xs),2),round(max(ys),2),round(max(zs),2)))
    print("V84_TOTAL_OBJS",len(bpy.data.objects),"VERTS",sum(len(x.data.vertices) for x in bpy.data.objects if x.type=='MESH'))
    bpy.ops.wm.save_mainfile(); print("V84_SAVED")

run()
