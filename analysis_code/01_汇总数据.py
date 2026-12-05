#!/usr/bin/env python3
# 01_汇总数据.py —— 汇总所有定稿篇的 HR/RMST 数据，生成主表
# 主结果定义：每个试验的 (重建HR / RMST之比)，两者都变换成 >1 利于实验臂。

import csv, os, json
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ADJ_DIR = os.path.join(ROOT, "04_描点", "核对")
RECON_DIR = os.path.join(ROOT, "04_描点", "重建")
LIST_PATH = os.path.join(ROOT, "04_描点", "描点工作清单.csv")

# 1) 读裁决表，确定每篇的定稿 HR 用谁的
# 注意：同一 PMID 可能有多行（旧"未重建" + 新"采用例外"），取"定稿HR 非空"的那条
adj = {}
for r in csv.DictReader(open(os.path.join(ADJ_DIR, "分歧清单_裁决.csv"), encoding="utf-8-sig")):
    pmid = r["pmid"]
    if r.get("定稿HR", "").strip():
        # 若已存在但之前的没有定稿HR，覆盖；若都有定稿HR，保留先出现的（通常是最新追加在后的）
        adj[pmid] = r

# 2) 读工作清单，拿每篇的集合归属
rows = {r["PMID"]: r for r in csv.DictReader(open(LIST_PATH, encoding="utf-8-sig"))}

# 3) 汇总：对每个定稿 PMID，找到对应的重建 CSV（取定稿人那一份）
records = []
for pmid, adjr in adj.items():
    s = rows.get(pmid, {}).get("集合", "?")
    # 定稿 HR 用谁的：从裁决依据看是"采用冯磊"还是"采用李蓓"，还是"两份一致"
    adjudication = adjr.get("裁决", "")
    final_hr = float(adjr["定稿HR"])

    # 找到重建 CSV：优先用"采用"的那个人的
    recon = None
    if "李蓓" in adjudication and "冯磊" not in adjudication:
        # 采用李蓓
        path = os.path.join(RECON_DIR, "李蓓", f"{pmid}.csv")
    else:
        # 采用冯磊 或 两份一致（默认冯磊）
        path = os.path.join(RECON_DIR, "冯磊", f"{pmid}.csv")
    if not os.path.exists(path):
        # 回退：任一人
        for sub in ["冯磊", "李蓓"]:
            p2 = os.path.join(RECON_DIR, sub, f"{pmid}.csv")
            if os.path.exists(p2):
                path = p2
                break
    if os.path.exists(path):
        rows_csv = list(csv.DictReader(open(path, encoding="utf-8-sig")))
        if rows_csv:
            recon = rows_csv[0]

    if recon is None:
        print(f"警告：{pmid} 找不到重建 CSV")
        continue

    # 提取字段
    def f(v):
        try: return float(v)
        except: return None

    pub_hr = f(recon.get("pub_hr"))
    recon_hr = f(recon.get("recon_hr"))
    recon_hr_lo = f(recon.get("recon_hr_lo"))
    recon_hr_hi = f(recon.get("recon_hr_hi"))
    rmst_ratio = f(recon.get("rmst_ratio"))
    zph_p = f(recon.get("zph_p"))
    tstar = f(recon.get("tstar"))
    rmst0 = f(recon.get("rmst_arm0"))
    rmst1 = f(recon.get("rmst_arm1"))
    outcome = recon.get("outcome", "")
    trial = recon.get("trial", "")

    # 关键：方向变换。RMST 之比和 HR 都要 >1 利于实验臂。
    # CSV 里 recon_hr 和 rmst_ratio 的方向可能不一致（HR>1 是风险高=不利，RMST_ratio>1 是时间长=有利）
    # 注册定义：HR 要 invert 使 >1 利于实验臂；RMST 之比 >1 已经利于实验臂。
    # 所以：HR_transformed = 1/recon_hr 若 recon_hr < 1（即实验臂受益时 HR<1，取倒数使>1）
    # 实际上 Trinquart 的做法：把 HR 取倒数，使 HR>1 和 RMST_ratio>1 都表示实验臂有利。
    if recon_hr and recon_hr > 1:
        hr_fav = 1.0 / recon_hr  # HR>1 表示实验臂风险高（不利），取倒数
    elif recon_hr:
        hr_fav = recon_hr  # 已经 <1 表示有利？不对，要统一到 >1 有利
    # 修正：统一到 ">1 表示实验臂有利"
    # RMST_ratio = rmst_arm1/rmst_arm0，>1 表示 arm1 生存更长（有利）
    # HR = arm1 vs arm0 的风险，<1 表示 arm1 风险低（有利）
    # 变换 HR 使 >1 有利：hr_fav = 1/recon_hr
    if recon_hr and recon_hr > 0:
        hr_fav = 1.0 / recon_hr
    else:
        hr_fav = None

    # 主结果比值 = hr_fav / rmst_ratio（两者都 >1 利于实验臂）
    # 但 Trinquart 的 1.11 是 "HR 比 RMST 之比更极端"，即 HR 方向的效应 > RMST 方向的效应
    # ratio = hr_fav / rmst_ratio
    ratio = None
    if hr_fav and rmst_ratio and rmst_ratio > 0:
        ratio = hr_fav / rmst_ratio

    records.append({
        "pmid": pmid,
        "period": s,
        "outcome": outcome,
        "trial": trial,
        "pub_hr": pub_hr,
        "recon_hr": recon_hr,
        "recon_hr_lo": recon_hr_lo,
        "recon_hr_hi": recon_hr_hi,
        "rmst_ratio": rmst_ratio,
        "hr_fav": hr_fav,          # HR 变换后（>1 有利）
        "ratio": ratio,            # 主结果：hr_fav / rmst_ratio
        "zph_p": zph_p,
        "tstar": tstar,
        "rmst0": rmst0,
        "rmst1": rmst1,
        "adjudication": adjudication,
        "final_hr": final_hr,
    })

# 4) 保存主表
out_path = os.path.join(HERE, "主表_汇总.csv")
cols = ["pmid","period","outcome","trial","pub_hr","recon_hr","recon_hr_lo","recon_hr_hi","rmst_ratio","hr_fav","ratio","zph_p","tstar","rmst0","rmst1","adjudication","final_hr"]
with open(out_path, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(cols)
    for r in records:
        w.writerow([r[c] for c in cols])

# 5) 简单统计
from collections import Counter
by_period = Counter(r["period"] for r in records)
print(f"汇总 {len(records)} 篇")
print("按集合:", dict(by_period))
valid_ratio = [r for r in records if r["ratio"]]
print(f"有 ratio 的: {len(valid_ratio)}")
import statistics
if valid_ratio:
    med = statistics.median(r["ratio"] for r in valid_ratio)
    print(f"主结果 ratio 中位数: {med:.4f}")
    for s in ["2015-2020","2021-2025","2014校准"]:
        v = [r["ratio"] for r in valid_ratio if r["period"]==s]
        if v:
            print(f"  {s}: 中位数 {statistics.median(v):.4f} (n={len(v)})")
print(f"\n主表已存 {out_path}")
