#!/usr/bin/env python3
"""Split already-decrypted datacfg dumps into readable per-table JSON files.

This script does NOT perform AES decryption.  Run ``scripts/decrypt_configs.py``
first to decrypt ``configs/datacfg_*.dat`` into ``decrypted_configs/``, then run
this script to split those decrypted dumps into ``tables/*.json`` and
``tables_index.tsv``.

Each table inside a decrypted datacfg JSON object is stored as:
    "json_<name>":"<json-escaped array text>"
so the value must be JSON-unescaped once, then parsed again.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

try:
    import _paths  # type: ignore[import-not-found]
except ImportError:
    _script_dir = str(Path(__file__).resolve().parent)
    if _script_dir not in sys.path:
        sys.path.insert(0, _script_dir)
    import _paths  # type: ignore[import-not-found]

KEY: re.Pattern[str] = re.compile(r'"json_([a-z0-9_]+)":"')
CJK: re.Pattern[str] = _paths.CJK_RE


def _default_src_dir() -> Path:
    configured = getattr(_paths, "DECRYPTED_CONFIGS", None)
    if configured is not None:
        return Path(configured)
    cwd_default = Path("decrypted_configs")
    if cwd_default.is_dir():
        return cwd_default
    return _paths.ROOT / "decrypted_configs"


def split_tables(
    src_dir: Path,
    out_dir: Path,
    index_path: Path,
) -> tuple[int, list[tuple[str, str, str]], list[tuple[int, str, int, str]]]:
    """Split all decrypted datacfg files in ``src_dir`` into per-table JSON files.

    Returns:
        ``(written_count, failures, index_rows)`` where each failure is
        ``(source_filename, table_name, error_reason)`` and each index row is
        ``(cjk_chars, table_name, json_chars, source_filename)``.
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    written = 0
    failures: list[tuple[str, str, str]] = []
    index: list[tuple[int, str, int, str]] = []

    for src_path in sorted(src_dir.iterdir(), key=lambda p: p.name):
        if not src_path.is_file():
            continue
        fn = src_path.name
        text = src_path.read_bytes().decode("utf-8", "replace").rstrip("\x00")
        marks = list(KEY.finditer(text))
        for i, m in enumerate(marks):
            name = m.group(1)
            end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
            raw = text[m.end():end].rstrip()
            if i + 1 == len(marks) and raw.endswith("}"):
                raw = raw[:-1].rstrip()
            if raw.endswith(","):
                raw = raw[:-1]
            if not raw.endswith('"'):
                failures.append((fn, name, "missing closing quote"))
                continue
            raw = raw[:-1]  # drop the closing quote of the JSON string value
            try:
                inner = json.loads('"' + raw + '"')   # unescape once
                rows = json.loads(inner)              # parse inner JSON
            except Exception as exc:
                failures.append((fn, name, f"{type(exc).__name__}: {exc}"))
                continue
            cjk = len(CJK.findall(inner))
            out_path = out_dir / f"{name}.json"
            with out_path.open("w", encoding="utf-8", newline="\n") as f:
                json.dump(rows, f, ensure_ascii=False, indent=1)
            written += 1
            index.append((cjk, name, len(inner), fn))

    index.sort(reverse=True)
    if index_path.parent and str(index_path.parent) != ".":
        index_path.parent.mkdir(parents=True, exist_ok=True)
    with index_path.open("w", encoding="utf-8", newline="\n") as f:
        f.write("cjk_chars\ttable\tjson_chars\tsource\n")
        for cjk, name, n, fn in index:
            f.write(f"{cjk}\t{name}\t{n}\t{fn}\n")

    return written, failures, index


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Split decrypted datacfg JSON dumps (from scripts/decrypt_configs.py) "
            "into per-table JSON files and tables_index.tsv."
        )
    )
    parser.add_argument(
        "--src",
        type=Path,
        default=_default_src_dir(),
        help="Directory containing decrypted datacfg dumps (default: %(default)s)",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=_paths.TABLES_DIR,
        help="Output directory for per-table JSON files (default: %(default)s)",
    )
    parser.add_argument(
        "--index",
        type=Path,
        default=Path("tables_index.tsv"),
        help="Output path for the TSV index (default: %(default)s)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    _paths.configure_utf8_stdout()

    args = build_parser().parse_args(argv)
    src_dir: Path = args.src
    out_dir: Path = args.out
    index_path: Path = args.index

    if not src_dir.is_dir():
        print(
            f"ERROR decrypted configs directory not found: {src_dir} "
            "(run scripts/decrypt_configs.py first)",
            file=sys.stderr,
        )
        return 1

    written, failures, index = split_tables(src_dir, out_dir, index_path)
    print(f"tables written={written} failed={len(failures)}")
    if failures:
        print("=== failed tables ===", file=sys.stderr)
        for fn, name, reason in failures:
            print(f"  {fn} :: {name} ({reason})", file=sys.stderr)

    print("=== top 30 tables by Chinese character count ===")
    for cjk, name, n, _fn in index[:30]:
        print(f"   {cjk:8d}  {name}   ({n} chars)")
    print(f"wrote {index_path}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
