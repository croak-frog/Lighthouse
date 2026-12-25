---
title: "Claude Code 源码教学指南(20 章)阅读地图"
date: 2026-12-25
tags:
  - Claude Code
  - 源码阅读
  - Agent Harness
source: https://zhu1090093659.github.io/claude-code-cookbook/books/ · github.com/zhu1090093659/claude-code-cookbook
author: zhu1090093659
status: 已审定稿(2026-12-25,自审通过)
---

# Claude Code 源码教学指南(20 章)阅读地图

> [!abstract] 一句话结论
> 一份中英双语的 **Claude Code 源码从 0 到 1 教学指南**：20 章按「先骨架 → 再引擎 → 后扩展」的顺序拆开 Claude Code 的整体架构、核心模块和执行流程。**不是官方文档，需自备合法源码副本对照读**。

## 基本信息

| 项 | 内容 |
|---|---|
| 作者 | zhu1090093659 (GitHub) |
| 在线 | https://zhu1090093659.github.io/claude-code-cookbook/books/ |
| 仓库 | https://github.com/zhu1090093659/claude-code-cookbook (原 claude-code 改名) |
| 规模 | 20 章中文 + 20 章英文;仓库另有 docs/、conversations/、.vitepress/ |
| 许可 | MIT(copyright 2026 claude-code-book contributors) |
| 重要前提 | 仓库**不再分发上游源码**;要对照真实代码需自备合法取得的 Claude Code 源码副本 |

## 20 章目录

| # | 章 |
|---|---|
| 01 | 项目总览与架构设计 |
| 02 | 启动流程与初始化 |
| 03 | 核心类型体系 |
| 04 | 状态管理机制 |
| 05 | Agent 循环引擎 |
| 06 | 工具系统深度剖析 |
| 07 | 权限与安全模型 |
| 08 | 命令系统 |
| 09 | QueryEngine 与 SDK 接口 |
| 10 | 自研终端 UI 框架 Ink |
| 11 | REPL 交互式会话 |
| 12 | 组件库与设计系统 |
| 13 | Hooks 层业务逻辑桥梁 |
| 14 | 上下文构建与系统提示 |
| 15 | MCP 协议集成 |
| 16 | 子 Agent 与多 Agent 协作 |
| 17 | Skills 与插件系统 |
| 18 | 服务层 API 分析与 LSP |
| 19 | 配置系统与 Hooks 机制 |
| 20 | 周边功能与工具集 |

## 书里的阅读建议

- 先读 **第 1–4 章**：把系统骨架、启动路径、核心类型体系过一遍。
- 再读 **第 5–9 章**：理解 Claude Code 真正「跑起来」的机制（Agent 循环、工具、权限、命令、QueryEngine）。
- 第 10 章起：UI、会话、Hooks、MCP 等扩展机制——**读完前九章再来更顺**。
- 原话:「最适合的阅读方式不是随机点开，而是顺着章节编号往下走」。

## 仓库里还有什么

- `conversations/`：作者与 Claude Code 的原始对话记录——**这套指南本身是怎么写出来的**（用了 `spec_driven_develop` skill 先规划后写作）。
- `docs/`：分析文档、任务规划、进度记录。
- `.vitepress/`：阅读站点的 VitePress 配置。
- 站点同时提供英文版（20 章）。

## 与库内其它篇

- [[20_知识库/Agent与工具/Harness工程/001_Claude-Code工作流|001 · Claude Code 之父的工作流]] — 先看「怎么用」，再看这篇「怎么实现」。
- [[20_知识库/Agent与工具/Harness工程/003_Harness-Engineering学习档案|003 · Harness Engineering 学习档案]] — harness 概念/生态的中文档案。
- [[20_知识库/Agent与工具/Agent实践/001_AI-Agent架构全书|Agent实践 001 · AI Agent 架构全书]] — 更抽象的模式层。

## 自审 / 存疑

- 本篇依托仓库的 `books/index.md`(目录+阅读建议) 与 20 个中文章节文件名;未逐章通读。
- 指南是社区教学材料、不是 Anthropic 官方文档;源码会随版本变化，读时以手上那份源码为准。
- 仓库说明明确:不附带上游源码，需自备合法副本。
- 站点 URL 里的 `claude-code-cookbook` 与 GitHub 仓库曾用名 `claude-code` 指同一项目(改名并重定向)。

## 来源

- 目录页: https://zhu1090093659.github.io/claude-code-cookbook/books/
- 仓库: https://github.com/zhu1090093659/claude-code-cookbook

---

[[20_知识库/Agent与工具/_MOC|Agent与工具 · _MOC]] · [[20_知识库/Agent与工具/Harness工程/_素材库|Harness工程 · 素材库]]
