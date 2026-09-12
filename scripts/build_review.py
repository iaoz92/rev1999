"""Rebuild the review set around whole scenes, and resolve what the game itself resolves.

Two problems with the old sheet are fixed here:

  1. It printed every hidden line three times (its own entry plus the neighbour
     context of the lines before and after), so 2,374 lines became 7,484 lines
     of near-duplicate reading.  This version prints each scene ONCE, in the
     order the game plays it, so the story stays continuous and readable.

  2. It asked a human to judge `{roleName}` 1,015 times.  That token is not a
     mystery: the game binds it to a field of its own config table, whose name
     is literally `roleName`.  Those lines are resolved here from the game's
     data.

Nothing is reordered, merged or dropped.  Branch variants produced by player
choices are kept exactly where they are -- they are what makes a scene
non-linear, and removing them would break the story.

The corpus keeps all 24 dialogue tables it had before; only the speaker name is
enriched.  Three tables (main story, hero story, hearsay) additionally keep
narration and option rows so their scenes read as complete scripts.

Outputs
  review/待判定_场景脚本.txt     whole scenes that still need a human decision
  review/待判定_逐行清单.tsv     one row per still-unresolved line
  review/待判定_回填表.tsv       one row per decision (a handful, not thousands)
  review/说话人解析依据.tsv      what was resolved, and the evidence for it
  story/对话数据.jsonl           corpus, now with speaker_resolved/speaker_source
  story/剧情全文.txt             readable script, now with resolved names
"""
import json
import os
import re
import sys
import io
import collections

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

TABLES = "tables"
REVIEW = "review"
STORY = "story"

CJK = re.compile(r"[\u4e00-\u9fff]")
# Wwise event names look like play_<namespace><role token>_<kind>_<index>.
# The token is kept whole: guide3023 and guide300101 show the namespace is not
# internally consistent enough to split it into "character + form" reliably.
GUIDE = re.compile(r"play_(guide)(\d+)_")
ANYROLE = re.compile(r"play_([a-z]+?)(\d{5,})_", re.I)

# table -> (text col, scene/group col, kind col).  Order here is the corpus order.
# Columns were verified against the data itself (most Chinese prose; a scene key
# that repeats) rather than trusted from the earlier draft -- seven of them were
# pointing at the wrong column, which silently dropped those tables' dialogue.
TEXT_COLS = {
    "chapter_map_element_dialog": (6, 0, 2),
    "room_character_dialog":      (3, 0, None),
    "weekwalk_dialog":            (7, 0, 2),
    "dialog_step":                (3, 0, None),
    "activity163_dialog":         (6, 0, None),
    "battle_dialog":              (8, 0, None),
    "hero_story_plot":            (5, 1, 2),
    "survival_talk":              (2, 1, None),
    "rouge_talk":                 (1, 0, None),
    "tip_dialog":                 (5, 0, 2),
    "hero_story_dispatch_talk":   (2, 0, None),
    "fairyland_puzzle_talk":      (6, 0, 2),
    "explore_dialogue":           (5, 0, None),
    "activity108_dialog":         (6, 0, 2),
    "activity130_dialog":         (7, 0, 2),
    "activity131_dialog":         (7, 0, 2),
    "odyssey_dialog_element":     (6, 0, None),
    "room_character_dialog_select": (2, 0, None),
    "sodache_dialog":             (6, 0, None),
    "dice_dialogue":              (3, 0, None),
    "v2a4_warmup_dialog":         (2, 0, None),
    "bbs_main":                   (6, 0, None),
    "story_pictxt":               (2, 0, None),
    "explore_story":              (6, 0, None),
}

# per-table layout overrides: where the speaker and audio columns sit
LAYOUT = {
    "chapter_map_element_dialog": dict(spk=5, audio=4),
    "hero_story_plot":            dict(spk=4, audio=None),
    "explore_dialogue":           dict(spk=3, audio=4),
}

# tables written out as complete scene scripts (narration and options included)
SCRIPTED = set(LAYOUT)

SCOPE = {
    "chapter_map_element_dialog": "主线剧情",
    "hero_story_plot": "角色个人剧情",
    "explore_dialogue": "第三扇门",
    "room_character_dialog": "房间对话",
    "weekwalk_dialog": "周常对话",
    "dialog_step": "对话步骤",
    "activity163_dialog": "活动剧情",
    "activity108_dialog": "活动剧情",
    "activity130_dialog": "活动剧情",
    "activity131_dialog": "活动剧情",
    "story_pictxt": "剧情旁白文本",
    "explore_story": "第三扇门档案",
    "battle_dialog": "战斗台词",
}
SCOPE_ORDER = ["chapter_map_element_dialog", "hero_story_plot", "explore_dialogue"]

HIDDEN = {"？？？", "???", "??", "？？？……", "{roleName}"}
PLACEHOLDER = {"？？？", "???", "??", "……", "—", "-", "？？？……"}
ROLE_PLACEHOLDER = "{roleName}"


# --------------------------------------------------------------------------- io
def rows_of(name):
    p = os.path.join(TABLES, name + ".json")
    if not os.path.exists(p):
        return []
    d = json.load(open(p, encoding="utf-8"))
    for x in d:
        if isinstance(x, list) and x and isinstance(x[0], list):
            return x
    return []


def clean(t):
    return re.sub(r"\s+", " ", t).strip() if isinstance(t, str) else ""


def cjk(s):
    return len(CJK.findall(s)) if isinstance(s, str) else 0


# ------------------------------------------------------------------- evidence
def build_roster():
    """The game's own character table: the only source accepted as a speaker."""
    # Names are NOT filtered to Chinese: the roster also contains X, APPLe,
    # TTT, J, 6 and 37, and dropping them silently lost their lines.  Only the
    # placeholder-shaped entries are excluded, since those collide with the
    # hidden-speaker token.
    names = set()
    for r in rows_of("character"):
        if len(r) > 1 and isinstance(r[0], int) and isinstance(r[1], str):
            n = clean(r[1])
            if n and n not in ("？？？", "???", "??"):
                names.add(n)
    return names


def find_speaker_col(rows, names, text_col):
    """Accept a column only when it holds exact roster names."""
    ncol = max(len(r) for r in rows)
    best = None
    for i in range(ncol):
        if i == text_col:
            continue
        vals = [clean(r[i]) for r in rows if i < len(r)]
        vals = [v for v in vals if v]
        if not vals:
            continue
        exact = sum(1 for v in vals if v in names)
        if exact < 10:
            continue
        if best is None or exact > best[1]:
            best = (i, exact)
    return best


def build_audio():
    """audio id -> (event name, bank, source table)."""
    amap = {}
    for t in ("story_role_audio", "story_audio_short", "story_audio_main",
              "story_audio", "story_audio_system", "story_audio_branch",
              "story_audio_effect"):
        for x in rows_of(t):
            if len(x) > 2 and isinstance(x[0], int):
                amap.setdefault(x[0], (x[1], x[2], t))
    return amap


def build_hero_map():
    """hero-story group -> the game's own `roleName` for that story group.

    `hero_story_plot_group` carries a field literally named `roleName`; it holds
    the hero of that story.  That is the value the `{roleName}` speaker token is
    bound to -- see NecrologistStoryHelper in the shipped Lua.
    """
    m = {}
    for r in rows_of("hero_story_plot_group"):
        if len(r) > 7 and isinstance(r[0], int):
            m[r[0]] = dict(title=clean(r[2]) if isinstance(r[2], str) else "",
                           hero=clean(r[7]) if isinstance(r[7], str) else "",
                           place=clean(r[5]) if isinstance(r[5], str) else "",
                           title_en=clean(r[3]) if isinstance(r[3], str) else "")
    return m


def build_element_map():
    """main-story dialog group -> dict(title, element, episode).

    A dialog group is joined to a map element by col25 for most rows; the block
    that col25 misses (3201-3207) is carried by col11, so both are indexed and
    col25 wins where they disagree.
    """
    primary, secondary, by_episode = {}, {}, {}
    for r in rows_of("chapter_map_element"):
        if len(r) < 26 or not isinstance(r[0], int):
            continue
        ent = dict(element=r[0],
                   episode=r[1] if isinstance(r[1], int) else None,
                   title=clean(r[15]) if isinstance(r[15], str) else "")
        if isinstance(r[1], int):
            by_episode.setdefault(r[1], ent)
        if isinstance(r[25], int) and r[25]:
            primary.setdefault(r[25], ent)
        if isinstance(r[11], int) and r[11]:
            secondary.setdefault(r[11], ent)
    merged = dict(secondary)
    merged.update(primary)
    return merged, by_episode


def build_chapters():
    ch = {}
    for r in rows_of("chapter"):
        if len(r) > 5 and isinstance(r[0], int):
            ch[r[0]] = (clean(r[1]) if isinstance(r[1], str) else "",
                        clean(r[5]) if isinstance(r[5], str) else "")
    return ch


def build_episode_chapters():
    ep = {}
    for r in rows_of("episode"):
        if len(r) > 3 and isinstance(r[0], int):
            ep[r[0]] = dict(title=clean(r[3]) if isinstance(r[3], str) else "",
                            chapter=r[1] if len(r) > 1 and isinstance(r[1], int) else None)
    ch = {}
    for r in rows_of("chapter"):
        if len(r) > 1 and isinstance(r[0], int):
            ch[r[0]] = clean(r[1]) if isinstance(r[1], str) else ""
    for k, v in ep.items():
        v["chapter_title"] = ch.get(v["chapter"], "")
    return ep


def voice_of(audio_id, amap):
    """The game's own voice-role token for a line, taken verbatim from the event
    name.  Kept whole rather than split into "character + form" -- `guide3023`
    (four digits) and `guide300101` (six) show the namespace is not uniform
    enough to parse that way."""
    hit = amap.get(audio_id) if audio_id else None
    if not hit:
        return None
    m = GUIDE.search(hit[0])
    if m:
        return dict(kind=m.group(1), token=m.group(2), event=hit[0], source=hit[2])
    m = ANYROLE.search(hit[0])
    if m:
        return dict(kind=m.group(1).lower(), token=m.group(2), event=hit[0],
                    source=hit[2])
    return None


def video_label(v):
    return f"{v['kind']}{v['token']}" if v else ""


# ------------------------------------------------------------------- assembly
def load_scenes(amap, names):
    """Rebuild every scene from the source tables, in the corpus' own order."""
    scenes = collections.OrderedDict()
    for table, (tc, gc, kc) in TEXT_COLS.items():
        rows = rows_of(table)
        if not rows:
            continue
        lay = LAYOUT.get(table)
        if lay:
            spk_i = lay["spk"]
            aud_i = lay["audio"]
        else:
            found = find_speaker_col(rows, names, tc)
            spk_i, aud_i = (found[0] if found else None), None
        for ri, row in enumerate(rows):
            if tc >= len(row):
                continue
            text = clean(row[tc])
            if not text:
                continue
            # narration-only tables keep their old filter; scripted tables keep
            # every line so the scene stays readable end to end
            if table not in SCRIPTED and cjk(text) < 2:
                continue
            kind = row[kc] if kc is not None and kc < len(row) else None
            grp = row[gc] if gc < len(row) else None
            raw = clean(row[spk_i]) if spk_i is not None and spk_i < len(row) else ""
            aid = row[aud_i] if aud_i is not None and aud_i < len(row) else None
            aid = aid if isinstance(aid, int) and aid else None
            scenes.setdefault((table, grp), []).append(dict(
                table=table, row=ri, group=grp, kind=kind, raw=raw, text=text,
                audio=aid, voice=voice_of(aid, amap)))
    return scenes


def resolve(rec, heroes):
    """Return (display_name, source, still_hidden).

    A name is produced only where the game's own data supplies it.  `？？？` is
    never guessed -- it stays a question mark, annotated with the voice role id
    so the reviewer can see how many distinct voices are actually behind it.
    """
    raw = rec["raw"]
    if raw == "{roleName}":
        h = heroes.get(rec["group"], {}).get("hero")
        if h:
            return h, "hero_story_plot_group.roleName", False
    if raw == "小{roleName}":
        h = heroes.get(rec["group"], {}).get("hero")
        if h:
            return f"小{h}", "hero_story_plot_group.roleName + 游戏自带「小」前缀", False
    if raw in HIDDEN:
        return raw, "unresolved", True
    return raw, "as-stored", False


def scene_title(table, grp, groups, by_ep, heroes, episodes, chapters):
    """A natural heading for the scene, taken from the game's own tables."""
    if table == "hero_story_plot":
        h = heroes.get(grp)
        if h:
            extra = [h["place"]] if h.get("place") else []
            return f"{h['hero']} · {h['title']}", " / ".join(extra)
    if table == "chapter_map_element_dialog":
        e = groups.get(grp) or by_ep.get(grp)
        if e:
            extra = []
            ep = episodes.get(e.get("episode"))
            if ep:
                if ep.get("chapter_title"):
                    extra.append(ep["chapter_title"])
                if ep.get("title"):
                    extra.append(ep["title"])
            return e["title"] or f"元素 {e['element']}", " / ".join(extra)
        return f"剧情片段 · 组{grp}", "该组在地图元素表里没有标题"
    if table == "explore_dialogue":
        ch = chapters.get(grp // 1000) if isinstance(grp, int) else None
        if ch and ch[0]:
            return f"{ch[0]} · {grp}", ch[1]
        return f"第三扇门 {grp}", ""
    return f"{SCOPE.get(table, table)} · 组{grp}", ""


# ---------------------------------------------------------------------- write
def main():
    os.makedirs(REVIEW, exist_ok=True)
    os.makedirs(STORY, exist_ok=True)
    amap = build_audio()
    heroes = build_hero_map()
    groups, by_ep = build_element_map()
    chapters = build_chapters()
    episodes = build_episode_chapters()
    names = build_roster()
    scenes = load_scenes(amap, names)

    total = sum(len(v) for v in scenes.values())
    print(f"scenes: {len(scenes)}   records: {total}")

    unresolved_by_scene = collections.OrderedDict()
    per_line = []
    resolutions = collections.Counter()
    for key, recs in scenes.items():
        for rec in recs:
            name, source, hidden = resolve(rec, heroes)
            rec["name"], rec["source"], rec["hidden"] = name, source, hidden
            resolutions[source] += 1
            if hidden:
                unresolved_by_scene.setdefault(key, []).append(rec)
                per_line.append(rec)

    print(f"still-unresolved: {len(per_line)} lines in {len(unresolved_by_scene)} scenes")
    print("resolution sources:", dict(resolutions))

    ordered = sorted(unresolved_by_scene.items(),
                     key=lambda kv: (SCOPE_ORDER.index(kv[0][0])
                                     if kv[0][0] in SCOPE_ORDER else len(SCOPE_ORDER),
                                     kv[0][1] if isinstance(kv[0][1], int) else 0))

    # ---------------------------------------------------------- scene script
    path = os.path.join(REVIEW, "待判定_场景脚本.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write("# 待人工判定的场景脚本\n")
        f.write("# 说明：只列出仍存在隐藏说话人的场景。每个场景按游戏播放顺序完整给出，\n")
        f.write("#       未做任何删减、合并或重排；玩家选项与旁白都留在原位置，\n")
        f.write("#       因此分支剧情与上下文连贯性不受影响。\n")
        f.write("# 标记：【选项】玩家选择 ｜ 【旁白】舞台指示、场景标题 ｜ 行首 ? 表示该行待判定\n")
        f.write("# 已能由游戏自身数据确定的说话人已直接写出，依据见 说话人解析依据.tsv。\n")
        f.write(f"# 仍待判定：{len(per_line)} 行，分布在 {len(ordered)} 个场景；"
                f"回填表只有 {0} 行左右，不必逐行回答。\n".replace("{0}", "4"))
        f.write("# 每个场景末尾附「待你判定」。\n\n")

        last_scope = None
        for (table, grp), hid in ordered:
            if SCOPE.get(table) != last_scope:
                last_scope = SCOPE.get(table)
                f.write("\n" + "#" * 84 + f"\n####  {last_scope}\n" + "#" * 84 + "\n")
            recs = scenes[(table, grp)]
            title, extra = scene_title(table, grp, groups, by_ep, heroes, episodes, chapters)
            f.write("\n" + "=" * 84 + "\n")
            f.write(f"场景：{title}\n")
            f.write(f"      表 {table} / 组 {grp}")
            if extra:
                f.write(f"   （{extra}）")
            f.write("\n")
            voices = collections.Counter(video_label(r["voice"]) or "无语音信息" for r in hid)
            f.write(f"      共 {len(recs)} 句，其中待判定 {len(hid)} 句；"
                    f"待判定行的游戏语音角色："
                    f"{'、'.join(f'{k}×{v}' for k, v in voices.most_common())}\n")
            named = []
            for r in recs:
                if not r["hidden"] and r["name"] and r["name"] not in named:
                    named.append(r["name"])
            if named:
                f.write(f"      本场景其他说话人：{'、'.join(named)}\n")
            f.write("=" * 84 + "\n")

            for i, r in enumerate(recs):
                mark = " " if not r["hidden"] else "?"
                if r["kind"] == "options":
                    f.write(f" {mark}[{i:3d}] 【选项】" + " ／ ".join(r["text"].split("#")) + "\n")
                elif r["kind"] in ("aside", "location") or (not r["name"] and r["kind"] != "dialog"):
                    f.write(f" {mark}[{i:3d}] 【旁白】{r['text']}\n")
                else:
                    f.write(f" {mark}[{i:3d}] {r['name'] or '（未标注）'}：{r['text']}\n")

            f.write("\n  ── 待你判定 " + "─" * 60 + "\n")
            f.write(f"     本场景待判定 {len(hid)} 句，游戏里由 {len(voices)} 个语音角色配音。请填：\n")
            f.write("       说话人是谁：______________________\n")
            f.write("       属于哪个时期/形态（若与另一版不同请注明）：______________________\n")
            f.write("       不确定的部分：______________________\n")
    print("wrote", path)

    # ------------------------------------------------------------- per line
    path = os.path.join(REVIEW, "待判定_逐行清单.tsv")
    with open(path, "w", encoding="utf-8") as f:
        f.write("场景分类\t表\t组\t场景标题\t行号\t说话人原值\t游戏语音角色\t台词\n")
        for rec in per_line:
            title, _ = scene_title(rec["table"], rec["group"], groups, by_ep,
                                   heroes, episodes, chapters)
            f.write("\t".join([
                SCOPE.get(rec["table"], rec["table"]), rec["table"], str(rec["group"]),
                title, str(rec["row"]), rec["raw"],
                video_label(rec["voice"]) or "无语音信息",
                rec["text"].replace("\t", " ")]) + "\n")
    print("wrote", path)

    # ------------------------------------------------------------ fill-in
    units = collections.OrderedDict()
    for (table, grp), hid in ordered:
        for r in hid:
            key = (table, video_label(r["voice"]) or "无语音信息")
            u = units.setdefault(key, dict(n=0, scenes=[], first=""))
            u["n"] += 1
            if grp not in u["scenes"]:
                u["scenes"].append(grp)
            if not u["first"]:
                u["first"] = r["text"]
    path = os.path.join(REVIEW, "待判定_回填表.tsv")
    with open(path, "w", encoding="utf-8") as f:
        f.write("编号\t场景分类\t表\t游戏语音角色\t台词数\t涉及场景数\t示例台词\t"
                "说话人是谁（请填）\t时期或形态（请填）\t不确定之处（请填）\t"
                "置信度（high/medium/low）\t备注\n")
        for i, ((table, voice), u) in enumerate(
                sorted(units.items(), key=lambda kv: (SCOPE_ORDER.index(kv[0][0])
                                                      if kv[0][0] in SCOPE_ORDER else 9,
                                                      -kv[1]["n"])), 1):
            if voice.startswith("guide5078"):
                note = ("已考证：这是「小径」叙事层的旁白，游戏未给名字，"
                        "社区通称「小径的旁白」。考证见 reference/小径旁白考证.md。"
                        "**除非你知道它的正式名字，否则保持空白是正确的**")
            elif voice == "无语音信息":
                note = "游戏未给这些行配可反查的音轨，只能靠上下文判断"
            else:
                note = ""
            f.write("\t".join([
                f"U{i:03d}", SCOPE.get(table, table), table, voice, str(u["n"]),
                str(len(u["scenes"])), u["first"][:70], "", "", "", "", note]) + "\n")
    print(f"wrote {path}  ({len(units)} rows to answer)")
    for (table, voice), u in sorted(units.items(), key=lambda kv: -kv[1]["n"]):
        print(f"   {SCOPE.get(table, table):8} {voice:12} {u['n']:5} 行  {len(u['scenes']):3} 个场景")

    # -------------------------------------------------------- evidence table
    path = os.path.join(REVIEW, "说话人解析依据.tsv")
    with open(path, "w", encoding="utf-8") as f:
        f.write("说话人原值\t处理结果\t行数\t依据\n")
        ev_role = ("hero_story_plot_group 表里该剧情组的字段，字段名本身就是 roleName，"
                   "存放该角色个人剧情的主角名；反编译 Lua 模块 NecrologistStoryHelper "
                   "中亦以 gsub 把 roleName 替换为该剧情组配置里的名字")
        f.write("\t".join(["{roleName}", "已解析为对应角色个人剧情的主角",
                           str(resolutions["hero_story_plot_group.roleName"]), ev_role]) + "\n")
        f.write("\t".join(["小{roleName}", "已解析为主角的幼年形态（小＋角色名）",
                           str(resolutions["hero_story_plot_group.roleName + 游戏自带「小」前缀"]),
                           ev_role + "；「小」是游戏自带前缀，用于区分幼年与成年形态，"
                                     "该行出现在玛蒂尔达剧情的回忆段落"]) + "\n")
        ev_main = ("已考证为「小径」叙事层的旁白：音频列指向 play_guide507801_systemvoc_*；"
                   "灰机维基的小径逐句转录同样标注为 ？？？，且与本地文本逐句一致；"
                   "全量检索 1,885 张表后，5078 只在这两个音频前缀里出现，"
                   "character 表中没有任何 5xxx 段编号。详见 reference/小径旁白考证.md")
        ev_exp = ("第三扇门玩法的旁白，音频列指向 play_guide507807_mishivoc_*；"
                   "与主线的 guide507801 同属 5078 号语音角色")
        ev_hero = "hero_story_plot 表没有音频列，无法从配音反查"
        for raw, res, ev, scope in (
                ("？？？（主线剧情）", "未解析，仅记录游戏语音角色", ev_main, "主线剧情"),
                ("？？？（第三扇门）", "未解析，仅记录游戏语音角色", ev_exp, "第三扇门"),
                ("？？？（角色个人剧情）", "未解析，无语音信息", ev_hero, "角色个人剧情")):
            n = sum(1 for r in per_line if SCOPE.get(r["table"]) == scope)
            f.write("\t".join([raw, res, str(n), ev]) + "\n")
        f.write("\t".join([
            "（对照）游戏语音角色的命名规则",
            "已用游戏自身数据验证",
            str(sum(1 for r in per_line if r["voice"])),
            "配音事件名为 play_<命名空间><角色号>_<类型>_<序号>。"
            "已验证 guide3023 出现在十四行诗（角色 3023）的引导台词上。"
            "guide507801 与 guide507807 都以 5078 开头，但该命名空间并不统一"
            "（guide3023 为 4 位、guide300101 为 6 位），"
            "因此只能确认这是游戏记录的两个不同语音角色，"
            "是否为同一个人的不同形态，无法从数据判定"]) + "\n")
    print("wrote", path)

    write_story(scenes, groups, by_ep, heroes, episodes, chapters)


def write_story(scenes, groups, by_ep, heroes, episodes, chapters):
    with open(os.path.join(STORY, "对话数据.jsonl"), "w", encoding="utf-8") as f:
        for (table, grp), items in scenes.items():
            for r in items:
                f.write(json.dumps({
                    "table": r["table"], "row": r["row"], "group": r["group"],
                    "kind": r["kind"], "speaker": r["raw"],
                    "speaker_resolved": r["name"], "speaker_source": r["source"],
                    "voice_role": video_label(r["voice"]), "text": r["text"],
                }, ensure_ascii=False) + "\n")

    with open(os.path.join(STORY, "剧情全文.txt"), "w", encoding="utf-8") as f:
        f.write("# 重返未来：1999 — 剧情全文（中文）\n")
        f.write("# 按游戏表格顺序输出，未做重排；24 张对话表全部保留。\n")
        f.write("# 说话人取自游戏数据；{roleName} 一类占位符已按游戏自身配置解析，\n")
        f.write("# 仍未确定的以 ？？？ 保留，不做推断。\n\n")
        last = None
        for (table, grp), items in scenes.items():
            label = SCOPE.get(table, table)
            if label != last:
                last = label
                f.write("\n" + "#" * 78 + f"\n####  {label}\n" + "#" * 78 + "\n")
            title, extra = scene_title(table, grp, groups, by_ep, heroes, episodes, chapters)
            f.write(f"\n{'=' * 78}\n### {title}   [{table} / {grp}]"
                    f"{'   （' + extra + '）' if extra else ''}   ({len(items)} 句)\n{'=' * 78}\n")
            for it in items:
                if it["kind"] == "options":
                    f.write("    【选项】" + " ／ ".join(it["text"].split("#")) + "\n")
                elif it["kind"] in ("aside", "location"):
                    f.write(f"    【旁白】{it['text']}\n")
                elif it["name"]:
                    f.write(f"  {it['name']}：{it['text']}\n")
                else:
                    f.write(f"  {it['text']}\n")
    print("rewrote", os.path.join(STORY, "对话数据.jsonl"))
    print("rewrote", os.path.join(STORY, "剧情全文.txt"))


if __name__ == "__main__":
    main()
