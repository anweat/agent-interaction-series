# 附录 01：浏览器自动化与 Web Agent

> 子代理原始交付。当前日期 2026-12。

## 方向定位

这一层夹在**"能跑浏览器的程序"**和**"会做事的 agent"**之间，要解决三个问题：**怎么驱动**（协议）、**喂给模型什么**（表示层）、**失败后怎么办**（编排与观测）。往上它接 planner/任务分解，往下它接浏览器引擎和网络栈。委托人已做的"搜索/抓取"属于**只读、单轮、无状态**；本方向是**有状态、多轮、会失败**——两者的工程重心完全不同：前者拼覆盖率，后者拼**确定性回收率**。

一句话概括 2026 年的分歧：**协议层已经收敛，表示层还在打，编排层刚开始标准化。**

## 技术路线

### 1. 协议级直控：CDP 是事实标准，BiDi 是政治正确

**核心思想**：绕开 WebDriver 的 HTTP 轮询，直接走 WebSocket 双向通道。

CDP 是 Chromium 私有 RPC，按 domain 切分（DOM/Page/Input/Network/Accessibility/Tracing…），**随 Chrome 版本演进、无兼容保证**——这正是它能力最全的原因，也是耦合的来源。WebDriver BiDi 是 W3C 的跨浏览器答案：同样的 WebSocket 双向模型，但模块化规范（`browsingContext`/`script`/`network`/`input`/`storage`/`emulation`），Firefox 已在 Nightly 141 移除 CDP 转向 BiDi。

**适用与代价**：需要网络拦截改写、性能 trace、`Fetch` 域 mock、跨域 iframe 穿透、service worker 控制 → 只能上 CDP。只要"点击+填表+截图" → Playwright 已封装好，不必下沉。BiDi 目前**能力仍不如 CDP**：Playwright 官方 issue #32577 列出的阻塞项包括请求/响应体读取、`resourceType`、时区/locale 模拟、每 context 的 UA 覆盖——都是生产级仿真必需的。

**成熟度**：CDP 生产成熟；BiDi 核心模块已可用（Chrome/Edge 126+、Firefox 116+），**Safari 仍无支持**（MDN，2026-03）。结论：**2026 年做 agent 就该用 CDP/Playwright，BiDi 是迁移负债的长期对冲**。

### 2. 结构化快照 + 元素 ref：当前的工程最优解

**核心思想**：不把 HTML 丢给模型，而是提纯成一棵"可见+可交互+带语义"的树，每个节点给一个短 id（`ref=e5` / `index=7` / `mmid=25`），模型输出 id 而不是坐标或 CSS selector。

代表实现有两条分支：
- **a11y 优先**：Playwright MCP 用 `aria_snapshot()`，明确"不用视觉模型、纯结构化数据"，返回 `- textbox "What needs to be done?" [ref=e5]`，模型下一步调 `browser_type {target:"e5"}`。Playwright 官方最佳实践就是"用 ref 不用 selector——ref 指向模型刚刚看到的那个元素"。
- **自研混合序列化**：browser-use 的 `EnhancedDOMTreeNode` 并行拉 DOM 树 + a11y 树 + 几何信息，合并成一棵增强树；Stagehand v4 的 `page.snapshot()` 同理。

**关键实测数据**（[web-context-bench](https://github.com/charlypoly/web-context-bench-python)，10 页 × 8 任务 × 6 表示 × 3 重复 = 1440 次调用，claude-sonnet-5）：

| 表示 | ACT 准确率 | iframe/closed shadow | 长表格 token |
|---|---|---|---|
| raw_html | 79% | 0/21 | 52,977 |
| markdown | 70% | 0/21 | 30,087 |
| accessibility_tree | 83% | 0/21 | **79,719** |
| indexed_dom (browser-use) | **97%** | 21/21 | 73,271 |
| stagehand_snapshot | **97%** | 21/21 | 76,702 |
| screenshot | 73% | — | 1,337（仅视口） |

**这个实验最有价值的地方是它推翻了一个流行说法**：a11y 树"只要 HTML 一小部分成本"——中位数确实是 0.49×，但在长表格页是 **1.50×**（79,719 vs 52,977）；而且默认 `aria_snapshot()` **看不进 iframe 和 closed shadow root**（0/21）。真正赢的是两个库的自研序列化器。

**代价**：自研序列化器有隐性 bug。同一实验里 browser-use 因为"丢弃长度 ≤1 的文本节点"，把分页链接 "2"–"9" 序列化成空的 `<a />`，导致"翻到第 2 页"必败；还漏掉 `<select>` 的选中态（3 个任务）。Stagehand 的 token 是 browser-use 的 1.05–2.45×（中位 1.74×），换来 READ 多对 15/150 次。

**成熟度**：生产可用，是目前默认推荐。

### 3. 视觉 + Set-of-Mark：为 canvas 和遗产系统保留的后路

**核心思想**：截图，把每个可交互元素框出来编号，模型说"点 12 号"。把连续像素回归变成离散 id 选择。

SoM 原始论文（arXiv 2310.11441）用 SEEM/SAM 分割出区域再叠标记，让 GPT-4V 的 grounding 能力大幅提升。工程界普遍报告 **20–30% 的 grounding 提升**（此数字来自二手教程 [CompUse 02](https://brendanjameslynskey.github.io/CompUse_02_Browser_Patterns/)，**未验证**）。SeeAct（arXiv 2401.01614）证明 GPT-4V 在**人工 grounding** 下能完成 Mind2Web 51.1% 的任务，但自动 grounding 是瓶颈——这正是 SoM 要解决的问题。

**代价**：截图有硬上限。上面那个 bench 里截图固定 1,337 token（1280×800 视口），但**折叠线以下 3/39、远处 0/27**，因为它只有视口。而且纯像素坐标在密集表格上有约 18.4% 的"偏 15px"误点率（来源同上，**未验证**）。

**适用**：canvas 应用（Figma/Maps）、`role="img" name=""` 的图片按钮、a11y 树残缺的遗留企业门户。**不适用**：数据表格、长列表、需要读全文的页面。

**成熟度**：作为 fallback 成熟，作为主路径已被结构化方案挤到边缘。

### 4. 确定性编排：缓存 + 自愈，而不是"全自主"

这是被低估但最重要的一条。Stagehand 把确定性分成 5 级（[官方 determinism 文档](https://github.com/browserbase/skills/blob/main/skills/browser-use-to-stagehand/references/determinism.md)）：

1. `agent().execute()` — 全自主，token 最高、最难调
2. `act()` / `extract()` — 每步一次 LLM 调用，可检查
3. `observe()` → 缓存后重放 `act(action)` — **重放时零 LLM 调用**，selector 失效才回落到推理
4. 缓存命中（服务端缓存由 Browserbase 托管）
5. `page.goto(url)` — 无 AI、无成本

Skyvern 的演进是同一逻辑的实证：1.0 单 prompt ≈45% → 加 planner ≈68.7% → 加 **validator** 到 85.85%（WebVoyager，自家云端跑，**自评且改了数据集**：删了 8 个过期任务、改了酒店/航班日期）。三层 planner-actor-validator 的价值不在"更聪明"，而在**能发现自己没干成**。

**代价**：缓存与 selector 稳定性强耦合——viewport 变了、DOM 大改就失效；Stagehand 明确说带 `locator` 的调用不缓存。

**成熟度**：这是 2026 年**唯一被生产验证过**的形态。

### 5. 托管浏览器基础设施：把"环境"变成商品

Browserbase / Anchor Browser / Steel / Hyperbrowser / Browserless / Lightpanda。卖的不是浏览器，是**四件麻烦事**：持久 profile、住宅代理、CAPTCHA、并发隔离。

- **Steel**（8,054★，Apache-2.0，可自托管）：profile 保存 cookies/storage/extensions/settings/UA，但**打开的标签页不随之迁移**。
- **Anchor**（商业）：profile 持久 cookies/localStorage/IndexedDB，`persist:true` 首次登录后按名字复用；Mac 硬件 session 只在结束时回写；主打"登录后的 SaaS 工作"。
- **Lightpanda**（42,866★，Zig，AGPL-3.0）：从零写的 headless 引擎，不是 Chromium，内存/启动占优但兼容性是赌注。

**代价**：$0.06–0.10/浏览器小时量级；自托管 Playwright 约 $0.0007/分钟（EC2 t3.medium），差 100 倍，差额买的是代理与运维。厂商互评的 stealth 分数（browser-use 自家 bench 说自己 90.5%、Anchor 82%）**是营销材料，不可作为选型依据**。

### 6. 网页转文本管线：给"读"用的，不是给"操作"用的

委托人的既有工作大概率已在这条线上。关键是要分清**READ 路径**和**ACT 路径**——它们的最优解不同。

- **DOM 启发式**：trafilatura / Readability / resiliparse / magic-html。trafilatura 官方 2026-10-02 基准（990 篇文档）：standard 模式 F1 **0.926**，readability-lxml **0.853**，裸 HTML 0.667，goose3 精度最高（0.936）但召回仅 0.713。**这是纯本地、零成本、可复现的强基线**。
- **托管 API**：Firecrawl（支持上传文件 + OCR）、Jina Reader（keyless 端点，最低摩擦）、Exa `/contents`（可返回 query 相关的 highlights，`text.maxCharacters` 控长）。

Exa 自己的对比页给了一条实用选择规则：**手上是 URL 且站点不拦 → 用能返回 highlights 的，直接砍 prompt；站点拦 → 交给 Bright Data/ScraperAPI 这类按请求计费的**。

**成熟度**：READ 路径高度成熟（F1 0.93 已接近天花板）；难点早已从"抽正文"转移到"抽对字段"。

## 关键节点清单

| 名称 | 类型 | 链接 | 一句话价值 | star / 影响力 |
|---|---|---|---|---|
| Chrome DevTools Protocol | 工程/协议 | [chromedevtools.github.io](https://chromedevtools.github.io/devtools-protocol/) | 能力上限所在；domain 随版本漂移 | Chromium 事实标准 |
| WebDriver BiDi | 标准 | [w3.org/TR/webdriver-bidi](https://www.w3.org/TR/webdriver-bidi/) | 跨浏览器双向协议，Safari 未支持 | W3C WD，2026-10/11 更新 |
| Playwright | 工程 | [playwright.dev](https://playwright.dev/) | 自动等待 + context 隔离，agent 的默认底座 | 40,470★(playwright-mcp) |
| Playwright MCP | 工程 | [github.com/microsoft/playwright-mcp](https://github.com/microsoft/playwright-mcp) | a11y 树 + ref 的官方范式；官方也承认 CLI 更省 token | 40,470★ |
| chrome-devtools-mcp | 工程 | [github.com/ChromeDevTools/chrome-devtools-mcp](https://github.com/ChromeDevTools/chrome-devtools-mcp) | 把 trace/performance 暴露给编码 agent | 60,333★ |
| browser-use | 工程 | [github.com/browser-use/browser-use](https://github.com/browser-use/browser-use) | 最大社区 + 增强 DOM 序列化器（ACT 97%） | 122,679★ |
| Stagehand | 工程 | [github.com/browserbase/stagehand](https://github.com/browserbase/stagehand) | 四级确定性 + 缓存重放，唯一"诚实的积木" | 26,239★ |
| agent-browser | 工程 | [github.com/vercel-labs/agent-browser](https://github.com/vercel-labs/agent-browser) | Rust CLI + 守护进程，专为终端 agent 设计 | 55,289★（2026-01 建仓） |
| Skyvern | 工程 | [github.com/Skyvern-AI/skyvern](https://github.com/Skyvern-AI/skyvern) | planner-actor-validator 三层的实证 | 23,603★，AGPL |
| Agent-E | 论文 | [arXiv 2407.13032](https://arxiv.org/abs/2407.13032) | 分层架构 + DOM 蒸馏 + change observation；WebVoyager 73.2% | 1,258★ |
| WebArena | 论文/基准 | [arXiv 2307.13854](https://arxiv.org/abs/2307.13854) | 自托管真站 + 状态校验，最诚实的浏览器评测 | SOTA 74.3% vs 人类 78.24% |
| WebVoyager | 论文/基准 | [arXiv 2401.13919](https://arxiv.org/abs/2401.13919) | 15 个真实站点 + GPT-4V 判分 | 原始 59.1%，ACL 2024 |
| Mind2Web 2 | 论文/基准 | [arXiv 2506.21506](https://arxiv.org/abs/2506.21506) | 130 个长时程任务 + Agent-as-a-Judge | 2025-06 |
| Set-of-Mark | 论文 | [arXiv 2310.11441](https://arxiv.org/abs/2310.11441) | 把像素回归变成 id 选择 | grounding 领域基石 |
| SeeAct | 论文 | [arXiv 2401.01614](https://arxiv.org/abs/2401.01614) | 证明 grounding 是瓶颈而非规划 | GPT-4V 人工 grounding 51.1% |
| trafilatura | 工程 | [github.com/adbar/trafilatura](https://github.com/adbar/trafilatura) | 抽取 F1 0.926 的本地强基线 | 抽取基准第一梯队 |
| Lightpanda | 工程 | [github.com/lightpanda-io/browser](https://github.com/lightpanda-io/browser) | 非 Chromium 的 headless 引擎 | 42,866★，AGPL |
| Steel | 产品 | [github.com/steel-dev/steel-browser](https://github.com/steel-dev/steel-browser) | 可自托管的浏览器沙箱 + profile | 8,054★ |
| Cloudflare Signed Agents | 产品/标准 | [blog.cloudflare.com/signed-agents](https://blog.cloudflare.com/signed-agents/) | 用 Web Bot Auth 把"合法 agent"变成可识别类别 | 2025-08-28 |

## 2025-2026 现状与能力边界

**已经解决的：**

- **表示层基本收敛**。"结构化快照 + 元素 id" 打赢了裸 HTML 和纯截图，ACT 准确率 97% vs 79%/73%，差距是数量级的。
- **WebArena 逼近人类**。2023 年约 15% → 2026 年初 **74.3%**，人类基线 78.24%，只差 4 个百分点。这是所有 agent 基准里人机差距最小的一个。
- **协议不再是瓶颈**。Playwright 帮你处理了滚动、可见性、稳定性、坐标计算。

**真难的：**

1. **分数通胀，评测本身失效**。Emergence WebVoyager（arXiv 2603.29020）重跑 Operator：**68.6%，不是 OpenAI 报的 87%**。WebArena-Lite 审计（arXiv 2610.01491）人工复核 165 个任务，平均**捞回 11.75 个任务 / 7.12 个百分点**。更扎心的是有人用**零 LLM 的模板匹配脚本**在 WebArena 上跑到 **77.7%**（Zenodo 23270750）。
2. **序列化器的沉默错误**。browser-use 丢单字符文本节点、不标 `<select>` 选中态——这类 bug 不报错、不进日志，只表现为"某些站点莫名其妙失败"。
3. **覆盖率天花板**。默认 `aria_snapshot()` 在 iframe 和 closed shadow root 上是 0/21。带支付/登录/嵌入式组件的真实站点大量使用这些结构。
4. **反自动化进入"身份政治"阶段**。检测已从"navigator.webdriver 是否为 true"升级为四层（TLS/JA3、CDP 痕迹、行为熵、信誉）。**合规路径已经出现且是唯一可持续的**。
5. **prompt injection**。页面文本可以直接劫持 agent 目标，目前只有"指令层级 + 不可逆动作前人工闸门"这类缓解，没有根治。
6. **重试语义**。写操作（提交订单、发消息）盲目重试会产生重复副作用。

## 给委托人的可操作建议

**1. 先跑那个表示层基准，别信博客。**
`git clone https://github.com/charlypoly/web-context-bench-python`，`uv sync && uv run python -m wpbench.run --phase pilot --estimate`（免费，只算 token），确认在你关心的页型上 a11y 树 vs indexed_dom vs markdown 的真实差距。

**2. 用 Stagehand 的"四级确定性"重构你现有的抓取脚本。**
不要一上来写自主 agent。把已知路径写成 `page.goto` + 缓存后的 `observe→act`（零 LLM 调用），只在真正变化的部分用 `act()`，`agent()` 留到最后。顺便把 viewport 锁死（`setViewportSize(1280,720)`），否则缓存失效。

**3. 把 READ 和 ACT 拆成两条管线。**
READ：本地 trafilatura standard 模式打底（F1 0.926、零成本、可复现），只在需要"query 相关片段"时才上 Exa `/contents` 的 highlights。ACT：结构化快照 + ref。**别用一条管线同时干两件事**——这是当前最常见的架构错误。

**4. 合规先做，别等被封。**
查 Cloudflare 的 signed agents 政策，走 Web Bot Auth 签名 + 稳定 UA + 遵守 `Crawl-delay`；如果是给客户交付产品，直接用 Browserbase / Anchor。

**5. 评测上，别只看终局成功率。**
至少在 WebArena-Lite（165 任务，可 Docker 起）上跑一次，并对失败轨迹做人工归因——审计论文说自动评分器平均漏判 7 个百分点。同时记录 **error-awareness**（agent 知不知道自己失败了）。

## 引用

1. [Chrome DevTools Protocol Viewer](https://chromedevtools.github.io/devtools-protocol/)
2. [W3C WebDriver BiDi](https://www.w3.org/TR/webdriver-bidi/)
3. [MDN: WebDriver BiDi 浏览器兼容表](https://developer.mozilla.org/en-US/docs/Web/WebDriver/Reference/BiDi)
4. [Playwright issue #32577 — BiDi 采用阻塞项](https://github.com/microsoft/playwright/issues/32577)
5. [web-context-bench](https://github.com/charlypoly/web-context-bench-python)
6. [browser-use](https://github.com/browser-use/browser-use)
7. [stagehand](https://github.com/browserbase/stagehand)
8. [Stagehand 确定性分级文档](https://github.com/browserbase/skills/blob/main/skills/browser-use-to-stagehand/references/determinism.md)
9. [Stagehand 动作缓存](https://docs.stagehand.dev/v4/best-practices/caching)
10. [playwright-mcp](https://github.com/microsoft/playwright-mcp)
11. [chrome-devtools-mcp](https://github.com/ChromeDevTools/chrome-devtools-mcp)
12. [vercel-labs/agent-browser](https://github.com/vercel-labs/agent-browser)
13. [Skyvern](https://github.com/Skyvern-AI/skyvern)
14. [Skyvern 2.0: 85.85% on WebVoyager（自评，含数据集改动说明）](https://blog.skyvern.com/skyvern-2-0-state-of-the-art-web-navigation-with-85-8-on-webvoyager-eval/)
15. [Agent-E (arXiv 2407.13032)](https://arxiv.org/abs/2407.13032)
16. [WebArena (arXiv 2307.13854)](https://arxiv.org/abs/2307.13854)
17. [WebVoyager (arXiv 2401.13919)](https://arxiv.org/abs/2401.13919)
18. [Emergence WebVoyager (arXiv 2603.29020)](https://arxiv.org/abs/2603.29020)
19. [Auditing Web Agent Evaluation on WebArena-Lite (arXiv 2610.01491)](https://arxiv.org/abs/2610.01491)
20. [Scripting WebArena: A Language-Model-Free Agent at 77.7%](https://zenodo.org/records/23270750)
21. [Mind2Web 2 (arXiv 2506.21506)](https://arxiv.org/abs/2506.21506)
22. [Set-of-Mark (arXiv 2310.11441)](https://arxiv.org/abs/2310.11441)
23. [SeeAct (arXiv 2401.01614)](https://arxiv.org/abs/2401.01614)
24. [CompUse 02 — Browser Agent Patterns（二手教程，部分数字未验证）](https://brendanjameslynskey.github.io/CompUse_02_Browser_Patterns/)
25. [trafilatura 抽取基准](https://trafilatura.readthedocs.io/en/latest/evaluation.html)
26. [Exa: Data extraction APIs compared](https://exa.ai/blog/data-extraction-apis-compared)
27. [Cloudflare: signed agents](https://blog.cloudflare.com/signed-agents/)
28. [Castle: Bot detection 101](https://castle.io/blog/bot-detection-101-how-to-detect-bots-in-2025-2)
29. [Steel: Profiles 文档](https://steel.dev/docs/logins/profiles)
30. [Anchor Browser: Managed Authentication](https://docs.anchorbrowser.io/essentials/managed-authentication)
31. [lightpanda-io/browser](https://github.com/lightpanda-io/browser)
32. [Why Does Structured Output Fail? (arXiv 2610.33949)](https://arxiv.org/abs/2610.33949)
33. [AI Index 2026 — WebArena 趋势](https://hai.stanford.edu/assets/files/ai_index_report_2026_chapter_2_technical.pdf)
