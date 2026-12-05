"""Recover column names for every config table from the Lua config modules.

Each module in modules/configs/excel2json/lua_<table>.lua embeds its own field
lists: a main `fields` array, plus `mlStringKey` (indices of localised columns)
and `primaryKey`. Those strings survive in the LuaJIT bytecode, so we can
reconstruct the real column names instead of guessing by heuristics.
"""
import os
import re
import sys
import io
import json
import glob
import collections

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

STR = re.compile(rb"[ -~]{2,80}")
MODULE = re.compile(rb"modules/configs/excel2json/(lua_[a-z0-9_]+)\.lua")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _paths import LUA_FULL, REFERENCE  # noqa: E402

OUT = str(REFERENCE / "表字段名.json")

# the decrypted LuaJIT bytecode lives outside the workspace; accept it from
# any of the usual locations, or point REV1999_LUA_FULL at it
CANDIDATE_ROOTS = [
    str(LUA_FULL),
    "lua_full",
    os.path.join("dump", "lua_full"),
    os.path.join("_stage", "lua_full"),
]


def find_root():
    for r in CANDIDATE_ROOTS:
        if os.path.isdir(r) and glob.glob(os.path.join(r, "**", "*.luao"), recursive=True):
            return r
    return None


def strings_of(path):
    b = open(path, "rb").read()
    return [m.group().decode("latin-1") for m in STR.finditer(b)]


def main():
    root = find_root()
    if not root:
        print("找不到已解密的 Lua 字节码目录（lua_full）。")
        print("请先解开 luabytes/*.dat，或用第一个参数指定目录。")
        print("候选路径：", CANDIDATE_ROOTS)
        return 1
    if len(sys.argv) > 1:
        root = sys.argv[1]
    print("lua bytecode root:", root)

    # map lua table name -> file
    mod_files = {}
    for dp, _, fs in os.walk(root):
        for f in fs:
            if not f.endswith(".luao"):
                continue
            p = os.path.join(dp, f)
            try:
                b = open(p, "rb").read()
            except Exception:
                continue
            for m in MODULE.finditer(b):
                mod_files.setdefault(m.group(1).decode(), p)
    print("config modules found:", len(mod_files))

    schemas = {}
    for mod, path in sorted(mod_files.items()):
        ss = strings_of(path)
        # field names in this game's dumps are camelCase / lowercase identifiers
        ident = [s for s in ss if re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_]{1,30}", s)]
        # drop engine/framework noise
        noise = {"parse", "JsonToLuaParser", "configDict", "configList", "fields",
                 "primaryKey", "mlStringKey", "json", "onLoad", "module", "package",
                 "lua", "seeall", "table", "index", "value", "key", "name"}
        cand = []
        for s in ident:
            if s in noise:
                continue
            if s not in cand:
                cand.append(s)
        schemas[mod] = {"file": os.path.basename(path), "identifiers": cand}

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(schemas, f, ensure_ascii=False, indent=1)
    print("schemas written:", len(schemas), "->", OUT)

    for key in ("lua_room_character_dialog", "lua_hero_story_plot",
                "lua_chapter_map_element_dialog", "lua_dialog_step"):
        if key in schemas:
            print(f"\n{key}: {schemas[key]['identifiers']}")
    return 0


if __name__ == "__main__":
    sys.exit(main() or 0)
