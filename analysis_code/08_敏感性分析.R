#!/usr/bin/env Rscript
# 08_敏感性分析.R —— 敏感性分析：只OS、排除A规则例外、固定效应、只双人通过

suppressPackageStartupMessages({
  library(metafor)
})

HERE <- "/Volumes/My PSSD/肿瘤RCT的HR与RMST_顶刊更新"
setwd(HERE)

boot <- read.csv("05_重分析/bootstrap_方差.csv", stringsAsFactors = FALSE)
d <- read.csv("05_重分析/主表_汇总.csv", stringsAsFactors = FALSE, fileEncoding = "UTF-8")
m <- merge(boot, d, by="pmid", all.x=TRUE)
m <- m[!is.na(m$vi) & m$vi > 0, ]

# A 规则例外标记（adjudication 含"例外"）
m$is_exception <- grepl("例外", m$adjudication)

# OS 标记
m$is_os <- m$outcome == "OS"

cat("========== 敏感性分析 ==========\n\n")

# 1. 固定效应 vs 随机效应
cat("【1. 固定效应模型】\n")
r_fe <- rma(yi=m$yi, vi=m$vi, method="FE")
cat(sprintf("  固定效应 ratio = %.3f (%.3f-%.3f)\n", exp(r_fe$b), exp(r_fe$ci.lb), exp(r_fe$ci.ub)))
r_re <- rma(yi=m$yi, vi=m$vi, method="REML")
cat(sprintf("  随机效应 ratio = %.3f (%.3f-%.3f)\n", exp(r_re$b), exp(r_re$ci.lb), exp(r_re$ci.ub)))

# 2. 只 OS
cat("\n【2. 只 OS】\n")
idx_os <- which(m$is_os)
r_os <- rma(yi=m$yi[idx_os], vi=m$vi[idx_os], method="REML")
cat(sprintf("  只OS: ratio = %.3f (%.3f-%.3f), n=%d\n", exp(r_os$b), exp(r_os$ci.lb), exp(r_os$ci.ub), length(idx_os)))

# 3. 排除 A 规则例外
cat("\n【3. 排除 A 规则例外】\n")
idx_main <- which(!m$is_exception)
r_main <- rma(yi=m$yi[idx_main], vi=m$vi[idx_main], method="REML")
cat(sprintf("  排除例外后: ratio = %.3f (%.3f-%.3f), n=%d\n", exp(r_main$b), exp(r_main$ci.lb), exp(r_main$ci.ub), length(idx_main)))

# 4. 只双人一致通过的（adjudication 含"两份一致"）
cat("\n【4. 只双人一致通过】\n")
idx_both <- which(grepl("两份一致", m$adjudication) | grepl("两份都通过", m$adjudication))
r_both <- rma(yi=m$yi[idx_both], vi=m$vi[idx_both], method="REML")
cat(sprintf("  双人一致: ratio = %.3f (%.3f-%.3f), n=%d\n", exp(r_both$b), exp(r_both$ci.lb), exp(r_both$ci.ub), length(idx_both)))

# 5. 只主窗口（排除校准集）
cat("\n【5. 只主窗口（排除2014校准）】\n")
idx_mainwin <- which(m$period != "2014校准")
r_mainwin <- rma(yi=m$yi[idx_mainwin], vi=m$vi[idx_mainwin], method="REML")
cat(sprintf("  主窗口: ratio = %.3f (%.3f-%.3f), n=%d\n", exp(r_mainwin$b), exp(r_mainwin$ci.lb), exp(r_mainwin$ci.ub), length(idx_mainwin)))

# 6. 排除极值（ratio 的 1% 和 99% 分位数外）
cat("\n【6. 排除极端值（<1%或>99%分位）】\n")
q <- quantile(exp(m$yi), c(0.01, 0.99))
idx_trim <- which(exp(m$yi) >= q[1] & exp(m$yi) <= q[2])
r_trim <- rma(yi=m$yi[idx_trim], vi=m$vi[idx_trim], method="REML")
cat(sprintf("  修剪后: ratio = %.3f (%.3f-%.3f), n=%d\n", exp(r_trim$b), exp(r_trim$ci.lb), exp(r_trim$ci.ub), length(idx_trim)))

# 7. 非比例风险 vs 比例风险 亚组（正式 meta 回归）
cat("\n【7. 非比例风险 vs 比例风险】\n")
d$zph <- suppressWarnings(as.numeric(d$zph_p))
m$zph <- suppressWarnings(as.numeric(m$zph_p))
m$is_nph <- m$zph < 0.10
idx_nph <- which(m$is_nph & !is.na(m$is_nph))
idx_ph <- which(!m$is_nph & !is.na(m$is_nph))
r_nph <- rma(yi=m$yi[idx_nph], vi=m$vi[idx_nph], method="REML")
r_ph <- rma(yi=m$yi[idx_ph], vi=m$vi[idx_ph], method="REML")
cat(sprintf("  非比例风险: ratio = %.3f (%.3f-%.3f), n=%d\n", exp(r_nph$b), exp(r_nph$ci.lb), exp(r_nph$ci.ub), length(idx_nph)))
cat(sprintf("  比例风险: ratio = %.3f (%.3f-%.3f), n=%d\n", exp(r_ph$b), exp(r_ph$ci.lb), exp(r_ph$ci.ub), length(idx_ph)))
# meta 回归
r_nph_mod <- rma(yi=m$yi[!is.na(m$is_nph)], vi=m$vi[!is.na(m$is_nph)], mods=~m$is_nph[!is.na(m$is_nph)], method="REML")
cat(sprintf("  非比例风险效应 p = %.4f\n", coef(summary(r_nph_mod))[2,4]))

sink("05_重分析/敏感性分析.txt")
cat("========== 敏感性分析 ==========\n\n")
cat(sprintf("固定效应: %.3f (%.3f-%.3f)\n", exp(r_fe$b), exp(r_fe$ci.lb), exp(r_fe$ci.ub)))
cat(sprintf("随机效应: %.3f (%.3f-%.3f)\n", exp(r_re$b), exp(r_re$ci.lb), exp(r_re$ci.ub)))
cat(sprintf("只OS: %.3f (%.3f-%.3f), n=%d\n", exp(r_os$b), exp(r_os$ci.lb), exp(r_os$ci.ub), length(idx_os)))
cat(sprintf("排除A例外: %.3f (%.3f-%.3f), n=%d\n", exp(r_main$b), exp(r_main$ci.lb), exp(r_main$ci.ub), length(idx_main)))
cat(sprintf("双人一致: %.3f (%.3f-%.3f), n=%d\n", exp(r_both$b), exp(r_both$ci.lb), exp(r_both$ci.ub), length(idx_both)))
cat(sprintf("主窗口: %.3f (%.3f-%.3f), n=%d\n", exp(r_mainwin$b), exp(r_mainwin$ci.lb), exp(r_mainwin$ci.ub), length(idx_mainwin)))
cat(sprintf("修剪后: %.3f (%.3f-%.3f), n=%d\n", exp(r_trim$b), exp(r_trim$ci.lb), exp(r_trim$ci.ub), length(idx_trim)))
cat(sprintf("非比例风险: %.3f (%.3f-%.3f), n=%d\n", exp(r_nph$b), exp(r_nph$ci.lb), exp(r_nph$ci.ub), length(idx_nph)))
cat(sprintf("比例风险: %.3f (%.3f-%.3f), n=%d\n", exp(r_ph$b), exp(r_ph$ci.lb), exp(r_ph$ci.ub), length(idx_ph)))
sink()
cat("\n结果已存 敏感性分析.txt\n")
