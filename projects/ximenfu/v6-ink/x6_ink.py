# -*- coding: utf-8 -*-
"""v6 水墨浮雕：暗墨天色、赭石与青灰山体、哑光宣纸质感、琥珀灯火点。"""
import bpy, math
from x4_core import MATS as M, _principled, _set_in, get_coll


def _primary_bsdf(mat):
    nt = mat.node_tree
    out = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None)
    if out is None or not out.inputs['Surface'].links:
        return None
    node = out.inputs['Surface'].links[0].from_node
    seen = set()
    while node is not None and node.type == 'MIX_SHADER' and node.name not in seen:
        seen.add(node.name)
        nxt = node.inputs[1].links[0].from_node if node.inputs[1].links else None
        if nxt is None:
            nxt = node.inputs[2].links[0].from_node if node.inputs[2].links else None
        node = nxt
    return node if node is not None and node.type == 'BSDF_PRINCIPLED' else None


def _snow_bsdf(mat):
    nt = mat.node_tree
    mix = next((n for n in nt.nodes if n.type == 'MIX_SHADER'), None)
    if mix is None:
        return None
    for idx in (2, 1):
        if len(mix.inputs) > idx and mix.inputs[idx].links:
            n = mix.inputs[idx].links[0].from_node
            if n.type == 'BSDF_PRINCIPLED':
                return n
    return None


def _tune_snow(mat, strength=None, lo=None, hi=None, snow_color=None):
    nt = mat.node_tree
    mix = next((n for n in nt.nodes if n.type == 'MIX_SHADER'), None)
    if mix is None:
        return
    if mix.inputs[0].links:
        fac = mix.inputs[0].links[0].from_node
        if fac.type == 'MATH' and strength is not None:
            fac.inputs[1].default_value = strength
    ramp = next((n for n in nt.nodes if n.type == 'VALTORGB'), None)
    if ramp is not None:
        if lo is not None:
            ramp.color_ramp.elements[0].position = lo
        if hi is not None:
            ramp.color_ramp.elements[1].position = hi
    if snow_color is not None:
        sb = _snow_bsdf(mat)
        if sb is not None:
            sb.inputs['Base Color'].default_value = (snow_color[0], snow_color[1], snow_color[2], 1.0)
            _set_in(sb, ['Roughness'], 0.86)
            _set_in(sb, ['Specular IOR Level', 'Specular'], 0.10)


BONE = (0.60, 0.60, 0.565)


def _grade_pbr(mat, sat=0.3, val=0.9, roughness=0.90, spec=0.10, tint=None):
    if mat is None or not mat.use_nodes:
        return
    bsdf = _primary_bsdf(mat)
    if bsdf is None:
        return
    nt = mat.node_tree
    bc = bsdf.inputs['Base Color']
    if bc.links:
        src = bc.links[0].from_socket
        hs = nt.nodes.new('ShaderNodeHueSaturation')
        hs.inputs['Saturation'].default_value = sat
        hs.inputs['Value'].default_value = val
        nt.links.new(src, hs.inputs['Color'])
        last = hs.outputs['Color']
        if tint is not None:
            mx = nt.nodes.new('ShaderNodeMixRGB'); mx.blend_type = 'MULTIPLY'; mx.inputs['Fac'].default_value = 1.0
            mx.inputs['Color2'].default_value = tuple(tint) + (1.0,)
            nt.links.new(last, mx.inputs['Color1'])
            last = mx.outputs['Color']
        nt.links.new(last, bc)
    else:
        old = bc.default_value
        if tint is not None:
            bc.default_value = (old[0] * tint[0], old[1] * tint[1], old[2] * tint[2], old[3])
    rs = bsdf.inputs.get('Roughness')
    if rs is not None:
        for l in list(rs.links):
            nt.links.remove(l)
        rs.default_value = roughness
    _set_in(bsdf, ['Specular IOR Level', 'Specular'], spec)


def _set_primary_color(mat, color, rough=0.92, spec=0.08):
    if mat is None:
        return
    bsdf = _primary_bsdf(mat)
    if bsdf is None:
        return
    bsdf.inputs['Base Color'].default_value = (color[0], color[1], color[2], 1.0)
    _set_in(bsdf, ['Roughness'], rough)
    _set_in(bsdf, ['Specular IOR Level', 'Specular'], spec)


def _set_emission(mat, color, strength, base=None):
    if mat is None:
        return
    bsdf = _primary_bsdf(mat)
    if bsdf is None:
        return
    if base is not None:
        bsdf.inputs['Base Color'].default_value = (base[0], base[1], base[2], 1.0)
    _set_in(bsdf, ['Emission Color', 'Emission'], (color[0], color[1], color[2], 1.0))
    _set_in(bsdf, ['Emission Strength'], strength)


def ink_materials(M):
    # 屋瓦：墨青灰瓦，薄霜骨白
    for k, settings in (
        ('roof', dict(strength=0.42, lo=0.42, hi=0.58)),
        ('roof_rib', dict(strength=0.44, lo=0.40, hi=0.56)),
        ('ridge', dict(strength=0.78, lo=0.30, hi=0.50)),
        ('neighbor_roof', dict(strength=0.34, lo=0.44, hi=0.62)),
    ):
        m = M.get(k)
        if m is not None:
            _grade_pbr(m, sat=0.28, val=0.72, roughness=0.92, spec=0.10, tint=(0.58, 0.66, 0.70))
            _tune_snow(m, snow_color=BONE, **settings)
    # 粉墙：暖赭灰壁
    for k in ('plaster', 'neighbor_wall'):
        m = M.get(k)
        if m is not None:
            _grade_pbr(m, sat=0.32, val=1.02, roughness=0.95, spec=0.08, tint=(1.0, 0.94, 0.85))
            _tune_snow(m, strength=0.60, lo=0.40, hi=0.58, snow_color=BONE)
    # 木作：墨褐
    for k, v in (('wood_dark', 0.58), ('wood_plank', 0.68), ('wood_floor', 0.68), ('walnut', 0.68),
                 ('bedwood', 0.64), ('black_lacquer', 0.82), ('column', 0.64)):
        m = M.get(k)
        if m is not None:
            _grade_pbr(m, sat=0.34, val=v, roughness=0.88, spec=0.12, tint=(1.0, 0.93, 0.84))
    for k in ('red_door', 'red_lacquer'):
        m = M.get(k)
        if m is not None:
            _grade_pbr(m, sat=0.46, val=0.78, roughness=0.82, spec=0.16, tint=(1.0, 0.92, 0.84))
    # 石面/铺地：暖灰青石
    for k, v in (('pave', 0.86), ('granite', 0.84), ('stone', 0.86), ('stone_garden', 0.90),
                 ('stone_lamp', 0.84), ('carved_stone', 0.86), ('moon_rim', 0.88), ('rock', 0.84), ('rock_dark', 0.82)):
        m = M.get(k)
        if m is not None:
            _grade_pbr(m, sat=0.22, val=v, roughness=0.92, spec=0.08, tint=(1.0, 0.95, 0.88))
    for k in ('pave', 'stone_garden', 'granite'):
        m = M.get(k)
        if m is not None:
            _tune_snow(m, strength=0.66, lo=0.44, hi=0.58, snow_color=BONE)
    if M.get('floor_hall') is not None:
        _grade_pbr(M['floor_hall'], sat=0.3, val=0.74, roughness=0.62, spec=0.18, tint=(1.0, 0.92, 0.82))
    # 土地/远地：青灰谷地与赭土
    m = M.get('soil')
    if m is not None:
        _grade_pbr(m, sat=0.28, val=0.82, roughness=0.96, spec=0.04, tint=(1.0, 0.93, 0.84))
        _tune_snow(m, strength=0.72, lo=0.36, hi=0.54, snow_color=BONE)
    m = M.get('far_ground')
    if m is not None:
        _set_primary_color(m, (0.105, 0.125, 0.13), rough=0.97, spec=0.04)
        _tune_snow(m, strength=0.58, lo=0.40, hi=0.58, snow_color=(0.54, 0.55, 0.53))
    # 远山：赭石山脊 + 青灰雾
    m = M.get('hill')
    if m is not None:
        _set_primary_color(m, (0.235, 0.195, 0.145), rough=0.97, spec=0.03)
        _tune_snow(m, strength=0.30, lo=0.42, hi=0.64, snow_color=(0.58, 0.56, 0.50))
    # 植被：墨绿、花青、胭脂
    leaf_cols = {
        'leaf_dark': (0.045, 0.065, 0.058),
        'leaf_mid': (0.078, 0.100, 0.084),
        'leaf_light': (0.125, 0.142, 0.108),
        'leaf_willow': (0.155, 0.165, 0.100),
        'leaf_bamboo': (0.072, 0.118, 0.086),
        'bamboo': (0.095, 0.128, 0.080),
        'bamboo_node': (0.14, 0.165, 0.105),
        'blossom': (0.38, 0.115, 0.105),
        'blossom_white': (0.64, 0.59, 0.53),
        'boxwood': (0.075, 0.098, 0.086),
    }
    for k, col in leaf_cols.items():
        m = M.get(k)
        if m is not None:
            _set_primary_color(m, col, rough=0.94, spec=0.05)
    for k in ('leaf_dark', 'leaf_mid', 'leaf_light', 'leaf_willow', 'leaf_bamboo', 'blossom', 'blossom_white'):
        m = M.get(k)
        if m is not None:
            _tune_snow(m, strength=0.38, lo=0.55, hi=0.72, snow_color=BONE)
    for k in ('boxwood', 'bark', 'bark_willow', 'bark_pine'):
        m = M.get(k)
        if m is not None and k == 'boxwood':
            _tune_snow(m, strength=0.50, lo=0.48, hi=0.64, snow_color=BONE)
    for k in ('bark', 'bark_willow', 'bark_pine'):
        m = M.get(k)
        if m is not None:
            _grade_pbr(m, sat=0.22, val=0.62, roughness=0.94, spec=0.06, tint=(1.0, 0.93, 0.84))
    # 雪：骨白，不刺眼
    _set_primary_color(M.get('snow'), (0.62, 0.61, 0.57), rough=0.88, spec=0.08)
    m = M.get('snow_fall')
    if m is not None:
        _set_emission(m, (0.62, 0.64, 0.63), 0.28, base=(0.55, 0.58, 0.58))
    # 窗纸与灯笼：琥珀暖金
    for k, strength in (('paper', 1.25), ('paper_dim', 0.68)):
        m = M.get(k)
        if m is not None:
            _set_emission(m, (1.0, 0.62, 0.28), strength, base=(0.72, 0.58, 0.40))
    _set_emission(M.get('lantern_red'), (1.0, 0.30, 0.08), 2.6, base=(0.50, 0.08, 0.03))
    _set_emission(M.get('lantern_warm'), (1.0, 0.55, 0.22), 2.0, base=(0.55, 0.34, 0.16))
    _set_emission(M.get('lantern_paper'), (1.0, 0.68, 0.38), 1.4, base=(0.62, 0.44, 0.24))
    # 织物与纸本：降饱和
    for k, sat, val in (('silk_red', 0.48, 0.74), ('fabric_red', 0.48, 0.78), ('silk_green', 0.35, 0.78),
                        ('silk_cream', 0.35, 0.88), ('silk_blue', 0.35, 0.78), ('rug', 0.40, 0.66),
                        ('scroll', 0.45, 0.92), ('screen', 0.40, 0.92), ('plaque_board', 0.45, 0.68)):
        m = M.get(k)
        if m is not None:
            _grade_pbr(m, sat=sat, val=val, roughness=0.88, spec=0.10)
    m = M.get('water')
    if m is not None:
        bsdf = _primary_bsdf(m)
        if bsdf is not None:
            _set_in(bsdf, ['Base Color'], (0.125, 0.165, 0.175, 1.0))
            _set_in(bsdf, ['Roughness'], 0.16)
            _set_in(bsdf, ['Specular IOR Level', 'Specular'], 0.55)
    print('INK_MATERIALS_OK')


def setup_ink_world(scene):
    world = bpy.data.worlds.new('XimenInkReliefWorld')
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputWorld'); out.location = (760, 0)
    bg = nt.nodes.new('ShaderNodeBackground'); bg.location = (540, 0)
    tc = nt.nodes.new('ShaderNodeTexCoord'); tc.location = (-1040, 0)
    nrm = nt.nodes.new('ShaderNodeVectorMath'); nrm.operation = 'NORMALIZE'; nrm.location = (-860, 0)
    nt.links.new(tc.outputs['Generated'], nrm.inputs[0])
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); sep.location = (-680, 160)
    nt.links.new(nrm.outputs['Vector'], sep.inputs[0])
    hmap = nt.nodes.new('ShaderNodeMapRange'); hmap.location = (-500, 160); hmap.clamp = True
    hmap.inputs['From Min'].default_value = -0.10; hmap.inputs['From Max'].default_value = 1.0
    nt.links.new(sep.outputs['Z'], hmap.inputs['Value'])
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.location = (-300, 180)
    cr = ramp.color_ramp
    cr.elements[0].position = 0.0; cr.elements[0].color = (0.085, 0.078, 0.064, 1.0)
    cr.elements[1].position = 1.0; cr.elements[1].color = (0.006, 0.007, 0.008, 1.0)
    e = cr.elements.new(0.10); e.color = (0.044, 0.043, 0.039, 1.0)
    e = cr.elements.new(0.28); e.color = (0.016, 0.017, 0.019, 1.0)
    nt.links.new(hmap.outputs['Result'], ramp.inputs['Fac'])
    # 低空墨云横带
    mp = nt.nodes.new('ShaderNodeMapping'); mp.location = (-820, 440)
    mp.inputs['Scale'].default_value = (1.2, 1.2, 8.5)
    nt.links.new(nrm.outputs['Vector'], mp.inputs['Vector'])
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.location = (-620, 440)
    nz.inputs['Scale'].default_value = 1.8; nz.inputs['Detail'].default_value = 6.0; nz.inputs['Roughness'].default_value = 0.62
    nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
    cramp = nt.nodes.new('ShaderNodeValToRGB'); cramp.location = (-420, 440)
    cramp.color_ramp.elements[0].position = 0.46; cramp.color_ramp.elements[0].color = (0, 0, 0, 1)
    cramp.color_ramp.elements[1].position = 0.68; cramp.color_ramp.elements[1].color = (1, 1, 1, 1)
    nt.links.new(nz.outputs['Fac'], cramp.inputs['Fac'])
    zl = nt.nodes.new('ShaderNodeMapRange'); zl.location = (-420, 640); zl.clamp = True
    zl.inputs['From Min'].default_value = 0.0; zl.inputs['From Max'].default_value = 0.07
    nt.links.new(sep.outputs['Z'], zl.inputs['Value'])
    zh = nt.nodes.new('ShaderNodeMapRange'); zh.location = (-420, 820); zh.clamp = True
    zh.inputs['From Min'].default_value = 0.26; zh.inputs['From Max'].default_value = 0.52; zh.inputs['To Min'].default_value = 1.0; zh.inputs['To Max'].default_value = 0.0
    nt.links.new(sep.outputs['Z'], zh.inputs['Value'])
    cm1 = nt.nodes.new('ShaderNodeMath'); cm1.operation = 'MULTIPLY'; cm1.location = (-220, 520)
    nt.links.new(cramp.outputs['Color'], cm1.inputs[0]); nt.links.new(zl.outputs['Result'], cm1.inputs[1])
    cm2 = nt.nodes.new('ShaderNodeMath'); cm2.operation = 'MULTIPLY'; cm2.location = (-40, 600)
    nt.links.new(cm1.outputs[0], cm2.inputs[0]); nt.links.new(zh.outputs['Result'], cm2.inputs[1])
    cmf = nt.nodes.new('ShaderNodeMath'); cmf.operation = 'MULTIPLY'; cmf.inputs[1].default_value = 0.42; cmf.location = (130, 620)
    nt.links.new(cm2.outputs[0], cmf.inputs[0])
    cc = nt.nodes.new('ShaderNodeMixRGB'); cc.blend_type = 'MIX'; cc.location = (300, 520)
    cc.inputs['Color1'].default_value = (0.16, 0.175, 0.175, 1.0)
    nt.links.new(cmf.outputs[0], cc.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], cc.inputs['Color2'])
    # 远山后的淡暖天光晕，像参考图里被雾气糊住的层次
    mdir = nt.nodes.new('ShaderNodeCombineXYZ'); mdir.location = (-860, -520)
    mdir.inputs['X'].default_value = 0.30; mdir.inputs['Y'].default_value = 0.88; mdir.inputs['Z'].default_value = 0.30
    mdn = nt.nodes.new('ShaderNodeVectorMath'); mdn.operation = 'NORMALIZE'; mdn.location = (-680, -520)
    nt.links.new(mdir.outputs['Vector'], mdn.inputs[0])
    mdot = nt.nodes.new('ShaderNodeVectorMath'); mdot.operation = 'DOT_PRODUCT'; mdot.location = (-500, -520)
    nt.links.new(nrm.outputs['Vector'], mdot.inputs[0]); nt.links.new(mdn.outputs['Vector'], mdot.inputs[1])
    mmax = nt.nodes.new('ShaderNodeMath'); mmax.operation = 'MAXIMUM'; mmax.inputs[1].default_value = 0.0; mmax.location = (-330, -520)
    nt.links.new(mdot.outputs['Value'], mmax.inputs[0])
    mp1 = nt.nodes.new('ShaderNodeMath'); mp1.operation = 'POWER'; mp1.inputs[1].default_value = 12.0; mp1.location = (-160, -520)
    nt.links.new(mmax.outputs[0], mp1.inputs[0])
    hl = nt.nodes.new('ShaderNodeMixRGB'); hl.blend_type = 'ADD'; hl.inputs['Fac'].default_value = 1.0; hl.location = (120, -520)
    hl.inputs['Color1'].default_value = (0.11, 0.085, 0.060, 1.0)
    nt.links.new(mp1.outputs[0], hl.inputs['Fac'])
    # 用淡淡加法：把光晕乘进颜色再叠加
    add = nt.nodes.new('ShaderNodeMixRGB'); add.blend_type = 'ADD'; add.inputs['Fac'].default_value = 1.0; add.location = (380, -180)
    mulh = nt.nodes.new('ShaderNodeMixRGB'); mulh.blend_type = 'MULTIPLY'; mulh.inputs['Fac'].default_value = 1.0; mulh.location = (110, -300)
    mulh.inputs['Color2'].default_value = (0.16, 0.125, 0.090, 1.0)
    nt.links.new(mp1.outputs[0], mulh.inputs['Color1'])
    nt.links.new(cc.outputs['Color'], add.inputs['Color1']); nt.links.new(mulh.outputs['Color'], add.inputs['Color2'])
    nt.links.new(add.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = 0.72
    nt.links.new(bg.outputs[0], out.inputs[0])
    print('WORLD_INK_OK')


def setup_ink_lights(scene):
    coll = get_coll('Lights')
    sd = bpy.data.lights.new('InkSun', 'SUN')
    sd.energy = 2.05; sd.color = (1.0, 0.82, 0.60); sd.angle = math.radians(9.0)
    so = bpy.data.objects.new('InkSun', sd); coll.objects.link(so)
    so.rotation_euler = (math.radians(52), 0, math.radians(-38))
    fd = bpy.data.lights.new('InkFill', 'SUN')
    fd.energy = 0.55; fd.color = (0.46, 0.58, 0.68); fd.angle = math.radians(18.0)
    fo = bpy.data.objects.new('InkFill', fd); coll.objects.link(fo)
    fo.rotation_euler = (math.radians(70), 0, math.radians(118))
    rd = bpy.data.lights.new('InkRim', 'SUN')
    rd.energy = 0.72; rd.color = (0.55, 0.66, 0.74); rd.angle = math.radians(14.0)
    ro = bpy.data.objects.new('InkRim', rd); coll.objects.link(ro)
    ro.rotation_euler = (math.radians(64), 0, math.radians(168))
    print('INK_LIGHTS_OK')


def setup_ink_render_tweaks(scene):
    try:
        scene.view_settings.look = 'AgX - Medium High Contrast'
    except Exception:
        pass
    scene.view_settings.exposure = 0.34
    scene.view_settings.gamma = 1.0
    scene.cycles.max_bounces = 5
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 2
    print('INK_RENDER_OK')


def setup_ink_compositor(scene):
    """墨雾 + 轻微琥珀辉光。"""
    try:
        bpy.context.view_layer.use_pass_z = True
    except Exception:
        pass
    try:
        ct = bpy.data.node_groups.new('XimenInkComp', 'CompositorNodeTree')
        ct.interface.new_socket(name='Image', in_out='OUTPUT', socket_type='NodeSocketColor')
        scene.compositing_node_group = ct
        rl = ct.nodes.new('CompositorNodeRLayers'); rl.location = (-760, 0)
        depth_key = 'Depth' if 'Depth' in rl.outputs else ('Z' if 'Z' in rl.outputs else None)
        if depth_key is None:
            raise RuntimeError('no depth')
        mr = ct.nodes.new('ShaderNodeMapRange'); mr.location = (-500, -160); mr.clamp = True
        mr.inputs['From Min'].default_value = 14.0
        mr.inputs['From Max'].default_value = 140.0
        mr.inputs['To Min'].default_value = 0.0
        mr.inputs['To Max'].default_value = 0.88
        ct.links.new(rl.outputs[depth_key], mr.inputs['Value'])
        near = ct.nodes.new('ShaderNodeMath'); near.operation = 'LESS_THAN'; near.location = (-500, -360)
        near.inputs[1].default_value = 520.0
        ct.links.new(rl.outputs[depth_key], near.inputs[0])
        fac = ct.nodes.new('ShaderNodeMath'); fac.operation = 'MULTIPLY'; fac.location = (-280, -200)
        ct.links.new(mr.outputs[0], fac.inputs[0]); ct.links.new(near.outputs[0], fac.inputs[1])
        fog = ct.nodes.new('ShaderNodeMix'); fog.data_type = 'RGBA'; fog.blend_type = 'MIX'; fog.location = (-40, 0)
        ct.links.new(fac.outputs[0], fog.inputs[0])
        ct.links.new(rl.outputs['Image'], fog.inputs[6])
        fog.inputs[7].default_value = (0.036, 0.040, 0.042, 1.0)
        gl = ct.nodes.new('CompositorNodeGlare'); gl.location = (200, 0)
        for tname in ('Bloom', 'Fog Glow'):
            try:
                gl.inputs['Type'].default_value = tname
                break
            except Exception:
                pass
        gl.inputs['Threshold'].default_value = 1.00
        gl.inputs['Strength'].default_value = 0.30
        gl.inputs['Size'].default_value = 0.62
        gl.inputs['Saturation'].default_value = 1.0
        gout = ct.nodes.new('NodeGroupOutput'); gout.location = (460, 0)
        ct.links.new(fog.outputs[2], gl.inputs['Image'])
        ct.links.new(gl.outputs['Image'], gout.inputs[0])
        print('COMPOSITOR_INK_OK')
    except Exception as exc:
        print('COMPOSITOR_INK_SKIP', exc)


def setup_freestyle(scene):
    """参考图为哑光浮雕质感，不描线。"""
    scene.render.use_freestyle = False
    print('FREESTYLE_OFF')


def tune_lights_ink():
    keep_prefix = ('Hall', 'Shang', 'WaterLan')
    sun_names = ('InkSun', 'InkFill', 'InkRim')
    for ob in bpy.data.objects:
        if ob.type != 'LIGHT' or ob.name in sun_names:
            continue
        nm = ob.name
        if nm.startswith(keep_prefix):
            if nm.startswith('Hall') or nm.startswith('Shang'):
                ob.data.energy *= 0.95
            continue
        if nm.startswith('Corr'):
            ob.data.energy *= 0.55
        else:
            ob.data.energy *= 0.38
    print('INK_TUNE_LIGHTS_OK')


def setup_ink_cameras(cams):
    for ob in bpy.data.objects:
        if 'snowfall' in ob.name.lower():
            ob.hide_render = True
    print('SNOWFALL_HIDDEN')

