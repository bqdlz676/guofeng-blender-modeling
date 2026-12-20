import bpy
ROOT='/home/user/Doubao/chats/38454122521460994/blender-daguanyuan'
# remove spiky water-lily blossoms that read as sea urchins in clay
for o in list(bpy.data.objects):
    if o.name.startswith('WmWaterLily_Blossom_'):
        bpy.data.objects.remove(o,do_unlink=True)
# strengthen reed clumps around foreground islet & shore rocks so they read in clay
scales={'WmReed_0':1.95,'WmReed_1':1.75,'WmReed_2':1.45,'WmReed_3':1.65,'WmReed_4':1.60,'WmReed_5':1.35}
for n,s in scales.items():
    o=bpy.data.objects.get(n)
    if o: o.scale=(s,s,s)
# reassure bottom at water/ground base for reed objects (mesh origin at base already)
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/daguanyuan_wm.blend')
print('PASS6C_SAVED',len([o for o in bpy.data.objects if o.type=='MESH']))
