<p align="center">
  <b>简体中文</b> · <a href="README.en.md">English</a>
</p>

> **状态**　国服 **4.0.0**（versionCode 170，2026-12-05 提取；3.9.0 归档见标签 `v3.9.0`；新版本复跑见[第九节](#九更新到新版本)）。
> **授权**　代码 MIT，整理成果 CC BY-NC 4.0，游戏原文版权归 Bluepoch Co., Ltd.，详见 [DATA-LICENSE.md](DATA-LICENSE.md)。

# 重返未来：1999 · 剧情文本档案（国服 4.0.0）

<div align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg">
  <img alt="重返未来：1999 剧情文本提取成果 —— 152,086 条演出台词 / 2,402 个剧本 / 2,005 张配置表 / 1,790 个说话人" src="assets/hero.svg" width="880">
</picture>

<br>

<img alt="版本 4.0.0" src="https://img.shields.io/badge/GAME-4.0.0-D9A441?style=flat-square&labelColor=191713">
<img alt="演出台词 152,086 条" src="https://img.shields.io/badge/LINES-152%2C086-D9A441?style=flat-square&labelColor=191713">
<img alt="剧本 2,402 个" src="https://img.shields.io/badge/SCRIPTS-2%2C402-D9A441?style=flat-square&labelColor=191713">
<img alt="配置表 2,005 张" src="https://img.shields.io/badge/TABLES-2%2C005-D9A441?style=flat-square&labelColor=191713">
<img alt="加密链 3 条全部破解" src="https://img.shields.io/badge/ENCRYPTION-3%2F3%20CRACKED-D9A441?style=flat-square&labelColor=191713">
</div>

从 Android 设备经 `adb` 拉取国服客户端（`com.shenlan.m.reverse1999`）资源，在本地完成全部三层解密与脚本化提取。目标只有一个：**完整取出剧情文本，用于梳理剧情线与人物关系**。

> **仅限个人研究与剧情分析。** 本仓库不含任何游戏原始二进制资源，原文版权归 Bluepoch Co., Ltd. 所有。

## 一、数据速览

| 类别 | 内容 | 数量 |
|---|---|---|
| **剧情** | 演出脚本台词（配置表之外的正文） | **152,086 条**（对白 73,348 / 旁白 78,738） |
| | 演出剧本 / 配置表侧对话 | 2,402 个 / 19,936 条（4,597 场景） |
| **多语言** | 日文 / 英文 / 韩文 / 繁体中文 | 8,848 / 6,249 / 3,738 / 3,563 |
| | 配置表内嵌英文 | 4,772 条 |
| **配置表** | 表 / 行 / 汉字 / 字段名字典 | 2,005 张 / 455,758 行 / 4,655,538 字 / 2,081 张 |
| **角色** | 去重说话人（含可玩角色） | 1,790 个（125 个） |
| **考据** | 角色档案 / 世界文献 / 语音台词等 | 9 份 / 4.2 MB |
| **版本跨度** | 按标题归类的版本 | 1.1 – 4.1，共 30 个 |

统计口径写在 `scripts/build_assets.py` 中，运行即可重算 `facts.json` 与全部图表。

## 二、图表

### 说话人构成
按台词条数排序；游戏角色表仅覆盖一部分，其余为一次性 NPC 与泛称。

<div align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/chart-speakers-dark.svg">
  <img alt="说话人类型分布" src="assets/chart-speakers.svg" width="880">
</picture>
</div>

### 台词量前 18 位
斜纹项为「小径」叙事层旁白，不是角色，见[第五节](#五说话人与多语言)。

<div align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/chart-characters-dark.svg">
  <img alt="台词量前 18 位角色" src="assets/chart-characters.svg" width="880">
</picture>
</div>

### 多语言覆盖
国服演出脚本中日文正文多于英文（已剔除回填中文的空槽位）。

<div align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/chart-langs-dark.svg">
  <img alt="多语言覆盖" src="assets/chart-langs.svg" width="880">
</picture>
</div>

### 版本轴
按剧本标题中的【X.Y】归类，展示各版本体量变化。

<div align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/chart-timeline-dark.svg">
  <img alt="版本轴" src="assets/chart-timeline.svg" width="880">
</picture>
</div>

## 三、文件导航

```text
rev1999/
├─ README.md / README.en.md      中英文主页
├─ 解密原理与密钥来源.md          ★ 三条加密链完整偏移、密钥定位与实测对照
├─ 角色时间线.csv                ★ 角色在每个剧本中的出场记录（含归类与时间序）
├─ 角色总表.csv                  ★ 角色维度汇总（台词数、剧本数、主线/活动分布）
├─ 角色台词统计.md / 剧情与人物关系.md
├─ IDENTITY_NOTES.md             说话人核实结论与不确定项
├─ 本地素材盘点.md               其余可考据配置表盘点
├─ 表索引.tsv                    2,005 张表的行数 / 列数 / 汉字数 / 体积
├─ assets/                       中英 × 深浅色 SVG 图表 + social-preview.png
├─ 考据/                         剧情外文本（9 份 / 4.2 MB：角色档案 1,507、语音台词 7,351、
│                                世界文献 346、活动散文 747、签到词条 1,371、道具志 839、
│                                信件 386、时装 335、肉鸽造物 601）
├─ story/
│  ├─ 剧情脚本全文.txt / 剧情脚本.jsonl   ★ 演出脚本（2,402 剧本 / 152,086 条，五语 + 配音号）
│  ├─ {日文,英文,韩文,繁体中文}剧情脚本.jsonl
│  ├─ 剧情全文.txt / 对话数据.jsonl       配置表侧剧本与结构化对话（含选项分支）
│  └─ 分角色台词.txt / 英文文本.jsonl
├─ reference/
│  ├─ column_positions.json      ★ 人工核定的对话表列位置配置
│  ├─ 表字段名.json              2,081 张表的列名集合（无顺序）
│  ├─ 说话人对应表.tsv / 说话人判定.tsv / 角色名录.tsv / 小径旁白考证.md
│  └─ 出场与台词统计 / 人物关系共现 / 剧集与章节对照 / 小径文档与英文来源表
├─ review/                       ★ 待人工判定（待判定_回填表.tsv / 场景脚本 / 逐行清单 / 解析依据）
├─ scripts/                      全流程提取与校验脚本
└─ tables/                       2,005 张独立 JSON 配置表（中文可读）
```

原始二进制与大体积媒体不入库（见 `.gitignore`）：`bundles/`、`luabytes/`、`raw_configs/`、`dump/`、音频与 Live2D 默认落在 `_stage/` 与 `_media/`。

## 四、解密与 4.0.0 布局

三条加密链均在本地解开，完整偏移、字节实测与社区实现对照见 [`解密原理与密钥来源.md`](解密原理与密钥来源.md)。

| 资源 | 方式 | 跳过头部 |
|---|---|---|
| `configs/datacfg_*.dat` | **AES-256-CBC**（解出后需二次 `json.loads`） | 48 字节签名块 |
| `bundles/*.dat` | 无加密，仅头部垃圾 + 标准 `UnityFS`（LZ4HC） | 1–8 字节 |
| `luabytes/*.dat` | 自定义容器 + **按 tag 循环异或** + gzip → `.luao` | 48 字节签名块 |
| `metainfo` / `resinfo` / `allmanifest.dat` | 无加密，仅 gzip | 0 字节 |

- **密钥结论**：配置表 AES 密钥为 16 字符字符串后补 16 个半角空格（共 32 字节），IV 为 16 字节；两个常量硬编码在未加密的 `global-metadata.dat` 字符串堆中，具体值与偏移见 [`解密原理与密钥来源.md`](解密原理与密钥来源.md)。
- **UnityFS 对齐**：3.9.0 的 bundle 跳过长度可由文件名公式 100% 推导；4.0.0 改名后公式失效，`scripts/unityfs.py` 运行时统一扫描 `UnityFS\0` 魔数定位，兼容两代格式。解析时须校验魔数对齐，避免解析库遇到垃圾头静默返回空对象。
- **列位置核定**：`reference/表字段名.json` 来自 Lua 字节码字符串扫描，只含列名集合、**不含顺序**。说话人与音频列以人工核定的 `reference/column_positions.json` 为准（由 `scripts/build_review.py` 读取并校验），可用 `python scripts/audit_schema_order.py` 复核。

### 4.0.0 布局变化（相对 3.9.0）

| 项 | 3.9.0 | 4.0.0 |
|---|---|---|
| 完整配置表 | 设备 `ResLib/Android/configs`（90 MB） | 设备 `ResLib` 仅剩 **75 KB** 增量；完整 **93 MB 在 `base.apk` 的 `assets/Android/configs/`** |
| bundle 命名 | 可推导跳过长度的文件名 | **`md5(abName) + ".dat"`**（例：`configs/story` → `cb7baaa1e176dd91dbb5aff21abcb7b0.dat`） |
| 演出脚本 | 散落在 6,249 个 bundle 中 | 全在 `configs/story` 单个 bundle（2,421 个 step + 2,421 个 group） |

4.0.0 的 `luabytes/` 混装了两类文件：容器格式交给 `scripts/decrypt_luabytes.py`，其余 AES 加密 DLL（同密钥、跳 48 字节、解出 `MZ` 头）可用 `scripts/decrypt_configs.py` 验证。

## 五、说话人与多语言

- **`{roleName}`（1,062 行，已全部解析）**：绑定 `hero_story_plot_group.roleName`，对应个人剧情主角（另含 1 处幼年形态 `小{roleName}`）。
- **`？？？`（不做推断）**：主线 1,344 行（`guide507801`）与第三扇门 127 行（`guide507807`）已考证为「小径」叙事层旁白，游戏未给名字，不计入人物关系；4.0.0 新增 `？？？_1`（9 行）与 `？？？_2`（8 行）同样留白。完整依据见 [`IDENTITY_NOTES.md`](IDENTITY_NOTES.md) 与 [`reference/小径旁白考证.md`](reference/小径旁白考证.md)。

| 演出脚本语言（`story/剧情脚本.jsonl`，已剔除中文回退） | 条数 | 占比 |
|---|---|---|
| 简体中文 / **日文** / 英文 / 韩文 / 繁体中文 | 152,078 / **8,848** / 6,249 / 3,738 / 3,563 | 99.99% / **5.82%** / 4.11% / 2.46% / 2.34% |

配置表侧另含 **4,772 条**内嵌英文（主要在 `character_voice` 4,360 条、`story_pictxt` 48 条等 24 张表）；按条目计，同一行拆成多条时分别计入，按行数是 4,519。国服（`com.shenlan.m.reverse1999`）与国际服（`com.bluepoch.m.en.reverse1999`）客户端独立，获取完整英文剧情需另用国际服跑同一套脚本。

## 六、Live2D 与音频

- **Live2D（`_media/live2d/`）**：199 个角色目录，含 `.moc3`（位于 MonoBehaviour `_bytes`，搜 `MOC3` 定位）、`motions/*.json`、贴图 `.png` 与部分 `.anim`。
- **音频（`_media/audios_Android/`）**：设备 `ResLib/Android/audios/` 共 2.5 GB Wwise 资源（`.bnk` / `.wem`），未解码也不入库；如需收听可用 `vgmstream` 转换，剧情行已保留音频事件号供回溯。

## 七、复现步骤

依赖见 `requirements.txt`（`pycryptodome`、`lz4`、`UnityPy`、`Pillow`），安装后按顺序执行：

```bash
pip install -r requirements.txt

# 0. 拉取 4.0.0 三处输入：base.apk 内 assets/Android/configs/（93 MB）、luabytes/、configs/story bundle
adb pull /sdcard/Android/data/com.shenlan.m.reverse1999/files/ResLib/Android/luabytes _stage/luabytes
adb pull /sdcard/Android/data/com.shenlan.m.reverse1999/files/ResLib/Android/bundles/cb7baaa1e176dd91dbb5aff21abcb7b0.dat _stage/bundles_raw/bundles
adb pull "$(adb shell pm path com.shenlan.m.reverse1999 | cut -d: -f2)" _stage/base.apk

# 1. 解密与拆表
python scripts/decrypt_configs.py        # AES-256-CBC 解密（datacfg_*.dat → decrypted_configs/）
python scripts/split_tables.py           # 拆出 2,005 张 JSON 表
python scripts/decrypt_luabytes.py       # luabytes/*.dat → lua_full/*.luao
python scripts/recover_schemas.py        # 恢复 2,081 张表的字段名集合

# 2. 生成文本、统计与图表
python scripts/build_review.py           # 主流程：说话人解析 + 场景脚本 + 待判定清单 + 剧情正文
python scripts/build_stats.py            # 说话人对应表 + 角色台词统计 + 分角色台词
python scripts/build_story_report.py     # 剧情与人物关系
python scripts/build_relationships.py    # 人物共现（仅用已核实说话人）
python scripts/build_story_scripts.py    # 提取 configs/story 演出脚本（152,086 条）
python scripts/build_lang_subsets.py     # 各语言子集
python scripts/find_english.py           # 配置表内嵌英文
python scripts/export_live2d_full.py     # Live2D（需 UnityPy）
python scripts/build_assets.py           # 生成 facts.json、assets/*.svg 与表索引.tsv
```

所有脚本统一通过 `scripts/_paths.py` 解析路径，可用环境变量覆盖，默认大文件落在 `_stage/` 与 `_media/`：

| 环境变量 | 默认值 | 用途 |
|---|---|---|
| `REV1999_ROOT` | 仓库根目录 | 相对路径基准 |
| `REV1999_STAGE` / `REV1999_MEDIA` | `_stage/` / `_media/` | 中间产物 / Live2D 与音频 |
| `REV1999_STORY_RAW` / `REV1999_BUNDLES_RAW` | `_stage/story_raw` / `_stage/bundles_raw` | 剧情 TextAsset / 原始 bundle |
| `REV1999_LUA_FULL` | `_stage/lua_full` | 解密后的 `.luao` 字节码 |

校验命令：`python scripts/validate_repo.py --strict`（编码、换行、JSON/JSONL/TSV、链接、语法），以及 `python -m unittest discover -s tests`（31 项纯标准库测试，兼容 `pytest`）。
Windows 下 Python 文本模式写出来的产物是 CRLF，跟 `.gitattributes` 冲突，提交前跑 `python scripts/normalize_lineendings.py` 统一成 LF。


## 八、已知缺口与注意事项

- **明确留白**：`？？？`（主线 1,344 行 + 第三扇门 127 行 + 4.0.0 新增 17 行）及无音轨可反查台词（主线 62 行、个人剧情 22 行）统一登记在 `review/待判定_回填表.tsv`，不做无依据猜测。
- **保留分支**：玩家选项产生的分支台词全部按原顺序保留，不做合并或去重。
- **未覆盖范围**：剧情语料只使用 2,005 张表中的 24 张，其余约 400 万字见 [`本地素材盘点.md`](本地素材盘点.md)；`luabytes/` 中 12 个加密 DLL 未逐个还原。
- **版本敏感点**：换大版本通常不会改三条加密链，最易失效的是 `reference/column_positions.json` 列位置与 `build_story_scripts.py` 的剧本槽位下标（`[11]` 说话人、`[15]` 台词）。

## 九、更新到新版本

```bash
# 1. 检查设备 ResLib/Android/configs 是完整表还是增量（几十 KB 则从 base.apk 解压 assets/Android/configs）
python scripts/decrypt_configs.py && python scripts/split_tables.py
git diff --stat 表索引.tsv

# 2. 刷新字段名并复核列位置（重点看 build_review.py 中 roleName 解析计数是否异常变动）
python scripts/decrypt_luabytes.py && python scripts/recover_schemas.py
python scripts/audit_schema_order.py

# 3. 重建文本、统计与图表，跑严格自检
python scripts/build_review.py && python scripts/build_stats.py
python scripts/build_story_report.py && python scripts/build_relationships.py
python scripts/build_story_scripts.py && python scripts/build_lang_subsets.py
python scripts/find_english.py && python scripts/build_assets.py
python scripts/validate_repo.py --strict
```

若 `bundles/` 布局变动，先解压 `allmanifest.dat`（gzip → JSON）查 `abName`，再按 `md5(abName) + ".dat"` 直接定位包文件，必要时用 `scan_bundle_text.py` 复核。

## 十、授权与引用

| 内容 | 授权 | 说明 |
|---|---|---|
| `scripts/` 代码 | **MIT** | 自由使用、修改与分发 |
| 整理与统计成果（`reference/`、`review/`、索引与分类） | **CC BY-NC 4.0** | 需署名，不可商用 |
| 游戏原文（`story/`、`tables/`、`考据/`） | **本仓库无权授权** | 著作权归 Bluepoch Co., Ltd. |

```text
iaoz92. 重返未来：1999 剧情文本档案（国服 4.0.0）. 2026.
https://github.com/iaoz92/rev1999
```

仓库已提供 `CITATION.cff` 支持直接导出 BibTeX / APA；完整声明与移除流程见 [`DATA-LICENSE.md`](DATA-LICENSE.md)。
