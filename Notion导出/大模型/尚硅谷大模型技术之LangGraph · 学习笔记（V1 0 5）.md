# 尚硅谷大模型技术之LangGraph · 学习笔记（V1.0.5）

> [!note]
> 📘 本笔记由尚硅谷《大模型技术之LangGraph》原始 Word 讲义（作者：尚硅谷研究院，版本：V1.0.3（合并 V1.0.5 PDF 更新））整理而成，完整保留正文、代码、表格与配图；图片按宽 ≤1000px、WebP 75 压缩；章节编号已按 V1.0.5 PDF 校正，PDF 中删减的小节仍保留 V1.0.3 Word 版内容以保持完整。按「每章一个子页面」组织，并在每章开头补充「本章导读」，便于复习与检索。

# 课程概览

LangGraph 是 LangChain 团队推出的低层级 Agent 编排框架和运行时，用图（Graph）来建模有状态的工作流：节点（Nodes）执行计算，边（Edges）决定流程，状态（State）在节点间传递。本课程从基础概念、环境安装开始，系统讲解 Graph API（State/Reducer、Nodes、Edges、Send、Command、Runtime Context）、高级特性（持久化、流处理、中断、时间旅行、记忆、子图），并给出 Functional API 的完整用法。

- **LangGraph概述**：定位、核心概念（Nodes/Edges/State）、使用场景、与 LangChain 的区别，以及 Pregel、Actors、Channels 架构。
- **快速入门**：环境安装与最小可运行示例。
- **Graph API**：State/Reducer、Nodes、Edges、Send、Command、Runtime Context、可视化、Async 异步编程。
- **高级特性**：持久化、持久化执行、流处理、中断、时间旅行、记忆、子图。
- **Functional API**：@entrypoint/@task、并行执行、调用 Graph/其他入口点、流式传输、重试、缓存、人机协同、短期/长期记忆、常见陷阱。

# 全书结构

| 章 | 主题 | 一句话概括 |
| --- | --- | --- |
| 第 1 章 | LangGraph概述 | 本章介绍 LangGraph 的定位、核心概念（Nodes/Edges/State）、使用场景、与 LangChain 的区别，以及 Pregel、Actors、Channels 等底层架构设计。 |
| 第 2 章 | 快速入门 | 本章完成 LangGraph 的环境安装，并给出一个最小可运行示例。 |
| 第 3 章 | Graph API | 本章系统讲解 Graph API：State/Reducer、Nodes、Edges、Send、Command、Runtime Context、可视化与 Async 异步编程。 |
| 第 4 章 | 高级特性 | 本章覆盖高级特性：持久化、持久化执行、流处理、中断、时间旅行、记忆与子图。 |
| 第 5 章 | Functional API | 本章讲解 Functional API：@entrypoint/@task、并行执行、调用 Graph/其他入口点、流式传输、重试、缓存、人机协同、短期/长期记忆与常见陷阱。 |

# 阅读建议

> [!note] 💡
> - **零基础读者**：按第 1 章 → 第 5 章顺序阅读；第 1 章先建立 Graph/State/Nodes/Edges 的整体概念，第 2 章跑通环境安装和简单示例。
> - **有基础读者**：可重点看第 3 章 Graph API 和第 4 章高级特性；第 5 章 Functional API 适合与 Graph API 对照学习。
> - **运行提示**：环境使用 Python 3.12 与 pip install -U langgraph；第 3～5 章代码较多，建议边读边运行。
> - **配套阅读**：与《尚硅谷大模型技术之LangChain · 学习笔记（V1.0.2）》配合阅读。

[[Notion导出/大模型/尚硅谷大模型技术之LangGraph · 学习笔记（V1 0 5）/第 1 章 · LangGraph概述|第 1 章 · LangGraph概述]]

[[Notion导出/大模型/尚硅谷大模型技术之LangGraph · 学习笔记（V1 0 5）/第 2 章 · 快速入门|第 2 章 · 快速入门]]

[[Notion导出/大模型/尚硅谷大模型技术之LangGraph · 学习笔记（V1 0 5）/第 3 章 · Graph API|第 3 章 · Graph API]]

[[Notion导出/大模型/尚硅谷大模型技术之LangGraph · 学习笔记（V1 0 5）/第 4 章 · 高级特性|第 4 章 · 高级特性]]

[[Notion导出/大模型/尚硅谷大模型技术之LangGraph · 学习笔记（V1 0 5）/第 5 章 · Functional API|第 5 章 · Functional API]]