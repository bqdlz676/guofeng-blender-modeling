"""v77 山石去重：补 v54 第15条余项——MASTER_boulder_01 112 件、rock_moss_set_01 29 件、_02 21 件仍共用单网格。
   不重做扫描细节，保留原石 50k/21k 顶点与 UV：对每套母版做 4~5 组保包围盒的形态变体（各向缩放+沿高剪切+低频鼓包+高频细噪），
   按对象名 md5 分配；纯几何 ClayGrey，标签 wm_v77，经 MCP 在 GUI 内执行保存。"""
import bpy, numpy as np, hashlib, math

def deform(base, name, sx, sy, shx, shy, amp, seed, fine=0.012):
    me = base.copy(); me.name = name
    n = len(me.vertices)
    co = np.empty(n*3, dtype=np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1,3).astype(np.float64)
    nor = np.empty(n*3, dtype=np.float32); me.vertices.foreach_get('normal', nor); nor = nor.reshape(-1,3).astype(np.float64)
    mn = co.min(0); mx = co.max(0); size = np.maximum(mx-mn, 1e-6); c = (mn+mx)/2
    u = (co - c) / size   # [-0.5,0.5]
    ux, uy, uz = u[:,0], u[:,1], u[:,2]
    rng = np.random.RandomState(seed)
    # 1) squash / stretch / shear along height
    x = ux*sx + shx*uz
    y = uy*sy + shy*uz
    z = uz
    # 2) low-frequency lobes (two octaves, different phases per axis)
    p = rng.uniform(0, 2*math.pi, 9)
    k1 = 2*math.pi
    x += amp*(0.95*np.sin(k1*(1.25*z + 0.80*y) + p[0]) + 0.45*np.sin(k1*(1.9*x - 1.1*z) + p[1]))
    y += amp*(0.95*np.sin(k1*(1.15*z - 0.85*x) + p[2]) + 0.45*np.sin(k1*(2.1*y + 1.3*z) + p[3]))
    z += amp*0.75*(0.9*np.sin(k1*(1.1*x + 0.9*y) + p[4]) + 0.4*np.sin(k1*(1.7*y - 1.2*x) + p[5]))
    v = np.stack([x,y,z], axis=1)
    # re-normalize to exact original bbox (keeps footprint/ground contact identical to base)
    vmn = v.min(0); vmx = v.max(0)
    v = (v - vmn) / np.maximum(vmx-vmn, 1e-6) * size + mn
    # 3) fine detail along original normals
    u2 = (v - c) / size
    f = fine * size.mean() * (np.sin(k1*(5.1*u2[:,0] + 3.3*u2[:,1] + 4.1*u2[:,2]) + p[6])
                              + 0.55*np.sin(k1*(8.3*u2[:,0] - 6.7*u2[:,1] + 2.9*u2[:,2]) + p[7])
                              + 0.3*np.sin(k1*(12.1*u2[:,2] + 9.0*u2[:,0]) + p[8]))
    # use spatial gradient for direction to avoid bad normals; normal-based pushes rock surface in/out
    v = v + nor * f[:,None]
    # final bbox lock
    vmn = v.min(0); vmx = v.max(0)
    v = (v - vmn) / np.maximum(vmx-vmn, 1e-6) * size + mn
    me.vertices.foreach_set('co', v.astype(np.float32).ravel())
    me.update()
    me["wm_v77"] = name
    return me

BOULDER_VARIANTS = [
    ("WM77_Boulder_A_Flat", 1.18, 0.90,  0.14,  0.00, 0.105),
    ("WM77_Boulder_B_Tall", 0.80, 0.86, -0.10,  0.04, 0.090),
    ("WM77_Boulder_C_Lean", 0.95, 1.06,  0.26,  0.14, 0.115),
    ("WM77_Boulder_D_Wide", 1.20, 1.10, -0.16, -0.08, 0.100),
    ("WM77_Boulder_E_Knot", 0.90, 0.96,  0.05,  0.02, 0.135),
]
MOSS1_VARIANTS = [
    ("WM77_Moss01_A", 1.15, 0.92, 0.05, 0.00, 0.045),
    ("WM77_Moss01_B", 0.86, 1.08, -0.04, 0.03, 0.055),
    ("WM77_Moss01_C", 1.03, 0.95, 0.02, -0.02, 0.035),
]
MOSS2_VARIANTS = [
    ("WM77_Moss02_A", 1.12, 0.94, 0.04, 0.00, 0.050),
    ("WM77_Moss02_B", 0.88, 1.09, -0.03, 0.03, 0.060),
    ("WM77_Moss02_C", 1.00, 0.90, 0.00, -0.02, 0.040),
]
PLANS = [
    ("MASTER_boulder_01", BOULDER_VARIANTS, 7711),
    ("MASTER_rock_moss_set_01", MOSS1_VARIANTS, 7721),
    ("MASTER_rock_moss_set_02", MOSS2_VARIANTS, 7731),
]

def run():
    total=0
    for src, specs, seed in PLANS:
        base = bpy.data.meshes[src]
        obs = sorted([o for o in bpy.data.objects if o.type=='MESH' and o.data==base], key=lambda o:o.name)
        new = [deform(base, nm, sx, sy, shx, shy, amp, seed+i*17) for i,(nm,sx,sy,shx,shy,amp) in enumerate(specs)]
        cnt=[0]*len(new)
        for o in obs:
            k = int(hashlib.md5(o.name.encode('utf-8')).hexdigest(), 16) % len(new)
            o.data = new[k]; o["wm_v77"] = new[k].name; cnt[k]+=1
        print("V77", src, "objs", len(obs), "assign", cnt, "new", [(m.name,len(m.vertices)) for m in new])
        base.use_fake_user = False
        if base.users == 0:
            bpy.data.meshes.remove(base); print("V77 removed old", src)
        total += len(obs)
    bpy.context.view_layer.update()
    print("V77_TOTAL_REASSIGNED", total)
    print("V77_OBJS", sum(1 for o in bpy.data.objects if o.type=='MESH' and str(o.get('wm_v77','')).startswith('WM77_')))
    print("V77_MESHES", [(m.name, len(m.vertices), m.users) for m in bpy.data.meshes if m.name.startswith('WM77_')])
    bpy.ops.wm.save_mainfile(); print("V77_SAVED")

run()
