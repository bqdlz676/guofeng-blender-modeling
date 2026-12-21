import bpy, math, numpy as np
from mathutils import Matrix, Vector
def wb(o):
    n=len(o.data.vertices); a=np.empty(n*3,dtype=np.float32); o.data.vertices.foreach_get('co',a); a=a.reshape(-1,3)
    m=np.array(o.matrix_world,dtype=np.float32); w=a@m[:3,:3].T+m[:3,3]
    return w.min(0),w.max(0)
def move(nm,dx=0,dy=0,dz=0):
    o=bpy.data.objects.get(nm)
    if not o: print('MISS',nm); return
    o.matrix_world=Matrix.Translation((dx,dy,dz))@o.matrix_world
    print('MOVED',nm,dx,dy,dz)
# 681 JY_MainIn interior layout: clamp all items inside hall walls x[39.06,44.94] y[-5.33,-1.77]
move('JY_MainIn_Screen',-0.50,-0.89,0)
move('JY_MainIn_Couch',2.35,-0.19,0)
move('JY_MainIn_FloorVase',5.47,-0.80,0)
move('JY_MainIn_IncenseStand',0.90,-2.11,0)
move('JY_MainIn_Lantern_0',0.36,0,0)
move('JY_MainIn_Lantern_1',-0.46,-1.30,0)
move('JY_MainIn_Rug',0,-0.25,0)
move('JY_MainIn_TableChairs',0,-0.30,0)
# rotate bookshelf 90deg about z and put in NE corner against east wall
o=bpy.data.objects.get('JY_MainIn_Bookshelf')
if o:
    mn,mx=wb(o); c=Vector(((mn[0]+mx[0])/2,(mn[1]+mx[1])/2,(mn[2]+mx[2])/2))
    target=Vector((44.42,-2.75,c.z))
    M=Matrix.Translation(target)@Matrix.Rotation(math.radians(90),4,'Z')@Matrix.Translation(-c)@o.matrix_world
    o.matrix_world=M
    print('ROT_BOOKSHELF')
# verify all JY_MainIn bounds
for o in sorted(bpy.context.scene.objects,key=lambda x:x.name):
    if o.type=='MESH' and o.name.startswith('JY_MainIn'):
        mn,mx=wb(o)
        print('JYB',o.name,[round(float(v),2) for v in list(mn)+list(mx)])
bpy.ops.wm.save_as_mainfile(filepath='/home/user/Doubao/chats/38454122521460994/blender-daguanyuan/daguanyuan_full_white.blend')
print('V88D_SAVED')
