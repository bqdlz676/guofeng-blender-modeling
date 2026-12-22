import bpy, json
res=[]
for o in bpy.context.scene.objects:
    if o.name.endswith('_Bed_v94'):
        nm=o.name[:-8]
        p=bpy.data.objects.get(nm)
        if p is None: continue
        if p.get('wm_v99h') or (p.get('wm_route_type') or '').startswith('curved_2col_bluestone') or p.get('wm_route_type')=='curved_3col_bluestone_flagstones_sloped_low_curbs':
            continue
        res.append((nm,len(p.data.vertices),len(p.data.polygons),len(o.data.vertices),len(o.data.polygons)))
print('REMAIN',len(res))
for r in sorted(res,key=lambda x:-x[4]): print('RM',r[0],r[1],r[2],r[3],r[4])
