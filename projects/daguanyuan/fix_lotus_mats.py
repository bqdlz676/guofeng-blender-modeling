import bpy, os
ROOT=os.path.dirname(os.path.abspath(__file__))
# 旧材质占名导致新荷莲材质变成 .001 而在渲染器被跳过：删旧材质、把 .001 恢复正名
for base in ['water_lily_pad','water_lily_flower','lotus_white']:
    for m in list(bpy.data.materials):
        if m.name == base and m.users == 0:
            bpy.data.materials.remove(m)
    m = bpy.data.materials.get(base + '.001')
    if m is not None:
        m.name = base
for o in bpy.data.objects:
    if o.name.startswith('RealBK_taihu1_A'):
        o.scale = (4.2,4.2,4.2)
    elif o.name.startswith('RealBK_taihu2_B'):
        o.scale = (3.1,3.1,3.1); o.location.z = 0.06
    elif o.name.startswith('RealBK_taihu1_C'):
        o.scale = (2.0,2.0,2.0)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,'daguanyuan.blend'))
print('FIX_LOTUS_MATS', [m.name for m in bpy.data.materials if 'lily' in m.name or 'lotus_white' in m.name])
