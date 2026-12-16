# 具身技术栈（上）：模型与数据采集

**调研时点：2026-12-04。** 所有版本号、许可证、显存数字均在当日重新核对；来自二手报道的数字单独标注查询日。你已有的三条结论（采集节拍是瓶颈、真机 OOD scaling 是平的、AutoRSR 关掉轨迹增广后 73.3%→13.3%）本文不复述，只在需要时作对照。

---

## ① 一句话结论

**能下载、能在单卡上跑出动作的模型已经有一打了；能在你自己机器人上把活干成的，仍然只有"拿 50–200 条同构数据做后训练"这一条路，而这个后训练的门槛（显存、数据格式、许可证）才是 2026 年真正的分水岭——不是参数量。**

配套的一句：**开源 VLA 的"能跑"和"能干活"之间差着一个微调，而微调的显存需求普遍是推理的 3–5 倍**。24GB 的卡能推理几乎所有主流开源 VLA，但只有 SmolVLA、ACT、RDT-170M 能在同一张卡上微调。

---

## ② VLA 模型对照表

### 先说谱系：三条动作路线，不是三档大小

外行看 VLA 会盯参数量（7B 比 3B 强？），但 2026 年的实际分野在**动作怎么生成**，因为它决定了延迟、能做什么任务、以及你的卡够不够：

- **离散 token 路线**（OpenVLA、RT-2）：把每个动作维度切成 256 个 bin、变成语言 token 自回归吐出来。好处是直接复用 LLM 训练范式；代价是精度损失 + 一次只出一个动作，6Hz 是天花板。这条路 2026 年已经基本停止演进——OpenVLA 仓库自 2025-03 起没再更新，OFT 也停在 2025-09。
- **扩散 / 流匹配路线**（π0、π0.5、RDT、GR00T、SmolVLA、MolmoAct2）：一次前向吐一整块连续动作（chunk 8–50 步）。这是当前唯一能同时做到"高频"和"精细"的路线。代价是推理有去噪步数、训练更复杂，而且要处理 chunk 与控制器节拍的错配。
- **混合路线**（π0-FAST、GR00T 2、WALL-OSS）：用 FAST 之类的动作分词器拿到 token 路线的训练效率，再靠并行解码把延迟压回去。2026 年新发的模型几乎都往这里靠。

一个反直觉的实测佐证：TinyVLA 论文把 7B 主干换成 1B，单次预测从 292ms 降到 140ms（2 倍）；但换成扩散头后是 **14ms**（再 10 倍）。**速度来自动作头，不来自主干大小。** 这条结论直接推翻了"小模型才快"的直觉，也解释了为什么 3B 的 π0.5 能比 7B 的 OpenVLA 快一个量级。

### 表 1　主流开源 VLA（2026-12-04 核对）

| 型号 | 参数 | 许可证（可否商用） | 推理显存 | 消费级单卡可微调 | 来源（查询日） |
|---|---|---|---|---|---|
| **π0**（openpi） | 3.50B（HF 权重实测 3,501,372,176） | 代码 Apache-2.0；**权重口径冲突**：官方博客称 Apache-2.0，HF 端口标 `gemma` | >8GB | **仅 LoRA**（>22.5GB），24GB 卡贴边 | HF API / openpi README（12-04） |
| **π0.5**（openpi） | 3.62B（3,616,757,520） | 同上 | >8GB | **仅 LoRA**（>22.5GB）；全量 >70GB | 同上（12-04） |
| **OpenVLA-7B** | 7.54B（7,541,237,184） | 代码 MIT；HF 标 `mit`，但 README 明说"预训练权重可能继承底座限制"，实际受 **Llama 2 社区许可**约束 | bf16 16.8GB（论文实测）/ int4 7.0GB | **否**（LoRA r=32 需 ~27GB） | HF API + openvla README（12-04） |
| **OpenVLA-OFT** | 7.5B | 同上 | ~16GB（LIBERO）/ ~18GB（ALOHA） | 否（LoRA ~25GB@bs1） | voxel51（11-03） |
| **GR00T N1.7** | 3B（BF16 3,455,180,928） | 代码 Apache-2.0；权重 **NVIDIA Open Model License，明确可商用**；但 VLM 主干 `Cosmos-Reason2-2B` 是 gated，需申请 | **≥16GB**（官方点名 4090 可用） | **否**（官方建议 40GB+；只训 projector+DiT 峰值仍 ~35GB） | HF API + Isaac-GR00T README（12-04） |
| **RDT-1B** | 1.2B | **MIT（代码+权重+数据）**，本表最干净 | 24GB 需预计算语言嵌入，否则 T5-XXL 爆显存 | **是**（预计算 lang embed + 小 batch），或直接用 **RDT-170M** | HF API + thu-ml repo（12-04） |
| **SmolVLA** | 450M（450,046,176） | **Apache-2.0** | **~2GB**，可 CPU / MacBook | **是**（10–16GB，单卡舒适） | HF API（12-04） |
| **ACT** | ~80M | MIT | <2GB | **是**（2–6GB，2080Ti 可训） | ALOHA 论文 |
| **MolmoAct2** | 5.5B | 代码 Apache-2.0；权重 Apache-2.0 + Ai2 Responsible Use Guidelines | <16GB bf16 | 否（官方 LIBERO 用 8×H100；LoRA 也建议 40GB 级） | Ai2 / PhAIL（05-04） |

### 表 2　2026 年新一批开源权重（部分指标查不到，如实标注）

| 型号 | 参数 | 许可证 | 推理显存 | 微调 | 来源 |
|---|---|---|---|---|---|
| **WALL-OSS-0.5**（自变量） | 4B | **Apache-2.0** | 未查到 | 未查到 | HF 模型卡（05-31） |
| **Xiaomi-Robotics-1** | 5B | **Apache-2.0**（权重开源，预训练语料不开源） | 未查到 | 未查到 | HF（07-27） |
| **LingBot-VLA** | 4B | **Apache-2.0** | 未查到 | 未查到 | 千寻/Robbyant（01-27） |
| **GR00T 2 / Turbo** | 2B（Turbo） | **许可未公布** | 124ms/次 @ Jetson Thor；38ms @ RTX 5090（厂商标称） | 未公布 | CoRL 2026（11-09） |

### 许可证的三个坑（这是本篇最该记住的部分）

**坑一：π 系列到底是 Apache 还是 Gemma。** 三个来源三种说法。`pi.website` 博客与国内多家转载（2026-10-15）都说"以 Apache 2.0 许可证在 openpi 仓库发布"；但 openpi 仓库根目录的 LICENSE 只覆盖**代码**，权重放在 GCS bucket 里，没有独立许可文件；HF 上的官方 PyTorch 端口 `lerobot/pi0_base`、`lerobot/pi05_base` 的 `license` 字段都写的是 **`gemma`**（12-04 直接读 API 确认）；第三方打包者（OpenRAL，2026-07-06）在 manifest 里写得更直接："weights 是 PI 的 permissive research license，**不是** Apache-2.0，商用需单独签约"。Gemma Terms 本身允许商用，但要求下游分发时附带同样的使用限制条款、并保留 Notice——这在产品里是实打实的合规工作量。**结论：π0/π0.5 商用前必须自己找 PI 确认，不要引用任何二手结论。**

**坑二：OpenVLA 的 MIT 是代码的 MIT。** 仓库 badge 和 HF 标签都是 MIT，但 README 里有一段 "Explicit Notes on Model Licensing & Commercial Use"，明说预训练权重可能继承底座（Llama 2）的限制。Llama 2 社区许可有月活 7 亿的门槛条款，对个人开发者基本无感，但"MIT"这个标签在法务眼里是不成立的。

**坑三：GR00T 的代际断层。** N1.7 是 NVIDIA Open Model License（可商用），但 **N1.5 及更早是 OneWay Noncommercial License**（禁商用）。同一个仓库的 README 同时挂着两代说明，下载错版本就踩雷。另外 N1.7 的主干模型是 gated，不申请就 `401`。

---

## ③ 数据采集成本对照

### 表 3　五条路线的每小时成本

| 路线 | 名义成本（每采集小时） | 有效率 | 折算每"有效小时" | 证据等级 |
|---|---|---|---|---|
| **真机遥操**（中国，外购） | 500–1,000 元 | 25–37.5%（智元：8h 出 2–3h） | **1,300–4,000 元** | 报价=媒体转述；有效率=公司口径 |
| **真机遥操**（中国，自建含折旧） | ~250 元/h（星海图 CEO） | 同上 | ~700–1,000 元 | 公司口径，推算 |
| **真机遥操**（美国，供应商） | $28–60/h；定制 $50–200/h | 丢弃 20–30% | **$35–300** | 供应商口径 |
| **遥操**（北美仅劳务，论文口径） | $290/h | — | — | 论文估算（用 Claude Opus 5.5 估的） |
| **UMI / 手持**（中国） | 300–400 元/h（另一口径 400–650） | 厂商称 >95%，早期方案传 ~10% | **320–4,000 元**（区间极宽） | 媒体转述，无一手价目表 |
| **UMI 吞吐** | 111 条/h（遥操 35 条/h，约 3.2×） | — | — | 论文项目页，实测 |
| **人类视频**（原始单目） | **$2–4/h**（10 万小时档） | ~65%（Humyn 1000h 样本，352h 被隔离） | $3–6 | **公开价目表**（Build AI，11-20 发布） |
| **人类视频**（双目+头姿+3D 手姿+字幕） | $10.5–20.5/h | 同上 | **$16–32** | 公开价目表 |
| **人类视频**（中国 Ego 生产成本） | 40–50 元/h | 后处理≈采集 1:1 → 翻倍 | 80–100 元，再打有效折扣 | 行业内部口径（澎湃 11-12） |
| **物理仿真**（纯算力） | ≈$0.0005/条（SynGrasp-1B：$5,000 / 1,000 万条） | — | **<$1/h** | 论文估算，**不含资产与研发** |
| **物理仿真**（中国外购） | 200–500 元/h | — | — | 媒体转述，口径不明 |
| **视频生成**（DataFarm） | $107/h 三视角（含一次性 $26） | — | — | 论文自报 |

### 几个必须说清楚的口径问题

**1. "一小时数据"和"一小时有效数据"差一个数量级。** 名义价 200 元/h，若可用率 10%，有效成本就是 2,000 元/h；若 3%，就是 6,000 元/h。这不是文字游戏：上海交大李永露团队的公开数字是从约 12 万小时第一人称数据里筛出**不超过 5,000 小时**可用于 VLA 预训练（<4.2%）；另一家机构 11 万小时工厂视频，乐观估计可用率约 3%。所以任何"百万小时"的宣传，第一个问题都该是"有效率多少、谁定义的"。

**2. 遥操贵在"对齐"而不是"采集"。** 设备侧其实很便宜：GELLO 主臂 <$300，UMI 夹爪 BOM $73 + GoPro $298。遥操贵的是四件套——真机、操作员、低延迟系统、场地——以及那 62.5%–75% 被丢弃的时间。你已有的"采集节拍是瓶颈"这条结论，在成本表上就表现为"每有效小时要付 2.7–4 倍的名义价"。

**3. UMI 的"便宜一个数量级"只在设备上成立。** 设备资本支出确实差约两个数量级（Mobile ALOHA ~$32k vs UMI 夹爪 $73），但**采集速率只差约 3 倍**（111 vs 35 条/小时）。合起来算单价，差距被吃掉大半。中文媒体常说"UMI 比遥操便宜 1.5–2.5 倍"（400–650 vs 1,000 元/h），这个量级比"一个数量级"可信得多。

**4. UMI 的质量代价是可见的。** 两条：位姿靠 SLAM 反推，动捕基准上位置误差 6.1mm、旋转 3.5°；画面里是**人手 + 塑料夹爪 + 鱼眼**，部署时是机器人腕部相机。前一条对 5mm 以上容差的任务无所谓（抓放、倒水、搅拌），后一条靠硬件同构（DexUMI 把手 inpaint 成机器手、TwinDEX 让采集端与末端共享几何）来补。这是"便宜"的真实对价。

**5. 人类视频已经商品化，溢价只剩标注层。** Build AI 在 2026-11-20 直接挂出价目表，原始单目 5M 小时档 $2/h；而 3D 手姿一层就要 +$3–5/h——**手标签比它所在的那段视频还贵**。这解释了为什么"人类视频量大"不等于"人类视频够用"：动作要对齐，对齐的成本在标注侧，不在拍摄侧。

**6. 仿真的账要分开算。** 算力已接近免费（$5,000 生成 1,000 万条轨迹），但 GR00T N1 用 DexMimicGen 在 11 小时生成 78 万条轨迹、折算约 6,500 小时人类演示——这个 6,500 是**等效时长**，不是仿真运行时间，不能和 88 小时真机按小时直接比。真正的成本在资产建模、场景设计和质检人力，这部分没有任何公开单价。

### 表 4　给个人开发者的自建账（人民币，一次性 + 每小时）

这张表是本文最实用的部分，因为它把"百万小时产业"折算成"一个人的桌子"。**注意：本表是我按公开零售价与上文单价换算的估算，不是任何一家的报价**；机械臂与 UMI 两项有厂商口径支撑，训练算力一项是市场行情，其余为推算。

| 项 | 最低配 | 够用配 | 说明 |
|---|---|---|---|
| 机械臂 | SO-101 双臂 ~¥3,000 | OpenArm 单臂 ¥6,000–10,000 | SO-101 是 LeRobot 生态原生支持的最低门槛 |
| 主臂（遥操） | GELLO <$300（~¥2,200） | 同 SO-101 leader 套件 | 需一台从臂配合 |
| 相机 | 2× USB 摄像头 ¥300 | 腕部 + 第三人称各一 | π0.5 支持 2–4 路 RGB |
| 采集主机 | 已有笔记本 | — | 采集阶段不需要 GPU |
| 训练算力 | 租 A100 80G ~¥8–15/h | 本地 4090（已有） | ACT/SmolVLA 可在 4090 上；π0.5 LoRA 贴边 |
| **硬件合计** | **~¥5,500** | **~¥15,000** | |
| **每有效小时人力** | 自采，机会成本计 | — | 50 条×30 秒 ≈ 25 分钟操作 + 30 分钟复位/筛选 |
| **UMI 替代方案** | 夹爪 BOM ¥2,500（UMI ver.2 整机 <¥3,000） | 加 HTC Tracker 双基站 | 精度 0.1–0.5mm，30 分钟部署，**不需要机器人** |

关键的一点：**UMI 路线让"没有机器人"的人也能开始采数据**，而它的硬件成本（<¥3,000）比一台 SO-101 还低。这是 2026 年对个人开发者最大的结构性变化——以前"采数据"必须先有本体。

### 2026 头部模型的配方结构：便宜层占小时数，真机占权重

这一节解释"为什么你不需要一百万小时"。可核的配方里，规律高度一致：

| 模型 | 便宜层（人类视频/UMI/仿真） | 真机 | 真机采样权重 |
|---|---|---|---|
| Xiaomi-Robotics-1 | 预训练 10 万+ h UMI | 后训练 7,200 h | **85%**（0.5:0.5:0.5:8.5） |
| GR00T N1 | 仿真 6,500 h 等效 + 生成 827 h | 88 h | 后训练真机:神经轨迹 = 1:1 |
| π0.5 | 网络数据 + 跨本体 + 多环境静态机器人 | 移动操作 ~400 h（~100 个家庭） | 未公开 |
| NVIDIA EgoScale | 20,854 h 第一视角 + 829 h EgoDex | **4 h** | — |
| Figure Helix | — | ~500 h | 全部监督数据 |

读法：**小时数上便宜层占 90%+，但后训练阶段真机的采样权重回到 85%。**【博客侧核验 2026-12-05】"回到 85%"只有 Xiaomi 一家支撑（且 Xiaomi 后训练总量约 1 万 h，7,200 h 只是其中的自有真机，85% 只指自有真机）；GR00T N1 是 1:1；EgoScale 的 4 h 是中期对齐阶段的量，后训练是每任务约 100 条示范。博客写作"明显回升，一家约 85%"。 这两件事不矛盾——预训练要广度（便宜层给得起），后训练要对齐（只有真机能给）。所以"我只有 50 条自己的数据"这件事，在预训练层面毫无意义，在后训练层面恰好是标准配置。这也是为什么 50–100 条示范能在 SO-101 上做出 70% 成功率。（表内为各公司公开口径，Xiaomi 的 85% 是按权重 8.5/10 折算，非披露值。）

一个反面数据点值得记住：陈源培的说法是"10 万小时人类数据，有些时候可能还不如 1000 小时"——如果 10 万小时是 1000 个任务各采 100 小时（高度重复），而 1000 小时是同样 1000 个任务各采 1 小时，两者训练效果相当。**多样性是乘法，时长是加法。**


---

## ④ 2026 年真的能跑的有哪些

先把"能跑"拆成三道门，混在一起谈就会得出错误结论：

- **门 A：权重能下到。** 2026 年这道门已经不是问题，除 π0.6/π0.7/GR00T 2 之外基本都开放。
- **门 B：单卡能推理。** 也基本不是问题。24GB 的 4090 能推理本文表 1 里的每一行。
- **门 C：在你自己机器人上出动作、把任务做完。** 这才是真正的门，而它跟参数量几乎无关。

### 门 B 的实测数字（都有出处，不是估算）

- **π0**：论文 Appendix D 在 RTX 4090 上、三路相机，单次推理 **73ms**（图像编码 14ms + 观测前向 32ms + 10 步动作前向 27ms）。作者每 0.5 秒推理一次、执行 25 个动作。
- **π0.5**：第三方 Triton 加速后在 4090 上 **22.1ms（1 视角）/ 29.2ms（2 视角）/ 38.9ms（3 视角）** 每次调用；另一家托管服务实测 31–34ms/次，而原版 openpi 是 75–79ms/次。
- **GR00T N1.7**：官方表格里**没有 4090 这一行**——H100 80GB 是 11.7Hz（PyTorch eager）/ 35.9Hz（TensorRT），Jetson AGX Thor 是 8.9/12.4Hz。4090 的数字我没找到（见 ⑤）。
- **OpenVLA**：论文自报 4090 上约 **6Hz**，且明确建议"按 5–10Hz 采数据"。它是唯一一个慢到会限制你能做什么任务的模型。
- **SmolVLA**：~2GB，异步推理栈可再快 30%。

### 门 C 的残酷数据：RoboDojo（2026-12-02 榜单）

RoboDojo 是 42 个仿真任务 + 18 个真机任务、统一协议、不允许自带考具的双榜。它的价值和 LIBERO 正相反：LIBERO 是"微调后"的数字，RoboDojo 更接近"拿过来就用"。

| 模型 | 仿真 均分/成功率 | 真机 均分/成功率 |
|---|---|---|
| π0.5 | 11.44 / **6.93%** | 22.90 / **12.80%** |
| GR00T N1.7 | 2.85 / **1.31%** | 5.90 / **1.70%** |
| π0 | 3.48 / 1.53% | 5.80 / 1.70% |
| SmolVLA（单任务） | 1.82 / 0.85% | — |
| RDT | 0.51 / 0.13% | — |
| OpenVLA-OFT | 0.21 / **0.02%** | — |
| 榜首 Era0（VLA） | 43.80 / 38.58% | — |
| 真机榜首 SLA-Preview | — | 42.33 / 33.89% |

对照一下同一批模型在 LIBERO 上的宣传值：π0.5 96.85%、GR00T N1.7 94–98%、MolmoAct2 97.2%。**π0.5 从 96.85% 掉到 6.93%，差 14 倍**。差别不在模型，在这两件事：LIBERO 是在该基准上**微调过**的，RoboDojo 是零样本 + 长程 + 记忆维度。

这个落差恰好印证了你已有的第二条结论：真机 OOD 上 scaling 是平的，因为零样本这条路径本身就没有被打开。

### 门 C 的唯一通路：后训练，而且配方比数据量重要

最干净的一份独立证据是 2026-10-27 那份 SO-101 单臂研究（1,340 个计分回合、126 个 block、5 档数据量）：

- **π0.5 微调 action expert**：12 条示范 16/40 成功，25 条 28/40，之后稳定在 ~70%。
- **π0.5 微调 LoRA**：**110 个回合只成功 4 次**；同条件 action-expert 微调是 200 回合成功 130 次。**同一个模型、同一批数据，换微调配方成功率差 30 倍以上。**【博客侧核验 2026-12-04】算错：130/200=65%，4/110≈3.6%，约 18 倍，不是 30 倍以上。
- **ACT（从零训练）**：12 条示范 1/40，100 条 37/40。100 条以上反超 π0.5。
- **SmolVLA**：峰值 ~50%，但 **47% 的回合机械臂根本没动**（起手失败）。
- **Diffusion Policy**：不裁掉示范开头的空闲段，几乎从不启动。

同组还有一篇（arXiv 2611.00283）证明**验证损失不能替代真机成功率**：跨策略排序甚至会反过来，200 条示范时留出误差最小的策略，110 回合只成功 3 次。

这两篇合起来给出的操作性结论是：**在单卡预算内，50–100 条自己的数据 + 选对微调目标（action expert 而非 LoRA）+ 裁掉空闲帧，比换更大的模型有用。**

### 逐模型诚实的"能不能跑"

- **SmolVLA**：✅ 最能跑。~2GB，CPU 都能跑，Apache-2.0，`pip install lerobot` 就完事。但它是**单任务**基座，不微调基本不动（47% 起手失败）。适合"我有一个固定任务、想两周内看到手臂动起来"。
- **ACT**：✅ 最稳。80M、MIT、2080Ti 能训、100 条示范 37/40。代价是它**不是 VLA**，不会听指令，一个任务一个模型。作为 baseline 必须跑。
- **π0.5**：✅ 能跑，但有三道坎。① 微调必须用 action-expert 而非 LoRA（否则 4/110）；② LoRA 要 22.5GB，24GB 卡上留给 dataloader 的不到 1.5GB，会随机 OOM；③ 许可证不清（见坑一）。**它是"我有 4090 和一台 SO-101，想认真做一次"的最优解，不是"我想开箱即用"的解。**
- **GR00T N1.7**：✅ 推理能跑（16GB），微调不能（40GB+）。真正的价值在部署链路——ONNX/TensorRT 全流程导出、Jetson Thor 上 12.4Hz、官方带 SO100 示例和 5 条 demo 数据。若你不打算上 NVIDIA 硬件，收益减半。
- **OpenVLA / OFT**：⚠️ 能跑但别用作新项目起点。7B、6Hz、LoRA 27GB、仓库自 2025-03 起停更。它是论文里的 baseline，不是 2026 年的工具。
- **RDT-1B**：✅ 能跑，MIT 是最大优点。坑在 T5-XXL——它是整条流水线里最大的组件，24GB 卡上必须在训练前预计算语言嵌入，否则在加载编码器时 OOM（不是训练时，所以看起来像配置 bug）。1.2B 的模型被一个 11B 的文本编码器卡住，是这一代设计的典型冗余。
- **MolmoAct2 / WALL-OSS-0.5 / Xiaomi-Robotics-1 / LingBot-VLA**：⚠️ 权重和许可都干净（全 Apache-2.0），但我没找到官方推理显存与单卡微调数据，也没有独立第三方复现。当"可以试"看，不要当"已验证"。
- **GR00T 2 / π0.6 / π0.7 / π*0.6**：❌ 下不到。GR00T 2 在 CoRL 2026（11-09）发布，截至 12-04 只开放了 10 万小时人类第一视角数据集 `Human-1M-100K`，权重与代码"计划 12 月"，**许可至今未公布**。π 系列的新版本只走 Pi API beta（2026-10-13 开放申请），没有开放权重。

### 部署链路的现实：chunk 是让 73ms 变得可用的关键

一个细节常被忽略但直接决定"能不能用"：**流匹配策略吐的是动作块，不是单个动作。** π0 的作者每 0.5 秒推理一次、连续执行 25 个动作；在 20Hz 的 UR5e / Franka 上每 0.8 秒一次。他们试过对重叠 chunk 做时间集成（temporal ensembling），发现反而更差，于是改成开环执行整块。

这意味着"73ms 一次推理"对应的不是 13.7Hz 的控制频率，而是 **2Hz 的重规划 + 50Hz 的执行**。GR00T 官方文档说的是同一件事：约 10Hz 的推理率，配合 action chunking 可以维持约 30FPS 的执行。反过来，OpenVLA 一次只出一个动作，没有任何折扣可拿，所以它的 6Hz 就是控制频率上限——这才是它在新项目里不该被选作起点的真正原因，而不是"7B 太大"。

另一个坑是**编译**。GR00T N1.7 在 H100 上 PyTorch eager 只有 11.7Hz，`torch.compile` 后 48.6ms（约 20Hz），完整 TensorRT 管线 27.9ms（35.9Hz）。**不编译就等于把一半以上的性能丢掉**，而这和买什么卡无关。

### 选择建议：按你手上有什么，而不是按排行榜

| 你的处境 | 该选 | 理由 |
|---|---|---|
| 只有笔记本 / MacBook | SmolVLA | ~2GB，CPU 可跑，`pip install lerobot` |
| 一张 24GB 卡 + 一台 SO-101 | ACT 先跑通，再上 π0.5（action-expert 微调） | ACT 100 条示范 37/40；π0.5 在 12 条时就有 16/40 |
| 有 4090 但想做双臂 | RDT-170M 试水，RDT-1B 正式 | 128 维统一动作空间原生支持双臂，MIT |
| 要上人形 / Jetson | GR00T N1.7 | 唯一有完整 ONNX+TensorRT+Thor 部署链路的 |
| 没有机器人 | UMI（<¥3,000）先采，再决定买什么本体 | 数据可以先于硬件存在 |
| 需要商用 | GR00T N1.7 / SmolVLA / RDT / MolmoAct2 | 许可干净；π 系列必须先确认 |

**最后两条诚实的话：** 第一，表 2 里那批 2026 年新发的 Apache-2.0 模型（WALL-OSS-0.5、Xiaomi-Robotics-1、LingBot-VLA）在许可上比 π 系列干净得多，参数也更小（4–5B），但**没有任何一个公布了官方推理显存或单卡微调数据，也没有独立第三方复现**——它们值得放进观察列表，不值得作为你下个月的项目依赖。第二，如果你只有一张 24GB 卡：先用 ACT 或 SmolVLA 把"采数据→训练→上机"这条链路跑通（一周内），再决定要不要为 π0.5 的 LoRA 显存去租 A100。反过来做的人，80% 卡在数据格式和归一化统计上，而不是模型上。

---

## ⑤ 没找到的

按"我确实去查了、但没有可靠来源"列出，不做推测填充：

1. **GR00T 2 的权重页与许可证。** 官方页面、HF 组织页、CoRL 报道都只到"12 月开放"。截至 12-04 无权重、无 LICENSE、无模型卡。
2. **π0.5 权重的独立许可证文件。** openpi 仓库只有代码 LICENSE（Apache-2.0）；GCS bucket 里的权重无随附条款；HF 端口标 `gemma`；第三方标 "research-only, 商用需签约"。**三方不一致，且没有任何一个是一手法律文本。**
3. **NVIDIA 官方在 RTX 4090 上的 GR00T N1.7 延迟。** 官方性能表覆盖 H100 / RTX Pro 6000 / RTX Pro 5000 / L40 / DGX Spark / Jetson Thor / Jetson Orin，**没有 4090 行**。二手站点都说"4090 可推理"，但给不出帧率。
4. **UMI 原版夹爪的一手美元售价。** 论文只给 BOM（夹爪 $73 + GoPro 配件 $298），项目页只说 "low-cost"，厂商口径约 $800 整机。没有官方价目。
5. **中国遥操/UMI 数据的一手价目表。** 500–1,000 元/h、300–400 元/h 全部是媒体转述或公司口径，没有一家公开挂牌价。
6. **"有效数据率"的第三方独立统计。** 现有数字要么是厂商口径（智元 25–37.5%、鹿明 >95%），要么是单个学术样本（12 万→5,000 小时、11 万小时→3%），没有跨机构的统一测量。
7. **仿真数据 200–500 元/h 对应的具体产品与计价口径。** 媒体转述里没说这是原始小时、可用小时，还是含资产摊销。
8. **RDT-1B 单卡微调的 wall-clock。** 仓库只说"建议 150,000 步起"，没有任何单卡耗时数字。
9. **MolmoAct2 / WALL-OSS-0.5 / Xiaomi-Robotics-1 / LingBot-VLA 的官方推理显存。** 部分站点给出二手数字（如 MolmoAct2 "10GB"），但模型卡本身没有。
10. **OpenVLA 权重作为 Llama 2 衍生物的正式法律意见。** README 只提示"可能继承限制"，没有说明具体适用哪几条。

---

## ⑥ 引用（均于 2026-12-04 访问核对）

**模型与许可证**

1. Physical Intelligence, *openpi* README（requirements 表：推理 >8GB / LoRA >22.5GB / 全量 >70GB）：https://github.com/Physical-Intelligence/openpi
2. Hugging Face Model API：`lerobot/pi05_base`（3,616,757,520 params，`license: gemma`，lastModified 2026-10-06）：https://huggingface.co/api/models/lerobot/pi05_base
3. Hugging Face Model API：`lerobot/pi0_base`（3,501,372,176 params，`license: gemma`）：https://huggingface.co/api/models/lerobot/pi0_base
4. Hugging Face Model API：`lerobot/smolvla_base`（450,046,176 params，`license: apache-2.0`，下载 93,953）：https://huggingface.co/api/models/lerobot/smolvla_base
5. Hugging Face Model API：`nvidia/GR00T-N1.7-3B`（BF16 3,455,180,928，`license_name: nvidia-open-model-license`，lastModified 2026-11-10）：https://huggingface.co/api/models/nvidia/GR00T-N1.7-3B
6. Hugging Face Model API：`openvla/openvla-7b`（7,541,237,184 params，`license: mit`）：https://huggingface.co/api/models/openvla/openvla-7b
7. OpenVLA README（含 "Explicit Notes on Model Licensing & Commercial Use"）：https://github.com/openvla/openvla
8. Isaac-GR00T README（16GB 推理 / 40GB+ 微调 / gated backbone / 40Hz@RTX PRO 6000、28Hz@Thor）：https://github.com/NVIDIA/Isaac-GR00T
9. Gemma Terms of Use（last modified 2026-04-01，商用允许但需传递使用限制）：https://gemma.ai/resources/terms
10. *2026 VLA Model Comparison*, Voxel51（2026-11-03，微调显存表）：https://voxel51.com/blog/vla-models-compared
11. *Best Open-Weight Robotics VLA Models 2026*, Presenc AI（2026-10-01，LIBERO 与许可对照）：https://presenc.ai/research/best-open-weight-robotics-vla-models-2026
12. *The Open Source Robot Learning Ecosystem*, AY-Robots（2026-08-23，四套栈的许可证分层）：https://www.ay-robots.com/blog/en/the-open-source-robot-learning-ecosystem
13. *RDT-1B: the 1.2B Diffusion Foundation Model*, AY-Robots（2026-08-23，T5-XXL 显存坑、MIT）：https://www.ay-robots.com/blog/en/rdt-1b-diffusion-foundation-model
14. *Running a VLA Policy on a 4090*, AY-Robots（2026-08-23，24GB 逐模型表、π0 的 73ms）：https://www.ay-robots.com/blog/en/running-a-vla-policy-on-a-4090
15. *Small VLA Models: TinyVLA, SmolVLA*, AY-Robots（2026-08-23，SmolVLA 87.3 LIBERO / 78.3 真机）：https://www.ay-robots.com/blog/en/tinyvla-and-small-vla-models
16. *GR00T 2 发布*, CoRL 2026 报道（2026-11-09/11，代码 12 月开放、Turbo 2B、124ms@Thor）：https://www.donews.com/news/detail/1/6771514.html
17. *Pi API beta 公告*（2026-10-13，托管微调+推理，不含权重）：https://www.pi.website/blog/api-beta

**基准与实测**

18. **RoboDojo Leaderboard**（协议 2026.11.29，榜单更新 2026-12-02，Sim 63 模型 / Real 14 模型）：https://robodojo-benchmark.com/leaderboard
19. Cowling, *From 12 to 200 Demonstrations*（arXiv 2610.37170，2026-10-27，SO-101、1,340 回合、LoRA 4/110 vs action-expert 130/200）：https://arxiv.org/abs/2610.37170
20. *Does Validation Loss Predict Real-Robot Success?*（arXiv 2611.00283，930 次实机回合，跨策略排序反转）：https://arxiv.org/abs/2611.00283
21. *Benchmarking VLA Models on SO-101*（arXiv 2606.08881，2026-06-10，四政策四任务、执行不稳为主因）：https://arxiv.org/html/2606.08881v2
22. *realtime-vla* 实测（2026-05-29，4090 上 Pi05 Triton 22.1/29.2/38.9ms）：https://guo-pu.blog.csdn.net/article/details/161545524
23. *playground-serve*（2026-11-16，pi0.5@4090 31–34ms vs 原版 openpi 75–79ms）：https://pypi.org/project/playground-serve/0.1.1/

**数据采集成本**

24. 澎湃新闻/网易转载《具身数采隐性账本高昂》（2026-11-12；遥操 500–1000 元/h、无本体 100–200 元/h、Ego 生产 40–50 元/h、后处理 1:1、12 万小时筛出 ≤5000 小时、采错 1 小时要 20–30 倍算力兜回）：https://www.163.com/dy/article/LBI57OB40514R9P4.html
25. 钛媒体《具身智能的真机数采，到了分水岭》（2026-07-17；30 秒数据 10–15 元、1 小时约 1000 元、20 万小时需 2 亿元）：https://www.tmtpost.com/index.php/8068523.html
26. *Egocentric Video Pricing in 2026*, Field Motion（2026-12-02；Build AI 2026-11-20 价目表原始单目 $2–4/h、双目+元数据 $10.5–20.5/h、Humyn 1000h 样本 647.8h 通过）：https://fieldmotion.ai/blog/egocentric-video-pricing-2026
27. *How Much Does Robot Data Collection Cost in 2026?*, Robotics Center（2026-03-31；每 demo $3.75–20、操作员 $25–50/h、丢弃 20–30%）：https://www.roboticscenter.ai/blog/robot-data-collection-cost
28. *ALOHA vs UMI*, Robotics Center（2026-04-21；UMI 111 vs ALOHA 40 demos/h、retargeting 2–5mm 误差、UMI $1,500/台）：https://www.roboticscenter.ai/blog/aloha-vs-umi-data-collection
29. *PyRUA-DataFarm*（arXiv 2611.05320，2026-11-04；$107/h 三视角 vs 中国遥操报价 $117/h vs 北美劳务 $290/h；93 vs 84 / 87 vs 46 真机成功）：https://browse-export.arxiv.org/pdf/2611.05320
30. jimmy·research《真机遥操数据》《手持与 UMI 数据》《人类视频与动捕》《物理仿真合成》《数据价格与成本》（2026-10-14 整理；BOM $73+$298、111 vs 35 条/h、各口径价格表、SynGrasp-1B $5,000/1000 万条）：https://jimmyresearch.com/AIdata/robotics/
31. 穹明智能 UMI ver.2（2026-07-04；HTC Vive Tracker + 双基站、定位 ±0.1–0.5mm、整机 <3000 元、30 分钟部署）：https://m.elecfans.com/article/8052202.html
32. DAMO 开发者矩阵《一小时 200 块的数据，为什么还是不够用》（2026-11-17；名义价 vs 有效价的折算演算、3% 可用率案例）：https://damodev.csdn.net/6b03e19a40858c2d881d51f7.html
