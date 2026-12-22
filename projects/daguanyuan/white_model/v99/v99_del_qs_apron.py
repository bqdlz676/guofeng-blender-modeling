import bpy
o=bpy.data.objects.get('Pv32_QS_ApronKerb')
if o:
    me=o.data; bpy.data.objects.remove(o, do_unlink=True)
    if me.users==0: bpy.data.meshes.remove(me)
    print('V99_DEL_QS_APRON')
bpy.ops.wm.save_mainfile()
print('V99_SAVED', len(bpy.context.scene.objects))
