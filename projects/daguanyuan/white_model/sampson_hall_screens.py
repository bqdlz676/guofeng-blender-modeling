# -*- coding: utf-8 -*-
"""白模配殿槛窗补全：左右厅堂前后立面各补六扇双扇槛窗，规格与楼阁槛窗一致。
为什么：v11-v15 只精修了楼阁 79 扇槛窗，两配殿仍沿用九野 Openings 的简单旧框，主镜两侧显得空而平。
做法：按实测柱位分三开间，每开间拆成左右两扇双开间窗；窗放在旧墙外皮前 1cm，避开柱、挂落与梁，不删旧框。
适用条件：左右厅堂柱位固定（HALL4/HALL6），若改开间需同步改 BAY_X。
"""
import bpy
from sampson_windows import _make_window

# 实测前后墙外皮 y：左厅 0.40/10.00，右厅 0.09/10.31（略外移 1cm）
HALLS = {
    'L': {'xcols': [-25.61, -22.33, -18.67, -15.39], 'yfront': 0.39, 'yback': 10.01, 'zfloor': 2.02, 'ztop': 4.86},
    'R': {'xcols': [14.69, 18.43, 22.57, 26.31], 'yfront': 0.08, 'yback': 10.32, 'zfloor': 2.02, 'ztop': 4.86},
}

def build_hall_screens(col, clay):
    n = 0
    for side, cfg in HALLS.items():
        xs = cfg['xcols']; z0 = cfg['zfloor']; z1 = cfg['ztop']; H = z1 - z0; zc = (z0 + z1) / 2.0
        for face, y, nvec, tag in (('F', cfg['yfront'], (0, -1), 'Front'), ('B', cfg['yback'], (0, 1), 'Back')):
            for bi in range(len(xs) - 1):
                a, b = xs[bi], xs[bi + 1]
                # 柱边留 0.18m，中央留 0.10m 缝，每开间左右各一扇双扇槛窗
                usable = (b - a) - 0.36 - 0.10
                W = usable / 2.0 - 0.04
                for k, cx in enumerate((a + 0.18 + W / 2.0 + 0.02, b - 0.18 - W / 2.0 - 0.02)):
                    name = f'Window_Hall{side}_{tag}_{bi}_{k}'
                    _make_window(col, clay, name, (cx, y, zc), nvec, W, H, has_frame=True)
                    n += 1
    print('HALL_WINDOW_SCREENS', n)
