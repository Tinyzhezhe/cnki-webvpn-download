#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Parse CNKI exported records (RIS / EndNote / RefWorks / CSV) into a Markdown citation checklist.

Usage:
    python3 scripts/parse_cnki_exports.py --input records.ris --output citation-list.md
    python3 scripts/parse_cnki_exports.py --input exports_dir --output citation-list.md --title "参考论文清单"

No third-party dependencies. Supported formats are detected from content:
  - RIS (.ris, .txt): lines like "TY  - JOUR", "AU  - ...", "ER  -"
  - EndNote / CNKI E-Study / NoteExpress (.enw, .txt): lines like "%0 Journal Article", "%A ..."
  - RefWorks (.txt): lines like "RT Journal Article", "A1 ..."
  - CSV/TSV with common CNKI column headers (UTF-8 or GB18030)
"""

from __future__ import annotations

import argparse
import csv
import datetime as _dt
import io
import os
import re
import sys
from typing import Dict, List


def read_text(path: str) -> str:
    with open(path, "rb") as f:
        raw = f.read()
    for enc in ("utf-8-sig", "utf-8", "gb18030", "gbk", "latin-1"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="replace")


def new_record() -> Dict:
    return {
        "type": "",
        "authors": [],
        "title": "",
        "journal": "",
        "year": "",
        "volume": "",
        "issue": "",
        "pages": "",
        "doi": "",
        "url": "",
        "keywords": [],
        "abstract": "",
        "cited": "",
        "downloads": "",
        "notes": [],
        "language": "",
    }


def parse_notes(rec: Dict, text: str) -> None:
    if not text:
        return
    rec["notes"].append(text)
    m = re.search(r"被引\s*[:：]?\s*(\d+)", text)
    if m and not rec["cited"]:
        rec["cited"] = m.group(1)
    m = re.search(r"下载\s*[:：]?\s*(\d+)", text)
    if m and not rec["downloads"]:
        rec["downloads"] = m.group(1)


def parse_ris(text: str) -> List[Dict]:
    records: List[Dict] = []
    rec = new_record()
    for line in text.splitlines():
        m = re.match(r"^([A-Z0-9]{2})\s{2}-\s?(.*)$", line)
        if m:
            tag = m.group(1)
            val = m.group(2).strip()
        else:
            continue
        if tag == "TY":
            rec = new_record()
            rec["type"] = val
        elif tag in ("AU", "A1", "A2"):
            if val:
                rec["authors"].append(val)
        elif tag in ("TI", "T1"):
            rec["title"] = rec["title"] or val
        elif tag in ("T2", "JO", "JF", "JA", "J2"):
            rec["journal"] = rec["journal"] or val
        elif tag in ("PY", "Y1", "DA"):
            m = re.search(r"(19|20)\d{2}", val)
            rec["year"] = rec["year"] or (m.group(0) if m else val)
        elif tag == "VL":
            rec["volume"] = val
        elif tag == "IS":
            rec["issue"] = val
        elif tag == "SP":
            rec["pages"] = val if not rec["pages"] else rec["pages"] + "-" + val
        elif tag == "EP":
            if rec["pages"] and not rec["pages"].endswith("-" + val):
                rec["pages"] = rec["pages"] + "-" + val if "-" not in rec["pages"] else rec["pages"]
        elif tag in ("DO", "M3"):
            if tag == "DO" or not rec["doi"]:
                rec["doi"] = val
        elif tag in ("UR", "L1", "L2"):
            rec["url"] = rec["url"] or val
        elif tag == "KW":
            if val:
                rec["keywords"].append(val)
        elif tag in ("AB", "N2"):
            rec["abstract"] = rec["abstract"] or val
        elif tag in ("N1", "NO", "Z1"):
            parse_notes(rec, val)
        elif tag == "LA":
            rec["language"] = val
        elif tag == "ER":
            records.append(rec)
            rec = new_record()
    if any(rec[k] for k in ("title", "authors", "journal")):
        records.append(rec)
    return [r for r in records if r["title"] or r["journal"] or r["authors"]]


def parse_endnote(text: str) -> List[Dict]:
    records: List[Dict] = []
    rec = new_record()
    started = False

    def flush() -> None:
        nonlocal rec
        if any(rec[k] for k in ("title", "authors", "journal")):
            records.append(rec)
        rec = new_record()

    for line in text.splitlines():
        if not line.strip():
            if started and rec["title"] == "" and rec["authors"] == [] and rec["journal"] == "":
                pass
            continue
        if line.startswith("%") and len(line) >= 2:
            tag = line[:2]
            val = line[2:].strip()
            if tag == "%0":
                if started and any(rec[k] for k in ("title", "authors", "journal")):
                    flush()
                started = True
                rec["type"] = val
            elif tag == "%A":
                if val:
                    rec["authors"].append(val)
            elif tag == "%T":
                rec["title"] = rec["title"] or val
            elif tag in ("%J", "%B"):
                if tag == "%J" or not rec["journal"]:
                    rec["journal"] = val
            elif tag in ("%D", "%8"):
                m = re.search(r"(19|20)\d{2}", val)
                rec["year"] = rec["year"] or (m.group(0) if m else val)
            elif tag == "%V":
                rec["volume"] = val
            elif tag == "%N":
                rec["issue"] = val
            elif tag == "%P":
                rec["pages"] = val
            elif tag == "%R":
                rec["doi"] = val
            elif tag == "%U":
                rec["url"] = rec["url"] or val
            elif tag == "%K":
                if val:
                    rec["keywords"].append(val)
            elif tag == "%X":
                rec["abstract"] = rec["abstract"] or val
            elif tag in ("%Z", "%~", "%M"):
                parse_notes(rec, val)
            elif tag == "%G":
                rec["language"] = val
        else:
            # continuation line of previous field is ignored for simplicity
            continue
    if any(rec[k] for k in ("title", "authors", "journal")):
        records.append(rec)
    return [r for r in records if r["title"] or r["journal"] or r["authors"]]


def parse_refworks(text: str) -> List[Dict]:
    records: List[Dict] = []
    rec = new_record()
    for line in text.splitlines():
        m = re.match(r"^([A-Z][A-Z0-9])\s+(.*)$", line)
        if not m:
            continue
        tag, val = m.group(1), m.group(2).strip()
        if tag == "RT":
            rec = new_record()
            rec["type"] = val
        elif tag in ("A1", "A2"):
            if val:
                rec["authors"].append(val)
        elif tag in ("T1", "TI"):
            rec["title"] = rec["title"] or val
        elif tag in ("JF", "JO", "T2"):
            rec["journal"] = rec["journal"] or val
        elif tag == "YR":
            m2 = re.search(r"(19|20)\d{2}", val)
            rec["year"] = rec["year"] or (m2.group(0) if m2 else val)
        elif tag == "VO":
            rec["volume"] = val
        elif tag == "IS":
            rec["issue"] = val
        elif tag == "SP":
            rec["pages"] = val
        elif tag == "OP":
            if rec["pages"] and not rec["pages"].endswith("-" + val):
                rec["pages"] = rec["pages"] + "-" + val
        elif tag == "DO":
            rec["doi"] = val
        elif tag == "LK":
            rec["url"] = rec["url"] or val
        elif tag == "K1":
            if val:
                rec["keywords"].append(val)
        elif tag == "AB":
            rec["abstract"] = rec["abstract"] or val
        elif tag in ("RD", "NO"):
            parse_notes(rec, val)
    if any(rec[k] for k in ("title", "authors", "journal")):
        records.append(rec)
    return [r for r in records if r["title"] or r["journal"] or r["authors"]]


CSV_HEADER_MAP = {
    "title": ["题名", "篇名", "标题", "title", "ti"],
    "authors": ["作者", "责任者", "author", "authors", "au"],
    "journal": ["来源", "刊名", "期刊", "文献来源", "journal", "source", "t2", "jo"],
    "year": ["年", "年份", "发表时间", "日期", "year", "date", "py"],
    "volume": ["卷", "volume", "vl"],
    "issue": ["期", "issue", "is"],
    "pages": ["页码", "页", "pages", "page", "sp"],
    "doi": ["doi", "DOI"],
    "url": ["链接", "网址", "url", "地址", "link"],
    "cited": ["被引", "被引次数", "cited", "cited_by"],
    "downloads": ["下载", "下载次数", "downloads", "download"],
    "keywords": ["关键词", "keyword", "keywords", "kw"],
}


def parse_csv_like(text: str) -> List[Dict]:
    records: List[Dict] = []
    first_line = text.splitlines()[0] if text.splitlines() else ""
    delim = "\t" if "\t" in first_line and "," not in first_line else ","
    reader = csv.DictReader(io.StringIO(text), delimiter=delim)
    if not reader.fieldnames:
        return records
    lower_map = {h.strip().lower(): h for h in reader.fieldnames if h}
    mapping: Dict[str, str] = {}
    for key, aliases in CSV_HEADER_MAP.items():
        for alias in aliases:
            if alias.lower() in lower_map:
                mapping[key] = lower_map[alias.lower()]
                break
    if "title" not in mapping and "journal" not in mapping:
        return records
    for row in reader:
        rec = new_record()
        for key, col in mapping.items():
            val = (row.get(col) or "").strip()
            if not val:
                continue
            if key == "authors":
                parts = re.split(r"[;；,，、]\s*", val)
                rec["authors"] = [p.strip() for p in parts if p.strip()]
            elif key == "keywords":
                parts = re.split(r"[;；]\s*", val)
                rec["keywords"] = [p.strip() for p in parts if p.strip()]
            elif key == "year":
                m = re.search(r"(19|20)\d{2}", val)
                rec["year"] = m.group(0) if m else val
            else:
                rec[key] = val
        if rec["title"] or rec["journal"] or rec["authors"]:
            records.append(rec)
    return records


def parse_file(path: str) -> List[Dict]:
    text = read_text(path)
    stripped = text.lstrip("\ufeff\r\n\t ")
    if re.search(r"^TY\s{2}-", stripped, flags=re.M):
        return parse_ris(text)
    if re.search(r"^%0\s", stripped, flags=re.M):
        return parse_endnote(text)
    if re.search(r"^RT\s", stripped, flags=re.M):
        return parse_refworks(text)
    return parse_csv_like(text)


def norm_key(rec: Dict) -> str:
    if rec["doi"]:
        return "doi:" + rec["doi"].lower().strip()
    t = re.sub(r"[\s\W_]+", "", rec["title"] or "").lower()
    return "t:" + t + "|" + (rec["year"] or "")


def dedupe(records: List[Dict]) -> (List[Dict], int):
    seen = set()
    out = []
    removed = 0
    for r in records:
        k = norm_key(r)
        if k in seen:
            removed += 1
            continue
        seen.add(k)
        out.append(r)
    return out, removed


def fmt_authors(authors: List[str]) -> str:
    if not authors:
        return ""
    has_cjk = any(re.search(r"[\u4e00-\u9fff]", a or "") for a in authors)
    shown = authors[:3]
    s = ", ".join(shown)
    if len(authors) > 3:
        s += ", 等" if has_cjk else ", et al"
    return s


def fmt_citation(rec: Dict) -> str:
    parts = []
    a = fmt_authors(rec["authors"])
    if a:
        parts.append(a + ". ")
    title = rec["title"].strip() or "（题名缺失）"
    parts.append(title)
    if rec["type"] and "book" in rec["type"].lower():
        parts.append("[M]")
    elif rec["type"] and ("thesis" in rec["type"].lower() or "dissertation" in rec["type"].lower()):
        parts.append("[D]")
    elif rec["type"] and "conference" in rec["type"].lower():
        parts.append("[C]")
    else:
        parts.append("[J]")
    tail = []
    if rec["journal"]:
        tail.append(rec["journal"])
    yy = rec["year"]
    vol = rec["volume"]
    iss = rec["issue"]
    pages = rec["pages"]
    if yy:
        ypart = yy
        if vol:
            ypart += ", " + vol
        if iss:
            ypart += "(" + iss + ")" if vol else ", (" + iss + ")"
        if pages:
            ypart += ": " + pages
        tail.append(ypart)
    elif rec["journal"]:
        if pages:
            tail.append(pages)
    s = "".join(parts)
    if tail:
        s += ". " + ", ".join(tail) + "."
    if rec["doi"]:
        s += " DOI: " + rec["doi"] + "."
    elif rec["url"]:
        s += " " + rec["url"]
    return s


def esc_cell(s: str) -> str:
    return (s or "").replace("|", "\\|").replace("\n", " ").strip()


def render_markdown(records: List[Dict], sources: List[str], removed: int, title: str) -> str:
    now = _dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    lines = [
        f"# {title}",
        "",
        f"> 由 `parse_cnki_exports.py` 于 {now} 自动生成。引用格式为近似 GB/T 7714，**投稿前请按目标期刊要求核对作者顺序、卷期页、DOI 与中英文双语著录**。",
        "",
        f"- 导入文件：{', '.join(os.path.basename(p) for p in sources)}",
        f"- 有效记录：{len(records)} 条（去重移除 {removed} 条重复记录）",
        "",
        "## 一、总览表",
        "",
        "| 序号 | 题名 | 第一作者 | 来源 | 年份 | 卷(期) | 页码 | 被引 | 下载 | DOI |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for i, r in enumerate(records, 1):
        vol_iss = "/".join(x for x in (r["volume"], r["issue"]) if x)
        first = r["authors"][0] if r["authors"] else ""
        lines.append(
            "| {} | {} | {} | {} | {} | {} | {} | {} | {} | {} |".format(
                i,
                esc_cell(r["title"]),
                esc_cell(first),
                esc_cell(r["journal"]),
                esc_cell(r["year"]),
                esc_cell(vol_iss),
                esc_cell(r["pages"]),
                esc_cell(r["cited"]),
                esc_cell(r["downloads"]),
                esc_cell(r["doi"]),
            )
        )
    lines += ["", "## 二、逐条引用格式", ""]
    for i, r in enumerate(records, 1):
        lines.append(f"### [{i}] {r['title'] or '（题名缺失）'}")
        lines.append("")
        lines.append(f"- **引用格式**：{fmt_citation(r)}")
        lines.append(f"- **作者**：{'; '.join(r['authors']) or '—'}")
        lines.append(f"- **来源**：{r['journal'] or '—'}，{r['year'] or '—'}，{r['volume'] or '—'}({r['issue'] or '—'}): {r['pages'] or '—'}")
        lines.append(f"- **DOI**：{r['doi'] or '—'}")
        if r["url"]:
            lines.append(f"- **链接**：{r['url']}")
        if r["keywords"]:
            lines.append(f"- **关键词**：{'; '.join(r['keywords'])}")
        if r["cited"] or r["downloads"]:
            lines.append(f"- **被引/下载**：被引 {r['cited'] or '—'} / 下载 {r['downloads'] or '—'}")
        lines.append("- **期刊等级**：待核对（北大核心 / CSCD / CSSCI / EI / 科技核心 / SCIE / SSCI 等，按学校口径填写）")
        lines.append("- **状态/备注**：待补充（是否已下载 PDF、建议引用位置、是否缺失）")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Parse CNKI exported records into a Markdown citation checklist.")
    ap.add_argument("--input", "-i", required=True, help="An export file or a directory containing export files")
    ap.add_argument("--output", "-o", required=True, help="Output Markdown path")
    ap.add_argument("--title", "-t", default="文献引用清单", help="Title of the generated Markdown")
    args = ap.parse_args()

    input_path = os.path.abspath(args.input)
    files: List[str] = []
    if os.path.isdir(input_path):
        for name in sorted(os.listdir(input_path)):
            p = os.path.join(input_path, name)
            if os.path.isfile(p) and os.path.splitext(name)[1].lower() in (".ris", ".txt", ".enw", ".csv", ".tsv"):
                files.append(p)
    elif os.path.isfile(input_path):
        files.append(input_path)
    else:
        print(f"Input not found: {input_path}", file=sys.stderr)
        return 2
    if not files:
        print("No supported export files found (.ris/.txt/.enw/.csv/.tsv).", file=sys.stderr)
        return 2

    all_records: List[Dict] = []
    for path in files:
        parsed = parse_file(path)
        if not parsed:
            print(f"Warning: no records parsed from {path}", file=sys.stderr)
        all_records.extend(parsed)

    records, removed = dedupe(all_records)
    md = render_markdown(records, files, removed, args.title)
    out_path = os.path.abspath(args.output)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(md)
    print(f"Parsed {len(records)} unique records from {len(files)} file(s); wrote {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
