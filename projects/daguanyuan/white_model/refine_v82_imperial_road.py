"""v82 省亲牌坊广场中央御路丹陛浮雕（补 v54 第35条，无文字）。
   1) 从 ShengqinPlaza 连通分量中剔除 v27c 占位浮雕（2 组共 10 个方块 + 10 个扁球，顶 z≈0.526）；
   2) 新建 WM82_ImperialRoadRelief：2.38×10.14m 倒角青石御路板（嵌于原条石甬道顶 0.450 上，板面 0.478），
      双龙戏珠（S 形躯干+脊鳍+鳞带+四足四爪+角/须/鬃/齿）、火焰宝珠、如意云纹 14 组、
      两端海水江崖（5 行浪头 + 三重山崖棱线）与连珠/卷边边框；单材质 ClayGrey，标签 wm_v82。"""
import bpy, bmesh, math, random
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

YC=-20.35; Z0=0.478; CL=0.002; BOT=0.410

def tx(x,y,tf):
    ox,oy,a=tf; c=math.cos(a); s=math.sin(a)
    return (ox + x*c - y*s, oy + x*s + y*c)

def add_tube(V,F,pts,ws,hs,tf=(0,YC,0),sides=8,cap=True,closed=False,zs=None):
    n=len(pts)
    if n<2: return
    if not isinstance(ws,(list,tuple)): ws=[ws]*n
    if not isinstance(hs,(list,tuple)): hs=[hs]*n
    if zs is None: zs=[Z0+CL]*n
    W=[tx(p[0],p[1],tf)+(zs[i],) for i,p in enumerate(pts)]
    rings=[]
    for i in range(n):
        if closed:
            a=W[(i-1)%n]; b=W[(i+1)%n]
        else:
            a=W[max(0,i-1)]; b=W[min(n-1,i+1)]
        dx=b[0]-a[0]; dy=b[1]-a[1]; L=math.hypot(dx,dy)
        if L<1e-7: sx,sy=1.0,0.0
        else: sx,sy=-dy/L,dx/L
        ring=[]
        for j in range(sides):
            th=2*math.pi*j/sides
            px=W[i][0]+sx*ws[i]*math.cos(th); py=W[i][1]+sy*ws[i]*math.cos(th); pz=W[i][2]+hs[i]*math.sin(th)
            ring.append(len(V)); V.append((px,py,pz))
        rings.append(ring)
    m=n if closed else n-1
    for i in range(m):
        A=rings[i]; B=rings[(i+1)%n]
        for j in range(sides):
            F.append((A[j],A[(j+1)%sides],B[(j+1)%sides],B[j]))
    if cap and not closed:
        for idx,fl in ((0,True),(n-1,False)):
            c=len(V); V.append(W[idx])
            A=rings[idx]
            for j in range(sides):
                F.append((A[(j+1)%sides],A[j],c) if fl else (A[j],A[(j+1)%sides],c))

def add_ellipsoid(V,F,cx,cy,cz,rx,ry,rz,tf=(0,YC,0),seg=12,rings=7):
    base=len(V)
    for i in range(rings+1):
        phi=-math.pi/2 + math.pi*i/rings
        cp=math.cos(phi); sp=math.sin(phi)
        for j in range(seg):
            th=2*math.pi*j/seg
            lx=rx*cp*math.cos(th); ly=ry*cp*math.sin(th); lz=rz*sp
            wx,wy=tx(cx+lx,cy+ly,tf); V.append((wx,wy,cz+lz))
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

def add_spiral(V,F,cx,cy,r1,r0,turns,start,dr,ws,hs,tf,z=None,sides=7):
    pts=spiral_pts(cx,cy,r1,r0,turns,start,dr,34)
    n=len(pts); wlist=[ws*(1.0-0.42*i/(n-1)) for i in range(n)]
    add_tube(V,F,pts,wlist,hs,tf,sides=sides,zs=[z if z is not None else Z0+CL+0.001]*n)

def add_cloud(V,F,cx,cy,sc,tf=(0,YC,0),mir=1):
    z=Z0+CL+0.001
    # 三元如意云头：中央卷 + 两侧卷 + 云尾
    add_spiral(V,F,cx,cy+0.02*sc,0.115*sc,0.032*sc,1.35,2.1,-1,0.025*sc,0.021*sc,tf,z,sides=6)
    add_spiral(V,F,cx-0.13*sc*mir,cy-0.01*sc,0.088*sc,0.024*sc,1.22,0.4,1,0.021*sc,0.019*sc,tf,z,sides=6)
    add_spiral(V,F,cx+0.14*sc*mir,cy+0.01*sc,0.080*sc,0.022*sc,1.20,-0.3,-1,0.020*sc,0.018*sc,tf,z,sides=6)
    tail=[(cx+0.06*sc*mir,cy-0.04*sc),(cx+0.18*sc*mir,cy-0.10*sc),(cx+0.30*sc*mir,cy-0.08*sc),(cx+0.39*sc*mir,cy+0.02*sc),(cx+0.43*sc*mir,cy+0.13*sc)]
    add_tube(V,F,tail,[0.026*sc,0.024*sc,0.021*sc,0.017*sc,0.010*sc],0.019*sc,tf,sides=6,zs=[z]*5)
    tail2=[(cx-0.15*sc*mir,cy-0.08*sc),(cx-0.25*sc*mir,cy-0.12*sc),(cx-0.32*sc*mir,cy-0.04*sc)]
    add_tube(V,F,tail2,[0.022*sc,0.018*sc,0.010*sc],0.017*sc,tf,sides=6,zs=[z]*3)
    add_ellipsoid(V,F,cx+0.02*sc,cy+0.07*sc,Z0+0.006,0.032*sc,0.032*sc,0.028*sc,tf,seg=8,rings=5)

# ---------- 龙体/头/肢 ----------
def dragon_body_pt(t):
    env=math.sin(math.pi*(0.03+0.97*t))**0.55
    x=0.04 + 0.43*math.sin(2*math.pi*1.32*t + 0.18)*env
    y=0.48 + 2.84*t
    return x,y

def dragon_w(t):
    base=0.096*(0.50+0.50*max(0.0,math.sin(math.pi*min(1.0,t*1.03)))**0.55)
    taper=1.0-0.90*max(0.0,(t-0.60)/0.40)**1.25
    return max(0.014,base*taper)

def dragon_body_pt_tan(t):
    e=0.004; a=dragon_body_pt(max(0.0,t-e)); b=dragon_body_pt(min(1.0,t+e))
    x,y=dragon_body_pt(t); dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy) or 1.0
    return x,y,dx/L,dy/L

def add_limb(V,F,t,side,tf,z):
    x,y,dx,dy=dragon_body_pt_tan(t); w=dragon_w(t)
    # outward from body edge
    p0=(x+side*w*0.72, y)
    nx,ny=side*dy*-1.0, side*dx  # horizontal normal; adjust sign via side & tangent
    nx,ny=-dy*side, dx*side
    # 上臂：斜出略前；前臂：折向前方；爪：四趾张开
    p1=(p0[0]+nx*0.20+dx*0.05, p0[1]+ny*0.20+dy*0.05)
    p2=(p1[0]+nx*0.10+dx*0.16, p1[1]+ny*0.10+dy*0.16)
    path=[p0,((p0[0]+p1[0])/2,(p0[1]+p1[1])/2),p1,((p1[0]+p2[0])/2+dx*0.03,(p1[1]+p2[1])/2+dy*0.03),p2]
    add_tube(V,F,path,[0.058,0.054,0.048,0.042,0.036],0.030,tf,sides=7,zs=[z+0.018]*5)
    # 肘部火焰 2 缕
    for k,(sb,lf) in enumerate(((0.26,1.0),(-0.30,0.72))):
        b0=p1
        pts=[b0,(b0[0]+nx*sb*0.15-dx*0.06*side, b0[1]+ny*sb*0.15-dy*0.06*side),
             (b0[0]+nx*sb*0.16-dx*0.16*lf, b0[1]+ny*sb*0.15-dy*0.16*lf),
             (b0[0]+nx*sb*0.07-dx*0.22*lf, b0[1]+ny*sb*0.06-dy*0.22*lf)]
        add_tube(V,F,pts,[0.024,0.020,0.014,0.005],0.019,tf,sides=6,zs=[z+0.026]*4)
    # 四爪
    for ci in range(4):
        ang=(ci-1.5)*0.42
        cdx=dx*math.cos(ang)-dy*math.sin(ang); cdy=dx*math.sin(ang)+dy*math.cos(ang)
        # bias claws outward slightly
        gx=cdx*0.85+nx*0.25; gy=cdy*0.85+ny*0.25; gL=math.hypot(gx,gy) or 1.0; gx/=gL; gy/=gL
        L=0.16 if ci in (1,2) else 0.13
        pts=[p2,(p2[0]+gx*L*0.5-nx*0.015,p2[1]+gy*L*0.5-ny*0.015),(p2[0]+gx*L,p2[1]+gy*L),(p2[0]+gx*L*1.15-nx*0.03,p2[1]+gy*L*1.15-ny*0.03)]
        add_tube(V,F,pts,[0.021,0.018,0.013,0.004],0.018,tf,sides=6,zs=[z+0.020]*4)

def add_dragon(V,F,tf):
    z=Z0+CL+0.001
    # 躯干：70 站
    N=70; pts=[]; ws=[]; hs=[]; zs=[]
    for i in range(N+1):
        t=i/N; x,y=dragon_body_pt(t); w=dragon_w(t)
        pts.append((x,y)); ws.append(w); hs.append(0.012+0.34*w); zs.append(z+0.002)
    add_tube(V,F,pts,ws,hs,tf,sides=10,zs=zs)
    # 背鳍：沿脊 34 片小圆锥/叶片
    for i in range(34):
        t=0.035+0.915*i/33
        x,y,dx,dy=dragon_body_pt_tan(t); w=dragon_w(t)
        h=0.020+0.016*math.sin(math.pi*t)
        b=(x-dx*0.045, y-dy*0.045); tip=(x-dx*0.10, y-dy*0.10)
        # 三角叶片（两面）
        A=(b[0],b[1]); B=(x+dx*0.025+(-dy)*0.0,y+dy*0.025); T=(tip[0]+(-dy)*h*0.9, tip[1]+dx*h*0.9)
        zb=z+hs[i]*0.0+0.012+0.34*w*0.65
        base=len(V); wt=[tx(A[0],A[1],tf),tx(B[0],B[1],tf),tx(T[0],T[1],tf)]
        for k,(wx,wy) in enumerate(wt):
            V.append((wx,wy,z+0.012+0.34*w+0.008)); V.append((wx,wy,z+0.006))
        # 3 棱柱小鳍
        for k in range(3):
            a0=base+k*2; b0=base+((k+1)%3)*2
            F.append((a0,b0,b0+1,a0+1))
        F.append((base,base+2,base+4)); F.append((base+1,base+5,base+3))
    # 鳞带：42 道横鳞弧，每道 5 点
    for i in range(42):
        t=0.05+0.90*i/41
        x,y,dx,dy=dragon_body_pt_tan(t); w=dragon_w(t)
        sx,sy=-dy,dx; hh=0.012+0.34*w
        ap=[]
        for u in (-0.82,-0.42,0.0,0.42,0.82):
            lx=x+sx*u*w; ly=y+sy*u*w
            bulge=dx*0.036*(1.0-u*u)+0.0
            ap.append((lx+bulge*0.6,ly+dy*0.036*(1.0-u*u)*0.75))
        zs2=[z+0.004+hh*math.sqrt(max(0.05,1-(u*0.86)**2))*0.96 for u in (-0.82,-0.42,0.0,0.42,0.82)]
        add_tube(V,F,ap,[0.008,0.008,0.008,0.008,0.007],[0.006]*5,tf,sides=5,zs=zs2)
    # 四足
    for k,t in enumerate((0.22,0.40,0.60,0.78)):
        x,y,dx,dy=dragon_body_pt_tan(t)
        # 朝向场地内侧
        side=1 if x<-0.05 else -1
        if k%2==1 and abs(x)<0.18: side=-side
        add_limb(V,F,t,side,tf,z)
    # 尾梢 3 缕火焰
    x,y,dx,dy=dragon_body_pt_tan(1.0)
    for kk,ang in enumerate((-0.55,0.0,0.55)):
        a=math.atan2(dy,dx)+ang
        b0=(x,y)
        pts=[b0,(b0[0]+math.cos(a)*0.12,b0[1]+math.sin(a)*0.12),
             (b0[0]+math.cos(a+0.35)*0.24,b0[1]+math.sin(a+0.35)*0.24),
             (b0[0]+math.cos(a+0.95)*0.30,b0[1]+math.sin(a+0.95)*0.30)]
        add_tube(V,F,pts,[0.032,0.027,0.019,0.006],0.022,tf,sides=7,zs=[z+0.010]*4)
    # ---- 头（俯视/微侧：V 形开口、角、须、鬃）----
    hx,hy=0.075,0.50
    skull_c=(hx,hy+0.09); add_ellipsoid(V,F,skull_c[0],skull_c[1],Z0+0.014,0.135,0.155,0.052,tf,seg=14,rings=8)
    # 上颌桥 + 吻端卷鼻
    sn=[(hx,hy-0.01),(hx-0.01,hy-0.10),(hx+0.005,hy-0.20),(hx,hy-0.275)]
    add_tube(V,F,sn,[0.060,0.056,0.050,0.062],0.038,tf,sides=8,zs=[Z0+0.016]*4)
    add_ellipsoid(V,F,hx,hy-0.285,Z0+0.016,0.078,0.055,0.038,tf,seg=10,rings=6)
    for sx in (-1,1):
        add_spiral(V,F,hx+sx*0.036,hy-0.275,0.024,0.007,1.15,0.4,-sx*1,0.010,0.010,tf,Z0+0.030,sides=5)
        # 上颌两唇棱
        lip=[(hx+sx*0.072,hy-0.015),(hx+sx*0.088,hy-0.11),(hx+sx*0.070,hy-0.21),(hx+sx*0.045,hy-0.255)]
        add_tube(V,F,lip,[0.045,0.042,0.036,0.026],0.032,tf,sides=7,zs=[Z0+0.014]*4)
        # 牙 4 枚（上唇内侧）
        for ti,ty in enumerate((-0.11,-0.155,-0.195,-0.23)):
            basep=(hx+sx*0.062,hy+ty); tip=(hx+sx*0.020,hy+ty-0.025)
            add_tube(V,F,[basep,tip],[0.014,0.003],0.012,tf,sides=5,zs=[Z0+0.022,Z0+0.024])
    # 下颌 U 形 + 舌卷
    jaw=[(hx-0.062,hy-0.02),(hx-0.078,hy-0.12),(hx-0.045,hy-0.215),(hx,hy-0.235),(hx+0.045,hy-0.215),(hx+0.078,hy-0.12),(hx+0.062,hy-0.02)]
    add_tube(V,F,jaw,[0.032,0.034,0.030,0.028,0.030,0.034,0.032],0.026,tf,sides=7,zs=[Z0+0.008]*7)
    add_spiral(V,F,hx,hy-0.135,0.070,0.024,1.05,-1.2,1,0.019,0.016,tf,Z0+0.018,sides=6)
    # 眼 + 眉棱 + 颊鳍
    for sx in (-1,1):
        add_ellipsoid(V,F,hx+sx*0.088,hy+0.105,Z0+0.058,0.034,0.037,0.030,tf,seg=10,rings=6)
        add_spiral(V,F,hx+sx*0.105,hy+0.135,0.052,0.016,1.0,-2.0,sx,0.017,0.015,tf,Z0+0.052,sides=6)
        add_spiral(V,F,hx+sx*0.145,hy+0.02,0.072,0.018,1.15,1.2,-sx,0.020,0.017,tf,Z0+0.016,sides=6)
        # 角：主干带分叉
        horn=[(hx+sx*0.058,hy+0.20),(hx+sx*0.115,hy+0.31),(hx+sx*0.155,hy+0.44),(hx+sx*0.125,hy+0.565),(hx+sx*0.065,hy+0.64)]
        add_tube(V,F,horn,[0.031,0.028,0.023,0.016,0.006],0.024,tf,sides=7,zs=[Z0+0.028]*5)
        branch=[(hx+sx*0.145,hy+0.40),(hx+sx*0.095,hy+0.50),(hx+sx*0.038,hy+0.565),(hx+sx*0.015,hy+0.64)]
        add_tube(V,F,branch,[0.020,0.016,0.011,0.004],0.018,tf,sides=6,zs=[Z0+0.030]*4)
        # 长须：S 形后掠
        wh=[(hx+sx*0.080,hy-0.155),(hx+sx*0.20,hy-0.145),(hx+sx*0.315,hy-0.05),(hx+sx*0.33,hy+0.085),(hx+sx*0.40,hy+0.20),(hx+sx*0.36,hy+0.33)]
        add_tube(V,F,wh,[0.019,0.018,0.016,0.013,0.010,0.004],0.014,tf,sides=6,zs=[Z0+0.020]*6)
        # 鬃毛 4 缕火焰卷
        for k,(a0,L,curl) in enumerate(((0.22,0.34,0.5),(-0.05,0.30,0.6),(-0.32,0.27,0.7),(-0.58,0.22,0.8))):
            basep=(hx+sx*0.100,hy+0.17)
            pts=[basep,
                 (basep[0]+sx*(0.10*math.sin(a0+0.6)+0.06), basep[1]+L*0.35),
                 (basep[0]+sx*(0.17*math.sin(a0+1.1)+0.04), basep[1]+L*0.68),
                 (basep[0]+sx*(0.12*math.sin(a0+1.6)+0.02), basep[1]+L*1.0)]
            add_tube(V,F,pts,[0.030,0.026,0.018,0.005],0.022,tf,sides=6,zs=[Z0+0.026]*4)

# ---------- 海水江崖 / 浪头 / 山峰 ----------
def add_wave_crest(V,F,cx,cy,sc,ang=0.0,mir=1,z=None):
    tf=(cx,YC+cy,ang); z=z if z is not None else Z0+CL+0.002
    # 浪脊引线 + 卷头
    r1=0.094*sc; r0=0.022*sc; start=-2.35 if mir>0 else -0.79
    spiral=spiral_pts(0,0,r1,r0,1.32,start,mir,34)
    # 尾部引线接螺旋外端
    p_start=spiral[0]; tanx=(-math.sin(start))*mir; tany=math.cos(start)*mir
    lead=[(p_start[0]-tanx*0.28*sc,p_start[1]-tany*0.28*sc),
          (p_start[0]-tanx*0.15*sc,p_start[1]-tany*0.15*sc),
          (p_start[0]-tanx*0.06*sc,p_start[1]-tany*0.06*sc)]
    pts=lead+spiral
    n=len(pts); wl=[0.020*sc if i<3 else 0.028*sc*(1.0-0.45*(i-3)/(n-4)) for i in range(n)]
    add_tube(V,F,pts,wl,0.021*sc,tf,sides=6,zs=[z]*n)
    # 副浪指
    p2=spiral_pts(0.10*sc*mir,0.05*sc,0.062*sc,0.016*sc,1.05,0.2,mir,20)
    add_tube(V,F,p2,[0.018*sc*(1.0-0.35*i/20) for i in range(21)],0.017*sc,tf,sides=6,zs=[z]*21)
    # 浪肩拱弧
    arc=[]
    for k in range(10):
        u=k/9.0; th=math.pi*u
        arc.append((-0.27*sc*math.cos(th)*mir, -0.02*sc + 0.075*sc*math.sin(th)))
    add_tube(V,F,arc,[0.022*sc*(0.55+0.45*math.sin(math.pi*k/9)) for k in range(10)],0.017*sc,tf,sides=6,zs=[z+0.001]*10)

def add_mountain(V,F,base_x,base_y,length,width,rot,tf_center=(0,YC,0)):
    # 山峰在局部绕 (base_x,base_y) 旋转 rot，沿 +Y 伸 length；输出到全局中心 tf_center
    ox,oy=tx(base_x,base_y,tf_center); ang=tf_center[2]+rot; tf=(ox,oy,ang)
    w=width/2; L=length
    outline=[(-w,0),(-w*0.86,L*0.10),(-w*0.96,L*0.22),(-w*0.66,L*0.34),(-w*0.72,L*0.46),(-w*0.40,L*0.58),(-w*0.28,L*0.74),(-w*0.08,L*0.88),(0,L), (w*0.10,L*0.84),(w*0.24,L*0.70),(w*0.42,L*0.54),(w*0.56,L*0.44),(w*0.70,L*0.32),(w*0.88,L*0.20),(w*0.92,L*0.08),(w,0)]
    n=len(outline)
    V2=[tx(p[0],p[1],tf) for p in outline]
    zb=Z0-0.006; zt=Z0+0.038
    base=len(V)
    for (x,y) in V2: V.append((x,y,zb))
    for (x,y) in V2: V.append((x,y,zt))
    # 侧壁
    for i in range(n):
        j=(i+1)%n
        F.append((base+i,base+j,base+n+j,base+n+i))
    # 顶/底三角化
    tri=tessellate_polygon([[Vector((x,y,0)) for (x,y) in V2]])
    for a,b,c in tri:
        F.append((base+n+a,base+n+b,base+n+c))
        F.append((base+c,base+b,base+a))
    # 山脊/皴线：4 主脊 + 2 侧脊，管贴顶面
    zr=zt+0.001
    ridges=[]
    ridges.append([(0,0.03*L),(-w*0.08,0.25*L),(w*0.07,0.47*L),(-w*0.03,0.68*L),(0,0.94*L)])
    ridges.append([(-w*0.42,0.03*L),(-w*0.38,0.22*L),(-w*0.22,0.40*L),(-w*0.12,0.56*L),(-w*0.05,0.70*L)])
    ridges.append([(w*0.40,0.04*L),(w*0.34,0.20*L),(w*0.20,0.36*L),(w*0.10,0.51*L)])
    ridges.append([(-w*0.64,0.08*L),(-w*0.58,0.19*L),(-w*0.42,0.29*L)])
    ridges.append([(w*0.62,0.09*L),(w*0.52,0.20*L),(w*0.36,0.29*L)])
    ridges.append([(w*0.06,0.20*L),(w*0.15,0.27*L),(w*0.10,0.35*L)])
    ridges.append([(-w*0.10,0.58*L),(-w*0.18,0.64*L),(-w*0.10,0.72*L)])
    for ri,rp in enumerate(ridges):
        ww=0.020 if ri==0 else 0.016
        add_tube(V,F,rp,[ww*(1.0-0.45*k/(len(rp)-1)) for k in range(len(rp))],0.011,tf,sides=5,zs=[zr+0.004]*len(rp))
    # 山脚浪圈 2 组
    for sx in (-1,1):
        add_spiral(V,F,sx*w*0.55,-0.005*L,0.060,0.016,1.1,1.0 if sx>0 else 4.1,-sx,0.019,0.018,tf,Z0+CL+0.004,sides=6)

# ---------- 主构建 ----------
def remove_old_relief():
    o=bpy.data.objects['ShengqinPlaza']; me=o.data
    bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    seen=set(); kill=[]
    for v in bm.verts:
        if v.index in seen: continue
        st=[v]; seen.add(v.index); comp=[]
        while st:
            u=st.pop(); comp.append(u)
            for e in u.link_edges:
                w=e.other_vert(u)
                if w.index not in seen: seen.add(w.index); st.append(w)
        xs=[u.co.x for u in comp]; ys=[u.co.y for u in comp]; zs=[u.co.z for u in comp]
        if min(xs)>-1.16 and max(xs)<1.16 and min(zs)>0.40 and max(zs)>0.46:
            if (-25.0<min(ys) and max(ys)<-23.8) or (-17.2<min(ys) and max(ys)<-15.5):
                kill.extend(comp)
    if kill:
        bmesh.ops.delete(bm,geom=kill,context='VERTS')
        bm.to_mesh(me); me.update(); print("V82_REMOVED_COMP_VERTS",len(kill))
    else: print("V82_REMOVED_COMP_VERTS 0")
    bm.free()

def build_relief():
    V=[]; F=[]
    # 1) 倒角石板主体
    hx=1.15; hy=5.03; ch=0.04
    outline=[(-hx+ch,-hy),(hx-ch,-hy),(hx,-hy+ch),(hx,hy-ch),(hx-ch,hy),(-hx+ch,hy),(-hx,hy-ch),(-hx,-hy+ch)]
    W2=[tx(x,y,(0,YC,0)) for (x,y) in outline]
    n=len(W2); base=len(V)
    for (x,y) in W2: V.append((x,y,BOT))
    for (x,y) in W2: V.append((x,y,Z0))
    for i in range(n):
        j=(i+1)%n; F.append((base+i,base+j,base+n+j,base+n+i))
    tri=tessellate_polygon([[Vector((x,y,0)) for (x,y) in W2]])
    for a,b,c in tri:
        F.append((base+n+a,base+n+b,base+n+c)); F.append((base+c,base+b,base+a))
    # 2) 边框：外卷边 + 内细线 + 连珠
    def rect(x,y,ch):
        return [(-x+ch,-y),(x-ch,-y),(x,y-ch),(x,y-ch),(x,hy*0+0)]  # unused
    rim=[(-1.13,-5.01),(1.13,-5.01),(1.13,5.01),(-1.13,5.01)]
    add_tube(V,F,rim,0.026,0.016,tf=(0,YC,0),sides=8,closed=True,zs=[Z0+0.010]*4)
    fil=[(-1.072,-4.952),(1.072,-4.952),(1.072,4.952),(-1.072,4.952)]
    add_tube(V,F,fil,0.009,0.008,tf=(0,YC,0),sides=6,closed=True,zs=[Z0+0.004]*4)
    # 连珠：沿 x=±1.088 与 y=±4.968
    bx=1.088; by=4.968
    for sx in (-1,1):
        for k in range(64):
            yy=-4.90+k*(9.80/63)
            add_ellipsoid(V,F,sx*bx,yy,Z0+0.008,0.0135,0.0135,0.012,(0,YC,0),seg=8,rings=4)
    for sy in (-1,1):
        for k in range(15):
            xx=-1.00+k*(2.0/14)
            add_ellipsoid(V,F,xx,sy*by,Z0+0.008,0.0135,0.0135,0.012,(0,YC,0),seg=8,rings=4)
    # 3) 双龙戏珠：龙 A 向上，龙 B 旋转 180°
    add_dragon(V,F,(0,YC,0))
    add_dragon(V,F,(0,YC,math.pi))
    # 4) 火焰宝珠
    add_ellipsoid(V,F,0,0,Z0+0.014,0.088,0.088,0.052,(0,YC,0),seg=16,rings=8)
    add_ellipsoid(V,F,0,0,Z0+0.060,0.026,0.026,0.012,(0,YC,0),seg=8,rings=4)
    for k in range(8):
        a=2*math.pi*k/8+0.2
        r1=0.095; L=0.21 if k%2==0 else 0.16
        pts=[]
        for j in range(8):
            t=j/7.0; rr=r1+L*0.55*t; th=a+0.55*t*(1 if k%2==0 else -1)
            pts.append((rr*math.cos(th),rr*math.sin(th)))
        add_tube(V,F,pts,[0.030*(1.0-0.80*j/7.0) for j in range(8)],0.023,tf=(0,YC,0),sides=6,zs=[Z0+0.014+0.02*(j/7.0) for j in range(8)])
    # 5) 如意云纹 14 组
    clouds=[(-0.74,-1.05,0.88,0.0,1),(0.74,-1.00,0.86,0.0,-1),(-0.74,1.02,0.86,0.0,1),(0.74,1.08,0.88,0.0,-1),
            (-0.76,-2.05,0.86,0.0,1),(0.76,-2.15,0.88,0.0,-1),(-0.76,2.15,0.88,0.0,1),(0.76,2.05,0.86,0.0,-1),
            (-0.76,-3.00,0.80,0.0,1),(0.76,-2.98,0.80,0.0,-1),(-0.76,3.00,0.80,0.0,1),(0.76,3.02,0.80,0.0,-1),
            (-0.56,-0.16,0.64,0.0,1),(0.56,0.16,0.64,0.0,-1)]
    for cx,cy,sc,ang,mi in clouds:
        add_cloud(V,F,cx,cy,sc,tf=(0,YC,0),mir=mi) if False else add_cloud_local(V,F,cx,cy,sc,ang,mi)
    # 6) 两端海水江崖
    for end in (-1,1):
        # 浪头 4 行，交错
        rows=[(3.60,0.82),(3.86,0.86),(4.12,0.92),(4.38,0.95)]
        for ri,(ya,sc) in enumerate(rows):
            off=0.0 if ri%2==0 else 0.15
            k=-3
            while k<=3:
                xx=off+k*0.30
                if abs(xx)<1.02:
                    if not (ri>=2 and abs(xx)<0.36) and not (ri==3 and abs(xx)<0.68):
                        yy=end*ya
                        mir=1 if (k+ri+end)%2==0 else -1
                        add_wave_crest(V,F,xx,yy,sc*(0.90+0.12*math.cos(k*1.7+ri)),ang=0.0,mir=mir)
                k+=1
        # 三重山崖：中峰高 1.42m 宽 0.50m，侧峰 0.92/0.78m
        if end<0:
            tf=(0,YC,0); by=-4.94; rot=0.0
        else:
            tf=(0,YC,0); by=4.94; rot=math.pi
        ox,oy=tx(0,by,tf)
        add_mountain(V,F,0,by,1.42,0.50,rot,tf)
        # 侧峰略向两侧倾
        ang1=-0.18 if end<0 else 0.18
        ang2=0.18 if end<0 else -0.18
        add_mountain(V,F,-0.57 if end<0 else 0.57,by,0.95,0.34,ang1*0.0+rot+ang1,tf)
        add_mountain(V,F,0.57 if end<0 else -0.57,by,0.82,0.31,rot+ang2,tf)
    return V,F

def add_cloud_local(V,F,cx,cy,sc,ang,mir):
    tf=(cx, YC+cy, ang)
    add_cloud(V,F,0,0,sc,tf=tf,mir=mir)

def run():
    remove_old_relief()
    for o in list(bpy.data.objects):
        if o.name.startswith('WM82_ImperialRoadRelief'):
            me=o.data; bpy.data.objects.remove(o,do_unlink=True)
            if me.users==0: bpy.data.meshes.remove(me)
    V,F=build_relief()
    me=bpy.data.meshes.new('WM82_ImperialRoadRelief'); me.from_pydata(V,[],F); me.update(calc_edges=True)
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    clay=bpy.data.materials.get('ClayGrey'); me.materials.append(clay); me['wm_v82']='ImperialRoad'
    # 法线重算
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces)); bm.to_mesh(me); bm.free()
    ob=bpy.data.objects.new('WM82_ImperialRoadRelief',me)
    col=bpy.data.collections.get('FullGarden') or bpy.context.scene.collection
    col.objects.link(ob); ob['wm_v82']='ImperialRoad'
    bpy.context.view_layer.update()
    xs=[v.co.x for v in me.vertices]; ys=[v.co.y for v in me.vertices]; zs=[v.co.z for v in me.vertices]
    print("V82_DONE verts",len(me.vertices),"polys",len(me.polygons),"bbox",(round(min(xs),2),round(min(ys),2),round(min(zs),2)),(round(max(xs),2),round(max(ys),2),round(max(zs),2)))
    print("V82_TOTAL_OBJS",len(bpy.data.objects),"VERTS",sum(len(x.data.vertices) for x in bpy.data.objects if x.type=='MESH'),"SPOLYS",len(bpy.data.objects['ShengqinPlaza'].data.polygons))
    bpy.ops.wm.save_mainfile(); print("V82_SAVED")

run()
