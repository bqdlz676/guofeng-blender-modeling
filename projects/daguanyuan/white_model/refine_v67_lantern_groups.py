# -*- coding: utf-8 -*-
# v67：两组复合挂灯整组换新：
#   `YH_Interior_Lanterns`（怡红院 3 盏，各 214v）→ 3 盏六方宫灯（H 取各盏原高 1.77）；
#   `HangingPalaceLanterns_6`（中轴廊 6 盏，各 460v 双层旧灯）→ 6 盏六方宫灯（H=1.5）。
# 复用 v65 的 build_gongdeng（同目录 refine_v65_gongdeng.py，exec 载入；其 main() 无 236v 目标会直接返回）。
# 适用条件：对象内每盏灯由若干连通域组成；先按连通域 xy 中心 <0.45m 归盏，取每盏世界 bbox 中心 xy 与 zmin/zmax。
import bpy, bmesh, os
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else '/home/user/Doubao/chats/38454122521460994/guofeng-blender-modeling/projects/daguanyuan/white_model'
p65 = os.path.join(HERE, 'refine_v65_gongdeng.py')
if not os.path.exists(p65):
    p65 = '/home/user/Doubao/chats/38454122521460994/guofeng-blender-modeling/projects/daguanyuan/white_model/refine_v65_gongdeng.py'
ns = {'__name__': 'v65lib'}
exec(compile(open(p65).read(), p65, 'exec'), ns)
build_gongdeng = ns['build_gongdeng']

def groups_of(o):
    me = o.data; mw = o.matrix_world; n = len(me.vertices); par = list(range(n))
    def find(a):
        while par[a] != a:
            par[a] = par[par[a]]; a = par[a]
        return a
    for e in me.edges:
        a, b = find(e.vertices[0]), find(e.vertices[1])
        if a != b: par[a] = b
    d = {}
    for i in range(n): d.setdefault(find(i), []).append(i)
    grps = []
    for vs in d.values():
        ws = [mw @ me.vertices[i].co for i in vs]
        bb = [min(p.x for p in ws), max(p.x for p in ws), min(p.y for p in ws), max(p.y for p in ws), min(p.z for p in ws), max(p.z for p in ws)]
        cx = (bb[0] + bb[1]) / 2; cy = (bb[2] + bb[3]) / 2
        hit = None
        for g in grps:
            if abs(cx - (g[0] + g[1]) / 2) < 0.45 and abs(cy - (g[2] + g[3]) / 2) < 0.45:
                hit = g; break
        if hit is None:
            grps.append(bb)
        else:
            hit[0] = min(hit[0], bb[0]); hit[1] = max(hit[1], bb[1]); hit[2] = min(hit[2], bb[2]); hit[3] = max(hit[3], bb[3]); hit[4] = min(hit[4], bb[4]); hit[5] = max(hit[5], bb[5])
    return grps

def main():
    for nm, expect in [('YH_Interior_Lanterns', 3), ('HangingPalaceLanterns_6', 6)]:
        o = bpy.data.objects.get(nm)
        if o is None or o.get('wm_v67'):
            print('V67_SKIP', nm); continue
        mw = o.matrix_world; mwi = mw.inverted()
        grps = groups_of(o)
        print('V67', nm, 'lantern groups', len(grps))
        if len(grps) != expect:
            print('V67_ABORT group count mismatch'); continue
        bm = bmesh.new()
        for bb in grps:
            cx = (bb[0] + bb[1]) / 2; cy = (bb[2] + bb[3]) / 2; zmin = bb[4]; zmax = bb[5]
            H = zmax - zmin
            cl = mwi @ Vector((cx, cy, zmin))
            prev = len(bm.verts)
            build_gongdeng(bm, cl.z, H)
            bm.verts.ensure_lookup_table()
            for idx in range(prev, len(bm.verts)):
                v = bm.verts[idx]
                v.co.x += cl.x; v.co.y += cl.y
            print('   lantern at (%.2f,%.2f) H=%.2f world z %.2f..%.2f' % (cx, cy, H, zmin, zmax))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(o.data); bm.free(); o.data.update()
        o['wm_v67'] = 'gongdeng_group'
        ws = [mw @ v.co for v in o.data.vertices]
        print('   -> v=%d world x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (len(ws), min(p.x for p in ws), max(p.x for p in ws), min(p.y for p in ws), max(p.y for p in ws), min(p.z for p in ws), max(p.z for p in ws)))
    bpy.ops.wm.save_mainfile(); print('V67_SAVED')

main()