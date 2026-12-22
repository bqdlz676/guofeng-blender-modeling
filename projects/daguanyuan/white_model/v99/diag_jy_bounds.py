import bpy, numpy as np
for nm in ['JY_Path_EastLink','JY_Wall_E0']:
    o=bpy.data.objects[nm]; me=o.data
    co=np.array([v.co[:] for v in me.vertices])
    print('BOUNDS',nm,'v',len(co),'min',np.round(co.min(0),2),'max',np.round(co.max(0),2))
    if nm=='JY_Path_EastLink':
        for y0 in np.arange(-11,2,1.0):
            m=(co[:,1]>=y0)&(co[:,1]<y0+1.0)
            if m.sum(): print('SLICE_Y',round(y0,1),'x',round(co[m,0].min(),2),round(co[m,0].max(),2),'z',round(co[m,2].min(),2),round(co[m,2].max(),2))
        for x0 in np.arange(41,49,1.0):
            m=(co[:,0]>=x0)&(co[:,0]<x0+1.0)
            if m.sum(): print('SLICE_X',round(x0,1),'y',round(co[m,1].min(),2),round(co[m,1].max(),2),'z',round(co[m,2].min(),2),round(co[m,2].max(),2))
    else:
        for y0 in np.arange(-8,2,1.0):
            m=(co[:,1]>=y0)&(co[:,1]<y0+1.0)
            if m.sum(): print('WALL_Y',round(y0,1),'x',round(co[m,0].min(),2),round(co[m,0].max(),2),'z',round(co[m,2].min(),2),round(co[m,2].max(),2))
