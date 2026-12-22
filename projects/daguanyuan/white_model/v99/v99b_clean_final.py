import bpy
for nm in ('Aq34_WaterGrass_04','OX_Rock_3'):
    o=bpy.data.objects.get(nm)
    if o:
        me=o.data; print('DEL',nm,len(me.vertices) if me else 0)
        bpy.data.objects.remove(o,do_unlink=True)
        if me and me.users==0: bpy.data.meshes.remove(me)
for o in bpy.context.scene.objects:
    try:
        if o.hide_get(): o.hide_set(False)
    except Exception: pass
bpy.ops.wm.save_mainfile()
print('FINAL_OBJS',len(bpy.context.scene.objects),'MESH',sum(1 for o in bpy.context.scene.objects if o.type=='MESH'))
