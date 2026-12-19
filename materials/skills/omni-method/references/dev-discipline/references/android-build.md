# Android 与 Gradle 实测坑

基线：Kotlin 2.4.20、AGP 8.13.2、Gradle 8.14.4、JDK 21、compileSdk 36、Compose BOM 2026.06.01。

## 一、`gradlew` 可能根本不能用

`gradlew.bat` 会去 `GRADLE_USER_HOME\wrapper\dists` 找发行包，没有就现下 `services.gradle.org` 的 zip。国内这条链极慢，表现为「卡在 Starting Daemon」很久。

判定：

```powershell
Test-Path "$env:GRADLE_USER_HOME\wrapper\dists"
```

为空就直接用系统装好的 Gradle，版本对齐即可：

```powershell
& 'D:\Dev\gradle-8.14.4\bin\gradle.bat' -p $repo <tasks>
```

## 二、`--offline` 会让 Compose 整段消失

这是最坑的一条。加 `--offline` 后，Gradle 无法校验依赖元数据，配置阶段会静默降级，Compose 运行时整块掉出 classpath。

表现：报 `Unresolved reference 'Composable'`、`'Modifier'`、`'Box'`、`'dp'`、`rememberScrollState`、`lifecycleScope` 等基础符号，几百上千条。

**看到基础符号集体缺失，先怀疑 classpath，不要怀疑代码。**

判定：去掉 `--offline` 重跑。同样代码从 1069 条错误降到 36 条，说明前面全是假错。

真正缺件时（如 KSP、coroutines 未缓存）`--offline` 会明确报 `Could not resolve`，那种才是真缺。

## 三、资源重复

`values-*` 目录里如果有按功能拆分的 xml（`pdf_outline.xml`、`read_aloud_controls.xml`），而 `strings.xml` 里又合并了同名 key，会报：

```
Resource and asset merger: Duplicate resources
[string-en/xxx] ...values-en/strings.xml
```

这是分支演进期「拆分文件 → 合并进 strings.xml」留下的旧文件。

修法：把旧拆分 xml 移出资源目录（我放到 `_quarantine/`，不删源），保留 strings.xml。修完 `processAppDebugResources` 会转 UP-TO-DATE。

批量检查同目录所有 xml 的 key 是否与 strings.xml 重复，一次清干净，不要报一个修一个。

## 四、图标引用缺失

`mipmap-anydpi-v26/*.xml` 引用的自适应图标（`ic_launcher_art`、`ic_launcher_fore_blank`、`ic_launcher_mono_sphere` 等）如果所在的 drawable 不在树里，AAPT 会一次报几十个找不到。

原因通常是源码树取自某个删过图标的分支，而引用没跟着改。

修法：从主分支 `git archive` 出整个 `app/src/main/res`，按缺失清单补齐，已存在的跳过。不要一个个手补。

## 五、构建耗时基线

同一台机器（i7-13650HX、20 线程、15.8GB、SSD）：

- 首次全量 `:app:compileAppDebugKotlin`：约 613 秒（含依赖下载和 KSP）。
- 单文件改动后增量：约 30 秒。
- CI 的 `Verify (unit tests)`：14~17 分钟，且多次 cancelled。
- CI 的 `Package Debug APK`：中位 3 分钟。

结论：提速要加在「判定」上，不是加在出包上。本机判定 30 秒对 CI 15 分钟，约 30 倍。

## 六、判定站的正确做法

1. 基线必须单一。混了两条分支的树永远不可编译，判定结果没有意义。
2. 每次判定前确认树是干净的：`git status --porcelain` 为空，或明确知道有哪些本地改动。
3. 判定命令只跑编译，不跑打包：`:app:compileAppDebugKotlin`。
4. 需要连测试码时加 `:app:compileAppDebugUnitTestKotlin`。
5. 统计错误时不要在同一管道截断，先落盘再统计。
6. 输出只保留三行：EXIT、SECONDS、GREEN/RED 加缺失符号清单。

## 七、本地属性

- `local.properties` 里 `sdk.dir` 用双反斜杠或正斜杠：`sdk.dir=D:\\Android\\Sdk`。
- `app/src/main/assets` 目录如果被排除出包，构建会报找不到，建个空目录即可。
- 缺 NDK 时不要跑需要 native 的任务，先看 `build.gradle` 有没有 externalNativeBuild。

## 八、不要把「编译过」当成「功能对」

编译只证明符号能解析。功能对不对要靠单测和真机。两道验收缺一不可。