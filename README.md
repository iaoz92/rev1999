# 重返未来：1999 数据提取成果（国服 3.9.0）

从你自己的手机（Redmi 24122RKC7C / Android 16）通过 adb 直接提取并解密。
所有后续处理均在本地完成，**不再需要连接手机**。

- 游戏包名：`com.shenlan.m.reverse1999`（国服）
- 版本：3.9.0（versionCode 160）
- 提取日期：2026-09-11

---

## 一、成果一览

| 类别 | 内容 | 数量 |
|---|---|---|
| **文本** | 配置表（中文已可读） | 1,885 张 / 451 万汉字 / 454,485 行 |
| **剧情** | 对话记录（说话人已核实的部分直接写出） | 19,187 条 |
| | **剧情演出脚本**（从资源包挖出，配置表没有） | **142,869 条**（对白 68,292 + 旁白 74,570）|
| | 其中带**英文** | **6,262 条** |
| | 可读剧本 | `story/剧情全文.txt` + `story/剧情脚本全文.txt` |
| | 分角色台词 | `story/分角色台词.txt` |
| **角色** | 角色名录（id → 中文名） | 129 个 |
| | 出场统计 / 关系共现 | 93 角色 / 74 组 |
| **考据文本** | 角色档案 / 世界文献 / 语音台词等 | 9 份 / 3.8 MB |
| **说话人** | 脚本内出现的不同说话人 | 1,707 个 |
| **剧情结构** | 章节（中英对照） | 347 条 |
| | 剧集标题 | 3,818 条 |
| **小径内容** | 文档 / 对话 / 地图碎片 / 元素说明 | 63 / 219 / 408 / 676 |
| **音频** | Wwise `.bnk`/`.wem` | 3,632 个 / 1.48 GB |
| **Live2D** | 模型 moc3 | **199 个** |
| | 动作数据 / 贴图 | 5,113 / 935 |
| | 总体积 | 1.94 GB |

---

## 二、目录说明

```
rev1999/
├─ README.md                    本文件
├─ IDENTITY_NOTES.md            说话人与身份：核实结论 / 不确定项
├─ 角色台词统计.md               ★ 每个角色的台词数与场景数
├─ 剧情与人物关系.md             ★ 主线大纲 + 人物关系总结
├─ 本地素材盘点.md               ★ 还有哪些游戏文件可用于考据 / 文本分析
├─ 解密原理与密钥来源.md          ★ 三条加密链的完整偏移 + 密钥在游戏文件里的确切位置
├─ 角色时间线.csv                ★ 一行 = 一个角色在一个脚本中的出场（含归类与时间序）
├─ 角色总表.csv                  ★ 一行 = 一个角色（台词数、出场脚本数、主线/活动分布）
├─ 表索引.tsv                    1885 张表按中文字数排序
│
├─ 考据/                        ★ 剧情语料之外的文本（约 3.8 MB）
│   ├─ 角色档案.txt               1,462 条「藏品卡」形式的角色设定
│   ├─ 角色语音台词.txt           7,054 条，按 136 个角色分组
│   ├─ 世界文献.txt               320 篇报纸 / 广告 / 公告 / 书信
│   ├─ 活动散文与事件梗概.txt      747 条
│   ├─ 签到词条.txt               1,279 条世界观小知识
│   ├─ 道具志.txt                 782 件道具的用途与风味文本
│   ├─ 游戏内信件.txt             365 封
│   ├─ 时装描述.txt               317 套
│   └─ 肉鸽造物志.txt             601 件造物描述
│
├─ story/                       ★ 剧情正文
│   ├─ 剧情脚本全文.txt           ★ 完整演出脚本（2,266 个脚本 / 142,869 条，配置表没有）
│   ├─ 剧情脚本.jsonl             结构化脚本：说话人 + 中/繁/英/韩/日 五语 + 配音号
│   ├─ 英文剧情脚本.jsonl          6,262 条带英文的台词
│   ├─ 剧情全文.txt               配置表侧的可读剧本（按场景分组，含选项分支）
│   ├─ 对话数据.jsonl             配置表侧的结构化对话
│   ├─ 分角色台词.txt             每个角色的全部台词，按剧情顺序
│   └─ 英文文本.jsonl             配置表内嵌的英文正文
│
├─ reference/                   参考数据
│   ├─ 角色名录.tsv               角色 id → 中文名
│   ├─ 角色出场统计.tsv            各角色出场场景数 / 台词数
│   ├─ 角色台词统计.tsv            机器可读的台词统计
│   ├─ 人物关系共现.tsv            同场景出场（仅用已核实说话人）
│   ├─ 说话人对应表.tsv            ★ 每个说话人的类型 / 编号 / 依据 / 出现场景
│   ├─ 剧集列表.tsv               4,345 条剧集（标题 + 梗概）
│   ├─ 剧集标题多语言.tsv          3,818 条含多语言标题
│   ├─ 章节中英对照.tsv            347 条（如 夜色温柔 / Tender is the Night）
│   ├─ 小径文档.jsonl             小径文献全文 63 篇
│   ├─ 小径对话.tsv / 小径地图碎片.tsv / 小径元素说明.tsv
│   ├─ 表字段名.json              1,891 张表的真实列名（从 Lua 配置模块恢复）
│   └─ 英文文本来源表.tsv          英文正文出自哪些表
│
├─ review/                      ★ 待人工判定（只需回答 4 行）
│   ├─ 待判定_场景脚本.txt         99 个场景的完整脚本，按播放顺序，未删减重排
│   ├─ 待判定_逐行清单.tsv         1,492 行逐行表（含游戏语音角色）
│   ├─ 待判定_回填表.tsv           ★ 真正要填的：4 行
│   └─ 说话人解析依据.tsv          每个占位符的处理结果与证据
│
├─ tables/                      1885 张表，独立 JSON，中文可读
├─ raw_configs/                 解密后的原始 datacfg
├─ scripts/                     可复现脚本
├─ dump/                        逆向用的原始二进制
├─ tools/                       工具产物
└─ _archive/                    早期中间产物（说话人未核实的版本，保留追溯）
```

音频与 Live2D 存放于工作目录**之外**：`<媒体输出目录>\`

---

## 三、加密方案（已破解）

三层保护，互不相同。

### 1. `configs/datacfg_*.dat` — AES-256-CBC
- 跳过前 **48 字节**（RSA 签名）
- 密钥 `@_#*&Reverse2806                `（末尾 16 个空格）／IV `!_#@2022_Skyfly)`
- 解密后是 JSON，**表体为二次转义的 JSON 字符串**（需解析两次）
- 中文以 `\uXXXX` 转义存储

**密钥来源已实证**：密钥与 IV 明文硬编码在 `global-metadata.dat` 内
（`Skyfly`=项目代号，`2806`=立项日期）。社区工具之所以能直接给出，
是因为这类硬编码密钥对逆向者等于明文。

### 2. `bundles/*.dat` — 前缀垃圾 + UnityFS
- 真实内容前有 **1–8 字节垃圾**，之后是 `UnityFS`（Unity 2022.3.62f2）
- **必须搜 magic 定位**：按文件名推导长度的公式在部分文件上不成立
- **必须先剥离垃圾前缀再交给解析器**，否则 UnityPy 会静默返回 0 个对象
- 块压缩 LZ4HC；blocksInfo 未压缩

### 3. `luabytes/*.dat` — 异或 + gzip
- 跳过 48 字节签名 → varint tag + 长度 → 按 tag 循环异或 → gzip
- 解出 19,835 个 `.luao`（LuaJIT 字节码）

**额外收获**：从 Lua 配置模块恢复了 **1,891 张表的真实列名**（→ `reference/表字段名.json`，
如 `lua_chapter_map_element_dialog` 的 `speaker`/`content`/`audio`/`type`…），
这是判定说话人列、音频列的依据。

---

## 三·补、说话人是怎么定下来的

游戏里有两类"看不出是谁在说"的台词，处理方式不同：

### `{roleName}` — 游戏自己有绑定，已全部解析（1,062 行）

`hero_story_plot_group` 表里存角色个人剧情组的信息，**字段名就叫 `roleName`**，
取值是 `讣告人`／`玛蒂尔达`／`百夫长`／`柏林以东`／`洋葱头`／`葛天`／`小春雀儿`／`莫莉德尔`，
全部命中 `character` 角色表。反编译的 Lua 模块 `NecrologistStoryHelper` 里也能看到
用 `string.gsub` 把 `roleName` 换成剧情组配置中的名字。

即 `{roleName}` = **该角色个人剧情的主角**。另有 1 处 `小{roleName}`，是游戏自带的
**幼年形态**标注（"小"＋角色名），出现在玛蒂尔达剧情的回忆段落。

### `？？？` — 表里确实没名字，但音频列暴露了声音编号

剧情行的音频列指向 Wwise 事件名，事件名里带游戏自己的语音角色号：

| 范围 | 行数 | 语音角色 | 音频事件 |
|---|---|---|---|
| 主线剧情 | 1,340 | `guide507801` | `play_guide507801_systemvoc_*` |
| 第三扇门 | 127 | `guide507807` | `play_guide507807_mishivoc_*` |

**已考证：这是「小径」叙事层的旁白**，游戏未给名字，社区通称「小径的旁白」。
灰机维基的小径逐句转录同样标注为 `？？？`，且与本地文本逐句一致；全量检索 1,885 张表后，
`5078` 只在这两个音频前缀里出现。**它是旁白，不是角色，不应计入人物关系。**
详见 `reference/小径旁白考证.md`。

命名规则已用 `guide_step` 表交叉验证（`guide3023` ↔ 角色 3023 十四行诗）；但该命名空间并不统一，两个编号的关系无法判定。
**主线剧情那 1,340 行全部是同一个声音**，所以只需判断一次，不必逐场景推断。
具体是谁、两种形态分别对应什么时期，**不做推断**，留给人工判定。

详见 `IDENTITY_NOTES.md` 与 `review/说话人解析依据.tsv`。

---

## 四、Live2D 与音频

### Live2D（`<媒体输出目录>\live2d\`）
- **199 个角色目录**，含多形态变体（如 `300902_sufubi` / `300903_sufubi`）
- `*.moc3`：模型本体（魔数校验通过）
- `motions/*.json`：动作曲线（`MotionName` / `ParameterCurves` / `MotionLength`）
- `*.png`：贴图（多为 2048×2048）
- 部分角色另有 `*.anim`（Unity AnimationClip）

抽取要点：moc3 位于 MonoBehaviour 的 `_bytes` 字段，用 `get_raw_data()` 后
搜 `MOC3` 签名定位；Texture2D 与 AnimationClip 直接导出。

### 音频（`<媒体输出目录>\audios_Android\`）
- Wwise 格式（`.bnk` 容器 + `.wem` 音频），共 3,632 个文件 / 1.48 GB
- **未解码**。如需可听格式，需用 `vgmstream` 或 foobar2000 + vgmstream 插件转换

---

## 五、英文文本（重要）

**国服客户端不含完整英文剧情，但确有部分英文正文。**

### 已找到并导出（4,570 条）

| 表 | 条数 | 内容 | 示例 |
|---|---|---|---|
| `character_voice` | 4,360 | 角色语音英文 | `I am Druvis III. It's my pleasure to meet you.` |
| `character_shop_voice` | 27 | 商店语音 | `Welcome! Don't worry...` |
| `instruction_level` | 19 | 关卡教学 | `Sometimes, our afflatus will be suppressed...` |
| `actvity204_voice` | 9 | 活动语音 | `Oh, please don't forget to check on these supplies...` |
| `story_pictxt` | 48 | **剧情旁白** | `Rayashki is like a sparkling gem embedded into the permafrost.` |
| `copost_npc_text` | 6 | NPC 文本 | `What would you like to hear today?` |
| 其余 18 张表 | 101 | 标题类 | 剧集/场景/CG 英文名 |

### 没有英文的部分
- **主线与角色剧情对话**（中文独占）
- `language_prefab`（7,541 条）仅 `[key, 中文]`
- 角色档案正文（`character_data`）只有少量英文标题

### 为什么
国服与国际服是**两个独立客户端**。设备上只装了 `com.shenlan.m.reverse1999`，
未安装国际服 `com.bluepoch.m.en.reverse1999`。**要完整英文剧情需另装国际服**
（约 2 GB），用同一套脚本即可提取。

---

## 六、复现步骤

```powershell
adb devices
adb pull /sdcard/Android/data/com.shenlan.m.reverse1999/files/ResLib/Android/configs <本地>

python scripts/split_tables.py           # AES 解密 + 拆表（1885 张）
python scripts/recover_schemas.py        # 从 Lua 恢复字段名
python scripts/build_review.py           # 说话人解析 + 场景脚本 + 待判定清单 + 剧情正文
python scripts/build_stats.py            # 说话人对应表 + 角色台词统计 + 分角色台词
python scripts/build_story_report.py     # 剧情与人物关系
python scripts/build_relationships.py    # 关系共现（仅用已核实说话人）
python scripts/find_english.py           # 英文正文提取
python scripts/export_live2d_full.py     # Live2D（需 UnityPy）
```

依赖：`pycryptodome`、`lz4`、`UnityPy`、`Pillow`

按顺序执行前四个即可得到全部文本产物。`build_review.py` 是主流程，
会重写 `story/` 下的正文与 `review/` 下的四份清单。

> **列位置已逐张核对**：早期草稿里有 7 张表的正文列指向了错误的列
> （`tip_dialog`、`bbs_main`、`v2a4_warmup_dialog`、`activity130/131_dialog`、
> `fairyland_puzzle_talk`、`hero_story_dispatch_talk`），另有 `dialog_step`
> 的场景列取成了行号，导致这些表的台词被整表丢弃、场景无法归组。
> 现已按「中文正文最多、场景键会重复」的判据重新核定，语料从 17,825 条
> 恢复到 19,187 条。

---

## 七、注意事项

- **仅限个人研究/剧情分析**，版权归 Bluepoch Co., Ltd.，请勿传播或商用。
- 说话人覆盖情况见 `IDENTITY_NOTES.md`；`{roleName}` 已由游戏自身数据解析，
  `？？？` **未做推断**，仅记录游戏使用的语音角色号。
- 玩家选项造成的**分支台词**全部保留在原位置，未做合并或去重——它们是剧情结构的一部分。
- `_archive/` 内是早期基于启发式说话人的版本，**不可信**，仅供追溯，请勿使用。
- 原始 `bundles/`（12 GB）与 `luabytes/` 未纳入本目录，可从手机重新拉取。
