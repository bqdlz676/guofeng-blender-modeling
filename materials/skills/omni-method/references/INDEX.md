# 总工法手册 · 原文索引（唯一技能 omni-method 的 references/）

所有技能已并入 `omni-method`：日常只读 `../SKILL.md`；需要原文或可执行脚本时按本索引到 `references/<技能名>/` 取。所有内容都是照做的方法或工具，不是最终验收标准；原文与脚本只存一份。

各篇原文按最适合它的语言呈现，读原文时按原文语言理解，引用保持原语言：

- 中文：中国思想与审美方法（庄子、王阳明、谈美与意境、剑来、李白与李贺诗境）、写作与项目规则（开发铁律、落文史志、项目奖惩法）、Windows 清理（本机中文路径环境）。
- English：工程与工具（Kotlin 踩坑、Compose 界面、superpowers、repo-native-refactor、ui-ux-pro-max、REA）、导演式氛围编程（xQc 的英语直播语境）、Blender 工具族 28 篇（Blender API 与界面术语均为英文）。
- Deutsch：设计系统（包豪斯、乌尔姆、DIN 与瑞士网格的排版设计传统）。
- العربية：童话与寓言美学（《卡里莱与笛木乃》《一千零一夜》的口传寓言传统）。

## 一、工程与设计

- `references/kotlin-footguns/`（English）Kotlin/Compose/Android 踩坑与 `skills/footgun-scan/scripts/scan.py`。
- `references/compose-screens-footguns/`（English）Compose 界面与交互陷阱。
- `references/superpowers/`（English）写码方法论（计划、调试、评审、技能写作）。
- `references/repo-native-refactor/`（English）按仓库原生风格做评审与重构。
- `references/design-system/`（Deutsch）三层令牌、组件规格与幻灯片脚本。
- `references/ui-ux-pro-max/`（English）UI/UX 风格、配色、字体、可访问性（`scripts/search.py`）。
- `references/pc-junk-cleaner/`（中文）电脑垃圾清理脚本。

## 二、自建方法（照做，不显形进产品）

- `references/dev-discipline/`（中文）开发铁律手册：落文派单、三层分离、验收、修红、汇报。
- `references/luowen-history/`（中文）落文史志：落文项目的坑、元规律与作废安排。
- `references/zhuangzi-method/`（中文）庄子方法论（含 `scripts/check_leak.py`）。
- `references/yangming-method/`（中文）王阳明方法论（含 `scripts/check_leak.py`）。
- `references/tanmei-yijing-aesthetics/`（中文）谈美与意境：先过工艺底线，再按距离、虚实、节奏、小美好与缺席做视觉意境。
- `references/fable-aesthetics/`（العربية）童话美学：意象、母题三现、通感与留白写法。
- `references/jianlai-aesthetics/`（中文）剑来美学：文气、单章无敌、器物载道、小美好调压。
- `references/libai-lihe-aesthetics/`（中文）李白李贺诗境方法：太白一路以气驭象、开门见山、夸张落地、明底固有色；长吉一路把情绪冻进物象、暗底亮色、通感错位、时空折叠、以典喻感、锦囊苦吟；附原典出处 `source-notes.md`。
- `references/mystery-revival-setting/`（中文）项目奖惩法：项目运行方法，用正向奖励与负向奖励约束和驱动整个项目。
- `references/xqc-vibe-coding/`（English）导演式氛围编程：给参考、先核心、问好玩、实时调参。
- `references/rea/`（English）REA 逆向工程原典（`.agents/skills/`、`android-guide/`、`apk-signature.md`）。

## 三、Blender 工具族（28 个，English，上游 blender-skills 原样）

- 核心与出图：`blender-core`（`scripts/run_in_blender.py`）、`blender-scene-setup`、`blender-rendering`、`blender-lighting-lookdev`、`blender-camera-framing`、`blender-compositing`、`blender-export-pipelines`。
- 建模与材质：`blender-hardsurface-modeling`、`blender-sculpting`、`blender-retopology-uv`、`blender-texture-baking`、`blender-pbr-materials`、`blender-stylized-npr`、`blender-geometry-nodes`、`blender-environment-kits`、`blender-weather-fx`、`blender-gaussian-splats`。
- 角色与动画：`blender-character-rigging`、`blender-facial-shapekeys`、`blender-animation`、`blender-clothing`、`blender-hair-grooming`、`blender-simulation`。
- 工程与交付：`blender-addon-development`、`blender-asset-qa`、`blender-game-optimization`、`blender-pipeline-automation`、`blender-video-editing`。

以上路径均在 `references/` 下，各目录内含 `SKILL.md` 与所需脚本。