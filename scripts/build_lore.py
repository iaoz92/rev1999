"""Extract the lore / prose tables that the story corpus never touched.

The dialogue corpus only covers 24 dialogue tables.  Another ~4 million Chinese
characters sit in tables nobody has read yet -- character archives, in-world
newspapers and letters, item flavour text, voice lines, event essays.  This
script pulls out the ones with real research value into 考据/.

Layouts were determined from the data (which column carries the prose), not
guessed from the recovered field names -- those lists are not in column order.
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import re
import sys
from collections.abc import Sequence
from typing import Any, TextIO

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _paths import CJK_RE, configure_utf8_stdout  # noqa: E402

configure_utf8_stdout()

OUT = "考据"
CJK = CJK_RE

# markup that ships inside the strings and would only add noise when reading
TAG = re.compile(r"</?(?:b|i|u|s|size|color|link|material|quad|indent|line-height|"
                 r"voffset|cspace|align|mark|sprite|style)[^>]*>", re.I)
VOICE_MARK = re.compile(r"#[0-9]+(?:\.[0-9]+)?")
ESC = re.compile(r"\\&")


def rows_of(name: str, tables_dir: str = "tables") -> list[list[Any]]:
    p = os.path.join(tables_dir, f"{name}.json")
    if not os.path.exists(p):
        return []
    with open(p, encoding="utf-8") as f:
        d = json.load(f)
    for x in d:
        if isinstance(x, list) and x and isinstance(x[0], list):
            return x
    return []


def clean(t: Any, drop_voice: bool = False) -> str:
    if not isinstance(t, str):
        return ""
    s = ESC.sub("\n", t)
    s = TAG.sub("", s)
    if drop_voice:
        s = VOICE_MARK.sub("", s)
    s = s.replace("\\n", "\n")
    s = re.sub(r"[ \t\u3000]+", " ", s)
    s = re.sub(r"\n{3,}", "\n\n", s)
    return s.strip()


def cjk(s: Any) -> int:
    return len(CJK.findall(s)) if isinstance(s, str) else 0


def write(fh: TextIO, header: str, body: str) -> None:
    fh.write(f"\n{'=' * 78}\n## {header}\n{'=' * 78}\n")
    fh.write(body.rstrip() + "\n")


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Extract non-dialogue lore and prose tables into readable text files.",
    )
    parser.add_argument("--tables", default="tables", help="Input tables directory (default: tables)")
    parser.add_argument("--out", default=OUT, help=f"Output directory (default: {OUT})")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> None:
    args = parse_args(argv)
    tables_dir = args.tables
    out_dir = args.out

    os.makedirs(out_dir, exist_ok=True)
    roster: dict[int, str] = {}
    for r in rows_of("character", tables_dir):
        if len(r) > 1 and isinstance(r[0], int) and isinstance(r[1], str):
            roster[r[0]] = clean(r[1])
    print("roster:", len(roster))

    # ---------------------------------------------------- 1. 角色档案
    rows = rows_of("character_data", tables_dir)
    n = 0
    with open(os.path.join(out_dir, "角色档案.txt"), "w", encoding="utf-8") as f:
        f.write("# 角色档案（character_data）\n")
        f.write("# 游戏里以「展品 / 藏品」形式写的角色设定与档案文本。\n")
        f.write("# 列：heroId / 序号 / 标题 / 正文\n")
        for r in rows:
            if len(r) < 8:
                continue
            body = clean(r[7])
            if cjk(body) < 8:
                continue
            hero = roster.get(r[0], f"未收录编号 {r[0]}")
            title = clean(r[5]) if isinstance(r[5], str) else ""
            write(f, f"{hero}　#{r[1]}　{title}", body)
            n += 1
    print(f"角色档案: {n} 条")

    # ---------------------------------------------------- 2. 世界文献
    rows = rows_of("chapter_map_fragment", tables_dir)
    n = 0
    with open(os.path.join(out_dir, "世界文献.txt"), "w", encoding="utf-8") as f:
        f.write("# 世界文献（chapter_map_fragment）\n")
        f.write("# 游戏章节地图上可拾取的实体文献：报纸、广告、公告、书信、笔录等。\n")
        for r in rows:
            if len(r) < 5:
                continue
            title = clean(r[1]) if isinstance(r[1], str) else ""
            body = clean(r[4])
            if cjk(body) < 20:
                continue
            write(f, title or f"文献 {r[0]}", body)
            n += 1
    print(f"世界文献: {n} 条")

    # ---------------------------------------------------- 3. 道具志
    rows = rows_of("item", tables_dir)
    n = 0
    with open(os.path.join(out_dir, "道具志.txt"), "w", encoding="utf-8") as f:
        f.write("# 道具志（item）\n")
        f.write("# 每件道具的用途说明与风味文本。\n")
        for r in rows:
            if len(r) < 4:
                continue
            name = clean(r[1])
            use = clean(r[2])
            flavor = clean(r[3])
            if cjk(use) + cjk(flavor) < 12:
                continue
            body = ""
            if use:
                body += f"【用途】{use}\n"
            if flavor:
                body += f"【文本】{flavor}\n"
            write(f, name or f"道具 {r[0]}", body)
            n += 1
    print(f"道具志: {n} 条")

    # ---------------------------------------------------- 4. 游戏内信件
    rows = rows_of("mail", tables_dir)
    n = 0
    with open(os.path.join(out_dir, "游戏内信件.txt"), "w", encoding="utf-8") as f:
        f.write("# 游戏内信件（mail）\n")
        f.write("# 含剧情信件与运营公告，后者已标注。\n")
        for r in rows:
            if len(r) < 5:
                continue
            title = clean(r[3]) if isinstance(r[3], str) else ""
            sender = clean(r[2]) if isinstance(r[2], str) else ""
            body = clean(r[4])
            if cjk(body) < 20:
                continue
            head = title or f"信件 {r[0]}"
            if sender:
                head += f"　（寄件人：{sender}）"
            if re.search(r"版本|更新|补偿|公告|问卷|停服|维护", title or ""):
                head += "　【运营类】"
            write(f, head, body)
            n += 1
    print(f"游戏内信件: {n} 条")

    # ---------------------------------------------------- 5. 签到词条
    rows = rows_of("sign_in_word", tables_dir)
    n = 0
    with open(os.path.join(out_dir, "签到词条.txt"), "w", encoding="utf-8") as f:
        f.write("# 每日签到词条（sign_in_word）\n")
        f.write("# 每天一条的世界观小知识／角色日常，累计 1,279 条。\n")
        for r in rows:
            if len(r) < 3:
                continue
            body = clean(r[2])
            if cjk(body) < 6:
                continue
            date = clean(r[1])[:10] if isinstance(r[1], str) else ""
            write(f, date or f"#{r[0]}", body)
            n += 1
    print(f"签到词条: {n} 条")

    # ---------------------------------------------------- 6. 角色语音台词
    rows = rows_of("character_voice", tables_dir)
    byhero: dict[Any, list[tuple[str, str]]] = collections.defaultdict(list)
    unknown: collections.Counter[Any] = collections.Counter()
    for r in rows:
        if len(r) < 16:
            continue
        body = clean(r[15], drop_voice=True).replace("|", "\n")
        if cjk(body) < 2:
            continue
        hid = r[0]
        byhero[hid].append((clean(r[3]) if isinstance(r[3], str) else "", body))
        if hid not in roster:
            unknown[hid] += 1
    n = 0
    with open(os.path.join(out_dir, "角色语音台词.txt"), "w", encoding="utf-8") as f:
        f.write("# 角色语音台词（character_voice）\n")
        f.write("# 按角色分组。这是台词量最大的一张表（中文约 19.7 万字），\n")
        f.write("# 但它是「语音库」而非剧情，因此先前没有并入剧情语料。\n")
        f.write("# 声音标记（#0 / #6.1 之类）已去除。\n")
        for hid, items in sorted(byhero.items(), key=lambda kv: -len(kv[1])):
            name = roster.get(hid, f"未收录编号 {hid}")
            f.write(f"\n{'=' * 78}\n### {name}　（{hid}，{len(items)} 条）\n{'=' * 78}\n")
            for label, body in items:
                head = f"  · [{label}] " if label else "  · "
                lines = body.split("\n")
                f.write(head + lines[0] + "\n")
                for ln in lines[1:]:
                    f.write("      " + ln + "\n")
                n += 1
    if unknown:
        print("  未在角色表中找到的 heroId:", dict(unknown.most_common(10)))
    print(f"角色语音台词: {n} 条 / {len(byhero)} 个角色")

    # ---------------------------------------------------- 7. 活动散文与梗概
    n = 0
    with open(os.path.join(out_dir, "活动散文与事件梗概.txt"), "w", encoding="utf-8") as f:
        f.write("# 活动散文与事件梗概\n")
        f.write("# 含各 activity*_story 的散文正文，以及 copost_event_text 的事件梗概。\n")
        for t in ("activity123_story", "activity104_story", "activity120_story",
                  "activity121_story", "activity122_story", "activity134_story",
                  "activity142_story", "activity144_story", "activity164_story",
                  "activity165_story", "activity108_story", "bbs_story"):
            for r in rows_of(t, tables_dir):
                if len(r) < 8:
                    continue
                title = clean(r[5]) if isinstance(r[5], str) else ""
                sub = clean(r[2]) if isinstance(r[2], str) else ""
                body = clean(r[7])
                if cjk(body) < 30:
                    continue
                head = " · ".join(x for x in (sub, title) if x) or f"{t} {r[0]}"
                write(f, f"[{t}] {head}", body)
                n += 1
        for r in rows_of("copost_event_text", tables_dir):
            if len(r) < 2:
                continue
            body = clean(r[1])
            if cjk(body) < 10:
                continue
            write(f, f"[事件梗概] {r[0]}", body)
            n += 1
    print(f"活动散文与事件梗概: {n} 条")

    # ---------------------------------------------------- 8. 时装描述
    rows = rows_of("skin", tables_dir)
    n = 0
    with open(os.path.join(out_dir, "时装描述.txt"), "w", encoding="utf-8") as f:
        f.write("# 时装与皮肤描述（skin）\n")
        f.write("# 取其中的名称、说明与文案列。\n")
        for r in rows:
            if len(r) < 88:
                continue
            name = clean(r[1])
            parts = [clean(r[4]), clean(r[60]), clean(r[87])]
            body = "\n\n".join(p for p in parts if cjk(p) >= 6)
            if cjk(body) < 12:
                continue
            write(f, name or f"皮肤 {r[0]}", body)
            n += 1
    print(f"时装描述: {n} 条")

    # ---------------------------------------------------- 9. 肉鸽造物志
    rows = rows_of("rogue_collection", tables_dir)
    n = 0
    with open(os.path.join(out_dir, "肉鸽造物志.txt"), "w", encoding="utf-8") as f:
        f.write("# 肉鸽造物志（rogue_collection）\n")
        f.write("# 「不休荒原」玩法里各造物的描述文本。\n")
        for r in rows:
            if len(r) < 13:
                continue
            name = clean(r[1])
            body = clean(r[12])
            if cjk(body) < 12:
                continue
            write(f, name or f"造物 {r[0]}", body)
            n += 1
    print(f"肉鸽造物志: {n} 条")

    # ---------------------------------------------------- 索引
    total = 0.0
    with open(os.path.join(out_dir, "README.md"), "w", encoding="utf-8") as f:
        f.write("# 考据资料\n\n")
        f.write("这些是**剧情语料之外**的文本，来自此前没有读过的配置表。\n")
        f.write("每份文件的表头都写明了来源表与文本性质。\n\n")
        f.write("| 文件 | 来源表 | 内容 |\n|---|---|---|\n")
        for fn, tbl, desc in (
                ("角色档案.txt", "character_data", "以「展品／藏品」形式写的角色设定与档案"),
                ("世界文献.txt", "chapter_map_fragment", "章节地图上的报纸、广告、公告、书信"),
                ("道具志.txt", "item", "道具用途与风味文本"),
                ("游戏内信件.txt", "mail", "剧情信件与运营公告"),
                ("签到词条.txt", "sign_in_word", "每日一条的世界观小知识"),
                ("角色语音台词.txt", "character_voice", "按角色分组的语音台词"),
                ("活动散文与事件梗概.txt", "activity*_story / copost_event_text", "活动散文正文与事件梗概"),
                ("时装描述.txt", "skin", "时装名称与文案"),
                ("肉鸽造物志.txt", "rogue_collection", "不休荒原造物描述")):
            p = os.path.join(out_dir, fn)
            size = os.path.getsize(p) / 1024 if os.path.exists(p) else 0
            total += size
            f.write(f"| `{fn}` | `{tbl}` | {desc}（{size:,.0f} KB） |\n")
        f.write(f"\n合计约 {total/1024:,.1f} MB。\n")
    print(f"wrote {out_dir}/  （合计 {total/1024:.1f} MB）")


if __name__ == "__main__":
    main()
