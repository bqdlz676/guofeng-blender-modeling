# -*- coding: utf-8 -*-
"""大观园核心：材质、网格工具、实例模板。"""
import bpy, bmesh, math, random, os, json
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_KAI = '/usr/share/fonts/truetype/arphic/ukai.ttc'
FONT_SERIF = '/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
MANIFEST = json.load(open(os.path.join(HERE, 'pbr/manifest.json')))

MATS = {}
COLLS = {}
MESH_TPL = {}
STATS = {'objects': 0, 'verts': 0, 'faces': 0, 'tris': 0}
SEED = 20261219
rng = random.Random(SEED)


def get_coll(name):
    if name in COLLS:
        return COLLS[name]
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    COLLS[name] = c
    return c


def _bsdf(mat):
    nt = mat.node_tree
    return next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)


def _set(node, names, val):
    for n in names:
        if n in node.inputs:
            node.inputs[n].default_value = val
            return True
    return False


def _img(path, srgb=True):
    im = bpy.data.images.load(path, check_existing=True)
    try:
        im.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'
    except Exception:
        pass
    return im


def bark_mat(name, rel_path, uv_tile=1.0, tint=(1.0, 1.0, 1.0), rough=0.92, spec=0.08, bright=1.0):
    """树皮贴图材质（Blender 端预览 + 导出 UV 标记；Mitsuba 端由 PALETTE 读同名贴图）。"""
    if name in MATS:
        return MATS[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = _bsdf(mat)
    mat['uv_tile'] = uv_tile
    p = os.path.join(HERE, rel_path)
    if os.path.exists(p):
        tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = _img(p, True)
        mx = nt.nodes.new('ShaderNodeMixRGB'); mx.blend_type = 'MULTIPLY'; mx.inputs['Fac'].default_value = 1.0
        mx.inputs['Color1'].default_value = (bright, bright, bright, 1.0)
        mx.inputs['Color2'].default_value = tuple(tint) + (1.0,)
        nt.links.new(tex.outputs['Color'], mx.inputs['Color1'])
        nt.links.new(mx.outputs['Color'], bsdf.inputs['Base Color'])
    _set(bsdf, ['Roughness'], rough)
    _set(bsdf, ['Specular IOR Level', 'Specular'], spec)
    MATS[name] = mat
    return mat


def pbr_mat(name, asset, sat=0.3, val=0.8, tint=(1, 1, 1), rough=0.85, spec=0.15, norm_strength=0.7, scale=1.0, bump=0.15):
    """真实贴图打底，再压成哑光低饱和的墨青质感。"""
    if name in MATS:
        return MATS[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = _bsdf(mat)
    info = MANIFEST.get(asset)
    tile = 1.0 / max(scale, 0.05)
    mat['uv_tile'] = tile
    if info and info.get('diff') and os.path.exists(os.path.join(HERE, info['diff'])):
        tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = _img(os.path.join(HERE, info['diff']), True)
        hs = nt.nodes.new('ShaderNodeHueSaturation')
        hs.inputs['Saturation'].default_value = sat; hs.inputs['Value'].default_value = val
        nt.links.new(tex.outputs['Color'], hs.inputs['Color'])
        mx = nt.nodes.new('ShaderNodeMixRGB'); mx.blend_type = 'MULTIPLY'; mx.inputs['Fac'].default_value = 1.0
        mx.inputs['Color2'].default_value = tuple(tint) + (1.0,)
        nt.links.new(hs.outputs['Color'], mx.inputs['Color1'])
        nt.links.new(mx.outputs['Color'], bsdf.inputs['Base Color'])
        if info.get('nor') and os.path.exists(os.path.join(HERE, info['nor'])):
            nt2 = nt.nodes.new('ShaderNodeTexImage'); nt2.image = _img(os.path.join(HERE, info['nor']), False)
            nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = norm_strength
            nt.links.new(nt2.outputs['Color'], nm.inputs['Color'])
            nt.links.new(nm.outputs['Normal'], bsdf.inputs['Normal'])
        if info.get('arm') and os.path.exists(os.path.join(HERE, info['arm'])):
            arm = nt.nodes.new('ShaderNodeTexImage'); arm.image = _img(os.path.join(HERE, info['arm']), False)
            sep = nt.nodes.new('ShaderNodeSeparateColor')
            nt.links.new(arm.outputs['Color'], sep.inputs['Color'])
            nt.links.new(sep.outputs['Green'], bsdf.inputs['Roughness'])
    else:
        _set(bsdf, ['Base Color'], tuple(tint) + (1.0,))
    if rough is not None and not (info and info.get('arm')):
        _set(bsdf, ['Roughness'], rough)
    _set(bsdf, ['Specular IOR Level', 'Specular'], spec)
    MATS[name] = mat
    return mat


def simple_mat(name, color, rough=0.8, metal=0.0, emission=None, emit=0.0, alpha=1.0, coat=0.0, spec=0.2):
    if name in MATS:
        return MATS[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = _bsdf(mat)
    _set(bsdf, ['Base Color'], tuple(color) + (1.0,))
    _set(bsdf, ['Roughness'], rough)
    _set(bsdf, ['Metallic'], metal)
    _set(bsdf, ['Specular IOR Level', 'Specular'], spec)
    if coat:
        _set(bsdf, ['Coat Weight', 'Clearcoat'], coat)
        _set(bsdf, ['Coat Roughness', 'Clearcoat Roughness'], 0.12)
    if emission is not None:
        _set(bsdf, ['Emission Color', 'Emission'], tuple(emission) + (1.0,))
        _set(bsdf, ['Emission Strength'], emit)
    if alpha < 1.0:
        _set(bsdf, ['Alpha'], alpha)
        try:
            mat.surface_render_method = 'DITHERED'
        except Exception:
            pass
    MATS[name] = mat
    return mat


def noise_mat(name, c1, c2, scale=2.5, detail=6.0, rough=0.9, bump=0.25, spec=0.08, bump_scale=None, use_obj=True, emit=0.0):
    """双色噪声斑驳材质，用于山石、苔藓、树冠、茅草、泥土。"""
    if name in MATS:
        return MATS[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = _bsdf(mat)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = scale
    nz.inputs['Detail'].default_value = detail
    nz.inputs['Roughness'].default_value = 0.62
    nt.links.new(tc.outputs['Object' if use_obj else 'Generated'], nz.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.36; ramp.color_ramp.elements[0].color = tuple(c1) + (1.0,)
    ramp.color_ramp.elements[1].position = 0.66; ramp.color_ramp.elements[1].color = tuple(c2) + (1.0,)
    nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    _set(bsdf, ['Roughness'], rough)
    _set(bsdf, ['Specular IOR Level', 'Specular'], spec)
    if bump > 0:
        nz2 = nt.nodes.new('ShaderNodeTexNoise')
        nz2.inputs['Scale'].default_value = bump_scale or scale * 6.0
        nz2.inputs['Detail'].default_value = 5.0
        nt.links.new(tc.outputs['Object' if use_obj else 'Generated'], nz2.inputs['Vector'])
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump
        nt.links.new(nz2.outputs['Fac'], bp.inputs['Height'])
        nt.links.new(bp.outputs['Normal'], bsdf.inputs['Normal'])
    if emit > 0:
        nt.links.new(ramp.outputs['Color'], bsdf.inputs['Emission Color'])
        _set(bsdf, ['Emission Strength'], emit)
    MATS[name] = mat
    return mat


def roof_mat(name, color, rough=0.72, scale=7.0, sheen=0.25):
    """瓦面：顺坡瓦垄的条纹法线 + 轻微湿反光。"""
    if name in MATS:
        return MATS[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = _bsdf(mat)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale, scale * 0.22, 1.0)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'X'
    wv.inputs['Scale'].default_value = 1.0; wv.inputs['Distortion'].default_value = 1.2; wv.inputs['Detail'].default_value = 2.0
    nt.links.new(mp.outputs['Vector'], wv.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    c_dark = tuple(c * 0.62 for c in color); c_lit = tuple(min(1.0, c * 1.22) for c in color)
    ramp.color_ramp.elements[0].position = 0.28; ramp.color_ramp.elements[0].color = c_dark + (1.0,)
    ramp.color_ramp.elements[1].position = 0.74; ramp.color_ramp.elements[1].color = c_lit + (1.0,)
    nt.links.new(wv.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    _set(bsdf, ['Roughness'], rough)
    _set(bsdf, ['Specular IOR Level', 'Specular'], sheen)
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.35; bp.inputs['Distance'].default_value = 0.08
    nt.links.new(wv.outputs['Fac'], bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], bsdf.inputs['Normal'])
    MATS[name] = mat
    return mat


def water_mat(name='Water'):
    if name in MATS:
        return MATS[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = _bsdf(mat)
    _set(bsdf, ['Base Color'], (0.022, 0.036, 0.038, 1.0))
    _set(bsdf, ['Roughness'], 0.055)
    _set(bsdf, ['Specular IOR Level', 'Specular'], 0.62)
    _set(bsdf, ['Coat Weight', 'Clearcoat'], 0.35)
    _set(bsdf, ['Coat Roughness', 'Clearcoat Roughness'], 0.04)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.8, 1.6, 1.0)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.8; nz.inputs['Detail'].default_value = 3.0
    nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.10; bp.inputs['Distance'].default_value = 0.15
    nt.links.new(nz.outputs['Fac'], bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], bsdf.inputs['Normal'])
    MATS[name] = mat
    return mat



def foliage_mat(name, c1, c2, trans_fac=0.35, rough=0.55, bias=1.35, scale=4.5):
    """叶片材质：噪声明暗 + 透光混合（背光时叶脉透亮，避免塑料球感）。"""
    if name in MATS:
        return MATS[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    p = nt.nodes.new('ShaderNodeBsdfPrincipled')
    tr = nt.nodes.new('ShaderNodeBsdfTranslucent')
    mix = nt.nodes.new('ShaderNodeMixShader')
    mix.inputs[0].default_value = trans_fac
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 5.0
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.34; ramp.color_ramp.elements[0].color = tuple(c1) + (1.0,)
    ramp.color_ramp.elements[1].position = 0.70; ramp.color_ramp.elements[1].color = tuple(c2) + (1.0,)
    nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], p.inputs['Base Color'])
    _set(p, ['Roughness'], rough)
    _set(p, ['Specular IOR Level', 'Specular'], 0.28)
    # 透射色略亮，模拟阳光透叶
    gl = nt.nodes.new('ShaderNodeMixRGB'); gl.blend_type = 'MULTIPLY'; gl.inputs['Fac'].default_value = 1.0
    gl.inputs['Color2'].default_value = (bias, bias, bias * 0.92, 1.0)
    nt.links.new(ramp.outputs['Color'], gl.inputs['Color1'])
    nt.links.new(gl.outputs['Color'], tr.inputs['Color'])
    nt.links.new(p.outputs['BSDF'], mix.inputs[1])
    nt.links.new(tr.outputs['BSDF'], mix.inputs[2])
    nt.links.new(mix.outputs['Shader'], out.inputs['Surface'])
    MATS[name] = mat
    return mat

def make_materials():
    M = {}
    # 建筑
    M['roof'] = roof_mat('roof_slate', (0.060, 0.082, 0.090), rough=0.55, scale=8.0, sheen=0.34)
    M['roof_dark'] = roof_mat('roof_ridge', (0.034, 0.046, 0.052), rough=0.55, scale=5.0, sheen=0.30)
    M['roof_rib'] = simple_mat('roof_rib', (0.078, 0.108, 0.132), rough=0.42, spec=0.40)
    M['roof_thatch'] = noise_mat('thatch', (0.16, 0.135, 0.095), (0.34, 0.29, 0.20), scale=5.0, bump=0.5, bump_scale=18.0, rough=0.95)
    M['roof_bark'] = noise_mat('bark_roof', (0.10, 0.085, 0.07), (0.20, 0.17, 0.13), scale=6.0, bump=0.45, rough=0.92)
    M['plaster'] = pbr_mat('plaster', 'plastered_wall_03', sat=0.24, val=0.80, tint=(1.02, 0.95, 0.84), scale=2.3, rough=0.92, spec=0.10)
    M['plaster_ochre'] = pbr_mat('plaster_ochre', 'plastered_wall_03', sat=0.28, val=0.70, tint=(1.02, 0.90, 0.74), scale=2.3, rough=0.92, spec=0.10)
    M['plaster_red'] = pbr_mat('plaster_red', 'plastered_wall_03', sat=0.30, val=0.68, tint=(1.04, 0.82, 0.70), scale=2.3, rough=0.92, spec=0.10)
    M['wood'] = pbr_mat('wood_dark', 'dark_wood', sat=0.28, val=0.40, tint=(1.0, 0.92, 0.84), scale=1.6, rough=0.80, spec=0.18)
    M['wood_warm'] = pbr_mat('wood_warm', 'smoked_walnut_veneer', sat=0.32, val=0.46, tint=(1.02, 0.90, 0.78), scale=1.6, rough=0.78, spec=0.20)
    M['column'] = pbr_mat('column_red', 'dark_wood', sat=0.52, val=0.52, tint=(1.06, 0.42, 0.30), scale=1.2, rough=0.60, spec=0.30)
    M['column_dark'] = pbr_mat('column_dark', 'dark_wood', sat=0.26, val=0.34, tint=(0.98, 0.86, 0.76), scale=1.2, rough=0.66, spec=0.24)
    M['floor_wood'] = pbr_mat('floor_wood', 'old_wood_floor', sat=0.30, val=0.46, tint=(1.0, 0.92, 0.82), scale=2.0, rough=0.66, spec=0.24)
    M['stone'] = pbr_mat('stone_base', 'granite_tile', sat=0.18, val=0.56, tint=(0.96, 0.95, 0.90), scale=2.2, rough=0.84, spec=0.14)
    M['pave'] = pbr_mat('pave', 'precast_stone_paving', sat=0.20, val=0.58, tint=(0.97, 0.94, 0.88), scale=2.8, rough=0.74, spec=0.20)
    M['pave_wet'] = pbr_mat('pave_wet', 'precast_stone_paving', sat=0.20, val=0.46, tint=(0.90, 0.94, 0.92), scale=2.8, rough=0.36, spec=0.38)
    M['stone_wall'] = noise_mat('stone_wall', (0.075, 0.082, 0.080), (0.20, 0.205, 0.185), scale=2.6, bump=0.5, rough=0.92)
    M['rock'] = noise_mat('rock_taihu', (0.048, 0.058, 0.058), (0.215, 0.195, 0.16), scale=1.9, detail=9.0, bump=0.75, bump_scale=5.0, rough=0.90)
    M['rock_moss'] = noise_mat('rock_moss', (0.030, 0.044, 0.036), (0.145, 0.15, 0.105), scale=2.2, detail=9.0, bump=0.7, bump_scale=6.0, rough=0.93)
    M['rock_dark'] = noise_mat('rock_dark', (0.022, 0.028, 0.030), (0.09, 0.10, 0.095), scale=2.1, detail=9.0, bump=0.7, rough=0.84)
    M['gold'] = simple_mat('gold', (0.52, 0.38, 0.16), rough=0.34, metal=0.85)
    M['plaque_gold'] = simple_mat('plaque_gold', (0.80, 0.55, 0.22), rough=0.42, metal=0.30, emission=(1.0, 0.66, 0.28), emit=0.85)
    M['plaque'] = pbr_mat('plaque', 'dark_wood', sat=0.25, val=0.32, tint=(0.95, 0.86, 0.72), scale=0.8, rough=0.55, spec=0.25)
    M['paper_lit'] = simple_mat('paper_lit', (0.62, 0.38, 0.19), rough=0.85, emission=(1.0, 0.44, 0.16), emit=0.62)
    M['paper_dim'] = simple_mat('paper_dim', (0.50, 0.34, 0.19), rough=0.88, emission=(1.0, 0.42, 0.16), emit=0.24)
    M['lantern_red'] = simple_mat('lantern_red', (0.30, 0.045, 0.02), rough=0.55, emission=(1.0, 0.13, 0.035), emit=1.55, coat=0.15)
    M['lantern_amber'] = simple_mat('lantern_amber', (0.42, 0.24, 0.085), rough=0.6, emission=(1.0, 0.44, 0.14), emit=1.25)
    M['fabric_red'] = simple_mat('fabric_red', (0.155, 0.038, 0.030), rough=0.9)
    M['fabric_teal'] = simple_mat('fabric_teal', (0.045, 0.080, 0.075), rough=0.9)
    M['fabric_cream'] = simple_mat('fabric_cream', (0.40, 0.355, 0.27), rough=0.92)
    M['door_red'] = simple_mat('door_red', (0.175, 0.032, 0.020), rough=0.44, coat=0.28)
    M['ceramic'] = simple_mat('ceramic', (0.12, 0.19, 0.18), rough=0.30, coat=0.3)
    # 自然
    M['soil'] = noise_mat('soil', (0.045, 0.052, 0.042), (0.12, 0.11, 0.078), scale=0.9, bump=0.35, bump_scale=6.0, rough=0.95)
    M['moss'] = noise_mat('moss', (0.022, 0.040, 0.030), (0.070, 0.095, 0.058), scale=1.3, bump=0.3, rough=0.95)
    M['field'] = noise_mat('field', (0.038, 0.045, 0.026), (0.085, 0.090, 0.048), scale=3.0, bump=0.4, bump_scale=14.0, rough=0.96)
    M['sand'] = noise_mat('sand', (0.19, 0.18, 0.15), (0.33, 0.31, 0.25), scale=2.5, bump=0.3, rough=0.92)
    M['mountain'] = noise_mat('mountain_far', (0.016, 0.026, 0.027), (0.045, 0.060, 0.058), scale=0.35, detail=7.0, bump=0.0, rough=0.96)
    M['trunk'] = bark_mat('trunk_bark', 'textures/bark.png', uv_tile=0.85, tint=(0.92, 0.86, 0.78), bright=0.95, rough=0.93, spec=0.06)
    M['willow_trunk'] = bark_mat('willow_bark', 'textures/bark.png', uv_tile=0.72, tint=(0.98, 0.93, 0.78), bright=1.02, rough=0.92, spec=0.07)
    M['pine_needle'] = noise_mat('pine_needle', (0.018, 0.036, 0.028), (0.052, 0.080, 0.056), scale=4.5, bump=0.4, bump_scale=20.0, rough=0.92)
    M['leaf_green'] = noise_mat('leaf_green', (0.020, 0.036, 0.026), (0.070, 0.092, 0.052), scale=4.0, bump=0.4, bump_scale=16.0, rough=0.92)
    M['leaf_willow'] = noise_mat('leaf_willow', (0.048, 0.066, 0.034), (0.125, 0.14, 0.070), scale=4.5, bump=0.35, rough=0.92)
    M['leaf_blossom'] = noise_mat('leaf_blossom', (0.20, 0.085, 0.095), (0.44, 0.22, 0.235), scale=5.5, bump=0.40, bump_scale=22.0, rough=0.90)
    M['leaf_blossom_w'] = noise_mat('leaf_blossom_white', (0.30, 0.27, 0.22), (0.56, 0.52, 0.44), scale=5.0, bump=0.35, rough=0.90)
    M['leaf_maple'] = noise_mat('leaf_maple', (0.14, 0.042, 0.024), (0.32, 0.105, 0.045), scale=4.5, bump=0.35, rough=0.90)
    M['bamboo_culm'] = noise_mat('bamboo_culm', (0.040, 0.060, 0.030), (0.115, 0.135, 0.068), scale=6.0, bump=0.25, rough=0.55, spec=0.35)
    M['bamboo_leaf'] = noise_mat('bamboo_leaf', (0.020, 0.038, 0.024), (0.072, 0.096, 0.050), scale=8.0, bump=0.25, rough=0.88)
    M['lotus_leaf'] = noise_mat('lotus_leaf', (0.022, 0.044, 0.034), (0.065, 0.090, 0.062), scale=5.0, bump=0.35, rough=0.62, spec=0.34)
    # 受光新荷与成熟莲蓬（第四轮：区分嫩叶/莲蓬，避免莲蓬读成白蘑菇）
    M['lotus_leaf_sun'] = noise_mat('lotus_leaf_sun', (0.045, 0.085, 0.036), (0.115, 0.165, 0.060), scale=5.0, bump=0.35, rough=0.58, spec=0.36)
    M['lotus_pod'] = noise_mat('lotus_pod', (0.16, 0.115, 0.045), (0.30, 0.225, 0.090), scale=7.0, bump=0.4, rough=0.86)
    M['lotus_flower'] = noise_mat('lotus_flower', (0.32, 0.14, 0.14), (0.68, 0.42, 0.38), scale=6.0, bump=0.2, rough=0.8)
    M['lotus_flower_inner'] = simple_mat('lotus_flower_inner', (0.68, 0.52, 0.45), rough=0.82, spec=0.14)
    M['reed'] = noise_mat('reed', (0.085, 0.078, 0.045), (0.23, 0.20, 0.11), scale=6.0, bump=0.2, rough=0.92)
    M['reed_plume'] = simple_mat('reed_plume', (0.36, 0.29, 0.19), rough=0.95, spec=0.05)
    M['water'] = water_mat('water')
    # 第四轮水面点景：锦鲤与飞鸟
    M['koi_orange'] = simple_mat('koi_orange', (0.86, 0.28, 0.06), rough=0.30, spec=0.45)
    M['koi_white'] = simple_mat('koi_white', (0.86, 0.82, 0.72), rough=0.32, spec=0.42)
    M['bird'] = simple_mat('bird', (0.05, 0.045, 0.055), rough=0.9, spec=0.05)
    M['moon'] = simple_mat('moon_disc', (1.0, 0.92, 0.78), rough=0.5, emission=(1.0, 0.86, 0.68), emit=2.2)
    M['firefly'] = simple_mat('firefly', (1.0, 0.6, 0.22), rough=0.4, emission=(1.0, 0.55, 0.16), emit=3.2)
    # 透光叶片材质（几何叶片用）
    M['leaf_green_l'] = foliage_mat('leaf_green_l', (0.022, 0.050, 0.026), (0.090, 0.135, 0.058), trans_fac=0.38, bias=1.45)
    # 受光新叶：树冠外缘提亮偏黄绿，拉开明暗层次（第四轮）
    M['leaf_sun_l'] = foliage_mat('leaf_sun_l', (0.060, 0.120, 0.032), (0.210, 0.300, 0.090), trans_fac=0.42, bias=1.5)
    M['leaf_deep_l'] = foliage_mat('leaf_deep_l', (0.010, 0.026, 0.016), (0.040, 0.075, 0.038), trans_fac=0.22, bias=1.20)
    M['leaf_willow_l'] = foliage_mat('leaf_willow_l', (0.050, 0.082, 0.030), (0.150, 0.185, 0.072), trans_fac=0.42, bias=1.4)
    M['leaf_pink_l'] = foliage_mat('leaf_pink_l', (0.235, 0.085, 0.095), (0.560, 0.255, 0.270), trans_fac=0.45, bias=1.35, scale=6.0)
    M['leaf_white_l'] = foliage_mat('leaf_white_l', (0.300, 0.265, 0.215), (0.700, 0.640, 0.540), trans_fac=0.42, bias=1.3, scale=6.0)
    M['leaf_maple_l'] = foliage_mat('leaf_maple_l', (0.135, 0.038, 0.018), (0.420, 0.125, 0.045), trans_fac=0.40, bias=1.35, scale=5.0)
    M['pine_needle_l'] = foliage_mat('pine_needle_l', (0.014, 0.034, 0.024), (0.052, 0.095, 0.058), trans_fac=0.22, bias=1.25, scale=6.0)
    M['bamboo_leaf_l'] = foliage_mat('bamboo_leaf_l', (0.020, 0.044, 0.022), (0.090, 0.130, 0.050), trans_fac=0.40, bias=1.45, scale=7.0)
    M['reed_l'] = foliage_mat('reed_l', (0.075, 0.065, 0.030), (0.230, 0.195, 0.085), trans_fac=0.35, bias=1.35, scale=6.0)
    M['grass_l'] = foliage_mat('grass_l', (0.025, 0.050, 0.022), (0.105, 0.140, 0.050), trans_fac=0.42, bias=1.45, scale=7.0)
    M['lotus_leaf_l'] = foliage_mat('lotus_leaf_l', (0.022, 0.052, 0.036), (0.085, 0.130, 0.070), trans_fac=0.30, bias=1.35, scale=6.0)
    M['shrub_l'] = foliage_mat('shrub_l', (0.018, 0.042, 0.020), (0.070, 0.115, 0.042), trans_fac=0.36, bias=1.4, scale=6.0)

    M['star'] = simple_mat('star_dot', (0.8, 0.85, 0.8), rough=0.5, emission=(0.8, 0.86, 0.85), emit=2.0)
    return M


def box_uv(me, tile, rot_z=0.0):
    if not me.uv_layers:
        me.uv_layers.new(name='UVMap')
    uv = me.uv_layers.active.data
    c, s = math.cos(rot_z), math.sin(rot_z)
    for poly in me.polygons:
        n = poly.normal
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            x, y, z = v.x, v.y, v.z
            if abs(n.z) > 0.72:
                u, w = x * c - y * s, x * s + y * c
            elif abs(n.x) > abs(n.y):
                u, w = y, z
            else:
                u, w = x, z
            uv[li].uv = (u * tile, w * tile)


def mesh_obj(name, verts, faces, mat, coll, smooth=False, uvs=None, rot_z=0.0):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    if mat is not None:
        me.materials.append(mat)
        if uvs is None and 'uv_tile' in mat:
            box_uv(me, float(mat['uv_tile']), rot_z)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    STATS['objects'] += 1; STATS['verts'] += len(me.vertices); STATS['faces'] += len(me.polygons)
    return ob


def box(name, cx, cy, z0, sx, sy, sz, mat, coll, rot=0.0, smooth=False):
    hx, hy = sx / 2.0, sy / 2.0
    pts = [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)]
    c, s = math.cos(rot), math.sin(rot)
    verts = [(cx + x * c - y * s, cy + x * s + y * c, z0 + z) for z in (0, sz) for (x, y) in pts]
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return mesh_obj(name, verts, faces, mat, coll, smooth, rot_z=rot)


def cyl(name, cx, cy, z0, r, h, mat, coll, seg=14, r_top=None, smooth=True, cap=True, rot=0.0):
    rt = r if r_top is None else r_top
    verts, faces = [], []
    for k in range(seg):
        a = 2 * math.pi * k / seg + rot
        ca, sa = math.cos(a), math.sin(a)
        verts.append((cx + r * ca, cy + r * sa, z0)); verts.append((cx + rt * ca, cy + rt * sa, z0 + h))
    for k in range(seg):
        k2 = (k + 1) % seg
        faces.append((2 * k, 2 * k2, 2 * k2 + 1, 2 * k + 1))
    if cap:
        faces.append(tuple(2 * k + 1 for k in range(seg))[::-1])
        faces.append(tuple(2 * k for k in range(seg)))
    return mesh_obj(name, verts, faces, mat, coll, smooth)


def lathe(name, cx, cy, profile, mat, coll, seg=20, smooth=True, cap_bottom=True, cap_top=True):
    """profile: [(radius, z), ...]"""
    verts, faces = [], []
    n = len(profile)
    for k in range(seg):
        a = 2 * math.pi * k / seg
        ca, sa = math.cos(a), math.sin(a)
        for r, z in profile:
            verts.append((cx + r * ca, cy + r * sa, z))
    for k in range(seg):
        k2 = (k + 1) % seg
        for j in range(n - 1):
            a0 = k * n + j; a1 = k * n + j + 1; b0 = k2 * n + j; b1 = k2 * n + j + 1
            faces.append((a0, b0, b1, a1))
    if cap_bottom:
        faces.append(tuple(k * n for k in range(seg)))
    if cap_top:
        faces.append(tuple(k * n + n - 1 for k in range(seg))[::-1])
    return mesh_obj(name, verts, faces, mat, coll, smooth)


def tube(name, pts, r, mat, coll, seg=6, caps=True, smooth=True):
    """沿折线生成半径 r 的圆管（可首尾变细用 r 列表）。"""
    pts = [Vector(p) for p in pts]
    n = len(pts)
    radii = r if isinstance(r, (list, tuple)) else [r] * n
    verts, faces = [], []
    prev_n = None
    for i, p in enumerate(pts):
        if i == 0:
            tang = (pts[1] - pts[0]).normalized()
        elif i == n - 1:
            tang = (pts[-1] - pts[-2]).normalized()
        else:
            tang = (pts[i + 1] - pts[i - 1]).normalized()
        ref = Vector((0, 0, 1)) if abs(tang.z) < 0.92 else Vector((1, 0, 0))
        u = tang.cross(ref).normalized()
        v = tang.cross(u).normalized()
        for k in range(seg):
            a = 2 * math.pi * k / seg
            off = (u * math.cos(a) + v * math.sin(a)) * radii[i]
            verts.append(tuple(p + off))
    for i in range(n - 1):
        for k in range(seg):
            k2 = (k + 1) % seg
            a = i * seg + k; b = i * seg + k2; c = (i + 1) * seg + k2; d = (i + 1) * seg + k
            faces.append((a, b, c, d))
    if caps:
        faces.append(tuple(range(seg))[::-1])
        faces.append(tuple((n - 1) * seg + k for k in range(seg)))
    return mesh_obj(name, verts, faces, mat, coll, smooth)


def wire_curve(name, pts, r, mat, coll, cyclic=False):
    """细线：用 tube 已经够用，保留别名方便檐角、柳条等。"""
    return tube(name, pts, r, mat, coll, seg=5, caps=not cyclic)


def text_obj(name, body, x, y, z, size, mat, coll, extrude=0.02, face='south', rot_z=0.0, font=FONT_KAI, align='CENTER', spacing=1.0):
    cu = bpy.data.curves.new(name + '_cu', 'FONT')
    cu.body = body
    cu.size = size
    cu.align_x = align
    cu.align_y = 'CENTER'
    cu.extrude = extrude
    cu.space_character = spacing
    try:
        cu.font = bpy.data.fonts.load(font, check_existing=True)
    except Exception:
        pass
    ob = bpy.data.objects.new(name, cu)
    coll.objects.link(ob)
    ob.location = (x, y, z)
    rz = {'south': 0.0, 'north': math.pi, 'east': math.pi / 2, 'west': -math.pi / 2}.get(face, 0.0)
    ob.rotation_euler = (math.radians(90), 0, rz + rot_z)
    if mat is not None:
        cu.materials.append(mat)
    STATS['objects'] += 1
    return ob


def inst_obj(name, tpl, loc, scale=1.0, rot=(0, 0, 0), coll=None):
    ob = bpy.data.objects.new(name, tpl)
    (coll or bpy.context.scene.collection).objects.link(ob)
    ob.location = loc
    if isinstance(scale, (tuple, list)):
        ob.scale = scale
    else:
        ob.scale = (scale, scale, scale)
    ob.rotation_euler = rot
    STATS['objects'] += 1
    return ob


def register_tpl(name, verts, faces, mat, smooth=True):
    me = bpy.data.meshes.new('tpl_' + name)
    me.from_pydata(verts, [], faces)
    me.update()
    if mat is not None:
        me.materials.append(mat)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    MESH_TPL[name] = me
    return me
