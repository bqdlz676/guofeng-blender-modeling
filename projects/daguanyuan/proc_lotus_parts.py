# 把睡莲 GLB 拆成“纯荷叶”和“纯花头”两个主本：叶面在局部 z<-0.105，花头均在 z>-0.105
import bpy, bmesh, os
ROOT = os.path.dirname(os.path.abspath(__file__))
for part, keep_pad in [('water_lily_pad', True), ('water_lily_flower', False)]:
    bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, 'assets_proc', 'pink-water-lily.blend'))
    ob = [o for o in bpy.data.objects if o.type == 'MESH'][0]
    bm = bmesh.new(); bm.from_mesh(ob.data)
    kill = []
    for f in bm.faces:
        cz = f.calc_center_median().z
        if keep_pad and cz > -0.105: kill.append(f)
        if (not keep_pad) and cz <= -0.105: kill.append(f)
    bmesh.ops.delete(bm, geom=kill, context='FACES')
    bm.to_mesh(ob.data); bm.free()
    for m in ob.data.materials:
        if m: m.name = part
    ob.name = 'MASTER_' + part; ob.data.name = 'MASTER_' + part
    n = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'assets_proc', part + '.blend'))
    print('PART', part, 'tris', n, 'verts', len(ob.data.vertices), flush=True)
