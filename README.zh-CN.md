# mynote

大模型 · Agent · Harness 方向的个人知识库：本地 markdown + git + Obsidian 双链。

[English](README.md) · **中文**

Obsidian 直接打开这个目录即可。

## 本地看(Obsidian)

1. 打开 Obsidian →「Open folder as vault」→ 选 **`mynote/` 这个目录本身**(不是它的父目录)
2. 从 [总索引](总索引.md) 或 `20知识库/<大类>/<主题>/MOC.md` 开始读
3. 首次打开会生成 `.obsidian/`(界面配置);`workspace*.json` / cache 不入 git

## 从这里看

- [总索引](总索引.md) — 目录结构与快速上手
- [分类体系规划](分类体系规划.md) — 大类/主题怎么划
- [工作流规格](系统/工作流.md) — 触发词、素材表九列规格、状态流转、红线
- [架构](系统/架构.md) — 五层架构 · 单一事实源
- [复盘](系统/复盘.md) — 经验与自改进

## 目录

| 路径 | 是什么 |
|---|---|
| `20知识库/` | 知识本体：`大类/主题/文档.md`;每大类 `00目录.md` + `MOC.md`,每主题 `素材库.md` |
| `原始素材/` | 抓取原文落盘(一素材一子目录:source.md + meta.json);含三本书全文 |
| `系统/` | 运行系统:工作流规格、发现配置与报告、tools、venv |
| `总索引.md` / `分类体系规划.md` | 入口与分类规则 |

## 原则

1. **人只做裁决**:素材先进 `素材库.md`(九列,状态=待阅),人认可才写成知识篇
2. **知识树两层**:`20知识库/<大类>/<主题>/<文档>.md`
3. **抓取留原文**:所有采集先落 `原始素材/`,忠实性红线(不编造)
4. **限速**:同域名 30s 一次(`系统/tools/politeness.py`),防封 IP

## 常用命令(在 mynote/ 根目录跑)

```bash
.venv/bin/python 系统/tools/collect.py "<url>" --theme "Harness工程"   # 采集
.venv/bin/python 系统/tools/search.py "<问题>" -k 5                    # 语义检索
.venv/bin/python 系统/tools/discover.py                                # 多源发现
.venv/bin/python 系统/tools/addsource.py <网址>                        # 加信源
```

定时任务:02:00 GitHub AI 小工具 · 03:00 AI 文章检索 · 04:00 三本书更新检查。

详见 [总索引](总索引.md)。
