import bpy, bmesh, time
from mathutils import Vector
t0=time.time(); bpy.context.view_layer.update()
NAMES=['BankPlant_12_-0.9','BankPlant_12_0.9','BankPlant_14_-0.9','BankPlant_14_0.9','BankPlant_16_-0.9','BankPlant_16_0.9','BankPlant_18_-0.9','BankPlant_18_0.9','BankPlant_20_-0.9','BankPlant_20_0.9','BankPlant_22_-0.9','BankPlant_22_0.9','BankPlant_24_-0.9','BankPlant_24_0.9','BankPlant_4_-0.9','BankPlant_4_0.9','RockPlant_10_1.4','RockPlant_12_-1.3','RockPlant_12_1.4','RockPlant_14_-1.3','RockPlant_14_1.4','RockPlant_4_-1.3','RockPlant_4_1.4']
def should_prune(x,y,z):
    if -12.66<=x<=12.66 and -8.05<=y<=13.45 and z>1.86: return True
    if ((-28.90<=x<=-13.0) or (13.0<=x<=28.90)) and -7.76<=y<=13.70 and z>1.155: return True
    return False
for name in NAMES:
    o=bpy.data.objects.get(name)
    if not o: print('MISS',name); continue
    if o.data.users>1: o.data=o.data.copy()
    me=o.data; mw=o.matrix_world; n0=len(me.vertices)
    bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    kill=[]
    for v in bm.verts:
        w=mw @ v.co
        if should_prune(w.x,w.y,w.z): kill.append(v)
    if kill:
        bmesh.ops.delete(bm,geom=kill,context='VERTS'); bm.to_mesh(me); me.update()
        print('FPR',name,len(kill),'->',len(me.vertices),flush=True)
    else:
        print('NOOP',name,flush=True)
    bm.free()
bpy.context.view_layer.update()
bpy.ops.wm.save_mainfile()
print('LOW_PRUNE_SAVED %.1fs'%(time.time()-t0),flush=True)
