# -*- coding: utf-8 -*-
"""西门府 v4 —— 统一暮色金辉画面 · 真实 PBR 材质 · 高密度建筑与园林。
Run: blender --background --factory-startup --python build_ximenfu_v4.py
"""
import bpy, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

t0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0

from x4_core import MATS, STATS, get_coll
from x4_mats import init_materials
import x6_ink as ink
M = init_materials()
ink.ink_materials(M)
print('MATS_READY', len(M))

import x4_site as site
import x4_garden as garden
import x4_stage as stage
import x5_extra as x5
from x4_core import box
from x4_nature import hills

# 1 ground & walls
site.build_ground()
site.build_outer_walls()
site.build_boundary_walls()
garden.build_garden_walls()
print('STAGE walls %.1fs objects=%d' % (time.time() - t0, STATS['objects']))

# 2 architecture
site.build_gatehouse()
print('STAGE gate %.1fs objects=%d' % (time.time() - t0, STATS['objects']))
site.build_herb_shop()
site.build_yimen()
print('STAGE yimen+shop %.1fs objects=%d' % (time.time() - t0, STATS['objects']))
site.build_hall()
print('STAGE hall %.1fs objects=%d' % (time.time() - t0, STATS['objects']))
site.build_shangfang()
print('STAGE shangfang %.1fs objects=%d' % (time.time() - t0, STATS['objects']))
site.build_feicuixuan()
print('STAGE feicuixuan %.1fs objects=%d' % (time.time() - t0, STATS['objects']))

# 3 courtyards
site.build_front_courtyard()
site.build_middle_courtyard()
site.build_back_courtyard()
print('STAGE courtyards %.1fs objects=%d' % (time.time() - t0, STATS['objects']))

# 4 garden & forecourt
garden.build_east_orchard()
garden.build_forecourt()
garden.build_pond_and_bridge()
print('STAGE pond+bridge+pavilion %.1fs objects=%d' % (time.time() - t0, STATS['objects']))
garden.build_garden_planting()
print('STAGE garden planting %.1fs objects=%d' % (time.time() - t0, STATS['objects']))

# 4b snow-night details: corridors, interiors, water lanterns, snow, snowfall
x5.build_middle_corridors()
x5.hall_upgrade()
x5.inner_upgrade()
x5.floating_lanterns()
x5.snow_drifts()
x5.make_snowfall()
print('STAGE x5 snow-night %.1fs objects=%d' % (time.time() - t0, STATS['objects']))

# 5 street, neighbors, distance
site.build_street_and_neighbors()
hills('FarHills', 'Surround', seed=5)
x5.tune_lights()
print('STAGE surround %.1fs objects=%d' % (time.time() - t0, STATS['objects']))

# 6 stage
ink.setup_ink_world(scene)
ink.setup_ink_lights(scene)
stage.setup_render(scene, res=(1280, 720), samples=32)
ink.setup_ink_render_tweaks(scene)
ink.setup_ink_compositor(scene)
ink.setup_freestyle(scene)
ink.tune_lights_ink()
cams = stage.build_cameras(top_hall=0.62, top_inner=0.55)
ink.setup_ink_cameras(cams)
scene.camera = cams['Cam_Gate']

blend_path = os.path.join(HERE, 'ximenfu_v6_ink.blend')
bpy.ops.wm.save_as_mainfile(filepath=blend_path)
stage.write_stats(blend_path)
print('BUILD_TIME %.1fs' % (time.time() - t0))