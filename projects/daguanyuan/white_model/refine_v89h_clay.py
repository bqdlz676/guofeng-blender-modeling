import bpy
CLAY=bpy.data.materials.get('ClayGrey')
changed=0; nonclay=[]
for o in bpy.context.scene.objects:
    if o.type!='MESH': continue
    me=o.data
    if len(me.materials)==1 and me.materials[0]==CLAY: continue
    names=[m.name if m else None for m in me.materials]
    nonclay.append((o.name,names))
    me.materials.clear(); me.materials.append(CLAY)
    for p in me.polygons: p.material_index=0
    changed+=1
print('CLAY_CHANGED',changed,'nonclay_before',len(nonclay))
for x in nonclay[:25]: print('  NC',x)
# rename .001 artifacts in object names
ren=0
for o in list(bpy.context.scene.objects):
    if '.001' in o.name or '.002' in o.name:
        nn=o.name.replace('Roof.001_','RoofEast_').replace('.001','_B').replace('.002','_C')
        if nn!=o.name:
            try: o.name=nn; ren+=1
            except Exception as e: print('RENFAIL',o.name,e)
print('RENAMED',ren)
left=[o.name for o in bpy.context.scene.objects if o.type=='MESH' and not (len(o.data.materials)==1 and o.data.materials[0]==CLAY)]
print('NONCLAY_LEFT',len(left),left[:10])
meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
print('V89H_TOTAL',len(meshes),sum(len(o.data.vertices) for o in meshes),sum(len(o.data.polygons) for o in meshes))
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print('V89H_SAVED')
