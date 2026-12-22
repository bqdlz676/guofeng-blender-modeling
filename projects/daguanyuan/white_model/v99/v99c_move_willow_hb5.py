import bpy
o=bpy.data.objects['Shore_WillowHiB_5']
print('OLD',tuple(round(v,2) for v in o.location))
o.location=(55.0,-37.0,-0.04)
o['wm_v99b']='relocated_east_to_land_clear_of_ouxie_bridge_landing_path'
for x in bpy.context.scene.objects:
    try:
        if x.hide_get(): x.hide_set(False)
    except Exception: pass
bpy.ops.wm.save_mainfile()
print('NEW',tuple(round(v,2) for v in o.location),'objs',len(bpy.context.scene.objects))
