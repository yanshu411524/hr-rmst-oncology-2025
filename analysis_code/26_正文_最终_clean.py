#!/usr/bin/env python3
# 26_正文_最终_clean.py —— JCE 正文（124 主窗口 + 校准 25 单独）
# 输出：06_写作/Journal of Clinical Epidemiology/manuscript_revised.docx
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
import os

HERE = "/Volumes/My PSSD/肿瘤RCT的HR与RMST_顶刊更新"
OUT = os.path.join(HERE, "06_写作", "Journal of Clinical Epidemiology")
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
para("Hazard ratios remain more optimistic than restricted mean survival time ratios in oncology randomised trials, 2015–2025: a meta-epidemiological study of 124 trials with optimism concentrated in non–overall-survival endpoints",
     bold=True, align="center", size=14, space_after=6)

# ---------------- 摘要 ----------------
heading("Abstract")
para("Background: The hazard ratio (HR) assumes proportional hazards; restricted mean survival time (RMST) does not. Trinquart and colleagues reported in 2016 that, across 54 trials, the HR was 1.11 times further from the null than the RMST ratio. We examined whether this discrepancy persists in the immunotherapy era and differs by outcome.")
para("Methods: We reconstructed individual patient data from published Kaplan–Meier curves of phase 3 oncology trials in seven journals, 2015–2025, plus a 2014 calibration cohort. Curves were digitised twice; 149/158 (94.3%) reconstructed HRs were within 5% of published. The oriented HR/RMST ratio was pooled with a random-effects model using bootstrap variance; calibration was separate.")
para("Results: In 124 main-window trials, the pooled ratio was 1.09 (95% CI 1.07–1.12; I² = 83.7%), consistent with 1.11; 25 calibration trials gave 1.07 (1.03–1.11). The ratio was 1.06 (1.04–1.08) for overall survival (n = 51) versus 1.13 (1.08–1.17) for non–overall-survival endpoints (n = 73; P = 0.031). Nonproportional hazards were more common with immunotherapy (56.5% vs 14.9%; odds ratio 7.29) but the ratio was not larger (1.10 vs 1.10; P = 0.730). Significance disagreement was 6.5%; direction reversal was 2.4%.")
para("Discussion: The HR remains more optimistic than the RMST ratio, mainly for non–overall-survival endpoints. Immunotherapy increases nonproportional hazards without a statistically significant widening of this discrepancy. RMST should be reported alongside the HR, particularly for surrogate endpoints and nonproportional hazards.")

# ---------------- What is new? ----------------
heading("What is new?")
bullet("In 124 main-window oncology trials (2015–2025), the HR remained 1.09 (95% CI 1.07–1.12) times further from the null than the RMST ratio, consistent with 1.11 in 2016; 25 calibration trials gave 1.07 (1.03–1.11).")
bullet("The discrepancy was concentrated in non–overall-survival endpoints: 1.06 (1.04–1.08) for overall survival versus 1.13 (1.08–1.17) for non–overall-survival endpoints (interaction P = 0.031).")
bullet("Immunotherapy trials had more nonproportional hazards (56.5% vs 14.9%; odds ratio 7.29) but the HR–RMST ratio was not larger (1.10 vs 1.10; P = 0.730; NPH interaction P = 0.264).")
bullet("Reconstruction quality was high (149/158, 94.3% within 5%); the 131-trial sensitivity including the 7 exceptions gave 1.10 (1.07–1.12).")

# ---------------- Introduction ----------------
heading("1. Introduction")
para("The hazard ratio (HR) is the most widely reported relative measure of treatment effect in oncology randomised trials [1]. It summarises the entire follow-up in one number but rests on the proportional hazards assumption. When survival curves separate late, cross, or plateau—patterns that have become common with immunotherapy—the proportional hazards assumption is violated and the HR may not faithfully summarise the treatment effect [2,3].")
para("The restricted mean survival time (RMST) summarises the area under the survival curve over a fixed time horizon and requires no proportional hazards assumption [4,10–12]. Trinquart and colleagues compared the HR with the ratio of RMST in 54 oncology randomised trials published in five leading journals in the second half of 2014 and found that, on average, the HR was 1.11 (95% CI 1.07–1.15) times further from the null than the ratio of RMST, with substantial between-trial heterogeneity (I² = 86%) [5].")
para("A 2025 meta-epidemiological study in the Journal of Clinical Epidemiology compared seven time-to-event effect measures in 46 oncology trials and 52 curves [6]. Direction and significance agreed across measures, but the RMST ratio was not interchangeable with other relative measures: these were approximately 1.25 times higher, increasing to 1.38 with nonproportional hazards.")
para("Whether this discrepancy has changed over the immunotherapy era, and whether it differs by outcome, has not been examined on the same design. We therefore repeated the comparison in a larger recent sample with a prespecified 5% rule, a separate 2014 calibration cohort, and a focus on OS versus non-OS endpoints and immunotherapy.")
para("Our objective was to estimate the pooled ratio of the reconstructed HR to the RMST ratio in phase 3 oncology trials published from 2015 through 2025 in seven journals, and to compare it with 1.11 [5].")

# ---------------- Methods ----------------
heading("2. Methods")
heading("2.1 Study design and registration")
para("This meta-epidemiological study analysed published trial reports; the unit of analysis was the trial. The protocol was registered on the Open Science Framework (https://osf.io/8vsqn/) before the sampling search. Reporting follows PRISMA 2020 where applicable [7].")

heading("2.2 Sampling frame and search")
para("The sampling frame comprised phase 3, parallel-group, superiority or non-inferiority oncology randomised trials published in seven journals (New England Journal of Medicine, Lancet, JAMA, BMJ, Journal of Clinical Oncology, Lancet Oncology, and JAMA Oncology) from 1 January 2015 through 31 December 2025, assigned by the PubMed print date. A calibration cohort applied the same criteria in five journals (New England Journal of Medicine, Lancet, JAMA, Journal of Clinical Oncology, and Lancet Oncology) from July through December 2014, the period used by Trinquart and colleagues [5]. PubMed was searched on 1 December 2026 with journal-specific terms plus phase 3 and randomised trial filters, and a cancer term for the four general journals; the full string is in the registered protocol. Records with a 2026 print date were removed before screening (n = 25). No other database was searched because the sampling frame was a fixed set of journals.")

heading("2.3 Eligibility and outcome selection")
para("Eligible trials reported at least one digitizable Kaplan–Meier curve for a time-to-event outcome and the HR for that outcome. We excluded single-arm trials; trials without a digitizable curve or with only a forest plot; network designs without an author-specified main comparison; and trials of supportive care, palliative care, prevention, or screening. A figure with more than three overlapping curves was set aside for manual review. One time-to-event outcome was selected per trial: overall survival (OS) when reported with a Kaplan–Meier curve, otherwise the trial's primary time-to-event outcome. The RMST was computed to the minimum of the largest observed event time in the two groups.")

heading("2.4 Screening, reconstruction, and the 5% rule")
para("Two reviewers independently screened titles and abstracts in random order (seed 20261201); full texts were assessed by two reviewers, with disagreements resolved by a third. The protocol specified a working quota of 60 trials per period. Because screening was completed for all records, 70 and 61 main-window trials were eligible; the quota was a minimum target, and this is reported as a deviation. Of 194 eligible trials (152 main window and 42 calibration), 36 were not analysed (18 failed reconstruction, 10 required manual review, and 8 were not reconstructed), leaving 158 with an adjudicated reconstruction (131 main window and 27 calibration). Two calibration trials had no individual patient data and no bootstrap variance, leaving 156 analysed (131 main window and 25 calibration). The primary analysis was restricted to the 124 main-window trials meeting the 5% rule; the 7 methodological exceptions were retained in a 131-trial sensitivity analysis (66 trials in 2015–2020 and 58 in 2021–2025 for the primary).")
para("Each curve was digitised twice: once with a semi-automated software workflow and once independently by a human reviewer. Individual patient data were reconstructed in R with the Guyot algorithm [8,13,14]. A reconstruction was accepted when the reconstructed HR was within 5% of the published HR and the two reconstructions agreed; failures were re-digitised or adjudicated by a third reviewer. When both reconstructions exceeded 5% because the published HR was a stratified Cox estimate while reconstruction cannot stratify, the trial was retained as a methodological exception. One trial (29856685) was redrawn; the redrawn HR was 0.2099, 4.96% above the published 0.20, and was included. Overall, 149 of 158 adjudicated trials (94.3%) were within 5%; among the 156 analysed trials, 7 were outside the rule (all methodological exceptions). The primary analysis included the 124 main-window trials meeting the 5% rule; the 7 exceptions were retained in a 131-trial sensitivity analysis. The oriented HR was divided by the oriented RMST ratio, with both oriented so that values greater than one favoured the experimental arm; the published HR was used only for the 5% check.")

heading("2.5 Statistical analysis")
para("Trial-level ratios were pooled on the log scale with a random-effects model (restricted maximum likelihood) and bootstrap variance (200 resamples of the reconstructed individual patient data per trial; seed 20261201). The pooled ratio and 95% confidence interval were transformed back to the original scale; between-trial heterogeneity was summarised with I². The pooled ratio was compared descriptively with 1.11 [5]; we did not test 1.11 as a null hypothesis. Nonproportional hazards was assessed with the Grambsch–Therneau test at P < 0.10 [9]. Subgroups were defined by period (2015–2020 vs 2021–2025), outcome (OS vs non-OS), and treatment class (immunotherapy vs non-immunotherapy); differences were tested by adding the subgroup as a moderator, and we report the interaction P value and ratio of ratios. Immunotherapy was identified from trial names and treatment terms, which may misclassify a small number of trials.")
para("Prespecified sensitivity analyses included the 131-trial analysis with the 7 methodological exceptions, a fixed-effect model, restriction to OS, and a model using the variance implied by the reconstructed HR confidence interval. The calibration cohort was analysed separately with the same rules and was not pooled. Tests were two-sided with alpha = 0.05, except the Grambsch–Therneau test (0.10); no correction for multiple testing was applied beyond the prespecified subgroups. Analyses used R 4.5.1 (metafor, survival, survRM2); figures used Python 3.13.")

heading("2.6 Secondary outcomes")
para("Significance disagreement was defined as one measure excluding the null and the other not: the reconstructed HR was significant when its 95% confidence interval excluded 1, and the RMST difference was significant when its two-sided P value was less than 0.05. Direction reversal was defined as the HR and the RMST ratio falling on opposite sides of 1. Both were computed from the adopted reconstruction and the same time horizon.")

heading("2.7 Protocol deviations")
para("The 60-trial quota was exceeded because screening was completed for all records (70 and 61 trials). The primary analysis was restricted to the 124 main-window trials meeting the 5% rule; the 7 methodological exceptions were retained in a 131-trial sensitivity analysis. The 2021–2025 primary set contained 58 trials, below the registered working quota of 60, because 3 eligible trials were excluded after reconstruction for failing the 5% rule; the quota refers to screening, and the protocol states that a total below it does not stop the study or change the eligibility rules. This analysis-set restriction is reported as a protocol deviation. Bootstrap variance was not specified in the protocol but was prespecified before the primary analysis. The calibration cohort was reported separately. Immunotherapy was classified by trial names and treatment terms rather than central drug-class review.")

# ---------------- Results ----------------
heading("3. Results")
heading("3.1 Trial flow and sample")
para("The search identified 2,081 records (2,007 main search and 74 calibration). After removing 25 records with a 2026 print date, 2,056 were screened; 1,006 were excluded at title and abstract, and 1,050 full texts were assessed (1,005 main and 45 calibration). Of these, 856 were excluded (853 main and 3 calibration), leaving 194 eligible trials (152 main and 42 calibration).")
para("After reconstruction, 36 eligible trials were not analysed: 21 main-window (6 failed the 5% rule, 7 required manual review, and 8 were not reconstructed) and 15 calibration (12 failed the 5% rule and 3 required manual review). This left 158 adjudicated trials (131 main and 27 calibration). Two calibration trials had no individual patient data, leaving 156 analysed (131 main and 25 calibration). The primary analysis was restricted to 124 main-window trials meeting the 5% rule; the 7 methodological exceptions were retained in a 131-trial sensitivity analysis (Figure 1).")
para("Overall, 149 of 158 adjudicated trials (94.3%) were within 5% of the published HR. Among the 156 analysed trials, 7 were outside the rule (all methodological exceptions); the redrawn 29856685 was within 5% (4.96%) and was included.")

heading("3.2 Primary analysis")
para("In the 124 main-window trials, the pooled ratio of the reconstructed HR to the RMST ratio was 1.09 (95% CI 1.07–1.12; I² = 83.7%) (Table 1; Figure 2). The interval contained the 1.11 reported by Trinquart and colleagues [5]. The 25 calibration trials gave 1.07 (95% CI 1.03–1.11; I² = 84.7%), with 1.11 at the upper confidence limit; calibration was not pooled.")
para("The bootstrap variance gave a wider interval and higher I² than the model based on the reconstructed HR confidence interval; the latter gave 1.09 (95% CI 1.06–1.11; I² = 15.3%). The point estimate was similar, but I² differed substantially, reflecting the small within-trial variance of the reconstructed data.")

heading("3.3 Overall survival versus non–overall-survival endpoints")
para("For OS (n = 51), the pooled ratio was 1.06 (95% CI 1.04–1.08; I² = 49.4%); for non-OS endpoints (n = 73), it was 1.13 (95% CI 1.08–1.17; I² = 89.3%). The interaction was significant (P = 0.031; ratio of ratios 0.952, 95% CI 0.911–0.996) (Table 1; Figure 2). The non-OS group was predominantly PFS, DFS, and EFS but also included RFS, rPFS, bPFS, IDFS, TTR, FFS, and TTF.")
para("The OS estimate was close to, but still above, 1: the 95% CI excluded 1, so the HR remained slightly more optimistic than the RMST ratio even for OS, but the difference was much smaller than for non-OS endpoints.")

heading("3.4 Period and treatment class")
para("The pooled ratio was 1.10 (95% CI 1.06–1.15) in 2015–2020 (n = 66) and 1.09 (95% CI 1.06–1.12) in 2021–2025 (n = 58); the interaction P value was 0.769, providing no strong evidence of a change over time (Table 1; Figure 2).")
para("The ratio was 1.10 (95% CI 1.07–1.14) in immunotherapy trials (n = 23) and 1.10 (95% CI 1.07–1.13) in non-immunotherapy trials (n = 101); the interaction P value was 0.730 (ratio of ratios 1.010, 95% CI 0.955–1.067). Immunotherapy trials therefore did not show a larger HR–RMST discrepancy.")

heading("3.5 Nonproportional hazards")
para("Nonproportional hazards was present in 28 of 124 main-window trials (22.6%): 12 of 66 (18.2%) in 2015–2020 and 16 of 58 (27.6%) in 2021–2025. In the calibration cohort, 6 of 25 trials (24.0%) had nonproportional hazards (Table 2; Figure 3).")
para("Nonproportional hazards was far more common in immunotherapy trials (13/23, 56.5%) than in non-immunotherapy trials (15/101, 14.9%; odds ratio 7.29, 95% CI 2.46–22.53; Fisher P < 0.001). Despite this, the HR–RMST ratio was not larger in trials with nonproportional hazards (1.121, 95% CI 1.069–1.176) than in trials with proportional hazards (1.086, 95% CI 1.059–1.114); the interaction ratio was 1.031 (95% CI 0.977–1.087; P = 0.264).")

heading("3.6 Disagreement on significance and direction reversal")
para("In the main-window cohort, the reconstructed HR and the RMST ratio disagreed on significance in 8 of 124 (6.5%) and indicated opposite directions in 3 of 124 (2.4%). The corresponding figures were 6 of 66 (9.1%) and 3 of 66 (4.5%) in 2015–2020, and 2 of 58 (3.4%) and 0 of 58 (0%) in 2021–2025. In the calibration cohort, 1 of 25 trials (4.0%) showed significance disagreement and 1 of 25 (4.0%) showed direction reversal (Table 2). In the all-156 sensitivity, disagreement occurred in 9 of 156 (5.8%) and reversal in 4 of 156 (2.6%).")

heading("3.7 Sensitivity analyses")
para("The primary estimate was robust. The 131-trial sensitivity including the 7 methodological exceptions gave 1.10 (95% CI 1.07–1.12); a fixed-effect model gave 1.06 (95% CI 1.05–1.07); restriction to OS gave 1.06 (95% CI 1.04–1.08); the HR-confidence-interval variance model gave 1.09 (95% CI 1.06–1.11). The 2014 calibration cohort gave 1.07 (95% CI 1.03–1.11).")

# ---------------- Discussion ----------------
heading("4. Discussion")
heading("4.1 Principal findings")
para("In 124 main-window trials (2015–2025), the reconstructed HR remained 1.09 (95% CI 1.07–1.12) times further from the null than the RMST ratio, reproducing the 1.11 reported in 2016 [5]. The 25 calibration trials gave 1.07 (1.03–1.11). The discrepancy was concentrated in non-OS endpoints: 1.06 (1.04–1.08) vs 1.13 (1.08–1.17) (P = 0.031). Immunotherapy had more NPH (56.5% vs 14.9%; OR 7.29) but no larger ratio (1.10 vs 1.10; P = 0.730; NPH interaction P = 0.264). Significance disagreement was 6.5% and direction reversal 2.4%.")

heading("4.2 Comparison with previous studies")
para("The 2016 study analysed 54 trials, reported 1.11 (1.07–1.15), I² = 86%, OS in 39%, NPH in 24%, and one significance disagreement [5]. Our larger sample gave a similar point estimate (1.09), OS proportion (41.1%), and NPH prevalence (22.6%). The main interval contained 1.11; the 2014 calibration interval reached 1.11 at its upper limit. The higher disagreement (6.5%) may reflect the stricter 5% rule and the broader sample; direction reversal was not reported in 2016 and occurred in 2.4%.")
para("A 2025 JCE study compared seven effect measures in 46 trials and 52 curves; the RMST ratio was about 1.25 times lower than other relative measures, increasing to 1.38 with NPH [6]. Our 1.09 is lower, but designs differ: that study used 52 curves from 46 trials in five journals and multiple outcomes per trial; we used one outcome per trial (OS preferred), seven journals over a decade, a strict 5% rule, and the exact Trinquart ratio. Both show RMST-based relative measures are not interchangeable with the HR; the magnitude depends on outcome mix, horizon, and NPH. Our NPH ratio was 1.031 (0.977–1.087; P = 0.264), whereas the 2025 study reported a larger ratio with NPH; this may reflect our smaller IO subgroup (23 trials) and different horizons. We interpret this as no statistically significant evidence of a larger discrepancy in this sample, not as evidence of no effect.")

heading("4.3 Why the discrepancy is concentrated in non–overall-survival endpoints")
para("PFS, DFS, and EFS are driven by early events; the HR weights all events and can amplify early separation relative to a time-anchored RMST ratio [15,16]. OS reflects the entire history and is less sensitive, so the measures converge. This is a hypothesis: the RMST horizon is shorter for PFS, and event rates, censoring, and reconstruction quality may contribute. The non-OS group was heterogeneous (PFS/DFS/EFS dominant plus RFS, rPFS, bPFS, IDFS, TTR, FFS, and TTF). OS 1.06 was close to but still above 1.")

heading("4.4 Immunotherapy and the publication period")
para("Immunotherapy increased NPH (56.5% vs 14.9%; 7.3-fold odds), but the HR–RMST ratio was not larger (1.10 vs 1.10; NPH ratio 1.031, 0.977–1.087; P = 0.264). The type of NPH with immunotherapy—late separation, crossing, or plateauing—may compromise HR interpretability without a statistically significant widening of the HR–RMST gap. The period estimate was 1.10 in 2015–2020 and 1.09 in 2021–2025 (P = 0.769), so the later era did not show a larger discrepancy. These comparisons are observational and confounded.")

heading("4.5 Implications for reporting and interpretation")
para("Report the HR and RMST ratio together at a prespecified horizon. For non-OS endpoints, where the discrepancy is largest, the HR alone can overstate the relative benefit; the RMST ratio and absolute difference provide a time-anchored summary. For OS, the measures are close but not identical, so RMST is a useful sensitivity analysis. For immunotherapy, the case for RMST is that NPH is common (56.5%) and the HR is hard to interpret, not that the HR–RMST gap is larger. Journals and guidelines could require an NPH diagnostic and an RMST for surrogate endpoints and immunotherapy comparisons. Trialists should prespecify the horizon and report both ratio and difference. Meta-epidemiological studies should report the variance method and 5% exceptions; I² was 83.7% with bootstrap vs 15.3% with HR-CI, so I² is not comparable across variance models.")

heading("4.6 Strengths and limitations")
para("Strengths include the 124 main-window trials (2.3 times the 2016 sample), seven high-impact journals over a decade, a prespecified 5% rule with 94.3% adherence, a separate 2014 calibration cohort, a focus on OS versus non-OS, formal interaction tests, and sensitivity analyses addressing the 7 exceptions, variance model, fixed-effect model, and calibration cohort.")
para("Limitations: 36/194 eligible trials (18.6%) were not analysed (reconstruction failed, manual review, or not reconstructed); 7/156 analysed trials (4.5%) were outside 5% (all 7 methodological exceptions); 2 calibration trials had no IPD. The primary 124 excluded the 7 exceptions; the 131-trial sensitivity including them gave 1.10 (95% CI 1.07–1.12). The study relies on reconstructed IPD; reconstruction is less reliable for heavily censored curves, and published HRs may be stratified. The non-OS group is heterogeneous and the RMST horizon varies. Immunotherapy was classified by trial names. Period and treatment comparisons are observational. The calibration cohort is small (25). Bootstrap and HR-CI I² differed substantially, so heterogeneity depends on the variance method.")

heading("4.7 Conclusion")
para("In 124 main-window trials (2015–2025), the HR remained more optimistic than the RMST ratio, concentrated in non-OS endpoints. Immunotherapy increased NPH without a statistically significant widening of the gap. The HR and RMST should be reported together, particularly for surrogate endpoints and NPH.")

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
para("Figure 1. PRISMA 2020 flow diagram. Records were identified from PubMed for the seven-journal main cohort (2015–2025) and the five-journal 2014 calibration cohort. After removal of 25 records with a 2026 print issue date, 2,056 records were screened; 1,050 full texts were assessed and 856 were excluded, leaving 194 eligible trials (152 main window and 42 calibration). After reconstruction, 36 trials were not analysed (main window: 6 failed the 5% rule, 7 required manual review, and 8 were not reconstructed; calibration: 12 failed the 5% rule and 3 required manual review), leaving 158 adjudicated trials (131 main window and 27 calibration). Two calibration trials had no individual patient data, leaving 156 analysed trials (131 main window and 25 calibration). The primary analysis was restricted to 124 main-window trials meeting the 5% rule; the 7 methodological exceptions were retained in a 131-trial sensitivity analysis. The 2014 calibration cohort is reported separately and is not pooled with the primary analysis.", size=10.5)
para("Figure 2. Pooled ratio of the reconstructed hazard ratio to the ratio of restricted mean survival time. The overall estimate for the 124 main-window trials and the subgroup estimates by period, outcome, and treatment class are shown; the 2014 calibration cohort is shown separately. P values are tests for interaction. The dashed line indicates the 1.11 reported by Trinquart and colleagues (2016). A ratio greater than 1 indicates that the hazard ratio is further from the null than the ratio of restricted mean survival time.", size=10.5)
para("Figure 3. Proportion of trials with nonproportional hazards, by publication period and treatment class. Points are observed proportions; whiskers are Wilson 95% confidence intervals. The 2014 calibration cohort is shown separately. Immunotherapy trials had a higher proportion of nonproportional hazards than non-immunotherapy trials (13/23, 56.5% vs 15/101, 14.9%; odds ratio 7.29, 95% CI 2.46–22.53; Fisher P < 0.001).", size=10.5)
para("Figure 4. Reconstructed hazard ratio versus the ratio of restricted mean survival time in the 124 main-window trials. Both measures are oriented so that values greater than 1 favour the experimental arm. The dashed line is the line of identity; points above the line indicate that the hazard ratio is further from the null than the ratio of restricted mean survival time. Blue circles, overall survival (n = 51); red triangles, non–overall-survival endpoints (n = 73).", size=10.5)
para("Figure 5. Reconstruction agreement and calibration. (A) Reconstructed versus published hazard ratios for the 158 adjudicated trials. The shaded band is ±5%; blue circles are within 5% (n = 149), orange triangles are methodological exceptions (n = 9; 7 main-window and 2 calibration trials without variance). The redrawn trial (29856685) was within 5% and is included among the blue circles. (B) Pooled ratio for the 124 main-window trials, the 25 calibration trials, and the 54 trials in Trinquart and colleagues (2016). The calibration cohort is not pooled with the main analysis.", size=10.5)

# ---------------- Declarations ----------------
heading("Funding")
para("This research received no specific grant from any funding agency in the public, commercial, or not-for-profit sectors.")
heading("Competing interests")
para("The authors declare no competing interests.")
heading("Data availability")
para("The trial-level dataset, search strings, and analysis code are available from the corresponding author and will be deposited at the Open Science Framework (https://osf.io/8vsqn/) before publication. The study protocol is publicly available at the same registration.")
heading("Ethics approval")
para("This is a meta-epidemiological study of published trial reports; no ethics approval or individual consent was required.")
heading("Patient and public involvement")
para("No patients or members of the public were involved in the design, conduct, or reporting of this meta-epidemiological study.")
heading("Acknowledgements")
para("The authors thank the trialists and journals whose published Kaplan–Meier curves made this study possible.")
heading("Author contributions")
para("Lei Feng: Conceptualization, Methodology, Data curation, Formal analysis, Investigation, Writing – original draft, Writing – review and editing, Supervision. Bei Li: Investigation, Data curation, Validation. Kui Yao: Investigation, Data curation, Validation. Liping Chen: Investigation, Data curation, Validation, adjudication of disagreements. All authors approved the final version.")
heading("Use of artificial intelligence")
para("The authors used a language model to assist with data checking and figure code. All outputs were verified by the authors, who take responsibility for the content.")

out = os.path.join(OUT, "manuscript_revised.docx")
doc.save(out)
print("saved", out)
