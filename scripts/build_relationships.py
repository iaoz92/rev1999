"""Relationship graph built ONLY from roster-verified speaker attributions.

Earlier relationship output used heuristically detected speakers (which
mis-assigned dialogue text as speaker names), so it was not trustworthy. This
version counts co-occurrence only for lines whose speaker exactly matched the
game's own character roster.

Outputs
  reference/人物关系共现.tsv        character_a / character_b / shared_scenes
  reference/角色出场统计.tsv        appearances per verified character
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import sys
from collections.abc import Sequence

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _paths import CJK_RE, configure_utf8_stdout  # noqa: E402

configure_utf8_stdout()

OUT = "reference"
CJK = CJK_RE


def roster(character_path: str = "tables/character.json") -> dict[str, int]:
    m: dict[str, int] = {}
    try:
        with open(character_path, encoding="utf-8") as f:
            d = json.load(f)
    except Exception:
        return m
    rows = None
    for x in d:
        if isinstance(x, list) and x and isinstance(x[0], list):
            rows = x
            break
    for r in rows or []:
        if len(r) > 1 and isinstance(r[0], int) and isinstance(r[1], str):
            n = r[1].strip()
            if n and n not in ("？？？", "???", "??"):
                m[n] = r[0]
    return m


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build roster-verified character co-occurrence and appearance TSVs.",
    )
    parser.add_argument("--character", default="tables/character.json",
                        help="Character roster JSON (default: tables/character.json)")
    parser.add_argument("--dialogues", default="story/对话数据.jsonl",
                        help="Dialogue JSONL input (default: story/对话数据.jsonl)")
    parser.add_argument("--out", default=OUT, help=f"Output directory (default: {OUT})")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> None:
    args = parse_args(argv)
    out_dir = args.out
    names = roster(args.character)
    scenes: dict[tuple[str, object], set[str]] = collections.defaultdict(set)          # scene -> {speaker}
    per_char_scenes: collections.Counter[str] = collections.Counter()                  # speaker -> scene count
    per_char_lines: collections.Counter[str] = collections.Counter()                   # speaker -> line count

    with open(args.dialogues, encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            spk = r["speaker_resolved"] or r["speaker"]
            if spk and spk in names:
                key = (r["table"], r["group"])
                scenes[key].add(spk)
                per_char_lines[spk] += 1

    pair: collections.Counter[tuple[str, str]] = collections.Counter()
    for key, spk in scenes.items():
        s = sorted(spk)
        for i in range(len(s)):
            for j in range(i + 1, len(s)):
                pair[(s[i], s[j])] += 1
        for name in s:
            per_char_scenes[name] += 1

    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "人物关系共现.tsv"), "w", encoding="utf-8") as f:
        f.write("character_a\tid_a\tcharacter_b\tid_b\tshared_scenes\n")
        for (a, b), n in pair.most_common():
            f.write(f"{a}\t{names[a]}\t{b}\t{names[b]}\t{n}\n")

    with open(os.path.join(out_dir, "角色出场统计.tsv"), "w", encoding="utf-8") as f:
        f.write("character\tid\tscenes\tlines\n")
        for name, c in per_char_scenes.most_common():
            f.write(f"{name}\t{names[name]}\t{c}\t{per_char_lines[name]}\n")

    print("verified characters appearing:", len(per_char_scenes))
    print("relationship pairs:", len(pair))
    print()
    print("=== top 20 by scene appearances ===")
    for n, c in per_char_scenes.most_common(20):
        print(f"   {c:5d} scenes  {per_char_lines[n]:5d} lines   {n} ({names[n]})")
    print()
    print("=== top 15 co-occurring pairs ===")
    for (a, b), n in pair.most_common(15):
        print(f"   {n:4d}  {a} <-> {b}")


if __name__ == "__main__":
    main()
