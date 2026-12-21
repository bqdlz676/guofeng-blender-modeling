"""v86b: 削净低层两厅堂台基/踏步/月台包络内的岸边叠石侵入体。
方法：对与平台 AABB（外扩 4~6cm）相交的叠石，逐顶点世界坐标判断，
删除所有含包络内顶点的面并清理孤立边点；只去掉伸进台基的部分，切边紧贴台基壁，
不移动、不删除整块叠石，也不做旧。相比 Boolean：这些叠石有非流形/自交壳体，
EXACT/FLOAT 布尔会卡死或吐出越界碎片，bmesh 顶点级裁剪 O(n) 且结果可验证。
运行: blender -b daguanyuan_full_white.blend --python trim_front_rockery_v86.py [-- --dry]
"""
import bpy, sys, time, bmesh, numpy as np
from mathutils import Vector
try: sys.stdout.reconfigure(line_buffering=True)
except Exception: pass
DRY = '--dry' in sys.argv
PLATS = ['厅堂_jiangnan_4_Platform', '厅堂_jiangnan_6_Platform']
ROCK_KEYS = ('BankRockery', 'TierRockery', 'Rock_', 'Boulder', 'Taihu', 'PebbleShoal')
PLANT_KEYS = ('Plant', 'Tree', 'Shrub', 'Grass', 'Flower', 'Vine', 'Reed', 'Lotus', 'Leaf', 'Bamboo')
def obj_bbox(o):
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return (min(v.x for v in bb), max(v.x for v in bb), min(v.y for v in bb), max(v.y for v in bb), min(v.z for v in bb), max(v.z for v in bb))
def vsize(o):
    me = o.data
    return len(me.vertices), len(me.polygons)
def face_count_fast(o):
    return len(o.data.polygons)
scene = bpy.context.scene
# 记录目标与包络
jobs = {}
boxes = {}
for pn in PLATS:
    plat = bpy.data.objects.get(pn)
    if plat is None: print('MISSING_PLAT', pn); continue
    x0, x1, y0, y1, z0, z1 = obj_bbox(plat)
    box = (x0 - 0.04, x1 + 0.04, y0 - 0.07, y1 + 0.04, 0.30, max(6.0, z1 + 2.0))
    boxes[pn] = box
    print('PLAT_BOX', pn, [round(v, 3) for v in box])
    for o in scene.objects:
        if o.type != 'MESH' or o.name == pn: continue
        nm = o.name
        if not any(k in nm for k in ROCK_KEYS) or any(k in nm for k in PLANT_KEYS): continue
        b = obj_bbox(o)
        if b[1] <= box[0] or b[0] >= box[1] or b[3] <= box[2] or b[2] >= box[3] or b[5] <= box[4] or b[4] >= box[5]: continue
        jobs.setdefault(nm, []).append((pn, box))
print('TARGET_OBJECTS', len(jobs), sorted(jobs))
trimmed = 0
for nm in sorted(jobs):
    o = bpy.data.objects.get(nm)
    if o is None: continue
    # 多个平台包络合并使用（本区两厅堂互不重叠，但保守合并）
    bx0 = min(b[0] for _, b in jobs[nm]); bx1 = max(b[1] for _, b in jobs[nm])
    by0 = min(b[2] for _, b in jobs[nm]); by1 = max(b[3] for _, b in jobs[nm])
    bz0 = min(b[4] for _, b in jobs[nm]); bz1 = max(b[5] for _, b in jobs[nm])
    me = o.data; mw = o.matrix_world
    # 世界坐标测试
    t0 = time.time()
    bm = bmesh.new(); bm.from_mesh(me)
    inside_v = set()
    for v in bm.verts:
        p = mw @ v.co
        if bx0 < p.x < bx1 and by0 < p.y < by1 and bz0 < p.z < bz1:
            inside_v.add(v.index)
    bad = [f for f in bm.faces if any(v.index in inside_v for v in f.verts)]
    nbad = len(bad); nv0 = len(bm.verts); nf0 = len(bm.faces)
    if nbad == 0:
        bm.free(); print('NOOP', nm); continue
    if DRY:
        bm.free(); print('WOULD_TRIM', nm, 'verts_in', len(inside_v), 'faces_del', nbad, '/', nf0); continue
    if me.users > 1: me = me.copy(); o.data = me
    bmesh.ops.delete(bm, geom=bad, context='FACES')
    loose = [v for v in bm.verts if not v.link_faces]
    if loose: bmesh.ops.delete(bm, geom=loose, context='VERTS')
    bm.to_mesh(me); bm.free(); me.update()
    o['wm_v86'] = 'front_rockery_trim'
    o['wm_v86_trimmed_by'] = jobs[nm][0][0]
    trimmed += 1
    bb1 = obj_bbox(o)
    print('TRIMMED', nm, f'v {nv0}->{len(me.vertices)} f {nf0}->{len(me.polygons)}', 'del_f', nbad, 'bbox_y', round(jobs[nm][0][1][2],2), round(bb1[2],2), round(bb1[3],2), 'x', round(bb1[0],2), round(bb1[1],2), 'zmax', round(bb1[5],2), 'sec', round(time.time()-t0,2))
print('TRIM_REPORT', {'trimmed': trimmed, 'dry': DRY})
if trimmed and not DRY:
    bpy.ops.wm.save_mainfile(); print('V86B_SAVED')
