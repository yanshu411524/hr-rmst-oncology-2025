#!/usr/bin/env Rscript
# 03_次要结果.R —— 显著性一致率 + 方向反转率
# 方法：从每个定稿篇的 IPD 重算 HR 显著性（log-rank）和 RMST 之比的显著性（survRM2）

suppressPackageStartupMessages({
  library(survival)
  library(survRM2)
})

HERE <- "/Volumes/My PSSD/肿瘤RCT的HR与RMST_顶刊更新"
setwd(HERE)

# 读主表
d <- read.csv("05_重分析/主表_汇总.csv", stringsAsFactors = FALSE, fileEncoding = "UTF-8")

# 对每个 PMID，找 IPD 文件（优先冯磊，缺则李蓓）
results <- list()
for (i in 1:nrow(d)) {
  pmid <- d$pmid[i]
  ipd_path <- file.path("04_描点/重建/冯磊", paste0(pmid, "_ipd.csv"))
  if (!file.exists(ipd_path)) {
    ipd_path <- file.path("04_描点/重建/李蓓", paste0(pmid, "_ipd.csv"))
  }
  if (!file.exists(ipd_path)) {
    next
  }
  ipd <- read.csv(ipd_path, stringsAsFactors = FALSE)
  if (nrow(ipd) < 10) next

  # 确保 time/status/treat 列存在
  if (!all(c("time","status","treat") %in% names(ipd))) next
  ipd$time <- as.numeric(ipd$time)
  ipd$status <- as.numeric(ipd$status)
  ipd$treat <- as.numeric(ipd$treat)
  ipd <- ipd[!is.na(ipd$time) & !is.na(ipd$status) & !is.na(ipd$treat), ]
  if (nrow(ipd) < 10) next
  if (length(unique(ipd$treat)) < 2) next

  # HR 显著性（log-rank test）
  lr <- survdiff(Surv(time, status) ~ treat, data = ipd)
  hr_p <- 1 - pchisq(lr$chisq, df = 1)

  # HR 方向：Cox 系数符号
  cox <- coxph(Surv(time, status) ~ treat, data = ipd)
  hr_val <- exp(coef(cox))  # HR = arm1 vs arm0 的风险比
  # HR >1 表示 arm1 风险高（不利）；HR<1 表示 arm1 有利

  # RMST 之比（survRM2，arm=1 vs arm=0）
  tstar <- min(max(ipd$time[ipd$treat==0]), max(ipd$time[ipd$treat==1]))
  rm <- tryCatch(
    rmst2(ipd$time, ipd$status, ipd$treat, tau = tstar),
    error = function(e) NULL
  )
  if (is.null(rm)) next

  rmst0 <- rm$RMST.arm0$rmst[1]
  rmst1 <- rm$RMST.arm1$rmst[1]
  rmst_ratio <- rmst1 / rmst0
  # RMST 之比的显著性：用 rmst2 的 between-group difference 的 P 值
  rm_p <- rm$unadjusted.result[1, "p"]

  # 判断显著性（P<0.05）
  hr_sig <- hr_p < 0.05
  rm_sig <- rm_p < 0.05

  # 判断方向（>1 表示 arm1 有利；注意 HR 需要取倒数统一方向）
  hr_fav_dir <- ifelse(hr_val < 1, 1, -1)  # HR<1 表示 arm1 有利 → +1；HR>1 不利 → -1
  rm_fav_dir <- ifelse(rmst_ratio > 1, 1, -1)

  results[[length(results)+1]] <- data.frame(
    pmid = pmid,
    period = d$period[i],
    hr_p = hr_p,
    rm_p = rm_p,
    hr_val = hr_val,
    rmst_ratio = rmst_ratio,
    hr_sig = hr_sig,
    rm_sig = rm_sig,
    hr_fav_dir = hr_fav_dir,
    rm_fav_dir = rm_fav_dir,
    stringsAsFactors = FALSE
  )
}

res <- do.call(rbind, results)
cat("成功重算的篇数:", nrow(res), "\n\n")

# === 次要结果 2：显著性不一致率 ===
# 两者对"是否显著"判断不一致 = 一个 sig 一个 not sig
disagree_sig <- sum(res$hr_sig != res$rm_sig)
cat("=== 次要结果 2：显著性不一致 ===\n")
cat(sprintf("  不一致篇数: %d / %d = %.1f%%\n", disagree_sig, nrow(res), disagree_sig/nrow(res)*100))
# 细分：HR显著但RMST不显著 vs 反之
hr_sig_rm_not <- sum(res$hr_sig & !res$rm_sig)
rm_sig_hr_not <- sum(!res$hr_sig & res$rm_sig)
cat(sprintf("  HR显著但RMST不显著: %d\n", hr_sig_rm_not))
cat(sprintf("  RMST显著但HR不显著: %d\n", rm_sig_hr_not))

# === 次要结果 3：方向反转率 ===
# 两者落在 null 相反两侧
dir_reverse <- sum(res$hr_fav_dir != res$rm_fav_dir)
cat("\n=== 次要结果 3：方向反转 ===\n")
cat(sprintf("  方向反转篇数: %d / %d = %.1f%%\n", dir_reverse, nrow(res), dir_reverse/nrow(res)*100))

# 按时期
cat("\n=== 按时期 ===\n")
for (p in c("2015-2020","2021-2025","2014校准")) {
  idx <- which(res$period == p)
  if (length(idx) == 0) next
  ds <- sum(res$hr_sig[idx] != res$rm_sig[idx])
  dr <- sum(res$hr_fav_dir[idx] != res$rm_fav_dir[idx])
  cat(sprintf("  %s (n=%d): 显著性不一致 %.1f%%, 方向反转 %.1f%%\n",
              p, length(idx), ds/length(idx)*100, dr/length(idx)*100))
}

# 保存
write.csv(res, "05_重分析/次要结果_明细.csv", row.names = FALSE)
sink("05_重分析/次要结果.txt")
cat(sprintf("显著性不一致: %d/%d = %.1f%%\n", disagree_sig, nrow(res), disagree_sig/nrow(res)*100))
cat(sprintf("方向反转: %d/%d = %.1f%%\n", dir_reverse, nrow(res), dir_reverse/nrow(res)*100))
sink()
cat("\n结果已存 次要结果_明细.csv 和 次要结果.txt\n")
