#!/usr/bin/env Rscript
# 04_bootstrap_方差.R —— 用 bootstrap 估每篇 ratio 的方差，重跑主结果
# Trinquart 2016 用 bootstrap；本脚本复现该做法。

suppressPackageStartupMessages({
  library(survival)
  library(survRM2)
})

HERE <- "/Volumes/My PSSD/肿瘤RCT的HR与RMST_顶刊更新"
setwd(HERE)

d <- read.csv("05_重分析/主表_汇总.csv", stringsAsFactors = FALSE, fileEncoding = "UTF-8")

# 对每篇，从 IPD bootstrap 估 log(ratio) 的 SE
cat("开始 bootstrap（每篇 200 次）...\n")
set.seed(20261201)

results <- list()
for (i in 1:nrow(d)) {
  pmid <- d$pmid[i]
  ipd_path <- file.path("04_描点/重建/冯磊", paste0(pmid, "_ipd.csv"))
  if (!file.exists(ipd_path)) ipd_path <- file.path("04_描点/重建/李蓓", paste0(pmid, "_ipd.csv"))
  if (!file.exists(ipd_path)) {
    # 无 IPD 的（补的 2 篇），用近似方差（占位，后续单独处理）
    results[[length(results)+1]] <- data.frame(pmid=pmid, yi=log(d$ratio[i]), vi=NA, nboot=0)
    next
  }
  ipd <- read.csv(ipd_path, stringsAsFactors = FALSE)
  if (!all(c("time","status","treat") %in% names(ipd))) {
    results[[length(results)+1]] <- data.frame(pmid=pmid, yi=log(d$ratio[i]), vi=NA, nboot=0)
    next
  }
  ipd$time <- as.numeric(ipd$time); ipd$status <- as.numeric(ipd$status); ipd$treat <- as.numeric(ipd$treat)
  ipd <- ipd[complete.cases(ipd), ]
  if (nrow(ipd) < 10 || length(unique(ipd$treat)) < 2) {
    results[[length(results)+1]] <- data.frame(pmid=pmid, yi=log(d$ratio[i]), vi=NA, nboot=0)
    next
  }

  # 一个 trial 的 ratio 函数：bootstrap 重采样算 log(hr_fav / rmst_ratio)
  boot_ratio <- function() {
    idx <- sample(1:nrow(ipd), nrow(ipd), replace = TRUE)
    b <- ipd[idx, ]
    # HR（Cox，treat 1 vs 0）
    cox <- coxph(Surv(time, status) ~ treat, data = b)
    hr <- exp(coef(cox))
    hr_fav <- 1 / hr  # >1 有利
    # RMST
    tstar <- min(max(b$time[b$treat==0]), max(b$time[b$treat==1]))
    rm <- tryCatch(rmst2(b$time, b$status, b$treat, tau=tstar), error=function(e) NULL)
    if (is.null(rm)) return(NA)
    rmst_ratio <- rm$RMST.arm1$rmst[1] / rm$RMST.arm0$rmst[1]
    if (rmst_ratio <= 0) return(NA)
    return(log(hr_fav / rmst_ratio))
  }

  vals <- replicate(200, boot_ratio())
  vals <- vals[!is.na(vals)]
  if (length(vals) < 50) {
    results[[length(results)+1]] <- data.frame(pmid=pmid, yi=log(d$ratio[i]), vi=NA, nboot=length(vals))
    next
  }
  vi <- var(vals)
  results[[length(results)+1]] <- data.frame(pmid=pmid, yi=mean(vals), vi=vi, nboot=length(vals))
  if (i %% 20 == 0) cat(sprintf("  进度 %d/%d\n", i, nrow(d)))
}

boot <- do.call(rbind, results)
cat("\nBootstrap 完成。有方差的篇:", sum(!is.na(boot$vi)), "/", nrow(boot), "\n\n")

# 保存 bootstrap 结果
write.csv(boot, "05_重分析/bootstrap_方差.csv", row.names = FALSE)

# 重跑 meta（用 bootstrap 方差）
library(metafor)
b <- boot[!is.na(boot$vi) & boot$vi > 0, ]
res <- rma(yi = b$yi, vi = b$vi, method = "REML")
cat("=== 主结果（bootstrap 方差，随机效应）===\n")
print(res)
est <- exp(res$b); lo <- exp(res$ci.lb); hi <- exp(res$ci.ub)
cat(sprintf("\n合并 ratio = %.4f (95%% CI %.4f - %.4f)\n", est, lo, hi))
cat(sprintf("对照 1.11: %s\n", ifelse(1.11 >= lo & 1.11 <= hi, "包含", "不包含")))
cat(sprintf("I^2 = %.1f%%\n", res$I2))

# 亚组
d_meta <- merge(b, d, by="pmid", all.x=TRUE)
d_meta <- d_meta[!is.na(d_meta$vi) & d_meta$vi > 0, ]
cat("\n=== 亚组（bootstrap 方差）===\n")
for (p in c("2015-2020","2021-2025","2014校准")) {
  idx <- which(d_meta$period == p)
  if (length(idx) > 0) {
    r <- rma(yi=d_meta$yi[idx], vi=d_meta$vi[idx], method="REML")
    cat(sprintf("  %s: ratio=%.4f (%.4f-%.4f), n=%d\n", p, exp(r$b), exp(r$ci.lb), exp(r$ci.ub), length(idx)))
  }
}

sink("05_重分析/主结果_bootstrap.txt")
cat(sprintf("合并 ratio = %.4f (95%% CI %.4f - %.4f)\n", est, lo, hi))
cat(sprintf("对照 1.11: %s\n", ifelse(1.11 >= lo & 1.11 <= hi, "包含", "不包含")))
cat(sprintf("I^2 = %.1f%%\n", res$I2))
sink()
cat("\n结果已存 主结果_bootstrap.txt\n")
