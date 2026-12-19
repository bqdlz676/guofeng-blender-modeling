# -*- coding: utf-8 -*-
"""Render selected cameras from ximenfu_v6_ink.blend.
usage: blender -b ximenfu_v6_ink.blend --python render_v4.py -- --cams Cam_Gate,Cam_Hall --res 640x360 --samples 12 --out renders/preview
"""
import bpy, os, sys, time

argv = sys.argv
args = argv[argv.index('--') + 1:] if '--' in argv else []
opts = {'cams': 'Cam_Aerial', 'res': '640x360', 'samples': '12', 'out': 'renders/preview', 'prefix': ''}
i = 0
while i < len(args):
    k = args[i].lstrip('-')
    if k in opts and i + 1 < len(args):
        opts[k] = args[i + 1]; i += 2
    else:
        i += 1

scene = bpy.context.scene
w, h = [int(x) for x in opts['res'].lower().split('x')]
if 'pano' in opts['cams'].lower() or 'Cam_Pano' in opts['cams']:
    pass
scene.render.resolution_x = w
scene.render.resolution_y = h
scene.render.resolution_percentage = 100
scene.cycles.samples = int(opts['samples'])
scene.cycles.use_denoising = True
out_dir = os.path.join(os.path.dirname(bpy.data.filepath), opts['out'])
os.makedirs(out_dir, exist_ok=True)
cams = [c.strip() for c in opts['cams'].split(',') if c.strip()]
for cname in cams:
    cam = bpy.data.objects.get(cname)
    if cam is None:
        print('MISSING_CAM', cname); continue
    scene.camera = cam
    if cname == 'Cam_Pano':
        scene.render.resolution_x = 2048; scene.render.resolution_y = 1024
    else:
        scene.render.resolution_x = w; scene.render.resolution_y = h
    scene.render.filepath = os.path.join(out_dir, f'{opts["prefix"]}{cname}_0001.png')
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print('RENDERED', cname, '%.1fs' % (time.time() - t0), scene.render.filepath)