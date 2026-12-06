#!/usr/bin/env Rscript
# 38_次要结果_采用IPD.R —— 显著性不一致与方向反转（Table 2），全部基于最终采用的 IPD 与锁定 τ
# 输入：最终锁定数据集.csv；bootstrap_方差_采用IPD.csv（ipd_file、flip）
# 输出：05_重分析/次要结果_采用IPD.csv

suppressPackageStartupMessages({ library(survival); library(survRM2) })
setwd("/Volumes/My PSSD/肿瘤RCT的HR与RMST_顶刊更新")

lock <- read.csv("05_重分析/最终锁定数据集.csv", stringsAsFactors = FALSE, fileEncoding = "UTF-8", colClasses = c(pmid = "character"))
bt   <- read.csv("05_重分析/bootstrap_方差_采用IPD.csv", stringsAsFactors = FALSE, colClasses = c(pmid = "character"))
m <- merge(lock, bt, by = "pmid")
m <- m[!is.na(m$ipd_file) & !is.na(m$vi), ]

out <- lapply(seq_len(nrow(m)), function(i) {
  r <- m[i, ]
  x <- read.csv(file.path("04_描点", r$ipd_file))[, c("time", "status", "treat")]
  if (isTRUE(r$flip)) x$treat <- 1 - x$treat
  ci <- exp(confint(coxph(Surv(time, status) ~ treat, data = x)))
  tau <- as.numeric(r$τ)
  tmax <- min(max(x$time[x$treat == 0]), max(x$time[x$treat == 1]))
  rm <- rmst2(x$time, x$status, x$treat, tau = min(tau, tmax))
  hr <- as.numeric(r$最终采用HR); rr <- as.numeric(r$最终RMST比)
  hr_sig <- ci[1] > 1 || ci[2] < 1
  rm_p <- rm$unadjusted.result[1, "p"]
  data.frame(pmid = r$pmid, set = r$最终analysis_set, period = r$period, hr = hr, hr_lo = ci[1], hr_hi = ci[2],
             rmst_ratio = rr, rm_p = rm_p, hr_sig = hr_sig, rm_sig = rm_p < 0.05,
             disagree = hr_sig != (rm_p < 0.05), reverse = (hr < 1) != (rr > 1))
})
res <- do.call(rbind, out)
write.csv(res, "05_重分析/次要结果_采用IPD.csv", row.names = FALSE)

summ <- function(d, lab) sprintf("%-16s n=%3d  disagreement %d (%.1f%%)  reversal %d (%.1f%%)", lab, nrow(d),
                                 sum(d$disagree), 100 * mean(d$disagree), sum(d$reverse), 100 * mean(d$reverse))
main <- res[res$period != "2014校准", ]
cat(summ(main, "Main 131"), "\n", summ(main[main$period == "2015-2020", ], "2015-2020"), "\n",
    summ(main[main$period == "2021-2025", ], "2021-2025"), "\n", summ(res[res$period == "2014校准", ], "Calibration"), "\n",
    summ(res, "All 156"), "\n", sep = "")
print(res[res$disagree | res$reverse, c("pmid", "period", "hr", "hr_lo", "hr_hi", "rmst_ratio", "rm_p", "disagree", "reverse")], row.names = FALSE)
