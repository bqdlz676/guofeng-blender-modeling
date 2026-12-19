# -*- coding: utf-8 -*-
"""6 面立方体贴图 → 4096x2048 等距柱状线性全景 + 深度，并调色输出 pano_equirect.jpg。"""
import os, argparse
import numpy as np
from PIL import Image
import mi_post

ROOT = os.path.dirname(os.path.abspath(__file__))
FACES = [
    ('pX', (1, 0, 0), (0, 0, 1)),
    ('nX', (-1, 0, 0), (0, 0, 1)),
    ('pY', (0, 1, 0), (0, 0, 1)),
    ('nY', (0, -1, 0), (0, 0, 1)),
    ('pZ', (0, 0, 1), (0, 1, 0)),
    ('nZ', (0, 0, -1), (0, 1, 0)),
]


def sample_face(tex, cu, cv):
    """tex HxW(,C)；cu,cv 为面内连续像素坐标（-0.5..F-0.5）。双线性采样。"""
    H, W = tex.shape[:2]
    cu = np.clip(cu, 0, W - 1.001); cv = np.clip(cv, 0, H - 1.001)
    x0 = np.floor(cu).astype(np.int32); y0 = np.floor(cv).astype(np.int32)
    fx = (cu - x0)[..., None] if tex.ndim == 3 else (cu - x0)
    fy = (cv - y0)[..., None] if tex.ndim == 3 else (cv - y0)
    x1 = np.minimum(x0 + 1, W - 1); y1 = np.minimum(y0 + 1, H - 1)
    a = tex[y0, x0] * (1 - fx) + tex[y0, x1] * fx
    b = tex[y1, x0] * (1 - fx) + tex[y1, x1] * fx
    return a * (1 - fy) + b * fy


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dir', default='renders/mi_pano')
    ap.add_argument('--out', default='renders/final/pano_equirect.jpg')
    ap.add_argument('--w', type=int, default=4096)
    ap.add_argument('--exp', type=float, default=2.45)
    args = ap.parse_args()
    indir = os.path.join(ROOT, args.dir)
    F = np.load(os.path.join(indir, 'pX_linear.npy')).shape[0]
    Wp, Hp = args.w, args.w // 2
    u = (np.arange(Wp, dtype=np.float32) + 0.5) / Wp
    v = (np.arange(Hp, dtype=np.float32) + 0.5) / Hp
    lon = (u - 0.5) * 2 * np.pi
    lat = (0.5 - v) * np.pi
    cl = np.cos(lat)[:, None]; sl = np.sin(lat)[:, None]
    dx = cl * np.cos(lon)[None, :]; dy = cl * np.sin(lon)[None, :]; dz = np.broadcast_to(sl, (Hp, Wp))
    out = np.zeros((Hp, Wp, 3), np.float32)
    dep = np.zeros((Hp, Wp), np.float32)
    best = np.full((Hp, Wp), -2.0, np.float32)
    for name, fwd, up in FACES:
        f = np.array(fwd, np.float32); upv = np.array(up, np.float32)
        right = np.cross(f, upv); right /= np.linalg.norm(right)
        iup = np.cross(right, f)
        zc = dx * f[0] + dy * f[1] + dz * f[2]
        sel = zc > best
        if not sel.any():
            continue
        lin = np.load(os.path.join(indir, name + '_linear.npy'))
        dpt = np.load(os.path.join(indir, name + '_depth.npy'))
        xc = dx * right[0] + dy * right[1] + dz * right[2]
        yc = dx * iup[0] + dy * iup[1] + dz * iup[2]
        uu = xc[sel] / zc[sel]; vv = yc[sel] / zc[sel]
        cu = (uu * 0.5 + 0.5) * F - 0.5
        cv = (0.5 - vv * 0.5) * F - 0.5
        out[sel] = sample_face(lin, cu, cv)
        dep[sel] = sample_face(dpt, cu, cv)
        best[sel] = zc[sel]
        print('STITCH_FACE', name, int(sel.sum()))
    np.save(os.path.join(indir, 'pano_linear.npy'), out)
    np.save(os.path.join(indir, 'pano_depth.npy'), dep)
    # 调色：全景无暗角；曝光/雾与成片同系
    img = mi_post.develop(out, depth=dep, exposure=args.exp, fog_density=0.0034, fog_far=0.82,
                          fog_color=(0.055, 0.075, 0.072), bloom=0.26, grain=0.004, vignette=0.0,
                          saturation=0.92, lift=(0.010, 0.016, 0.018), contrast=1.07,
                          warm_hi=(1.04, 1.0, 0.95), denoise=True, seed=31, sky_mix=0.68)
    outp = os.path.join(ROOT, args.out); os.makedirs(os.path.dirname(outp), exist_ok=True)
    Image.fromarray(img).save(outp, quality=90)
    print('PANO_WRITTEN', outp, img.shape)


if __name__ == '__main__':
    main()
