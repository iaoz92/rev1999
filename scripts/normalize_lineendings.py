#!/usr/bin/env python3
"""Normalize tracked text artifacts to UTF-8 without BOM and LF line endings.

The extraction scripts run on Windows and Python's text mode writes CRLF there,
while the repository standard is LF (see .gitattributes).  Rather than touching
every write() call, this normalizes the generated artifacts in one pass before a
commit:

    python scripts/normalize_lineendings.py            # rewrite in place
    python scripts/normalize_lineendings.py --check    # report only, exit 1 if dirty

Binary and image suffixes are skipped; only known text types are rewritten.
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _paths import ROOT, configure_utf8_stdout  # noqa: E402

TEXT_SUFFIXES = {".md", ".txt", ".tsv", ".csv", ".json", ".jsonl", ".svg", ".py", ".cff", ".yml", ".yaml"}
SKIP_DIRS = {".git", "__pycache__", "_stage", "_media", "_archive", ".venv", "venv", "tests"}


def iter_text_files(root: Path):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            if Path(name).suffix.lower() in TEXT_SUFFIXES:
                yield Path(dirpath) / name


def main(argv: list[str] | None = None) -> int:
    configure_utf8_stdout()
    ap = argparse.ArgumentParser(description="Normalize text artifacts to UTF-8 (no BOM) + LF")
    ap.add_argument("--root", default=str(ROOT), help="directory to scan (default: repository root)")
    ap.add_argument("--check", action="store_true", help="report only; do not modify")
    args = ap.parse_args(argv)

    root = Path(args.root)
    bom = crlf = fixed = 0
    for path in iter_text_files(root):
        try:
            raw = path.read_bytes()
        except OSError as exc:
            print(f"  skip {path}: {exc}")
            continue
        new = raw
        if new[:3] == b"\xef\xbb\xbf":
            new = new[3:]
            bom += 1
        if b"\r\n" in new:
            new = new.replace(b"\r\n", b"\n")
            crlf += 1
        if new is raw or new == raw:
            continue
        if not args.check:
            path.write_bytes(new)
        fixed += 1

    print(f"scanned root: {root}")
    print(f"files with BOM: {bom}   files with CRLF: {crlf}   rewritten: {fixed if not args.check else 0}")
    if args.check and fixed:
        print("FAIL  artifacts need normalization; run without --check")
        return 1
    print("OK" if not fixed else "done")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
