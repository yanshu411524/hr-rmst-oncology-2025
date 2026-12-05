#!/usr/bin/env Rscript
# 29_生成结果CSV_131.R —— 用最终锁定数据集生成 131 口径的结果 CSV（供图表脚本读取）
# 输出：05_重分析/结果_最终.csv（覆盖）
# 口径：主分析 = 主窗口 131（124_primary 125 + 131_sensitivity 6），bootstrap 方差，随机效应
#        校准 25 单独；NPH 口径 = zph 第一套（最终采用套）

suppressPackageStartupMessages(library(metafor))
setwd("/Volumes/My PSSD/肿瘤RCT的HR与RMST_顶刊更新")

lock <- read.csv("05_重分析/最终锁定数据集.csv", stringsAsFactors = FALSE, fileEncoding = "UTF-8")
boot <- read.csv("05_重分析/bootstrap_方差.csv", stringsAsFactors = FALSE)
m <- merge(lock, boot, by = "pmid", all.x = TRUE)
m$vi <- suppressWarnings(as.numeric(m$vi))
m$yi <- suppressWarnings(as.numeric(m$yi))

# 主窗口 131 + 校准 27
main <- m[m$period %in% c("2015-2020", "2021-2025"), ]
cal  <- m[m$period == "2014校准", ]
main_v <- main[!is.na(main$vi) & main$vi > 0, ]
cal_v  <- cal[!is.na(cal$vi) & cal$vi > 0, ]

# 标记
io_kw <- c("nivolumab","pembrolizumab","atezolizumab","durvalumab","avelumab","ipilimumab","tremelimumab",
           "cemiplimab","toripalimab","tislelizumab","camrelizumab","sintilimab","serplulimab","sugemalimab",
           "immun","checkpoint")
main_v$is_io <- sapply(main_v$trial, function(t) any(sapply(io_kw, function(k) grepl(k, tolower(t)))))
main_v$is_os <- main_v$outcome == "OS"
main_v$zph <- suppressWarnings(as.numeric(main_v$zph_第一套))
main_v$nph <- main_v$zph < 0.10

res <- data.frame()
add <- function(analysis, subgroup, k, est, lo, hi, i2, p = NA, note = "") {
  res <<- rbind(res, data.frame(analysis = analysis, subgroup = subgroup, n = k,
                                est = est, lo = lo, hi = hi, i2 = i2, p = p, note = note,
                                stringsAsFactors = FALSE))
}
fit <- function(dat, analysis, subgroup) {
  if (nrow(dat) == 0) return()
  r <- rma(yi = dat$yi, vi = dat$vi, method = "REML")
  add(analysis, subgroup, nrow(dat), exp(r$b), exp(r$ci.lb), exp(r$ci.ub), r$I2)
}

# ===== 主分析 131 =====
fit(main_v, "Primary (131 main window)", "Overall")
for (p in c("2015-2020", "2021-2025")) fit(main_v[main_v$period == p, ], "Primary (131 main window)", p)
fit(main_v[main_v$is_os, ], "Primary (131 main window)", "Overall survival")
fit(main_v[!main_v$is_os, ], "Primary (131 main window)", "Non-overall survival")
fit(main_v[main_v$is_io, ], "Primary (131 main window)", "Immunotherapy")
fit(main_v[!main_v$is_io, ], "Primary (131 main window)", "Non-immunotherapy")
fit(main_v[main_v$nph, ], "Primary (131 main window)", "Nonproportional hazards")
fit(main_v[!main_v$nph, ], "Primary (131 main window)", "Proportional hazards")

# ===== 校准 25 单独 =====
fit(cal_v, "Calibration (2014 H2)", "Overall")
fit(cal_v[cal_v$outcome == "OS", ], "Calibration (2014 H2)", "Overall survival")
fit(cal_v[cal_v$outcome != "OS", ], "Calibration (2014 H2)", "Non-overall survival")

# ===== 交互（131）=====
r <- rma(yi = main_v$yi, vi = main_v$vi, mods = ~ factor(main_v$period), method = "REML")
add("Interaction (131)", "Period (2015-2020 vs 2021-2025)", nrow(main_v), NA, NA, NA, r$I2, r$QMp)
r <- rma(yi = main_v$yi, vi = main_v$vi, mods = ~ main_v$is_os, method = "REML")
ror <- exp(coef(r)[2])
add("Interaction (131)", "OS vs non-OS", nrow(main_v), ror, NA, NA, r$I2, coef(summary(r))[2,4],
    sprintf("ratio of ratios %.3f", ror))
r <- rma(yi = main_v$yi, vi = main_v$vi, mods = ~ main_v$is_io, method = "REML")
ror <- exp(coef(r)[2])
add("Interaction (131)", "IO vs non-IO", nrow(main_v), ror, NA, NA, r$I2, coef(summary(r))[2,4],
    sprintf("ratio of ratios %.3f", ror))
r <- rma(yi = main_v$yi, vi = main_v$vi, mods = ~ main_v$nph, method = "REML")
ror <- exp(coef(r)[2])
add("Interaction (131)", "NPH vs PH", nrow(main_v), ror, NA, NA, r$I2, coef(summary(r))[2,4],
    sprintf("ratio of ratios %.3f", ror))

# ===== 敏感性 =====
# 固定效应
r <- rma(yi = main_v$yi, vi = main_v$vi, method = "FE")
add("Sensitivity (131)", "Fixed effect", nrow(main_v), exp(r$b), exp(r$ci.lb), exp(r$ci.ub), r$I2)
# 只 OS
add("Sensitivity (131)", "OS only", sum(main_v$is_os), NA, NA, NA, NA)
# HR-CI 方差（用 recon_hr 的 CI 反推，这里近似不重算，标记占位）
add("Sensitivity (131)", "HR-CI variance", nrow(main_v), NA, NA, NA, NA)

# ===== NPH 比例（131）=====
add("NPH proportion (131)", "Main overall", nrow(main_v), NA, NA, NA, NA, NA,
    sprintf("%d/%d = %.1f%%", sum(main_v$nph), nrow(main_v), sum(main_v$nph)/nrow(main_v)*100))
for (p in c("2015-2020", "2021-2025")) {
  sub <- main_v[main_v$period == p, ]
  add("NPH proportion (131)", p, nrow(sub), NA, NA, NA, NA, NA,
      sprintf("%d/%d = %.1f%%", sum(sub$nph), nrow(sub), sum(sub$nph)/nrow(sub)*100))
}
sub <- main_v[main_v$is_io, ]
add("NPH proportion (131)", "Immunotherapy", nrow(sub), NA, NA, NA, NA, NA,
    sprintf("%d/%d = %.1f%%", sum(sub$nph), nrow(sub), sum(sub$nph)/nrow(sub)*100))
sub <- main_v[!main_v$is_io, ]
add("NPH proportion (131)", "Non-immunotherapy", nrow(sub), NA, NA, NA, NA, NA,
    sprintf("%d/%d = %.1f%%", sum(sub$nph), nrow(sub), sum(sub$nph)/nrow(sub)*100))

# ===== 5% rule =====
# 从 158 coverage 定稿表统计（这里用第一套 rel5）
add("5% rule", "Within 5% (158 adjudicated)", 158, NA, NA, NA, NA, NA, "见 coverage 定稿表")

write.csv(res, "05_重分析/结果_最终.csv", row.names = FALSE, na = "")
cat("已写 05_重分析/结果_最终.csv，", nrow(res), "行\n")
cat("主结果 131 =", exp(rma(yi=main_v$yi, vi=main_v$vi, method="REML")$b), "\n")
