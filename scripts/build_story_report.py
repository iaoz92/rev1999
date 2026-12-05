"""Build 剧情与人物关系.md -- the plot / character-relationship report.

Everything comes from the game's own data:
  * chapter + episode tables (Chinese and English titles, in-game synopses)
  * scene titles joined from the chapter-map element table
  * speaker attributions from the verified dialogue corpus
  * co-occurrence counted only from lines whose speaker is established

Where the data cannot connect two things, the report says so instead of
inventing a link.  Activity stories and unconnectable side content are listed
and then left alone, as requested.
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import sys
from typing import Any

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
from _paths import configure_utf8_stdout  # noqa: E402
import build_review as br  # noqa: E402

configure_utf8_stdout()

OUT = "剧情与人物关系.md"
ORDINALS = {"1ST", "2ND", "3RD", "4TH", "5TH", "6TH", "7TH", "8TH",
            "9TH", "10TH", "11TH", "12TH"}


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(
        description="Build the plot and character-relationship Markdown report."
    )
    ap.add_argument(
        "--tables",
        default=br.TABLES,
        help=f"Directory containing split table JSON files (default: {br.TABLES})",
    )
    ap.add_argument(
        "--story",
        default=br.STORY,
        help=f"Directory containing 对话数据.jsonl (default: {br.STORY})",
    )
    ap.add_argument(
        "--reference",
        default="reference",
        help="Directory containing 说话人对应表.tsv (default: reference)",
    )
    ap.add_argument(
        "--out",
        default=OUT,
        help=f"Output Markdown report path (default: {OUT})",
    )
    return ap.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)
    tables_dir = args.tables
    story_dir = args.story
    ref_dir = args.reference
    out_path = args.out

    with open(os.path.join(story_dir, "对话数据.jsonl"), encoding="utf-8") as fh:
        recs = [json.loads(l) for l in fh]
    heroes = br.build_hero_map(tables_dir)
    groups, by_ep = br.build_element_map(tables_dir)
    chapters = br.build_chapters(tables_dir)
    ch_rows = br.rows_of("chapter", tables_dir)
    ep_rows = br.rows_of("episode", tables_dir)

    chap_info: dict[int, dict[str, str]] = {}
    for r in ch_rows:
        if len(r) > 5 and isinstance(r[0], int):
            chap_info[r[0]] = dict(
                cn=br.clean(r[1]) if isinstance(r[1], str) else "",
                en=br.clean(r[5]) if isinstance(r[5], str) else "",
                tag=br.clean(r[4]) if isinstance(r[4], str) else "",
                desc=br.clean(r[6]) if len(r) > 6 and isinstance(r[6], str) else "")

    by_chap: dict[int, list[dict[str, Any]]] = collections.defaultdict(list)
    for r in ep_rows:
        if len(r) < 6 or not isinstance(r[0], int) or not isinstance(r[1], int):
            continue
        by_chap[r[1]].append(dict(
            id=r[0], title=br.clean(r[3]) if isinstance(r[3], str) else "",
            en=br.clean(r[4]) if isinstance(r[4], str) else "",
            syn=br.clean(r[5]) if isinstance(r[5], str) else ""))

    # established speakers only -- and only real characters.  Generic
    # appellations ("镇民", "老者") and unnamed story NPCs describe a slot in a
    # scene rather than a person, so they must not enter the relationship graph.
    CHAR_TYPES = {"可玩角色", "编号角色", "已判定"}
    char_names: set[str] = set()
    sheet = os.path.join(ref_dir, "说话人对应表.tsv")
    if os.path.exists(sheet):
        with open(sheet, encoding="utf-8") as fh:
            head = fh.readline().rstrip("\n").split("\t")
            for line in fh:
                c = dict(zip(head, line.rstrip("\n").split("\t")))
                if c.get("类型") in CHAR_TYPES:
                    char_names.add(c["说话人"])
    print("characters admitted to the relationship graph:", len(char_names))

    def who(r: dict[str, Any]) -> str:
        n = r["speaker_resolved"] or r["speaker"]
        if not n or n not in char_names:
            return ""
        return n

    scene_chars: dict[tuple[str, Any], set[str]] = collections.defaultdict(set)
    line_of: collections.Counter[str] = collections.Counter()
    scene_of: dict[str, set[tuple[str, Any]]] = collections.defaultdict(set)
    for r in recs:
        n = who(r)
        if not n:
            continue
        key = (r["table"], r["group"])
        scene_chars[key].add(n)
        line_of[n] += 1
        scene_of[n].add(key)

    pair: collections.Counter[tuple[str, str]] = collections.Counter()
    for key, names in scene_chars.items():
        s = sorted(names)
        for i in range(len(s)):
            for j in range(i + 1, len(s)):
                pair[(s[i], s[j])] += 1

    # main story chapters: the 1xx series (the 2xx / 4-11 series repeat the same
    # chapters with fewer episodes, so 1xx is the complete one)
    main_ids = sorted(cid for cid, i in chap_info.items()
                      if 100 <= cid <= 199 and i["tag"] in ORDINALS)
    # speakers per chapter, via chapter_map_element_dialog groups
    elem_ep: dict[int, int] = {}
    for g, e in groups.items():
        if e.get("episode"):
            elem_ep[g] = e["episode"]
    ep_chap: dict[int, int] = {}
    for r in ep_rows:
        if len(r) > 1 and isinstance(r[0], int) and isinstance(r[1], int):
            ep_chap[r[0]] = r[1]

    chap_speakers: dict[int, collections.Counter[str]] = collections.defaultdict(collections.Counter)
    for r in recs:
        n = who(r)
        if not n or r["table"] != "chapter_map_element_dialog":
            continue
        ep = elem_ep.get(r["group"])
        cid = ep_chap.get(ep)
        if cid in main_ids:
            chap_speakers[cid][n] += 1

    hero_chars: dict[str, collections.Counter[str]] = collections.defaultdict(collections.Counter)
    for r in recs:
        if r["table"] != "hero_story_plot":
            continue
        h = heroes.get(r["group"], {}).get("hero")
        n = who(r)
        if h and n:
            hero_chars[h][n] += 1

    with open(out_path, "w", encoding="utf-8") as f:
        f.write("# 剧情与人物关系\n\n")
        f.write("本文内容全部取自游戏自身数据：章节表、剧集表（含官方梗概）、"
                "场景标题、已核实的说话人。\n")
        f.write("**数据无法串联的地方，本文直接写明，不做推测性关联。**\n\n")

        # ------------------------------------------------------------ scope
        f.write("## 〇、口径与范围\n\n")
        f.write("| 项 | 说明 |\n|---|---|\n")
        f.write(f"| 语料 | `story/对话数据.jsonl`，{len(recs)} 条记录 / 24 张对话表 |\n")
        f.write("| 说话人 | 仅用游戏自身确定的：`character` 角色表、游戏配对的角色编号、"
                "`{roleName}` 占位符解析 |\n")
        f.write("| `？？？` | **不参与**人物关系统计。已考证为「小径」旁白，属旁白层而非角色 |\n")
        f.write("| 泛称／具名 NPC | 计入台词统计，**不计入**人物关系 |\n")
        f.write("| 共现口径 | 两人出现在同一个对话组内即记一次，**只代表同场出现** |\n\n")

        f.write("### 本文处理的范围\n\n")
        f.write("| 范围 | 载体 | 规模 |\n|---|---|---|\n")
        for t, label in (("chapter_map_element_dialog", "章节地图叙事"),
                         ("dialog_step", "角色对话场景"),
                         ("hero_story_plot", "角色个人剧情"),
                         ("explore_dialogue", "第三扇门（阿勒夫克姆遗闻等）")):
            n = sum(1 for r in recs if r["table"] == t)
            g = len({r["group"] for r in recs if r["table"] == t})
            f.write(f"| {label} | `{t}` | {n} 句 / {g} 组 |\n")
        f.write("\n")

        f.write("### 不串联的部分（按要求跳过）\n\n")
        f.write("| 范围 | 原因 |\n|---|---|\n")
        f.write("| 活动剧情（雷米特杯失窃案、绿湖噩梦、行至摩卢旁卡、夜访幽谭、"
                "昨日金杯等） | 各自独立，与主线时间线无稳定锚点 |\n")
        f.write("| `battle_dialog` / `survival_talk` / `rouge_talk` / `weekwalk_dialog` | "
                "表结构无说话人字段，无法归属角色 |\n")
        f.write("| 房间对话 `room_character_dialog` | 角色互动彩蛋，非剧情线 |\n")
        f.write("| 系统／玩法章节（3xx–9xx，Sim 等） | 非叙事内容 |\n\n")

        # ------------------------------------------------------ main story
        f.write("## 一、主线章节大纲\n\n")
        f.write("主线为 **1xx 系列**（101–111），2xx 与 4–11 是同名章节的浓缩版本，"
                "剧集数更少，故以 1xx 为准。\n\n")
        for cid in main_ids:
            info = chap_info[cid]
            eps = sorted(by_chap.get(cid, []), key=lambda e: e["id"])
            withsyn = [e for e in eps if e["syn"]]
            f.write(f"### {cid}　{info['cn']}"
                    f"{'　/　' + info['en'] if info['en'] else ''}\n\n")
            if info["desc"]:
                f.write(f"> {info['desc']}\n\n")
            f.write(f"剧集 **{len(eps)}** 个，其中 {len(withsyn)} 个带官方梗概。\n\n")
            f.write("| 剧集 | 官方梗概 |\n|---|---|\n")
            for e in eps:
                t = e["title"] or f"（{e['id']}）"
                s = e["syn"] if e["syn"] else "—"
                f.write(f"| {t} | {s[:120]} |\n")
            spk = chap_speakers.get(cid)
            if spk:
                f.write("\n该章地图叙事中**有确定说话人**的角色：" +
                        "、".join(f"{n}（{c}）" for n, c in spk.most_common(10)) + "\n")
            else:
                f.write("\n该章地图叙事**只有 `？？？` 叙述者**，没有其他确定说话人。\n")
            f.write("\n")

        # --------------------------------------------------- hero stories
        f.write("## 二、角色个人剧情（各自独立成篇）\n\n")
        f.write("`hero_story_plot_group` 给出每篇的标题、地点与主角；"
                "主角名由 `{roleName}` 解析确定。\n\n")
        by_hero: dict[str, list[tuple[int, dict[str, str]]]] = collections.defaultdict(list)
        for g, h in heroes.items():
            by_hero[h["hero"]].append((g, h))
        f.write("| 主角 | 幕数 | 篇目 | 地点 | 台词数 |\n|---|---|---|---|---|\n")
        for hero, items in sorted(by_hero.items(), key=lambda kv: -len(kv[1])):
            items.sort()
            places = "、".join(sorted({h["place"] for _, h in items if h["place"]}))
            titles = "、".join(h["title"] for _, h in items)
            f.write(f"| **{hero}** | {len(items)} | {titles} | {places or '—'} | "
                    f"{sum(hero_chars[hero].values())} |\n")
        f.write("\n### 各篇的同场角色\n\n")
        for hero, items in sorted(by_hero.items(), key=lambda kv: -len(kv[1])):
            others = [(k, v) for k, v in hero_chars[hero].most_common(14) if k != hero]
            f.write(f"- **{hero}**：" +
                    ("、".join(f"{k}（{v}）" for k, v in others) if others else "—") + "\n")
        f.write("\n> 这 8 篇与主线的连接点在数据里没有显式记录，**不强行拼接**。\n\n")

        # ---------------------------------------------------- relationships
        f.write("## 三、人物关系\n\n")
        f.write("### 3.1 共现次数最高的组合\n\n")
        f.write("| 角色 A | 角色 B | 共现场景数 |\n|---|---|---|\n")
        for (a, b), c in pair.most_common(40):
            f.write(f"| {a} | {b} | {c} |\n")
        f.write(f"\n共 {len(pair)} 组共现组合，涉及 {len(scene_chars and set().union(*scene_chars.values()))} 个角色。\n\n")

        f.write("### 3.2 台词与场景最多的角色\n\n")
        f.write("| 角色 | 台词数 | 场景数 |\n|---|---|---|\n")
        for n, c in line_of.most_common(30):
            f.write(f"| {n} | {c} | {len(scene_of[n])} |\n")

        f.write("\n### 3.3 只靠编号确认、没有正式角色名的说话人\n\n")
        f.write("游戏里确有角色编号，但不在可玩角色表内——多为剧情 NPC 与机构人员。\n"
                "它们**参与统计但不参与关系**，完整清单见 `reference/说话人对应表.tsv`。\n\n")

        # ------------------------------------------------------- hearsay
        f.write("## 四、第三扇门\n\n")
        eh: dict[int, list[dict[str, Any]]] = collections.defaultdict(list)
        for r in recs:
            if r["table"] == "explore_dialogue":
                eh[(r["group"] or 0) // 1000].append(r)
        for ch, rs in sorted(eh.items()):
            f.write(f"- **{chapters.get(ch, ('?',))[0]}**（章节 {ch}）：{len(rs)} 句 / "
                    f"{len({r['group'] for r in rs})} 个条目\n")
        f.write("\n此部分旁白为 `？？？`（语音角色 `guide5078-07`），正文是信件、"
                "病历与报纸，人物关系体现为**家族与机构**，而非角色间互动。\n\n")

        # ------------------------------------------------------- caveats
        f.write("## 五、必须说明的不确定性\n\n")
        f.write("1. **主线 1,340 句 `？？？`** 由同一个语音角色（`guide5078-01`）配音，"
                "身份未判定，未参与关系计算。\n")
        f.write("2. **章节地图叙事与角色对话是两套文本**：`chapter_map_element_dialog` 是地图"
                "节点的叙述（主线部分几乎全是 `？？？`），`dialog_step` 是角色之间的对话场景。"
                "两表组号相同但内容不同，**不能按组号直接拼接**。\n")
        f.write("3. **共现 ≠ 剧情关系**：同场出现只说明两人在同一段剧情里登场。\n")
        f.write("4. **泛称与具名 NPC**（`镇民`、`老者`、`穆勒` 等）未计入关系。\n")
        f.write("5. 活动剧情与系统玩法章节**不串联**，已在第〇节列明。\n")
    print("wrote", out_path)


if __name__ == "__main__":
    main()
