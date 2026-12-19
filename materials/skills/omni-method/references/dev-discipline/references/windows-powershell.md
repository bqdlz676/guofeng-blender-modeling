# Windows 与 PowerShell 实测坑

全部来自本机（Windows 11、PowerShell 7.6.4）实际踩过的，不是推测。

## 一、PowerShell 语言坑

**`$args` 是自动变量**。给它赋值会污染 `@args` splatting，表现为参数全丢、命令行为异常。用 `$gargs` 之类的名字。同理避开 `$input`、`$error`、`$host`、`$pid`。

**变量名大小写不敏感**。`$l`（小写 L）和 `$L` 是同一个变量。曾因此报 `Method invocation failed because [PSCustomObject] does not contain a method named 'Add'`：`$L` 本来是一个 List，被 `foreach ($l in $deadLnk)` 覆盖成了对象。改用 `$ln`。

**`&&` 和 `||` 要 PowerShell 7 以上**。5.1 不支持，会解析报错。用 `;` 只能顺序执行，不判成败。

**单引号是字面量，双引号会展开变量**。路径里有中文和空格时必须双引号包住，或直接 `-LiteralPath`。

**`-Path` 会解释通配符**，`[]` 和 `*` 都会出问题。精确路径一律用 `-LiteralPath`。

**多行文本用单引号 here-string**：`@'` 换行、内容、换行、`'@` 顶格。

**调用带空格的可执行文件路径**用 `&`，参数分开传：`& "C:\Program Files\App\app.exe" --flag`。

## 二、注册表坑

**`reg.exe` 用短根名**：`HKCU`、`HKLM`。PowerShell 的 `HKCU:\` 不能直接喂给 `reg`。

**PSPath 带前缀**：`Microsoft.PowerShell.Core\Registry::HKEY_CURRENT_USER\...`。要用 `reg` 就得去掉这段前缀。

**读默认值**用 `(Get-ItemProperty $path).'(default)'`，不是 `.Default`。

**删值用 `Remove-ItemProperty -Name`，删键用 `Remove-Item -Recurse`**。`reg delete` 只能删键。

**`reg query /s /f` 命中判断**：`/f` 搜的是值，加 `/k` 搜键。搜完要区分「命中的是键路径本身」还是「键里某个值含有这个词」，前者可整键删，后者只能删值。

**搜索会输出 "End of search: 0 match(es) found."**，统计命中数时要把这行排除，否则永远大于 0。

## 三、权限

先判定：

```powershell
([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
```

非管理员做不了：`sc.exe delete`、HKLM 写入、部分 `Remove-Item` 到 Program Files、`Unregister-ScheduledTask` 于系统任务。

遇到这些不要反复重试，直接报「需要提权」并列出清单。

**文件带 DENY ACL 时删不掉**，先 `icacls <path> /reset /T` 或 `/remove:d Users`，再删。

## 四、进程与系统对象

**`Win32_Service.PathName` 含引号和环境变量**。判定文件是否存在要先：
`[Environment]::ExpandEnvironmentVariables($p.Trim('"'))`，再正则提取 `.exe` 路径。

**`Get-ScheduledTask` 的 `Actions.Execute` 可能是相对名**（`shutdown`、`sc.exe`）。要补 `$env:SystemRoot\System32\` 再判存在，否则全是假阳性。

**枚举计划任务时同一个任务可能返回多条 Action**，统计要去重。

**`Get-Process` 拿不到某些受保护进程的 Path**，空值不等于不存在。

## 五、网络

实测下行速度（本机，千兆宽带，2026-12）：

- GitHub 直连约 0.06 MB/s，clone 会停滞。
- 六个 GitHub 镜像（ghfast、gh-proxy、ghproxy.net、moeyy、llkk、ghproxy.cc）全部 403、超时或 DNS 失败。
- Maven 阿里、华为、腾讯镜像约 0.12 MB/s。
- `dl.google.com`（Google Maven）约 2.96 MB/s，可用。
- 豆包 CDN（`aka.doubaocdn.com`）约 3.0~4.5 MB/s，是最快的一条。

结论：拉仓库、拉大文件走「云主机打包 → 豆包 CDN → 本机下载」，不要硬刚 GitHub。

**下载前先 HEAD**：

```powershell
Invoke-WebRequest -Uri $u -Method Head -MaximumRedirection 5 -TimeoutSec 20 -UseBasicParsing
```

看状态码和 `Content-Length`，对不上就别下。

**下载用 `-OutFile`**，不要读进内存再落盘。

## 六、编码与中文

- 脚本首行 `chcp 65001 > $null`，否则中文输出乱码。
- 写文件用 `-Encoding utf8`。
- `Set-Content` 默认编码在旧版本是 ANSI，会吃掉中文。
- tar 打包再解压，非 ASCII 文件名可能乱码（`鍐欑爜` 这种）。不影响构建时可以先忽略。

## 七、清理类命令的安全顺序

1. 先 `Get-ChildItem` 列出来，打印数量和大小。
2. 再 `Copy-Item` 备份到独立目录。
3. 最后才 `Remove-Item`。
4. 每一步都写日志到文件，不要只靠屏幕输出。

详细判定见 `cleanup-safety.md`。