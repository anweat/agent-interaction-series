# Agent 交互原理：从浏览器到物理世界

> 一个 agent 能把外部世界里的事做多远？取决于它在每一步拿到的反馈有多便宜、多可靠，又有多难伪造。

讲 LLM agent 怎样"做事"而不只是"读"的系列文章：从浏览器、代码执行、MCP 协议，到 GUI 与手机、人机协同、异步与时间，最后走到硬件控制和具身智能。共 23 篇（导读 + 14 篇理论篇 + 8 篇实践篇），分三季，时间口径截至 2026 年 12 月。

**本仓库跟着博客分阶段公开**：每发布一篇，就把这一篇的正文、配图和它第一次用到的调研笔记放进来。目前已公开 23/23 篇。

全系列由三条主线和三条延伸撑起来：

- **pⁿ**：端到端成功率约等于单步成功率的 n 次方。工程手段只有三种：提高 p、减少 n、把 n 切段。
- **信任阶梯**：agent 依赖的每一种反馈都会失效，对策是一级一级把信任挪到更难伪造的地方。
- **攻克顺序**：代码最先，客服其次，GUI 再后，物理世界最后。顺序由"判断做对了没有"的成本决定。
- 三条延伸：**物理世界**（判定必须发生在过程中）、**模型分工**（按验证成本分配模型角色）、**时间**（世界不会等 agent 想完）。

入口是 [导读](%E6%AD%A3%E6%96%87/%E7%AC%AC%E4%B8%80%E5%AD%A3/00-%E5%AF%BC%E8%AF%BB.md)，文末有按读者角色划分的阅读路线。

## 目录

文件名前缀就是发布顺序；正文里互相引用写作"第 N 篇"。

### 第一季：数字世界的主线

表示、判定、执行边界、状态与编排、协议。只讲数字世界，不依赖后两季。

| # | 类型 | 标题 | 平台 |
| --- | --- | --- | --- |
| 0 | 导读 | [Agent 怎么碰外部世界：系列导读](%E6%AD%A3%E6%96%87/%E7%AC%AC%E4%B8%80%E5%AD%A3/00-%E5%AF%BC%E8%AF%BB.md) | [掘金](https://juejin.cn/post/7715488465362272310) · [CSDN](https://blog.csdn.net/2501_94419964/article/details/171924722) |
| 1 | 理论篇 | [表示比模型重要：同一个模型，换一种看法](%E6%AD%A3%E6%96%87/%E7%AC%AC%E4%B8%80%E5%AD%A3/01-%E8%A1%A8%E7%A4%BA%E6%AF%94%E6%A8%A1%E5%9E%8B%E9%87%8D%E8%A6%81.md) | [掘金](https://juejin.cn/post/7715703804096282665) · [CSDN](https://blog.csdn.net/2501_94419964/article/details/171929871) |
| 2 | 实践篇 | [浏览器与 Web Agent：分数快追上人了，问题还在序列化器里](%E6%AD%A3%E6%96%87/%E7%AC%AC%E4%B8%80%E5%AD%A3/02-%E6%B5%8F%E8%A7%88%E5%99%A8%E4%B8%8EWebAgent.md) | [掘金](https://juejin.cn/post/7715759698444976171) · [CSDN](https://blog.csdn.net/2501_94419964/article/details/171959278) |
| 3 | 理论篇 | [先写判定器，再写 Agent](%E6%AD%A3%E6%96%87/%E7%AC%AC%E4%B8%80%E5%AD%A3/03-%E5%85%88%E5%86%99%E5%88%A4%E5%AE%9A%E5%99%A8.md) | [掘金](https://juejin.cn/post/7715488465363107894) · [CSDN](https://blog.csdn.net/2501_94419964/article/details/171959330) |
| 4 | 实践篇 | [自动化编排：从 cron 脚本到 durable agent 工作流](%E6%AD%A3%E6%96%87/%E7%AC%AC%E4%B8%80%E5%AD%A3/04-%E8%87%AA%E5%8A%A8%E5%8C%96%E7%BC%96%E6%8E%92.md) | [掘金](https://juejin.cn/post/7715746128235429922) · [CSDN](https://blog.csdn.net/2501_94419964/article/details/172028179) |
| 5 | 理论篇 | [安全只能写在执行层：注入治不好，只能让它够不着](%E6%AD%A3%E6%96%87/%E7%AC%AC%E4%B8%80%E5%AD%A3/05-%E5%AE%89%E5%85%A8%E5%8F%AA%E8%83%BD%E5%86%99%E5%9C%A8%E6%89%A7%E8%A1%8C%E5%B1%82.md) | [掘金](https://juejin.cn/post/7716179003086110758) · [CSDN](https://blog.csdn.net/2501_94419964/article/details/172028247) |
| 6 | 实践篇 | [代码执行通道与沙箱：最便宜的通道，也是爆炸半径最大的通道](%E6%AD%A3%E6%96%87/%E7%AC%AC%E4%B8%80%E5%AD%A3/06-%E4%BB%A3%E7%A0%81%E6%89%A7%E8%A1%8C%E9%80%9A%E9%81%93%E4%B8%8E%E6%B2%99%E7%AE%B1.md) | [掘金](https://juejin.cn/post/7716471871487033359) · [CSDN](https://blog.csdn.net/2501_94419964/article/details/172092060) |
| 7 | 理论篇 | [当 Agent 看不见真相：从"信观测"到"验声明"](%E6%AD%A3%E6%96%87/%E7%AC%AC%E4%B8%80%E5%AD%A3/07-%E5%BD%93Agent%E7%9C%8B%E4%B8%8D%E8%A7%81%E7%9C%9F%E7%9B%B8.md) | [掘金](https://juejin.cn/post/7716496227827859490) · [CSDN](https://blog.csdn.net/2501_94419964/article/details/172092172) |
| 8 | 实践篇 | [工具协议：MCP / A2A 与身份——协议收敛了，契约还在各家手里](%E6%AD%A3%E6%96%87/%E7%AC%AC%E4%B8%80%E5%AD%A3/08-%E5%B7%A5%E5%85%B7%E5%8D%8F%E8%AE%AEMCP%E4%B8%8EA2A.md) | [掘金](https://juejin.cn/post/7716940570916634658) · [CSDN](https://blog.csdn.net/2501_94419964/article/details/172156569) |

### 第二季：模型边界与二阶演化

单个模型的缺口、多模型分工、能力沉淀、GUI 与感知、人与时间、故障恢复、长期运维。

| # | 类型 | 标题 | 平台 |
| --- | --- | --- | --- |
| 9 | 理论篇 | [模型本身：哪些该等，哪些自己动手](%E6%AD%A3%E6%96%87/%E7%AC%AC%E4%BA%8C%E5%AD%A3/09-%E6%A8%A1%E5%9E%8B%E6%9C%AC%E8%BA%AB.md) | [掘金](https://juejin.cn/post/7716940570921467939) · [CSDN](https://blog.csdn.net/2501_94419964/article/details/172156634) |
| 10 | 理论篇 | [模型分工：按验证成本分配模型角色](%E6%AD%A3%E6%96%87/%E7%AC%AC%E4%BA%8C%E5%AD%A3/10-%E6%A8%A1%E5%9E%8B%E5%88%86%E5%B7%A5.md) | [掘金](https://juejin.cn/post/7717557579811569698) · [CSDN](https://blog.csdn.net/2501_94419964/article/details/172222875) |
| 11 | 理论篇 | [技能是负债：L4 能力层只长在判定器够得着的地方](%E6%AD%A3%E6%96%87/%E7%AC%AC%E4%BA%8C%E5%AD%A3/11-%E6%8A%80%E8%83%BD%E6%98%AF%E8%B4%9F%E5%80%BA.md) | [掘金](https://juejin.cn/post/7717557579811602466) · [CSDN](https://blog.csdn.net/2501_94419964/article/details/172292806) |
| 12 | 实践篇 | [GUI 与手机 Agent：最通用的通道，也是最后才该用的通道](%E6%AD%A3%E6%96%87/%E7%AC%AC%E4%BA%8C%E5%AD%A3/12-GUI%E4%B8%8E%E6%89%8B%E6%9C%BAAgent.md) | [掘金](https://juejin.cn/post/7717510104397103138) · [CSDN](https://blog.csdn.net/2501_94419964/article/details/172351123) |
| 13 | 实践篇 | [感知与信息获取：找到了，不等于读对了](%E6%AD%A3%E6%96%87/%E7%AC%AC%E4%BA%8C%E5%AD%A3/13-%E6%84%9F%E7%9F%A5%E4%B8%8E%E4%BF%A1%E6%81%AF%E8%8E%B7%E5%8F%96.md) | [掘金](https://juejin.cn/post/7717572795619803151) · [CSDN](https://blog.csdn.net/2501_94419964/article/details/172408670) |
| 14 | 理论篇 | [控制权转移：人机协同不是一个确认框](%E6%AD%A3%E6%96%87/%E7%AC%AC%E4%BA%8C%E5%AD%A3/14-%E6%8E%A7%E5%88%B6%E6%9D%83%E8%BD%AC%E7%A7%BB.md) | [掘金](https://juejin.cn/post/7717900009580789775) · [CSDN](https://blog.csdn.net/2501_94419964/article/details/172473265) |
| 15 | 理论篇 | [世界不会等你：异步与时间](%E6%AD%A3%E6%96%87/%E7%AC%AC%E4%BA%8C%E5%AD%A3/15-%E4%B8%96%E7%95%8C%E4%B8%8D%E4%BC%9A%E7%AD%89%E4%BD%A0.md) | [掘金](https://juejin.cn/post/7717959698640633856) · [CSDN](https://blog.csdn.net/2501_94419964/article/details/172536642) |
| 16 | 理论篇 | [从归因到恢复：先问能退到哪里，再问错在哪一步](%E6%AD%A3%E6%96%87/%E7%AC%AC%E4%BA%8C%E5%AD%A3/16-%E4%BB%8E%E5%BD%92%E5%9B%A0%E5%88%B0%E6%81%A2%E5%A4%8D.md) | [掘金](https://juejin.cn/post/7718256904187117578) · [CSDN](https://blog.csdn.net/2501_94419964/article/details/172612034) |
| 17 | 理论篇 | [二阶问题：该自动化什么，环境会怎样反应，系统怎么活得久](%E6%AD%A3%E6%96%87/%E7%AC%AC%E4%BA%8C%E5%AD%A3/17-%E4%BA%8C%E9%98%B6%E9%97%AE%E9%A2%98.md) | [掘金](https://juejin.cn/post/7718256904187985930) · [CSDN](https://blog.csdn.net/2501_94419964/article/details/172663713) |

### 第三季：物理世界

从离散设备控制、信号到语义，到过程内判定和物理数据，再到连续的具身实践。

| # | 类型 | 标题 | 平台 |
| --- | --- | --- | --- |
| 18 | 实践篇 | [硬件控制：从工具调用到可认证外壳](%E6%AD%A3%E6%96%87/%E7%AC%AC%E4%B8%89%E5%AD%A3/18-%E7%A1%AC%E4%BB%B6%E6%8E%A7%E5%88%B6.md) | [掘金](https://juejin.cn/post/7718365486011039795) · [CSDN](https://blog.csdn.net/2501_94419964/article/details/172744921) |
| 19 | 理论篇 | [从信号到语义：LLM 该从哪一级接手](%E6%AD%A3%E6%96%87/%E7%AC%AC%E4%B8%89%E5%AD%A3/19-%E4%BB%8E%E4%BF%A1%E5%8F%B7%E5%88%B0%E8%AF%AD%E4%B9%89.md) | [掘金](https://juejin.cn/post/7718754917671223346) · [CSDN](https://blog.csdn.net/2501_94419964/article/details/172777277) |
| 20 | 理论篇 | [物理世界：判定必须发生在过程中](%E6%AD%A3%E6%96%87/%E7%AC%AC%E4%B8%89%E5%AD%A3/20-%E7%89%A9%E7%90%86%E4%B8%96%E7%95%8C.md) | [掘金](https://juejin.cn/post/7719047826730762267) · [CSDN](https://blog.csdn.net/2501_94419964/article/details/172823775) |
| 21 | 理论篇 | [物理数据从哪来：节拍时间不是带宽](%E6%AD%A3%E6%96%87/%E7%AC%AC%E4%B8%89%E5%AD%A3/21-%E7%89%A9%E7%90%86%E6%95%B0%E6%8D%AE%E4%BB%8E%E5%93%AA%E6%9D%A5.md) | [掘金](https://juejin.cn/post/7719071801003114546) · [CSDN](https://blog.csdn.net/2501_94419964/article/details/172874461) |
| 22 | 实践篇 | [具身智能 2026：从过程内判定到 3,000 元入门栈](%E6%AD%A3%E6%96%87/%E7%AC%AC%E4%B8%89%E5%AD%A3/22-%E5%85%B7%E8%BA%AB%E5%85%A5%E9%97%A8.md) | [掘金](https://juejin.cn/post/7719427367621836809) · [CSDN](https://blog.csdn.net/2501_94419964/article/details/172923282) |

## 仓库结构

```
正文/第一季  第二季  第三季   已公开的正文（Markdown），按季分目录
正文/assets/                 已公开篇目用到的数据图（PNG + SVG 源文件）
research/                    写作时的调研笔记，随对应篇目分批公开
scripts/generate_charts.py   生成数据图的脚本（需要 matplotlib）
```

`research/` 是正文的素材库，篇幅和口径都比正文粗；调研笔记之间的交叉链接，指向还没公开的文件时会暂时打不开。标了【博客侧核验】的地方，是写正文时回头核对原文后留下的更正，正文以更正后的口径为准。

## 勘误

数字的出处写在正文数字旁边。发现错误欢迎提 issue，勘误直接改在正文里。

## 许可

| 范围 | 许可 |
| --- | --- |
| 正文 `正文/`（含配图 `正文/assets/`）、调研 `research/` | [CC BY-NC-SA 4.0](LICENSE) |
| 代码 `scripts/` | [MIT](LICENSE-CODE) |

文中引用的论文、项目和数据，版权归各自作者。
