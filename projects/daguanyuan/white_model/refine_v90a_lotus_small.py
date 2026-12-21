import bpy, random
nob=0; nv=0
for o in bpy.context.scene.objects:
    if not o.name.startswith('V89_Lotus_'): continue
    me=o.data
    if len(me.vertices)==0: continue
    xs=[v.co.x for v in me.vertices]; ys=[v.co.y for v in me.vertices]
    cx=(min(xs)+max(xs))/2; cy=(min(ys)+max(ys))/2
    fac=random.Random(hash(o.name)+77).uniform(0.52,0.62)
    for v in me.vertices:
        v.co.x=cx+(v.co.x-cx)*fac
        v.co.y=cy+(v.co.y-cy)*fac
        v.co.z=v.co.z*0.84
    me.update(); nob+=1; nv+=len(me.vertices)
print('SHRUNK_LOTUS',nob,'verts',nv)
meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
print('V90A_TOTAL',len(meshes),sum(len(o.data.vertices) for o in meshes))
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print('V90A_SAVED')
