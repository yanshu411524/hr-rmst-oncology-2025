#!/usr/bin/env Rscript
# 37_权威结果_修正版.R —— 131 口径全部数字的唯一来源（替代 29_生成结果CSV_131.R 与 结果_131权威.py）
# 输入：最终锁定数据集.csv；bootstrap_方差_采用IPD.csv（36 脚本：观测 yi + 采用 IPD 的 bootstrap vi）
# 输出：结果_131权威.csv；试验级_分析数据.csv；补充图_S2_累积数据.csv

suppressPackageStartupMessages({ library(metafor); library(survival) })
setwd("/Volumes/My PSSD/肿瘤RCT的HR与RMST_顶刊更新")

lock <- read.csv("05_重分析/最终锁定数据集.csv", stringsAsFactors = FALSE, fileEncoding = "UTF-8", colClasses = c(pmid = "character"))
bt   <- read.csv("05_重分析/bootstrap_方差_采用IPD.csv", stringsAsFactors = FALSE, colClasses = c(pmid = "character"))
yr   <- read.csv("03_全文/最终纳入清单.csv", stringsAsFactors = FALSE, fileEncoding = "UTF-8", colClasses = c(PMID = "character"))
m <- merge(lock, bt, by = "pmid")
m$year <- yr$年份[match(m$pmid, yr$PMID)]

io_kw <- "nivolumab|pembrolizumab|atezolizumab|durvalumab|avelumab|ipilimumab|tremelimumab|cemiplimab|toripalimab|tislelizumab|camrelizumab|sintilimab|serplulimab|sugemalimab|spartalizumab|checkpoint"
m$is_io <- grepl(io_kw, m$trial, ignore.case = TRUE)
m$is_os <- m$outcome == "OS"
m$nph   <- as.numeric(m$zph_第一套) < 0.10
m$late  <- m$period == "2021-2025"
m$tau   <- as.numeric(m$τ)
m$se_loghr <- sapply(seq_len(nrow(m)), function(i) {
  if (is.na(m$ipd_file[i])) return(NA)
  x <- read.csv(file.path("04_描点", m$ipd_file[i])); if (isTRUE(m$flip[i])) x$treat <- 1 - x$treat
  sqrt(vcov(coxph(Surv(time, status) ~ treat, data = x))[1, 1])
})

main <- m[m$period %in% c("2015-2020", "2021-2025") & !is.na(m$vi), ]
cal  <- m[m$period == "2014校准" & !is.na(m$vi), ]
stopifnot(nrow(main) == 131, nrow(cal) == 25)

res <- data.frame()
add <- function(analysis, subgroup, n = NA, est = NA, lo = NA, hi = NA, i2 = NA, p = NA, note = "")
  res <<- rbind(res, data.frame(analysis, subgroup, n, est, lo, hi, i2, p, note, stringsAsFactors = FALSE))
fit <- function(d, a, s, method = "REML") {
  r <- rma(yi, vi, data = d, method = method)
  add(a, s, nrow(d), exp(r$b[1]), exp(r$ci.lb), exp(r$ci.ub), r$I2)
  invisible(r)
}
inter <- function(d, f, s) {
  r <- rma(yi, vi, mods = f, data = d)
  add("Interaction (131)", s, nrow(d), exp(r$b[2]), exp(r$ci.lb[2]), exp(r$ci.ub[2]), NA, r$pval[2])
}

P <- "Primary (131)"
r0 <- fit(main, P, "Overall")
fit(main[!main$late, ], P, "2015-2020");          fit(main[main$late, ], P, "2021-2025")
fit(main[main$is_os, ], P, "Overall survival");   fit(main[!main$is_os, ], P, "Non-overall survival")
fit(main[main$is_io, ], P, "Immunotherapy");      fit(main[!main$is_io, ], P, "Non-immunotherapy")
fit(main[main$nph, ], P, "Nonproportional hazards"); fit(main[!main$nph, ], P, "Proportional hazards")
pr <- predict(r0, transf = exp)
add(P, "95% prediction interval", 131, pr$pred, pr$pi.lb, pr$pi.ub, note = sprintf("tau2 = %.4f", r0$tau2))

C <- "Calibration (2014 H2)"
fit(cal, C, "Overall"); fit(cal[cal$is_os, ], C, "Overall survival"); fit(cal[!cal$is_os, ], C, "Non-overall survival")

inter(main, ~ late, "Period"); inter(main, ~ is_os, "OS vs non-OS")
inter(main, ~ is_io, "IO vs non-IO"); inter(main, ~ nph, "NPH vs PH")

mv <- rma(yi, vi, mods = ~ is_os + is_io + late + nph + log(tau), data = main)
lab <- c("Intercept", "OS vs non-OS", "IO vs non-IO", "2021-2025 vs 2015-2020", "NPH vs PH", "log(tau), per unit")
for (j in 2:6) add("Meta-regression (131, multivariable)", lab[j], 131, exp(mv$b[j]), exp(mv$ci.lb[j]), exp(mv$ci.ub[j]), NA, mv$pval[j])

S <- "Sensitivity (131)"
fit(main[main$最终analysis_set == "124_primary", ], S, "125 meeting 5% rule")
fit(main, S, "Fixed effect", method = "FE")
fit(main[main$is_os, ], S, "OS only")
fit(main[!main$nph, ], S, "Proportional hazards only")
hv <- main[!is.na(main$se_loghr), ]; hv$vi <- hv$se_loghr^2
fit(hv, S, "HR-CI variance")
l1 <- leave1out(r0)
add(S, "Leave-one-out range", 131, NA, exp(min(l1$estimate)), exp(max(l1$estimate)))
eg <- regtest(r0)
add(S, "Egger regression test", 131, NA, NA, NA, NA, eg$pval, sprintf("z = %.2f", eg$zval))

nph_row <- function(s, k, n) {
  b <- binom.test(k, n)
  add("NPH (131)", s, n, k / n, b$conf.int[1], b$conf.int[2], note = sprintf("%d/%d = %.1f%% (exact 95%% CI %.1f-%.1f)", k, n, 100 * k / n, 100 * b$conf.int[1], 100 * b$conf.int[2]))
}
nph_row("Main overall", sum(main$nph), 131)
nph_row("2015-2020", sum(main$nph[!main$late]), sum(!main$late))
nph_row("2021-2025", sum(main$nph[main$late]), sum(main$late))
nph_row("Immunotherapy", sum(main$nph[main$is_io]), sum(main$is_io))
nph_row("Non-immunotherapy", sum(main$nph[!main$is_io]), sum(!main$is_io))
nph_row("Calibration", sum(cal$nph, na.rm = TRUE) + 0, 25)
ft <- fisher.test(table(main$is_io, main$nph))
add("NPH (131)", "IO vs non-IO Fisher", 131, ft$estimate, ft$conf.int[1], ft$conf.int[2], NA, ft$p.value,
    sprintf("OR %.2f, P=%.2g", ft$estimate, ft$p.value))
fp <- fisher.test(table(main$late, main$nph))
add("NPH (131)", "Period Fisher", 131, fp$estimate, fp$conf.int[1], fp$conf.int[2], NA, fp$p.value)

write.csv(res, "05_重分析/结果_131权威.csv", row.names = FALSE, fileEncoding = "UTF-8")

keep <- c("pmid", "最终analysis_set", "period", "year", "outcome", "trial", "pub_hr", "最终采用HR", "最终RMST比", "tau",
          "yi", "vi", "se_loghr", "is_os", "is_io", "nph", "zph_第一套", "ipd_file")
write.csv(m[order(m$period, m$year, m$pmid), keep], "05_重分析/试验级_分析数据.csv", row.names = FALSE, fileEncoding = "UTF-8")

cum <- do.call(rbind, lapply(sort(unique(main$year)), function(y) {
  d <- main[main$year <= y, ]; r <- rma(yi, vi, data = d)
  data.frame(year = y, k = nrow(d), est = exp(r$b[1]), lo = exp(r$ci.lb), hi = exp(r$ci.ub), i2 = r$I2)
}))
write.csv(cum, "05_重分析/补充图_S2_累积数据.csv", row.names = FALSE)

options(width = 160)
print(transform(res, est = round(est, 4), lo = round(lo, 4), hi = round(hi, 4), i2 = round(i2, 1), p = signif(p, 3)))
