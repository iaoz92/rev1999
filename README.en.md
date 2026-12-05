<p align="center">
  <a href="README.md">简体中文</a> · <b>English</b>
</p>

> **Status**　Covers the Chinese client **4.0.0** (versionCode 170, extracted 2026-12-05, last text pass 2026-12-05).
> The previous 3.9.0 archive is kept in the tag `v3.9.0`.
> A new client version means re-running the pipeline — see [section 12](#12-updating-to-a-new-version).
> **License**　Code MIT, curated work CC BY-NC 4.0, game text © Bluepoch Co., Ltd. — see [DATA-LICENSE.md](DATA-LICENSE.md).

# Reverse: 1999 · Story Text Archive (Chinese Client 4.0.0)

<div align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero-en-dark.svg">
  <img alt="Reverse: 1999 story text extraction results — 152,086 performance lines / 2,402 scripts / 2,005 config tables / 1,790 speakers" src="assets/hero-en.svg" width="880">
</picture>

<br>

<img alt="Version 4.0.0" src="https://img.shields.io/badge/GAME-4.0.0-D9A441?style=flat-square&labelColor=191713">
<img alt="152,086 performance lines" src="https://img.shields.io/badge/LINES-142%2C869-D9A441?style=flat-square&labelColor=191713">
<img alt="2,402 scripts" src="https://img.shields.io/badge/SCRIPTS-2%2C266-D9A441?style=flat-square&labelColor=191713">
<img alt="2,005 config tables" src="https://img.shields.io/badge/TABLES-1%2C885-D9A441?style=flat-square&labelColor=191713">
<img alt="All 3 encryption chains cracked" src="https://img.shields.io/badge/ENCRYPTION-3%2F3%20CRACKED-D9A441?style=flat-square&labelColor=191713">
</div>

Pulled straight off an Android device over `adb`, from the app's private resource directory, with all three encryption layers cracked locally and every step reproducible from scripts. There is exactly one goal: **get the story text out complete, so it can be used to map storylines and character relationships**.

- Package name: `com.shenlan.m.reverse1999` (Chinese client)
- Version: 4.0.0 (versionCode 170)
- Extraction date: 2026-12-05

> **For personal research and story analysis only.** The game is copyright Bluepoch Co., Ltd., and this repository contains no original game asset files.

---

## 1. Data at a glance

| Category | Content | Count |
|---|---|---|
| **Story** | Performance script lines (**the part that is not in the config tables**) | **152,086** |
| | ├ Dialogue / narration | 73,348 / 78,738 |
| | └ Scripts | 2,402 |
| | Dialogue records on the config-table side | 19,936 |
| **Multilingual** | Japanese / English / Korean / Traditional Chinese | 8,848 / 6,249 / 3,738 / 3,563 |
| **Config tables** | Tables / rows / Chinese characters | 2,005 / 455,758 rows / approx. 4.66 million characters |
| **Characters** | Speakers (after deduplication) | 1,790 |
| | of which playable characters | 125 |
| **Lore** | Character profiles / world documents / voice lines, etc. | 9 files / 4.2 MB |
| **Version span** | Versions that the script titles can be classified into | 1.1 – 4.1, 30 in total |

The counting conventions live in `scripts/build_assets.py`; run it once and the numbers are recomputed. See "Reproduction steps" at the end.

---

## 2. Charts

### Speaker composition

Sorted by line count. The game's own character table covers only some of them; the rest are NPCs who appear once in the story, plus generic appellations.

<div align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/chart-speakers-en-dark.svg">
  <img alt="Speaker type distribution" src="assets/chart-speakers-en.svg" width="880">
</picture>
</div>

### Top 18 by line count

The hatched row is "the Path" narration — **it is not a character**, it is the game's narrative-layer voice. See section 5.

<div align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/chart-characters-en-dark.svg">
  <img alt="Top 18 characters by line count" src="assets/chart-characters-en.svg" width="880">
</picture>
</div>

### Multilingual coverage

**This is the main discrepancy between this extraction and previously published material**: in the Chinese client, Japanese story-text lines **outnumber English ones**, rather than there being "only a handful of English lines". Fallback slots whose content is identical to the Chinese were excluded from these counts.

<div align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/chart-langs-en-dark.svg">
  <img alt="Multilingual coverage" src="assets/chart-langs-en.svg" width="880">
</picture>
</div>

### Version timeline

Grouped by the 【X.Y】 tag in the script titles, which shows the pace at which content grew from version to version.

<div align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/chart-timeline-en-dark.svg">
  <img alt="Version timeline" src="assets/chart-timeline-en.svg" width="880">
</picture>
</div>

---

## 3. File map

```
rev1999/
├─ README.md                      Simplified Chinese (default)
├─ README.en.md                   this file
├─ 解密原理与密钥来源.md          ★ full offsets of all three encryption chains + exactly where the keys sit in the game files
├─ 角色时间线.csv                 ★ one row = one character's appearance in one script (with classification and chronological order)
├─ 角色总表.csv                   ★ one row = one character (line count, script count, main story / event split)
├─ 角色台词统计.md                line and scene counts per character
├─ 剧情与人物关系.md              main story outline + character relationship summary
├─ IDENTITY_NOTES.md              speakers and identities: verified conclusions / open questions
├─ 本地素材盘点.md                what other game files are available for lore research
├─ 表索引.tsv                     1885 tables: rows / columns / Chinese characters / serialized size
│
├─ assets/                        SVG charts (zh / en x light / dark)
│   └─ social-preview.png         social preview card 1280×640 (upload it under Settings → Social preview)
├─ 考据/                          text outside the story corpus (about 3.8 MB)
│   ├─ 角色档案.txt               1,507 character profiles in "collection card" form
│   ├─ 角色语音台词.txt           7,351 lines, grouped by 136 characters
│   ├─ 世界文献.txt               320 newspaper / advertisement / notice / letter entries
│   ├─ 活动散文与事件梗概.txt     747 entries
│   ├─ 签到词条.txt               1,371 pieces of worldbuilding trivia
│   ├─ 道具志.txt                 839 items with their uses and flavor text
│   ├─ 游戏内信件.txt             386 letters
│   ├─ 时装描述.txt               335 outfits
│   └─ 肉鸽造物志.txt             601 creation descriptions
│
├─ story/                         the story text itself
│   ├─ 剧情脚本全文.txt           ★ the complete performance scripts (2,402 scripts / 152,086 lines)
│   ├─ 剧情脚本.jsonl             structured scripts: speaker + Chinese / Traditional Chinese / English / Korean / Japanese + voice ID
│   ├─ 日文剧情脚本.jsonl         8,848 lines that carry Japanese
│   ├─ 英文剧情脚本.jsonl         6,249 lines that carry English
│   ├─ 韩文剧情脚本.jsonl         3,738 lines that carry Korean
│   ├─ 繁体中文剧情脚本.jsonl     3,563 lines that carry Traditional Chinese
│   ├─ 剧情全文.txt               readable scripts on the config-table side (grouped by scene, with choice branches)
│   ├─ 对话数据.jsonl             structured dialogue on the config-table side
│   ├─ 分角色台词.txt             every line of each character, in story order
│   └─ 英文文本.jsonl             English text embedded in the config tables
│
├─ reference/                     reference data
│   ├─ 角色名录.tsv               character id → Chinese name
│   ├─ 说话人对应表.tsv           ★ type / ID / evidence / scenes for every speaker
│   ├─ 说话人判定.tsv             36 manually verified reclassifications, with sources
│   ├─ 小径旁白考证.md            the complete lore write-up on the "？？？" narration of "the Path"
│   ├─ 角色出场统计.tsv / 角色台词统计.tsv / 人物关系共现.tsv
│   ├─ 剧集列表.tsv / 剧集标题多语言.tsv / 章节中英对照.tsv
│   ├─ 小径文档.jsonl / 小径对话.tsv / 小径地图碎片.tsv / 小径元素说明.tsv
│   ├─ 表字段名.json              the **set** of column names of 2,081 tables (⚠️ no ordering — see section 4)
│   └─ 英文文本来源表.tsv         which tables the English text comes from
│
├─ review/                        ★ awaiting manual review (only 4 rows genuinely need filling in)
│   ├─ 待判定_回填表.tsv          ★ 4 rows
│   ├─ 待判定_场景脚本.txt        the complete scripts of 99 scenes, in playback order, uncut and not rearranged
│   ├─ 待判定_逐行清单.tsv        1,492-row line-by-line table (including in-game voice characters)
│   └─ 说话人解析依据.tsv         the outcome and the evidence for each placeholder
│
├─ scripts/                       reproducible scripts
└─ tables/                        1885 tables, standalone JSON, readable in Chinese
```

The following directories are **not included in this repository** (too large, or containing raw binaries), and can be pulled from the device again:
`bundles/` (12 GB), `luabytes/`, `raw_configs/`, `dump/`, `tools/`, audio and Live2D.
Audio and Live2D are not in this repository; they default to `REV1999_MEDIA` (`_media/`)

---

## 4. Decryption (summary)

The three chains are all different, and all three are cracked. **The complete offsets, the measured verification tables, the exact byte positions of the keys inside the game files, and an item-by-item comparison with the community implementations this repository uses as reference** are in → [`解密原理与密钥来源.md`](解密原理与密钥来源.md)

| Resource | Encryption | Header to skip |
|---|---|---|
| `configs/datacfg_*.dat` | **AES-256-CBC** | 48-byte signature block |
| `bundles/*.dat` | **No encryption** — junk merely stuffed into the header | 1–8 bytes (derived from the file name) |
| `luabytes/*.dat` | custom container + **cyclic XOR keyed by tag** + gzip | 48-byte signature block |
| `metainfo.dat` / `resinfo.dat` / `allmanifest.dat` | **No encryption, gzip only** | 0 bytes |

### 1. `configs/datacfg_*.dat` — AES-256-CBC

- Key `@_#*&Reverse2806` + 16 half-width spaces (32 bytes in total) / IV `!_#@2022_Skyfly)`
- Skip the first 48 bytes; what comes out is JSON, and **the table body is a doubly escaped JSON string**, so it has to be parsed twice
- Chinese is stored as `\uXXXX` escapes

**The provenance of the keys is proven down to byte offsets**: these two strings are hard-coded in the string-literal heap of `global-metadata.dat`
(`global-metadata.dat` itself is **not encrypted**, so plain `strings` is enough — no need to decompile `libil2cpp.so`).

| Key fragment | Offset | Adjacent context |
|---|---|---|
| `@_#*&Reverse2806` | `0x49B6A` | immediately after the string `LuaClient.cs` |
| `!_#@2022_Skyfly)` | `0x406CF` | among a group of HTTP header literals |

The first context shows directly that this key pair belongs to the **Lua system** — which also explains why **the same key pair decrypts both `datacfg_*` and `luabytes/*`**. The metadata holds 16 characters; the spaces that pad it out to 32 bytes are added in code.

### 2. `bundles/*.dat` — header junk + UnityFS

- In front of the real content there are **1–8 bytes of junk**, after which comes a standard `UnityFS` header (Unity 2022.3.62f2, LZ4HC)
- The skip length can be computed directly from the **file name**:

  ```
  key  = sum(ord(c) for c in <file name up to the first dot>)
  key += 4 if key is odd else 2
  skip = key % 256 % 8 + 1          # ∈ [1, 8]
  ```

- **Measured over the full set: 6,249 / 6,249 = 100% hits**, and the distribution of skip lengths across 1–8 matches `%8+1` exactly
- ⚠️ **A practical trap**: many Unity parsing libraries do **not** raise an error on header junk — they silently return 0 objects.
  Always assert "magic is aligned / object count > 0" in your pipeline, or bundles that do have content get misread as empty

### 3. `luabytes/*.dat` — cyclic XOR + gzip

```
Skip 48 bytes
→ loop: read varint tag_len → tag → 4-byte little-endian length → script
→ script[i] ^= tag[i % len(tag)]      ← the key is the name segment each record carries with it, so it decrypts itself
→ gzip decompress → LuaJIT bytecode
```

This yields **19,835 `.luao` files**. **Bonus**: the Lua config modules gave back the **set of column names of 2,081 tables**
(→ `reference/表字段名.json`).

> ⚠️ **That file provides a *set* of column names, not their *order*.** The recovery script only scans
> string constants in the bytecode; it never parses Lua's `fields` array, so it cannot tell which name
> belongs to which column. Measured counter-examples: `character.nameEng` is listed 11th but the value
> "Druvis III" is actually in column 24; `battle.noAutoFight` is listed 12th, yet that column holds
> `''` / `'24'` / `'25|24'` — not a boolean.
> **The speaker and audio columns were pinned by a hand-verified column-position table in
> `scripts/build_review.py`, not by this file.**
> Re-check with `python scripts/audit_schema_order.py` (exit code 1 means misalignment was found).

---

### 4. Three layout changes since 4.0.0 (measured 2026-12)

| Change | 3.9.0 | 4.0.0 |
|---|---|---|
| Where the config tables are | device `ResLib/Android/configs/datacfg_*.dat`, 90 MB | only **75 KB** on the device (30 `partygame_*` delta tables); the complete **93 MB sits in `base.apk` under `assets/Android/configs/`** |
| Bundle naming | name-derived junk-prefix format | **`md5(abName) + ".dat"`**, e.g. `configs/story` -> `cb7baaa1e176dd91dbb5aff21abcb7b0.dat` |
| Where the performance scripts are | scattered over `bundles/` (6,249 files), found by scanning | all in the single `configs/story` bundle: 2,421 `json_story_step_*` + 2,421 `json_story_group_*` |

The mapping is directly verifiable: `hashlib.md5(abName.encode()).hexdigest() + ".dat"` is the file name.

`luabytes/` in 4.0.0 mixes two kinds of content: half is the container format (cyclic XOR + gzip -> LuaJIT
bytecode), the other half is **AES-encrypted DLLs** (same key pair, same 48-byte skip, plaintext starts with `MZ`).
`scripts/decrypt_luabytes.py` handles the former, `scripts/decrypt_configs.py` the latter.

---

## 5. How speakers were identified

The game has two kinds of lines where "you cannot tell who is speaking", and they are handled differently.

### `{roleName}` — the game binds these itself, all resolved (1,062 lines)

The `hero_story_plot_group` table stores the information for a character's personal story group, and **the field is literally named `roleName`**;
its values are `讣告人` / `玛蒂尔达` / `百夫长` / `柏林以东` / `洋葱头` / `葛天` / `小春雀儿` / `莫莉德尔`
(The Obituary / Matilda / Centurion / Berlin / Onion / Getian / Little Sparrow / Maureen),
all of which match entries in the `character` table. In the decompiled Lua module `NecrologistStoryHelper` you can also see
`string.gsub` replacing `roleName` with the name from the story group config.

So `{roleName}` = **the protagonist of that character's personal story**. There is also 1 occurrence of `小{roleName}`, a
**young-form** marker that ships with the game, appearing in a flashback passage of Matilda's story.

### `？？？` — the tables really have no name, but the audio column leaks the voice ID

The audio column of a story line points at a Wwise event name, and the event name carries the game's own voice character ID:

| Scope | Lines | Voice character | Audio event |
|---|---|---|---|
| Main story | 1,340 | `guide507801` | `play_guide507801_systemvoc_*` |
| The Three Doors | 127 | `guide507807` | `play_guide507807_mishivoc_*` |

**Verified: this is the narration of "the Path" narrative layer** — the game never gives it a name, and the community calls it "the Path's narrator".
Huiji Wiki's line-by-line transcription of the Path is likewise marked `？？？` and matches the local text line for line; after searching all 2,005 tables,
`5078` turns up only in these two audio prefixes. **It is narration, not a character, and should not be counted towards character relationships.**

See → [`reference/小径旁白考证.md`](reference/小径旁白考证.md)

The naming rule was cross-checked against the `guide_step` table (`guide3023` ↔ character 3023, Sonetto);
but that namespace is not uniform, so the relationship between the two IDs cannot be determined. **All 1,340 lines of the main story are the same voice**,
so it only has to be decided once rather than inferred scene by scene. Who exactly it is, and which period each of the two forms corresponds to, **is not inferred**:
that is left for manual review, and the checklist is in `review/`.

---

## 6. Multilingual text

### Performance scripts (`story/剧情脚本.jsonl`)

Measured coverage of the multilingual slots on line records is as follows. **Slots whose content is identical to the Chinese were excluded from the counts** —
in some scripts an empty slot is filled back with the original Chinese, so counting by "non-empty" alone would inflate the numbers.

| Language | Lines | Share of all lines |
|---|---|---|
| Simplified Chinese | 152,078 | 99.99% |
| **Japanese** | **8,848** | **6.19%** |
| English | 6,249 | 4.35% |
| Korean | 3,738 | 2.62% |
| Traditional Chinese | 3,563 | 2.49% |

> **The Chinese client contains Japanese story text, and there is more of it than English.** This does not match the common claim that the Chinese client has "only a handful of English lines".
> Note also: this table counts **performance scripts** only; English text on the config-table side is covered in the next table.

### English embedded in the config tables (4,772 lines)

| Table | Lines | Content | Example |
|---|---|---|---|
| `character_voice` | 4,360 | English for character voice lines | `I am Druvis III. It's my pleasure to meet you.` |
| `character_shop_voice` | 27 | Shop voice lines | `Welcome! Don't worry...` |
| `instruction_level` | 19 | Level tutorials | `Sometimes, our afflatus will be suppressed...` |
| `actvity204_voice` | 9 | Event voice lines | `Oh, please don't forget to check on these supplies...` |
| `story_pictxt` | 48 | **Story narration** | `Rayashki is like a sparkling gem embedded into the permafrost.` |
| `copost_npc_text` | 6 | NPC text | `What would you like to hear today?` |
| The other 18 tables | 101 | Titles | English names of episodes / scenes / CGs |

### What has no multilingual text

- **Main story and character story dialogue**: complete in Chinese; the other languages cover only the subset above
- `language_prefab` (7,541 entries) holds only `[key, Chinese]`
- Character profile bodies (`character_data`) have only a few English titles

The Chinese client and the global client are **two separate clients**. Only `com.shenlan.m.reverse1999` is installed on the device;
the global client `com.bluepoch.m.en.reverse1999` is not installed. **More complete English story text requires installing the global client** (about 2 GB),
which the same set of scripts can extract.

---

## 7. Live2D and audio

### Live2D (`_media/live2d/`)
- **199 character directories**, including multi-form variants (such as `300902_sufubi` / `300903_sufubi`)
- `*.moc3`: the model itself (magic number check passes)
- `motions/*.json`: motion curves (`MotionName` / `ParameterCurves` / `MotionLength`)
- `*.png`: textures (mostly 2048×2048); some characters also have `*.anim` (Unity AnimationClip)

Extraction notes: the moc3 sits in the `_bytes` field of a MonoBehaviour — call `get_raw_data()` and search for the `MOC3` signature to locate it;
Texture2D and AnimationClip are exported directly.

### Audio (`_media/audios_Android/`)
- Wwise format (`.bnk` containers + `.wem` audio), 3,632 files / 1.48 GB in total
- **Not decoded**. For a listenable format, convert with `vgmstream`, or foobar2000 plus the vgmstream plugin
- This repository **does not include audio**; the audio column of each story line is kept in the jsonl files, so any specific voice line can be traced back on demand

---

## 8. Reproduction steps

```powershell
# 0. Inputs (three places since 4.0.0; see the last subsection of section 4)
#    config tables: datacfg_*.dat inside base.apk at assets/Android/configs (93 MB, complete)
#    Lua: luabytes/*.dat on the device (127 MB / 24 files)
#    story scripts: the bundle named md5("configs/story") + ".dat" (17 MB)
adb devices
adb pull /sdcard/Android/data/com.shenlan.m.reverse1999/files/ResLib/Android/luabytes <local>/luabytes
adb pull /sdcard/Android/data/com.shenlan.m.reverse1999/files/ResLib/Android/bundles/cb7baaa1e176dd91dbb5aff21abcb7b0.dat <local>/bundles
adb pull /data/app/.../base.apk <local>/base.apk     # real path: pm path com.shenlan.m.reverse1999

python scripts/decrypt_configs.py        # AES-256-CBC decryption (datacfg_*.dat -> decrypted_configs/)
python scripts/split_tables.py           # split tables (2005 tables, reads decrypted_configs/)
python scripts/decrypt_luabytes.py       # luabytes/*.dat -> lua_full/*.luao (cyclic XOR + gzip)
python scripts/recover_schemas.py        # recover field names from Lua (2081 tables)
python scripts/build_review.py           # speaker resolution + scene scripts + pending-review list + story text
python scripts/build_stats.py            # speaker mapping table + per-character line stats + per-character lines
python scripts/build_story_report.py     # story and character relationships
python scripts/build_relationships.py    # relationship co-occurrence (verified speakers only)
python scripts/build_story_scripts.py    # dig the performance scripts out of the bundles (152,086 lines)
python scripts/build_lang_subsets.py     # per-language story subsets
python scripts/find_english.py           # English embedded in the config tables
python scripts/export_live2d_full.py     # Live2D (requires UnityPy)
python scripts/build_assets.py           # chart assets for this README + recompute 表索引.tsv
```

Dependencies are pinned in `requirements.txt` (`pycryptodome`, `lz4`, `UnityPy`, `Pillow`):

```bash
pip install -r requirements.txt
```

**No path is hard-coded.** `build_story_scripts.py` / `export_live2d_full.py` /
`recover_schemas.py` / `scan_bundle_text.py` all resolve their directories through
`scripts/_paths.py`, and every one of them can be overridden with an environment variable.
The defaults keep the big, re-derivable inputs in `_stage/` and `_media/` inside the checkout
(both git-ignored):

| Variable | Default | Contents |
|---|---|---|
| `REV1999_ROOT` | repo root | base for every relative path |
| `REV1999_STAGE` | `_stage/` | extracted intermediate data |
| `REV1999_MEDIA` | `_media/` | Live2D, audio and other media output |
| `REV1999_STORY_RAW` | `_stage/story_raw` | story TextAssets pulled out of the bundles |
| `REV1999_BUNDLES_RAW` | `_stage/bundles_raw` | junk-prefixed `bundles/*.dat` |
| `REV1999_LUA_FULL` | `_stage/lua_full` | decrypted LuaJIT bytecode |

Running the first four in order is enough to produce every text artifact. `build_review.py` is the main pipeline; it rewrites
the story text under `story/` and the checklists under `review/`.

Self-check (the same command CI runs): `python scripts/validate_repo.py --strict` — it verifies
encoding, line endings, JSON / JSONL / TSV structure, Markdown links and script syntax.

> **Column positions were checked table by table**: in an early draft, the body column of 7 tables pointed at the wrong column
> (`tip_dialog`, `bbs_main`, `v2a4_warmup_dialog`, `activity130/131_dialog`,
> `fairyland_puzzle_talk`, `hero_story_dispatch_talk`), and the scene column of `dialog_step`
> was taken as the row number, so the lines of those tables were dropped wholesale and their scenes could not be grouped.
> They have now been re-verified against the criteria "most Chinese body text, scene keys repeat", and the corpus was restored from 17,825 lines to 19,936 lines.

> **Lossless table splitting re-verified**: spot-checking the three tables `character_data` / `character_voice` / `skill_effect`,
> `tables/` matches the decrypted source **exactly on all three of row count, column count and Chinese character count**.

---

## 9. Notes

- **Personal research and story analysis only.** The game text is © Bluepoch Co., Ltd.; this repository claims no rights over it and grants none to redistribute it. See [DATA-LICENSE.md](DATA-LICENSE.md).
- Speaker coverage is documented in `IDENTITY_NOTES.md`. `{roleName}` is resolved from the game's own data;
  `？？？` **is not inferred**, and only the voice character ID the game uses is recorded.
- **Branch lines** produced by player choices are all kept in their original positions, with no merging or deduplication — they are part of the story structure.
- This repository contains no original game assets (`bundles/` 12 GB, `luabytes/`, `dump/`, audio);
  those directories are excluded through `.gitignore` and can be pulled from the device again.
- Early intermediate artifacts built on heuristic speaker assignment are **not trustworthy** and have been removed from this repository; only the reproducible scripts remain.
---

## 10. License and citation

| Content | License | Notes |
|---|---|---|
| `scripts/` (code) | **MIT** | use it, change it, redistribute it |
| Curated work (`reference/`, `review/`, language alignment, table index, lore categories) | **CC BY-NC 4.0** | reuse with attribution, no commercial use |
| Game text (`story/`, `tables/`, `考据/`) | **not ours to license** | © Bluepoch Co., Ltd. |

Citation:

```text
iaoz92. Reverse: 1999 Story Text Archive (Chinese client 4.0.0). 2026.
https://github.com/iaoz92/rev1999
```

`CITATION.cff` is in place, so GitHub's “Cite this repository” button exports BibTeX / APA directly.
Full terms are in [`DATA-LICENSE.md`](DATA-LICENSE.md); takedown requests follow section 4 of that file.

---

## 11. Known gaps

**In the data** (deliberately left blank, not overlooked):

- `？？？` — 1,340 lines in the main story and 127 in the Third Door. Verified to be the “Path” narrative voice; the game never names it, so **nothing is inferred**.
- Lines with no audio track to trace back — U002 (4 lines) and U003 (21 lines) can only be judged from context, so they stay blank.
  Both live in `review/待判定_回填表.tsv`, which is the only open item left.
- Column names exist as a **set** with no **order** (`reference/表字段名.json`); see the counter-examples in section 4.
- English is incomplete — the Chinese client ships 6,249 English performance lines plus 4,772 English lines in the config tables. More needs the international client.
- Audio is not decoded — the 3,632 Wwise files stay on the device and are not part of this repository.
- The story corpus uses only 24 of the 2,005 config tables; roughly 4 million more Chinese characters remain unprocessed (see `本地素材盘点.md`).

**In the pipeline** (the two things most likely to trip up someone reproducing this):

- **Version sensitivity**: everything is pinned to 4.0.0. Any major update can change table schemas, encryption offsets and asset layout.
  The 3.9.0 to 4.0.0 step already changed the bundle naming, moved the full config tables into the APK, and repacked the story bundle; see the last subsection of section 4.
- **Column positions are hand-verified** (`scripts/build_review.py`) rather than recovered from the Lua field order, so every new version needs that check again.

---

## 12. Updating to a new version

```bash
# 1. pull the new client data
adb pull /sdcard/Android/data/com.shenlan.m.reverse1999/files/ResLib/Android/configs <local>/configs

# 2. decrypt and split, then diff the index (new/removed tables, changed row and column counts)
python scripts/split_tables.py
git diff --stat 表索引.tsv

# 3. re-verify column positions — the step that breaks first
python scripts/recover_schemas.py
python scripts/audit_schema_order.py      # exit code 1 means an offset is wrong

# 4. rebuild the text artifacts in order
python scripts/build_review.py            # main pipeline: speakers, scene scripts, review list, story body
python scripts/build_stats.py
python scripts/build_story_report.py
python scripts/build_relationships.py
python scripts/build_story_scripts.py
python scripts/build_lang_subsets.py
python scripts/find_english.py
python scripts/build_assets.py

# 5. self-check before committing
python scripts/validate_repo.py --strict
```

If the `bundles/` layout changed too (the performance scripts live inside a bundle), the slot indices in
`build_story_scripts.py` (`[11]` speaker, `[15]` text) need re-verification; run `scan_bundle_text.py` first to
confirm which bundle still carries the text.

Finish by updating the version in the header, the numbers in the data overview and the `assets/` charts.

> In one line: a version bump rarely breaks the decryption (all three chains are stable). It breaks the **column positions** and the **script slot indices**.

