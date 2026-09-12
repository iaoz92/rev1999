"""Scan the Unity bundles for TextAsset / MonoBehaviour text the config tables lack.

The dialogue tables do not contain the full main-story script, so if it exists
anywhere it is inside these bundles.  This walks every bundle, strips the junk
prefix, and reports any TextAsset (or text-bearing MonoBehaviour) holding
Chinese prose -- writing the payloads out so they can be read.
"""
import io
import json
import os
import re
import sys
import glob

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

import UnityPy

ROOT = r"D:\rev1999_stage\bundles_raw"
OUT = r"D:\rev1999_stage\bundle_text"
CJK = re.compile(r"[\u4e00-\u9fff]")
MIN_CJK = 40          # ignore stray labels; we want real prose
MAX_KEEP = 200_000    # bytes per payload


def slice_bundle(path):
    with open(path, "rb") as f:
        head = f.read(4096)
    i = head.find(b"UnityFS\0")
    if i < 0:
        return None
    with open(path, "rb") as f:
        f.seek(i)
        return f.read()


def main():
    os.makedirs(OUT, exist_ok=True)
    files = glob.glob(os.path.join(ROOT, "**", "*.dat"), recursive=True) + \
            glob.glob(os.path.join(ROOT, "**", "*.unity3d"), recursive=True)
    files += glob.glob(os.path.join(ROOT, "**", "*"), recursive=False)
    files = sorted(set(f for f in files if os.path.isfile(f)))
    print(f"bundles to scan: {len(files)}", flush=True)

    report = []
    hits = 0
    for n, p in enumerate(files, 1):
        try:
            data = slice_bundle(p)
            if not data:
                continue
            env = UnityPy.load(data)
            for obj in env.objects:
                if obj.type.name not in ("TextAsset", "MonoBehaviour"):
                    continue
                try:
                    d = obj.read()
                except Exception:
                    continue
                payloads = []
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
                    except Exception:
                        continue
                    c = len(CJK.findall(txt))
                    if c < MIN_CJK:
                        continue
                    hits += 1
                    name = getattr(d, "m_Name", None) or getattr(d, "name", "") or ""
                    fn = f"{os.path.basename(p)}__{hits:05d}.txt"
                    with open(os.path.join(OUT, fn), "w", encoding="utf-8") as f:
                        f.write(txt[:MAX_KEEP])
                    report.append(dict(bundle=os.path.relpath(p, ROOT), name=str(name),
                                       type=obj.type.name, cjk=c, file=fn))
                    if hits <= 25:
                        print(f"  HIT {os.path.basename(p)} {name!r} "
                              f"{obj.type.name} cjk={c}", flush=True)
        except Exception:
            pass
        if n % 500 == 0:
            print(f"  ...{n}/{len(files)}  hits={hits}", flush=True)

    with open(os.path.join(OUT, "_index.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=1)
    print(f"\nDONE  bundles={len(files)}  text hits={hits}  -> {OUT}", flush=True)
    tot = sum(r["cjk"] for r in report)
    print(f"total CJK chars in hits: {tot:,}", flush=True)


if __name__ == "__main__":
    main()
