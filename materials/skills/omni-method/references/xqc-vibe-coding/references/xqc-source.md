# xQc 用 AI 做游戏：来源档案与原文摘录

> 研究时间：2026-12-18。范围：xQc（Félix Lengyel）2026-12-08 至 12-14 直播用 Claude Code／OpenAI Codex（GPT-6.3 Astra）做 Roblox《Rot Run》与 UE5《Sable Ring》等原型全过程；含 12-13 Lauren Tan（@poteto，SpaceX/xAI Grok Bot）与 Thariq Shihipar（@trq212，OpenAI，前 Claude Code）84 分钟连麦、@0xCodila 整理的 40 条心法、Tibo Sottiaux（Codex 负责人）128 subagent + persistent mode 提示。
> 性质：二手报道与连麦切片/速记，不是逐字全文；英文原话照录，中文为操作化译述。引用前回本文件末尾链接核对。

## 一、时间线（观察）

- 12-08：Claude Code + Roblox Studio MCP，零代码做 GTA 式岛屿搜打撤（工作区项目名 Rot Run）。他说自己完全不懂 Git："Do that Git thing. I don't know what it is, but just do it."
- 12-09~10：开多个 Claude 会话分车/岛/画面/玩法；喊 "Swarm it" 起子代理群；同期 53 agent 把电脑干崩；Claude meter 显示数日 Extra spend 约 $8,215–8,340；翻车点：任务重复、版本不一致、旧版动画与新场景冲突、agent 互抢文件。
- 12-11：发现 Opus/Sonnet；Grok Bot 的 Lauren Tan 转发称他 "generational prompter"；他也承认 "I'm overspending on useless prompts but I CANT STOP."
- 12-11~12：GPT-6.3 Astra 发布，转 Codex；让不同模型做宝箱盲选，最爱 4 个里 3 个来自 Astra；令 Claude「Self-fire」并写交接文档给 Astra；评价：Astra token 效率高，Claude 更擅长解决问题。
- 12-12：Tibo 给 128 subagent + persistent mode 配置并警告 "This will destroy your usage."；xQc 说要用 "exclusively rageprompting and swarming. Zero knowledge, Zero lines of code."
- 12-13：转 UE5.9（Unreal MCP），一晚做 9 个原型：Sable Ring（中世纪 roguelite，Slay the Spire 式地图 + 魂系战斗 + 跨局体力/伤害继承）成为他最爱；Board Man 滑雪原型画面炫但无玩法，试玩后 "This is fcking straight dog sht… Fire everybody and close the chat… Delete all the files… basically a virus."；另有鱼缸、60 秒装车撤离（The Last Drive）等；The Last Drive 配乐获 "You did something that I didn't even know I wanted."
- 12-13：Lauren Tan + Thariq 连麦 84 分钟（B 站熟肉 BV1TnCXzQE5G，原 YouTube a-r0b7G6d6I）；当场手搓 3D 登山赛车；要点：核心好玩先做、Bible、参考图/录屏、F5 调参、pstack/自定义 Skill、少 swarm 独立任务、extra high 不 ultra。
- 12-14：肉身翻滚视频喂 Codex，几分钟后 Sable Ring 骑士照做翻滚；随后录 25 个动作；高呼 "HOLY GAME OF THE YEAR"，冷静后问 "What if this is the beginning of a new era?"；乒乓项目按 AI 指示用贴纸自制动捕点位、拿刷子当球拍。
- 其余：ElevenLabs MCP 加旁白/音效/随倒计时升压配乐（block→BONK、hit→KA-BLOW、kick→SHPANK；60 秒 D 小调 120BPM 悬疑循环，30 秒加鼓、45 秒加码）；Asmongold 12-14 用 Codex 约 14 分钟做出蟑螂游戏《Roach Raid》。

## 二、xQc 原话与操作化含义（摘）

- "Stop thinking and start doing, man." → 先跑最小可玩版本。
- "Tell the other agents when I say swarm I mean open up a bunch of sub agents and start macrotasking." → 子代理并行拆大任务（后来被工程师纠正：只并行独立任务、只开少数）。
- "You need to execute the code. That's your job. My job is to write slop prompt. Do your job. I'll do my job." → 导演与执行分工；但要接 rewrite 保真，不真的写烂 prompt。
- "It's basically a virus." / "Delete all the files that come along with it, cause I'm not gonna have this on my computer." → 核心不成立就止损删库（工程里先留回滚点）。
- "Buddy, we're making a real game. We're like Blizzard design in here." → 别把高端目标降格成浏览器小玩具。
- "Don't gaslight me. You came up with this by yourself." / "I prompt, you give me solutions." → 禁止 AI 擅自改需求与甩锅。
- "Why should the knight pull off his somersault equally well every single time? If you were the one rolling, you wouldn't do it perfectly every time." → 动作/手感要有自然变化，不机械复刻。
- "Do that Git thing. I don't know what it is, but just do it." → 不懂原理也必须版本控制。
- "I'm overspending on useless prompts but I CANT STOP." → 自省：模糊需求最烧钱。
- "This is basically a virus / Fire everybody and close the chat." → 止损。
- "Is it fun? Uh no." / "I would get bored of this game in like 10 seconds." → 10 秒腻＝失败。
- "Oh my God! That's brilliant!" / "HOLY GAME OF THE YEAR." / "What if this is the beginning of a new era?" → 命中时的真实反应；把原因写进 taste。
- "If what you're about to do turns out well, we're going to change the world, okay?" → 给单一动作最高注意力："focus all its attention on the roll for now."
- "Astra has now been promoted and hired into the main squad. The Avengers are now assembled." → 按实绩换主模型，保留对照测试。
- "You just cook something for me, a one of one that will change the world." → 超预期独一份；但需落到可感细节。
- "Give references, then react." / "Show, don't just tell." → 先参考后反应。
- "No, I'm not doing all that. Okay, I'll do it." / "I think I'm working for him. The whole point was that he was supposed to be working for me." → 让 AI 列缺失动作清单、用户肉身供数据；导演也被 AI 反向驱动（要防跑偏）。

## 三、84 分钟连麦 18 条（B 站 @上山打打酱油 评论区整理，观察+转述）

1. 土豆姐：不懂行话先让 AI 列术语与实例对照表；宏观描述只搭架子，精细控场靠准确词汇。
2. Thariq：检验指令清不清楚——说给几个真人听，大家脑中画面一致，AI 通常能做对。
3. 土豆姐：复杂任务先挂一段纯文字规则（Skill），倒出全部口语想法让 AI 改写成不失原意的专业方案，确认后再开工。
4. 土豆姐：别照搬复杂插件；让 AI 把你的每一次纠错存成可复用规则。
5. 土豆姐：少用空泛形容词，丢参考图或作品链接让 AI 逆向拆解，配合持续运行模式反复比对到达标。
6. 土豆姐：长任务中途要 AI 定时发半成品预览，方便拉回方向。
7. Thariq：长期项目沉淀进 Project Bible 或可视化工作台，每个新会话先读档。
8. 土豆姐：先拿粗糙原型把最核心体验跑顺，别先死磕外观；核心最花时间。
9. Thariq：核心与氛围可并行——外观耗时任务后台跑，前台测极简核心。
10. 土豆姐：方向拿不准让 AI 一次出多个粗糙小样做选择题；强依赖别盲目拆多代理（沟通损耗拖慢）。
11. 土豆姐：复杂项目内置实时调参面板，边体验边调数值，试错压到几秒。
12. Thariq：说不清的界面/动态交互毛病，录操作视频边指边吐槽扔给模型改。
13. Thariq：先摸清当前模型能力死角，弱项借模板或换形式绕开；把 AI 当会在过度消耗资源时提醒你的思考搭档。
14. Thariq：笼统提示只换平庸平均值；一次灌入大量具体细节＝提高信息熵，逼出舒适区外的新组合。
15. Thariq：警惕老手路径依赖——资深人士易被过去「做不到」框死而低估新模型上限。
16. 土豆姐：工具变简单＝人人能做，行业质量门槛同步拉高。
17. 土豆姐：会操作工具不再是壁垒；差距在大量沉浸体验磨出的审美品味与直觉。
18. Thariq：技术训练不可替代；学 CS 核心不是背语法，是学会学习、定位根因、看清边界的系统排错力。

## 四、40 条心法原始分组（@0xCodila 据连麦剪辑整理；vinalink 图示转述）

- Prompting 1–10：① show it what you want & ask for exact copy ② make it find a reference first ③ a screenshot beats a description ④ tell it why it's off ⑤ don't know the word? ask for it ⑥ describe it so everyone pictures the same thing（"like X but Y"）⑦ rage prompting works（保留原意，非鼓励辱骂）⑧ learn the words if you want to be technical ⑨ record yourself using it and point ⑩ give references, then react。
- Skills & setup 11–20：⑪ decide what you want before ⑫ write down what you're making ⑬ keep one bible for every session ⑭ build your own skill stack ⑮ build your own tools（live tweak panel）⑯ turn your rant into a prompt（rewrite）⑰ check the rewrite before running ⑱ every fix becomes a reusable rule ⑲ persist until it matches（persistent mode）⑳ get a live tweak panel。
- Swarms & loop 21–30：㉑ don't swarm everything ㉒ build the core first, polish later ㉓ not sure? ask for 5 rough prototypes ㉔ a demo is early, quality takes polish ㉕ run independent work in parallel ㉖ swarm prototypes, not the core ㉗ keep a few agents, not 128 ㉘ let AI brainstorm game loops ㉙ skip what core doesn't need ㉚ leave the door open（README/small tasks）。
- Models, words & taste 31–40：㉛ pick a style the model can pull off ㉜ know its weak spots, use templates ㉝ don't max reasoning（extra high, not ultra）㉞ feed real-world video ㉟ try every new model on one benchmark task ㊱ learn the words pros use ㊲ ask what you don't know ㊳ your taste is the moat ㊴ pick the tool by goal ㊵ always ask: is it fun?
- Bonus（Lauren）：find the fun fast——build, play, give feedback, repeat；the fastest fun wins。

## 五、40 条一次安装超提示词（vinalink 原文转载，供需要时整段使用）

Install the 40 tips OpenAI's Thariq and SpaceXSI's Lauren Tan gave xQc into this project, so you follow them in every session, not only this one. Do all of it now, then show me what you created.

Part 1. Setup (once)
1. Ask me 6 short questions in one message: what I'm making, who it's for, the core part that has to feel great, the look I want (1 to 3 references), what already exists, and where it should run. (tips 11, 39)
2. Save my answers to a markdown file named bible in the project root, with sections: goal, core, references, style, platform, taste (what I love and hate), decisions, glossary. If the platform is open, recommend one for my goal in two lines. (tips 12, 13, 38, 39)
3. Write every rule from Part 2 into my AGENTS file under "How we work". At the top add: read bible at the start of every session and update it after every decision. (tips 13, 14)
4. Create the 6 skills from Part 3, one folder each, so I can call them by name. Together with the rules they are my own stack. (tips 14, 16, 18)

Part 2. Rules for every session
- Core first. Build the part that makes it fun or useful first, polish later, and skip anything the core doesn't need. (tips 22, 29)
- Fast loop. Get me something I can try as soon as possible, then I try it, I react, you fix. After every working version ask me one question: is it fun to use? (tip 40, bonus)
- Brainstorm first. Before a new feature, give me 3 ways to make the core better and let me pick. (tip 28)
- Same picture. If my request is vague, restate it as a well-known example we would both picture ("like X, but Y") and confirm before you build. (tip 06)
- Keep my words. A long or angry message from me is information, not noise. Never flatten it; use the rewrite skill. (tips 07, 16, 17)
- Pro words. When I describe something vaguely, give me the term a pro would use in one line and add it to the glossary. Tell me what I'm missing that I don't know to ask. (tips 05, 08, 36, 37)
- References. Anything visual starts from a reference; use the match-reference skill. A screenshot, link or image I paste is the target: replicate it exactly unless I say otherwise. (tips 01, 02, 03, 19)
- Misses. When I say a result is wrong, first write back what I wanted versus what you built, then fix it. (tip 04)
- My taste decides. When I react to something, love or hate, save it to the taste section of bible and follow it. (tips 10, 38)
- Live numbers. Any number that changes how it feels goes into the tweak panel. (tip 20)
- Video. When I send a screen recording or a video of something real, use the video-notes skill. (tips 09, 34)
- Swarm only what splits. Use subagents only for tasks that don't depend on each other, like separate prototypes, and only a few at a time. Dependent work stays in order. (tips 21, 25, 26, 27)
- Honest limits. Work in styles you can pull off well. If I ask for something you can't do well yet, like faces or photorealism, say so and offer the closest version you do well or a ready-made asset. (tips 31, 32)
- Polish passes. Once the core is fun, polish details in many small passes, one thing at a time. (tip 24)
- Own tools. When a task repeats, build me a small visual tool that shows options I can pick from. (tip 15)
- Open door. Keep the project easy for others to help: a clear README and small tasks anyone can pick up. (tip 30)
- New models. Keep one test task in bible. When I switch to a new model, run it and show me the difference. (tip 35)
- Effort. Remind me once: use extra high reasoning, not ultra. (tip 33)

Part 3. Skills
- rewrite: when I send a long, messy or angry prompt, rewrite it the way a senior pro in my field would say it, keep my idea and every detail, show it and wait for my OK, then run it.
- prototypes: build 5 rough, different prototypes of the idea, in parallel if they don't depend on each other, then let me pick one. (tips 23, 26)
- match-reference: find a reference image online or ask me for one. Build, screenshot your result, compare it with the reference side by side, list every difference and fix it. Repeat until it matches.
- video-notes: watch the video, note every moment I point at something or react, and turn those moments into a numbered fix list. For a video of something real, list what's in it and how it's laid out.
- tweak-panel: add a hidden panel I open with F5 to change those numbers live (speed, size, timing, spacing, colors), with a button that saves the values into the code.
- lessons: every time I correct you, save the correction here as a short rule so I never correct the same thing twice, and tell me what you saved. At the end, list every file and skill you created and where, then ask me the one question that would improve bible most.

## 六、来源链接（核原文用）

- 虎嗅/机核《超级网红尝试做游戏，把AI给整崩溃了》 https://www.huxiu.com/article/4914388.html
- 雷科技《世界第一主播玩嗨了!用无限Token让AI搓游戏，结果搞出了电子病毒》 https://www.leikeji.com/article/81130
- 游民星空 2026-12-14 https://wap.gamersky.com/news/Content-2267290.html
- The Nordic Times：somersault / Git thing / broom motion capture https://nordictimes.com/culture/xqc-builds-his-own-game-with-ai-and-shows-the-way-with-a-somersault/
- StudyTech：Roblox → Codex switch, 128 subagent & persistent mode warning https://studytech.ai/news/xqc-vibe-coding-roblox-claude-codex
- PJFP：五视频综述（含 84 分钟连麦、Sable Ring、Board Man 删除、$8,215 等） https://pjfp.com/streamers-vibe-coding-games-xqc-asmongold/
- Decrypt：rage coding / 语录 https://decrypt.co/385215/xqc-rage-coding-ai-prompt-engineering-officially-dead
- MindStudio：swarming / video prompting / 连麦建议 https://www.mindstudio.ai/blog/xqc-ai-vibe-coding-streamer 与 https://www.mindstudio.ai/blog/how-to-vibe-code-game-ai-prompts
- ElevenLabs：MCP 旁白/音效/配乐实录（BONK/KA-BLOW/SHPANK、D 小调 120BPM） https://elevenlabs.io/blog/xqc-elevenlabs-mcp
- 深潮 TechFlow：活人感/土豆姐与 xQc https://www.techflowpost.com/article/36189/xqc-ai-swarm-unlimited-gpt-6-3-astra-quota-human-touch
- B 站 84 分钟熟肉 BV1TnCXzQE5G（原 YouTube a-r0b7G6d6I）；10 分钟双语切片 BV1YmCXzAEYg
- B 站专栏 18 条整理 https://www.bilibili.com/opus/1282323010948169746
- Vinalink：40 条幻灯片与超提示词全文 https://vinalink.edu.vn/thu-vien-kien-thuc/xqc-vibe-coding-bai-hoc-ai.html
- Koran Manado：Board Man 删除语录 https://www.koranmanado.co.id/en/xqc-deletes-ai-snowboarding-game
- 网易《把AI当奴隶整的主播，竟然成了人工智能先驱》 https://www.163.com/dy/article/LEE1L4NF0526D8LR.html