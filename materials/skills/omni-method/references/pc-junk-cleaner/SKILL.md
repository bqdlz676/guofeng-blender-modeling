---
name: pc-junk-cleaner
description: 清理电脑垃圾、释放磁盘空间、处理C盘/系统盘满、电脑卡顿或开机慢。当用户说"清理电脑垃圾、清理C盘、释放空间、磁盘清理、电脑卡顿/运行慢、生成清理脚本、磁盘空间不足"等时使用。支持 Windows(.bat)、macOS(.sh)、Linux(.sh)，自动探测系统并生成安全的保守版或深度版清理脚本，删除前先预览、执行后报告释放空间。
---

# PC Junk Cleaner

## 总流程（必须按序执行）

1. **确认系统与盘符**：询问/确认目标系统（Windows / macOS / Linux）与要清理的盘（默认系统盘）。Windows 常见为 `C:`。
2. **选择清理等级**：默认「保守安全」；仅当用户明确要求深度清理、或磁盘空间极度紧张时用「深度清理」。**未经用户确认不得执行深度清理**。
3. **扫描估算**：先统计目标目录当前占用（见下），向用户展示预估可释放空间，让用户确认要清理的项目清单。
4. **生成脚本**：用 `scripts/` 中的模板按系统生成清理脚本，写入项目目录。
5. **执行并报告**：执行脚本后回读，核对已清理项目与释放空间，给出简明结果与风险提示。

> 安全底线：**绝不删除**用户文档、图片、视频、下载中的个人文件、桌面内容、程序本体、以及任何用户明确点名保留的项目。删除属不可逆操作，任何非公认可安全删除的路径都要先征求用户同意。

## Windows 清理（核心，用户常用 .bat）

### 生成方式
用 `scripts/gen_cleanup_bat.py` 生成 `.bat`，或直接套用 `scripts/windows_cleanup_template.bat` 按需增删条目。脚本必须包含：

- 顶部 `@echo off` + `setlocal`，用 `chcp 65001>nul` 支持中文输出；
- 每个清理项用 `if exist "路径" ( ... )` 保护，删除前 `echo` 打印将清理内容；
- 用 `rd /s /q` 清目录、`del /f /q` 清文件，**路径必须用引号包裹**（含空格）；
- 结尾汇总打印已执行的项目，`pause`（交互运行时）。

### 保守安全项（默认）
- `%TEMP%`、`%LOCALAPPDATA%\Temp`
- `C:\Windows\Temp`
- 回收站：`rd /s /q C:\$Recycle.Bin`
- Windows 更新缓存：`C:\Windows\SoftwareDistribution\Download`
- 预读取 `C:\Windows\Prefetch`
- 缩略图缓存：`%LOCALAPPDATA%\Microsoft\Windows\Explorer`

### 深度清理项（需用户确认）
- 浏览器缓存（Edge/Chrome/Firefox 的 Cache、Code Cache）
- 各软件缓存（`%LOCALAPPDATA%` 下的特定 App 缓存目录）
- 旧安装包、下载目录中明确的安装缓存
- Windows 旧系统文件（`Dism /Online /Cleanup-Image /StartComponentCleanup`，需管理员）
- 系统日志、错误报告（`C:\ProgramData\Microsoft\Windows\WER`）

> 深度清理前必须逐条向用户列明将删除的路径，取得同意后才生成/执行。

## macOS 清理

用 `scripts/gen_cleanup_sh.py`（system=macos）或 `scripts/macos_cleanup_template.sh`。保守项：
- `~/Library/Caches/*`（各应用缓存）
- `/tmp`、`/var/tmp` 中过期文件
- `~/Library/Logs/*`
- 系统日志（需 sudo）：`sudo rm -rf /private/var/log/asl/*`

## Linux 清理

用 `scripts/gen_cleanup_sh.py`（system=linux）或 `scripts/linux_cleanup_template.sh`。保守项：
- `/tmp/*`、`/var/tmp/*`
- `~/.cache/*`
- 包管理器缓存：`apt clean` / `dnf clean all` / `pacman -Sc`
- 旧内核（深深度，需先 `uname -r` 确认当前内核后再决定是否清理，默认不动）

## 报告格式

执行完按此模板输出：

```
已清理：
- Temp 临时文件：约 XX MB
- 回收站：约 XX MB
...
预计共释放：约 XXX MB
剩余空间：C 盘可用 X GB
```

## 常见坑

- `.bat` 在含中文路径/中文输出时务必 `chcp 65001>nul`，否则乱码或路径匹配失败。
- 回收站路径 `$Recycle.Bin` 的 `$` 在批处理中需原样书写，不要用变量转义。
- 正在被占用的文件删不掉属正常，脚本要容忍并跳过，不要因此报错中断。
- 深度清理项通常需要管理员权限（`runas` / 右键以管理员身份运行），脚本顶部提示用户。

## 资源

- `scripts/gen_cleanup_bat.py`：按传入的清理项列表生成 Windows `.bat`
- `scripts/gen_cleanup_sh.py`：生成 macOS/Linux `.sh`
- `scripts/windows_cleanup_template.bat`、`scripts/macos_cleanup_template.sh`、`scripts/linux_cleanup_template.sh`：可直接改用的模板
- `references/safe-paths.md`：各平台公认可安全删除的路径清单与风险标注
