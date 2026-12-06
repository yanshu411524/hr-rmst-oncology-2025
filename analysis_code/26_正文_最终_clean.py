#!/usr/bin/env python3
# 26_正文_最终_clean.py —— JCE 正文（131 主窗口 + 校准 25 单独）
# 输出：Journal of Clinical Epidemiology/Manuscript.docx
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
import os

HERE = "/Volumes/My PSSD/肿瘤RCT的HR与RMST_顶刊更新"
OUT = os.path.join(HERE, "Journal of Clinical Epidemiology")
os.makedirs(OUT, exist_ok=True)

doc = Document()
normal = doc.styles["Normal"]
normal.font.name = "Times New Roman"
normal.font.size = Pt(12)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
normal.paragraph_format.line_spacing = 1.5
normal.paragraph_format.space_after = Pt(0)
normal.paragraph_format.space_before = Pt(0)

for s in doc.sections:
    s.top_margin = Cm(2); s.bottom_margin = Cm(2)
    s.left_margin = Cm(2); s.right_margin = Cm(2)

def para(text, bold=False, italic=False, align="justify", size=12, space_after=0):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = bold; run.italic = italic
    run.font.name = "Times New Roman"; run.font.size = Pt(size)
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    p.alignment = {"justify": WD_ALIGN_PARAGRAPH.JUSTIFY, "center": WD_ALIGN_PARAGRAPH.CENTER,
                   "left": WD_ALIGN_PARAGRAPH.LEFT}[align]
    p.paragraph_format.space_after = Pt(space_after)
    return p

def heading(text):
    return para(text, bold=True, align="left")

def bullet(text):
    p = doc.add_paragraph(style="List Bullet")
    run = p.add_run(text)
    run.font.name = "Times New Roman"; run.font.size = Pt(12)
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.5
    return p

# ---------------- 标题 ----------------
para("Hazard ratios remain more optimistic than restricted mean survival time ratios in oncology randomised trials a decade on: a meta-epidemiological study of 131 trials, 2015–2025",
     bold=True, align="center", size=14, space_after=6)

# ---------------- 摘要 ----------------
heading("Abstract")
para("Background: The hazard ratio (HR) assumes proportional hazards; restricted mean survival time (RMST) does not. Trinquart and colleagues reported in 2016 that, across 54 trials, the HR was 1.11 times further from the null than the RMST ratio. We examined whether this discrepancy persists in the immunotherapy era.")
para("Methods: We reconstructed individual patient data from published Kaplan–Meier curves of phase 3 oncology trials in seven journals, 2015–2025, plus a 2014 calibration cohort. Curves were digitised independently in duplicate (148/158 trials); 150/158 (94.9%) reconstructed HRs were within 5% of published. The oriented HR/RMST ratio was pooled with a random-effects model using bootstrap variance.")
para("Results: In 131 main-window trials, the pooled ratio was 1.10 (95% CI 1.07–1.12; I² = 78.3%; prediction interval 0.91–1.32), consistent with 1.11, and similar in 2015–2020 and 2021–2025 (1.11 vs 1.09; P = 0.65); 25 calibration trials gave 1.07 (1.03–1.12). In exploratory analyses, the ratio was 1.06 (1.04–1.08) for overall survival versus 1.13 (1.09–1.17) for other endpoints (P = 0.023). Nonproportional hazards were more common with immunotherapy (52.2% vs 16.7%) but the ratio was not larger (1.10 vs 1.10; P = 0.93). Smaller trials showed larger ratios.")
para("Discussion: The HR remains more optimistic than the RMST ratio a decade on. RMST should be reported alongside the HR, particularly for non–overall-survival endpoints and nonproportional hazards.")

# ---------------- What is new? ----------------
heading("What is new?")
bullet("Across 131 trials published from 2015 to 2025, the HR remained 1.10 (95% CI 1.07–1.12) times further from the null than the RMST ratio, essentially unchanged from the 1.11 reported in 2016 and similar in the first and second halves of the decade — the optimism is a persistent feature of oncology reporting, not an artefact of the immunotherapy era.")
bullet("In exploratory analyses, the gap was larger for non–overall-survival endpoints than for overall survival (1.13 vs 1.06; interaction P = 0.023), a difference that persisted after adjustment for treatment class, period, nonproportional hazards, and time horizon and was mirrored in the 2014 calibration cohort.")
bullet("Immunotherapy trials had nonproportional hazards three times as often as other trials (52.2% vs 16.7%) yet the same HR–RMST gap (1.10 vs 1.10) — the HR's interpretive problem in these trials is nonproportionality, not a larger RMST discrepancy.")
bullet("Trialists and journals should report the RMST ratio and absolute difference alongside the HR, with an explicit nonproportional-hazards check, especially for surrogate (non–overall-survival) endpoints and immunotherapy comparisons.")

# ---------------- Introduction ----------------
heading("1. Introduction")
para("The hazard ratio (HR) is the most widely reported relative measure of treatment effect in oncology randomised trials [1]. It summarises the entire follow-up in one number but rests on the proportional hazards assumption. When survival curves separate late, cross, or plateau—patterns that have become common with immunotherapy—the proportional hazards assumption is violated and the HR may not faithfully summarise the treatment effect [2,3].")
para("The restricted mean survival time (RMST) summarises the area under the survival curve over a fixed time horizon and requires no proportional hazards assumption [4,10–12]. Trinquart and colleagues compared the HR with the ratio of RMST in 54 oncology randomised trials published in five leading journals in the second half of 2014 and found that, on average, the HR was 1.11 (95% CI 1.07–1.15) times further from the null than the ratio of RMST, with substantial between-trial heterogeneity (I² = 86%) [5].")
para("A 2025 meta-epidemiological study in the Journal of Clinical Epidemiology compared seven time-to-event effect measures in 46 oncology trials and 52 curves [6]. Direction and significance agreed across measures, but the RMST ratio was not interchangeable with other relative measures: these were approximately 1.25 times higher, increasing to 1.38 with nonproportional hazards.")
para("Whether this discrepancy has changed over the immunotherapy era has not been examined on the same design. We therefore repeated the comparison in a larger recent sample with a prespecified 5% rule and a separate 2014 calibration cohort, and explored differences by outcome and treatment class.")
para("Our objective was to estimate the pooled ratio of the reconstructed HR to the RMST ratio in phase 3 oncology trials published from 2015 through 2025 in seven journals, and to compare it with 1.11 [5].")

# ---------------- Methods ----------------
heading("2. Methods")
heading("2.1 Study design and registration")
para("This meta-epidemiological study analysed published trial reports; the unit of analysis was the trial. The protocol was registered on the Open Science Framework (https://osf.io/8vsqn/) before the sampling search. Reporting follows PRISMA 2020 where applicable [7].")

heading("2.2 Sampling frame and search")
para("The sampling frame comprised phase 3, parallel-group, superiority or non-inferiority oncology randomised trials published in seven journals (New England Journal of Medicine, Lancet, JAMA, BMJ, Journal of Clinical Oncology, Lancet Oncology, and JAMA Oncology) from 1 January 2015 through 31 December 2025, assigned by the PubMed print date. A calibration cohort applied the same criteria in five journals (New England Journal of Medicine, Lancet, JAMA, Journal of Clinical Oncology, and Lancet Oncology) from July through December 2014, the period used by Trinquart and colleagues [5]. PubMed was searched on 1 December 2026 with journal-specific terms plus phase 3 and randomised trial filters, and a cancer term for the four general journals; the full string is in the registered protocol. Records with a 2026 print date were removed before screening (n = 25).")

heading("2.3 Eligibility and outcome selection")
para("Eligible trials reported at least one digitizable Kaplan–Meier curve for a time-to-event outcome and the HR for that outcome. We excluded single-arm trials; trials without a digitizable curve or with only a forest plot; network designs without an author-specified main comparison; and trials of supportive care, palliative care, prevention, or screening. A figure with more than three overlapping curves was set aside for manual review. One time-to-event outcome was selected per trial: overall survival (OS) when reported with a Kaplan–Meier curve, otherwise the trial's primary time-to-event outcome. The RMST was computed to the minimum of the largest observed event time in the two groups.")

heading("2.4 Screening, reconstruction, and the 5% rule")
para("Two reviewers independently screened titles and abstracts in random order (seed 20261201); full texts were assessed by two reviewers, with disagreements resolved by a third. Of 194 eligible trials (152 main window and 42 calibration), 36 were not analysed (18 failed reconstruction, 10 required manual review, and 8 were not reconstructed), leaving 158 with an adjudicated reconstruction (131 main window and 27 calibration). Two calibration trials had no individual patient data and no bootstrap variance, leaving 156 analysed (131 main window and 25 calibration).")
para("Each curve was digitised by two reviewers working independently and without access to the published HR: once with a semi-automated software workflow and once by a human reviewer. Two complete reconstructions were obtained for 148 of 158 adjudicated trials (93.7%); for the remaining 10, the second was not completed and the single reconstruction, which met the 5% rule, was adopted. Individual patient data were reconstructed in R with the Guyot algorithm [8,13,14]. The published HR was then used only to check the reconstruction: a reconstruction was accepted when the reconstructed HR was within 5% of the published HR, and failures were re-digitised or adjudicated by a third reviewer. When both reconstructions exceeded 5% but agreed closely because the published HR was a stratified Cox estimate, which reconstruction cannot reproduce, the trial was retained as a methodological exception (6 main-window trials). Overall, 150 of 158 adjudicated trials (94.9%) were within 5%. The oriented HR was divided by the oriented RMST ratio, with both oriented so that values greater than one favoured the experimental arm.")

heading("2.5 Statistical analysis")
para("Trial-level log ratios were computed from the adopted reconstruction and pooled with a random-effects model (restricted maximum likelihood). Within-trial variance was estimated by bootstrap (200 resamples of the adopted individual patient data at the trial's fixed time horizon; seed 20261201). Heterogeneity was summarised with I² and a 95% prediction interval. The pooled ratio was compared descriptively with 1.11 [5]; we did not test 1.11 as a null hypothesis. Nonproportional hazards was assessed with the Grambsch–Therneau test at P < 0.10 [9], and its prevalence is reported with exact (Clopper–Pearson) 95% confidence intervals. The prespecified period comparison (2015–2020 vs 2021–2025) was tested by adding period as a moderator. Comparisons by outcome (OS vs non-OS), treatment class (immunotherapy vs non-immunotherapy), and proportional hazards status were not in the protocol and are exploratory; we report the ratio of ratios and interaction P value without multiplicity adjustment, and fitted a multivariable meta-regression including all four factors and the log time horizon. Immunotherapy was defined as any immune checkpoint inhibitor in the experimental arm.")
para("Sensitivity analyses prespecified in the protocol were restriction to OS, restriction to trials with proportional hazards, and a fixed-effect model. We added restriction to the 125 trials meeting the 5% rule, a variance model based on the reconstructed HR standard error, leave-one-out analysis, and Egger's regression test for small-study effects. The calibration cohort was analysed separately and was not pooled. Analyses used R 4.5.1 (metafor, survival, survRM2); figures used Python 3.13.")

heading("2.6 Secondary outcomes")
para("Significance disagreement was defined as one measure excluding the null and the other not: the reconstructed HR was significant when its 95% confidence interval excluded 1, and the RMST difference was significant when its two-sided P value was less than 0.05. Direction reversal was defined as the HR and the RMST ratio falling on opposite sides of 1. Both were computed from the adopted reconstruction and the same time horizon.")

heading("2.7 Protocol deviations")
para("Deviations are listed in Table S5. The 60-trial quota per period was a minimum target; screening was completed for all records (70 and 61 trials). The protocol excluded trials that could not be reconstructed; we retained the 6 stratified-Cox exceptions in the primary analysis and report the protocol-concordant 125-trial analysis. Bootstrap variance, the outcome and treatment-class comparisons, and the added sensitivity analyses were not specified in the protocol. Data and code are deposited on GitHub rather than the Open Science Framework.")

# ---------------- Results ----------------
heading("3. Results")
heading("3.1 Trial flow and sample")
para("The search identified 2,081 records (2,007 main search and 74 calibration). After removing 25 records with a 2026 print date, 2,056 were screened; 1,006 were excluded at title and abstract, and 1,050 full texts were assessed (1,005 main and 45 calibration). Of these, 856 were excluded (853 main and 3 calibration), leaving 194 eligible trials (152 main and 42 calibration).")
para("After reconstruction, 36 eligible trials were not analysed: 21 main-window (6 failed the 5% rule, 7 required manual review, and 8 were not reconstructed) and 15 calibration (12 failed the 5% rule and 3 required manual review). This left 158 adjudicated trials (131 main and 27 calibration), of which 156 were analysed (131 main and 25 calibration) (Figure 1). The 8 trials outside the 5% rule were the 6 main-window exceptions and the 2 calibration trials without variance.")

heading("3.2 Primary analysis")
para("In the 131 main-window trials, the pooled ratio of the reconstructed HR to the RMST ratio was 1.10 (95% CI 1.07–1.12; I² = 78.3%; 95% prediction interval 0.91–1.32) (Table 1; Figure 2). The interval contained the 1.11 reported by Trinquart and colleagues [5]. The ratio was 1.11 (95% CI 1.07–1.15) in 2015–2020 (n = 70) and 1.09 (95% CI 1.06–1.12) in 2021–2025 (n = 61; interaction P = 0.65). The 25 calibration trials gave 1.07 (95% CI 1.03–1.12; I² = 84.9%); calibration was not pooled.")

heading("3.3 Exploratory comparisons by outcome and treatment class")
para("For OS (n = 53), the pooled ratio was 1.06 (95% CI 1.04–1.08; I² = 29.9%); for non-OS endpoints (n = 78), it was 1.13 (95% CI 1.09–1.17; I² = 86.4%) (ratio of ratios 0.954, 95% CI 0.916–0.993; P = 0.023) (Table 1; Figure 2). The difference persisted in the multivariable meta-regression (0.953, 95% CI 0.911–0.997; P = 0.036; Table S2) and was in the same direction in the calibration cohort (1.03 vs 1.11). The non-OS group was predominantly PFS, DFS, and EFS. Even for OS the 95% CI excluded 1.")
para("The ratio was 1.10 (95% CI 1.06–1.14) in immunotherapy trials (n = 23) and 1.10 (95% CI 1.07–1.13) in non-immunotherapy trials (n = 108; ratio of ratios 1.002, 95% CI 0.952–1.055; P = 0.93).")

heading("3.4 Nonproportional hazards")
para("Nonproportional hazards was present in 30 of 131 main-window trials (22.9%, 95% CI 16.0–31.1): 13 of 70 (18.6%) in 2015–2020 and 17 of 61 (27.9%) in 2021–2025. In the calibration cohort, 6 of 25 trials (24.0%) had nonproportional hazards (Table 2; Figure 3). It was more common in immunotherapy trials (12/23, 52.2%, 95% CI 30.6–73.2) than in non-immunotherapy trials (18/108, 16.7%, 95% CI 10.2–25.1; odds ratio 5.36; Fisher P < 0.001). The ratio was 1.12 (95% CI 1.07–1.17) with nonproportional hazards and 1.09 (95% CI 1.07–1.11) with proportional hazards (P = 0.32).")

heading("3.5 Disagreement on significance and direction reversal")
para("In the main-window cohort, the reconstructed HR and the RMST ratio disagreed on significance in 8 of 131 (6.1%) and indicated opposite directions in 3 of 131 (2.3%). The corresponding figures were 6 of 70 (8.6%) and 3 of 70 (4.3%) in 2015–2020, and 2 of 61 (3.3%) and 0 of 61 (0%) in 2021–2025. In the calibration cohort, 1 of 25 trials (4.0%) showed each (Table 2).")

heading("3.6 Sensitivity analyses")
para("The 125 trials meeting the 5% rule gave 1.09 (95% CI 1.07–1.12); restriction to OS gave 1.06 (1.04–1.08); restriction to trials with proportional hazards gave 1.09 (1.07–1.11); the HR-standard-error variance model gave 1.09 (1.07–1.12; I² = 14.0%); omitting one trial at a time gave 1.09–1.10 (Figure S1). The fixed-effect estimate was lower, 1.06 (1.05–1.07), and Egger's test indicated that smaller trials had larger ratios (P < 0.001).")

# ---------------- Discussion ----------------
heading("4. Discussion")
heading("4.1 Principal findings")
para("In 131 main-window trials (2015–2025), the reconstructed HR remained 1.10 (95% CI 1.07–1.12) times further from the null than the RMST ratio, reproducing the 1.11 reported in 2016 [5], with no change between the two halves of the decade. In exploratory analyses, the discrepancy was larger for non-OS endpoints than for OS (1.13 vs 1.06), and immunotherapy trials had more nonproportional hazards (52.2% vs 16.7%) but the same ratio (1.10 vs 1.10). Significance disagreement was 6.1% and direction reversal 2.3%.")

heading("4.2 Comparison with previous studies")
para("The 2016 study analysed 54 trials, reported 1.11 (1.07–1.15), I² = 86%, OS in 39%, NPH in 24%, and one significance disagreement [5]. Our larger sample gave a similar point estimate (1.10), OS proportion (40.5%), and NPH prevalence (22.9%). Our 2014 calibration cohort gave 1.07 (1.03–1.12), with 1.11 inside the interval. The higher disagreement (6.1%) may reflect the broader sample; direction reversal was not reported in 2016.")
para("A 2025 JCE study found that other relative measures were about 1.25 times the RMST ratio, increasing to 1.38 with NPH [6]. Our 1.10 is lower, but that study used 52 curves from 46 trials and multiple outcomes per trial, whereas we used one outcome per trial (OS preferred) and the exact Trinquart ratio. Both show RMST-based relative measures are not interchangeable with the HR. Our ratio was only slightly higher with NPH (P = 0.32), which we interpret as limited precision, not evidence of no effect.")

heading("4.3 Endpoints, small trials, and heterogeneity")
para("PFS, DFS, and EFS are driven by early events; the HR weights all events and can amplify early separation relative to a time-anchored RMST ratio [15,16]. OS reflects the entire history, so the measures converge. This is a hypothesis: the RMST horizon is shorter for PFS, and event rates and censoring may contribute, although adjustment for horizon did not remove the difference.")
para("Smaller trials had larger ratios, and the fixed-effect estimate, dominated by large trials, was 1.06. Because the ratio is not itself a published result, this is unlikely to reflect publication bias; small trials have fewer events and shorter follow-up, and reconstruction is noisier. The random-effects estimate therefore describes the typical trial; the prediction interval (0.91–1.32) shows that the gap in an individual trial may be negligible or substantial.")

heading("4.4 Immunotherapy")
para("Immunotherapy tripled the prevalence of NPH, yet the HR–RMST ratio was unchanged. Late separation, crossing, or plateauing may compromise HR interpretability without widening the average gap. These comparisons are observational and confounded.")

heading("4.5 Implications for reporting and interpretation")
para("Report the HR and RMST ratio together at a prespecified horizon. For non-OS endpoints, the HR alone can overstate the relative benefit; the RMST ratio and absolute difference provide a time-anchored summary. For OS, the measures are close but not identical. For immunotherapy, the case for RMST is that NPH is common and the HR is hard to interpret, not that the gap is larger. Journals could require an NPH diagnostic and an RMST for surrogate endpoints and immunotherapy comparisons. Meta-epidemiological studies should report the variance method, because I² was 78.3% with bootstrap and 14.0% with HR-based variance.")

heading("4.6 Strengths and limitations")
para("Strengths include 131 main-window trials (2.4 times the 2016 sample), seven high-impact journals over a decade, a prespecified 5% rule with 94.9% adherence, independent duplicate digitisation, a separate 2014 calibration cohort, and multiple sensitivity analyses.")
para("Limitations: 36/194 eligible trials (18.6%) were not analysed, mainly because reconstruction failed, which may favour cleaner curves; 6 retained exceptions departed from the protocol, although the protocol-concordant analysis gave the same estimate; and 10 trials had a single reconstruction. The study relies on reconstructed IPD, which is less reliable for heavily censored curves. The outcome and treatment-class comparisons were not prespecified, and the outcome interaction would not survive a Bonferroni correction for three comparisons (P = 0.068). The non-OS group is heterogeneous and the RMST horizon varies. The calibration cohort is small (25).")

heading("4.7 Conclusion")
para("In 131 oncology trials published from 2015 through 2025, the HR remained more optimistic than the RMST ratio, by the same margin as a decade earlier. The gap appeared larger for non-OS endpoints, and immunotherapy increased NPH without widening it. The HR and RMST should be reported together.")

# ---------------- References ----------------
heading("References")
refs = [
    "Hernán MA. The hazards of hazard ratios. Epidemiology. 2010;21(1):13–15.",
    "Freidlin B, Korn EL. Methods for accommodating nonproportional hazards in clinical trials: ready for the prime time? J Clin Oncol. 2019;37(36):3455–3459.",
    "Aalen OO, Cook RJ, Røysland K. Does Cox analysis of a randomized survival study yield a causal treatment effect? Lifetime Data Anal. 2015;21(4):579–593.",
    "Royston P, Parmar MK. Restricted mean survival time: an alternative to the hazard ratio for the design and analysis of randomized trials with a time-to-event outcome. BMC Med Res Methodol. 2013;13:152.",
    "Trinquart L, Jacot J, Conner SC, Porcher R. Comparison of treatment effects measured by the hazard ratio and by the ratio of restricted mean survival times in oncology randomized controlled trials. J Clin Oncol. 2016;34(15):1813–1819.",
    "Huang Q, Peng R, Cai RQ, Wang YB, Yan SY, Ren XY, Zeng XT, Jin YH. Assessment of traditional and novel effect measures for time-to-event endpoints: a meta-epidemiological study of published oncological trials. J Clin Epidemiol. 2025;186:111900.",
    "Page MJ, McKenzie JE, Bossuyt PM, Boutron I, Hoffmann TC, Mulrow CD, et al. The PRISMA 2020 statement: an updated guideline for reporting systematic reviews. BMJ. 2021;372:n71.",
    "Guyot P, Ades AE, Ouwens MJ, Welton NJ. Enhanced secondary analysis of survival data: reconstructing the data from published Kaplan-Meier survival curves. BMC Med Res Methodol. 2012;12:9.",
    "Grambsch PM, Therneau TM. Proportional hazards tests and diagnostics based on weighted residuals. Biometrika. 1994;81(3):515–526.",
    "Uno H, Claggett B, Tian L, Inoue E, Gallo P, Miyata T, et al. Moving beyond the hazard ratio in quantifying the between-group difference in survival analysis. J Clin Oncol. 2014;32(22):2380–2385.",
    "Royston P, Parmar MK. The use of restricted mean survival time to estimate the treatment effect in randomized clinical trials when the proportional hazards assumption is in doubt. Stat Med. 2011;30(19):2409–2421.",
    "A'Hern RP. Restricted mean survival time: an obligatory end point for time-to-event analysis in cancer trials? J Clin Oncol. 2016;34(28):3474–3476.",
    "Tierney JF, Stewart LA, Ghersi D, Burdett S, Sydes MR. Practical methods for incorporating summary time-to-event data into meta-analysis. Trials. 2007;8:16.",
    "Parmar MK, Torri V, Stewart L. Extracting summary statistics to perform meta-analyses of the published literature for survival endpoints. Stat Med. 1998;17(24):2815–2834.",
    "Sutradhar R, Austin PC. Relative rates not relative risks: addressing a widespread misinterpretation of hazard ratios. Ann Epidemiol. 2018;28(1):54–57.",
    "Martinussen T, Vansteelandt S, Andersen PK. Subtleties in the interpretation of hazard contrasts. Lifetime Data Anal. 2020;26(4):833–855.",
]
for i, r in enumerate(refs, 1):
    p = doc.add_paragraph()
    run = p.add_run(f"{i}. {r}")
    run.font.name = "Times New Roman"; run.font.size = Pt(10.5)
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.left_indent = Cm(0.5)
    p.paragraph_format.first_line_indent = Cm(-0.5)

# ---------------- Figure legends ----------------
heading("Figure legends")
para("Figure 1. PRISMA 2020 flow diagram. Records were identified from PubMed for the seven-journal main cohort (2015–2025) and the five-journal 2014 calibration cohort. After removal of 25 records with a 2026 print issue date, 2,056 records were screened; 1,050 full texts were assessed and 856 were excluded, leaving 194 eligible trials (152 main window and 42 calibration). After reconstruction, 36 trials were not analysed (main window: 6 failed the 5% rule, 7 required manual review, and 8 were not reconstructed; calibration: 12 failed the 5% rule and 3 required manual review), leaving 158 adjudicated trials (131 main window and 27 calibration). Two calibration trials had no individual patient data, leaving 156 analysed trials (131 main window and 25 calibration). The primary analysis comprised all 131 main-window trials, with 6 methodological exceptions retained; a sensitivity analysis restricted to the 125 trials meeting the 5% rule is reported. The 2014 calibration cohort is reported separately and is not pooled with the primary analysis.", size=10.5)
para("Figure 2. Pooled ratio of the reconstructed hazard ratio to the ratio of restricted mean survival time. The overall estimate for the 131 main-window trials and the subgroup estimates by period (prespecified), outcome, and treatment class (exploratory) are shown; the 2014 calibration cohort is shown separately. P values are tests for interaction. The dashed line indicates the 1.11 reported by Trinquart and colleagues (2016). A ratio greater than 1 indicates that the hazard ratio is further from the null than the ratio of restricted mean survival time.", size=10.5)
para("Figure 3. Proportion of trials with nonproportional hazards, by publication period and treatment class. Points are observed proportions; whiskers are exact (Clopper–Pearson) 95% confidence intervals. The 2014 calibration cohort is shown separately. Immunotherapy trials had a higher proportion of nonproportional hazards than non-immunotherapy trials (12/23, 52.2% vs 18/108, 16.7%; odds ratio 5.36; Fisher P < 0.001).", size=10.5)
para("Figure 4. Reconstructed hazard ratio versus the ratio of restricted mean survival time in the 131 main-window trials. Both measures are oriented so that values greater than 1 favour the experimental arm. The dashed line is the line of identity; points above the line indicate that the hazard ratio is further from the null than the ratio of restricted mean survival time. Blue circles, overall survival (n = 53); red triangles, non–overall-survival endpoints (n = 78).", size=10.5)
para("Figure 5. Reconstruction agreement and calibration. (A) Reconstructed versus published hazard ratios for the 158 adjudicated trials. The shaded band is ±5%; blue circles are within 5% (n = 150), orange triangles are methodological exceptions (n = 8; 6 main-window and 2 calibration trials without variance). The redrawn trial (29856685) was within 5% and is included among the blue circles. (B) Pooled ratio for the 131 main-window trials, the 25 calibration trials, and the 54 trials in Trinquart and colleagues (2016). The calibration cohort is not pooled with the main analysis.", size=10.5)

# ---------------- Declarations ----------------
heading("Funding")
para("This research received no specific grant from any funding agency in the public, commercial, or not-for-profit sectors.")
heading("Competing interests")
para("The authors declare no competing interests.")
heading("Data availability")
para("The trial-level dataset, search strings, and analysis code are available at GitHub (https://github.com/yanshu411524/hr-rmst-oncology-2025). The study protocol is publicly available at the Open Science Framework (https://osf.io/8vsqn/).")
heading("Ethics approval")
para("This is a meta-epidemiological study of published trial reports; no ethics approval or individual consent was required.")
heading("Patient and public involvement")
para("No patients or members of the public were involved in the design, conduct, or reporting of this meta-epidemiological study.")
heading("Acknowledgements")
para("The authors thank the trialists and journals whose published Kaplan–Meier curves made this study possible.")
heading("Author contributions")
para("Lei Feng: Conceptualization, Methodology, Data curation, Formal analysis, Investigation, Writing – original draft, Writing – review and editing, Supervision. Bei Li: Investigation, Data curation, Validation. Kui Yao: Investigation, Data curation, Validation. Liping Chen: Investigation, Data curation, Validation, adjudication of disagreements. All authors approved the final version.")
heading("Use of artificial intelligence")
para("A language model provided limited technical assistance with data checking and figure code. The authors made all scientific decisions and verified all outputs.")

out = os.path.join(OUT, "Manuscript.docx")
doc.save(out)
print("saved", out)
