# 附录 02：计算机操作与 GUI Agent（computer use）

> 子代理原始交付。当前日期 2026-12。

## 方向定位

委托人已经做过网页搜索自动化，这条路线是它的「通用但脆弱」升级版：不再依赖站点结构或 API，而是像人一样看屏幕、点像素。它的价值边界非常清晰——**只用于那些没有 API、又不值得为它写 API 的系统**（遗留 ERP、行业软件、内网后台）。

2026 年的核心事实是：**短任务基本饱和，长任务仍是硬墙**。同一个 Claude 模型在 OSWorld-Verified 上 83.4%，换到 OSWorld 2.0（中位 1.6 小时人类工作量）只剩 20.6% 二元完成率。这 60 个百分点的落差，就是这条路线全部的商业现实。【博客侧核验 2026-12-04】两个基准测的是两类任务（短任务 vs 中位 1.6 小时的长任务），不能叫"落差"，应写成"两类任务的对比"。20.6% 是发布时的数字，之后第三方榜单（Snorkel）报到 44.3%，官方榜 2026-06-25 后未更新。

## 技术路线

**1. 端到端原生 GUI 模型（screenshot → action）**
思想：不要 planner/grounder 拼接，一个模型直接吃截图吐坐标和按键，把「界面操作」当成一种原生模态来训。
代表：UI-TARS（arXiv:2501.12326）、UI-TARS-2（arXiv:2509.02544）、GUI-Owl-1.5（arXiv:2602.16855）。
代价：需要海量轨迹 + 多轮 RL（UI-TARS-2 是 230B MoE/23B 激活的规模），且**最强版本不开源**——开源的只有上一代 2B/7B/72B。
成熟度：中。开源侧已可用（GUI-Owl-1.5 覆盖 2B–235B，桌面/移动/浏览器通吃），闭源最强档不外放。

**2. 通用 VLM + 脚手架（planner + grounder 分层）**
思想：强模型负责规划与反思，专门的 grounding 模型负责「说到哪个像素」，外面套状态机、重试、验证器。
代表：SeeAct-V / UGround（arXiv:2410.05243）、Anthropic 官方推荐的实现形态、CoAct-1 类多智能体。
代价：每次多一跳网络往返，尾延迟被两个上游里更慢的那个决定；token 成本随步数线性膨胀。
成熟度：高——**这是目前唯一在生产的形态**，也是 OSWorld-Verified 榜首的形态。

**3. 感知增强：Set-of-Mark / a11y tree / OCR 融合**
思想：与其让模型猜像素，不如先把界面「标注化」——给可交互元素打编号再让模型选号，或直接喂 accessibility tree。
代表：Set-of-Mark（arXiv:2310.11441）、OmniParser（25.7k stars）。
代价：SoM 依赖分割模型，密集界面标号会糊成一团；a11y tree 在自绘 UI（游戏、CAD、Qt 老应用）上直接缺席。
成熟度：高，已是标配，但**没有任何单一观察通道能通吃**。

**4. 效率工程：路由 / 缓存 / 蒸馏**
思想：不是每个动作都值得调用一次大模型。
代表：Adaptive VLM Routing（按难度路由，**成本降 78% 而精度只掉 2pp**，arXiv:2603.12823）、前缀缓存、小模型专职 grounding。
代价：多供应商 = 多套超时/重试/计费面板，运维复杂度上升。
成熟度：中，2026 年最值得投入的方向。

**5. 神经-符号混合（探索用 LLM，执行编译成代码）**
思想：让 agent 摸索一次，把路径编译成确定性脚本，之后不再调用 LLM。
代表：Simular Pro 的 dual-agent（Neural 探索 + Symbolic 执行）。
代价：界面一改就要重录，本质是「带 AI 作者的 RPA」。
成熟度：高，**这是企业真金白银在买的东西**。

## 关键节点清单

| 名称 | 类型 | 链接 | 一句话价值 | 基准分数 / 影响力 |
|---|---|---|---|---|
| OSWorld | 基准 | [os-world.github.io](https://os-world.github.io/) | 桌面 computer use 事实标准 | 369 任务；发布时人类 72.36%，最好模型 12.24% |
| OSWorld-Verified | 基准修订 | [xlang.ai](https://xlang.ai/blog/osworld-verified) | 修了 300+ 问题，50 路并行 | 评估时长 10 小时 → 分钟级 |
| OSWorld 2.0 | 长程基准 | [arXiv:2606.29537](https://arxiv.org/abs/2606.29537) | 把「几步点击」拉长成真实工作流 | 108 任务、中位 1.6 小时、约 318 次工具调用；最优 20.6% |
| OSWorld-Science | 领域基准 | [arXiv:2609.39903](https://arxiv.org/abs/2609.39903) | 科研软件的可用性检验 | 146 任务、12 个 VLM，SOTA 仍「显著吃力」 |
| OSWorld-Human | 效率基准 | [arXiv:2506.16042](https://arxiv.org/abs/2506.16042) | 第一次量化「慢」 | 最优 agent 步数是人类的 2.7–4.3 倍 |
| WindowsAgentArena | 基准 | [Microsoft](https://www.microsoft.com/applied-sciences/projects/windows-agent-arena) | Windows 侧唯一规模化评测 | 154 任务；人类 74.5%，2026 单次最好 64.22% |
| AndroidWorld | 基准 | [benchmarkingagents](https://benchmarkingagents.com/androidworld/) | 移动端标尺，已饱和 | 116 任务；2026 榜上 100%（全自报），11 月归档 |
| WebArena | 基准 | [leaderboard](https://leaderboard.steel.dev/leaderboards/webarena.md) | 浏览器侧分水岭 | 人类 78.24%，2026 最好约 74.3% |
| ScreenSpot-Pro | 基准 | [leaderboard](https://gui-agent.github.io/grounding-leaderboard/) | 专业高分辨率 grounding | 发布时最好仅 18.9%；2026 GUI-Owl-1.5 达 80.3 |
| UI-TARS-2 | 原生模型 | [arXiv:2509.02544](https://arxiv.org/abs/2509.02544) | 字节原生 GUI 模型标杆 | OSWorld 47.5 / WAA 50.6 / AndroidWorld 73.3；权重未放 |
| GUI-Owl-1.5 | 原生模型 | [arXiv:2602.16855](https://arxiv.org/abs/2602.16855) | 开源侧最强多平台 GUI 模型 | OSWorld 56.5 / ScreenSpot-Pro 80.3；2B–235B 全开源 |
| UGround | grounding | [arXiv:2410.05243](https://arxiv.org/html/2410.05243v2) | 证明纯视觉 grounding 可替代 HTML | SeeAct-V 范式奠基 |
| Set-of-Mark | 技术 | [arXiv:2310.11441](https://arxiv.org/abs/2310.11441) | 把「点哪」变成「选几号」 | 几乎所有 GUI agent 的默认技巧 |
| Claude computer use | 产品/工具 | [docs](https://platform.claude.com/docs/en/agents-and-tools/tool-use/computer-use-tool) | 唯一 GA 的全桌面工具集 | 17 个原子工具；OSWorld-Verified 83.4% |
| Project Mariner | 产品（已死） | [The Verge](https://www.theverge.com/tech/925559/google-project-mariner-shut-down) | 独立浏览器 agent 形态的否定证据 | 2026-05-04 关停 |
| ChatGPT Atlas | 产品（已死） | [OpenAI](https://help.openai.com/en/articles/20001371-chatgpt-atlas-retirement) | 同上，只活了约 10 个月 | 2026-08-09 停服 |
| Simular Sai | 产品 | [simular.ai](https://www.simular.ai/articles/simular-extends-sai-to-enterprise-agent-workflows-with-windows-365-for-agents) | 企业遗留系统落地的现实样本 | Windows 365 for Agents 已 GA |

## 2025-2026 现状与能力边界

**分数已经分层，别混着比。** OSWorld-Verified 上 83–86% 是第一梯队，但**全部是厂商自报、harness 各不相同**。开源原生模型落后一档：GUI-Owl-1.5 56.5、UI-TARS-2 47.5。一旦拉长到 OSWorld 2.0，全行业跌到 20.6%（部分完成 54.8%）。

**谁占上风：分场景。** 桌面长程与泛化，**通用 VLM + 脚手架赢**；移动端与 grounding，**原生小模型赢**；成本敏感场景，原生小模型碾压。所谓「路线之争」在 2026 年实际上是**分工**：大模型当脑，小模型当眼。

**典型失败模式：**

1. **延迟与步数失控**。单任务端到端可达数十分钟，而人类只需几分钟；**步数越多每一步越慢，可到开头的 3 倍**（上下文膨胀）。
2. **成本结构性偏高**。同一后台管理面板，视觉 agent 53 步 / 55 万 token / 约 $2.05 / 17 分钟；API 路线 8 次调用 / 1.2 万 token / $0.046 / 20 秒——**45 倍**（Reflex）。且差距随任务长度复合增长。
3. **grounding 在小目标上崩**。ScreenSpot-Pro 的出发点是专业软件里「图标 20 来个像素、文本密集」，发布时最好模型只有 18.9%。
4. **界面一改就废**。OSWorld-Verified 修 300+ 问题的清单里，大半是网站改版、反爬、懒加载、URL 变更导致的评测失效。
5. **提示注入无法根治**。Anthropic 官方文档直言「某些情况下 Claude 会服从内容里的指令，即使与你的指令冲突」。
6. **产品形态本身在证伪**。Mariner 死于 2026-05-04，Atlas 死于 2026-08-09。

**真正难的三件事：** 长程状态跟踪（318 次工具调用后还记不记得目标）、隐式状态推断、以及「做对了没有」的判定。

## 给委托人的可操作建议

**1. 先建「降级阶梯」，把 computer use 放最后一级。** 顺序是：官方 API → 逆向出的内部接口 → 浏览器自动化（DOM/选择器）→ computer use → 转人工。Reflex 那 45 倍不是理论值，是你每月的账单。

**2. 如果必须用，按「浏览器内 / 单点 / 可人审」三条同时满足来选任务。** 浏览器有沙箱、状态可重置、失败代价小；桌面 + 长程 + 无人值守是 20.6% 那一档。

**3. 架构上抄「大模型规划 + 小模型 grounding + 结果编译成脚本」。** 用 GUI-Owl-1.5 这类开源 4B/8B 做定位，把稳定下来的路径固化成确定性代码再跑。

**4. 一开始就把评测和护栏当一等公民。** 至少准备：每步截图留痕、关键动作前人工确认、VM 快照回滚、以及一个你自己的 20–50 条回归集。

**一句话结论：** GUI agent 在 2026 年已经「能商用但不能托管」——单点任务跨过了可用线，长程任务还差一个数量级；而它真正的竞争对手从来不是别的 agent，是「给这个系统写个 API」。

## 引用

- [OSWorld 官网](https://os-world.github.io/)｜[OSWorld-Verified 公告](https://xlang.ai/blog/osworld-verified)｜[GitHub](https://github.com/xlang-ai/OSWorld)
- [OSWorld 2.0 (arXiv:2606.29537)](https://arxiv.org/abs/2606.29537)｜[OSWorld-Human (arXiv:2506.16042)](https://arxiv.org/abs/2506.16042)｜[OSWorld-Science (arXiv:2609.39903)](https://arxiv.org/abs/2609.39903)
- [UI-TARS (arXiv:2501.12326)](https://arxiv.org/abs/2501.12326)｜[UI-TARS-2 (arXiv:2509.02544)](https://arxiv.org/abs/2509.02544)
- [GUI-Owl-1.5 (arXiv:2602.16855)](https://arxiv.org/abs/2602.16855)
- [ScreenSpot-Pro (arXiv:2504.07981)](https://arxiv.org/abs/2504.07981)｜[Leaderboard](https://gui-agent.github.io/grounding-leaderboard/)
- [Set-of-Mark (arXiv:2310.11441)](https://arxiv.org/abs/2310.11441)｜[UGround (arXiv:2410.05243)](https://arxiv.org/html/2410.05243v2)
- [Windows Agent Arena](https://www.microsoft.com/applied-sciences/projects/windows-agent-arena)｜[AndroidWorld](https://benchmarkingagents.com/androidworld/)｜[WebArena 榜单](https://leaderboard.steel.dev/leaderboards/webarena.md)
- [Claude computer use 文档](https://platform.claude.com/docs/en/agents-and-tools/tool-use/computer-use-tool)
- [Project Mariner 关停 (The Verge)](https://www.theverge.com/tech/925559/google-project-mariner-shut-down)｜[ChatGPT Atlas 退役 (OpenAI)](https://help.openai.com/en/articles/20001371-chatgpt-atlas-retirement)
- [Reflex: computer use 比结构化 API 贵 45 倍](https://reflex.dev/blog/computer-use-is-45x-more-expensive-than-structured-apis/)｜[Adaptive VLM Routing (arXiv:2603.12823)](https://arxiv.org/abs/2603.12823)
- [Simular Pro](https://www.simular.ai/articles/introducing-simular-pro-our-first-production-ready-computer-use-agent)
- [HN: Computer use 是慢、不安全、易错、昂贵的坏主意](https://news.ycombinator.com/item?id=48663445)
