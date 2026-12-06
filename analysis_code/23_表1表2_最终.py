#!/usr/bin/env python3
# 23_表1表2_最终.py —— Table 1 / Table 2（131 主窗口 + 校准 25 单独），分别输出
# 输出：Journal of Clinical Epidemiology/Table 1.docx、Table 2.docx

from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os

HERE = "/Volumes/My PSSD/肿瘤RCT的HR与RMST_顶刊更新"
OUT = os.path.join(HERE, "Journal of Clinical Epidemiology")
os.makedirs(OUT, exist_ok=True)


def new_doc():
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
    return doc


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


def add_table(doc, title, header, rows, note):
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


# ---------------- Table 1 ----------------
doc1 = new_doc()
add_table(
    doc1,
    "Table 1. Pooled ratio of the reconstructed hazard ratio to the restricted mean survival time ratio",
    ["Subgroup", "n", "Ratio (95% CI)", "I² (%)", "P"],
    [
        ["Overall (main window)", "131", "1.10 (1.07–1.12)", "78.3", "—"],
        ["GROUP:By period", "", "", "", ""],
        ["  2015–2020", "70", "1.11 (1.07–1.15)", "86.0", "0.645"],
        ["  2021–2025", "61", "1.09 (1.06–1.12)", "66.4", ""],
        ["GROUP:By outcome (exploratory)", "", "", "", ""],
        ["  Overall survival", "53", "1.06 (1.04–1.08)", "29.9", "0.023"],
        ["  Non–overall survival", "78", "1.13 (1.09–1.17)", "86.4", ""],
        ["GROUP:By treatment class (exploratory)", "", "", "", ""],
        ["  Immunotherapy", "23", "1.10 (1.06–1.14)", "59.5", "0.930"],
        ["  Non-immunotherapy", "108", "1.10 (1.07–1.13)", "82.6", ""],
        ["GROUP:Calibration (separate)", "", "", "", ""],
        ["  2014 calibration", "25", "1.07 (1.03–1.12)", "84.9", "—"],
    ],
    "CI, confidence interval; I², heterogeneity. P values are tests for interaction; the period comparison was prespecified and the outcome and treatment-class comparisons are exploratory. The primary analysis comprised all 131 main-window trials (125 meeting the 5% reconstruction rule plus 6 methodological exceptions whose discrepancy was attributable to stratified versus unstratified Cox estimation); the 125 trials meeting the 5% rule are reported as a sensitivity analysis (1.09, 95% CI 1.07–1.12). 95% prediction interval for the overall estimate: 0.91–1.32. The 2014 calibration cohort is reported separately and is not pooled."
)
out1 = os.path.join(OUT, "Table 1.docx")
doc1.save(out1)
print("saved", out1)

# ---------------- Table 2 ----------------
doc2 = new_doc()
add_table(
    doc2,
    "Table 2. Nonproportional hazards, disagreement on significance, and direction reversal",
    ["Subgroup", "Nonproportional hazards, n/N (%)", "Significance disagreement, n/N (%)", "Direction reversal, n/N (%)"],
    [
        ["Overall (main window)", "30/131 (22.9)", "8/131 (6.1)", "3/131 (2.3)"],
        ["  2015–2020", "13/70 (18.6)", "6/70 (8.6)", "3/70 (4.3)"],
        ["  2021–2025", "17/61 (27.9)", "2/61 (3.3)", "0/61 (0.0)"],
        ["GROUP:Calibration (separate)", "", "", ""],
        ["  2014 calibration", "6/25 (24.0)", "1/25 (4.0)", "1/25 (4.0)"],
        ["GROUP:Treatment class (main window)", "", "", ""],
        ["  Immunotherapy", "12/23 (52.2)", "—", "—"],
        ["  Non-immunotherapy", "18/108 (16.7)", "—", "—"],
    ],
    "NPH, nonproportional hazards (Grambsch–Therneau P < .10), assessed on the final adopted reconstruction. Significance disagreement: the reconstructed HR and the RMST ratio disagree on statistical significance (one 95% CI excludes the null and the other does not). Direction reversal: the two measures fall on opposite sides of the null. Both were computed on the final adopted reconstruction. The 2014 calibration cohort is reported separately. Exact (Clopper–Pearson) 95% CIs for NPH: overall 16.0–31.1%; 2015–2020 10.3–29.7%; 2021–2025 17.1–40.8%; calibration 9.4–45.1%; immunotherapy 30.6–73.2%; non-immunotherapy 10.2–25.1%. Immunotherapy vs non-immunotherapy NPH: odds ratio 5.36, Fisher P < 0.001."
)
out2 = os.path.join(OUT, "Table 2.docx")
doc2.save(out2)
print("saved", out2)

# 移除旧的合并文件（若存在）
old = os.path.join(OUT, "Table 1 and 2.docx")
if os.path.exists(old):
    os.remove(old)
    print("removed", old)
