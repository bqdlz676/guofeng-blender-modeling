# -*- coding: utf-8 -*-
"""Core helpers: materials, mesh primitives, UV projection, text."""
import bpy, bmesh, math, random, os, json
from mathutils import Vector, noise

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, 'textures')
MANIFEST = json.load(open(os.path.join(HERE, 'pbr/manifest.json')))
FONT_CJK = '/usr/share/fonts/truetype/arphic/ukai.ttc'

MATS = {}
COLLS = {}
STATS = {'objects': 0, 'verts': 0, 'faces': 0}


def get_coll(name):
    if name in COLLS:
        return COLLS[name]
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    COLLS[name] = c
    return c


def _principled(mat):
    return mat.node_tree.nodes.get('Principled BSDF')


def _set_in(node, names, value):
    for n in names:
        if n in node.inputs:
            node.inputs[n].default_value = value
            return True
    return False


def _load_img(path, srgb=True):
    img = bpy.data.images.load(path, check_existing=True)
    try:
        img.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'
    except Exception:
        pass
    return img


def pbr_mat(name, asset, rough_mul=1.0, norm_strength=1.0, tint=None, size_override=None, rot_z=0.0):
    """Real PBR material from Poly Haven maps: diff -> Base Color, nor -> Normal, arm -> Roughness."""
    if name in MATS:
        return MATS[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = _principled(mat)
    info = MANIFEST.get(asset)
    if not info or not info.get('diff') or not os.path.exists(os.path.join(HERE, info['diff'])):
        # fallback so a missing asset never breaks the build
        _set_in(bsdf, ['Base Color'], (0.5, 0.45, 0.4, 1))
        _set_in(bsdf, ['Roughness'], 0.7)
        mat['uv_tile'] = 1.0
        MATS[name] = mat
        return mat
    size_m = size_override if size_override else max(info['size_m'] / 1000.0, 0.12)
    mat['uv_tile'] = size_m
    mat['rot_z'] = rot_z
    diff = nt.nodes.new('ShaderNodeTexImage'); diff.image = _load_img(os.path.join(HERE, info['diff']), True)
    diff.location = (-700, 260)
    color_out = diff.outputs['Color']
    if tint:
        mx = nt.nodes.new('ShaderNodeMixRGB'); mx.blend_type = 'MULTIPLY'; mx.inputs['Fac'].default_value = 1.0
        mx.inputs['Color2'].default_value = tuple(tint) + (1.0,) if len(tint) == 3 else tuple(tint)
        nt.links.new(color_out, mx.inputs['Color1'])
        color_out = mx.outputs['Color']
        mx.location = (-420, 260)
    nt.links.new(color_out, bsdf.inputs['Base Color'])
    if info.get('nor') and os.path.exists(os.path.join(HERE, info['nor'])):
        nor = nt.nodes.new('ShaderNodeTexImage'); nor.image = _load_img(os.path.join(HERE, info['nor']), False)
        nor.location = (-700, -40)
        nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = norm_strength
        nm.location = (-320, -40)
        nt.links.new(nor.outputs['Color'], nm.inputs['Color'])
        nt.links.new(nm.outputs['Normal'], bsdf.inputs['Normal'])
    if info.get('arm') and os.path.exists(os.path.join(HERE, info['arm'])):
        arm = nt.nodes.new('ShaderNodeTexImage'); arm.image = _load_img(os.path.join(HERE, info['arm']), False)
        arm.location = (-700, -340)
        sep = nt.nodes.new('ShaderNodeSeparateColor'); sep.location = (-380, -340)
        nt.links.new(arm.outputs['Color'], sep.inputs['Color'])
        if rough_mul != 1.0:
            mth = nt.nodes.new('ShaderNodeMath'); mth.operation = 'MULTIPLY'; mth.inputs[1].default_value = rough_mul
            mth.location = (-160, -300)
            nt.links.new(sep.outputs['Green'], mth.inputs[0])
            nt.links.new(mth.outputs[0], bsdf.inputs['Roughness'])
        else:
            nt.links.new(sep.outputs['Green'], bsdf.inputs['Roughness'])
    _set_in(bsdf, ['Specular IOR Level', 'Specular'], 0.5)
    MATS[name] = mat
    return mat


def simple_mat(name, color, rough=0.6, metal=0.0, emission=None, emit_strength=0.0, alpha=1.0, coat=0.0):
    if name in MATS:
        return MATS[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = _principled(mat)
    _set_in(bsdf, ['Base Color'], tuple(color) + (alpha,) if len(color) == 3 else tuple(color))
    _set_in(bsdf, ['Roughness'], rough)
    _set_in(bsdf, ['Metallic'], metal)
    if coat:
        _set_in(bsdf, ['Coat Weight', 'Clearcoat'], coat)
        _set_in(bsdf, ['Coat Roughness', 'Clearcoat Roughness'], 0.08)
    if emission:
        _set_in(bsdf, ['Emission Color', 'Emission'], tuple(emission) + (1.0,) if len(emission) == 3 else tuple(emission))
        _set_in(bsdf, ['Emission Strength'], emit_strength)
    if alpha < 1.0:
        _set_in(bsdf, ['Alpha'], alpha)
        try:
            mat.surface_render_method = 'DITHERED'
        except Exception:
            pass
    MATS[name] = mat
    return mat


def image_mat(name, filename, tile_m=None, rough=0.75, emission_strength=0.0, emission_color=None, bump=0.25, metal=0.0, coat=0.0, alpha_from_image=False):
    """Tex from textures/ folder. tile_m=None means explicit UV (no box projection)."""
    if name in MATS:
        return MATS[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = _principled(mat)
    tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = _load_img(os.path.join(TEX, filename), True)
    tex.location = (-620, 200)
    nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    _set_in(bsdf, ['Roughness'], rough)
    _set_in(bsdf, ['Metallic'], metal)
    if coat:
        _set_in(bsdf, ['Coat Weight', 'Clearcoat'], coat)
        _set_in(bsdf, ['Coat Roughness', 'Clearcoat Roughness'], 0.1)
    if emission_strength > 0:
        if emission_color:
            ec = nt.nodes.new('ShaderNodeMixRGB'); ec.blend_type = 'MULTIPLY'; ec.inputs['Fac'].default_value = 1.0
            ec.inputs['Color2'].default_value = (emission_color[0], emission_color[1], emission_color[2], 1.0)
            nt.links.new(tex.outputs['Color'], ec.inputs['Color1'])
            nt.links.new(ec.outputs['Color'], bsdf.inputs.get('Emission Color') or bsdf.inputs.get('Emission'))
        else:
            nt.links.new(tex.outputs['Color'], bsdf.inputs.get('Emission Color') or bsdf.inputs.get('Emission'))
        _set_in(bsdf, ['Emission Strength'], emission_strength)
    if bump > 0:
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump
        bp.inputs['Distance'].default_value = 0.03
        nt.links.new(tex.outputs['Color'], bp.inputs['Height'])
        nt.links.new(bp.outputs['Normal'], bsdf.inputs['Normal'])
        bp.location = (-320, -260)
    if tile_m is not None:
        mat['uv_tile'] = float(tile_m)
    MATS[name] = mat
    return mat


def water_mat(name='Water'):
    if name in MATS:
        return MATS[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = _principled(mat)
    _set_in(bsdf, ['Base Color'], (0.005, 0.018, 0.022, 1.0))
    _set_in(bsdf, ['Roughness'], 0.055)
    _set_in(bsdf, ['IOR'], 1.33)
    _set_in(bsdf, ['Metallic'], 0.0)
    _set_in(bsdf, ['Specular IOR Level', 'Specular'], 0.7)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mapn = nt.nodes.new('ShaderNodeMapping')
    mapn.inputs['Scale'].default_value = (1.8, 0.9, 1.0)
    nt.links.new(tc.outputs['Object'], mapn.inputs['Vector'])
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 2.2
    nz.inputs['Detail'].default_value = 3.0
    nz.inputs['Roughness'].default_value = 0.55
    nt.links.new(mapn.outputs['Vector'], nz.inputs['Vector'])
    bp = nt.nodes.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = 0.22
    bp.inputs['Distance'].default_value = 0.12
    nt.links.new(nz.outputs['Fac'], bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], bsdf.inputs['Normal'])
    MATS[name] = mat
    return mat


def box_uv(me, tile, rot_z=0.0):
    if not me.uv_layers:
        me.uv_layers.new(name='UVMap')
    uv = me.uv_layers.active.data
    c, s = math.cos(-rot_z), math.sin(-rot_z)
    for poly in me.polygons:
        n = poly.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        a, b = [(1, 2), (0, 2), (0, 1)][ax]
        for li in poly.loop_indices:
            vi = me.loops[li].vertex_index
            co = me.vertices[vi].co
            x, y = co[a], co[b]
            if rot_z and ax == 2:
                x, y = x * c - y * s, x * s + y * c
            uv[li].uv = (x / tile, y / tile)


def mesh_obj(name, verts, faces, mat, coll, smooth=False, uvs=None, rot_z=0.0):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.validate()
    me.update()
    ob = bpy.data.objects.new(name, me)
    get_coll(coll).objects.link(ob)
    if mat is not None:
        me.materials.append(mat)
    if uvs is not None:
        if not me.uv_layers:
            me.uv_layers.new(name='UVMap')
        data = me.uv_layers.active.data
        for i, poly in enumerate(me.polygons):
            for j, li in enumerate(poly.loop_indices):
                data[li].uv = uvs[i][j] if isinstance(uvs[i][0], (tuple, list)) else uvs[li]
    elif mat is not None and 'uv_tile' in mat:
        box_uv(me, float(mat['uv_tile']), rot_z)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    STATS['objects'] += 1
    return ob


def box(name, cx, cy, z0, sx, sy, sz, mat, coll, rot=0.0):
    hx, hy = sx / 2.0, sy / 2.0
    pts = [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)]
    c, s = math.cos(rot), math.sin(rot)
    verts = []
    for z in (z0, z0 + sz):
        for (x, y) in pts:
            verts.append((cx + x * c - y * s, cy + x * s + y * c, z))
    faces = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (3, 2, 6, 7), (1, 5, 6, 2), (0, 3, 7, 4)]
    return mesh_obj(name, verts, faces, mat, coll, False, None, rot)


def beam_between(name, p0, p1, thick, height, mat, coll, up=(0, 0, 1)):
    """Beam whose axis runs p0->p1; rectangular section thick x height."""
    p0 = Vector(p0); p1 = Vector(p1)
    d = (p1 - p0)
    if d.length < 1e-6:
        return None
    f = d.normalized()
    upv = Vector(up)
    if abs(f.dot(upv)) > 0.95:
        upv = Vector((1, 0, 0))
    side = f.cross(upv).normalized()
    upv = side.cross(f).normalized()
    hs, hu = thick / 2.0, height / 2.0
    verts = []
    for p in (p0, p1):
        for a, b in ((-hs, -hu), (hs, -hu), (hs, hu), (-hs, hu)):
            verts.append(tuple(p + side * a + upv * b))
    faces = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (3, 2, 6, 7), (1, 5, 6, 2), (0, 3, 7, 4)]
    return mesh_obj(name, verts, faces, mat, coll)


def cyl(name, cx, cy, z0, r, h, mat, coll, seg=16, r_top=None, smooth=True, cap=True):
    if r_top is None:
        r_top = r
    verts = []
    for z, rr in ((z0, r), (z0 + h, r_top)):
        for i in range(seg):
            a = 2 * math.pi * i / seg
            verts.append((cx + rr * math.cos(a), cy + rr * math.sin(a), z))
    faces = []
    for i in range(seg):
        j = (i + 1) % seg
        faces.append((i, j, seg + j, seg + i))
    if cap:
        faces.append(tuple(range(seg - 1, -1, -1)))
        faces.append(tuple(range(seg, 2 * seg)))
    return mesh_obj(name, verts, faces, mat, coll, smooth)


def lathe(name, cx, cy, profile, mat, coll, seg=24, smooth=True, close_top=True, close_bottom=True):
    """profile: list of (radius, z relative z base)."""
    verts = []
    n = len(profile)
    for (r, z) in profile:
        for i in range(seg):
            a = 2 * math.pi * i / seg
            verts.append((cx + r * math.cos(a), cy + r * math.sin(a), z))
    faces = []
    for k in range(n - 1):
        for i in range(seg):
            j = (i + 1) % seg
            a = k * seg + i; b = k * seg + j; c = (k + 1) * seg + j; d = (k + 1) * seg + i
            faces.append((a, b, c, d))
    if close_bottom and profile[0][0] > 1e-4:
        faces.append(tuple(range(seg - 1, -1, -1)))
    if close_top and profile[-1][0] > 1e-4:
        faces.append(tuple(range((n - 1) * seg, n * seg)))
    return mesh_obj(name, verts, faces, mat, coll, smooth)


def tubes_multi(name, paths, radii, mat, coll, seg=5, smooth=True, caps=False):
    """paths: list of point lists; radii: float or list of (r_start, r_end) per path or float."""
    verts = []
    faces = []
    for pi, pts in enumerate(paths):
        if len(pts) < 2:
            continue
        P = [Vector(p) for p in pts]
        if isinstance(radii, (list, tuple)):
            if isinstance(radii[0], (list, tuple)):
                rr = radii[pi % len(radii)]
                r0, r1 = rr
            elif len(radii) == 2:
                r0, r1 = radii
            else:
                r0 = r1 = radii[0]
        else:
            r0 = r1 = radii
        base = len(verts)
        rings = []
        for k, p in enumerate(P):
            if k == 0:
                t = (P[1] - P[0]).normalized()
            elif k == len(P) - 1:
                t = (P[-1] - P[-2]).normalized()
            else:
                t = ((P[k + 1] - P[k]).normalized() + (P[k] - P[k - 1]).normalized())
                t = t.normalized() if t.length > 1e-6 else (P[k + 1] - P[k]).normalized()
            ref = Vector((1, 0, 0)) if abs(t.x) < 0.9 else Vector((0, 1, 0))
            n1 = t.cross(ref).normalized()
            n2 = t.cross(n1).normalized()
            frac = k / max(len(P) - 1, 1)
            r = r0 * (1 - frac) + r1 * frac
            ring = []
            for j in range(seg):
                a = 2 * math.pi * j / seg
                v = p + n1 * (math.cos(a) * r) + n2 * (math.sin(a) * r)
                ring.append(len(verts))
                verts.append(tuple(v))
            rings.append(ring)
        for k in range(len(rings) - 1):
            for j in range(seg):
                j2 = (j + 1) % seg
                faces.append((rings[k][j], rings[k][j2], rings[k + 1][j2], rings[k + 1][j]))
        if caps:
            faces.append(tuple(reversed(rings[0])))
            faces.append(tuple(rings[-1]))
    if not verts:
        return None
    return mesh_obj(name, verts, faces, mat, coll, smooth)


def tube(name, pts, r, mat, coll, seg=6, caps=True):
    return tubes_multi(name, [pts], [(r, r) if isinstance(r, (int, float)) else r], mat, coll, seg, True, caps)


def quad_uv(name, corners, mat, coll, uv=None):
    """corners: 4 points in order around; uv optional 4 pairs."""
    faces = [(0, 1, 2, 3)]
    if uv is None:
        uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
    return mesh_obj(name, corners, faces, mat, coll, False, [uv])


def sphere(name, cx, cy, cz, r, mat, coll, seg=16, rings=10, scale=(1, 1, 1), smooth=True):
    verts = []
    for i in range(rings + 1):
        phi = math.pi * i / rings
        for j in range(seg):
            th = 2 * math.pi * j / seg
            verts.append((cx + r * scale[0] * math.sin(phi) * math.cos(th),
                          cy + r * scale[1] * math.sin(phi) * math.sin(th),
                          cz + r * scale[2] * math.cos(phi)))
    faces = []
    for i in range(rings):
        for j in range(seg):
            j2 = (j + 1) % seg
            a = i * seg + j; b = i * seg + j2; c = (i + 1) * seg + j2; d = (i + 1) * seg + j
            faces.append((a, b, c, d))
    return mesh_obj(name, verts, faces, mat, coll, smooth)


def text_obj(name, body, x, y, z, size, mat, coll, extrude=0.025, face='south', bevel=0.004, align='CENTER', spacing=1.0):
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = body
    cu.font = bpy.data.fonts.load(FONT_CJK, check_existing=True)
    cu.size = size
    cu.extrude = extrude
    cu.bevel_depth = bevel
    cu.bevel_resolution = 1
    cu.align_x = align
    cu.align_y = 'CENTER'
    cu.space_character = spacing
    ob = bpy.data.objects.new(name, cu)
    get_coll(coll).objects.link(ob)
    ob.location = (x, y, z)
    if face == 'south':       # readable from -y side
        ob.rotation_euler = (math.radians(90), 0, 0)
    elif face == 'north':
        ob.rotation_euler = (math.radians(90), 0, math.radians(180))
    elif face == 'east':
        ob.rotation_euler = (math.radians(90), 0, math.radians(90))
    elif face == 'west':
        ob.rotation_euler = (math.radians(90), 0, math.radians(-90))
    ob.data.materials.append(mat)
    STATS['objects'] += 1
    return ob


def vertical_text(name, body, x, y, z_top, size, mat, coll, step=1.14, face='south', extrude=0.02):
    for i, ch in enumerate(body):
        text_obj(f'{name}_{i}', ch, x, y, z_top - i * size * step, size, mat, coll, extrude=extrude, face=face, align='CENTER')