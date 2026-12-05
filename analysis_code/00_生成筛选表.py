#!/usr/bin/env python3
# 生成筛选用表：主窗口按两时期各随机排列（种子 20261201），校准集全筛。
# 只排顺序、不做判断；"决定"列留空待人工填。
import csv, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "01_检索")
OUT = HERE
SEED = 20261201

def yr(d):
    return d.split()[0][:4] if d else ""


def load(name):
    p = os.path.join(SRC, name)
    with open(p, encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def write(rows, path):
    cols = ["顺序", "PMID", "期刊", "出版日期", "年份", "标题", "DOI",
            "出版类型", "摘要", "决定"]
    keymap = {"顺序": "顺序", "PMID": "pmid", "期刊": "journal", "出版日期": "pubdate",
              "年份": "年份", "标题": "title", "DOI": "doi", "出版类型": "pubtype",
              "摘要": "abstract", "决定": "决定"}
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for r in rows:
            w.writerow([r.get(keymap[k], "") for k in cols])


def period_split(main):
    p1 = [r for r in main if yr(r["pubdate"]) in ("2015", "2016", "2017", "2018", "2019", "2020")]
    p2 = [r for r in main if yr(r["pubdate"]) in ("2021", "2022", "2023", "2024", "2025")]
    return p1, p2


def shuffle_and_number(rows):
    rng = random.Random(SEED)
    rng.shuffle(rows)
    for i, r in enumerate(rows, 1):
        r["顺序"] = str(i)
    return rows


def main():
    main = load("题录_主窗口.tsv")
    cal = load("题录_2014校准.tsv")
    p1, p2 = period_split(main)
    p1 = shuffle_and_number(p1)
    p2 = shuffle_and_number(p2)
    cal = shuffle_and_number(cal)

    for r in main + cal:
        r["年份"] = yr(r["pubdate"])
        r["决定"] = ""

    write(p1, os.path.join(OUT, "筛选表_2015_2020.csv"))
    write(p2, os.path.join(OUT, "筛选表_2021_2025.csv"))
    write(cal, os.path.join(OUT, "筛选表_2014校准.csv"))

    print(f"2015-2020: {len(p1)} 条")
    print(f"2021-2025: {len(p2)} 条")
    print(f"2014 校准: {len(cal)} 条")
    print(f"种子: {SEED}")
    print("DONE")


if __name__ == "__main__":
    main()
