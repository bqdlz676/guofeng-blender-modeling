# -*- coding: utf-8 -*-
"""宁荣二府程序化材质：与主大观园材质同一套调色板（颜色/粗糙/凹凸/发光）。"""
import bpy

PAL = {
 'roof_tile':      ((0.070,0.100,0.120), 0.40, 0.0, 0.50, 4.0, 0.14, 0.10, None, 0),
 'roof_ridge':     ((0.032,0.046,0.058), 0.52, 0.0, 0.24, 3.0, 0.10, 0.08, None, 0),
 'plaster':        ((0.66,0.63,0.56), 0.88, 0.0, 0.20, 0.6, 0.06, 0.05, None, 0),
 'brick':          ((0.43,0.37,0.30), 0.86, 0.0, 0.20, 3.0, 0.14, 0.18, None, 0),
 'stone_wall':     ((0.41,0.39,0.34), 0.86, 0.0, 0.22, 1.2, 0.12, 0.16, None, 0),
 'stone_base':     ((0.44,0.42,0.37), 0.78, 0.0, 0.26, 1.0, 0.10, 0.12, None, 0),
 'stone_pave':     ((0.27,0.28,0.26), 0.72, 0.0, 0.34, 1.4, 0.16, 0.14, None, 0),
 'wood_dark':      ((0.135,0.080,0.050), 0.68, 0.0, 0.28, 2.6, 0.18, 0.08, None, 0),
 'wood_warm':      ((0.31,0.185,0.105), 0.62, 0.0, 0.30, 2.4, 0.18, 0.08, None, 0),
 'wood_red':       ((0.245,0.070,0.045), 0.58, 0.0, 0.34, 2.2, 0.16, 0.07, None, 0),
 'column_red':     ((0.36,0.055,0.035), 0.46, 0.0, 0.44, 2.0, 0.12, 0.05, None, 0),
 'gold':           ((0.78,0.53,0.17), 0.30, 0.65, 0.50, 2.0, 0.08, 0.04, None, 0),
 'lantern':        ((0.72,0.30,0.12), 0.55, 0.0, 0.30, 1.2, 0.10, 0.0, (1.0,0.38,0.12), 1.3),
 'paper':          ((0.78,0.70,0.55), 0.90, 0.0, 0.18, 1.5, 0.06, 0.04, None, 0),
 'paper_lit':      ((0.82,0.70,0.48), 0.84, 0.0, 0.20, 1.2, 0.08, 0.04, (1.0,0.62,0.30), 0.55),
 'fabric_red':     ((0.40,0.065,0.05), 0.90, 0.0, 0.18, 3.0, 0.12, 0.06, None, 0),
 'fabric_teal':    ((0.055,0.17,0.18), 0.90, 0.0, 0.18, 3.0, 0.12, 0.06, None, 0),
 'fabric_cream':   ((0.72,0.65,0.50), 0.90, 0.0, 0.18, 3.0, 0.08, 0.06, None, 0),
 'ceramic':        ((0.18,0.34,0.33), 0.25, 0.0, 0.52, 2.0, 0.06, 0.03, None, 0),
 'terrain':        ((0.155,0.215,0.095), 0.96, 0.0, 0.12, 0.08, 0.22, 0.15, None, 0),
 'tree_leaf':      ((0.085,0.19,0.065), 0.82, 0.0, 0.22, 0.35, 0.26, 0.10, None, 0),
 'tree_leaf_l':    ((0.135,0.26,0.08), 0.82, 0.0, 0.22, 0.35, 0.24, 0.10, None, 0),
 'tree_bark':      ((0.155,0.10,0.065), 0.93, 0.0, 0.15, 2.0, 0.20, 0.18, None, 0),
 'willow_leaf':    ((0.13,0.235,0.070), 0.82, 0.0, 0.22, 0.35, 0.24, 0.10, None, 0),
 'blossom_pink':   ((0.85,0.46,0.53), 0.72, 0.0, 0.24, 0.5, 0.15, 0.04, None, 0),
 'blossom_white':  ((0.88,0.84,0.76), 0.72, 0.0, 0.24, 0.5, 0.10, 0.04, None, 0),
 'peony':          ((0.62,0.11,0.16), 0.72, 0.0, 0.24, 0.7, 0.14, 0.04, None, 0),
 'bamboo':         ((0.21,0.31,0.095), 0.62, 0.0, 0.30, 0.45, 0.16, 0.08, None, 0),
 'reed':           ((0.31,0.33,0.135), 0.86, 0.0, 0.18, 0.5, 0.18, 0.08, None, 0),
 'lotus_leaf':     ((0.105,0.24,0.095), 0.55, 0.0, 0.46, 0.8, 0.16, 0.08, None, 0),
 'shrub':          ((0.070,0.155,0.055), 0.90, 0.0, 0.16, 0.45, 0.24, 0.10, None, 0),
 'grass':          ((0.12,0.21,0.075), 0.92, 0.0, 0.14, 0.45, 0.22, 0.10, None, 0),
 'rock':           ((0.235,0.225,0.195), 0.92, 0.0, 0.18, 0.6, 0.20, 0.26, None, 0),
 'rock_moss':      ((0.125,0.165,0.085), 0.95, 0.0, 0.14, 0.6, 0.22, 0.20, None, 0),
 'water':          ((0.022,0.070,0.078), 0.065, 0.0, 0.62, 0.35, 0.10, 0.10, None, 0),
}

def _set(node, names, val):
    for nm in names:
        if nm in node.inputs:
            try:
                node.inputs[nm].default_value = val
                return True
            except Exception:
                pass
    return False

def build_all():
    mats = {}
    for key, (base, rough, metal, spec, nscale, var, bump, emit, estr) in PAL.items():
        mat = bpy.data.materials.new('M_' + key)
        mat.use_nodes = True
        nt = mat.node_tree
        bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
        bsdf.inputs['Base Color'].default_value = (*base, 1.0)
        _set(bsdf, ['Roughness'], rough)
        _set(bsdf, ['Metallic'], metal)
        _set(bsdf, ['Specular IOR Level', 'Specular'], spec)
        _set(bsdf, ['IOR'], 1.333 if key == 'water' else 1.45)
        if key == 'water':
            _set(bsdf, ['Coat Weight', 'Clearcoat'], 0.35)
            _set(bsdf, ['Coat Roughness', 'Clearcoat Roughness'], 0.03)
        if emit is not None:
            _set(bsdf, ['Emission Color', 'Emission'], (*emit, 1.0))
            _set(bsdf, ['Emission Strength'], estr)
        if var > 0 or bump > 0:
            tc = nt.nodes.new('ShaderNodeTexCoord'); tc.location = (-820, 0)
            noise = nt.nodes.new('ShaderNodeTexNoise'); noise.location = (-600, 60)
            noise.noise_dimensions = '3D'
            noise.inputs['Scale'].default_value = max(nscale, 0.02)
            noise.inputs['Detail'].default_value = 4.0 if key in ('rock', 'stone_pave', 'stone_wall', 'terrain', 'tree_bark') else 2.5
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
                bmp.inputs['Distance'].default_value = 0.035 if key not in ('terrain', 'rock') else 0.08
                nt.links.new(noise.outputs['Fac'], bmp.inputs['Height'])
                nt.links.new(bmp.outputs['Normal'], bsdf.inputs['Normal'])
        mat.diffuse_color = (*base, 1.0)
        mat['wm_material_key'] = key
        mats[key] = mat
    return mats
