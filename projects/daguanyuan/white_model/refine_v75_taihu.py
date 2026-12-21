"""v75 太湖石重塑：把共享 MASTER_bk_taihu1/2 两套扫描球块（63+58 件）换上 4 尊新塑太湖石——
   闭合异形环管（真穿孔/细颈/悬挑）+ 弯曲展脚石脊 + 截面五/八/十一褶“皱”，单材质 ClayGrey。
   纯建模，不改位置与尺度，仅替换 mesh data；经 MCP 在实时 GUI 会话内执行。"""
import bpy, hashlib, math
import numpy as np
import numpy as np, math

def rot(axis, ang):
    axis=np.asarray(axis,float); axis/=np.linalg.norm(axis); c=math.cos(ang); s=math.sin(ang)
    x,y,z=axis
    return np.array([[c+x*x*(1-c), x*y*(1-c)-z*s, x*z*(1-c)+y*s],
                     [y*x*(1-c)+z*s, c+y*y*(1-c), y*z*(1-c)-x*s],
                     [z*x*(1-c)-y*s, z*y*(1-c)+x*s, c+z*z*(1-c)]])

def smooth_noise(p, seed):
    x=p[...,0]; y=p[...,1]; z=p[...,2]
    return (0.55*np.sin(17.3*x+11.1*z+seed) + 0.30*np.sin(29.1*y-13.7*z+1.7*seed) + 0.25*np.sin(23.3*x+31.7*y+2.3*seed))

def make_loop(C0, U, V, W, a1, b1, r0, seed, nseg=88, nside=12, h2=0.24, h3=0.12, w1=0.18, rvar=0.30, flute=1.0, aspect=0.72):
    """闭合异形环管：椭圆主环 + 谐波畸变 + 沿管径收放 + 截面皱褶。返回 verts, faces。"""
    rng=np.random.RandomState(seed)
    ph=rng.uniform(0,2*math.pi,8)
    t=np.linspace(0,2*math.pi,nseg,endpoint=False)
    cu=np.cos(t); su=np.sin(t)
    ru = a1*(cu + h2*np.cos(2*t+ph[0]) + h3*np.cos(3*t+ph[1]))
    rv = b1*(su + h2*np.sin(2*t+ph[2]) + h3*np.sin(3*t+ph[3]) + 0.08)
    rw = w1*min(a1,b1)*(np.sin(t+ph[4]) + 0.5*np.sin(2*t+ph[5]))
    C = C0[None,:] + ru[:,None]*U[None,:] + rv[:,None]*V[None,:] + rw[:,None]*W[None,:]
    # 管径沿环收放：细颈/鼓节
    rr = r0*(0.78 + rvar*(0.62*np.cos(2*t+ph[6]) + 0.38*np.cos(3*t+ph[7])))
    rr = np.maximum(rr, r0*0.34)
    # 切向与截面基
    dC = np.roll(C,-1,axis=0) - np.roll(C,1,axis=0)
    T = dC/np.linalg.norm(dC,axis=1)[:,None]
    # N 倾向平面法向 W：使截面压扁于法向 → 侧面更薄、正面更宽
    N = np.zeros_like(C)
    for i in range(nseg):
        w = W - T[i]*np.dot(W,T[i]); w/=np.linalg.norm(w); N[i]=w
    B = np.cross(T,N); B/=np.linalg.norm(B,axis=1)[:,None]
    th=np.linspace(0,2*math.pi,nside,endpoint=False)
    verts=np.zeros((nseg,nside,3))
    for i in range(nseg):
        F = 1.0 + flute*(0.13*np.cos(5*th+2.0*t[i]+ph[0]) + 0.075*np.cos(8*th-3.0*t[i]+ph[2]) + 0.045*np.cos(11*th+4.0*t[i]+ph[3]))
        rb = rr[i]*F
        rn = rb*aspect   # 法向压扁
        verts[i] = C[i][None,:] + N[i][None,:]*(np.cos(th)*rn)[:,None] + B[i][None,:]*(np.sin(th)*rb)[:,None]
    # 3D 皱褶扰动（沿截面径向）
    dirs = verts - C[:,None,:]
    dn = np.linalg.norm(dirs,axis=2,keepdims=True)+1e-9
    verts = verts + dirs/dn * (0.0045*smooth_noise(verts/0.12, seed*0.7+1.0))[:,:,None]
    faces=[]
    for i in range(nseg):
        i2=(i+1)%nseg
        for j in range(nside):
            j2=(j+1)%nside
            a=i*nside+j; b=i2*nside+j; c=i2*nside+j2; d=i*nside+j2
            faces.append((d,c,b,a))
    return verts.reshape(-1,3), faces

def make_trunk(seed, xr=0.062, yr=0.040, H=0.50, bend=(0.02,-0.015), bulge=0.25, nz=34, nside=16):
    rng=np.random.RandomState(seed); ph=rng.uniform(0,2*math.pi,6)
    zs = np.linspace(0,1,nz)
    verts=[]
    for iz,tz in enumerate(zs):
        z = 0.012 + tz*H
        # 中心线弯曲
        cx = bend[0]*math.sin(tz*2.2+ph[0]*0.1) + 0.010*math.sin(tz*5.0+ph[1])
        cy = bend[1]*math.sin(tz*1.9+ph[2]) + 0.007*math.sin(tz*4.1+ph[3])
        prof = (0.72 + 0.36*math.sin(math.pi*tz)**0.8) * (1.0 + bulge*0.32*math.cos(2.0*math.pi*tz*1.6+ph[4]))
        prof *= (1.0 - 0.78*max(0.0,(tz-0.74)/0.26)**1.15)  # 顶部收尖成峰
        prof *= (0.86 + 0.14*min(1.0,tz/0.06)) + 0.42*math.exp(-(tz/0.15)**2)  # 底部展脚
        rx = xr*prof; ry = yr*prof
        for k in range(nside):
            th=2*math.pi*k/nside
            F = 1.0 + 0.19*math.cos(5*th+2.4*tz*2*math.pi+ph[0]) + 0.11*math.cos(8*th-1.7*tz*2*math.pi+ph[2]) + 0.06*math.cos(13*th+ph[3])
            x = cx + rx*F*math.cos(th)
            y = cy + ry*F*math.sin(th)
            verts.append((x,y,z))
    # 顶盖中心点
    verts.append((bend[0]*math.sin(2.2+ph[0]*0.1), bend[1]*math.sin(1.9+ph[2]), 0.012+H+0.012))
    top=len(verts)-1
    verts=np.array(verts)
    # noise
    ctr=np.array([0,0,0.3])
    d=verts-ctr; dn=np.linalg.norm(d,axis=1,keepdims=True)+1e-9
    verts = verts + d/dn*(0.0038*smooth_noise(verts/0.11, seed*1.3+2.0))[:,None]
    faces=[]
    for iz in range(nz-1):
        for k in range(nside):
            k2=(k+1)%nside
            a=iz*nside+k; b=iz*nside+k2; c=(iz+1)*nside+k2; d2=(iz+1)*nside+k
            faces.append((a,b,c,d2))
    base_ring=len(verts); verts=np.vstack([verts,[(0,0,0.004)]])
    for k in range(nside):
        faces.append((base_ring, (k+1)%nside, k))
    for k in range(nside):
        faces.append((top, (nz-1)*nside+k, (nz-1)*nside+(k+1)%nside))
    return verts, faces

def build_variant(spec):
    V=[]; F=[]
    def add(v,f):
        o=len(V); V.extend(v.tolist()); F.extend([tuple(i+o for i in ff) for ff in f])
    seed=spec['seed']; H=spec.get('trunk_H',0.50)
    v,f=make_trunk(seed, xr=spec['trunk'][0], yr=spec['trunk'][1], H=H, bend=spec.get('bend',(0.02,-0.01)), bulge=spec.get('bulge',0.25)); add(v,f)
    for li,ld in enumerate(spec['loops']):
        C0=np.array(ld['c'],float)
        # plane basis from rotation
        Rm=rot(ld.get('axis',(0,1,0)), math.radians(ld.get('tilt',0)))
        U=Rm@np.array(ld.get('U',(1,0,0)),float); Vv=Rm@np.array(ld.get('V',(0,0,1)),float); W=np.cross(U,Vv); W/=np.linalg.norm(W)
        if 'roll' in ld:
            Rz=rot(W, math.radians(ld['roll'])); U=Rz@U; Vv=Rz@Vv
        v,f=make_loop(C0,U,Vv,W, ld['a'], ld['b'], ld['r'], seed*31+li*7+3,
                      h2=ld.get('h2',0.24), h3=ld.get('h3',0.12), w1=ld.get('w1',0.16),
                      rvar=ld.get('rvar',0.32), flute=ld.get('flute',1.0), aspect=ld.get('aspect',0.72), nseg=ld.get('nseg',88), nside=12)
        add(v,f)
    V=np.array(V); 
    # normalize to canonical box
    mn=V.min(0); mx=V.max(0); ext=mx-mn
    tgt=np.array([0.210,0.320,0.585]); S=tgt/ext
    V=(V-(mn+mx)/2)*S; V[:,2]=(V[:,2]-V[:,2].min())+0.0
    V[:,2]+=0.002
    V[:,0]+=0.0
    return V,F

SPECS=[
 dict(name='A_Slim', seed=3, trunk=(0.042,0.030), trunk_H=0.47, bend=(0.026,-0.010), bulge=0.25, loops=[
   dict(c=(-0.040,0.004,0.315), a=0.056, b=0.215, r=0.026, tilt=-13, U=(1,0,0), V=(0,0,1), h2=0.24, h3=0.13, rvar=0.40, aspect=0.68),
   dict(c=(0.042,0.008,0.455), a=0.041, b=0.082, r=0.021, tilt=20, U=(1,0,0), V=(0,0,1), roll=14, h2=0.22, h3=0.10, rvar=0.32, aspect=0.72),
   dict(c=(0.036,-0.004,0.155), a=0.038, b=0.068, r=0.022, tilt=55, U=(1,0,0), V=(0,0,1), roll=18, h2=0.20, h3=0.08, rvar=0.28, aspect=0.74),
 ]),
 dict(name='B_TwinHoles', seed=11, trunk=(0.044,0.032), trunk_H=0.50, bend=(0.020,0.015), bulge=0.4, loops=[
   dict(c=(-0.030,0.006,0.195), a=0.060, b=0.112, r=0.028, tilt=8, U=(1,0,0), V=(0,0,1), h2=0.20, h3=0.10, rvar=0.34, aspect=0.72),
   dict(c=(0.024,0.000,0.420), a=0.059, b=0.100, r=0.026, tilt=-20, U=(1,0,0), V=(0,0,1), roll=-12, h2=0.24, h3=0.12, rvar=0.34, aspect=0.70),
   dict(c=(0.032,0.010,0.295), a=0.036, b=0.090, r=0.022, tilt=62, U=(1,0,0), V=(0,0,1), roll=10, h2=0.18, h3=0.08, rvar=0.28, aspect=0.74),
 ]),
 dict(name='C_Cantilever', seed=19, trunk=(0.042,0.030), trunk_H=0.45, bend=(-0.028,0.010), bulge=0.55, loops=[
   dict(c=(-0.034,0.004,0.305), a=0.062, b=0.225, r=0.027, tilt=27, U=(1,0,0), V=(0,0,1), h2=0.26, h3=0.13, rvar=0.38, aspect=0.68),
   dict(c=(0.040,-0.005,0.135), a=0.046, b=0.062, r=0.023, tilt=-42, U=(1,0,0), V=(0,0,1), roll=-25, h2=0.20, h3=0.10, rvar=0.30, aspect=0.72),
   dict(c=(0.000,0.008,0.485), a=0.038, b=0.050, r=0.020, tilt=10, U=(1,0,0), V=(0,0,1), h2=0.14, h3=0.08, rvar=0.26, aspect=0.72),
 ]),
 dict(name='D_Crinkled', seed=27, trunk=(0.055,0.040), trunk_H=0.40, bend=(0.018,0.014), bulge=0.62, loops=[
   dict(c=(-0.006,0.004,0.390), a=0.052, b=0.058, r=0.025, tilt=-8, U=(1,0,0), V=(0,0,1), h2=0.16, h3=0.09, rvar=0.30, aspect=0.72),
   dict(c=(-0.046,-0.004,0.225), a=0.042, b=0.098, r=0.024, tilt=30, U=(1,0,0), V=(0,0,1), roll=20, h2=0.22, h3=0.10, rvar=0.30, aspect=0.72),
   dict(c=(0.046,0.008,0.150), a=0.044, b=0.072, r=0.022, tilt=64, U=(1,0,0), V=(0,0,1), roll=8, h2=0.20, h3=0.08, rvar=0.26, aspect=0.74),
 ]),
]



def make_mesh(name, V, F, mat):
    me=bpy.data.meshes.new(name)
    me.from_pydata([tuple(float(c) for c in p) for p in V], [], [tuple(int(i) for i in f) for f in F])
    me.update(calc_edges=True)
    me.polygons.foreach_set('use_smooth', [True]*len(me.polygons))
    me.materials.append(mat)
    me["wm_v75"] = name
    return me

def run():
    clay=bpy.data.materials.get('ClayGrey')
    if clay is None: clay=bpy.data.meshes['MASTER_bk_taihu1'].materials[0]
    names=sorted(o.name for o in bpy.data.objects if o.type=='MESH' and o.data.name in ('MASTER_bk_taihu1','MASTER_bk_taihu2'))
    old=[bpy.data.meshes.get('MASTER_bk_taihu1'), bpy.data.meshes.get('MASTER_bk_taihu2')]
    print("V75_OLD", len(names), "meshes", [(m.name, m.users if m else None) for m in old])
    new=[]
    for sp in SPECS:
        V,F=build_variant(sp)
        me=make_mesh('WM75_Taihu_'+sp['name'], V, F, clay)
        new.append(me)
    cnt=[0]*len(new)
    for nm in names:
        o=bpy.data.objects[nm]
        k=int(hashlib.md5(nm.encode('utf-8')).hexdigest(),16)%len(new)
        o.data=new[k]; cnt[k]+=1
        o["wm_v75"]='WM75_Taihu_'+SPECS[k]['name']
    for m in old:
        if m is not None and m.users==0:
            bpy.data.meshes.remove(m)
    bpy.context.view_layer.update()
    print("V75_DONE swapped", len(names), "assign", cnt, "new_masters", [(m.name,len(m.vertices),len(m.polygons)) for m in new])
    print("V75_OLD_LEFT", [m.name for m in bpy.data.meshes if 'bk_taihu' in m.name])
    try:
        bpy.ops.wm.save_mainfile()
        print("V75_SAVED")
    except Exception as e:
        print("V75_SAVE_ERR", e)

run()
