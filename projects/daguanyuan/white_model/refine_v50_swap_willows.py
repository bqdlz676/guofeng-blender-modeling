# -*- coding: utf-8 -*-
# v50：把 21 棵“铁丝柳”（extend_full_garden_spatial.build_willow 生成的 v=5086 线框柳：光杆+细线垂丝+针状小叶，
# 近距离/背景像天线和悬空线帘）替换为场景里已有的成品垂柳网格 MASTER_tree_small_02（同 DC_WillowTree 用的那棵）。
# 为什么：同一场景里已有 43 万顶点的成品柳树，没必要留 5 千顶点的脚本线框柳；所有实例共享 1 份网格数据，
# 渲染 LOD 阶段按组一起减面一次，内存不涨。
# 适用条件：仅替换名字含 'Willow' 且网格顶点数==5086 的网格对象（Shore_Willow_/Shore_WillowB_/CY_Willow/V27_Willow_*），
# 不动 Shore_WillowRock_/Shore_WillowGrass_ 等伴生石草。
import bpy, math, random
from mathutils import Vector
MASTER = bpy.data.objects['Tree_08'].data            # MASTER_tree_small_02
xs=[v.co.x for v in MASTER.vertices]; ys=[v.co.y for v in MASTER.vertices]; zs=[v.co.z for v in MASTER.vertices]
NH = max(zs)-min(zs); NZ0 = min(zs); NCX=(max(xs)+min(xs))/2; NCY=(max(ys)+min(ys))/2
print('V50_MASTER h=%.2f z0=%.2f cx=%.2f cy=%.2f v=%d'%(NH,NZ0,NCX,NCY,len(MASTER.vertices)))
targets=[o for o in bpy.data.objects if o.type=='MESH' and 'Willow' in o.name and len(o.data.vertices)==5086]
print('V50_TARGETS', len(targets))
rng=random.Random(5001)
for o in targets:
    onm=o.name
    bb=[o.matrix_world @ Vector(c) for c in o.bound_box]
    xmin=min(p.x for p in bb); xmax=max(p.x for p in bb); ymin=min(p.y for p in bb); ymax=max(p.y for p in bb)
    zmin=min(p.z for p in bb); zmax=max(p.z for p in bb)
    cx=(xmin+xmax)/2; cy=(ymin+ymax)/2
    want=min(8.4, max(6.0, zmax-0.1))                # 目标树高 6~8.4m，与原线框柳同高不突兀
    s=round(want/NH, 2)
    col=o.users_collection[0]
    nm='CY_WillowHi' if onm.startswith('CY_Willow') else onm.replace('Willow','WillowHi')
    th=rng.uniform(0,6.28)
    nb=bpy.data.objects.new(nm, MASTER); col.objects.link(nb)
    nb.rotation_euler=(0,0,th); nb.scale=(s,s,s)
    ox = NCX*math.cos(th) - NCY*math.sin(th); oy = NCX*math.sin(th) + NCY*math.cos(th)
    nb.location=(cx - ox*s, cy - oy*s, zmin - NZ0*s)
    bpy.data.objects.remove(o, do_unlink=True)
    print('V50_SWAP %-20s -> %-22s at(%.1f,%.1f) h%.1f s%.2f'%(onm,nm,cx,cy,want,s))
bpy.ops.outliner.orphans_purge(do_recursive=True)
left=[o.name for o in bpy.data.objects if o.type=='MESH' and o.data and len(o.data.vertices)==5086]
print('V50_LEFT_CRUDE', left)
bpy.ops.wm.save_mainfile(); print('V50_SAVED')
