#!/usr/bin/env python3
# 20_图2_森林_最终.py —— Figure 2（131 主窗口 + 校准 25 单独）
# 数据来源：05_重分析/结果_最终.csv
# 输出：06_写作/Journal of Clinical Epidemiology/figures_revised/Figure2_forest_revised.{png,pdf}

import csv
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FixedFormatter

plt.rcParams.update({"font.family": "Times New Roman", "font.size": 8.5})
HERE = "/Volumes/My PSSD/肿瘤RCT的HR与RMST_顶刊更新"
OUT = os.path.join(HERE, "06_写作", "Journal of Clinical Epidemiology", "figures_revised")
os.makedirs(OUT, exist_ok=True)

# 从结果文件取数
res = list(csv.DictReader(open(os.path.join(HERE, "05_重分析", "结果_最终.csv"), encoding="utf-8")))
def get(analysis, subgroup):
    for r in res:
        if r["analysis"] == analysis and r["subgroup"] == subgroup:
            return r
    raise KeyError((analysis, subgroup))

def f(v):
    try: return float(v)
    except Exception: return None

rows = [
    ("overall", "Overall (124 strict)", get("Primary (124 strict)", "Overall"), True, False),
    ("header", "By period", None, False, False),
    ("row", "  2015–2020", get("Primary (124 strict)", "2015-2020"), False, False),
    ("row", "  2021–2025", get("Primary (124 strict)", "2021-2025"), False, False),
    ("header", "By outcome", None, False, False),
    ("row", "  Overall survival", get("Primary (124 strict)", "Overall survival"), False, False),
    ("row", "  Non–overall survival", get("Primary (124 strict)", "Non-overall survival"), False, False),
    ("header", "By treatment class", None, False, False),
    ("row", "  Immunotherapy", get("Primary (124 strict)", "Immunotherapy"), False, False),
    ("row", "  Non-immunotherapy", get("Primary (124 strict)", "Non-immunotherapy"), False, False),
    ("header", "Calibration (separate)", None, False, False),
    ("row", "  2014 calibration", get("Calibration (2014 H2)", "Overall"), False, True),
]
# P 值（交互）
p_period = f(get("Interaction (124)", "Period (2015-2020 vs 2021-2025)")["p"])
p_os = f(get("Interaction (124)", "OS vs non-OS")["p"])
p_io = f(get("Interaction (124)", "IO vs non-IO")["p"])
pmap = {"2015–2020": p_period, "Overall survival": p_os, "Immunotherapy": p_io}

ys = [8.4, 7.7, 7.0, 6.3, 5.6, 4.9, 4.2, 3.5, 2.8, 2.1, 1.4, 0.7]
fig = plt.figure(figsize=(9.2, 5.4))
gs = fig.add_gridspec(1, 2, width_ratios=[1.78, 1.0], wspace=0.02)
axT = fig.add_subplot(gs[0, 0])
axF = fig.add_subplot(gs[0, 1])
axT.set_xlim(0, 1); axT.set_ylim(-0.6, 9.6); axT.axis("off")
axF.set_ylim(-0.6, 9.6); axF.set_xlim(0.9, 1.35)

# 表头
axT.text(0.00, 9.15, "Subgroup", fontsize=8.5, fontweight="bold")
axT.text(0.55, 9.15, "n", fontsize=8.5, fontweight="bold")
axT.text(0.64, 9.15, "Ratio (95% CI)", fontsize=8.5, fontweight="bold")
axT.text(0.84, 9.15, "I² (%)", fontsize=8.5, fontweight="bold")
axT.text(0.93, 9.15, "P", fontsize=8.5, fontweight="bold")

for (kind, label, r, is_overall, is_cal), y in zip(rows, ys):
    if kind == "header":
        axT.text(0.00, y, label, fontsize=8.5, fontweight="bold", style="italic")
        continue
    est, lo, hi = f(r["est"]), f(r["lo"]), f(r["hi"])
    n = r["n"]
    i2 = f(r["i2"])
    axT.text(0.00, y, label, fontsize=8.4, fontweight="bold" if is_overall else "normal")
    axT.text(0.55, y, n, fontsize=8.4)
    axT.text(0.64, y, f"{est:.2f} ({lo:.2f}–{hi:.2f})", fontsize=8.2)
    axT.text(0.84, y, f"{i2:.1f}", fontsize=8.2)
    key = label.strip()
    if key in pmap:
        axT.text(0.93, y, f"{pmap[key]:.3f}", fontsize=8.2)
    elif is_cal:
        axT.text(0.93, y, "—", fontsize=8.2)

    color = "#7F7F7F" if is_cal else "#2E75B6"
    axF.plot([lo, hi], [y, y], color=color, linewidth=1.4, zorder=3)
    if is_overall:
        axF.plot(est, y, marker="D", markersize=7, color=color, markeredgecolor="white",
                 markeredgewidth=0.4, zorder=4)
    else:
        axF.plot(est, y, marker="s", markersize=5, color=color, markeredgecolor="white",
                 markeredgewidth=0.4, zorder=4)

# 参考线
axF.axvline(1.0, color="black", linewidth=0.8, zorder=2)
axF.axvline(1.11, color="#C0392B", linewidth=0.8, linestyle="--", zorder=2)
axF.text(1.11, 9.35, "Trinquart 2016 = 1.11", color="#C0392B", fontsize=7.4,
         ha="center", va="bottom", style="italic")
axF.xaxis.set_major_locator(FixedLocator([0.9, 1.0, 1.1, 1.2, 1.3]))
axF.xaxis.set_major_formatter(FixedFormatter(["0.9", "1.0", "1.1", "1.2", "1.3"]))
axF.tick_params(axis="x", labelsize=7.8, pad=2)
axF.set_yticks([])
axF.set_xlabel("Ratio of HR to RMST ratio  (>1 = HR more optimistic)", fontsize=8.4, labelpad=3)
axF.spines["top"].set_visible(False)
axF.spines["right"].set_visible(False)
axF.spines["left"].set_visible(False)
axF.grid(axis="y", linestyle=":", color="#CCCCCC", linewidth=0.5, zorder=1)

fig.text(0.06, 0.015,
         "P values are tests for interaction. The 2014 calibration cohort is reported separately and is not pooled.",
         ha="left", va="bottom", fontsize=7.2, style="italic", color="#555555")

fig.subplots_adjust(left=0.07, right=0.985, top=0.93, bottom=0.14)
fig.savefig(os.path.join(OUT, "Figure2_forest_revised.pdf"), bbox_inches="tight")
fig.savefig(os.path.join(OUT, "Figure2_forest_revised.png"), dpi=300, bbox_inches="tight")
plt.close(fig)
print("saved Figure2")
