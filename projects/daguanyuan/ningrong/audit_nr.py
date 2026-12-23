# -*- coding: utf-8 -*-
import bpy, os, json
p='/home/user/Doubao/chats/38454122521460994/blender-daguanyuan/ningrongerfu.blend'
bpy.ops.wm.open_mainfile(filepath=p)
meshes=[o for o in bpy.data.objects if o.type=='MESH']
verts=sum(len(o.data.vertices) for o in meshes)
faces=sum(len(o.data.polygons) for o in meshes)
zero=[o.name for o in meshes if len(o.data.polygons)==0]
noslot=[o.name for o in meshes if len(o.data.materials)==0]
used=set()
for o in meshes:
    for sl in o.material_slots:
        if sl.material: used.add(sl.material.name)
lions=[o.name for o in meshes if 'Lion' in o.name and o.name.endswith('_lion')]
cams=[o.name for o in bpy.data.objects if o.type=='CAMERA']
lights=[(o.name, o.data.type, round(o.data.energy,2)) for o in bpy.data.objects if o.type=='LIGHT']
# 关键建筑是否存在
keys=['RGF_MainGate','RGF_RongXiHall','RGF_HouzhaoLou','RGF_Jiamu_Zheng','RGF_Lixiang_Zheng','RGF_Yimen',
      'NGF_MainGate','NGF_Dating','NGF_Neiting','NGF_TianxiangLou','NGF_Huifang_Ting','NGF_DoufengXuan','NGF_Yimen',
      'NGF_Huifang_Pond','NGF_Huifang_Bridge']
missing=[k for k in keys if not any(o.name.startswith(k) for o in bpy.data.objects)]
out={
 'file':p,'size_mb':round(os.path.getsize(p)/1048576,1),
 'mesh_objects':len(meshes),'mesh_datablocks':len(bpy.data.meshes),'verts':verts,'faces':faces,
 'materials_total':len(bpy.data.materials),'materials_used':len(used),'used':sorted(used),
 'zero_face_objs':zero[:20],'no_slot_objs':noslot[:20],
 'clay_refs':sum(1 for m in bpy.data.materials if 'Clay' in m.name),
 'lion_instances':lions,'cameras':cams,'lights':lights,'key_missing':missing,
 'collections':[c.name for c in bpy.data.collections],
}
print(json.dumps(out, ensure_ascii=False, indent=1))
open('/home/user/Doubao/chats/38454122521460994/out_nr/audit.json','w').write(json.dumps(out, ensure_ascii=False, indent=1))
