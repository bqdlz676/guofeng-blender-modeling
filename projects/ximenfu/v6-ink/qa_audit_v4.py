# -*- coding: utf-8 -*-
"""Structural QA audit for ximenfu_v6_ink.blend. Run: blender -b ximenfu_v6_ink.blend --python qa_audit_v4.py"""
import bpy, os, json, math
from mathutils import Vector
root = os.path.dirname(bpy.data.filepath)
out = {}
objs = list(bpy.context.scene.objects)
out['objects'] = len(objs)
by_type = {}
for o in objs: by_type[o.type] = by_type.get(o.type, 0) + 1
out['by_type'] = by_type
tris = 0; meshes = 0; no_uv = []; no_mat = []; empty_mesh = 0
for o in objs:
    if o.type != 'MESH': continue
    meshes += 1
    me = o.data
    me.calc_loop_triangles()
    tris += len(me.loop_triangles)
    if len(me.uv_layers) == 0: no_uv.append(o.name)
    if len(me.materials) == 0 or any(m is None for m in me.materials): no_mat.append(o.name)
    if len(me.polygons) == 0: empty_mesh += 1
out['meshes'] = meshes; out['tris'] = tris; out['empty_meshes'] = empty_mesh
out['meshes_without_uv'] = len(no_uv); out['meshes_without_uv_sample'] = no_uv[:10]
out['meshes_without_material'] = len(no_mat); out['meshes_without_material_sample'] = no_mat[:10]
out['materials'] = len(bpy.data.materials)
out['lights'] = by_type.get('LIGHT', 0)
out['cameras'] = [o.name for o in objs if o.type == 'CAMERA']
out['lens'] = {o.name: round(o.data.lens, 1) for o in objs if o.type == 'CAMERA'}
# bounds
mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9))
for o in objs:
    if o.type != 'MESH': continue
    for c in o.bound_box:
        w = o.matrix_world @ Vector(c)
        for i in range(3):
            if w[i] < mn[i]: mn[i] = w[i]
            if w[i] > mx[i]: mx[i] = w[i]
out['bounds_min'] = [round(v, 2) for v in mn]; out['bounds_max'] = [round(v, 2) for v in mx]
out['size_m'] = [round(mx[i] - mn[i], 2) for i in range(3)]
# external images
imgs = list(bpy.data.images)
bad = []; noncolor_bad = []; total_bytes = 0
for im in imgs:
    if im.source != 'FILE': continue
    p = bpy.path.abspath(im.filepath)
    if not os.path.exists(p) or os.path.getsize(p) == 0:
        bad.append((im.name, im.filepath))
    else:
        total_bytes += os.path.getsize(p)
    low = im.name.lower()
    if ('nor' in low or '_arm' in low or low.endswith('_rough') or low.endswith('_metal')) and im.colorspace_settings.name != 'Non-Color':
        noncolor_bad.append((im.name, im.colorspace_settings.name))
out['file_images'] = sum(1 for i in imgs if i.source == 'FILE')
out['missing_images'] = bad
out['image_bytes'] = total_bytes
out['noncolor_flag_issues'] = noncolor_bad
# materials: count those with image texture node
mat_img = 0; prb = 0
for m in bpy.data.materials:
    if not m.use_nodes or m.node_tree is None: continue
    types = [n.type for n in m.node_tree.nodes]
    if 'TEX_IMAGE' in types: mat_img += 1
    if 'BSDF_PRINCIPLED' in types: prb += 1
out['materials_with_image'] = mat_img; out['materials_principled'] = prb
# render outputs
rend = []
rd = os.path.join(root, 'renders', 'final')
if os.path.isdir(rd):
    for f in sorted(os.listdir(rd)):
        if f.endswith('.png'):
            fp = os.path.join(rd, f)
            im = bpy.data.images.load(fp, check_existing=False)
            rend.append({'file': f, 'w': im.size[0], 'h': im.size[1], 'bytes': os.path.getsize(fp)})
            bpy.data.images.remove(im)
out['final_renders'] = rend
os.makedirs(os.path.join(root, 'qa'), exist_ok=True)
with open(os.path.join(root, 'qa', 'audit_v6_ink.json'), 'w', encoding='utf-8') as fh:
    json.dump(out, fh, ensure_ascii=False, indent=2)
print('AUDIT', json.dumps({k: out[k] for k in ['objects','meshes','tris','materials','lights','cameras','bounds_min','bounds_max','size_m','file_images','missing_images','noncolor_flag_issues','meshes_without_uv','meshes_without_material','materials_with_image']}, ensure_ascii=False))
for r in rend: print('FINAL_IMG', r['file'], r['w'], r['h'], r['bytes'])
