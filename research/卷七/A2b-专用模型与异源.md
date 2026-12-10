# A2b · 专用非生成式模型在 agent 管线里的位置，以及"异源判定"

> 时间口径：截至 2026-12。数字标注格式：【参照系 / 样本量 / 性质】。性质分三类：**第三方**（独立复现或对抗性评测）、**自报**（作者在自己的 benchmark 上）、**自报-单作者**（单人预印本、无同行评审）。已知素材（0.9B 解析模型 +4~10 分、0.2M 1D CNN 打平 LLM、reranker ≈17 点 MRR@3）不重复论证，仅作锚点。

---

## ① 一句话结论

专用模型在 agent 管线里的真实位置是**"高召回的第一层 + 可被下游否决的窄接口"**，不是"更准的裁判"：它在**同分布、短输入、静态对手**三个条件下能给出 20 倍量级的能力缺口填补（grounding 0.8% → 18.9%），但一旦对手自适应、分布漂移或输入变长，它的失效是**断崖式且与通用模型同向**的——所以"异源"只有在**错误相关性可测且被压低**时才是真异源，而现有证据表明压低相关性比换供应商难得多。

---

## ② 专用模型的增益

| 类型 | 增益（数字） | 条件 | 来源性质 |
|---|---|---|---|
| **Grounding（UI 坐标）** | GPT-4o **0.8%** → OS-Atlas-7B **18.9%**（23.6×）；UGround-7B 16.5% | ScreenSpot-Pro，1581 条指令 / 23 个专业软件 / 5 行业 / 3 系统；目标框平均仅占屏 **0.07%** 面积（ScreenSpot 为 2.01%） | 自报（基准作者同时是被测模型方之一，但为公开榜） |
| Grounding（跨基准） | UGround 较此前 SOTA **+20 绝对点** | 6 个基准（grounding + 离线 + 在线 agent），训练集 10M 元素 / 1.3M 截图 | 自报 |
| Grounding（高效档） | ZonUI-3B：ScreenSpot **84.9%**、ScreenSpot-v2 **86.4%** | 3B 参数，单张 4090 可训；24K 跨平台样本 | 自报 |
| Grounding（测试时扩展） | GTA1-7B 在 ScreenSpot-Pro **50.1%** vs UGround-72B **34.5%** | 7B 打败 72B，靠 click reward + 测试时搜索 | 自报 |
| Grounding（端到端 agent） | UI-TARS：OSWorld **24.6**（50 步）vs Claude **22.0**；AndroidWorld **46.6** vs GPT-4o **34.5** | 纯截图输入，无 accessibility tree | 自报 |
| **Reranker** | 在 ≥1 个 K 上提升 Recall@10 的实验占比 **85.0%**（学术）/ **88.9%**（企业） | 6 个 reranker × 8 数据集；60 学术 + 27 企业实验；query/doc 截断 512 token，负例池 ≤10,000 | 第三方（Databricks + UIUC，ReNeuIR@SIGIR 2025） |
| **Embedding（稠密检索）** | text-embedding-3-large 在企业数据上 Recall@10 ≈ **1.5×** BM25 | 同上 3 个企业数据集 | 第三方（同上） |
| Embedding（零样本） | E5 为**首个**不用标注数据即在 BEIR 上超过 BM25 的模型 | BEIR+MTEB 共 56 数据集 | 自报（微软） |
| **Guard / 安全分类器** | 184M DeBERTa 对 Llama-Guard-3-8B：22 个留出基准上 **11/18** 胜、**7/7** 提示注入全胜；参数少 **44×**；良性 agentic 提示 FPR **0.000**（n=208）vs **0.063** | 22 类头、76,204 行训练语料、21/22 基准零污染（max 0.22%） | 自报-单作者 |
| Guard（成本/误拒） | Constitutional Classifiers：生产流量拒答**绝对 +0.38%**，推理开销 **+23.7%** | 3,000+ 小时红队；无通用越狱 | 自报（Anthropic） |
| **OCR / 文档解析** | 0.9B 模型对前沿 API **+4~10 分**（委托方已知，不再展开） | omniDocBench 类页面级解析 | 自报 |

**读法**：增益最大的是 grounding（差一个数量级），因为它是**能力缺口**而非**精度差**；增益最"稳"的是 reranker 的小 K 区间（85%/88.9% 命中率）与 embedding（1.5×）；增益最"脆"的是 guard（见 ③）。

---

## ③ 专用模型的失效（重点）

### 3.1 Guard 分类器在自适应攻击下：几乎全灭

三组独立证据，方向一致：

- **12 个防御被绕过，多数 ASR > 90%**——而这些防御**原本自报接近零 ASR**。【12 个近期防御（梯度下降 / RL / 随机搜索 / 人工引导四种优化器）；ASR 为主要指标；第三方对抗性评测，Nasr et al. 2025，含 Carlini、Tramèr】
- **8 个 IPI 防御全部被绕过，ASR 稳定 > 50%**。【8 个防御 / agent 场景间接提示注入；第三方，NAACL 2025 Findings】
- **专用 LLM 内容分类器被"对抗微调"打穿到 99%+ 逃逸率，且能力损失 < 5%**（此前同类方法要付 >25% 能力退化，即所谓 jailbreak tax）。【≥14B 模型；作者自报但属攻击方视角，2026】

三个数字要放在一起读：Constitutional Classifiers 自报"3,000 小时红队无人找到通用越狱"，同一年就被"Attacker Moves Second"用自适应攻击把 12 个同类防御打到 >90% ASR（其中多数防御**原本自报接近零 ASR**）。**这不是"防御在变弱"，而是"评测口径决定结论"**——静态红队测的是攻击者的想象力，自适应评测测的是防御的数学下限。

需要标注一处口径差：第三条（99% 逃逸）的攻击面是**微调 API**，即攻击者拿到了权重更新权限，这与前两条的"纯推理期黑盒攻击"不是同一威胁模型。它证明的是"guard 在有微调权限的对手面前失效"，不能直接外推到纯 API 场景。

### 3.2 Guard 的另一半失效：过度防御（over-defense）

- 在 339 条**富集了触发词**的良性样本（NotInject）上，SOTA prompt guard 的准确率**掉到接近随机猜测的 60%**。【339 条良性 / 多个 guard 模型；自报但为公开数据集】
- 同一位作者提出的 InjecGuard 声称比前最佳高 **30.8%**——注意这是**在被自己构造的分布上**的增益，属典型自报。

也就是说 guard 的两端同时漏水：**攻击侧 ASR 可到 90%+，良性侧误拒可到 40%**。一个二分类器在这两端都不可靠时，它在管线里的正确位置就不是"门"，而是"日志"。

### 3.3 Grounding 在分布外：分辨率是第一杀手

ScreenSpot-Pro 的裁剪尺寸消融给出了最干净的数字【OS-Atlas-7B / UGround-7B，同一模型只改输入裁剪尺寸】：

| 裁剪尺寸 | 512² | 768² | 1024² | 1280² |
|---|---|---|---|---|
| OS-Atlas-7B | 25.1 | 34.2 | **40.2** | 40.1 |
| UGround-7B | 27.0 | **28.8** | 28.2 | 26.3 |

**同一模型、同一任务、只改输入尺度，性能摆动 15 个绝对点**（25.1 → 40.2）。这意味着 grounding 模型的"能力"有相当部分是**输入几何的因变量**，而非语义能力。两个模型的最优尺度还不同（1024 vs 768）——所以"换模型"和"换预处理"是同一个决策，不能分开调。

第二条失效：**图标类目标接近全崩**。OS-Atlas-7B 文本目标 28.1% / 图标 4.0%；UGround 25.0% / 2.8%；GPT-4o 1.3% / **0.0%**。【ScreenSpot-Pro 按 text/icon 拆分；1581 条】专业软件图标（Origin 工具栏、AutoCAD 面板）在 web 预训练数据里几乎不存在，专用模型并没有修好这一点，只是把文本侧修好了。

第三条：**专业软件内部差异极大**。同一 OS-Atlas-7B 在 Linux 桌面 20.0%、Word 44.0%，在 Illustrator 3.2%、SolidWorks 3.9%、Inventor 2.9%、Stata 0.0%。【同基准按 23 款软件拆分】"专用模型"在它没见过的软件族上并不比通用模型更安全。

### 3.4 Reranker 在长文档 / 大 K 上：会低于不用它

这是本卷最反直觉、也最可操作的一组数字（第三方，Databricks/UIUC）：

| 实验条件占比 | 学术（60 实验） | 企业（27 实验） |
|---|---|---|
| 至少一个 K 上有提升 | 85.0% | 88.9% |
| 提升且**从不伤害** | **23.3%** | **22.2%** |
| 提升但**被更多文档分心** | 60.0% | 66.7% |
| 提升且**K 越大越好** | **3.3%** | 14.8% |
| 提升但**大 K 时反而低于纯检索** | **53.3%** | **44.4%** |

**"reranker 有效"只在 K 小的时候成立；K 一大，一半以上的实验会跌破纯检索基线。** 原因是"幻影命中"（phantom hit）：reranker 给与 query 无词汇/无语义关联的文档打高分，而这些文档被 embedding 打了低分。

长文档方向的独立证据（第三方，IJCNLP-AACL 2025）：20+ 个 Transformer 长文档排序模型对上"截断到 512 token"的 FirstP 基线，在 MS MARCO / TREC DL / Robust04 上**没有一个超过 5%（平均）**；在专门构造的 MS MARCO FarRelevant（相关段落被故意放到 512 token 之后）上，**包括 RankGPT 在内的多个长上下文模型掉到随机基线水平**。

所以"reranker 值 17 点 MRR@3"这个数字必须绑定 K 才有意义。它大概率是在 K ≤ 100 的常规设置下测的。**K 一旦上千，这 17 点会被 3.4 表的 53.3% 吃掉。**

### 3.5 失效模式的统一形状

把 3.1–3.4 抽象一下，专用模型的失效不是"精度缓慢下降"，而是**在某个阈值上阶跃**：

- guard：攻击者开始优化 → ASR 从 ~0% 阶跃到 >90%
- grounding：输入尺度偏离最优 → 阶跃 ~15 点；目标是图标 → 阶跃到 ~0%
- reranker：K 超过训练时的负例分布 → 阶跃到低于基线

**共同机制是"专用模型把训练分布的边界当成了世界的边界"。** 这解释了为什么它在 benchmark 上强、在生产上脆：benchmark 的分布恰好是它训练分布的内点。

---

## ④ 异源判定：有证据与否证

### 4.1 自我偏好：有因果证据，但幅度被高估

**支持因果的一侧**（Panickssery / Bowman / Feng 2024）：

- 出厂状态即有自我识别能力：GPT-4 区分自己 vs 另外两个 LLM + 人类的准确率 **73.5%**；三个被测模型均 >50%。
- 500 条样本微调后自我识别 **>90%**。
- **因果链条**：微调**只**改自我识别能力，自我偏好随之线性变化；且在**控制任务**（预测长度、元音数、Flesch-Kincaid 可读性）上做同样的微调，也被放在同一条线性趋势上。
- **排除反向因果**：若"偏好自己"是因为自己写得更好，则微调后的模型应被偏爱；实测对微调后生成的平均偏好为 **0.46**（即略微**不**偏爱），仅 22% 的 evaluator-domain 对 >0.51。
- **标签互换实验**（纯 prompting，最接近因果干预）：把来源标签对调后，GPT-4 与 GPT-3.5 在 XSUM 上**偏好随之反转**——偏好的是"被标为自己"的那份，不是文本本身。
- 逐例相关：GPT-3.5 在 XSUM 上未微调时 Kendall τ = **0.41**，微调后升到 **0.66–0.74**（对应 CNN 上 0.82）。

作者自己写得很克制："我们的实验只能**提供**因果假设的证据，不能完全验证它"。这个措辞应当保留。

**否证 / 幅度修正的一侧**（两条，都可查）：

- ICML 2026 的 sanity check：把 judge 在"评自己"与"评别人"两种情形下的投票分布直接对比（即控制 evaluator 质量这个混淆），**此前结论中只有 51% 的样本仍具统计显著性**，而这些样本覆盖了 **89.6%** 的自我偏好概率质量。也就是说：方向还在，但相当一部分"自我偏好"其实是"评委在它自己也不会的题上给出的低质量判定"。【ICML 2026 Main】
- 2026 年的四模型 IFEval 复现：在"正确性由确定性 checker 判定"的设定下（作者身份真实、修正有效），作者拒绝自己草稿的**有效修正**的比例与旁观模型无差异：**gap −5.1pp，95% CI [−12.9, +2.7]**，85 组 author-vs-fresh 对比。【4 个中档模型族；单篇，7 页】作者明确说样本量排不掉 <13pp 的效应。

**合起来的判断**：自我偏好**是真实因果效应**（标签互换 + 控制任务微调这两条证据很难用混淆解释），但**不是"换一家模型就能解决"的那个量级**——它更像 3–5pp 的系统性倾斜，而不是 20pp。任何"用 B 模型评 A 模型就干净了"的方案，其收益上限大约就是这个量级。

### 4.2 同源共模失效：三个独立数字，结论一致且更狠

这是本节最重要的部分，因为它直接否证"多找几个模型投票"的直觉。

- 【博客侧核验 2026-12-04】0.21 的出处按推断指向 Hossain arXiv 2609.22512（2026-09），未确认；reranker"17 点 MRR"无来源，不引。**10 个 judge 的平均成对错误相关 0.21 → 10 个只等于约 3.5 个独立 judge**；且在**高准确率的前沿 judge 之间相关性更强，包括跨供应商的 judge**。后果：**高达 28% 的比较**在忽略共享错误时判"显著更好"，纳入后不显著。【主实验 10 judge bank；第三方，2026-09】
- **15 个开源模型（1.7B–405B）× 5 数据集**：在匹配正例率下，**最多 37% 的"双方都同意"的claim是假的**；用互补命题对（"x>y" vs "x<y"）可在无标签下认证至少 **11%**。**跨家族配对把错误相关从 0.36 降到 0.26，但对假一致的改善可忽略且不一致（9.8% vs 8.9%；8.4% vs 8.9%）**。检测器 in-domain AUROC 0.82 → **OOD 掉到 0.64–0.66**。【第三方，2026-11】
- **39 个模型 / 13 家供应商 / 5,288 道经 MMLU-Redux 确认的题**：一个 reviewer 认可另一个模型的**错误**答案的概率为 **40.1%**，是"错误均匀分布"假设下期望值 5.8% 的 **7 倍**。后果：多数投票把"被接受项中的假项比例"从 1 reviewer 的 **8.05%** 只降到 25 reviewer 的 **6.63%**，而独立假设预测应降到 **3.16%**。地板由"池子里多数模型都答错"的题决定：这类题占 **18.9%**，却贡献了 5-reviewer 多数票接受的假项的 **94.1%**。全体一致的代价：25 reviewer 时污染降到 **0.88%**，但只接受 **58.9%** 的真项。**跨供应商几乎没有帮助：2.36% vs 随机 5-reviewer 全体一致的 2.45%**。【单作者预印本，未同行评审，但数据与代码全公开、每个数字可复算】

第三篇是单作者预印本，权重应打折；但它与第二篇（跨家族 0.36→0.26、假一致无改善）在**同一个结论上独立收敛**，这个交叉验证本身提升了可信度。

**结论**：同源共模失效不是"同一家的两个模型会一起错"这么弱的主张，而是——**即使跨供应商，错误的联合分布也远不是独立的**。有效独立模型数大约是真名数的 **1/3**（10 → 3.5）。这直接改写了"多模型投票"的成本收益：你要 3.5 个独立 judge，按 1/3 折算就得摆 ~10 个模型，而边际收益在第 3 个之后已经很小。

### 4.3 多模型投票 / debate / 交叉验证：证据分裂，且否证更硬

**正面证据**：

- Debate（Khan et al. 2024）：非专家模型判对率 **76%**、人类 **88%**，对应朴素基线 **48%** / **60%**。这是本领域最常被引用的正面数字，条件是**两方专家辩论 + 一个非专家裁决**。
- ReConcile（ACL 2024）：**置信度加权投票**的多模型圆桌，优于等权投票。

**否证证据（更硬，因为直接对比了同等算力的基线）**：

- **5 种 MAD 方法 × 9 个基准 × 4 个基座模型**：MAD **经常打不过** Chain-of-Thought 与 Self-Consistency 这些单 agent 基线，**而且是在消耗显著更多推理算力的前提下**。同文唯一的正面发现是"**模型异质性**是普遍解药"。【第三方，2025】
- 更早的 MAD 系统评测（Smit et al.）：MAD"当前形态下不能可靠地超过 self-consistency 与多路径 ensemble"，且**对超参极度敏感**——调参后部分 MAD 变好，说明它的问题不是"无效"而是"不可优化"。
- **机制层的否证**（Qian 2026，50 道 GlobalOpinionQA、2–3 人委员会、同模型/同家族/跨家族 × 友好/中立/敌对指令）：**在每一种配置下，最终选项与初始选项不变的比例都 >90%**。同时"表达的同意"被语气强烈驱动：友好指令下报告"强烈同意"的回复占 **70.7–96.3%**，敌对指令下只有 **9.5–19.3%**。**即：辩论改变的是措辞，不是立场。**

把 4.2 和 4.3 合起来，有一个很干净的推论：

> **投票的前提是错误独立，debate 的前提是立场可被论证改变。这两个前提在实证上都不成立**——错误相关 0.21（有效独立数 1/3），立场变化率 <10%。

而 debate 的正面数字（76%/88%）来自一个**特殊设计**：辩论双方被强制对抗、裁决者是明确的非专家。这恰好绕开了"立场不变"（因为裁决者本来就没有立场）和"错误相关"（因为对抗性辩论把分歧显式化了）。**所以 debate 有效性的正确表述是：它不是"让模型更聪明"，而是"把模型的分歧暴露给一个没有分歧的裁判"。** 这是一条设计原则，不是一个可复制的 pipeline 组件。

---

## ⑤ 判据：什么时候该用专用模型

判据要能落到两个可测量上。给定你的真实分布，抽 **200–500 条**标注样本，测两个量：

- **Δ** = 专用模型准确率 − 通用模型准确率（同一提示、同一后处理）
- **κ** = 两者**错误集合**的重合度（Jaccard，或错误指示变量的 φ 相关）

决策表：

| 条件 | 判定 | 理由（对应证据） |
|---|---|---|
| Δ ≥ 5pp **且** κ < 0.5 | **用专用模型，并可级联** | 增益真实且错误不同源，第二层能再捞（对应 ② 的 20× 缺口） |
| Δ ≥ 5pp **但** κ ≥ 0.7 | **用专用模型，但放弃"双模型互检"** | 错误同源，投票无效（对应 4.2 的 0.21 相关 / 1/3 有效独立数）；此时应加检索、加规则、加验证器，而不是加模型 |
| \|Δ\| < 5pp | **用通用模型** | 专用模型的运维/版本/许可成本换不来 5 点（对应自我偏好幅度 ≈3–5pp 的可比量级） |
| Δ < −5pp | **停用，触发 OOD 审计** | 你的分布已滑出其训练内点（对应 3.3 的 15 点尺度摆动） |

在此之上，三条**硬性"必须用专用"**条件（任一满足即用）：

1. **输出空间是坐标/像素**。通用模型 0.8% vs 专用 18.9%，这是能力缺口不是精度差，级联也补不上（0.8% 的召回等于没有第一层）。
2. **单位成本差 ≥ 100×**。184M vs 8B（44× 参数、44× 单价）在 guard/分类这种高频低价值判断上是决定性的。
3. **需要可复现的确定性阈值**。分类器给的是固定分数，LLM 给的是采样文本；审计场景下前者才可归档。

三条**硬性"不得用专用模型做终裁"**条件（任一满足即降级为"召回层"）：

1. **对手会自适应**（guard）。ASR 可从 ~0 阶跃到 90%+。
2. **分布会漂移**（grounding）。输入尺度或目标类型一变，15–20 点没了。
3. **输入长度会超出其窗口**（reranker）。K 上千时 53.3% 的实验低于纯检索。

**位置判据（最重要的一条）**：专用模型适合放在**"高召回、可被下游否决"**的位置，不适合放在**"终裁"**位置。用 3.4 的表说：reranker 作为"从 100 个候选里挑 10 个"的第二层，85% 有效；作为"从 5000 个里挑 10 个"的终裁，53.3% 有害。**同一个模型，位置换了，符号就反了。**

最后一条关于"异源"的判据：**不要按供应商判异源，要按错误相关性判异源。** 4.2 的三组数据说得很清楚——跨供应商只把相关从 0.36 降到 0.26，对假一致无改善；而 10 个 judge 里"跨供应商"的那部分反而相关性更强。可操作的做法是：拿你已有的 200–500 条样本，算所有模型对的 κ 矩阵，**按 κ 而不是按厂商挑第二个模型**。如果找不到 κ < 0.5 的配对，那么"异源判定"在你的任务上不成立，应该转向"换验证方式"（确定性 checker、工具执行、人工抽检），而不是"再加一个模型"。

---

## ⑥ 查了但没找到的

1. **"专用 vs 通用"在全新 UI 范式上的干净 OOD 对照**。有分辨率/裁剪尺度的敏感性（3.3 表），有"专业软件上都很差"（UI-Vision：UI-TARS-72B 在 83 款软件上仍暴露专业软件理解、空间推理、拖拽三类缺陷），但**没有一篇给出"训练时未见的 UI 框架"上专用模型相对通用模型的 delta**。UI-Vision 只报了绝对水平，没报相对基线。
2. **reranker 按"单文档长度"分桶的 nDCG 衰减曲线**。"Drowning" 是按 **K（候选数）** 分的，"Positional Bias" 是按**相关段落位置**分的。两者都与"长文档"相关，但都不是"文档越长越差"的直接数字。**这一条是本卷最大的缺口**——委托方要的"长文档上衰减"只能说"位置而非长度"，必须标明。
3. **同厂 vs 跨厂 judge 错误相关性的干净分解**。Gorbett 给了 within-family 0.36 / cross-family 0.26；Hossain 说"包括跨供应商在内的高准确率 frontier judge 相关性更强"。但**没有一篇把"同厂同代 / 同厂跨代 / 跨厂"三分"分解**。委托方问"两个同家模型一起判是不是一起错"，严格答案是"是，但跨家也好不了多少"，而"同家 vs 跨家"的**倍数**没有直接测量。
4. **embedding 专用模型在下游 agent 任务（而非检索基准）上的端到端增益**。有 BEIR/MTEB 上的 nDCG，有"1.5× BM25"的 Recall@10，但**没有"换成专用 embedding 后 agent 任务成功率涨几个点"**的数字。
5. **同时报告"自适应 ASR"与"生产误拒率"的 guard 论文**。Constitutional 给了误拒 +0.38%，Attacker Moves Second 给了 ASR >90%，**没有一篇把两端放在同一张表上**，所以 guard 的 ROC 在对抗条件下无法画出。
6. **中文/多语言场景下 grounding 专用模型的增益**。所有数字都是英文 UI。MTEB-BR 提供了一条间接警示：模型在全球多语言榜上的排名只能**中等程度**预测其本地排名（**Spearman ρ = 0.75，55 个共享模型**；有一个模型全球第 3、本地第 49）。grounding 领域没有对应研究。
7. **"0.2M 参数 1D CNN 打平 LLM"的独立复现**。委托方素材里有，但检索中未找到第三方复现，故本卷不引用为证据。

---

## ⑦ 引用

**Grounding**

1. Li et al., *ScreenSpot-Pro: GUI Grounding for Professional High-Resolution Computer Use*, arXiv:2504.07981. https://arxiv.org/abs/2504.07981
2. Gou et al., *Navigating the Digital World as Humans Do: Universal Visual Grounding for GUI Agents* (UGround), ICLR 2025 Oral, arXiv:2410.05243. https://arxiv.org/abs/2410.05243
3. Wu et al., *OS-ATLAS: A Foundation Action Model for Generalist GUI Agents*, arXiv:2410.23218. https://arxiv.org/abs/2410.23218
4. Hsieh et al., *ZonUI-3B: A Lightweight VLM for Cross-Resolution GUI Grounding*, arXiv:2506.23491. https://arxiv.org/abs/2506.23491
5. *GTA1: GUI Test-time Scaling Agent*, arXiv:2507.05791. https://arxiv.org/abs/2507.05791
6. *UI-TARS: Pioneering Automated GUI Interaction with Native Agents*, arXiv:2501.12326. https://arxiv.org/abs/2501.12326
7. Nayak et al., *UI-Vision: A Desktop-centric GUI Benchmark*, ICML 2025, arXiv:2503.15661. https://arxiv.org/abs/2503.15661
8. Zhao et al., *Learning GUI Grounding with Spatial Reasoning from Visual Feedback*, ICML 2026, arXiv:2509.21552. https://arxiv.org/abs/2509.21552

**Retrieval / Reranker / Embedding**

9. Jacob, Lindgren, Zaharia, Carbin, Khattab, Drozdov, *Drowning in Documents: Consequences of Scaling Reranker Inference*, ReNeuIR@SIGIR 2025, arXiv:2411.11767. https://arxiv.org/abs/2411.11767
10. Boytsov et al., *Positional Bias in Long-Document Ranking*, IJCNLP-AACL 2025, pp. 824–856. https://aclanthology.org/2025.ijcnlp-long.46/
11. Thakur et al., *BEIR*, NeurIPS 2021. https://arxiv.org/abs/2104.08663
12. Wang et al., *jina-reranker-v3*, arXiv:2509.25085. https://arxiv.org/abs/2509.25085
13. *MTEB-BR: A Text Embedding Benchmark for Brazilian Portuguese*, arXiv:2607.04581. https://arxiv.org/abs/2607.04581

**Guard / 安全分类器**

14. Sharma et al., *Constitutional Classifiers*, arXiv:2501.18837. https://arxiv.org/abs/2501.18837
15. Nasr, Carlini, Sitawarin, Tramèr et al., *The Attacker Moves Second: Stronger Adaptive Attacks Bypass Defenses Against LLM Jailbreaks and Prompt Injections*, arXiv:2510.09023. https://arxiv.org/abs/2510.09023
16. *Adaptive Attacks Break Defenses Against Indirect Prompt Injection Attacks on LLM Agents*, NAACL 2025 Findings. https://doi.org/10.18653/v1/2025.findings-naacl.395
17. Sel, He, Peng, Jin, Wei, *Trojan-Speak: Bypassing Constitutional Classifiers with No Jailbreak Tax via Adversarial Finetuning*, arXiv:2603.29038. https://arxiv.org/abs/2603.29038
18. Li & Liu, *InjecGuard: Benchmarking and Mitigating Over-defense in Prompt Injection Guardrail Models*, arXiv:2410.22770. https://arxiv.org/abs/2410.22770
19. Addagada, *Semalith v1.4: A Calibrated 184M Safety Classifier*, arXiv:2607.22545. https://arxiv.org/abs/2607.22545
20. *GuardNet: Ensemble Strategies of Shallow Neural Networks for Robust Prompt Injection and Jailbreak Detection*, arXiv:2606.05566. https://arxiv.org/abs/2606.05566

**自我偏好 / 异源**

21. Panickssery, Bowman, Feng, *LLM Evaluators Recognize and Favor Their Own Generations*, arXiv:2404.13076. https://arxiv.org/abs/2404.13076
22. Roytburg et al., *Are LLM Evaluators Really Narcissists? Sanity Checking Self-Preference Evaluations*, ICML 2026 Main, arXiv:2601.22548. https://arxiv.org/abs/2601.22548
23. Guey & Bougault, *Self-Preference Is Weak or Absent in Verifiable Instruction-Following Revision*, arXiv:2606.20093. https://arxiv.org/abs/2606.20093
24. Hossain, Yousefi, Lim, *Agreement Overstates Evidence: Error Dependence in LLM Judge Consensus*, arXiv:2609.22512. https://arxiv.org/abs/2609.22512
25. Gorbett, Shaham, Jana, *Decomposing and Detecting Shared Error Across Models*, arXiv:2611.38906. https://arxiv.org/abs/2611.38906
26. Hassane, *More Reviewers Are Not Enough: Measuring Correlated Errors in Cross-Model Verification with the Outputs of 39 LLMs*, Zenodo preprint（未同行评审）. https://zenodo.org/records/24543105

**Debate / 投票**

27. Khan et al., *Debating with More Persuasive LLMs Leads to More Truthful Answers*, arXiv:2402.06782. https://arxiv.org/abs/2402.06782
28. Smit et al., *Should we be going MAD? A Look at Multi-Agent Debate Strategies for LLMs*, arXiv:2311.17371. https://arxiv.org/abs/2311.17371
29. Zhang et al., *Stop Overvaluing Multi-Agent Debate — We Must Rethink Evaluation and Embrace Model Heterogeneity*, arXiv:2502.08788. https://arxiv.org/abs/2502.08788
30. Qian, *What Does Multi-Agent Debate Actually Change?*, arXiv:2609.08016. https://arxiv.org/abs/2609.08016
31. *ReConcile: Round-Table Conference Improves Reasoning via Consensus among Diverse LLMs*, ACL 2024. https://doi.org/10.18653/v1/2024.acl-long.381

**文档解析（锚点，不展开）**

32. Cui et al., *PaddleOCR-VL: Boosting Multilingual Document Parsing via a 0.9B Ultra-Compact VLM*, arXiv:2510.14528. https://arxiv.org/abs/2510.14528
33. *OCR in the Foundation Model Era: From Specialist Models to Unified Models*, arXiv:2611.04874. https://arxiv.org/abs/2611.04874
