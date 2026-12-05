"""Extract the story scripts found inside the Unity bundles.

The config tables never held the full main-story script -- it lives in one
bundle as 2,280 `json_story_step_*` TextAssets.  Each script is a nested list;
a dialogue entry is a 16+ element list where

    [11] = speaker names,  8 language slots  (CN, TW, EN, KR, JP, -, -, -)
    [13] = avatar sprite
    [14] = audio id
    [15] = dialogue text,  8 language slots

This script turns that into readable deliverables, including the English text
the client ships but the config tables do not expose.

Outputs
  story/剧情脚本.jsonl       structured: script / step / speaker / 5 languages / audio
  story/剧情脚本全文.txt       readable Chinese script, in play order
  story/英文剧情脚本.jsonl    every line that has English, with its speaker
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import sys
from collections.abc import Sequence
from typing import Any

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _paths import CJK_RE, STORY_DIR, STORY_RAW, configure_utf8_stdout  # noqa: E402

configure_utf8_stdout()

RAW = str(STORY_RAW)
CJK = CJK_RE
STORY = str(STORY_DIR)
LANGS = ["zh", "zh_tw", "en", "ko", "ja", "", "", ""]


def is_slots(v: Any) -> bool:
    """The schema stores every localised field as exactly 8 string slots."""
    return isinstance(v, list) and len(v) == 8 and all(isinstance(x, str) for x in v)


def find_dialogues(node: Any, out: list[dict[str, Any]]) -> None:
    """Depth-first search for the dialogue-entry shape.

    The shape test must be strict: a plain list of steps also happens to have
    list-valued elements at [11] and [15], so a loose check stops at the first
    step list and swallows the entire script.
    """
    if not isinstance(node, list):
        return
    if (len(node) >= 16 and is_slots(node[11]) and is_slots(node[15])
            and any(CJK.search(s) for s in node[15])):
        spk, txt = node[11], node[15]
        # [9] is the "spoken" flag.  Narration inherits the previous speaker's
        # name in [11] and carries audio id 0; without this check narration
        # would be counted as that character's dialogue.
        spoken = bool(node[9]) if len(node) > 9 else True
        audio = str(node[14]) if len(node) > 14 and node[14] not in ("", 0, None) else ""
        if audio in ("", "0"):
            spoken = False
        out.append(dict(
            narration=0 if spoken else 1,
            speaker=spk[0] if spoken else "",
            speaker_tw=spk[1] if spoken else "",
            speaker_en=spk[2] if spoken else "",
            speaker_ko=spk[3] if spoken else "",
            speaker_ja=spk[4] if spoken else "",
            zh=txt[0], zh_tw=txt[1], en=txt[2], ko=txt[3], ja=txt[4],
            avatar=node[13] if len(node) > 13 and isinstance(node[13], str) else "",
            audio=audio))
        return
    for v in node:
        find_dialogues(v, out)


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Extract story script JSONL and readable Chinese full text from raw TextAssets.",
    )
    parser.add_argument("--raw", default=RAW, help=f"Raw story JSON directory (default: {RAW})")
    parser.add_argument("--out", default=STORY, help=f"Output story directory (default: {STORY})")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> None:
    args = parse_args(argv)
    raw_dir = args.raw
    story_dir = args.out

    os.makedirs(story_dir, exist_ok=True)
    files = sorted(os.listdir(raw_dir))
    print(f"scripts: {len(files)}")

    records: list[dict[str, Any]] = []
    stats: collections.Counter[str] = collections.Counter()
    for fn in files:
        sid = fn[:-5]
        try:
            with open(os.path.join(raw_dir, fn), encoding="utf-8-sig") as f:
                d = json.loads(f.read())
        except Exception:
            stats["解析失败"] += 1
            continue
        title = d[0] if isinstance(d, list) and d and isinstance(d[0], str) else ""
        entries: list[dict[str, Any]] = []
        find_dialogues(d, entries)
        if not entries:
            stats["无对白"] += 1
            continue
        stats["有对白"] += 1
        for i, e in enumerate(entries, 1):
            e.update(script=sid, title=title, step=i)
            records.append(e)

    print(f"scripts with dialogue: {stats['有对白']}   empty: {stats['无对白']}")
    print(f"dialogue lines: {len(records)}")
    with_en = sum(1 for r in records if r["en"].strip())
    with_audio = sum(1 for r in records if r["audio"])
    named = sum(1 for r in records if r["speaker"].strip())
    narr = sum(1 for r in records if r["narration"])
    print(f"  对白: {named}   旁白: {narr}   带英文: {with_en}   带配音号: {with_audio}")

    keys = ["script", "title", "step", "narration", "speaker", "speaker_en", "audio",
            "zh", "zh_tw", "en", "ko", "ja", "avatar"]
    with open(os.path.join(story_dir, "剧情脚本.jsonl"), "w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps({k: r.get(k, "") for k in keys},
                               ensure_ascii=False) + "\n")
    print("wrote story/剧情脚本.jsonl")

    # readable Chinese script, grouped by script, in the order found
    by_script: collections.OrderedDict[tuple[str, str], list[dict[str, Any]]] = collections.OrderedDict()
    for r in records:
        by_script.setdefault((r["script"], r["title"]), []).append(r)
    with open(os.path.join(story_dir, "剧情脚本全文.txt"), "w", encoding="utf-8") as f:
        f.write("# 剧情演出脚本（中文）\n")
        f.write("# 来源：客户端 bundles 内的 json_story_step_* 脚本，配置表里没有这部分。\n")
        f.write("# 说话人取自脚本自身的字段；未标注者按旁白输出。\n\n")
        for (sid, title), rs in by_script.items():
            f.write(f"\n{'=' * 78}\n### {title or '（无标题）'}   [script {sid}]"
                    f"   {len(rs)} 句\n{'=' * 78}\n")
            for r in rs:
                who = r["speaker"] or ""
                if who:
                    f.write(f"  {who}：{r['zh']}\n")
                else:
                    f.write(f"  {r['zh']}\n")
    print("wrote story/剧情脚本全文.txt")

    with open(os.path.join(story_dir, "英文剧情脚本.jsonl"), "w", encoding="utf-8") as f:
        for r in records:
            if r["en"].strip():
                f.write(json.dumps({k: r.get(k, "") for k in keys},
                                   ensure_ascii=False) + "\n")
    print(f"wrote story/英文剧情脚本.jsonl  ({with_en} 条)")

    # who speaks in the scripts
    spk = collections.Counter(r["speaker"] for r in records if r["speaker"])
    print(f"\n不同说话人: {len(spk)}")
    for n, c in spk.most_common(25):
        print(f"   {c:5}  {n}")


if __name__ == "__main__":
    main()
