"""Find where the CN client actually carries English prose.

Some tables store a Chinese string and its English counterpart in the same row
(duplicated columns), which is real English story text shipped in the CN build.
This scans every table for rows holding both, and exports the English side.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections.abc import Sequence
from typing import Any

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _paths import CJK_RE, configure_utf8_stdout  # noqa: E402

configure_utf8_stdout()

TABLES = "tables"
OUT = "out"
CJK = CJK_RE
LATIN_WORD = re.compile(r"[A-Za-z]{3,}")
TAG = re.compile(r"<[^>]{1,40}>")


def rows_of(name: str, tables_dir: str = TABLES) -> list[list[Any]]:
    try:
        with open(os.path.join(tables_dir, name + ".json"), encoding="utf-8") as f:
            d = json.load(f)
    except Exception:
        return []
    if isinstance(d, list):
        for x in d:
            if isinstance(x, list) and x and isinstance(x[0], list):
                return x
    return []


def strip_tags(s: str) -> str:
    return re.sub(r"\s+", " ", TAG.sub("", s)).strip()


def is_en_prose(s: Any) -> bool:
    """Real English prose: sentence-like, not an asset id or tag soup."""
    if not isinstance(s, str) or CJK.search(s):
        return False
    plain = strip_tags(s)
    if len(plain) < 25:
        return False
    # reject asset identifiers such as play_activityvoc_plot20_hero3008_2620
    if re.fullmatch(r"[A-Za-z0-9_./#|\- ]+", plain) and "_" in plain:
        return False
    if re.search(r"[a-z]{3,}_[a-z0-9_]{3,}", plain):
        return False
    # reject condition expressions such as FinishTask=40001 and X>=10
    if "=" in plain or ">=" in plain or "<=" in plain:
        return False
    words = LATIN_WORD.findall(plain)
    if len(words) < 6:
        return False
    # sentence-like: has lowercase function words typical of prose
    if not re.search(r"\b(the|and|of|to|is|was|were|you|that|with|for)\b", plain, re.I):
        return False
    # require spaces between words (rules out identifiers)
    if plain.count(" ") < len(words) * 0.6:
        return False
    return True


def is_cn_prose(s: Any) -> bool:
    return isinstance(s, str) and len(CJK.findall(s)) >= 6


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Scan config tables for embedded English prose and export matches.",
    )
    parser.add_argument("--tables", default=TABLES, help=f"Tables directory (default: {TABLES})")
    parser.add_argument("--out", default=OUT, help=f"Output directory (default: {OUT})")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> None:
    args = parse_args(argv)
    tables_dir = args.tables
    out_dir = args.out

    os.makedirs(out_dir, exist_ok=True)
    names = sorted(f[:-5] for f in os.listdir(tables_dir) if f.endswith(".json"))

    hits: list[tuple[int, int, int, int, str]] = []
    en_only_tables: list[str] = []
    for n in names:
        rr = rows_of(n, tables_dir)
        if len(rr) < 3:
            continue
        ncol = max(len(r) for r in rr)
        en_rows = 0
        cn_rows = 0
        for r in rr:
            if any(is_en_prose(v) for v in r):
                en_rows += 1
            if any(is_cn_prose(v) for v in r):
                cn_rows += 1
        if en_rows:
            hits.append((en_rows, cn_rows, len(rr), ncol, n))
            if cn_rows == 0:
                en_only_tables.append(n)

    hits.sort(reverse=True)
    print("tables containing English prose:", len(hits))
    for e, c, tot, ncol, n in hits[:30]:
        print(f"   en_rows={e:5d} cn_rows={c:5d} rows={tot:6d} cols={ncol:3d}  {n}")
    print()
    print("English-only tables (no Chinese prose at all):", en_only_tables)

    # export English prose found anywhere
    total = 0
    with open(os.path.join(out_dir, "english_text_found.jsonl"), "w", encoding="utf-8") as f:
        for e, c, tot, ncol, n in hits:
            for ri, r in enumerate(rows_of(n, tables_dir)):
                for ci, v in enumerate(r):
                    if is_en_prose(v):
                        f.write(json.dumps({
                            "table": n, "row": ri, "col": ci,
                            "text": strip_tags(v), "raw": v,
                        }, ensure_ascii=False) + "\n")
                        total += 1
    print("english prose entries exported:", total)

    with open(os.path.join(out_dir, "english_tables_report.tsv"), "w", encoding="utf-8") as f:
        f.write("table\ten_rows\tcn_rows\trows\tcols\n")
        for e, c, tot, ncol, n in hits:
            f.write(f"{n}\t{e}\t{c}\t{tot}\t{ncol}\n")


if __name__ == "__main__":
    main()
