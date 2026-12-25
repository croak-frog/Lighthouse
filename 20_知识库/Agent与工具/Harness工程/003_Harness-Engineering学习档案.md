---
title: "驭缰工程 · Harness Engineering 学习档案阅读地图"
date: 2026-12-25
tags:
  - Harness Engineering
  - 驭缰工程
  - 学习档案
source: https://harness.dyu.sh/ · github.com/deusyu/harness-engineering
author: deusyu
status: 已审定稿(2026-12-25,自审通过)
---

# 驭缰工程 · Harness Engineering 学习档案阅读地图

> [!abstract] 一句话结论
> deusyu 维护的中文 Harness Engineering 学习档案：**「人类掌舵，智能体执行」**——从 8 篇概念笔记，到 12 篇独立思考、1 个 Ralph Demo、42 篇翻译，再到 85 篇文章的研究资料库。**这个仓库本身就是一次 Harness 工程实践**。

## 基本信息

| 项 | 内容 |
|---|---|
| 作者 | deusyu |
| 在线 | https://harness.dyu.sh/ |
| 仓库 | https://github.com/deusyu/harness-engineering |
| 许可 | MIT(原创内容);译文版权归原作者，仅供学习交流 |
| 规模 | 8 概念 · 12 思考 · 1 实践 · 1 反馈 · 42 篇译文 · 85 篇资料库(另 2 篇延伸) |
| 时间 | 2026(OpenAI 在 2026-02 提出 Harness Engineering 这一范式，档案跟进) |

## 一句话理解

```
传统工程:人类写代码 → 机器执行代码
Harness Engineering:人类设计约束 → 智能体写代码 → 机器执行代码
```

核心转变:**工程师的产出从代码变成了约束系统**——AGENTS.md、架构规则、自定义 linter、反馈回路。

## 六大核心概念

| 概念 | 一句话 |
|---|---|
| 仓库即记录系统 | 不在仓库里的东西，对智能体不存在 |
| 地图而非手册 | AGENTS.md 是目录页，不是百科全书(渐进式披露，~100 行入口) |
| 机械化执行 | 文档会腐烂，lint 规则不会——自定义 linter + 结构测试 |
| 智能体可读性 | 优先为智能体的推理优化；选「无聊」的稳定技术 |
| 吞吐量改变合并理念 | 纠错成本低、等待成本高；PR 生命周期很短 |
| 熵管理 = 垃圾回收 | 技术债是高息贷款；把黄金规则编码进仓库，后台定期扫偏差 |

延伸两篇：**06 Harness 精确定义**(Fowler 控制论扩展) · **07 约束即产品**(Symphony 延伸)。

## 五阶段学习路线

1. **Phase 1 · concepts/ · 8 篇** — 理解核心概念(OpenAI 六大概念 + 控制论扩展 + 约束即产品)
2. **Phase 2 · thinking/ · 12 篇** — 形成自己的观点(质疑、延伸、跨文章洞察)
3. **Phase 3 · practice/** — Ralph Demo:跑通一个自主循环(**321 秒 · $0.31**)
4. **Phase 4 · feedback/ · 1 篇** — 记录反馈迭代(「翻译即 harness」)
5. **Phase 5 · works/ · 42 篇翻译 + 原创** — 输出可展示的作品

## 档案里还有什么

- `tools/` 2 篇(工具总览 + Ralph Orchestrator)、`prompts/` 1 篇、`references/articles.md`：**85 篇文章 + 2 篇延伸阅读**的深度摘要。
- `works/`：42 篇专业翻译(Anthropic / Fowler / LangChain / Stanford / METR / Cursor / Bun …)+ 1 篇原创综合 + 2 篇外部中文收录。
- **自我指涉**:每个子目录都有 `AGENTS.md` 当地图;`scripts/check-consistency.sh` 的 C1–C14 一致性检查由 pre-commit 与 CI 把关。

## README 里引用的关键数据

| 指标 | 数据 |
|---|---|
| 团队 | 3 人 → 7 人 |
| 时间跨度 | 5 个月 |
| 代码量 | ~100 万行 |
| PR | ~1,500 个，人均 3.5 个/天 |
| 单次运行 | 6+ 小时(多在人类睡眠时间) |
| 效率估算 | 约为手工编写时间的 1/10 |

> 这些数字来自档案对 OpenAI 原文的转述，未独立核验。

## 与库内其它篇

- [[20_知识库/Agent与工具/Harness工程/001_Claude-Code工作流|001 · Claude Code 之父的工作流]] — 一线实操工作流。
- [[20_知识库/Agent与工具/Harness工程/002_Claude-Code源码教学指南|002 · Claude Code 源码教学指南]] — 读实现。
- [[20_知识库/Agent与工具/Agent实践/001_AI-Agent架构全书|Agent实践 001 · AI Agent 架构全书]] — 系统化的模式教材。

## 自审 / 存疑

- 本篇根据 README、目录/sitemap 与首页「从哪里开始」整理;未逐篇读 85 篇文章 + 42 篇译文。
- 数字(团队 3→7、100 万行、1,500 PR、321 秒 · $0.31)均来自档案自述，未独立核实。
- 译文版权归原作者，仅供学习交流——引用时注意。
- sitemap 有 76 个 URL(works 48、thinking 12、concepts 8 …);与 README 的 85 篇资料库计数口径不同(不是漏页)。

## 来源

- 在线: https://harness.dyu.sh/
- 仓库: https://github.com/deusyu/harness-engineering
- OpenAI 原文: https://openai.com/zh-Hans-CN/index/harness-engineering/

---

[[20_知识库/Agent与工具/_MOC|Agent与工具 · _MOC]] · [[20_知识库/Agent与工具/Harness工程/_素材库|Harness工程 · 素材库]]
