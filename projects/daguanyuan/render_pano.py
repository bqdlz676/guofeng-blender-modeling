# -*- coding: utf-8 -*-
"""360° 全景：Mitsuba 渲染 6 面 90° 透视立方体贴图（RGB + 深度 AOV），供 stitch_pano.py 拼等距柱状全景。
用法: MI_VARIANT=scalar_rgb python3 render_pano.py --face 832 --spp 160 --out renders/mi_pano
"""
import os, json, time, argparse, math
import numpy as np
import mitsuba as mi
import render_mi as rm

ROOT = os.path.dirname(os.path.abspath(__file__))
EXPORT = os.path.join(ROOT, 'mi_export')

FACES = [
    ('+X', (1, 0, 0), (0, 0, 1)),
    ('-X', (-1, 0, 0), (0, 0, 1)),
    ('+Y', (0, 1, 0), (0, 0, 1)),
    ('-Y', (0, -1, 0), (0, 0, 1)),
    ('+Z', (0, 0, 1), (0, 1, 0)),
    ('-Z', (0, 0, -1), (0, 1, 0)),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--face', type=int, default=832)
    ap.add_argument('--spp', type=int, default=160)
    ap.add_argument('--out', default='renders/mi_pano')
    ap.add_argument('--seed', type=int, default=101)
    ap.add_argument('--faces', default='all')
    args = ap.parse_args()
    outdir = os.path.join(ROOT, args.out); os.makedirs(outdir, exist_ok=True)
    meta = json.load(open(os.path.join(EXPORT, 'scene.json')))
    eye = meta['cameras']['Cam_Pano']['loc']
    sky = os.path.join(EXPORT, 'tex', 'sky.exr')
    if not os.path.exists(sky):
        rm.make_sky(sky)
    todo = FACES if args.faces == 'all' else [f for f in FACES if f[0] in args.faces.split(',')]
    F = args.face
    for i, (name, fwd, up) in enumerate(todo):
        fn = name.replace('+', 'p').replace('-', 'n')
        t0 = time.time()
        scene = rm.build_scene(meta, 'Cam_Pano', F, F, args.spp, fog=False, sky_path=sky)
        fw = np.array(fwd, np.float64); uw = np.array(up, np.float64); e = np.array(eye, np.float64)
        scene['sensor'] = {
            'type': 'perspective', 'fov': 90.0, 'fov_axis': 'x', 'near_clip': 0.05, 'far_clip': 900.0,
            'to_world': mi.ScalarTransform4f.look_at(origin=eye, target=(e + fw).tolist(), up=up),
            'sampler': {'type': 'independent', 'sample_count': int(args.spp)},
            'film': {'type': 'hdrfilm', 'width': F, 'height': F,
                     'rfilter': {'type': 'gaussian', 'stddev': 0.45}, 'pixel_format': 'rgb'},
        }
        sc = mi.load_dict(scene)
        img = np.array(mi.render(sc, spp=args.spp, seed=args.seed + i), dtype=np.float32)[..., :3]
        np.save(os.path.join(outdir, fn + '_linear.npy'), img)
        # 深度 AOV
        dd = dict(scene); dd['integrator'] = {'type': 'aov', 'aovs': 'dd.y:depth'}
        dd['sensor'] = dict(scene['sensor']); dd['sensor']['sampler'] = {'type': 'independent', 'sample_count': 4}
        scd = mi.load_dict(dd)
        dimg = np.array(mi.render(scd, spp=4, seed=args.seed + 50 + i), dtype=np.float32)[..., 0]
        np.save(os.path.join(outdir, fn + '_depth.npy'), dimg)
        print('PANO_FACE %s %dx%d spp=%d %.1fs' % (name, F, F, args.spp, time.time() - t0), flush=True)


if __name__ == '__main__':
    main()
