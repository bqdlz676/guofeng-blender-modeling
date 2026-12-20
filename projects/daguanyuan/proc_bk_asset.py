# 外部 BlenderKit 高模资产预处理：GLB → 减面 → 材质改用 bk_<tag>_N 名 → 提取底色贴图 PNG → assets_proc/bk_<tag>.blend
# 用法: blender -b -t 1 --python proc_bk_asset.py -- <tag> <rel_glb> <target_tris>
import bpy, os, sys, json, time, math
argv = sys.argv[sys.argv.index('--') + 1:]
tag, rel, target = argv[0], argv[1], int(argv[2])
ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, 'assets_proc'); os.makedirs(OUT, exist_ok=True)
TEXD = os.path.join(ROOT, 'mi_export', 'tex', 'bk'); os.makedirs(TEXD, exist_ok=True)
t0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, rel))
new = [o for o in bpy.data.objects if o.type == 'MESH']
for o in bpy.data.objects: o.select_set(False)
for o in new: o.select_set(True)
bpy.context.view_layer.objects.active = new[0]
if len(new) > 1: bpy.ops.object.join()
ob = bpy.context.view_layer.objects.active
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
n0 = sum(len(p.vertices) - 2 for p in ob.data.polygons)
if target > 0 and n0 > target:
    md = ob.modifiers.new('dec', 'DECIMATE'); md.decimate_type = 'COLLAPSE'; md.ratio = target / float(n0)
    try: md.use_collapse_triangulate = True
    except Exception: pass
    bpy.ops.object.modifier_apply(modifier=md.name)
n1 = sum(len(p.vertices) - 2 for p in ob.data.polygons)
ob.name = 'MASTER_bk_' + tag; ob.data.name = 'MASTER_bk_' + tag
mats_out = {}
old_mats = list(ob.data.materials)
imgs_done = {}
for i, m in enumerate(old_mats):
    if m is None: continue
    nm = 'bk_%s_%d' % (tag, i)
    m.name = nm
    tex_img = None
    col = (0.6, 0.6, 0.6)
    try:
        nt = m.node_tree
        bsdf = next((nd for nd in nt.nodes if nd.type == 'BSDF_PRINCIPLED'), None)
        if bsdf:
            bc = bsdf.inputs.get('Base Color')
            if bc is not None:
                if bc.is_linked:
                    src = bc.links[0].from_node
                    while src and src.type != 'TEX_IMAGE' and src.inputs and src.inputs[0].is_linked:
                        src = src.inputs[0].links[0].from_node
                    if src and src.type == 'TEX_IMAGE' and src.image: tex_img = src.image
                else: col = tuple(bc.default_value)[:3]
        if tex_img is None:
            tex_img = next((nd.image for nd in nt.nodes if nd.type == 'TEX_IMAGE' and nd.image), None)
    except Exception as exc:
        print('MAT_PARSE_WARN', nm, exc)
    out_png = os.path.join(TEXD, nm + '.png')
    if tex_img is not None:
        try:
            im = tex_img
            im.file_format = 'PNG'
            im.filepath_raw = out_png
            im.save()
            mats_out[nm] = 'bk/%s.png' % nm
        except Exception as exc:
            print('IMG_SAVE_WARN', nm, exc)
            w, h = im.size
            px = list(im.pixels[:])
            ni = bpy.data.images.new(nm, max(w,1), max(h,1), alpha=False)
            ni.pixels.foreach_set(px); ni.file_format = 'PNG'; ni.filepath_raw = out_png; ni.save()
            mats_out[nm] = 'bk/%s.png' % nm
    else:
        # 没有底色贴图的材质：写 8x8 纯色 PNG，统一走 tex 材质
        w = h = 8
        ni = bpy.data.images.new(nm, w, h, alpha=False)
        ni.pixels = [max(0.0, min(1.0, c)) for _ in range(w*h) for c in (col[0],col[1],col[2],1.0)]
        ni.file_format = 'PNG'; ni.filepath_raw = out_png; ni.save()
        mats_out[nm] = 'bk/%s.png' % nm
    print('BKMAT', nm, 'img', bool(tex_img), 'col', [round(c,2) for c in col], flush=True)
meta = {'tag': tag, 'tris_src': n0, 'tris': n1, 'mats': mats_out}
json.dump(meta, open(os.path.join(OUT, 'bk_%s.json' % tag), 'w'), ensure_ascii=False, indent=1)
print('PROC_BK', tag, 'tris', n0, '->', n1, 'mats', len(mats_out), '%.1fs' % (time.time()-t0), flush=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'bk_%s.blend' % tag))
