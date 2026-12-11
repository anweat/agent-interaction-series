# 附录 55：国内生态与手机端 GUI Agent

> 子代理原始交付。当前日期 2026-12。
> 标注约定：【宣】＝厂商/媒体宣传口径；【实】＝论文数据、实测或第三方统计；【核】＝已交叉核实的归属信息。

## 第一部分：国内生态盘点

### 手机/端侧 Agent

| 产品 | 厂商 | 技术路线 | 成熟度 |
|---|---|---|---|
| **AutoGLM / Open-AutoGLM** | 智谱【核】 | 消费版＝云手机+云电脑远程操作；开源版＝VLM 看截图 + **ADB/HDC 注入**，9B 模型 | 开源框架可用（Apache-2.0，26.7k★，最后推送 2026-03）；消费级重心已转 AutoClaw |
| **UI-TARS / 豆包手机助手** | **字节**【核】 | UI-TARS-2＝532M 视觉编码器 + 23B 激活 MoE；豆包手机＝**系统级签名权限 + 无障碍 + INJECT_EVENTS** | 模型开源成熟（39.6k★）；豆包手机是 3499 元工程样机，官方标注"不承诺成熟度" |
| **Mobile-Agent v1→v3.5 / GUI-Owl** | 阿里【核】 | v1 单 agent 纯视觉；v2 三 agent + 记忆；v3＝GUI-Owl 基座 + 环境 RL；v3.5＝GUI-Owl-1.5（2B–235B） | 开源最完整的一条线（9.4k★），学术产出密度最高 |
| **MAI-UI** | 阿里通义 | 2B/8B/32B/235B-A22B + **设备-云协同路由** + MCP 工具调用 | AndroidWorld **76.7**（2025-12 时点 SOTA） |
| **小艺** | 华为 | HarmonyOS 7 + HMAF 框架，自有 OS 可直接把应用能力拆成系统服务 | 【宣】200+ 项系统级数据、2100+ 系统能力、500+ 伙伴 Skills |
| **超级小爱 2.0 / miClaw** | 小米 | 澎湃 OS 4 + MiMo，miClaw 高权限系统级操作 | 【宣】50+ 系统工具；月活 9594 万、渗透率 74.4% |
| **YOYO** | 荣耀 | MagicOS 11，Android 底层"借道"，YOYO Harness | 【宣】自称首个系统级 Agent Harness 商用；100+ 步长程、意图理解 91.8% |
| **蓝心小 V** | vivo | OriginOS 7，蓝心 Harness 与内核融合，6000+ 原子技能 | 【宣】支持万种任务；预研 30B MoE 端侧 |
| **Apple Intelligence / App Intents** | 苹果 | **不读屏**。开发者用 `@AppIntent`/`@AppEntity` 声明能力，Siri 只看见 schema | 2026-11 向所有开发者开放预览 |

### 平台/框架

| 平台 | 路线 | 2026 状态 |
|---|---|---|
| **魔搭 ModelScope** | 模型社区 + ModelScope-Agent 框架 | MCP 广场收录 **4052 款** MCP 服务（2025 年中口径） |
| **扣子 Coze** | 分发路线 | 2025-07 开源 Coze Studio/Loop → 2026-05 专业版下线 → 2026-08 团队并入豆包 → 2026-07 起分四批下架 28+ 模型 |
| **阿里云百炼** | 基础设施路线 | MCP 服务 + 实名认证 + AgentStore；2025 年中国智能体开发平台公有云市场仅 **2.5 亿元**，私有化 17.5 亿元（**7 倍**） |
| **Dify** | 控制权路线（开源自托管） | **162k★**，2026 完成 3000 万美元融资，280+ 付费企业 |

> 另有腾讯云 ADP、百度千帆、火山 HiAgent、腾讯元器（2026-11 停服）等。2025–2026 有 **38 款** AI 产品关停/合并，25 款集中在 2026 下半年。

## 国内 vs 海外的结构性差异

**1. 入口不在 Web，在小程序。**

海外 agent 面对的是开放 Web，"读屏"没有对等的商业对抗方。中国的服务封装在小程序里——而小程序本身就是一层**半开放 API**：微信 2026-06 的接入指引明确"仅完成接入的小程序方可被微信 AI 推荐和调用"。

> **这使中国 agent 绕开 GUI 反而更容易。**

**2. 因此中国更快走向 A2A，而不是读屏。**

2026-06 微信与华为/荣耀/小米/OPPO/vivo 合作 A2A 助手：厂商助手发指令，微信执行并返回。

对比豆包手机 2025-12 发售后 **2–3 天**，微信（环境异常/限登录）、支付宝、美团、建行农行即做风控限制，淘宝/闲鱼/大麦拉黑、王者荣耀封号【实】。

二代豆包手机已改口"**API 优先 + A2A 互通 + 模拟点击兜底**"。

**3. 支付与身份是最后一公里，也是最高风险点。**

2025-12《端云协同智能体交互双重授权安全指引》确立"**双重授权**"（用户 + 应用方），2026-04-30 广州互联网法院首例 AI 智能体不正当竞争案当庭认可其司法效力。**海外没有对应物。**

**4. 监管前置。** 实名认证、智能体身份码国标（32 位标识符、7 类用途）、备案与内容安全，构成额外工程负担。

**5. 软硬绑定。** 字节、阿里都自己做硬件，因为在中国"**系统权限是买不到的**，只能自己做 OS 或被 OS 厂商收编"。

## 第二部分：手机端 GUI Agent

### 与桌面的差异

| 维度 | 桌面 | 手机 |
|---|---|---|
| 观测 | DOM / a11y 树较可靠 | `AccessibilityNodeInfo` 树"may or may not map one-to-one"；自绘、Canvas/OpenGL、游戏引擎、Flutter 内部**不暴露节点**【实】 |
| 分辨率 | 大，元素稀疏 | 小且密集。GUI-CEval 实测：宽高减半，感知/规划骤降；压到 1/6 时多任务**崩塌**【实】 |
| 动作空间 | 点击/拖拽/键入 | 点击/长按/滑动/捏合/多指/物理返回，连续、不可逆 |
| 副作用 | 多在沙盒 | 真实下单、真实支付、真实发消息，**无回滚** |
| 并发 | 可后台多窗 | 无障碍操作**占满前台**："操作淘宝一分钟内，用户无法刷微博、聊天"【实】【博客侧核验 2026-12-04】无出处链接，待核 |
| 长尾 | 网站改版慢 | 每个 App **双周发版**、A/B 实验、开屏广告 |

### 控制栈与权限模型

四层，能力与代价严格反相关：

1. **ADB**（`input tap/swipe/text`）：无需 Root，但需开发者选项 + USB 调试；小米/华为/OPPO 还需额外开"USB 调试（安全设置）"。中文输入要靠 ADB Keyboard。
   
   **开发者实测 90% 的失败卡在这一步**【实】。【博客侧核验 2026-12-04】无出处链接，待核；博客不引。
2. **UIAutomator / Appium**：走 instrumentation，能读 view 树，但 WebView 与自绘控件仍缺。
3. **AccessibilityService**：能读节点树、能 `dispatchGesture`，需用户手动授权。**敏感 App 会主动检测并拒绝**。
4. **OS 级签名权限**：厂商可后台静默、可读系统级数据。

### 一个关键结论

**系统级 agent 拿不到应用内数据。**

系统级权限能拿到的是**系统数据**（通知、位置、日历、短信、屏幕内容）和**模拟操作能力**，但拿不到 App 私有数据库。

厂商宣称的"2100 项系统能力""6000 项原子技能"是**系统 API 的暴露面**，不是 App 内部数据。

想真正"办事"，仍必须走 App 自己开放的 API/A2A 或被读屏——**这正是微信 A2A 与豆包读屏的分野**。苹果把这条边界写进了产品：Siri 只能看到开发者声明的 App Intents schema。

### 评测水位

**AndroidWorld**（116 任务，2024 原始基线最好 30.6%）【实】：

| 时间 | 系统 | 分数 |
|---|---|---|
| 2025-04 | UI-TARS-1.5 | 64.2 |
| 2025-08 | GUI-Owl-7B | 66.4 |
| 2025-08 | Mobile-Agent-v3 | 73.3 |
| 2025-12 | MAI-UI | 76.7 |
| 2026-09 | BlueLM-GUI（35B-A3B） | **84.9** |

其他：OSWorld — UI-TARS-1.5 42.5 / GUI-Owl-1.5 56.5；AndroidLab — MobileUse 44.2；MobileAgentBench — V-Droid 49%；MobileWorld — MAI-UI 41.7%。

**中文场景**：GUI-CEval（**小米 HyperAI 团队**，CVPR 2026，201 个 App、8222 题、四类真机）【实】。

- 最高总分 Qwen2.5-VL-72B **61.41**
- **Online Agent 最好仅 33.33%**，过半模型低于 20%
- Reflection 维度最高 **21.01%**

**最硬的一条曲线**（同上 Fig.7）：

> 3 步任务成功率 30–58% → 4–5 步 8–46% → 6 步以上 2–19% → **7 步以上近乎全崩，多数趋近 0**。

### 真实可用性（诚实评估）

**能用的**：单 App、短链路（≤5 步）、无支付、目标文案稳定的任务——搜索、导航、设置开关、批量点赞关注、表单填写、截图归档、跨 App 复制粘贴。

**不能用的**：跨 App 长链路、需登录态与验证码、支付与抢购、游戏内 UI（Unity/Unreal 渲染层对读屏不可见）、锁屏态。

**失败模式排序**（按实测频次）：① ADB/权限环境配置；② grounding 漂移（改版、开屏广告、弹窗）；③ 长程误差累积；④ 前台被占用；⑤ 被 App 风控识别；⑥ 人机验证；⑦ 不可逆副作用无回滚。

**宣传 vs 实测的落差是有据可查的**：某厂商发布会演示"一句话点四份汉堡"下面最高赞是"牛"，但**作者自己的结论是"目前还处于 1.0 阶段，要到明年这个时候才能知道是元年还是噱头"**【实】；官方社区有用户发帖"之前发布会上都可以用，我自己却点不了"，官方给的排查步骤包括"删除智慧决策数据后重启设备"【实】。

**延迟**：全云端方案约 **15.3 s/步**，设备-云闭环协同可降到 **3.9 s/步**。【博客侧核验 2026-12-04：MAI-UI 全文、blog、README 中查不到 15.3/3.9 s/步 这组数字（见 卷七/A1 §1.7），不要引用；可用的有出处数字是"云调用 −42.7%"">40% 任务全程端侧"】按 10–20 步算，一个任务 **40 秒到 5 分钟**——**这决定了它现在只能做"你愿意等"的事**。

## 对委托人的含义

1. **国内这块，"叙事"与"技术"是两个东西。** 发布会讲 100 步，论文讲 6 步崩塌。写报告时把两者分开标注，是本卷最大的信息增量。
2. **GUI agent 在中国的天花板由超级 App 决定，不由模型决定。** 模型分数从 64 涨到 85，微信一句"环境异常"就能归零。**这是海外卷里没有的结构性约束。**
3. **手机端不是"桌面 agent 缩小版"。** 三个不可约简的差异：观测不可靠（无 DOM）、动作不可逆（真花钱）、环境不可控（双周改版）。
4. **评测已局部饱和，但部署远未饱和。** AndroidWorld 84.9 已接近"刷完"，而 GUI-CEval 的真机在线只有 33%。**基准与部署之间 50 个点的鸿沟，是当前最值得写的一节。**【博客侧核验 2026-12-04】AndroidWorld 与 GUI-CEval 是不同任务集，不叫鸿沟，写成"两类任务的对比"。
5. **中国可能的终局是 A2A 而非 GUI。** 微信 A2A + 双重授权 + 小程序接入指引，已经给出了一条"有授权、可审计、可分成"的路径。**GUI 读屏在中国更像是过渡方案与兜底手段。**

## 引用

- 智谱：[腾讯云社区](https://cloud.tencent.com.cn/developer/article/2639570)｜[ai-agent-map](https://github.com/weijt606/ai-agent-map/blob/main/zh/agents/autoglm.md)｜[Open-AutoGLM](https://github.com/zai-org/Open-AutoGLM)
- 字节：[UI-TARS](https://github.com/bytedance/UI-TARS)｜[量子位](https://m.163.com/dy/article/KGBL3SFD0511DSSR.html)
- 豆包手机实测与封禁：[南方日报](https://epaper.nfnews.com/nfdaily/html/202512/12/content_10156464.html)｜[每日经济新闻](https://www.mrjjxw.com/articles/2026-01-22-15-17/4228950.html)
- 阿里：[GUI-Owl v3](https://arxiv.org/abs/2508.15144v2)｜[v3.5](https://arxiv.org/abs/2602.16855v1)｜[v2](https://arxiv.org/abs/2406.01014v1)｜[MAI-UI](https://arxiv.org/abs/2512.22047)
- 厂商 OS agent：[界面/DoNews 对比](https://www.jiemian.com/article/15327799.html)｜[QuestMobile](https://www.antutu.com/doc/137198)｜[vivo C114](https://www.c114.net.cn/industry/123903.html)
- 苹果：[Siri AI 开放](https://developer.apple.com/news/?id=gdk2umrf)
- 平台：[Dify](https://github.com/langgenius/dify)｜[ModelScope-Agent](https://github.com/modelscope/modelscope-agent)｜[扣子事件解读](https://www.cnblogs.com/know-data/p/23567492)
- 微信 A2A：[财联社](https://api3.cls.cn/share/article/2390370)｜[钛媒体](https://www.tmtpost.com/8020815.html)
- 评测：[AndroidWorld](https://arxiv.org/abs/2405.14573v5)｜[GUI-CEval](https://arxiv.org/abs/2603.15039v1)｜[MobileAgentBench](https://arxiv.org/abs/2406.08184v1)｜[AndroidLab](https://arxiv.org/abs/2410.24024v2)｜[MobileWorld](https://arxiv.org/abs/2512.19432v3)｜[V-Droid](https://arxiv.org/abs/2503.15937v5)
- 技术边界：[AccessibilityNodeInfo](https://developer.android.com/reference/android/view/accessibility/AccessibilityNodeInfo)｜[自定义 View 无障碍](https://developer.android.com/training/tv/accessibility/custom-views)
- 监管：[双重授权司法认可](https://www.bianews.com/news/details?id=245914)

**两点待核实**：① BlueLM-GUI 的机构署名（摘要未直给，按 BlueLM＝vivo 蓝心系列推断，建议查原文 affiliation）；② MAI-UI 76.7 与 BlueLM-GUI 84.9 之间是否存在未查到的中间 SOTA。
