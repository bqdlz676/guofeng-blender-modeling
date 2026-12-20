# -*- coding: utf-8 -*-
"""v45 清单11/65：为 Pv* 脚本新件做真实面法线盒式投影 UV（替换 v40 全零占位 UVMap），
按面法线主轴平面投影、统一 0.5 米/UV 比例；保留源资产原 UV 不触碰。"""
import bpy,math,time
T0=time.time(); n_obj=0; n_loop=0
for o in bpy.data.objects:
    if o.type!='MESH' or not len(o.data.vertices) or not o.name.startswith('Pv'): continue
    me=o.data
    if len(me.uv_layers)==0: me.uv_layers.new(name='UVMap')
    uv=me.uv_layers.active.data
    verts=me.vertices; loops=me.loops
    for p in me.polygons:
        n=p.normal; ax,ay,az=abs(n.x),abs(n.y),abs(n.z)
        if az>=ax and az>=ay: ua,va=0,1
        elif ax>=ay and ax>=az: ua,va=1,2
        else: ua,va=0,2
        for li in p.loop_indices:
            co=verts[loops[li].vertex_index].co
            uv[li].uv=(co[ua]*0.5,co[va]*0.5)
            n_loop+=1
    n_obj+=1
print('V45_UV_OBJS',n_obj,'loops',n_loop,'sec',round(time.time()-T0,1),flush=True)
bpy.ops.wm.save_mainfile()
