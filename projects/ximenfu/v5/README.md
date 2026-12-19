# 《金瓶梅》西门府 · 三维场景 v5（雪夜灯会）

> 在 v4 蓝调暮色基础上整体升级为「雪夜灯会」统一画面：积雪屋瓦与山石、飘雪、湿亮倒影、中院抄手游廊、池面荷花水灯、红绸帐幔与更完整的室内外暖光层次。可入室、可游廊、可游园、可 360° 环视。

## 一、本版新增与升级

- **统一雪夜天空**：程序化天空为窄暖橙地平线 → 玫紫过渡 → 深靛蓝夜空；拉伸噪声云带、偏大的满月与月晕；冷月光主光、北侧冷轮廓光、低角度微暖余晖；合成器蓝紫薄雾与柔和 Bloom。
- **材质积雪层**：按表面法线朝上程度与三维噪声，在屋面瓦、屋脊、粉墙压顶、树皮、山石、泥土地、石灯、园路、街面、叶片与花枝上叠加厚薄不一的积雪层；新增独立雪堆材质与「覆雪黄杨」材质；厅堂/上房地面与院落石板更湿润反光。
- **中院抄手游廊**：西侧通长一廊、东侧因院门拆为两段，共三段。含柱础柱列、雀替角撑、檐枋檐檩、单椽单坡瓦顶、瓦当滴水、脊端小吻兽、花格挂落、美人靠坐板、红/暖交替廊灯 8 盏与 6 处廊内暖补光；施工前把原中院花树 2 株、竹丛 1 丛挪位，避免穿模。
- **中院花圃**：原碎叶贴片换成 60 颗覆雪黄杨球，雪地不再出现漂浮菱形叶片。
- **积雪与飘雪**：117 处雪堆（廊前、花圃边、前后院墙根、花园围墙内、月洞门两侧、池岸雪堤、临街墙根）；11,500 片六边形薄片飘雪按 5 个密度簇分布，屋顶/廊顶/厅堂/卧室/门楼/仪门/翡翠轩/湖心亭下方剔除，双面柔光，不投射噪点阴影。
- **池面荷花水灯**：10 盏漂浮荷花灯，发光花瓣 + 发光纸芯 + 低功率暖点光，在深色水面拖出金色倒影。
- **大厅「积善堂」室内**：屏风两侧红绸垂幔与金束带流苏、两盏高脚落地绢宫灯、向上暖色顶棚反光、提亮顶棚木色与更深的明暗层次；保留原供案、铜炉、供果、梅瓶、太师椅、地毯与挂轴。
- **上房卧室**：床前红绸帐幔、床侧落地宫灯、顶棚暖反光，与拔步床、衣架、梳妆台、茶席、挂轴组成更完整的暖光内景。
- **机位重排（9 透视 + 1 全景）**：正门、仪门、中院·积善堂前、抄手游廊、大厅内景、上房卧室、后园·雪夜荷灯、月洞门·别有洞天、雪覆西门府鸟瞰；全景机位位于曲桥桥心。

## 二、目录与文件

- `build_ximenfu_v5.py`：主构建脚本（约 8–10 秒生成整场景）。
- `x4_core.py`：材质工厂、几何原语、UV 投影、网格工具。
- `x4_mats.py`：材质库；含 `_add_snow_coat` 积雪层、雪堆、飘雪、覆雪黄杨与湿地面参数。
- `x4_arch.py`：屋顶、墙、月洞门、梁柱、斗拱、门窗、匾额、绢灯笼等建筑构件。
- `x4_props.py`：家具、屏风、挂轴、器皿、书册、古琴、拔步床等陈设。
- `x4_nature.py`：树、垂柳、松、竹、芭蕉、荷、锦鲤、叠石、远山。
- `x4_site.py`：总平面、院落、大厅、上房、街市与邻屋。
- `x4_garden.py`：月洞门、池塘、曲桥、六角亭、假山、果园菜圃、花灌木、流萤与园灯。
- `x5_extra.py`：v5 雪夜扩展：抄手游廊、中院花圃覆雪黄杨、室内升级（红绸/宫灯/顶棚反光）、荷花水灯、雪堆、飘雪、灯光调校。
- `x4_stage.py`：雪夜天空、月光/余晖/轮廓光、曝光、合成器雾与 Bloom、10 个相机。
- `render_v4.py`：按相机批量渲染脚本（文件名沿用，读取 `ximenfu_v5.blend`）。
- `export_glb_v4.py`：导出内嵌贴图的 GLB（输出 `export/ximenfu_v5.glb`）。
- `qa_audit_v4.py`：场景结构与贴图审计脚本（输出 `qa/audit_v5.json`）。
- `pbr/`：Poly Haven CC0 真实 PBR 贴图（diff/nor/arm）。
- `textures/`：19 张程序化特殊图像贴图（卷轴、屏风、地毯、丝绸、匾额等）。
- `ximenfu_v5.blend`：可编辑工程文件（雪夜灯会版）。
- `export/ximenfu_v5.glb`：自包含 GLB（74,308,708 字节，内嵌 30 张图像）。
- `renders/final/`：9 张 1280×720 成图 + 1 张 2048×1024 等距柱状全景 + `九景总览_contact_sheet.jpg`。
- `viewer/西门府全景.html`：纯 WebGL 单页 360° 全景查看器（拖动/惯性/缩放/全屏/自动环视），已更新为雪夜全景并重新发布。
- `qa/audit_v5.json`、`qa/check_export.log`：最新审计与导出回读结果。

## 三、复现命令

```bash
# 1. 构建场景
/home/user/tools/blender-5.3.1-linux-x64/blender --background --factory-startup --python build_ximenfu_v5.py

# 2. 渲染 9 张透视成图（-t 1 单线程，避免云主机高负载）
/home/user/tools/blender-5.3.1-linux-x64/blender -t 1 --background ximenfu_v5.blend --python render_v4.py -- \
  --cams Cam_Gate,Cam_Court,Cam_MidCourt,Cam_Corridor,Cam_Hall,Cam_Garden,Cam_Inner,Cam_MoonGate,Cam_Aerial \
  --res 1280x720 --samples 12 --out renders/final

# 3. 渲染 360° 等距柱状全景
/home/user/tools/blender-5.3.1-linux-x64/blender -t 1 --background ximenfu_v5.blend --python render_v4.py -- \
  --cams Cam_Pano --res 2048x1024 --samples 16 --out renders/final

# 4. 结构审计
/home/user/tools/blender-5.3.1-linux-x64/blender -t 1 --background ximenfu_v5.blend --python qa_audit_v4.py

# 5. 导出 GLB 并回读校验
/home/user/tools/blender-5.3.1-linux-x64/blender -t 1 --background ximenfu_v5.blend --python export_glb_v4.py
BLENDER_EXE=/home/user/tools/blender-5.3.1-linux-x64/blender python3 \
  /home/user/.doubao/agent_mode/workspace/.user_skills/omni-method/references/blender-core/scripts/run_in_blender.py \
  --blend ximenfu_v5.blend --tool check_export --require-pass -- --file export/ximenfu_v5.glb --require materials
```

## 四、备注

- GLB 可携带几何、贴图材质、灯光与相机外的常规 PBR 参数；Blender 私有程序化节点（积雪层混合、雪夜天空、合成器雾/Bloom、水面 Bump）不随 glTF 导出，通用查看器中会退化为底色；完整效果以 `.blend` 与 Cycles 成图为准。
- 云主机 2 核 3.9 GiB、无 GPU；全部渲染均用 `-t 1` 单线程串行执行，load average 约 1.0。
