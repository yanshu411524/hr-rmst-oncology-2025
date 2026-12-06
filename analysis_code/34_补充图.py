#!/usr/bin/env python3
# 34_补充图.py —— Supplementary Figures S1–S3
# S1 sensitivity forest; S2 cumulative by year; S3 Bland–Altman reconstruction agreement.

import os
import csv
import math
import statistics

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

FONT = "Times New Roman"
BLUE = "#2E75B6"
DARK = "#1F4E79"
ORANGE = "#C55A11"
GREEN = "#548235"
GREY = "#595959"

HERE = "/Volumes/My PSSD/肿瘤RCT的HR与RMST_顶刊更新"
OUT1 = os.path.join(HERE, "Journal of Clinical Epidemiology", "supplementary", "figures")
os.makedirs(OUT1, exist_ok=True)

plt.rcParams.update({"font.family": FONT, "font.size": 8})

# ---------------- Figure S1: sensitivity forest ----------------
R = {(r["analysis"], r["subgroup"]): r for r in csv.DictReader(open(os.path.join(HERE, "05_重分析", "结果_131权威.csv"), encoding="utf-8-sig"))}
def g(a, s_):
    r = R[(a, s_)]
    return float(r["est"]), float(r["lo"]), float(r["hi"])

rows = [
    ("Primary (131 main window)", 131, *g("Primary (131)", "Overall"), BLUE, "primary"),
    ("125 meeting the 5% rule", 125, *g("Sensitivity (131)", "125 meeting 5% rule"), DARK, ""),
    ("Fixed-effect (n = 131)", 131, *g("Sensitivity (131)", "Fixed effect"), GREY, ""),
    ("OS only (n = 53)", 53, *g("Sensitivity (131)", "OS only"), GREY, ""),
    ("Proportional hazards only (n = 101)", 101, *g("Sensitivity (131)", "Proportional hazards only"), GREY, ""),
    ("HR standard-error variance (n = 131)", 131, *g("Sensitivity (131)", "HR-CI variance"), GREY, ""),
    ("Calibration 2014 (n = 25)", 25, *g("Calibration (2014 H2)", "Overall"), GREEN, ""),
]

fig, ax = plt.subplots(figsize=(7.2, 3.8))
fig.subplots_adjust(left=0.35, right=0.80, top=0.90, bottom=0.18)
ys = list(range(len(rows)))[::-1]
for y, (label, n, est, lo, hi, color, tag) in zip(ys, rows):
    ax.errorbar(est, y, xerr=[[est - lo], [hi - est]], fmt="s",
                color=color, ecolor=color, elinewidth=1.0, capsize=2.5,
                markersize=6.5 if tag == "primary" else 4.8, zorder=3)
    ax.text(1.153, y, f"{est:.2f} ({lo:.2f}–{hi:.2f})", fontsize=7.8,
            color=color, va="center", ha="left",
            fontweight="bold" if tag == "primary" else "normal")
    ax.text(0.993, y, label, fontsize=7.8, color="black",
            va="center", ha="right", clip_on=False)

ax.axvline(1.0, color="#7F7F7F", lw=0.8, zorder=1)
ax.axvline(1.11, color="#7F7F7F", lw=0.9, linestyle=(0, (3, 2)), zorder=1)
ax.text(1.11, len(rows) - 0.35, "1.11 (2016)", fontsize=7, color=GREY,
        ha="center", va="bottom")
ax.set_xlim(0.99, 1.17)
ax.set_ylim(-0.6, len(rows) - 0.4)
ax.set_yticks([])
ax.set_xlabel("Ratio of hazard ratio to RMST ratio", fontsize=8.5)
ax.set_xticks([1.00, 1.05, 1.10, 1.15])
ax.tick_params(axis="x", labelsize=8)
for s in ["top", "right", "left"]:
    ax.spines[s].set_visible(False)
ax.spines["bottom"].set_linewidth(0.8)
ax.set_title("Sensitivity analyses", fontsize=9.5, loc="left", pad=8)

# ---------------- Figure S2: cumulative by year ----------------
cum = []
with open(os.path.join(HERE, "05_重分析", "补充图_S2_累积数据.csv"), encoding="utf-8-sig") as fh:
    for r in csv.DictReader(fh):
        cum.append((int(r["year"]), int(r["k"]), float(r["est"]), float(r["lo"]), float(r["hi"])))
years = [x[0] for x in cum]
est = [x[2] for x in cum]
lo = [x[3] for x in cum]
hi = [x[4] for x in cum]

fig2, ax2 = plt.subplots(figsize=(7.2, 3.2))
fig2.subplots_adjust(left=0.11, right=0.98, top=0.90, bottom=0.18)
ax2.fill_between(years, lo, hi, color="#D6EAF8", alpha=0.85, linewidth=0, zorder=1)
ax2.plot(years, est, color=BLUE, lw=1.5, marker="o", ms=3.8, zorder=3)
ax2.axhline(1.0, color="#7F7F7F", lw=0.8, zorder=1)
ax2.axhline(1.11, color="#7F7F7F", lw=0.9, linestyle=(0, (3, 2)), zorder=1)
ax2.set_xlim(2014.6, 2025.4)
ax2.set_ylim(0.95, 1.30)
ax2.set_xticks(years)
ax2.set_xlabel("Publication year (cumulative)", fontsize=8.5)
ax2.set_ylabel("Ratio (95% CI)", fontsize=8.5)
ax2.tick_params(axis="both", labelsize=7.5)
for s in ["top", "right"]:
    ax2.spines[s].set_visible(False)
ax2.set_title("Cumulative estimate by publication year", fontsize=9.5, loc="left", pad=8)
ax2.text(2018.2, 1.285, "131 main-window trials; final %.2f (%.2f–%.2f)" % g("Primary (131)", "Overall"),
         fontsize=7.4, color=GREY, va="top",
         bbox=dict(facecolor="white", edgecolor="none", alpha=0.80, pad=1.2))


# ---------------- Figure S3: Bland–Altman ----------------
rows3 = []
with open(os.path.join(HERE, "05_重分析", "最终锁定数据集.csv"), encoding="utf-8-sig") as fh:
    for r in csv.DictReader(fh):
        try:
            pub = float(r["pub_hr"])
            fin = float(r["最终采用HR"])
            if pub > 0 and fin > 0:
                rows3.append((r["pmid"], pub, fin, 100 * (fin - pub) / pub))
        except Exception:
            pass
except_pmids = {"34133211", "36522207", "26874885", "41037766",
                "32343890", "27932229", "25273343", "25349302"}
diffs = [x[3] for x in rows3]
mean_d = statistics.mean(diffs)
sd_d = statistics.stdev(diffs)
loa_lo, loa_hi = mean_d - 1.96 * sd_d, mean_d + 1.96 * sd_d

fig3, ax3 = plt.subplots(figsize=(7.2, 3.2))
fig3.subplots_adjust(left=0.11, right=0.98, top=0.90, bottom=0.18)
for pmid, pub, fin, d in rows3:
    if pmid == "29856685":
        ax3.scatter((pub + fin) / 2, d, s=34, color=GREEN,
                    edgecolor="white", linewidth=0.4, zorder=4)
    elif pmid in except_pmids:
        ax3.scatter((pub + fin) / 2, d, s=30, color=ORANGE,
                    edgecolor="white", linewidth=0.4, zorder=4)
    else:
        ax3.scatter((pub + fin) / 2, d, s=18, color=BLUE, alpha=0.65,
                    edgecolor="none", zorder=3)
ax3.axhline(0, color="#7F7F7F", lw=0.7)
ax3.axhline(5, color="#A6A6A6", lw=0.8, linestyle=(0, (2, 2)))
ax3.axhline(-5, color="#A6A6A6", lw=0.8, linestyle=(0, (2, 2)))
ax3.axhline(mean_d, color=DARK, lw=1.0)
ax3.axhline(loa_lo, color=DARK, lw=0.8, linestyle=(0, (4, 2)))
ax3.axhline(loa_hi, color=DARK, lw=0.8, linestyle=(0, (4, 2)))
ax3.set_xscale("log")
ax3.set_xlim(0.08, 2.1)
ax3.set_ylim(-14, 18)
ax3.set_xlabel("Mean of published and reconstructed HR", fontsize=8.5)
ax3.set_ylabel("Difference in HR (%)", fontsize=8.5)
ax3.tick_params(axis="both", labelsize=7.5)
for s in ["top", "right"]:
    ax3.spines[s].set_visible(False)
ax3.set_title("Reconstruction agreement (Bland–Altman)", fontsize=9.5, loc="left", pad=8)
ax3.text(0.085, 17.0, f"Mean {mean_d:+.1f}%; limits {loa_lo:+.1f}% to {loa_hi:+.1f}%",
         fontsize=7.3, color=DARK, va="top")
ax3.text(0.085, -13.0, "Orange: 8 methodological exceptions (6 main-window, 2 calibration); green: redrawn trial 29856685",
         fontsize=6.8, color=GREY, va="bottom")

for out in [OUT1]:
    fig.savefig(os.path.join(out, "FigureS1_Sensitivity.png"), dpi=300, facecolor="white")
    fig.savefig(os.path.join(out, "FigureS1_Sensitivity.pdf"), facecolor="white")
    fig2.savefig(os.path.join(out, "FigureS2_Cumulative.png"), dpi=300, facecolor="white")
    fig2.savefig(os.path.join(out, "FigureS2_Cumulative.pdf"), facecolor="white")
    fig3.savefig(os.path.join(out, "FigureS3_BlandAltman.png"), dpi=300, facecolor="white")
    fig3.savefig(os.path.join(out, "FigureS3_BlandAltman.pdf"), facecolor="white")
plt.close("all")
print("saved S1-S3")
