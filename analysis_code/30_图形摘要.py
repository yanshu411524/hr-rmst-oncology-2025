#!/usr/bin/env python3
# 30_图形摘要.py —— Graphical Abstract（Elsevier 2.5:1 横向，1328x531 px 起）
# 数据来源：05_重分析/结果_最终.csv
# 输出：Journal of Clinical Epidemiology/Graphical Abstract.{pdf,png}
# 配色沿用正文图：蓝 #2E75B6（主/OS），红 #C0392B（非OS/参考），灰 #7F7F7F

import csv
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FixedFormatter

plt.rcParams.update({"font.family": "Times New Roman"})
HERE = "/Volumes/My PSSD/肿瘤RCT的HR与RMST_顶刊更新"
OUT = os.path.join(HERE, "Journal of Clinical Epidemiology")
os.makedirs(OUT, exist_ok=True)

BLUE = "#2E75B6"
RED = "#C0392B"
GREY = "#7F7F7F"
INK = "#1A1A1A"

res = list(csv.DictReader(open(os.path.join(HERE, "05_重分析", "结果_131权威.csv"), encoding="utf-8-sig")))
def get(analysis, subgroup):
    for r in res:
        if r["analysis"] == analysis and r["subgroup"] == subgroup:
            return r
    raise KeyError((analysis, subgroup))

def f(v):
    try:
        return float(v)
    except Exception:
        return None

overall = get("Primary (131)", "Overall")
osrow = get("Primary (131)", "Overall survival")
nonos = get("Primary (131)", "Non-overall survival")
calib = get("Calibration (2014 H2)", "Overall")

fig = plt.figure(figsize=(13.0, 5.2), dpi=300)
outer = fig.add_gridspec(1, 3, width_ratios=[1.0, 1.55, 1.2], wspace=0.10,
                         left=0.015, right=0.985, top=0.79, bottom=0.06)

# ============ 左栏：研究设计 ============
axL = fig.add_subplot(outer[0, 0])
axL.set_xlim(0, 1); axL.set_ylim(0, 1); axL.axis("off")
axL.text(0.0, 0.98, "Study design", fontsize=16, fontweight="bold", color=INK, va="top")
steps = [
    ("7 journals", "NEJM, Lancet, JAMA, BMJ, JCO,\nLancet Oncol, JAMA Oncol"),
    ("2015\u20132025", "phase 3 oncology\nrandomised trials"),
    ("131 trials", "KM curves digitised; IPD\nreconstructed (Guyot)"),
    ("5% rule", "150/158 reconstructed HRs\nwithin 5% of published"),
]
y = 0.80
for head, sub in steps:
    axL.plot([0.0, 0.045], [y, y], color=BLUE, linewidth=3.0, solid_capstyle="round")
    axL.text(0.075, y, head, fontsize=13.5, fontweight="bold", color=BLUE, va="center")
    axL.text(0.075, y - 0.10, sub, fontsize=9.2, color="#444444", va="center", linespacing=1.3)
    if y > 0.28:
        axL.plot([0.0225, 0.0225], [y - 0.01, y - 0.125], color="#C9C9C9", linewidth=1.4)
    y -= 0.175

# ============ 中栏：核心森林图（文本轴 + 图轴） ============
gsM = outer[0, 1].subgridspec(1, 2, width_ratios=[1.15, 1.35], wspace=0.03)
axT = fig.add_subplot(gsM[0, 0])
axF = fig.add_subplot(gsM[0, 1])
rows = [
    ("Overall (131)", overall, True, False),
    ("Overall survival (53)", osrow, False, False),
    ("Non\u2013overall survival (78)", nonos, False, True),
    ("2014 calibration (25)", calib, False, False),
]
ys = [3.0, 2.0, 1.0, 0.0]
axT.set_xlim(0, 1); axT.set_ylim(-0.6, 3.6); axT.axis("off")
axF.set_ylim(-0.6, 3.6); axF.set_xlim(0.96, 1.24)
axT.text(0.0, 3.32, "Subgroup", fontsize=11, fontweight="bold", va="center")
axT.text(0.98, 3.32, "Ratio (95% CI)", fontsize=11, fontweight="bold", va="center", ha="right")
for (label, r, is_overall, is_nonos), y in zip(rows, ys):
    est, lo, hi = f(r["est"]), f(r["lo"]), f(r["hi"])
    color = RED if is_nonos else (BLUE if is_overall else GREY)
    axT.text(0.0, y, label, fontsize=11.5, va="center",
             fontweight="bold" if is_overall else "normal", color=INK)
    axT.text(0.98, y, f"{est:.2f} ({lo:.2f}\u2013{hi:.2f})", fontsize=10.2,
             va="center", ha="right", color=INK)
    axF.plot([lo, hi], [y, y], color=color, linewidth=2.8, zorder=3)
    axF.plot(est, y, marker="D" if is_overall else "s", markersize=8.5,
             color=color, markeredgecolor="white", markeredgewidth=0.7, zorder=4)
axF.axvline(1.0, color="black", linewidth=1.3, zorder=2)
axF.axvline(1.11, color=RED, linewidth=1.1, linestyle="--", zorder=2)
axF.text(1.11, 3.52, "Trinquart 2016\n= 1.11", color=RED, fontsize=9.0,
         ha="center", va="bottom", style="italic", linespacing=1.2)
axF.xaxis.set_major_locator(FixedLocator([1.0, 1.05, 1.1, 1.15, 1.2]))
axF.xaxis.set_major_formatter(FixedFormatter(["1.0", "1.05", "1.1", "1.15", "1.2"]))
axF.tick_params(axis="x", labelsize=9.5, pad=2)
axF.set_yticks([])
axF.set_xlabel("HR / RMST ratio  (>1 = HR more optimistic)", fontsize=10.5, labelpad=3, color="#333333")
axF.spines["top"].set_visible(False)
axF.spines["right"].set_visible(False)
axF.spines["left"].set_visible(False)
axF.grid(axis="y", linestyle=":", color="#D9D9D9", linewidth=0.6, zorder=1)

# ============ 右栏：关键发现 ============
axR = fig.add_subplot(outer[0, 2])
axR.set_xlim(0, 1); axR.set_ylim(0, 1); axR.axis("off")
axR.text(0.0, 0.98, "Key findings", fontsize=16, fontweight="bold", color=INK, va="top")

axR.text(0.0, 0.80, "1.10\u00d7", fontsize=31, fontweight="bold", color=BLUE, va="top")
axR.text(0.0, 0.685, "HR further from the null than the\nRMST ratio (95% CI 1.07\u20131.13)",
         fontsize=10.2, color=INK, va="top", linespacing=1.35)

axR.plot([0.0, 0.035], [0.48, 0.48], color=RED, linewidth=3.2, solid_capstyle="round")
axR.text(0.055, 0.48, "Gap concentrated in non\u2013overall-\nsurvival endpoints",
         fontsize=11, fontweight="bold", color=INK, va="center", linespacing=1.3)
axR.text(0.055, 0.35, "OS 1.06  vs  non-OS 1.14\ninteraction P = 0.042",
         fontsize=9.8, color="#444444", va="top", linespacing=1.4)

axR.plot([0.0, 0.035], [0.15, 0.15], color=GREY, linewidth=3.2, solid_capstyle="round")
axR.text(0.055, 0.15, "Immunotherapy raised nonproportional\nhazards (56.5% vs 15.7%) without\nwidening the gap (1.07 vs 1.11)",
         fontsize=9.2, color="#444444", va="center", linespacing=1.35)

# ============ 顶部标题 ============
fig.text(0.015, 0.955,
         "Hazard ratios remain more optimistic than RMST ratios in oncology randomised trials (2015\u20132025)",
         fontsize=17, fontweight="bold", color=INK, va="center")
fig.text(0.015, 0.875,
         "A meta-epidemiological study of 131 phase 3 trials \u2014 individual patient data reconstructed from published Kaplan\u2013Meier curves",
         fontsize=11.5, color="#333333", va="center", style="italic")

fig.savefig(os.path.join(OUT, "Graphical Abstract.pdf"), bbox_inches="tight")
fig.savefig(os.path.join(OUT, "Graphical Abstract.png"), dpi=300, bbox_inches="tight")
plt.close(fig)
print("saved Graphical Abstract")
