# -*- coding: utf-8 -*-
"""World, lights, compositor, cameras, render settings."""
import bpy, math, os
from mathutils import Vector
from x4_core import MATS as M, get_coll, HERE


def setup_world(scene, hdri_path=None, strength=1.02, rot_z=0.0):
    """Procedural blue-hour sky: warm apricot horizon fading through violet to deep indigo,
    with a directional afterglow toward the setting sun and soft lit cloud bands."""
    world = bpy.data.worlds.new('XimenBlueHourWorld')
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputWorld'); out.location = (760, 0)
    bg = nt.nodes.new('ShaderNodeBackground'); bg.location = (540, 0)
    tc = nt.nodes.new('ShaderNodeTexCoord'); tc.location = (-1100, 0)
    nrm = nt.nodes.new('ShaderNodeVectorMath'); nrm.operation = 'NORMALIZE'; nrm.location = (-920, 0)
    nt.links.new(tc.outputs['Generated'], nrm.inputs[0])
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); sep.location = (-740, 160)
    nt.links.new(nrm.outputs['Vector'], sep.inputs[0])
    # z (-0.1..1) -> 0..1 height factor
    hmap = nt.nodes.new('ShaderNodeMapRange'); hmap.location = (-560, 160); hmap.clamp = True
    hmap.inputs['From Min'].default_value = -0.08; hmap.inputs['From Max'].default_value = 1.0
    nt.links.new(sep.outputs['Z'], hmap.inputs['Value'])
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.location = (-360, 180)
    cr = ramp.color_ramp
    cr.elements[0].position = 0.0; cr.elements[0].color = (0.95, 0.30, 0.10, 1.0)
    cr.elements[1].position = 1.0; cr.elements[1].color = (0.003, 0.007, 0.035, 1.0)
    e = cr.elements.new(0.030); e.color = (0.62, 0.18, 0.15, 1.0)
    e = cr.elements.new(0.090); e.color = (0.24, 0.10, 0.22, 1.0)
    e = cr.elements.new(0.170); e.color = (0.065, 0.075, 0.20, 1.0)
    e = cr.elements.new(0.32); e.color = (0.018, 0.032, 0.115, 1.0)
    nt.links.new(hmap.outputs['Result'], ramp.inputs['Fac'])
    # directional afterglow toward sun azimuth (north-west, ahead-left of gate/garden views)
    sundir = nt.nodes.new('ShaderNodeCombineXYZ'); sundir.location = (-920, -220)
    sundir.inputs['X'].default_value = -0.58; sundir.inputs['Y'].default_value = 0.80; sundir.inputs['Z'].default_value = 0.055
    sdn = nt.nodes.new('ShaderNodeVectorMath'); sdn.operation = 'NORMALIZE'; sdn.location = (-740, -220)
    nt.links.new(sundir.outputs['Vector'], sdn.inputs[0])
    dot = nt.nodes.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; dot.location = (-560, -220)
    nt.links.new(nrm.outputs['Vector'], dot.inputs[0]); nt.links.new(sdn.outputs['Vector'], dot.inputs[1])
    mx0 = nt.nodes.new('ShaderNodeMath'); mx0.operation = 'MAXIMUM'; mx0.inputs[1].default_value = 0.0; mx0.location = (-380, -220)
    nt.links.new(dot.outputs['Value'], mx0.inputs[0])
    pw1 = nt.nodes.new('ShaderNodeMath'); pw1.operation = 'POWER'; pw1.inputs[1].default_value = 5.0; pw1.location = (-200, -180)
    nt.links.new(mx0.outputs[0], pw1.inputs[0])
    pw2 = nt.nodes.new('ShaderNodeMath'); pw2.operation = 'POWER'; pw2.inputs[1].default_value = 42.0; pw2.location = (-200, -340)
    nt.links.new(mx0.outputs[0], pw2.inputs[0])
    glow1 = nt.nodes.new('ShaderNodeMixRGB'); glow1.blend_type = 'MULTIPLY'; glow1.inputs['Fac'].default_value = 1.0; glow1.location = (0, -180)
    glow1.inputs['Color2'].default_value = (1.0, 0.40, 0.14, 1.0)
    nt.links.new(pw1.outputs[0], glow1.inputs['Color1'])
    glow2 = nt.nodes.new('ShaderNodeMixRGB'); glow2.blend_type = 'MULTIPLY'; glow2.inputs['Fac'].default_value = 1.0; glow2.location = (0, -340)
    glow2.inputs['Color2'].default_value = (1.0, 0.62, 0.30, 1.0)
    nt.links.new(pw2.outputs[0], glow2.inputs['Color1'])
    add1 = nt.nodes.new('ShaderNodeMixRGB'); add1.blend_type = 'ADD'; add1.inputs['Fac'].default_value = 1.0; add1.location = (140, 80)
    nt.links.new(ramp.outputs['Color'], add1.inputs['Color1']); nt.links.new(glow1.outputs['Color'], add1.inputs['Color2'])
    add2 = nt.nodes.new('ShaderNodeMixRGB'); add2.blend_type = 'ADD'; add2.inputs['Fac'].default_value = 1.0; add2.location = (140, -100)
    nt.links.new(add1.outputs['Color'], add2.inputs['Color1']); nt.links.new(glow2.outputs['Color'], add2.inputs['Color2'])
    # stretched noise cloud bands
    mp = nt.nodes.new('ShaderNodeMapping'); mp.location = (-900, 440)
    mp.inputs['Scale'].default_value = (1.7, 1.7, 5.2)
    nt.links.new(nrm.outputs['Vector'], mp.inputs['Vector'])
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.location = (-700, 440)
    nz.inputs['Scale'].default_value = 1.55; nz.inputs['Detail'].default_value = 6.0; nz.inputs['Roughness'].default_value = 0.58
    nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
    cramp = nt.nodes.new('ShaderNodeValToRGB'); cramp.location = (-500, 440)
    cramp.color_ramp.elements[0].position = 0.43; cramp.color_ramp.elements[0].color = (0, 0, 0, 1)
    cramp.color_ramp.elements[1].position = 0.61; cramp.color_ramp.elements[1].color = (1, 1, 1, 1)
    nt.links.new(nz.outputs['Fac'], cramp.inputs['Fac'])
    # altitude window: fades near horizon and high zenith
    zl = nt.nodes.new('ShaderNodeMapRange'); zl.location = (-500, 620); zl.clamp = True
    zl.inputs['From Min'].default_value = 0.025; zl.inputs['From Max'].default_value = 0.085
    nt.links.new(sep.outputs['Z'], zl.inputs['Value'])
    zh = nt.nodes.new('ShaderNodeMapRange'); zh.location = (-500, 800); zh.clamp = True
    zh.inputs['From Min'].default_value = 0.25; zh.inputs['From Max'].default_value = 0.44; zh.inputs['To Min'].default_value = 1.0; zh.inputs['To Max'].default_value = 0.0
    nt.links.new(sep.outputs['Z'], zh.inputs['Value'])
    cm1 = nt.nodes.new('ShaderNodeMath'); cm1.operation = 'MULTIPLY'; cm1.location = (-300, 520)
    nt.links.new(cramp.outputs['Color'], cm1.inputs[0]); nt.links.new(zl.outputs['Result'], cm1.inputs[1])
    cm2 = nt.nodes.new('ShaderNodeMath'); cm2.operation = 'MULTIPLY'; cm2.location = (-120, 600)
    nt.links.new(cm1.outputs[0], cm2.inputs[0]); nt.links.new(zh.outputs['Result'], cm2.inputs[1])
    cmf = nt.nodes.new('ShaderNodeMath'); cmf.operation = 'MULTIPLY'; cmf.inputs[1].default_value = 0.82; cmf.location = (60, 620)
    nt.links.new(cm2.outputs[0], cmf.inputs[0])
    # cloud colour: violet-blue away from sun, warm rose near sun
    cc = nt.nodes.new('ShaderNodeMixRGB'); cc.blend_type = 'MIX'; cc.location = (240, 520)
    cc.inputs['Color1'].default_value = (0.10, 0.11, 0.26, 1.0)
    cc.inputs['Color2'].default_value = (0.95, 0.48, 0.32, 1.0)
    nt.links.new(pw1.outputs[0], cc.inputs['Fac'])
    clmix = nt.nodes.new('ShaderNodeMixRGB'); clmix.blend_type = 'MIX'; clmix.location = (360, 240)
    nt.links.new(cmf.outputs[0], clmix.inputs['Fac'])
    nt.links.new(add2.outputs['Color'], clmix.inputs['Color1'])
    nt.links.new(cc.outputs['Color'], clmix.inputs['Color2'])
    # pale moon + soft halo in the upper sky (adds a focal point above the roofline)
    mdir = nt.nodes.new('ShaderNodeCombineXYZ'); mdir.location = (-920, -520)
    mdir.inputs['X'].default_value = 0.32; mdir.inputs['Y'].default_value = 0.88; mdir.inputs['Z'].default_value = 0.39
    mdn = nt.nodes.new('ShaderNodeVectorMath'); mdn.operation = 'NORMALIZE'; mdn.location = (-740, -520)
    nt.links.new(mdir.outputs['Vector'], mdn.inputs[0])
    mdot = nt.nodes.new('ShaderNodeVectorMath'); mdot.operation = 'DOT_PRODUCT'; mdot.location = (-560, -520)
    nt.links.new(nrm.outputs['Vector'], mdot.inputs[0]); nt.links.new(mdn.outputs['Vector'], mdot.inputs[1])
    mmax = nt.nodes.new('ShaderNodeMath'); mmax.operation = 'MAXIMUM'; mmax.inputs[1].default_value = 0.0; mmax.location = (-380, -520)
    nt.links.new(mdot.outputs['Value'], mmax.inputs[0])
    mp1 = nt.nodes.new('ShaderNodeMath'); mp1.operation = 'POWER'; mp1.inputs[1].default_value = 1250.0; mp1.location = (-200, -480)
    nt.links.new(mmax.outputs[0], mp1.inputs[0])
    mp2 = nt.nodes.new('ShaderNodeMath'); mp2.operation = 'POWER'; mp2.inputs[1].default_value = 26.0; mp2.location = (-200, -640)
    nt.links.new(mmax.outputs[0], mp2.inputs[0])
    md = nt.nodes.new('ShaderNodeMixRGB'); md.blend_type = 'MULTIPLY'; md.inputs['Fac'].default_value = 1.0; md.location = (0, -480)
    md.inputs['Color2'].default_value = (3.1, 2.75, 2.25, 1.0)
    nt.links.new(mp1.outputs[0], md.inputs['Color1'])
    mh = nt.nodes.new('ShaderNodeMixRGB'); mh.blend_type = 'MULTIPLY'; mh.inputs['Fac'].default_value = 1.0; mh.location = (0, -640)
    mh.inputs['Color2'].default_value = (0.26, 0.20, 0.17, 1.0)
    nt.links.new(mp2.outputs[0], mh.inputs['Color1'])
    ma1 = nt.nodes.new('ShaderNodeMixRGB'); ma1.blend_type = 'ADD'; ma1.inputs['Fac'].default_value = 1.0; ma1.location = (180, -480)
    nt.links.new(clmix.outputs['Color'], ma1.inputs['Color1']); nt.links.new(mh.outputs['Color'], ma1.inputs['Color2'])
    ma2 = nt.nodes.new('ShaderNodeMixRGB'); ma2.blend_type = 'ADD'; ma2.inputs['Fac'].default_value = 1.0; ma2.location = (180, -640)
    nt.links.new(ma1.outputs['Color'], ma2.inputs['Color1']); nt.links.new(md.outputs['Color'], ma2.inputs['Color2'])
    nt.links.new(ma2.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = strength
    nt.links.new(bg.outputs[0], out.inputs[0])
    print('WORLD_BLUEHOUR_PROC')

def setup_sun(scene):
    coll = get_coll('Lights')
    # cool moonlight from upper south-west: the main sculpting light at blue hour
    sd = bpy.data.lights.new('MoonCool', 'SUN')
    sd.energy = 1.75; sd.color = (0.48, 0.64, 1.0); sd.angle = math.radians(2.6)
    so = bpy.data.objects.new('MoonCool', sd); coll.objects.link(so)
    so.rotation_euler = (math.radians(55), 0, math.radians(-38))
    # very low warm afterglow rim from south-east for long soft highlights on roof/walls
    fd = bpy.data.lights.new('AfterglowRim', 'SUN')
    fd.energy = 0.40; fd.color = (1.0, 0.42, 0.20); fd.angle = math.radians(2.0)
    fo = bpy.data.objects.new('AfterglowRim', fd); coll.objects.link(fo)
    fo.rotation_euler = (math.radians(84), 0, math.radians(58))
    # cool back/rim light from the north to carve roof silhouettes against the dusk sky
    rd = bpy.data.lights.new('RimCool', 'SUN')
    rd.energy = 0.88; rd.color = (0.40, 0.60, 1.0); rd.angle = math.radians(3.0)
    ro = bpy.data.objects.new('RimCool', rd); coll.objects.link(ro)
    ro.rotation_euler = (math.radians(-64), 0, math.radians(28))
    return so, fo

def setup_render(scene, res=(1280, 720), samples=32):
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.02
    scene.cycles.use_denoising = True
    try:
        scene.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    scene.cycles.max_bounces = 5
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 2
    scene.cycles.transmission_bounces = 2
    scene.cycles.transparent_max_bounces = 4
    scene.cycles.volume_bounces = 0
    scene.cycles.caustics_reflective = False
    scene.cycles.caustics_refractive = False
    scene.cycles.sample_clamp_indirect = 4.0
    scene.cycles.sample_clamp_direct = 0.0
    scene.render.threads_mode = 'FIXED'
    scene.render.threads = 2
    scene.render.resolution_x = res[0]
    scene.render.resolution_y = res[1]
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
    scene.view_settings.exposure = 0.66
    scene.view_settings.gamma = 1.0


def setup_compositor(scene, fog_near=24.0, fog_far=210.0, fog_max=0.215, fog_color=(0.16, 0.20, 0.38)):
    try:
        bpy.context.view_layer.use_pass_z = True
    except Exception as exc:
        print('Z_PASS_SKIP', exc)
    try:
        ct = bpy.data.node_groups.new('XimenComp', 'CompositorNodeTree')
        ct.interface.new_socket(name='Image', in_out='OUTPUT', socket_type='NodeSocketColor')
        scene.compositing_node_group = ct
        rl = ct.nodes.new('CompositorNodeRLayers'); rl.location = (-700, 0)
        depth_key = 'Depth' if 'Depth' in rl.outputs else ('Z' if 'Z' in rl.outputs else None)
        if depth_key is None:
            raise RuntimeError('no depth output: %s' % [o.name for o in rl.outputs])
        mr = ct.nodes.new('ShaderNodeMapRange'); mr.location = (-460, -160); mr.clamp = True
        mr.inputs['From Min'].default_value = fog_near
        mr.inputs['From Max'].default_value = fog_far
        mr.inputs['To Min'].default_value = 0.0
        mr.inputs['To Max'].default_value = fog_max
        ct.links.new(rl.outputs[depth_key], mr.inputs['Value'])
        near = ct.nodes.new('ShaderNodeMath'); near.operation = 'LESS_THAN'; near.location = (-460, -360)
        near.inputs[1].default_value = 520.0
        ct.links.new(rl.outputs[depth_key], near.inputs[0])
        fac = ct.nodes.new('ShaderNodeMath'); fac.operation = 'MULTIPLY'; fac.location = (-240, -200)
        ct.links.new(mr.outputs[0], fac.inputs[0])
        ct.links.new(near.outputs[0], fac.inputs[1])
        fog = ct.nodes.new('ShaderNodeMix'); fog.data_type = 'RGBA'; fog.blend_type = 'MIX'; fog.location = (-20, 0)
        ct.links.new(fac.outputs[0], fog.inputs[0])
        ct.links.new(rl.outputs['Image'], fog.inputs[6])
        fog.inputs[7].default_value = (fog_color[0], fog_color[1], fog_color[2], 1.0)
        gl = ct.nodes.new('CompositorNodeGlare'); gl.location = (200, 0)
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
        gl.inputs['Threshold'].default_value = 0.92
        gl.inputs['Strength'].default_value = 0.27
        gl.inputs['Size'].default_value = 0.58
        gl.inputs['Saturation'].default_value = 1.0
        gout = ct.nodes.new('NodeGroupOutput'); gout.location = (460, 0)
        ct.links.new(fog.outputs[2], gl.inputs['Image'])
        ct.links.new(gl.outputs['Image'], gout.inputs[0])
        print('COMPOSITOR_OK')
    except Exception as exc:
        print('COMPOSITOR_SKIP', exc)


def _add_cam(name, loc, target, lens, coll='Cameras'):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_width = 36
    cd.clip_start = 0.05
    cd.clip_end = 700
    ob = bpy.data.objects.new(name, cd)
    get_coll(coll).objects.link(ob)
    ob.location = loc
    d = Vector(target) - Vector(loc)
    ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return ob


def build_cameras(top_hall=0.62, top_inner=0.55):
    cams = {}
    cams['Cam_Aerial'] = _add_cam('Cam_Aerial', (15.0, -49.0, 30.5), (9.0, 39.0, 4.2), 28)
    cams['Cam_Gate'] = _add_cam('Cam_Gate', (-3.1, -13.4, 1.50), (0.7, 3.0, 3.05), 28)
    cams['Cam_Court'] = _add_cam('Cam_Court', (0.45, 8.9, 1.55), (0.0, 33.5, 2.70), 24)
    cams['Cam_MidCourt'] = _add_cam('Cam_MidCourt', (-4.0, 21.95, 1.62), (1.2, 37.4, 2.80), 18.0)
    cams['Cam_Hall'] = _add_cam('Cam_Hall', (-4.45, 34.05, top_hall + 1.58), (0.7, 38.9, 2.30), 20.0)
    cams['Cam_Corridor'] = _add_cam('Cam_Corridor', (-9.95, 25.25, 1.62), (-8.72, 39.8, 2.35), 20.5)
    cams['Cam_Garden'] = _add_cam('Cam_Garden', (17.4, 55.15, 1.85), (28.9, 68.4, 3.25), 21.5)
    cams['Cam_Inner'] = _add_cam('Cam_Inner', (0.05, 59.25, top_inner + 1.50), (-0.85, 66.0, 1.95), 15.5)
    cams['Cam_MoonGate'] = _add_cam('Cam_MoonGate', (22.8, 35.0, 1.66), (25.1, 47.5, 2.90), 29)
    # pano camera on bridge
    cd = bpy.data.cameras.new('Cam_Pano')
    cd.type = 'PANO'
    cd.panorama_type = 'EQUIRECTANGULAR'
    cd.lens = 26
    cd.clip_start = 0.05; cd.clip_end = 600
    ob = bpy.data.objects.new('Cam_Pano', cd)
    get_coll('Cameras').objects.link(ob)
    ob.location = (25.9, 62.6, 2.32)
    ob.rotation_euler = (math.radians(90), 0, 0)
    cams['Cam_Pano'] = ob
    return cams


def write_stats(blend_path):
    meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    tris = 0
    for o in meshes:
        o.data.calc_loop_triangles()
        tris += len(o.data.loop_triangles)
    lights = [o for o in bpy.data.objects if o.type == 'LIGHT']
    print('BUILD_OK objects=%d meshes=%d tris=%d materials=%d lights=%d' % (
        len(bpy.data.objects), len(meshes), tris, len(bpy.data.materials), len(lights)))
    print('SAVED', blend_path)