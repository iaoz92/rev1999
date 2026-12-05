"""Scan the Unity bundles for TextAsset / MonoBehaviour text the config tables lack.

The dialogue tables do not contain the full main-story script, so if it exists
anywhere it is inside these bundles.  This walks every bundle, strips the junk
prefix, and reports any TextAsset (or text-bearing MonoBehaviour) holding
Chinese prose -- writing the payloads out so they can be read.

Input path: `REV1999_BUNDLES_RAW` (default `<repo>/_stage/bundles_raw`).
Output:     `REV1999_BUNDLE_TEXT` (default `<repo>/_stage/bundle_text`).
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import sys
from collections.abc import Sequence

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _paths import BUNDLES_RAW, BUNDLE_TEXT, CJK_RE, configure_utf8_stdout  # noqa: E402

configure_utf8_stdout()

ROOT = str(BUNDLES_RAW)
OUT = str(BUNDLE_TEXT)
CJK = CJK_RE
MIN_CJK = 40          # ignore stray labels; we want real prose
MAX_KEEP = 200_000    # chars kept per payload


def slice_bundle(path: str) -> bytes | None:
    """Return bundle bytes starting at the ``UnityFS\\0`` magic, or ``None``."""
    with open(path, "rb") as f:
        head = f.read(4096)
    i = head.find(b"UnityFS\0")
    if i < 0:
        return None
    with open(path, "rb") as f:
        f.seek(i)
        return f.read()


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """Parse CLI arguments while preserving default environment-based paths."""
    parser = argparse.ArgumentParser(
        description="Scan Unity bundles for Chinese prose in TextAsset / MonoBehaviour objects.",
    )
    parser.add_argument("--root", default=ROOT, help=f"Bundle directory to scan (default: {ROOT})")
    parser.add_argument("--out", default=OUT, help=f"Output directory (default: {OUT})")
    parser.add_argument("--min-cjk", type=int, default=MIN_CJK,
                        help=f"Minimum CJK character count to keep (default: {MIN_CJK})")
    parser.add_argument("--max-keep", type=int, default=MAX_KEEP,
                        help=f"Maximum characters written per payload (default: {MAX_KEEP})")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> None:
    args = parse_args(argv)
    root = args.root
    out_dir = args.out
    min_cjk = args.min_cjk
    max_keep = args.max_keep

    import UnityPy  # noqa: PLC0415

    os.makedirs(out_dir, exist_ok=True)
    files = glob.glob(os.path.join(root, "**", "*.dat"), recursive=True) + \
            glob.glob(os.path.join(root, "**", "*.unity3d"), recursive=True)
    files += glob.glob(os.path.join(root, "**", "*"), recursive=False)
    files = sorted(set(f for f in files if os.path.isfile(f)))
    print(f"scanning {root}")
    print(f"bundles to scan: {len(files)}", flush=True)

    report: list[dict[str, object]] = []
    no_magic: list[str] = []
    parse_errors: list[dict[str, str]] = []
    hits = 0

    for n, p in enumerate(files, 1):
        rel = os.path.relpath(p, root)
        try:
            data = slice_bundle(p)
        except Exception as exc:
            parse_errors.append({
                "bundle": rel,
                "error_type": type(exc).__name__,
                "message": str(exc),
            })
            if n % 500 == 0:
                print(f"  ...{n}/{len(files)}  hits={hits}", flush=True)
            continue

        if not data:
            no_magic.append(rel)
            if n % 500 == 0:
                print(f"  ...{n}/{len(files)}  hits={hits}", flush=True)
            continue

        try:
            env = UnityPy.load(data)
        except Exception as exc:
            parse_errors.append({
                "bundle": rel,
                "error_type": type(exc).__name__,
                "message": str(exc),
            })
            if n % 500 == 0:
                print(f"  ...{n}/{len(files)}  hits={hits}", flush=True)
            continue

        for obj in env.objects:
            if obj.type.name not in ("TextAsset", "MonoBehaviour"):
                continue
            try:
                d = obj.read()
            except Exception as exc:
                parse_errors.append({
                    "bundle": rel,
                    "error_type": type(exc).__name__,
                    "message": f"{obj.type.name}: {exc}",
                })
                continue

            payloads: list[bytes] = []
            if obj.type.name == "TextAsset":
                raw = getattr(d, "m_Script", None) or getattr(d, "script", None)
                if isinstance(raw, (bytes, bytearray)):
                    payloads.append(bytes(raw))
                elif isinstance(raw, str):
                    payloads.append(raw.encode("utf-8", "replace"))
            else:
                # some MonoBehaviours carry a raw byte blob (_bytes / m_Text)
                for attr in ("m_Text", "text", "_bytes", "m_Bytes", "raw"):
                    v = getattr(d, attr, None)
                    if isinstance(v, (bytes, bytearray)):
                        payloads.append(bytes(v))
                    elif isinstance(v, str) and len(v) > 200:
                        payloads.append(v.encode("utf-8", "replace"))

            for raw in payloads:
                try:
                    txt = raw.decode("utf-8")
                except UnicodeDecodeError:
                    continue
                c = len(CJK.findall(txt))
                if c < min_cjk:
                    continue
                hits += 1
                name = getattr(d, "m_Name", None) or getattr(d, "name", "") or ""
                fn = f"{os.path.basename(p)}__{hits:05d}.txt"
                with open(os.path.join(out_dir, fn), "w", encoding="utf-8") as f:
                    f.write(txt[:max_keep])
                report.append(dict(bundle=rel, name=str(name),
                                   type=obj.type.name, cjk=c, file=fn))
                if hits <= 25:
                    print(f"  HIT {os.path.basename(p)} {name!r} "
                          f"{obj.type.name} cjk={c}", flush=True)

        if n % 500 == 0:
            print(f"  ...{n}/{len(files)}  hits={hits}", flush=True)

    with open(os.path.join(out_dir, "_index.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=1)

    all_errors: list[dict[str, str]] = [
        {
            "bundle": b,
            "error_type": "NoUnityFSMagic",
            "message": "UnityFS magic not found in first 4096 bytes",
        }
        for b in no_magic
    ] + parse_errors
    errors_path = os.path.join(out_dir, "_errors.json")
    with open(errors_path, "w", encoding="utf-8") as f:
        json.dump(all_errors, f, ensure_ascii=False, indent=1)

    print(
        f"\nDONE  bundles={len(files)}  text hits={hits}  "
        f"no_magic={len(no_magic)}  parse_errors={len(parse_errors)}  -> {out_dir}",
        flush=True,
    )
    tot = sum(int(r["cjk"]) for r in report)
    print(f"total CJK chars in hits: {tot:,}", flush=True)
    if all_errors:
        print(f"failures recorded ({len(all_errors)} total, showing up to 20; full list in {errors_path}):",
              flush=True)
        for err in all_errors[:20]:
            print(f"  [{err['error_type']}] {err['bundle']}: {err['message']}", flush=True)


if __name__ == "__main__":
    main()
