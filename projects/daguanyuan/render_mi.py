# -*- coding: utf-8 -*-
"""Mitsuba 3 渲染器（Blender 仅用于建模）：读取 mi_export 资源，CPU 路径追踪 + 体积雾 + 天光。
用法: python3 render_mi.py --cams Cam_Aerial,Cam_Qinfang --res 960x540 --spp 24 --out renders/mi_preview [--fog 1]
"""
import os, sys, json, time, argparse, math
import numpy as np
import mitsuba as mi

ROOT = os.path.dirname(os.path.abspath(__file__))
EXPORT = os.path.join(ROOT, 'mi_export')

mi.set_variant(os.environ.get('MI_VARIANT', 'scalar_rgb'))

TEX = os.path.join(EXPORT, 'tex')
# 材质表：('diffuse', rgb) / ('plastic', rgb, alpha) / ('tex', filename, alpha|None) /
#         ('conductor', mat, alpha) / ('emit', rgb, rgb, strength) / ('water', ior, alpha)
PALETTE = {
    # ---------- 建筑：日光下的真实反照率，釉面瓦/湿石/朱漆带粗糙高光 ----------
    'roof_slate': ('diffuse', (0.060, 0.100, 0.140)),      # 青灰筒瓦，微雨湿釉光
    'roof_ridge': ('diffuse', (0.035, 0.055, 0.075)),
    'roof_rib': ('diffuse', (0.145, 0.195, 0.255)),         # 筒瓦垄，略亮以读出瓦行
    'thatch': ('diffuse', (0.38, 0.30, 0.17)),
    'bark_roof': ('diffuse', (0.22, 0.18, 0.13)),
    'stone_wall': ('diffuse', (0.40, 0.385, 0.335)),
    'rock_taihu': ('diffuse', (0.20, 0.195, 0.175)),
    'rock_moss': ('diffuse', (0.085, 0.135, 0.065)),
    'rock_dark': ('diffuse', (0.085, 0.095, 0.090)),
    'gold': ('plastic', (0.82, 0.56, 0.20), 0.24),
    'plaque_gold': ('plastic', (0.76, 0.52, 0.18), 0.28),  # v9 改实体鎏金，不再自发光成灯牌
    'paper_lit': ('emit', (0.54, 0.44, 0.30), (1.0, 0.60, 0.34), 0.12),
    'paper_dim': ('emit', (0.45, 0.37, 0.27), (1.0, 0.56, 0.32), 0.065),
    'lantern_red': ('emit', (0.40, 0.045, 0.020), (1.0, 0.16, 0.050), 0.38),
    'lantern_amber': ('emit', (0.55, 0.30, 0.10), (1.0, 0.40, 0.10), 0.34),
    'firefly': ('emit', (1.0, 0.6, 0.22), (1.0, 0.55, 0.16), 1.15),
    'fabric_red': ('diffuse', (0.42, 0.075, 0.055)),
    'fabric_teal': ('diffuse', (0.055, 0.19, 0.19)),
    'fabric_cream': ('diffuse', (0.68, 0.61, 0.46)),
    'door_red': ('diffuse', (0.42, 0.075, 0.040)),
    'ceramic': ('diffuse', (0.20, 0.34, 0.32)),
    # 外部专业高模资产（Poly Haven CC0，真实树皮/叶片/苔石贴图，提亮副本见 prep_real_tex.py）
    'island_tree_01': ('tex', 'real/island_tree_01_diff_lit.jpg', None),
    'island_tree_01_leaves': ('cutout', 'real/island_tree_01_leaves_cut.png', 'real/island_tree_01_leaves_alpha.png'),
    'island_tree_01_branches': ('tex', 'real/island_tree_01_branches_diff_lit.jpg', None),
    'island_tree_02': ('tex', 'real/island_tree_02_diff_lit.jpg', None),
    'island_tree_02_leaves': ('cutout', 'real/island_tree_02_leaves_cut.png', 'real/island_tree_02_leaves_alpha.png'),
    'island_tree_02_branches': ('tex', 'real/island_tree_02_branches_diff_lit.jpg', None),
    'island_tree_03': ('tex', 'real/island_tree_03_diff_lit.jpg', None),
    'island_tree_03_leaves': ('cutout', 'real/island_tree_03_leaves_cut.png', 'real/island_tree_03_leaves_alpha.png'),
    'island_tree_03_branches': ('tex', 'real/island_tree_03_branches_diff_lit.jpg', None),
    'tree_small_02_trunk': ('tex', 'real/tree_small_02_diff_lit.jpg', None),
    'tree_small_02_leaves': ('cutout', 'real/tree_small_02_leaves_cut.png', 'real/tree_small_02_leaves_alpha.png'),
    'tree_small_02_branches': ('tex', 'real/tree_small_02_branch_diff_lit.jpg', None),
    'shrub_01': ('tex', 'real/shrub_01_diff_lit.jpg', None),
    'shrub_02': ('tex', 'real/shrub_02_diff_lit.jpg', None),
    'shrub_03': ('tex', 'real/shrub_03_diff_lit.jpg', None),
    'shrub_04': ('tex', 'real/shrub_04_diff_lit.jpg', None),
    'fern_02': ('tex', 'real/fern_02_diff_lit.jpg', None),
    'grass_medium_01': ('cutout', 'real/grass_medium_01_cut.png', 'real/grass_medium_01_alpha.png'),
    'grass_medium_02': ('cutout', 'real/grass_medium_02_cut.png', 'real/grass_medium_02_alpha.png'),
    'rock_moss_set_01': ('tex', 'real/rock_moss_set_01_diff_lit.jpg', None),
    'rock_moss_set_02': ('tex', 'real/rock_moss_set_02_diff_lit.jpg', None),
    'boulder_01': ('tex', 'real/boulder_01_diff_lit.jpg', None),
    'lotus_white': ('tex', 'real/lotus_white_diff.png', None),
    'water_lily': ('tex', 'real/water_lily_diff.png', None),
    'water_lily_pad': ('tex', 'real/water_lily_diff.png', None),
    'water_lily_flower': ('tex', 'real/water_lily_diff.png', None),
    # 贴图材质（已提亮版本）
    'plaster': ('tex', 'plaster_ivory_v9.png', None, 0.05),  # v9 做旧粉墙：雨痕/墙脚苔渍/剥落
    'plaster_ochre': ('tex', 'plaster_ochre_v4.png', None),
    'plaster_red': ('tex', 'plaster_red_v4.png', None),
    'wood_dark': ('tex', 'wood_dark_v3.png', None),
    'wood_warm': ('tex', 'wood_warm_v3.png', None),
    'column_red': ('tex', 'column_red_v4.png', 0.30),
    'column_dark': ('tex', 'column_dark_v3.png', None),
    'floor_wood': ('tex', 'floor_wood_v3.png', None),
    'stone_base': ('tex', 'stone_base_v3.png', None),
    'pave': ('tex', 'pave_v3.png', None),
    'pave_wet': ('tex', 'pave_wet_v4.png', 0.12),
    'terrain_relief': ('tex', 'terrain_v3.png', None),
    'plaque': ('tex', 'plaque_v4.png', None),
    'plaque_ziling': ('tex', 'ziling_lacquer_v8.png', None),
    'plaque_huafang': ('tex', 'huafang_lacquer_v8.png', None),
    
    # 第七轮：画舫朱漆/木作与金饰（线性空间）
    'hf_lacquer': ('diffuse', (0.165, 0.030, 0.020)),
    'hf_hull': ('plastic', (0.215, 0.050, 0.030), 0.24),
    'hf_lacquer_dark': ('diffuse', (0.060, 0.015, 0.012)),
    'huafang_paper': ('diffuse', (0.36, 0.27, 0.16)),
    'hf_lantern': ('emit', (0.34, 0.030, 0.014), (1.0, 0.15, 0.045), 0.13),
    'plaque_gold_soft': ('emit', (0.52, 0.38, 0.14), (1.0, 0.72, 0.34), 0.21),
    'hf_wood': ('diffuse', (0.095, 0.060, 0.032)),
    'hf_deck': ('plastic', (0.245, 0.165, 0.090), 0.42),
    'hf_gold': ('plastic', (0.78, 0.54, 0.18), 0.28),
    # 第七轮：旧荷叶材质保留兼容（第八轮改用 lotus_v8_*，圆叶无裂口+放射叶脉+法线）
    'lotus_v7_deep': ('tex', 'real/lotus_v7_deep.png', None),
    'lotus_v7_sun': ('tex', 'real/lotus_v7_sun.png', None),
    'lotus_v7_old': ('tex', 'real/lotus_v7_old.png', None),
    'lotus_stem': ('diffuse', (0.070, 0.105, 0.040)),
    # 第八轮：自然荷叶（蜡质微光 + 贴图 + 法线叶脉）
    'lotus_v8_deep': ('tex', 'real/lotus_v8_deep.png', 0.46),
    'lotus_v8_sun': ('tex', 'real/lotus_v8_sun.png', 0.44),
    'lotus_v8_old': ('tex', 'real/lotus_v8_old.png', 0.54),
    'lotus_pod2': ('plastic', (0.34, 0.36, 0.16), 0.42),
    'lotus_petal': ('diffuse', (0.72, 0.40, 0.42)),
    'lotus_bud': ('plastic', (0.72, 0.48, 0.50), 0.48),
    'marble_white': ('plastic', (0.64, 0.62, 0.56), 0.36),
    'hill_far': ('diffuse', (0.42, 0.50, 0.55)),
    'hill_mid': ('diffuse', (0.30, 0.40, 0.44)),
    'hill_near': ('diffuse', (0.16, 0.25, 0.27)),
    # 第八轮：画舫船壳/甲板/丝绸
    'hf_hull_plank': ('tex', 'hull_plank_v9.png', 0.20),
    'hf_deck2': ('tex', 'floor_wood_v3.png', 0.34),
    'silk_red': ('diffuse', (0.38, 0.045, 0.030)),
    'silk_cream': ('diffuse', (0.55, 0.45, 0.29)),
    # 第八轮：青石驳岸
    'embank': ('tex', 'os/embank_v9.png', None),
    # ---------- 自然 ----------
    'water': ('water', 1.333, 0.0042),   # 第四轮：水面此前漏出色板被渲染器跳过，补回后才有真实倒影与波光
    'soil': ('diffuse', (0.15, 0.125, 0.085)),
    'moss': ('diffuse', (0.10, 0.19, 0.065)),
    'field': ('diffuse', (0.13, 0.20, 0.07)),
    'mountain_far': ('diffuse', (0.022, 0.036, 0.034)),
    'trunk_bark': ('tex', 'bark_trunk.png', None),
    'willow_bark': ('tex', 'willow_bark_trunk.png', None),
    'pine_needle': ('diffuse', (0.040, 0.105, 0.060)),
    'leaf_green': ('diffuse', (0.075, 0.210, 0.052)),
    'leaf_sun_l': ('diffuse', (0.215, 0.360, 0.085)),
    'leaf_willow': ('diffuse', (0.105, 0.210, 0.058)),
    'leaf_blossom': ('diffuse', (0.58, 0.20, 0.27)),
    'leaf_blossom_white': ('diffuse', (0.64, 0.57, 0.50)),
    'leaf_maple': ('diffuse', (0.44, 0.10, 0.035)),
    'bamboo_culm': ('diffuse', (0.10, 0.175, 0.062)),
    'bamboo_leaf': ('diffuse', (0.075, 0.195, 0.052)),
    'lotus_leaf': ('diffuse', (0.036, 0.088, 0.048)),
    'lotus_leaf_sun': ('diffuse', (0.085, 0.170, 0.062)),
    'lotus_pod': ('diffuse', (0.32, 0.235, 0.085)),
    'lotus_flower': ('diffuse', (0.74, 0.36, 0.37)),
    'lotus_flower_inner': ('diffuse', (0.88, 0.72, 0.64)),
    'reed': ('diffuse', (0.36, 0.315, 0.155)),
    'reed_plume': ('diffuse', (0.44, 0.36, 0.24)),
    'grass_l': ('diffuse', (0.10, 0.23, 0.06)),
    'shrub_l': ('diffuse', (0.07, 0.18, 0.05)),
    'koi_orange': ('diffuse', (0.98, 0.34, 0.05)),
    'koi_white': ('diffuse', (0.95, 0.60, 0.28)),
    'bird': ('diffuse', (0.06, 0.055, 0.065)),
    # 树冠叶团实例模板（export 材质名带 _l 后缀；此前漏配导致所有树只剩光杆）
    'leaf_green_l': ('diffuse', (0.108, 0.285, 0.060)),
    'leaf_deep_l': ('diffuse', (0.035, 0.090, 0.040)),
    'leaf_willow_l': ('diffuse', (0.180, 0.325, 0.078)),
    'pine_needle_l': ('diffuse', (0.042, 0.120, 0.058)),
    'leaf_maple_l': ('diffuse', (0.470, 0.120, 0.042)),
    'leaf_pink_l': ('diffuse', (0.660, 0.300, 0.360)),
    'leaf_white_l': ('diffuse', (0.700, 0.650, 0.560)),
}
# 第六轮：BlenderKit 高模资产（亭/殿/船/太湖石/石灯）提取的底色贴图自动并入材质表
import glob as _glob
for _jf in sorted(_glob.glob(os.path.join(ROOT, 'assets_proc', 'bk_*.json'))):
    try:
        _m = json.load(open(_jf))
        for _nm, _rel in (_m.get('mats') or {}).items():
            if os.path.exists(os.path.join(TEX, _rel)):
                PALETTE[_nm] = ('tex', _rel, None)
    except Exception as _e:
        print('BK_MAT_WARN', _jf, _e)


# 第八轮：法线/凹凸贴图（Mitsuba normalmap/bumpmap 包裹原 BSDF；贴图坐标沿用材质 UV）
NORMAL_MAP = {
    'lotus_v8_deep': ('real/lotus_v8_n.png', 0.85, None),
    'lotus_v8_sun': ('real/lotus_v8_n.png', 0.85, None),
    'lotus_v8_old': ('real/lotus_v8_n.png', 0.85, None),
    'plaster': ('plaster_v9_n.png', 0.55, 0.05),
    'hf_hull_plank': ('hull_plank_v9_n.png', 0.70, None),
    'embank': ('os/embank_v9_n.png', 0.85, None),
    'water': ('water_normal_v9.png', 0.60, None),
}
BUMP_MAP = {
    'wood_dark': ('os/bump_wood_dark.png', 0.10, None),
    'wood_warm': ('os/bump_wood_warm.png', 0.10, None),
    'column_red': ('os/bump_column_red.png', 0.08, None),
    'stone_base': ('os/bump_stone_base.png', 0.10, None),
    'floor_wood': ('os/bump_floor_wood.png', 0.10, None),
}


def _wrap_maps(name, bsdf):
    nm = NORMAL_MAP.get(name)
    if nm:
        tex = {'type': 'bitmap', 'filename': os.path.join(TEX, nm[0]), 'raw': True,
               'filter_type': 'bilinear', 'wrap_mode': 'repeat'}
        if nm[2] is not None:
            tex['to_uv'] = mi.ScalarTransform4f().scale(float(nm[2]))
        bsdf = {'type': 'normalmap', 'normalmap': tex, 'bsdf': bsdf}
    bm = BUMP_MAP.get(name)
    if bm:
        tex = {'type': 'bitmap', 'filename': os.path.join(TEX, bm[0]), 'filter_type': 'bilinear',
               'wrap_mode': 'repeat', 'raw': True}
        if bm[2] is not None:
            tex['to_uv'] = mi.ScalarTransform4f().scale(float(bm[2]))
        bsdf = {'type': 'bumpmap', 'scale': float(bm[1]), 'bump': tex, 'bsdf': bsdf}
    return bsdf


def rgb(v):
    return {'type': 'rgb', 'value': [float(v[0]), float(v[1]), float(v[2])]}


def build_material(name, spec):
    bsdf = _build_material_base(name, spec)
    if isinstance(bsdf, dict):
        bsdf = _wrap_maps(name, bsdf)
    return bsdf


def _build_material_base(name, spec):
    t = spec[0]
    if t == 'diffuse':
        return {'type': 'diffuse', 'reflectance': rgb(spec[1])}
    if t == 'plastic':
        return {'type': 'roughplastic', 'diffuse_reflectance': rgb(spec[1]), 'alpha': float(spec[2]),
                'int_ior': 1.5, 'nonlinear': True}
    if t == 'conductor':
        return {'type': 'roughconductor', 'material': spec[1], 'alpha': float(spec[2])}
    if t == 'emit':
        return {'type': 'diffuse', 'reflectance': rgb(spec[1]),
                '_emit_radiance': rgb(tuple(c * spec[3] for c in spec[2]))}
    if t == 'water':
        # 带菲涅尔反射的湿润石面/水面：反射天空与建筑，吸收体色带一点碧青
        return {'type': 'roughplastic', 'diffuse_reflectance': rgb((0.012, 0.040, 0.032)),
                'alpha': float(spec[2]), 'int_ior': float(spec[1]), 'nonlinear': True}
    if t == 'cutout':
        # 透明裁切叶片/草丛：mask 用单通道透明度贴图，内层 twosided diffuse；不裁切时黑底卡片会糊成黑树冠
        return {'type': 'mask',
                'opacity': {'type': 'bitmap', 'filename': os.path.join(TEX, spec[2]), 'raw': True,
                            'filter_type': 'bilinear', 'wrap_mode': 'repeat'},
                'bsdf': {'type': 'diffuse',
                         'reflectance': {'type': 'bitmap', 'filename': os.path.join(TEX, spec[1]),
                                         'filter_type': 'bilinear', 'wrap_mode': 'repeat'}}}
    if t == 'tex':
        fn = os.path.join(TEX, spec[1])
        tex = {'type': 'bitmap', 'filename': fn, 'filter_type': 'bilinear', 'wrap_mode': 'repeat'}
        if len(spec) > 3:
            tex['to_uv'] = mi.ScalarTransform4f().scale(float(spec[3]))
        if spec[2] is None:
            return {'type': 'diffuse', 'reflectance': tex}
        return {'type': 'roughplastic', 'diffuse_reflectance': tex, 'alpha': float(spec[2]),
                'int_ior': 1.5, 'nonlinear': True}
    raise ValueError('unknown material spec ' + name)


# ---------------- 天空（见 dg_sky.py） ----------------
from dg_sky import SUN_TO, SUN_PROP, make_equirect


def make_sky(path):
    # 照明用环境图：先重模糊成平滑天光梯度（去掉高频云/日盘），避免低采样下环境采样的椒盐噪点
    img = make_equirect(2048, 1024)
    try:
        from scipy.ndimage import gaussian_filter
        img = gaussian_filter(img, sigma=(26.0, 26.0, 0))
    except Exception as exc:
        print('SKY_BLUR_SKIP', exc)
    mi.Bitmap(np.ascontiguousarray(img.astype(np.float32))).write(path)


def make_medium():
    # 清晨薄雾：强前向散射 → 逆光处出现透亮空气感与光柱
    return {
        'type': 'homogeneous',
        'sigma_t': rgb((0.0042, 0.0050, 0.0056)),
        'albedo': rgb((0.88, 0.92, 0.95)),
        'phase': {'type': 'hg', 'g': 0.72},
    }


def build_scene(meta, cam_name, width, height, spp, fog=True, sky_path=None):
    scene = {'type': 'scene'}
    scene['integrator'] = {'type': 'volpath' if fog else 'path', 'max_depth': 7 if fog else 5, 'rr_depth': 4 if fog else 3, 'hide_emitters': False}
    cam = meta['cameras'][cam_name]
    fov = math.degrees(2 * math.atan(0.5 * cam['sensor_width'] / cam['lens']))
    scene['sensor'] = {
        'type': 'perspective', 'fov': fov, 'fov_axis': 'x', 'near_clip': 0.05, 'far_clip': 800.0,
        'to_world': mi.ScalarTransform4f.look_at(origin=cam['loc'], target=cam['target'], up=[0.0, 0.0, 1.0]),
        'sampler': {'type': 'independent', 'sample_count': int(spp)},  # box 滤波：避免预滤波把噪声抹成团块导致 OIDN 误判为纹理
        'film': {'type': 'hdrfilm', 'width': int(width), 'height': int(height),
                 'rfilter': {'type': 'box'}, 'pixel_format': 'rgb'},
    }
    mats_out = {}
    for name, s in PALETTE.items():
        mats_out[name] = build_material(name, s)
    scene['sky_emitter'] = {'type': 'envmap', 'filename': sky_path, 'scale': 0.85}
    if fog:
        scene['fog_medium'] = make_medium()
        scene['sensor']['medium'] = {'type': 'ref', 'id': 'fog_medium'}
    idx = 0
    for name, info in meta['materials'].items():
        spec = PALETTE.get(name)
        if spec is None:
            continue
        m = dict(mats_out[name])
        emit = m.pop('_emit_radiance', None)
        m2 = m if m.get('type') in ('twosided', 'mask') else {'type': 'twosided', 'bsdf': m}  # mask 已内含双向漫反射，不能套 twosided
        shape = {'type': 'ply', 'filename': os.path.join(EXPORT, 'ply', name + '.ply'),
                 'bsdf': m2, 'face_normals': True}
        if emit is not None:
            shape['emitter'] = {'type': 'area', 'radiance': emit}
        if fog:
            shape['medium'] = {'type': 'ref', 'id': 'fog_medium'}
        scene['shape_%02d_%s' % (idx, name)] = shape
        idx += 1
    # 低角度暖阳（东北偏东 26°）作轮廓逆光；冷蓝天光补背光面；顶部冷漫反射
    # Mitsuba directional 的 direction 是光的传播方向（球体实验确认；SUN_PROP 为传播方向）
    scene['sun_key'] = {'type': 'directional', 'direction': SUN_PROP,
                        'irradiance': rgb((8.80, 5.40, 2.35))}
    scene['sky_fill'] = {'type': 'directional', 'direction': [0.50, 0.62, -0.60],
                         'irradiance': rgb((0.56, 0.68, 0.78))}
    scene['sky_top'] = {'type': 'directional', 'direction': [0.05, -0.10, -0.99],
                        'irradiance': rgb((0.40, 0.50, 0.56))}
    # 东侧湖面反照的暖灰补光：托亮朝向镜头的墙面/檐口细节，不抢逆光主调（第四轮）
    scene['bounce_fill'] = {'type': 'directional', 'direction': [-0.80, -0.22, -0.55],
                            'irradiance': rgb((0.82, 0.70, 0.54))}
    li = 0
    for L in meta['lights']:
        c = np.array(L['color'], np.float64)
        if L['type'] == 'SUN':
            continue
        e = L['energy'] * 0.075
        scene['pt_%d' % li] = {'type': 'point', 'position': L['loc'], 'intensity': rgb((c * e).tolist())}
        li += 1
    return scene


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--cams', default='Cam_Aerial')
    ap.add_argument('--res', default='960x540')
    ap.add_argument('--spp', type=int, default=24)
    ap.add_argument('--out', default='renders/mi_preview')
    ap.add_argument('--fog', type=int, default=0)
    ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--depth', type=int, default=1)
    ap.add_argument('--raw', type=int, default=0)
    ap.add_argument('--nosky', type=int, default=0)
    args = ap.parse_args()
    W, H = [int(v) for v in args.res.lower().split('x')]
    meta = json.load(open(os.path.join(EXPORT, 'scene.json')))
    outdir = os.path.join(ROOT, args.out)
    os.makedirs(outdir, exist_ok=True)
    sky = os.path.join(EXPORT, 'tex', 'sky.exr')
    if not args.nosky or not os.path.exists(sky):
        make_sky(sky)
        print('SKY_WRITTEN', sky)
    cams = [c for c in args.cams.split(',') if c]
    for i, cam in enumerate(cams):
        t0 = time.time()
        d = build_scene(meta, cam, W, H, args.spp, fog=bool(args.fog), sky_path=sky)
        scene = mi.load_dict(d)
        t_load = time.time() - t0
        t1 = time.time()
        img = mi.render(scene, spp=args.spp, seed=args.seed + i)
        t_render = time.time() - t1
        arr = np.array(img, dtype=np.float32)
        np.save(os.path.join(outdir, cam + '_linear.npy'), arr[..., :3].astype(np.float32))
        depth = None
        if args.depth:
            dd = dict(d)
            dd['integrator'] = {'type': 'aov', 'aovs': 'dd.y:depth'}
            dd['sensor']['sampler']['sample_count'] = 4
            try:
                scd = mi.load_dict(dd)
                dimg = np.array(mi.render(scd, spp=4, seed=args.seed + 100 + i), dtype=np.float32)
                depth = dimg[..., 0]
                np.save(os.path.join(outdir, cam + '_depth.npy'), depth.astype(np.float32))
            except Exception as exc:
                print('DEPTH_FAIL', cam, str(exc)[:160])
        print('MI_RENDERED %s load=%.1fs render=%.1fs spp=%d' % (cam, t_load, t_render, args.spp))


if __name__ == '__main__':
    main()