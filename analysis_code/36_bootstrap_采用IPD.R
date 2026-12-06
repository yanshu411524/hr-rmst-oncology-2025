#!/usr/bin/env Rscript
# 36_bootstrap_采用IPD.R —— 按最终采用的 IPD 与锁定 τ 重估每项试验的 yi（观测值）与 bootstrap 方差
# 替代 04_bootstrap_方差.R 的三处缺陷：
#   1) yi 取 bootstrap 均值 → 改为原始 IPD 的观测 log(hr_fav / rmst_ratio)
#   2) IPD 一律优先冯磊 → 改为在全部候选 IPD 中匹配锁定 HR 与 RMST 比
#   3) τ 随每次重抽样变化 → 固定为锁定 τ
# 输出：05_重分析/bootstrap_方差_采用IPD.csv

suppressPackageStartupMessages({ library(survival); library(survRM2) })
setwd("/Volumes/My PSSD/肿瘤RCT的HR与RMST_顶刊更新")

lock <- read.csv("05_重分析/最终锁定数据集.csv", stringsAsFactors = FALSE, fileEncoding = "UTF-8", colClasses = c(pmid = "character"))
dirs <- c("04_描点/重建/裁决", "04_描点/第二套_26篇/重建", "04_描点/重建/冯磊", "04_描点/重建/李蓓",
          list.dirs("04_描点/.work_adj", recursive = TRUE))

rmst_ratio <- function(ipd, tau) {
  tmax <- min(max(ipd$time[ipd$treat == 0]), max(ipd$time[ipd$treat == 1]))
  if (tau > tmax && tau <= tmax * 1.01) tau <- tmax
  r <- tryCatch(rmst2(ipd$time, ipd$status, ipd$treat, tau = tau), error = function(e) NULL)
  if (is.null(r)) return(NA)
  r$RMST.arm1$rmst[1] / r$RMST.arm0$rmst[1]
}
read_ipd <- function(f) {
  x <- read.csv(f, stringsAsFactors = FALSE)
  if (!all(c("time", "status", "treat") %in% names(x))) return(NULL)
  x <- x[, c("time", "status", "treat")]
  x[] <- lapply(x, as.numeric)
  x <- x[complete.cases(x), ]
  if (nrow(x) < 10 || length(unique(x$treat)) < 2) return(NULL)
  x
}

set.seed(20261201)
out <- list()
for (i in seq_len(nrow(lock))) {
  p <- lock$pmid[i]; hr_l <- as.numeric(lock$最终采用HR[i]); rr_l <- as.numeric(lock$最终RMST比[i]); tau <- as.numeric(lock$τ[i])
  files <- unlist(lapply(dirs, function(d) list.files(d, pattern = paste0("^", p, "[A-Za-z0-9_]*_ipd\\.csv$"), full.names = TRUE)))
  files <- files[!grepl("/\\._", files)]
  best <- NULL
  for (f in files) {
    ipd <- read_ipd(f); if (is.null(ipd)) next
    for (flip in c(FALSE, TRUE)) {
      x <- ipd; if (flip) x$treat <- 1 - x$treat
      hr <- exp(coef(coxph(Surv(time, status) ~ treat, data = x)))
      rr <- rmst_ratio(x, tau)
      if (is.na(rr)) next
      dist <- abs(log(hr / hr_l)) + abs(log(rr / rr_l))
      if (is.null(best) || dist < best$dist) best <- list(f = f, flip = flip, ipd = x, hr = hr, rr = rr, dist = dist)
    }
  }
  if (is.null(best)) {
    out[[i]] <- data.frame(pmid = p, yi = NA, vi = NA, nboot = 0, ipd_file = NA, flip = NA, hr_ipd = NA, rr_ipd = NA, match_dist = NA, tau_capped = NA)
    next
  }
  x <- best$ipd
  yi <- log((1 / best$hr) / best$rr)
  capped <- 0
  vals <- replicate(200, {
    b <- x[sample(nrow(x), nrow(x), replace = TRUE), ]
    t_use <- min(tau, max(b$time[b$treat == 0]), max(b$time[b$treat == 1]))
    if (t_use < tau) capped <<- capped + 1
    hr_b <- exp(coef(coxph(Surv(time, status) ~ treat, data = b)))
    rr_b <- rmst_ratio(b, t_use)
    if (is.na(rr_b) || rr_b <= 0) NA else log((1 / hr_b) / rr_b)
  })
  vals <- vals[!is.na(vals)]
  out[[i]] <- data.frame(pmid = p, yi = yi, vi = if (length(vals) >= 50) var(vals) else NA, nboot = length(vals),
                         ipd_file = sub("^04_描点/", "", best$f), flip = best$flip, hr_ipd = best$hr, rr_ipd = best$rr,
                         match_dist = best$dist, tau_capped = capped)
  if (i %% 20 == 0) cat(sprintf("进度 %d/%d\n", i, nrow(lock)))
}
res <- do.call(rbind, out)
write.csv(res, "05_重分析/bootstrap_方差_采用IPD.csv", row.names = FALSE)
cat("完成：有 vi", sum(!is.na(res$vi)), "/", nrow(res), "；匹配误差 >1% 的", sum(res$match_dist > 0.01, na.rm = TRUE), "\n")
