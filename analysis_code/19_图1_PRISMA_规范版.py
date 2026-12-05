#!/usr/bin/env python3
# 19_图1_PRISMA_规范版.py —— 按 00_先读.md / 筛选图.md / prisma_style.py 重画
# 箭头只用 arrows.py 的 draw_arrow；方框用 prisma_style.py 的配色和左对齐文字。
# 输出：06_写作/Journal of Clinical Epidemiology/figures_revised/Figure1_PRISMA_revised.{png,pdf}

import os
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

sys.path.insert(0, "/Volumes/My PSSD/我的一些写作习惯")
from arrows import draw_arrow
from prisma_style import (draw_box, MAIN_FILL, MAIN_EDGE, SIDE_FILL, SIDE_EDGE,
                          INCLUDED_FILL, INCLUDED_EDGE, RAIL_FILL, RAIL_EDGE,
                          FONT, FONT_SIZE, EDGE_PT)

HERE = "/Volumes/My PSSD/肿瘤RCT的HR与RMST_顶刊更新"
OUT = os.path.join(HERE, "Journal of Clinical Epidemiology", "figures")
os.makedirs(OUT, exist_ok=True)

plt.rcParams.update({"font.family": FONT, "font.size": FONT_SIZE})

# 横向箭头用更深的蓝，保证在浅灰侧框旁也能一眼看清
H_ARROW = "#1F4E79"

fig, ax = plt.subplots(figsize=(7.4, 9.6))
ax.set_xlim(0, 10)
ax.set_ylim(0, 12.6)
ax.axis("off")

# ---------------- 左侧阶段条 ----------------
# 收窄左栏，把横向空间让给右侧排除框
RAIL_X, RAIL_W = 0.10, 0.52
rails = [
    ("Identification", 10.20, 11.60),
    ("Screening", 5.50, 9.30),
    ("Included", 0.35, 4.60),
]
for label, y0, y1 in rails:
    ax.add_patch(Rectangle((RAIL_X, y0), RAIL_W, y1 - y0,
                           facecolor=RAIL_FILL, edgecolor=RAIL_EDGE,
                           linewidth=EDGE_PT, joinstyle="miter", zorder=1))
    ax.text(RAIL_X + RAIL_W / 2, (y0 + y1) / 2, label,
            ha="center", va="center", rotation=90,
            fontsize=8.5, fontweight="bold", fontname=FONT, zorder=2)

# ---------------- 方框 ----------------
# 主框 x=1.12, w=4.30；侧框 x=5.97, w=3.55
MX, MW = 1.12, 4.30
SX, SW = 5.97, 3.55

boxes = {
    "A": (MX, 10.20, MW, 1.40, "Records identified from PubMed\n"
                                "Main cohort: 7 journals, 2015–2025 (n = 2,007)\n"
                                "Calibration: 5 journals, Jul–Dec 2014 (n = 74)",
          MAIN_FILL, MAIN_EDGE),
    "B": (SX, 10.20, SW, 1.40, "Removed before screening\nPublished 2026 (n = 25)",
          SIDE_FILL, SIDE_EDGE),
    "C": (MX, 8.10, MW, 1.20, "Records screened\n(title and abstract)\nn = 2,056",
          MAIN_FILL, MAIN_EDGE),
    "D": (SX, 8.10, SW, 1.20, "Excluded (n = 1,006)\n1,001 ineligible\n5 uncertain",
          SIDE_FILL, SIDE_EDGE),
    "E": (MX, 5.90, MW, 1.20, "Full texts assessed for eligibility\nn = 1,050\n"
                                "(Main 1,005; Calibration 45)",
          MAIN_FILL, MAIN_EDGE),
    "F": (SX, 5.50, SW, 1.60, "Excluded (n = 856)\nMain 853; Calibration 3\n"
                                "No digitizable KM curve,\nno reported HR, or duplicate/\nsecondary report",
          SIDE_FILL, SIDE_EDGE),
    "G": (MX, 3.60, MW, 1.00, "Eligible trials\nn = 194\n(Main 152; Calibration 42)",
          INCLUDED_FILL, INCLUDED_EDGE),
    "H": (SX, 3.40, SW, 1.20, "Excluded after\nreconstruction\nn = 36\n"
                                "Main 21; Calibration 15",
          SIDE_FILL, SIDE_EDGE),
    "I": (MX, 1.90, MW, 1.00, "Trials with adjudicated reconstruction\nn = 158\n"
                                "(Main 131; Calibration 27)",
          INCLUDED_FILL, INCLUDED_EDGE),
    "J": (SX, 1.90, SW, 1.00, "Calibration trials without\nvariance (n = 2)",
          SIDE_FILL, SIDE_EDGE),
    "K": (MX, 0.35, MW, 1.20, "Analyzed: n = 156\n"
                                "Main-window primary analysis: n = 131\n"
                                "2014 calibration (separate): n = 25",
          INCLUDED_FILL, INCLUDED_EDGE),
}
for k, (x, y, w, h, text, face, edge) in boxes.items():
    draw_box(ax, x, y, w, h, text, face, edge, size=FONT_SIZE)

# ---------------- 箭头（只用 arrows.py） ----------------
# 纵向：主框底边中点 -> 下一主框顶边中点
for a, b in [("A", "C"), ("C", "E"), ("E", "G"), ("G", "I"), ("I", "K")]:
    x = MX + MW / 2
    y1 = boxes[a][1]
    y2 = boxes[b][1] + boxes[b][3]
    draw_arrow(ax, (x, y1), (x, y2), MAIN_EDGE, lw=1.25)

# 横向：主框右缘中点 -> 侧框左缘；落在侧框上半部
# 颜色统一用深蓝 H_ARROW，不再用浅色，避免在浅灰侧框旁看不清
for a, b in [("A", "B"), ("C", "D"), ("E", "F"), ("G", "H"), ("I", "J")]:
    x1 = boxes[a][0] + boxes[a][2]
    x2 = boxes[b][0]
    y = boxes[a][1] + boxes[a][3] / 2
    draw_arrow(ax, (x1, y), (x2, y), H_ARROW, lw=1.35)

fig.savefig(os.path.join(OUT, "Figure 1.pdf"), bbox_inches="tight")
fig.savefig(os.path.join(OUT, "Figure 1.png"), dpi=300, bbox_inches="tight")
plt.close(fig)
print("saved", OUT)
