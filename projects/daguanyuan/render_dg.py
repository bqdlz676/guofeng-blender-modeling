# -*- coding: utf-8 -*-
"""渲染大观园机位。usage: blender -b daguanyuan.blend --python render_dg.py -- --cams Cam_Aerial --res 640x360 --samples 6 --out renders/preview"""
import bpy, os, sys, time
argv = sys.argv
args = argv[argv.index('--') + 1:] if '--' in argv else []
opts = {'cams': 'Cam_Aerial', 'res': '640x360', 'samples': '12', 'out': 'renders/preview', 'prefix': '', 'threads': '1'}
i = 0
while i < len(args):
    k = args[i].lstrip('-')
    if k in opts and i + 1 < len(args):
        opts[k] = args[i + 1]; i += 2
    else:
        i += 1
scene = bpy.context.scene
w, h = [int(x) for x in opts['res'].lower().split('x')]
scene.render.threads_mode = 'FIXED'
scene.render.threads = int(opts['threads'])
scene.cycles.samples = int(opts['samples'])
scene.cycles.use_denoising = True
out_dir = os.path.join(os.path.dirname(bpy.data.filepath), opts['out'])
os.makedirs(out_dir, exist_ok=True)
for cname in [c.strip() for c in opts['cams'].split(',') if c.strip()]:
    cam = bpy.data.objects.get(cname)
    if cam is None:
        print('MISSING_CAM', cname); continue
    scene.camera = cam
    if cname == 'Cam_Pano':
        scene.render.resolution_x, scene.render.resolution_y = 2048, 1024
    else:
        scene.render.resolution_x, scene.render.resolution_y = w, h
    scene.render.filepath = os.path.join(out_dir, f'{opts["prefix"]}{cname}_0001.png')
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print('RENDERED', cname, '%.1fs' % (time.time() - t0), scene.render.filepath, flush=True)
