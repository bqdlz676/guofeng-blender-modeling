# 大观园 · 程序化建模与渲染

红楼梦大观园的程序化 3D 重建：Blender 5.3.1 负责参数化建模，Mitsuba 3.9.1（`scalar_rgb`）负责路径追踪，Python/NumPy/PIL + OIDN 负责调色与降噪。全部几何由 `dg_*.py` 生成，没有手工摆放的静态资产。

## 模块分工

| 文件 | 职责 |
|---|---|
| `build_daguanyuan.py` | 场景总装：地形、水系、十一景建筑、植物、陈设、灯光、相机 |
| `dg_core.py` | 材质库、网格/盒体/圆管/UV 等基础构造、集合与路径工具 |
| `dg_arch.py` | 建筑构件：歇山/攒尖/腰檐/山墙屋顶、格扇窗、匾额、灯笼、石灯、栏杆、台基、厅堂、亭、桥、游廊、月洞门、围墙 |
| `dg_nature.py` | 地形、水面、远山、山石模板、湖岸置石、雾片 |
| `dg_plants.py` | 阔叶树、松、柳、竹、芭蕉、荷、芦苇、萤火与落花 |
| `dg_props.py` | 乌篷船、前景垂柳框景、园中陈设 |
| `dg_sky.py` | 暮色天空渐变、等距柱状天空图与环境采样；`DG_SUN_TO` 可覆盖太阳方向 |
| `dg_stage.py` | 灯光、雾、13 个机位与渲染参数 |
| `export_mi.py` | Blender → Mitsuba：按材质合并网格导出带 UV 的 PLY 与 `scene.json` |
| `render_mi.py` | 构建 Mitsuba 场景、贴图/介质/灯光、渲染 `*_linear.npy` 与 `*_depth.npy` |
| `mi_post.py` | 后处理函数库：`finalize_cinema`（远雾、贴水低雾、冷影暖亮、柔光、暗角、颗粒、锐化） |
| `preview_grade.py` | 调色 CLI，读取线性帧与深度帧输出成片与对比条 |
| `render_pano.py` / `stitch_pano.py` | 六面立方体贴图渲染与 4096×2048 全景拼接 |
| `build_viewer.py` | 生成单文件 HTML 全景/静景查看器 |
| `grade_mi.py` / `render_dg.py` / `prep_mi_tex.py` | 旧版调色与 Blender 内渲染脚本、贴图预处理 |

## 相机（`scene.json`）

- 十一景：`Cam_Gate`（正门）、`Cam_Qinfang`（沁芳亭）、`Cam_Xiaoxiang`（潇湘馆）、`Cam_Yihong`（怡红院）、`Cam_Daoxiang`（稻香村）、`Cam_Ouxiang`（藕香榭）、`Cam_Lake`（沁芳湖）、`Cam_Tower`（大观楼）、`Cam_Hengwu`（蘅芜苑）、`Cam_Interior`（室内）、`Cam_Aerial`（俯瞰）
- 成片新增：`Cam_LakeLow`（沁芳湖低机位，52mm）
- 全景：`Cam_Pano`（湖心，18mm）

## 成片清单（`renders/final/`）

- `大观园_沁芳湖_主镜_1920x1080.jpg`（`Cam_Lake_f3`）
- `大观园_沁芳湖_低机位_1920x1080.jpg`（`Cam_LakeLow_f3` 左裁切放大）
- `Cam_{Aerial,Daoxiang,Gate,Hengwu,Interior,Lake,Ouxiang,Qinfang,Tower,Xiaoxiang,Yihong}.jpg`（1280×720 十一景）
- `contact_sheet.jpg`（十一景总览）、`pano_equirect.jpg`（4096×2048 全景）
- 调色过程对比：`Cam_Lake_f3.jpg`、`Cam_LakeLow_f3.jpg`、`Cam_LakeLow_f3_crop.jpg`

## 文档与 QA

- `docs/设计说明与验收.md`：早期里程碑的设计说明、论文依据、管线与验收记录（其中三角面数等统计已过时）。
- `docs/现状与精修清单.md`：当前场景统计、已知粗糙点与按模块列出的精修方向。
- `qa/refs/`：渲染大赛参考图（《荒园入画游》《拜拜，下次再见》《闹天宫》《破六欲》及暮光参考）；`qa/compare_final_v4.jpg` 为最新四格对比。

## 贴图资产

- `pbr/`：12 套 CC0 风格 PBR 贴图（砖墙、深色木、石板、灰瓦、灰泥、胡桃木饰面等）及 `manifest.json` 与天空 HDR。
- `textures/`：程序/手绘基础贴图（树皮、瓦、纸、绢、地面等）。
- `mi_export/tex/`：渲染用贴图，含 `plaster_dusk.png`（压暗斑驳墙面）与 `sky.exr`（暮色天空）。
- `pbr/`、`textures/` 亦被 `projects/ximenfu/` 旧版脚本使用，内容完全一致。

## 重建提示

- 重建入口 `build_daguanyuan.py` 会覆盖同目录 `daguanyuan.blend`；请先备份或另存。
- `export_mi.py` 依赖 `daguanyuan.blend` 中材质名与 `dg_core.make_materials` 对齐；新增贴图材质时需同步修改 `export_mi.py` 的 `TEXTURED` 集合与 `render_mi.py` 的 `PALETTE`。
- 渲染默认读取 `mi_export/scene.json` 的相机参数；修改 `dg_stage.py` 机位后需重新 `build` + `export`。