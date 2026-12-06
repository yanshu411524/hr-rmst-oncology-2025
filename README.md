# HR versus RMST in oncology trials, 2015–2025 — data and code

This repository contains the trial-level dataset, analysis code, search strategy, protocol, and adjudication records for the manuscript:

> Hazard ratios remain more optimistic than restricted mean survival time ratios in oncology randomised trials a decade on: a meta-epidemiological study of 131 trials, 2015–2025.

**Protocol / registration:** https://osf.io/8vsqn/

The primary analysis is the **131 main-window** set (125 trials meeting the 5% reconstruction rule plus 6 methodological exceptions). A **125-trial sensitivity** analysis excludes the 6 methodological exceptions; this is the protocol-concordant analysis. The **2014 calibration cohort (25 trials)** is reported separately and is not pooled.

## Repository contents

```
data/
  trial_level_dataset.csv     one row per adjudicated trial (n = 158; analysis_set column)
  结果_最终.csv                all reported estimates: primary (131), subgroups, interactions,
                              multivariable meta-regression, sensitivity, NPH (exact CIs)
  主表_汇总.csv                trial-level reconstruction table (working version)
  bootstrap_方差_采用IPD.csv   observed log ratio and bootstrap variance from the adopted IPD
  次要结果_采用IPD.csv         significance disagreement and direction reversal (adopted IPD)
  图5_校准数据.csv             values plotted in Figure 5B
  补充图_S2_累积数据.csv        cumulative estimates plotted in Figure S2
analysis_code/                search, screening, reconstruction summary, bootstrap, meta-analysis,
                              secondary analysis, figure, table, and manuscript scripts
search/检索式.md              PubMed search strategy
protocol/Protocol.pdf         registered protocol
adjudication/                 two-reviewer agreement records; 5% exception assessment;
                              attempted rescue of 33189178/27932229
figures/                      Figure 1–5 (PNG + PDF)
tables/Table 1.docx          Table 1
  tables/Table 2.docx          Table 2
```

## Dataset columns

| Column | Meaning |
|---|---|
| `pmid` | PubMed identifier |
| `analysis_set` | `124_primary` (n = 125; the 5%-rule-met set, so named historically), `131_sensitivity` (n = 6; methodological exceptions), `calibration`, or `calibration_no_variance` |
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
| `log_ratio` | Observed `log(ratio)` from the adopted reconstruction (the effect size pooled) |
| `bootstrap_vi` | Bootstrap variance of `log(ratio)` (200 resamples of the adopted IPD at the fixed horizon `tstar`); `NA` for the 2 calibration trials without IPD |
| `ipd_source` | Working-file path of the adopted reconstruction (files available on request) |
| `is_os` | `1` for overall survival |
| `is_io` | `1` if the experimental arm contains an immune checkpoint inhibitor |
| `significance_disagreement` | Corrected secondary outcome (HR 95% CI vs RMST difference P) |
| `direction_reversal` | Corrected secondary outcome (opposite sides of the null) |

## Reproduce

Run order:

1. `00_检索_PubMed.py` — PubMed search (main window and 2014 calibration).
2. `00_生成筛选表.py` — screening tables.
3. `01_汇总数据.py` — assemble the trial-level reconstruction table.
4. `36_bootstrap_采用IPD.R` — for each trial, identifies the adopted reconstruction (the IPD that reproduces the locked HR and RMST ratio), computes the observed log ratio, and estimates its bootstrap variance (200 resamples at the fixed horizon; seed 20261201).
5. `37_权威结果_修正版.R` — all reported estimates (primary, subgroups, interactions, multivariable meta-regression, sensitivity analyses, prediction interval, Egger test, NPH with exact CIs); writes `结果_最终.csv`.
6. `38_次要结果_采用IPD.R` — significance disagreement and direction reversal on the adopted IPD.
7. `19_图1_PRISMA_规范版.py`, `20_图2_森林_最终.py`, `21_图3_NPH_最终.py`, `22_图4_散点_最终.py`, `16_修正_图5_校准一致性.py` — figures.
8. `23_表1表2_最终.py`, `26_正文_最终_clean.py`, `27_配套_最终.py` — tables and submission documents.

The scripts use absolute paths from the working project. To reproduce elsewhere, set the working directory to a folder containing `data/` and `analysis_code/`, or update the `HERE`/`setwd()` paths at the top of each script.

## Key results

- Primary (131 main window): pooled HR/RMST ratio **1.10 (95% CI 1.07–1.12)**, I² = 78.3%; 95% prediction interval 0.91–1.32.
- 2015–2020 (70) **1.11 (1.07–1.15)** vs 2021–2025 (61) **1.09 (1.06–1.12)**, interaction P = 0.65 (prespecified).
- 125-trial sensitivity (protocol-concordant): **1.09 (1.07–1.12)**, I² = 79.3%.
- 2014 calibration (25): **1.07 (1.03–1.12)**, I² = 84.9%; not pooled.
- Exploratory: OS (53) **1.06 (1.04–1.08)** vs non-OS (78) **1.13 (1.09–1.17)**, interaction P = 0.023 (multivariable P = 0.036); immunotherapy (23) **1.10** vs non-immunotherapy (108) **1.10**, P = 0.93.
- Nonproportional hazards: 30/131 (22.9%, exact 95% CI 16.0–31.1); immunotherapy 12/23 (52.2%) vs 18/108 (16.7%), OR 5.36.
- 5% rule: **150/158 (94.9%)** within 5%; 8/158 (5.1%) methodological exceptions (6 main-window + 2 calibration without variance).
- Secondary: significance disagreement 8/131 (6.1%); direction reversal 3/131 (2.3%).

## Correction log

- 2026-12-06: Before submission, an audit found that the earlier analysis pooled the mean of the bootstrap replicates rather than the observed log ratio, sometimes from a reconstruction other than the adopted one, and with a horizon that varied across resamples. `36_bootstrap_采用IPD.R` and `37_权威结果_修正版.R` replace the earlier scripts. The headline estimate was unchanged (1.10); subgroup estimates changed (notably period 1.14 vs 1.07 became 1.11 vs 1.09). Immunotherapy classification was corrected (ENRICH removed; COMBI-i added). Secondary outcomes were recomputed on the adopted IPD and were unchanged.

## What is not included

Raw publisher PDFs and the per-curve digitized coordinate files are not redistributed because of publisher copyright and size. Per-curve coordinates and the reconstruction working files are available from the corresponding author on reasonable request.

## AI use

A language model provided limited technical assistance with data checking and code checking. The authors made all scientific decisions, eligibility adjudications, reconstruction adoptions, and interpretations, and verified all outputs. The manuscript contains a brief “Use of artificial intelligence” statement.

## License

- Code: MIT (see `LICENSE`).
- Trial-level dataset: CC BY 4.0 (see `DATA_LICENSE.md`).

## Contact

Corresponding author: Liping Chen, MD — Division of Biliary Surgery, Department of General Surgery, West China Hospital, Sichuan University, Chengdu 610041, Sichuan, China. Email: chenliping@scu.edu.cn. Tel: +86-18980606339. ORCID: 0009-0001-0310-285X.
