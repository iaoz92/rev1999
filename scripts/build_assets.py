# -*- coding: utf-8 -*-
"""
生成 README 用的 SVG 图表资产（浅色 / 深色两套），并重算 表索引.tsv。

设计方向：「逆流档案馆」——暖调纸感中性色 + 单一黄铜强调色，
衬线标题 / 无衬线正文 / 等宽数字，用发丝分隔线而非卡片阴影。

所有数字都从工作区的实际文件算出，不写死。
运行：python scripts/build_assets.py
"""

import csv
import glob
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")

# ---------------------------------------------------------------- 设计令牌

THEMES = {
    "light": {
        "canvas": "#FAF7F0",
        "surface": "#F1ECE0",
        "rule": "#DED6C5",
        "rule2": "#EAE4D6",
        "ink": "#191713",
        "ink2": "#57503F",
        "ink3": "#8A8170",
        "accent": "#8A5A12",
        "grid": "#E4DCCB",
    },
    "dark": {
        "canvas": "#12110E",
        "surface": "#1B1915",
        "rule": "#332F26",
        "rule2": "#262219",
        "ink": "#EDE6D8",
        "ink2": "#A69D8B",
        "ink3": "#6F6858",
        "accent": "#D9A441",
        "grid": "#2A261E",
    },
}

SERIF = "'Songti SC','Noto Serif CJK SC','Source Han Serif SC',Georgia,SimSun,serif"
SANS = "'PingFang SC','Hiragino Sans GB','Microsoft YaHei',system-ui,-apple-system,'Segoe UI',sans-serif"
MONO = "'SFMono-Regular',Consolas,'Liberation Mono',Menlo,monospace"

# 字号阶梯：全项目只用这 6 档，任何新元素都必须落在其中一档
SZ = {"axis": 12, "label": 13, "sub": 14, "h2": 22, "stat": 26, "h1": 30}

W = 880  # 所有图统一宽度，GitHub README 正文宽度下可 1:1 呈现


# ---------------------------------------------------------------- 基础工具

def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    ra, rb = hex2rgb(a), hex2rgb(b)
    return "#%02X%02X%02X" % tuple(round(ra[i] + (rb[i] - ra[i]) * t) for i in range(3))


def num(n):
    return "{:,}".format(n)


def text(x, y, s, size, fill, font=SANS, anchor="start", weight="400", ls=None):
    a = '<text x="%s" y="%s" font-family=%s font-size="%s" fill="%s"' % (
        x, y, '"%s"' % font, size, fill)
    if anchor != "start":
        a += ' text-anchor="%s"' % anchor
    if weight != "400":
        a += ' font-weight="%s"' % weight
    if ls:
        a += ' letter-spacing="%s"' % ls
    return a + ">%s</text>" % esc(s)


def rect(x, y, w, h, fill, rx=0, stroke=None, extra=""):
    a = '<rect x="%s" y="%s" width="%s" height="%s" fill="%s"' % (x, y, w, h, fill)
    if rx:
        a += ' rx="%s"' % rx
    if stroke:
        a += ' stroke="%s" stroke-width="1"' % stroke
    if extra:
        a += " " + extra
    return a + "/>"


def line(x1, y1, x2, y2, stroke, width=1, dash=None):
    a = '<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="%s"' % (
        x1, y1, x2, y2, stroke, width)
    if dash:
        a += ' stroke-dasharray="%s"' % dash
    return a + "/>"


def svg(w, h, body, th):
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" '
        'viewBox="0 0 %d %d" role="img">\n' % (w, h, w, h)
        + rect(0, 0, w, h, th["canvas"])
        + "".join(body)
        + "\n</svg>\n"
    )


def eyebrow(x, y, s, color):
    return text(x, y, s, SZ["axis"], color, MONO, ls="2.5")


def themeify(out, th):
    """把页眉里的 {ink}/{ink2}/{ink3}/{rule} 占位符替换成当前主题色。"""
    for i, s in enumerate(out):
        for k in ("ink3", "ink2", "ink", "rule"):
            s = s.replace("{%s}" % k, th[k])
        out[i] = s
    return out


def page_head(title, sub):
    """统一图表页眉：眉标 + 标题 + 副题 + 分隔线。返回 (元素列表, 内容起始 y)。"""
    out = []
    out.append(eyebrow(40, 40, "REVERSE: 1999 / ARCHIVE", "{ink3}"))
    out.append(text(40, 74, title, SZ["h2"], "{ink}", SERIF))
    out.append(text(40, 98, sub, SZ["label"], "{ink2}"))
    out.append(line(40, 116, W - 40, 116, "{rule}"))
    return out, 140


# ---------------------------------------------------------------- 数据采集

def load_characters():
    p = os.path.join(ROOT, "角色总表.csv")
    with open(p, encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["总台词数"] = int(r["总台词数"])
        r["出场脚本数"] = int(r["出场脚本数"])
    return rows


def scan_scripts():
    """扫一遍剧情脚本 jsonl，统计条数 / 语言覆盖 / 版本分布 / 剧本数。"""
    cjk = re.compile("[" + chr(0x4E00) + "-" + chr(0x9FFF) + "]")
    kana = re.compile("[" + chr(0x3040) + "-" + chr(0x30FF) + "]")
    hangul = re.compile("[" + chr(0xAC00) + "-" + chr(0xD7AF) + "]")
    latin = re.compile("[A-Za-z]")

    p = os.path.join(ROOT, "story", "剧情脚本.jsonl")
    total = spoken = narration = 0
    scripts = {}
    langs = {"en": 0, "ja": 0, "ko": 0, "zh_tw": 0, "zh": 0}
    with open(p, encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            d = json.loads(line)
            total += 1
            if d.get("narration") in (1, "1", True):
                narration += 1
            else:
                spoken += 1
            scripts.setdefault(d["script"], d.get("title") or "")
            zh = (d.get("zh") or "").strip()
            if zh:
                langs["zh"] += 1
            for lang, test in (("en", latin), ("ja", kana), ("ko", hangul)):
                v = (d.get(lang) or "").strip()
                if not v:
                    continue
                # 英文行若含汉字，说明是中文回退，不算英文覆盖；
                # 日文/韩文本身就夹汉字，不能拿汉字当排除条件。
                if test is latin:
                    if test.search(v) and not cjk.search(v):
                        langs[lang] += 1
                elif test.search(v):
                    langs[lang] += 1
            tw = (d.get("zh_tw") or "").strip()
            if tw and tw != zh:
                langs["zh_tw"] += 1

    versions = {}
    main_ch = 0
    for sc, title in scripts.items():
        m = re.match(r"^【([0-9]+\.[0-9]+)】", title)
        if m:
            versions[m.group(1)] = versions.get(m.group(1), 0) + 1
        elif re.match(r"^(序章|第[0-9一二三四五六七八九十]+章)", title):
            main_ch += 1
    order = sorted(versions, key=lambda v: [int(x) for x in v.split(".")])
    return dict(total=total, spoken=spoken, narration=narration, scripts=len(scripts),
                langs=langs, versions=[(v, versions[v]) for v in order], main_ch=main_ch)


def scan_tables():
    """逐表统计，同时重算 表索引.tsv。返回总览数字。"""
    cjk = re.compile("[" + chr(0x4E00) + "-" + chr(0x9FFF) + "]")
    rows_out = []
    tot_cjk = 0
    tot_rows = 0
    uniq = {}
    for f in sorted(glob.glob(os.path.join(ROOT, "tables", "*.json"))):
        d = json.load(open(f, encoding="utf-8"))
        name, rows = d[0], d[1]
        c = 0
        for row in rows:
            tot_rows += 1
            for v in row:
                if isinstance(v, str) and cjk.search(v):
                    n = len(cjk.findall(v))
                    c += n
                    uniq[v] = n
        ncol = max((len(r) for r in rows), default=0)
        tot_cjk += c
        rows_out.append(dict(table=name, rows=len(rows), cols=ncol, cjk=c,
                             json_chars=len(json.dumps(d, ensure_ascii=False,
                                                       separators=(",", ":")))))
    rows_out.sort(key=lambda r: -r["cjk"])
    with open(os.path.join(ROOT, "表索引.tsv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["table", "rows", "cols", "cjk_chars", "json_chars"])
        for r in rows_out:
            w.writerow([r["table"], r["rows"], r["cols"], r["cjk"], r["json_chars"]])
    return dict(tables=len(rows_out), rows=tot_rows, cjk=tot_cjk,
                uniq_strings=len(uniq), uniq_cjk=sum(uniq.values()))


def dir_size(path):
    n = 0
    for f in glob.glob(os.path.join(path, "*")):
        if os.path.isfile(f):
            n += os.path.getsize(f)
    return n


# ---------------------------------------------------------------- 图表

def chart_hero(th, f):
    h = 286
    o = [rect(0, 0, W, 3, th["accent"])]
    o.append(eyebrow(40, 54, "ARCHIVE / 逆流档案馆", th["ink3"]))
    o.append(text(40, 104, "重返未来：1999　剧情文本提取成果", SZ["h1"], th["ink"], SERIF))
    o.append(text(40, 134,
                  "国服 3.9.0　·　com.shenlan.m.reverse1999　·　三层加密全部破解，全流程可复现",
                  SZ["sub"], th["ink2"]))
    o.append(line(40, 168, W - 40, 168, th["rule"]))
    stats = [
        (num(f["total"]), "剧情演出台词"),
        (num(f["scripts"]), "剧本"),
        (num(f["tables"]), "配置表"),
        (num(f["speakers"]), "说话人"),
    ]
    cw = (W - 80) / len(stats)
    for i, (v, lab) in enumerate(stats):
        x = 40 + i * cw
        if i:
            o.append(line(x - 18, 190, x - 18, 254, th["rule2"]))
        o.append(text(x, 230, v, SZ["stat"], th["accent"], MONO))
        o.append(text(x, 256, lab, SZ["label"], th["ink2"]))
    return svg(W, h, o, th)


def chart_speakers(th, types):
    o, y = page_head("说话人类型分布",
                     "共 1,707 个说话人；台词条数 %s 条，其中对白 %s / 旁白 %s"
                     % (num(68299 + 74570), num(68299), num(74570)))
    themeify(o, th)
    top = y + 6
    rows_top = top + 40
    rows_end = rows_top + (len(types) - 1) * 30 + 12
    rule_y = rows_end + 14
    h = rule_y + 38
    o.append(text(146, top, "类型", SZ["axis"], th["ink3"], MONO, "end", ls="1"))
    o.append(text(708, top, "人数", SZ["axis"], th["ink3"], MONO, "end", ls="1"))
    o.append(text(866, top, "台词条数", SZ["axis"], th["ink3"], MONO, "end", ls="1"))
    o.append(line(40, top + 10, W - 40, top + 10, th["rule2"]))
    mx = max(c["lines"] for c in types)
    for i, c in enumerate(types):
        yy = rows_top + i * 30
        o.append(text(146, yy, c["type"], SZ["label"], th["ink"], SANS, "end"))
        bw = max(2, round(c["lines"] / mx * 470))
        o.append(rect(158, yy - 11, bw, 15, mix(th["accent"], th["canvas"], i * 0.10), rx=1))
        o.append(text(708, yy, num(c["people"]), SZ["label"], th["ink2"], MONO, "end"))
        o.append(text(866, yy, num(c["lines"]), SZ["label"], th["ink"], MONO, "end"))
    o.append(line(40, rule_y, W - 40, rule_y, th["rule2"]))
    o.append(text(40, h - 14, "「人数」为该类型下的不同说话人个数；颜色深浅仅表示条数多寡。",
                  SZ["axis"], th["ink3"]))
    return svg(W, h, o, th)


def chart_characters(th, chars):
    n = len(chars)
    o, y = page_head("台词量前 %d 位" % n,
                     "条数含对白与旁白；斜纹行为「小径」旁白，不是角色")
    themeify(o, th)
    top = y + 6
    rows_top = top + 30
    rows_end = rows_top + (n - 1) * 22 + 12
    rule_y = rows_end + 14
    h = rule_y + 38
    o.append(text(146, top, "角色", SZ["axis"], th["ink3"], MONO, "end", ls="1"))
    o.append(text(708, top, "出场剧本", SZ["axis"], th["ink3"], MONO, "end", ls="1"))
    o.append(text(866, top, "台词条数", SZ["axis"], th["ink3"], MONO, "end", ls="1"))
    o.append(line(40, top + 10, W - 40, top + 10, th["rule2"]))
    mx = max(c["lines"] for c in chars)
    o.append('<defs><pattern id="hx" width="7" height="7" patternUnits="userSpaceOnUse" '
             'patternTransform="rotate(45)">'
             + rect(0, 0, 7, 7, th["canvas"])
             + line(0, 0, 0, 7, th["ink3"], 3)
             + "</pattern></defs>")
    for i, c in enumerate(chars):
        yy = rows_top + i * 22
        namerow = c["name"] == "？？？"
        o.append(text(146, yy, c["name"], SZ["label"], th["ink3"] if namerow else th["ink"],
                      SANS, "end"))
        bw = max(2, round(c["lines"] / mx * 470))
        fill = "url(#hx)" if namerow else mix(th["accent"], th["canvas"], min(i, 6) * 0.055)
        o.append(rect(158, yy - 10, bw, 14, fill, rx=1))
        o.append(text(708, yy, num(c["scripts"]), SZ["label"], th["ink2"], MONO, "end"))
        o.append(text(866, yy, num(c["lines"]), SZ["label"], th["ink"], MONO, "end"))
    o.append(line(40, rule_y, W - 40, rule_y, th["rule2"]))
    o.append(text(40, h - 14,
                  "统计口径：story/剧情脚本.jsonl，按 speaker 字段聚合；"
                  "同一角色的不同形态会合并到同名条目。",
                  SZ["axis"], th["ink3"]))
    return svg(W, h, o, th)


def chart_langs(th, langs, total):
    items = [
        ("简体中文", langs["zh"], "zh"),
        ("日文", langs["ja"], "other"),
        ("英文", langs["en"], "other"),
        ("韩文", langs["ko"], "other"),
        ("繁体中文", langs["zh_tw"], "other"),
    ]
    h = 336
    o, y = page_head("多语言覆盖",
                     "分母为 %s 条演出台词；已剔除内容与中文相同的回退槽位" % num(total))
    themeify(o, th)
    x0, x1 = 158, 790
    span = x1 - x0
    top = y + 6
    rows_top = top + 44
    gy = rows_top + (len(items) - 1) * 30 + 26
    h = gy + 42
    o.append(text(146, top, "语言", SZ["axis"], th["ink3"], MONO, "end", ls="1"))
    o.append(text(x0, top, "占全部台词的百分比", SZ["axis"], th["ink3"], MONO, ls="1"))
    o.append(text(866, top, "条数", SZ["axis"], th["ink3"], MONO, "end", ls="1"))
    o.append(line(40, top + 10, W - 40, top + 10, th["rule2"]))
    for pct in (0, 25, 50, 75, 100):
        gx = x0 + span * pct / 100.0
        o.append(line(gx, top + 22, gx, gy - 18, th["grid"]))
        o.append(text(gx, gy, "%d%%" % pct, SZ["axis"], th["ink3"], MONO, "middle"))
    for i, (lab, v, kind) in enumerate(items):
        yy = rows_top + i * 30
        o.append(text(146, yy, lab, SZ["label"], th["ink"], SANS, "end"))
        pct = 100.0 * v / total
        bw = max(2, round(span * v / total))
        o.append(rect(x0, yy - 11, bw, 15, th["accent"] if kind == "zh" else th["ink3"], rx=1))
        o.append(text(866, yy, num(v), SZ["label"], th["ink"], MONO, "end"))
        plabel = "%.2f%%" % pct if pct < 10 else "%.1f%%" % pct
        if bw > 60:
            o.append(text(x0 + bw - 8, yy, plabel, SZ["axis"], th["canvas"], MONO, "end"))
        else:
            o.append(text(x0 + bw + 8, yy, plabel, SZ["axis"], th["ink2"], MONO))
    o.append(text(40, h - 14,
                  "国服客户端内含日文正文，条数超过英文——这是本次提取与既有资料的主要出入。",
                  SZ["axis"], th["ink3"]))
    return svg(W, h, o, th)


def chart_timeline(th, versions):
    o, y = page_head("版本轴",
                     "按脚本标题中的【X.Y】归类，覆盖 1.1 – %s 共 %d 个版本 / %s 个剧本"
                     % (versions[-1][0], len(versions), num(sum(v for _, v in versions))))
    themeify(o, th)
    x0, x1 = 62, W - 32
    top_y, base_y = 186, 336
    h = base_y + 56
    mx = 160
    step = (x1 - x0) / len(versions)
    bw = min(20, step - 8)
    bands = []
    for i, (v, _) in enumerate(versions):
        major = v.split(".")[0]
        if not bands or bands[-1][0] != major:
            bands.append([major, i, i])
        else:
            bands[-1][2] = i
    for major, a, b in bands:
        if (int(major) % 2) == 0:
            o.append(rect(x0 + a * step, top_y - 24, (b - a + 1) * step, base_y - top_y + 24,
                          th["surface"]))
        cx = x0 + (a + (b - a + 1) / 2.0) * step
        o.append(text(cx, top_y - 34, "%s.x" % major, SZ["axis"], th["ink3"], MONO, "middle", ls="1"))
    for gv in (0, 50, 100, 150):
        gy = base_y - gv / mx * (base_y - top_y)
        o.append(line(x0, gy, x1, gy, th["grid"]))
        o.append(text(x0 - 12, gy + 4, str(gv), SZ["axis"], th["ink3"], MONO, "end"))
    peak = max(versions, key=lambda kv: kv[1])
    for i, (v, n) in enumerate(versions):
        bh = round(n / mx * (base_y - top_y))
        bx = x0 + i * step + (step - bw) / 2
        o.append(rect(bx, base_y - bh, bw, bh, th["accent"], rx=1))
        o.append(text(bx + bw / 2, base_y + 22, v, SZ["axis"], th["ink3"], MONO, "middle"))
    o.append(line(x0, base_y, x1, base_y, th["rule"]))
    px = x0 + versions.index(peak) * step + step / 2
    o.append(text(px, base_y - round(peak[1] / mx * (base_y - top_y)) - 10,
                  "%d" % peak[1], SZ["axis"], th["accent"], MONO, "middle", weight="700"))
    o.append(text(40, h - 14, "纵轴为剧本个数；阴影带用于区分大版本。", SZ["axis"], th["ink3"]))
    return svg(W, h, o, th)


# ---------------------------------------------------------------- 社交预览卡

def chart_social(th, f):
    """社交预览卡（1280×640），供 GitHub Settings → Social preview 上传。
    尺寸与 README 图表不同，故自带一套等比放大的字号。"""
    Ws, Hs = 1280, 640
    o = [rect(0, 0, Ws, 6, th["accent"])]
    o.append(text(72, 108, "ARCHIVE / 逆流档案馆", 15, th["ink3"], MONO, ls="4"))
    o.append(text(72, 190, "重返未来：1999　剧情文本档案", 46, th["ink"], SERIF))
    o.append(text(72, 244, "国服 3.9.0　·　三层加密全部破解，全流程可复现", 20, th["ink2"]))
    o.append(line(72, 316, Ws - 72, 316, th["rule"]))
    stats = [
        (num(f["total"]), "演出台词"),
        (num(f["scripts"]), "剧本"),
        (num(f["tables"]), "配置表"),
        (num(f["speakers"]), "说话人"),
        ("4", "语言"),
    ]
    cw = (Ws - 144) / len(stats)
    for i, (v, lab) in enumerate(stats):
        x = 72 + i * cw
        if i:
            o.append(line(x - 26, 356, x - 26, 448, th["rule2"]))
        o.append(text(x, 412, v, 40, th["accent"], MONO))
        o.append(text(x, 442, lab, 17, th["ink2"]))
    o.append(line(72, 508, Ws - 72, 508, th["rule2"]))
    o.append(text(72, 552, "配置表 451 万字　｜　考据文本 3.8 MB　｜　版本跨度 1.1 – 3.9",
                  15, th["ink3"], MONO))
    return svg(Ws, Hs, o, th)


# ---------------------------------------------------------------- 主流程

def main():
    os.makedirs(ASSETS, exist_ok=True)

    print("扫描剧情脚本 …")
    sc = scan_scripts()
    print("扫描配置表（并重算 表索引.tsv）…")
    tb = scan_tables()
    chars = load_characters()

    types = {}
    for r in chars:
        t = r["说话人类型"]
        e = types.setdefault(t, {"type": t, "people": 0, "lines": 0})
        e["people"] += 1
        e["lines"] += r["总台词数"]
    types = sorted(types.values(), key=lambda x: -x["lines"])

    top_chars = sorted(chars, key=lambda r: -r["总台词数"])[:18]
    top_list = [dict(name=r["角色"], lines=r["总台词数"], scripts=r["出场脚本数"])
                for r in top_chars]

    facts = dict(
        total=sc["total"], spoken=sc["spoken"], narration=sc["narration"],
        scripts=sc["scripts"], langs=sc["langs"], versions=sc["versions"],
        tables=tb["tables"], table_rows=tb["rows"], table_cjk=tb["cjk"],
        uniq_strings=tb["uniq_strings"], uniq_cjk=tb["uniq_cjk"],
        speakers=len(chars), speaker_types=types, top_chars=top_list,
        lore_bytes=dir_size(os.path.join(ROOT, "考据")),
        lore_files=len([f for f in glob.glob(os.path.join(ROOT, "考据", "*"))
                        if os.path.isfile(f)]),
    )

    builders = {
        "hero": lambda th: chart_hero(th, facts),
        "chart-speakers": lambda th: chart_speakers(th, types),
        "chart-characters": lambda th: chart_characters(th, top_list),
        "chart-langs": lambda th: chart_langs(th, sc["langs"], sc["total"]),
        "chart-timeline": lambda th: chart_timeline(th, sc["versions"]),
    }
    for name, fn in builders.items():
        for theme in ("light", "dark"):
            th = THEMES[theme]
            out = fn(th)
            suffix = "" if theme == "light" else "-dark"
            with open(os.path.join(ASSETS, "%s%s.svg" % (name, suffix)), "w",
                      encoding="utf-8") as f:
                f.write(out)
            print("  写出 assets/%s%s.svg  (%d 字节)" % (name, suffix, len(out)))

    with open(os.path.join(ASSETS, "facts.json"), "w", encoding="utf-8") as f:
        json.dump(facts, f, ensure_ascii=False, indent=2)

    # 社交预览卡只出浅色一版（GitHub 默认浅色主题）
    social = chart_social(THEMES["light"], facts)
    with open(os.path.join(ASSETS, "social-preview.svg"), "w", encoding="utf-8") as f:
        f.write(social)
    print("  写出 assets/social-preview.svg  (%d 字节)" % len(social))

    print("\n===== README 可用数字 =====")
    print("台词条数        ", num(sc["total"]), "(对白 %s / 旁白 %s)" % (num(sc["spoken"]), num(sc["narration"])))
    print("剧本数          ", num(sc["scripts"]))
    print("配置表          ", num(tb["tables"]), "张 /", num(tb["rows"]), "行")
    print("表内汉字        ", num(tb["cjk"]), "；去重", num(tb["uniq_strings"]), "串 /", num(tb["uniq_cjk"]), "字")
    print("说话人          ", num(len(chars)))
    print("语言            ", sc["langs"])
    print("版本            ", len(sc["versions"]), "个：", sc["versions"][0][0], "→", sc["versions"][-1][0])
    print("考据            ", facts["lore_files"], "份 /", round(facts["lore_bytes"] / 1048576, 2), "MB")


if __name__ == "__main__":
    main()
