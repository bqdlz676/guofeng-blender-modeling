# -*- coding: utf-8 -*-
"""Mitsuba 线性 npy + 深度图 → 成片调色（逐机位曝光/雾/辉光），并拼总览接触表。
用法: python3 grade_mi.py --dir renders/mi_final --out renders/final [--cams Cam_Aerial,...] [--sheet 1]
"""
import os, sys, argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import mi_post

CAMS = ['Cam_Aerial', 'Cam_Gate', 'Cam_Qinfang', 'Cam_Xiaoxiang', 'Cam_Yihong', 'Cam_Hengwu',
        'Cam_Daoxiang', 'Cam_Ouxiang', 'Cam_Tower', 'Cam_Interior', 'Cam_Lake']
LABEL = {
    'Cam_Aerial': '大观园 · 鸟瞰', 'Cam_Gate': '正门 · 大观园', 'Cam_Qinfang': '沁芳亭 · 沁芳桥',
    'Cam_Xiaoxiang': '潇湘馆 · 月洞门', 'Cam_Yihong': '怡红院', 'Cam_Hengwu': '蘅芜苑',
    'Cam_Daoxiang': '稻香村', 'Cam_Ouxiang': '藕香榭', 'Cam_Tower': '大观楼',
    'Cam_Interior': '怡红院 · 绛芸轩内室', 'Cam_Lake': '沁芳湖 · 柳岸',
}
GLOBAL = dict(fog_density=0.0034, fog_far=0.82, fog_color=(0.055, 0.075, 0.072), bloom=0.26,
              grain=0.0034, vignette=0.24, saturation=0.92, lift=(0.010, 0.016, 0.018),
              contrast=1.07, warm_hi=(1.04, 1.0, 0.95))
PROFILE = {
    'Cam_Aerial':     dict(exposure=2.95, fog_density=0.0024, fog_far=0.62, fog_color=(0.050, 0.075, 0.072), bloom=0.28, contrast=1.12, vignette=0.30, saturation=1.0, lift=(0.006, 0.011, 0.013)),
    'Cam_Gate':       dict(exposure=2.05),
    'Cam_Qinfang':    dict(exposure=2.25),
    'Cam_Xiaoxiang':  dict(exposure=2.12, fog_density=0.0022, fog_color=(0.052, 0.076, 0.074), vignette=0.26, contrast=1.06, saturation=0.98, lift=(0.012, 0.018, 0.020)),
    'Cam_Yihong':     dict(exposure=1.92),
    'Cam_Hengwu':     dict(exposure=2.38, fog_density=0.0040, fog_far=0.75),
    'Cam_Daoxiang':   dict(exposure=2.32),
    'Cam_Ouxiang':    dict(exposure=2.42, fog_density=0.0032),
    'Cam_Tower':      dict(exposure=2.02),
    'Cam_Interior':   dict(exposure=3.25, fog_density=0.0008, bloom=0.20, vignette=0.28, grain=0.006),
    'Cam_Lake':       dict(exposure=2.42, fog_density=0.0038, fog_far=0.78),
}


def grade_one(cam, indir, outdir, seed=7, denoise=True):
    lin = np.load(os.path.join(indir, cam + '_linear.npy'))
    dp = os.path.join(indir, cam + '_depth.npy')
    dep = np.load(dp) if os.path.exists(dp) else None
    kw = dict(GLOBAL); kw.update(PROFILE.get(cam, {}))
    if cam == 'Cam_Interior':
        # 内景点光间接照明噪声大：先截火光（firefly）再降噪，成片后补一遍非局部均值
        l = lin.mean(axis=2, keepdims=True)
        lin = lin * np.minimum(1.0, 2.2 / np.maximum(l, 1e-4))
    out = mi_post.develop(lin, depth=dep, seed=seed, denoise=denoise, **kw)
    if cam == 'Cam_Interior':
        try:
            import cv2
            out = cv2.fastNlMeansDenoisingColored(out, None, 9, 9, 7, 21)
        except Exception as exc:
            print('NLM_SKIP', exc)
    im = Image.fromarray(out)
    p = os.path.join(outdir, cam + '.jpg')
    im.save(p, quality=94)
    return im


def make_sheet(images, path, cols=3, tile_w=640, pad=10, bg=(10, 13, 14)):
    n = len(images)
    rows = (n + cols - 1) // cols
    tiles = []
    for cam, im in images:
        w, h = im.size
        th = int(round(tile_w * h / w))
        tiles.append((cam, im.resize((tile_w, th), Image.LANCZOS)))
    th = tiles[0][1].size[1]
    lab_h = 34
    W = cols * tile_w + (cols + 1) * pad
    H = rows * (th + lab_h) + (rows + 1) * pad
    sheet = Image.new('RGB', (W, H), bg)
    d = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc', 21)
    except Exception:
        font = ImageFont.load_default()
    for i, (cam, tim) in enumerate(tiles):
        r, c = divmod(i, cols)
        x = pad + c * (tile_w + pad)
        y = pad + r * (th + lab_h + pad)
        sheet.paste(tim, (x, y))
        d.text((x + 4, y + th + 5), LABEL.get(cam, cam), fill=(222, 205, 170), font=font)
    sheet.save(path, quality=92)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dir', default='renders/mi_final')
    ap.add_argument('--out', default='renders/final')
    ap.add_argument('--cams', default='')
    ap.add_argument('--sheet', type=int, default=1)
    ap.add_argument('--tile', type=int, default=640)
    ap.add_argument('--no-denoise', action='store_true')
    args = ap.parse_args()
    indir = os.path.join(os.path.dirname(os.path.abspath(__file__)), args.dir)
    outdir = os.path.join(os.path.dirname(os.path.abspath(__file__)), args.out)
    os.makedirs(outdir, exist_ok=True)
    cams = [c for c in args.cams.split(',') if c] if args.cams else CAMS
    done = []
    for i, cam in enumerate(cams):
        if not os.path.exists(os.path.join(indir, cam + '_linear.npy')):
            print('MISSING', cam); continue
        im = grade_one(cam, indir, outdir, seed=11 + i, denoise=not args.no_denoise)
        done.append((cam, im))
        print('GRADED %s %dx%d' % (cam, im.size[0], im.size[1]))
    if args.sheet and done:
        make_sheet(done, os.path.join(outdir, 'contact_sheet.jpg'), cols=3, tile_w=args.tile)
        print('SHEET_WRITTEN', os.path.join(outdir, 'contact_sheet.jpg'))


if __name__ == '__main__':
    main()
