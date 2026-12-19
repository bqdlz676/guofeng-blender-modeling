# -*- coding: utf-8 -*-
"""成片调色预览（东方古典电影管线 finalize_cinema）。
用法: python3 preview_grade.py --dir renders/lookX --cams Cam_Lake [--exp 1.05] [--sat 1.02] [--vig 0.34] [--fog 0.007] [--mist 0.2] --tag v
"""
import os, json, argparse
import numpy as np
from PIL import Image
import mi_post

ROOT = os.path.dirname(os.path.abspath(__file__))
OPT = dict(exposure=1.05, fog_density=0.0070, fog_max=0.92, mist_strength=0.20, mist_height=1.15,
           sky_gain=1.0, bloom_tight=0.30, bloom_wide=0.14, grain=0.008, vignette=0.34,
           saturation=1.02, contrast=0.16, sharpen=24)


def grade(lin, dep, cam_meta, cam, exposure=1.05, tag='v', outdir='renders/look1', **kw):
    o = dict(OPT); o['exposure'] = exposure; o.update(kw)
    out = mi_post.finalize_cinema(lin, dep, cam_meta, **o)
    p = os.path.join(ROOT, outdir, '%s_%s.jpg' % (cam, tag))
    Image.fromarray(out).save(p, quality=94)
    return p


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--dir', default='renders/look1')
    ap.add_argument('--cams', default='Cam_Qinfang,Cam_Yihong')
    ap.add_argument('--exp', type=float, default=1.05)
    ap.add_argument('--sat', type=float, default=1.02)
    ap.add_argument('--vig', type=float, default=0.34)
    ap.add_argument('--fog', type=float, default=0.0070)
    ap.add_argument('--fogmax', type=float, default=0.92)
    ap.add_argument('--mist', type=float, default=0.20)
    ap.add_argument('--misth', type=float, default=1.15)
    ap.add_argument('--skygain', type=float, default=1.0)
    ap.add_argument('--bloomt', type=float, default=0.30)
    ap.add_argument('--bloomw', type=float, default=0.14)
    ap.add_argument('--contrast', type=float, default=0.16)
    ap.add_argument('--grain', type=float, default=0.008)
    ap.add_argument('--shaft', type=float, default=0.38)
    ap.add_argument('--white', type=float, default=0.985)
    ap.add_argument('--tag', default='v4')
    a = ap.parse_args()
    meta = json.load(open(os.path.join(ROOT, 'mi_export', 'scene.json')))
    kw = dict(fog_density=a.fog, fog_max=a.fogmax, mist_strength=a.mist, mist_height=a.misth,
              sky_gain=a.skygain, bloom_tight=a.bloomt, bloom_wide=a.bloomw, vignette=a.vig,
              saturation=a.sat, contrast=a.contrast, grain=a.grain, shaft_strength=a.shaft, white=a.white)
    for cam in a.cams.split(','):
        lin = np.load(os.path.join(ROOT, a.dir, cam + '_linear.npy'))
        dep = np.load(os.path.join(ROOT, a.dir, cam + '_depth.npy'))
        print(grade(lin, dep, meta['cameras'][cam], cam, a.exp, a.tag, a.dir, **kw))
