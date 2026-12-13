# C · 六条陈述逐条核验

> 时间口径：截至 2026-12。核验日期：2026-12-04。
> 证据分级：**一手**＝当事方官方页面/原始报告/官方新闻稿；**二手**＝媒体转引、第三方汇编；**未找到**＝穷尽检索后仍无原始出处。
> 每条标注三件事：**样本量 / 委托方是否为供应商 / 统计口径**。

---

## ① 核验总表

| # | 陈述 | 结果 | 关键偏差 |
|---|---|---|---|
| 1 | Mariner 2026-05-04 关停；Atlas 2026-08-09 停服；Operator 并入 ChatGPT Agent 后于 2026-08 撤下 | **前两项属实；第三项需修正** | 2026-08 撤下的是 ChatGPT **agent mode**（Operator 的继承者），不是 Operator 本身；Operator 独立站在 2025-08 就已下线，差整整一年 |
| 2 | 29% 员工承认主动破坏公司 AI 战略，Z 世代 44% | **数字属实，表述需修正** | "破坏"原文是与"用未批准工具/把公司数据贴进公开工具/拒绝使用 AI"并列的行为集合，主体是影子 IT 而非蓄意破坏；委托方 Writer 是卖企业 AI agent 的供应商（利益相关）；44% 的 Z 世代子样本量未披露 |
| 3 | bot 占网络流量 57.4%、人类 42.6% | **数字属实，口径需修正** | 口径是 **Cloudflare 自家网络上的 HTML 页面请求数**（2026-06-05 起一周），非请求全量、非独立访客、非全网；同一周"全部 HTTP 请求"的 bot 占比只有 **39.5%**；且 57.4% 里 AI bot 仅约 6 个百分点 |
| 4 | Deezer 称 44% 新上传音乐为 AI 生成 | **属实** | 是"每日**交付/上传**条目的 44%"（约 7.5 万条/天），不是曲库占比、不是播放占比；播放占比仅 1–3% |
| 5 | 14% / 31% / 17% / 约 40% 且 1 小时 56 分 | **四个数字均属实，但来自两份互不相干的调查** | 前三者出自 GoTo＋WPI 2026-09（2,500 人）；第四个出自 HBR 2025-09（1,150 人）。原文对同一指标同时给出 **40% 与 41%** 两个值 |
| 6 | 2026 年 agent 支付与商业通道进展 | **需大幅修正** | 采纳度排序应为 x402 ≫ ACP ≫ AP2；ACP 的"结账"能力在 2026-03-24 被 OpenAI 主动收缩；AP2 是"60+ 伙伴联合署名、仓库 90 天零提交"的典型高开低走 |

### 原始数字 vs 常见误传数字对照

| 指标 | 原始数字与口径 | 常见误传 | 偏差性质 |
|---|---|---|---|
| 自动化流量占比 | **57.4%**，Cloudflare 网络上前置站点的 **HTML 请求**，2026-06 首周 | "全网流量 57.4%""AI 已超过人类" | 分母放大＋主体偷换 |
| 全部 HTTP 请求的自动化占比 | **39.5%**，同一周、同一网络 | 与 57.4% 混用，制造"半年从 33% 跳到 57%" | 两个口径当时间序列 |
| AI bot 占 HTML 请求 | **6.0%**（2026-10 周）；2025-12 拆分中 4.2% | "bot 里主要是 AI""AI 爬虫淹没互联网" | 主体错认 |
| 员工"破坏"AI 战略 | **29%**（员工 n=1,200）；Z 世代 **44%**（子样本量未披露） | "29% 的员工蓄意破坏" | 行为集合被改写为动机 |
| AI 生成曲目占比 | **44%**，占**每日上传条目**（约 7.5 万条/日），2026-04 | "曲库 44% 是 AI""44% 的播放是 AI" | 分母错置（实为 1–3% 播放） |
| 收到 workslop 的比例 | 原文**同时给出 40% 与 41%**，n=1,150 非概率样本 | "约 40%"被当成单一确定值 | 原文自相矛盾被抹平 |
| 单次 workslop 处理耗时 | **1 小时 56 分**，自我报告估算 | "实测 1h56m" | 估算被当作测量 |
| Operator 下线 | **2025-07 并入 / 独立站 2025-08 前后**（官方只写"数周"） | "Operator 2026-08 撤下" | 实体与年份双错 |
| ChatGPT agent mode 移除 | **2026-07~08**，官方无公告无日期 | "2026-08-09 与 Atlas 同日停服" | 与 Atlas 混淆 |
| AP2 采纳 | 60+ 伙伴**署名**；仓库 90 天 **0 提交**、19 名贡献者 | "60 家企业已接入 AP2" | 背书当集成 |

---

## ② 逐条详情

### 1 · Google Mariner / Atlas / Operator 三条时间线

**核验结果：Mariner 属实（一手）；Atlas 属实（一手＋二手交叉）；Operator 需修正。**

**Mariner——一手，最硬。** Google Labs 的 Mariner 页面本身即为停服公告，原文：*"Thank you for using Project Mariner. It was shut down on May 4th, 2026 and its technology voyaged to other Google products."*（[labs.google.com/mariner/dashboard](https://labs.google.com/mariner/dashboard)）。The Verge 2026-05-06 的报道逐字引用同一句话，并补充技术去向为 Gemini Agent 与 AI Mode（[The Verge](https://www.theverge.com/tech/925559/google-project-mariner-shut-down)），且注明首发是 Wired 记者 Maxwell Zeff。所以"2026-05-04 关停"精确到日，成立；但**报道日（05-05/05-06）不是关停日**，引用时别把两者混为一谈。

**Atlas——一手页面确认"已退役"，但日期只能到二手。** OpenAI 帮助中心《ChatGPT Atlas retirement》开篇即 *"ChatGPT Atlas has been retired and no longer receives updates."*，全文给的是数据导出、书签迁移、卸载指引，**没有任何一处写出退役日期**（[help.openai.com/en/articles/20001371](https://help.openai.com/en/articles/20001371-chatgpt-atlas-retirement)）。日期来自三处二手且互相吻合：TechCrunch 与 The Verge 均于 2026-07-09 报道 OpenAI 宣布下线并给出约 30 天迁移期；9to5Mac 2026-08-04 的标题直接写 *"shuts down this weekend"*（[9to5Mac](https://9to5mac.com/2026/08/04/openai-explains-what-will-happen-when-chatgpt-atlas-shuts-down-this-weekend/)）；机器之心 2026-08-10 复盘写明"7 月 9 日宣布、8 月 9 日停止工作"，并算出存续 292 天。
**正确表述**：Atlas 于 2026-07-09 宣布退役、2026-08-09 停止工作；官方页面确认退役事实但不载日期，日期属**二手交叉印证**。

**Operator——这一句有一年量级的错位。** OpenAI 自己在 Operator 发布页顶部挂了 2025-07-17 的更新：*"Operator is now fully integrated into ChatGPT as ChatGPT agent… As a result, the standalone Operator site (operator.chatgpt.com) will sunset on in the coming weeks."*（[openai.com/index/introducing-operator](https://openai.com/index/introducing-operator/)）。也就是说 **Operator 作为独立产品是在 2025 年 8 月前后下线的**（OpenAI 只说"未来数周"，"2025-08-31"这个具体日子只见于维基/第三方时间线，属二手）。而 2026-08 撤下的是它的**继承者 ChatGPT agent mode**：OpenAI 帮助页 FAQ 现在写 *"ChatGPT agent mode is no longer available. For tasks with multiple steps, tell ChatGPT Work what you want to do."*，同一页并**不给撤下日期**；OpenAI 开发者论坛的"Agent Mode was removed with no real replacement"帖发于 2026-08-08，是现存最早的用户侧时间锚点。
**正确表述**：Operator 于 2025-07 并入 ChatGPT agent、独立站随之下线（2025-08 前后）；ChatGPT agent mode 于 2026-07 至 08 之间被移除，官方未发退役公告、未给日期，仅把帮助页改成"不再可用"并指向 ChatGPT Work。

---

### 2 · "29% 员工破坏 AI 战略 / Z 世代 44%"

**核验结果：数字属实，措辞需修正；委托方确为供应商。**

**一手出处**：Writer 官方新闻稿 2026-04-07（[writer.com/blog/enterprise-ai-adoption-survey-results-press-release](https://writer.com/blog/enterprise-ai-adoption-survey-results-press-release/)），标题即《WRITER Survey Finds 60% of Companies Plan to Lay Off Employees Who Won't Adopt AI》。原文第 5 条要点：*"29% of employees — including 44% of Gen Z — admit to sabotaging their company's AI strategy, for example by entering company information into public tools, using unapproved tools, or refusing to use AI."* 报告本体《AI Adoption in the Enterprise》2026 版需留邮箱下载，PDF 直链抓取为空，故**以官方新闻稿为一手**。

**样本量与口径**：2,400 人＝1,200 名 C 级高管＋1,200 名员工（不是 2,400 名普通员工）；地区为美、英、爱尔兰、比荷卢、法、德；企业规模 100 至 1 万家以上、覆盖近 30 个行业；执行期 2025-12-17 至 2026-01-25。**关键**：分母是 1,200 名员工，Gen Z 子样本量官方未披露（按 1,200 人推算，Z 世代约两三百人量级，44% 的置信区间会相当宽）。

**委托方是否为供应商：是，且高度相关。** Writer 是"企业级 AI agent 平台"，本次调查是它自掏腰包的第二年度自研究，合作方 Workplace Intelligence 是收佣的"思想领导力研究机构"（新闻稿末尾的 About 段落自述如此）。利益方向明确：报告结论越强调"员工在破坏、企业需要治理与平台"，越利好其产品叙事。同一份报告里"60% 计划裁掉不采用 AI 的员工""75% 说公司 AI 战略是做样子"这类恐吓性数字，正适合做营销素材。媒体（Fortune 2026-04-08）转引时给了平衡引述，但未质疑赞助关系。

**正确表述**：Writer 委托、Workplace Intelligence 执行的 2026 年度调查（n=2,400，其中员工 1,200；2025-12 至 2026-01）显示，29% 的员工承认有过被归类为"破坏公司 AI 战略"的行为——具体指把公司信息输入公开工具、使用未获批工具、拒绝使用 AI；Z 世代为 44%（子样本量未披露）。**"主动破坏"是研究方的框定词，行为本身更接近影子 IT 与消极抵制，两者不应等同。**

---

### 3 · "bot 57.4% / 人类 42.6%"

**核验结果：数字属实，但流传口径被系统性地放大了。**

**一手／准一手**：该数出自 Cloudflare Radar。Cloudflare 官方博客 2026-07-01《Content Independence Day, one year on》写作 *"more than 50% of traffic on the Internet is now non-human"*（[blog.cloudflare.com/agentic-internet-bot-report](https://blog.cloudflare.com/agentic-internet-bot-report/)）；官方新闻稿 2026-07-13 写作 *"roughly 57% of all web requests"*（[cloudflare.com 新闻稿](https://www.cloudflare.com/press/press-releases/2026/cloudflare-introduces-precursor-one-click-behavioral-defense-against-modern-bots/)）。**这两句就是误传的源头**——"all web requests"和"traffic on the Internet"都不成立。

【博客侧核验 2026-12-04：RIPE Labs 原文写的是 "In the week of 5 June 2026"，不是"6 月首周"；39.5% 那句的"same week"上下文紧挨着 10 月 8–15 日的 65.3%，到底指哪一周原文不清楚，引用时写"同期全部 HTTP 请求口径约 39.5%"更稳。65.3% = 非 AI bot 55.4% + AI bot 6.0% + 混合用途 3.9%，已核。】

**统计口径（本条的真正重点）**：57.4% 指的是 **2026-06-05 起那一周内，Cloudflare 网络上"HTML 内容请求"中的 bot 占比**，覆盖约全球五分之一的网站。三点限定缺一不可：（a）**请求数**，不是独立访客、不是 UV、不是带宽；（b）仅 **HTML**，不含图片/脚本/API；（c）仅 **Cloudflare 前置的站点**，不是全网。RIPE Labs 2026-11 的一篇测量文章把这层窗户纸捅破：同一周如果把**全部 HTTP 请求**都算进去，bot 占比只有 **39.5%**——因为人打开一个页面会连带拉几十个静态资源，爬虫抓完 HTML 就走（[RIPE Labs](https://labs.ripe.net/author/saber-mesgari/the-machine-majority-what-bot-traffic-looks-like-from-central-asia/)）。到 2026-10-08 至 10-15 那一周，HTML 请求的 bot 占比已升到 65.3%，其中**明文 AI bot 只占 6.0%**、混合用途爬虫（如 Googlebot）3.9%、人类 34.7%——也就是说"AI 超越人类"这句话在数据上并不成立，超越的是"非人类自动化"整体。

**另一处必须纠正的连带误传**：多个二手源把 Cloudflare Radar 全量请求口径的数字（长期在三分之一上下）与 HTML 口径的 57% 混用，制造出"半年内从 33% 跳到 57%"的假象。二者是同一张网上的两个分母，不是时间序列。

**正确表述**：按 Cloudflare Radar，截至 2026-06 首周，其网络上前置站点收到的 **HTML 页面请求**中 57.4% 来自自动化程序、42.6% 来自人类；若按**全部 HTTP 请求**计，同周自动化占比约 39.5%；其中真正的 AI 爬虫仅占 HTML 请求的约 6%。**不是"全网流量"、不是"独立访客"、不是"AI 已超过人类"。**

---

### 4 · "Deezer 44% 新上传音乐为 AI 生成"

**核验结果：属实，且一手质量最好的一条。**

**一手出处**：Deezer 官方新闻稿 2026-04-20（[newsroom-deezer.com](https://newsroom-deezer.com/2026/04/ai-generated-tracks-represent-44-of-new-uploaded-music/)）。原文：*"Deezer… is now receiving almost 75,000 AI-generated tracks per day, representing roughly 44% of the daily uploads. This amounts to more than 2 million AI-generated tracks uploaded per month."*

**口径**：分母是**每日交付/上传的曲目条数**，分子是 Deezer 自家检测工具判定为"完全 AI 生成"的条数（检测准确率自称 99.8%，误报率低于万分之一，2025 年起上线、2026-06 起对全平台打标签）。**不是曲库占比、不是播放量占比**——同一份稿子明确写 AI 曲目播放占比仅 **1%–3%**，且其中 **85%** 被判定为欺诈流量并取消分成。

**时间点与漂移**：44% 是 2026-04 的读数。该页 FAQ 已更新到 2026-07 数据：每日近 **9 万条**，2026-06 峰值时**超过 50%**。所以 44% 是"某个时点的快照"，写成"当前"会低估。另需注意"完全 AI 生成"与"AI 辅助"是两类，Deezer 只统计前者——AI 辅助音乐的占比不在这个 44% 里。

**正确表述**：Deezer 于 2026-04-20 公布，其平台每日收到的**完全 AI 生成曲目**约 7.5 万条，占**当日上传条目**的约 44%（约合每月 200 万条以上）；这些曲目仅占播放量的 1%–3%，其中 85% 的播放被判欺诈；至 2026-07 该比例已升至约 9 万条/日、峰值超过 50%。

---

### 5 · 四个数字：14% / 31% / 17% / 40%＋1h56m

**核验结果：四个数字全部属实，但它们来自两份不同调查，不能并列成一组。**

**（a）14% / 31% / 17%——GoTo＋Workplace Intelligence，2026-09-15。**
一手出处：[goto.com/blog/pulse-of-work-2026-2](https://www.goto.com/blog/pulse-of-work-2026-2)，报告名《The Pulse of Work in 2026: Opportunity, Risk, and Responsibility in an AI-Driven Workplace》。三句原文：
- *"14% have reported AI errors to a manager or leader but were told to stay quiet about them."*
- *"31% say there's unspoken pressure at work to trust AI and keep quiet about its mistakes."*
- *"17% of employees admit they've blamed AI for a mistake they made at work."*

样本量 2,500＝1,250 名全职知识工作者＋**1,250 名 IT 决策者**；地区美、加、英、爱尔兰、德、奥、瑞士、印、墨、巴西；执行期 2025-11 至 2026-01。
**口径修正**：31% 那句的原文是"有一种**不成文的压力**，要求信任 AI 并对它的错误保持沉默"，是**对氛围的感受**，不是"感到被要求闭嘴"的具体经历；14% 才是具体经历。两者不可互换。另外注意：这是**同一家机构（GoTo）2026 年内的第二份**Pulse of Work（前一份 2026-05-19 发布，主题是过度依赖与技能退化），两批样本不同、题目不同，引用时必须指明是 9 月那份。
**委托方是否为供应商：是。** GoTo 卖云通信/IT 协作套件（GoTo Connect、LogMeIn Resolve 等），报告结论"员工怕犯错、缺治理、需要工具与政策"直接对应其产品线；Workplace Intelligence 同样是有偿研究方。上一版（2025）与这一版（2026）的对比句"misuse 从 54% 升到 70%"尤宜谨慎——供应商自研究普遍存在逐年抬升以制造紧迫感的激励。

**（b）40%（或 41%）＋1 小时 56 分——HBR，2025-09-22。**
一手出处：[hbr.org/2025/09/ai-generated-workslop-is-destroying-productivity](https://hbr.org/2025/09/ai-generated-workslop-is-destroying-productivity)，作者团队为 **BetterUp Labs**，合作方 **Stanford Social Media Lab**，即"workslop"一词的发明者。
样本量 1,150 名美国全职员工，跨行业。原文两处数字**自相矛盾**，必须指出：正文写 *"40% report having received workslop in the last month"*，但同文后段算钱时写 *"given the estimated prevalence of workslop (41%)"*。这就是"约 40%"这个模糊说法的来源——**不是我们转引时取整，是原文自己有两个值**。
时间成本：*"Employees reported spending an average of one hour and 56 minutes dealing with each instance of workslop."* 由此推出每人每月 186 美元的"隐形税"，万家规模企业年损 900 万美元以上。另有辅助数：收到者估计其中 15.4% 的内容属于 workslop；53% 恼火、38% 困惑、22% 被冒犯；42% 因此更不信任发件人。
**口径警示**：HBR 文中自述这是 *"our recent, ongoing survey (which you can take)"*——**滚动、开放参与的在线问卷**，非概率抽样，无回应率、无误差范围、无加权说明。时间成本是**自我报告的估算**，不是计时测量。这三个弱点足以让 1h56m 这个精确到分钟的数字失去精度意义。
**委托方是否为供应商：是，但方向相反。** BetterUp 是 coaching/心理健康平台，BetterUp Labs 是其研究臂；它的商业叙事是"AI 不能替代人的判断与教练"，因此"AI 产出质量差、需要人来补救"这一结论**有利于**其主张。这与第 2、5(a) 条"供应商希望 AI 显得不可或缺"的方向恰好相反，值得对照着看。

**正确表述**：14%/31%/17% 出自 GoTo 委托 WPI 执行的 2026-09 调查（n=2,500，含 1,250 名 IT 决策者，2025-11 至 2026-01 执行）；"约 40% 收到过 workslop、每次平均耗时 1 小时 56 分"出自 BetterUp Labs 与斯坦福社交媒体实验室 2025-09-22 的 HBR 文章（n=1,150 美国全职员工，滚动在线问卷，原文对占比同时给出 40% 与 41%）。两组数字不可混为一组"同一份调查的发现"。

---

### 6 · 2026 年 agent 支付与商业通道（可选条）

**核验结果：需大幅修正，"协议发布"与"采纳"之间差得很远。**

**ACP（OpenAI＋Stripe）——发布最早、落地最实、但核心能力被自己收回。**
2025-09-29 与 Instant Checkout 同时发布，Apache 2.0，首发 Etsy 美国卖家、Shopify 百万商家预告跟进（Stripe 新闻稿一手确认）；PayPal 2025-10-28、Salesforce 2025-10-14 接入（此项**只见二手**汇编，未取得两家官方公告）。**转折点在 2026-03-24**：OpenAI 官方博客《Powering Product Discovery in ChatGPT》把 ACP 的定位改成"支持**商品发现**"，并直言 *"We've found that the initial version of Instant Checkout did not offer the level of flexibility that we aspire to provide."*（[openai.com](https://openai.com/index/powering-product-discovery-in-chatgpt/)）。Modern Retail 的调查给出商业原因：Etsy 称未见到可观销量；Walmart 的 Daniel Danker 对 Wired 说站内结账转化率比跳转低三倍，用户担心"每件商品都自动下单会收到五个箱子"（[Modern Retail](https://www.modernretail.co/technology/what-went-wrong-with-chatgpts-instant-checkout/)，此处为**二次转引 Wired**）。此后 ACP 主要作为商品 feed 规范存在，spec 仍标 beta，最新稳定版 2026-04-17（版本号来自第三方汇编，未逐一比对仓库）。**结论：ACP 采纳是真的，但"agent 替人结账"这个卖点在 2026 年被市场否决了一次。**

**AP2（Google）——最高调的"采纳"其实是署名。**
2025-09-16 发布，官方口径"与 60 余家支付与科技公司共同开发"，点名 Amex、Coinbase、Etsy、Intuit、JCB、Mastercard、PayPal、Salesforce、ServiceNow、UnionPay（[Google Cloud Blog](https://cloud.google.com/blog/products/ai-machine-learning/announcing-agents-to-payments-ap2-protocol)）。但第三方采纳度量给出的是另一幅图景：截至 2026-10-08，规范仓库 3,211 stars、19 名贡献者、**近 90 天 0 次提交**，无官方 npm/PyPI 包，MCP Registry 中仅 3 个服务器提及（[PinkWallet 追踪](https://pinkwallet.com/agentic/research/agent-payment-protocols-tracker-2026/)）。同期 x402 是 6,689 stars、333 名贡献者、90 天 281 次提交、npm 周下载 48.5 万。**"60 家伙伴"是公关资产，不是集成数量。**

**x402——事实标准，但"agent 支付"的成分被高估。**
TRM Labs 2026-09 的链上测量：自 2025-05 起，Base/Solana/Polygon 上由已知 facilitator 经手的 x402 结算约 **5,270 万美元 / 1.989 亿笔**，是四个协议里采纳最广、且唯一可全量链上核验的；但同一份报告的核心结论是 **"most of its volume is not agentic — and much of it isn't commerce"**，真正可归因于 agent 的月交易额只有约 **5,000–11,000 美元**（[TRM Labs](https://www.trmlabs.com/trm-tech-blog/whos-actually-paying-measuring-ai-agent-payments-onchain)）。即：笔数极多、金额极小、主体是脚本不是 agent。

**Cloudflare 按请求收费——已从"抓取"转向"使用"。**
Pay Per Crawl 于 2025 年上线（私有 beta，要求买卖双方都是 Cloudflare 客户，定价与采纳均早期）；2026-09-30 同期推 **Pay Per Use**（按"使用事件"计价）与 **Monetization Gateway**（按请求计价，闭源 beta、**仅限美国主体**、USDC on Base、经 Coinbase x402 facilitator 结算，公布 4 个生产客户）（[blog.cloudflare.com/monetization-gateway-beta](https://blog.cloudflare.com/monetization-gateway-beta/)）。Cloudflare 自己的措辞是"publishers shouldn't have to choose between blocking every agent and giving their work away"——说明此前一年的实际状态是**封禁多于收费**。

**未纳入但不应忽略的对照项**：Google 于 2026-01-11 在 NRF 发布 **UCP（Universal Commerce Protocol）**，与 Shopify 共同开发、20 余家伙伴背书（含 Walmart、Target、Etsy、Mastercard、Visa、Stripe、Adyen），把"agent 商业"的战场从支付协议转向**商品目录协议**。此条仅见二手（Google Developers Blog 转引与第三方汇编），未取得 Google 官方原文，标为**待核**。

**为什么这一条的"采纳情况"特别难写**：三个协议的度量单位根本不可比。AP2 能数的是**署名企业与 stars**，ACP 能数的是**接入商家与 spec 版本**，x402 能数的是**链上笔数与金额**——前者衡量的是公关意愿，中者衡量的是目录覆盖，后者衡量的是实际结算。把它们并列成"采纳度排名"本身就是范畴错误。唯一相对干净的做法是分层陈述：**规范活跃度**（x402 压倒性领先，AP2/ACP 近 90 天提交为零或一次）、**生产集成**（ACP 有可点名的零售商与 Shopify 默认开启，AP2 无官方生态页，x402 有 15 家 facilitator）、**真实经济流量**（只有 x402 可测，且测出来月均 agent 归因额仅 5,000–11,000 美元）。

**正确表述**：截至 2026-12，agent 支付协议的**发布密度**远高于**采纳密度**。按可核验的使用量排序为 x402 ≫ ACP ≫ AP2；其中 x402 的交易额绝大部分非 agent 驱动，ACP 的"代客结账"能力在 2026-03 被 OpenAI 主动退回"商品发现"，AP2 停留在伙伴署名与规范维护阶段；真正跑通按请求计费商业闭环的是 Cloudflare 的 Pay Per Use / Monetization Gateway，但仍处美国境内闭源 beta。**"协议已发布"与"商业通道已通"之间，在 2026 年仍隔着一次市场否决（Instant Checkout）和一次能力退回。**

---

## ③ 需要修订的其他位置

1. **"关停/停服"这类词要区分"宣布日"与"生效日"。** 三条时间线里只有 Mariner 在官方页面上同时给出两者（页面文字即 5 月 4 日）。Atlas 是 07-09 宣布 / 08-09 生效；ChatGPT agent mode 是**只有生效、没有宣布**。若原文用"某月某日关停"的句式覆盖三者，至少两处会误导。

2. **不要用 Operator 指代 2026 年被撤下的东西。** 这是全篇最容易犯的实体错位。建议统一为三个不同实体：Operator（2025-01 发布、2025-07 并入、独立站 2025-08 下线）／ChatGPT agent mode（2025-07 起、2026-07~08 移除）／Atlas（2025-10 发布、2026-08-09 停服）。三代产品十九个月，每一代都被下一代取代。

3. **供应商委托研究的利益方向不是单向的。** Writer 与 GoTo 希望"AI 问题严重、需要治理平台"，BetterUp 希望"AI 产出不可靠、需要人的判断"。三方都在卖东西，但卖的结论相反。原文若把这些数字并置成"行业共识"，等于把三份营销物证拼成了一份证据链。四条调查的利益结构可以排成一张表：

| 调查 | 委托方（卖什么） | 执行方 | 结论对委托方的用途 | 利益方向 |
|---|---|---|---|---|
| Writer 2026-04（29%/44%） | Writer，企业 AI agent 平台 | Workplace Intelligence（有偿） | 证明"员工在破坏、需要治理平台与高管级 agent" | 利好 AI 供应商 |
| GoTo 2026-09（14%/31%/17%） | GoTo，云通信/IT 协作套件 | Workplace Intelligence（有偿） | 证明"缺政策与培训、需要企业级协作与治理工具" | 利好 AI 供应商 |
| GoTo 2026-05（过度依赖） | 同上 | 同上 | 证明"员工用过头、需要护栏" | 利好 AI 供应商 |
| HBR 2025-09（40%/1h56m） | BetterUp Labs（coaching/心理健康） | 与 Stanford Social Media Lab 合作 | 证明"AI 产出需人来补救、判断力不可替代" | 利好人类教练/服务 |

四份样本全部是**供应商自研究＋有偿研究机构执行**的组合，没有一份来自学术同行评审期刊或政府统计机构。这不是说它们不可用——四份的方法论段落都写得比一般公关稿清楚——而是说：**它们测的东西可能是真的，但"测什么"是被挑选过的。** 一条实用的判据是看报告里**有没有对委托方不利的数字**：Writer 那份写了"75% 高管承认公司 AI 战略是做样子"（对 Writer 也算批评，但可归因于客户不成熟而非产品无效）；GoTo 那份写了"仅 44% 的 IT 领导者说公司有 AI 政策"；BetterUp 那份写了"半数受访者认为发 workslop 的同事更不可靠"——都还在安全区内，没有一份触及"AI 本身不划算"这一层。

4. **"比例"必须带分母。** 本批六条里有四条栽在分母上：57.4% 的分母是 HTML 请求（不是访客）；44% 的分母是日上传条目（不是曲库、不是播放）；29% 的分母是 1,200 名员工（不是 2,400 人）；40% 的分母是 1,150 人的**非概率**在线样本。任何一句省掉分母的转述都会失真。

5. **"Z 世代 44%"这类子群数字需附子样本量。** 官方未披露，按总量倒推只有两三百人，此时 44% 与 36% 的差别在统计上不可分辨。原文若把它当作"代际冲突"的硬证据，属于过度解读。

6. **HBR 那份调查的 40%/41% 应加注。** 同一篇文章给出两个值，转引时取任一个都不算错，但应说明"原文有两个值"，而不是默默选一个当成唯一真值。

7. **"57.4% 说明 AI 已超过人类"是错误推论。** Cloudflare 从未发布 2026 年 57% 那个时点的 bot 类型拆分；最近一次拆分是 2025-12-02 的 Radar Year in Review（人类 47%、非 AI bot 44%、AI bot 4.2%、Googlebot 4.5%）。到 2026-10 的拆分里 AI bot 也只占 6.0%。"非人类"≠"AI"。

---

## ④ 证据强度声明

**一手（可直接引用，无需转引）**：
- Mariner 停服公告（labs.google.com 页面原文）；
- Atlas 退役页（OpenAI 帮助中心，确认退役事实，**不含日期**）；
- Operator 发布页顶部的 2025-07-17 更新（确认并入 ChatGPT agent、独立站将下线，**不含具体日期**）；
- ChatGPT agent 帮助页 FAQ"no longer available"（确认移除事实，**不含日期**）；
- Writer 2026-04-07 官方新闻稿（29%/44% 及方法论段落）；
- GoTo 2026-09-15 与 2026-05-19 两份官方博客（14%/31%/17% 及方法论段落）；
- HBR 2025-09-22 原文（40%/41%、1h56m、$186、方法论自述"ongoing survey"）；
- Deezer 2026-04-20 新闻稿及其 2026-07 更新的 FAQ；
- OpenAI 2026-03-24《Powering Product Discovery in ChatGPT》；
- Cloudflare 2026-07-01 博客、2026-07-13 新闻稿、2026-09-30 Monetization Gateway 博客；
- Google Cloud 2025-09-16 AP2 发布博客。

**二手（可靠但需注明）**：
- Atlas 的具体停服日 2026-08-09（TechCrunch、The Verge、9to5Mac、Search Engine Land、机器之心五源一致，但无官方页面载明）；
- ChatGPT agent mode 移除的时间窗 2026-07~08（OpenAI 开发者论坛帖 2026-08-08 为用户侧锚点）；
- Operator 独立站下线日 2025-08-31（维基/第三方时间线，OpenAI 原文只说"未来数周"）；
- Cloudflare 57.4% 的 HTML 口径与 39.5% 全请求对照（RIPE Labs 第三方测量文章，其引用的一手是 Cloudflare Radar）；
- AP2 的仓库活跃度与 x402 的下载量对比（PinkWallet 追踪，方法自述透明但发布方为支付赛道创业公司，有立场）；
- x402 链上成交量（TRM Labs，链上可复核，但其"agent 归因"部分是区间估计而非测量）；
- Google UCP 2026-01-11 发布及 20 余家伙伴（仅二手，**未取得 Google 官方原文，标为待核**）。

**未找到／无法核实**：
- Writer 报告中 Gen Z 子样本的具体人数与置信区间（报告 PDF 需表单下载，直链抓取为空）；
- HBR 那份调查的抽样框、回应率、加权方式、误差范围（原文只写"ongoing survey"）；
- Cloudflare 2026 年 57.4% 时点的 bot 类型拆分（据第三方核查，该拆分自 2025-12 后未再发布）；
- Operator 独立站下线的官方日期（OpenAI 从未给出具体日）。

**一句话总结**：六条陈述的**数字本身基本都找得到原始出处**，问题几乎全部出在**分母、口径、实体与时间点的错位**上；而四条调查类数字里，**四条全部由供应商委托或由有商业立场的机构执行**——这不等于数字假，但意味着它们应当被读作"有方向的证据"，而不是"中性事实"。

**核验过程中被阻断的取数**（如实记录，避免读者误以为已读原文）：Writer 与 BetterUp 两份报告的 PDF 直链抓取返回空文本，需表单或登录，故两份均以官方新闻稿/HBR 正文为替代一手；Search Engine Land 关于 Atlas 停服日的页面被 Cloudflare 人机校验拦截，其结论以 TechCrunch、9to5Mac、The Verge 与机器之心四源替代；Google UCP 的官方技术博客未取得正文。凡此均已在正文与本节标注为二手，未以转引冒充原文。
