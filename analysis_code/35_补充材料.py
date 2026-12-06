#!/usr/bin/env python3
# 35_补充材料.py —— Supplementary Materials (Methods + Tables S1–S5 + Figures S1–S3)

import os
import csv
from docx import Document
from docx.shared import Pt, Cm, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

HERE = "/Volumes/My PSSD/肿瘤RCT的HR与RMST_顶刊更新"
OUT = os.path.join(HERE, "Journal of Clinical Epidemiology", "supplementary")
FIG = os.path.join(OUT, "figures")
os.makedirs(OUT, exist_ok=True)

def set_run_font(run, size=10.5, bold=None, italic=None):
    run.font.name = "Times New Roman"
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")

def body(doc, text, size=10.5, bold=False, italic=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
         before=0, after=4, keep=False):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = 1.5
    # Keep-with-next is intentionally not set: Word draws a black square
    # in the margin for it, which the journal-facing supplement should not have.
    r = p.add_run(text)
    set_run_font(r, size=size, bold=bold, italic=italic)
    return p

def heading(doc, text, size=13, before=10, after=4):
    return body(doc, text, size=size, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT,
                before=before, after=after, keep=True)

def table_caption(doc, text):
    return body(doc, text, size=9.5, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT,
                before=6, after=2, keep=True)

def note(doc, text):
    return body(doc, text, size=8.5, italic=True, align=WD_ALIGN_PARAGRAPH.LEFT,
                before=2, after=8)

def set_cell_border(cell, **kwargs):
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = tcPr.first_child_found_in("w:tcBorders")
    if tcBorders is None:
        tcBorders = OxmlElement("w:tcBorders")
        tcPr.append(tcBorders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        if edge not in kwargs:
            continue
        tag = "w:{}".format(edge)
        element = tcBorders.find(qn(tag))
        if element is None:
            element = OxmlElement(tag)
            tcBorders.append(element)
        for key in ("sz", "val", "color", "space"):
            if key in kwargs[edge]:
                element.set(qn("w:{}".format(key)), str(kwargs[edge][key]))

def three_line_table(doc, header, rows, widths, font_size=8.5, header_size=8.5):
    table = doc.add_table(rows=1, cols=len(header))
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    table.autofit = False
    tbl = table._tbl
    tblPr = tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement("w:{}".format(edge))
        e.set(qn("w:val"), "nil")
        borders.append(e)
    tblPr.append(borders)
    hdr = table.rows[0].cells
    for i, text in enumerate(header):
        hdr[i].text = ""
        p = hdr[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(text)
        set_run_font(r, size=header_size, bold=True)
        set_cell_border(hdr[i], top={"sz": 8, "val": "single", "color": "000000"},
                        bottom={"sz": 6, "val": "single", "color": "000000"})
    for row in rows:
        cells = table.add_row().cells
        for i, text in enumerate(row):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(str(text))
            set_run_font(r, size=font_size)
    for cell in table.rows[-1].cells:
        set_cell_border(cell, bottom={"sz": 8, "val": "single", "color": "000000"})
    for row in table.rows:
        for i, cell in enumerate(row.cells):
            cell.width = Inches(widths[i])
            cell.vertical_alignment = 1
    return table

def read_results():
    out = {}
    with open(os.path.join(HERE, "05_重分析", "结果_131权威.csv"), encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            out[(r["analysis"], r["subgroup"])] = r
    return out

def est(row, dec=2):
    return f'{float(row["est"]):.{dec}f} ({float(row["lo"]):.{dec}f}–{float(row["hi"]):.{dec}f})'

def i2(row):
    try:
        return f'{float(row["i2"]):.1f}'
    except Exception:
        return "—"

def pval(row):
    try:
        p = float(row["p"])
        return "<0.001" if p < 0.001 else f"{p:.3f}"
    except Exception:
        return "—"

# ---------------- document ----------------
doc = Document()
section = doc.sections[0]
section.top_margin = Cm(2)
section.bottom_margin = Cm(2)
section.left_margin = Cm(2)
section.right_margin = Cm(2)
style = doc.styles["Normal"]
style.font.name = "Times New Roman"
style.font.size = Pt(10.5)
style._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")

# No header/footer: the supplement is uploaded as a standalone file.
tp = doc.add_paragraph()
tp.alignment = WD_ALIGN_PARAGRAPH.CENTER
tp.paragraph_format.space_after = Pt(4)
tr = tp.add_run("Supplementary Materials")
set_run_font(tr, size=16, bold=True)

sp = doc.add_paragraph()
sp.alignment = WD_ALIGN_PARAGRAPH.CENTER
sp.paragraph_format.space_after = Pt(2)
sr = sp.add_run("Hazard ratios remain more optimistic than restricted mean survival time ratios in oncology randomised trials a decade on: a meta-epidemiological study of 131 trials, 2015–2025")
set_run_font(sr, size=10.5, bold=True)

body(doc, "This supplement contains Supplementary Methods, Tables S1–S5, and Figures S1–S3. It is cited in the main manuscript as Supplementary material.", size=9.5, italic=True)


# ---------------- Supplementary Methods ----------------
heading(doc, "Supplementary Methods")

heading(doc, "Search strategy and sampling frame", size=11)
body(doc, "PubMed was searched on 1 December 2026. The sampling frame was a fixed set of seven journals: New England Journal of Medicine, Lancet, JAMA, BMJ, Journal of Clinical Oncology, Lancet Oncology, and JAMA Oncology. The main window was 1 January 2015 through 31 December 2025. The 2014 calibration cohort used the same criteria in five journals (New England Journal of Medicine, Lancet, JAMA, Journal of Clinical Oncology, and Lancet Oncology) from 1 July through 31 December 2014.")
body(doc, "The main-window search returned 2,007 records: 1,982 in-window records plus 25 records with a 2026 print issue date. The 25 boundary records were removed before screening, leaving 2,056 records. The calibration search returned 74 records. Publication date was defined by the PubMed print date (pdat), not the online-first date.")
body(doc, "Search components were combined as follows: for the three oncology journals, journal AND phase AND randomized; for the four general journals, journal AND phase AND randomized AND cancer. The phase, randomized, and cancer blocks were:")
body(doc, 'Phase: ("Clinical Trial, Phase III"[Publication Type] OR "phase III"[tiab] OR "phase 3"[tiab] OR "phase II/III"[tiab] OR "phase 2/3"[tiab])', size=8.5)
body(doc, 'Randomized: (randomized controlled trial[pt] OR randomised[tiab] OR randomized[tiab])', size=8.5)
body(doc, 'Cancer: (Neoplasms[Mesh] OR cancer[tiab] OR carcinoma[tiab] OR sarcoma[tiab] OR melanoma[tiab] OR lymphoma[tiab] OR leukemia[tiab] OR leukaemia[tiab] OR myeloma[tiab] OR neoplasm[tiab] OR tumour[tiab] OR tumor[tiab])', size=8.5)

heading(doc, "Screening, eligibility, and reconstruction", size=11)
body(doc, "Two reviewers independently screened titles and abstracts in random order (fixed seed 20261201); full texts were assessed by two reviewers, with disagreements resolved by a third. Eligible trials were phase 3, parallel-group, superiority or non-inferiority oncology randomised trials that reported at least one digitizable Kaplan–Meier curve and the hazard ratio for the selected time-to-event outcome.")
body(doc, "Each curve was digitised by two reviewers working independently and without access to the published hazard ratio, once with a semi-automated workflow and once by a human reviewer. Two complete reconstructions were obtained for 148 of 158 adjudicated trials (93.7%); for the remaining 10, the second reconstruction was not completed and the single reconstruction, which met the 5% rule, was adopted. Individual patient data were reconstructed in R with the Guyot algorithm. The published hazard ratio was used only after digitisation: the reconstruction was accepted when the reconstructed hazard ratio differed from the published hazard ratio by less than 5% in absolute terms. Failures were re-digitised or adjudicated by a third reviewer. When the published hazard ratio was a stratified Cox estimate and reconstruction could not stratify, the trial was retained as a methodological exception.")
body(doc, "One trial (PMID 29856685) was redrawn; the final reconstructed hazard ratio was 0.2099, 4.96% above the published 0.20, and was included in the primary analysis. Six main-window trials remained outside the 5% rule for methodological reasons and were retained in the primary analysis, with a sensitivity analysis restricted to the 125 trials meeting the 5% rule (Table S4).")

heading(doc, "Statistical analysis", size=11)
body(doc, "The trial-level ratio was defined as the oriented hazard ratio divided by the oriented RMST ratio, with both oriented so that values greater than one favoured the experimental arm. The trial-level log ratio was computed from the adopted reconstruction. Within-trial variance was estimated by bootstrap: 200 resamples of the adopted individual patient data per trial (seed 20261201), with the hazard ratio and RMST ratio re-estimated in each resample at the trial's fixed time horizon (truncated to the shorter maximum follow-up of the two arms if a resample did not reach it). Log ratios were pooled with a random-effects model (restricted maximum likelihood). The pooled ratio and 95% confidence interval were transformed back to the original scale; between-trial heterogeneity was summarised with I², τ², and a 95% prediction interval.")
body(doc, "Nonproportional hazards was assessed with the Grambsch–Therneau test at P < 0.10; its prevalence is reported with exact (Clopper–Pearson) 95% confidence intervals and compared between groups with Fisher's exact test. The period comparison (2015–2020 vs 2021–2025) was prespecified. Comparisons by outcome (overall survival vs non–overall survival), treatment class (immunotherapy vs non-immunotherapy), and proportional hazards status were not in the protocol and are exploratory; each was tested by adding the factor as a moderator, and a multivariable meta-regression included all four factors and the log time horizon. Immunotherapy was defined as any immune checkpoint inhibitor (anti–PD-1, anti–PD-L1, or anti–CTLA-4) in the experimental arm. Sensitivity analyses prespecified in the protocol were restriction to overall survival, restriction to trials with proportional hazards, and a fixed-effect model. Added analyses were restriction to the 125 trials meeting the 5% rule, a variance model using the reconstructed hazard ratio standard error, leave-one-out analysis, and Egger's regression test for small-study effects. The 2014 calibration cohort was analysed separately with the same rules and was not pooled.")

heading(doc, "Protocol deviations", size=11)
body(doc, "The protocol specified a working quota of 60 trials per period; screening was completed for all records, and 70 and 61 main-window trials were eligible. The protocol stated that a trial whose curve could not be reconstructed within 5% would be excluded; the six stratified-Cox exceptions were retained in the primary analysis, and the protocol-concordant analysis restricted to the 125 trials meeting the 5% rule is reported and gave the same estimate. The protocol specified two independent reconstructions per curve; 10 trials had one. Bootstrap variance, the outcome, treatment-class, and proportional-hazards comparisons, the multivariable meta-regression, and four sensitivity analyses were added after registration. Data and code were deposited on GitHub rather than the Open Science Framework. These deviations are summarised in Table S5.")

heading(doc, "Data and code availability", size=11)
body(doc, "The trial-level dataset, search strings, and analysis code are available at GitHub (https://github.com/yanshu411524/hr-rmst-oncology-2025). The study protocol is publicly available at the Open Science Framework (https://osf.io/8vsqn/).")


# ---------------- Tables ----------------
R = read_results()

table_caption(doc, "Table S1. Analysis sets and denominators")
rows_s1 = [
    ("Primary (131 main window)", "Main window; includes 6 methodological exceptions", "131", est(R[("Primary (131)", "Overall")]), i2(R[("Primary (131)", "Overall")])),
    ("Sensitivity (125)", "Main window; 5% rule met; 6 methodological exceptions excluded", "125", est(R[("Sensitivity (131)", "125 meeting 5% rule")]), i2(R[("Sensitivity (131)", "125 meeting 5% rule")])),
    ("Calibration (25)", "July–December 2014; analysed separately, not pooled", "25", est(R[("Calibration (2014 H2)", "Overall")]), i2(R[("Calibration (2014 H2)", "Overall")])),
    ("Adjudicated trials", "All trials with an adjudicated reconstruction", "158", "—", "—"),
    ("Analysed trials", "Trials contributing to at least one pooled analysis", "156", "—", "—"),
    ("Calibration without variance", "No individual patient data; no bootstrap variance", "2", "—", "—"),
]
three_line_table(doc, ["Analysis set", "Definition", "n", "Ratio (95% CI)", "I² (%)"], rows_s1,
                 widths=[1.35, 2.55, 0.45, 1.20, 0.55])
note(doc, "125 trials meeting the 5% rule + 6 methodological exceptions = 131 main-window trials. 131 main-window trials + 25 calibration trials = 156 analysed trials; 158 adjudicated trials include 2 calibration trials without bootstrap variance. The 5% rule was met in 150/158 adjudicated trials (94.9%); 8/158 (5.1%) were outside the rule (6 main-window and 2 calibration without variance).")

def rr(row):
    return f'{float(row["est"]):.3f} ({float(row["lo"]):.3f}–{float(row["hi"]):.3f})'

table_caption(doc, "Table S2. Subgroup, interaction, and multivariable meta-regression analyses in the 131 main-window trials")
rows_s2 = [
    ("2015–2020", "70", est(R[("Primary (131)", "2015-2020")]), i2(R[("Primary (131)", "2015-2020")]), "—", "—"),
    ("2021–2025", "61", est(R[("Primary (131)", "2021-2025")]), i2(R[("Primary (131)", "2021-2025")]), "—", "—"),
    ("Period interaction", "—", "—", "—", pval(R[("Interaction (131)", "Period")]), "—"),
    ("Overall survival", "53", est(R[("Primary (131)", "Overall survival")]), i2(R[("Primary (131)", "Overall survival")]), "—", "—"),
    ("Non–overall survival", "78", est(R[("Primary (131)", "Non-overall survival")]), i2(R[("Primary (131)", "Non-overall survival")]), "—", "—"),
    ("OS vs non-OS interaction", "—", "—", "—", pval(R[("Interaction (131)", "OS vs non-OS")]), rr(R[("Interaction (131)", "OS vs non-OS")])),
    ("Immunotherapy", "23", est(R[("Primary (131)", "Immunotherapy")]), i2(R[("Primary (131)", "Immunotherapy")]), "—", "—"),
    ("Non-immunotherapy", "108", est(R[("Primary (131)", "Non-immunotherapy")]), i2(R[("Primary (131)", "Non-immunotherapy")]), "—", "—"),
    ("IO vs non-IO interaction", "—", "—", "—", pval(R[("Interaction (131)", "IO vs non-IO")]), rr(R[("Interaction (131)", "IO vs non-IO")])),
    ("Nonproportional hazards", "30", est(R[("Primary (131)", "Nonproportional hazards")]), i2(R[("Primary (131)", "Nonproportional hazards")]), "—", "—"),
    ("Proportional hazards", "101", est(R[("Primary (131)", "Proportional hazards")]), i2(R[("Primary (131)", "Proportional hazards")]), "—", "—"),
    ("NPH vs PH interaction", "—", "—", "—", pval(R[("Interaction (131)", "NPH vs PH")]), rr(R[("Interaction (131)", "NPH vs PH")])),
] + [("Multivariable: " + k, "131", "—", "—", pval(R[("Meta-regression (131, multivariable)", k)]), rr(R[("Meta-regression (131, multivariable)", k)]))
     for k in ("OS vs non-OS", "IO vs non-IO", "2021-2025 vs 2015-2020", "NPH vs PH", "log(tau), per unit")]
three_line_table(doc, ["Subgroup", "n", "Ratio (95% CI)", "I² (%)", "Interaction P", "Ratio of ratios (95% CI)"], rows_s2,
                 widths=[1.45, 0.40, 1.15, 0.55, 0.85, 1.35])
note(doc, "The period comparison was prespecified; the outcome, treatment-class, and proportional-hazards comparisons and the multivariable meta-regression are exploratory and unadjusted for multiplicity. The multivariable model included outcome, treatment class, period, nonproportional hazards, and the log time horizon simultaneously. NPH was present in 30/131 trials (22.9%, exact 95% CI 16.0–31.1): 12/23 (52.2%) in immunotherapy trials vs 18/108 (16.7%) in non-immunotherapy trials (odds ratio 5.36; Fisher P < 0.001).")

table_caption(doc, "Table S3. Sensitivity analyses")
rows_s3 = [
    ("Primary (131 main window)", "131", est(R[("Primary (131)", "Overall")]), i2(R[("Primary (131)", "Overall")])),
    ("125 meeting the 5% rule (protocol-concordant)", "125", est(R[("Sensitivity (131)", "125 meeting 5% rule")]), i2(R[("Sensitivity (131)", "125 meeting 5% rule")])),
    ("Fixed-effect model (prespecified)", "131", est(R[("Sensitivity (131)", "Fixed effect")]), "—"),
    ("Overall survival only (prespecified)", "53", est(R[("Sensitivity (131)", "OS only")]), i2(R[("Sensitivity (131)", "OS only")])),
    ("Proportional hazards only (prespecified)", "101", est(R[("Sensitivity (131)", "Proportional hazards only")]), i2(R[("Sensitivity (131)", "Proportional hazards only")])),
    ("HR standard-error variance model", "131", est(R[("Sensitivity (131)", "HR-CI variance")]), i2(R[("Sensitivity (131)", "HR-CI variance")])),
    ("Leave-one-out (range of estimates)", "130", "%.2f–%.2f" % (float(R[("Sensitivity (131)", "Leave-one-out range")]["lo"]), float(R[("Sensitivity (131)", "Leave-one-out range")]["hi"])), "—"),
    ("95% prediction interval (primary)", "131", "%.2f–%.2f" % (float(R[("Primary (131)", "95% prediction interval")]["lo"]), float(R[("Primary (131)", "95% prediction interval")]["hi"])), "—"),
    ("Calibration 2014", "25", est(R[("Calibration (2014 H2)", "Overall")]), i2(R[("Calibration (2014 H2)", "Overall")])),
]
three_line_table(doc, ["Analysis", "n", "Ratio (95% CI)", "I² (%)"], rows_s3,
                 widths=[1.85, 0.50, 1.35, 0.65])
note(doc, "All analyses used the observed trial-level ratio and bootstrap variance except the HR standard-error variance model, which used the variance of the reconstructed log hazard ratio. The fixed-effect model does not estimate between-trial variance; I² is not reported. Egger's regression test for small-study effects: z = %s, P < 0.001; smaller trials had larger ratios." % R[("Sensitivity (131)", "Egger regression test")]["note"].split("= ")[1])


# Table S4: six methodological exceptions (main window)
exceptions = []
with open(os.path.join(HERE, "04_描点", "核对", "5%例外_抢救评估_20261205.csv"), encoding="utf-8-sig") as fh:
    for r in csv.DictReader(fh):
        if r["pmid"].strip() in ("29856685", "33189178"):
            continue
        exceptions.append(r)

trial_short = {
    "34133211": "PRODIGY (gastric)",
    "36522207": "Ewing sarcoma",
    "26874885": "Eribulin (sarcoma)",
    "41037766": "Mosunetuzumab (DLBCL)",
    "32343890": "PROfound (mCRPC)",
    "27932229": "RESORCE (HCC)",
}
reason_short = {
    "34133211": "Stratified published Cox; unstratified reconstruction cannot reproduce",
    "36522207": "Bayesian design; sparse 5-year tail",
    "26874885": "Stratified Cox; curves otherwise agree",
    "41037766": "Truncated tail; R-GemOx arm 27-month at-risk 0",
    "32343890": "Stratified log-rank/Cox; curves agree",
    "27932229": "Stratified Cox; 18/24/30-month truncation 0.658–0.664",
}
rows_s4 = []
for r in exceptions:
    pmid = r["pmid"].strip()
    rows_s4.append((pmid, trial_short.get(pmid, r["trial"]), r["outcome"],
                    r["pub_hr"], r["final_hr"], r["diff"], reason_short.get(pmid, r["reason"])))

table_caption(doc, "Table S4. Six main-window methodological exceptions")
three_line_table(doc, ["PMID", "Trial", "Outcome", "Published HR", "Reconstructed HR", "Difference", "Reason"], rows_s4,
                 widths=[0.55, 1.20, 0.45, 0.55, 0.70, 0.55, 2.65], font_size=8.0, header_size=8.0)
note(doc, "These six trials did not meet the 5% rule for methodological reasons (the published HR was a stratified Cox estimate while reconstruction cannot stratify) and were retained in the 131-trial primary analysis, with a sensitivity analysis restricted to the 125 trials meeting the 5% rule. PMID 29856685 was redrawn (final HR 0.2099, 4.96% from the published 0.20) and PMID 33189178 was re-reconstructed (final HR 0.6678, 4.60% from the published 0.70); both passed the 5% rule and are not counted here. The two calibration trials without bootstrap variance are not listed here.")

# Table S5: protocol deviations
rows_s5 = [
    ("Screening quota", "60 trials per period", "70 and 61 eligible in the two periods", "Screening quota, not an analysis minimum; 131 primary; 125 sensitivity"),
    ("Primary analysis set", "Trials whose curve cannot be reconstructed within 5% are excluded", "131 main window (6 stratified-Cox exceptions retained)", "Protocol-concordant 125-trial analysis reported: 1.09 (1.07–1.12)"),
    ("5% reconstruction rule", "Within 5%", "150/158 adjudicated within (94.9%); 8/158 outside (5.1%)", "6 main-window + 2 calibration exceptions; reported"),
    ("Duplicate digitisation", "Each curve digitised twice, independently", "Two complete reconstructions in 148/158; one in 10", "Single reconstruction met the 5% rule; reported"),
    ("Within-trial variance", "Not specified", "Bootstrap, 200 resamples at fixed horizon", "Added; HR standard-error variance as sensitivity"),
    ("Subgroup comparisons", "Period only", "Plus outcome, treatment class, PH status, multivariable model", "Labelled exploratory; unadjusted P values"),
    ("Sensitivity analyses", "OS only; PH only; fixed effect", "Plus 125-trial set, HR-SE variance, leave-one-out, Egger test", "All reported (Table S3)"),
    ("NPH prevalence", "Exact 95% CI", "Exact (Clopper–Pearson) 95% CI", "As registered"),
    ("Trial 29856685", "No exception", "Redrawn; HR 0.2099 vs published 0.20 (4.96%)", "Included in the 131 primary"),
    ("Data/code availability", "OSF deposition", "GitHub repository; OSF protocol", "OSF project links to the repository"),
    ("2014 calibration", "Five journals, July–December 2014", "25 analysed; 2 without variance", "Separate; not pooled"),
]
table_caption(doc, "Table S5. Protocol deviations and analysis-set decisions")
three_line_table(doc, ["Item", "Registered", "Actual", "Handling"], rows_s5,
                 widths=[1.30, 1.70, 1.95, 1.65], font_size=8.0, header_size=8.0)
note(doc, "The 60-trial figure was a screening quota; a total below it did not stop the study or change the eligibility rules. The protocol-concordant analysis (125 trials meeting the 5% rule) gave the same estimate as the primary analysis.")


# ---------------- Figures ----------------
doc.add_page_break()
heading(doc, "Supplementary Figures")

def figure_block(path, caption, legend, width=6.4):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(caption)
    set_run_font(r, size=9.5, bold=True)
    pic_p = doc.add_paragraph()
    pic_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pic_p.paragraph_format.space_after = Pt(2)
    run = pic_p.add_run()
    run.add_picture(path, width=Inches(width))
    body(doc, legend, size=9, align=WD_ALIGN_PARAGRAPH.LEFT, after=10)

figure_block(os.path.join(FIG, "FigureS1_Sensitivity.png"),
             "Figure S1. Sensitivity analyses.",
             "Forest plot of sensitivity analyses. Squares are pooled ratios; horizontal lines are 95% confidence intervals. The dashed vertical line is the 1.11 estimate reported by Trinquart and colleagues (2016). The primary analysis is the 131-trial main-window set.")

figure_block(os.path.join(FIG, "FigureS2_Cumulative.png"),
             "Figure S2. Cumulative estimate by publication year.",
             "Cumulative random-effects estimate by publication year. The shaded band is the 95% confidence interval; the dashed line is 1.11. The final estimate for the 131 main-window trials is 1.10 (95% CI 1.07–1.12). Early cumulative estimates are based on few trials and are unstable.")

figure_block(os.path.join(FIG, "FigureS3_BlandAltman.png"),
             "Figure S3. Reconstruction agreement (Bland–Altman).",
             "Bland–Altman plot of reconstructed versus published hazard ratios. The solid line is the mean difference; dashed lines are the 95% limits of agreement; dotted lines are ±5%. Orange points are the eight methodological exceptions (six main-window and two calibration); the green point is the redrawn trial 29856685.")

body(doc, "Figure files are also provided separately as PDF and PNG files in the supplementary/figures folder.", size=8.5, italic=True)

out = os.path.join(OUT, "Supplementary_Materials.docx")
doc.save(out)
print("saved", out)
