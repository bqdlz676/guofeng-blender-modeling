# v92: 删除与 v91 重排砖铺叠压的旧「冰裂纹」多边形地坪 QSv29_CourtIce（24 块不规则多边形，z 2.79-3.0，与 QS_Path_Axis / QS_Path_Study 的 v91 顺砖同标高叠压）
# 其足迹已被 v91 顺砖+薄台覆盖；保留其上层的 QSv29_Pearl 圆形拼花（z 顶 2.975）作为砖铺中的雕花圆毯。
import bpy
o=bpy.data.objects.get('QSv29_CourtIce')
if o is not None:
    me=o.data
    bpy.data.objects.remove(o,do_unlink=True)
    if me.users==0: bpy.data.meshes.remove(me)
    print('V92_REMOVED QSv29_CourtIce')
else:
    print('V92_ALREADY_GONE')
print('V92_PEARL_KEPT', bpy.data.objects.get('QSv29_Pearl') is not None)
print('V92_TOTAL',len([o for o in bpy.context.scene.objects if o.type=='MESH']),sum(len(o.data.vertices) for o in bpy.context.scene.objects if o.type=='MESH'))
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print('V92_SAVED')
