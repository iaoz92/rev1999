"""Split the decrypted datacfg dumps into readable per-table JSON files.

Each table is stored as:  "json_<name>":"<json-escaped array text>"
so the value must be JSON-unescaped once, then parsed again.
"""
import os
import re
import sys
import io
import json

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

KEY = re.compile(r'"json_([a-z0-9_]+)":"')
SRC = "decrypted_configs"
OUT = "tables"
CJK = re.compile(r"[\u4e00-\u9fff]")


def main():
    os.makedirs(OUT, exist_ok=True)
    written = 0
    failed = 0
    index = []
    for fn in sorted(os.listdir(SRC)):
        text = open(os.path.join(SRC, fn), "rb").read().decode("utf-8", "replace").rstrip("\x00")
        marks = list(KEY.finditer(text))
        for i, m in enumerate(marks):
            end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
            raw = text[m.end():end].rstrip()
            if raw.endswith(","):
                raw = raw[:-1]
            if not raw.endswith('"'):
                failed += 1
                continue
            raw = raw[:-1]  # drop the closing quote of the JSON string value
            try:
                inner = json.loads('"' + raw + '"')   # unescape once
                rows = json.loads(inner)              # parse inner JSON
            except Exception:
                failed += 1
                continue
            name = m.group(1)
            cjk = len(CJK.findall(inner))
            with open(os.path.join(OUT, name + ".json"), "w", encoding="utf-8") as f:
                json.dump(rows, f, ensure_ascii=False, indent=1)
            written += 1
            index.append((cjk, name, len(inner), fn))

    print(f"tables written={written} failed={failed}")
    index.sort(reverse=True)
    with open("tables_index.tsv", "w", encoding="utf-8") as f:
        f.write("cjk_chars\ttable\tjson_chars\tsource\n")
        for cjk, name, n, fn in index:
            f.write(f"{cjk}\t{name}\t{n}\t{fn}\n")
    print("=== top 30 tables by Chinese character count ===")
    for cjk, name, n, fn in index[:30]:
        print(f"   {cjk:8d}  {name}   ({n} chars)")
    print("wrote tables_index.tsv")


if __name__ == "__main__":
    main()
