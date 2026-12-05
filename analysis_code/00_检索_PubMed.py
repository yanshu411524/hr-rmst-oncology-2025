#!/usr/bin/env python3
# 检索脚本：PubMed 导出七刊 2015-2025 主窗口 + 五刊 2014 下半年校准集
# 出版日期 = esummary 的 pubdate（[pdat] = 期刊正式出刊日期），用于窗口归属与两时期分组。
import json, os, subprocess, sys, time, xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
NCBI = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"

JOURNALS = {
    "NEJM": '"N Engl J Med"[Journal]',
    "Lancet": '"Lancet"[Journal]',
    "JAMA": '"JAMA"[Journal]',
    "BMJ": '"BMJ"[Journal]',
    "JCO": '"J Clin Oncol"[Journal]',
    "Lancet Oncol": '"Lancet Oncol"[Journal]',
    "JAMA Oncol": '"JAMA Oncol"[Journal]',
}
GENERAL = {"NEJM", "Lancet", "JAMA", "BMJ"}
FIVE = ["NEJM", "Lancet", "JAMA", "JCO", "Lancet Oncol"]

PHASE = '("Clinical Trial, Phase III"[Publication Type] OR "phase III"[tiab] OR "phase 3"[tiab] OR "phase II/III"[tiab] OR "phase 2/3"[tiab])'
RCT = '(randomized controlled trial[pt] OR randomised[tiab] OR randomized[tiab])'
CANCER = '(Neoplasms[Mesh] OR cancer[tiab] OR carcinoma[tiab] OR sarcoma[tiab] OR melanoma[tiab] OR lymphoma[tiab] OR leukemia[tiab] OR leukaemia[tiab] OR myeloma[tiab] OR neoplasm[tiab] OR tumour[tiab] OR tumor[tiab])'

MONTHS = {m: i + 1 for i, m in enumerate(
    ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])}


def curl(url, pairs, tries=5):
    last = b""
    for i in range(tries):
        cmd = ["curl", "-s", url]
        for k, v in pairs:
            cmd += ["--data-urlencode", f"{k}={v}"]
        last = subprocess.check_output(cmd, timeout=180)
        try:
            return json.loads(last)
        except Exception:
            time.sleep(1.5 * (i + 1))
    raise SystemExit(last[:600])


def esearch(term, mindate=None, maxdate=None):
    pairs = [("db", "pubmed"), ("retmode", "json"), ("retmax", "100000"), ("term", term)]
    if mindate:
        pairs += [("mindate", mindate), ("maxdate", maxdate), ("datetype", "pdat")]
    data = curl(f"{NCBI}/esearch.fcgi", pairs)
    time.sleep(0.4)
    res = data["esearchresult"]
    return int(res["count"]), res.get("idlist", [])


def jterm(name):
    q = f"{JOURNALS[name]} AND {PHASE} AND {RCT}"
    if name in GENERAL:
        q += f" AND {CANCER}"
    return q


def esummary_pubdate(ids):
    """返回 {pmid: pubdate}，pubdate = [pdat] 正式出刊日期."""
    out = {}
    for i in range(0, len(ids), 200):
        batch = ids[i:i + 200]
        data = curl(f"{NCBI}/esummary.fcgi",
                    [("db", "pubmed"), ("retmode", "json"), ("version", "2.0"),
                     ("id", ",".join(batch))])
        time.sleep(0.4)
        res = data.get("result", {})
        for u in res.get("uids", []):
            out[u] = res[u].get("pubdate", "")
    return out


def efetch_batches(ids):
    """efetch 完整 XML，每批最多 200."""
    batches = []
    for i in range(0, len(ids), 200):
        batch = ids[i:i + 200]
        cmd = ["curl", "-s", f"{NCBI}/efetch.fcgi"]
        for k, v in [("db", "pubmed"), ("retmode", "xml"), ("rettype", "medline"),
                     ("id", ",".join(batch))]:
            cmd += ["--data-urlencode", f"{k}={v}"]
        batches.append(subprocess.check_output(cmd, timeout=180))
        time.sleep(0.4)
    return batches


def parse_medline(batches):
    recs = []
    for xml in batches:
        root = ET.fromstring(xml)
        for art in root.findall(".//PubmedArticle"):
            pmid = art.findtext(".//PMID") or ""
            title = ""
            t = art.find(".//Article/ArticleTitle")
            if t is not None:
                title = " ".join("".join(t.itertext()).split())
            journal = ""
            jt = art.find(".//Article/Journal/Title")
            if jt is not None:
                journal = " ".join("".join(jt.itertext()).split())
            else:
                journal = art.findtext(".//Article/Journal/ISOAbbreviation") or ""
            pd = art.find(".//Article/Journal/JournalIssue/PubDate")
            printdate = ""
            if pd is not None:
                printdate = " ".join(x for x in [pd.findtext("Year") or "",
                                                 pd.findtext("Month") or "",
                                                 pd.findtext("Day") or ""] if x).strip()
            pubtypes = [t.text for t in art.findall(".//PublicationType") if t.text]
            abst = []
            for a in art.findall(".//Abstract/AbstractText"):
                txt = " ".join("".join(a.itertext()).split())
                lbl = a.get("Label")
                abst.append(f"{lbl}: {txt}" if lbl else txt)
            abstract = " ".join(abst)
            authors = []
            for au in art.findall(".//AuthorList/Author"):
                ln = au.findtext("LastName") or ""
                ini = au.findtext("Initials") or ""
                if ln:
                    authors.append(f"{ln} {ini}".strip())
            doi = ""
            for e in art.findall(".//ELocationID"):
                if e.get("EIdType") == "doi":
                    doi = e.text
            if not doi:
                for aid in art.findall(".//ArticleIdList/ArticleId"):
                    if aid.get("IdType") == "doi":
                        doi = aid.text
            recs.append({"pmid": pmid, "title": title, "journal": journal,
                         "printdate": printdate, "pubtype": "; ".join(pubtypes),
                         "abstract": abstract, "authors": "; ".join(authors), "doi": doi})
    return recs


def pdate_key(pubdate):
    """把 '2015 Jan 29' 解析成 (year, month, day)。缺省按 1 月 1 日。"""
    parts = pubdate.split()
    if not parts:
        return (0, 0, 0)
    year = int(parts[0]) if parts[0].isdigit() else 0
    month = MONTHS.get(parts[1], 1) if len(parts) > 1 else 1
    day = int(parts[2]) if len(parts) > 2 and parts[2].isdigit() else 1
    return (year, month, day)


def write_tsv(recs, path):
    cols = ["pmid", "journal", "pubdate", "printdate", "title", "authors", "pubtype", "doi", "abstract"]
    with open(path, "w") as f:
        f.write("\t".join(cols) + "\n")
        for r in recs:
            f.write("\t".join((r.get(c) or "").replace("\t", " ") for c in cols) + "\n")


def main():
    os.makedirs(HERE, exist_ok=True)
    ids_by = {}
    print("== esearch ==", flush=True)
    for name in JOURNALS:
        n, ids = esearch(jterm(name), "2015/01/01", "2025/12/31")
        ids_by[name] = ids
        print(f"  主窗口 {name}: {n}", flush=True)
    for name in FIVE:
        n, ids = esearch(jterm(name), "2014/07/01", "2014/12/31")
        ids_by.setdefault(name, []).extend(ids)
        print(f"  校准 {name}: {n}", flush=True)

    # 并集去重
    seen = {}
    for name, ids in ids_by.items():
        for pid in ids:
            seen.setdefault(pid, set()).add(name)
    all_ids = list(seen.keys())
    print(f"  唯一 PMID 总数: {len(all_ids)}", flush=True)

    print("== esummary pubdate ==", flush=True)
    pdate = esummary_pubdate(all_ids)
    print(f"  拿到 {len(pdate)} 条日期", flush=True)

    print("== efetch ==", flush=True)
    recs = {r["pmid"]: r for r in parse_medline(efetch_batches(all_ids))}
    print(f"  解析 {len(recs)} 条", flush=True)

    # 归属
    main, cal, excluded = [], [], []
    for pid in all_ids:
        pd = pdate.get(pid, "")
        y, m, d = pdate_key(pd)
        r = recs.get(pid, {"pmid": pid, "title": "", "journal": "", "printdate": "",
                           "pubtype": "", "abstract": "", "authors": "", "doi": ""})
        r["pubdate"] = pd
        if 2015 <= y <= 2025:
            main.append(r)
        elif y == 2014 and m >= 7:
            cal.append(r)
        else:
            excluded.append(r)

    print(f"  主窗口: {len(main)}, 校准集: {len(cal)}, 排除: {len(excluded)}", flush=True)
    write_tsv(main, os.path.join(HERE, "题录_主窗口.tsv"))
    write_tsv(cal, os.path.join(HERE, "题录_2014校准.tsv"))
    write_tsv(excluded, os.path.join(HERE, "题录_排除_边界外.tsv"))

    json.dump({k: sorted(v) for k, v in ids_by.items()},
              open(os.path.join(HERE, "各期刊_PMID.json"), "w"), indent=1)
    json.dump({"main": [r["pmid"] for r in main], "cal": [r["pmid"] for r in cal],
               "excluded": [r["pmid"] for r in excluded]},
              open(os.path.join(HERE, "PMID清单.json"), "w"))
    print("DONE", flush=True)


if __name__ == "__main__":
    main()
