# 从 BlenderKit 原始 GLB 重新导出未提亮的底色贴图（按最终材质槽顺序），输出 npy 供系统 python 转 JPEG
# 用法: blender -b -t 1 --python extract_bk_orig.py -- <tag> <rel_glb>
import bpy, os, sys, numpy as np
argv = sys.argv[sys.argv.index('--') + 1:]
tag, rel = argv[0], argv[1]
ROOT = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(ROOT, 'mi_export', 'tex', 'bk_orig'); os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, rel))
objs = [o for o in bpy.data.objects if o.type == 'MESH']
for o in bpy.data.objects: o.select_set(False)
for o in objs: o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]
if len(objs) > 1: bpy.ops.object.join()
ob = bpy.context.view_layer.objects.active
for i, m in enumerate(ob.data.materials):
    if m is None: continue
    img = None
    try:
        nt = m.node_tree; bsdf = next((nd for nd in nt.nodes if nd.type == 'BSDF_PRINCIPLED'), None)
        if bsdf:
            bc = bsdf.inputs.get('Base Color')
            if bc is not None and bc.is_linked:
                src = bc.links[0].from_node
                while src and src.type != 'TEX_IMAGE' and src.inputs and src.inputs[0].is_linked:
                    src = src.inputs[0].links[0].from_node
                if src and src.type == 'TEX_IMAGE' and src.image: img = src.image
    except Exception as e: print('WARN', i, e)
    if img is None: print('NO_IMG', tag, i); continue
    w, h = img.size
    px = np.empty(w * h * 4, np.float32); img.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)[::-1, :, :3]
    np.save(os.path.join(OUT, '%s_%d.npy' % (tag, i)), px.astype(np.float16))
    print('ORIG_IMG', tag, i, img.name, w, h, 'mean_lin', [round(float(x),3) for x in px.reshape(-1,3).mean(0)], flush=True)
print('EXTRACT_ORIG_DONE', tag)
