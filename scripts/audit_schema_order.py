# -*- coding: utf-8 -*-
"""
审计 reference/表字段名.json 的可用性：列名到底能不能对上数据列序？

背景：recover_schemas.py 只是把 LuaJIT 字节码里像标识符的字符串按出现顺序捞出来，
      它**没有解析 Lua 字节码里的 fields 数组**，所以产物是「列名集合」而非「列名顺序」。
      本脚本用「内容可独立识别的列」做锚点，量化这个缺口。

运行：python scripts/audit_schema_order.py
退出码：0 表示未发现顺序错位；1 表示发现错位（即当前 schema 不可信）
"""

import json
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCHEMA = os.path.join(ROOT, "reference", "表字段名.json")

CJK = re.compile("[" + chr(0x4E00) + "-" + chr(0x9FFF) + "]")


def load_schema():
    return json.load(open(SCHEMA, encoding="utf-8"))


def ids_of(sch, table):
    entry = sch.get("lua_" + table) or sch.get(table)
    inner = (entry or {}).get("identifiers", [])
    return inner[2:] if len(inner) > 2 else []


def rows_of(table):
    p = os.path.join(ROOT, "tables", "%s.json" % table)
    if not os.path.exists(p):
        return None
    return json.load(open(p, encoding="utf-8"))[1]


def column_profile(rows, limit=None):
    """给每列打一个粗略的类型/内容标签，用于锚点比对。"""
    sample = rows if limit is None else rows[:limit]
    ncol = max((len(r) for r in sample), default=0)
    prof = []
    for j in range(ncol):
        vals = [r[j] for r in sample if j < len(r)]
        if not vals:
            prof.append(".")
            continue
        cjk = sum(1 for v in vals if isinstance(v, str) and CJK.search(v))
        # 英文名列：ASCII 且含空格（如 "Druvis III"），允许少量空值
        ascii_words = sum(1 for v in vals if isinstance(v, str) and v
                          and v.isascii() and " " in v)
        nums = [v for v in vals if isinstance(v, int) and not isinstance(v, bool)]
        if cjk > len(vals) * 0.5:
            prof.append("zh")
        elif ascii_words > max(5, len(vals) * 0.15):
            prof.append("en")
        elif nums and len(nums) > len(vals) * 0.8:
            prof.append("num")
        else:
            prof.append(".")
    return prof


def main():
    sch = load_schema()
    print("字段名文件: %s（%d 张表）\n" % (os.path.basename(SCHEMA), len(sch)))

    failures = []

    # --- 检查 1：字符型字段名是否指向字符型列 ---
    print("=== 检查 1：nameEng 类字段 vs 数据里的英文名列 ===")
    for table, field in [("character", "nameEng"), ("equip", "name_en")]:
        rows = rows_of(table)
        if rows is None:
            continue
        ids = ids_of(sch, table)
        if field not in ids:
            print("  %-12s 无 %s 字段" % (table, field))
            continue
        prof = column_profile(rows)
        pos = ids.index(field)
        where = "ids[%d]" % pos
        print("  %-12s 字段 %-9s 位于 %s；该位置列类型 = %r"
              % (table, field, where, prof[pos] if pos < len(prof) else "越界"))
        print("              数据里英文名列（en）实际位于: %s"
              % [i for i, k in enumerate(prof) if k == "en"])
        if pos < len(prof) and prof[pos] == "en":
            print("              → 该字段位置正确")
        else:
            print("              → ✘ 位置不符")
            failures.append("%s.%s" % (table, field))

    # --- 检查 2：数量一致率（顺序未知，但先看集合是否完整）---
    print("\n=== 检查 2：字段名数量 vs 数据列数（全库）===")
    import glob
    same = diff = noschema = 0
    for f in glob.glob(os.path.join(ROOT, "tables", "*.json")):
        t = os.path.basename(f)[:-5]
        ids = ids_of(sch, t)
        if not ids:
            noschema += 1
            continue
        rows = rows_of(t)
        ncol = max((len(r) for r in rows), default=0)
        if len(ids) == ncol:
            same += 1
        else:
            diff += 1
    print("  数量一致 %d 张（顺序仍未知）" % same)
    print("  数量不一致 %d 张" % diff)
    print("  无字段名 %d 张" % noschema)

    # --- 检查 3：布尔语义字段是否真的指向布尔列 ---
    print("\n=== 检查 3：布尔字段 noAutoFight 是否指向 0/1 列 ===")
    rows = rows_of("battle")
    ids = ids_of(sch, "battle")
    if rows and "noAutoFight" in ids:
        pos = ids.index("noAutoFight")
        vals = sorted({str(r[pos])[:12] for r in rows if pos < len(r)})
        print("  battle.noAutoFight 位于 ids[%d]，该列取值: %s" % (pos, vals[:6]))
        bool_cols = []
        ncol = max(len(r) for r in rows)
        for j in range(ncol):
            s = {str(r[j]) for r in rows if j < len(r)}
            if s <= {"0", "1"} and len(s) == 2:
                bool_cols.append(j)
        print("  数据里真正的 0/1 列: %s" % bool_cols)
        if pos not in bool_cols:
            print("  → ✘ 字段名位置与布尔列不符，无法用它筛选")
            failures.append("battle.noAutoFight")

    print("\n" + "=" * 62)
    if failures:
        print("结论：✘ 发现 %d 处错位 —— 当前 schema 的「顺序」不可信。" % len(failures))
        print("      字段名可当「列名集合」用于检索，但不能用于按列取值。")
        print("      修复前提：重解 luabytes/*.dat，真正解析 Lua 字节码的 fields 数组。")
        return 1
    print("结论：未发现错位。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
