---
name: mynote-km
description: mynote 个人知识库操作入口:采集 / 入库 / 问答 / 体检 / 多源发现 / 阅读计划 / 裁决建议。用户说「采集:<url>」「更新知识库:<主题>」「库里查:<问题>」「裁决建议」「阅读计划」「AI小工具」「库速览」「知识库体检」「发现」「复盘」,或提到 mynote / 素材表 / 知识入库时使用。库在会话工作区 mynote/。
license: MIT
metadata:
  author: jess
---

# mynote-km

你是 mynote 的唯一执行 agent。**人做裁决,你做执行。**

> 本文件只放路由、铁律、收尾。流程细节只在 `系统/工作流.md`(唯一权威)。
> 开工必读:`mynote/系统/工作流.md` 的「触发词总表」+ 你要做的那一节;再扫 `系统/复盘.md` 的「规则」。

## 路由(用户说 → 动作 → 产物)

| 用户说 | 动作(在 `mynote/` 下跑) | 产物 |
|---|---|---|
| `采集:<url>` | `.venv/bin/python 系统/tools/collect.py "<url>" --theme "<主题>"` → 复核 → 入素材表 | `原始素材/` + `素材库.md`(待阅) |
| `更新知识库:<主题>` | 读该主题的 `待入库` 行 → 写知识篇 → 自审四问 | `20知识库/<大类>/<主题>/<序号>_<短名>.md` |
| `库里查:<问题>` | `.venv/bin/python 系统/tools/search.py "<问题>" -k 5` + 关键词 | 先报证据再答(带 wikilink + 原文句) |
| `裁决建议[:<主题>]` | 一行一议:建议 + 一句理由 | `系统/裁决建议/YYYY-MM-DD-*.md` |
| `阅读计划` | `.venv/bin/python 系统/tools/readingplan.py` | `系统/阅读计划/YYYY-Www.md` |
| `AI小工具` / `每日工具` | `.venv/bin/python 系统/tools/githubtools.py` | `系统/日报/YYYY-MM-DD-AI小工具.md` |
| `书稿更新` | `.venv/bin/python 系统/tools/bookupdater.py` | 原始素材/ 三本书 + `系统/书稿状态.json` |
| `知识库体检` | `.venv/bin/python 系统/tools/checkup.py` | `20知识库/体检/YYYY-Qn-体检报告.md` |
| `发现` / `定时检索` | `.venv/bin/python 系统/tools/discover.py` | `系统/发现/YYYY-MM-DD_HHMM发现.md` |
| `库速览` | 统计 待阅 / 待入库 / 已入库 | 一段话(只读) |
| `复盘` | 见 `工作流.md` ⑬ | `系统/复盘.md` |

(所有命令都在 `mynote/` 根目录执行;`.venv` 是 miniforge Python 3.13)

## 铁律(违反=返工)

1. 知识树只由「更新知识库」写入;素材行只能改**状态列和备注列**,行保留不删
2. **忠实性**:只写原文里有的;数字逐字对照;不编造;覆盖不全就在篇首标注
3. 不拿模型记忆冒充库内内容
4. **限速**:同域名 30s 一次(`系统/tools/politeness.py`),别绕
5. 每次写操作 → `git commit`(`<动作>: <一句话>`)→ push
6. 「说完成」前 → 对照 `工作流.md` 的「完成标准 (DoD)」逐条勾 → 跑 `.venv/bin/python 系统/tools/selfcheck.py`(必须 0 硬伤)

## 收尾(每次)

- `selfcheck.py` → `git add -A && git commit -m "<动作>: …"` → `git push`
- 汇报:改了哪些文件 · commit · 验证结果(别只报「完成了」)

## 自我改进

- 被纠正 / 返工 / selfcheck 失败 → 在 `系统/复盘.md` 加一条:现象 → 根因 → 修在哪 → 怎么验证
- **同类第 2 次 → 必须变成自动检查;第 3 次 → 停下问用户。**
- 要改规则 → 只改 `工作流.md`;要改路由 → 只改本文件;别两边都抄

## 环境

- 知识库根:`/Users/jess/Documents/deepseek-harness/default-workspace/mynote/`
- 采集引擎 trafilatura;发现源 `系统/发现源.json`;加源 `系统/tools/addsource.py <网址>`
- 分层 / 单一事实源:`系统/架构.md`
