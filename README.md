# mynote

A personal knowledge base on LLM · agents · harness: local Markdown + git + Obsidian wikilinks.

**English** · [中文](README.zh-CN.md)

Open this folder directly in Obsidian.

## View locally (Obsidian)

1. Open Obsidian → "Open folder as vault" → pick the **`mynote/` folder itself** (not its parent)
2. Start from [总索引 (master index)](总索引.md) or `20知识库/<category>/<topic>/MOC.md`
3. Obsidian creates `.obsidian/` on first open; `workspace*.json` / cache are gitignored

## Start here

- [总索引](总索引.md) — directory map and quick start
- [分类体系规划](分类体系规划.md) — how categories / topics are split
- [工作流规格](系统/工作流.md) — triggers, the nine-column material table, status flow, red lines
- [架构](系统/架构.md) — five layers · single source of truth
- [复盘](系统/复盘.md) — lessons & self-improvement

## Layout

| Path | What it is |
|---|---|
| `20知识库/` | The knowledge tree: `category/topic/document.md`; each category has `00目录.md` + `MOC.md`, each topic has `素材库.md` |
| `原始素材/` | Raw captured text (one folder per item: `source.md` + `meta.json`); includes full texts of three books |
| `系统/` | Operating system: workflow spec, discovery config & reports, tools, venv |
| `总索引.md` / `分类体系规划.md` | Entry point and classification rules |

## Principles

1. **Humans decide**: material goes into `素材库.md` (9 columns, status = 待阅); only after your approval is it written as a knowledge note
2. **Two-level knowledge tree**: `20知识库/<category>/<topic>/<document>.md`
3. **Keep the raw text**: captures land in `原始素材/` first — fidelity red line (no fabrication)
4. **Rate limit**: 30 s per domain (`系统/tools/politeness.py`), to avoid IP bans

## Common commands (run from the mynote/ root)

```bash
.venv/bin/python 系统/tools/collect.py "<url>" --theme "Harness工程"   # capture one link
.venv/bin/python 系统/tools/search.py "<question>" -k 5                # semantic search
.venv/bin/python 系统/tools/discover.py                                # multi-source discovery
.venv/bin/python 系统/tools/addsource.py <url>                        # add a source
```

Scheduled tasks: 02:00 GitHub AI tools digest · 03:00 AI article discovery · 04:00 book update check.

See [总索引](总索引.md) for details.
