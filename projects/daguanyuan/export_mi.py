# -*- coding: utf-8 -*-
"""把 daguanyuan.blend 的几何/灯光/相机导出为 Mitsuba 3 所需资源（Blender 仅作建模端）。
输出: mi_export/ply/<mat>.ply  mi_export/scene.json  mi_export/terrain_colors.npy  mi_export/terrain_xy.npy
"""
import bpy, json, os, time
import numpy as np
from mathutils import Vector

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, 'mi_export')
PLY = os.path.join(OUT, 'ply')
os.makedirs(PLY, exist_ok=True)

# 使用贴图的材质（导出时按三角角点拆点以保留 UV 接缝）
TEXTURED = {'plaster', 'plaster_ochre', 'plaster_red', 'wood_dark', 'wood_warm', 'column_red',
            'column_dark', 'floor_wood', 'stone_base', 'pave', 'pave_wet', 'plaque', 'terrain_relief',
            'trunk_bark', 'willow_bark',
            # v9：所有自定义 bitmap 材质必须写入 UV，否则贴图会退化成单色（荷叶/匾额曾因此丢失叶脉与大漆底纹）
            'lotus_v8_deep', 'lotus_v8_sun', 'lotus_v8_old', 'plaque_ziling', 'plaque_huafang',
            'hf_hull_plank', 'hf_deck2', 'embank', 'water', 'silk_red', 'silk_cream'}
SKIP = {'mist_haze'}


def write_ply(path, verts, normals, faces=None, tris=None, uv=None):
    verts = np.ascontiguousarray(verts, dtype=np.float32)
    normals = np.ascontiguousarray(normals, dtype=np.float32)
    nv = verts.shape[0]
    if tris is not None:
        nt = tris.shape[0]
        header = ["ply", "format binary_little_endian 1.0", f"element vertex {nv}",
                  "property float x", "property float y", "property float z",
                  "property float nx", "property float ny", "property float nz"]
        if uv is not None:
            header += ["property float s", "property float t"]
        header += [f"element face {nt}", "property list uchar int vertex_indices", "end_header", ""]
        with open(path, 'wb') as f:
            f.write(("\n".join(header)).encode('ascii'))
            vdata = np.empty((nv, 6 + (2 if uv is not None else 0)), dtype=np.float32)
            vdata[:, 0:3] = verts; vdata[:, 3:6] = normals
            if uv is not None:
                vdata[:, 6:8] = np.ascontiguousarray(uv, dtype=np.float32)
            vdata.tofile(f)
            fdata = np.empty(nt, dtype=[('n', 'u1'), ('a', '<i4'), ('b', '<i4'), ('c', '<i4')])
            fdata['n'] = 3; fdata['a'] = tris[:, 0]; fdata['b'] = tris[:, 1]; fdata['c'] = tris[:, 2]
            fdata.tofile(f)
    else:
        nt = faces.shape[0]
        header = ["ply", "format binary_little_endian 1.0", f"element vertex {nv}",
                  "property float x", "property float y", "property float z",
                  "property float nx", "property float ny", "property float nz",
                  f"element face {nt}", "property list uchar int vertex_indices", "end_header", ""]
        with open(path, 'wb') as f:
            f.write(("\n".join(header)).encode('ascii'))
            vdata = np.empty((nv, 6), dtype=np.float32)
            vdata[:, 0:3] = verts; vdata[:, 3:6] = normals
            vdata.tofile(f)
            fdata = np.empty(nt, dtype=[('n', 'u1'), ('a', '<i4'), ('b', '<i4'), ('c', '<i4')])
            fdata['n'] = 3; fdata['a'] = faces[:, 0]; fdata['b'] = faces[:, 1]; fdata['c'] = faces[:, 2]
            fdata.tofile(f)


def _tri_dtype(n):
    return np.dtype([('a', '<i4'), ('b', '<i4'), ('c', '<i4'), ('d', '<i4')])


def _mat_is_textured(mat):
    """Blender 材质节点里带图像贴图即按带 UV 导出（兼容外部 glTF 高模资产）。"""
    if mat is None:
        return False
    if mat.name in TEXTURED:
        return True
    try:
        if bool(mat.get('mi_uv', False)):
            return True
    except Exception:
        pass
    try:
        if mat.use_nodes and mat.node_tree:
            for nd in mat.node_tree.nodes:
                if nd.type == 'TEX_IMAGE':
                    return True
    except Exception:
        pass
    return False


def export_scene():
    t0 = time.time()
    deps = bpy.context.evaluated_depsgraph_get()
    acc = {}   # mat -> dict(verts=[], normals=[], tris=[], uvs=[], nv=0)
    counts = {}
    terrain_obj = None
    n_font = 0
    for ob in bpy.data.objects:
        if ob.type not in ('MESH', 'FONT'):
            continue
        ev = None
        if ob.type == 'FONT':
            try:
                ev = ob.evaluated_get(deps)
                me = ev.to_mesh()
                n_font += 1
            except Exception as exc:
                print('FONT_SKIP', ob.name, exc)
                continue
        else:
            me = ob.data
        if not me.polygons:
            if ev is not None:
                ev.to_mesh_clear()
            continue
        mats = list(me.materials) if me.materials else []
        mat_names = [m.name if m is not None else 'NONE' for m in mats]
        if not mat_names:
            if ev is not None: ev.to_mesh_clear()
            continue
        M = np.array(ob.matrix_world, dtype=np.float64)
        M3 = M[:3, :3]; T = M[:3, 3]
        nv = len(me.vertices)
        co = np.empty(nv * 3, dtype=np.float32); me.vertices.foreach_get('co', co); co = co.reshape(nv, 3)
        wv = (co.astype(np.float64) @ M3.T + T).astype(np.float32)
        vn = np.empty(nv * 3, dtype=np.float32)
        try:
            me.vertex_normals.foreach_get('vector', vn)
        except Exception:
            me.vertices.foreach_get('normal', vn)
        vn = vn.reshape(nv, 3).astype(np.float64)
        try:
            N3 = np.linalg.inv(M3).T
        except Exception:
            N3 = M3
        wn = (vn @ N3.T)
        ln = np.linalg.norm(wn, axis=1, keepdims=True); ln[ln < 1e-9] = 1.0
        wn = (wn / ln).astype(np.float32)
        me.calc_loop_triangles()
        nt = len(me.loop_triangles)
        if nt == 0:
            if ev is not None: ev.to_mesh_clear()
            continue
        tri_v = np.empty(nt * 3, dtype=np.int32); me.loop_triangles.foreach_get('vertices', tri_v)
        tri_v = tri_v.reshape(nt, 3)
        tri_l = np.empty(nt * 3, dtype=np.int32); me.loop_triangles.foreach_get('loops', tri_l)
        tri_l = tri_l.reshape(nt, 3)
        tri_p = np.empty(nt, dtype=np.int32); me.loop_triangles.foreach_get('polygon_index', tri_p)
        npoly = len(me.polygons)
        poly_m = np.empty(npoly, dtype=np.int32); me.polygons.foreach_get('material_index', poly_m)
        tri_m = poly_m[np.clip(tri_p, 0, npoly - 1)]
        uvl = me.uv_layers.active
        loop_uv = None
        if uvl is not None:
            arr = np.empty(len(me.loops) * 2, dtype=np.float32); uvl.data.foreach_get('uv', arr)
            loop_uv = arr.reshape(-1, 2)
        slots = np.unique(tri_m)
        for si in slots:
            si = int(si)
            matname = mat_names[si] if si < len(mat_names) else mat_names[0]
            if matname in SKIP:
                continue
            sel = (tri_m == si)
            if not sel.any():
                continue
            mat_obj = mats[si] if si < len(mats) else None
            is_tex = _mat_is_textured(mat_obj)
            if matname == 'terrain_relief':
                terrain_obj = ob
            count = counts.setdefault(matname, {'objs': 0, 'tris': 0})
            count['objs'] += 1
            count['tris'] += int(sel.sum())
            bucket = acc.setdefault(matname, {'verts': [], 'normals': [], 'tris': [], 'uvs': [], 'nv': 0, 'has_uv': bool(is_tex)})
            if is_tex:
                # 按三角角点拆点保留 UV 接缝
                sv = tri_v[sel]; sl = tri_l[sel]
                nsel = sv.shape[0]
                base = bucket['nv']
                cv = wv[sv.reshape(-1)]; cn = wn[sv.reshape(-1)]
                if matname == 'terrain_relief':
                    pts = wv[sv].reshape(-1, 3)
                    uvs = np.empty((nsel * 3, 2), dtype=np.float32)
                    uvs[:, 0] = (pts[:, 0] + 100.0) / 200.0
                    uvs[:, 1] = (pts[:, 1] + 110.0) / 220.0
                elif matname in ('water', 'terrain_relief'):
                    pts = wv[sv].reshape(-1, 3)
                    uvs = np.empty((nsel * 3, 2), dtype=np.float32)
                    if matname == 'water':
                        # 世界平面 UV：每 7m 平铺一次法线波谱，避免水面只有平面镜反射
                        uvs[:, 0] = pts[:, 0] / 7.0 + 0.37
                        uvs[:, 1] = pts[:, 1] / 7.0 + 0.11
                    else:
                        uvs[:, 0] = (pts[:, 0] + 100.0) / 200.0
                        uvs[:, 1] = (pts[:, 1] + 110.0) / 220.0
                elif loop_uv is not None:
                    uvs = loop_uv[sl.reshape(-1)].astype(np.float32).copy()
                    # glTF→Blender 导入的 Real* 资产 UV 为 OpenGL 约定；Mitsuba bitmap 垂直方向相反，导出时翻转 V
                    # v9 自制叶片/匾额/驳岸/画舫不叫 Real*，按 Blender UV 原样导出（与 plaster/wood 一致）
                    if ob.name.startswith('Real'):
                        uvs[:, 1] = 1.0 - uvs[:, 1]
                else:
                    uvs = np.zeros((nsel * 3, 2), dtype=np.float32)
                bucket['verts'].append(cv); bucket['normals'].append(cn); bucket['uvs'].append(uvs)
                idx = (np.arange(nsel * 3, dtype=np.int32) + base).reshape(nsel, 3)
                bucket['tris'].append(idx); bucket['nv'] += nsel * 3
            else:
                base = bucket['nv']
                if len(slots) == 1:
                    # 单材质对象共用顶点，保持原有低内存路径
                    bucket['verts'].append(wv); bucket['normals'].append(wn)
                    bucket['tris'].append((tri_v + base).astype(np.int32)); bucket['nv'] += nv
                else:
                    sv = tri_v[sel]
                    used = np.unique(sv)
                    remap = np.full(nv, -1, dtype=np.int32); remap[used] = np.arange(len(used), dtype=np.int32) + base
                    bucket['verts'].append(wv[used]); bucket['normals'].append(wn[used])
                    bucket['tris'].append(remap[sv].astype(np.int32)); bucket['nv'] += len(used)
        if terrain_obj is ob and 'Col' in me.color_attributes:
            ca = me.color_attributes['Col']
            arr = np.empty(len(me.loops) * 4, dtype=np.float32); ca.data.foreach_get('color', arr)
            arr = arr.reshape(-1, 4)
            loops_v = np.empty(len(me.loops), dtype=np.int32); me.loops.foreach_get('vertex_index', loops_v)
            colv = np.zeros((nv, 3), dtype=np.float32); cnt = np.zeros(nv, dtype=np.float32)
            np.add.at(colv, loops_v, arr[:, :3]); np.add.at(cnt, loops_v, 1.0)
            colv /= np.maximum(cnt, 1.0)[:, None]
            np.save(os.path.join(OUT, 'terrain_colors.npy'), colv)
            np.save(os.path.join(OUT, 'terrain_xy.npy'), wv[:, :2].astype(np.float32))
        if ev is not None:
            ev.to_mesh_clear()
            ev = None
    # 写 PLY
    summary = {}
    for matname, b in acc.items():
        if not b['verts']:
            continue
        verts = np.concatenate(b['verts'], axis=0)
        normals = np.concatenate(b['normals'], axis=0)
        tris = np.concatenate(b['tris'], axis=0).astype(np.int32)
        uv = np.concatenate(b['uvs'], axis=0) if b['has_uv'] and b['uvs'] else None
        path = os.path.join(PLY, matname + '.ply')
        write_ply(path, verts, normals, tris=tris, uv=uv)
        summary[matname] = {'objs': counts[matname]['objs'], 'tris': int(tris.shape[0]), 'verts': int(verts.shape[0]), 'uv': uv is not None}
        print('PLY', matname, summary[matname]['tris'], 'tris', summary[matname]['verts'], 'verts', 'uv' if uv is not None else '')
    # 灯光
    lights = []
    for ob in bpy.data.objects:
        if ob.type != 'LIGHT':
            continue
        d = ob.data
        loc = ob.matrix_world.translation
        quat = ob.matrix_world.to_quaternion()
        direction = quat @ Vector((0, 0, -1))
        lights.append({'name': ob.name, 'type': d.type, 'energy': float(d.energy),
                       'color': [float(c) for c in d.color],
                       'loc': [float(v) for v in loc],
                       'dir': [float(v) for v in direction]})
    # 相机
    cams = {}
    for ob in bpy.data.objects:
        if ob.type != 'CAMERA':
            continue
        d = ob.data
        loc = ob.matrix_world.translation.copy()
        fwd = ob.matrix_world.to_quaternion() @ Vector((0, 0, -1))
        tgt = loc + fwd * 10.0
        cams[ob.name] = {'loc': [float(v) for v in loc], 'target': [float(v) for v in tgt],
                         'lens': float(d.lens), 'sensor_width': float(d.sensor_width),
                         'dof_dist': float(d.dof.focus_distance) if d.dof else 0.0,
                         'fstop': float(d.dof.aperture_fstop) if d.dof else 0.0}
    meta = {'materials': summary, 'lights': lights, 'cameras': cams,
            'terrain_has_colors': terrain_obj is not None}
    json.dump(meta, open(os.path.join(OUT, 'scene.json'), 'w'), ensure_ascii=False, indent=1)
    print('EXPORT_DONE %.1fs mats=%d' % (time.time() - t0, len(summary)))


if __name__ == '__main__':
    export_scene()
