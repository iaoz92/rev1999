#!/usr/bin/env python3
"""Decrypt Reverse: 1999 ``configs/datacfg_*.dat`` files using AES-256-CBC.

Key source and specification (see ``docs/解密原理与密钥来源.md``):
- Algorithm: AES-256-CBC
- Header skip: first 48 bytes (signature / integrity block)
- Key (32 bytes): ``b"@_#*&Reverse2806" + b" " * 16``
  (string literal at offset ``0x49B6A`` in ``global-metadata.dat``, right after ``LuaClient.cs``)
- IV (16 bytes): ``b"!_#@2022_Skyfly)"``
  (string literal at offset ``0x406CF`` in ``global-metadata.dat``)
- Padding: PKCS#7; decrypted payload is UTF-8 JSON starting with ``b"{"``.

Output files are written to ``decrypted_configs/`` (or ``--out``), which are then
consumed by ``scripts/split_tables.py`` to split individual config tables.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

try:
    import _paths  # type: ignore[import-not-found]
except ImportError:
    _script_dir = str(Path(__file__).resolve().parent)
    if _script_dir not in sys.path:
        sys.path.insert(0, _script_dir)
    import _paths  # type: ignore[import-not-found]

BLOCK_SIZE: int = 16
HEADER_SKIP: int = 48
KEY: bytes = b"@_#*&Reverse2806" + b" " * 16  # 32 bytes (AES-256)
IV: bytes = b"!_#@2022_Skyfly)"  # 16 bytes


def unpad_pkcs7(data: bytes, block_size: int = BLOCK_SIZE) -> bytes:
    """Validate and strip PKCS#7 padding from ``data``.

    Raises:
        ValueError: If ``data`` is empty, not aligned to ``block_size``, or has
            invalid padding length / bytes.
    """
    if block_size <= 0 or block_size > 255:
        raise ValueError(f"invalid PKCS#7 block_size: {block_size}")
    if not data:
        raise ValueError("cannot unpad empty data")
    if len(data) % block_size != 0:
        raise ValueError(
            f"padded data length {len(data)} is not a multiple of block size {block_size}"
        )
    pad_len = data[-1]
    if pad_len < 1 or pad_len > block_size:
        raise ValueError(f"invalid PKCS#7 padding length: {pad_len}")
    expected_padding = bytes([pad_len]) * pad_len
    if data[-pad_len:] != expected_padding:
        raise ValueError("invalid PKCS#7 padding bytes")
    return data[:-pad_len]


def decrypt_bytes(
    raw: bytes,
    key: bytes = KEY,
    iv: bytes = IV,
    skip: int = HEADER_SKIP,
) -> bytes:
    """Decrypt raw bytes of a ``datacfg_*.dat`` file and return JSON bytes.

    Imports ``Crypto.Cipher.AES`` lazily so callers and tests can import this
    module (e.g. ``unpad_pkcs7`` and constants) without ``pycryptodome``.

    Raises:
        RuntimeError: If ``pycryptodome`` is not installed.
        ValueError: If parameters, ciphertext alignment, PKCS#7 padding, or
            leading JSON brace ``b"{"`` check fails.
    """
    try:
        from Crypto.Cipher import AES
    except ImportError as exc:
        raise RuntimeError(
            "pycryptodome is required for AES-256-CBC decryption. "
            "Install it with: pip install pycryptodome"
        ) from exc

    if skip < 0:
        raise ValueError(f"skip must be non-negative, got {skip}")
    if len(key) not in (16, 24, 32):
        raise ValueError(f"AES key must be 16, 24, or 32 bytes, got {len(key)}")
    if len(iv) != BLOCK_SIZE:
        raise ValueError(f"AES-CBC IV must be {BLOCK_SIZE} bytes, got {len(iv)}")
    if len(raw) <= skip:
        raise ValueError(
            f"input too short ({len(raw)} bytes) to skip {skip}-byte header"
        )

    ciphertext = raw[skip:]
    if len(ciphertext) % BLOCK_SIZE != 0:
        raise ValueError(
            f"ciphertext length {len(ciphertext)} after skipping {skip} bytes "
            f"is not a multiple of {BLOCK_SIZE} "
            "(note: metainfo.dat/resinfo.dat/allmanifest.dat are plain gzip, not AES)"
        )

    cipher = AES.new(key, AES.MODE_CBC, iv)
    padded_plain = cipher.decrypt(ciphertext)
    plain = unpad_pkcs7(padded_plain, block_size=BLOCK_SIZE)
    if not plain.startswith(b"{"):
        preview = plain[:16]
        raise ValueError(
            f"decrypted payload does not start with b'{{' (got {preview!r}); "
            "verify key, IV, and header skip offset"
        )
    return plain


def decrypt_file(
    src: Path,
    dst: Path,
    *,
    key: bytes = KEY,
    iv: bytes = IV,
    skip: int = HEADER_SKIP,
) -> int:
    """Decrypt a single ``datacfg_*.dat`` file to ``dst`` and return byte count."""
    raw = src.read_bytes()
    plain = decrypt_bytes(raw, key=key, iv=iv, skip=skip)
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(plain)
    return len(plain)


def _default_src_dir() -> Path:
    return Path(getattr(_paths, "CONFIGS_RAW", _paths.ROOT / "configs"))


def _default_out_dir() -> Path:
    return Path(getattr(_paths, "DECRYPTED_CONFIGS", _paths.ROOT / "decrypted_configs"))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Decrypt Reverse: 1999 configs/datacfg_*.dat files (AES-256-CBC)."
    )
    parser.add_argument(
        "--src",
        type=Path,
        default=_default_src_dir(),
        help="Directory containing encrypted datacfg_*.dat files (default: %(default)s)",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=_default_out_dir(),
        help="Output directory for decrypted JSON files (default: %(default)s)",
    )
    parser.add_argument(
        "--pattern",
        default="datacfg_*.dat",
        help="Glob pattern for input files under --src (default: %(default)s)",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite existing decrypted files in --out",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    _paths.configure_utf8_stdout()

    args = build_parser().parse_args(argv)
    src_dir: Path = args.src
    out_dir: Path = args.out

    if not src_dir.is_dir():
        print(f"ERROR source directory not found: {src_dir}", file=sys.stderr)
        return 1

    files = sorted(p for p in src_dir.glob(args.pattern) if p.is_file())
    if not files:
        print(
            f"ERROR no files matched pattern {args.pattern!r} in {src_dir}",
            file=sys.stderr,
        )
        return 1

    out_dir.mkdir(parents=True, exist_ok=True)
    decrypted = 0
    skipped = 0
    failures: list[tuple[str, str]] = []

    for src in files:
        dst = out_dir / f"{src.stem}.json"
        if dst.exists() and not args.overwrite:
            print(f"SKIP  {src.name} -> {dst.name} (exists; pass --overwrite to replace)")
            skipped += 1
            continue
        try:
            nbytes = decrypt_file(src, dst)
        except Exception as exc:
            failures.append((src.name, f"{type(exc).__name__}: {exc}"))
            print(f"FAIL  {src.name}: {exc}", file=sys.stderr)
            continue
        decrypted += 1
        print(f"OK    {src.name} -> {dst.name} ({nbytes:,} bytes)")

    print(
        f"decrypted={decrypted} skipped={skipped} failed={len(failures)} out={out_dir}"
    )
    if failures:
        print("=== failed files ===", file=sys.stderr)
        for fname, reason in failures:
            print(f"  {fname}: {reason}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
