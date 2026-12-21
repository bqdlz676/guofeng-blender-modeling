# Blender MCP 实时连接说明（云端桌面可见）

用途：让用户能在云电脑桌面（VNC :99）实时看着改模；后续补丁可经 MCP 在已打开的 Blender GUI 会话里执行，改完直接看到。

## 已装组件
- Blender 5.3.1：`/home/user/tools/blender-5.3.1-linux-x64/blender`，DISPLAY=:99.0 启动并打开 `blender-daguanyuan/daguanyuan_full_white.blend`。
- 插件：`MCP for Blender 2.9`（源 `/home/user/tools/blender-mcp/addon.py`，安装为 `~/.config/blender/5.3/scripts/addons/blender_mcp_addon.py`，已启用并保存偏好），协议 v22，随 Blender 启动自动监听 `127.0.0.1:9876`。
- MCP 服务器：`uvx mcp-for-blender`（原 blender-mcp），stdio 方式被客户端拉起；连接日志 `Connected to Blender at localhost:9876`。
- 调用助手：`python3 /home/user/tools/blender-mcp/mcp_call.py list | call <tool> '<json>' | code <py文件>`。

## 常用
- 取场景：`mcp_call.py call get_scene_info '{}'`
- 执行代码：`mcp_call.py code /tmp/xxx.py`（在 GUI 进程里跑，返回 print 文本）
- 截图看桌面：`DISPLAY=:99.0 import -window root out_wm/desk.png`
- 视口设机位：O2 全园 (0,-63,38)→(0,8,4.5)；L3 藕香榭 (15,-42,2.2)→(36.5,-37,3.6)，SOLID+STUDIO+MATERIAL+CAVITY BOTH，关 overlays。

## 注意
- 云主机仅 4GB 内存且无 GPU（llvmpipe 软件 GL），GUI 开着时占 ~2.7–3.3GB；此时不要再并行跑 `blender -b` 批处理，改模走 MCP 在 GUI 进程内做，或先关 GUI。
- 视口显示属于建模预览，不是 Cycles 出图；云端仍不出成图。
