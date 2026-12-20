# 国风古典园林 · Blender × Mitsuba 建模仓库

本仓库收录国风古典园林的程序化建模源码、Blender 工程、渲染与调色管线、迭代成片、美术方法技能与参考论文。当前主线项目为**红楼梦大观园**（`projects/daguanyuan/`）；早期的**西门府水墨风**四轮迭代（`projects/ximenfu/`）作为过程存档一并保留，供追溯与对照。

## 目录结构

```
guofeng-blender-modeling/
├── projects/
│   ├── daguanyuan/             # 主线：大观园（Blender 5.3.1 建模 + Mitsuba 3.9.1 渲染）
│   │   ├── dg_*.py             # 参数化建模模块（建筑/自然/植物/陈设/天空/舞台）
│   │   ├── build_daguanyuan.py # 场景总装入口
│   │   ├── export_mi.py        # 导出按材质合并的 PLY + scene.json
│   │   ├── render_mi.py        # Mitsuba 场景构建与路径追踪
│   │   ├── mi_post.py / preview_grade.py  # 后处理与调色 CLI
│   │   ├── render_pano.py / stitch_pano.py / build_viewer.py
│   │   ├── daguanyuan.blend    # 场景工程（未打包贴图）
│   │   ├── 大观园_建模.blend    # 打包贴图版（可直接打开）
│   │   ├── pbr/ textures/      # PBR 资产贴图与程序/手绘贴图
│   │   ├── mi_export/tex/      # Mitsuba 渲染贴图与暮色天空 EXR
│   │   ├── docs/               # 设计说明、验收记录与精修清单
│   │   ├── qa/                 # 竞赛参考图、对比图
│   │   ├── renders/final/      # 十一景、沁芳湖双机位 1080p 成片与全景
│   │   └── viewer/             # 360° 全景 / 十一景查看器
│   └── ximenfu/                # 早期探索：西门府 v1 / v4 / v5 / v6-ink
├── materials/
│   ├── skills/
│   │   ├── eastern-cinema-aesthetics/  # 东方古典电影环境美术指导与方法
│   │   └── omni-method/                # 总方法目录（含 blender-* 与美学/文学方法子技能）
│   ├── papers/                 # 已下载论文 PDF 与论文/参考资料清单
│   └── references/             # 参考作品说明（图片位于 daguanyuan/qa/refs）
└── README.md
```

## 第六轮进展（2026-12-20）

- 主亭、右侧后院水榭与木船已换为 BlenderKit 高模（CC0 / Royalty Free），木船补低矮圆拱竹篾乌篷（`add_canopy.py`，两端收薄贴船帮、暖褐竹色，最终版见 `renders/final6/`），太湖石/石灯/红灯笼用 BlenderKit 模型；荷塘重排为三簇疏密有致的小叶盘 + 白莲/粉花，留出水面倒影。
- 双机位 1080p 成片采用分块累积渲染（主镜 4×28 spp、低机位 4×24 spp，不同随机种子合并线性帧），深度单独渲染；重渲流程与踩坑见 `docs/第六轮记录.md`。
- 匾额回落至新亭下檐之下，主干双机位 1080p 成片见 `renders/final6/`，对比板 `qa/compare_final_v10.jpg`；资产 ID、许可、贴图定色与重建顺序见 `docs/第六轮记录.md` 与 `docs/真实资产来源.md`。
- 工作目录完整 `daguanyuan.blend` 约 127MB（超 GitHub 单文件 100MB 限制，未入库）；仓库中为建模/导出/渲染/调色脚本与贴图副本，按文档顺序可从外部资产重建。

## 大观园现状（2026-12-19）

- 建模：Blender 5.3.1，全程序化生成，重建约 16 秒；约 **19,422 个对象 / 12,426,470 三角面 / 59 盏灯 / 13 个相机**。
- 导出：按材质合并为 57 个材质网格（`mi_export/ply/` 约 385 MB，不入 Git，可由 `export_mi.py` 重建），`scene.json` 记录材质、灯光与相机。
- 渲染：Mitsuba 3.9.1 `scalar_rgb` 路径追踪，成片 1920×1080 / 48 spp，线性帧经 `preview_grade.py`（远雾、贴水低雾、冷影暖亮、双层柔光、暗角与颗粒）统一调色。
- 成片：十一景 1280×720 总览图、沁芳湖主镜与低机位两张 1920×1080、4096×2048 等距柱状全景及单文件 HTML 查看器。
- 美术审计：`eastern-cinema-aesthetics` 的 `senyou`（森幽绿）模式；主镜与低机位均通过（暗部约 39%、高光 6–9%、饱和 32%、边缘暗于中心）。
- **已知差距**：当前模型仍属"可运行的结构化粗模"，离渲染大赛作品有明显差距，正在按 `docs/现状与精修清单.md` 逐项返工（建筑瓦垄/瓦当/椽望/斗拱/挂落、树皮与树冠体积、山石、荷花与芦苇等）。

## 复现管线（在 `projects/daguanyuan/` 下执行）

```bash
# 0. 依赖：Blender 5.3.x、Python 3.12（numpy / PIL / scipy / opencv）、Mitsuba 3.9.1、OIDN 1.4.3
BLENDER=/path/to/blender

# 1. 重建场景（约 7 秒）
"$BLENDER" -b -t 1 --python build_daguanyuan.py

# 2. 导出 Mitsuba 场景（生成 mi_export/ply/*.ply 与 scene.json）
"$BLENDER" -b daguanyuan.blend -t 1 --python export_mi.py

# 3. 预览渲染（800×450 / 32 spp，约 15–20 秒/机位）
DG_SUN_TO="-0.97,0.12,0.30" python3 render_mi.py --cams Cam_Lake --res 800x450 --spp 32 --out renders/hXX_prev --nosky 1

# 4. 成片渲染（1920×1080 / 48 spp，约 165–175 秒/机位）
DG_SUN_TO="-0.97,0.12,0.30" python3 render_mi.py --cams Cam_Lake --res 1920x1080 --spp 48 --out renders/final

# 5. 统一调色
DG_SUN_TO="-0.97,0.12,0.30" python3 preview_grade.py --dir renders/final --cams Cam_Lake \
  --exp 0.78 --fog 0.0036 --fogmax 0.66 --mist 0.13 --sat 1.30 --contrast 0.22 \
  --vig 0.36 --bloomt 0.36 --bloomw 0.16 --grain 0.008 --tag f7

# 6. 美术量化审计
python3 ../../materials/skills/eastern-cinema-aesthetics/scripts/audit_aesthetic_frame.py \
  renders/final/Cam_Lake_f7.jpg --mood senyou
```

> `dg_sky.py` 中默认太阳方位仍为早期东南向；暮色西向成片需要显式传入 `DG_SUN_TO="-0.97,0.12,0.30"`，`render_mi.py` 与 `preview_grade.py` 必须保持一致。

## 资料索引

- **方法技能**：`materials/skills/eastern-cinema-aesthetics/`（东方古典环境美术方法，MIT，来源于 GitHub `Jowitt13/eastern-cinema-aesthetics`）与 `materials/skills/omni-method/`（总方法及 blender-* / 美学 / 文学方法子目录）。
- **论文与参考**：`materials/papers/论文与参考资料清单.md`（含两篇已下载 PDF 与若干在线论文/作品的链接、DOI 及与项目的关系）。
- **竞赛参考图**：`projects/daguanyuan/qa/refs/`（《荒园入画游》《拜拜，下次再见》《闹天宫》等），对比合成见 `qa/compare_final_v4.jpg`。

## 未入 Git 的大文件

`mi_export/ply/`（约 347 MB）、`renders/**/*.npy` 线性帧与深度帧、迭代渲染中间目录、`*.blend1`、日志与 `__pycache__` 由 `.gitignore` 排除，均可按上文管线重建。西门府早期版本与主线共用同一套 `pbr/` 与 `textures/` 贴图（已比对一致），仓库内只在 `projects/daguanyuan/` 保留一份，复现西门府时复制或链接即可。

## 版权说明

- `materials/skills/eastern-cinema-aesthetics/` 保留原仓库 LICENSE（MIT）；`omni-method/` 为其整理汇总的各子方法。
- `materials/papers/` 中的论文 PDF 版权归原作者与期刊所有，仅作研究参考收录，请勿商用再分发。