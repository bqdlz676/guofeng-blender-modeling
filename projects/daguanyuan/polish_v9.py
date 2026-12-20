# -*- coding: utf-8 -*-
"""v9 收尾：在 overhaul_v9.py + reshape_v9.py 之后执行。
完成：花头/花苞/莲蓬放大、立叶加深碗状、高模宫灯替换、舱顶改青瓦、实景暖灯、双机位、画舫左移错位。"""
import bpy, math
from mathutils import Matrix, Vector
ROOT='/home/user/Doubao/chats/38454122521460994/blender-daguanyuan'
def ensure_mat(n):
    m=bpy.data.materials.get(n)
    if m is None: m=bpy.data.materials.new(n)
    return m
# 1) 花头放大1.42、花苞1.35、莲蓬1.15；立叶 z ×1.65（碗状起伏）
for ob in list(bpy.data.objects):
    n=ob.name
    if n.startswith(('LotusV8_Flower_','LotusV8_FlowerX_')):
        s=ob.scale[0]; k=1.42; fzmid=0.5*(min(v.co.z for v in ob.data.vertices)+max(v.co.z for v in ob.data.vertices))
        c=ob.location+Vector((0,0,fzmid*s)); ob.scale=(s*k,)*3; ob.location=c-Vector((0,0,fzmid*s*k))+Vector((0,0,0.015))
    elif n.startswith(('LotusV8_Bud_','LotusV8_BudX_')):
        s=ob.scale[0]*1.35; ob.scale=(s,s,s)
    elif n.startswith('LotusV8_Pod_'):
        s=ob.scale[0]*1.15; ob.scale=(s,s,s)
    elif n.startswith(('LotusV8_Leaf_','LotusV8_LeafX_')) and 'float' not in n:
        ob.scale.z *= 1.65
# 2) 换掉球形红灯笼与旧流苏，复制高模红纱宫灯
for n in ('HuafangV9_Lanterns','HuafangV9_Tassel'):
    ob=bpy.data.objects.get(n)
    if ob: bpy.data.objects.remove(ob, do_unlink=True)
M_boat0=Matrix.Translation((-4.85,25.05,0.0)) @ Matrix.Rotation(math.radians(-13.5),4,'Z')
src=bpy.data.objects['RealBK_redlamp_L']
for i,(lx,ly,rz) in enumerate([(1.24,1.38,-0.11),(1.24,-1.32,-0.11)]):
    ob=bpy.data.objects.new('HuafangV9_Lamp%d'%i, src.data); bpy.context.scene.collection.objects.link(ob)
    ob.matrix_world=M_boat0 @ Matrix.Translation((lx,ly,1.04)) @ Matrix.Rotation(rz,4,'Z') @ Matrix.Diagonal((1.35,1.35,1.35,1.0))
# 3) 舱顶 69k 面瓦片材质换青瓦；原贴图是平涂土黄，导致像木盒
me=bpy.data.objects['HuafangV9_Cabin'].data
me.materials[3]=ensure_mat('roof_slate'); me.materials[4]=ensure_mat('roof_ridge')
# 4) 实景暖灯
for n in ('Prac_Plaque','Prac_PavInner','Prac_BoatCabin','Prac_BoatLampA','Prac_BoatLampB'):
    ob=bpy.data.objects.get(n)
    if ob: bpy.data.objects.remove(ob, do_unlink=True)
def add_light(name, loc, energy, color,radius=0.25):
    d=bpy.data.lights.new(name,'POINT'); d.energy=energy; d.color=color; d.shadow_soft_size=radius
    o=bpy.data.objects.new(name,d); bpy.context.scene.collection.objects.link(o); o.location=loc
add_light('Prac_Plaque',(-18.55,15.20,2.62),70.0,(1.0,0.66,0.36),0.35)
add_light('Prac_PavInner',(-21.6,15.2,2.15),55.0,(1.0,0.62,0.34),0.5)
add_light('Prac_BoatCabin',(-4.4,25.4,1.55),26.0,(1.0,0.64,0.36),0.45)
add_light('Prac_BoatLampA',(-3.30,26.05,1.22),16.0,(1.0,0.42,0.18),0.15)
add_light('Prac_BoatLampB',(-3.30,23.95,1.22),16.0,(1.0,0.42,0.18),0.15)
# 5) 双机位
def set_cam(name,loc,tgt,lens):
    c=bpy.data.objects[name]; loc=Vector(loc); tgt=Vector(tgt)
    c.location=loc; c.rotation_mode='XYZ'; c.rotation_euler=(tgt-loc).to_track_quat('-Z','Y').to_euler(); c.data.lens=lens
set_cam('Cam_Lake',(25.2,10.0,1.42),(-13.8,20.6,2.9),58.0)
set_cam('Cam_LakeLow',(24.9,9.45,1.02),(-12.8,21.3,2.75),61.0)
# 6) 画舫左移错开背景蓝瓦楼阁
dx,dy=-2.05,-1.72; M=Matrix.Translation((dx,dy,0))
for ob in list(bpy.data.objects):
    if ob.name.startswith('HuafangV9_'): ob.matrix_world=M @ ob.matrix_world
for n in ('Prac_BoatCabin','Prac_BoatLampA','Prac_BoatLampB'):
    ob=bpy.data.objects.get(n)
    if ob: ob.location.x+=dx; ob.location.y+=dy

# 7) 宫灯改红纱暖光（原 bk_redlamp_0 渲染偏黑成黑球）；删船头漂浮的矩形绸片
ml=bpy.data.materials.new('hf_lamp_red'); ml.use_nodes=True
nt=ml.node_tree; bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
bs.inputs['Base Color'].default_value=(0.62,0.05,0.03,1)
bs.inputs['Emission Color'].default_value=(1.0,0.36,0.16,1)
bs.inputs['Emission Strength'].default_value=3.2
bs.inputs['Roughness'].default_value=0.55
for i in range(2):
    ob=bpy.data.objects.get('HuafangV9_Lamp%d'%i)
    if ob:
        for sl in ob.material_slots: sl.material=ml
for nm in ('HuafangV9_Silk','HuafangV9_Oar'):
    ob=bpy.data.objects.get(nm)
    if ob: bpy.data.objects.remove(ob, do_unlink=True)
bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/daguanyuan.blend', compress=True)
print('POLISH_V9_DONE')
