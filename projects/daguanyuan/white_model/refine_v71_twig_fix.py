import bpy
from mathutils import Vector
objs = [o for o in bpy.data.objects if o.type=='MESH' and o.get('wm_v62')]
done = 0
for o in objs:
    me = o.data; mw = o.matrix_world; mwi = mw.inverted(); n = len(me.vertices); par = list(range(n))
    def find(a):
        while par[a] != a:
            par[a] = par[par[a]]; a = par[a]
        return a
    for e in me.edges:
        a, b = find(e.vertices[0]), find(e.vertices[1])
        if a != b: par[a] = b
    d = {}
    for i in range(n): d.setdefault(find(i), []).append(i)
    twig_vs = []; zmin_other = 1e9
    for vs in d.values():
        ws = [mw @ me.vertices[i].co for i in vs]
        z0 = min(p.z for p in ws); z1 = max(p.z for p in ws)
        if len(vs) == 8 and (z1 - z0) < 0.25 and 0.9 < z0 < 1.6 and z1 < 1.7:
            twig_vs.extend(vs)
        else:
            zmin_other = min(zmin_other, z0)
    if len(twig_vs) != 32:
        print('SKIP', o.name, len(twig_vs)); continue
    # 世界 z 平移量 = 该件家具落地标高（世界），转到局部 z 增量
    p0 = mwi @ Vector((o.location.x, o.location.y, 0.0)) if False else None
    for i in twig_vs:
        v = me.vertices[i]
        w = mw @ v.co
        w2 = Vector((w.x, w.y, w.z + zmin_other))
        v.co = mwi @ w2
    me.update(); o['wm_v71'] = 'twig_fix'
    ws = [mw @ v.co for v in me.vertices]
    print('FIX %-30s z now %.3f..%.3f' % (o.name[:30], min(p.z for p in ws), max(p.z for p in ws)))
    done += 1
print('V71_FIXED', done)
bpy.ops.wm.save_mainfile(); print('V71_SAVED')
