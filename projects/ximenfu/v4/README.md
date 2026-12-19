# 《金瓶梅》西门府 · 三维场景 v4（蓝调暮色改版）

> 独立重建版。以《金瓶梅》西门府为叙事母本，用真实 PBR 贴图 + 程序化蓝调暮色天空 + 冷月光/暖灯火双色布光 + 程序化建筑/陈设/植被，构建可入室、可游园、可 360° 环视的完整府邸。

## 一、场景范围

- 前街与正门：“西门府”匾额门楼、四盏红灯笼、抱鼓石、格扇窗、湿亮石板地、灰瓦举折翘角屋顶、门内三重院纵深可见。
- 一进前院与东侧果园菜圃：仪门、铜香炉、石灯、粉花树；东侧设十字石径、果树、菜畦、花圃、带棚石井、茅草工具棚、柴垛陶罐。
- 二进中院与大厅“积善堂”：三开间梁柱斗拱、格扇门窗、匾额楹联、屏风山水、供案铜炉、烛台供果、梅瓶、太师椅、挂轴、地毯与暖灯笼。
- 三进上房卧室：拔步床（深色玫瑰木构、红帐、幔额、铺盖、枕）、衣架、小柜梅瓶、梳妆台镜凳、山水挂轴、地毯、茶席（矮桌茶具书册、圆凳）、多盏绢灯笼。
- 后园与前园：月洞门“别有洞天”与漏窗、翡翠轩、曲径、池塘锦鲤、荷花荷叶、岸石、曲桥栏杆与灯、重檐六角湖心亭、叠石假山、垂柳、松、竹、芭蕉、花树、密植花灌木、流萤、落花。
- 背景：街市、外围邻屋九座、五层塔、丘陵远山与雾化天际。
- 统一视觉：全场景共享同一套蓝调暮色天空（暖橙地平线→珊瑚→紫罗兰→深蓝）、冷月光 + 暖余晖边缘光 + 北侧冷补光、暖色洗墙灯与竖棱绢灯笼、薄雾、Bloom 与半湿石板反光。

## 二、目录与文件

- `build_ximenfu_v4.py`：主构建脚本（约 7–10 秒生成整场景）。
- `x4_core.py`：材质工厂、几何原语、UV 投影、网格工具。
- `x4_mats.py`：构建时 74 个材质（保存清理后 70 个）：PBR + 图像 + 程序化蓝调天空 + 湿亮石板 + 水 + 竖棱绢灯笼 + 流萤。
- `x4_arch.py`：屋顶、墙、月洞门、梁柱、斗拱、门窗、匾额、绢灯笼等建筑构件。
- `x4_props.py`：家具、屏风、挂轴、器皿、书册、古琴、拔步床等陈设。
- `x4_nature.py`：树、密叶垂柳、松、竹、芭蕉、荷、锦鲤、叠石、远山。
- `x4_site.py`：总平面、院落、大厅、上房、街市与邻屋。
- `x4_garden.py`：月洞门、池塘、曲桥、六角亭、假山、果园菜圃、花灌木、流萤与园灯。
- `x4_stage.py`：程序化暮色天空、冷月光/暖余晖/北侧冷补光布光、曝光、合成器雾与 Bloom、8 个相机。
- `render_v4.py`：按相机批量渲染脚本。
- `export_glb_v4.py`：导出内嵌贴图的 GLB。
- `qa_audit_v4.py`：场景结构与贴图审计脚本。
- `pbr/`：Poly Haven CC0 12 套真实 PBR 贴图（diff/nor/arm）。
- `textures/`：19 张程序化特殊图像贴图（卷轴、屏风、地毯、丝绸、匾额等）。
- `ximenfu_v4.blend`：可编辑工程文件（蓝调暮色版）。
- `export/ximenfu_v4.glb`：自包含 GLB（98,906,828 字节，内嵌 44 张图像）。
- `renders/final/`：7 张 1280×720 蓝调成图 + 1 张 2048×1024 等距柱状全景 + 七景总览。
- `viewer/西门府全景.html`：纯 WebGL 单页 360° 全景查看器（拖动/惯性/缩放/全屏/自动环视），已更新为蓝调全景。
- `qa/audit_v4.json`、`qa/check_export.log`：最新审计与导出回读结果。

## 三、复现命令

```bash
# 1. 构建场景
/home/user/tools/blender-5.3.1-linux-x64/blender --background --factory-startup --python build_ximenfu_v4.py

# 2. 渲染单张/多张透视成图（-t 1 单线程，避免云主机高负载）
/home/user/tools/blender-5.3.1-linux-x64/blender -t 1 --background ximenfu_v4.blend --python render_v4.py -- \
  --cams Cam_Gate,Cam_Court,Cam_Hall,Cam_Garden,Cam_Inner,Cam_MoonGate,Cam_Aerial \
  --res 1280x720 --samples 12 --out renders/final

# 3. 渲染 360° 等距柱状全景（分辨率固定 2048×1024）
/home/user/tools/blender-5.3.1-linux-x64/blender -t 1 --background ximenfu_v4.blend --python render_v4.py -- \
  --cams Cam_Pano --samples 16 --out renders/final

# 4. 结构审计
/home/user/tools/blender-5.3.1-linux-x64/blender -t 1 --background ximenfu_v4.blend --python qa_audit_v4.py

# 5. 导出 GLB
/home/user/tools/blender-5.3.1-linux-x64/blender -t 1 --background ximenfu_v4.blend --python export_glb_v4.py
```

## 四、全景查看器

`viewer/西门府全景.html` 为单文件自包含页面，以 WebGL 对 2048×1024 等距柱状图做逐像素重投影：拖动环视、松手惯性、滚轮/双指缩放、方向键、自动环视、复位、全屏；WebGL 不可用时自动回退为静态全景图。图片与页面已按蓝调版重新上传发布。

## 五、参考作品与落地要点

检索了瑞云渲染大赛、Blender Artists、D5 渲染社区等公开的优秀作品，提炼并落实到本版：

- 第四届瑞云渲染大赛《闹天宫》：冷蓝紫暮色 + 暖灯的冷暖对撞、雾中宫阙层次、门洞暖光焦点 → 本版蓝调暮色天空、暖色洗墙灯、门楼纵深框景。
- 第五届瑞云渲染大赛《荒园入画游》与第四届《拜拜，下次再见》：园林的满构图绿意、月洞门/漏窗框景、池水倒影与雾中木构 → 月洞门框翡翠轩、池面暖灯倒影、花灌木加密、柳帘加密、流萤。
- Blender Artists《Twilight Sanctuary》：暖色障子窗光洗木构 + 紫色轮廓光勾屋顶 → 冷月光与北侧冷补光分离屋顶剪影、暖窗纸与洗墙灯。
- D5《徽风古镇 烟雨万安》与古亭夜景素材：雾中塔与合院、蓝夜暖窗、雨后地面反光 → 鸟瞰暖窗层次、塔院剪影、半湿石板高光。
- 所有参考只借光影、构图、层次与材质处理，不照搬具体模型与画面。

## 六、素材来源

- 贴图：Poly Haven（CC0）——brick_wall_11、grey_roof_tiles_02、dark_wood、dark_wooden_planks、smoked_walnut_veneer、old_wood_floor、precast_stone_paving、granite_tile、monastery_stone_floor、floral_jacquard、plastered_wall_03、stone_floor。
- 天空：由 `x4_stage.py` 程序化生成蓝调暮色渐变、日落余晖、云带、月亮与月晕，不再使用日间 HDRI。
- 其余程序化图像（书法匾额、山水屏风、挂轴、地毯、织纹）由 `textures/gen_textures.py` 本地生成。
- Blender 插件库用中英文检索材质/贴图类插件无结果，仍采用真实 PBR 贴图 + 程序化节点资产路线。