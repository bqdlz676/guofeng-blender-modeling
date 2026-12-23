# -*- coding: utf-8 -*-
"""给大观园白模按构件上材质：程序化 Principled 材质，按对象/合并网格岛/树冠树干分面赋材质。
不修改几何；仅改材质槽与面 material_index。"""
import bpy, sys, os, re, json, time, math, collections
import numpy as np
sys.path.insert(0, '/home/user/Doubao/chats/38454122521460994/out_wm')
from mat_rules import classify

DRY = '--dry' in sys.argv
T0 = time.time()

# ---------------- 材质调色板 ----------------
# name: (base_rgb, rough, metallic, spec, noise_scale, variation, bump, emission, emit_strength)
PAL = {
 'roof_tile':      ((0.070,0.100,0.120), 0.40, 0.0, 0.50, 4.0, 0.14, 0.10, None, 0),
 'roof_ridge':     ((0.032,0.046,0.058), 0.52, 0.0, 0.24, 3.0, 0.10, 0.08, None, 0),
 'plaster':        ((0.75,0.72,0.65), 0.88, 0.0, 0.20, 0.6, 0.06, 0.05, None, 0),
 'brick':          ((0.43,0.37,0.30), 0.86, 0.0, 0.20, 3.0, 0.14, 0.18, None, 0),
 'stone_wall':     ((0.43,0.41,0.36), 0.86, 0.0, 0.22, 1.2, 0.12, 0.16, None, 0),
 'stone_base':     ((0.47,0.45,0.40), 0.78, 0.0, 0.26, 1.0, 0.10, 0.12, None, 0),
 'stone_pave':     ((0.27,0.28,0.26), 0.72, 0.0, 0.34, 1.4, 0.16, 0.14, None, 0),
 'path_bed':       ((0.17,0.16,0.13), 0.94, 0.0, 0.12, 0.8, 0.12, 0.10, None, 0),
 'wood_dark':      ((0.135,0.080,0.050), 0.68, 0.0, 0.28, 2.6, 0.18, 0.08, None, 0),
 'wood_warm':      ((0.31,0.185,0.105), 0.62, 0.0, 0.30, 2.4, 0.18, 0.08, None, 0),
 'wood_red':       ((0.245,0.070,0.045), 0.58, 0.0, 0.34, 2.2, 0.16, 0.07, None, 0),
 'column_red':     ((0.36,0.055,0.035), 0.46, 0.0, 0.44, 2.0, 0.12, 0.05, None, 0),
 'gold':           ((0.78,0.53,0.17), 0.30, 0.65, 0.50, 2.0, 0.08, 0.04, None, 0),
 'bronze':         ((0.19,0.155,0.10), 0.44, 0.70, 0.45, 2.0, 0.10, 0.06, None, 0),
 'lantern':        ((0.72,0.30,0.12), 0.55, 0.0, 0.30, 1.2, 0.10, 0.0, (1.0,0.38,0.12), 1.6),
 'paper':          ((0.78,0.70,0.55), 0.90, 0.0, 0.18, 1.5, 0.06, 0.04, None, 0),
 'fabric_red':     ((0.40,0.065,0.05), 0.90, 0.0, 0.18, 3.0, 0.12, 0.06, None, 0),
 'fabric_teal':    ((0.055,0.17,0.18), 0.90, 0.0, 0.18, 3.0, 0.12, 0.06, None, 0),
 'fabric_cream':   ((0.72,0.65,0.50), 0.90, 0.0, 0.18, 3.0, 0.08, 0.06, None, 0),
 'ceramic':        ((0.18,0.34,0.33), 0.25, 0.0, 0.52, 2.0, 0.06, 0.03, None, 0),
 'terrain':        ((0.155,0.215,0.095), 0.96, 0.0, 0.12, 0.08, 0.22, 0.15, None, 0),
 'field':          ((0.27,0.32,0.115), 0.95, 0.0, 0.12, 0.35, 0.22, 0.16, None, 0),
 'tree_leaf':      ((0.085,0.19,0.065), 0.82, 0.0, 0.22, 0.35, 0.26, 0.10, None, 0),
 'tree_bark':      ((0.155,0.10,0.065), 0.93, 0.0, 0.15, 2.0, 0.20, 0.18, None, 0),
 'willow_leaf':    ((0.13,0.235,0.070), 0.82, 0.0, 0.22, 0.35, 0.24, 0.10, None, 0),
 'blossom_pink':   ((0.85,0.46,0.53), 0.72, 0.0, 0.24, 0.5, 0.15, 0.04, None, 0),
 'blossom_white':  ((0.88,0.84,0.76), 0.72, 0.0, 0.24, 0.5, 0.10, 0.04, None, 0),
 'peony':          ((0.62,0.11,0.16), 0.72, 0.0, 0.24, 0.7, 0.14, 0.04, None, 0),
 'flower_yellow':  ((0.86,0.62,0.10), 0.74, 0.0, 0.22, 0.7, 0.12, 0.04, None, 0),
 'bamboo':         ((0.21,0.31,0.095), 0.62, 0.0, 0.30, 0.45, 0.16, 0.08, None, 0),
 'reed':           ((0.31,0.33,0.135), 0.86, 0.0, 0.18, 0.5, 0.18, 0.08, None, 0),
 'lotus_leaf':     ((0.105,0.24,0.095), 0.55, 0.0, 0.46, 0.8, 0.16, 0.08, None, 0),
 'shrub':          ((0.070,0.155,0.055), 0.90, 0.0, 0.16, 0.45, 0.24, 0.10, None, 0),
 'grass':          ((0.12,0.21,0.075), 0.92, 0.0, 0.14, 0.45, 0.22, 0.10, None, 0),
 'rock':           ((0.255,0.245,0.215), 0.90, 0.0, 0.20, 0.6, 0.18, 0.22, None, 0),
 'taihu':          ((0.46,0.45,0.41), 0.80, 0.0, 0.24, 0.8, 0.16, 0.26, None, 0),
 'rock_moss':      ((0.125,0.165,0.085), 0.95, 0.0, 0.14, 0.6, 0.22, 0.20, None, 0),
 'pebble':         ((0.33,0.32,0.28), 0.82, 0.0, 0.24, 2.0, 0.18, 0.16, None, 0),
 'water':          ((0.022,0.070,0.078), 0.065, 0.0, 0.62, 0.35, 0.10, 0.10, None, 0),
 'hay':            ((0.55,0.42,0.16), 0.95, 0.0, 0.12, 0.8, 0.18, 0.16, None, 0),
}

MATS = {}
def get_bsdf(mat):
    return next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')

def set_in(node, names, val):
    for nm in names:
        if nm in node.inputs:
            try:
                node.inputs[nm].default_value = val
                return True
            except Exception:
                pass
    return False

def build_material(key):
    if key in MATS: return MATS[key]
    base, rough, metal, spec, nscale, var, bump, emit, estr = PAL[key]
    mat = bpy.data.materials.new('M_' + key)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = get_bsdf(mat)
    bsdf.inputs['Base Color'].default_value = (*base, 1.0)
    set_in(bsdf, ['Roughness'], rough)
    set_in(bsdf, ['Metallic'], metal)
    set_in(bsdf, ['Specular IOR Level','Specular'], spec)
    set_in(bsdf, ['IOR'], 1.333 if key == 'water' else 1.45)
    if key == 'water':
        set_in(bsdf, ['Coat Weight','Clearcoat'], 0.35)
        set_in(bsdf, ['Coat Roughness','Clearcoat Roughness'], 0.03)
    if emit is not None:
        set_in(bsdf, ['Emission Color','Emission'], (*emit, 1.0))
        set_in(bsdf, ['Emission Strength'], estr)
    # 程序化色彩扰动 + 凹凸
    if var > 0 or bump > 0:
        tc = nt.nodes.new('ShaderNodeTexCoord'); tc.location = (-820, 0)
        noise = nt.nodes.new('ShaderNodeTexNoise'); noise.location = (-600, 60)
        noise.noise_dimensions = '3D'
        noise.inputs['Scale'].default_value = max(nscale, 0.02)
        noise.inputs['Detail'].default_value = 4.0 if key in ('rock','taihu','stone_pave','stone_wall','terrain','tree_bark') else 2.5
        noise.inputs['Roughness'].default_value = 0.58
        nt.links.new(tc.outputs['Object'], noise.inputs['Vector'])
        if var > 0:
            ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.location = (-340, 110)
            lo = [max(0.0, c * (1.0 - var)) for c in base]
            hi = [min(1.0, c * (1.0 + var * 0.85) + 0.008) for c in base]
            ramp.color_ramp.elements[0].position = 0.28
            ramp.color_ramp.elements[0].color = (*lo, 1.0)
            ramp.color_ramp.elements[1].position = 0.72
            ramp.color_ramp.elements[1].color = (*hi, 1.0)
            nt.links.new(noise.outputs['Fac'], ramp.inputs['Fac'])
            nt.links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
        if bump > 0:
            bmp = nt.nodes.new('ShaderNodeBump'); bmp.location = (-330, -180)
            bmp.inputs['Strength'].default_value = bump
            bmp.inputs['Distance'].default_value = 0.035 if key not in ('terrain','rock','taihu') else 0.08
            nt.links.new(noise.outputs['Fac'], bmp.inputs['Height'])
            nt.links.new(bmp.outputs['Normal'], bsdf.inputs['Normal'])
    mat.diffuse_color = (*base, 1.0)  # solid 视口颜色
    mat['wm_material_key'] = key
    MATS[key] = mat
    return mat

# ---------------- 连通岛赋材质（牌坊 / 廊 / 水榭 / 值房） ----------------
def assign_islands(ob, mesh, classifier):
    """classifier(name, stats)->key；返回使用的材质数"""
    t0 = time.time()
    me = mesh
    nv = len(me.vertices); npoly = len(me.polygons); ne = len(me.edges)
    parent = list(range(nv))
    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    ev = np.empty(ne * 2, dtype=np.int32); me.edges.foreach_get('vertices', ev); ev = ev.reshape(-1, 2)
    for a, b in ev.tolist():
        ra = find(a); rb = find(b)
        if ra != rb: parent[ra] = rb
    roots = np.fromiter((find(i) for i in range(nv)), dtype=np.int32, count=nv)
    co = np.empty(nv * 3, dtype=np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    # bounds per root
    urev, inv = np.unique(roots, return_inverse=True)
    n_isl = len(urev)
    vmin = np.full((n_isl, 3), np.inf, dtype=np.float32)
    vmax = np.full((n_isl, 3), -np.inf, dtype=np.float32)
    vcnt = np.zeros(n_isl, dtype=np.int32)
    np.minimum.at(vmin, inv, co)
    np.maximum.at(vmax, inv, co)
    np.add.at(vcnt, inv, 1)
    allmin = co.min(0); allmax = co.max(0)
    keys = []
    for i in range(n_isl):
        stats = {'min': vmin[i], 'max': vmax[i], 'span': vmax[i] - vmin[i], 'vc': int(vcnt[i]),
                 'allmin': allmin, 'allmax': allmax, 'h': float(allmax[2] - allmin[2])}
        keys.append(classifier(ob.name, stats))
    used = []
    for k in keys:
        if k not in used: used.append(k)
    idx = {k:i for i,k in enumerate(used)}
    me.materials.clear()
    for k in used:
        me.materials.append(build_material(k))
    isl_mat = np.fromiter((idx[k] for k in keys), dtype=np.int32, count=n_isl)
    # per-polygon root = root of first loop vertex
    ls = np.empty(npoly, dtype=np.int32); me.polygons.foreach_get('loop_start', ls)
    lv = np.empty(len(me.loops), dtype=np.int32); me.loops.foreach_get('vertex_index', lv)
    poly_root_inv = inv[lv[ls]]
    poly_mat = isl_mat[poly_root_inv].astype(np.int32)
    me.polygons.foreach_set('material_index', poly_mat)
    me.update()
    print(f'  [islands] {ob.name}: {n_isl} islands, {len(used)} mats {used}, {npoly} polys, {time.time()-t0:.1f}s', flush=True)
    return used

def arch_island_classifier(name, s):
    z0 = float(s['allmin'][2]); h = max(float(s['h']), 1e-3)
    zmin = float(s['min'][2]); zmax = float(s['max'][2])
    span = s['span']; vc = s['vc']
    if name == 'Archway_Shengqin':
        # 顶部瓦面 / 脊饰
        if zmin > z0 + 6.3:
            if zmax > z0 + 11.6 and span[0] < 4.5 and span[1] < 1.5:
                return 'roof_ridge'
            return 'roof_tile'
        # 匾额双龙浮雕（4 块 8.8 万顶点巨岛）
        if vc > 20000 and 5.3 < zmin < 5.7 and 5.9 < zmax < 6.3:
            return 'gold'
        # 柱 / 枋 / 斗拱木作
        if zmin > z0 + 1.8:
            if span[2] > 1.5 and span[0] < 2.0 and span[1] < 2.0:
                return 'column_red'
            if span[2] > 0.8 and vc > 300 and zmax < z0 + 5.8:
                return 'column_red'
            return 'wood_red'
        # 基座/抱鼓石/台基
        return 'stone_base'
    # 廊 / 水榭 / 值房 / 服务巷排屋
    if 'WaterDeck' in name:
        if zmin > z0 + 0.60 * h:
            return 'roof_tile'
        if zmax < z0 + 0.12 * h:
            return 'stone_base'
        return 'wood_warm'
    if zmin > z0 + 0.62 * h:
        if zmin > z0 + 0.90 * h and span[0] < 3.0 and span[2] < 0.8:
            return 'roof_ridge'
        return 'roof_tile'
    if zmax < z0 + 0.16 * h:
        return 'stone_base'
    # 中段：大片竖墙 -> 粉墙；细柱枋 -> 朱漆木
    if span[2] > 0.42 * h and (span[0] > 2.0 or span[1] > 2.0) and vc > 120:
        return 'plaster'
    return 'wood_red'

# ---------------- 整树分面：树皮 / 树叶 ----------------
def assign_tree(ob, mesh, leaf_key):
    t0 = time.time()
    me = mesh
    co = np.empty(len(me.vertices)*3, dtype=np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1,3)
    zmin, zmax = float(co[:,2].min()), float(co[:,2].max()); h = max(zmax - zmin, 1e-3)
    # 树干轴心：取最低 8% 高度顶点的 xy 均值
    low = co[co[:,2] <= zmin + 0.08*h]
    cx, cy = float(low[:,0].mean()), float(low[:,1].mean())
    npoly = len(me.polygons)
    ce = np.empty(npoly*3, dtype=np.float32); me.polygons.foreach_get('center', ce); ce = ce.reshape(-1,3)
    zr = (ce[:,2] - zmin) / h
    r = np.hypot(ce[:,0]-cx, ce[:,1]-cy)
    trunk = ((zr < 0.32) & (r < 0.15*h)) | ((zr < 0.50) & (r < 0.055*h))
    me.materials.clear()
    me.materials.append(build_material(leaf_key))
    me.materials.append(build_material('tree_bark'))
    me.polygons.foreach_set('material_index', trunk.astype(np.int32))
    me.update()
    print(f'  [tree] {ob.name}: {npoly} polys trunk={int(trunk.sum())} {time.time()-t0:.1f}s', flush=True)

# ---------------- 主流程 ----------------
obs = [o for o in bpy.data.objects if o.type == 'MESH']
if DRY:
    cnt = collections.Counter()
    for o in obs:
        k = classify(o.name, [c.name for c in o.users_collection])
        if k is None: raise RuntimeError('unclassified '+o.name)
        cnt[k] += 1
    print('DRY RUN counts:', cnt.most_common())
    # 共享网格跨类别检查
    bymesh = collections.defaultdict(set)
    for o in obs:
        k = classify(o.name, [c.name for c in o.users_collection])
        bymesh[o.data.name].add(k)
    multi = {m:ks for m,ks in bymesh.items() if len(ks)>1}
    print('shared meshes with >1 category:', len(multi), list(multi.items())[:20])
    sys.exit(0)

# 1) 按对象类别分组
obj_key = {}
for o in obs:
    k = classify(o.name, [c.name for c in o.users_collection])
    if k is None: raise RuntimeError('unclassified '+o.name)
    obj_key[o.name] = k

# 2) 按 mesh datablock 处理：同 mesh 同类直接 DATA 赋材质；异类则 DATA 默认+OBJECT 覆盖
mesh_users = collections.defaultdict(list)
for o in obs: mesh_users[o.data.name].append(o)

# 预创建材质
for k in PAL: build_material(k)
# 校验所有常规 key 都有材质
_missing = {classify(o.name,[c.name for c in o.users_collection]) for o in obs} - set(PAL) - {'tree_split','willow_leaf','archway_special','arch_split'}
if _missing: raise RuntimeError('missing PAL keys: '+str(_missing))

stats = collections.Counter()
special_done = set()
for mname, users in mesh_users.items():
    me = users[0].data
    keys = {obj_key[o.name] for o in users}
    # 特殊处理（网格级多材质）
    first_key = obj_key[users[0].name]
    if first_key in ('tree_split','willow_leaf','archway_special','arch_split') or any(k in ('tree_split','willow_leaf','archway_special','arch_split') for k in keys):
        k0 = next(k for k in keys if k in ('tree_split','willow_leaf','archway_special','arch_split'))
        if mname in special_done: continue
        special_done.add(mname)
        if k0 in ('tree_split','willow_leaf'):
            leaf_default = 'willow_leaf' if any(obj_key[o.name]=='willow_leaf' for o in users) and all(obj_key[o.name]=='willow_leaf' for o in users) else 'tree_leaf'
            assign_tree(users[0], me, leaf_default)
            used = [leaf_default,'tree_bark']
            for o in users:
                target = 'willow_leaf' if obj_key[o.name]=='willow_leaf' else 'tree_leaf'
                if target != leaf_default:
                    for s_ in o.material_slots: s_.link = 'DATA'
                    o.material_slots[0].link = 'OBJECT'
                    o.material_slots[0].material = MATS[target]
                    o['wm_material_slot'] = target + ',tree_bark'
                else:
                    for s_ in o.material_slots: s_.link = 'DATA'
                    o['wm_material_slot'] = ','.join(used)
            stats[k0] += len(users)
            continue
        elif k0 == 'archway_special':
            used = assign_islands(users[0], me, arch_island_classifier)
        else:
            used = assign_islands(users[0], me, arch_island_classifier)
        # 特殊网格：对象槽全部 DATA 链接（共享同一多材质）
        for o in users:
            for s in o.material_slots:
                s.link = 'DATA'
            o['wm_material_slot'] = ','.join(used)
        stats[k0] += len(users)
        continue
    # 常规：选主类别
    main_key = collections.Counter(obj_key[o.name] for o in users).most_common(1)[0][0]
    me.materials.clear()
    me.materials.append(MATS[main_key])
    for o in users:
        k = obj_key[o.name]
        s = o.material_slots[0]
        if k == main_key:
            s.link = 'DATA'
        else:
            s.link = 'OBJECT'
            s.material = MATS[k]
        o['wm_material_slot'] = MATS[k].name
        stats[k] += 1

# 场景标记
sc = bpy.context.scene
sc['wm_stage'] = 'material_v1'
sc['wm_materials_objects'] = len(obs)
sc['wm_materials_palette'] = len(PAL)
print('DONE objects', len(obs), 'materials', len(bpy.data.materials), 'elapsed', round(time.time()-T0,1))
print('STATS', stats.most_common())
# 保存
bpy.ops.wm.save_mainfile()
print('SAVED', bpy.data.filepath)
