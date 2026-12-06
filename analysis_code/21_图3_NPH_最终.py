#!/usr/bin/env python3
# 21_图3_NPH_最终.py —— Figure 3：非比例风险（精确 Clopper–Pearson 95% CI，方案规定）
# 主窗口 131；校准 25 单独；IO 12/23 vs 非 IO 18/108
# 输出：Journal of Clinical Epidemiology/figures/Figure 3.{png,pdf}

import os
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import beta

plt.rcParams.update({"font.family": "Times New Roman", "font.size": 9})
HERE = "/Volumes/My PSSD/肿瘤RCT的HR与RMST_顶刊更新"
OUT = os.path.join(HERE, "Journal of Clinical Epidemiology", "figures")
os.makedirs(OUT, exist_ok=True)

def exact_ci(k, n):
    lo = beta.ppf(0.025, k, n - k + 1) if k > 0 else 0.0
    hi = beta.ppf(0.975, k + 1, n - k) if k < n else 1.0
    return k / n * 100, lo * 100, hi * 100

def dot(ax, x, k, n, color, label=None, marker="o", ms=6):
    p, lo, hi = exact_ci(k, n)
    ax.errorbar([x], [p], yerr=[[p - lo], [hi - p]], fmt=marker, color=color,
                markersize=ms, capsize=3, elinewidth=1.1, markeredgecolor="white",
                markeredgewidth=0.4, zorder=3, label=label)
    ax.text(x, hi + 2.0, f"{p:.1f}%", ha="center", va="bottom", fontsize=8.2, color=color)

fig, axes = plt.subplots(1, 2, figsize=(8.2, 4.2))

# Panel A
ax = axes[0]
xs = [0, 1, 2, 3]
data = [(30, 131, "#2E75B6"), (13, 70, "#2E75B6"), (17, 61, "#2E75B6"), (6, 25, "#7F7F7F")]
labels = ["Overall\n(n = 131)", "2015–2020\n(n = 70)", "2021–2025\n(n = 61)", "2014 calibration\n(n = 25)"]
for x, (k, n, c) in zip(xs, data):
    dot(ax, x, k, n, c)
ax.set_xticks(xs)
ax.set_xticklabels(labels, fontsize=8.2)
ax.set_xlim(-0.5, 3.5)
ax.set_ylim(0, 55)
ax.set_ylabel("Nonproportional hazards (%)", fontsize=9)
ax.set_title("A. By publication period", loc="left", fontsize=10, fontweight="bold")
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

# Panel B
ax = axes[1]
xs = [0, 1]
data = [(12, 23, "#C0392B"), (18, 108, "#2E75B6")]
labels = ["Immunotherapy\n(n = 23)", "Non-IO\n(n = 108)"]
for x, (k, n, c) in zip(xs, data):
    dot(ax, x, k, n, c)
ax.set_xticks(xs)
ax.set_xticklabels(labels, fontsize=8.2)
ax.set_xlim(-0.6, 1.6)
ax.set_ylim(0, 90)
ax.set_ylabel("Nonproportional hazards (%)", fontsize=9)
ax.set_title("B. Immunotherapy vs non-IO", loc="left", fontsize=10, fontweight="bold")
ax.text(0.5, 74, "OR 5.36\nP < 0.001", ha="center", va="top", fontsize=8.4)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

fig.tight_layout()
fig.savefig(os.path.join(OUT, "Figure 3.pdf"), bbox_inches="tight")
fig.savefig(os.path.join(OUT, "Figure 3.png"), dpi=300, bbox_inches="tight")
plt.close(fig)
print("saved Figure3")
