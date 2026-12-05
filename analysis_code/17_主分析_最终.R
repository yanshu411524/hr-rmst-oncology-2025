#!/usr/bin/env Rscript
# 17_主分析_最终.R —— 锁定 131 主窗口 + 25 校准（不合并）的最终数字
# 输出：05_重分析/结果_最终.csv
# 口径：
#   主分析 = 主窗口 2015-2025，bootstrap 方差，随机效应
#   校准 25 = 单独报告，不进入主合并
#   敏感性1 = 严格排除 5% 规则外的 8 项（主窗口 123）
#   敏感性2 = 只排除重描仍 >5% 的 1 项，回纳 7 项方法学例外（主窗口 130）
#   敏感性3 = 全部 156（主 131 + 校准 25），仅作对照

suppressPackageStartupMessages(library(metafor))
setwd("/Volumes/My PSSD/肿瘤RCT的HR与RMST_顶刊更新")
boot <- read.csv("05_重分析/bootstrap_方差.csv", stringsAsFactors = FALSE)
d <- read.csv("05_重分析/主表_汇总.csv", stringsAsFactors = FALSE, fileEncoding = "UTF-8")
m <- merge(boot, d, by = "pmid", all.x = TRUE)
m <- m[!is.na(m$vi) & m$vi > 0, ]

io_kw <- c("nivolumab","pembrolizumab","atezolizumab","durvalumab","avelumab","ipilimumab","tremelimumab",
           "cemiplimab","toripalimab","tislelizumab","camrelizumab","sintilimab","serplulimab",
           "sugemalimab","immun","checkpoint","adebrelimab","envafolimab","zimberelimab","dostarlimab",
           "retifanlimab","pucotenlimab","cadonilimab","penpulimab","cosibelimab","balstilimab","prolgolimab")
m$is_io <- sapply(m$trial, function(t) any(sapply(io_kw, function(k) grepl(k, tolower(t)))))
m$is_os <- m$outcome == "OS"
m$zph <- suppressWarnings(as.numeric(m$zph_p))
m$nph <- m$zph < 0.10
m$rel5 <- abs(m$recon_hr - m$pub_hr) / m$pub_hr
m$fail5 <- !is.na(m$rel5) & m$rel5 > 0.05

main <- m[m$period != "2014校准", ]
cal  <- m[m$period == "2014校准", ]

res <- data.frame()
add <- function(analysis, subgroup, k, est, lo, hi, i2, p, note = "") {
  res <<- rbind(res, data.frame(analysis = analysis, subgroup = subgroup, n = k,
                                est = est, lo = lo, hi = hi, i2 = i2, p = p, note = note,
                                stringsAsFactors = FALSE))
}
fit <- function(dat, analysis, subgroup, note = "") {
  r <- rma(yi = dat$yi, vi = dat$vi, method = "REML")
  add(analysis, subgroup, nrow(dat), exp(r$b), exp(r$ci.lb), exp(r$ci.ub), r$I2, NA, note)
}

# 主分析 131
fit(main, "Primary (main window)", "Overall")
for (p in c("2015-2020", "2021-2025")) fit(main[main$period == p, ], "Primary (main window)", p)
fit(main[main$is_os, ], "Primary (main window)", "Overall survival")
fit(main[!main$is_os, ], "Primary (main window)", "Non-overall survival")
fit(main[main$is_io, ], "Primary (main window)", "Immunotherapy")
fit(main[!main$is_io, ], "Primary (main window)", "Non-immunotherapy")
fit(main[main$nph & !is.na(main$nph), ], "Primary (main window)", "Nonproportional hazards")
fit(main[!main$nph & !is.na(main$nph), ], "Primary (main window)", "Proportional hazards")

# 校准 25
fit(cal, "Calibration (2014 H2)", "Overall")
fit(cal[cal$is_os, ], "Calibration (2014 H2)", "Overall survival")
fit(cal[!cal$is_os, ], "Calibration (2014 H2)", "Non-overall survival")

# 交互
r <- rma(yi = main$yi, vi = main$vi, mods = ~ factor(main$period), method = "REML")
add("Interaction", "Period (2015-2020 vs 2021-2025)", nrow(main), NA, NA, NA, r$I2, r$QMp)
r <- rma(yi = main$yi, vi = main$vi, mods = ~ main$is_os, method = "REML")
add("Interaction", "OS vs non-OS", nrow(main), exp(r$b[1]), NA, NA, r$I2, coef(summary(r))[2, 4],
    sprintf("ratio of ratios %.3f (%.3f-%.3f)", exp(r$b[2]),
            exp(r$b[2] - 1.96 * sqrt(vcov(r)[2, 2])), exp(r$b[2] + 1.96 * sqrt(vcov(r)[2, 2]))))
r <- rma(yi = main$yi, vi = main$vi, mods = ~ main$is_io, method = "REML")
add("Interaction", "IO vs non-IO", nrow(main), exp(r$b[1]), NA, NA, r$I2, coef(summary(r))[2, 4],
    sprintf("ratio of ratios %.3f (%.3f-%.3f)", exp(r$b[2]),
            exp(r$b[2] - 1.96 * sqrt(vcov(r)[2, 2])), exp(r$b[2] + 1.96 * sqrt(vcov(r)[2, 2]))))
r <- rma(yi = main$yi, vi = main$vi, mods = ~ main$nph, method = "REML")
add("Interaction", "NPH vs PH", nrow(main), exp(r$b[1]), NA, NA, r$I2, coef(summary(r))[2, 4],
    sprintf("ratio of ratios %.3f (%.3f-%.3f)", exp(r$b[2]),
            exp(r$b[2] - 1.96 * sqrt(vcov(r)[2, 2])), exp(r$b[2] + 1.96 * sqrt(vcov(r)[2, 2]))))

# 敏感性
strict <- main[!main$fail5, ]
fit(strict, "Sensitivity: strict 5% rule", "Overall", "Excludes all 8 trials outside 5%")
exc7 <- main[!(main$pmid == "29856685"), ]
fit(exc7, "Sensitivity: 7 exceptions retained", "Overall", "Excludes redrawn 29856685 only")
all156 <- m
fit(all156, "Sensitivity: all 156", "Overall", "Main 131 + calibration 25; not primary")
r <- rma(yi = main$yi, vi = main$vi, method = "FE")
add("Sensitivity: fixed effect", "Overall", nrow(main), exp(r$b), exp(r$ci.lb), exp(r$ci.ub), r$I2, NA)
se <- (log(main$recon_hr_hi) - log(main$recon_hr_lo)) / (2 * 1.96)
ok <- !is.na(se) & se > 0
r <- rma(yi = log(main$ratio[ok]), vi = se[ok]^2, method = "REML")
add("Sensitivity: HR-CI variance", "Overall", sum(ok), exp(r$b), exp(r$ci.lb), exp(r$ci.ub), r$I2, NA)
fit(main[main$is_os, ], "Sensitivity: OS only", "Overall")

# NPH 比例与 Fisher
nph_tab <- function(dat) c(sum(dat$nph, na.rm = TRUE), sum(!is.na(dat$nph)))
add("NPH proportion", "Main overall", nph_tab(main)[2], NA, NA, NA, NA, NA,
    sprintf("%d/%d = %.1f%%", nph_tab(main)[1], nph_tab(main)[2], nph_tab(main)[1] / nph_tab(main)[2] * 100))
for (p in c("2015-2020", "2021-2025")) {
  x <- nph_tab(main[main$period == p, ])
  add("NPH proportion", p, x[2], NA, NA, NA, NA, NA, sprintf("%d/%d = %.1f%%", x[1], x[2], x[1] / x[2] * 100))
}
x <- nph_tab(cal); add("NPH proportion", "Calibration 2014 H2", x[2], NA, NA, NA, NA, NA,
                       sprintf("%d/%d = %.1f%%", x[1], x[2], x[1] / x[2] * 100))
for (lab in c("Immunotherapy", "Non-immunotherapy")) {
  dat <- if (lab == "Immunotherapy") main[main$is_io, ] else main[!main$is_io, ]
  x <- nph_tab(dat); add("NPH proportion", lab, x[2], NA, NA, NA, NA, NA,
                         sprintf("%d/%d = %.1f%%", x[1], x[2], x[1] / x[2] * 100))
}
x1 <- nph_tab(main[main$is_io, ]); x0 <- nph_tab(main[!main$is_io, ])
ft <- fisher.test(matrix(c(x1[1], x1[2] - x1[1], x0[1], x0[2] - x0[1]), nrow = 2, byrow = TRUE))
add("NPH proportion", "IO vs non-IO Fisher", NA, ft$estimate, ft$conf.int[1], ft$conf.int[2], NA, ft$p.value,
    "Odds ratio (95% CI), main window")
ft2 <- fisher.test(matrix(c(13, 10, 23, 110), nrow = 2, byrow = TRUE))
add("NPH proportion", "IO vs non-IO Fisher (all 156)", NA, ft2$estimate, ft2$conf.int[1], ft2$conf.int[2], NA, ft2$p.value,
    "Odds ratio (95% CI), includes calibration")

# 5% 规则计数
add("5% rule", "Within 5%", nrow(m), NA, NA, NA, NA, NA,
    sprintf("%d/%d = %.1f%%", sum(!m$fail5), nrow(m), sum(!m$fail5) / nrow(m) * 100))
add("5% rule", "Outside 5%", nrow(m), NA, NA, NA, NA, NA,
    sprintf("%d/%d; %d exceptions + %d redraw", sum(m$fail5), nrow(m),
            sum(m$fail5 & grepl("例外", m$adjudication)), sum(m$fail5 & !grepl("例外", m$adjudication))))

write.csv(res, "05_重分析/结果_最终.csv", row.names = FALSE, fileEncoding = "UTF-8")
cat("saved 05_重分析/结果_最终.csv\n")
print(res[, c("analysis", "subgroup", "n", "est", "lo", "hi", "i2", "p")], row.names = FALSE)
