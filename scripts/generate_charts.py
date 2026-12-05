# -*- coding: utf-8 -*-
"""全系列数据图：输出到 正文/assets/（PNG 2x + SVG）。

运行：python scripts/generate_charts.py  （需要 matplotlib）
所有数字都取自正文，改正文数字时同步改这里。
"""
import math
import os
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyArrowPatch, Rectangle

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "正文" / "assets"
OUT.mkdir(parents=True, exist_ok=True)

# ---------- 字体与色板 ----------
for cand in [
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
    "/System/Library/Fonts/STHeiti Medium.ttc",
]:
    if os.path.exists(cand):
        font_manager.fontManager.addfont(cand)
FONT = [f.name for f in font_manager.fontManager.ttflist
        if f.name in ("PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Heiti SC", "STHeiti")]
plt.rcParams["font.sans-serif"] = (FONT[:1] or []) + ["DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["svg.fonttype"] = "none"

NAVY, GREEN, RED, ORANGE = "#2B3A4A", "#1B8A6B", "#D9534F", "#E67E22"
BG, GRID, NOTE = "#F4F6F8", "#CBD5E1", "#64748B"


def style(ax):
    ax.grid(True, color=GRID, lw=0.6, alpha=0.7)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(NAVY)
    ax.tick_params(colors=NAVY, labelsize=10)


def finish(fig, name, title, note):
    fig.suptitle(title, x=0.02, ha="left", fontsize=14, fontweight="bold", color=NAVY)
    fig.text(0.98, 0.012, note, ha="right", va="bottom", fontsize=8.5, color=NOTE)
    fig.savefig(OUT / f"{name}.png", dpi=220, facecolor="white")
    fig.savefig(OUT / f"{name}.svg", facecolor="white")
    plt.close(fig)
    print("wrote", name)


# ---------- 00 导读：信任阶梯 ----------
def trust_ladder():
    rows = [
        ("0", "模型自己", "没有外部反馈时，自我纠错没用", "接外部反馈，模型缺口用装置补", "第 9 篇"),
        ("1", "直接观测到的东西", "读错、看漏", "先修表示：序列化、裁剪、给元素 id", "第 1、2 篇"),
        ("2", "读进来的内容", "数据被当成指令执行；污染结论", "安全写在执行层，读和做分会话", "第 5、6、11、13 篇"),
        ("3", "判定器", "便宜的判定器不可靠，会被钻空子", "判定器先于 agent，被评者不能改写", "第 3、10、16 篇"),
        ("4", "别人给的凭证和记录", "被伪造；随口一句\"可以了\"当授权", "验证溯源和凭证，不信自述", "第 7、8、15 篇"),
        ("5", "人和组织", "人不上报；审批只剩一个按钮", "按判据定自动化等级，管激励", "第 14、17 篇"),
    ]
    fig, ax = plt.subplots(figsize=(10, 6.2))
    fig.subplots_adjust(left=0.02, right=0.98, top=0.9, bottom=0.07)
    ax.set_xlim(0, 10)
    ax.set_ylim(-0.2, 6.55)
    ax.axis("off")
    step_w, step_h = 1.0, 1.0
    for i, (lv, name, fail, fix, arts) in enumerate(rows):
        x0, y0 = 0.15 + i * 0.32, i * step_h * 1.0
        ax.add_patch(Rectangle((x0, y0 + 0.08), 3.0, 0.84, fc=BG, ec=NAVY, lw=1.0))
        ax.text(x0 + 0.15, y0 + 0.5, lv, fontsize=20, fontweight="bold", color=NAVY, va="center")
        ax.text(x0 + 0.6, y0 + 0.5, name, fontsize=12, fontweight="bold", color=NAVY, va="center")
        ax.text(x0 + 3.2, y0 + 0.68, "失效：" + fail, fontsize=10, color=RED, va="center")
        ax.text(x0 + 3.2, y0 + 0.32, "对策：" + fix + "  （" + arts + "）", fontsize=10, color=GREEN, va="center")
    arr = FancyArrowPatch((9.55, 0.2), (9.55, 6.0), arrowstyle="-|>", mutation_scale=22, lw=2.4, color=GREEN)
    ax.add_patch(arr)
    ax.text(9.35, 3.1, "把信任挪到更难伪造的地方", rotation=90, fontsize=11.5, color=GREEN,
            fontweight="bold", va="center", ha="center")
    ax.text(0.15, 6.2, "第三季把阶梯搬进物理世界：最难伪造的是物理本身，断了电，臂就停。",
            fontsize=10, color=NAVY)
    finish(fig, "00-trust-ladder", "信任阶梯：agent 依赖的每一种反馈，都有自己的失效方式",
           "层次与失效取自导读；对策与篇号取自第 8、17 篇的季末小结和第二季新增各篇")


# ---------- 第 1 篇：pⁿ ----------
def pn_decay():
    fig, ax = plt.subplots(figsize=(8, 4.6))
    fig.subplots_adjust(left=0.1, right=0.97, top=0.86, bottom=0.15)
    n = list(range(1, 51))
    for p, c, lab in [(0.90, RED, "p = 90%"), (0.95, ORANGE, "p = 95%"), (0.99, GREEN, "p = 99%")]:
        ax.plot(n, [100 * p ** k for k in n], color=c, lw=2.2, label=lab)
    y95, y99 = 100 * 0.95 ** 50, 100 * 0.99 ** 50
    ax.scatter([50, 50], [y95, y99], color=[ORANGE, GREEN], zorder=5, s=36)
    ax.annotate(f"单步 95%，50 步只剩 {y95:.1f}%", (50, y95), (31, 22), fontsize=10, color=ORANGE,
                arrowprops=dict(arrowstyle="->", color=ORANGE))
    ax.annotate(f"单步 99%，50 步还有 {y99:.1f}%", (50, y99), (30, 78), fontsize=10, color=GREEN,
                arrowprops=dict(arrowstyle="->", color=GREEN))
    ax.set_xlabel("步数 n", color=NAVY)
    ax.set_ylabel("端到端成功率 pⁿ（%）", color=NAVY)
    ax.set_xlim(1, 52)
    ax.set_ylim(0, 102)
    ax.legend(frameon=False, loc="upper right", fontsize=10)
    style(ax)
    finish(fig, "t1-pn-decay", "pⁿ：单步成功率的一点差距，在长任务上被指数放大",
           "假设各步独立、p 不变；真实任务里错误会传播、后段 p 会下降，衰减更快")


# ---------- 第 7 篇：/compact ----------
def compact():
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4.9), gridspec_kw=dict(width_ratios=[1, 1.5]))
    fig.subplots_adjust(left=0.07, right=0.98, top=0.8, bottom=0.22, wspace=0.25)
    xs = ["压缩前", "1 轮后", "5 轮后"]
    ys = [100, 53, 10]
    a.plot(xs, ys, color=RED, lw=2.4, marker="o")
    for x, y in zip(xs, ys):
        a.text(x, y + 5, f"{y}%", ha="center", color=RED, fontsize=11, fontweight="bold")
    a.set_ylim(0, 115)
    a.set_xlim(-0.3, 2.3)
    a.set_ylabel("安全规则和流程命令的保留率（%）", color=NAVY)
    a.set_title("明令\"逐字保留\"，也没保住", color=NAVY, fontsize=11.5)
    style(a)

    cats = ["完整\n上下文", "压缩一轮\n汇总", "压缩一轮\n最差两个\n模型", "约束在\n摘要里\n保住了", "约束被\n摘要丢掉", "约束外置\n每轮\n重注入"]
    vals = [0, 30, 59, 0, 38, 0]
    cols = [GREEN, ORANGE, RED, GREEN, RED, GREEN]
    bars = b.bar(range(len(cats)), vals, color=cols, width=0.62)
    for i, v in enumerate(vals):
        b.text(i, v + 1.5, f"{v}%", ha="center", color=cols[i], fontsize=11, fontweight="bold")
    b.set_xticks(range(len(cats)))
    b.set_xticklabels(cats, fontsize=9)
    b.set_ylim(0, 70)
    b.set_ylabel("违规工具调用率（%）", color=NAVY)
    b.set_title("丢的是约束，后果是违规（重注入约 47 token）", color=NAVY, fontsize=11.5)
    style(b)
    b.grid(axis="x", visible=False)
    fig.text(0.07, 0.86, "左：Zerhoudi 等，Claude Code /compact（Sonnet 4.6）", fontsize=9, color=NOTE)
    fig.text(0.52, 0.86, "右：Chen，7 个模型族、1,323 个 episode，论文自建基准", fontsize=9, color=NOTE)
    finish(fig, "t5-compact", "记忆压缩：约束会被流畅地忘掉",
           "两项独立研究，指标不同，不可合并读；来源 arXiv 2608.22752、2606.22528")


# ---------- 第 9 篇：H = ln s / ln p ----------
def horizon():
    fig, ax = plt.subplots(figsize=(8, 4.6))
    fig.subplots_adjust(left=0.1, right=0.97, top=0.86, bottom=0.15)
    ps = [0.95 + i * 0.0001 for i in range(0, 491)]
    hs = [math.log(0.5) / math.log(p) for p in ps]
    ax.plot([100 * p for p in ps], hs, color=NAVY, lw=2.2)
    for p, c in [(0.99, ORANGE), (0.995, ORANGE), (0.999, GREEN)]:
        h = math.log(0.5) / math.log(p)
        ax.scatter([100 * p], [h], color=c, zorder=5, s=40)
        ax.annotate(f"{100*p:g}% → 约 {h:.0f} 步", (100 * p, h), (100 * p - 2.3, h + 70 if p < 0.999 else h - 40),
                    fontsize=10, color=c, arrowprops=dict(arrowstyle="->", color=c))
    ax.text(95.3, 520, "从 99% 到 99.9%：\n单步只涨 0.9 个点，\n能做的步数涨了约 10 倍", fontsize=11.5, color=GREEN, fontweight="bold")
    ax.set_xlabel("单步正确率 p（%）", color=NAVY)
    ax.set_ylabel("成功率不低于 50% 时能做的步数 H", color=NAVY)
    ax.set_xlim(95, 100)
    ax.set_ylim(0, 760)
    style(ax)
    finish(fig, "t6-horizon", "能力是平滑的，后果是陡峭的：H ≈ ln s / ln p（s = 50%）",
           "假设每步 p 相同、彼此独立、不允许中途纠错；Sinha 等，ICLR 2026")


# ---------- 第 10 篇：步级路由准确率 ----------
def routing():
    fig, ax = plt.subplots(figsize=(8, 4.6))
    fig.subplots_adjust(left=0.1, right=0.97, top=0.86, bottom=0.15)
    R = 0.95
    n = list(range(1, 51))
    for eps, c, lw in [(0.2, NOTE, 1.6), (0.3, NAVY, 2.6), (0.5, ORANGE, 1.6)]:
        q = [100 * (1 - (1 - R ** (1 / k)) / eps) for k in n]
        ax.plot(n, q, color=c, lw=lw, label=f"ε = {eps}")
    ax.axhline(84.6, color=RED, ls="--", lw=1.6)
    ax.text(30, 85.4, "AgentRouter 的步级路由准确率 84.6%", color=RED, fontsize=10)
    q20 = 100 * (1 - (1 - R ** (1 / 20)) / 0.3)
    ax.scatter([20], [q20], color=NAVY, zorder=5, s=36)
    ax.annotate(f"n = 20、ε = 0.3：需要 {q20:.1f}%", (20, q20), (22, 96.2), fontsize=10, color=NAVY,
                arrowprops=dict(arrowstyle="->", color=NAVY))
    ax.annotate("", (20, 84.6), (20, q20), arrowprops=dict(arrowstyle="<->", color=RED, lw=1.4))
    ax.text(14.2, 91.5, f"差 {q20-84.6:.1f} 个点", color=RED, fontsize=10, fontweight="bold")
    ax.set_xlabel("任务步数 n", color=NAVY)
    ax.set_ylabel("需要的步级路由准确率 q（%）", color=NAVY)
    ax.set_xlim(1, 50)
    ax.set_ylim(75, 100.5)
    ax.legend(frameon=False, loc="lower left", fontsize=10)
    style(ax)
    finish(fig, "t7-routing", "多步任务里，路由要准到什么程度（只允许 5% 的端到端损失）",
           "1 − q ≤ (1 − R^(1/n)) / ε，R = 0.95；每步独立、误判即按 ε 失败的简化推导。"
           "论文实测保住 97.3%，靠误判多为\"给多了\"和事后重跑 <4%")


# ---------- 第 12 篇：GUI-CEval 步数 ----------
def guiceval():
    fig, ax = plt.subplots(figsize=(8, 4.6))
    fig.subplots_adjust(left=0.1, right=0.97, top=0.86, bottom=0.15)
    cats = ["3 步", "4–5 步", "6 步以上", "7 步以上"]
    lo = [30, 8, 2, 0]
    hi = [58, 46, 19, 3]
    cols = [ORANGE, ORANGE, RED, RED]
    for i in range(3):
        ax.bar(i, hi[i] - lo[i], bottom=lo[i], color=cols[i], width=0.5, alpha=0.9)
        ax.text(i, hi[i] + 1.5, f"{lo[i]}%–{hi[i]}%", ha="center", fontsize=11, color=cols[i], fontweight="bold")
    ax.bar(3, 3, bottom=0, color=RED, width=0.5, alpha=0.35, hatch="//", edgecolor=RED)
    ax.text(3, 5, "多数模型\n趋近于 0", ha="center", fontsize=10.5, color=RED, fontweight="bold")
    ax.set_xticks(range(4))
    ax.set_xticklabels(cats, fontsize=11)
    ax.set_ylabel("各模型在线执行成功率的范围（%）", color=NAVY)
    ax.set_ylim(0, 70)
    style(ax)
    ax.grid(axis="x", visible=False)
    finish(fig, "p2-guiceval-steps", "中文真机上的 pⁿ：步数一多，手机 agent 就塌",
           "来源：GUI-CEval（CVPR 2026），201 个 App、四类真机设备；7 步以上为论文定性描述，柱高仅示意")


# ---------- 第 18 篇：时间尺度 ----------
def timescales():
    fig, ax = plt.subplots(figsize=(9, 4.6))
    fig.subplots_adjust(left=0.24, right=0.97, top=0.86, bottom=0.16)
    rows = [
        ("微秒级：独立安全通道\nEtherCAT 周期 50–250 µs", 50e-6, 250e-6, GREEN, False),
        ("毫秒级：固定周期控制\nPROFINET RT 1–10 ms", 1e-3, 10e-3, GREEN, False),
        ("百毫秒级：行为树 / 状态机仲裁", 0.1, 1.0, NAVY, True),
        ("秒级：大模型推理\n带工具调用更长", 1.0, 10.0, RED, True),
    ]
    for i, (lab, a, b, c, approx) in enumerate(rows):
        ax.barh(i, b - a, left=a, height=0.5, color=c, alpha=0.45 if approx else 0.9,
                hatch="//" if approx else None, edgecolor=c)
    ax.set_xscale("log")
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows], fontsize=10)
    ax.set_xlim(1e-5, 30)
    ax.set_ylim(-0.5, 3.6)
    ticks = [1e-5, 1e-4, 1e-3, 1e-2, 1e-1, 1, 10]
    ax.set_xticks(ticks)
    ax.set_xticklabels(["10 µs", "100 µs", "1 ms", "10 ms", "100 ms", "1 s", "10 s"])
    ax.annotate("", (3.0, 2.5), (3e-4, 2.5), arrowprops=dict(arrowstyle="<->", color=RED, lw=1.6))
    ax.text(1.2e-4, 2.6, "伺服环要毫秒以下的确定性，大模型一次推理是秒级：\n差三到五个数量级，优化弥合不了，只能分层",
            color=RED, fontsize=10, fontweight="bold", va="bottom")
    ax.set_xlabel("周期 / 一次决策的耗时（对数轴）", color=NAVY)
    style(ax)
    finish(fig, "p6a-timescales", "为什么大模型进不了伺服环",
           "实心条：实测汇总（promwad，2026）；斜纹条：正文给的量级，仅示意")


# ---------- 第 20 篇：时间预算 ----------
def ftti():
    fig, (a, b) = plt.subplots(2, 1, figsize=(9.5, 6.4), gridspec_kw=dict(height_ratios=[1.35, 1]))
    fig.subplots_adjust(left=0.2, right=0.97, top=0.87, bottom=0.1, hspace=0.75)
    segs = [("光幕", 11, 11), ("输入滤波", 4, 10), ("安全 PLC", 15, 40), ("无线安全通信", 30, 39),
            ("控制器接收", 5, 20), ("机械停止到站稳", 300, 1000)]
    cols = [NAVY, NAVY, NAVY, NAVY, NAVY, RED]
    for row, idx in [(1, 1), (0, 2)]:
        left = 0
        for (lab, lo, hi), c in zip(segs, cols):
            v = (lo, hi)[idx - 1]
            a.barh(row, v, left=left, color=c, alpha=0.9 if c == RED else 0.55, edgecolor="white", height=0.55)
            left += v
        a.text(left + 15, row, f"合计约 {left:,} ms", va="center", fontsize=10, color=NAVY)
    a.text(5, 1.45, "灰色：前五项电子链路，合计 65–120 ms", fontsize=9.5, color=NAVY)
    a.set_ylim(-0.5, 1.75)
    a.text(420, 0.42, "机械停止 0.3–1.0 s：压倒前面所有项", fontsize=10, color=RED, fontweight="bold")
    a.set_yticks([1, 0])
    a.set_yticklabels(["人形机器人停机\n（各项取下限）", "人形机器人停机\n（各项取上限）"], fontsize=9.5)
    a.set_xlim(0, 1400)
    a.set_xlabel("ms", color=NAVY)
    a.set_title("物理世界：判定之前，预算已经被物理链路吃掉了", color=NAVY, fontsize=11.5, loc="left")
    style(a)

    items = [("沙箱回滚\n（DeltaBox）", 1.86, GREEN), ("GPT-4o 单次视觉调用\n（ZeST）", 1800, ORANGE),
             ("带推理的视频问答\n（Sentinel）", 14000, ORANGE)]
    for i, (lab, v, c) in enumerate(items):
        b.barh(2 - i, v, color=c, height=0.55)
        b.text(v * 1.25, 2 - i, f"{v:,} ms" if v >= 10 else f"{v} ms", va="center", fontsize=10, color=c, fontweight="bold")
    b.set_xscale("log")
    b.set_xlim(0.5, 2e5)
    b.set_xticks([1, 10, 100, 1e3, 1e4, 1e5])
    b.set_xticklabels(["1 ms", "10 ms", "100 ms", "1 s", "10 s", "100 s"])
    b.set_yticks([2, 1, 0])
    b.set_yticklabels([x[0] for x in items], fontsize=9.5)
    b.set_xlabel("对数轴", color=NAVY)
    b.set_title("数字世界：审查慢 10³ 倍也没关系，因为撤销只要毫秒", color=NAVY, fontsize=11.5, loc="left")
    style(b)
    finish(fig, "t3-budget", "\"快执行、慢审查\"的前提是撤销便宜，不是审查快",
           "上：Ding 等（Siemens，arXiv 2608.02809，Table III）；下：DeltaBox、ZeST、Sentinel，"
           "多为预印本自报")


# ---------- 第 22 篇：Wilson 区间 ----------
def wilson_ci():
    def wilson(k, n, z=1.96):
        p = k / n
        d = 1 + z * z / n
        c = p + z * z / (2 * n)
        m = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
        return (c - m) / d, (c + m) / d

    fig, ax = plt.subplots(figsize=(8, 4.2))
    fig.subplots_adjust(left=0.2, right=0.97, top=0.85, bottom=0.17)
    rows = [(9, 10, RED, "不可判定：和 60% 分不开"), (17, 20, ORANGE, "勉强：够做排序"), (73, 100, GREEN, "可用：能报成功率")]
    for i, (k, n, c, msg) in enumerate(rows):
        lo, hi = wilson(k, n)
        y = 2 - i
        ax.plot([100 * lo, 100 * hi], [y, y], color=c, lw=6, solid_capstyle="butt", alpha=0.85)
        ax.scatter([100 * k / n], [y], color="white", edgecolor=c, s=70, zorder=5, lw=2)
        ax.text(100 * hi + 1, y + 0.12, f"[{100*lo:.1f}%, {100*hi:.1f}%]", fontsize=10, color=c, fontweight="bold")
        ax.text(100 * hi + 1, y - 0.22, msg, fontsize=9.5, color=c)
    ax.set_yticks([2, 1, 0])
    ax.set_yticklabels([f"{k}/{n} 次成功" for k, n, *_ in rows], fontsize=10.5)
    ax.set_xlim(40, 125)
    ax.set_xticks(range(40, 101, 10))
    ax.set_ylim(-0.6, 2.6)
    ax.set_xlabel("真实成功率的 95% 置信区间（%）；圆点是点估计", color=NAVY)
    style(ax)
    finish(fig, "p6b-wilson", "10 次 trial 测到的主要是噪声",
           "Wilson 95% 区间，z = 1.96；LeRobot v0.7.0 起评测输出直接给这个区间")


if __name__ == "__main__":
    trust_ladder()
    pn_decay()
    compact()
    horizon()
    routing()
    guiceval()
    timescales()
    ftti()
    wilson_ci()
