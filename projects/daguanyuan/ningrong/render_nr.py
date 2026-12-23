# -*- coding: utf-8 -*-
"""宁荣二府材质渲染：headless Cycles CPU，按相机输出成片。"""
import bpy, os, sys, time
BLEND = '/home/user/Doubao/chats/38454122521460994/blender-daguanyuan/ningrongerfu.blend'
bpy.ops.wm.open_mainfile(filepath=BLEND)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 4
scene.cycles.diffuse_bounces = 2
scene.cycles.glossy_bounces = 2
scene.cycles.transmission_bounces = 0
scene.cycles.transparent_max_bounces = 0
scene.render.use_persistent_data = True
scene.render.image_settings.file_format = 'PNG'
scene.view_settings.view_transform = 'AgX'
try:
    scene.view_settings.look = 'AgX - Medium High Contrast'
except Exception:
    pass
mode = os.environ.get('NR_MODE', 'preview')
views_env = os.environ.get('NR_VIEWS', '')
samples = int(os.environ.get('NR_SAMPLES', '8' if mode == 'preview' else '14'))
if mode == 'preview':
    out_dir = '/home/user/Doubao/chats/38454122521460994/out_nr/preview'
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
else:
    out_dir = '/home/user/Doubao/chats/38454122521460994/out_nr/render'
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 900
os.makedirs(out_dir, exist_ok=True)
scene.render.resolution_percentage = 100
CAMS = [
    ('Cam_Overview', '00_全府鸟瞰'),
    ('Cam_Street', '01_宁荣街东望'),
    ('Cam_Gate_Rong', '02_荣国府大门'),
    ('Cam_Gate_Ning', '03_宁国府大门'),
    ('Cam_RongHall', '04_荣禧堂正院'),
    ('Cam_RongOblique', '05_荣国府俯瞰'),
    ('Cam_RongRear', '06_荣国府后院'),
    ('Cam_NingHall', '07_宁国府大厅'),
    ('Cam_NingGarden', '08_会芳园'),
    ('Cam_RongJiamu', '09_贾母院'),
    ('Cam_NingZongci', '10_贾氏宗祠'),
    ('Cam_TianxiangLou', '11_天香楼'),
    ('Cam_ChuiHuaMen', '12_垂花门'),
]
sel = [int(x) for x in views_env.split(',') if x.strip()] if views_env.strip() else list(range(len(CAMS)))
for idx in sel:
    cam_name, out_name = CAMS[idx]
    cam = bpy.data.objects.get(cam_name)
    if cam is None:
        print('MISSING CAM', cam_name); continue
    scene.camera = cam
    scene.cycles.samples = int(os.environ.get(f'NR_SAMPLES_{idx}', samples))
    if idx == 0:
        scene.cycles.samples = max(samples, 20 if mode != 'preview' else samples)
    scene.render.filepath = os.path.join(out_dir, out_name + '.png')
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print(f'RENDERED {idx} {out_name} {time.time()-t0:.1f}s', flush=True)
print('DONE')
