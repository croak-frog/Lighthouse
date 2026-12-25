# 尚硅谷大模型技术之LangChain · 学习笔记（V1.0.2）

> [!note]
> 📘 本笔记由尚硅谷《大模型技术之LangChain》原始 Word 讲义（作者：尚硅谷研究院，版本：V1.0.2）整理而成，完整保留正文、代码、表格与正文中的原始配图。按「每章一个子页面」组织，并在每章开头补充「本章导读」，便于复习与检索。 配图已按宽 ≤1000px、WebP 75 压缩。

# 课程概览

本课程系统讲解 **LangChain** 框架在大模型应用开发中的核心组件与工程实践，主线从大模型与 LangChain 的基本概念，延伸到 **Model I/O、Chains、Retrieval、Agents** 四个核心模块。

- **LangChain 概述**：大模型与大语言模型、LangChain 的定位/架构/开发场景与核心组件总览。
- **Model I/O**：在线/本地模型调用、Prompt Template、Output Parsers 与 Structured Outputs。
- **Chains**：Runnable/LCEL 与 RunnableSequence、Parallel、Lambda、Passthrough、Branch、WithFallbacks。
- **Retrieval**：RAG 流程、文档加载/切分/嵌入、Milvus 向量库以及检索与生成。
- **Agents**：Tools、Agent 构建、LangSmith、记忆、MCP 与监督者模式多 Agent 架构。

# 全书结构

| 章 | 主题 | 一句话概括 |
| --- | --- | --- |
| 第 1 章 | LangChain概述 | 本章从大模型/大语言模型的概念讲起，介绍 LangChain 的定位、架构、开发场景与核心组件（Model I/O、Chains、Retrieval、Agents）。 |
| 第 2 章 | Model I/O | 本章聚焦 Model I/O：在线/本地模型调用、Prompt Template、Output Parsers 与 Structured Outputs。 |
| 第 3 章 | Chains | 本章聚焦 Chains：Runnable/LCEL 及 RunnableSequence、RunnableParallel、RunnableLambda、RunnablePassthrough、RunnableBranch、RunnableWithFallbacks。 |
| 第 4 章 | Retrieval | 本章聚焦 Retrieval：RAG 的动机与流程、文档加载/切分/嵌入、Milvus 向量库、检索与生成。 |
| 第 5 章 | Agents | 本章聚焦 Agents：Agent 组成、Tools 创建与绑定、Agent 构建、LangSmith、记忆、MCP 与监督者模式多 Agent 架构。 |

# 阅读建议

> [!note] 💡
> - **零基础读者**：按第 1 章 → 第 5 章顺序阅读；第 2、4、5 章代码较多，建议边读边运行。
> - **有基础读者**：可先看第 2 章 Model I/O，再按需阅读第 3～5 章的 Chains / Retrieval / Agents。
> - **运行提示**：第 2 章涉及在线模型 API-Key 管理与本地模型 Ollama；第 4 章涉及 Milvus 向量库，运行前先准备好对应环境。

[[Notion导出/大模型/尚硅谷大模型技术之LangChain · 学习笔记（V1 0 2）/第 1 章 · LangChain概述|第 1 章 · LangChain概述]]

[[Notion导出/大模型/尚硅谷大模型技术之LangChain · 学习笔记（V1 0 2）/第 2 章 · Model I O|第 2 章 · Model I/O]]

[[Notion导出/大模型/尚硅谷大模型技术之LangChain · 学习笔记（V1 0 2）/第 3 章 · Chains|第 3 章 · Chains]]

[[Notion导出/大模型/尚硅谷大模型技术之LangChain · 学习笔记（V1 0 2）/第 4 章 · Retrieval|第 4 章 · Retrieval]]

[[Notion导出/大模型/尚硅谷大模型技术之LangChain · 学习笔记（V1 0 2）/第 5 章 · Agents|第 5 章 · Agents]]