# -*- coding: utf-8 -*-
"""大观园舞台：暮色青岚天空、柔光布光、深度雾与辉光合成、机位、渲染参数。"""
import bpy, math, os
from mathutils import Vector
from dg_core import get_coll, HERE


def _sun(name, direction, energy, color, angle, coll):
    ld = bpy.data.lights.new(name, 'SUN')
    ld.energy = energy; ld.color = color; ld.angle = angle
    ob = bpy.data.objects.new(name, ld); coll.objects.link(ob)
    d = Vector(direction).normalized()
    ob.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    return ob


def setup_world(scene, strength=1.0):
    world = bpy.data.worlds.new('DaguanyuanDuskWorld')
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputWorld')
    bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs['Strength'].default_value = strength
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nrm = nt.nodes.new('ShaderNodeVectorMath'); nrm.operation = 'NORMALIZE'
    nt.links.new(tc.outputs['Generated'], nrm.inputs[0])
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(nrm.outputs['Vector'], sep.inputs[0])
    hmap = nt.nodes.new('ShaderNodeMapRange'); hmap.clamp = True
    hmap.inputs['From Min'].default_value = -0.06; hmap.inputs['From Max'].default_value = 1.0
    nt.links.new(sep.outputs['Z'], hmap.inputs['Value'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    cr = ramp.color_ramp
    cr.elements[0].position = 0.0; cr.elements[0].color = (0.105, 0.140, 0.132, 1.0)     # 地平线青灰
    cr.elements[1].position = 1.0; cr.elements[1].color = (0.0035, 0.0065, 0.0085, 1.0)     # 天顶墨青
    e = cr.elements.new(0.06); e.color = (0.092, 0.122, 0.114, 1.0)
    e = cr.elements.new(0.16); e.color = (0.048, 0.070, 0.072, 1.0)
    e = cr.elements.new(0.38); e.color = (0.014, 0.023, 0.027, 1.0)
    nt.links.new(hmap.outputs['Result'], ramp.inputs['Fac'])
    # 西侧落日余晖（低暖光晕）
    sundir = nt.nodes.new('ShaderNodeCombineXYZ')
    sundir.inputs['X'].default_value = -0.66; sundir.inputs['Y'].default_value = -0.50; sundir.inputs['Z'].default_value = 0.10
    sdn = nt.nodes.new('ShaderNodeVectorMath'); sdn.operation = 'NORMALIZE'
    nt.links.new(sundir.outputs['Vector'], sdn.inputs[0])
    dot = nt.nodes.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'
    nt.links.new(nrm.outputs['Vector'], dot.inputs[0]); nt.links.new(sdn.outputs['Vector'], dot.inputs[1])
    mx0 = nt.nodes.new('ShaderNodeMath'); mx0.operation = 'MAXIMUM'; mx0.inputs[1].default_value = 0.0
    nt.links.new(dot.outputs['Value'], mx0.inputs[0])
    pw1 = nt.nodes.new('ShaderNodeMath'); pw1.operation = 'POWER'; pw1.inputs[1].default_value = 4.0
    nt.links.new(mx0.outputs[0], pw1.inputs[0])
    pw2 = nt.nodes.new('ShaderNodeMath'); pw2.operation = 'POWER'; pw2.inputs[1].default_value = 22.0
    nt.links.new(mx0.outputs[0], pw2.inputs[0])
    g1 = nt.nodes.new('ShaderNodeMixRGB'); g1.blend_type = 'MULTIPLY'; g1.inputs['Fac'].default_value = 1.0
    g1.inputs['Color2'].default_value = (0.30, 0.165, 0.075, 1.0)
    nt.links.new(pw1.outputs[0], g1.inputs['Color1'])
    g2 = nt.nodes.new('ShaderNodeMixRGB'); g2.blend_type = 'MULTIPLY'; g2.inputs['Fac'].default_value = 1.0
    g2.inputs['Color2'].default_value = (0.50, 0.28, 0.13, 1.0)
    nt.links.new(pw2.outputs[0], g2.inputs['Color1'])
    add1 = nt.nodes.new('ShaderNodeMixRGB'); add1.blend_type = 'ADD'; add1.inputs['Fac'].default_value = 1.0
    nt.links.new(ramp.outputs['Color'], add1.inputs['Color1']); nt.links.new(g1.outputs['Color'], add1.inputs['Color2'])
    add2 = nt.nodes.new('ShaderNodeMixRGB'); add2.blend_type = 'ADD'; add2.inputs['Fac'].default_value = 1.0
    nt.links.new(add1.outputs['Color'], add2.inputs['Color1']); nt.links.new(g2.outputs['Color'], add2.inputs['Color2'])
    # 横向薄云带
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.8, 1.1, 5.5)
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector'])
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.3; nz.inputs['Detail'].default_value = 5.0
    nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
    cl = nt.nodes.new('ShaderNodeValToRGB'); cl.color_ramp.elements[0].position = 0.48; cl.color_ramp.elements[1].position = 0.76
    cl.color_ramp.elements[0].color = (0, 0, 0, 1); cl.color_ramp.elements[1].color = (1, 1, 1, 1)
    nt.links.new(nz.outputs['Fac'], cl.inputs['Fac'])
    clim = nt.nodes.new('ShaderNodeMath'); clim.operation = 'MULTIPLY'; clim.inputs[1].default_value = 0.12
    nt.links.new(cl.outputs['Color'], clim.inputs[0])
    ccol = nt.nodes.new('ShaderNodeMixRGB'); ccol.blend_type = 'MULTIPLY'; ccol.inputs['Fac'].default_value = 1.0
    ccol.inputs['Color2'].default_value = (0.22, 0.28, 0.26, 1.0)
    nt.links.new(clim.outputs[0], ccol.inputs['Color1'])
    add3 = nt.nodes.new('ShaderNodeMixRGB'); add3.blend_type = 'ADD'; add3.inputs['Fac'].default_value = 1.0
    nt.links.new(add2.outputs['Color'], add3.inputs['Color1']); nt.links.new(ccol.outputs['Color'], add3.inputs['Color2'])
    nt.links.new(add3.outputs['Color'], bg.inputs['Color'])
    nt.links.new(bg.outputs['Background'], out.inputs['Surface'])


def setup_lights(coll):
    _sun('Sun_Key_Dusk', (-0.66, -0.46, 0.46), 2.90, (1.0, 0.78, 0.58), math.radians(8.0), coll)
    _sun('Sun_Cool_Rim', (0.55, 0.64, 0.55), 0.85, (0.48, 0.68, 0.82), math.radians(18.0), coll)
    _sun('Sun_Soft_South', (-0.10, -0.92, 0.42), 0.38, (0.72, 0.80, 0.80), math.radians(26.0), coll)


def setup_compositor(scene, fog_near=16.0, fog_far=218.0, fog_max=0.80, fog_color=(0.044, 0.062, 0.060)):
    try:
        bpy.context.view_layer.use_pass_z = True
    except Exception as exc:
        print('Z_PASS_SKIP', exc)
    try:
        ct = bpy.data.node_groups.new('DaguanyuanComp', 'CompositorNodeTree')
        ct.interface.new_socket(name='Image', in_out='OUTPUT', socket_type='NodeSocketColor')
        scene.compositing_node_group = ct
        rl = ct.nodes.new('CompositorNodeRLayers'); rl.location = (-700, 0)
        depth_key = 'Depth' if 'Depth' in rl.outputs else ('Z' if 'Z' in rl.outputs else None)
        if depth_key is None:
            raise RuntimeError('no depth output')
        mr = ct.nodes.new('ShaderNodeMapRange'); mr.clamp = True
        mr.inputs['From Min'].default_value = fog_near; mr.inputs['From Max'].default_value = fog_far
        mr.inputs['To Min'].default_value = 0.0; mr.inputs['To Max'].default_value = fog_max
        ct.links.new(rl.outputs[depth_key], mr.inputs['Value'])
        near = ct.nodes.new('ShaderNodeMath'); near.operation = 'LESS_THAN'; near.inputs[1].default_value = 560.0
        ct.links.new(rl.outputs[depth_key], near.inputs[0])
        fac = ct.nodes.new('ShaderNodeMath'); fac.operation = 'MULTIPLY'
        ct.links.new(mr.outputs[0], fac.inputs[0]); ct.links.new(near.outputs[0], fac.inputs[1])
        fog = ct.nodes.new('ShaderNodeMix'); fog.data_type = 'RGBA'; fog.blend_type = 'MIX'
        ct.links.new(fac.outputs[0], fog.inputs[0])
        ct.links.new(rl.outputs['Image'], fog.inputs[6])
        fog.inputs[7].default_value = (fog_color[0], fog_color[1], fog_color[2], 1.0)
        gl = ct.nodes.new('CompositorNodeGlare')
        for tname in ('Bloom', 'Fog Glow'):
            try:
                gl.inputs['Type'].default_value = tname
                break
            except Exception as exc:
                print('GLARE_TYPE_FALLBACK', tname, exc)
        try:
            gl.inputs['Quality'].default_value = 'Medium'
        except Exception:
            pass
        gl.inputs['Threshold'].default_value = 1.08
        gl.inputs['Strength'].default_value = 0.24
        gl.inputs['Size'].default_value = 0.46
        gl.inputs['Saturation'].default_value = 0.95
        gout = ct.nodes.new('NodeGroupOutput')
        ct.links.new(fog.outputs[2], gl.inputs['Image'])
        ct.links.new(gl.outputs['Image'], gout.inputs[0])
        print('COMPOSITOR_OK')
    except Exception as exc:
        print('COMPOSITOR_SKIP', exc)


def setup_render(scene, res=(1280, 720), samples=24):
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    try:
        scene.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.06
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 2
    scene.cycles.transmission_bounces = 2
    scene.cycles.transparent_max_bounces = 4
    scene.cycles.volume_bounces = 0
    scene.cycles.sample_clamp_indirect = 4.0
    scene.cycles.caustics_reflective = False
    scene.cycles.caustics_refractive = False
    scene.render.threads_mode = 'FIXED'
    scene.render.threads = 1
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = False
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    scene.render.image_settings.compression = 30
    try:
        scene.view_settings.view_transform = 'AgX'
    except Exception as exc:
        print('VIEW_FAIL', exc)
    for look in ('AgX - Medium High Contrast', 'AgX - Punchy', 'Medium High Contrast'):
        try:
            scene.view_settings.look = look
            print('LOOK_SET', look)
            break
        except Exception:
            continue
    scene.view_settings.exposure = 0.30
    scene.view_settings.gamma = 1.0


def add_cam(name, loc, target, lens, coll, dof=None):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens; cd.sensor_width = 36; cd.clip_start = 0.05; cd.clip_end = 800
    ob = bpy.data.objects.new(name, cd); coll.objects.link(ob)
    ob.location = loc
    d = Vector(target) - Vector(loc)
    ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    if dof:
        cd.dof.use_dof = True
        cd.dof.focus_distance = dof.get('dist', d.length)
        cd.dof.aperture_fstop = dof.get('fstop', 4.0)
    return ob


def build_cameras(E, coll):
    """E: dict of key world anchors. 返回 {name: obj}。"""
    cams = {}
    G = E['ground']
    cams['Cam_Aerial'] = add_cam('Cam_Aerial', (-31.0, -60.0, 25.0), (2.0, 15.0, 3.6), 26, coll, dof=None)
    cams['Cam_Gate'] = add_cam('Cam_Gate', (-5.6, -74.2, G(-5.6, -74.2) + 2.2), (0.4, -59.0, 4.6), 27, coll, dof={'dist': 19, 'fstop': 8})
    cams['Cam_Qinfang'] = add_cam('Cam_Qinfang', (-9.8, -14.4, G(-9.8, -14.4) + 2.4), (1.4, -3.2, 3.7), 24, coll, dof={'dist': 13, 'fstop': 6.3})
    cams['Cam_Xiaoxiang'] = add_cam('Cam_Xiaoxiang', (-31.0, 3.5, G(-31.0, 3.5) + 1.68), (-44.6, 6.8, 2.72), 28, coll, dof={'dist': 10, 'fstop': 5.6})
    cams['Cam_Yihong'] = add_cam('Cam_Yihong', (35.6, -25.9, G(35.6, -25.9) + 1.75), (44.8, -10.6, 3.9), 23, coll, dof={'dist': 14, 'fstop': 6.3})
    cams['Cam_Hengwu'] = add_cam('Cam_Hengwu', (37.5, 17.5, G(37.5, 17.5) + 10.2), (48.5, 43.5, 3.4), 24, coll, dof=None)
    cams['Cam_Daoxiang'] = add_cam('Cam_Daoxiang', (-52.0, 52.5, G(-52.0, 52.5) + 1.7), (-62.0, 64.5, 3.3), 26, coll, dof={'dist': 15, 'fstop': 7})
    cams['Cam_Ouxiang'] = add_cam('Cam_Ouxiang', (-21.5, 31.0, G(-21.5, 31.0) + 2.0), (-31.0, 42.5, 3.2), 23, coll, dof={'dist': 14, 'fstop': 7})
    cams['Cam_Tower'] = add_cam('Cam_Tower', (2.0, 38.5, G(2.0, 38.5) + 1.9), (0.4, 63.8, 8.4), 21.5, coll, dof={'dist': 25, 'fstop': 8})
    cams['Cam_Interior'] = add_cam('Cam_Interior', E['interior_cam'], E['interior_tgt'], 21.0, coll, dof={'dist': 3.4, 'fstop': 4.0})
    cams['Cam_Lake'] = add_cam('Cam_Lake', (25.2, 10.0, G(25.2, 10.0) + 1.42), (-15.0, 21.5, 2.8), 44, coll, dof={'dist': 30, 'fstop': 8})
    cams['Cam_LakeLow'] = add_cam('Cam_LakeLow', (24.6, 10.6, G(24.6, 10.6) + 1.15), (-10.0, 18.0, 2.2), 52, coll, dof={'dist': 26, 'fstop': 8})
    pano = add_cam('Cam_Pano', (0.0, 0.6, G(0.0, 0.6) + 2.7), (0.0, 22.0, G(0.0, 0.6) + 2.7), 18, coll)
    pano.data.type = 'PANO'
    try:
        pano.data.panorama_type = 'EQUIRECTANGULAR'
    except Exception as exc:
        print('PANO_TYPE_FAIL', exc)
    cams['Cam_Pano'] = pano
    return cams
