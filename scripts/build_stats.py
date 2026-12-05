"""Per-speaker identity resolution and per-character line statistics.

Identity is assigned only from evidence, in this order of strength:

  1. the name is in the game's own `character` table            -> 可玩角色
  2. the game pairs the name with a numeric role id in a
     dialogue table (dialog_step / guide_step / battle_dialog)  -> 编号角色
  3. a researched override recorded in reference/说话人判定.tsv -> whatever it says
  4. nothing above applies                                      -> 剧情内NPC / 泛称 / 未判定

Nothing is invented.  Situations 4 are the ones to look at if you disagree.

Outputs
  reference/说话人对应表.tsv     every speaker string, its type, id and evidence
  reference/角色台词统计.tsv     machine-readable per-character counts
  角色台词统计.md                the readable statistics document
  story/分角色台词.txt           every line grouped by speaker, in story order
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Callable

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
from _paths import CJK_RE as CJK, configure_utf8_stdout  # noqa: E402

configure_utf8_stdout()

TABLES = "tables"
REVIEW = "review"
STORY = "story"
REFERENCE = "reference"
OVERRIDES = os.path.join(REFERENCE, "说话人判定.tsv")
OUT_MD = "角色台词统计.md"

# Tables whose row layout we know well enough to read a role id out of.
ID_SOURCES = [("dialog_step", 5, 4), ("guide_step", 6, 8), ("battle_dialog", 6, 7)]
IDMIN = 100000

HIDDEN = {"？？？", "???", "??", "？？？……", "{roleName}", "小{roleName}"}

# Appellations rather than names: a title, an occupation, a group, a kinship
# word.  These identify a *slot* in a scene, not a person.  Curated by hand so
# the rule stays visible and correctable.
GENERIC = {
    "乐师", "老者", "治安官", "纪律主任", "台长", "镇民", "女孩", "男孩", "主持人",
    "基金会职员", "基金会官员", "校长", "祖母", "监护人", "学生", "船长", "教授",
    "特别检察官", "士兵Ⅰ", "士兵Ⅱ", "士兵们", "职员Ⅰ", "职员Ⅱ", "实习生Ⅰ",
    "实习生Ⅱ", "实习生Ⅲ", "实验员Ⅰ", "实验员Ⅱ", "研究员Ⅰ", "研究员Ⅱ",
    "邮递员", "路人", "路人I", "路人II", "镇民Ⅰ", "镇民Ⅱ", "农民", "农场主",
    "卡车司机", "船夫", "奶牛", "电话", "系统通知", "观众们", "旁白",
    "武装人员Ⅰ", "武装人员Ⅱ", "气象观测员Ⅰ", "气象观测员Ⅱ", "工人I", "工人II",
    "店主", "邻居", "司机", "喝醉的男人", "矮小的男孩", "陌生的男孩", "青年军官",
    "卖水果的小贩", "军校学生", "女仆", "管家", "守卫", "侍从", "信使",
    "芝诺士兵", "芝诺军官", "芝诺精锐", "执夜人", "兄弟会信徒", "秩序神教成员",
    "大酒神节女信徒", "荣军院老人", "护卫兵", "老妇人", "女士", "男人", "女人",
    "报幕员", "研究员", "接线员", "门卫", "护士", "医生", "病人", "囚犯",
    "“剃刀”小队队员", "基金会工作人员", "基金会文员", "黑衣人", "黑衣男子",
    "小{roleName}", "小春雀儿",
}
GENERIC.discard("小春雀儿")   # that one IS a roster character


def rows_of(name: str, tables_dir: str | Path | None = None) -> list[list[Any]]:
    base = TABLES if tables_dir is None else tables_dir
    p = os.path.join(base, f"{name}.json")
    if not os.path.exists(p):
        return []
    with open(p, encoding="utf-8") as f:
        d = json.load(f)
    for x in d:
        if isinstance(x, list) and x and isinstance(x[0], list):
            return x
    return []


def clean(t: Any) -> str:
    return re.sub(r"\s+", " ", t).strip() if isinstance(t, str) else ""


def load_roster(tables_dir: str | Path | None = None) -> dict[str, int]:
    # no CJK filter: X, APPLe, TTT, J, 6 and 37 are real roster members
    m: dict[str, int] = {}
    for r in rows_of("character", tables_dir):
        if len(r) > 1 and isinstance(r[0], int) and isinstance(r[1], str):
            n = clean(r[1])
            if n and n not in ("？？？", "???", "??"):
                m[n] = r[0]
    return m


def load_id_bindings(
    tables_dir: str | Path | None = None,
) -> dict[str, collections.Counter[str]]:
    """name -> {id: votes}  from tables that carry a role id beside the name."""
    out: dict[str, collections.Counter[str]] = collections.defaultdict(collections.Counter)
    for table, idcol, namecol in ID_SOURCES:
        for r in rows_of(table, tables_dir):
            if len(r) <= max(idcol, namecol):
                continue
            nm, i = r[namecol], r[idcol]
            if isinstance(nm, str) and CJK.search(nm) and isinstance(i, (int, str)):
                s = str(i).strip()
                if s.isdigit() and int(s) >= IDMIN:
                    out[clean(nm)][s] += 1
    return out


def load_overrides(
    overrides_path: str | Path | None = None,
) -> dict[str, dict[str, str]]:
    """Hand-maintained research results: 说话人 -> 对应角色 etc."""
    path = OVERRIDES if overrides_path is None else overrides_path
    out: dict[str, dict[str, str]] = {}
    if not os.path.exists(path):
        return out
    with open(path, encoding="utf-8") as f:
        head = f.readline().rstrip("\n").split("\t")
        for line in f:
            parts = line.rstrip("\n").split("\t")
            if len(parts) < len(head):
                parts += [""] * (len(head) - len(parts))
            row = dict(zip(head, parts))
            if row.get("说话人原值"):
                out[row["说话人原值"]] = row
    return out


def load_scene_lookup(
    tables_dir: str | Path | None = None,
    columns_path: str | Path | None = None,
) -> Callable[[str, Any], str]:
    """group -> readable story title, reusing the review builder's join."""
    here = os.path.dirname(os.path.abspath(__file__))
    if here not in sys.path:
        sys.path.insert(0, here)
    import build_review as br

    scope = br.load_column_positions(columns_path)[2] if columns_path is not None else br.SCOPE
    heroes = br.build_hero_map(tables_dir)
    groups, by_ep = br.build_element_map(tables_dir)
    chapters = br.build_chapters(tables_dir)
    episodes = br.build_episode_chapters(tables_dir)

    def title(table: str, grp: Any) -> str:
        return br.scene_title(
            table, grp, groups, by_ep, heroes, episodes, chapters, scope=scope
        )[0]
    return title


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(
        description="Build per-speaker identity resolution and character line statistics."
    )
    ap.add_argument(
        "--tables",
        default=TABLES,
        help=f"Directory containing split table JSON files (default: {TABLES})",
    )
    ap.add_argument(
        "--story",
        default=STORY,
        help=f"Directory containing 对话数据.jsonl and receiving 分角色台词.txt (default: {STORY})",
    )
    ap.add_argument(
        "--reference",
        default=REFERENCE,
        help=f"Directory for reference TSV outputs (default: {REFERENCE})",
    )
    ap.add_argument(
        "--overrides",
        default=None,
        help="Path to hand-maintained 说话人判定.tsv (default: <reference>/说话人判定.tsv)",
    )
    ap.add_argument(
        "--out",
        default=OUT_MD,
        help=f"Path to readable Markdown statistics report (default: {OUT_MD})",
    )
    ap.add_argument(
        "--columns",
        default=None,
        help="Optional path to column_positions.json",
    )
    return ap.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)
    tables_dir = args.tables
    story_dir = args.story
    ref_dir = args.reference
    overrides_path = args.overrides or os.path.join(ref_dir, "说话人判定.tsv")
    out_md = args.out

    os.makedirs(ref_dir, exist_ok=True)
    roster = load_roster(tables_dir)
    bindings = load_id_bindings(tables_dir)
    overrides = load_overrides(overrides_path)
    title_of = load_scene_lookup(tables_dir, args.columns)

    with open(os.path.join(story_dir, "对话数据.jsonl"), encoding="utf-8") as f:
        recs = [json.loads(l) for l in f]
    print("corpus records:", len(recs))

    # ---------------------------------------------------------- resolve each
    speakers: dict[str, dict[str, Any]] = collections.defaultdict(lambda: dict(
        n=0, scenes=collections.defaultdict(set), tables=collections.Counter(),
        sample="", voices=collections.Counter()))
    for r in recs:
        raw = r["speaker"]
        shown = r["speaker_resolved"] or raw
        key = shown or "（无说话人）"
        s = speakers[key]
        s["n"] += 1
        s["tables"][r["table"]] += 1
        if isinstance(r["group"], int):
            s["scenes"][r["table"]].add(r["group"])
        if not s["sample"] and raw not in HIDDEN:
            s["sample"] = r["text"][:52]
        if r.get("voice_role"):
            s["voices"][r["voice_role"]] += 1

    def classify(name: str) -> tuple[str, str, str, str, str, str]:
        if name in overrides:
            o = overrides[name]
            return (o.get("类型") or "已判定", o.get("对应角色") or "",
                    o.get("游戏内编号") or "", o.get("依据") or "",
                    o.get("置信度") or "", o.get("来源") or "")
        if name in roster:
            return "可玩角色", name, str(roster[name]), "命中游戏 character 表", "high", ""
        if name == "（无说话人）":
            return "无归属", "", "", "该表结构上没有说话人字段", "", ""
        if name in HIDDEN:
            return "未判定", "", "", "游戏存的就是隐藏占位符", "", ""
        # a generic appellation stays generic even when the game gave the role an
        # id: the id identifies a casting slot, not a person
        if name in GENERIC:
            rid = bindings[name].most_common(1)[0][0] if name in bindings else ""
            ev = "称谓／职务／群体词，指向场景中的位置而非特定个人"
            if rid:
                ev += f"；游戏为该出场实例分配了编号 {rid}，但这只是排期用的角色位"
            return "泛称", "", rid, ev, "medium", ""
        if name in bindings:
            top = bindings[name].most_common(1)[0][0]
            return ("编号角色", name, top,
                    "游戏在同一行把该名字与角色编号配对（dialog_step 等）", "high", "")
        return "具名NPC", "", "", "剧情内出场，游戏未给出角色编号", "medium", ""

    rows = []
    for name, s in sorted(speakers.items(), key=lambda kv: -kv[1]["n"]):
        typ, ident, rid, ev, conf, src = classify(name)
        # where this speaker actually talks -- the context needed to identify it
        where = []
        for table, grps in s["scenes"].items():
            for g in sorted(grps):
                try:
                    where.append(title_of(table, g))
                except Exception:
                    where.append(f"{table}/{g}")
        scopes = []
        for table, grps in s["scenes"].items():
            scopes.append(f"{table}×{len(grps)}")
        rows.append(dict(name=name, typ=typ, ident=ident, rid=rid, ev=ev,
                         conf=conf, src=src, n=s["n"], sample=s["sample"],
                         tables=s["tables"], scenes=s["scenes"], voices=s["voices"],
                         scope=" ".join(scopes), where=where))

    with open(os.path.join(ref_dir, "说话人对应表.tsv"), "w", encoding="utf-8") as f:
        f.write("说话人\t类型\t对应角色\t游戏内编号\t台词数\t依据\t置信度\t来源\t"
                "出现场景（用于人工判断）\n")
        for r in rows:
            seen, uniq = set(), []
            for w in r["where"]:
                if w not in seen:
                    seen.add(w)
                    uniq.append(w)
            f.write("\t".join([r["name"], r["typ"], r["ident"], r["rid"], str(r["n"]),
                               r["ev"], r["conf"], r["src"],
                               "；".join(uniq[:6])]) + "\n")
    print("wrote", os.path.join(ref_dir, "说话人对应表.tsv"))
    print("by type:", dict(collections.Counter(r["typ"] for r in rows)))

    # ------------------------------------------------------------- stats doc
    named = [r for r in rows if r["typ"] in ("可玩角色", "编号角色", "已判定")
             and r["name"] != "（无说话人）"]
    # merge rows that resolve to the same identity (e.g. 小{roleName} + hero)
    merged: dict[str, dict[str, Any]] = collections.defaultdict(lambda: dict(
        n=0, names=[], scenes=collections.defaultdict(set),
        tables=collections.Counter(), rid="", typ="",
        note="", samples=[]))
    for r in named:
        # key by the speaker name itself; the researched description is carried
        # alongside as a note so the ranking stays readable
        key = r["name"]
        m = merged[key]
        m["n"] += r["n"]
        m["names"].append(r["name"])
        m["rid"] = m["rid"] or r["rid"]
        m["typ"] = m["typ"] or r["typ"]
        if r["ident"] and r["ident"] != r["name"]:
            m["note"] = r["ident"]
        for t, gs in r["scenes"].items():
            m["scenes"][t] |= gs
        m["tables"] += r["tables"]
        if r["sample"] and len(m["samples"]) < 1:
            m["samples"].append(r["sample"])

    rank = sorted(merged.items(), key=lambda kv: -kv[1]["n"])

    with open(os.path.join(ref_dir, "角色台词统计.tsv"), "w", encoding="utf-8") as f:
        f.write("角色\t角色编号\t台词数\t场景数\t主要表\t身份说明\n")
        for name, m in rank:
            sc = sum(len(v) for v in m["scenes"].values())
            f.write("\t".join([name, m["rid"], str(m["n"]), str(sc),
                               m["tables"].most_common(1)[0][0], m["note"]]) + "\n")

    with open(out_md, "w", encoding="utf-8") as f:
        f.write("# 角色台词统计\n\n")
        f.write(f"数据来源：`story/对话数据.jsonl`（{len(recs):,} 条，24 张对话表）。\n")
        f.write("说话人取自游戏数据：`character` 角色表、游戏自身配对的角色编号，\n")
        f.write("以及《说话人解析依据》中列出的占位符解析。**未做推测性填充。**\n\n")
        f.write("> 统计口径：一条记录 = 一句台词。「场景」= 该角色出现过的对话组数量。\n")
        f.write("> 只有**能确定说话人**的记录才计入下表；`？？？`、泛称、无归属台词不计入。\n\n")

        f.write("## 一、可确定说话人的台词总量\n\n")
        f.write("| 指标 | 数值 |\n|---|---|\n")
        tot = sum(m["n"] for _, m in rank)
        f.write(f"| 全部对话记录 | {len(recs)} |\n")
        f.write(f"| 说话人可确定 | **{tot}** |\n")
        f.write(f"| 涉及角色 | **{len(rank)}** |\n")
        f.write(f"| 说话人未确定（`？？？`等） | {len(recs) - tot - sum(r['n'] for r in rows if r['typ'] in ('泛称', '具名NPC', '无归属'))} |\n")
        f.write(f"| 泛称／具名NPC（非可玩角色） | {sum(r['n'] for r in rows if r['typ'] in ('泛称', '具名NPC'))} |\n")
        f.write(f"| 无归属（表结构无说话人字段） | {sum(r['n'] for r in rows if r['typ'] == '无归属')} |\n\n")

        f.write("## 二、角色台词数排行\n\n")
        f.write("| # | 角色 | 编号 | 台词数 | 场景数 | 身份说明 |\n|---|---|---|---|---|---|\n")
        for i, (name, m) in enumerate(rank, 1):
            sc = sum(len(v) for v in m["scenes"].values())
            f.write(f"| {i} | **{name}** | {m['rid'] or '—'} | {m['n']} | {sc} | "
                    f"{m['note'] or '—'} |\n")

        f.write("\n## 三、按剧情范围细分（前 40 名）\n\n")
        for name, m in rank[:40]:
            by = []
            for table, gs in sorted(m["scenes"].items(), key=lambda kv: -len(kv[1])):
                by.append(f"{table} {len(gs)} 个场景")
            f.write(f"- **{name}**（{m['n']} 句）：" + "；".join(by) + "\n")

        f.write("\n## 四、只有编号、没有正式角色名的说话人\n\n")
        f.write("这些是游戏里确实有编号、但不在可玩角色表中的角色（剧情 NPC／敌方人员／干部）。\n\n")
        f.write("| 说话人 | 编号 | 台词数 |\n|---|---|---|\n")
        for r in rows:
            if r["typ"] == "编号角色":
                f.write(f"| {r['name']} | {r['rid']} | {r['n']} |\n")

        f.write("\n## 五、明细\n\n")
        f.write("- `reference/角色台词统计.tsv`：机器可读\n")
        f.write("- `story/分角色台词.txt`：每个角色的全部台词，按剧情顺序\n")
        f.write("- `reference/说话人对应表.tsv`：每个说话人字符串的类型、编号与依据\n")
        f.write("- `reference/说话人判定.tsv`：经联网核对后的判定（含来源链接）\n")

        f.write("\n## 六、未能对应、按原样保留的说话人\n\n")
        f.write("这些名字**没有被强行归属**。原因写在依据列，"
                "完整清单见 `reference/说话人对应表.tsv`。\n\n")
        for typ, title, why in (
                ("具名NPC", "剧情内具名 NPC",
                 "游戏只在某段剧情里给了名字，没有角色编号，也没有可查证的官方设定页。"
                 "「对应角色」一列保持空白，但「出现场景」一列写明了它属于哪段剧情。"),
                ("泛称", "泛称／职务／群体词",
                 "如「镇民」「老者」「女孩」「治安官」，指向场景中的位置而不是某个特定个人，"
                 "因此不做归属。")):
            items = [r for r in rows if r["typ"] == typ]
            f.write(f"### {title}（{len(items)} 个 / {sum(i['n'] for i in items)} 句）\n\n")
            f.write(f"{why}\n\n")
            f.write("| 说话人 | 台词数 | 出现场景 |\n|---|---|---|\n")
            for r in sorted(items, key=lambda r: -r["n"])[:60]:
                seen, uniq = set(), []
                for w in r["where"]:
                    if w not in seen:
                        seen.add(w)
                        uniq.append(w)
                f.write(f"| {r['name']} | {r['n']} | {'；'.join(uniq[:3])} |\n")
            if len(items) > 60:
                f.write(f"| …… | | 另有 {len(items) - 60} 个 |\n")
            f.write("\n")
    print("wrote", out_md)

    # ------------------------------------------------- per-character script
    by_char: collections.OrderedDict[str, list[dict[str, Any]]] = collections.OrderedDict()
    for r in recs:
        shown = r["speaker_resolved"] or r["speaker"]
        if not shown:
            continue
        by_char.setdefault(shown, []).append(r)
    with open(os.path.join(story_dir, "分角色台词.txt"), "w", encoding="utf-8") as f:
        f.write("# 分角色台词\n")
        f.write("# 同一角色的所有台词，按剧情顺序排列；未做推测性说话人填充。\n")
        f.write("# 标注为 泛称/NPC 的名字（如「镇民」「老者」）单独成节，它们指向场景位置而非特定个人。\n\n")
        for name, rs in sorted(by_char.items(), key=lambda kv: -len(kv[1])):
            f.write("\n" + "=" * 78 + f"\n## {name}   （{len(rs)} 句）\n" + "=" * 78 + "\n")
            last = None
            for r in rs:
                key = (r["table"], r["group"])
                if key != last:
                    last = key
                    try:
                        t = title_of(r["table"], r["group"])
                    except Exception:
                        t = f"{r['table']} / {r['group']}"
                    f.write(f"\n  ── {t}\n")
                f.write(f"     {r['text']}\n")
    print("wrote", os.path.join(story_dir, "分角色台词.txt"))


if __name__ == "__main__":
    main()
