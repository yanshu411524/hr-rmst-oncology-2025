#!/usr/bin/env python3
# 16_修正_图5_校准一致性.py —— 修正版 Figure 5
# Panel A：重建 HR vs 原文 HR（±5% 带；148 pass / 9 exception / 1 redraw）
# Panel B：主窗口 131 / 2014 校准 25 / Trinquart 2016 三行校准森林（校准不并入主分析）
# 数据：05_重分析/主表_汇总.csv、05_重分析/图5_校准数据.csv
# 输出：06_写作/Journal of Clinical Epidemiology/figures_revised/Figure5_calibration_revised.{png,pdf}

import csv
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FixedFormatter, NullFormatter

plt.rcParams.update({"font.family": "Times New Roman", "font.size": 9})

HERE = "/Volumes/My PSSD/肿瘤RCT的HR与RMST_顶刊更新"
OUT = os.path.join(HERE, "Journal of Clinical Epidemiology", "figures")
os.makedirs(OUT, exist_ok=True)

def f(v):
    try:
        return float(v)
    except Exception:
        return None

# ---------------- Panel A 数据 ----------------
# 8 项方法学例外（分层 vs 不分层），已由完整裁决确认
EXCEPTIONS = {"32343890", "41037766", "36522207", "34133211",
              "27932229", "26874885", "25273343", "25349302"}
rows = list(csv.DictReader(open(os.path.join(HERE, "05_重分析", "最终锁定数据集.csv"),
                                encoding="utf-8-sig")))
pts = {"pass": [], "exception": [], "redraw": []}
for r in rows:
    pub, rec = f(r["pub_hr"]), f(r["最终采用HR"])
    if pub is None or rec is None or pub <= 0 or rec <= 0:
        continue
    rel = abs(rec - pub) / pub
    if rel <= 0.05:
        pts["pass"].append((pub, rec))
    elif r["pmid"] in EXCEPTIONS:
        pts["exception"].append((pub, rec))
    else:
        pts["redraw"].append((pub, rec))

n_pass = len(pts["pass"])
n_exc = len(pts["exception"])
n_red = len(pts["redraw"])
n_all = n_pass + n_exc + n_red
print(f"pass={n_pass}, exception={n_exc}, redraw={n_red}, total={n_all}")

# ---------------- Figure ----------------
fig = plt.figure(figsize=(11.2, 4.8))
gs = fig.add_gridspec(1, 2, width_ratios=[1.0, 1.18], wspace=0.28)

# Panel A
axA = fig.add_subplot(gs[0, 0])
lo, hi = 0.15, 1.5
xs = np.logspace(np.log10(lo), np.log10(hi), 200)
axA.fill_between(xs, 0.95 * xs, 1.05 * xs, color="#9DC3E6", alpha=0.22, linewidth=0, zorder=1)
axA.plot(xs, xs, "--", color="#7F7F7F", linewidth=0.9, zorder=2)
axA.plot(xs, 0.95 * xs, ":", color="#7F7F7F", linewidth=0.7, zorder=2)
axA.plot(xs, 1.05 * xs, ":", color="#7F7F7F", linewidth=0.7, zorder=2)

for key, color, marker, size, label in [
    ("pass", "#2E75B6", "o", 18, f"Within ±5% (n = {n_pass})"),
    ("exception", "#E67E22", "^", 26, f"Methodological exception (n = {n_exc})"),
    ("redraw", "#C0392B", "s", 30, f"Redrawn, still >5% (n = {n_red})"),
]:
    if pts[key]:
        axA.scatter([p[0] for p in pts[key]], [p[1] for p in pts[key]],
                    s=size, c=color, marker=marker, alpha=0.78,
                    edgecolors="white", linewidths=0.3, label=label, zorder=4)

axA.set_xscale("log")
axA.set_yscale("log")
axA.set_xlim(lo, hi)
axA.set_ylim(lo, hi)
axA.set_aspect("equal", adjustable="box")
axA.xaxis.set_major_locator(FixedLocator([0.2, 0.3, 0.5, 0.7, 1.0, 1.5]))
axA.xaxis.set_major_formatter(FixedFormatter(["0.2", "0.3", "0.5", "0.7", "1.0", "1.5"]))
axA.yaxis.set_major_locator(FixedLocator([0.2, 0.3, 0.5, 0.7, 1.0, 1.5]))
axA.yaxis.set_major_formatter(FixedFormatter(["0.2", "0.3", "0.5", "0.7", "1.0", "1.5"]))
axA.xaxis.set_minor_formatter(NullFormatter())
axA.yaxis.set_minor_formatter(NullFormatter())
axA.tick_params(which="minor", labelbottom=False, labelleft=False)
axA.tick_params(which="major", labelsize=8.2)
axA.set_xlabel("Published hazard ratio", fontsize=9)
axA.set_ylabel("Reconstructed hazard ratio", fontsize=9, labelpad=8)
axA.set_title("A. Reconstruction agreement", loc="left", fontsize=10, fontweight="bold")
axA.legend(loc="upper left", frameon=False, fontsize=7.8, handletextpad=0.4, borderaxespad=0.2)
axA.text(0.97, 0.03, f"{n_pass}/{n_all} ({n_pass / n_all * 100:.1f}%)\nwithin ±5%",
         transform=axA.transAxes, ha="right", va="bottom", fontsize=8, color="#333333")
axA.spines["top"].set_visible(False)
axA.spines["right"].set_visible(False)

# Panel B
gsB = gs[0, 1].subgridspec(1, 2, width_ratios=[1.75, 1.0], wspace=0.0)
axT = fig.add_subplot(gsB[0, 0])
axF = fig.add_subplot(gsB[0, 1])
axT.set_xlim(0, 1)
axT.set_ylim(-0.6, 3.0)
axT.axis("off")
axF.set_ylim(-0.6, 3.0)
axF.set_xlim(0.95, 1.30)

cal_rows = list(csv.DictReader(open(os.path.join(HERE, "05_重分析", "图5_校准数据.csv"),
                                    encoding="utf-8-sig")))
ys = [2, 1, 0]
colors = {"main": "#2E75B6", "calibration": "#2E75B6", "reference": "#7F7F7F"}
markers = {"main": "s", "calibration": "s", "reference": "D"}

axT.text(0.02, 2.62, "Subgroup", fontsize=8.5, fontweight="bold")
axT.text(0.55, 2.62, "n", fontsize=8.5, fontweight="bold")
axT.text(0.64, 2.62, "Ratio (95% CI)", fontsize=8.5, fontweight="bold")

for y, r in zip(ys, cal_rows):
    est, lo_, hi_ = float(r["est"]), float(r["lo"]), float(r["hi"])
    n = int(r["n"])
    label = r["label"]
    grp = r["group"]
    axT.text(0.02, y, label, fontsize=8.4, va="center")
    axT.text(0.55, y, str(n), fontsize=8.4, va="center")
    axT.text(0.64, y, f"{est:.2f} ({lo_:.2f}–{hi_:.2f})", fontsize=7.5, va="center")
    axF.plot([lo_, hi_], [y, y], color=colors[grp], linewidth=1.6, zorder=3)
    ms = 5.0 if grp == "reference" else 5.5
    axF.plot(est, y, marker=markers[grp], markersize=ms, color=colors[grp],
             markeredgecolor="white", markeredgewidth=0.4, zorder=4)

axF.axvline(1.0, color="black", linewidth=0.8, zorder=2)
axF.axvline(1.11, color="#C0392B", linewidth=0.8, linestyle="--", zorder=2)
axF.text(1.11, 2.74, "Trinquart 2016 = 1.11", color="#C0392B", fontsize=7.4,
         ha="center", va="bottom", style="italic")
axF.set_yticks(ys)
axF.set_yticklabels([])
axF.tick_params(axis="y", length=0)
axF.set_xlabel("Ratio of HR to RMST ratio  (>1 = HR more optimistic)", fontsize=8.2, labelpad=2)
axF.set_xlim(0.95, 1.30)
axF.xaxis.set_major_locator(FixedLocator([0.95, 1.00, 1.05, 1.10, 1.15, 1.20, 1.25, 1.30]))
axF.xaxis.set_major_formatter(FixedFormatter(["0.95", "1.00", "1.05", "1.10", "1.15", "1.20", "1.25", "1.30"]))
axF.tick_params(axis="x", labelsize=7.2, pad=2)
# grid removed to avoid a stray dash at the text boundary
axF.spines["top"].set_visible(False)
axF.spines["right"].set_visible(False)
axF.spines["left"].set_visible(False)
axT.set_title("B. Calibration against Trinquart 2016", loc="left", fontsize=10,
              fontweight="bold", pad=6)

fig.text(0.54, 0.015,
         "The 2014 calibration cohort is reported separately and is not pooled with the main analysis.",
         ha="left", va="bottom", fontsize=7.4, style="italic", color="#555555")

fig.subplots_adjust(left=0.08, right=0.985, top=0.90, bottom=0.16)
fig.savefig(os.path.join(OUT, "Figure 5.pdf"), bbox_inches="tight")
fig.savefig(os.path.join(OUT, "Figure 5.png"), dpi=300, bbox_inches="tight")
plt.close(fig)
print("saved", OUT)
