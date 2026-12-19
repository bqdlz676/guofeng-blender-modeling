# -*- coding: utf-8 -*-
"""单独渲染深度图（避免与 beauty 场景同时驻留内存导致 4GB 机器 OOM）。"""
import os, json, argparse, numpy as np, mitsuba as mi
mi.set_variant(os.environ.get('MI_VARIANT', 'scalar_rgb'))
import render_mi as R

ap = argparse.ArgumentParser()
ap.add_argument('--cams', required=True)
ap.add_argument('--res', default='1920x1080')
ap.add_argument('--out', required=True)
ap.add_argument('--fog', type=int, default=0)
a = ap.parse_args()
W, H = [int(v) for v in a.res.lower().split('x')]
meta = json.load(open(os.path.join(R.EXPORT, 'scene.json')))
os.makedirs(os.path.join(R.ROOT, a.out), exist_ok=True)
sky = os.path.join(R.EXPORT, 'tex', 'sky.exr')
for i, cam in enumerate([c for c in a.cams.split(',') if c]):
    d = R.build_scene(meta, cam, W, H, 4, fog=bool(a.fog), sky_path=sky)
    d['integrator'] = {'type': 'aov', 'aovs': 'dd.y:depth'}
    d['sensor']['sampler']['sample_count'] = 4
    sc = mi.load_dict(d)
    dimg = np.array(mi.render(sc, spp=4, seed=101 + i), dtype=np.float32)
    np.save(os.path.join(R.ROOT, a.out, cam + '_depth.npy'), dimg[..., 0].astype(np.float32))
    print('DEPTH_DONE', cam, dimg.shape, flush=True)
