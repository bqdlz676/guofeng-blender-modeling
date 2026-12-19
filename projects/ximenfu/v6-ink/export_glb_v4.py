# -*- coding: utf-8 -*-
"""Export ximenfu_v6_ink.blend to a self-contained GLB (meshes + image PBR materials + lights)."""
import bpy, os, time
t0 = time.time()
root = os.path.dirname(bpy.data.filepath)
out = os.path.join(root, 'export', 'ximenfu_v6_ink.glb')
os.makedirs(os.path.dirname(out), exist_ok=True)
# Guard: external images must all exist before packing into GLB
missing = []
for img in bpy.data.images:
    if img.source == 'FILE' and not img.packed_file:
        p = bpy.path.abspath(img.filepath)
        if not os.path.exists(p):
            missing.append((img.name, p))
if missing:
    print('MISSING_IMAGES', missing[:5]); raise SystemExit(2)
bpy.ops.object.select_all(action='DESELECT')
for ob in bpy.context.scene.objects:
    if ob.type in {'MESH', 'LIGHT', 'EMPTY'}:
        ob.select_set(True)
bpy.ops.export_scene.gltf(
    filepath=out, export_format='GLB', use_selection=True,
    export_apply=True, export_yup=True,
    export_texcoords=True, export_normals=True, export_tangents=False,
    export_materials='EXPORT', export_image_format='AUTO',
    export_lights=True, export_cameras=False, export_animations=False,
    export_extras=False)
print('EXPORT_OK', out, os.path.getsize(out), '%.1fs' % (time.time() - t0))
