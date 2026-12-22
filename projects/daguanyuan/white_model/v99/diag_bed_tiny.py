import bpy
for nm in ['Path_YihongCourtW_Bed_v94','Path_YihongCourtE_Bed_v94','Path_YihongMain_Bed_v94']:
    o=bpy.data.objects[nm]; me=o.data
    ts=[(p.index,round(p.area,9),list(p.vertices)) for p in me.polygons if p.area<1e-6]
    print('TINYF',nm,len(me.polygons),ts[:6])
