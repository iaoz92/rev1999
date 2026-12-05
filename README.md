<p align="center">
  <b>简体中文</b> · <a href="README.en.md">English</a>
</p>

> **状态**　覆盖国服 **4.0.0**（versionCode 170，2026-12-05 提取，最后一轮文本加工 2026-12-05）。
> 上一版 3.9.0 的完整档案保留在标签 `v3.9.0`。
> 客户端出新版本后要重跑一遍流程，见[第十二节](#十二更新到新版本)。
> **授权**　代码 MIT，整理成果 CC BY-NC 4.0，游戏原文版权归 Bluepoch Co., Ltd. —— 见 [DATA-LICENSE.md](DATA-LICENSE.md)。

# 重返未来：1999 · 剧情文本档案（国服 4.0.0）

<div align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg">
  <img alt="重返未来：1999 剧情文本提取成果 —— 152,086 条演出台词 / 2,402 个剧本 / 2,005 张配置表 / 1,790 个说话人" src="assets/hero.svg" width="880">
</picture>

<br>

<img alt="版本 4.0.0" src="https://img.shields.io/badge/GAME-4.0.0-D9A441?style=flat-square&labelColor=191713">
<img alt="演出台词 152,086 条" src="https://img.shields.io/badge/LINES-142%2C869-D9A441?style=flat-square&labelColor=191713">
<img alt="剧本 2,402 个" src="https://img.shields.io/badge/SCRIPTS-2%2C266-D9A441?style=flat-square&labelColor=191713">
<img alt="配置表 2,005 张" src="https://img.shields.io/badge/TABLES-1%2C885-D9A441?style=flat-square&labelColor=191713">
<img alt="加密链 3 条全部破解" src="https://img.shields.io/badge/ENCRYPTION-3%2F3%20CRACKED-D9A441?style=flat-square&labelColor=191713">
</div>

从一台 Android 设备的应用私有资源目录经 `adb` 直接提取，三层加密全部在本地破解，
全流程有脚本可复现。目的只有一个：**把剧情文本完整拿出来，用来梳理剧情线与人物关系**。

- 游戏包名：`com.shenlan.m.reverse1999`（国服）
- 版本：4.0.0（versionCode 170）
- 提取日期：2026-12-05

> **仅限个人研究与剧情分析。** 游戏版权归 Bluepoch Co., Ltd. 所有，本仓库不包含任何游戏原始资源文件。

---

## 一、数据速览

| 类别 | 内容 | 数量 |
|---|---|---|
| **剧情** | 演出脚本台词（**配置表里没有的部分**） | **152,086 条** |
| | ├ 对白 / 旁白 | 73,348 / 78,738 |
| | └ 剧本 | 2,402 个 |
| | 配置表侧对话记录 | 19,936 条 |
| **多语言** | 日文 / 英文 / 韩文 / 繁体中文 | 8,848 / 6,249 / 3,738 / 3,563 |
| **配置表** | 表 / 行 / 汉字 | 2,005 张 / 455,758 行 / 约 466 万字 |
| **角色** | 说话人（去重后） | 1,790 个 |
| | 其中可玩角色 | 125 个 |
| **考据** | 角色档案 / 世界文献 / 语音台词等 | 9 份 / 4.2 MB |
| **版本跨度** | 脚本标题可归类的版本 | 1.1 – 4.1，共 30 个 |

数字口径写在 `scripts/build_assets.py` 里，跑一遍即可复算，详见文末「复现步骤」。

---

## 二、图表

### 说话人构成

按台词条数排序。游戏自己的角色表只覆盖了其中一部分，其余是剧情内一次性出场的 NPC 与泛称。

<div align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/chart-speakers-dark.svg">
  <img alt="说话人类型分布" src="assets/chart-speakers.svg" width="880">
</picture>
</div>

### 台词量前 18 位

斜纹那一行是「小径」旁白——**它不是角色**，是游戏的叙事层声音，详见第五节。

<div align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/chart-characters-dark.svg">
  <img alt="台词量前 18 位角色" src="assets/chart-characters.svg" width="880">
</picture>
</div>

### 多语言覆盖

**这是本次提取与此前公开资料的主要出入**：国服客户端里日文正文的条数**超过英文**，
而不是"只有零星英文"。统计时已剔除内容与中文相同的回退槽位。

<div align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/chart-langs-dark.svg">
  <img alt="多语言覆盖" src="assets/chart-langs.svg" width="880">
</picture>
</div>

### 版本轴

按脚本标题里的【X.Y】归类，可以看出内容随版本的增长节奏。

<div align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/chart-timeline-dark.svg">
  <img alt="版本轴" src="assets/chart-timeline.svg" width="880">
</picture>
</div>

---

## 三、文件导航

```
rev1999/
├─ README.md                    本文件（简体中文，默认）
├─ README.en.md                 English version
├─ 解密原理与密钥来源.md          ★ 三条加密链的完整偏移 + 密钥在游戏文件里的确切位置
├─ 角色时间线.csv                ★ 一行 = 一个角色在一个脚本中的出场（含归类与时间序）
├─ 角色总表.csv                  ★ 一行 = 一个角色（台词数、出场脚本数、主线/活动分布）
├─ 角色台词统计.md               每个角色的台词数与场景数
├─ 剧情与人物关系.md             主线大纲 + 人物关系总结
├─ IDENTITY_NOTES.md             说话人与身份：核实结论 / 不确定项
├─ 本地素材盘点.md               还有哪些游戏文件可用于考据
├─ 表索引.tsv                    1885 张表：行数 / 列数 / 汉字数 / 序列化体积
│
├─ assets/                      图表 SVG（中文 / 英文 × 浅色 / 深色）
│   └─ social-preview.png       社交预览卡 1280×640（在仓库 Settings → Social preview 上传）
├─ 考据/                        剧情语料之外的文本（约 3.8 MB）
│   ├─ 角色档案.txt               1,507 条「藏品卡」形式的角色设定
│   ├─ 角色语音台词.txt           7,351 条，按 139 个角色分组
│   ├─ 世界文献.txt               320 篇报纸 / 广告 / 公告 / 书信
│   ├─ 活动散文与事件梗概.txt      747 条
│   ├─ 签到词条.txt               1,371 条世界观小知识
│   ├─ 道具志.txt                 839 件道具的用途与风味文本
│   ├─ 游戏内信件.txt             386 封
│   ├─ 时装描述.txt               335 套
│   └─ 肉鸽造物志.txt             601 件造物描述
│
├─ story/                       剧情正文
│   ├─ 剧情脚本全文.txt           ★ 完整演出脚本（2,402 个脚本 / 152,086 条）
│   ├─ 剧情脚本.jsonl             结构化脚本：说话人 + 中/繁/英/韩/日 五语 + 配音号
│   ├─ 日文剧情脚本.jsonl          8,848 条带日文的台词
│   ├─ 英文剧情脚本.jsonl          6,249 条带英文的台词
│   ├─ 韩文剧情脚本.jsonl          3,738 条带韩文的台词
│   ├─ 繁体中文剧情脚本.jsonl       3,563 条带繁体中文的台词
│   ├─ 剧情全文.txt               配置表侧的可读剧本（按场景分组，含选项分支）
│   ├─ 对话数据.jsonl             配置表侧的结构化对话
│   ├─ 分角色台词.txt             每个角色的全部台词，按剧情顺序
│   └─ 英文文本.jsonl             配置表内嵌的英文正文
│
├─ reference/                   参考数据
│   ├─ 角色名录.tsv               角色 id → 中文名
│   ├─ 说话人对应表.tsv           ★ 每个说话人的类型 / 编号 / 依据 / 出现场景
│   ├─ 说话人判定.tsv             36 条人工核实过的改判，附来源
│   ├─ 小径旁白考证.md            「小径」旁白「？？？」的完整考证
│   ├─ 角色出场统计.tsv / 角色台词统计.tsv / 人物关系共现.tsv
│   ├─ 剧集列表.tsv / 剧集标题多语言.tsv / 章节中英对照.tsv
│   ├─ 小径文档.jsonl / 小径对话.tsv / 小径地图碎片.tsv / 小径元素说明.tsv
│   ├─ 表字段名.json              2,081 张表的**列名集合**（⚠️ 无顺序，见第四节说明）
│   └─ 英文文本来源表.tsv          英文正文出自哪些表
│
├─ review/                      ★ 待人工判定（真正要填的只有 4 行）
│   ├─ 待判定_回填表.tsv           ★ 4 行
│   ├─ 待判定_场景脚本.txt         99 个场景的完整脚本，按播放顺序，未删减重排
│   ├─ 待判定_逐行清单.tsv         1,492 行逐行表（含游戏语音角色）
│   └─ 说话人解析依据.tsv          每个占位符的处理结果与证据
│
├─ scripts/                     可复现脚本
└─ tables/                      1885 张表，独立 JSON，中文可读
```

以下目录**未纳入本仓库**（体积大或含原始二进制），可从设备重新拉取：
`bundles/`（12 GB）、`luabytes/`、`raw_configs/`、`dump/`、`tools/`、音频与 Live2D。
音频与 Live2D 不进仓库，默认落在 `REV1999_MEDIA`（`_media/`）下

---

## 四、解密原理（要点）

三条链互不相同，全部已破解。**完整偏移、实测验证表格、密钥在游戏文件里的确切字节位置，
以及与本仓库参照的社区实现的逐项对照**，见 → [`解密原理与密钥来源.md`](解密原理与密钥来源.md)

| 资源 | 加密方式 | 需要跳过的头部 |
|---|---|---|
| `configs/datacfg_*.dat` | **AES-256-CBC** | 48 字节签名块 |
| `bundles/*.dat` | **没有加密**，只是头部塞了垃圾 | 1–8 字节（由文件名算出）|
| `luabytes/*.dat` | 自定义容器 + **按 tag 循环异或** + gzip | 48 字节签名块 |
| `metainfo.dat` / `resinfo.dat` / `allmanifest.dat` | **没有加密，仅 gzip** | 0 字节 |

### 1. `configs/datacfg_*.dat` — AES-256-CBC

- 密钥 `@_#*&Reverse2806` + 16 个半角空格（共 32 字节）／IV `!_#@2022_Skyfly)`
- 跳过前 48 字节；解密后是 JSON，**表体为二次转义的 JSON 字符串**，需解析两次
- 中文以 `\uXXXX` 转义存储

**密钥来源已实证到字节偏移**：这两个字符串就硬编码在 `global-metadata.dat` 的字符串字面量堆里
（`global-metadata.dat` 本身**未加密**，直接 `strings` 即可，不需要反编译 `libil2cpp.so`）。

| 密钥片段 | 偏移 | 紧邻的上下文 |
|---|---|---|
| `@_#*&Reverse2806` | `0x49B6A` | 紧跟字符串 `LuaClient.cs` 之后 |
| `!_#@2022_Skyfly)` | `0x406CF` | 位于一组 HTTP 头字面量之间 |

第一条上下文直接指明了这对密钥属于 **Lua 系统**——这也解释了为什么**同一对密钥
既解 `datacfg_*` 也解 `luabytes/*`**。元数据里存的是 16 字符，补足到 32 字节的空格是代码里加的。

### 2. `bundles/*.dat` — 头部垃圾 + UnityFS

- 真实内容前有 **1–8 字节垃圾**，之后就是标准 `UnityFS`（Unity 2022.3.62f2，LZ4HC）
- 跳过长度可以直接由**文件名**算出：

  ```
  key  = sum(ord(c) for c in 文件名第一个点之前的部分)
  key += 4 if key 是奇数 else 2
  skip = key % 256 % 8 + 1          # ∈ [1, 8]
  ```

- **全量实测 6,249 / 6,249 = 100% 命中**，跳过长度的 1–8 分布也正好符合 `%8+1`
- 这条公式是 **3.9.0 才成立**：当时的文件名可推导。4.0.0 起文件名改成 `md5(abName) + ".dat"`，公式完全不适用。
  所以 `scripts/unityfs.py` 运行时一律按 `UnityFS` 魔数扫描定位，文件名字只在明确传入时用于校验；
  这样就同时兼容两代命名规则，也不怕以后再换。
- ⚠️ **实践陷阱**：很多 Unity 解析库遇到头部垃圾时**不报错**，而是静默返回 0 个对象。
  流程里务必断言「魔数已对齐 / 对象数 > 0」，否则会把有内容的包误判成空包

### 3. `luabytes/*.dat` — 循环异或 + gzip

```
跳过 48 字节
→ 循环读取：varint tag_len → tag → 4 字节小端长度 → script
→ script[i] ^= tag[i % len(tag)]      ← 密钥就是每条记录自带的名字段，自解密
→ gzip 解压 → LuaJIT 字节码
```

解出 **19,835 个 `.luao`**。**额外收获**：从 Lua 配置模块恢复了 **2,081 张表的列名集合**
（→ `reference/表字段名.json`）。

> ⚠️ **该文件只提供「列名集合」，不提供「列名顺序」**。恢复脚本只扫描字节码里的
> 字符串常量，未解析 Lua 的 `fields` 数组，因此无法判断哪个名字对应哪一列。
> 实测反例：`character.nameEng` 声称在第 11 位，实际在第 24 列；
> `battle.noAutoFight` 声称在第 12 位，但该列取值是 `''` / `'24'` / `'25\|24'`，并非布尔值。
> **判定说话人/音频列用的是 `reference/column_positions.json` 里核定的列位置表（由 `scripts/build_review.py` 读取并校验），不是这个文件。**
> 复核脚本：`python scripts/audit_schema_order.py`（退出码 1 表示发现错位）。


### 4. 4.0.0 起的三处布局变化（2026-12 实测）

跨版本复现最容易踩的三处，都是 4.0.0 才出现的：

| 变化 | 3.9.0 | 4.0.0 |
|---|---|---|
| 配置表在哪 | 设备 `ResLib/Android/configs/datacfg_*.dat`，共 90 MB | 设备上只剩 **75 KB**（仅 30 张 `partygame_*` 增量表）；完整 **93 MB 在 `base.apk` 的 `assets/Android/configs/` 里** |
| bundle 命名 | 名字可推导跳过长度的格式 | **`md5(abName) + ".dat"`**，例：`configs/story` → `cb7baaa1e176dd91dbb5aff21abcb7b0.dat` |
| 演出脚本在哪 | 散在 `bundles/`（6,249 个）里逐个扫 | 集中在 `configs/story` 一个 bundle：2,421 个 `json_story_step_*` + 2,421 个 `json_story_group_*` |

映射规则可以直接验证：`hashlib.md5(abName.encode()).hexdigest() + ".dat"` 就是文件名。

`luabytes/` 在 4.0.0 里混装了两类内容：一半是容器格式（循环异或 + gzip → LuaJIT 字节码），
一半是 **AES 加密的 DLL**（同一对密钥、同样跳 48 字节，解出来是 `MZ` 头）。
前者交给 `scripts/decrypt_luabytes.py`，后者交给 `scripts/decrypt_configs.py`。

---

## 五、说话人是怎么定下来的

游戏里有两类"看不出是谁在说"的台词，处理方式不同。

### `{roleName}` —— 游戏自己有绑定，已全部解析（1,062 行）

`hero_story_plot_group` 表存角色个人剧情组的信息，**字段名就叫 `roleName`**，
取值是 `讣告人`／`玛蒂尔达`／`百夫长`／`柏林以东`／`洋葱头`／`葛天`／`小春雀儿`／`莫莉德尔`，
全部命中 `character` 角色表。反编译的 Lua 模块 `NecrologistStoryHelper` 里也能看到用
`string.gsub` 把 `roleName` 替换成剧情组配置中的名字。

即 `{roleName}` = **该角色个人剧情的主角**。另有 1 处 `小{roleName}`，是游戏自带的
**幼年形态**标注，出现在玛蒂尔达剧情的回忆段落。

### `？？？` —— 表里确实没名字，但音频列暴露了声音编号

剧情行的音频列指向 Wwise 事件名，事件名里带游戏自己的语音角色号：

| 范围 | 行数 | 语音角色 | 音频事件 |
|---|---|---|---|
| 主线剧情 | 1,340 | `guide507801` | `play_guide507801_systemvoc_*` |
| 第三扇门 | 127 | `guide507807` | `play_guide507807_mishivoc_*` |

**已考证：这是「小径」叙事层的旁白**，游戏未给名字，社区通称「小径的旁白」。
灰机维基的小径逐句转录同样标注为 `？？？`，且与本地文本逐句一致；全量检索 2,005 张表后，
`5078` 只在这两个音频前缀里出现。**它是旁白，不是角色，不应计入人物关系。**

详见 → [`reference/小径旁白考证.md`](reference/小径旁白考证.md)

命名规则已用 `guide_step` 表交叉验证（`guide3023` ↔ 角色 3023 十四行诗）；
但该命名空间并不统一，两个编号的关系无法判定。**主线剧情那 1,340 行全部是同一个声音**，
所以只需判断一次，不必逐场景推断。具体是谁、两种形态分别对应什么时期，**不做推断**，
留给人工判定，清单见 `review/`。

---

## 六、多语言文本

### 演出脚本（`story/剧情脚本.jsonl`）

台词行的多语言槽位实测覆盖如下。**统计时已剔除内容与中文相同的回退槽位**——
空槽位在部分脚本里会回填中文原文，直接按"非空"计数会虚高。

| 语言 | 条数 | 占全部台词 |
|---|---|---|
| 简体中文 | 152,078 | 99.99% |
| **日文** | **8,848** | **5.82%** |
| 英文 | 6,249 | 4.11% |
| 韩文 | 3,738 | 2.46% |
| 繁体中文 | 3,563 | 2.34% |

> **国服客户端内含日文正文，且条数超过英文。** 这与"国服只有零星英文"的常见说法不符。
> 另注：此处只统计了**演出脚本**；配置表侧的英文正文另见下表。

### 配置表内嵌英文（4,772 条）

| 表 | 条数 | 内容 | 示例 |
|---|---|---|---|
| `character_voice` | 4,360 | 角色语音英文 | `I am Druvis III. It's my pleasure to meet you.` |
| `character_shop_voice` | 27 | 商店语音 | `Welcome! Don't worry...` |
| `instruction_level` | 19 | 关卡教学 | `Sometimes, our afflatus will be suppressed...` |
| `actvity204_voice` | 9 | 活动语音 | `Oh, please don't forget to check on these supplies...` |
| `story_pictxt` | 48 | **剧情旁白** | `Rayashki is like a sparkling gem embedded into the permafrost.` |
| `copost_npc_text` | 6 | NPC 文本 | `What would you like to hear today?` |
| 其余 18 张表 | 101 | 标题类 | 剧集 / 场景 / CG 英文名 |

### 没有多语言的部分

- **主线与角色剧情对话**：中文完整，其他语言只覆盖上述子集
- `language_prefab`（7,541 条）仅 `[key, 中文]`
- 角色档案正文（`character_data`）只有少量英文标题

国服与国际服是**两个独立客户端**。设备上只装了 `com.shenlan.m.reverse1999`，
未安装国际服 `com.bluepoch.m.en.reverse1999`。**要更完整的英文剧情需另装国际服**（约 2 GB），
用同一套脚本即可提取。

---

## 七、Live2D 与音频

### Live2D（`_media/live2d/`）
- **199 个角色目录**，含多形态变体（如 `300902_sufubi` / `300903_sufubi`）
- `*.moc3`：模型本体（魔数校验通过）
- `motions/*.json`：动作曲线（`MotionName` / `ParameterCurves` / `MotionLength`）
- `*.png`：贴图（多为 2048×2048）；部分角色另有 `*.anim`（Unity AnimationClip）

抽取要点：moc3 位于 MonoBehaviour 的 `_bytes` 字段，用 `get_raw_data()` 后搜 `MOC3` 签名定位；
Texture2D 与 AnimationClip 直接导出。

### 音频（`_media/audios_Android/`）
- Wwise 格式（`.bnk` 容器 + `.wem` 音频），共 3,632 个文件 / 1.48 GB
- **未解码**。如需可听格式，用 `vgmstream` 或 foobar2000 + vgmstream 插件转换
- 本仓库**不收录音频**；剧情行的音频列已保留在 jsonl 中，可按需回溯到具体语音

---

## 八、复现步骤

```powershell
# 0. 输入来源（4.0.0 起分成三处，见第四节第 4 小节）
#    配置表：base.apk 内 assets/Android/configs/datacfg_*.dat（完整 93 MB）
#    Lua：设备 luabytes/*.dat（127 MB / 24 个）
#    剧情脚本：设备 bundles/ 里名为 md5("configs/story") + ".dat" 的那个包（17 MB）
adb devices
adb pull /sdcard/Android/data/com.shenlan.m.reverse1999/files/ResLib/Android/luabytes <本地>/luabytes
adb pull /sdcard/Android/data/com.shenlan.m.reverse1999/files/ResLib/Android/bundles/cb7baaa1e176dd91dbb5aff21abcb7b0.dat <本地>/bundles
adb pull /data/app/.../base.apk <本地>/base.apk     # 实际路径见 pm path com.shenlan.m.reverse1999

python scripts/decrypt_configs.py        # AES-256-CBC 解密（datacfg_*.dat → decrypted_configs/）
python scripts/split_tables.py           # 拆表（2005 张，读取 decrypted_configs/）
python scripts/decrypt_luabytes.py       # luabytes/*.dat → lua_full/*.luao（循环异或 + gzip）
python scripts/recover_schemas.py        # 从 Lua 恢复字段名（2081 张）
python scripts/build_review.py           # 说话人解析 + 场景脚本 + 待判定清单 + 剧情正文
python scripts/build_stats.py            # 说话人对应表 + 角色台词统计 + 分角色台词
python scripts/build_story_report.py     # 剧情与人物关系
python scripts/build_relationships.py    # 关系共现（仅用已核实说话人）
python scripts/build_story_scripts.py    # 从 configs/story 包挖出演出脚本（152,086 条）
python scripts/build_lang_subsets.py     # 各语言剧情子集
python scripts/find_english.py           # 配置表内嵌英文
python scripts/export_live2d_full.py     # Live2D（需 UnityPy）
python scripts/build_assets.py           # 本 README 的图表资产 + 重算 表索引.tsv
```

依赖见 `requirements.txt`（`pycryptodome`、`lz4`、`UnityPy`、`Pillow`）：

```bash
pip install -r requirements.txt
```

**路径不写死在脚本里。** `build_story_scripts.py` / `export_live2d_full.py` /
`recover_schemas.py` / `scan_bundle_text.py` 统一从 `scripts/_paths.py` 取目录，
每个目录都能用环境变量覆盖，默认把所有大件放在仓库内的 `_stage/` 与 `_media/` 下
（两者都在 `.gitignore` 里）：

| 环境变量 | 默认值 | 内容 |
|---|---|---|
| `REV1999_ROOT` | 仓库根 | 所有相对路径的基准 |
| `REV1999_STAGE` | `_stage/` | 提取出来的中间数据 |
| `REV1999_MEDIA` | `_media/` | Live2D、音频等媒体输出 |
| `REV1999_STORY_RAW` | `_stage/story_raw` | 从 bundles 挖出的剧情 TextAsset |
| `REV1999_BUNDLES_RAW` | `_stage/bundles_raw` | 带垃圾头的 `bundles/*.dat` |
| `REV1999_LUA_FULL` | `_stage/lua_full` | 解密后的 LuaJIT 字节码 |

按顺序执行前五个即可得到全部文本产物。`build_review.py` 是主流程，
会重写 `story/` 下的正文与 `review/` 下的清单。

自检（CI 跑的就是这一条）：`python scripts/validate_repo.py --strict`，
检查编码、换行、JSON / JSONL / TSV 结构、Markdown 链接和脚本语法。

单元测试（标准库 unittest，兼容 pytest）：`python -m unittest discover -s tests`，31 项，`samples/` 的三张小表可直接冒烟跑。

> **列位置已逐张核对**：早期草稿里有 7 张表的正文列指向了错误的列
> （`tip_dialog`、`bbs_main`、`v2a4_warmup_dialog`、`activity130/131_dialog`、
> `fairyland_puzzle_talk`、`hero_story_dispatch_talk`），另有 `dialog_step`
> 的场景列取成了行号，导致这些表的台词被整表丢弃、场景无法归组。
> 现已按「中文正文最多、场景键会重复」的判据重新核定，语料从 17,825 条恢复到 19,936 条。

> **拆表无损已复核**：抽查 `character_data` / `character_voice` / `skill_effect` 三张表，
> `tables/` 与解密原文的**行数、列数、汉字数三项完全一致**。

---

## 九、注意事项

- **仅限个人研究 / 剧情分析**。游戏原文版权归 Bluepoch Co., Ltd.，本仓库对这些文本不主张权利、也不授权他人再分发，详见 [DATA-LICENSE.md](DATA-LICENSE.md)。
- 说话人覆盖情况见 `IDENTITY_NOTES.md`。`{roleName}` 已由游戏自身数据解析；
  `？？？` **未做推断**，仅记录游戏使用的语音角色号。
- 玩家选项造成的**分支台词**全部保留在原位置，未做合并或去重——它们是剧情结构的一部分。
- 本仓库不含游戏原始资源（`bundles/` 12 GB、`luabytes/`、`dump/`、音频），
  这些目录已通过 `.gitignore` 排除，可从设备重新拉取。
- 早期基于启发式说话人的中间产物**不可信**，已从本仓库移除，仅保留可复现脚本。
---

## 十、授权与引用

| 内容 | 授权 | 说明 |
|---|---|---|
| `scripts/` 代码 | **MIT** | 随便改、随便用、随便分发 |
| 整理与统计成果（`reference/`、`review/`、多语言对齐、表索引、考据分类） | **CC BY-NC 4.0** | 可复制、可改造，需署名，不得商用 |
| 游戏原文（`story/`、`tables/`、`考据/`） | **本仓库无权授权** | 著作权归 Bluepoch Co., Ltd. |

引用格式：

```text
iaoz92. 重返未来：1999 剧情文本档案（国服 4.0.0）. 2026.
https://github.com/iaoz92/rev1999
```

`CITATION.cff` 已经放好，GitHub 侧栏的「Cite this repository」能直接导出 BibTeX / APA。
完整说明见 [`DATA-LICENSE.md`](DATA-LICENSE.md)；权利人若要移除某部分内容，走那份文件的第四节。

---

## 十一、已知缺口

**数据层面**（都是明确留白，不是漏做）：

- `？？？` —— 主线 1,344 行、第三扇门 127 行。已考证是「小径」旁白，游戏本身没给名字，**不做推断**。
  4.0.0 还多出 `？？？_1` / `？？？_2` 两个新形态（各 9 行、8 行），同样是留空待判定。
- 无音轨可反查的台词 —— 主线 62 行、角色个人剧情 22 行，只能靠上下文判断，留空待填。
  这两项都在 `review/待判定_回填表.tsv`，是唯一还开着的口子。
- 表字段名只有**集合**、没有**顺序**（`reference/表字段名.json`），实测反例见第四节。
- 英文正文不全 —— 国服只带 6,249 条英文演出台词 + 4,772 条配置表英文；更完整的英文要另装国际服。
- 音频未解码 —— 设备 `ResLib/Android/audios/` 共 2.5 GB（Wwise `.bnk` / `.wem`），仓库不收。
- `luabytes/` 里混着 12 个 AES 加密的 DLL，本次只解了容器那 12 个（46,926 个 `.luao`）；DLL 未逐个还原，只是确认了能用同一对密钥解开。
- 剧情语料只用了 2,005 张表里的 24 张，其余约 400 万字未系统整理（盘点见 `本地素材盘点.md`）。

**工程层面**（公开后最影响别人复现的两点）：

- **版本时效**：本档案锁定 4.0.0。游戏每次大版本都可能改表结构、加密偏移和资源布局——
  3.9.0 → 4.0.0 就换了 bundle 命名规则、把完整配置表挪进了 APK，见第四节末尾。
- **列位置是人工核定的**（已外部化至 `reference/column_positions.json`，由 `scripts/build_review.py` 读取并校验），不是从 Lua 顺序恢复的，换版本必须复核一遍。

---

## 十二、更新到新版本

```bash
# 1. 先看设备上的 configs 还是不是「完整表」——4.0.0 起只剩增量
adb shell ls -l /sdcard/Android/data/com.shenlan.m.reverse1999/files/ResLib/Android/configs
#    datacfg_* 只有几十 KB → 完整表在 base.apk 里，先 adb pull base.apk 再解压 assets/Android/configs
#    datacfg_* 有几十 MB  → 直接 pull configs 即可

# 2. AES-256-CBC 解密 + 拆表，跟旧版对索引
python scripts/decrypt_configs.py
python scripts/split_tables.py
git diff --stat 表索引.tsv

# 2b. Lua 字段名字典（luabytes 容器）
adb pull /sdcard/Android/data/com.shenlan.m.reverse1999/files/ResLib/Android/luabytes <本地>/luabytes
python scripts/decrypt_luabytes.py
python scripts/recover_schemas.py

# 3. 复核列位置——换版本最容易崩的一步
python scripts/audit_schema_order.py      # 退出码 1 = 发现错位
#    注意：它拿 reference/表字段名.json 的顺序去比表数据，跨版本必然报错位，
#    真正的判据是 build_review.py 输出里「hero_story_plot_group.roleName」那行的计数是否变化
#    （3.9.0 与 4.0.0 都是 1,062，变了就说明列位置动了）

# 4. 按顺序重建文本产物
python scripts/build_review.py            # 主流程：说话人 + 场景脚本 + 待判定清单 + 剧情正文
python scripts/build_stats.py
python scripts/build_story_report.py
python scripts/build_relationships.py
python scripts/build_story_scripts.py
python scripts/build_lang_subsets.py
python scripts/find_english.py
python scripts/build_assets.py

# 5. 交卷前自检
python scripts/validate_repo.py --strict
```

如果 `bundles/` 的布局也变了，`build_story_scripts.py` 里的槽位下标（`[11]` 说话人、`[15]` 台词）
要重新核对；`scan_bundle_text.py` 可以先扫一遍确认文本还在哪个包里。
4.0.0 的经验是：先读 `allmanifest.dat`（gzip → JSON 数组）找 `abName`，
再用 `md5(abName) + ".dat"` 直接定位设备上的 bundle 文件，不用扫 6,895 个包。

最后更新顶部版本号、数据速览的数字和 `assets/` 图表。

> 一句话：换版本翻车的通常不是解密（三条链很稳），而是**列位置**和**剧本槽位下标**这两处。

