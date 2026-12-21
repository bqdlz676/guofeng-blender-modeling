# -*- coding: utf-8 -*-
"""v48 白模 Cycles CPU 渲染：从预减面副本 render_lod_v48.blend 渲染（由 make_render_lod_v48.py 生成）。
为什么：v47 的 Mitsuba PLY 路线盒式滤镜+独立采样低 spp 出“噪点方块”；4GB 内存下全量 PLY/全量 .blend 进渲染都会 OOM。
  改为单独进程减面另存 LOD 副本 + Cycles CPU + AgX 色调 + OIDN 降噪，出图干净且不驻留全量几何。
用法：blender -b render_lod_v48.blend -P render_wm_cycles_v48.py -- 输出.jpg 宽 高 spp 机位名 [locx locy locz tx ty tz lens]
机位名：L3 藕香榭正面 / H5 水榭侧视 / O2 全园俯视；也可直接给 7 个数字自定机位。
环境变量：WM_DENOISE=0/1  WM_VIEW=AgX|Standard  WM_EXPO=0.0  WM_SUN=3.0（主光强度）  WM_WORLD=0.55（天光强度）
"""
import bpy, os, sys, math, time

def _rss(tag):
    try:
        for ln in open('/proc/self/status'):
            if ln.startswith('VmRSS'):
                print('RSS', tag, ln.split()[1], 'kB', flush=True); break
    except Exception: pass
_rss('start')

from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
out = argv[0]; rx, ry, spp = int(argv[1]), int(argv[2]), int(argv[3])
CAMS = {
    'L3': (15, -42, 2.2, 36, -36, 3.0, 35),
    'H5': (21, -34, 2.2, 37, -36, 4.2, 32),
    'O2': (0, -63, 38, 0, 8, 4.5, 24),      # v51 重新构图：全园占满画幅，顶部天空只留一线
    'O2w': (0, -68, 45, 0, 5, 5, 24),       # v48 旧构图（保留可复现）
}
if len(argv) >= 11:
    cx, cy, cz, lx, ly, lz, lens = map(float, argv[4:11])
else:
    cx, cy, cz, lx, ly, lz, lens = CAMS[argv[4]]
t0 = time.time()

cam_d = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cam_d); bpy.context.scene.collection.objects.link(cam)
cam_d.lens = lens; cam.location = (cx, cy, cz)
d = Vector((lx, ly, lz)) - cam.location
cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
bpy.context.scene.camera = cam
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
# 本地部署渲染可用独显：WM_DEVICE=GPU + WM_GPU_BACKEND=OPTIX|CUDA|HIP|METAL|ONEAPI；默认 CPU（云端无 GPU 时沿用）
DEV = os.environ.get('WM_DEVICE', 'CPU').upper()
sc.cycles.device = 'GPU' if DEV == 'GPU' else 'CPU'
if DEV == 'GPU':
    try:
        prefs = bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type = os.environ.get('WM_GPU_BACKEND', 'OPTIX')
        prefs.get_devices()
        for dv in prefs.devices: dv.use = True
        print('GPU_DEVICES', [(dv.name, dv.type, dv.use) for dv in prefs.devices])
    except Exception as e:
        print('GPU_SETUP_FAIL', e)
sc.cycles.samples = spp
sc.cycles.use_denoising = os.environ.get('WM_DENOISE', '1') == '1'
try:
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception as e:
    print('DENOISER', e)
sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 2
sc.render.resolution_x = rx; sc.render.resolution_y = ry; sc.render.resolution_percentage = 100
# 色调：AgX 能把白模高光压住、不一片死白；没有就退回 Standard
vt = os.environ.get('WM_VIEW', 'AgX')
try:
    sc.view_settings.view_transform = vt
except Exception as e:
    print('VT_FAIL', vt, e); sc.view_settings.view_transform = 'Standard'
try:
    sc.view_settings.look = os.environ.get('WM_LOOK', 'AgX - Medium High Contrast')
except Exception as e:
    print('LOOK_FAIL', e)
try:
    sc.view_settings.exposure = float(os.environ.get('WM_EXPO', '0.0'))
except Exception: pass
print('VIEW', sc.view_settings.view_transform, sc.view_settings.look, flush=True)

# v50 水体：湖面/涟漪给一档冷灰带高光白模材质，让荷叶、涟漪、小岛从白地里读得出来（仍无彩无贴图）
if os.environ.get('WM_WATER', '1') == '1':
    wm = bpy.data.materials.new('WaterCool'); wm.use_nodes = True
    bs = wm.node_tree.nodes.get('Principled BSDF')
    if bs:
        bs.inputs['Base Color'].default_value = (0.30, 0.36, 0.44, 1)
        bs.inputs['Roughness'].default_value = 0.26
        for k in ('Specular IOR Level', 'Specular'):
            if k in bs.inputs: bs.inputs[k].default_value = 0.55; break
    for ob in bpy.data.objects:
        if ob.type == 'MESH' and ob.name in ('Water_Lake', 'Water_RippleField', 'Water_RippleRings'):
            ob.data = ob.data.copy(); ob.data.materials.clear(); ob.data.materials.append(wm)

# 世界：冷灰天光平色（HDRI 采样在 4GB 内存下不稳，且白模不需要）
w = bpy.data.worlds.new('W'); w.use_nodes = True
nt = w.node_tree; bg = nt.nodes['Background']
bg.inputs[0].default_value = (0.58, 0.63, 0.72, 1)
bg.inputs[1].default_value = float(os.environ.get('WM_WORLD', '0.55'))
sc.world = w
sun = float(os.environ.get('WM_SUN', '3.0'))
for nm, rot, en, ang in [('key', (math.radians(52), 0, math.radians(38)), sun, 3.0),
                         ('fill', (math.radians(66), 0, math.radians(-125)), sun * 0.26, 8.0),
                         ('rim', (math.radians(80), 0, math.radians(200)), sun * 0.16, 6.0)]:
    ld = bpy.data.lights.new(nm, 'SUN'); ld.energy = en; ld.angle = math.radians(ang)
    lo = bpy.data.objects.new(nm, ld); sc.collection.objects.link(lo); lo.rotation_euler = rot
sc.render.filepath = out; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 95

_rss('before_render')
t = time.time(); bpy.ops.render.render(write_still=True)
print('RENDER_SEC %.1f TOT %.1f' % (time.time() - t, time.time() - t0), flush=True)