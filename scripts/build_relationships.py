"""Relationship graph built ONLY from roster-verified speaker attributions.

Earlier relationship output used heuristically detected speakers (which
mis-assigned dialogue text as speaker names), so it was not trustworthy. This
version counts co-occurrence only for lines whose speaker exactly matched the
game's own character roster.

Outputs
  reference/人物关系共现.tsv        character_a / character_b / shared_scenes
  reference/角色出场统计.tsv        appearances per verified character
"""
import json
import os
import re
import sys
import io
import collections

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

OUT = "reference"
CJK = re.compile(r"[\u4e00-\u9fff]")


def roster():
    m = {}
    try:
        d = json.load(open("tables/character.json", encoding="utf-8"))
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


def main():
    names = roster()
    scenes = collections.defaultdict(set)          # scene -> {speaker}
    per_char_scenes = collections.Counter()        # speaker -> scene count
    per_char_lines = collections.Counter()         # speaker -> line count

    with open("story/对话数据.jsonl", encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            spk = r["speaker_resolved"] or r["speaker"]
            if spk and spk in names:
                key = (r["table"], r["group"])
                scenes[key].add(spk)
                per_char_lines[spk] += 1

    pair = collections.Counter()
    for key, spk in scenes.items():
        s = sorted(spk)
        for i in range(len(s)):
            for j in range(i + 1, len(s)):
                pair[(s[i], s[j])] += 1
        for name in s:
            per_char_scenes[name] += 1

    with open(os.path.join(OUT, "人物关系共现.tsv"), "w", encoding="utf-8") as f:
        f.write("character_a\tid_a\tcharacter_b\tid_b\tshared_scenes\n")
        for (a, b), n in pair.most_common():
            f.write(f"{a}\t{names[a]}\t{b}\t{names[b]}\t{n}\n")

    with open(os.path.join(OUT, "角色出场统计.tsv"), "w", encoding="utf-8") as f:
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
