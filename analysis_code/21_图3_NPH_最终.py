#!/usr/bin/env python3
# 21_图3_NPH_最终.py —— Figure 3：非比例风险（Wilson 95% CI）
# 主窗口 131；校准 25 单独；IO 13/23 vs 非 IO 17/108
# 输出：06_写作/Journal of Clinical Epidemiology/figures_revised/Figure3_nonproportional_revised.{png,pdf}

import os
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({"font.family": "Times New Roman", "font.size": 9})
HERE = "/Volumes/My PSSD/肿瘤RCT的HR与RMST_顶刊更新"
OUT = os.path.join(HERE, "06_写作", "Journal of Clinical Epidemiology", "figures_revised")
os.makedirs(OUT, exist_ok=True)

def wilson(k, n, z=1.959964):
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return p * 100, centre * 100 - half * 100, centre * 100 + half * 100

def dot(ax, x, k, n, color, label=None, marker="o", ms=6):
    p, lo, hi = wilson(k, n)
    ax.errorbar([x], [p], yerr=[[p - lo], [hi - p]], fmt=marker, color=color,
                markersize=ms, capsize=3, elinewidth=1.1, markeredgecolor="white",
                markeredgewidth=0.4, zorder=3, label=label)
    ax.text(x, hi + 2.0, f"{p:.1f}%", ha="center", va="bottom", fontsize=8.2, color=color)

fig, axes = plt.subplots(1, 2, figsize=(8.2, 4.2))

# Panel A
ax = axes[0]
xs = [0, 1, 2, 3]
data = [(28, 124, "#2E75B6"), (12, 66, "#2E75B6"), (16, 58, "#2E75B6"), (6, 25, "#7F7F7F")]
labels = ["Overall\n(n = 124)", "2015–2020\n(n = 66)", "2021–2025\n(n = 58)", "2014 calibration\n(n = 25)"]
for x, (k, n, c) in zip(xs, data):
    dot(ax, x, k, n, c)
ax.set_xticks(xs)
ax.set_xticklabels(labels, fontsize=8.2)
ax.set_xlim(-0.5, 3.5)
ax.set_ylim(0, 50)
ax.set_ylabel("Nonproportional hazards (%)", fontsize=9)
ax.set_title("A. By publication period", loc="left", fontsize=10, fontweight="bold")
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

# Panel B
ax = axes[1]
xs = [0, 1]
data = [(13, 23, "#C0392B"), (15, 101, "#2E75B6")]
labels = ["Immunotherapy\n(n = 23)", "Non-IO\n(n = 101)"]
for x, (k, n, c) in zip(xs, data):
    dot(ax, x, k, n, c)
ax.set_xticks(xs)
ax.set_xticklabels(labels, fontsize=8.2)
ax.set_xlim(-0.6, 1.6)
ax.set_ylim(0, 80)
ax.set_ylabel("Nonproportional hazards (%)", fontsize=9)
ax.set_title("B. Immunotherapy vs non-IO", loc="left", fontsize=10, fontweight="bold")
ax.text(0.5, 66, "OR 7.29 (2.46–22.53)\nP < .001", ha="center", va="top", fontsize=8.4)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

fig.tight_layout()
fig.savefig(os.path.join(OUT, "Figure3_nonproportional_revised.pdf"), bbox_inches="tight")
fig.savefig(os.path.join(OUT, "Figure3_nonproportional_revised.png"), dpi=300, bbox_inches="tight")
plt.close(fig)
print("saved Figure3")
