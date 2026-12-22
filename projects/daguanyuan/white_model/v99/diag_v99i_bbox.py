import bpy, numpy as np
for nm in ['Path_EntrySouth','Path_EntrySouth_Bed_v94','Path_EntryNorth','Path_EntryNorth_Bed_v94']:
    o=bpy.data.objects[nm]; co=np.array([v.co[:] for v in o.data.vertices]); print('IB',nm,len(o.data.vertices),len(o.data.polygons),np.round(co.min(0),2).tolist(),np.round(co.max(0),2).tolist(),o.get('wm_v99i'),o.get('wm_route_type'))
