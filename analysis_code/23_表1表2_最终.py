#!/usr/bin/env python3
# 23_表1表2_最终.py —— Table 1/2（131 主窗口 + 校准 25 单独）
# 输出：06_写作/Journal of Clinical Epidemiology/tables_revised.docx

from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os

HERE = "/Volumes/My PSSD/肿瘤RCT的HR与RMST_顶刊更新"
OUT = os.path.join(HERE, "06_写作", "Journal of Clinical Epidemiology")
os.makedirs(OUT, exist_ok=True)

doc = Document()
normal = doc.styles["Normal"]
normal.font.name = "Times New Roman"
normal.font.size = Pt(10.5)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
normal.paragraph_format.line_spacing = 1.5
normal.paragraph_format.space_after = Pt(0)

for s in doc.sections:
    s.top_margin = Cm(2); s.bottom_margin = Cm(2)
    s.left_margin = Cm(2); s.right_margin = Cm(2)

def set_border(cell, top=False, bottom=False):
    tcPr = cell._tc.get_or_add_tcPr()
    borders = OxmlElement("w:tcBorders")
    for edge in ("top", "bottom", "left", "right"):
        el = OxmlElement(f"w:{edge}")
        if (edge == "top" and top) or (edge == "bottom" and bottom):
            el.set(qn("w:val"), "single")
            el.set(qn("w:sz"), "12")
            el.set(qn("w:color"), "000000")
        else:
            el.set(qn("w:val"), "nil")
        borders.append(el)
    tcPr.append(borders)

def cell_text(cell, text, bold=False, italic=False, align="center"):
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT if align == "left" else WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    run.bold = bold; run.italic = italic
    run.font.name = "Times New Roman"; run.font.size = Pt(10.5)
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

def add_table(title, header, rows, note):
    p = doc.add_paragraph()
    r = p.add_run(title); r.bold = True
    r.font.name = "Times New Roman"; r.font.size = Pt(10.5)
    table = doc.add_table(rows=1, cols=len(header))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(header):
        cell_text(table.rows[0].cells[i], h, bold=True)
        set_border(table.rows[0].cells[i], top=True, bottom=True)
    for row in rows:
        cells = table.add_row().cells
        is_group = row[0].startswith("GROUP:")
        is_last = row is rows[-1]
        for i, val in enumerate(row):
            text = val[6:] if is_group and i == 0 else val
            cell_text(cells[i], text, bold=is_group, italic=is_group,
                      align="left" if i == 0 else "center")
            set_border(cells[i], top=False, bottom=is_last)
    p = doc.add_paragraph()
    r = p.add_run(note); r.italic = True
    r.font.name = "Times New Roman"; r.font.size = Pt(8.5)
    doc.add_paragraph()

add_table(
    "Table 1. Pooled ratio of the reconstructed hazard ratio to the restricted mean survival time ratio",
    ["Subgroup", "n", "Ratio (95% CI)", "I² (%)", "P"],
    [
        ["Overall (124 strict)", "124", "1.09 (1.07–1.12)", "83.7", "—"],
        ["GROUP:By period", "", "", "", ""],
        ["  2015–2020", "66", "1.10 (1.06–1.15)", "88.7", "0.769"],
        ["  2021–2025", "58", "1.09 (1.06–1.12)", "74.8", ""],
        ["GROUP:By outcome", "", "", "", ""],
        ["  Overall survival", "51", "1.06 (1.04–1.08)", "49.4", "0.031"],
        ["  Non–overall survival", "73", "1.13 (1.08–1.17)", "89.3", ""],
        ["GROUP:By treatment class", "", "", "", ""],
        ["  Immunotherapy", "23", "1.10 (1.07–1.14)", "64.2", "0.730"],
        ["  Non-immunotherapy", "101", "1.10 (1.07–1.13)", "87.3", ""],
        ["GROUP:Calibration (separate)", "", "", "", ""],
        ["  2014 calibration", "25", "1.07 (1.03–1.11)", "84.7", "—"],
    ],
    "CI, confidence interval; I², heterogeneity. P values are tests for interaction. The primary analysis was restricted to 124 trials meeting the 5% reconstruction rule; the 7 methodological exceptions were retained in a 131-trial sensitivity analysis (1.10, 95% CI 1.07–1.12; OS vs non-OS P = 0.018). The 2014 calibration cohort is reported separately and is not pooled."
)

add_table(
    "Table 2. Nonproportional hazards, disagreement on significance, and direction reversal",
    ["Subgroup", "Nonproportional hazards, n/N (%)", "Significance disagreement, n/N (%)", "Direction reversal, n/N (%)"],
    [
        ["Overall (124 strict)", "28/124 (22.6)", "8/124 (6.5)", "3/124 (2.4)"],
        ["  2015–2020", "12/66 (18.2)", "6/66 (9.1)", "3/66 (4.5)"],
        ["  2021–2025", "16/58 (27.6)", "2/58 (3.4)", "0/58 (0.0)"],
        ["GROUP:Calibration (separate)", "", "", ""],
        ["  2014 calibration", "6/25 (24.0)", "1/25 (4.0)", "1/25 (4.0)"],
        ["GROUP:Treatment class (main window)", "", "", ""],
        ["  Immunotherapy", "13/23 (56.5)", "—", "—"],
        ["  Non-immunotherapy", "15/101 (14.9)", "—", "—"],
    ],
    "NPH, nonproportional hazards (Grambsch–Therneau P < .10). Significance disagreement: the reconstructed HR and the RMST ratio disagree on statistical significance (one 95% CI excludes the null and the other does not). Direction reversal: the two measures fall on opposite sides of the null. The 2014 calibration cohort is reported separately. In the all-156 sensitivity including calibration, disagreement was 9/156 (5.8%) and reversal 4/156 (2.6%). IO vs non-IO NPH: odds ratio 7.29 (95% CI 2.46–22.53), Fisher P < .001."
)

out = os.path.join(OUT, "tables_revised.docx")
doc.save(out)
print("saved", out)
