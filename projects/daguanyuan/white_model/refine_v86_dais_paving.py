# -*- coding: utf-8 -*-
"""v86 月台铺装：给东西两座低层厅堂前伸月台（厅堂_jiangnan_4/6_Platform 的素面大平板，z≈1.614/1.649）
铺同构方砖，消除“全盛期大宅月台却是一块光板、无砖无缝”的不合理。只做几何，不做旧/不做材质贴图；ClayGrey，标签 wm_v86。
每块砖在平台网格上 9 点（中心+四角内缩+四边中点）向下射线实测必须仍落在同一月台台面高度，自动避让台阶/凹口/边沿；
同时用其他对象 AABB 避让柱础、栏柱等落在月台上的构件。"""
import bpy, bmesh, numpy as np, math, json, sys, os
from mathutils import Vector
from mathutils.bvhtree import BVHTree

DRY = '--dry' in sys.argv
CLAY = None
def _clay():
    global CLAY
    if CLAY is None: CLAY = bpy.data.materials.get('ClayGrey')
    return CLAY

def _remove(o):
    me = o.data if o.type == 'MESH' else None
    bpy.data.objects.remove(o, do_unlink=True)
    if me is not None and me.users == 0:
        bpy.data.meshes.remove(me)

def make_slab(name, cx, cy, dx, dy, top_z, thickness, col):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= dx; v.co.y *= dy; v.co.z *= thickness
    try:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.008, segments=1, profile=0.5, affect='EDGES')
    except Exception:
        pass
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    me.materials.append(_clay())
    ob = bpy.data.objects.new(name, me)
    ob.location = (cx, cy, top_z - thickness * 0.5)
    ob['wm_v86'] = 'dais_apron_paving'
    col.objects.link(ob)
    return ob

def world_tris(obj):
    me = obj.data; nv = len(me.vertices)
    co = np.empty(nv * 3, dtype=np.float32); me.vertices.foreach_get('co', co); co = co.reshape(nv, 3).astype(np.float64)
    mw = np.array(obj.matrix_world); w = co @ mw[:3, :3].T + mw[:3, 3]
    me.calc_loop_triangles(); nt = len(me.loop_triangles)
    tri = np.empty(nt * 3, dtype=np.int32); me.loop_triangles.foreach_get('vertices', tri); tri = tri.reshape(nt, 3)
    return w, tri

def world_bbox(o):
    if o.type != 'MESH' or len(o.data.vertices) == 0: return None
    me = o.data; nv = len(me.vertices)
    co = np.empty(nv * 3, dtype=np.float32); me.vertices.foreach_get('co', co); co = co.reshape(nv, 3).astype(np.float64)
    mw = np.array(o.matrix_world); w = co @ mw[:3, :3].T + mw[:3, 3]
    return w.min(0), w.max(0)

# 配置：平台名、台面网格主区、台面标高、列数/行数、向内收边距
CFG = [
    # 左侧厅堂（厅堂_jiangnan_4）：主月台实测 x[-24.05,-16.95] y[-5.70,-2.00] 顶 z1.614
    dict(tag='L', platform='厅堂_jiangnan_4_Platform', box=(-24.05, -16.95, -5.70, -2.00), plateau=1.614, cols=9, rows=5, inset=0.22),
    # 右侧厅堂（厅堂_jiangnan_6）：主月台实测 x[16.45,24.55] y[-6.65,-2.20] 顶 z1.649
    dict(tag='R', platform='厅堂_jiangnan_6_Platform', box=(16.45, 24.55, -6.65, -2.20), plateau=1.649, cols=10, rows=6, inset=0.22),
]
GAP = 0.018
TOP_RAISE = 0.020
THICK = 0.070

def run():
    bpy.context.view_layer.update()
    col = bpy.data.collections.get('Terrace') or bpy.context.scene.collection
    # 清理旧版本
    removed = 0
    for o in list(bpy.data.objects):
        if o.name.startswith(('PaveDaisL_', 'PaveDaisR_')):
            _remove(o); removed += 1
    # 收集避让物（除平台自身/大地面/围墙/藤蔓总网外，按 AABB 粗筛，再以真实三角面 BVH 精测）
    plat_names = {c['platform'] for c in CFG}
    SKIP_PREFIX = ('Boundary_', 'PaveDaisL_', 'PaveDaisR_')
    SKIP_EXACT = {'Terrain_Main', 'Water_Lake', 'Climbing_Vines'}
    obs_all = []
    for o in bpy.context.scene.objects:
        if o.name in plat_names or o.name.startswith(SKIP_PREFIX) or o.name in SKIP_EXACT: continue
        if o.type != 'MESH' or len(o.data.vertices) == 0: continue
        bb = world_bbox(o)
        if bb is None: continue
        obs_all.append((o.name, o, bb[0], bb[1]))
    report = {}
    for c in CFG:
        plat = bpy.data.objects.get(c['platform'])
        if plat is None:
            print('MISSING_PLATFORM', c['platform']); continue
        w, tri = world_tris(plat)
        bvh = BVHTree.FromPolygons(w.tolist(), tri.tolist(), all_triangles=True)
        bx0, bx1, by0, by1 = c['box']
        obs_bvh = []
        for (nm, o, mn, mx) in obs_all:
            if mx[0] > bx0 - 0.3 and mn[0] < bx1 + 0.3 and mx[1] > by0 - 0.3 and mn[1] < by1 + 0.3 \
               and mx[2] > c['plateau'] - 0.12 and mn[2] < c['plateau'] + 0.9:
                ow, ot = world_tris(o)
                if len(ot):
                    obs_bvh.append((nm, BVHTree.FromPolygons(ow.tolist(), ot.tolist(), all_triangles=True)))
        print('OBS_CAND', c['tag'], [nm for nm, _ in obs_bvh])
        x0, x1, y0, y1 = c['box']; ins = c['inset']
        cols, rows = c['cols'], c['rows']
        pitch_x = ((x1 - ins) - (x0 + ins)) / cols
        pitch_y = ((y1 - ins) - (y0 + ins)) / rows
        tw = pitch_x - GAP; td = pitch_y - GAP
        top_z = c['plateau'] + TOP_RAISE
        made = 0; skipped = []; names = []
        for r in range(rows):
            cy = (y0 + ins) + (r + 0.5) * pitch_y
            for k in range(cols):
                cx = (x0 + ins) + (k + 0.5) * pitch_x
                hx = tw * 0.5 - 0.02; hy = td * 0.5 - 0.02
                # 9 点测平台顶面
                pts = [(cx, cy)]
                for sx in (-1, 0, 1):
                    for sy in (-1, 0, 1):
                        if sx == 0 and sy == 0: continue
                        pts.append((cx + sx * hx, cy + sy * hy))
                ok = True; why = ''
                for (px, py) in pts:
                    h = bvh.ray_cast(Vector((px, py, 5.0)), Vector((0, 0, -1)), 8.0)
                    if h[0] is None or abs(h[0].z - c['plateau']) > 0.006 or h[1].z < 0.9:
                        ok = False; why = 'edge'; break
                if ok:
                    # 避让落在月台上的其他实体：在砖 9 点从台面上方向下打真实三角面，命中且高出新砖面才让位（低于砖顶的 1cm 石尖会被砖体覆平）
                    for (px, py) in pts:
                        for (onm, obvh) in obs_bvh:
                            oh = obvh.ray_cast(Vector((px, py, top_z + 0.10)), Vector((0, 0, -1)), 0.30)
                            if oh[0] is not None and oh[0].z > top_z - 0.004:
                                ok = False; why = 'obs:' + onm; break
                        if not ok: break
                if not ok:
                    skipped.append((r, k, why)); continue
                nm = 'PaveDais%s_R%d_C%02d' % (c['tag'], r, k)
                if not DRY:
                    make_slab(nm, cx, cy, tw, td, top_z, THICK, col)
                names.append((nm, round(cx, 3), round(cy, 3)))
                made += 1
        report[c['tag']] = dict(platform=c['platform'], plateau=c['plateau'], top_z=round(top_z, 3), cols=cols, rows=rows,
                                pitch=[round(pitch_x, 3), round(pitch_y, 3)], tile=[round(tw, 3), round(td, 3)],
                                made=made, skipped=len(skipped), skip_reasons=skipped[:20], first=names[:2], last=names[-2:])
        print('DAIS', c['tag'], json.dumps(report[c['tag']], ensure_ascii=False))
    print('V86_REPORT', json.dumps({'removed_old': removed, 'dry': DRY, 'total_new': sum(r['made'] for r in report.values())}, ensure_ascii=False))
    if not DRY:
        bpy.context.view_layer.update()
        bpy.ops.wm.save_mainfile()
        print('V86_SAVED')

run()
