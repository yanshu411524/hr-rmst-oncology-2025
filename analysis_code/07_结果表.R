#!/usr/bin/env Rscript
# 07_结果表.R —— 生成结果三线表所需的数字

suppressPackageStartupMessages({
  library(metafor)
})

HERE <- "/Volumes/My PSSD/肿瘤RCT的HR与RMST_顶刊更新"
setwd(HERE)

boot <- read.csv("05_重分析/bootstrap_方差.csv", stringsAsFactors = FALSE)
d <- read.csv("05_重分析/主表_汇总.csv", stringsAsFactors = FALSE, fileEncoding = "UTF-8")
m <- merge(boot, d, by="pmid", all.x=TRUE)
m <- m[!is.na(m$vi) & m$vi > 0, ]

# 非比例风险（从主表 zph_p）
d$zph <- suppressWarnings(as.numeric(d$zph_p))
d$nph <- d$zph < 0.10

# 结局类型 OS 标记
m$is_os <- m$outcome == "OS"
io_kw <- c("nivolumab","pembrolizumab","atezolizumab","durvalumab","avelumab","ipilimumab","tremelimumab",
           "cemiplimab","toripalimab","tislelizumab","camrelizumab","sintilimab","serplulimab","sugemalimab",
           "immun","checkpoint")
m$is_io <- sapply(m$trial, function(t) any(sapply(io_kw, function(k) grepl(k, tolower(t)))))

# 结果表数字
cat("========== 结果表数字 ==========\n\n")

# Table 1: 主结果
r_all <- rma(yi=m$yi, vi=m$vi, method="REML")
cat("【Table 1 主结果】\n")
cat(sprintf("  Overall ratio: %.3f (95%% CI %.3f-%.3f), I2=%.1f%%, n=%d\n",
    exp(r_all$b), exp(r_all$ci.lb), exp(r_all$ci.ub), r_all$I2, nrow(m)))

# 亚组
cat("\n【亚组】\n")
subgroups <- list(
  "时期" = c("2015-2020","2021-2025","2014校准"),
  "结局" = c("OS","非OS"),
  "治疗" = c("IO","非IO")
)
for (grp in names(subgroups)) {
  cat(sprintf("\n--- %s ---\n", grp))
  if (grp == "时期") {
    for (p in subgroups[[grp]]) {
      idx <- which(m$period == p)
      if (length(idx)>0) {
        r <- rma(yi=m$yi[idx], vi=m$vi[idx], method="REML")
        cat(sprintf("  %s: %.3f (%.3f-%.3f), n=%d\n", p, exp(r$b), exp(r$ci.lb), exp(r$ci.ub), length(idx)))
      }
    }
  } else if (grp == "结局") {
    for (os in c(TRUE,FALSE)) {
      idx <- which(m$is_os == os)
      if (length(idx)>0) {
        r <- rma(yi=m$yi[idx], vi=m$vi[idx], method="REML")
        cat(sprintf("  %s: %.3f (%.3f-%.3f), n=%d\n", ifelse(os,"OS","非OS"), exp(r$b), exp(r$ci.lb), exp(r$ci.ub), length(idx)))
      }
    }
    # OS vs 非OS 差异 p
    rmod <- rma(yi=m$yi, vi=m$vi, mods=~m$is_os, method="REML")
    cat(sprintf("  OS vs 非OS 差异 p = %.4f\n", coef(summary(rmod))[2,4]))
  } else if (grp == "治疗") {
    for (io in c(TRUE,FALSE)) {
      idx <- which(m$is_io == io)
      if (length(idx)>0) {
        r <- rma(yi=m$yi[idx], vi=m$vi[idx], method="REML")
        cat(sprintf("  %s: %.3f (%.3f-%.3f), n=%d\n", ifelse(io,"IO","非IO"), exp(r$b), exp(r$ci.lb), exp(r$ci.ub), length(idx)))
      }
    }
    rmod2 <- rma(yi=m$yi, vi=m$vi, mods=~m$is_io, method="REML")
    cat(sprintf("  IO vs 非IO 差异 p = %.4f\n", coef(summary(rmod2))[2,4]))
  }
}

# Table 2: 非比例风险
cat("\n【Table 2 非比例风险】\n")
for (p in c("2015-2020","2021-2025","2014校准")) {
  idx <- which(d$period == p & !is.na(d$zph))
  if (length(idx)>0) {
    nph <- sum(d$nph[idx])
    cat(sprintf("  %s: %d/%d = %.1f%%\n", p, nph, length(idx), nph/length(idx)*100))
  }
}
# IO vs 非IO 非比例风险
io_idx <- which(m$is_io)
# 需要从 d 里重新映射（m 和 d 的 pmid 一致）
d$is_io <- sapply(d$trial, function(t) any(sapply(io_kw, function(k) grepl(k, tolower(t)))))
io_nph_idx <- which(d$is_io & !is.na(d$zph))
nonio_nph_idx <- which(!d$is_io & !is.na(d$zph))
cat(sprintf("  IO: %d/%d = %.1f%%\n", sum(d$nph[io_nph_idx]), length(io_nph_idx), sum(d$nph[io_nph_idx])/length(io_nph_idx)*100))
cat(sprintf("  非IO: %d/%d = %.1f%%\n", sum(d$nph[nonio_nph_idx]), length(nonio_nph_idx), sum(d$nph[nonio_nph_idx])/length(nonio_nph_idx)*100))
# Fisher
ft <- fisher.test(matrix(c(sum(d$nph[io_nph_idx]), length(io_nph_idx)-sum(d$nph[io_nph_idx]),
                           sum(d$nph[nonio_nph_idx]), length(nonio_nph_idx)-sum(d$nph[nonio_nph_idx])), nrow=2))
cat(sprintf("  Fisher p = %.6f\n", ft$p.value))

# Table 3: 显著性一致率 + 方向反转（从次要结果读）
cat("\n【Table 3 显著性一致率/方向反转】见 次要结果.txt\n")

cat("\n========== 数字汇总完成 ==========\n")
