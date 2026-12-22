# v98 牌坊额枋双龙素材预处理：改用 cnc-info 模型 4333 高浮雕实雕中国龙（299.8×196.1×57.1mm，635k 三角）。
# 为什么：v97 用 4346（234×300mm 圆形盘龙）整体横拉 4.1 倍，龙头/鳞爪被拉成细丝，实拍仍像绦带；
#       4333 本身是横向腾龙、体块粗壮、头大爪张，只需把龙头段保比例、躯干尾段舒展即可铺满半幅 4.6m 额枋。
# 坐标约定（米）：local x = 水平（从中央宝珠向外，0 为额枋中心）、local z = 竖向、local d = 离额枋表面浮雕深度。
# 来源：https://cnc-info.ru/katalog/zhivotnyie-pticzyi/barelef-kitajskij-drakon-model-4333.html
#      下载 /s3_download.php?id=13250，压缩包密码 cnc-info.ru；仅用其龙身几何做白模基座，不引入贴图/文字。
# 用法：blender -b --python prepare_dragon_relief_v98.py -- --src /path/animals_4333_1.stl --out ../assets/dragon_relief_v98.npz
import bpy, sys, os, numpy as np

def arg(name, default=None):
    a = sys.argv
    if '--' in a:
        a = a[a.index('--') + 1:]
    else:
        a = []
    return a[a.index(name) + 1] if name in a else default

SRC = arg('--src')
OUT = arg('--out')
if not SRC or not OUT:
    raise SystemExit('usage: blender -b --python prepare_dragon_relief_v98.py -- --src x.stl --out y.npz')

TARGET_H = 0.585       # 竖向吃满额枋 5.45–6.15 内的两道珠线之间（5.508–6.093）
X_HEAD = 0.240         # 龙头前端与中央火焰宝珠留空，避免与宝珠火焰穿插
X_MAX = 2.042          # 与 v97 占位一致，龙尾到内柱前留出柱边空隙
T_HEAD = 0.320         # 从龙头前端起 0.32m 内局部比例=1，保住龙头/须/角/前爪不被拉长
T_WIDTH = 0.090        # 过渡带 9cm，用 smoothstep 积分的缓入缓出把拉伸速率接到躯干
DEPTH_SCALE = 0.38     # 4333 原浮雕厚 57.1mm；缩放后 0.170m，再乘 0.38 得 0.065m 与玉石浅浮雕协调
DECIMATE = 0.28        # 63.5 万三角降到约 17.8 万/副本，四副本仍低于 v97 牌坊总面数
HEAD_NOTE = 'cnc-info.ru model 4333'

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.stl_import(filepath=SRC)
ob = bpy.context.selected_objects[0]
me = ob.data
print('SRC', len(me.vertices), len(me.polygons), flush=True)

n = len(me.vertices)
a = np.empty(n * 3, dtype=np.float32)
me.vertices.foreach_get('co', a)
a = a.reshape(-1, 3).astype(np.float64)

mn = a.min(0); mx = a.max(0)
cx = (mn[0] + mx[0]) * 0.5
cy = (mn[1] + mx[1]) * 0.5
s = TARGET_H / (mx[1] - mn[1])

# STL：x 水平（龙头在 -x）、y 竖向、z 朝外（背板 0 → 最凸 57mm）。
x = (a[:, 0] - cx) * s
z = (a[:, 1] - cy) * s
d = (a[:, 2] - mn[2]) * s * DEPTH_SCALE

t = x - x.min()
t_total = float(t.max())
extra = X_MAX - X_HEAD
# 积分：前 T_HEAD 保持 1:1；T_WIDTH 内平滑过渡到 f；其余按 f。解出恰好铺到 X_MAX 的 f。
denom = t_total - T_HEAD - 0.5 * T_WIDTH
factor = (extra - T_HEAD - 0.5 * T_WIDTH) / denom
assert factor > 1.5, ('unexpected stretch factor', factor)
L = t - T_HEAD
u = np.clip(L / T_WIDTH, 0.0, 1.0)
S = u ** 3 - 0.5 * u ** 4                      # ∫ smoothstep
integ_small = T_HEAD + L * (1.0 + (factor - 1.0) * S)
integ_big = T_HEAD + T_WIDTH * (0.5 + 0.5 * factor) + (L - T_WIDTH) * factor
integ = np.where(L <= 0, t, np.where(L <= T_WIDTH, integ_small, integ_big))
xw = X_HEAD + integ

print('STRETCH', round(float(t_total), 3), '->', round(float(xw.max()), 3), 'factor', round(float(factor), 3),
      'depth', round(float(d.max()), 4), 'T_HEAD', T_HEAD, flush=True)
print('LOCAL_BBOX', round(float(xw.min()), 3), round(float(xw.max()), 3),
      round(float(z.min()), 3), round(float(z.max()), 3), round(float(d.max()), 4), flush=True)

local = np.stack([xw, z, d], axis=1).astype(np.float32)
me.vertices.foreach_set('co', local.ravel())
me.update()

mod = ob.modifiers.new('dec_v98', 'DECIMATE')
mod.decimate_type = 'COLLAPSE'
mod.ratio = DECIMATE
bpy.context.view_layer.objects.active = ob
ob.select_set(True)
bpy.ops.object.modifier_apply(modifier=mod.name)

me = ob.data
nv = len(me.vertices)
va = np.empty(nv * 3, dtype=np.float32)
me.vertices.foreach_get('co', va)
va = va.reshape(-1, 3)
me.calc_loop_triangles()
nt = len(me.loop_triangles)
tri = np.empty(nt * 3, dtype=np.int32)
me.loop_triangles.foreach_get('vertices', tri)
tri = tri.reshape(-1, 3)
print('DECIMATED', nv, nt, flush=True)
os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
np.savez_compressed(OUT, verts=va.astype(np.float32), tris=tri.astype(np.int32))
print('SAVED', OUT, os.path.getsize(OUT), flush=True)
