#!/usr/bin/env Rscript
# 28_主分析_最终锁定.R
# 最终主分析，严格遵守 OSF 注册口径：
#   主分析队列 = 主窗口 131（124_primary 125 + 131_sensitivity 6，period 2015-2020 / 2021-2025）
#   2014 校准 27 单独报告，不并入主合并
#   主结果 = 每项 HR/RMST 之比（hr_fav / rmst_ratio）随机效应合并（bootstrap 方差）
#   决策已落地：33189178 移入 primary（HR 0.6678）；28687830 pub_hr 更正 0.90
#   NPH 口径：zph 取最终采用套（= 第一套 zph_第一套）

suppressPackageStartupMessages({
  library(metafor)
})

HERE <- "/Volumes/My PSSD/肿瘤RCT的HR与RMST_顶刊更新"
setwd(HERE)

lock <- read.csv("05_重分析/最终锁定数据集.csv", stringsAsFactors = FALSE, fileEncoding = "UTF-8")
boot <- read.csv("OSF_上传包/bootstrap_方差.csv", stringsAsFactors = FALSE)

# 合并
m <- merge(lock, boot, by = "pmid", all.x = TRUE)
m$vi <- suppressWarnings(as.numeric(m$vi))

# 主窗口（period 2015-2020 或 2021-2025）= 131，全部有 vi
main <- m[m$period %in% c("2015-2020", "2021-2025"), ]
cal  <- m[m$period == "2014校准", ]

# 只保留 vi 有效的
main_v <- main[!is.na(main$vi) & main$vi > 0, ]
cal_v  <- cal[!is.na(cal$vi) & cal$vi > 0, ]

cat("===== 最终主分析 =====\n")
cat(sprintf("主窗口 meta 队列: %d 项\n", nrow(main_v)))
cat(sprintf("校准 meta 队列: %d 项\n", nrow(cal_v)))

# 主结果：主窗口 131 随机效应合并
res_main <- rma(yi = main_v$yi, vi = main_v$vi, method = "REML")
cat("\n--- 主结果（主窗口 131）---\n")
cat(sprintf("  合并 ratio = %.4f (95%% CI %.4f - %.4f)\n",
            exp(res_main$b), exp(res_main$ci.lb), exp(res_main$ci.ub)))
cat(sprintf("  I^2 = %.1f%%\n", res_main$I2))
cat(sprintf("  p = %s\n", format.pval(res_main$pval)))

# 校准 25 单独
res_cal <- rma(yi = cal_v$yi, vi = cal_v$vi, method = "REML")
cat("\n--- 校准（2014 下半年，25 项，单独报告）---\n")
cat(sprintf("  合并 ratio = %.4f (95%% CI %.4f - %.4f)\n",
            exp(res_cal$b), exp(res_cal$ci.lb), exp(res_cal$ci.ub)))
cat(sprintf("  I^2 = %.1f%%\n", res_cal$I2))

# 亚组：时期（主窗口内）
cat("\n--- 亚组：时期 ---\n")
for (p in c("2015-2020", "2021-2025")) {
  idx <- which(main_v$period == p)
  if (length(idx) > 0) {
    r <- rma(yi = main_v$yi[idx], vi = main_v$vi[idx], method = "REML")
    cat(sprintf("  %s: ratio=%.4f (%.4f-%.4f), n=%d\n",
                p, exp(r$b), exp(r$ci.lb), exp(r$ci.ub), length(idx)))
  }
}
r_period <- rma(yi = main_v$yi, vi = main_v$vi, mods = ~ factor(main_v$period), method = "REML")
cat(sprintf("  时期间差异 p = %s\n", format.pval(r_period$QMp)))

# 亚组：OS vs 非OS（主窗口内）
cat("\n--- 亚组：OS vs 非OS ---\n")
main_v$is_os <- main_v$outcome == "OS"
r_os <- rma(yi = main_v$yi[main_v$is_os], vi = main_v$vi[main_v$is_os], method = "REML")
r_non <- rma(yi = main_v$yi[!main_v$is_os], vi = main_v$vi[!main_v$is_os], method = "REML")
cat(sprintf("  OS: ratio=%.4f (%.4f-%.4f), n=%d\n",
            exp(r_os$b), exp(r_os$ci.lb), exp(r_os$ci.ub), sum(main_v$is_os)))
cat(sprintf("  非OS: ratio=%.4f (%.4f-%.4f), n=%d\n",
            exp(r_non$b), exp(r_non$ci.lb), exp(r_non$ci.ub), sum(!main_v$is_os)))
r_os_mod <- rma(yi = main_v$yi, vi = main_v$vi, mods = ~ main_v$is_os, method = "REML")
cat(sprintf("  OS vs 非OS 交互 p = %s\n", format.pval(coef(summary(r_os_mod))[2,4])))

# 亚组：IO vs 非IO（主窗口内）
cat("\n--- 亚组：IO vs 非IO ---\n")
# 用 trial 关键词识别 IO（与最终锁定数据集一致的识别法）
io_kw <- c("nivolumab","pembrolizumab","atezolizumab","durvalumab","avelumab","ipilimumab","tremelimumab",
           "cemiplimab","toripalimab","tislelizumab","camrelizumab","sintilimab","serplulimab","sugemalimab",
           "immun","checkpoint")
main_v$is_io <- sapply(main_v$trial, function(t) any(sapply(io_kw, function(k) grepl(k, tolower(t)))))
r_io <- rma(yi = main_v$yi[main_v$is_io], vi = main_v$vi[main_v$is_io], method = "REML")
r_non_io <- rma(yi = main_v$yi[!main_v$is_io], vi = main_v$vi[!main_v$is_io], method = "REML")
cat(sprintf("  IO: ratio=%.4f (%.4f-%.4f), n=%d\n",
            exp(r_io$b), exp(r_io$ci.lb), exp(r_io$ci.ub), sum(main_v$is_io)))
cat(sprintf("  非IO: ratio=%.4f (%.4f-%.4f), n=%d\n",
            exp(r_non_io$b), exp(r_non_io$ci.lb), exp(r_non_io$ci.ub), sum(!main_v$is_io)))
r_io_mod <- rma(yi = main_v$yi, vi = main_v$vi, mods = ~ main_v$is_io, method = "REML")
cat(sprintf("  IO vs 非IO 交互 p = %s\n", format.pval(coef(summary(r_io_mod))[2,4])))

# NPH 比例（主窗口，zph 取第一套）
cat("\n--- NPH 比例（主窗口 131，zph 第一套）---\n")
main_v$zph <- suppressWarnings(as.numeric(main_v$zph_第一套))
main_zph <- main_v[!is.na(main_v$zph), ]
nph <- sum(main_zph$zph < 0.10)
cat(sprintf("  NPH: %d/%d = %.1f%%\n", nph, nrow(main_zph), nph/nrow(main_zph)*100))

# 保存结果
sink("05_重分析/主结果_最终锁定.txt")
cat("===== 最终主分析（主窗口 131 + 校准 25 单独）=====\n")
cat(sprintf("主窗口合并 ratio = %.4f (95%% CI %.4f - %.4f), I2=%.1f%%, n=%d\n",
            exp(res_main$b), exp(res_main$ci.lb), exp(res_main$ci.ub), res_main$I2, nrow(main_v)))
cat(sprintf("校准合并 ratio = %.4f (95%% CI %.4f - %.4f), I2=%.1f%%, n=%d\n",
            exp(res_cal$b), exp(res_cal$ci.lb), exp(res_cal$ci.ub), res_cal$I2, nrow(cal_v)))
cat(sprintf("OS: %.4f (%.4f-%.4f)\n", exp(r_os$b), exp(r_os$ci.lb), exp(r_os$ci.ub)))
cat(sprintf("非OS: %.4f (%.4f-%.4f)\n", exp(r_non$b), exp(r_non$ci.lb), exp(r_non$ci.ub)))
cat(sprintf("OS vs 非OS 交互 p = %s\n", format.pval(coef(summary(r_os_mod))[2,4])))
cat(sprintf("NPH: %d/%d = %.1f%%\n", nph, nrow(main_zph), nph/nrow(main_zph)*100))
sink()
cat("\n结果已存 05_重分析/主结果_最终锁定.txt\n")
