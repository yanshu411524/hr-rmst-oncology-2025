#!/usr/bin/env python3
# 27_配套_最终.py —— title page / highlights / cover letter / CRediT（131 口径）
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
import os

HERE = "/Volumes/My PSSD/肿瘤RCT的HR与RMST_顶刊更新"
OUT = os.path.join(HERE, "Journal of Clinical Epidemiology")
os.makedirs(OUT, exist_ok=True)

TITLE = ("Hazard ratios remain more optimistic than restricted mean survival time ratios in oncology randomised trials, "
         "2015–2025: a meta-epidemiological study of 131 trials with optimism concentrated in non–overall-survival endpoints")

def new_doc():
    doc = Document()
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_after = Pt(0)
    for s in doc.sections:
        s.top_margin = Cm(2); s.bottom_margin = Cm(2)
        s.left_margin = Cm(2); s.right_margin = Cm(2)
    return doc

def para(doc, text, bold=False, italic=False, align="justify", size=12, space_after=0):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = bold; run.italic = italic
    run.font.name = "Times New Roman"; run.font.size = Pt(size)
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    p.alignment = {"justify": WD_ALIGN_PARAGRAPH.JUSTIFY, "center": WD_ALIGN_PARAGRAPH.CENTER,
                   "left": WD_ALIGN_PARAGRAPH.LEFT}[align]
    p.paragraph_format.space_after = Pt(space_after)
    return p

def bullet(doc, text):
    p = doc.add_paragraph(style="List Bullet")
    run = p.add_run(text)
    run.font.name = "Times New Roman"; run.font.size = Pt(12)
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.5

# ---------------- Title page ----------------
doc = new_doc()
para(doc, "Title page", bold=True, size=12)
para(doc, TITLE, bold=True, align="center", size=14, space_after=8)
para(doc, "Authors", bold=True, align="left")
para(doc, "Lei Feng, MD — Division of Biliary Surgery, Department of General Surgery, West China Hospital, Sichuan University, Chengdu 610041, Sichuan, China. ORCID: 0009-0005-0259-5807")
para(doc, "Bei Li, MD — Division of Biliary Surgery, Department of General Surgery, West China Hospital, Sichuan University, Chengdu 610041, Sichuan, China; Research Center for Biliary Diseases, West China Hospital, Sichuan University, Chengdu 610041, Sichuan, China. ORCID: 0009-0004-7114-2994")
para(doc, "Kui Yao, MD — Department of Gynecology and Obstetrics, West China Second University Hospital, Sichuan University, Chengdu 610041, Sichuan, China; Key Laboratory of Birth Defects and Related Diseases of Women and Children (Sichuan University), Ministry of Education, Chengdu 610041, Sichuan, China. ORCID: 0009-0008-3819-3633")
para(doc, "Liping Chen, MD — Division of Biliary Surgery, Department of General Surgery, West China Hospital, Sichuan University, Chengdu 610041, Sichuan, China. ORCID: 0009-0001-0310-285X")
para(doc, "Corresponding author: Lei Feng, MD. Division of Biliary Surgery, Department of General Surgery, West China Hospital, Sichuan University, No. 37 Guoxue Alley, Chengdu 610041, Sichuan, China. Email: fenglei@wchscu.cn. Tel: +86-18780240137.")
para(doc, "Running title: Hazard ratio versus restricted mean survival time in oncology trials")
para(doc, "Word count: main text 2,991 words; abstract 226 words. Figures: 5. Tables: 2. References: 16.")
para(doc, "Keywords: hazard ratio; restricted mean survival time; meta-epidemiology; oncology; randomised controlled trials; immunotherapy")
para(doc, "Pre-registration: Open Science Framework, https://osf.io/8vsqn/")
para(doc, "Funding: none. Competing interests: none declared. Data availability: the trial-level dataset, search strings, and analysis code are available at GitHub (https://github.com/yanshu411524/hr-rmst-oncology-2025); the study protocol is publicly available at OSF (https://osf.io/8vsqn/).")
doc.save(os.path.join(OUT, "Title page.docx"))
print("saved title page")

# ---------------- Highlights ----------------
doc = new_doc()
para(doc, "Highlights", bold=True, size=12)
bullet(doc, "In 131 main-window oncology trials (2015–2025), the hazard ratio was 1.10 (95% CI 1.07–1.13) times further from the null than the restricted mean survival time ratio, consistent with 1.11 in 2016.")
bullet(doc, "The discrepancy was concentrated in non–overall-survival endpoints: 1.06 (1.03–1.08) for overall survival versus 1.14 (1.09–1.20) for non–overall-survival endpoints (interaction P = 0.042).")
bullet(doc, "Immunotherapy trials had more nonproportional hazards (56.5% vs 15.7%; odds ratio 6.96) but no larger hazard-ratio–RMST ratio (1.07 vs 1.11; P = 0.296).")
bullet(doc, "Reconstruction was within 5% in 150/158 trials (94.9%); the 125-trial sensitivity excluding the 6 methodological exceptions gave 1.10 (95% CI 1.07–1.13).")
doc.save(os.path.join(OUT, "Highlights.docx"))

# ---------------- Cover letter ----------------
doc = new_doc()
para(doc, "Cover Letter", bold=True, size=12)
para(doc, "Dear Editor-in-Chief,")
para(doc, "We submit the manuscript entitled “" + TITLE + "” for consideration as an Original Research article in the Journal of Clinical Epidemiology.")
para(doc, "This meta-epidemiological study updates the comparison of the hazard ratio (HR) and the ratio of restricted mean survival time (RMST) by Trinquart and colleagues (J Clin Oncol 2016;34:1813–1819). We reconstructed individual patient data from published Kaplan–Meier curves of phase 3 oncology randomised trials in seven journals. The primary analysis included 131 main-window trials (2015–2025); a separate 2014 calibration cohort included 25 trials and was not pooled, as specified in the registered protocol (https://osf.io/8vsqn/).")
para(doc, "The HR remained 1.10 (95% CI 1.07–1.13) times further from the null than the RMST ratio, consistent with the 1.11 reported in 2016; the 25 calibration trials gave 1.10 (1.03–1.17). The discrepancy was concentrated in non–overall-survival endpoints: 1.06 (1.03–1.08) for overall survival versus 1.14 (1.09–1.20) for non–overall-survival endpoints (interaction P = 0.042). Immunotherapy trials had a much higher prevalence of nonproportional hazards (56.5% vs 15.7%; odds ratio 6.96) but did not show a larger HR–RMST discrepancy (1.07 vs 1.11; P = 0.296).")
para(doc, "The manuscript is directly relevant to the Journal’s 2025 meta-epidemiological study of time-to-event effect measures (Huang et al., J Clin Epidemiol 2025;186:111900). That study compared seven measures in 46 trials and 52 curves; we extend the question to 131 trials over a decade, focus on the overall-survival versus non–overall-survival contrast, and include a separate 2014 calibration cohort. Both studies indicate that RMST-based relative measures are not interchangeable with the HR.")
para(doc, "The study was pre-registered, the 5% reconstruction rule and its 6 methodological exceptions are reported, and the primary estimate was robust across sensitivity analyses (1.10, 95% CI 1.07–1.13, in the 125-trial sensitivity excluding the 6 methodological exceptions). The manuscript has not been published and is not under consideration elsewhere. All authors have approved the submission and declare no competing interests.")
para(doc, "Sincerely,")
para(doc, "Lei Feng, MD")
para(doc, "Division of Biliary Surgery, Department of General Surgery, West China Hospital, Sichuan University")
para(doc, "Email: fenglei@wchscu.cn")
doc.save(os.path.join(OUT, "Cover Letter.docx"))

# ---------------- CRediT ----------------
doc = new_doc()
para(doc, "Author contributions (CRediT)", bold=True, size=12)
para(doc, "Lei Feng: Conceptualization, Methodology, Data curation, Formal analysis, Investigation, Writing – original draft, Writing – review and editing, Supervision.")
para(doc, "Bei Li: Investigation, Data curation, Validation.")
para(doc, "Kui Yao: Investigation, Data curation, Validation.")
para(doc, "Liping Chen: Investigation, Data curation, Validation, adjudication of disagreements.")
para(doc, "All authors approved the final version of the manuscript.")
doc.save(os.path.join(OUT, "credit_author_contributions.docx"))

print("saved highlights, cover letter, CRediT")