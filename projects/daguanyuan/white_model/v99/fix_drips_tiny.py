import bpy, bmesh
for nm in ('民居·厢房_jiangnan_681_EaveDrips','民居·厢房_jiangnan_682_EaveDrips'):
    o=bpy.data.objects[nm]; me=o.data
    bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    kill=[f for f in bm.faces if f.calc_area()<1e-8]
    bmesh.ops.delete(bm, geom=kill, context='FACES')
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(me); bm.free(); me.update(); o['wm_v99']='c02_eave_drips_rebuilt_clean'
    print('DRIPCLEAN', nm, len(me.vertices), len(me.polygons))
bpy.ops.wm.save_mainfile()
