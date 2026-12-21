# 林黛玉双尊 · 纯手工精雕素模（六岁 / 十三岁）

不建场景、不调用 MPFB / MakeHuman 或任何外部人体资产；全部几何由 `daiyu_sculpt.py` 内的解析网格与高斯笔触逐点塑出，单色暖白瓷土材质，不施彩绘。

## 交付文件（`renders/`）
- `daiyu_two.png` / `daiyu_two_sculptures.blend`：双尊并置（1600×1100）
- `daiyu_child.png` `daiyu_child_face.png` / `daiyu_child.blend`：六岁初进荣国府（双丫髻、珠花、云肩、交领襦裙、宫绦玉佩）
- `daiyu_teen.png` `daiyu_teen_face.png` / `daiyu_teen.blend`：十三岁海棠诗社（垂鬟髻、白玉兰簪、眉心花钿、对襟比甲、持诗笺）

## 造像要点
- 面：颅骨椭球坯经高斯笔触推出眉弓、眼窝、鼻梁、鼻翼、人中、唇珠、颏唇沟与颊颧；眼球/虹膜/瞳孔/眼睑/睫线/眉均为独立几何。
- 发：参数化发壳沿经线收至发际（绕耳拱起露耳），中分发沟与发丝浅纹；双丫髻配绞发、珠花、飘带；垂鬟髻配髻箍、玉兰簪与花钿。
- 衣：上襦/褶裙（160 段软褶）/交领右衽/腰带/裙门襕边/宫绦玉佩；六岁加八瓣云肩，十三岁加高度场裁出领口与袖窿的对襟比甲及持笺手。
- 座：束腰须弥座（联珠、莲瓣），素模以深色木座承托。

## 复现命令
```bash
cd projects/daguanyuan/characters
DAIYU_MODE=all DAIYU_S=32 /path/to/blender -b -noaudio --python daiyu_sculpt.py -- renders
# 仅快速看脸（760×860，6 采样）：DAIYU_MODE=child DAIYU_S=6 DAIYU_QUICK=1 ... -- /tmp/out
# 单尊：DAIYU_MODE=child|teen；仅双尊：DAIYU_MODE=twin
```
脚本在 Blender 4.2.3 LTS 下验证通过；`renders/` 内成图为 32 采样 EEVEE 预览，正式成片可用本地机器提高采样重渲 `.blend`。
