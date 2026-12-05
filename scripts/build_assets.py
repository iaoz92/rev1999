# -*- coding: utf-8 -*-
"""
生成 README 用的 SVG 图表资产（中文 / 英文 × 浅色 / 深色），并重算 表索引.tsv。

设计方向：「逆流档案馆」——暖调纸感中性色 + 单一黄铜强调色，
衬线标题 / 无衬线正文 / 等宽数字，用发丝分隔线而非卡片阴影。

所有数字都从工作区的实际文件算出，不写死。
英文版角色名取自剧情脚本自带的 speaker_en 字段（游戏官方英文名），
没有官方英文名的角色保留中文名，不做音译。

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
        "canvas": "#FAF7F0", "surface": "#F1ECE0", "rule": "#DED6C5",
        "rule2": "#EAE4D6", "ink": "#191713", "ink2": "#57503F",
        "ink3": "#8A8170", "accent": "#8A5A12", "grid": "#E4DCCB",
    },
    "dark": {
        "canvas": "#12110E", "surface": "#1B1915", "rule": "#332F26",
        "rule2": "#262219", "ink": "#EDE6D8", "ink2": "#A69D8B",
        "ink3": "#6F6858", "accent": "#D9A441", "grid": "#2A261E",
    },
}

SERIF = "'Songti SC','Noto Serif CJK SC','Source Han Serif SC',Georgia,SimSun,serif"
SANS = "'PingFang SC','Hiragino Sans GB','Microsoft YaHei',system-ui,-apple-system,'Segoe UI',sans-serif"
MONO = "'SFMono-Regular',Consolas,'Liberation Mono',Menlo,monospace"

# 字号阶梯：全项目只用这 6 档，任何新元素都必须落在其中一档
SZ = {"axis": 12, "label": 13, "sub": 14, "h2": 22, "stat": 26, "h1": 30}

W = 880  # 所有图统一宽度，GitHub README 正文宽度下可 1:1 呈现

# ---------------------------------------------------------------- 文案

# 说话人类型的中英对照（键必须与 角色总表.csv 的「说话人类型」列完全一致）
TYPE_EN = {
    "可玩角色": "Playable character",
    "脚本内角色": "Script-only role",
    "已判定": "Manually verified",
    "具名NPC": "Named NPC",
    "未判定": "Unidentified",
    "编号角色": "Numeric ID only",
    "泛称": "Generic appellation",
}

TEXT = {
    "zh": {
        "tag": "",
        "hero_title": "重返未来：1999　剧情文本提取成果",
        "hero_sub": "国服 {ver}　·　com.shenlan.m.reverse1999　·　三层加密全部破解，全流程可复现",
        "hero_stats": ["剧情演出台词", "剧本", "配置表", "说话人"],
        "speakers_title": "说话人类型分布",
        "speakers_sub": "共 {speakers} 个说话人；台词条数 {total} 条，其中对白 {d} / 旁白 {n}",
        "speakers_cols": ["类型", "人数", "台词条数"],
        "speakers_foot": "「人数」为该类型下的不同说话人个数；颜色深浅仅表示条数多寡。",
        "chars_title": "台词量前 {n} 位",
        "chars_sub": "条数含对白与旁白；斜纹行为「小径」旁白，不是角色",
        "chars_cols": ["角色", "出场剧本", "台词条数"],
        "chars_foot": "统计口径：story/剧情脚本.jsonl，按 speaker 字段聚合；同一角色的不同形态会合并到同名条目。",
        "langs_title": "多语言覆盖",
        "langs_sub": "分母为 {total} 条演出台词；已剔除内容与中文相同的回退槽位",
        "langs_cols": ["语言", "占全部台词的百分比", "条数"],
        "langs_foot": "国服客户端内含日文正文，条数超过英文——这是本次提取与既有资料的主要出入。",
        "lang_names": ["简体中文", "日文", "英文", "韩文", "繁体中文"],
        "time_title": "版本轴",
        "time_sub": "按脚本标题中的【X.Y】归类，覆盖 1.1 – {last} 共 {nv} 个版本 / {ns} 个剧本",
        "time_foot": "纵轴为剧本个数；阴影带用于区分大版本。",
        "social_title": "重返未来：1999　剧情文本档案",
        "social_sub": "国服 {ver}　·　三层加密全部破解，全流程可复现",
        "social_stats": ["演出台词", "剧本", "配置表", "说话人", "语言"],
        "social_foot": "配置表 {cjk_wan} 万字　｜　考据文本 {lore_mb} MB　｜　版本跨度 {vfirst} – {vlast}",
    },
    "en": {
        "tag": "-en",
        "hero_title": "Reverse: 1999　Extracted Story Text",
        "hero_sub": "Chinese client {ver} · three encryption layers cracked · reproducible",
        "hero_stats": ["Story lines", "Scripts", "Config tables", "Speakers"],
        "speakers_title": "Speakers by type",
        "speakers_sub": "{speakers} speakers · {total} lines · {d} dialogue / {n} narration",
        "speakers_cols": ["Type", "Speakers", "Lines"],
        "speakers_foot": "\u201cSpeakers\u201d counts distinct speakers per type; shade encodes line count.",
        "chars_title": "Top {n} by line count",
        "chars_sub": "Hatched row is the \u201cPath\u201d narrator, not a character",
        "chars_cols": ["Character", "Scripts", "Lines"],
        "chars_foot": "Source: story/剧情脚本.jsonl, by speaker field; alternate forms merged.",
        "langs_title": "Language coverage",
        "langs_sub": "Out of {total} story lines; Chinese-filled fallback slots excluded",
        "langs_cols": ["Language", "Share of all lines", "Lines"],
        "langs_foot": "The Chinese client ships more Japanese text than English.",
        "lang_names": ["Simplified Chinese", "Japanese", "English", "Korean", "Traditional Chinese"],
        "time_title": "Release timeline",
        "time_sub": "Grouped by the 【X.Y】 tag in script titles · 1.1 to {last} · {ns} scripts",
        "time_foot": "Y axis is the number of scripts; shaded bands separate major versions.",
        "social_title": "Reverse: 1999　Story Text Archive",
        "social_sub": "Chinese client {ver} · three encryption layers cracked · reproducible",
        "social_stats": ["Story lines", "Scripts", "Config tables", "Speakers", "Languages"],
        "social_foot": "{cjk_m}M CJK chars in config tables ｜ {lore_mb} MB of lore text ｜ versions {vfirst} – {vlast}",
    },
}

# 换版本时改这里；README 与 facts.json 都从这里取，避免图里写死旧版本号
GAME_VERSION = "4.0.0"


def fmt(f):
    """占位值：图表文案里所有 {xxx} 都由这里供给。"""
    vers = f.get("versions") or [["?", 0]]
    lore_mb = f.get("lore_bytes", 0) / 1048576.0
    return dict(
        ver=f.get("game_version", GAME_VERSION),
        total=num(f["total"]), spoken=num(f["spoken"]),
        narration=num(f["narration"]), scripts=num(f["scripts"]),
        tables=num(f["tables"]), speakers=num(f["speakers"]),
        d=num(f["spoken"]), n=num(f["narration"]),
        cjk_wan=num(round(f["table_cjk"] / 10000)),
        cjk_m="{:.2f}".format(f["table_cjk"] / 1e6),
        lore_mb="{:.1f}".format(lore_mb) if lore_mb else "0",
        vfirst=vers[0][0], vlast=vers[-1][0],
    )


# 标签列宽度：中文短、英文长，各用一套，避免英文标签顶到左边缘
NAME_X = {"zh": 146, "en": 180}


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
    """扫剧情脚本 jsonl：条数 / 语言覆盖 / 版本分布 / 剧本数 / 官方英文角色名。"""
    cjk = re.compile("[" + chr(0x4E00) + "-" + chr(0x9FFF) + "]")
    kana = re.compile("[" + chr(0x3040) + "-" + chr(0x30FF) + "]")
    hangul = re.compile("[" + chr(0xAC00) + "-" + chr(0xD7AF) + "]")
    latin = re.compile("[A-Za-z]")

    p = os.path.join(ROOT, "story", "剧情脚本.jsonl")
    total = spoken = narration = 0
    scripts = {}
    en_names = {}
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
            sp = (d.get("speaker") or "").strip()
            en = (d.get("speaker_en") or "").strip()
            if sp and en:
                en_names.setdefault(sp, en)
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
    for sc, title in scripts.items():
        m = re.match(r"^【([0-9]+\.[0-9]+)】", title)
        if m:
            versions[m.group(1)] = versions.get(m.group(1), 0) + 1
    order = sorted(versions, key=lambda v: [int(x) for x in v.split(".")])
    return dict(total=total, spoken=spoken, narration=narration, scripts=len(scripts),
                langs=langs, versions=[(v, versions[v]) for v in order],
                en_names=en_names)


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

def chart_hero(th, t, f):
    h = 286
    o = [rect(0, 0, W, 3, th["accent"])]
    o.append(eyebrow(40, 54, "ARCHIVE / 逆流档案馆", th["ink3"]))
    o.append(text(40, 104, t["hero_title"], SZ["h1"], th["ink"], SERIF))
    o.append(text(40, 134, t["hero_sub"].format(**fmt(f)), SZ["sub"], th["ink2"]))
    o.append(line(40, 168, W - 40, 168, th["rule"]))
    vals = [num(f["total"]), num(f["scripts"]), num(f["tables"]), num(f["speakers"])]
    cw = (W - 80) / len(vals)
    for i, (v, lab) in enumerate(zip(vals, t["hero_stats"])):
        x = 40 + i * cw
        if i:
            o.append(line(x - 18, 190, x - 18, 254, th["rule2"]))
        o.append(text(x, 230, v, SZ["stat"], th["accent"], MONO))
        o.append(text(x, 256, lab, SZ["label"], th["ink2"]))
    return svg(W, h, o, th)


def chart_speakers(th, t, types, lang, f):
    o, y = page_head(t["speakers_title"],
                     t["speakers_sub"].format(**fmt(f)))
    themeify(o, th)
    nx = NAME_X[lang]
    bx = nx + 12
    bmax = 628 - bx
    top = y + 6
    rows_top = top + 40
    rows_end = rows_top + (len(types) - 1) * 30 + 12
    rule_y = rows_end + 14
    h = rule_y + 38
    o.append(text(nx, top, t["speakers_cols"][0], SZ["axis"], th["ink3"], MONO, "end", ls="1"))
    o.append(text(708, top, t["speakers_cols"][1], SZ["axis"], th["ink3"], MONO, "end", ls="1"))
    o.append(text(866, top, t["speakers_cols"][2], SZ["axis"], th["ink3"], MONO, "end", ls="1"))
    o.append(line(40, top + 10, W - 40, top + 10, th["rule2"]))
    mx = max(c["lines"] for c in types)
    for i, c in enumerate(types):
        yy = rows_top + i * 30
        o.append(text(nx, yy, c["label"], SZ["label"], th["ink"], SANS, "end"))
        bw = max(2, round(c["lines"] / mx * bmax))
        o.append(rect(bx, yy - 11, bw, 15, mix(th["accent"], th["canvas"], i * 0.10), rx=1))
        o.append(text(708, yy, num(c["people"]), SZ["label"], th["ink2"], MONO, "end"))
        o.append(text(866, yy, num(c["lines"]), SZ["label"], th["ink"], MONO, "end"))
    o.append(line(40, rule_y, W - 40, rule_y, th["rule2"]))
    o.append(text(40, h - 14, t["speakers_foot"], SZ["axis"], th["ink3"]))
    return svg(W, h, o, th)


def chart_characters(th, t, chars, lang):
    n = len(chars)
    o, y = page_head(t["chars_title"].format(n=n), t["chars_sub"])
    themeify(o, th)
    nx = NAME_X[lang]
    bx = nx + 12
    bmax = 628 - bx
    top = y + 6
    rows_top = top + 30
    rows_end = rows_top + (n - 1) * 22 + 12
    rule_y = rows_end + 14
    h = rule_y + 38
    o.append(text(nx, top, t["chars_cols"][0], SZ["axis"], th["ink3"], MONO, "end", ls="1"))
    o.append(text(708, top, t["chars_cols"][1], SZ["axis"], th["ink3"], MONO, "end", ls="1"))
    o.append(text(866, top, t["chars_cols"][2], SZ["axis"], th["ink3"], MONO, "end", ls="1"))
    o.append(line(40, top + 10, W - 40, top + 10, th["rule2"]))
    mx = max(c["lines"] for c in chars)
    o.append('<defs><pattern id="hx" width="7" height="7" patternUnits="userSpaceOnUse" '
             'patternTransform="rotate(45)">'
             + rect(0, 0, 7, 7, th["canvas"])
             + line(0, 0, 0, 7, th["ink3"], 3)
             + "</pattern></defs>")
    for i, c in enumerate(chars):
        yy = rows_top + i * 22
        hatched = c["narration_row"]
        o.append(text(nx, yy, c["label"], SZ["label"],
                      th["ink3"] if hatched else th["ink"], SANS, "end"))
        bw = max(2, round(c["lines"] / mx * bmax))
        fill = "url(#hx)" if hatched else mix(th["accent"], th["canvas"], min(i, 6) * 0.055)
        o.append(rect(bx, yy - 10, bw, 14, fill, rx=1))
        o.append(text(708, yy, num(c["scripts"]), SZ["label"], th["ink2"], MONO, "end"))
        o.append(text(866, yy, num(c["lines"]), SZ["label"], th["ink"], MONO, "end"))
    o.append(line(40, rule_y, W - 40, rule_y, th["rule2"]))
    o.append(text(40, h - 14, t["chars_foot"], SZ["axis"], th["ink3"]))
    return svg(W, h, o, th)


def chart_langs(th, t, langs, total, lang):
    items = list(zip(t["lang_names"], [langs["zh"], langs["ja"], langs["en"],
                                       langs["ko"], langs["zh_tw"]]))
    o, y = page_head(t["langs_title"], t["langs_sub"].format(total=num(total)))
    themeify(o, th)
    nx = NAME_X[lang]
    x0, x1 = nx + 12, 790
    span = x1 - x0
    top = y + 6
    rows_top = top + 44
    gy = rows_top + (len(items) - 1) * 30 + 26
    h = gy + 42
    o.append(text(nx, top, t["langs_cols"][0], SZ["axis"], th["ink3"], MONO, "end", ls="1"))
    o.append(text(x0, top, t["langs_cols"][1], SZ["axis"], th["ink3"], MONO, ls="1"))
    o.append(text(866, top, t["langs_cols"][2], SZ["axis"], th["ink3"], MONO, "end", ls="1"))
    o.append(line(40, top + 10, W - 40, top + 10, th["rule2"]))
    for pct in (0, 25, 50, 75, 100):
        gx = x0 + span * pct / 100.0
        o.append(line(gx, top + 22, gx, gy - 18, th["grid"]))
        o.append(text(gx, gy, "%d%%" % pct, SZ["axis"], th["ink3"], MONO, "middle"))
    for i, (lab, v) in enumerate(items):
        yy = rows_top + i * 30
        o.append(text(nx, yy, lab, SZ["label"], th["ink"], SANS, "end"))
        pct = 100.0 * v / total
        bw = max(2, round(span * v / total))
        o.append(rect(x0, yy - 11, bw, 15, th["accent"] if i == 0 else th["ink3"], rx=1))
        o.append(text(866, yy, num(v), SZ["label"], th["ink"], MONO, "end"))
        plabel = "%.2f%%" % pct if pct < 10 else "%.1f%%" % pct
        if bw > 60:
            o.append(text(x0 + bw - 8, yy, plabel, SZ["axis"], th["canvas"], MONO, "end"))
        else:
            o.append(text(x0 + bw + 8, yy, plabel, SZ["axis"], th["ink2"], MONO))
    o.append(text(40, h - 14, t["langs_foot"], SZ["axis"], th["ink3"]))
    return svg(W, h, o, th)


def chart_timeline(th, t, versions):
    o, y = page_head(t["time_title"],
                     t["time_sub"].format(last=versions[-1][0], nv=len(versions),
                                          ns=num(sum(v for _, v in versions))))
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
    o.append(text(40, h - 14, t["time_foot"], SZ["axis"], th["ink3"]))
    return svg(W, h, o, th)


def chart_social(th, t, f):
    """社交预览卡（1280×640），供 GitHub Settings → Social preview 上传。"""
    Ws, Hs = 1280, 640
    o = [rect(0, 0, Ws, 6, th["accent"])]
    o.append(text(72, 108, "ARCHIVE / 逆流档案馆", 15, th["ink3"], MONO, ls="4"))
    o.append(text(72, 190, t["social_title"], 46, th["ink"], SERIF))
    o.append(text(72, 244, t["social_sub"].format(**fmt(f)), 20, th["ink2"]))
    o.append(line(72, 316, Ws - 72, 316, th["rule"]))
    vals = [num(f["total"]), num(f["scripts"]), num(f["tables"]), num(f["speakers"]), "4"]
    cw = (Ws - 144) / len(vals)
    for i, (v, lab) in enumerate(zip(vals, t["social_stats"])):
        x = 72 + i * cw
        if i:
            o.append(line(x - 26, 356, x - 26, 448, th["rule2"]))
        o.append(text(x, 412, v, 40, th["accent"], MONO))
        o.append(text(x, 442, lab, 17, th["ink2"]))
    o.append(line(72, 508, Ws - 72, 508, th["rule2"]))
    o.append(text(72, 552, t["social_foot"].format(**fmt(f)), 15, th["ink3"], MONO))
    return svg(Ws, Hs, o, th)


# ---------------------------------------------------------------- 主流程

def main():
    os.makedirs(ASSETS, exist_ok=True)

    print("扫描剧情脚本 …")
    sc = scan_scripts()
    print("扫描配置表（并重算 表索引.tsv）…")
    tb = scan_tables()
    chars = load_characters()

    agg = {}
    for r in chars:
        k = r["说话人类型"]
        e = agg.setdefault(k, {"key": k, "people": 0, "lines": 0})
        e["people"] += 1
        e["lines"] += r["总台词数"]
    types = sorted(agg.values(), key=lambda x: -x["lines"])

    top_chars = sorted(chars, key=lambda r: -r["总台词数"])[:18]
    missing_en = [r["角色"] for r in top_chars
                  if r["角色"] not in sc["en_names"] and r["角色"] != "？？？"]
    # 中英文名都留着，出图时按语言取；？？？ 在英文侧用游戏自带的 "???"
    top_list = [dict(
        name=r["角色"],
        name_en=sc["en_names"].get(r["角色"], r["角色"]),
        lines=r["总台词数"], scripts=r["出场脚本数"],
        narration_row=(r["角色"] == "？？？")) for r in top_chars]

    facts = dict(
        total=sc["total"], spoken=sc["spoken"], narration=sc["narration"],
        scripts=sc["scripts"], langs=sc["langs"], versions=sc["versions"],
        tables=tb["tables"], table_rows=tb["rows"], table_cjk=tb["cjk"],
        uniq_strings=tb["uniq_strings"], uniq_cjk=tb["uniq_cjk"],
        speakers=len(chars),
        lore_bytes=dir_size(os.path.join(ROOT, "考据")),
        lore_files=len([f for f in glob.glob(os.path.join(ROOT, "考据", "*"))
                        if os.path.isfile(f)]),
        game_version=GAME_VERSION,
    )

    for lang in ("zh", "en"):
        t = TEXT[lang]
        tag = t["tag"]
        th_types = [dict(e, label=(TYPE_EN[e["key"]] if lang == "en" else e["key"]))
                    for e in types]
        th_chars = [dict(c, label=(c["name_en"] if lang == "en" else c["name"]))
                    for c in top_list]
        builders = {
            "hero": lambda th: chart_hero(th, t, facts),
            "chart-speakers": lambda th: chart_speakers(th, t, th_types, lang, facts),
            "chart-characters": lambda th: chart_characters(th, t, th_chars, lang),
            "chart-langs": lambda th: chart_langs(th, t, sc["langs"], sc["total"], lang),
            "chart-timeline": lambda th: chart_timeline(th, t, sc["versions"]),
        }
        for name, fn in builders.items():
            for theme in ("light", "dark"):
                out = fn(THEMES[theme])
                suffix = ("" if theme == "light" else "-dark")
                path = "%s%s%s.svg" % (name, tag, suffix)
                with open(os.path.join(ASSETS, path), "w", encoding="utf-8") as f:
                    f.write(out)
                print("  写出 assets/%-32s %6d 字节" % (path, len(out)))
        social = chart_social(THEMES["light"], t, facts)
        spath = "social-preview%s.svg" % tag
        with open(os.path.join(ASSETS, spath), "w", encoding="utf-8") as f:
            f.write(social)
        print("  写出 assets/%-32s %6d 字节" % (spath, len(social)))

    with open(os.path.join(ASSETS, "facts.json"), "w", encoding="utf-8") as f:
        json.dump(facts, f, ensure_ascii=False, indent=2)

    print("\n===== README 可用数字 =====")
    print("台词条数        ", num(sc["total"]), "(对白 %s / 旁白 %s)" % (num(sc["spoken"]), num(sc["narration"])))
    print("剧本数          ", num(sc["scripts"]))
    print("配置表          ", num(tb["tables"]), "张 /", num(tb["rows"]), "行")
    print("表内汉字        ", num(tb["cjk"]), "；去重", num(tb["uniq_strings"]), "串 /", num(tb["uniq_cjk"]), "字")
    print("说话人          ", num(len(chars)))
    print("语言            ", sc["langs"])
    print("版本            ", len(sc["versions"]), "个：", sc["versions"][0][0], "→", sc["versions"][-1][0])
    print("官方英文名覆盖   ", len(sc["en_names"]), "个说话人")
    if missing_en:
        print("⚠ 前 18 位里没有官方英文名、保留中文名的：", "、".join(missing_en))
    else:
        print("前 18 位全部有官方英文名")


if __name__ == "__main__":
    main()
