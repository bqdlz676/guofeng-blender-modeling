# -*- coding: utf-8 -*-
"""Furniture, textiles, ceramics and tabletop props."""
import math, random
from mathutils import Vector
from x4_core import (MATS as M, mesh_obj, box, beam_between, cyl, lathe, tubes_multi, tube, quad_uv,
                     sphere, text_obj, get_coll, STATS)
from x4_arch import boxes_mesh, plaque, vertical_text


def _p(cx, cy, rot, lx, ly):
    c, s = math.cos(rot), math.sin(rot)
    return cx + lx * c - ly * s, cy + lx * s + ly * c


def fbox(name, cx, cy, rot, lx, ly, lz0, sx, sy, sz, mat, coll):
    px, py = _p(cx, cy, rot, lx, ly)
    return box(name, px, py, lz0, sx, sy, sz, mat, coll, rot)


# ---------------------------------------------------------------- tables & chairs
def long_table(name, cx, cy, z0, w, d, h, coll, rot=0.0, mat_top=None, mat_leg=None, style='altar'):
    mat_top = mat_top or M['walnut']; mat_leg = mat_leg or M['wood_dark']
    # top slab with overhang
    fbox(name + '_top', cx, cy, rot, 0, 0, z0 + h - 0.085, w, d, 0.085, mat_top, coll)
    # raised end flanges for altar table
    if style == 'altar':
        for sx in (-1, 1):
            fbox(name + '_flange', cx, cy, rot, sx * (w / 2 - 0.09), 0, z0 + h + 0.0, 0.11, d + 0.08, 0.16, mat_top, coll)
        # apron
        fbox(name + '_apron', cx, cy, rot, 0, 0, z0 + h - 0.24, w * 0.86, d * 0.72, 0.16, mat_leg, coll)
        # carved cloud brackets under apron
        for sx in (-1, 1):
            fbox(name + '_bracket', cx, cy, rot, sx * (w * 0.36), 0, z0 + h - 0.42, 0.42, d * 0.62, 0.20, mat_leg, coll)
        # legs (recessed near ends)
        for sx in (-1, 1):
            for sy in (-1, 1):
                fbox(name + '_leg', cx, cy, rot, sx * (w * 0.42), sy * (d * 0.36), z0, 0.14, 0.10, h - 0.085, mat_leg, coll)
        # stretcher + side panels
        for sy in (-1, 1):
            fbox(name + '_stretch', cx, cy, rot, 0, sy * (d * 0.36), z0 + 0.22, w * 0.80, 0.065, 0.075, mat_leg, coll)
        fbox(name + '_footrail', cx, cy, rot, 0, 0, z0 + 0.06, w * 0.80, 0.07, 0.07, mat_leg, coll)
    elif style == 'desk':
        fbox(name + '_apron', cx, cy, rot, 0, 0, z0 + h - 0.22, w * 0.92, d * 0.84, 0.14, mat_leg, coll)
        for sx in (-1, 1):
            for sy in (-1, 1):
                fbox(name + '_leg', cx, cy, rot, sx * (w * 0.44), sy * (d * 0.40), z0, 0.11, 0.09, h - 0.085, mat_leg, coll)
        for sy in (-1, 1):
            fbox(name + '_stretch', cx, cy, rot, 0, sy * (d * 0.40), z0 + 0.20, w * 0.86, 0.05, 0.06, mat_leg, coll)
    else:
        fbox(name + '_apron', cx, cy, rot, 0, 0, z0 + h - 0.21, w * 0.90, d * 0.80, 0.13, mat_leg, coll)
        for sx in (-1, 1):
            for sy in (-1, 1):
                fbox(name + '_leg', cx, cy, rot, sx * (w * 0.43), sy * (d * 0.38), z0, 0.10, 0.085, h - 0.085, mat_leg, coll)


def chair(name, cx, cy, z0, rot, coll, mat=None, high=False, cushion=True, armrests=False):
    mat = mat or M['walnut']
    sw, sd, sh = 0.64, 0.56, 0.48
    # seat frame and panel
    fbox(name + '_seat', cx, cy, rot, 0, 0, z0 + sh - 0.07, sw, sd, 0.075, mat, coll)
    if cushion:
        fbox(name + '_cush', cx, cy, rot, 0, 0.01, z0 + sh + 0.005, sw - 0.12, sd - 0.12, 0.055, M['fabric_red'], coll)
    for sx in (-1, 1):
        for sy in (-1, 1):
            fbox(name + '_leg', cx, cy, rot, sx * (sw / 2 - 0.065), sy * (sd / 2 - 0.065), z0, 0.065, 0.065, sh - 0.07, mat, coll)
    # stretchers
    for sy in (-1, 1):
        fbox(name + '_str', cx, cy, rot, 0, sy * (sd / 2 - 0.065), z0 + 0.15, sw - 0.12, 0.035, 0.045, mat, coll)
    for sx in (-1, 1):
        fbox(name + '_str2', cx, cy, rot, sx * (sw / 2 - 0.065), 0, z0 + 0.22, 0.035, sd - 0.12, 0.04, mat, coll)
    # backrest posts
    bh = 1.08 if not high else 1.22
    for sx in (-1, 1):
        fbox(name + '_bpost', cx, cy, rot, sx * (sw / 2 - 0.06), sd / 2 - 0.03, z0 + sh, 0.06, 0.06, bh - sh + 0.02, mat, coll)
    # top rail and splat
    fbox(name + '_toprail', cx, cy, rot, 0, sd / 2 - 0.03, z0 + bh, sw, 0.075, 0.085, mat, coll)
    fbox(name + '_midrail', cx, cy, rot, 0, sd / 2 - 0.035, z0 + sh + 0.42, sw - 0.12, 0.04, 0.065, mat, coll)
    # central splat with carved look
    fbox(name + '_splat', cx, cy, rot, 0, sd / 2 - 0.02, z0 + sh + 0.08, 0.20, 0.032, 0.44 if not high else 0.56, mat, coll)
    fbox(name + '_splatcap', cx, cy, rot, 0, sd / 2 - 0.02, z0 + sh + 0.24, 0.26, 0.04, 0.07, mat, coll)
    # backrest side uprights (openwork)
    for sx in (-1, 1):
        fbox(name + '_bup', cx, cy, rot, sx * (sw / 2 - 0.16), sd / 2 - 0.03, z0 + sh + 0.07, 0.035, 0.04, bh - sh - 0.08, mat, coll)
    if armrests or high:
        for sx in (-1, 1):
            fbox(name + '_arm', cx, cy, rot, sx * (sw / 2 - 0.02), 0.02, z0 + sh + 0.30, 0.075, sd - 0.02, 0.065, mat, coll)
            fbox(name + '_armpost', cx, cy, rot, sx * (sw / 2 - 0.06), -sd / 2 + 0.06, z0 + sh, 0.06, 0.06, 0.30, mat, coll)


def drum_stool(name, cx, cy, z0, coll, r=0.24, h=0.46, mat=None):
    mat = mat or M['walnut']
    lathe(name, cx, cy, [(r * 0.80, z0), (r * 1.02, z0 + 0.05), (r * 0.94, z0 + h * 0.5), (r * 1.02, z0 + h - 0.05), (r * 0.80, z0 + h)],
          mat, coll, 16, True)
    cyl(name + '_band', cx, cy, z0 + h * 0.46, r * 0.99, 0.035, M['brass'], coll, 16, r * 0.99, cap=False)


# ---------------------------------------------------------------- bed / vanity / rack / screen
def bed_canopy(name, cx, cy, z0, coll, side='left', fabric_mat=None):
    """Large 拔步床, long axis along y, head at +y; width 2.4 (x) x length 2.7 (y)."""
    W, L, H = 2.45, 2.75, 2.15
    wood = M.get('bedwood', M['walnut'])
    # platform base
    box(name + '_base', cx, cy, z0, W + 0.16, L + 0.16, 0.30, M['wood_dark'], coll)
    box(name + '_mattress', cx, cy, z0 + 0.30, W - 0.06, L - 0.06, 0.16, M['silk_cream'], coll)
    # posts four corners + front rail posts
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(name + '_post', cx + sx * (W / 2 - 0.04), cy + sy * (L / 2 - 0.04), z0 + 0.28, 0.11, 0.11, H - 0.28, wood, coll)
    # canopy top frame
    box(name + '_topF', cx, cy - L / 2 + 0.04, z0 + H - 0.14, W + 0.18, 0.10, 0.13, wood, coll)
    box(name + '_topB', cx, cy + L / 2 - 0.04, z0 + H - 0.14, W + 0.18, 0.10, 0.13, wood, coll)
    box(name + '_topL', cx - W / 2 + 0.04, cy, z0 + H - 0.14, 0.10, L, 0.13, wood, coll)
    box(name + '_topR', cx + W / 2 - 0.04, cy, z0 + H - 0.14, 0.10, L, 0.13, wood, coll)
    # top lattice valance and canopy board
    box(name + '_roofboard', cx, cy, z0 + H - 0.015, W + 0.10, L + 0.10, 0.05, M['wood_plank'], coll)
    specs = []
    n = 13
    for i in range(n + 1):
        specs.append((cx - W / 2 + 0.10 + (W - 0.2) * i / n, cy - L / 2 + 0.02, z0 + H - 0.46, 0.035, 0.055, 0.34))
        specs.append((cx - W / 2 + 0.10 + (W - 0.2) * i / n, cy + L / 2 - 0.02, z0 + H - 0.46, 0.035, 0.055, 0.34))
    for i in range(1, 4):
        specs.append((cx + W / 2 - 0.02, cy - L / 2 + 0.1 + (L - 0.2) * i / 4, z0 + H - 0.46, 0.055, 0.035, 0.34))
        specs.append((cx - W / 2 + 0.02, cy - L / 2 + 0.1 + (L - 0.2) * i / 4, z0 + H - 0.46, 0.055, 0.035, 0.34))
    boxes_mesh(name + '_valance', specs, wood, coll)
    # bed board head panel with carved frame
    box(name + '_head1', cx, cy + L / 2 - 0.10, z0 + 0.42, W - 0.16, 0.07, 0.78, wood, coll)
    box(name + '_head2', cx, cy + L / 2 - 0.15, z0 + 0.62, W - 0.55, 0.05, 0.42, M['silk_green'], coll)
    # side lattice panels (half height)
    for sx in (-1, 1):
        box(name + '_sidepanel', cx + sx * (W / 2 - 0.02), cy + 0.25, z0 + 0.44, 0.06, L * 0.52, 0.30, wood, coll)
        box(name + '_sidein', cx + sx * (W / 2 - 0.055), cy + 0.25, z0 + 0.50, 0.03, L * 0.46, 0.18, M['paper_dim'], coll)
    # hanging bed curtains (front sides and back sides), folded sheet mesh
    fabric_mat = fabric_mat or M['fabric_red']
    rng = random.Random(11)

    def curtain(nm, x0, x1, y, nz=2, mat=None):
        nx, nzz = 14, 12
        verts = []; faces = []
        for i in range(nx):
            u = i / (nx - 1)
            for j in range(nzz):
                v = j / (nzz - 1)
                px = x0 + (x1 - x0) * u
                fold = 0.055 * math.sin(u * math.pi * 9) * (0.25 + 0.75 * (1 - v)) + 0.025 * math.sin(u * 17 + 1)
                py = y + fold
                pz = z0 + H - 0.44 - v * (H - 0.95)
                verts.append((px, py, pz))
        for i in range(nx - 1):
            for j in range(nzz - 1):
                a = i * nzz + j; b = a + 1; c = a + nzz + 1; d = a + nzz
                faces.append((a, b, c, d))
        mesh_obj(nm, verts, faces, mat or fabric_mat, coll, True)

    # crimson valance across the canopy front + inner cream band
    box(name + '_valFront', cx, cy - L / 2 + 0.06, z0 + H - 0.78, W - 0.12, 0.06, 0.34, fabric_mat, coll)
    box(name + '_valFrontTrim', cx, cy - L / 2 + 0.03, z0 + H - 0.52, W - 0.10, 0.035, 0.045, M['gold'], coll)
    box(name + '_valFrontCream', cx, cy - L / 2 + 0.075, z0 + H - 1.02, W - 0.34, 0.03, 0.22, M['silk_cream'], coll)
    # front curtains pulled to each side, leaving middle open
    curtain(name + '_curtFL', cx - W / 2 + 0.10, cx - W / 2 + 0.78, cy - L / 2 + 0.06)
    curtain(name + '_curtFR', cx + W / 2 - 0.78, cx + W / 2 - 0.10, cy - L / 2 + 0.06)
    # inner sheer cream curtains
    curtain(name + '_curtFL2', cx - W / 2 + 0.70, cx - 0.70, cy - L / 2 + 0.02, 2, mat=M['silk_cream'])
    curtain(name + '_curtFR2', cx + 0.70, cx + W / 2 - 0.70, cy - L / 2 + 0.02, 2, mat=M['silk_cream'])
    # bed drape / quilt
    qw = W - 0.26; ql = L * 0.62
    box(name + '_quilt', cx, cy - L / 2 + 0.35 + ql / 2, z0 + 0.46, qw, ql, 0.16, fabric_mat, coll)
    box(name + '_quiltfold', cx, cy - L / 2 + 0.35 + ql, z0 + 0.46, qw, 0.22, 0.22, fabric_mat, coll)
    # pillows
    box(name + '_pillow1', cx - 0.55, cy + L / 2 - 0.42, z0 + 0.46, 0.62, 0.36, 0.15, M['silk_cream'], coll)
    box(name + '_pillow2', cx + 0.55, cy + L / 2 - 0.42, z0 + 0.46, 0.62, 0.36, 0.15, M['fabric_blue'], coll)
    # bedside small cabinet (left side)
    long_table(name + '_bedside', cx - W / 2 - 0.42, cy + L / 2 - 0.42, z0, 0.52, 0.46, 0.68, coll, style='desk', mat_top=M['wood_dark'])


def folding_screen(name, cx, cy, z0, w, h, panels, coll, mat_img=None, mat_frame=None, face='south'):
    mat_img = mat_img or M['screen']; mat_frame = mat_frame or M['walnut']
    pw = w / panels
    # facing south: image on plane y=cy; viewers at -y. Each panel gets slice of UV.
    y = cy
    for i in range(panels):
        x0 = cx - w / 2 + i * pw; x1 = x0 + pw
        # image quad in XZ plane facing -y
        z = z0 + 0.18
        hh = h - 0.30
        corners = [(x0 + 0.04, y, z), (x1 - 0.04, y, z), (x1 - 0.04, y + 0.04, z + hh), (x0 + 0.04, y + 0.04, z + hh)]
        u0 = i / panels if i % 2 == 0 else (i + 1) / panels
        u1 = (i + 1) / panels if i % 2 == 0 else i / panels
        # vertical slice: alternate order to mimic folding zig-zag
        if i % 2 == 0:
            uv = [(u0, 0), (u1, 0), (u1, 1), (u0, 1)]
        else:
            uv = [(u1, 0), (u0, 0), (u0, 1), (u1, 1)]
        quad_uv(f'{name}_img{i}', corners, mat_img, coll, uv)
        # frame bars (front)
        fw = 0.055
        box(name + f'_fl{i}', x0 + fw, y - 0.03, z0 + 0.10, fw, 0.07, hh + 0.16, mat_frame, coll)
        box(name + f'_fr{i}', x1 - fw, y - 0.03, z0 + 0.10, fw, 0.07, hh + 0.16, mat_frame, coll)
        box(name + f'_ft{i}', x0 + 0.02, y - 0.03, z0 + 0.10 + hh + 0.02, pw - 0.04, 0.07, 0.075, mat_frame, coll)
        box(name + f'_fb{i}', x0 + 0.02, y - 0.03, z0 + 0.10, pw - 0.04, 0.07, 0.075, mat_frame, coll)
        # mid horizontal decorative bar
        box(name + f'_fm{i}', x0 + 0.04, y - 0.035, z0 + 0.10 + hh * 0.5, pw - 0.08, 0.035, 0.03, mat_frame, coll)
        # base feet
        box(name + f'_foot{i}', x0 + 0.02, y - 0.02, z0, pw - 0.04, 0.22, 0.10, mat_frame, coll)
        box(name + '_panelbase' + str(i), x0 + 0.02, y, z0 + 0.10, pw - 0.04, 0.03, 0.07, M['wood_dark'], coll)
    # outer carved crown
    box(name + '_crown', cx, y - 0.01, z0 + h - 0.07, w + 0.10, 0.10, 0.11, mat_frame, coll)


def hanging_scroll(name, x, y, z_top, w, h, coll, face='south', mat=None):
    mat = mat or M['scroll']
    # mounting silk border
    border = 0.10
    if face == 'south':
        box(name + '_mount', x, y + 0.025, z_top - h - border * 2, w + 2 * border, 0.02, h + 2 * border, M['silk_cream'], coll)
        corners = [(x - w / 2, y - 0.01, z_top - h - border), (x + w / 2, y - 0.01, z_top - h - border),
                   (x + w / 2, y - 0.01, z_top - border), (x - w / 2, y - 0.01, z_top - border)]
        quad_uv(name + '_img', corners, mat, coll, [(0, 0), (1, 0), (1, 1), (0, 1)])
        # rollers (horizontal along x)
        rr = w / 2 + border + 0.08
        tube(name + '_rollT', [(x - rr, y - 0.02, z_top), (x + rr, y - 0.02, z_top)], 0.032, M['wood_dark'], coll, 10)
        tube(name + '_rollB', [(x - rr - 0.03, y - 0.02, z_top - h - 2 * border - 0.02), (x + rr + 0.03, y - 0.02, z_top - h - 2 * border - 0.02)], 0.045, M['wood_dark'], coll, 10)
        for sx in (-1, 1):
            sphere(name + f'_knob{sx}', x + sx * (rr + 0.05), y - 0.02, z_top - h - 2 * border - 0.02, 0.055, M['gold'], coll, 8, 5)
    else:
        # east/west-facing scroll (wall along y)
        sign = -1 if face == 'west' else 1
        box(name + '_mount', x + sign * 0.025, y, z_top - h - border * 2, 0.02, w + 2 * border, h + 2 * border, M['silk_cream'], coll)
        corners = [(x + sign * 0.01, y - w / 2, z_top - h - border), (x + sign * 0.01, y + w / 2, z_top - h - border),
                   (x + sign * 0.01, y + w / 2, z_top - border), (x + sign * 0.01, y - w / 2, z_top - border)]
        if sign < 0:
            corners = [corners[1], corners[0], corners[3], corners[2]]
        quad_uv(name + '_img', corners, mat, coll, [(0, 0), (1, 0), (1, 1), (0, 1)])
        rr = w / 2 + border + 0.08
        for zi, (zz, rad) in enumerate(((z_top + 0.01, 0.032), (z_top - h - 2 * border - 0.02, 0.045))):
            tube(f'{name}_roll{zi}', [(x + sign * 0.02, y - rr, zz), (x + sign * 0.02, y + rr, zz)], rad, M['wood_dark'], coll, 10)


def bpy_obj_last():
    import bpy
    return bpy.context.scene.objects[-1] if bpy.context.scene.objects else None


def drape(name, x0, x1, y, z_top, length, coll, mat, folds=3.0, amp=0.06, depth=0.0):
    nx, nz = 16, 14
    verts = []; faces = []
    for i in range(nx):
        u = i / (nx - 1)
        for j in range(nz):
            v = j / (nz - 1)
            px = x0 + (x1 - x0) * u
            py = y + depth * u + amp * math.sin(u * math.pi * 2 * folds + 0.4) * (0.35 + 0.65 * v)
            pz = z_top - length * v + 0.02 * math.sin(u * 23)
            verts.append((px, py, pz))
    for i in range(nx - 1):
        for j in range(nz - 1):
            a = i * nz + j; b = a + 1; c = a + nz + 1; d = a + nz
            faces.append((a, b, c, d))
    return mesh_obj(name, verts, faces, mat, coll, True)


def clothes_rack(name, cx, cy, z0, coll):
    wood = M['walnut']
    # side frames
    for sx in (-1, 1):
        px = cx + sx * 0.85
        box(name + '_foot', px, cy, z0, 0.10, 1.0, 0.10, wood, coll)
        for sy in (-1, 1):
            box(name + '_up', px, cy + sy * 0.38, z0 + 0.10, 0.07, 0.07, 1.72, wood, coll)
            # curved top horn (small angled boxes)
            box(name + '_horn', px, cy + sy * 0.46, z0 + 1.80, 0.07, 0.22, 0.07, wood, coll)
        box(name + '_yoke', px, cy, z0 + 1.74, 0.09, 0.86, 0.08, wood, coll)
    # top rails
    beam_between(name + '_rail', (cx - 0.85, cy, z0 + 1.78), (cx + 0.85, cy, z0 + 1.78), 0.07, 0.07, wood, coll)
    beam_between(name + '_rail2', (cx - 0.85, cy - 0.20, z0 + 1.68), (cx + 0.85, cy - 0.20, z0 + 1.68), 0.05, 0.05, wood, coll)
    # draped silk garment
    drape(name + '_garment', cx - 0.55, cx + 0.42, cy - 0.03, z0 + 1.72, 1.15, coll, M['silk_blue'], folds=3.0, amp=0.075)
    drape(name + '_garment2', cx - 0.42, cx + 0.52, cy + 0.07, z0 + 1.66, 0.95, coll, M['silk_cream'], folds=2.3, amp=0.06)


def vanity_table(name, cx, cy, z0, coll, rot=0.0, facing='west'):
    """Dressing table with mirror. rot: local x axis along table width."""
    wood = M['walnut']
    w, d, h = 1.75, 0.62, 0.82
    long_table(name + '_tbl', cx, cy, z0, w, d, h, coll, rot=rot, style='desk', mat_top=wood)
    # mirror stand at back (local +y)
    mx, my = _p(cx, cy, rot, 0, 0.18)
    box(name + '_mstand', mx, my, z0 + h, 0.92, 0.08, 0.72, wood, coll, rot)
    # mirror glass face toward -y locally
    ox, oy = _p(cx, cy, rot, 0, 0.145)
    # frame gold/bronze
    box(name + '_mframe', ox, oy, z0 + h + 0.04, 0.80, 0.035, 0.62, M['brass'], coll, rot)
    gx, gy = _p(cx, cy, rot, 0, 0.115)
    box(name + '_mglass', gx, gy, z0 + h + 0.08, 0.70, 0.02, 0.54, M['bronze'], coll, rot)
    # top crown carved
    tx, ty = _p(cx, cy, rot, 0, 0.13)
    box(name + '_mcrest', tx, ty, z0 + h + 0.68, 0.98, 0.07, 0.10, wood, coll, rot)
    # drawers under top (front)
    dx, dy = _p(cx, cy, rot, 0, -0.05)
    box(name + '_drawers', dx, dy, z0 + h - 0.26, w * 0.86, d * 0.82, 0.17, M['wood_dark'], coll, rot)
    for k in (-1, 0, 1):
        hx, hy = _p(cx, cy, rot, k * w * 0.27, -d * 0.42)
        sphere(name + f'_knob{k}', hx, hy, z0 + h - 0.17, 0.03, M['gold'], coll, 8, 5)
    # small props: comb box, powder box, mirror hand mirror, rouge jars
    bx, by = _p(cx, cy, rot, -0.55, -0.05)
    box(name + '_box', bx, by, z0 + h, 0.28, 0.20, 0.09, M['red_lacquer'], coll, rot)
    px, py = _p(cx, cy, rot, 0.35, 0.02)
    lathe(name + '_jar1', px, py, [(0.07, z0 + h), (0.095, z0 + h + 0.05), (0.08, z0 + h + 0.11), (0.04, z0 + h + 0.14)], M['ceramic_blue'], coll, 12)
    px2, py2 = _p(cx, cy, rot, 0.55, -0.06)
    lathe(name + '_jar2', px2, py2, [(0.05, z0 + h), (0.075, z0 + h + 0.04), (0.06, z0 + h + 0.09), (0.03, z0 + h + 0.11)], M['ceramic_green'], coll, 12)
    # stool in front of vanity
    sx, sy = _p(cx, cy, rot, 0.15, -0.62)
    drum_stool(name + '_stool', sx, sy, z0, coll, 0.24, 0.45, wood)


# ---------------------------------------------------------------- ceramics, metalware, small props
def vase(name, cx, cy, z0, h, r, coll, mat=None, style='meiping'):
    mat = mat or M['ceramic_green']
    if style == 'meiping':
        prof = [(r * 0.55, 0), (r * 0.78, h * 0.04), (r * 1.0, h * 0.28), (r * 0.98, h * 0.48), (r * 0.72, h * 0.68),
                (r * 0.42, h * 0.82), (r * 0.36, h * 0.92), (r * 0.50, h * 0.985), (r * 0.56, h)]
    elif style == 'tianqiu':
        prof = [(r * 0.50, 0), (r * 0.78, h * 0.05), (r * 1.0, h * 0.32), (r * 0.94, h * 0.52), (r * 0.62, h * 0.66),
                (r * 0.46, h * 0.72), (r * 0.44, h)]
    else:  # zun
        prof = [(r * 0.72, 0), (r * 0.55, h * 0.06), (r * 0.62, h * 0.25), (r * 0.95, h * 0.48), (r * 1.0, h * 0.66),
                (r * 0.80, h * 0.84), (r * 0.92, h)]
    lathe(name, cx, cy, [(rr, z0 + zz) for rr, zz in prof], mat, coll, 24)
    # lip ring
    cyl(name + '_lip', cx, cy, z0 + h - 0.02, prof[-1][0] + 0.018, 0.035, mat, coll, 20)
    return z0 + h


def plum_branch(name, x, y, z0, coll, seed=1, height=1.35, spread=0.75, mat_branch=None, flowers=True):
    rng = random.Random(seed)
    mat_branch = mat_branch or M['bark']
    paths = []; radii = []
    # main crooked branch
    pts = [(x, y, z0)]
    for k in range(1, 7):
        t = k / 6.0
        pts.append((x + spread * 0.45 * t * t + rng.uniform(-0.10, 0.10) * t, y + rng.uniform(-0.10, 0.10) * t,
                    z0 + height * t))
    paths.append(pts); radii.append((0.032, 0.008))
    tips = [Vector(pts[-1])]
    for j in range(5):
        idx = rng.randint(2, 6)
        base = Vector(pts[idx])
        ang = rng.uniform(0, 6.28); L = rng.uniform(0.28, 0.62)
        tip = base + Vector((math.cos(ang) * L, math.sin(ang) * L, rng.uniform(0.15, 0.42)))
        sub = [tuple(base), tuple(base.lerp(tip, 0.5) + Vector((rng.uniform(-0.04, 0.04), rng.uniform(-0.04, 0.04), 0.04))), tuple(tip)]
        paths.append(sub); radii.append((0.014, 0.004))
        tips.append(tip)
    tubes_multi(name + '_branch', paths, radii, mat_branch, coll, 5, True)
    if flowers:
        centers = []
        for tp in tips:
            for k in range(7):
                c = tp + Vector((rng.gauss(0, 0.16), rng.gauss(0, 0.16), rng.gauss(0, 0.12)))
                centers.append(c)
        from x4_nature import scatter_leaves
        scatter_leaves(name + '_blossoms', centers[:len(centers) // 2], M['blossom'], coll, 0.075, 0.9, seed + 2)
        scatter_leaves(name + '_blossoms2', centers[len(centers) // 2:], M['blossom_white'], coll, 0.075, 0.9, seed + 3)


def incense_burner(name, cx, cy, z0, coll, scale=1.0):
    s = scale
    # three legs
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.5
        px = cx + 0.30 * s * math.cos(a); py = cy + 0.30 * s * math.sin(a)
        tube(f'{name}_leg{k}', [(px, py, z0 + 0.02), (px + 0.03 * s * math.cos(a), py + 0.03 * s * math.sin(a), z0 + 0.34 * s)], (0.07 * s, 0.045 * s), M['bronze'], coll, 8, True)
    # body
    prof = [(0.28 * s, z0 + 0.26 * s), (0.44 * s, z0 + 0.36 * s), (0.50 * s, z0 + 0.54 * s), (0.44 * s, z0 + 0.70 * s),
            (0.34 * s, z0 + 0.76 * s), (0.36 * s, z0 + 0.82 * s), (0.30 * s, z0 + 0.86 * s)]
    lathe(name + '_body', cx, cy, prof, M['bronze'], coll, 24, True, False, True)
    # handles (two upright ears)
    for sx in (-1, 1):
        box(name + f'_ear{sx}', cx + sx * 0.42 * s, cy, z0 + 0.86 * s, 0.07 * s, 0.26 * s, 0.22 * s, M['bronze'], coll)
    # lid dome
    prof2 = [(0.30 * s, z0 + 0.86 * s), (0.32 * s, z0 + 0.92 * s), (0.24 * s, z0 + 1.06 * s), (0.10 * s, z0 + 1.16 * s), (0.05 * s, z0 + 1.28 * s)]
    lathe(name + '_lid', cx, cy, prof2, M['bronze'], coll, 20, True, False, False)
    sphere(name + '_knob', cx, cy, z0 + 1.30 * s, 0.055 * s, M['gold'], coll, 10, 6)
    # incense sticks inside tray? small
    for k in range(3):
        px = cx + 0.07 * k - 0.07; py = cy + rng_off(k)
        tube(f'{name}_stick{k}', [(px, py, z0 + 0.88 * s), (px + 0.03, py, z0 + 1.2 * s)], 0.008, M['red_lacquer'], coll, 4)


def rng_off(k):
    return (0.05, -0.04, 0.02)[k % 3]


def candlestick(name, x, y, z0, coll, h=0.62, lit=True):
    lathe(name, x, y, [(0.14, z0), (0.12, z0 + 0.03), (0.045, z0 + 0.10), (0.035, z0 + h * 0.5),
                       (0.07, z0 + h * 0.62), (0.03, z0 + h * 0.72), (0.11, z0 + h * 0.84), (0.13, z0 + h)],
          M['brass'], coll, 16)
    cyl(name + '_candle', x, y, z0 + h, 0.028, 0.25, M['ceramic_white'], coll, 10)
    if lit:
        sphere(name + '_flame', x, y, z0 + h + 0.30, 0.035, M['lantern_warm'], coll, 8, 6, (0.8, 0.8, 1.8))
        ld = bpy_light_point(name + '_L', x, y, z0 + h + 0.31, 8.0, (1.0, 0.55, 0.22), 0.06)


def bpy_light_point(name, x, y, z, energy, color, radius=0.1):
    import bpy
    ld = bpy.data.lights.new(name, 'POINT'); ld.energy = energy; ld.color = color; ld.shadow_soft_size = radius
    lo = bpy.data.objects.new(name, ld)
    from x4_core import get_coll
    get_coll('Lights').objects.link(lo); lo.location = (x, y, z)
    return lo


def tea_set(name, cx, cy, z0, coll):
    box(name + '_tray', cx, cy, z0, 0.62, 0.40, 0.035, M['red_lacquer'], coll)
    # teapot
    lathe(name + '_pot', cx - 0.12, cy + 0.02, [(0.055, z0 + 0.035), (0.10, z0 + 0.07), (0.105, z0 + 0.13), (0.07, z0 + 0.17), (0.035, z0 + 0.185), (0.04, z0 + 0.21)], M['ceramic_green'], coll, 16)
    # spout & handle
    tube(name + '_spout', [(cx - 0.03, cy + 0.02, z0 + 0.11), (cx + 0.04, cy + 0.02, z0 + 0.16), (cx + 0.05, cy + 0.02, z0 + 0.20)], 0.016, M['ceramic_green'], coll, 6)
    # handle arc
    pts = [(cx - 0.22 + 0.07 * math.sin(a), cy + 0.02, z0 + 0.14 + 0.06 * math.cos(a)) for a in [k * math.pi / 4 for k in range(5)]]
    tube(name + '_handle', pts, 0.013, M['ceramic_green'], coll, 5)
    for i, (dx, dy) in enumerate(((0.10, 0.06), (0.18, -0.06), (0.08, -0.09))):
        lathe(f'{name}_cup{i}', cx + dx, cy + dy, [(0.025, z0 + 0.035), (0.042, z0 + 0.075), (0.038, z0 + 0.095)], M['ceramic_white'], coll, 12)


def books(name, cx, cy, z0, coll, rot=0.0, n=4):
    mats = [M['silk_blue'], M['silk_cream'], M['fabric_red'], M['silk_green']]
    for i in range(n):
        box(f'{name}_{i}', cx + (i % 2) * 0.02, cy, z0 + i * 0.045, 0.36 - i * 0.015, 0.25, 0.04, mats[i % len(mats)], coll, rot + (0.05 * (i - 1)))


def guqin(name, cx, cy, z0, coll, rot=0.0):
    fbox(name + '_body', cx, cy, rot, 0, 0, z0, 1.32, 0.20, 0.055, M['black_lacquer'], coll)
    fbox(name + '_nut1', cx, cy, rot, -0.60, 0, z0 + 0.03, 0.035, 0.21, 0.045, M['wood_dark'], coll)
    fbox(name + '_nut2', cx, cy, rot, 0.56, 0, z0 + 0.03, 0.045, 0.16, 0.05, M['wood_dark'], coll)
    for k in range(7):
        ly = -0.075 + 0.025 * k
        p0 = _p(cx, cy, rot, -0.60, ly); p1 = _p(cx, cy, rot, 0.58, ly)
        beam_between(f'{name}_str{k}', (p0[0], p0[1], z0 + 0.062), (p1[0], p1[1], z0 + 0.062), 0.008, 0.006, M['gold'], coll)
    # tassels
    for k in (0, 6):
        px, py = _p(cx, cy, rot, -0.70, -0.085 + 0.17 * k / 6)
        cyl(f'{name}_tas{k}', px, py, z0 - 0.16, 0.02, 0.16, M['tassel'], coll, 6, 0.03)


def small_cabinet(name, cx, cy, z0, w, d, h, coll, rot=0.0, mat=None):
    mat = mat or M['walnut']
    fbox(name + '_body', cx, cy, rot, 0, 0, z0 + 0.12, w, d, h - 0.12, mat, coll)
    fbox(name + '_top', cx, cy, rot, 0, 0, z0 + h - 0.05, w + 0.08, d + 0.08, 0.06, M['wood_dark'], coll)
    # legs
    for sx in (-1, 1):
        for sy in (-1, 1):
            fbox(name + '_leg', cx, cy, rot, sx * (w / 2 - 0.05), sy * (d / 2 - 0.05), z0, 0.08, 0.08, 0.13, M['wood_dark'], coll)
    # doors & brass pulls
    fbox(name + '_doorL', cx, cy, rot, -w * 0.23, -d / 2 - 0.012, z0 + 0.18, w * 0.44, 0.025, h - 0.28, mat, coll)
    fbox(name + '_doorR', cx, cy, rot, w * 0.23, -d / 2 - 0.012, z0 + 0.18, w * 0.44, 0.025, h - 0.28, mat, coll)
    for sx in (-1, 1):
        px, py = _p(cx, cy, rot, sx * 0.06, -d / 2 - 0.04)
        sphere(f'{name}_pull{sx}', px, py, z0 + h * 0.55, 0.035, M['brass'], coll, 8, 5)


def bedroom_cabinet(name, cx, cy, z0, coll):
    small_cabinet(name, cx, cy, z0, 1.35, 0.52, 1.05, coll, mat=M['walnut'])
    # vase and box on top
    vase(name + '_vase', cx - 0.32, cy, z0 + 1.06, 0.42, 0.13, coll, M['ceramic_blue'], style='meiping')
    box(name + '_box', cx + 0.28, cy, z0 + 1.06, 0.36, 0.28, 0.17, M['red_lacquer'], coll)


def censor_table(name, cx, cy, z0, coll, w=1.6, d=0.6, h=0.85, style='altar', rot=0.0):
    long_table(name, cx, cy, z0, w, d, h, coll, rot=rot, style=style)