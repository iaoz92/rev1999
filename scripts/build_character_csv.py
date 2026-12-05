"""Build the character -> work -> chronology CSV tables.

Ordering rule (stated so it is checkable, not invented):
  * 主线脚本（序章 / 第N章）按章节号排序
  * 活动脚本（标题以【X.Y】开头）按版本号排序
  * 两类不强行合并 —— 游戏里也没有一份公开的"第几章对应哪个版本"的权威表
Each row also carries the script id, which is the client's own authoring order.

Outputs
  角色时间线.csv   一行 = 一个角色在一个脚本中的出场
  角色总表.csv     一行 = 一个角色
"""
from __future__ import annotations

import argparse
import collections
import csv
import json
import os
import re
import sys
from collections.abc import Sequence
from typing import Any

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _paths import configure_utf8_stdout  # noqa: E402

configure_utf8_stdout()

VER = re.compile(r"^【(\d+)\.(\d+)】")
CH = re.compile(r"^第([一二三四五六七八九十]+)章")
CN_NUM = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7,
          "八": 8, "九": 9, "十": 10, "十一": 11, "十二": 12, "十三": 13}


def classify(title: str) -> tuple[str, int | None, tuple[int, int] | None, tuple[int, int, int]]:
    """-> (归类, 主线章节号, 版本元组, 排序键)"""
    if title.startswith("序章"):
        return "主线", 0, None, (0, 0, 0)
    m = CH.match(title)
    if m:
        n = CN_NUM.get(m.group(1), 99)
        return "主线", n, None, (0, n, 0)
    m = VER.match(title)
    if m:
        return "活动", None, (int(m.group(1)), int(m.group(2))), (1, int(m.group(1)), int(m.group(2)))
    return "其它", None, None, (2, 0, 0)


def load_speaker_types(
    tables_dir: str = "tables",
    reference_dir: str = "reference",
) -> dict[str, tuple[str, str]]:
    """Classify every speaker, preferring the game's own roster table.

    Script-only speakers are not necessarily unknown -- many are playable
    characters who simply never speak in the config dialogue tables, so the
    roster must be consulted directly rather than only the earlier sheet.
    """
    out: dict[str, tuple[str, str]] = {}
    # 1) the game's own roster (authoritative)
    p = os.path.join(tables_dir, "character.json")
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            d = json.load(f)
        for x in d:
            if isinstance(x, list) and x and isinstance(x[0], list):
                for r in x:
                    if len(r) > 1 and isinstance(r[0], int) and isinstance(r[1], str):
                        n = r[1].strip()
                        if n and n not in ("？？？", "???", "??"):
                            out[n] = ("可玩角色", str(r[0]))
                break
    # 2) research / id bindings from the earlier sheet (do not overwrite roster)
    p2 = os.path.join(reference_dir, "说话人对应表.tsv")
    if os.path.exists(p2):
        with open(p2, encoding="utf-8") as f:
            head = f.readline().rstrip("\n").split("\t")
            for line in f:
                c = dict(zip(head, line.rstrip("\n").split("\t")))
                n = c.get("说话人") or c.get("说话人原值")
                if n and n not in out:
                    out[n] = (c.get("类型", ""), c.get("游戏内编号", ""))
    print("已归类说话人:", len(out))
    return out


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build character chronology (角色时间线.csv) and summary (角色总表.csv) tables.",
    )
    parser.add_argument("--story", default=os.path.join("story", "剧情脚本.jsonl"),
                        help="Story scripts JSONL input (default: story/剧情脚本.jsonl)")
    parser.add_argument("--tables", default="tables", help="Tables directory (default: tables)")
    parser.add_argument("--reference", default="reference", help="Reference directory (default: reference)")
    parser.add_argument("--out-dir", default=".", help="Output directory for CSV files (default: .)")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> None:
    args = parse_args(argv)
    with open(args.story, encoding="utf-8") as f:
        recs = [json.loads(l) for l in f]
    types = load_speaker_types(args.tables, args.reference)

    scripts: dict[str, str] = {}
    for r in recs:
        scripts.setdefault(r["script"], r["title"])

    # ---- 角色时间线.csv ----
    per: dict[tuple[str, str], collections.Counter[str]] = collections.defaultdict(collections.Counter)
    for r in recs:
        spk = r["speaker"]
        if not spk:
            continue
        per[(spk, r["script"])]["all"] += 1
        if r["narration"]:
            per[(spk, r["script"])]["narr"] += 1
        else:
            per[(spk, r["script"])]["dial"] += 1

    rows: list[dict[str, Any]] = []
    for (spk, sid), c in per.items():
        title = scripts.get(sid, "")
        cat, chno, ver, key = classify(title)
        typ, rid = types.get(spk, ("脚本内角色", ""))
        rows.append(dict(
            角色=spk, 角色编号=rid, 说话人类型=typ,
            归类=cat,
            主线章节=("" if chno is None else ("序章" if chno == 0 else f"第{chno}章")),
            版本=("" if not ver else f"{ver[0]}.{ver[1]}"),
            脚本ID=sid, 脚本标题=title,
            台词数=c["all"], 对白数=c["dial"], 旁白数=c["narr"],
            _key=key))
    rows.sort(key=lambda r: (r["_key"], r["角色"], r["脚本ID"]))
    for i, r in enumerate(rows, 1):
        r["序号"] = i
        del r["_key"]

    os.makedirs(args.out_dir, exist_ok=True)
    cols = ["序号", "角色", "角色编号", "说话人类型", "归类", "主线章节", "版本",
            "脚本ID", "脚本标题", "台词数", "对白数", "旁白数"]
    timeline_path = os.path.join(args.out_dir, "角色时间线.csv")
    with open(timeline_path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    print(f"角色时间线.csv: {len(rows)} 行（角色×脚本）")
    print(f"   涉及角色 {len({r['角色'] for r in rows})} 个，"
          f"脚本 {len({r['脚本ID'] for r in rows})} 个")

    # ---- 角色总表.csv ----
    tot: dict[str, dict[str, Any]] = collections.defaultdict(
        lambda: dict(all=0, dial=0, narr=0, scripts=set(), works=collections.Counter())
    )
    for r in rows:
        t = tot[r["角色"]]
        t["all"] += r["台词数"]
        t["dial"] += r["对白数"]
        t["narr"] += r["旁白数"]
        t["scripts"].add(r["脚本ID"])
        t["works"][r["归类"]] += 1

    out: list[dict[str, Any]] = []
    for spk, t in tot.items():
        typ, rid = types.get(spk, ("脚本内角色", ""))
        ss = sorted(t["scripts"])
        first, last = scripts.get(ss[0], ""), scripts.get(ss[-1], "")
        out.append(dict(角色=spk, 角色编号=rid, 说话人类型=typ,
                        总台词数=t["all"], 对白数=t["dial"], 旁白数=t["narr"],
                        出场脚本数=len(t["scripts"]),
                        主线出场=t["works"].get("主线", 0),
                        活动出场=t["works"].get("活动", 0),
                        其它出场=t["works"].get("其它", 0),
                        最小编号脚本=first, 最大编号脚本=last))
    out.sort(key=lambda r: -r["总台词数"])
    cols2 = (
        list(out[0].keys())
        if out
        else [
            "角色", "角色编号", "说话人类型", "总台词数", "对白数", "旁白数",
            "出场脚本数", "主线出场", "活动出场", "其它出场", "最小编号脚本", "最大编号脚本",
        ]
    )
    summary_path = os.path.join(args.out_dir, "角色总表.csv")
    with open(summary_path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols2)
        w.writeheader()
        w.writerows(out)
    print(f"角色总表.csv: {len(out)} 行（角色）")
    print("\n=== 台词最多的 15 个 ===")
    for r in out[:15]:
        print(f"   {r['总台词数']:5}  {r['角色']:10} [{r['说话人类型']}]  "
              f"出场 {r['出场脚本数']:3} 个脚本")


if __name__ == "__main__":
    main()
