#!/usr/bin/env python3
# 22_图4_散点_最终.py —— Figure 4：主窗口 131 的 HR vs RMST ratio
# 只用主窗口（不含 2014 校准、不含 2 篇无方差）；OS 53 / 非 OS 78
# 输出：06_写作/Journal of Clinical Epidemiology/figures_revised/Figure4_HR_vs_RMST_revised.{png,pdf}

import csv
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FixedFormatter, NullFormatter

plt.rcParams.update({"font.family": "Times New Roman", "font.size": 9})
HERE = "/Volumes/My PSSD/肿瘤RCT的HR与RMST_顶刊更新"
OUT = os.path.join(HERE, "06_写作", "Journal of Clinical Epidemiology", "figures_revised")
os.makedirs(OUT, exist_ok=True)

def f(v):
    try: return float(v)
    except Exception: return None

rows = list(csv.DictReader(open(os.path.join(HERE, "05_重分析", "主表_汇总.csv"), encoding="utf-8-sig")))
boot = list(csv.DictReader(open(os.path.join(HERE, "05_重分析", "bootstrap_方差.csv"), encoding="utf-8")))
vi = {r["pmid"]: f(r["vi"]) for r in boot}
os_pts, nonos_pts = [], []
exc = {"34133211","36522207","26874885","41037766","32343890","33189178","27932229"}
for r in rows:
    if r["period"] == "2014校准" or r["pmid"] in exc: continue
    if vi.get(r["pmid"]) is None or vi[r["pmid"]] <= 0: continue
    x, y = f(r["hr_fav"]), f(r["rmst_ratio"])
    if x is None or y is None or x <= 0 or y <= 0: continue
    (os_pts if r["outcome"] == "OS" else nonos_pts).append((x, y))

fig, ax = plt.subplots(figsize=(6.0, 5.6))
lims = [0.2, 2.5]
ax.plot(lims, lims, "--", color="#7F7F7F", linewidth=0.9, zorder=1)
ax.scatter([p[0] for p in os_pts], [p[1] for p in os_pts], s=26, c="#2E75B6",
           marker="o", alpha=0.75, edgecolors="white", linewidths=0.3,
           label=f"Overall survival (n = {len(os_pts)})", zorder=3)
ax.scatter([p[0] for p in nonos_pts], [p[1] for p in nonos_pts], s=30, c="#C0392B",
           marker="^", alpha=0.75, edgecolors="white", linewidths=0.3,
           label=f"Non-overall survival (n = {len(nonos_pts)})", zorder=3)

ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xlim(lims); ax.set_ylim(lims)
ax.set_aspect("equal", adjustable="box")
for axis in (ax.xaxis, ax.yaxis):
    axis.set_major_locator(FixedLocator([0.2, 0.3, 0.5, 0.7, 1.0, 1.5, 2.0, 2.5]))
    axis.set_major_formatter(FixedFormatter(["0.2", "0.3", "0.5", "0.7", "1.0", "1.5", "2.0", "2.5"]))
    axis.set_minor_formatter(NullFormatter())
ax.tick_params(which="minor", labelbottom=False, labelleft=False)
ax.tick_params(which="major", labelsize=8.2)
ax.set_xlabel("Hazard ratio (oriented so >1 favours experimental)", fontsize=9)
ax.set_ylabel("RMST ratio (>1 favours experimental)", fontsize=9)
ax.legend(loc="upper left", frameon=False, fontsize=8.0, handletextpad=0.5)
ax.text(0.97, 0.03, "Above dashed line:\nHR further from null\nthan RMST ratio",
        transform=ax.transAxes, ha="right", va="bottom", fontsize=7.8, color="#333333")
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

fig.tight_layout()
fig.savefig(os.path.join(OUT, "Figure4_HR_vs_RMST_revised.pdf"), bbox_inches="tight")
fig.savefig(os.path.join(OUT, "Figure4_HR_vs_RMST_revised.png"), dpi=300, bbox_inches="tight")
plt.close(fig)
print("saved Figure4", len(os_pts), len(nonos_pts))
