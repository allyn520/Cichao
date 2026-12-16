# 词库数据来源与使用限制（v2.1）

本仓库的**代码**与**内置词库数据**均可随仓库公开分发。这份文件说明数据从哪来、能怎么用。

## 数据构成

`_build/data.json` 收录 **741** 张卡：

- 516 个 CET-4 核心词
- 127 条写作主题表达
- 98 条高频短语

字段包括单词、音标、词性、中文释义、英文补充释义、词形变化、双语例句、高频搭配、场景标签。

另有可安装的 **CET-4 大纲词库包** `_build/cet4_pack.json`（3371 词，ECDICT 筛选与清洗，已排除内置 741 条中出现的词），由 `build_html.py` 内嵌进 `词巢.html`。

## 来源（v2.1 起已全部换成可分发来源）

| 部分 | 来源 | 权利状态 |
| --- | --- | --- |
| 词表（哪些词、哪个词库） | 使用者自有 PDF 词表《CET-4 高频词 600 · 15 天冲刺词表》整理 | 自有整理 |
| 音标、词性、中文释义、词形变化、英文补充释义 | [ECDICT](https://github.com/skywind3000/ECDICT)（MIT License，`skywind3000/ECDICT`），经 `_build/build_builtin_ecdict.py` 清洗（覆盖 651 条） | ECDICT · MIT |
| 90 条 ECDICT 未收录的短语 | 中文短译沿用自有词表的 4–8 字短译，词性 `phr.`，音标留空 | 自有整理 |
| 2 条斜杠词（`barely / hardly`、`flat / apartment`） | 分别取 ECDICT 的 barely / apartment 行 | ECDICT · MIT |
| 4 个 ECDICT 音标为空的核心词（workplace / utilities / roommate / check-in） | 项目自写通用音标 | 自有编写 |

说明：多词短语中有 201 条在 ECDICT 中没有音标（其中 90 条为上面自有短译、其余 111 条保留 ECDICT 释义、音标留空）；540 条词条带音标。
| 双语例句（每个词条 1 句英文 + 中文翻译） | **项目自编**，见 `_build/own_ex_01.json` … `own_ex_08.json` | 自有编写，随项目 MIT |
| 高频搭配 / 用法提示（`note`） | **项目自编**（短搭配与语法提示，不在任何第三方词典缓存中） | 自有编写，随项目 MIT |
| 场景标签（star / scene / theme / deck） | 自有整理 | 自有整理 |
| CET-4 大纲词库包（3371 词） | ECDICT（MIT）筛选、清洗 | ECDICT · MIT |
| 应用代码、界面、复习算法 | 本仓库作者 | MIT |

说明：

- v2.0 之前的开发缓存（`dict_cache.json`）和旧抓取脚本已**彻底从仓库与构建目录删除**，不再被任何构建脚本读取，也不在本地构建目录留存。`data.json` 里不再有任何来自旧缓存的字段：旧例句、旧释义已由上面的 ECDICT 数据与自编例句整体替换。
- ECDICT 的 MIT 许可要求保留版权与许可声明：公开发布时请在仓库保留 ECDICT 的 LICENSE 说明（本文件与 README 已注明来源链接与协议）。

## 允许

- 公开仓库、GitHub Pages、网盘、安装包等任何形式分发（保留 ECDICT 的 MIT 声明即可）。
- 修改、二次开发、商用；代码与自编例句/搭配按 MIT，ECDICT 部分按 ECDICT 的 MIT。
- 换成你自己的词表重新构建：见 README「构建」一节。

## 应用侧的隐私

- 学习记录存在浏览器 localStorage，截图/录音存在 IndexedDB，都不上传。
- 联网请求只发往：在线发音（运行时按需请求第三方公开读音）、查词（`dictionaryapi.dev`、`mymemory.translated.net`）、PDF/Word 解析库的 CDN。都可以在设置里关闭或离线使用。
- 没有账号体系，也没有任何统计上报。