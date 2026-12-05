"""Recover column names for every config table from the Lua config modules.

Each module in modules/configs/excel2json/lua_<table>.lua embeds its own field
lists: a main `fields` array, plus `mlStringKey` (indices of localised columns)
and `primaryKey`. Those strings survive in the LuaJIT bytecode, so we can
reconstruct the real column names instead of guessing by heuristics.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys
from collections.abc import Sequence

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _paths import LUA_FULL, REFERENCE, configure_utf8_stdout  # noqa: E402

configure_utf8_stdout()

STR = re.compile(rb"[ -~]{2,80}")
MODULE = re.compile(rb"modules/configs/excel2json/(lua_[a-z0-9_]+)\.lua")

OUT = str(REFERENCE / "表字段名.json")

# the decrypted LuaJIT bytecode lives outside the workspace; accept it from
# any of the usual locations, or point REV1999_LUA_FULL at it
CANDIDATE_ROOTS = [
    str(LUA_FULL),
    "lua_full",
    os.path.join("dump", "lua_full"),
    os.path.join("_stage", "lua_full"),
]


def find_root(candidates: Sequence[str] = CANDIDATE_ROOTS) -> str | None:
    for r in candidates:
        if os.path.isdir(r) and glob.glob(os.path.join(r, "**", "*.luao"), recursive=True):
            return r
    return None


def strings_of(path: str) -> list[str]:
    with open(path, "rb") as f:
        b = f.read()
    return [m.group().decode("latin-1") for m in STR.finditer(b)]


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Recover config table field-name sets from decrypted LuaJIT bytecode.",
    )
    parser.add_argument("root", nargs="?", default=None,
                        help="Optional decrypted Lua bytecode root directory (auto-detected if omitted)")
    parser.add_argument("--out", default=OUT, help=f"Output JSON file (default: {OUT})")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    root = args.root or find_root()
    if not root:
        print("找不到已解密的 Lua 字节码目录（lua_full）。")
        print("请先解开 luabytes/*.dat，或用第一个参数指定目录。")
        print("候选路径：", CANDIDATE_ROOTS)
        return 1
    out_path = args.out
    print("lua bytecode root:", root)

    # map lua table name -> file
    mod_files: dict[str, str] = {}
    for dp, _, fs in os.walk(root):
        for f in fs:
            if not f.endswith(".luao"):
                continue
            p = os.path.join(dp, f)
            try:
                with open(p, "rb") as fh:
                    b = fh.read()
            except Exception:
                continue
            for m in MODULE.finditer(b):
                mod_files.setdefault(m.group(1).decode(), p)
    print("config modules found:", len(mod_files))

    schemas: dict[str, dict[str, object]] = {}
    for mod, path in sorted(mod_files.items()):
        ss = strings_of(path)
        # field names in this game's dumps are camelCase / lowercase identifiers
        ident = [s for s in ss if re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_]{1,30}", s)]
        # drop engine/framework noise
        noise = {"parse", "JsonToLuaParser", "configDict", "configList", "fields",
                 "primaryKey", "mlStringKey", "json", "onLoad", "module", "package",
                 "lua", "seeall", "table", "index", "value", "key", "name"}
        cand: list[str] = []
        for s in ident:
            if s in noise:
                continue
            if s not in cand:
                cand.append(s)
        schemas[mod] = {"file": os.path.basename(path), "identifiers": cand}

    out_dir = os.path.dirname(out_path)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(schemas, f, ensure_ascii=False, indent=1)
    print("schemas written:", len(schemas), "->", out_path)

    for key in ("lua_room_character_dialog", "lua_hero_story_plot",
                "lua_chapter_map_element_dialog", "lua_dialog_step"):
        if key in schemas:
            print(f"\n{key}: {schemas[key]['identifiers']}")
    return 0


if __name__ == "__main__":
    sys.exit(main() or 0)
