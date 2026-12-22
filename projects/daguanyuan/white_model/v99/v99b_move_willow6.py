import bpy
o=bpy.data.objects['Shore_WillowHi_6']
print('OLD',tuple(round(v,2) for v in o.location))
o.location=(51.5,-44.5,-0.04)
o['wm_v99b']='relocated_south_clear_of_ouxie_east_zigzag_bridge_and_landing'
bpy.ops.wm.save_mainfile()
print('NEW',tuple(round(v,2) for v in o.location))
