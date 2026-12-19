# 单独进程只渲深度 AOV：4GB 内存下避免与色彩渲染同时持有两份场景导致 OOM
import os, sys, json, argparse, numpy as np, mitsuba as mi
from PIL import Image
import render_mi, dg_sky
mi.set_variant(os.environ.get('MI_VARIANT', 'scalar_rgb'))
ap = argparse.ArgumentParser(); ap.add_argument('--cams', required=True); ap.add_argument('--res', default='960x540'); ap.add_argument('--out', required=True); ap.add_argument('--spp', type=int, default=2)
a = ap.parse_args(); W, H = [int(v) for v in a.res.lower().split('x')]
meta = json.load(open('mi_export/scene.json')); outdir = os.path.join(render_mi.ROOT, a.out); os.makedirs(outdir, exist_ok=True)
sky = os.path.join(render_mi.EXPORT, 'tex', 'sky.exr')
for cam in a.cams.split(','):
    d = render_mi.build_scene(meta, cam, W, H, a.spp, fog=True, sky_path=sky)
    d['integrator'] = {'type': 'aov', 'aovs': 'dd.y:depth'}
    d['sensor']['sampler']['sample_count'] = a.spp
    for k in list(d.keys()):
        if k.startswith('shape_'): d[k].pop('medium', None)
    scene = mi.load_dict(d); img = np.array(mi.render(scene, spp=a.spp, seed=101), dtype=np.float32)
    np.save(os.path.join(outdir, cam + '_depth.npy'), img[..., 0].astype(np.float32)); print('DEPTH_DONE', cam, float(img[...,0].max()))
