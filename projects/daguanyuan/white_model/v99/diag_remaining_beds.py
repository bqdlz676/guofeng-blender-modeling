import bpy, numpy as np
rows=[]
for o in bpy.context.scene.objects:
    if o.type=='MESH' and o.name.endswith('_Bed_v94'):
        top=o.name[:-8]
        t=bpy.data.objects.get(top)
        co=np.array([v.co[:] for v in o.data.vertices]) if len(o.data.vertices) else np.zeros((1,3))
        tv=len(t.data.vertices) if t and t.type=='MESH' else -1
        tf=len(t.data.polygons) if t and t.type=='MESH' else -1
        rows.append((tv,top,tf,len(o.data.vertices),len(o.data.polygons),tuple(np.round(co.min(0),1)),tuple(np.round(co.max(0),1))))
rows.sort()
for r in rows: print('REMBED',r[0],r[1],r[2],r[3],r[4],r[5],r[6])
print('REMTOTAL',len(rows))
