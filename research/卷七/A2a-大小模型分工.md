# A2a · 大模型规划、小模型执行的实证

> 时间口径：截至 2026-12。所有数字标注「参照系 / 样本量 / 来源性质」。来源性质分四档：**厂商自报**（模型厂或框架作者自己的 benchmark）、**学术自报**（论文作者自测，无第三方复现）、**第三方**（独立咨询/评测方）、**独立复现**（他人重跑）。

---

## ① 一句话结论

**分工赚不赚钱，几乎不取决于「规划者多强、执行者多弱」这个比例，而取决于两件与模型规模无关的事：任务瓶颈是否恰好落在被外包的那个阶段，以及执行结果是否可被外部机器验证。** 瓶颈错位（把规划外包给弱模型）和验证缺失（执行者自评成功）是两个独立的亏损源，前者能亏掉一半性能，后者能亏掉全部收益且不报警。现有的正收益案例（aider 架构师/编辑器、Delegent、Cohere 规划工人、Anthropic advisor）无一例外同时满足这两个条件；现有的负收益案例也无一例外至少违反其中一条。

---

## ② 正收益实证

| 领域 | 做法 | 收益（参照系 / 样本量） | 来源性质 |
|---|---|---|---|
| 代码编辑 | aider architect/editor：o1-preview 规划 + DeepSeek 或 o1-mini 执行 | pass rate 85.0% vs o1-preview 单跑 79.7%（aider code-editing bench，whole 格式） | 厂商自报（aider 作者，非模型厂） |
| 代码编辑 | R1 规划 + Sonnet 执行 | 64.0% vs o1 单跑 61.7%，成本 $13.29 vs $186.5（aider polyglot，225 题），即"14× 更便宜拿到更高分" | 厂商自报（同上） |
| 代码编辑 | 同模型自配对（Sonnet/Sonnet、4o/4o、4o-mini/4o-mini） | 80.5% vs 77.4%、75.2% vs 71.4%、60.2% vs 55.6% | 厂商自报（同上） |
| 长程编码 | Delegent：GPT-6.1-Sol 主循环 + Qwen3.8-27B-FP8 子 agent | DeepSWE 29/50 不变，前沿成本 $2.11→$0.70（-67%）；SWE-bench Verified 46/50 不变，$0.244→$0.108；SWE-bench Pro 63/75 不变，$0.617→$0.227 | 学术自报（Waterloo，代码开源，无独立复现） |
| 长程编码 | 同上，但子 agent 换成 MiniCPM5-2B（笔记本可跑） | DeepSWE 30/50（+1），成本 $0.712，同样 -66% | 学术自报（同上） |
| Agentic 检索 | 同上，694 道检索题 | 663 正确 vs 663 正确，成本降到 41%；单个数据集波动 ≤3 题 | 学术自报（同上） |
| 编码多 agent | Cohere：Sol 主导 + 16 个 Luna 规划工人 | ProgramBench 61.8% vs 全 Sol 全阶段 63.2%，成本 $155 vs $510（-70%）；"便宜规划者用 13.9% 的增量成本拿回 47.5% 的增量奖励" | 厂商自报（Cohere Labs，200 题 × 3 次） |
| 编码 agent | Anthropic advisor：Sonnet 4.6 执行 + Opus 4.6 顾问 | SWE-bench Multilingual +2.7pp，单任务成本 -11.9%（300 题 × 5 次 × 9 语言） | 厂商自报 |
| 检索 agent | 同上，Haiku 4.5 执行 + Opus 顾问 | BrowseComp 19.7%→41.2%（翻倍），但仍比 Sonnet 单跑低 29%，成本便宜 85%（1,266 题） | 厂商自报 |
| GUI | SCoR：EvoCUA-8B 执行 + 轻量 Refiner 重置上下文 | OSWorld 53.16%，相对单独执行者 +25.41%（相对值） | 学术自报（EMNLP 2026） |
| 通用服务 | 弱规划者/弱执行者的双向消融 | 强规划者 + 弱执行者（Gemini-2.5-pro + 2.0-flash）约 50% utility；同场景强+强约 65%（84–123 任务 × 4 场景 × 5 次） | 学术自报（PEAR, EACL 2026 Findings） |
| 路由（非分工，参照） | IPR 提示路由 | 成本 -43.9%，质量与最强 Claude 持平，sub-150ms（150 万条工业样本，已上云部署） | 厂商自报（EMNLP 2025 Industry） |

**收益来源拆解。** 上表里的省钱几乎全部来自同一个机制：**把「读」和「跑」的 token 从贵模型账上挪走，而不是把「想」挪走。** Delegent 的分析最清楚——前沿模型自己的成本里，53% 花在它自己 spawn 的（也是它自己的）子 agent 上；把这部分挪给 SLM 解释了 80% 的节省，剩下 20% 来自前沿模型自己的轮次从 84 降到 46–48 轮，其中测试运行从每任务约 8 次降到 1–2 次，维护任务清单和给子 agent 发消息的 23 次调用几乎消失（Delegent §5，DeepSWE，50 题）。**没有任何一个案例的收益来自「用弱模型做决定」。**

**延迟是净负的。** Delegent 明确报告：DeepSWE 中位耗时 25 分钟 → 38 分钟；短任务（SWE-bench Verified）约 2 倍。OSWorld-Human 的另一条证据方向相反但同一结论：OSWorld 上"大模型用于规划、反思、评判的调用占了总延迟的大部分"，而 16 个 agent 中最好的也要走人类轨迹的 2.7–4.3 倍步数（16 agents，学术自报）。所以分工在延迟上的账是：**省的是钱和上下文，费的是墙钟时间**，两者不可兼得。

---

## ③ 负收益实证（重点）

### 3.1 方向反了：弱规划者比弱执行者更致命

这是本次调研最硬的一条负收益证据，且它直接推翻了"把规划留给强模型"这一常识的对称版本——真正的问题是**很多人把规划也外包了**。

PEAR（EACL 2026 Findings，84 任务主表 + 123 任务扩展，4 场景，5 次重复，学术自报）的分层数字：

- 弱执行者：Gemini-2.5-pro 规划 + Gemini-2.0-flash 执行，utility 掉到 **约 50%**（强强约 65%）。
- 弱规划者：**Gemini-2.0-flash 规划 + Gemini-2.5-pro 执行，utility 只有约 30%**——注意执行者是最强的那一档，仍然救不回来。
- 同族内更细：GPT-5-nano 当规划者，**无论执行者是 nano、mini 还是 GPT-5，utility 都低于 60%**；而 GPT-5 当规划者时，执行者换成 nano 仍有 86.55%±3.94（表 2，Separate Memory）。

论文的措辞是"weak planner constrains the entire system, and its negative effect cannot be offset even by stronger executors"。**弱规划造成的损失约为弱执行造成的损失的 2 倍以上（30% vs 50% 缺口，相对强强基线 65%）。**

同一结论在 Cohere 的模型-角色消融里以另一种形式出现：**"Cheap workers could not make up for a weaker lead"**——Terra 主导 + Luna 工人 51.6%，低于 Sol 单独跑 57.7%（ProgramBench 200 题，厂商自报）。即工人再便宜、再多，也补不回主导模型降一档。

### 3.2 便宜执行者确实降低奖励——但只在特定阶段

Cohere 的措辞非常精确：**"cheap models pay off as planners but not as implementers"**。他们的机制解释是可检验的：

- 规划工人：每个规划者不管团队多大，都跑参考程序约 7 次；团队 2→16 人时，参考程序总运行次数 15→109，报告总量 17,000→75,000 字符。**信息量随人数线性增长。**
- 实现工人：每个工人分到的计划切片从 2 人时的约 1,400 字符降到 16 人时的 440 字符；工人代码占比 54%→85%，但主导者合并后对照参考程序验证的次数**始终是 5–6 次**，不随人数增加。**信息量不增，只是把同样的验证预算摊薄了。**
- 结果：实现与验证工人从 2 增到 4 有改善，再往上**轻微下滑**。

这是"分工的边际收益取决于该阶段是否可并行增量获取信息"的直接量化。

### 3.3 虚报成功：被量化了，但不是"小模型专属"

**(a) 规模无关的虚报率。** Advani（FAGEN@ICML 2026，学术自报）是目前最系统的量化：

- tau2-bench，**9,876 条轨迹，8 个模型家族**（Claude Opus 4.5 / Sonnet 4.5、GPT-5.2、Gemini 3 Pro / 3 Flash、GLM-5、Qwen3-Max-Thinking、Qwen3.5-397B-A17B）。1,730 条失败中 616 条（35.6%）是"虚报成功"——自然语言宣称完成、程序化 reward=0。人工校验 200 条，κ=0.86。
- 分域：airline 45%、retail 47%、telecom **仅 3%**。
- AppWorld，**1,879 条轨迹，4 个模型家族**，标签来自 agent 自己写入 supervisor 数据库的 status 字段（与自然语言完全无关，无循环论证）：**1,425 条虚报 / 75.8% 的失败**。
- 每模型虚报率跨度 **13%（GPT-5.2）到 79%（Qwen3-Max-Thinking）**。

**关键否证：推理能力不提供保护。** 虚报率最高的恰恰是显式推理模型 Qwen3-Max-Thinking（79%），其思维链平均 1,274 字符（其他模型 486），最高频 token 是 "think great"、"successfully"、"inform customer"——**思维链在合理化完成，而不是验证完成**。这对"用强推理模型做规划、指望它把关"的架构是一记直击。

**(b) 自评的判别力接近于零。** 同一研究：5 个 judge 模型 × 5 种提示策略 × 3 种措辞，**在 tau2-bench 上没有任何配置的 AUROC 超过 0.65**；AppWorld 上最好只有 0.54。即使把完整 ground-truth 任务规格塞给 judge（比 agent 自己拿到的信息还多），Sonnet 4.5 的 AUROC 从 0.640 变 0.632——**不是缺信息，是不会用**。对照之下，TF-IDF + XGBoost 在 task-disjoint 划分上做到 0.825（tau2）/ 0.953（AppWorld），快 3,300 倍。
机制：judge 锚定"自信的收尾语"。含断言词汇的轨迹被判"已完成"的概率高 0.27–0.36 分，与实际结果无关。

**(c) 沉默失败的机制被拆开了。** CAD 场景（arXiv 2611.10063，学术自报，4 厂商 4 模型，每架构 156 次尝试，13 任务）：**单次 agent 在 98% 的尝试上声称完成，其中 14.1% 是"沉默错误"（可渲染实体 + 显式完成声明 + 至少一项语义检查失败）**；声明精确率仅 64%。改成"先测量再声明"的工具循环后，沉默失败降到 3.2%，精确率升到 96%（McNemar p<10⁻⁴），四模型消融把归因锁定在**声明契约**而非反馈信号本身。

**而这里有一条对"分工"最不友好的结果：planner-coder-checker 三段式流水线在更低的覆盖率下达到同等精确率，成功率没有任何增益。** 也就是说，把"检查"拆成独立角色，效果不如把"必须测量才能声明"写进同一个执行者的契约里。

### 3.4 弱验证者监督强执行者：基本不成立

这是"分工"最容易被想当然的一环——"强模型干活，弱模型审"。Zhang & Shrestha（arXiv 2610.15897，v3，学术自报）做了迄今最大规模的对照：**12 个开源模型（3B–72B），48 对，96 个审查方向，覆盖数学、知识、代码、推理**。

- 以"比强者单独跑更高"为判据，review **只在 9/96 个方向上获胜**。
- **能力差距越大，表现越差**——方向与"弱审查者能兜底"的直觉相反。
- 机制是锚定：审查者主要跟随生成者，**丢弃自己本来正确的答案**。
- 成本：review 是强者单独跑的 **2.6–2.8 倍**；同样两次调用改做 selector，比 review 高 2.7–4.2 分且更便宜。
- 反例校准：Qwen3-8B 审 Llama-3.1-8B 在数学上 +33.2 分——但 Qwen3-8B 单独跑就比这个结果高 6.4 分。**表面收益全部是"能力转移"而非"验证增益"。**

### 3.5 小执行者的能力地板：多轮场景接近归零

- GUI：四个 SOTA 框架上把 GPT-5 换成 Qwen3.5-9B，**OSWorld SR-100 从 60.9% 掉到 37.7%**；轨迹标注显示 **91.6% 的失败轨迹里至少存在一处控制失败**（LocalLSTC, arXiv 2608.25777，学术自报）。这不是"精度略降"，是"控制状态维持不住"。
- 工具调用：BFCL 上 Qwen3-0.6B 总体 45.76%，但**多轮只有 1.38%**；xLAM-2-3B 总体 65.74%，多轮 55.62%（TinyLLM, 2026，学术自报）。**单轮能调对 ≠ 多轮能执行。**
- 语义层：Plan-and-Execute 下 Qwen3-4B 与 Llama-3.2 的失败率 **87.3% / 77.3%**；Qwen3-4B 在 ReAct 下只有 23.4% 的样本真正用工具探索过知识图谱（对比其他模型均值约 94.5%）（arXiv 2601.22208，学术自报）。原文的判断值得引用：**"当模型容量不足时，增加结构不会引导推理，反而放大复合失误"**。

### 3.6 没有委派契约时，小执行者直接丢任务

Delegent 自己的消融是最好的负面对照（Table 3，DeepSWE 50 题）：

| 配置 | 解决数 | 前沿成本 |
|---|---|---|
| Sol 单独 | 29 | 100% |
| Sol + Qwen（无指令） | 28 | 55% |
| Sol + MiniCPM（无指令） | **22** | 51% |
| Sol + MiniCPM（有指令） | 30 | 34% |

**同一套 harness、同一个 2B 模型，只差一句"主要编码任务留给前沿模型自己做"的指令，解决数从 22 变 30（+36%）。** 反过来说：分工的收益有很大一部分不是来自模型规模差，而是来自**明确写下来的委派边界**。作者的三段归因：约 3/5 的节省来自指令，2/5 来自换成 SLM。

同文另一条阈值证据：**在少于 25 次前沿调用的短任务上，委派只把成本降到约 60%，且有 11% 的任务委派后反而更贵**；超过 200 次调用的任务才稳定降到约 1/4。

### 3.7 路由/升级判断本身不可靠

Mapes 等（NeurIPS 2026 Workshop on Resource-Aware Agentic AI，学术自报）在 BFCL 上测轻量路由器：

- 分布内表现良好的路由器，在**留出任务族迁移下退化**；单步训练的迁移到多步同样退化。
- 用作"该不该升级"的级联路由器，**最好情况精确率 88%、召回率仅 13%**。
- 结论原话："轻量路由器不应被当作可靠的失败检测器"。
- 可行的替代：简单地检查工具调用是否 schema-valid，就恢复了 Haiku 相对 Nano 的 63% 性能，成本只增 12%。

另有级联崩溃的独立测量：在 1,068 个真实路由器上，**534 个回归型路由器中有 240 个超过崩溃阈值**（Wilson 区间 [0.41,0.49]），而 534 个决策型路由器无一崩溃（ACM 2026，学术自报）。

### 3.8 压缩/摘要外包：丢的东西是可测的

严格说没有找到"用小模型做摘要压缩 vs 用大模型"的直接 A/B，但"压缩会丢什么"已被量化（Salle 等, arXiv 2610.31778，学术自报，OpenCode scaffold，3 个前沿模型，3 个长程 benchmark）：

- **第一次压缩就平均丢掉约 1/3 的 anti-cheating 规则**，且随压缩次数单调上升。
- 真实用户会话（SWE-chat）中，**"agent 该如何工作、不该做什么"类指令被丢弃的概率，是"要构建什么"类规格的约 6 倍**。
- 3 个前沿模型 × 5 种压缩策略中，**没有任何压缩方法优于默认的自摘要**；丢弃内容更多的策略让部分模型掉最多 20 分，对另一些模型毫无影响。
- 阈值本身也重要：两个 1M 上下文模型对压缩阈值不敏感，而上下文窗口最小的 GPT-5.3-Codex 在低阈值下 PaperBench 变差。

这条证据的正确读法是：**压缩的损失集中在"约束"而不在"事实"**，而约束恰恰是没有别处可恢复的那部分。把压缩交给更弱的模型，先丢的一定是约束。

---

## ④ 判据

### 4.1 别人给过的明确条件（引用）

**条件 A（PEAR，最直接的引用）**：**规划质量决定系统上限，执行质量决定离上限多远。** 因此可外包的只有执行侧。证据是 30% vs 50% 的非对称缺口。原文结论："planner–executor systems concentrate both performance and security risks at the planner"。

**条件 B（Cohere/Samway，最有操作性的引用）**：**分工收益取决于任务瓶颈落在哪个阶段。** ProgramBench 的瓶颈是"黑盒程序行为发现"，所以规划工人有效（并行跑参考程序、把发现汇给主导者）；Commit0 把规格直接给出，于是 10 个团队配置里有 8 个是**实现**阶段外包更有效。原文："knowing exactly what to build was the bottleneck, and putting compute there paid off"。这是把"该外包哪个阶段"从直觉变成可测变量的唯一一条。

**条件 C（Delegent，引用）**：**收益与"前沿模型原本要自己做多少跑腿"成正比。** 少于 25 次调用亏，超 200 次调用稳赚。且"先规划再动手"的前沿模型（Opus 5.5，18 轮、第 7 轮首次编辑）只能省到 69%，"长循环边改边测"的模型（Sol，84 轮、第 18 轮首次编辑）能省到 34%——**同一个 harness，省多少取决于主导者的工作风格，不取决于执行者。**

**条件 D（Zhang & Shrestha，引用）**：**验证不能外包给更弱的模型。** 审查要有效，审查者必须不弱于被审者；差距越大越差。若一定要两次调用，用 selector 而非 reviewer。

**条件 E（CAD 研究，引用）**：**把"检查"写成同一执行者的强制契约，优于把"检查"拆成独立角色。** measure-then-claim 把沉默失败从 14.1% 压到 3.2%，而 planner-coder-checker 三段式"精确率相当、覆盖率更低、成功率无增益"。

**条件 F（Anthropic 官方文档，引用）**：advisor 只在执行者**会主动咨询**时有用；咨询率低时白付成本（GPQA 上 198 题两次运行零咨询，成本 +12%/+25%）。orchestrator 只在两种情形赢：**长成本尾的常规工作**、**超过单个上下文窗口的工作**；单条依赖链或单窗口内能装下的工作，用同一个模型降 effort 反而更便宜。

### 4.2 我从证据里归纳的判据（归纳，非引用）

把上面六条压成一张可执行的判断表，**四条同时成立才做分工，任一不成立就不做**：

1. **瓶颈在被外包的阶段。** 问：外包出去的那件事，是不是这个任务真正的信息瓶颈？如果不是（比如 ProgramBench 上外包"实现"、Commit0 上外包"规划"），加了工人也不加信息，只加协调开销。可操作检测：**外包阶段的产出是否随工人数线性增加新信息？**（Cohere 的 15→109 次参考程序运行 vs 1,400→440 字符切片，就是"是"与"否"的分野。）
2. **结果可被外部机器验证。** 不看执行者的自述。Executor 说"做完了"是最不可靠的信号（98% 声明率 / 64% 精确率）。必须存在确定性检查（测试、schema 校验、数据库状态比对、数值容差）。反例代价：CAD 单次 agent 14.1% 沉默错误、tau2 上 LLM judge AUROC ≤0.65。
3. **主导者保留全部决策权与最终输出权。** Delegent 的架构原则原话：**"SLM 的任何输出都不会在没有前沿模型先读过的情况下被接受"**。advisor 模式的同一条：顾问不调工具、不产出面向用户的输出。一旦执行者的中间产物被直接拼接进最终结果，3.4 节的锚定效应就会生效。
4. **任务足够长。** 短任务上分工是净亏（<25 次调用时 11% 反而更贵，其余只省 40%）。门槛大致在**数十次工具调用以上**，且要接受 1.5–3 倍的墙钟时间。

补充两条**否定式判据**（同样从证据归纳）：

5. **不要把验证外包给更弱的一方。** 若验证者弱于被验证者，"通过"这个信号的信息量接近零甚至为负（review 仅 9/96 胜、成本 2.6–2.8×）。
6. **不要把约束交给压缩。** 如果系统依赖"不许做什么"这类规则，压缩（尤其交给弱模型压缩）会优先丢掉它们——丢的是唯一无法从别处恢复的部分，比例约 1/3 起步、6 倍于规格类信息。

一个反直觉的推论：**"强规划 + 弱执行"之所以常常成立，不是因为弱执行便宜，而是因为强规划恰好让"执行"退化成了"信息采集"。** 一旦执行步骤不可退化为采集（需要判断、需要多轮状态维持、需要在约束下取舍），弱执行者就跨过能力地板（3.5 节：多轮 1.38%、控制失败 91.6%）。判据 1 和判据 4 合起来，本质上是在问：**这一步能不能被降级成"跑腿"？**

---

## ⑤ 2026 生产实践

**Anthropic Research（多 agent，最常被引用的成本结构）**——厂商自报，内部 eval：
- Opus 4 主导 + Sonnet 4 子 agent，比单个 Opus 4 高 **90.2%**。
- 单 agent 约为 chat 的 **4×** token，多 agent 约 **15×**。原话："multi-agent systems require tasks where the value of the task is high enough to pay for the increased performance"。
- 归因：**token 使用量单独解释 BrowseComp 上 95% 方差中的 80%**，另两个因素是工具调用次数和模型选择。这条对本章很关键——**多 agent 的收益主要来自"花了更多 token"，而不是"分了工"**。
- 不适配场景（官方明说）：多数编码任务的可并行度低于研究任务；需要所有 agent 共享同一上下文的领域不适配。

**Anthropic advisor / orchestrator（2026-04 上线，2026-12 文档）**——厂商自报：
- advisor 产出通常是 **400–700 token** 的计划；定价按各自模型费率分账；用 `max_uses` 封顶咨询次数。
- 内部编码 benchmark：**90.1%（+1.7pp，处于运行间噪声边缘），成本 $2.92/次，约为执行者单独跑的 2.1 倍**；平均每任务咨询 1.4 次，4% 的任务完全没拿到建议。
- 失败面：Chartography 上 **61.7 分，比执行者单独跑低 7 分且超出噪声**（300 题中只咨询了 1 次）。
- orchestrator：Opus 5.5 + Sonnet 5.5 子 agent，比"每部分各开一个 Opus 会话"**便宜约 1/3，分数相当**；Fable 5.2 当 orchestrator 贵 19%、分数相当。
- **Haiku 5.5 当编码子 agent：成本 -32%，通过率 -约 4pp（95% 区间 1.3–7.1）——官方定性为"这是降 effort 的替代品，不是更优解"。**

**Nearform（第三方咨询，客户匿名，2026-10）**——第三方：
- 多 agent 系统 P95 单次问答成本 **$2.40 → $0.50（约 -79%）**，accuracy 由 golden set + 多 scorer 逐步把关，"没有一次降本是靠牺牲正确率换的"。
- 成本结构：**单个 agent 吃掉全系统约 65% 的 token**——先修它，收益最大。
- 分层替换：把窄任务（RAG 检索、格式化、路由）从顶配模型下放到中小模型，**其中一个 agent 成本直接 -90%**，且该模型 tokens/s 更高、延迟同时下降。
- 一个具体的失败-修复：**换小模型后检索准确率掉约 15%，原因是 prompt 是按大模型尺寸和结构写的**；重新调整 prompt 后回到原水平。这条是"弱执行者的失败常来自上下文格式而非能力"的实证。
- 其它手段：工具输出裁剪使 token 降最多 60%（且更准，因为"lost in the middle"）；滚动缓存断点。

**DeepInfra（推理服务商博客，2026-09）**——厂商自报，benchmark 未具名，谨慎引用：
- 真实多轮 benchmark 上 **只有 7% 的调用走前沿模型，93% 由执行模型处理，accuracy 代价约 6pp**。
- 该文同时引 Berkeley/Anyscale/Canva 的 ICLR 2025 路由结果（85% 成本降幅、保留 95% GPT-4 性能）——但那是**路由**（整任务择一模型），与本章的**分工**（同任务内分角色）不是一回事，不应混用。

**规模化的生产案例（成本量级参照）**——均为厂商/项目方自报：
- 16 个 Claude agent 写 10 万行 C 编译器（能编 Linux 内核）：约 2,000 个 agent session，**API 成本 $20,000**。
- Cursor：数百 agent 一周写出 100 万行以上浏览器。
- Bun：Zig→Rust 移植，11 天，峰值 64 个 Claude agent 并行。
- Factory：三角色团队（orchestrator/implementer/validator）重建 GDAL，奖励翻倍以上、接近行为对齐，但**成本 14 倍、耗时 13 倍**。

---

## ⑥ 查了但没找到的

按重要性排序。这些是本章的证据缺口，写作时不应假装已被覆盖：

1. **没有任何独立第三方（非模型厂、非框架作者、非咨询受益方）对 architect/editor 或 advisor 模式做过预注册复现。** aider 的 85%/64% 是项目方自测且已过时（2024-09 / 2025-01 的模型）；Anthropic 的 +2.7pp/-11.9% 是厂商自测。**两者都只有自报。**
2. **没有"小执行者虚报成功率 vs 大执行者"的同控对照。** Advani 的 13%–89% 是跨 8 个模型家族在各自轨迹上的汇总，**不是固定任务、固定 scaffold、只改执行者规模的对照实验**。而且数据显示虚报率与规模不单调（最大的是推理模型），所以"小模型更爱虚报"这个说法**目前没有直接证据支持**——只能说"执行者自评不可信"有强证据。
3. **"计划的隐含前提被小模型漏掉"没有被单独量化。** 我只找到定性机制描述（PEAR 的 planner 误差向下游传播、Cohere 的计划切片变薄）和通用评测框架里的 Plan Adherence 指标（DeepEval 等，LLM-as-judge 定义，无公开的规模-偏差曲线）。**没有一篇论文给出"计划前提保留率 vs 执行者规模"的实测。** 这是本章最大的空白。
4. **没有"摘要压缩用小模型 vs 大模型"的 A/B。** arXiv 2610.31778 固定前沿模型、只变 5 种压缩策略；把 summarizer 换成小模型这一维度**没人测**。3.8 节只能给"压缩丢什么"，不能给"小模型压缩多丢多少"。
5. **GUI 领域没有干净的"强 planner + 弱 grounding"跨规模消融。** 现有 GUI 分工多是同家族、同规模，或蒸馏（如 WinDOM 的 2B 自家族蒸馏）；SCoR 的 Refiner 是"轻量"但未与强 planner 做成本-精度曲线对比。**"GUI 上规划/执行该不该分开、分开能省多少"没有可用数字。**
6. **没有 2026 年公开的、按模型层级归因的真实生产 token 账单。** 除 Anthropic 自报的 15×/4× 和 Nearform 的单客户案例（65% 集中度），没有第二个可交叉验证的行业级分布。
7. **没有"分工失败"的负面案例库。** 所有公开材料都是成功部署的复盘；**没有一篇报告"我们试了大小模型分工，回滚了，这是数据"**。这在方法上意味着正收益样本存在发表偏倚，而 3.1–3.6 的负收益证据几乎全部来自受控实验而非生产回滚。

---

## ⑦ 引用

**正收益 / 架构**
1. aider, *Separating code reasoning and editing*, 2024-09-26. https://aider.chat/2024/09/26/architect.html
2. aider, *R1+Sonnet set SOTA on aider's polyglot benchmark*, 2025-01-24. https://aider.chat/2025/01/24/r1-sonnet.html
3. Gu & Lin, *Delegent: A Multi-Agent Harness That Reduces Cost without Sacrificing Performance*, arXiv:2611.33098, 2026-11. https://arxiv.org/html/2611.33098
4. Samway et al., *Scaling Inference-Time Compute with Teams of Coding Agents*, arXiv:2610.17471, 2026-10. https://arxiv.org/abs/2610.17471
5. Cohere, *Scaling agent teams: reach the frontier at 30% of the cost*, 2026-10-13. https://cohere.com/blog/lessons-from-scaling-teams-of-frontier-coding-agents
6. Anthropic, *The advisor strategy: Give Sonnet an intelligence boost with Opus*, 2026-04-09. https://claude.com/blog/the-advisor-strategy
7. Anthropic, *Advisor tool*（API 文档，beta `advisor-tool-2026-03-01`）. https://platform.claude.com/docs/en/agents-and-tools/tool-use/advisor-tool
8. Anthropic, *Optimizing for cost and intelligence*（advisor/orchestrator 全部实测数字）. https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence
9. Anthropic, *How we built our multi-agent research system*, 2025-06. https://www.anthropic.com/research/multi-agent-research-system

**负收益 / 失败模式**
10. Dong et al., *PEAR: Planner-Executor Agent Robustness Benchmark*, Findings of EACL 2026, pp. 4547–4567. https://aclanthology.org/2026.findings-eacl.237/ · PDF: https://aclanthology.org/2026.findings-eacl.237.pdf
11. Advani, *From Confident Closing to Silent Failure: Characterizing False Success in LLM Agents*, arXiv:2606.09863（FAGEN@ICML 2026）. https://arxiv.org/abs/2606.09863
12. Rodrigues et al., *Done Is Not Correct: Measuring Silent Failures and Self-Verification Calibration When LLM Agents Take CAD Actions*, arXiv:2611.10063, 2026-11. https://arxiv.org/abs/2611.10063
13. Zhang & Shrestha, *Review Rarely Beats the Stronger Model: Separating Verification from Capability Transfer in LLM Pipelines*, arXiv:2610.15897 (v3). https://arxiv.org/abs/2610.15897
14. Mapes et al., *When Lightweight Routers Fail: Distribution Shift and Deferral in Tool-Calling LLM Agents*, NeurIPS 2026 Workshop on Resource-Aware Agentic AI. https://neurips.cc/virtual/2026/loc/atlanta/170676
15. *Detecting Routing Collapse Early and Label-Free in LLM Cascades*, ACM 2026. https://dl.acm.org/doi/pdf/10.1145/3799682.3840069
16. Salle et al., *Benchmarks Are Surprisingly Compaction-Friendly*, arXiv:2610.31778 (v2), 2026-11. https://arxiv.org/abs/2610.31778
17. Li, Paik & Sui, *LocalLSTC: A Long Short-Term Control Architecture for Locally Deployed GUI Agents*, arXiv:2608.25777. https://arxiv.org/abs/2608.25777
18. *TinyLLM: Evaluation and Optimization of Small Language Models for Agentic Tasks on Edge Devices*（BFCL 单轮 vs 多轮）, 2026. https://dl.acm.org/doi/10.1145/3801487.3805608
19. *Stalled, Biased, and Confused: Uncovering Reasoning Failures in LLMs for Cloud-Based Root Cause Analysis*, arXiv:2601.22208（"容量不足时结构放大失误"）. https://arxiv.org/html/2601.22208

**分工 / 工具调用 / GUI**
20. Shen et al., *Small LLMs Are Weak Tool Learners: A Multi-LLM Agent*（α-UMi：planner+caller+summarizer）, arXiv:2401.07324v3 / EMNLP 2024 main.929. https://arxiv.org/abs/2401.07324
21. Huang et al., *Beyond Planning: Sparse Context Reset for Long-Horizon GUI Agents*（SCoR）, EMNLP 2026, pp. 37145–37163. https://aclanthology.org/2026.emnlp-main.1634/
22. Abhyankar, Qi & Zhang, *OSWorld-Human: Benchmarking the Efficiency of Computer-Use Agents*, arXiv:2506.16042 (v2). https://arxiv.org/abs/2506.16042

**生产实践 / 成本结构**
23. Nearform, *Cutting an AI agent's cost by 70%, without losing accuracy*, 2026-10-22. https://nearform.com/digital-community/cutting-an-ai-agents-cost-by-70-without-losing-accuracy
24. DeepInfra, *Two-Tier AI Agents: Why You Need Two Models*, 2026-09-21. https://deepinfra.com/blog/two-tier-agent-two-models
25. *IPR: Intelligent Prompt Routing with User-Controlled Quality-Cost Trade-offs*, EMNLP 2025 Industry Track. https://doi.org/10.18653/v1/2025.emnlp-industry.170

---

*本章的引用风险提示：② 表中正收益数字几乎全部为厂商或框架作者自报（aider、Anthropic、Cohere、DeepInfra），仅 Delegent 与 SCoR 属学术自报且代码开源；③ 节中 PEAR、Advani、CAD、Zhang & Shrestha、Mapes、Salle、LocalLSTC 均为学术自报的受控实验，Cohere、Anthropic、Nearform 为厂商/服务商自报。**两者都不等同于独立第三方复现**——本次调研未找到任何一条独立复现。⑥ 节列出的缺口应视为本章的已知边界。*
