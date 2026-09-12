# -*- coding: utf-8 -*-
"""
从 story/剧情脚本.jsonl 拆出各语言的子集。

要点：空的多语言槽位在部分脚本里会**回填中文原文**，直接按"非空"过滤会混入
大量假外语。这里对每种语言做真实性判定后再导出：

    英文     —— 含拉丁字母，且不含汉字（含汉字说明是中文回退）
    日文     —— 含假名（日文本就夹汉字，不能拿汉字排除）
    韩文     —— 含谚文
    繁体中文 —— 与简体字段不同即可

运行：python scripts/build_lang_subsets.py
"""

import json
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "story", "剧情脚本.jsonl")

CJK = re.compile("[" + chr(0x4E00) + "-" + chr(0x9FFF) + "]")
KANA = re.compile("[" + chr(0x3040) + "-" + chr(0x30FF) + "]")
HANGUL = re.compile("[" + chr(0xAC00) + "-" + chr(0xD7AF) + "]")
LATIN = re.compile("[A-Za-z]")

LANGS = [
    ("ja", "日文剧情脚本.jsonl", "日文"),
    ("en", "英文剧情脚本.jsonl", "英文"),
    ("ko", "韩文剧情脚本.jsonl", "韩文"),
    ("zh_tw", "繁体中文剧情脚本.jsonl", "繁体中文"),
]


def is_real(lang, row, zh):
    v = (row.get(lang) or "").strip()
    if not v:
        return False
    if lang == "en":
        return bool(LATIN.search(v)) and not CJK.search(v)
    if lang == "ja":
        return bool(KANA.search(v))
    if lang == "ko":
        return bool(HANGUL.search(v))
    return v != zh


def main():
    rows = []
    with open(SRC, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))

    print("读入 %d 条台词" % len(rows))
    for lang, fname, label in LANGS:
        kept = [r for r in rows if is_real(lang, r, (r.get("zh") or "").strip())]
        out = os.path.join(ROOT, "story", fname)
        with open(out, "w", encoding="utf-8", newline="\n") as f:
            for r in kept:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        size = os.path.getsize(out) / 1048576
        print("  %-4s → story/%-24s %6d 条  %.1f MB" % (label, fname, len(kept), size))


if __name__ == "__main__":
    main()
