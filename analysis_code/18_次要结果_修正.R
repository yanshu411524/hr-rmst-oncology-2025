#!/usr/bin/env Rscript
# 18_次要结果_修正.R —— 用“定稿采用的那份 IPD”重算 Table 2
# 修正 03_次要结果.R 的两个问题：
#   1) 之前优先用冯磊 IPD，主结果部分篇采用李蓓；
#   2) 之前用 coxph 重算 HR，和主表 recon_hr 不是同一套重建。
# 本脚本：HR 显著性用主表 recon_hr 的 95% CI；RMST 显著性用同一份 IPD、
#         同一 tstar 的 rmst2；方向用主表 recon_hr / rmst_ratio。
# 输出：05_重分析/次要结果_修正.csv、05_重分析/次要结果_修正.txt

suppressPackageStartupMessages({
  library(survival)
  library(survRM2)
})
setwd("/Volumes/My PSSD/肿瘤RCT的HR与RMST_顶刊更新")
d <- read.csv("05_重分析/主表_汇总.csv", stringsAsFactors = FALSE, fileEncoding = "UTF-8")
boot <- read.csv("05_重分析/bootstrap_方差.csv", stringsAsFactors = FALSE)
m <- merge(d, boot[, c("pmid", "vi")], by = "pmid", all.x = TRUE)
m <- m[!is.na(m$vi) & m$vi > 0, ]

who <- function(a) {
  if (grepl("李蓓", a) && !grepl("冯磊", a)) return("李蓓")
  return("冯磊")
}
ipd_path <- function(pmid, w) {
  p <- file.path("04_描点/重建", w, paste0(pmid, "_ipd.csv"))
  if (file.exists(p)) return(p)
  alt <- if (w == "冯磊") "李蓓" else "冯磊"
  p2 <- file.path("04_描点/重建", alt, paste0(pmid, "_ipd.csv"))
  if (file.exists(p2)) return(p2)
  NA_character_
}

out <- list()
for (i in seq_len(nrow(m))) {
  r <- m[i, ]
  pmid <- r$pmid
  w <- who(r$adjudication)
  p <- ipd_path(pmid, w)
  if (pmid == "29856685") p <- "04_描点/重建/裁决/29856685_ipd.csv"
  if (is.na(p)) next
  ipd <- read.csv(p, stringsAsFactors = FALSE)
  if (!all(c("time", "status", "treat") %in% names(ipd))) next
  ipd$time <- as.numeric(ipd$time)
  ipd$status <- as.numeric(ipd$status)
  ipd$treat <- as.numeric(ipd$treat)
  ipd <- ipd[complete.cases(ipd), ]
  if (nrow(ipd) < 10 || length(unique(ipd$treat)) < 2) next

  hr_lo <- suppressWarnings(as.numeric(r$recon_hr_lo))
  hr_hi <- suppressWarnings(as.numeric(r$recon_hr_hi))
  hr_sig <- if (!is.na(hr_lo) && !is.na(hr_hi)) (hr_lo > 1 || hr_hi < 1) else NA

  tstar <- suppressWarnings(as.numeric(r$tstar))
  tau_use <- min(tstar, max(ipd$time[ipd$treat == 0]), max(ipd$time[ipd$treat == 1]))
  rm <- tryCatch(rmst2(ipd$time, ipd$status, ipd$treat, tau = tau_use),
                 error = function(e) NULL)
  if (is.null(rm)) next
  rm_p <- rm$unadjusted.result[1, "p"]
  rm_sig <- rm_p < 0.05
  rm_ratio <- rm$RMST.arm1$rmst[1] / rm$RMST.arm0$rmst[1]

  hr_dir <- ifelse(r$recon_hr < 1, 1, -1)
  rm_dir <- ifelse(r$rmst_ratio > 1, 1, -1)

  out[[length(out) + 1]] <- data.frame(
    pmid = pmid, period = r$period, outcome = r$outcome,
    adjudication = r$adjudication, ipd_used = w,
    recon_hr = r$recon_hr, hr_lo = hr_lo, hr_hi = hr_hi, hr_sig = hr_sig, tau_used = tau_use,
    rmst_ratio_primary = r$rmst_ratio, rmst_ratio_ipd = rm_ratio,
    rm_p = rm_p, rm_sig = rm_sig,
    hr_dir = hr_dir, rm_dir = rm_dir,
    disagree = hr_sig != rm_sig, reverse = hr_dir != rm_dir,
    stringsAsFactors = FALSE
  )
}
res <- do.call(rbind, out)
write.csv(res, "05_重分析/次要结果_修正.csv", row.names = FALSE, fileEncoding = "UTF-8")

summ <- function(dat, label) {
  data.frame(label = label, n = nrow(dat),
             disagree = sum(dat$disagree, na.rm = TRUE),
             disagree_pct = mean(dat$disagree, na.rm = TRUE) * 100,
             reverse = sum(dat$reverse, na.rm = TRUE),
             reverse_pct = mean(dat$reverse, na.rm = TRUE) * 100)
}
main <- res[res$period != "2014校准", ]
cal  <- res[res$period == "2014校准", ]
tab <- rbind(
  summ(main, "Main 2015-2025"),
  summ(main[main$period == "2015-2020", ], "2015-2020"),
  summ(main[main$period == "2021-2025", ], "2021-2025"),
  summ(cal, "2014 calibration"),
  summ(res, "All 156")
)
sink("05_重分析/次要结果_修正.txt")
cat("=== 次要结果（修正：用定稿采用的 IPD）===\n")
print(tab, row.names = FALSE)
cat("\n不一致明细：\n")
print(res[res$disagree | res$reverse, c("pmid","period","recon_hr","hr_sig","rm_p","rm_sig","reverse")], row.names = FALSE)
sink()
cat("saved 次要结果_修正.csv / .txt\n")
print(tab, row.names = FALSE)

# 与旧结果对照：HR 方向翻转的篇
old <- read.csv("05_重分析/次要结果_明细.csv", stringsAsFactors = FALSE)
cmp <- merge(res[, c("pmid","recon_hr","hr_sig","reverse","ipd_used")],
             old[, c("pmid","hr_val","hr_sig","rm_sig","hr_fav_dir","rm_fav_dir")],
             by = "pmid", all.x = TRUE)
cmp$hr_diff_pct <- abs(cmp$recon_hr - cmp$hr_val) / cmp$recon_hr * 100
cat("\n与旧脚本 HR 差异 >5% 的篇数：", sum(cmp$hr_diff_pct > 5, na.rm = TRUE), "/", nrow(cmp), "\n")
print(cmp[cmp$hr_diff_pct > 5, c("pmid","recon_hr","hr_val","hr_diff_pct","ipd_used")], row.names = FALSE)
