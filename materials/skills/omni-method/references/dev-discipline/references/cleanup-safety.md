# 清理类任务的安全判定

目标是「删干净」，不是「删得多」。核心是把「真残留」和「只是路径变了」分开。

## 一、真残留的判定

一个登记项算残留，要同时满足：

1. 它指向的目标路径确实不存在。
2. 目标程序也没有出现在别的路径（不是搬家了）。
3. 它不会因为系统自动修复而恢复。

只满足第一条就删，会删掉正常软件的注册信息。

## 二、分别怎么判

**幽灵卸载条目**（「应用和功能」里的空壳）：`DisplayName` 有值，但 `InstallLocation` 和 `UninstallString` 都为空，或者 `UninstallString` 指向的 exe 不存在且不是 `msiexec`。

**失效开机自启**：`Run`/`RunOnce` 的值里提取出的 exe 路径不存在。

**失效服务**：`Win32_Service.PathName` 展开环境变量、去掉引号后，exe 不存在。注意排除系统服务。

**失效计划任务**：`Actions.Execute` 展开环境变量并补 `System32` 后不存在。注意 `shutdown` 这类相对名是合法的。

**死快捷方式**：目标路径不存在**还不够**。还要看这个程序是不是装到别处了。判定方法：拿快捷方式所在的文件夹名（通常就是软件名）去比对已安装程序列表和 `Program Files`、`Program Files (x86)`、`%LOCALAPPDATA%\Programs`、各盘根目录的子目录名。比对上了就是「路径变了」，不要删。

**失效外壳扩展**：`InprocServer32`/`LocalServer32` 指向的 dll 或 exe 不存在。删之前先排掉系统自身的（`C:\Windows\System32` 下的）。

## 三、最容易漏的一处

删了 CLSID 本体，图标还在资源管理器里显示。

原因是还有两个地方挂着它：

- `HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\MyComputer\NameSpace\{GUID}`
- `HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\Desktop\NameSpace\{GUID}`

必须一起删，然后重启 explorer 才生效：

```powershell
Stop-Process -Name explorer -Force; Start-Sleep 3; Start-Process explorer.exe
```

同类还有：`HKCU\Software\Classes\<ProgID>`、各扩展名下的 `OpenWithList\xxx.open`、`MuiCache`、`DOMStorage`、`AppHost\IndexedDB`、`CloudStore` 里的磁贴记录、`PushNotifications\Backup`、`HostActivityManager\CommitHistory`。

一个软件装过的痕迹分散在十几个位置，只搜主键名会漏。搜的时候用 `reg query /s /f <keyword>` 全域搜一遍，把命中项分类。

## 四、删除顺序

1. 只读扫描，出报告，不删任何东西。
2. 报告分两类：确定残留、疑似残留。
3. 确定残留可以直接删；疑似残留列出来问。
4. 删之前逐项备份：注册表用 `reg export`，文件用 `Copy-Item`，计划任务用 `Export-ScheduledTask` 存 xml。
5. 备份目录按时间戳分层，日志写在备份目录里。
6. 删完复查，复查命令和扫描命令用同一套判定逻辑。

## 五、不动的范围

- 回收站：属于用户可恢复数据，体积再大也不擅自清。
- 用户文档、下载、桌面里的个人文件。
- 名称里没有目标关键词、无法确认归属的备份目录（如 `.nvph`、`cross.zip` 这种盲盒文件）。
- 系统自带组件（`C:\Windows\System32` 下的 dll）。

## 六、执行形态

- 非管理员权限下 `sc delete`、HKLM 写入、系统计划任务会失败。不要反复试，直接报清单等提权。
- 脚本要能容忍「文件被占用删不掉」，跳过并记录，不要因此中断整个流程。
- 长脚本先落盘为 `.ps1` 再执行，不要在单条命令里塞几百行，否则出错难定位。
- 脚本跑之前先 dry-run 一遍：把 `Remove-Item` 换成 `Write-Output`，确认清单对。

## 七、报告怎么写

一项一项列，写清：删了什么、在哪、多大、能不能恢复。

不要写「已清理完毕，无残留」这种结论句。要写复查命令和它的输出。

如果还有没删的，明确列出来并说明原因（需要提权 / 归属不明 / 属于用户数据）。