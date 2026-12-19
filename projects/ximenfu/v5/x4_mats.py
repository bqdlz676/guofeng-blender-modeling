# -*- coding: utf-8 -*-
"""Material library built from Poly Haven PBR maps + procedural ink textures."""
import bpy
from x4_core import MATS, pbr_mat, simple_mat, image_mat, water_mat, _principled, _set_in



def _far_ground_mat():
    mat = bpy.data.materials.new('FarGround')
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = _principled(mat)
    _set_in(bsdf, ['Roughness'], 0.97)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 0.045
    nz.inputs['Detail'].default_value = 6.0
    nz.inputs['Roughness'].default_value = 0.62
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    cr = ramp.color_ramp
    cr.elements[0].position = 0.34; cr.elements[0].color = (0.045, 0.062, 0.032, 1.0)
    cr.elements[1].position = 0.72; cr.elements[1].color = (0.135, 0.115, 0.062, 1.0)
    e = cr.elements.new(0.52); e.color = (0.075, 0.095, 0.042, 1.0)
    nt.links.new(nz.outputs['Fac'], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], bsdf.inputs['Base Color'])
    MATS['FarGround'] = mat
    return mat



def _weather(mat, lo=(0.70, 0.69, 0.66), hi=(1.0, 0.99, 0.96), scale=1.6, detail=5.0, lo_pos=0.36, hi_pos=0.68):
    """Large-scale mottled staining multiplied into Base Color so big wall planes never look flat."""
    nt = mat.node_tree; bsdf = _principled(mat)
    inp = bsdf.inputs['Base Color']
    if not inp.links:
        return mat
    src = inp.links[0].from_socket
    tc = nt.nodes.new('ShaderNodeTexCoord'); tc.location = (-980, 520)
    mp = nt.nodes.new('ShaderNodeMapping'); mp.location = (-800, 520)
    mp.inputs['Scale'].default_value = (1.0, 1.0, 1.4)
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector'])
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.location = (-620, 520)
    nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = detail
    nz.inputs['Roughness'].default_value = 0.62
    nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.location = (-420, 520)
    ramp.color_ramp.elements[0].position = lo_pos; ramp.color_ramp.elements[0].color = tuple(lo) + (1.0,)
    ramp.color_ramp.elements[1].position = hi_pos; ramp.color_ramp.elements[1].color = tuple(hi) + (1.0,)
    nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac'])
    mix = nt.nodes.new('ShaderNodeMixRGB'); mix.blend_type = 'MULTIPLY'; mix.inputs['Fac'].default_value = 1.0
    mix.location = (-120, 420)
    nt.links.new(src, mix.inputs['Color1'])
    nt.links.new(ramp.outputs['Color'], mix.inputs['Color2'])
    nt.links.new(mix.outputs['Color'], inp)
    return mat


def _silk_lantern_mat(name, base, emit, strength, ribs=14):
    """Ribbed silk lantern: vertical meridian shading + paper grain derived from Generated coords
    (works for every lantern body mesh without bespoke UVs)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree; bsdf = _principled(mat)
    _set_in(bsdf, ['Base Color'], tuple(base) + (1.0,))
    _set_in(bsdf, ['Roughness'], 0.56)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    dx = nt.nodes.new('ShaderNodeMath'); dx.operation = 'SUBTRACT'; dx.inputs[1].default_value = 0.5
    dy = nt.nodes.new('ShaderNodeMath'); dy.operation = 'SUBTRACT'; dy.inputs[1].default_value = 0.5
    nt.links.new(sep.outputs['X'], dx.inputs[0]); nt.links.new(sep.outputs['Y'], dy.inputs[0])
    ang = nt.nodes.new('ShaderNodeMath'); ang.operation = 'ARCTAN2'
    nt.links.new(dy.outputs[0], ang.inputs[0]); nt.links.new(dx.outputs[0], ang.inputs[1])
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = float(ribs)
    nt.links.new(ang.outputs[0], mul.inputs[0])
    sn = nt.nodes.new('ShaderNodeMath'); sn.operation = 'SINE'
    nt.links.new(mul.outputs[0], sn.inputs[0])
    hlf = nt.nodes.new('ShaderNodeMath'); hlf.operation = 'MULTIPLY_ADD'
    hlf.inputs[1].default_value = 0.5; hlf.inputs[2].default_value = 0.5
    nt.links.new(sn.outputs[0], hlf.inputs[0])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    cr = ramp.color_ramp
    cr.elements[0].position = 0.0; cr.elements[0].color = (0.32, 0.32, 0.32, 1.0)
    cr.elements[1].position = 1.0; cr.elements[1].color = (0.32, 0.32, 0.32, 1.0)
    e = cr.elements.new(0.26); e.color = (0.94, 0.94, 0.94, 1.0)
    e = cr.elements.new(0.74); e.color = (0.94, 0.94, 0.94, 1.0)
    nt.links.new(hlf.outputs[0], ramp.inputs['Fac'])
    # paper grain
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 16.0
    nz.inputs['Detail'].default_value = 3.0
    nt.links.new(tc.outputs['Generated'], nz.inputs['Vector'])
    gramp = nt.nodes.new('ShaderNodeValToRGB')
    gramp.color_ramp.elements[0].position = 0.36; gramp.color_ramp.elements[0].color = (0.78, 0.78, 0.78, 1.0)
    gramp.color_ramp.elements[1].position = 0.68; gramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(nz.outputs['Fac'], gramp.inputs['Fac'])
    m1 = nt.nodes.new('ShaderNodeMixRGB'); m1.blend_type = 'MULTIPLY'; m1.inputs['Fac'].default_value = 1.0
    nt.links.new(ramp.outputs['Color'], m1.inputs['Color1']); nt.links.new(gramp.outputs['Color'], m1.inputs['Color2'])
    ec = nt.nodes.new('ShaderNodeMixRGB'); ec.blend_type = 'MULTIPLY'; ec.inputs['Fac'].default_value = 1.0
    ec.inputs['Color1'].default_value = tuple(emit) + (1.0,)
    nt.links.new(m1.outputs['Color'], ec.inputs['Color2'])
    nt.links.new(ec.outputs['Color'], bsdf.inputs.get('Emission Color') or bsdf.inputs.get('Emission'))
    _set_in(bsdf, ['Emission Strength'], strength)
    MATS[name] = mat
    return mat

def init_materials():
    M = {}
    # --- real PBR surfaces (sizes in manifest are millimetres; pbr_mat converts to metres)
    M['plaster'] = _weather(pbr_mat('Plaster', 'plastered_wall_03', rough_mul=0.92, norm_strength=0.62, tint=(0.86, 0.85, 0.81)))
    M['brick'] = pbr_mat('Brick', 'brick_wall_11', norm_strength=0.9, tint=(0.50, 0.52, 0.56))
    M['roof'] = pbr_mat('RoofTiles', 'grey_roof_tiles_02', norm_strength=1.0, tint=(0.46, 0.52, 0.63), rough_mul=0.72)
    M['roof_rib'] = pbr_mat('RoofRibs', 'grey_roof_tiles_02', norm_strength=0.65, tint=(0.34, 0.39, 0.50), size_override=0.9, rough_mul=0.72)
    M['ridge'] = pbr_mat('RidgeTile', 'grey_roof_tiles_02', norm_strength=0.55, tint=(0.25, 0.29, 0.39), size_override=0.8, rough_mul=0.8)
    M['wood_dark'] = pbr_mat('WoodDark', 'dark_wood', norm_strength=0.8, tint=(0.52, 0.42, 0.35))
    M['wood_plank'] = pbr_mat('WoodPlank', 'dark_wooden_planks', norm_strength=0.8, tint=(0.48, 0.38, 0.31))
    M['walnut'] = pbr_mat('Walnut', 'smoked_walnut_veneer', norm_strength=0.65, tint=(0.31, 0.19, 0.14), rough_mul=0.80)
    M['bedwood'] = pbr_mat('RosewoodBed', 'smoked_walnut_veneer', norm_strength=0.7, tint=(0.17, 0.095, 0.070), rough_mul=0.68)
    M['wood_floor'] = pbr_mat('WoodFloor', 'old_wood_floor', norm_strength=0.75, tint=(0.46, 0.35, 0.27), rough_mul=0.85)
    M['pave'] = pbr_mat('Paving', 'precast_stone_paving', norm_strength=0.82, tint=(0.78, 0.77, 0.74), rough_mul=0.54)
    M['granite'] = pbr_mat('Granite', 'granite_tile', norm_strength=0.65, tint=(0.66, 0.63, 0.58), rough_mul=0.70)
    M['stone'] = pbr_mat('StoneBase', 'monastery_stone_floor', norm_strength=0.85, tint=(0.72, 0.71, 0.68), rough_mul=0.85)
    M['stone_garden'] = pbr_mat('StoneGarden', 'stone_floor', norm_strength=0.85, tint=(1.04, 0.98, 0.88), size_override=1.8, rough_mul=0.68)
    M['rock'] = pbr_mat('Rock', 'monastery_stone_floor', norm_strength=1.0, tint=(0.55, 0.56, 0.58), size_override=1.15, rough_mul=0.9)
    M['rock_dark'] = pbr_mat('RockDark', 'monastery_stone_floor', norm_strength=1.0, tint=(0.32, 0.34, 0.38), size_override=1.0, rough_mul=0.9)
    M['fabric'] = pbr_mat('Fabric', 'floral_jacquard', norm_strength=0.45, tint=(0.88, 0.70, 0.56), size_override=0.50)
    M['fabric_red'] = pbr_mat('FabricRed', 'floral_jacquard', norm_strength=0.45, tint=(2.3, 0.40, 0.28), size_override=0.55, rough_mul=0.82)
    M['fabric_blue'] = pbr_mat('FabricBlue', 'floral_jacquard', norm_strength=0.45, tint=(0.20, 0.34, 0.52), size_override=0.55)
    M['soil'] = pbr_mat('MossGround', 'stone_floor', norm_strength=0.5, tint=(0.115, 0.145, 0.08), size_override=4.2)
    M['far_ground'] = _far_ground_mat()
    M['carved_stone'] = simple_mat('CarvedStone', (0.30, 0.29, 0.26), rough=0.80)
    M['paper_shade'] = simple_mat('PaperShade', (0.22, 0.18, 0.12), rough=0.88)
    M['hill'] = simple_mat('Hill', (0.035, 0.05, 0.095), rough=0.95)
    M['neighbor_wall'] = _weather(pbr_mat('NeighborWall', 'plastered_wall_03', rough_mul=0.92, norm_strength=0.55, tint=(0.56, 0.56, 0.55)), scale=2.2)
    M['neighbor_roof'] = pbr_mat('NeighborRoof', 'grey_roof_tiles_02', tint=(0.30, 0.35, 0.45), norm_strength=0.75, rough_mul=0.8)
    # --- painted / lacquered wood
    M['column'] = pbr_mat('ColumnLacquer', 'dark_wood', tint=(0.66, 0.19, 0.13), norm_strength=0.65, rough_mul=0.66)
    M['red_door'] = pbr_mat('RedDoor', 'dark_wood', tint=(0.76, 0.15, 0.10), norm_strength=0.65, rough_mul=0.68)
    M['red_lacquer'] = simple_mat('RedLacquer', (0.30, 0.03, 0.022), rough=0.26, coat=0.45)
    M['black_lacquer'] = simple_mat('BlackLacquer', (0.025, 0.022, 0.02), rough=0.22, coat=0.5)
    # --- metals & ceramics
    M['gold'] = simple_mat('Gold', (0.83, 0.55, 0.18), rough=0.25, metal=1.0)
    M['brass'] = simple_mat('Brass', (0.50, 0.32, 0.12), rough=0.35, metal=1.0)
    M['bronze'] = simple_mat('Bronze', (0.19, 0.12, 0.065), rough=0.42, metal=1.0)
    M['ceramic_green'] = simple_mat('Celadon', (0.15, 0.31, 0.25), rough=0.12, coat=0.55)
    M['ceramic_blue'] = simple_mat('BlueWhite', (0.76, 0.79, 0.84), rough=0.10, coat=0.60)
    M['ceramic_white'] = simple_mat('Porcelain', (0.85, 0.82, 0.74), rough=0.12, coat=0.5)
    M['ceramic_dark'] = simple_mat('DarkGlaze', (0.05, 0.03, 0.025), rough=0.14, coat=0.5)
    # --- paper, ink, textiles with images (explicit or tiled)
    M['paper'] = image_mat('PaperGlow', 'paper.png', tile_m=1.5, rough=0.85, emission_strength=1.15, emission_color=(1.0, 0.54, 0.23), bump=0.12)
    M['paper_dim'] = image_mat('PaperDim', 'paper.png', tile_m=1.5, rough=0.85, emission_strength=0.30, emission_color=(1.0, 0.7, 0.42), bump=0.12)
    M['scroll'] = image_mat('ScrollInk', 'scroll.png', tile_m=None, rough=0.82, bump=0.04)
    M['screen'] = image_mat('ScreenInk', 'screen.png', tile_m=None, rough=0.78, bump=0.04)
    M['rug'] = image_mat('RugWoven', 'rug.png', tile_m=None, rough=0.95, bump=0.50)
    M['silk_green'] = image_mat('SilkGreen', 'silk_green.png', tile_m=0.75, rough=0.55, bump=0.18)
    M['silk_red'] = image_mat('SilkRed', 'silk_red.png', tile_m=0.75, rough=0.55, bump=0.18)
    M['silk_cream'] = image_mat('SilkCream', 'silk_cream.png', tile_m=0.75, rough=0.55, bump=0.18)
    M['silk_blue'] = image_mat('SilkBlue', 'silk_blue.png', tile_m=0.75, rough=0.55, bump=0.18)
    M['floor_hall'] = image_mat('FloorHall', 'floor_hall.png', tile_m=2.2, rough=0.50, bump=0.35)
    # --- nature
    M['leaf_dark'] = simple_mat('LeafDark', (0.022, 0.060, 0.020), rough=0.55)
    M['leaf_mid'] = simple_mat('LeafMid', (0.048, 0.112, 0.030), rough=0.50)
    M['leaf_light'] = simple_mat('LeafLight', (0.092, 0.165, 0.046), rough=0.50)
    M['leaf_willow'] = simple_mat('LeafWillow', (0.125, 0.195, 0.055), rough=0.55)
    M['leaf_bamboo'] = simple_mat('LeafBamboo', (0.060, 0.150, 0.048), rough=0.5)
    M['blossom'] = simple_mat('Blossom', (0.78, 0.36, 0.42), rough=0.55)
    M['blossom_white'] = simple_mat('BlossomWhite', (0.86, 0.72, 0.70), rough=0.55)
    M['bamboo'] = simple_mat('Bamboo', (0.12, 0.19, 0.062), rough=0.45)
    M['bamboo_node'] = simple_mat('BambooNode', (0.27, 0.33, 0.11), rough=0.5)
    M['bark'] = pbr_mat('Bark', 'dark_wood', tint=(0.52, 0.40, 0.28), norm_strength=1.0, size_override=0.65)
    M['bark_willow'] = pbr_mat('BarkWillow', 'dark_wood', tint=(0.44, 0.36, 0.25), norm_strength=1.0, size_override=0.65)
    M['bark_pine'] = pbr_mat('BarkPine', 'dark_wood', tint=(0.55, 0.34, 0.24), norm_strength=1.1, size_override=0.6)
    M['water'] = water_mat()
    M['koi_orange'] = simple_mat('KoiOrange', (0.80, 0.24, 0.04), rough=0.32)
    M['koi_white'] = simple_mat('KoiWhite', (0.86, 0.80, 0.72), rough=0.32)
    M['koi_black'] = simple_mat('KoiBlack', (0.025, 0.025, 0.028), rough=0.32)
    # --- lights/emissives
    M['lantern_red'] = _silk_lantern_mat('LanternRed', (0.30, 0.020, 0.009), (1.0, 0.115, 0.030), 0.72, 16)
    M['lantern_warm'] = _silk_lantern_mat('LanternWarm', (0.42, 0.19, 0.058), (1.0, 0.300, 0.090), 0.85, 14)
    M['lantern_paper'] = _silk_lantern_mat('LanternPaper', (0.40, 0.18, 0.055), (1.0, 0.310, 0.095), 0.78, 12)
    M['lantern_plain'] = simple_mat('LanternPlain', (0.85, 0.48, 0.22), rough=0.75)
    M['tassel'] = simple_mat('Tassel', (0.42, 0.035, 0.025), rough=0.8)
    M['firefly'] = simple_mat('Firefly', (0.95, 0.62, 0.22), rough=0.4, emission=(1.0, 0.60, 0.20), emit_strength=11.0)
    M['ink_dark'] = simple_mat('InkDark', (0.025, 0.025, 0.03), rough=0.7)
    M['plaque_board'] = simple_mat('PlaqueBoard', (0.030, 0.020, 0.016), rough=0.32, coat=0.35)
    M['stone_lamp'] = pbr_mat('StoneLamp', 'monastery_stone_floor', tint=(0.68, 0.67, 0.64), size_override=0.8)
    M['moon_rim'] = pbr_mat('MoonRim', 'monastery_stone_floor', tint=(0.76, 0.76, 0.74), norm_strength=0.6, size_override=0.95)
    M['rope'] = simple_mat('Rope', (0.12, 0.08, 0.05), rough=0.85)
    # --- snow & snow-night additions
    M['snow'] = simple_mat('SnowDrift', (0.80, 0.85, 0.95), rough=0.56, coat=0.10)
    M['snow_fall'] = simple_mat('SnowFall', (0.88, 0.92, 1.0), rough=0.4,
                                emission=(0.78, 0.86, 1.0), emit_strength=0.95)
    M['ceiling_hall'] = simple_mat('CeilingHall', (0.30, 0.205, 0.14), rough=0.76)
    M['boxwood'] = simple_mat('BoxwoodSnow', (0.032, 0.062, 0.034), rough=0.74)
    _add_snow_coat(M['boxwood'], z_lo=0.08, z_hi=0.60, noise_scale=2.6, noise_lo=0.30, noise_hi=0.50, strength=0.96, rough=0.58)
    # 湿亮反光：地面/厅堂地砖更镜面
    for _k, _r in (('pave', 0.42), ('floor_hall', 0.32), ('granite', 0.62)):
        _m = M.get(_k)
        if _m is not None:
            _pb = next((n for n in _m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
            if _pb is not None:
                _set_in(_pb, ['Roughness'], _r)
    # 席面更红更暖，给冷蓝夜景一个撞色焦点
    for _k, _tint in (('lantern_red', None),):
        pass
    _snow_specs = {
        'roof': dict(z_lo=0.28, z_hi=0.70, noise_scale=1.25, noise_lo=0.36, noise_hi=0.52, strength=0.95),
        'roof_rib': dict(z_lo=0.18, z_hi=0.55, noise_scale=1.45, noise_lo=0.34, noise_hi=0.52, strength=0.95),
        'ridge': dict(z_lo=0.15, z_hi=0.50, noise_scale=1.60, noise_lo=0.32, noise_hi=0.50, strength=0.95),
        'neighbor_roof': dict(z_lo=0.28, z_hi=0.70, noise_scale=1.25, noise_lo=0.36, noise_hi=0.52, strength=0.94),
        'plaster': dict(z_lo=0.62, z_hi=0.90, noise_scale=2.20, noise_lo=0.40, noise_hi=0.58, strength=0.92),
        'neighbor_wall': dict(z_lo=0.62, z_hi=0.90, noise_scale=2.20, noise_lo=0.40, noise_hi=0.58, strength=0.92),
        'bark': dict(z_lo=0.35, z_hi=0.80, noise_scale=1.20, noise_lo=0.42, noise_hi=0.58, strength=0.88),
        'bark_willow': dict(z_lo=0.35, z_hi=0.80, noise_scale=1.20, noise_lo=0.42, noise_hi=0.58, strength=0.88),
        'bark_pine': dict(z_lo=0.35, z_hi=0.80, noise_scale=1.20, noise_lo=0.42, noise_hi=0.58, strength=0.88),
        'rock': dict(z_lo=0.35, z_hi=0.78, noise_scale=1.10, noise_lo=0.39, noise_hi=0.56, strength=0.92),
        'rock_dark': dict(z_lo=0.30, z_hi=0.72, noise_scale=1.10, noise_lo=0.36, noise_hi=0.54, strength=0.92),
        'soil': dict(z_lo=0.80, z_hi=0.99, noise_scale=0.42, noise_lo=0.32, noise_hi=0.50, strength=0.88),
        'far_ground': dict(z_lo=0.75, z_hi=0.99, noise_scale=0.055, noise_lo=0.34, noise_hi=0.52, strength=0.80),
        'hill': dict(z_lo=0.25, z_hi=0.75, noise_scale=0.020, noise_lo=0.30, noise_hi=0.55, strength=0.80),
        'stone_lamp': dict(z_lo=0.45, z_hi=0.88, noise_scale=1.80, noise_lo=0.38, noise_hi=0.56, strength=0.95),
        'stone_garden': dict(z_lo=0.86, z_hi=0.99, noise_scale=0.65, noise_lo=0.40, noise_hi=0.55, strength=0.66),
        'pave': dict(z_lo=0.88, z_hi=0.99, noise_scale=0.32, noise_lo=0.40, noise_hi=0.56, strength=0.74),
        'granite': dict(z_lo=0.75, z_hi=0.95, noise_scale=1.00, noise_lo=0.45, noise_hi=0.58, strength=0.75),
        'leaf_dark': dict(z_lo=0.22, z_hi=0.85, noise_scale=3.0, noise_lo=0.50, noise_hi=0.66, strength=0.70),
        'leaf_mid': dict(z_lo=0.22, z_hi=0.85, noise_scale=3.0, noise_lo=0.50, noise_hi=0.66, strength=0.70),
        'leaf_light': dict(z_lo=0.22, z_hi=0.85, noise_scale=3.0, noise_lo=0.50, noise_hi=0.66, strength=0.62),
        'leaf_willow': dict(z_lo=0.22, z_hi=0.85, noise_scale=3.0, noise_lo=0.52, noise_hi=0.68, strength=0.62),
        'leaf_bamboo': dict(z_lo=0.22, z_hi=0.85, noise_scale=3.0, noise_lo=0.52, noise_hi=0.68, strength=0.60),
        'blossom': dict(z_lo=0.25, z_hi=0.85, noise_scale=3.2, noise_lo=0.55, noise_hi=0.70, strength=0.55),
        'blossom_white': dict(z_lo=0.25, z_hi=0.85, noise_scale=3.2, noise_lo=0.55, noise_hi=0.70, strength=0.58),
    }
    for _k, _kw in _snow_specs.items():
        if _k in M:
            _add_snow_coat(M[_k], **_kw)
    _add_ceiling_lighten(M.get('ceiling_hall'))
    MATS.update(M)
    return M



def _add_snow_coat(mat, z_lo=0.35, z_hi=0.85, noise_scale=1.8, noise_lo=0.40, noise_hi=0.60,
                   strength=0.9, color=(0.78, 0.83, 0.93), rough=0.55):
    """按法线朝上程度 + 物体噪声在材质表面叠一层积雪（不动原材质，只改表面输出）。"""
    if mat is None or 'snow_coat' in mat:
        return
    nt = mat.node_tree
    out = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None)
    if out is None or not out.inputs['Surface'].links:
        return
    src = out.inputs['Surface'].links[0].from_socket
    geom = nt.nodes.new('ShaderNodeNewGeometry')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(geom.outputs['Normal'], sep.inputs[0])
    zr = nt.nodes.new('ShaderNodeMapRange')
    zr.clamp = True; zr.interpolation_type = 'SMOOTHSTEP'
    zr.inputs['From Min'].default_value = z_lo; zr.inputs['From Max'].default_value = z_hi
    nt.links.new(sep.outputs['Z'], zr.inputs['Value'])
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = noise_scale
    nz.inputs['Detail'].default_value = 4.5
    nz.inputs['Roughness'].default_value = 0.58
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    nr = nt.nodes.new('ShaderNodeValToRGB')
    cr = nr.color_ramp
    cr.elements[0].position = noise_lo; cr.elements[0].color = (0, 0, 0, 1)
    cr.elements[1].position = noise_hi; cr.elements[1].color = (1, 1, 1, 1)
    nt.links.new(nz.outputs['Fac'], nr.inputs['Fac'])
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
    nt.links.new(zr.outputs['Result'], mul.inputs[0])
    nt.links.new(nr.outputs['Color'], mul.inputs[1])
    ms = nt.nodes.new('ShaderNodeMath'); ms.operation = 'MULTIPLY'; ms.use_clamp = True
    nt.links.new(mul.outputs[0], ms.inputs[0]); ms.inputs[1].default_value = strength
    snow = nt.nodes.new('ShaderNodeBsdfPrincipled')
    _set_in(snow, ['Base Color'], tuple(color) + (1.0,))
    _set_in(snow, ['Roughness'], rough)
    _set_in(snow, ['Specular IOR Level', 'Specular'], 0.38)
    nz2 = nt.nodes.new('ShaderNodeTexNoise')
    nz2.inputs['Scale'].default_value = 34.0; nz2.inputs['Detail'].default_value = 3.0
    nt.links.new(tc.outputs['Object'], nz2.inputs['Vector'])
    bmp = nt.nodes.new('ShaderNodeBump')
    bmp.inputs['Strength'].default_value = 0.20; bmp.inputs['Distance'].default_value = 0.02
    nt.links.new(nz2.outputs['Fac'], bmp.inputs['Height'])
    nt.links.new(bmp.outputs['Normal'], snow.inputs['Normal'])
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(ms.outputs[0], mix.inputs[0])
    nt.links.new(src, mix.inputs[1])
    nt.links.new(snow.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs['Surface'])
    mat['snow_coat'] = 1


def _add_ceiling_lighten(mat):
    """提亮室内顶棚，避免暗部糊成一片。"""
    if mat is None:
        return
    nt = mat.node_tree
    pb = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if pb is None:
        return
    # 仅对未接贴图的颜色乘一个暖色增益（保留木纹凹凸）
    bc = pb.inputs['Base Color']
    if bc.links:
        # 保留贴图，调高亮度：在贴图与 BSDF 之间插 MixRGB 不可行，直接用 Roughness 变化与节点自发光微补
        _set_in(pb, ['Roughness'], 0.72)
        _set_in(pb, ['Emission Color', 'Emission'], (0.32, 0.18, 0.08, 1.0))
        _set_in(pb, ['Emission Strength'], 0.10)


def M():
    return MATS