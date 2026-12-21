import bpy, numpy as np
kill_prefix=('XY_Pad','CY_Pad','CY_Lotus','QF_Lotus_Pad','QF_Lotus_Blooms','OX_Lotus_Blooms')
nd=0
for o in list(bpy.context.scene.objects):
    if o.name.startswith(kill_prefix):
        bpy.data.objects.remove(o,do_unlink=True); nd+=1
print('PADCLEAN',nd)
# include deleted old meshes purge
for me in list(bpy.data.meshes):
    if me.users==0: bpy.data.meshes.remove(me)
dot=[o.name for o in bpy.context.scene.objects if '.001' in o.name or o.name.endswith('.002')]
print('DOTLEFT',len(dot),dot[:15])
meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
print('V89D_TOTAL',len(meshes),sum(len(o.data.vertices) for o in meshes),sum(len(o.data.polygons) for o in meshes))
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print('V89D_SAVED')
