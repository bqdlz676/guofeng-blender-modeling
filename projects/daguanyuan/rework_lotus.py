# -*- coding: utf-8 -*-
"""第六轮荷塘重排：撤掉铺满水面的均匀大叶盘，改为三簇疏密有致的荷丛 + 开阔倒影水面。"""
import bpy, os, math
ROOT = os.path.dirname(os.path.abspath(__file__)); PROC = os.path.join(ROOT, 'assets_proc'); coll = bpy.context.scene.collection
for o in list(bpy.data.objects):
    if o.name.startswith(('RealLilyPad_', 'RealLilyFlower_', 'RealWhitePad_', 'RealWhiteLotus_')):
        bpy.data.objects.remove(o, do_unlink=True)
def append_master(aid, key=None):
    with bpy.data.libraries.load(os.path.join(PROC, aid + '.blend'), link=False) as (df, dt):
        dt.objects = ['MASTER_' + aid]
    ob = dt.objects[0]
    key = key or aid
    for i, mm in enumerate(ob.data.materials):
        if mm is not None: mm.name = key if i == 0 else '%s_%d' % (key, i)
    coll.objects.link(ob); return ob
lotus = {'water_lily_pad': append_master('water_lily_pad'), 'water_lily_flower': append_master('water_lily_flower'), 'lotus_white': append_master('lotus_flower', 'lotus_white')}
def cam_xy(sx, dep):
    lat = (sx - 0.5) * 0.816 * dep
    return 25.2 - 0.961 * dep + 0.275 * lat, 10.0 + 0.275 * dep + 0.961 * lat
WZ = -0.340

def add_pad(name, x, y, s, rz, flower=None, fscale=0.82):
    z0 = WZ + 0.274 * s + 0.006
    c = bpy.data.objects.new(name, lotus['water_lily_pad'].data); coll.objects.link(c)
    c.location = (x, y, z0); c.rotation_euler = (0, 0, rz); c.scale = (s, s, s)
    if flower == 'pink':
        f = bpy.data.objects.new(name.replace('Pad', 'Flower'), lotus['water_lily_flower'].data); coll.objects.link(f)
        f.location = (x + 0.03 * s, y + 0.02 * s, z0 + 0.155 * s * 0.92); f.rotation_euler = (0, 0, rz * 1.7); f.scale = (s * fscale,) * 3
    return c

# (sx, dep, final_scale, rz, flower)
fg = [
    (0.98, 8.0, 0.34, 0.4, 'pink'), (0.86, 8.6, 0.32, 2.1, None), (1.06, 9.3, 0.37, 4.0, None), (0.74, 9.7, 0.34, 1.2, None),
    (0.94, 10.3, 0.38, 3.1, 'pink'), (0.66, 10.8, 0.32, 5.0, None), (0.82, 11.3, 0.36, 0.8, None), (1.02, 11.7, 0.34, 2.6, None),
    (0.72, 12.1, 0.35, 4.4, 'pink'), (0.90, 12.7, 0.38, 1.7, None), (0.63, 13.3, 0.33, 3.5, None), (0.80, 13.9, 0.36, 5.3, None),
]
mid = [
    (0.76, 17.0, 0.40, 0.2, None), (0.66, 18.2, 0.42, 2.3, 'pink'), (0.84, 19.0, 0.45, 4.2, None), (0.56, 20.0, 0.43, 1.1, None),
    (0.72, 21.2, 0.46, 3.0, None), (0.60, 22.4, 0.48, 5.1, 'pink'), (0.80, 23.6, 0.48, 0.7, None), (0.52, 24.8, 0.50, 2.5, None),
    (0.68, 26.0, 0.52, 4.6, 'pink'), (0.44, 27.2, 0.50, 1.5, None), (0.58, 28.6, 0.54, 3.6, None), (0.74, 30.0, 0.56, 0.3, None),
]
lf = [
    (0.02, 24.0, 0.44, 0.8, None), (0.12, 26.0, 0.47, 2.7, 'pink'), (0.20, 27.8, 0.49, 4.5, None), (0.05, 29.5, 0.51, 1.3, None),
    (0.16, 31.0, 0.53, 3.3, None), (0.25, 32.5, 0.55, 5.5, None), (0.06, 34.0, 0.57, 2.0, None),
    (0.06, 8.6, 0.32, 1.0, None), (0.17, 9.8, 0.35, 3.2, 'pink'), (0.04, 10.7, 0.31, 5.0, None), (0.14, 11.9, 0.35, 0.6, None),
]
idx = 0
for grp in (fg, mid, lf):
    for sx, dep, s, rz, fl in grp:
        x, y = cam_xy(sx, dep)
        add_pad('RealLilyPad_%02d' % idx, x, y, s, rz, fl); idx += 1
print('PADS', idx)
# 白莲：9 朵，点缀在中后景，叶盘比粉花略小
whites = [(0.88, 9.0, 0.18, 0.5), (0.70, 12.4, 0.19, 2.0), (0.62, 15.6, 0.20, 4.2),
          (0.78, 18.0, 0.21, 1.4), (0.54, 22.8, 0.22, 3.1), (0.66, 25.4, 0.23, 5.0),
          (0.42, 29.2, 0.24, 2.5), (0.14, 25.2, 0.21, 0.9), (0.18, 30.4, 0.23, 3.7)]
for i, (sx, dep, fs, rz) in enumerate(whites):
    x, y = cam_xy(sx, dep); ps = 0.28 + 0.025 * (i % 3); pz = WZ + 0.274 * ps + 0.006
    pad = bpy.data.objects.new('RealWhitePad_%02d' % i, lotus['water_lily_pad'].data); coll.objects.link(pad)
    pad.location = (x, y, pz); pad.rotation_euler = (0, 0, rz + 1.3); pad.scale = (ps, ps, ps)
    fl = bpy.data.objects.new('RealWhiteLotus_%02d' % i, lotus['lotus_white'].data); coll.objects.link(fl)
    fl.location = (x, y, pz - 0.274 * ps + 0.405 * fs + 0.004); fl.rotation_euler = (0, 0, rz); fl.scale = (fs, fs, fs)
for ob in lotus.values():
    try: bpy.data.objects.remove(ob, do_unlink=True)
    except Exception: pass
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'daguanyuan.blend'))
print('LOTUS_DONE')
