import bpy, math
from mathutils import Vector
ROOT='/home/user/Doubao/chats/38454122521460994/blender-daguanyuan'
bpy.ops.wm.open_mainfile(filepath=ROOT+'/daguanyuan_wm.blend'); sc=bpy.context.scene
for o in bpy.data.objects:
    if o.type=='MESH' and not any(o.name.startswith(p) for p in ('RealBK_cpav_Ziling','WmPlaque','WmPav')):
        o.hide_render=True
pav=bpy.data.objects['RealBK_cpav_Ziling']; rot=pav.matrix_world.to_3x3()
N=(rot@Vector((1,0,0))).normalized(); T=(rot@Vector((0,1,0))).normalized(); Z=Vector((0,0,1))
Mpl=pav.matrix_world @ __import__('mathutils').Matrix.Translation((3.06,0.0,2.83)) @ __import__('mathutils').Matrix.Rotation(-math.radians(14.0),4,'Y')
ctr=Mpl @ Vector((0.06,0.0,0.02))
cd=bpy.data.cameras.new('PCAM'); cd.lens=72; co=bpy.data.objects.new('PCAM',cd); sc.collection.objects.link(co)
co.location=ctr + N*4.6 - T*0.75 + Z*0.28
co.rotation_euler=(ctr-co.location).normalized().to_track_quat('-Z','Y').to_euler(); sc.camera=co
mat=bpy.data.materials.new('CLAYP'); mat.use_nodes=True; bs=mat.node_tree.nodes['Principled BSDF']; bs.inputs['Base Color'].default_value=(0.72,0.70,0.66,1); bs.inputs['Roughness'].default_value=0.85
bpy.context.view_layer.material_override=mat
w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(0.32,0.35,0.40,1); bg.inputs[1].default_value=0.85
ld=bpy.data.lights.new('SUNP','SUN'); ld.energy=3.6; ld.angle=math.radians(2.5); lo=bpy.data.objects.new('SUNP',ld); sc.collection.objects.link(lo)
sun_dir=(N*0.55 - T*0.75 + Z*0.72).normalized(); lo.rotation_euler=(-sun_dir).to_track_quat('-Z','Y').to_euler()
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=28; sc.cycles.use_denoising=True; sc.cycles.max_bounces=3
sc.render.resolution_x=1280; sc.render.resolution_y=820; sc.render.resolution_percentage=100; sc.render.threads_mode='FIXED'; sc.render.threads=2
sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=94; sc.render.filepath=ROOT+'/qa/wm/_wm_plaque_close.jpg'
bpy.ops.render.render(write_still=True); print('PLAQUE_CLOSE_DONE')
