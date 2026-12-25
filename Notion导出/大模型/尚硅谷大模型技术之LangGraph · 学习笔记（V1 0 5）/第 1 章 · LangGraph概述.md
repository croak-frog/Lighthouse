# 第 1 章 · LangGraph概述

> [!note]
> 🎯 **本章导读**：本章介绍 LangGraph 的定位、核心概念（Nodes/Edges/State）、使用场景、与 LangChain 的区别，以及 Pregel、Actors、Channels 等底层架构设计。

## 1.1 什么是LangGraph

LangGraph 是一个低级编排框架和运行时环境，用于构建、管理和部署长期运行的有状态智能体（agents）。核心理念是将 Agent 工作流建模为图（Graph），其中：

- 节点（Nodes）：代表计算单元，可以是 LLM 调用、工具执行或任何自定义逻辑
- 边（Edges）：定义节点之间的转换逻辑，决定执行流程
- 状态（State）：在整个图执行过程中共享和传递的数据

![langgraph-image1.webp](../../attachments/6244a39e-fa98-4c48-951d-0dc735d8928b/langgraph-image1.webp)

LangGraph提供了构建生产级智能体应用的核心能力：

- 持久化执行：构建能够从故障中恢复并长时间运行的智能体
- 人机协作：在任何时刻检查和修改智能体状态
- 记忆管理：支持短期工作记忆和跨会话的长期记忆
- 流式处理：专为流式工作流设计
- 生产级部署：为有状态、长期运行的工作流提供可扩展的基础设施

LangGraph 可独立使用，也可与 LangChain、LangSmith 无缝集成。

LangGraph与LangChain的高级抽象不同，它提供了更细粒度的控制，让开发者能够精确控制智能体的执行流程，适合需要定制化编排的复杂应用场景。

- GitHub地址：https://github.com/langchain-ai/langgraph
- 官方文档：https://docs.langchain.com/oss/python/langgraph/overview

## 1.2 为什么需要LangGraph

随着应用复杂度的提升，传统的 Agent 框架往往面临着状态管理混乱、执行流程不可控、错误恢复困难等挑战。大语言模型的使用不仅仅是作为执行工具，而更多作为推理引擎的需求在日益增长。这种转变带来的是**更多的重复（循环）**和**复杂条件**的交互需求，这就导致基于LCEL 的线性序列构建方式在构建更复杂、更智能的系统时显示出了明显的局限性。

LangGraph 作为 LangChain 团队推出的新一代 Agent 框架，通过引入图计算模型和状态机理念，为构建生产级 AI Agent 提供了全新的解决方案。

## 1.3 LangGraph使用场景

- 复杂的多智能体系统
- 需要长期记忆的应用
- 需要人工审核的工作流
- 后台处理任务和实时交互
- 需要精细控制的定制化智能体编排

## 1.4 与LangChain区别

| 特性 | LangGraph | LangChain |
| --- | --- | --- |
| 抽象级别 | 低级，提供细粒度控制 | 高级，提供开箱即用的链 |
| 状态管理 | 内置状态机和检查点 | 需要自行管理状态 |
| 执行模型 | 基于图的并行执行 | 线性链式执行 |
| 持久化 | 原生支持 | 需要额外实现 |
| 适用场景 | 复杂、有状态的工作流 | 简单的链式调用 |

## 1.5 LangGraph架构设计

#### 1）Pregel 架构

LangGraph 的运行时基于 Google 的 Pregel 算法，这是一种用于大规模并行图计算的模型。执行过程分为三个阶段：

#### （1）Plan（规划）：确定本轮要执行的节点

#### （2）Execution（执行）：并行执行所有选中的节点

#### （3）Update（更新）：将节点输出更新到通道（channels）

每个执行轮次称为一个”超步（super-step）”，系统会持续迭代直到没有节点需要执行。

#### 2）Actors (PregelNode)

订阅通道、读取和写入数据的节点，实现LangChain的Runnable接口。

#### 3）Channels（通道）

用于actors之间通信，包括：

- LastValue：存储最后发送的值
- Topic：可配置的发布-订阅主题
- BinaryOperatorAggregate：用于聚合操作