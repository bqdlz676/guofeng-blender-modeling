# 单独进程处理内嵌贴图的 GLB 资产：导入→合并→重命名材质→存 assets_proc/<aid>.blend
import bpy, os, sys, time
argv = sys.argv[sys.argv.index('--') + 1:]
aid, matname = argv[0], argv[1]
ROOT = os.path.dirname(os.path.abspath(__file__))
out = os.path.join(ROOT, 'assets_proc'); os.makedirs(out, exist_ok=True)
t0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, 'assets_real', aid, aid + '.glb'))
new = [o for o in bpy.data.objects if o.type == 'MESH']
for o in bpy.data.objects: o.select_set(False)
for o in new: o.select_set(True)
bpy.context.view_layer.objects.active = new[0]
if len(new) > 1: bpy.ops.object.join()
ob = bpy.context.view_layer.objects.active
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
for i, m in enumerate(ob.data.materials):
    if m is not None: m.name = matname if i == 0 else (matname + '_%d' % i)
ob.name = 'MASTER_' + aid; ob.data.name = 'MASTER_' + aid
n = sum(len(p.vertices) - 2 for p in ob.data.polygons)
print('PROC_GLB', aid, 'tris', n, 'mats', [m.name for m in ob.data.materials if m], '%.1fs' % (time.time() - t0), flush=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, aid + '.blend'))
