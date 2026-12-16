# 具身技术栈（下）：仿真平台、低成本硬件、入门路径

> 口径：2026-12。所有 GitHub stars 均于 **2026-12-04** 用 `gh api repos/<owner>/<repo>` 实查；价格标注各自查询日期。宣传口径与实测/文档口径分列，不合并叙述。

## ① 一句话结论

**6–8 GB 显存的笔记本足以走完"MuJoCo 仿真 → SO-101 采数据 → ACT 训策略 → 真机复现"这条主干，但走不完"Isaac Sim 全家桶 + VLA 微调"这条支线；后者必须上云或换 16 GB 以上的 RTX 台式机。** 个人开发者的首年现实预算约 ¥2,500–3,500（双臂套件 + 相机 + 备件 + 少量云 GPU，硬件占六成），首个可复现的抓取策略周期约 3–6 周（第 3 周出基线，第 6 周能说清 gap）；把预算堆到 Isaac Sim 那一侧，回报率反而下降。

## ② 仿真平台对照表

| 平台 | 主用途（训练 / 验证 / 渲染 / 接触物理） | 许可证 | 2026-12 状态 | stars（12-04） | 8 GB 笔记本可行性 |
|---|---|---|---|---|---|
| **Isaac Sim** | 渲染最强（RTX/Omniverse）；合成数据（Replicator）；USD 资产管线 | 源码 Apache-2.0 + 运行时组件走 NVIDIA 专有 "Additional Software and Materials License"；商用 R&D 免费，**再分发需 AI Enterprise** | `isaacsim` 6.2.0.0（PyPI 2026-10-13）；`isaac-sim/IsaacSim` 4,579 stars，pushed 11-16 | 4,579 | **不可行**。官方最低 RTX 4080 / 16 GB VRAM / 32 GB RAM；无 macOS；WSL 不在官方支持列表；无 RT Core 的 A100/H100 明确不支持 |
| **Isaac Lab** | GPU 并行 RL 训练主力；3.0 起接入 OVPhysX 与 Newton(MuJoCo Warp) 双后端 | BSD-3-Clause | `isaaclab` 3.0.0（2026-10-19/20）；8,791 stars，pushed 12-04，是这一组里最活跃的 | 8,791 | **勉强**。纯状态任务可把 `num_envs` 压到几十跑通；带相机任务在默认 512 envs 下按官方随附配置算就要 ~7.2 GB 缓冲，8 GB 卡必 OOM |
| **MuJoCo / MJX / MuJoCo Warp** | 接触物理精度基准；CPU 上确定性可复现，适合做"验证器"；Playground 已内置 SO-101 遥操作、系统辨识、PickCube sim2real | Apache-2.0 | `mujoco` 4.1.0（2026-12-01）；18,710 stars，pushed 12-04；`mujoco_warp` 1,680；`mujoco_playground` 2,362 | 18,710 | **完全可行**。Playground 官方文档直接给了 CPU 训练 `SO101PickCube`（`nworld=64`）的命令；macOS/Metal 可跑 |
| **Genesis (genesis-world)** | 自研多求解器（刚体 / FEM / MPM / PBD / SPH / IPC）；可微物理；主打"一套代码跑 NVIDIA、AMD、Apple Metal、CPU" | Apache-2.0 | `genesis-world` 1.5.0（2026-11-23）；30,357 stars，pushed 12-03；已从学术项目转为 Genesis AI 支持 | 30,357 | 可行但用途窄。可微性目前主要覆盖 MPM / Tool 求解器，刚体梯度支持不明；RoboCasa 类含等式约束的场景有已知性能问题（issue #2244） |
| **ManiSkill 3** | 操作技能（manipulation）专用；GPU 并行视觉数据采集；Real2Sim 评测 | 刚体环境 Apache-2.0，**资产 CC BY-NC 4.0（禁商用）** | `mani-skill` 3.0.1（2026-04-21）；3,570 stars，pushed 2026-08-04（本组最慢） | 3,570 | 可行（需 Vulkan）。适合做 benchmark 与视觉数据，不适合当唯一训练后端 |
| **PyBullet** | 教学、快速原型、CPU 基线 | zlib | `pybullet` 3.2.7（2025-01-30 后再无发布）；`bullet3` 14,940 stars，但 2026 年提交仅剩 README 维护 | 14,940 | 能跑，但**别在新项目上押注**。事实上的维护模式 |

**分工建议（不是替代关系）**：

- **训练**：Isaac Lab（有 16 GB+ 卡）或 MuJoCo Playground / ManiSkill（8 GB 卡）。
- **验证**：MuJoCo。它的价值在于确定性——同一版本、同一架构下可完全复现，适合当"对照组"。
- **渲染 / 合成数据**：Isaac Sim 无对手；但要为它准备一台 16 GB 显存以上的机器或云工作站。
- **接触物理**：MuJoCo 是当前的事实基准；Genesis 追的是"可微 + 多物理场"，不是"接触最准"。
- **别做的事**：把 PyBullet 当新项目的训练后端；把 ManiSkill 资产用于商业交付。

**为什么不存在"万能平台"**：这五个平台的差异不在"谁更快"，而在**它们对"物理"的抽象层次不同**。Isaac Sim 的抽象单位是 USD 场景图，所以它天生适合"资产从 CAD 来、渲染要像照片"的合成数据流水线，但代价是把整个 Omniverse Kit 拖进进程，冷启动与显存占用都按 GB 计。MuJoCo 的抽象单位是 MJCF 模型 + 一个确定性的积分器，所以它轻、可复现、适合当裁判。Genesis 的抽象单位是"多求解器可切换"，因此它覆盖的物理场最广，但每个求解器的成熟度参差。ManiSkill 的抽象单位是"操作任务 + 并行环境"，所以它在 manipulation benchmark 上体验最好，通用性最差。理解这一层，就不会问"该学哪个"，而是问"我这个阶段需要哪一层抽象"。

**2026 年的三个许可证陷阱**，值得单独记住：

1. **Isaac Sim 是"双许可证"**：源码 Apache-2.0，但运行时依赖 Omniverse Kit SDK、3D 模型与贴图，走的是 NVIDIA 专有的 Additional Software and Materials License。自己用、做商业 R&D 都免费；**把打包好的 Isaac Sim 再分发给第三方，需要 NVIDIA AI Enterprise 授权**。做产品交付时这一条会咬人。
2. **ManiSkill 的代码与资产分开授权**：刚体环境 Apache-2.0，资产 CC BY-NC 4.0。也就是说你可以拿它的代码做商业产品，但不能把它的场景/物体资产打进产品里。
3. **Isaac Lab 与 Isaac Sim 的版本是强耦合的**：Isaac Lab 3.0 要求配 Isaac Sim 6.x（PyPI 上 `isaaclab` 要求 Python 3.12，`isaacsim` 同样锁 3.12）。这不是"升个包"的事，而是整条工具链一起换。个人开发者最容易被这一条卡住——教程是 2.x 时代的，装上去跑不通。

**维护活跃度的真实读数**（pushed_at 只是最后一次推送，不能单独当健康度）：

- Isaac Lab：2026-12-04 仍在推，3.0 是 10 月的大版本，属于"正在长"。
- MuJoCo：4.0（11-06）到 4.1（12-01）一个月一个小版本，`mujoco_warp` 同日仍在推，属于"稳定迭代"。
- Genesis：1.4.5→1.5.0 六周四个版本，节奏最密，但也说明 API 还在动。
- ManiSkill：3.0.1 停在 2026-04-21，pushed 2026-08-04，是这一组里最静的——不是死了，是进入了"论文配套维护"状态。
- PyBullet：`pybullet` 最后一次发版 2025-01-30；`bullet3` 2026 年的提交只有 README 更新。这已经不是"慢"，是"停"。

## ③ 低成本硬件与社区

### 3.1 核心仓库（stars 实查于 2026-12-04）

| 仓库 | stars | 许可证 | 最近推送 |
|---|---|---|---|
| `huggingface/lerobot` | **29,234**（fork 6,193，开放 issue+PR 计 1,050） | Apache-2.0 | 2026-12-04 |
| `TheRobotStudio/SO-ARM100` | **8,315** | Apache-2.0 | 2026-11-20 |
| `Vector-Wangel/XLeRobot` | **5,907** | Apache-2.0 | 2026-12-01 |
| `AlexanderKoch-Koch/low_cost_robot`（Koch v1.1） | 3,424 | MIT | 2024-09-21（已停更） |
| `LightwheelAI/leisaac`（Isaac Lab 上的 SO-101 任务包） | 763 | Apache-2.0 | 2026-04-15 |
| `MuammerBay/isaac_so_arm101` | 319 | — | 2026-02-18 |

LeRobot 的版本节奏：v0.7.0（2026-11-05），v0.6.1（08-03），v0.6.0（07-06）——约 3–4 个月一个 minor。原生支持机型已扩到 SO101 / OpenARM / LeKiwi / Unitree G1 / reBot B601 / Koch / HopeJR / OMX / Reachy2。

**周边规模（不是 stars，但更说明生态厚度）**：GitHub 仓库搜索 `lerobot` 命中 **17,071** 个仓库，`SO-ARM101 OR SO-101` 命中 **6,045** 个（2026-12-04 实查）；Hugging Face 上带 `lerobot` 标签的数据集翻页超过 1,000 条（API 分页计数，未能取到精确总数，见 ⑥）。

**为什么社区厚度比 stars 更重要**：买一套 SO-101，你真正买的不是 12 个舵机，而是"遇到问题时有人踩过同一个坑"。判断这一点有三个比 stars 更硬的指标：① **issue 的响应密度**——`lerobot` 的开放 issue+PR 计数 1,050、fork 6,193，说明有大量的人在改它而不只是收藏它；② **周边设备插件的覆盖**——官方 README 列出的第三方硬件包括 xArm、UR5e、Franka、AgileX Piper、Trossen WidowX、ARX5、I2RT YAM、GELLO、SpaceMouse、Meta Quest、ROS 2 桥接，这意味着你的臂换成别的型号，软件栈不用重学；③ **教程的时间新鲜度**——MuJoCo Playground 在 2026 年仍在给 SO-101 补 teleop / sysid / PickCube sim2real 三个官方示例，而 Koch 那套（3,424 stars）最后推送停在 2024-09，跟着它走会遇到"文档里的 API 已经没了"。**stars 高但停更的仓库，比 stars 低但每月在推的仓库更危险**——这是低成本硬件选型里最容易被忽略的一条。

### 3.2 价格（多口径并列，注意标注时点）

**A. 官方 BOM（`SO-ARM100` README 表格，本次抓取于 2026-12-04）**

| 配置 | 美元 | 人民币 |
|---|---|---|
| 单条 follower（6×STS3215 + 驱动板 + 线材 + 电源 + 夹具） | $121.94 | ¥682.23 |
| leader + follower 一对（12 舵机） | **$229.88** | **¥1,343.16** |

不含 3D 打印件、摄像头、运费。这是"最省"的锚点，也是"最费时间"的路径。

**B. Seeed Studio 官方页（本次抓取 2026-12-04，SKU 100046482 等）**

| 档位 | 价格 | 含什么 | 官方标称到首次实验 |
|---|---|---|---|
| Servo Motor Kit | $249.90 | 只有舵机，需自行打印 + 全装 | 8+ 小时 |
| Unassembled Bundle | $288.00 | 打印件 + 舵机 + 1× USB 相机 | 2–3 小时 |
| Assembled Kit | $299.00 | 双臂已组装 + 1× USB 相机 | 1–2 小时 |
| Imitation Learning Kit | $348.90 | 组装臂 + 第三人称相机支架 + 2× USB 相机 | — |
| Sim-to-Real Learning Kit | $435.90 | 上面 + 采集盒 + 试管道具 + USB Hub | — |
| Bimanual Kit | $686.70 | 2 对臂 + 3 相机 + 2 Hub | — |

**C. WowRobo 官方 Shopify JSON（本次抓取 2026-12-04，价格字段直读）**

- Package 1（打印件 + 12 舵机）：**$199.00**
- Package 2（未组装双臂 + 1 相机）：**$259.00**
- Package 3（已组装双臂 + 1 相机）：**$299.00**

**D. 移动/双臂扩展**

- LeKiwi（PartaBot 套件，SO-101 对 + 三轮全向底盘）：**$699**
- XLeRobot（两套 SO-101 + LeKiwi 底盘，DIY，无整机套件）：官方 BOM **~$660 / ¥3,999**（不含打印、工具、运费税费）

**E. 摄像头**：Seeed RGB USB 720P $30.00、相机支架 $19.90、4 口 USB Hub $16.00（2026-12-04 抓取）。RealSense D405/D435i 是官方推荐但单价远高于整条臂——这是新手最容易低估的一项。

### 3.3 宣传口径 vs 实测

| 说法 | 来源性质 | 实际情况 |
|---|---|---|
| "BOM 低于 $150" | 二手汇总博客 | 官方 BOM 单臂 $121.94、双臂 $229.88。$150 只够单臂且不含打印与相机 |
| "$110 的臂" | 媒体标题 | 指的是"零件成本"，不是到手价。到手价含打印/组装/相机后基本落在 $250–$300 |
| "改进装配，不用拆齿轮" | 官方 README | 是相对 SO-100 的改进，官方自己标注"到首次实验 8+ 小时"（舵机包档） |
| "Isaac Lab 能训机器人" | 社区教程（RTX 4060 8 GB） | 能，但作者写得很清楚：`--headless` 才不崩、`num_envs` 要砍到 20 级别，且"4060 低于 Isaac Sim 的 16 GB 最低要求，这些实验是为绕开它而设计的，不代表这是受支持的配置" |
| "Genesis 快 43 万倍" | 发布期宣传 | 仓库 issue #181 逐条质疑其 benchmark 设置（用最快物理档、999 步空动作）导致数字虚高。到 2026-12 官方 README 已不再强调该数字 |
| "SO-101 精度够用" | 卖家话术 | 官方 README 与 Seeed 商品页**都没有**公布负载、重复定位精度、工作半径三个指标 |

### 3.4 个人开发者的典型预算与周期

| 路径 | 现金支出 | 时间 |
|---|---|---|
| 极简：官方 BOM 散件 + 找代打 + 一个 USB 相机 | ≈ ¥1,800–2,200 | 打印 20+ 小时 + 装配 3–5 小时 + 标定调试 1–2 天 |
| 推荐：WowRobo/Seeed 未组装双臂（$259 档）+ 相机 | ≈ ¥2,000–2,400（按 1 USD≈7.2 折算，未含运费关税） | 装配 1.5 小时（XLeRobot 文档口径）+ 标定半天 |
| 省事：已组装双臂（$299 档） | ≈ ¥2,300–2,700 | 开箱到首次实验 1–2 小时 |
| 加移动底盘（LeKiwi $699） | ≈ ¥5,200+ | 额外 1–2 周 |

数据采集的隐性成本要单独算：LeRobot 官方给的样例是"50 集 × 30 fps × 30 秒 ≈ 45,000 帧"，这是**一个任务**的量。移动出差错、重采是常态，按 2–3 倍时间估。

把上表摊开看，会发现一个反直觉的比例：**双臂套件只占你总投入的一半左右，另一半是它在使用中不断消耗的东西**。

- **摄像头**：官方推荐的 RealSense D405/D435i 单价远高于整条臂（D415 在 XLeRobot 的 BOM 里是 ¥1,950，D405 更贵）。个人开发者的现实做法是先用 $30 级 USB 相机把链路跑通，等你能说清"为什么需要深度"再升级。
- **耗材与备件**：WowRobo 自己就把 STS3215 称为"易磨损件"，建议顺手买一到两颗备用。舵机烧毁的常见原因是电源插错（12 V 插主臂）或堵转保护失效，这两条都在官方警告里。
- **打印服务**：如果没有 3D 打印机，打印件需要外发。Seeed 单卖打印件 $29.90，是当前最省事的锚点；自购打印机的摊销不划算——除非你本来就打算打印别的东西。
- **退货与试错**：第一次买很容易买错代次（SO-ARM100 与 SO-ARM101 在商品页上并存，前者缺货且已弃用）。下单前确认型号里是 101 而不是 100。

按这个结构估，一个"能稳定采数据、能本地训 ACT、能上云微调一次 VLA"的个人工作台，**首年总支出落在 ¥2,500–3,500 区间是合理的**，其中硬件约占六成。低于 ¥2,000 的预算通常意味着砍掉了第二台相机或备件，这两项都会在第二个月开始还债。

## ④ 入门路径（分阶段）

### 4.1 6–8 GB 显存到底能做什么

按 LeRobot 官方《Compute HW Guide》的显存分组（batch size 8、AdamW）：

| 策略组 | 峰值显存 | 8 GB 卡 | 备注 |
|---|---|---|---|
| Light BC（`act` / `vqbet` / `tdmpc`） | ~2–6 GB | **能，且有余量** | 官方点名 "Laptop GPU (RTX 3060)" 就是这一档 |
| Diffusion（`diffusion` / `multi_task_dit`） | ~8–14 GB | 勉强/需降 batch | 掉到 BS 4 + 梯度累积可跑 |
| Small VLA（`smolvla`） | ~10–16 GB | **不能** | 需 4080 级或云 L4/A10G |
| Large VLA（`pi0` / `pi05` / `xvla` / `groot`） | ~24–40 GB | 不能 | A100 40 GB 起步 |

**结论**：8 GB 卡的主战场是 **ACT**。官方给的锚点是 24 GB 卡训 50 集 5 epoch 的 ACT 约 30–60 分钟；8 GB 卡按 2–3 倍估，2–3 小时，完全可以接受。同一张卡在 MuJoCo 里跑 CPU 版 `SO101PickCube`（`nworld=64`）也没问题。

### 4.2 什么必须上云

- **SmolVLA 及以上的一切 VLA 微调**（10–16 GB 起）。云价（2026-12 查询）：Hugging Face Jobs L4 24 GB **$0.80/小时**、A10G 24 GB $1.00–1.50/小时、A100 80 GB $2.50/小时；RunPod RTX 4090 $0.69/小时、A100 80 GB $1.19–1.39/小时；国内 AutoDL RTX 4090 ¥2.68/小时、3090 ¥1.68/小时、A100 80 GB ¥5.98/小时（此三项来自二手比价文，未直连控制台核对）。按 L4 训一次 SmolVLA 3–6 小时算，**单次 3–5 美元**，比升级硬件便宜两个数量级。
- **Isaac Sim 渲染 / 合成数据**（16 GB VRAM + RT Core 硬门槛）。
- **大规模并行 RL**（`num_envs` ≥ 1024）。Isaac Lab 的宣传数字是单卡 1,024 环境，8 GB 卡给不了。

### 4.3 分阶段路径

**阶段 0（第 1 周，零现金）：先用仿真验证"我是否真的想干这个"。**
装 MuJoCo + `mujoco_playground`（`uvx ... "playground[rl]>=1.1"`），跑通三件事：SO-101 遥操作、系统辨识（`playground sysid so101`，拟合 24 个动力学参数）、`SO101PickCube` 的 PPO 训练与回放。全程 CPU 可跑，不买任何硬件。**这一步的意义**：如果你连虚拟遥操作都觉得枯燥，真机只会更枯燥。

具体验收清单（做到这几条才算过关）：能在一个窗口里用键盘/手柄驱动虚拟 SO-101 把方块抓起来；能导出一次 sysid 的 HTML 报告并看懂 `armature` / `frictionloss` 这些参数大致在什么量级；能把 PPO 训练曲线和 `nworld` 的关系说清楚（`nworld` 翻倍，墙钟时间大致线性下降，但收益递减）。这一周不花钱，却决定了你后面 2,000 块该不该花。

**阶段 1（第 2–3 周）：买臂、采数据、跑通 ACT。**
选 $259–$299 档（未组装或已组装双臂 + 相机）。装 LeRobot（`pip install 'lerobot[core_scripts,feetech]'`），标定，采 50 集单任务演示（约 45,000 帧），本地 8 GB 卡训 ACT。**验收标准**：同一任务连续 10 次成功率可复现，且你知道失败模式是什么（抓偏？打滑？相机遮挡？）。

这一步最容易被低估的是**标定**。官方流程要求先把舵机中点校准，再装结构件——顺序反了就得拆开重来，六七个关节拆一遍一晚上就没了。另一个高频坑是主臂与从臂的舵机规格不同：从臂六颗全是 1/345 大减速比，主臂腕部换 1/147、肩部用 1/191，混装会导致遥操作手感发死或者从臂抓不住。采数据时还要注意，LeRobot 的整条链路假设"多视角图像 + 关节状态"同步，只装一个相机的话，后面接 VLA 会缺一路输入。

**阶段 2（第 4–8 周）：把仿真接进来，学会度量 sim2real gap。**
两条线并行：① 用 MuJoCo Playground 的 SO-101 模型做系统辨识，把你真机的 24 个动力学参数拟合出来，仿真才"像你的臂"；② 用 LeRobot 的 EnvHub（`lerobot/so101-tabletop-mujoco` 与 `lerobot/so101-tabletop-isaac` 布局一致，同一策略可两边跑）做批量评测，把"成功率"从个位数样本变成几十上百次。**这一步是业余和入门的分界线**：没有评测就只是在调参。

这里有个方法论上的要点：**仿真不是用来"训练得更快"，而是用来"测得更狠"**。真机上跑 20 次就要重新摆场景、换道具、清桌面，一小时最多几十次；仿真里批量评测一次能跑几百个 episode，还能顺手把光照、物体位置、相机噪声全部随机化。NVIDIA 自己的课程就是这么用的——75 条纯仿真演示训出来的策略，先在仿真里做域随机化压力测试（成功率 50–70%），再上真机看 gap。你不需要复刻它的规模，但需要复刻它的**顺序**：先仿真压力测试，再真机验证。

**阶段 3（第 2–3 月）：按需上云 / 上 VLA。**
本地有数据、有评测基线之后，再花 3–5 美元在云 L4 上微调一次 SmolVLA，和你的 ACT 基线对比。**先有基线，再上大模型**——反过来做，你无法判断是模型不行还是数据不行。

成本上这笔账很划算：HF Jobs 的 L4 24 GB 是 $0.80/小时，官方给的 SmolVLA 训练锚点是单卡 L4 训 50 集 5 epoch 约 3–6 小时，也就是**一次三到五美元**。相比之下，为了本地跑 SmolVLA 去换一张 16 GB 的卡，支出是它的几十倍，而你一个月可能只训两次。

**阶段 4（可选）：扩到移动/双臂，或上 Isaac Lab。**
只有当你需要 1,024 并行环境、或者需要 USD 资产与 Replicator 合成数据时，才值得为 Isaac 生态配套一台 16 GB 以上的 RTX 机器（或按小时租）。

## ⑤ 反例：看着可行但走不通的路

1. **"先用 8 GB 笔记本装 Isaac Sim，跑不动再说"**。官方最低是 RTX 4080 / 16 GB VRAM / 32 GB 内存；无 macOS 原生支持，WSL 不在官方支持列表。装得上也会在带相机任务上 OOM——按官方随附配置，512 envs × 64 步 × 96×96×6 通道的 rollout 缓冲就要 ~7.2 GB，还没算渲染器和 CNN。
2. **"先微调 VLA，再买硬件"**。没有自己的数据，微调出来无处验证；而 VLA 要 24–40 GB 显存。顺序反了，钱和时间都白花。
3. **"纯仿真训出来直接上真机，零真机数据"**。NVIDIA 自己的 SO-101 sim-to-real 课程用的就是 75 条纯仿真演示 + 域随机化，仿真内成功率 50–70%，真机上第一句结论是"感知与执行都不同，gap 立刻可见"。域随机化是必要不充分。
4. **"买舵机散件自己打印，省 100 美元"**。省下的是 $30–$100，付出的是 20+ 小时打印 + 8+ 小时装配 + 打印精度不过关就重打。而且**主臂只能用 7.4 V 舵机，插 12 V 会烧电机**——这是官方带感叹号的警告，不是建议。
5. **"SO-101 可以做精密装配 / 力控"**。官方不公布重复定位精度与负载；leader 臂背驱时每圈约 29 个物理卡点（issue #2074），中间值基本抓不住；全臂无力/力矩传感器，腕部六维力传感器比整条臂还贵。它能做的是抓放、推、插（靠 `Present_Load` 电流反馈凑合），不是装配。
6. **"照着 Isaac Gym 的老教程学"**。`isaac-sim/IsaacGymEnvs` 已于 2024-10 归档（archived=true），官方路径是 Isaac Lab。
7. **"PyBullet 轻量好上手，就拿它做新项目后端"**。2025-01-30 之后没有新版本，2026 年 bullet3 的提交只剩 README 维护。做教学 demo 可以，做需要长期维护的管线不行。
8. **"ManiSkill 跑得好，直接商用"**。刚体环境是 Apache-2.0，但**资产是 CC BY-NC 4.0**，商用直接被卡。
9. **"Genesis 宣传的 43 万倍加速，拿来当训练后端"**。该 benchmark 已被仓库 issue #181 逐条质疑；且 RoboCasa 类含等式约束的场景有已知性能塌陷（issue #2244）。当研究平台可以，当生产后端要自己做基准。
10. **"买张 A100 跑 Isaac Sim"**。官方明确：无 RT Core 的 GPU（A100、H100）不支持。
11. **"先把 6 个自由度的臂做到极致，再考虑相机"**。LeRobot 的整条链路是围绕"多视角图像 + 关节状态"设计的；只买臂不买第二台相机，等于只走了半条链路。
12. **"用 LeRobot 的 sim 环境就能替代真机采数据"**。LeRobot 的仿真集成（`--robot.type=sim`、EnvHub）设计目的是**评测与回放**，不是替代真机演示。仿真里的图像分布、光照、物体材质与你的桌面不是一回事；纯仿真数据必须配域随机化才可能迁移，而域随机化的参数本身就是一门手艺。
13. **"用 macOS 做主力机，装个 Linux 虚拟机就行"**。Isaac Sim 无 macOS 原生支持，容器版只在 Linux 支持，WSL 不在官方列表；虚拟机里没有 GPU 直通，等于没有 RT Core。macOS 用户要么用 MuJoCo（原生支持，含 Apple Silicon），要么远程连一台 Linux 机器。
14. **"先买最贵的臂，一步到位"**。这条与本文主题相反但同样常见：$5,000 级的臂不会让你更快学会采数据与评测，只会让你更怕弄坏它。低成本的真正价值是"敢拆、敢刷固件、敢烧一次舵机"，这是学习曲线的一部分。
15. **"把 `IsaacGymEnvs` 的例子改改用"**。该仓库已归档，里面大量 API 与当前 Isaac Lab 不兼容；网上仍有大量 2023–2024 年的教程基于它，照抄会得到一堆不明所以的导入错误。

**判断一条路是否走通的通用检验**：在动手之前，先问"我能否在第 7 天拿出一段 30 秒的视频，证明某个东西真的动了"。任何在第 7 天还给不出这段视频的路径，大概率是环境配置的无底洞，而不是学习曲线。

## ⑥ 没找到的

1. **SO-101 的负载、重复定位精度、工作半径**——官方 README、Seeed 商品页、WowRobo 商品页都没有给出数值。三方博客给的"~250 g 负载"属二手估算，无一手来源，本文不采信为官方指标。
2. **淘宝实时人民币套件价**。淘宝商品页需登录/JS 渲染，本次未能取得可复核报价。只拿到两个可靠人民币锚点：官方 README 的 BOM（¥1,343.16 双腕）与 XLeRobot 的整机 BOM（¥3,999）。
3. **3D 打印代打的单价（元/克）**。搜索命中的多为动态渲染的服务页，无稳定一手报价；因此 3.4 节的"极简路径"现金区间是按耗材与常见代打行情估的，标注为估算而非报价。
4. **Isaac Lab 官方的最低显存数字**。官方文档只给 Isaac Sim 的 16 GB；Isaac Lab 侧只有课程材料与论坛经验值（"12 GB 卡全 stock 任务 4096 envs"的 Reddit 帖被登录墙拦截，未能读到原始数据）。因此本文把"8 GB 跑 Isaac Lab"表述为"勉强、需压 num_envs"，不给具体下限。
5. **Hugging Face 上 `lerobot` 标签数据集的精确总数**。API 分页游标翻过 1,000 条后仍未结束，未取到 `X-Total-Count`。
6. **Genesis 官方当前是否仍宣称 430,000× 加速**。在其 README 与博客摘要中未找到该表述的现行版本，只能确认社区质疑 issue 存在。

## ⑦ 引用

**仿真平台**
- Isaac Sim 系统要求（16 GB VRAM / RTX 4080 / 无 macOS / 无 RT Core 不支持）：https://docs.isaacsim.omniverse.nvidia.com/latest/installation/requirements.html
- Isaac Sim 许可证 FAQ（源码 Apache-2.0 + 组件专有、再分发需 AI Enterprise）：https://docs.isaacsim.omniverse.nvidia.com/6.0.1/common/license-faq.html
- Isaac Lab 许可证页：https://docs.nvidia.com/isaaclab/references/license
- Isaac Lab 3.0 后端（OVPhysX / Newton）与 Arena 0.3：https://www.bifrost.ai/blog/isaac-lab-vs-mujoco-vs-maniskill-vs-genesis/
- MuJoCo Playground（SO-101 teleop / sysid / PickCube，含 CPU 训练命令）：https://github.com/google-deepmind/mujoco_playground
- MuJoCo 确定性说明：https://mujoco.readthedocs.io/en/stable/computation/index.html
- ManiSkill 许可证（资产 CC BY-NC 4.0）：https://github.com/haosulab/ManiSkill
- Genesis benchmark 质疑 issue：https://github.com/Genesis-Embodied-AI/Genesis/issues/181
- Genesis RoboCasa 场景性能 issue：https://github.com/Genesis-Embodied-AI/genesis-world/issues/2244
- PyBullet 维护状态：https://pypi.org/project/pybullet/ 、https://github.com/bulletphysics/bullet3
- 8 GB 卡跑 Isaac Lab 的实测与警告：https://tech-multiverse.com/projects/yes-you-can-train-robots-in-isaac-lab-on-an-rtx-4060/ 、https://forums.developer.nvidia.com/t/will-these-specs-be-enough-for-isaac-sim-lab-rl-training/344394

**硬件与价格**
- SO-ARM100 官方 BOM 与套件渠道：https://github.com/TheRobotStudio/SO-ARM100
- Seeed SO-101 各档位价格：https://www.seeedstudio.com/SO-101-Assembled-Kit-Pro-p-6691.html 、https://www.seeedstudio.com/SO-101-Imitation-Learning-Kit.html
- WowRobo SO-ARM101 套件：https://shop.wowrobo.com/products/so-arm101-diy-kit-assembled-version-1
- XLeRobot 材料清单（¥3,999 / $660）：https://github.com/Vector-Wangel/XLeRobot/blob/main/docs/zh/source/hardware/getting_started/material.md
- SO-101 装配与烧电机警告的中文拆解：https://www.aiddithome.com/p/dd6476133d841.html
- LeKiwi 套件价格：https://partabot.com/products/lekiwi-international
- 主臂背驱卡点 issue：https://github.com/huggingface/lerobot/issues/2074

**训练与云**
- LeRobot 计算硬件指南（显存分组、训练时长、HF Jobs）：https://huggingface.co/docs/lerobot/hardware_guide
- Hugging Face Jobs 定价：https://huggingface.co/docs/hub/jobs-pricing
- LeRobot 仿真与 EnvHub：https://huggingface.co/docs/lerobot/simulation 、https://huggingface.co/docs/lerobot/envhub
- SO-101 EnvHub 环境（MuJoCo / Isaac Sim 同布局）：https://huggingface.co/lerobot/so101-tabletop-mujoco 、https://huggingface.co/lerobot/so101-tabletop-isaac
- NVIDIA SO-101 sim-to-real 课程（75 条纯仿真演示、50–70% 仿真成功率、真机 gap）：https://docs.nvidia.com/learning/physical-ai/sim-to-real-so-101/latest/11-sim-evaluation.html 、https://docs.nvidia.com/learning/physical-ai/sim-to-real-so-101/latest/12-real-evaluation.html
- AutoDL / 阿里云 / 腾讯云 GPU 价格对照：https://www.promptquorum.com/zh/local-llms/alibaba-cloud-vs-tencent-cloud-gpu-ai-2026
- RunPod 价格参考：https://www.runpod.io/pricing

**版本与仓库**
- PyPI 版本与发布时间：`isaacsim` 6.2.0.0、`isaaclab` 3.0.0、`mujoco` 4.1.0、`genesis-world` 1.5.0、`mani-skill` 3.0.1、`pybullet` 3.2.7、`lerobot` 0.7.0（均于 2026-12-04 查询）
- stars：全部于 2026-12-04 通过 `gh api repos/<owner>/<repo>` 获取
