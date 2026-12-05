#!/usr/bin/env python3
"""Decrypt Reverse: 1999 luabytes/*.dat containers into LuaJIT bytecode.

Container layout (verified against the 3.9.0 and 4.0.0 shipping files):

    skip 48-byte signature block
    repeat until end of file:
        tag_len   unsigned LEB128
        tag       tag_len bytes          (ASCII, 32 hex chars in practice)
        size      uint32 little-endian   (compressed payload length)
        payload   size bytes

    payload[i] ^= tag[i % tag_len]       # the XOR key is the tag itself
    -> gzip stream -> LuaJIT bytecode (0x1b LJ magic)

The 48-byte header is junk in the same sense as the bundle prefix: it is not
needed and not consistent between files.

Usage:
    python scripts/decrypt_luabytes.py                 # <stage>/luabytes -> <stage>/lua_full
    python scripts/decrypt_luabytes.py --src DIR --out DIR
    python scripts/decrypt_luabytes.py --keep-bad      # also save payloads that do not gunzip
"""
from __future__ import annotations

import argparse
import gzip
import os
import struct
import sys
from pathlib import Path
from typing import Iterator

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _paths import CONFIGS_RAW, LUA_FULL, configure_utf8_stdout  # noqa: E402

HEADER_SKIP: int = 48
LJ_MAGIC: bytes = b"\x1bLJ"
MAX_TAG: int = 4096


def read_uleb128(buf: bytes, pos: int) -> tuple[int, int]:
    """Read an unsigned LEB128 value; return (value, new_position)."""
    value = 0
    shift = 0
    while True:
        if pos >= len(buf):
            raise ValueError("truncated ULEB128")
        byte = buf[pos]
        pos += 1
        value |= (byte & 0x7F) << shift
        if not byte & 0x80:
            return value, pos
        shift += 7
        if shift > 63:
            raise ValueError("ULEB128 value exceeds 64 bits")


def iter_records(raw: bytes, skip: int = HEADER_SKIP) -> Iterator[tuple[bytes, bytes]]:
    """Yield (tag, payload) pairs from a luabytes container."""
    pos = skip
    index = 0
    while pos < len(raw):
        start = pos
        try:
            tag_len, pos = read_uleb128(raw, pos)
        except ValueError as exc:
            raise ValueError(f"record {index} at offset {start}: {exc}") from exc
        if not 0 < tag_len <= MAX_TAG:
            raise ValueError(f"record {index} at offset {start}: implausible tag length {tag_len}")
        if pos + tag_len + 4 > len(raw):
            raise ValueError(f"record {index} at offset {start}: tag runs past end of file")
        tag = raw[pos:pos + tag_len]
        pos += tag_len
        size = struct.unpack("<I", raw[pos:pos + 4])[0]
        pos += 4
        if pos + size > len(raw):
            raise ValueError(f"record {index} at offset {start}: payload runs past end of file")
        payload = raw[pos:pos + size]
        pos += size
        yield tag, payload
        index += 1


def xor_with_tag(payload: bytes, tag: bytes) -> bytes:
    """XOR the payload with the repeating tag; the tag is the key."""
    if not tag:
        return payload
    n = len(tag)
    key = (tag * (len(payload) // n + 2))[:len(payload)]
    return bytes(a ^ b for a, b in zip(payload, key))


def decode_record(tag: bytes, payload: bytes) -> bytes:
    """XOR then gunzip one record; returns LuaJIT bytecode (or the raw payload)."""
    plain = xor_with_tag(payload, tag)
    try:
        return gzip.decompress(plain)
    except OSError:
        return plain


def safe_name(tag: bytes) -> str:
    text = tag.decode("utf-8", "replace")
    return "".join(c if c.isalnum() or c in "._-" else "_" for c in text) or "record"


def decrypt_file(path: Path, out_dir: Path, keep_bad: bool = False) -> tuple[int, int, int]:
    """Decrypt one container. Returns (records, luao_ok, other)."""
    raw = path.read_bytes()
    if len(raw) <= HEADER_SKIP:
        raise ValueError(f"{path.name}: file shorter than the {HEADER_SKIP}-byte header")

    target = out_dir / path.stem
    target.mkdir(parents=True, exist_ok=True)

    records = ok = other = 0
    for tag, payload in iter_records(raw):
        records += 1
        body = decode_record(tag, payload)
        is_luao = body[:3] == LJ_MAGIC
        if is_luao:
            ok += 1
        else:
            other += 1
            if not keep_bad:
                continue
        suffix = ".luao" if is_luao else ".raw"
        (target / (safe_name(tag) + suffix)).write_bytes(body)

    return records, ok, other


def main(argv: list[str] | None = None) -> int:
    configure_utf8_stdout()
    ap = argparse.ArgumentParser(description="Decrypt luabytes/*.dat into LuaJIT bytecode")
    ap.add_argument("--src", default=str(CONFIGS_RAW.parent / "luabytes"),
                    help="directory holding luabytes/*.dat (default: <stage>/luabytes)")
    ap.add_argument("--out", default=str(LUA_FULL),
                    help="output directory for .luao files (default: <stage>/lua_full)")
    ap.add_argument("--keep-bad", action="store_true",
                    help="also save payloads that are not LuaJIT bytecode")
    args = ap.parse_args(argv)

    src = Path(args.src)
    out = Path(args.out)
    if not src.is_dir():
        print(f"luabytes source not found: {src}", file=sys.stderr)
        return 2

    files = sorted(p for p in src.iterdir() if p.suffix == ".dat")
    if not files:
        print(f"no *.dat under {src}", file=sys.stderr)
        return 2
    out.mkdir(parents=True, exist_ok=True)

    total_rec = total_ok = total_other = 0
    failed: list[tuple[str, str]] = []
    for i, path in enumerate(files, 1):
        try:
            records, ok, other = decrypt_file(path, out, keep_bad=args.keep_bad)
        except Exception as exc:  # one bad container must not abort the run
            failed.append((path.name, f"{type(exc).__name__}: {exc}"))
            print(f"  FAIL {path.name}: {type(exc).__name__}: {exc}")
            continue
        total_rec += records
        total_ok += ok
        total_other += other
        print(f"  {i}/{len(files)} {path.name}: {records} records, {ok} luao, {other} other")

    print()
    print(f"files={len(files)} failed={len(failed)} records={total_rec} luao={total_ok} other={total_other}")
    print(f"out={out}")
    if failed:
        print("failures:")
        for name, reason in failed:
            print(f"  {name}: {reason}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
