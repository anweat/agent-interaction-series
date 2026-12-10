# 附录 11b：分层抽象与固化判据（agent 系统侧）

> 子代理原始交付。当前日期 2026-12。

## 问题重述

"agent 的分层"常被混同于"多智能体编排"。本报告只讨论**单个 agent 内部**的三条纵向切面：(a) 能力以什么粒度被固化（技能库）；(b) 运行时被切成哪几层职责（harness）；(c) 目标被切成几级子任务（分解）。三者共享同一个经济学问题：**固化的边际收益（复用、省 token、确定性）是否大于间接层的边际成本（调试、trace 膨胀、失配脆性）**。

## 技能分层的谱系

| 层级 | 粒度 | 代表工作 | 证据强度 |
|---|---|---|---|
| L0 原语 | 单次工具调用/单动作 | CodeHack 的 primitives（2609.31076）；AutoHarness 生成的 code policy（2603.03329） | 强 |
| L1 原子技能 | 一个可执行函数，单一可验证后置条件 | Voyager（2305.16291）；CRAFT（2309.17428）；LIBRA 的 per-tool 可执行契约（2611.05445） | 强 |
| L2 组合技能 | 多技能按前置/后置依赖编排 | Odyssey 40 原语 + 183 组合技能（2407.15325）；SkillWeaver 的 DAG 计划（2606.18051） | 中—强 |
| L3 工作流/任务网络 | 跨叶子的层级 + 可重规划 | HTN-Orchestrate（2610.22195）；SkillLens 四层图（2605.08386）；SkillZip 的可逆宏（2608.05604） | 中 |
| L4 harness | 整个 agent 程序（context+工具+控制） | Grow the Harness（2609.26760）；Meta-Harness（2603.28052）；HarnessFlow（2611.06254） | 中 |

**粒度与检索效率的关系是本主题唯一有定律级证据的地方。** `The Scaling Laws of Skills`（15 个前沿模型、1,141 个真实技能、300 万次路由决策）给出：单步路由准确率随库规模**对数衰减**，所有模型 R²>0.97；错误形态从"局部技能竞争"演进到"跨族漂移"再到被过度通用的 **black-hole skills** 捕获；修正后 held-out 路由准确率 71.3%→91.7%，被劫持率 22.4%→4.1%。这意味着"多堆技能"本身是负资产，**结构、粒度与暴露策略**才是变量。

三条互补的粒度结论：
- **原子粒度可复现**：CRAFT 的流水线是采集→验证→抽象为代码片段→去重，明确报告产出工具"低复杂度、原子性"。
- **粒度错配是最贵的错误**：SkillSeam（2609.13321）用受控扰动测得，单一"粒度混搭"造成 **−12.5pp** 准确率下降，是其六项原则中最大跌幅；扁平化持久层使加载 token **+60%**，含糊触发词使路由冲突 3/32→30/32、token 膨胀 3.7×。
- **粒度同时是检索的前提**：SkillWeaver 发现分解质量是首要瓶颈（步骤级类目召回仅 34.2%），且"正确粒度是有效检索的先决条件"。

## harness 分层的三视图

**context 层（什么进窗口）**。Anthropic 的立场是"最小高信号 token 集"：用 **progressive disclosure**——启动只加载所有技能的 name+description，命中后再读正文，再按需读捆绑文件；长任务用 compaction、结构化笔记、子 agent。这是一条明确的"分层即省 token"论证，但没有给出分层深度的定量边界。

**工具层（能做什么）**。Anthropic 的失败模式判断是"bloated tool sets"——覆盖过多功能、产生歧义决策点；判据是"**人类工程师都无法确定该用哪个工具时，agent 更不可能**"。这与 LIBRA 的诊断同源：独立按请求相似度排序会召回目标工具却漏掉前置工具（认证、ID 查询、状态初始化）。

**控制层（谁决定下一步）**。三种自动化程度：
- AutoHarness：合成防止非法动作的 harness，在 145 个 TextArena 游戏中消除全部非法落子，使小模型超过 Gemini-2.5-Pro；推到极限可生成**完整 code policy**，在 16 个单人对局上平均奖励超过 GPT-5.2-High。
- Meta-Harness：外层循环**搜索 harness 代码**，proposer 通过文件系统读取所有历史候选的源码、分数与 trace；在线文本分类上比 SOTA context 管理 +7.7 分且 context token 少 4×。
- Grow the Harness：从**无策略 scaffold** 出发，用**函数级执行 DAG** 把失败定位到有界代码面，再用 success-first held-out gate 回滚有害修复。结果：6 个设置中 5 个取得最高均值成功；相对 Tool-Calling 减少 LLM 调用 **76.0–91.8%**、部署推理成本 **74.4–98.6%**；WebArena-Verified 上跨 4B–120B 保持 44.7–45.3%，而 Tool-Calling 在 4B 上跌到 6.7%。

## 子目标分解与重规划

HTN 的现代用法不再是"预编译方法库"，而是**把分解时机推迟到证据到达**。HTN-Orchestrate 是双层结构：Planner 维护子任务层级与**兄弟间先后依赖**，在 Prerequisite 结果可用前不展开该子任务；结果按 **AND 语义**上行合成；当前网络无法解决时用累积证据**重建**任务网络。五个 benchmark 上 BrowseComp 89.73%、SUPERChem 73.44%，分别超 Agent Team 2.45 / 4.69pp。其关键区分是**父子分解边**（决定结果如何合成）与**兄弟依赖边**（决定何时可分解）不是一回事。

**粒度与重规划成本的关系，只有间接量化**：HTN-Orchestrate 的消融显示三者各自有贡献，但**未报告"分解深度 vs 重规划次数"的曲线**。因此这一权衡**未见直接的量化研究**，目前只有架构层面的论证。

## "固化 vs 留给模型"的判据（正反证据）

**正方（把重复控制留成代码）**：
1. Grow the Harness 的机制性论据：标准 harness 让模型在每个任务的 context 里**重建同一批控制决策**；把这类决策沉入代码后，成本与模型规模解耦。
2. Anthropic Skills 文档给出同类判据但换了理由：排序列表用 token 生成远比跑排序算法贵，且很多应用需要**只有代码能提供的确定性**。
3. AutoHarness 的极端版：连策略整体写成代码，小模型合成的 code policy 奖励超过大模型。
4. 反面佐证——**固化难以自动获得**：L2HP 实验显示 LLM 生成层级规划模型时语法有效率仅 **1%**（经典规划为 20%）；"Procedural Knowledge Improves Agentic LLM Workflows"发现**手写 HTN** 能让 20B/70B 模型超过 120B 基线，而 **LLM 自建 HTN 提升较小**。【博客侧核验 2026-12-05】原文摘要的说法是"使用 HTN"让 20B/70B 超过 120B，手写的另说"dramatically improve"，并非"手写 HTN 才能超过"。L2HP 即 [arXiv 2511.18165](https://arxiv.org/abs/2511.18165)，PlanBench 上的初步研究。

**反方（不要过早固化）**：
1. **抽象是漏的**。CodeHack 的对照：技能相对原语使游戏进程近 3×、单局推理成本 −86%，但作者强调"保留原语提供库不足时的灵活性"。Adaptive Skill Granularity 直接测到"固定宏执行在适用时高效，但在失配下脆"。
2. **演化收益可能大部分是假的**。Harness-Delta Attribution 把 harness 演化增益拆成过拟合、test-time scaling 与残差：21 个显著增益设置中，**过拟合平均占 54%、test-time scaling 占 14%**。
3. **演化本身可能不划算**。RSI Tax：一个**有界笔记基线**在准确率上追平或超过 Meta-Harness / EvoSkill / RRSI，同时总 token 省 **65.6–71.0%**；三种 RSI 方法中**验证占自提升成本的 74.8–93.6%**。
4. **连续固化会遗忘**：Meta-Harness 在 SWE-Bench 演化到 94.0%，再在 FeatureBench 上继续演化后跌到 **32.0%**（相对 −66%）。【博客侧核验 2026-12-04】两个不同基准的分数，不能叫"跌"，博客不用。
5. **收益可能落在噪声内**：EmoHarness 中 scaffold 改动 −0.79~+2.54 分，无一通过 Holm 校正。
6. **间接层本身有害**：Anthropic《Building effective agents》明说框架"制造额外抽象层，遮蔽底层 prompt 与响应，更难调试"。

**可操作的合取判据（由上述证据归纳，非原文）**：只有当某项控制同时满足 ①跨任务**重复出现**、②结果**可机器验证**、③固化后有**held-out 回归门**、④失败可**局部回滚**，才固化为代码；否则留给模型。验证成本高于复用收益时（RSI Tax 的 74.8–93.6%），不该固化。

## 分层的代价（量化）

- **层级放大了故障传播**。跨层故障注入研究（29,000+ 次执行、100 任务、5 域、3 种拓扑）测得：通信故障下**扁平拓扑任务成功率 53.0%，而顺序式 3.3%、层级式 3.2%**；20.7% 的失败无即时失败信号（部分内容故障下达 76.2%）。这是目前对"层级≠鲁棒"最硬的数字。
- **间接层的 token 税**。SkillSeam：扁平化持久层 +60% 加载 token；含糊触发 +3.7×。相对地，结构化压缩有正收益：SkillZip 在 200→100K 技能规模下 3.46× 压缩、99.2% 依赖保持，并较最强基线最多 +12.2 分。
- **组合爆炸 vs 复用收益**。ReWeave 把 72 个专家单元归并为 44 个可复用组（0.34× 全拼接）；LIBRA 的契约生成为**对工具数线性**的 LLM 调用。
- **调试/trace 代价**：**未见直接的量化研究**。

## 抽象不足/过度的症状清单

**抽象不足（每次都重新推理）**
- 同一族任务的同一批控制决策在每个 context 里被重建；调用数与成本随任务线性增长。
- 小模型上成功率断崖：WebArena-Verified 4B 仅 6.7%。
- 分解质量成为瓶颈：步骤级类目召回 34.2%。

**抽象过度 / 粒度错配**
- **太通用**：black-hole skills 捕获路由（劫持率 22.4%）；含糊触发词使路由冲突 3/32→30/32。
- **太专用**：技能互相顶替——20,947 个仓库快照中近 **1/4 已安装技能存在同职技能共装**；相似技能在 **1/5 的运行**中取代原技能，丢掉 **超过 1/3 的独占核心功能**，而任务完成率不降（基准测不出），最终回复仅 **0.9%** 会说明实际用了哪个技能。SkillClash 进一步测到：单独加载时规则遵守率 93–99%，同职技能并存时降到 **61–62%**，且显式指定优先级**无效**。【博客侧核验 2026-12-05】这一条混了两篇：20,947 个仓库、五分之一、0.9% 出自 [One Skill Too Many (2610.11647)](https://arxiv.org/abs/2610.11647)；93–99%→61–62% 和"优先级无效"出自 [One Skill Takes Over (2610.25064)](https://arxiv.org/abs/2610.25064)。"SkillClash"未给链接。
- **层级过深**：扁平 53.0% vs 层级 3.2%（故障下）；粒度混搭 −12.5pp。
- **固化错对象**：演化增益 54% 来自过拟合；连续演化 94%→32%。

## 给委托人的建议

1. **三层分治，只有控制层可生长**。context 层走 progressive disclosure + JIT 检索；工具层守"最小无重叠"，用"人能否确定选哪个工具"作为剪枝判据；控制层才允许"长成代码"。不要把三者塞进同一个可演化对象——Harness-Delta 的 54% 过拟合正是整体演化造成的。
2. **技能粒度锚在"单一可验证后置条件"，合并判据用执行而非相似度**。LIBRA 的反事实测试（有该依赖则成功、替换为字面量则失败才保留边）是目前最可操作的合并/去重准则。把库规模当**成本**而非资产：路由准确率随规模对数衰减。
3. **给固化设准入门槛与退出门**。四条件合取；并保留**降级到原语**的路径与 success-first 回滚。凡是"验证成本 > 复用收益"的先别固化。
4. **先测再分层，且用归因而非分数验收**。任何新增间接层都要报告"增益中有多少是过拟合与 test-time scaling"。当前最缺的量化曲线是**分解深度 vs 重规划成本**——若委托人有真实任务流，这是最容易产出的原创测量。

## 引用

- [Voyager (2305.16291)](https://arxiv.org/abs/2305.16291) ｜ [CRAFT (2309.17428)](https://arxiv.org/abs/2309.17428) ｜ [LIBRA (2611.05445)](https://arxiv.org/abs/2611.05445) ｜ [ToolMaker (2502.11705)](https://arxiv.org/abs/2502.11705)
- [Odyssey (2407.15325)](https://arxiv.org/abs/2407.15325)
- [Grow the Harness, Not the Context (2609.26760)](https://arxiv.org/abs/2609.26760)
- [AutoHarness (2603.03329)](https://arxiv.org/abs/2603.03329) ｜ [Meta-Harness (2603.28052)](https://arxiv.org/abs/2603.28052) ｜ [HarnessFlow (2611.06254)](https://arxiv.org/abs/2611.06254)
- [Harness-Delta Attribution (2610.22466)](https://arxiv.org/abs/2610.22466) ｜ [The RSI Tax (2611.13524)](https://arxiv.org/abs/2611.13524) ｜ [Continual Evolution (2611.03219)](https://arxiv.org/abs/2611.03219)
- [HTN-Orchestrate (2610.22195)](https://arxiv.org/abs/2610.22195) ｜ [HTN for MCP Orchestration (2609.33731)](https://arxiv.org/abs/2609.33731) ｜ [HTN with LLM Heuristics (2605.07707)](https://arxiv.org/abs/2605.07707)
- [Procedural Knowledge Improves Agentic LLM Workflows (2511.07568)](https://arxiv.org/abs/2511.07568)
- [Adaptive Skill Granularity (2610.31461)](https://arxiv.org/abs/2610.31461) ｜ [Up and Down the Abstraction Ladder (2609.31076)](https://arxiv.org/abs/2609.31076)
- [The Scaling Laws of Skills (2605.16508)](https://arxiv.org/abs/2605.16508) ｜ [SkillSeam (2609.13321)](https://arxiv.org/abs/2609.13321)
- [Compositional Skill Routing (2606.18051)](https://arxiv.org/abs/2606.18051) ｜ [SkillZip (2608.05604)](https://arxiv.org/abs/2608.05604) ｜ [SkillLens (2605.08386)](https://arxiv.org/abs/2605.08386)
- [One Skill Too Many (2610.11647)](https://arxiv.org/abs/2610.11647) ｜ [One Skill Takes Over (2610.25064)](https://arxiv.org/abs/2610.25064)
- [Communication Faults in Multi-Agent Systems (2610.15459)](https://arxiv.org/abs/2610.15459)
- [ReWeave (2611.31053)](https://arxiv.org/abs/2611.31053) ｜ [EmoHarness (2611.11994)](https://arxiv.org/abs/2611.11994)
- [Anthropic — Effective context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) ｜ [Agent Skills](https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills) ｜ [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents)

**核查说明**：2609.26760 的正式标题是 *"Grow the Harness, Not the Context: From Strategy-Free Scaffolds to Reusable Specialist Agents"*，请勿按"Growing Harness"作正式题名引用。CRAFT 指 2309.17428（ICLR 2024），与 2026 年多篇同名 CRAFT 无关。§4 末尾的四条合取判据是归纳，非任何单篇原文立场；"分解粒度 vs 重规划成本"与"trace 膨胀的量化代价"两处确属**未见量化证据**。
