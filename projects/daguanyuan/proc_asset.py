# 单独进程处理一个真实资产：导入→合并→减面→存为 assets_proc/<aid>.blend（隔离大 glTF 导入的内存峰值）
import bpy, os, sys, time
argv = sys.argv[sys.argv.index('--') + 1:]
aid, ratio = argv[0], float(argv[1])
ROOT = os.path.dirname(os.path.abspath(__file__))
out = os.path.join(ROOT, 'assets_proc'); os.makedirs(out, exist_ok=True)
t0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, 'assets_real', aid, aid + '.gltf'))
new = [o for o in bpy.data.objects if o.type == 'MESH']
for o in bpy.data.objects: o.select_set(False)
for o in new: o.select_set(True)
bpy.context.view_layer.objects.active = new[0]
if len(new) > 1: bpy.ops.object.join()
ob = bpy.context.view_layer.objects.active
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
if ratio < 0.999:
    mod = ob.modifiers.new('real_dec', 'DECIMATE'); mod.decimate_type = 'COLLAPSE'; mod.ratio = ratio
    mod.use_collapse_triangulate = True
    bpy.ops.object.modifier_apply(modifier=mod.name)
ob.name = 'MASTER_' + aid; ob.data.name = 'MASTER_' + aid
n = sum(len(p.vertices) - 2 for p in ob.data.polygons)
print('PROC', aid, 'tris', n, 'mats', [s.material.name for s in ob.material_slots], '%.1fs' % (time.time() - t0), flush=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, aid + '.blend'))
