#!/usr/bin/env python
"""仓库自检：编码、换行、JSON / JSONL / TSV 结构、Markdown 链接、脚本语法。

跑在本地和 CI 上是同一份逻辑：

    python scripts/validate_repo.py            # 全量
    python scripts/validate_repo.py --quick    # 抽样，跳过大数据文件
    python scripts/validate_repo.py --strict   # 有问题即退出码 1（CI 用）

设计上只依赖标准库，因为它在 Actions 里先于任何 pip install 运行。
"""
from __future__ import annotations

import argparse
import ast
import json
import os
import re
import sys
import urllib.parse
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _paths import ROOT  # noqa: E402

SKIP_DIRS = {".git", "__pycache__", "_stage", "_media", "_archive", ".venv", "venv"}
TEXT_SUFFIXES = {
    ".md", ".py", ".txt", ".tsv", ".csv", ".json", ".jsonl",
    ".yml", ".yaml", ".cff", ".svg", ".cfg", ".toml",
}
TEXT_NAMES = {".gitignore", ".gitattributes", "LICENSE"}

# 体积大、机器生成的语料：--quick 时只抽样
BULK_DIRS = {"tables", "story", "考据"}

LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
PLACEHOLDER = re.compile(r"[<>〈〉{}]|%3C")

errors: list[str] = []
warnings: list[str] = []
stats: dict[str, int] = {}


def err(msg: str) -> None:
    errors.append(msg)


def warn(msg: str) -> None:
    warnings.append(msg)


def iter_files(quick: bool):
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        rel_dir = os.path.relpath(dirpath, ROOT).replace("\\", "/")
        top = rel_dir.split("/")[0]
        for name in sorted(filenames):
            rel = name if rel_dir == "." else f"{rel_dir}/{name}"
            if quick and top in BULK_DIRS and not rel.endswith((".md", ".py")):
                stats.setdefault("sampled_out", 0)
                stats["sampled_out"] += 1
                continue
            yield Path(dirpath) / name, rel


def is_text(name: str) -> bool:
    return name in TEXT_NAMES or Path(name).suffix.lower() in TEXT_SUFFIXES


def check_encoding(path: Path, rel: str) -> str | None:
    raw = path.read_bytes()
    if raw[:3] == b"\xef\xbb\xbf":
        err(f"{rel}: 文件带 UTF-8 BOM，仓库统一为无 BOM")
        raw = raw[3:]
    elif raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
        err(f"{rel}: 文件是 UTF-16，仓库统一为 UTF-8（GitHub 会把它当二进制，看不到 diff）")
        return None
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        err(f"{rel}: 不是合法 UTF-8（{exc}）")
        return None
    if b"\r\n" in raw:
        err(f"{rel}: 含 CRLF 换行，仓库统一为 LF（见 .gitattributes）")
    return text


def check_json(text: str, rel: str) -> None:
    try:
        json.loads(text)
    except Exception as exc:
        err(f"{rel}: JSON 解析失败（{exc}）")


def check_jsonl(text: str, rel: str) -> None:
    n = 0
    for i, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        n += 1
        try:
            json.loads(line)
        except Exception as exc:
            err(f"{rel}:{i}: JSONL 该行解析失败（{exc}）")
            break
    stats.setdefault("jsonl_rows", 0)
    stats["jsonl_rows"] += n


def check_tsv(text: str, rel: str) -> None:
    rows = [r for r in text.splitlines() if r.strip() != ""]
    if not rows:
        warn(f"{rel}: 空文件")
        return
    width = len(rows[0].split("\t"))
    for i, row in enumerate(rows[1:], 2):
        n = len(row.split("\t"))
        if n != width:
            err(f"{rel}:{i}: 列数 {n} != 表头 {width}")
            break
    stats.setdefault("tsv_files", 0)
    stats["tsv_files"] += 1


def check_py(text: str, rel: str) -> None:
    try:
        ast.parse(text, filename=rel)
    except SyntaxError as exc:
        err(f"{rel}:{exc.lineno}: 语法错误（{exc.msg}）")
    stats.setdefault("py_files", 0)
    stats["py_files"] += 1


def check_md_links(text: str, path: Path, rel: str) -> None:
    base = path.parent
    for m in LINK.finditer(text):
        target = m.group(1)
        if PLACEHOLDER.search(target):
            continue
        if re.match(r"^[a-z]+:", target, re.I) or target.startswith("#"):
            continue
        clean = urllib.parse.unquote(target.split("#", 1)[0])
        if not clean:
            continue
        dest = (base / clean).resolve()
        if not dest.exists():
            err(f"{rel}: 链接指向不存在的文件 → {target}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true", help="抽样：跳过 tables/ story/ 考据/ 的主体")
    ap.add_argument("--strict", action="store_true", help="发现任何错误即返回 1")
    args = ap.parse_args()

    checked = 0
    missing_bulk = [d for d in ("tables", "story", "考据", "reference", "review") if not (ROOT / d).is_dir()]
    for path, rel in iter_files(args.quick):
        if not is_text(path.name):
            continue
        checked += 1
        text = check_encoding(path, rel)
        if text is None:
            continue
        low = path.name.lower()
        if low.endswith(".json"):
            check_json(text, rel)
        elif low.endswith(".jsonl"):
            check_jsonl(text, rel)
        elif low.endswith(".tsv"):
            check_tsv(text, rel)
        elif low.endswith(".py"):
            check_py(text, rel)
        elif low.endswith(".md"):
            check_md_links(text, path, rel)

    print(f"根目录      {ROOT}")
    print(f"检查文件    {checked}")
    if stats:
        print("统计        " + " / ".join(f"{k}={v}" for k, v in sorted(stats.items())))
    if missing_bulk:
        print(f"未检出的目录（稀疏检出时正常）: {', '.join(missing_bulk)}")

    for w in warnings[:20]:
        print(f"WARN  {w}")
    for e in errors[:60]:
        print(f"ERROR {e}")
    if len(errors) > 60:
        print(f"... 另有 {len(errors) - 60} 条错误未打印")

    print()
    if errors:
        print(f"FAIL  {len(errors)} 个错误, {len(warnings)} 个提醒")
        return 1 if args.strict else 0
    print(f"PASS  {len(warnings)} 个提醒")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
