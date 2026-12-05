<p align="center">
<a href="README.md">简体中文</a> · <b>English</b>
</p>

> **Status** Chinese client **4.0.0** (versionCode 170, extracted 2026-12-05; 3.9.0 archive tagged `v3.9.0`; update workflow in [section 9](https://www.google.com/search?q=%239-updating-to-a-new-version)).
> **License** Code MIT, curated work CC BY-NC 4.0, game text © Bluepoch Co., Ltd. — see [DATA-LICENSE.md](DATA-LICENSE.md).

# Reverse: 1999 · Story Text Archive (Chinese Client 4.0.0)

<div align="center">
<picture>
<source media="(prefers-color-scheme: dark)" srcset="assets/hero-en-dark.svg">
<img alt="Reverse: 1999 story text extraction results — 152,086 performance lines / 2,402 scripts / 2,005 config tables / 1,790 speakers" src="assets/hero-en.svg" width="880">
</picture>

<img alt="Version 4.0.0" src="https://img.shields.io/badge/GAME-4.0.0-D9A441?style=flat-square&labelColor=191713">
<img alt="152,086 performance lines" src="https://img.shields.io/badge/LINES-152%2C086-D9A441?style=flat-square&labelColor=191713">
<img alt="2,402 scripts" src="https://img.shields.io/badge/SCRIPTS-2%2C402-D9A441?style=flat-square&labelColor=191713">
<img alt="2,005 config tables" src="https://img.shields.io/badge/TABLES-2%2C005-D9A441?style=flat-square&labelColor=191713">
<img alt="All 3 encryption chains cracked" src="https://img.shields.io/badge/ENCRYPTION-3%2F3%20CRACKED-D9A441?style=flat-square&labelColor=191713">
</div>

Extracted locally from the Chinese Android client (`com.shenlan.m.reverse1999`) over `adb`, with all three obfuscation/encryption layers cracked and reproduced by scripts. The single goal is **complete, verifiable story text for storyline and character-relationship analysis**.

> **For personal research and story analysis only.** No original game binaries are stored here; all game text remains © Bluepoch Co., Ltd.

## 1. Data at a Glance

| Category | Content | Count | 
| ----- | ----- | ----- | 
| **Story** | Performance script lines (outside config tables) | **152,086** (73,348 dialogue / 78,738 narration) | 
|  | Performance scripts / config-table dialogue | 2,402 / 19,936 lines (4,597 scenes) | 
| **Multilingual** | Japanese / English / Korean / Traditional Chinese | 8,848 / 6,249 / 3,738 / 3,563 | 
|  | English embedded in config tables | 4,772 lines | 
| **Config tables** | Tables / rows / Chinese chars / schema dictionary | 2,005 / 455,758 / 4,655,538 / 2,081 tables | 
| **Characters** | Distinct speakers (playable) | 1,790 (125) | 
| **Lore** | Profiles, world docs, voice lines, items, etc. | 9 files / 4.2 MB | 
| **Version span** | Versions tagged in script titles | 1.1 – 4.1 (30 versions) | 

Counting rules live in `scripts/build_assets.py`, which regenerates `facts.json` and all charts.

## 2. Charts

### Speaker Composition

Sorted by line count. The game's character table covers only part of the cast; the rest are one-off NPCs and generic labels.

<div align="center">
<picture>
<source media="(prefers-color-scheme: dark)" srcset="assets/chart-speakers-en-dark.svg">
<img alt="Speaker type distribution" src="assets/chart-speakers-en.svg" width="880">
</picture>
</div>

### Top 18 by Line Count

The hatched bar is "the Path" narrative-layer voice — narration, not a character (see [section 5](https://www.google.com/search?q=%235-speakers--multilingual-text)).

<div align="center">
<picture>
<source media="(prefers-color-scheme: dark)" srcset="assets/chart-characters-en-dark.svg">
<img alt="Top 18 characters by line count" src="assets/chart-characters-en.svg" width="880">
</picture>
</div>

### Multilingual Coverage

In the Chinese client, Japanese performance lines outnumber English (excluding fallback slots identical to Simplified Chinese).

<div align="center">
<picture>
<source media="(prefers-color-scheme: dark)" srcset="assets/chart-langs-en-dark.svg">
<img alt="Multilingual coverage" src="assets/chart-langs-en.svg" width="880">
</picture>
</div>

### Version Timeline

Grouped by the `【X.Y】` version tag in script titles.

<div align="center">
<picture>
<source media="(prefers-color-scheme: dark)" srcset="assets/chart-timeline-en-dark.svg">
<img alt="Version timeline" src="assets/chart-timeline-en.svg" width="880">
</picture>
</div>

## 3. File Map

```
rev1999/
├─ README.md / README.en.md      Chinese and English entry pages
├─ 解密原理与密钥来源.md          ★ Full offsets, key provenance, and verification tables
├─ 角色时间线.csv                ★ One row per character appearance in a script (chronological)
├─ 角色总表.csv                  ★ Per-character summary (lines, scripts, main/event split)
├─ 角色台词统计.md / 剧情与人物关系.md
├─ IDENTITY_NOTES.md             Verified speaker conclusions and open items
├─ 本地素材盘点.md               Inventory of remaining config tables for lore research
├─ 表索引.tsv                    2,005 tables: rows / columns / CJK chars / serialized size
├─ assets/                       SVG charts (zh/en × light/dark) + social-preview.png
├─ 考据/                         Non-story lore (9 files / 4.2 MB: 1,507 profiles, 7,351 voice lines,
│                                346 world docs, 747 event prose, 1,371 sign-in trivia, 839 items,
│                                386 letters, 335 outfits, 601 roguelike curios)
├─ story/
│  ├─ 剧情脚本全文.txt / 剧情脚本.jsonl   ★ Performance scripts (2,402 scripts / 152,086 lines, 5 langs + voice ID)
│  ├─ {日文,英文,韩文,繁体中文}剧情脚本.jsonl
│  ├─ 剧情全文.txt / 对话数据.jsonl       Config-table scripts and structured dialogue (with choice branches)
│  └─ 分角色台词.txt / 英文文本.jsonl
├─ reference/
│  ├─ column_positions.json      ★ Hand-verified column indices for dialogue tables
│  ├─ 表字段名.json              Column-name sets for 2,081 tables (unordered)
│  ├─ 说话人对应表.tsv / 说话人判定.tsv / 角色名录.tsv / 小径旁白考证.md
│  └─ appearance & line stats / co-occurrence / episode & chapter maps / Path docs & English sources
├─ review/                       ★ Manual review queue (待判定_回填表.tsv / scene scripts / line list / evidence)
├─ scripts/                      End-to-end extraction and validation scripts
└─ tables/                       2,005 standalone UTF-8 JSON config tables

```

Raw binaries and large media are excluded via `.gitignore`: `bundles/`, `luabytes/`, `raw_configs/`, `dump/`, audio, and Live2D default to `_stage/` and `_media/`.

## 4. Decryption & 4.0.0 Layout

All three chains are cracked locally. Full byte offsets, test tables, and community-tool comparisons live in [解密原理与密钥来源.md](https://www.google.com/search?q=%E8%A7%A3%E5%AF%86%E5%8E%9F%E7%90%86%E4%B8%8E%E5%AF%86%E9%92%A5%E6%9D%A5%E6%BA%90.md).

| Resource | Method | Header Skip | 
| ----- | ----- | ----- | 
| `configs/datacfg_*.dat` | **AES-256-CBC** (inner table bodies require a second `json.loads`) | 48-byte signature | 
| `bundles/*.dat` | Unencrypted; junk prefix + standard `UnityFS` (LZ4HC) | 1–8 bytes | 
| `luabytes/*.dat` | Custom container + **cyclic XOR by tag** + gzip → `.luao` | 48-byte signature | 
| `metainfo` / `resinfo` / `allmanifest.dat` | Unencrypted gzip | 0 bytes | 

* **Key provenance**: The AES key is a 16-character string right-padded with 16 ASCII spaces (32 bytes total), paired with a 16-byte IV. Both literals sit unencrypted in the `global-metadata.dat` string heap; exact values and offsets are documented in [解密原理与密钥来源.md](https://www.google.com/search?q=%E8%A7%A3%E5%AF%86%E5%8E%9F%E7%90%86%E4%B8%8E%E5%AF%86%E9%92%A5%E6%9D%A5%E6%BA%90.md).

* **UnityFS alignment**: The 3.9.0 filename skip formula matched 100% of 3.9.0 bundles (6,249/6,249), but 4.0.0 switched to hashed filenames. `scripts/unityfs.py` scans for the `UnityFS\0` magic at runtime so both generations work reliably. Always assert magic alignment because many Unity parsers silently return 0 objects on junk-prefixed input.

* **Column positions**: `reference/表字段名.json` is recovered by scanning Lua bytecode strings and contains **unordered sets**, not column indices. Speaker and audio columns rely on the hand-verified table in `reference/column_positions.json` (loaded and validated by `scripts/build_review.py`); run `python scripts/audit_schema_order.py` to check for drift.

### Layout Changes Since 4.0.0

| Area | 3.9.0 | 4.0.0 | 
| ----- | ----- | ----- | 
| Full config tables | Device `ResLib/Android/configs` (90 MB) | Device `ResLib` holds only a **75 KB** delta; full **93 MB is inside `base.apk` at `assets/Android/configs/`** | 
| Bundle naming | Formula-derivable names | **`md5(abName) + ".dat"`** (e.g., `configs/story` → `cb7baaa1e176dd91dbb5aff21abcb7b0.dat`) | 
| Performance scripts | Scattered across 6,249 bundles | Consolidated into one `configs/story` bundle (2,421 step + 2,421 group files) | 

In 4.0.0, `luabytes/` mixes two payloads: XOR+gzip containers (`scripts/decrypt_luabytes.py`) and AES-encrypted DLLs using the same key pair and 48-byte skip (`MZ` header, verifiable with `scripts/decrypt_configs.py`).

## 5. Speakers & Multilingual Text

* **`{roleName}` (1,062 lines, fully resolved)**: Bound by `hero_story_plot_group.roleName` to each character story's protagonist (plus 1 young-form `小{roleName}`).

* **`？？？` (no inference)**: 1,344 main-story lines (`guide507801`) and 127 Third Door lines (`guide507807`) are verified as "the Path" narrative-layer voice — unnamed in-game and excluded from character relationships. Two new 4.0.0 variants (`？？？_1`: 9 lines, `？？？_2`: 8 lines) are likewise left blank. Full evidence is in [IDENTITY_NOTES.md](https://www.google.com/search?q=IDENTITY_NOTES.md) and [reference/小径旁白考证.md](https://www.google.com/search?q=reference/%E5%B0%8F%E5%BE%84%E6%97%81%E7%99%BD%E8%80%83%E8%AF%81.md).

| Performance Script Language (`story/剧情脚本.jsonl`, excluding Chinese fallbacks) | Lines | Share | 
| ----- | ----- | ----- | 
| Simplified Chinese / **Japanese** / English / Korean / Traditional Chinese | 152,078 / **8,848** / 6,249 / 3,738 / 3,563 | 99.99% / **5.82%** / 4.11% / 2.46% / 2.34% | 

Config tables contain another **4,772** embedded English lines (chiefly `character_voice` with 4,360 and `story_pictxt` with 48) counted per entry; a row carrying several entries counts several times, 4,519 by row. The Chinese (`com.shenlan.m.reverse1999`) and global (`com.bluepoch.m.en.reverse1999`) clients are separate apps; fuller English story text requires running the same scripts against the global client.

## 6. Live2D & Audio

* **Live2D (`_media/live2d/`)**: 199 character directories with `.moc3` models (extracted via `MOC3` signature inside MonoBehaviour `_bytes`), `motions/*.json`, `.png` textures, and select `.anim` clips.

* **Audio (`_media/audios_Android/`)**: 2.5 GB of Wwise `.bnk`/`.wem` files on device (`ResLib/Android/audios/`), left undecoded and excluded from the repo. Convert with `vgmstream` if needed; voice event IDs are preserved in the JSONL lines for lookup.

## 7. Reproduction

Install dependencies from `requirements.txt` (`pycryptodome`, `lz4`, `UnityPy`, `Pillow`) and run in order:

```
pip install -r requirements.txt

# 0. Pull 4.0.0 inputs: assets/Android/configs/ from base.apk (93 MB), luabytes/, and configs/story bundle
adb pull /sdcard/Android/data/com.shenlan.m.reverse1999/files/ResLib/Android/luabytes _stage/luabytes
adb pull /sdcard/Android/data/com.shenlan.m.reverse1999/files/ResLib/Android/bundles/cb7baaa1e176dd91dbb5aff21abcb7b0.dat _stage/bundles_raw/bundles
adb pull "$(adb shell pm path com.shenlan.m.reverse1999 | cut -d: -f2)" _stage/base.apk

# 1. Decrypt and split
python scripts/decrypt_configs.py        # AES-256-CBC decrypt (datacfg_*.dat -> decrypted_configs/)
python scripts/split_tables.py           # Split into 2,005 JSON tables
python scripts/decrypt_luabytes.py       # luabytes/*.dat -> lua_full/*.luao
python scripts/recover_schemas.py        # Recover column-name sets (2,081 tables)

# 2. Build text corpora, stats, and charts
python scripts/build_review.py           # Main pipeline: speaker resolution, review queue, story text
python scripts/build_stats.py            # Speaker table, line stats, per-character lines
python scripts/build_story_report.py     # Story outline and character relationships
python scripts/build_relationships.py    # Co-occurrence graph (verified speakers only)
python scripts/build_story_scripts.py    # Extract performance scripts from configs/story (152,086 lines)
python scripts/build_lang_subsets.py     # Per-language JSONL subsets
python scripts/find_english.py           # Config-table embedded English
python scripts/export_live2d_full.py     # Live2D export (requires UnityPy)
python scripts/build_assets.py           # Regenerate facts.json, assets/*.svg, and 表索引.tsv

```

All paths resolve through `scripts/_paths.py` and can be overridden with environment variables (large artifacts default to `_stage/` and `_media/`):

| Variable | Default | Contents | 
| ----- | ----- | ----- | 
| `REV1999_ROOT` | repo root | Base directory for relative paths | 
| `REV1999_STAGE` / `REV1999_MEDIA` | `_stage/` / `_media/` | Intermediate data / Live2D and audio | 
| `REV1999_STORY_RAW` / `REV1999_BUNDLES_RAW` | `_stage/story_raw` / `_stage/bundles_raw` | Extracted story TextAssets / raw bundles | 
| `REV1999_LUA_FULL` | `_stage/lua_full` | Decrypted `.luao` bytecode | 

Validation: `python scripts/validate_repo.py --strict` (encoding, LF endings, JSON/JSONL/TSV, links, syntax) and `python -m unittest discover -s tests` (31 stdlib tests, `pytest`-compatible).
On Windows, Python text mode writes CRLF artifacts that clash with `.gitattributes`; run `python scripts/normalize_lineendings.py` before committing.


## 8. Known Gaps & Notes

* **Intentional blanks**: `？？？` narration (1,344 main story + 127 Third Door + 17 new in 4.0.0) and lines without traceable audio (62 main story, 22 character story) remain open in `review/待判定_回填表.tsv` with no unsupported inference.

* **Branch fidelity**: Choice-driven dialogue branches are kept in playback order without merging or deduplication.

* **Unprocessed scope**: Story extraction uses 24 of 2,005 tables (\~4M remaining CJK chars inventoried in [本地素材盘点.md](https://www.google.com/search?q=%E6%9C%AC%E5%9C%B0%E7%B4%A0%E6%9D%90%E7%9B%98%E7%82%B9.md)); the 12 AES-encrypted DLLs in `luabytes/` are not individually unpacked.

* **Version sensitivity**: Major updates rarely change the three decryption chains, but frequently shift column positions (`reference/column_positions.json`) or performance-script slot indices (`[11]` speaker, `[15]` line).

## 9. Updating to a New Version

```
# 1. Check whether device ResLib/Android/configs has full tables or only a delta (if ~KB, extract assets/Android/configs from base.apk)
python scripts/decrypt_configs.py && python scripts/split_tables.py
git diff --stat 表索引.tsv

# 2. Refresh schema dictionary and verify column positions (watch roleName resolution count in build_review.py)
python scripts/decrypt_luabytes.py && python scripts/recover_schemas.py
python scripts/audit_schema_order.py

# 3. Rebuild corpora, stats, and charts, then run strict validation
python scripts/build_review.py && python scripts/build_stats.py
python scripts/build_story_report.py && python scripts/build_relationships.py
python scripts/build_story_scripts.py && python scripts/build_lang_subsets.py
python scripts/find_english.py && python scripts/build_assets.py
python scripts/validate_repo.py --strict

```

If bundle layout changes, decompress `allmanifest.dat` (gzip → JSON) to find `abName` and locate the file directly via `md5(abName) + ".dat"`, falling back to `scan_bundle_text.py` if needed.

## 10. License & Citation

| Content | License | Notes | 
| ----- | ----- | ----- | 
| `scripts/` (code) | **MIT** | Use, modify, and redistribute freely | 
| Curated work (`reference/`, `review/`, indices, categories) | **CC BY-NC 4.0** | Attribution required, non-commercial | 
| Game text (`story/`, `tables/`, `考据/`) | **Not ours to license** | © Bluepoch Co., Ltd. | 

```
iaoz92. Reverse: 1999 Story Text Archive (Chinese client 4.0.0). 2026.
https://github.com/iaoz92/rev1999

```

`CITATION.cff` enables one-click BibTeX / APA export on GitHub; full terms and takedown procedures are in [`DATA-LICENSE.md`](DATA-LICENSE.md).