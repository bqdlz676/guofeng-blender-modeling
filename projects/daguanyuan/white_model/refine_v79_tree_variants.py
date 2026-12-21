"""v79 柳/小乔木去重：补 v54 第22条（21 棵垂柳全用 MASTER_tree_small_02）与第21条一部分。
   保留 437,896v 原树网格细节/UV，numpy 做保根保高的空间形变（根部 t=0 位移为 0）：整体扭转+斜倚弧弯+树冠二/三瓣膨胀+各向缩放，
   生成 4 尊变体母版并按 md5 分配给 29 件 MASTER_tree_small_02 实例（垂柳/改名花树等），旧母版清 fake user 移除。标签 wm_v79。"""
import bpy, numpy as np, hashlib, math

VARIANTS = [
    # name, sx, sy, bend_x, bend_y, curve, twist_deg, swell, sw2, phase
    ("WM79_TreeSmall_A_Droop",   1.08, 0.94,  0.06, -0.05, -0.08,   8.0, 0.070, 0.030, 0.6),
    ("WM79_TreeSmall_B_Sway",    0.93, 1.04, -0.12,  0.06,  0.10, -12.0, 0.060, 0.025, 2.1),
    ("WM79_TreeSmall_C_Twist",   1.00, 1.00,  0.03,  0.08, -0.05,  20.0, 0.080, 0.040, 4.0),
    ("WM79_TreeSmall_D_TwinLobe",1.10, 1.06, -0.04, -0.09,  0.07,   6.0, 0.110, 0.060, 5.3),
]

def deform(base, name, sx, sy, bx, by, curve, twist_deg, swell, sw2, phase):
    me = base.copy(); me.name = name
    n = len(me.vertices)
    co = np.empty(n*3, dtype=np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1,3).astype(np.float64)
    mn = co.min(0); mx = co.max(0); H = max(mx[2]-mn[2], 1e-6)
    low = co[co[:,2] < mn[2] + 0.04*H]
    cx, cy = (low[:,0].mean() if len(low) else 0.0), (low[:,1].mean() if len(low) else 0.0)
    t = np.clip((co[:,2]-mn[2])/H, 0.0, 1.0)
    rx = co[:,0]-cx; ry = co[:,1]-cy
    ang = math.radians(twist_deg) * t
    ca = np.cos(ang); sa = np.sin(ang)
    x1 = rx*ca - ry*sa; y1 = rx*sa + ry*ca
    th = np.arctan2(y1, x1); rr = np.sqrt(x1*x1 + y1*y1)
    sw = 1.0 + swell*np.sin(2*th + phase)*(t**0.75) + sw2*np.sin(3*th - phase*0.7)*(t**1.2)
    x2 = x1*sx*sw; y2 = y1*sy*sw
    # arc bend: zero at root, max at top; curve adds mid-height bow opposite to top lean
    x3 = cx + x2 + H*(bx*(t**1.8) + curve*np.sin(math.pi*t)*(t**1.1))
    y3 = cy + y2 + H*(by*(t**1.8) - curve*0.6*np.sin(math.pi*t)*(t**1.1))
    z3 = co[:,2]
    v = np.stack([x3,y3,z3], axis=1)
    me.vertices.foreach_set('co', v.astype(np.float32).ravel())
    me.update()
    me["wm_v79"] = name
    return me

def run():
    base = bpy.data.meshes['MASTER_tree_small_02']
    obs = sorted([o for o in bpy.data.objects if o.type=='MESH' and o.data==base], key=lambda o:o.name)
    new = [deform(base, *spec) for spec in VARIANTS]
    cnt=[0]*len(new)
    for o in obs:
        k = int(hashlib.md5(o.name.encode('utf-8')).hexdigest(), 16) % len(new)
        o.data = new[k]; o["wm_v79"] = new[k].name; cnt[k]+=1
    print("V79 objs", len(obs), "assign", cnt, "new", [(m.name, len(m.vertices)) for m in new])
    base.use_fake_user = False
    if base.users == 0:
        bpy.data.meshes.remove(base); print("V79 removed old base")
    print("V79_LEFT_BASE_USERS", [m.users for m in bpy.data.meshes if m.name=='MASTER_tree_small_02'])
    bpy.context.view_layer.update()
    print("V79_TOTAL_OBJS", len(bpy.data.objects), "VERTS", sum(len(o.data.vertices) for o in bpy.data.objects if o.type=='MESH'))
    bpy.ops.wm.save_mainfile(); print("V79_SAVED")

run()
