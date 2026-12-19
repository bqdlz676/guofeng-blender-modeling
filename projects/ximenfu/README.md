# 西门府 · 早期迭代存档（v1 / v4 / v5 / v6-ink）

金瓶梅西门府第的四轮程序化建模探索，均早于大观园主线。保留源码、验收报告与精选成片用于追溯建模/渲染方案的演变，不再作为主要维护对象。

## 版本脉络

| 目录 | 主题 | 内容 |
|---|---|---|
| `v1/` | 初版写实庭院 | `build_ximenfu.py` 及 v1/v2 备份；`README.md`；3 份按总工法与美学方法验收报告；7 张 1280×720 成片（`renders/Cam_*_final_0001.png`）；全景 `ximenfu_pano.jpg` |
| `v4/` | PBR 贴图 + Cycles 成片 | `build_ximenfu_v4.py`、`render_v4.py`、`export_glb_v4.py`、`gen_textures.py`、`qa_audit_v4.py`；`README.md`、`验收报告.md`；`renders/final/` 七景 + 全景共 8 张 PNG 与总览图 |
| `v5/` | 庭院深化（九景） | `build_ximenfu_v5.py`、`x4_*.py` 模块、渲染/导出脚本；`README.md`、`验收报告.md`；`renders/final/` 九景 + 全景共 10 张 PNG 与九景总览 |
| `v6-ink/` | 水墨风尝试 | `build_ximenfu_v6_ink.py`、`x4_*.py` / `x5_extra.py` / `x6_ink.py`；`ximenfu_v6_ink.blend`；4 张预览；单文件查看器 `viewer/西门府全景.html` |

## 复现说明

- 旧版脚本默认从同级 `pbr/` 与 `textures/` 读取贴图。这两套资产与大观园主线完全一致（已逐文件比对），仓库内只保留在 `projects/daguanyuan/`；复现时在本目录外链或复制即可：
  `ln -s ../../daguanyuan/pbr pbr && ln -s ../../daguanyuan/textures textures`
- 原各版本目录中的 `export/`（GLB 等约 80–95 MB）、重复 `pbr/`（61 MB × 4）、`*.blend1`、`__pycache__`、`.log` 未收录。
- 渲染图保留原分辨率 PNG；早期成片质量低于当前大观园主线，仅作过程记录。