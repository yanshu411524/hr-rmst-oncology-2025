# HR versus RMST in oncology trials, 2015–2025 — data and code

This repository contains the trial-level dataset, analysis code, search strategy, protocol, and adjudication records for the manuscript:

> Hazard ratios remain more optimistic than restricted mean survival time ratios in oncology randomised trials, 2015–2025: a meta-epidemiological study of 124 trials with optimism concentrated in non–overall-survival endpoints.

**Protocol / registration:** https://osf.io/8vsqn/

The primary analysis is the **124 strict** set (main-window trials meeting the 5% reconstruction rule). A **131-trial sensitivity** includes the 7 methodological exceptions. The **2014 calibration cohort (25 trials)** is reported separately and is not pooled.

## Repository contents

```
data/
  trial_level_dataset.csv     one row per adjudicated trial (n = 158; analysis_set column)
  结果_最终.csv                primary, subgroup, interaction, NPH, sensitivity estimates
  主表_汇总.csv                trial-level reconstruction table
  bootstrap_方差.csv           bootstrap variance (200 resamples)
  次要结果_修正.csv            corrected significance-disagreement/direction-reversal
  图5_校准数据.csv             values plotted in Figure 5B
analysis_code/                search, screening, reconstruction summary, bootstrap, meta-analysis,
                              secondary analysis, figure, table, and manuscript scripts
search/检索式.md              PubMed search strategy
protocol/Protocol.pdf         registered protocol
adjudication/                 7 two-reviewer agreement records; 5% exception assessment;
                              attempted rescue of 33189178/27932229
figures/                      Figure 1–5 (PNG + PDF)
tables/tables.docx            Table 1–2
```

## Dataset columns

| Column | Meaning |
|---|---|
| `pmid` | PubMed identifier |
| `analysis_set` | `124_primary`, `131_sensitivity`, `calibration`, or `calibration_no_variance` |
| `period` | `2015-2020`, `2021-2025`, or `2014校准` (calibration) |
| `outcome` | Selected time-to-event outcome (OS if available; otherwise the trial's primary time-to-event outcome) |
| `trial` | Short trial description |
| `pub_hr` | Published hazard ratio for the selected outcome |
| `recon_hr` | Reconstructed hazard ratio (adopted reconstruction) |
| `recon_hr_lo`, `recon_hr_hi` | 95% CI of the reconstructed HR |
| `rmst_ratio` | RMST ratio (experimental/control; >1 favours experimental) |
| `hr_fav` | Oriented HR (`1/recon_hr`; >1 favours experimental) |
| `ratio` | Primary trial-level ratio: `hr_fav / rmst_ratio` |
| `zph_p` | Grambsch–Therneau proportional-hazards test P value |
| `nph` | `1` if `zph_p < 0.10`, `0` otherwise, `NA` if missing |
| `tstar` | RMST horizon (minimum of the largest observed event time in the two arms) |
| `rmst_arm0`, `rmst_arm1` | RMST in control and experimental arms |
| `adjudication` | Which reconstruction was adopted and why |
| `bootstrap_vi` | Bootstrap variance of `log(ratio)`; `NA` for the 2 calibration trials without IPD |
| `is_os` | `1` for overall survival |
| `is_io` | `1` for immunotherapy (keyword-based classification) |
| `significance_disagreement` | Corrected secondary outcome (HR 95% CI vs RMST difference P) |
| `direction_reversal` | Corrected secondary outcome (opposite sides of the null) |

## Reproduce

Run order:

1. `00_检索_PubMed.py` — PubMed search (main window and 2014 calibration).
2. `00_生成筛选表.py` — screening tables.
3. `01_汇总数据.py` — assemble the trial-level reconstruction table.
4. `04_bootstrap_方差.R` — bootstrap variance (200 resamples; seed 20261201).
5. `28_主分析_124.R` — final 124-strict primary, subgroup, interaction, NPH, and sensitivity estimates.
6. `18_次要结果_修正.R` — corrected secondary outcomes using the adopted IPD.
7. `19_图1_PRISMA_规范版.py`, `20_图2_森林_最终.py`, `21_图3_NPH_最终.py`, `22_图4_散点_最终.py`, `16_修正_图5_校准一致性.py` — figures.
8. `23_表1表2_最终.py`, `26_正文_最终_clean.py`, `27_配套_最终.py` — tables and submission documents.

The scripts use absolute paths from the working project. To reproduce elsewhere, set the working directory to a folder containing `data/` and `analysis_code/`, or update the `HERE`/`setwd()` paths at the top of each script.

## Key results

- Primary (124 strict): pooled HR/RMST ratio **1.09 (95% CI 1.07–1.12)**, I² = 83.7%.
- 131-trial sensitivity including the 7 methodological exceptions: **1.10 (1.07–1.12)**, I² = 82.7%.
- 2014 calibration (25): **1.07 (1.03–1.11)**, I² = 84.7%; not pooled.
- OS (51) **1.06 (1.04–1.08)** vs non-OS (73) **1.13 (1.08–1.17)**, interaction P = 0.031.
- 5% rule: **149/158 (94.3%)** within 5%; 7/156 (4.5%) methodological exceptions.
- Secondary: significance disagreement 8/124 (6.5%); direction reversal 3/124 (2.4%).

## What is not included

Raw publisher PDFs and the per-curve digitized coordinate files are not redistributed because of publisher copyright and size. Per-curve coordinates and the reconstruction working files are available from the corresponding author on reasonable request.

## AI use

A language model provided limited technical assistance with data checking and code checking. The authors made all scientific decisions, eligibility adjudications, reconstruction adoptions, and interpretations, and verified all outputs. The manuscript contains a brief “Use of artificial intelligence” statement.

## License

- Code: MIT (see `LICENSE`).
- Trial-level dataset: CC BY 4.0 (see `DATA_LICENSE.md`).

## Contact

Lei Feng, MD — Division of Biliary Surgery, Department of General Surgery, West China Hospital, Sichuan University, Chengdu 610041, Sichuan, China. Email: fenglei@wchscu.cn. ORCID: 0009-0005-0259-5807.
