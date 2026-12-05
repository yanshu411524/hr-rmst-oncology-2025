#!/usr/bin/env Rscript
# 05_meta回归.R —— 正式 meta 回归：时期、IO 亚组、结局类型

suppressPackageStartupMessages({
  library(metafor)
})

HERE <- "/Volumes/My PSSD/肿瘤RCT的HR与RMST_顶刊更新"
setwd(HERE)

# 读 bootstrap 方差 + 主表
boot <- read.csv("05_重分析/bootstrap_方差.csv", stringsAsFactors = FALSE)
d <- read.csv("05_重分析/主表_汇总.csv", stringsAsFactors = FALSE, fileEncoding = "UTF-8")
m <- merge(boot, d, by = "pmid", all.x = TRUE)
m <- m[!is.na(m$vi) & m$vi > 0, ]
cat("meta 回归样本:", nrow(m), "\n\n")

# IO 标记
io_kw <- c("nivolumab","pembrolizumab","atezolizumab","durvalumab","avelumab","ipilimumab","tremelimumab",
           "cemiplimab","toripalimab","tislelizumab","camrelizumab","sintilimab","serplulimab","sugemalimab",
           "immun","checkpoint","adebrelimab","envafolimab","zimberelimab","dostarlimab","retifanlimab",
           "pucotenlimab","cadonilimab","penpulimab","cosibelimab","balstilimab","prolgolimab")
m$is_io <- sapply(m$trial, function(t) any(sapply(io_kw, function(k) grepl(k, tolower(t)))))

# 1. 时期 meta 回归
cat("=== meta 回归：时期 ===\n")
r1 <- rma(yi = m$yi, vi = m$vi, mods = ~ factor(m$period), method = "REML")
print(r1)

# 2. IO 亚组 meta 回归
cat("\n=== meta 回归：IO vs 非IO ===\n")
r2 <- rma(yi = m$yi, vi = m$vi, mods = ~ m$is_io, method = "REML")
print(r2)
# 各亚组合并值
io_idx <- which(m$is_io)
nonio_idx <- which(!m$is_io)
rio <- rma(yi=m$yi[io_idx], vi=m$vi[io_idx], method="REML")
rnonio <- rma(yi=m$yi[nonio_idx], vi=m$vi[nonio_idx], method="REML")
cat(sprintf("  IO: ratio=%.4f (%.4f-%.4f), n=%d\n", exp(rio$b), exp(rio$ci.lb), exp(rio$ci.ub), length(io_idx)))
cat(sprintf("  非IO: ratio=%.4f (%.4f-%.4f), n=%d\n", exp(rnonio$b), exp(rnonio$ci.lb), exp(rnonio$ci.ub), length(nonio_idx)))

# 3. 结局类型 meta 回归
cat("\n=== meta 回归：结局类型（OS vs 其他）===\n")
m$is_os <- m$outcome == "OS"
r3 <- rma(yi = m$yi, vi = m$vi, mods = ~ m$is_os, method = "REML")
print(r3)
ros <- rma(yi=m$yi[m$is_os], vi=m$vi[m$is_os], method="REML")
rother <- rma(yi=m$yi[!m$is_os], vi=m$vi[!m$is_os], method="REML")
cat(sprintf("  OS: ratio=%.4f (%.4f-%.4f), n=%d\n", exp(ros$b), exp(ros$ci.lb), exp(ros$ci.ub), sum(m$is_os)))
cat(sprintf("  非OS: ratio=%.4f (%.4f-%.4f), n=%d\n", exp(rother$b), exp(rother$ci.lb), exp(rother$ci.ub), sum(!m$is_os)))

# 4. 多变量 meta 回归（时期 + IO + OS）
cat("\n=== 多变量 meta 回归 ===\n")
r4 <- rma(yi = m$yi, vi = m$vi, mods = ~ factor(m$period) + m$is_io + m$is_os, method = "REML")
print(r4)

# 保存
sink("05_重分析/meta回归.txt")
cat("=== meta 回归汇总 ===\n\n")
cat("【时期】\n")
cat(sprintf("  2015-2020: %.4f\n", exp(r1$b[1])))
cat(sprintf("  2021-2025: %.4f (p=%s)\n", exp(r1$b[1]+r1$b[2]), format.pval(coef(summary(r1))[2,4])))
cat(sprintf("  2014校准: %.4f (p=%s)\n", exp(r1$b[1]+r1$b[3]), format.pval(coef(summary(r1))[3,4])))
cat(sprintf("  时期间差异 p = %s\n", format.pval(r1$QMp)))
cat("\n【IO vs 非IO】\n")
cat(sprintf("  IO: %.4f\n", exp(rio$b)))
cat(sprintf("  非IO: %.4f\n", exp(rnonio$b)))
cat(sprintf("  IO效应 p = %s\n", format.pval(coef(summary(r2))[2,4])))
cat("\n【OS vs 其他】\n")
cat(sprintf("  OS: %.4f\n", exp(ros$b)))
cat(sprintf("  其他: %.4f\n", exp(rother$b)))
cat(sprintf("  OS效应 p = %s\n", format.pval(coef(summary(r3))[2,4])))
sink()
cat("\n结果已存 meta回归.txt\n")
