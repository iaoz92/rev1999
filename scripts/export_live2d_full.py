"""Export Live2D assets (moc3 models + textures + animation) from local bundles.

A Live2D role bundle holds one MonoBehaviour per model whose `_bytes` field is
the raw .moc3 (identified by the MOC3 signature). Textures are separate
Texture2D objects and the motion data lives in AnimationClip objects.
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import re
import sys
from collections.abc import Sequence

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _paths import BUNDLES, MEDIA, configure_utf8_stdout  # noqa: E402

configure_utf8_stdout()

ROOT = str(BUNDLES)
OUT = str(MEDIA / "live2d")
TMP = str(MEDIA / "_l2d_tmp.unity3d")
INDEX = str(MEDIA / "live2d_export.tsv")

ROLE = re.compile(r"live2d/roles/([^/]+)/", re.I)
MOC3_SIG = b"MOC3"


def slice_bundle(path: str, tmp_path: str = TMP) -> str | None:
    with open(path, "rb") as f:
        raw = f.read()
    i = raw.find(b"UnityFS\0")
    if i < 0:
        return None
    with open(tmp_path, "wb") as f:
        f.write(raw[i:])
    return tmp_path


def safe(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.\-]+", "_", s)


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Export Live2D moc3 models, textures, motions, and animations from bundles.",
    )
    parser.add_argument("--root", default=ROOT, help=f"Bundles directory (default: {ROOT})")
    parser.add_argument("--out", default=OUT, help=f"Output Live2D directory (default: {OUT})")
    parser.add_argument("--tmp", default=TMP, help=f"Temporary sliced bundle path (default: {TMP})")
    parser.add_argument("--index", default=INDEX, help=f"Export index TSV path (default: {INDEX})")
    parser.add_argument("--listfile", default="l2d_bundle_list.txt",
                        help="Optional pre-scanned bundle list file (default: l2d_bundle_list.txt)")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> None:
    args = parse_args(argv)
    root = args.root
    out_dir = args.out
    tmp_path = args.tmp
    index_path = args.index
    listfile = args.listfile

    import UnityPy  # noqa: PLC0415

    os.makedirs(out_dir, exist_ok=True)
    index_dir = os.path.dirname(index_path)
    if index_dir:
        os.makedirs(index_dir, exist_ok=True)
    files = sorted(f for f in os.listdir(root) if f.endswith(".dat"))

    # Prefer an explicit list (produced by a full scan); fall back to a header
    # signature check, which alone misses most Live2D bundles.
    if os.path.exists(listfile):
        with open(listfile, encoding="utf-8") as f:
            cands = [x.strip() for x in f if x.strip()]
        cands = [c for c in cands if os.path.exists(os.path.join(root, c))]
    else:
        cands = []
        for name in files:
            p = os.path.join(root, name)
            try:
                with open(p, "rb") as f:
                    head = f.read(1 << 16)
            except Exception:
                continue
            if b"live2d" in head:
                cands.append(name)
    print("candidate bundles:", len(cands))

    counts: collections.Counter[str] = collections.Counter()
    roles: collections.Counter[str] = collections.Counter()
    with open(index_path, "w", encoding="utf-8") as idx:
        idx.write("bundle\trole\ttype\tout_file\tbytes\n")
        for n, name in enumerate(cands, 1):
            try:
                sl = slice_bundle(os.path.join(root, name), tmp_path)
                if not sl:
                    continue
                env = UnityPy.load(sl)
            except Exception:
                continue

            role = None
            for key in env.container:
                m = ROLE.search(key)
                if m:
                    role = m.group(1)
                    break
            if role is None:
                # fall back: read the model name from a MonoBehaviour
                for obj in env.objects:
                    if obj.type.name != "MonoBehaviour":
                        continue
                    try:
                        tt = obj.read_typetree()
                    except Exception:
                        continue
                    if "_bytes" in tt and isinstance(tt.get("m_Name"), str):
                        role = tt["m_Name"]
                        break
            if not role:
                continue
            roles[role] += 1
            rdir = os.path.join(out_dir, safe(role))
            os.makedirs(rdir, exist_ok=True)

            for obj in env.objects:
                t = obj.type.name
                try:
                    if t == "MonoBehaviour":
                        rb = obj.get_raw_data()
                        # 1) the moc3 model itself
                        pos = rb.find(MOC3_SIG)
                        if pos >= 0:
                            try:
                                tt = obj.read_typetree()
                                nm = tt.get("m_Name") or "model"
                            except Exception:
                                nm = "model"
                            moc = rb[pos:]
                            f = os.path.join(rdir, safe(str(nm)) + ".moc3")
                            with open(f, "wb") as fh:
                                fh.write(moc)
                            idx.write(f"{name}\t{role}\tmoc3\t{os.path.basename(f)}\t{len(moc)}\n")
                            counts["moc3"] += 1
                            continue
                        # 2) motion data (curves), kept as JSON
                        try:
                            tt = obj.read_typetree()
                        except Exception:
                            continue
                        if "MotionName" in tt or "ParameterCurves" in tt:
                            nm = tt.get("m_Name") or tt.get("MotionName") or "motion"
                            f = os.path.join(rdir, "motions", safe(str(nm)) + ".json")
                            os.makedirs(os.path.dirname(f), exist_ok=True)
                            with open(f, "w", encoding="utf-8") as fh:
                                json.dump(tt, fh, ensure_ascii=False, default=str)
                            idx.write(f"{name}\t{role}\tmotion\t{os.path.basename(f)}\t0\n")
                            counts["motion"] += 1
                    elif t == "Texture2D":
                        d = obj.read()
                        nm = getattr(d, "m_Name", None) or "tex"
                        f = os.path.join(rdir, safe(str(nm)) + ".png")
                        d.image.save(f)
                        idx.write(f"{name}\t{role}\ttexture\t{os.path.basename(f)}\t0\n")
                        counts["texture"] += 1
                    elif t == "AnimationClip":
                        d = obj.read()
                        nm = getattr(d, "m_Name", None) or "anim"
                        f = os.path.join(rdir, safe(str(nm)) + ".anim")
                        d.save(f)
                        idx.write(f"{name}\t{role}\tanim\t{os.path.basename(f)}\t0\n")
                        counts["anim"] += 1
                except Exception:
                    continue
            if n % 25 == 0:
                idx.flush()
                print(f"  {n}/{len(cands)} roles={len(roles)} {dict(counts)}")

    print("=" * 70)
    print("roles:", len(roles))
    print("exported:", dict(counts))
    print("out:", out_dir)


if __name__ == "__main__":
    main()
