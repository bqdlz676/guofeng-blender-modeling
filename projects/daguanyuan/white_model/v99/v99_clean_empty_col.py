import bpy
c=bpy.data.collections.get('Garden_Meta')
if c is not None and len(c.all_objects)==0:
    for p in list(bpy.data.collections):
        if c.name in p.children:
            p.children.unlink(c)
    bpy.data.collections.remove(c); print('REMOVED_EMPTY_COL Garden_Meta')
bpy.ops.wm.save_mainfile()
