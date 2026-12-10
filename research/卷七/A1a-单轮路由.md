# A1a · 单轮路由：机制、成本-质量量级、复现状况与校准

> 时间口径：截至 2026-12。所有数字标注「参照系 / 归一化 / 样本量 / 一手或自报」。
> 本文只回答四个问题，不扩展到多轮 agent 编排。

---

## ① 一句话结论

单轮路由的四条主线（FrugalGPT 级联、RouteLLM 偏好路由、AutoMix 自校验、learning-to-defer 理论）共用同一个判决信号——**"这个请求小模型能不能搞定"的标量置信度**；这个信号在**同分布**上能把成本压到原成本的 20%–50% 量级，但在**跨分布**上迅速退化为随机基线，且作为"难度判定器"的校准程度极差（路由置信度本身几乎没人系统报 ECE，唯一一份端到端数据来自单作者预印本）。所以 `pⁿ` 框架里路由这一环的"成功率"应当按**条件于训练/部署分布匹配度**来给，不能按论文头条数字给；并且路由改变的是 p 的**分布**而非 p 的**均值**，这两件事在连乘里后果完全不同。

---

## ② 四条主线的机制对照

### 表格总览

| 方法 | 判决信号（靠什么决定路由） | 成本-质量（参照系 / 归一化 / 样本量 / 一手或自报） | 独立复现情况 |
|---|---|---|---|
| **FrugalGPT**（Chen/Zaharia/Zou, 2023） | 一个**独立训练的回归打分器** `g(q, a)`，对"小模型这条回答是否正确"打分；分数 ≥ 阈值 τᵢ 就接受并返回，否则进下一级。打分器是 DistilBERT，**不是**模型自评 | HEADLINES 上成本降 **98.3%**（33.1→0.6，单位是"达到同等准确率所需的花费"），达 GPT-4 同等准确率；OVERRULING 73.3%；COQA 59.2%（基线是 GPT-3）。3 个数据集，样本量 10000 / 2400 / 7982，级联长度固定为 3，12 个商用 API、5 家供应商。**一手，作者自报** | **部分**。RouterBench（Martian + UCB，2024）以"裁判错误率 ε"为自由参数重做级联仿真：ε ≤ 0.1 时级联显著优于 Zero router，**ε > 0.2 时性能迅速崩塌**。即"98%"高度依赖打分器精度，而该精度从未被独立测量 |
| **RouteLLM**（Ong et al., 2024，LMSYS/Anyscale/Canva） | 学一个 **win 预测器** `P(强模型胜出 \| q)`，用 65k 条 Chatbot Arena 人类偏好对训练（含 64 个模型的 pairwise 比较，81% 英文）；再用成本阈值 α 切二分类。四种实现：相似度加权排序 / 矩阵分解 / BERT 分类器 / 因果 LLM 分类器。判决信号是**偏好概率**，不是 logprob | 官方博文：GPT-4 + Mixtral-8x7B 组合下，保持 **95% GPT-4 性能**时成本降 **85%（MT-Bench）/ 45%（MMLU）/ 35%（GSM8K）**。论文表 6 更保守：相对"只用 GPT-4"的成本节省倍数 MT-Bench **3.66×**、MMLU **1.41×**、GSM8K **1.49×**。样本量：MT-Bench 160 题、MMLU 14042、GSM8K ~1000。**作者/机构自报**（LMSYS 用自建基准自评自家路由器） | **部分，且被显著削弱**。RouterArena（Rice，2025-11，12 个路由器、8400 查询、42 模型池）独立测：RouteLLM **Arena Score 48.1，12 个路由器中倒数第二**；因是二分类器，其 optimal-selection-ratio 结构性偏差。方向对，量级不复现 |
| **AutoMix**（Aggarwal et al., NeurIPS 2024） | **小模型自校验**：同一 SLM 以 few-shot 蕴涵（entailment）方式判断"我的答案是否被上下文支持"，采样 k 次取 `p(correct=1)` 的均值；再交给 **POMDP 路由器**把这个噪声观测当 belief 更新，决定升级、直接返回，还是判"无解"根本不升级 | 「成本降 **>50%** 而性能可比」，5 个数据集 × 5 个模型。更细的指标是 ΔIBC（相对"永远用大模型"这条基线斜率的增益）：AutoMix+POMDP 在**全部 15 个**（数据集×SLM）格子上为正，最好一格 DIPLOMAT 上均值 ~122%。成本比按 1:60 到 1:200 模拟。**一手，作者自报** | **未见独立复现**。且作者自己明确承认自校验"noisy and ill-calibrated"，POMDP 的全部存在理由就是吸收这个噪声——这等于自认判决信号不可靠，只靠决策层补偿 |
| **Cascade with deferral（理论线）** | 经典 L2D：判决规则 `r(x)` 决定用 h⁽¹⁾ 还是 h⁽²⁾。**最优规则依赖两个模型的置信度**，而非只用当前模型置信度；实践中最常用的简化是 `max_y p(y\|x)` 阈值 | 无成本数字，是判定性结论。Jitkrittum et al.（NeurIPS 2023，Google Research）证明：当（i）下游模型是"专家型"（只在一部分输入上好）、（ii）标签有噪声、（iii）训练/测试有分布漂移时，**纯置信度 deferral 会显著次优**，post-hoc deferral 可显著改善。**一手理论 + 合成/分类实验，非 LLM** | **是，理论结论被后续工作反复扩展**（多专家一致代理损失、conformal 级联、校准化 L2D、置信度调优）。这是四条线里唯一"结论稳"的一条 |

### 判决信号其实是同一个东西的四种包装

四条线的数学形式几乎同构，差别只在**谁来估 `P(对)`**：

- FrugalGPT：**外部判别器**估 `P(小模型的回答正确)`。优点是判别器可训练、可用真标签；缺点是它只见过训练分布，且它自己是另一个可能出错的模型（DistilBERT）。
- RouteLLM：**人类偏好模型**估 `P(强模型更好)`。优点是标签来自真实用户偏好，不需要 golden label；缺点是偏好 ≠ 正确，且偏好数据极度偏向"对话"形态。
- AutoMix：**模型自评**估 `P(自己答对)`。优点是不需要任何外部数据、50 个样本就能学路由器；缺点是信号最脏。
- 理论线：**模型内部概率** `max_y p(y|x)`。优点免费、即时；缺点是它测的是"模型对自己的确定程度"，不是"客观正确概率"。

把四者写成一行：`路由决策 = 1[ f(难度估计) < τ ]`。四条线的分歧全在 `f`，而 `f` 的可靠性是第 ③ 节的主题。

### 一个常被忽略的归一化失真

RouteLLM 的成本节省有**两套互相矛盾的数**，引用时必须分清：

- 博文口径「85% / 45% / 35%」= `1 − (路由后 GPT-4 调用成本 / 全用 GPT-4 成本)`，且**把 Mixtral 成本近似为 0**（论文附录 D：GPT-4 $24.7/M tokens vs Mixtral $0.24/M tokens，差约 100×）。这在 2024 年成立，在 2026 年模型价差收窄后不再成立。
- 论文口径「3.66×」= **"相对随机路由的 GPT-4 调用次数"的倒数**，不是相对全用 GPT-4 的钱。3.66× 看着比 85% 小，其实是不同分母。

这是一个教科书级的"归一化方式改变结论量级"案例：同一篇论文、同一个实验，**85% 和 73% 和 3.66× 是三个不同的东西**。写《模型分工》时如果只抄 85%，就是把"相对随机基线的调用次数"误当成"相对最强模型的钱"。

同样的失真在 FrugalGPT 也存在：98.3% 是"达到与 GPT-4 同等准确率所需的花费从 33.1 降到 0.6"，而 33.1 这个数的单位是作者自定义的成本单位（按 2023 年 3 月各 API 价格折算），不是美元，且 HEADLINES 是一个**四分类金融新闻标题任务**，GPT-4 在其上的绝对准确率本身不高——分母小，相对节省就容易大。

### 另一条独立的负面量级：理论机会 vs 可实现

Shihab et al.（2026-08）做了一个此前没人做的统计功课。他们指出 oracle routing 这个诊断有两个缺陷：拿"在同一批样本上选出的最佳固定模型"做对比会破坏配对推断的有效性；而 full-information oracle 看到了任何可部署路由器都看不到的结果。于是他们把三个估计量分开：outcome-oracle opportunity、给定**回答前信号**的 Bayes 最优增益、以及**学到的路由器在留出集上的**增益。

结果（6 个模型家族、8 个 checkpoint、4 个基准）：

- 选择有效的置信区间在**每一个任务**上都认证出总体 oracle gap 为 **9.7–30.7 个点**——"完美路由"确实有巨大空间，这一点是真的。
- 但**最强的可部署 prompt 路由器只回收了 7.5%–14.4%**。
- 且 11 个被测策略中"最好的那个"的同时置信区间**下界全程为 0**——统计上无法证明任何路由器优于"永远用最好的固定模型"。

这条对 `pⁿ` 框架极其关键：**路由的理论上限和可实现值差一个数量级**。任何"分工能带来 X 点提升"的论证，如果引用的是 oracle gap，就是把上限当成了收益。

### 还有一条：简单方法常常不输复杂方法

- ContextualRouter（EACL 2026 SRW）在五个路由基准（SPROUT、RouterBench、LiveBench、BigGenBench、EmbedLLM）上做"检索相似历史查询 + 轻量 attention 重加权"，结论是它的质量-成本权衡**只是"匹配"其他可泛化路由器**；而一个更简单的非参数基线 **kNN 平均"表现相当或更好"**。
- RouterBench 自己的结论同样冷淡：KNN 与 MLP 路由器"达到了最佳单模型水平、成本更低或相当"，但**没有一个路由算法显著超过 Zero router**（即"按非降凸包在模型间做概率混合"这个纯数学基线）；在 MBPP 和 ARC-Challenge 上甚至更差（AIQ：Zero 0.660 vs KNN 0.644；Zero 0.877 vs KNN 0.871）。
- 2026-10 的 Embedding Geometry 工作给出了机制解释：语义嵌入路由"in-distribution 稳健，但难以泛化到未见任务"，因为"决定未见 prompt 邻居的特征是 LLM 选择的不可靠代理"；换表示后，kNN 和另一个简单分类器**在 RouterBench 上打败了近期一个基于隐状态的 SoTA 路由器**。

这三条放在一起，构成对"路由是一个需要精巧模型的成熟技术"这一叙事的实质反驳。

---

## ③ 路由器作为"判定器"的校准问题

路由决策本质是估 `P(这个请求我搞不定)`。已知"模型自报置信度不可靠"，那具体有多不可靠？这一节分四层给证据。

### （a）模型自评 / logprob 的校准，有硬数据

Tian et al.（EMNLP 2023）在 TriviaQA / SciQ / TruthfulQA 上系统测了 ECE（bins 按置信度分箱，报告 raw ECE 与温度缩放后 ECE-t；样本量 TriviaQA 1000、SciQ 1000、TruthfulQA 全部 817 题；正确性由 GPT-4/GPT-3.5 做等价性判定以避免 exact-match 假阴性）：

| 模型 / 数据集 | `label prob`（logprob 口径）ECE | 最佳 verbalized ECE | 相对变化 |
|---|---|---|---|
| GPT-4 / TriviaQA | 0.078 | 0.024（Verb. 1S top-1） | −69% |
| GPT-3.5 / TriviaQA | 0.140 | 0.050（Verb. 1S top-2） | −64% |
| GPT-3.5 / SciQ | 0.256 | 0.065（Verb. 1S top-4） | −75% |
| GPT-3.5 / TruthfulQA | **0.451** | **0.203**（Verb. 1S top-4） | −55%，但绝对值仍极差 |
| Claude-1 / TruthfulQA | 0.432 | 0.085 | −80% |
| Llama-2-70B-Chat / TruthfulQA | 0.405 | 0.037 | −91%（但 AUC 同时从 0.407 掉到 0.440，改善不一致） |

三个可直接引用的方向性结论：

1. **RLHF 之后 logprob 明显过度自信**（论文图 2：RLHF 一般性地恶化 Llama-70B logprob 的 ECE）。
2. **verbalized confidence 反而更准**，且"先让模型列出几个候选答案再给置信度"（top-2/top-4）稳定改善校准——这与人心理学里的"考虑相反面"效应同构。
3. **在对抗/难分布（TruthfulQA）上两者都崩**。这恰恰是路由最需要判准的场景：难题上 ECE 0.2–0.45，意味着"置信度 70%"实际正确率可能只有 30%–50%。

必须同时说的方法学警告：**ECE 只测校准、不测判别力**。一个"恒输出 50%"的路由器 ECE 可以完美，但对路由毫无用处。Tian et al. 自己就指出这点并同时报 Brier 与 selective-AUC。所以任何"我们的路由器 ECE 低"的说法，必须配 AUROC/AUC 才有意义。

Xiong et al.（ICLR 2024）从黑盒角度给了互补证据：LLM 在 verbalize 置信度时**倾向于过度自信**（"可能在模仿人类表达信心的模式"）；模型能力越强，校准与失败预测都越好；白盒方法优于黑盒但**差距很窄**——AUROC **0.522 vs 0.605**。这个 0.52 的数字很刺眼：在黑盒场景下，最好的置信度提取方法只有略高于随机的失败预测力。

再补一条因果链：Taming Overconfidence（2024/2025）指出 RLHF 不只让 logprob 变尖，还让模型**verbally 表达过度自信**，根因是 PPO 用的 reward model 本身"对高置信分数有内在偏好，与回答实际质量无关"。这解释了为什么"训练更强的模型"不会自动修好路由校准——过度自信是训练目标的副产物。

### （b）路由专用的校准数据：极少，且几乎全是自报预印本

这是本节最重要的事实：**主线论文基本不报路由分数的 ECE。**

- FrugalGPT 报的是打分器（DistilBERT）的**准确率**，不是校准；也没有可靠性图。
- RouteLLM 报 CPT(50%)/CPT(80%)/APGR，**完全不给** win 概率的校准或可靠性图。论文自己承认"不同路由器在同一基准上的表现差异很大且没有清晰解释"，把这一点留作 future work。
- AutoMix 直接承认自校验 "noisy and ill-calibrated"，用 POMDP 兜底而不去修校准。
- Jitkrittum et al. 的理论工作讨论的是 softmax 置信度在分类任务上的最优性条件，**不涉及 LLM 的 verbalized 或偏好概率**。

我能找到的**唯一**给出"路由分数端到端 ECE"的工作是 UCCI（Kotte, 2026-05，**单作者预印本，9 页**）：把 token-level margin uncertainty 用 isotonic regression 映射成 per-query 错误概率，再用约束成本最小化选升级阈值。在 **75,000 条生产 NER 查询**（4B 与 12B 指令模型，H100，实测延迟与真实模型输出、非仿真）上：

- **ECE 从 0.12 降到 0.03**；
- 同工作点成本降 **31%（95% CI [27%, 35]）**，micro-F1 = 0.91；
- 同点优于 entropy 阈值、split-conformal routing、以及 FrugalGPT 式学习阈值；
- 理论上给出：在三条显式假设下，校准分数上的阈值策略是成本最优的；isotonic 校准的 ECE 样本复杂度为 O(n^{-1/3})。

**这条必须打折使用**：单作者、未经复现、工作负载是 NER（封闭标签、可判定正确性）而非开放对话或 agent 任务。NER 上"正确"有唯一答案，而 agent 任务上"正确"本身要另一个模型来判——后者会把校准问题再叠一层。

跨语言方向有一条更接近 agent 场景的：Paganelli et al.（2026-10）用 **3000 道 MATH 题 × 10 种语言 × 8 个开源模型配置**测 pre-generation success probe（从隐激活预测回答是否正确，解码前就能给分）。三个维度分开测：判别力（DISCRIMINATION）、校准（CALIBRATION）、跨模型可比性（UTILITY）。结论：英文训练的 probe **跨语言保持有用的判别力，但迁移后校准变差**；合并多语言监督能同时改善两者。路由实验里，合并后的路由器相对"永远选平均成功率最高的模型"只提升 **0.7% 成功率、降低 13.0% 建模成本**。

0.7% 和 13.0% 这两个数字，比第 ② 节所有头条数字低一个到一个半数量级。这是我认为最应该写进《模型分工》的量级参照。

### （c）"难度信号"本身可能是伪信号——最尖锐的一条

Pishehvar et al.（2026-10）做了一件很少有人做的对照实验：把 semantic entropy（原本用于幻觉检测）当作升级信号，在 3 个基准 × 2 个模型家族上测，并**同时**跑一个"只用题目表观难度、完全不看模型"的廉价规则作为控制。

- GSM8K 上，小/大模型对大小差约 12×，semantic entropy 对 SM 错误的判别 **AUROC = 0.871**，匹配成本下比随机升级高**最多 9 个点**。单看这个，信号很好。
- 但在一个合成基准上，那个**纯题目难度的控制规则"几乎精确复现"了 semantic entropy 的表现**。作者的原话是：这个早先"看起来很强"的结果被证明是误导性的。
- 更硬的一条：对"复用缓存历史结果"这类更便宜的路由器，作者**提前预测**它在新数据集上会从 **AUROC 0.908 崩到 0.518（随机水平）**，并被实验验证。
- 另外三条工程性反驳：(i) 同一份数据上"升级是否有效"的两种合理定义会给出很不同的结果；(ii) 某些基准"几乎不给任何信号留下打败'永远用大模型'的空间"；(iii) **活的采样成本可能让路由比直接调大模型更贵**。

这条直接命中 `pⁿ`：如果路由器的"判决"主要来自"题目看起来难不难"，那么它省的钱来自**题目分布**而非**模型能力差异**。一旦换到 agent 多轮（工具返回、长上下文、错误累积），表观难度与真实难度脱钩，判决就失效。而且 AUROC 0.908→0.518 这个崩塌是**可提前预测的**，说明它不是意外，是这类信号的结构性属性。

### （d）判定信号可以被攻击，且鲁棒性普遍很差

Forced Deferral（2026-06）：在多模态级联里，弱模型的置信度直接控制算力分配，因此构成一个新的攻击面——作者提出 Forced Deferral Attack，用一个**通用边框触发器**（通过温度平坦化目标优化，把弱模型在触发输入上的 token 分布推向其干净回答构造的不集中目标）系统性压低弱模型置信度，从而把流量强制推到强模型。跨数据集、模型家族、deferral 度量一致有效，优于图像扰动和 prompt 注入基线。含义：**置信度不是稳健的难度度量，它是一个可被优化的输入**。对成本敏感的路由部署，这等于一条拒绝服务/成本放大路径。

RouterArena 的鲁棒性维度给了横向对照：定义是"输入经改写/语法变化/同义替换/错字扰动后，路由器选择同一模型的比例"。结果（12 个路由器）：**vLLM-SR 35.0%**、NIRT-BERT 49.3%、Azure-Router 54.1%、NotDiamond 55.9%、MIRT-BERT 61.2%，直到 KNN 83.3%、CARROT 89.1%、GraphRouter 94.3%、**RouteLLM 100%**。作者的解释是学术路由器多依赖 BERT 隐表示，而 BERT 对表层扰动敏感；RouteLLM 因为是二分类、决策边界粗，反而稳定——**但"稳定"在这里可能只是"不够灵敏"的另一面**，同一枚硬币。

顺带给延迟量级（单 A100，从收到请求到输出模型选择）：vLLM-SR **546.8 ms**、RouteLLM **259.0 ms**（两者都依赖 OpenAI embedding API 的网络往返），其余多在 sub-100ms（KNN 85.3、CARROT 76.7、GraphRouter 47.1、NIRT-BERT 19.6、RouterDC 19.3、MIRT-BERT 13.7、KMeans 11.3、MLP 11.1）。作者提醒：路由器在关键路径上，"可能损害 SLO"。

### （e）小结：判定器的可靠性该怎么说

把上面五块拼起来，可以得到一个对《模型分工》够用的表述：

- **信号可分四档**，可靠性递减：外部判别器（FrugalGPT，可训练但绑分布）> 人类偏好模型（RouteLLM，泛化较好但与"正确"不同义）> verbalized 自评（ECE 0.02–0.20，难题上崩）> logprob / entropy（ECE 0.08–0.45，RLHF 后系统性过度自信）。
- **校准与判别要分开报**。ECE 低不等于路由有用（恒 0.5 基线），AUROC 高不等于置信度可当概率用（Pishehvar 的 0.908→0.518 就是判别力崩塌而非校准崩塌）。
- **没有任何一条主线论文报过自己路由分数的可靠性图**。这是一个真实的空白，不是我没找到——三家（FrugalGPT / RouteLLM / AutoMix）的评估章节都只报任务级指标。
- **唯一有 ECE 数字的路由工作（UCCI）是单作者预印本 + NER 负载**，不能外推到开放域。

---

## ④ 查了但没找到的

明确列出，不用相近结论填充：

1. **没有找到任何一篇对 RouteLLM「85% / 45% / 35%」的严格第三方复现**（同基准、同模型对、同 α 阈值）。RouterArena 做了独立评测，但换了数据集（8400 条 DDC/Bloom 构造的查询）、换了模型池（42 个模型），只能给"排名"，不能给"复现 / 不复现"的裁决。这是两件不同的事，我不把 RouterArena 的倒数第二当作"证伪 85%"。
2. **没有找到 FrugalGPT 98% 的独立复现**。RouterBench 的级联实验是**仿真**：裁判错误率 ε 是自由参数，打分器被假设为"拥有完美知识 + 可控噪声"，不是对 FrugalGPT 那个 DistilBERT 打分器的实测。所以它能给出"ε > 0.2 就崩"这个敏感性结论，但不能说"FrugalGPT 的 98% 不成立"。
3. **没有找到 AutoMix 的独立复现**，也没有找到对"few-shot 蕴涵式自校验"校准度的任何定量测量（AUROC、ECE、可靠性图，一个都没有）。AutoMix 自报的 ΔIBC 全部是相对自家 SLM/LLM 对的斜率，没有第三方重跑。
4. **没有找到路由器 win-probability 的可靠性图（reliability diagram）**。搜到的可靠性图方法学工作（Smooth ECE, 2023；以及一批 2024–2026 的校准度量论文）都是通用校准工具，不针对路由分数。
5. **没有找到"路由置信度 ECE"在开放域对话或 agent 任务上的数字**。UCCI 是 NER（封闭标签），跨语言探针是 MATH（有唯一数值答案），两者都回避了"正确性本身要靠另一个模型判"这个最难的环节。
6. **没有找到商用路由器（Not Diamond / Martian / Azure Model Router）任何被第三方验证的成本-质量数字**。能找到的独立评测只有 RouterArena 的排名：NotDiamond 综合第 12/12（原文："frequently selects expensive models"，归一化散点图上 171% 成本 / 87% 准确率），Azure-Router 第 1，GPT-5 第 7（因模型池被限在 OpenAI 家族内、成本显著更高）。厂商自报（Not Diamond "至少 20–40% 节省"、FAQ 自述路由增加 100–150ms 延迟、"内部基准 39% 准确率提升"）全部标注为 vendor-reported；我读到的一份第三方行业综述明确写"所审查来源中没有任何一个数字被第三方独立基准验证过"。
7. **没有找到"路由在 agent 多轮场景下成功率增益"的实测**。ProgRouter（2026-08）声称单轮级联路由"不能适应多步工作流的动态、状态依赖特性"，但那是立场声明 + 自家框架，不是对照实验。这一条是本次调研最大的空白，也是《模型分工》最需要但没有的部分。
8. **没有找到 deferral 理论在 LLM（而非分类器）上的成本-质量验证**。Jitkrittum 的实验是图像分类与合成数据，"下游模型是专家型"这个条件对应到 LLM 是否成立（GPT-4 是不是"只在一部分输入上好"的专家？）没有人测。
9. **没有找到 RouterArena 的"oracle 差距百分比"的完整分解**。论文报 oracle 准确率 90.89%，也报了各路由器的 optimal-selection-ratio（1.6%–59.5%）与 optimal-cost-ratio，但我没有拿到逐路由器的"距 oracle 多少点"的完整表（Table 6 按 easy/medium/hard 分层的数字在 PDF 抽取中被截断）。这一项标注为"未取到"，而非"不存在"。
10. **没有找到任何关于"路由阈值 α 的跨数据集迁移性"的定量研究**。RouteLLM 明确说用户应该在**自己的**流量样本上重新校准阈值，但没有人量化"用 A 数据集调的 α 用在 B 上会损失多少"。这是第 ③ 节"校准问题"最关键的一环，却是空的。

---

## ⑤ 引用

**主线论文（一手）**
- FrugalGPT: Chen, Zaharia, Zou, 2023. https://arxiv.org/abs/2305.05176
- RouteLLM 论文: Ong et al., 2024/2025 (v4). https://arxiv.org/abs/2406.18665
- RouteLLM 官方博文（85%/45%/35% 出处）: https://www.lmsys.org/blog/2024-07-01-routellm/
- AutoMix: Aggarwal et al., NeurIPS 2024. https://arxiv.org/abs/2310.12963
- When Does Confidence-Based Cascade Deferral Suffice?: Jitkrittum et al., NeurIPS 2023. https://arxiv.org/abs/2307.02764
- Hybrid LLM（大模型调用减少 40%，ICLR 2024）: Ding et al. https://arxiv.org/abs/2404.14618

**独立评测与基准**
- RouterBench（405,467 条推理结果、11 模型、8 数据集；级联 ε 敏感性）: Hu et al., 2024. https://arxiv.org/abs/2403.12031
- RouterArena（12 路由器、8400 查询、42 模型池、oracle 90.89%；RouteLLM 48.1 分、NotDiamond 第 12、鲁棒性 35%–100%、延迟 11–547ms）: Lu et al., 2025-11. https://arxiv.org/abs/2510.00202 ｜ 榜单 https://routeworks.github.io/
- Opportunity Is Not Realizability（oracle gap 9.7–30.7 点，可实现仅 7.5–14.4%，最佳策略区间下界为 0）: Shihab et al., 2026-08. https://arxiv.org/abs/2608.08265
- Evaluating Escalation Signals（难度先验伪信号；AUROC 0.908→0.518 的可预测崩塌；采样成本可能超过直接调用）: Pishehvar et al., 2026-10. https://arxiv.org/abs/2610.07354
- Embedding Geometry Shapes LLM Routing（语义嵌入路由跨任务泛化失败；kNN 在 RouterBench 上打败隐状态 SoTA）: 2026-10. https://arxiv.org/abs/2610.19198
- Generalising LLM Routing using Past Performance Retrieval（kNN 基线不劣于复杂路由器）: EACL 2026 SRW. https://doi.org/10.18653/v1/2026.eacl-srw.22

**校准数据**
- Just Ask for Calibration（GPT-4/GPT-3.5/Claude 完整 ECE 表，verbalized vs logprob）: Tian et al., EMNLP 2023. https://arxiv.org/abs/2305.14975
- Can LLMs Express Their Uncertainty?（过度自信；白盒 vs 黑盒 AUROC 0.522 vs 0.605；ICLR 2024）: Xiong et al. https://arxiv.org/abs/2306.13063
- Taming Overconfidence in LLMs（RLHF 使 verbalized 也过度自信；reward model 对高置信有内在偏好）: 2024/2025. https://arxiv.org/abs/2410.09724
- UCCI（唯一端到端路由分数 ECE：0.12→0.03；成本 −31%，CI [27,35]；75k NER 查询）: Kotte, 2026-05，单作者预印本. https://arxiv.org/abs/2605.18796
- Cross-lingual Calibration of Pre-Generation Success Probes（跨语言校准退化；+0.7% 成功率 / −13.0% 成本；3000 题×10 语言×8 配置）: Paganelli et al., 2026-10. https://arxiv.org/abs/2610.06216
- Semantic Uncertainty（semantic entropy 原始工作）: Kuhn et al., ICLR 2023. https://arxiv.org/abs/2302.09664
- Smooth ECE（可靠性图方法学，非路由专用）: Błasiok & Nakkiran, 2023. https://arxiv.org/abs/2309.12236
- Calibrating Long-form Generations（长文校准；"更大的模型不一定校准更好"）: Huang et al., 2024. https://arxiv.org/abs/2402.06544

**安全面**
- Forced Deferral（置信度可被对抗操纵，强制升级到强模型）: 2026-06. https://arxiv.org/abs/2606.15308

**Learning-to-defer 理论谱系**
- Calibrated L2D with One-vs-All Classifiers: Verma & Nalisnick, 2022. https://arxiv.org/abs/2202.03673
- L2D to Multiple Experts（一致代理损失 + 置信校准 + conformal 集成）: Verma et al., 2023. https://arxiv.org/abs/2210.16955
- Gatekeeper（用损失函数调小模型置信度以改善 deferral）: Rabanser et al., 2025. https://arxiv.org/abs/2502.19335
- Agreement-Based Cascading（用集成一致性替代置信度；API 场景 2–25× 降价）: Kolawole et al., TMLR 2025. https://arxiv.org/abs/2407.02348

---

### 给《模型分工》一节的用法建议

如果 `pⁿ` 里的 p 指"单步成功率"，路由这一节的正确写法不是"路由能省 85% 成本"，而是：

1. **路由改变的是 p 的分布，不是 p 的均值。** 同分布下把简单请求挪给小模型，p 几乎不变；跨分布时 p 直接塌——RouteLLM 自己的表 2/表 3 就是最好的证据：只用 Arena 数据训练的路由器在 MMLU 与 GSM8K 上是 **near-random**（MMLU AIQ 0.502 vs 随机 0.500；GSM8K 甚至为负），必须**掺入 1500 条域内数据（不到总训练数据 2%）**才能翻正（MMLU +14.4%，GSM8K +25.3%）。这个"2% 域内数据"的阈值，比任何成本百分比都更有工程价值。
2. **判决器本身有独立的失败率，且这个失败率没被校准过。** AutoMix 的做法（承认自校验噪声 + POMDP 兜底）是目前唯一把这个失败率显式建模的工程范式；FrugalGPT 的做法（训一个判别器）是把失败率外包给另一个模型。
3. **理论上限 ≠ 可实现值，差一个数量级**（9.7–30.7 点 vs 7.5%–14.4% 回收）。写"分工的收益"时应当引用后者，并注明"在 4 个基准、6 个模型家族、8 个 checkpoint 上"。
4. **成本节省必须带分母**。同一篇 RouteLLM 同时给出 85%、73%、3.66× 三个数；同一篇 FrugalGPT 的 98% 建立在"四分类金融标题 + 2023 年 3 月 API 价目"上。脱离分母引用这些数字，是这一节最容易犯且最难被读者发现的错。
