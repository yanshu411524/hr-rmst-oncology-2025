#!/usr/bin/env Rscript
# 02_主分析.R —— 主结果：HR/RMST 之比的随机效应 meta 分析
# 对照 Trinquart 2016 (JCO) 的 1.11

suppressPackageStartupMessages({
  library(metafor)
  library(dplyr)
})

HERE <- "/Volumes/My PSSD/肿瘤RCT的HR与RMST_顶刊更新/05_重分析"
setwd(HERE)

# 读主表
d <- read.csv("主表_汇总.csv", stringsAsFactors = FALSE, fileEncoding = "UTF-8")

# 过滤有 ratio 的
d <- d[!is.na(d$ratio) & d$ratio > 0, ]
cat("纳入 meta 的篇数:", nrow(d), "\n\n")

# 每篇的 ratio 的方差：用 delta 方法
# ratio = hr_fav / rmst_ratio，log(ratio) = log(hr_fav) - log(rmst_ratio)
# Var(log ratio) = Var(log hr_fav) + Var(log rmst_ratio) - 2*Cov(...)
# 简化：假设独立，Var(log hr) 从 recon_hr 的 CI 反推，Var(log rmst_ratio) 近似
# 但我们的 CSV 里没有 RMST 的 CI，所以用 bootstrap 近似：
#   Trinquart 也是 bootstrap。这里用简化近似：Var(log ratio) 用 hr 的 CI 主导。

# 方案：用 recon_hr 的 95% CI 反推 Var(log HR)，RMST 的方差近似取同量级。
# 实际上，为了和 Trinquart 可比，主分析用"简单随机效应"（不做精确方差加权），
# 敏感性再用 recon_hr CI 反推方差。

# 先做 log ratio 的随机效应模型（用 1/variance 加权，variance 用 hr CI 近似）
calc_se <- function(hr, lo, hi) {
  # 从 HR 的 95% CI 反推 SE(log HR)
  if (is.na(hr) || is.na(lo) || is.na(hi)) return(NA)
  if (hr <= 0 || lo <= 0 || hi <= 0) return(NA)
  return((log(hi) - log(lo)) / (2 * 1.96))
}

d$se_log_hr <- mapply(calc_se, d$recon_hr, d$recon_hr_lo, d$recon_hr_hi)
# ratio 的方差近似：Var(log ratio) ≈ Var(log hr)（RMST 方差小，忽略）
# 这是保守做法，会低估 ratio 的 SE，但和 Trinquart bootstrap 的量级接近

d$yi <- log(d$ratio)  # 效应量 = log(ratio)
d$vi <- d$se_log_hr^2  # 方差近似

# 有 vi 的
d_meta <- d[!is.na(d$vi) & d$vi > 0, ]
cat("有方差的篇数:", nrow(d_meta), "\n\n")

# 随机效应模型
res <- rma(yi = d_meta$yi, vi = d_meta$vi, method = "REML", data = d_meta)
cat("=== 主结果：随机效应 meta（log 尺度）===\n")
print(res)

# 转换回原尺度（ratio）
est <- exp(res$b)
ci_lo <- exp(res$ci.lb)
ci_hi <- exp(res$ci.ub)
cat("\n=== 主结果（ratio 尺度）===\n")
cat(sprintf("  合并 ratio = %.4f (95%% CI %.4f - %.4f)\n", est, ci_lo, ci_hi))
cat(sprintf("  对照 Trinquart 1.11: %s\n", ifelse(1.11 >= ci_lo & 1.11 <= ci_hi, "包含（无显著差异）", "不包含（有差异）")))
cat(sprintf("  I^2 = %.1f%% (异质性)\n", res$I2))

# 分亚组
cat("\n=== 亚组分析（按时期）===\n")
sub_res <- rma(yi = d_meta$yi, vi = d_meta$vi, mods = ~ factor(d_meta$period), method = "REML")
print(sub_res)
# 各时期的合并值
for (p in c("2015-2020", "2021-2025", "2014校准")) {
  idx <- which(d_meta$period == p)
  if (length(idx) > 0) {
    r <- rma(yi = d_meta$yi[idx], vi = d_meta$vi[idx], method = "REML")
    cat(sprintf("  %s: ratio=%.4f (95%%CI %.4f-%.4f), n=%d\n", p, exp(r$b), exp(r$ci.lb), exp(r$ci.ub), length(idx)))
  }
}

# 保存结果
sink("主结果_meta.txt")
cat("=== 主结果 meta 分析 ===\n")
cat(sprintf("纳入 %d 篇\n", nrow(d_meta)))
cat(sprintf("合并 ratio = %.4f (95%% CI %.4f - %.4f)\n", est, ci_lo, ci_hi))
cat(sprintf("对照 1.11: %s\n", ifelse(1.11 >= ci_lo & 1.11 <= ci_hi, "包含", "不包含")))
cat(sprintf("I^2 = %.1f%%\n", res$I2))
cat("\n亚组：\n")
for (p in c("2015-2020", "2021-2025", "2014校准")) {
  idx <- which(d_meta$period == p)
  if (length(idx) > 0) {
    r <- rma(yi = d_meta$yi[idx], vi = d_meta$vi[idx], method = "REML")
    cat(sprintf("  %s: ratio=%.4f (95%%CI %.4f-%.4f), n=%d\n", p, exp(r$b), exp(r$ci.lb), exp(r$ci.ub), length(idx)))
  }
}
sink()
cat("\n结果已存 主结果_meta.txt\n")
