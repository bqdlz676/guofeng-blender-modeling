import bpy
names=['Shore_WillowGrass_5_0','Shore_WillowGrass_5_1','Shore_WillowGrass_6_0','ShoreBankShrubB_14_1','ShoreBankShrubB_14_0',
       'Aq34_WaterGrass_01','Aq34_WaterGrass_05','Aq34_WaterGrass_10','Aq34_WaterGrass_11']
for n in names:
    o=bpy.data.objects.get(n)
    if o:
        bpy.data.objects.remove(o,do_unlink=True)
        print('DEL',n)
    else: print('MISS',n)
for x in bpy.context.scene.objects:
    try:
        if x.hide_get(): x.hide_set(False)
    except Exception: pass
bpy.ops.wm.save_mainfile()
print('OBJS',len(bpy.context.scene.objects),'MESH',len([o for o in bpy.context.scene.objects if o.type=='MESH']))
