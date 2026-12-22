import bpy
rem=0
for o in list(bpy.context.scene.objects):
    if o.type=='MESH' and o.get('wm_v99')=='c04_gate_hardware_fitted_yihong_template':
        me=o.data; bpy.data.objects.remove(o,do_unlink=True)
        if me.users==0: bpy.data.meshes.remove(me)
        rem+=1
bpy.ops.wm.save_mainfile(); print('C04_ROLLBACK',rem,'objects',len(bpy.context.scene.objects))
