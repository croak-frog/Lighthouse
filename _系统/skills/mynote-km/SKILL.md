---
name: mynote-km
description: mynote 个人知识库操作(采集/入库/问答/裁决建议/库速览/体检/多源发现)。当用户说「采集:<url>」「更新知识库:X」「库里查:X」「裁决建议:X」「库速览」「知识库体检」「发现」「定时检索」「阅读计划」,或提到 mynote 知识库/知识库入库/素材表时使用。库位于会话工作区下 mynote/。
license: MIT
metadata:
  author: jess
---

# mynote-km · 知识库工作流(折中派架构)

**动手前必读规格文件**: `mynote/_系统/_工作流.md`(触发词、九列素材表规格、状态流转、忠实性红线全在里面,以它为准)。

## 快速动作映射

| 用户输入 | 动作 |
|---|---|
| `采集:<url>` | `.venv/bin/python _系统/tools/collect.py "<url>" --theme "<主题>"` → 复核描述/推荐指数 → 粘贴九列行入素材表(状态=待阅)→ git commit `采集: <标题>` |
| `更新知识库:<主题>` | 对该主题「待入库」行写知识篇(唯一可改知识树)→ 自审四问 → 归位 → 行状态改「已入库」 |
| `库里查:<问题>` | `.venv/bin/python _系统/tools/search.py "<问题>" -k 5` + rg 精确定位 → 先报证据再答,附 wikilink 与原文句;命中 0 换词重试,仍无则如实说没有 |
| `裁决建议:<主题>` | 一行一议(入/不入/存疑 + 一句理由),只建议,不改状态 |
| `阅读计划` | `.venv/bin/python _系统/tools/reading_plan.py` → 周档落 `_系统/阅读计划/YYYY-Www.md`(≥4星待阅,5星优先+主题均衡) |
| `库速览` | 统计各主题素材条数/待阅/待入库 |
| `知识库体检` | 五类结构债巡检,报告落 `20_知识库/_体检/` |
| `发现` / `定时检索` | `.venv/bin/python _系统/tools/discover.py` → 多源检索(arXiv/HN/GitHub/HF/RSS/Bing,中英双语)→ 报告落 `_系统/_发现/`;只产候选,看中后走 `采集:<url>` |

## 硬红线

1. 知识树只由「更新知识库」写入;素材行只改状态列和备注列,行保留不删
2. 忠实性:只提炼素材里有的内容,数字逐字对照,搜不到的缓写不编造,覆盖不全如实标注
3. 禁止拿模型记忆冒充库内内容
4. 每次写操作后 git commit,格式 `<动作>: <一句话>`

## 环境说明

- 运行环境:仓库内 miniforge venv(`mynote/.venv`,Python 3.13)
- 工作目录:务必在 `mynote/` 下执行工具命令
- 采集引擎:trafilatura 本地抽取(trafilatura 为主;Firecrawl 为可选备用)
- 限速:同域名 30s/次(_系统/tools/politeness.py,collect/discover/add_source 共用)
- 加信源:`.venv/bin/python _系统/tools/add_source.py <网址>`(自动找 RSS 写进 `_系统/_发现源.json`)
- 知识库根:`/Users/jess/Documents/deepseek-harness/default-workspace/mynote/`
