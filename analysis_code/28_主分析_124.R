#!/usr/bin/env Rscript
# 28_主分析_124.R —— 最终口径：124 strict（131 减 7 项 5% 例外）
# 29856685 用重描 IPD（0.2099, RMST 1.5577, t*=36, bootstrap vi 0.07354555）
# 主分析：observed log(ratio) + bootstrap vi（不再用 yi=mean(vals)）
# 敏感性：131 含 7 项方法学例外；2014 校准 25 单独
# 输出：05_重分析/结果_最终.csv

suppressPackageStartupMessages(library(metafor))
setwd("/Volumes/My PSSD/肿瘤RCT的HR与RMST_顶刊更新")
boot <- read.csv("05_重分析/bootstrap_方差.csv", stringsAsFactors = FALSE)
d <- read.csv("05_重分析/主表_汇总.csv", stringsAsFactors = FALSE, fileEncoding = "UTF-8")
m <- merge(boot, d, by = "pmid", all.x = TRUE)
m <- m[!is.na(m$vi) & m$vi > 0, ]
m$yi_obs <- log(m$ratio)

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
exc <- c("34133211","36522207","26874885","41037766","32343890","33189178","27932229")
strict <- main[!main$pmid %in% exc, ]

res <- data.frame()
add <- function(analysis, subgroup, k, est, lo, hi, i2, p, note = "") {
  res <<- rbind(res, data.frame(analysis = analysis, subgroup = subgroup, n = k,
                                est = est, lo = lo, hi = hi, i2 = i2, p = p, note = note,
                                stringsAsFactors = FALSE))
}
fit <- function(dat, analysis, subgroup, note = "") {
  r <- rma(yi = dat$yi_obs, vi = dat$vi, method = "REML")
  add(analysis, subgroup, nrow(dat), exp(r$b), exp(r$ci.lb), exp(r$ci.ub), r$I2, NA, note)
}

# 主分析 124
fit(strict, "Primary (124 strict)", "Overall")
for (p in c("2015-2020", "2021-2025")) fit(strict[strict$period == p, ], "Primary (124 strict)", p)
fit(strict[strict$is_os, ], "Primary (124 strict)", "Overall survival")
fit(strict[!strict$is_os, ], "Primary (124 strict)", "Non-overall survival")
fit(strict[strict$is_io, ], "Primary (124 strict)", "Immunotherapy")
fit(strict[!strict$is_io, ], "Primary (124 strict)", "Non-immunotherapy")
fit(strict[strict$nph & !is.na(strict$nph), ], "Primary (124 strict)", "Nonproportional hazards")
fit(strict[!strict$nph & !is.na(strict$nph), ], "Primary (124 strict)", "Proportional hazards")

# 131 敏感性
fit(main, "Sensitivity (131 with 7 exceptions)", "Overall")
for (p in c("2015-2020", "2021-2025")) fit(main[main$period == p, ], "Sensitivity (131 with 7 exceptions)", p)
fit(main[main$is_os, ], "Sensitivity (131 with 7 exceptions)", "Overall survival")
fit(main[!main$is_os, ], "Sensitivity (131 with 7 exceptions)", "Non-overall survival")
fit(main[main$is_io, ], "Sensitivity (131 with 7 exceptions)", "Immunotherapy")
fit(main[!main$is_io, ], "Sensitivity (131 with 7 exceptions)", "Non-immunotherapy")

# 校准 25
fit(cal, "Calibration (2014 H2)", "Overall")
fit(cal[cal$is_os, ], "Calibration (2014 H2)", "Overall survival")
fit(cal[!cal$is_os, ], "Calibration (2014 H2)", "Non-overall survival")

# 交互（124 与 131）
r <- rma(yi = strict$yi_obs, vi = strict$vi, mods = ~ factor(strict$period), method = "REML")
add("Interaction (124)", "Period (2015-2020 vs 2021-2025)", nrow(strict), NA, NA, NA, r$I2, r$QMp)
r <- rma(yi = strict$yi_obs, vi = strict$vi, mods = ~ strict$is_os, method = "REML")
add("Interaction (124)", "OS vs non-OS", nrow(strict), exp(r$b[1]), NA, NA, r$I2, coef(summary(r))[2, 4],
    sprintf("ratio of ratios %.3f (%.3f-%.3f)", exp(r$b[2]),
            exp(r$b[2] - 1.96 * sqrt(vcov(r)[2, 2])), exp(r$b[2] + 1.96 * sqrt(vcov(r)[2, 2]))))
r <- rma(yi = strict$yi_obs, vi = strict$vi, mods = ~ strict$is_io, method = "REML")
add("Interaction (124)", "IO vs non-IO", nrow(strict), exp(r$b[1]), NA, NA, r$I2, coef(summary(r))[2, 4],
    sprintf("ratio of ratios %.3f (%.3f-%.3f)", exp(r$b[2]),
            exp(r$b[2] - 1.96 * sqrt(vcov(r)[2, 2])), exp(r$b[2] + 1.96 * sqrt(vcov(r)[2, 2]))))
r <- rma(yi = strict$yi_obs, vi = strict$vi, mods = ~ strict$nph, method = "REML")
add("Interaction (124)", "NPH vs PH", nrow(strict), exp(r$b[1]), NA, NA, r$I2, coef(summary(r))[2, 4],
    sprintf("ratio of ratios %.3f (%.3f-%.3f)", exp(r$b[2]),
            exp(r$b[2] - 1.96 * sqrt(vcov(r)[2, 2])), exp(r$b[2] + 1.96 * sqrt(vcov(r)[2, 2]))))

r <- rma(yi = main$yi_obs, vi = main$vi, mods = ~ factor(main$period), method = "REML")
add("Interaction (131)", "Period (2015-2020 vs 2021-2025)", nrow(main), NA, NA, NA, r$I2, r$QMp)
r <- rma(yi = main$yi_obs, vi = main$vi, mods = ~ main$is_os, method = "REML")
add("Interaction (131)", "OS vs non-OS", nrow(main), exp(r$b[1]), NA, NA, r$I2, coef(summary(r))[2, 4],
    sprintf("ratio of ratios %.3f (%.3f-%.3f)", exp(r$b[2]),
            exp(r$b[2] - 1.96 * sqrt(vcov(r)[2, 2])), exp(r$b[2] + 1.96 * sqrt(vcov(r)[2, 2]))))
r <- rma(yi = main$yi_obs, vi = main$vi, mods = ~ main$is_io, method = "REML")
add("Interaction (131)", "IO vs non-IO", nrow(main), exp(r$b[1]), NA, NA, r$I2, coef(summary(r))[2, 4],
    sprintf("ratio of ratios %.3f (%.3f-%.3f)", exp(r$b[2]),
            exp(r$b[2] - 1.96 * sqrt(vcov(r)[2, 2])), exp(r$b[2] + 1.96 * sqrt(vcov(r)[2, 2]))))
r <- rma(yi = main$yi_obs, vi = main$vi, mods = ~ main$nph, method = "REML")
add("Interaction (131)", "NPH vs PH", nrow(main), exp(r$b[1]), NA, NA, r$I2, coef(summary(r))[2, 4],
    sprintf("ratio of ratios %.3f (%.3f-%.3f)", exp(r$b[2]),
            exp(r$b[2] - 1.96 * sqrt(vcov(r)[2, 2])), exp(r$b[2] + 1.96 * sqrt(vcov(r)[2, 2]))))

# 敏感性：固定效应、OS-only、HR-CI 方差
r <- rma(yi = strict$yi_obs, vi = strict$vi, method = "FE")
add("Sensitivity (124)", "Fixed effect", nrow(strict), exp(r$b), exp(r$ci.lb), exp(r$ci.ub), r$I2, NA)
fit(strict[strict$is_os, ], "Sensitivity (124)", "OS only")
se <- (log(strict$recon_hr_hi) - log(strict$recon_hr_lo)) / (2 * 1.96)
ok <- !is.na(se) & se > 0
r <- rma(yi = log(strict$ratio[ok]), vi = se[ok]^2, method = "REML")
add("Sensitivity (124)", "HR-CI variance", sum(ok), exp(r$b), exp(r$ci.lb), exp(r$ci.ub), r$I2, NA)

# NPH 比例与 Fisher
nph_tab <- function(dat) c(sum(dat$nph, na.rm = TRUE), sum(!is.na(dat$nph)))
add("NPH proportion (124)", "Main overall", nph_tab(strict)[2], NA, NA, NA, NA, NA,
    sprintf("%d/%d = %.1f%%", nph_tab(strict)[1], nph_tab(strict)[2], nph_tab(strict)[1] / nph_tab(strict)[2] * 100))
for (p in c("2015-2020", "2021-2025")) {
  x <- nph_tab(strict[strict$period == p, ])
  add("NPH proportion (124)", p, x[2], NA, NA, NA, NA, NA, sprintf("%d/%d = %.1f%%", x[1], x[2], x[1] / x[2] * 100))
}
for (lab in c("Immunotherapy", "Non-immunotherapy")) {
  dat <- if (lab == "Immunotherapy") strict[strict$is_io, ] else strict[!strict$is_io, ]
  x <- nph_tab(dat); add("NPH proportion (124)", lab, x[2], NA, NA, NA, NA, NA,
                         sprintf("%d/%d = %.1f%%", x[1], x[2], x[1] / x[2] * 100))
}
x1 <- nph_tab(strict[strict$is_io, ]); x0 <- nph_tab(strict[!strict$is_io, ])
ft <- fisher.test(matrix(c(x1[1], x1[2] - x1[1], x0[1], x0[2] - x0[1]), nrow = 2, byrow = TRUE))
add("NPH proportion (124)", "IO vs non-IO Fisher", NA, ft$estimate, ft$conf.int[1], ft$conf.int[2], NA, ft$p.value,
    "Odds ratio (95% CI), 124 strict")
x <- nph_tab(cal); add("NPH proportion (124)", "Calibration 2014 H2", x[2], NA, NA, NA, NA, NA,
                       sprintf("%d/%d = %.1f%%", x[1], x[2], x[1] / x[2] * 100))

# 5% 计数
add("5% rule", "Within 5% (158 adjudicated)", nrow(m), NA, NA, NA, NA, NA,
    sprintf("%d/%d = %.1f%%", sum(!m$fail5), nrow(m), sum(!m$fail5) / nrow(m) * 100))
add("5% rule", "Outside 5% (156 analysed)", nrow(m), NA, NA, NA, NA, NA,
    sprintf("%d/%d = %.1f%%", sum(m$fail5), nrow(m), sum(m$fail5) / nrow(m) * 100))

write.csv(res, "05_重分析/结果_最终.csv", row.names = FALSE, fileEncoding = "UTF-8")
cat("saved 05_重分析/结果_最终.csv\n")
print(res[, c("analysis", "subgroup", "n", "est", "lo", "hi", "i2", "p")], row.names = FALSE)
