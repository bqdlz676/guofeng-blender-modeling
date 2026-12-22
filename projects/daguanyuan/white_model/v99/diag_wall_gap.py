import bpy, numpy as np
o=bpy.data.objects['JY_Wall_E0']; mw=o.matrix_world
co=np.array([(mw@v.co)[:] for v in o.data.vertices])
for y0 in np.arange(-1.0,2.0,0.12):
    m=(co[:,1]>=y0)&(co[:,1]<y0+0.12)&(co[:,2]<4.6)
    if m.sum()==0: print('GAPY',round(y0,2),round(y0+0.12,2))
    else: print('FILY',round(y0,2),int(m.sum()),round(co[m,0].min(),2),round(co[m,0].max(),2),round(co[m,2].min(),2),round(co[m,2].max(),2))
