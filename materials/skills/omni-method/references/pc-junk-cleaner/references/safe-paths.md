# 各平台公认可安全删除的路径清单

> 用途：供 agent 在生成清理脚本或与用户核对清理项时参考。所有项在删除前都应向用户展示确认。
> 风险标注：✅ 安全可删（系统可自动重建）；⚠️ 需谨慎/确认；🚫 绝不删除。

## Windows

| 路径 | 说明 | 风险 |
|------|------|------|
| `%TEMP%`、`%LOCALAPPDATA%\Temp` | 用户临时文件 | ✅ |
| `C:\Windows\Temp` | 系统临时文件 | ✅ |
| `C:\$Recycle.Bin` | 回收站 | ✅ |
| `C:\Windows\SoftwareDistribution\Download` | Windows 更新缓存 | ✅（删除后更新需重新下载） |
| `C:\Windows\Prefetch` | 预读取文件 | ✅ |
| `%LOCALAPPDATA%\Microsoft\Windows\Explorer` | 缩略图缓存 | ✅ |
| `C:\Windows\Temp` | — | ✅ |
| Edge/Chrome/Firefox 的 Cache、Code Cache | 浏览器缓存 | ⚠️ 需确认（清登录态/离线数据） |
| `%LOCALAPPDATA%` 下各软件 Cache | 软件缓存 | ⚠️ 需逐条确认 |
| `C:\ProgramData\Microsoft\Windows\WER` | 错误报告 | ⚠️ |
| 旧安装包（.msi/.exe 安装缓存） | — | ⚠️ 确认后 |
| 用户文档/图片/视频/下载个人文件、桌面内容、程序本体 | — | 🚫 |

## macOS

| 路径 | 说明 | 风险 |
|------|------|------|
| `~/Library/Caches/*` | 各应用缓存 | ✅ |
| `/tmp`、`/var/tmp/*` | 临时文件 | ✅ |
| `~/Library/Logs/*` | 用户日志 | ✅ |
| `~/Library/Saved Application State/*` | 应用状态 | ⚠️ |
| `~/Downloads` 中个人文件 | — | 🚫 |

## Linux

| 路径 | 说明 | 风险 |
|------|------|------|
| `/tmp/*`、`/var/tmp/*` | 临时文件 | ✅ |
| `~/.cache/*` | 用户缓存 | ✅ |
| `~/.cache/thumbnails/*` | 缩略图缓存 | ✅ |
| 包管理器缓存（apt clean / dnf clean all / pacman -Sc） | 软件包缓存 | ✅ |
| 旧内核（`/boot`） | 需先 `uname -r` 确认当前内核 | ⚠️ 默认不动 |
| `~/Documents`、`~/Pictures`、`~/Downloads` 个人文件 | — | 🚫 |

## 通用铁律

1. 删除前必须向用户展示将被清理的具体路径清单。
2. 被占用的文件/目录删不掉属正常，跳过并继续，不要中断整个脚本。
3. 深度清理项（浏览器缓存、软件缓存、旧系统文件、旧内核）必须逐条征得同意。
4. 任何"我不认识/不确定是什么"的路径，一律先问用户，绝不默认删除。
