# 检索评测报告 · hybrid

> 生成:2026-12-25 11:14:25 · 评测集 `系统/评测/检索评测.jsonl` · k=5 · mode=hybrid
> 索引:4799 个块 · 文件级(每文件最高 cos 去重)

| 指标 | 值 |
|---|---|
| 查询数 | 46 |
| Hit@1 | 41/46 = 89.1% |
| Hit@5 | 46/46 = 100.0% |
| MRR | 0.942 |

## 未排第 1 的 query

| # | query | 期望 | 首次命中 rank | top1(实际) |
|---:|---|---|---:|---|
| 17 | 子 Agent 与多 Agent 协作 | 002Claude-Code源码教学指南.md, source.md | 2 | source.md |
| 19 | MCP 协议集成 | 002Claude-Code源码教学指南.md, source.md | 2 | source.md |
| 42 | APO 自动化提示词优化 五种方法 | source.md | 3 | 素材库.md |
| 43 | Prompt 优化 四条可抄经验 | source.md | 2 | 素材库.md |
| 45 | ToB 售前 Skills 提示词 案例 | source.md | 2 | 素材库.md |

## 评测集说明

- 一条 query 若命中 `expect` 里任一文件即算 hit。
- 文件级指标: 先取每个文件所有 chunk 的最高相似度, 再排名。
- 建这套评测是为了: 改 chunk/embedding/检索参数前后可对比。

