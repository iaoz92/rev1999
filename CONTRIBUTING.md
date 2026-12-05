# 参与

这是个单人研究仓库，欢迎纠错和补充，先说明边界与规矩。

## 可以提的

- **说话人判定错漏**：知道某句台词的说话人并能给出依据（哪张表、哪段代码、哪版官方资料），直接开 Issue。`review/待判定_回填表.tsv` 里的条目最需要补充。
- **统计口径问题**：数字对不上、去重规则有争议、多语言槽位判定错误。
- **新版本适配**：客户端更新后表结构改动、偏移失效，附版本号与报错开 Issue。
- **文档错误**：路径写错、链接失效、图表与数字不一致。

## 不要提的

- 收录游戏原始二进制（`bundles/`、音频、贴图、`.so`）——不收，也不打算收。
- 将整篇剧情再分发到别处——游戏原文不在本仓库授权范围内。
- 商业用途请求。

## 改代码与更新版本

脚本只用标准库 + `requirements.txt` 里的四个依赖，保持单文件可跑、不引入框架。

- **提交前统一换行符**：Windows 下脚本产物默认是 CRLF，与 `.gitattributes` 冲突，提交前先跑 `python scripts/normalize_lineendings.py`。
- **提交前跑仓库自检**：运行 `python scripts/validate_repo.py --strict`，检查编码、换行、JSON/JSONL/TSV 结构、Markdown 链接与脚本语法。
- **换版本更新图表**：修改 `scripts/build_assets.py` 顶部的 `GAME_VERSION` 并重跑；所有图表的文案数字统一从 `assets/facts.json` 读取，不要在模板里写死。

## CI

GitHub 只接受带 `workflow` scope 的凭据推送 `.github/workflows/*`，因此本仓库将工作流放在 `docs/ci/validate.yml`。启用方式：在网页端新建 `.github/workflows/validate.yml` 并粘贴内容，或为本地凭据补上 `workflow` scope 后推送。

## 依据比结论重要

仓库硬规矩：**凡推断出的说话人、版本归属、加密方式，都必须写明依据**；核不实的留空，标为待判定。带依据的 Issue 比直接给「正确答案」更有价值。
