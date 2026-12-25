---
title: "《AI Agent 架构：从单体到企业级多智能体》阅读地图"
date: 2026-12-25
tags:
  - Agent架构
  - 多智能体
  - 读书笔记
source: https://waylandz.com/ai-agent-book/ · github.com/Kocoro-lab/ai-agent-book
author: Wayland Zhang
status: 已审定稿(2026-12-25,自审通过)
---

# 《AI Agent 架构：从单体到企业级多智能体》阅读地图

> [!abstract] 一句话结论
> Wayland Zhang 的免费开源书：**9 个部分 33 章**，坚持「**模式优先，框架其次**」，用开源实现 Shannon 做参照，从 ReAct 循环一路讲到多 Agent 编排、生产架构、企业治理与 Agentic Coding。

## 基本信息

| 项 | 内容 |
|---|---|
| 作者 | Wayland Zhang (waylandz.com) |
| 在线 | https://waylandz.com/ai-agent-book/ |
| 源码 | https://github.com/Kocoro-lab/ai-agent-book |
| 规模 | 9 Parts · 33 章 + 附录 A/B/C；中文正文约 894 KB |
| 许可 | 内容 CC BY-NC-SA 4.0；Shannon 代码 Apache 2.0 |
| 参考实现 | Shannon (Orchestrator Go · Agent Core Rust · LLM Service Python) |
| 适合谁 | 想「构建」而不是「用」Agent 的后端 / 架构师 / 技术负责人 |
| 前置 | 基本编程 + LLM 基础概念；不需要懂任何特定 Agent 框架 |

## 全书结构(33 章)

| 部分 | 章 |
|---|---|
| Part 1 Agent 基础 | 01 Agent 的本质 · 02 ReAct 循环 |
| Part 2 工具与扩展 | 03 工具调用基础 · 04 MCP 协议详解 · 05 Skills 技能系统 · 06 Hooks 与事件系统 |
| Part 3 上下文与记忆 | 07 上下文工程 · 08 记忆架构 · 09 多轮对话设计 |
| Part 4 单 Agent 模式 | 10 Planning 模式 · 11 Reflection 模式 · 12 Chain-of-Thought |
| Part 5 多 Agent 编排 | 13 编排基础 · 14 DAG 工作流 · 15 Swarm 模式 · 16 Handoff 机制 |
| Part 6 高级推理 | 17 Tree-of-Thoughts · 18 Debate 模式 · 19 Research-Synthesis |
| Part 7 生产架构 | 20 三层架构设计 · 21 Temporal 工作流 · 22 可观测性 |
| Part 8 企业级特性 | 23 Token 预算控制 · 24 策略治理 · 25 安全执行 · 26 多租户设计 |
| Part 9 前沿实践 | 27 Deep-Research · 28 Computer-Use · 29 Agentic-Coding · 30 Background-Agents · 31 分层模型策略 · 32 OpenClaw 时代 · 33 Building-on-the-Harness-ShanClaw |
| 附录 | A 术语表 · B 模式选择指南 · C 常见问题 FAQ |

## 三条阅读路径(书里给的)

- **快速入门(2–3 天)**：Part 1 全部 → 第 03 章 → 第 13 章 → 第 20 章
- **系统学习(2–3 周)**：Part 1–8 顺序阅读，配合 Shannon 代码实践
- **前沿热点(1–2 天)**：第 04 章(MCP) → Computer Use → Agentic Coding

> 注意:书里「前沿热点」那段把 Computer Use 写成第 27 章、Agentic Coding 写成第 28 章，但按书稿文件名 **28 是 Computer-Use、29 是 Agentic-Coding**(27 是 Deep-Research)。这里按文件名校正，读的时候以章名找。

## 核心写法

- **模式优先，框架其次**:每一章都是「先讲问题 → 再讲模式(框架无关) → 看 Shannon 实现 → 对比其它框架」。
- **贯穿全书的实战项目**:一个「智能研究助手(Research Agent)」从 Part 1 简单问答逐步加能力，到 Part 9 变成带浏览器操作 / 代码生成的系统。
- **时效提示**:作者明确标注高变动内容(例如「MCP 规范 v1.0,2026-01」)；核心模式相对稳定，具体 API 以官方文档为准。

## 与库内其它篇

- [[20_知识库/Agent与工具/Harness工程/001_Claude-Code工作流|001 · Claude Code 之父的工作流]] — 看 Claude Code 实际怎么用；这本是更通用的模式层。
- [[20_知识库/Agent与工具/Harness工程/002_Claude-Code源码教学指南|002 · Claude Code 源码教学指南]] — 想读实现时去那篇。
- [[20_知识库/Agent与工具/Harness工程/003_Harness-Engineering学习档案|003 · Harness Engineering 学习档案]] — 概念/实践视角。

## 自审 / 存疑

- 本篇根据书稿 README、目录、章节文件名整理;未逐章通读 33 章正文——**是「阅读地图」，不是全书摘要**。
- 上面说的「9 Parts · 33 章 / 894KB / 阅读路径 / Shannon 三层」来自书稿自述;没有独立验证。
- CC BY-NC-SA 4.0 意味着转载/改编需署名、非商业、同许可;引用注意。

## 来源

- 在线书: https://waylandz.com/ai-agent-book/
- 书稿: https://github.com/Kocoro-lab/ai-agent-book
- 参考实现: https://github.com/Kocoro-lab/Shannon

---

[[20_知识库/Agent与工具/_MOC|Agent与工具 · _MOC]] · [[20_知识库/Agent与工具/Agent实践/_素材库|Agent实践 · 素材库]]
