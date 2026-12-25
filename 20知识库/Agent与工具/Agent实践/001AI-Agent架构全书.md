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

- [[20知识库/Agent与工具/Harness工程/001Claude-Code工作流|001 · Claude Code 之父的工作流]] — 看 Claude Code 实际怎么用；这本是更通用的模式层。
- [[20知识库/Agent与工具/Harness工程/002Claude-Code源码教学指南|002 · Claude Code 源码教学指南]] — 想读实现时去那篇。
- [[20知识库/Agent与工具/Harness工程/003Harness-Engineering学习档案|003 · Harness Engineering 学习档案]] — 概念/实践视角。

## 正文整理（逐章提炼）

全书是一条逐层加固的路线：Agent 的能力来自 LLM 大脑、工具、记忆与自主性，运行核心是 ReAct 循环；可靠性则靠上下文工程、工具与技能生态、单/多 Agent 模式、生产架构和企业治理一层层补上，最后收敛为本地 Harness 与平台化形态。

### Part 1：Agent 基础

**核心主张**：Agent 的分水岭不是更会聊天，而是能在“目标—工具—记忆—授权—确认—审计”的闭环里安全地做事。自主性可按 L0–L5 划分，本书聚焦 L2–L4；越自主不等于越好，应选目标明确、步骤可拆、结果可验证的任务。ReAct 以“思考→行动→观察”把单次回答变成可迭代、可纠错的循环，但循环本身不保证正确。生产可用取决于终止条件和预算护栏：任务完成、结果收敛、最大轮数、用户中断之外，还要有预算与超时的硬限制。

- 第1章 Agent 的本质：给出四组件（LLM 大脑、Tools 手脚、Memory 记忆、Autonomy 主见）与 L0–L5 自主性谱系，对照 Chatbot“你说一句它动一句”的模式，强调按场景边界决定 Agent 形态。
- 第2章 ReAct 循环：循环为 Reason→Act→Observe，六类终止条件包括用户中断、任务完成、结果收敛、最大轮数，以及预算耗尽、超时两类硬护栏；生产配置用 MaxIterations（建议 10–15）、MinIterations 防偷懒、ObservationWindow 控上下文，并靠结果收敛提前停、要求“有证据再收工”。

### Part 2：工具与扩展

**核心主张**：工具调用用 JSON Schema 声明元数据、参数与执行逻辑，把 LLM 从“会说”变成“能做”；description 质量、参数校验、超时、限流和结构化错误直接决定可用性，可选工具宜按任务过滤到约 3–5 个。MCP 统一工具的发现、调用与授权，像工具的 USB 接口，但它不会让差工具变好，安全要靠域名白名单、响应大小与超时、熔断。Skills 把 System Prompt、工具白名单和参数约束打包复用，并用渐进式披露缓解上下文膨胀。Hooks 与事件系统提供可观测、可控制、可扩展三类能力，事件要分级持久化，Hook 必须非阻塞。

- 第3章 工具调用基础：工具由元数据、参数 schema、执行逻辑三部分组成；Function Calling 是结构化输出，执行前要做参数校验与修正，执行后把结果回灌上下文；多工具时按任务过滤，并在工具级/滑动窗口两层限流，避免只写逻辑不管超时和安全。
- 第4章 MCP 协议详解：Client/Server 分工，Tools 与 Resources 是核心对象，协议统一发现与调用；Shannon 采用简化版 HTTP 远程工具，叠加 SSRF 防护、熔断和动态工具工厂；主要风险是 Prompt Injection、工具权限组合攻击与仿冒 Server，需白名单、限响应体、短超时、不盲信工具输出。
- 第5章 Skills 技能系统：Shannon 的 Presets 是角色配置字典（Prompt+工具权限+参数约束）；Agent Skills 则是目录 + SKILL.md + 可选用例/脚本，启动只加载 name/description（约 30–50 tokens/skill），匹配后再加载正文（<5k tokens）、扩展文件按需加载；Skills 提供“手册”，与提供“管道”的 MCP 互补。
- 第6章 Hooks 与事件系统：事件覆盖工作流生命周期、执行状态、控制信号与 LLM 事件，按重要性分级推流（SSE）和持久化；暂停/恢复/取消走 Temporal Signal 与检查点；人工审批可按策略触发并支持超时拒绝；Hook 入队满就丢，不能阻塞主流程。

### Part 3：上下文与记忆

**核心主张**：上下文窗口是 LLM 的 RAM，难点不在扩容而在“此刻该放什么”；Context Rot 说明 token 越多、信息利用效率越低，窗口大不等于效果好。可复用的四策略是 Write（外写 scratchpad/文件）、Select（即时检索、渐进式披露）、Compress（压实摘要，保留前 3 条+中间摘要+后 20 条，使用率约 75% 触发、压到约 37.5%）、Isolate（子 Agent 独立窗口，只回传 1–2k token 精华）。Prompt Cache 通过稳定前缀、只追加上下文、稳定工具定义，让缓存读取按 Claude 计价为 0.1x（约省 90%）。长期记忆靠 PostgreSQL+Redis+Qdrant 分层存储，Recent/Semantic/Summary 融合检索；多轮会话还要处理租户隔离、PII、幂等与去重。

- 第7章 上下文工程：从 Prompt Engineering 转向管理整个信息系统；Write/Select/Compress/Isolate 四策略各自有适用问题（超限、成本、丢失、噪音）；压缩要可恢复、优先清工具结果、保留错误上下文；Prompt Cache 失效多因前缀变化、动态增删工具或历史被改写。
- 第8章 记忆架构：向量相似度检索不是精确匹配；写入前以约 95% 相似度去重，长回答按 2000 tokens、200 overlap 分块并共享 qa_id；分层检索取最近约 5 条+语义 3 条+摘要 2 条，去重后总量控制在 10 条左右；还应过滤低价值内容、用 _source 标记来源、做 Agent/租户隔离与 PII 脱敏。
- 第9章 多轮对话设计：用 LRU 本地缓存+Redis 持久化组成两级 Session 架构，按 token 预算做滑动窗口填充；PII 在存储前脱敏，标题生成要幂等并可降级；MMR（λ=0.7）平衡相关性与多样性；外部依赖用 Circuit Breaker 降级，Session 未找到返回 NotFound 而非 Unauthorized。

### Part 4：单 Agent 模式

**核心主张**：单 Agent 的三件套是 Planning（拆解与覆盖评估）、Reflection（评估—反馈—重试）与 CoT（把隐式推理外显）。Planning 用 Produces/Consumes 声明依赖、用 Boundaries 防范围重叠，按依赖拓扑执行，以覆盖率（约 85%）加确定性护栏决定继续还是停止。Reflection 只对高价值输出启用，典型 MaxRetries=1–2、ConfidenceThreshold=0.7，反馈要具体，失败时优雅降级返回原结果。CoT 强制逐步推理并做步骤解析、置信度评估和低置信度处理，适合多步推理与需要审计的任务，不适合简单或创意任务。三者都以迭代上限、预算和确定性规则兜底。

- 第10章 Planning 模式：先分解子任务，声明产出/消费与边界，再按并行、串行或 DAG 执行；覆盖度评估由 LLM 判断加确定性规则双保险（首轮低覆盖必续、有关键缺口且未达上限必续、到最大轮次必停）；还可生成补充查询。
- 第11章 Reflection 模式：流程是“评估输出→生成反馈→带反馈重试”，质量分布是重点而不是平均分；除 LLM 评分外还可用确定性护栏；要防阈值过高、评估用贵模型、模糊反馈、失败即报错和无限循环。
- 第12章 Chain-of-Thought：在 Prompt 中明确 step by step 与步骤格式，解析步骤并提取最终答案，用步骤数、逻辑词与结构化标记估计置信度，低于 0.7 时请求澄清并用一半预算重新生成；主要风险是过度分步、推理与事实混淆、置信度虚高和格式不一致，也应与 ReAct 的“边想边做”区分。

### Part 5：多 Agent 编排

**核心主张**：多 Agent 通常多消耗 3–10 倍 token，只有在上下文隔离、并行化、专业化三类信号明确时才划算；拆分应按上下文边界而非按角色，否则会出现“电话游戏”。Orchestrator 的职责是 Decompose→Dispatch→Coordinate→Synthesize，路由为 SimpleTask（复杂度 <0.3 且单子任务、无工具）→Swarm（显式要求或需动态协作）→默认 DAG；并行用信号量限并发（默认 5），串行靠 previous_results 传递，混合按依赖等待。DAG 是静态依赖图，Swarm 是 Lead 事件循环驱动的动态编排；Handoff 解决数据怎样流。DAG 与 Swarm 的差别尤其在于：DAG 的 Agent 固定、不能中途改计划，Swarm 可动态 spawn、revise_plan、idle 后 reassign、实时处理 human_input，并由 Lead 读文件做零成本验证。

- 第13章 编排基础：单 Agent 的三大硬伤是串行低效、通才不专、无冗余；三个有效场景为上下文隔离、并行化、专业化；路由决策之外还要做结果预处理与综合、成本控制和模型分层，并警惕按角色拆分、过度并行、忽略失败任务、综合时丢信息。
- 第14章 DAG 工作流：用有向无环图表达 Subtask 依赖，通过拓扑排序找可执行任务；Parallel/Sequential/Hybrid 由依赖自动选择；在 Temporal 单线程模型下无需加锁，但必须只用确定性 API，依赖等待要用增量超时检查而非死等整个超时；并发度、超时和结果传递都可配置。
- 第15章 Swarm 模式：Lead 三阶段为初始规划→事件循环（idle、completed、每 2 分钟的 checkpoint、human_input）→关闭合成；Lead 有 12 类 Action，可 spawn/assign/cancel/revise_plan/read 文件；Worker 跑独立 ReAct，空闲后可接新任务；共享 Workspace + P2P Mailbox 支撑协作；16 个 Agent 写 C 编译器的实验表明纯去中心化在单体任务上会失控。
- 第16章 Handoff 机制：三种交接由简到繁为 previous_results 注入、Workspace+Topic 共享、Mailbox P2P 协商，多数场景前两层够用；Plan IO 用 Produces/Consumes 声明数据流，生产者集合验证可提前发现等待不存在主题的问题；工作空间要带 SinceSeq，等待用指数退避，写入时间用 workflow.Now() 保持重放一致。

### Part 6：高级推理

**核心主张**：三类需要“更用力思考”的问题分别对应多路径探索（ToT）、多视角对抗（Debate）和多源整合（Research-Synthesis）。ToT 用节点、Best-First Search、评分剪枝与回溯；默认 MaxDepth=3、BranchingFactor=3、PruningThreshold=0.3、ExplorationBudget=15，最坏节点数会按分支因子的深度次方增长，只适合真需试错的开放问题。Debate 往往用 3 个左右的对立+中立视角、2–3 轮互驳和共识检测，最后由主持人、投票或综合收束；设计不好就是浪费 token，且必须保留少数派。Research-Synthesis 按“规划→并行研究→覆盖率评估→迭代补充→综合报告”进行，覆盖率未达阈值（约 80%–85%）继续，最多 3 轮；关键是把“承认缺口”与真实覆盖分开。高级模式成本高，应从问题结构选择而不是越复杂越好。

- 第17章 Tree-of-Thoughts：CoT 是一条链，ToT 是可分支、可回溯的树；每步打分、低分剪枝、优先扩展高分节点，到达解或死路即终止；评估可用启发式或 LLM，前者快而粗、后者准而贵；要防分支爆炸、过度剪枝、评估偏差和忘记 token 预算。
- 第18章 Debate 模式：Phase 1 各 Agent 亮立场，Phase 2 多轮互驳并评估论点强度、检测共识，Phase 3 以主持人综合/置信度投票/最强论点合成解决；核心参数是 NumDebaters、MaxRounds、Perspectives、RequireConsensus、VotingEnabled；要防“假辩论”、无限循环和忽略少数派。
- 第19章 Research-Synthesis：覆盖率评估要区分真实覆盖与“我们没找到”式的缺口，并识别关键缺口与可选缺口；用确定性护栏保证重放一致，实体过滤器按词边界只保留目标实体的引用；综合阶段做 Agent 结果预处理、结构化输出、内联引用与 Sources，并处理被截断报告的续写。

### Part 7：生产架构

**核心主张**：生产架构把 Go（编排）、Rust（安全执行）、Python（LLM 生态）分为三层，解决单体在安全边界、GIL 并发、状态丢失和资源隔离上的硬伤，代价是部署、调试和层间延迟。Temporal 把工作流变成可重放的持久化状态机：Workflow 只写确定性决策，Activity 承担副作用并自动重试；Signal/Query 用于暂停恢复与查状态，GetVersion 做版本门控，历史可导出重放做时间旅行调试。可观测性三支柱各有分工：Metrics 看趋势、Traces 追单次请求（W3C Traceparent 跨服务传播）、Logs 查细节（必须带 trace_id）。落地还要管指标标签基数、生产 10–20% 采样、区分 critical 依赖的健康检查，以及 Critical/Warning/Info 告警分级。

- 第20章 三层架构设计：Orchestrator 负责工作流编排、优先级队列与预算；Agent Core 负责工具执行、沙箱与安全；LLM Service 负责模型调用、Embedding 与提示模板；层间用 gRPC 和 Workflow ID 传播，超时、token 预算和配置要上下一致，热重载与环境变量优先。
- 第21章 Temporal 工作流：Activity 可重试且必须幂等，Workflow 重放历史事件实现断点续传；用 GetVersion 做版本门控，用 Signal 改行为、Query 读状态，用 Future/Selector 做并行，子工作流与 Fire-and-Forget 处理分层任务；时间旅行调试可导出执行历史并本地重放。
- 第22章 可观测性：用 Prometheus 指标、OpenTelemetry Span、Zap 结构化日志组成三支柱；指标按工作流/Agent/记忆/向量分类，日志贯穿 trace_id；健康检查分 critical 与非 critical，告警按严重级别分级；要防指标基数爆炸、采样不当、日志过多和 Trace ID 缺失。

### Part 8：企业级特性

**核心主张**：企业级能力是四条边界：预算防成本失控，OPA 把权限规则从代码抽成声明式策略，WASI 隔离不可信代码，多租户让一套系统安全服务多个客户。Token 预算分 Task（默认 10K）/Session（默认 50K）/Agent 级，软限制警告、硬限制终止；成本按输入/输出分开计价，IdempotencyKey 防重试重复计费。接近上限时用背压（80% 起逐级延迟 50/300/750/1500/5000ms）而非突然拒绝，并由熔断器防级联故障。OPA 遵循默认拒绝、deny 优先、决策缓存与审计，按 dry-run→按比例灰度→enforce 发布。WASI 是能力模型：默认零权限，只读 preopen 目录、无网络 API、默认不继承环境变量，并用 Fuel、Epoch 和内存上限约束；多租户则要在认证、会话、工作流、向量存储和数据库五层都验证 tenant_id。

- 第23章 Token 预算控制：BudgetManager 检查 Task/Session/Agent 预算并分软硬限制；背压延迟必须在 Workflow 层 Sleep 而不是 Activity 层；熔断器在连续超限时打开；按模型分别计算输入/输出 token 费用，并用幂等键与双路径记录避免重试重复计费；还可做预算感知的降级。
- 第24章 策略治理：OPA 策略以 Rego 声明，Engine 编译、评估并缓存决策；默认拒绝、deny 优先，策略可按环境区分；执行模式有 off/dry-run/enforce，灰度可按用户或百分比；支持 SIGHUP 热加载、OPA CLI 测试、完整审计日志和关键指标告警。
- 第25章 安全执行：WASI 用能力模型控制文件系统（规范路径、只读挂载、防符号链接逃逸）、网络（无 socket API）、环境变量、stdin/stdout；资源上用 Fuel（每条指令扣费）、Epoch（默认每 100ms tick）和内存/实例上限，执行超时与异步隔离也要处理；还要做输入验证、输出审核和逃逸测试。
- 第26章 多租户设计：三种隔离模式为行级、Schema 级、实例级；五层隔离是认证、会话、工作流、向量、数据库，tenant_id 必须从认证上下文取而不信用户输入；向量库用命名空间，配额按 Plan 差异化；跨租户返回 NotFound 而非 AccessDenied，API Key 安全存储，开发开关不得泄露到生产。

### Part 9：前沿实践

**核心主张**：这些前沿能力的共同底座是 Harness：用可恢复的循环组织规划、工具执行、上下文和权限约束。Deep Research 是“规划→搜索→评估→验证→综合”的系统研究，多 Agent 用“摘要+引用”压缩子上下文、以任务契约分工，由覆盖率（≥85%）驱动停止，引用必须真实访问并做来源分级。Computer Use 是“截屏→理解→点/输→验证”的多模态闭环，需要归一化坐标、危险区与敏感输入拦截、人工确认和重试上限，成本主要来自每帧视觉调用。Agentic Coding 先用混合检索、AST 和依赖图理解代码库，再精确编辑并在沙箱里跑 Edit-Test-Fix；Background Agents 用 Temporal Schedule 把任务从会话中解耦，必须预设预算、时区、最小 60 分钟、每用户 50 个等硬限制。分层模型以 50/40/10 的目标分布和能力矩阵做复杂度路由，配合 Fallback 与熔断，书中的示例成本约降 89%，但前提是复杂度判断可靠；Harness 再往上长成平台：Named Agents、Skills、有界 Memory、FTS5 会话检索、Daemon 多源路由、三种触发方式、MCP 双向集成与 Cloud Delegation。

- 第27章 Deep Research：设计空间是“单/多 Agent × 模型训练/上下文工程”四象限；Anthropic 多 Agent 相对单 Agent 提升约 90.2%，但 token 约 15 倍，且 token 使用解释 80% 的性能差异；成败取决于四个决策——什么时候停、如何验证引用、怎么处理失败、架构与能力来源如何组合；Shannon 的路线是多 Agent + 纯上下文工程，并强调搜索与验证分离。
- 第28章 Computer Use：Agent 层决策、工具层提供 screenshot/click/type/scroll、沙箱层隔离的三层解耦；视觉模型看截图、坐标用归一化处理分辨率/DPI 变化；安全靠危险操作人工确认、OPA 危险区域/危险输入/域名白名单、敏感区域遮盖；每步截屏都是成本，需减少频率、便宜模型、缓存和批量操作，并限制重试次数。
- 第29章 Agentic Coding：从“补全当前行”升级为端到端开发任务；代码理解用关键词+语义混合搜索、AST 和依赖图，编辑有全文重写与基于锚点的精确编辑两种模式；所有执行进沙箱（Docker 或 WASI），失败先分析测试输出再修复，循环要有防止同一修复无效的死循环检测；自动生成 commit/PR，敏感操作需人工审批，注意测试污染、依赖白名单与 Git 干净状态。
- 第30章 Background Agents：Temporal 负责调度与执行、PostgreSQL 负责业务查询，二者双层存储；创建时校验 Cron、最小间隔（60 分钟）、用户配额（50 个）、单次预算（$10）和时区，暂停/恢复要幂等；每次执行记录模型、token 与成本并注入预算；每天做孤儿检测清理 Temporal 与数据库不一致的调度。
- 第31章 分层模型策略：目标分布 Small 50%/Medium 40%/Large 10%，Large 占比超过 20% 就说明复杂度判断可能有问题；复杂度先用关键词/长度等启发式，模糊任务再交给 LLM；LLM Manager 按层级选 Provider，做能力匹配（multimodal/thinking/coding/long_context）、优先级与 fallback、Token Bucket 限流和熔断；集中定价与按层 token 监控让成本可算可查。
- 第32章 OpenClaw 时代：Agent Harness 本质是“调 LLM→执行工具→追加结果”的循环，每轮分串行准入、并行执行、串行收尾；上下文达 85% 触发摘要压缩，摘要连续失败超过 3 次就暂停压缩 5 轮；60% 迭代处注入进度自检；计算机控制优先用 Accessibility Tree，坐标点击兜底；Hooks 有 PreToolUse/PostToolUse/SessionStart/Stop 四点，PreToolUse 以 exit 2 拒绝；权限引擎 5 层、循环检测 9 个探测器（20 次调用滑动窗口、连续 3 次以上 Nudge 升级 ForceStop）。
- 第33章 Building on the Harness（ShanClaw）：同心环把 Harness 扩成平台——Ring 1 Named Agents、Ring 2 Skills/Memory/Session Search、Ring 3 Daemon/Scheduler/Heartbeat/Watcher、Ring 4 MCP/Cloud Delegation；Memory 上限 150 行，溢出到 auto-*.md，压缩前先提炼保存，≥12 个文件且 ≥7 天做 LLM 整合；Session Search 用 SQLite FTS5；Daemon 以 (source, channel, thread_id) 路由并支持多源；Schedule/Heartbeat/Watcher 覆盖时间、周期、事件三种触发；MCP 既是消费者也是生产者，cloud_delegate 有 once-per-turn 锁。

### 我的判断/局限

- 全书以 Shannon / shan 参考实现为主线，很多阈值（覆盖率 80% 与 85%、预算 10K/50K、Harness 压缩 85%、背压表）是工程默认值而非普适定律，换模型和任务要重标定，书中也多处提醒数字有时效性。
- 多 Agent、ToT、Debate 的收益数据多来自案例或供应商（如 90.2% 提升、约 15× token），缺少同条件下的严格对照；“token 解释 80% 性能差异”更接近相关而非因果。
- 对可靠性的讨论依赖 Temporal、WASI 等较重的基础设施，并默认策略、审计和审批机制本身正确；策略写错、供应链、MCP 服务器失陷、审批疲劳等风险覆盖仍有限。
- 部分“生产级”数字与设计来自单一实现，长期运行数据、失败率与成本回归的公开验证不足；小团队应先用更轻的方案验证价值。
- “9 个循环探测器”“5 层权限”等数字很具体，但保留多少机制应取决于任务风险；书中编号不一致之处引用时以章标题为准。

## 自审 / 存疑

- 本篇根据书稿 README、目录、章节文件名整理;未逐章通读 33 章正文——**是「阅读地图」，不是全书摘要**。
- 上面说的「9 Parts · 33 章 / 894KB / 阅读路径 / Shannon 三层」来自书稿自述;没有独立验证。
- CC BY-NC-SA 4.0 意味着转载/改编需署名、非商业、同许可;引用注意。

## 全文原文

- 已入库全文: [[原始素材/20261225AI-Agent架构全书/source|书稿全文(source.md)]]

## 来源

- 在线书: https://waylandz.com/ai-agent-book/
- 书稿: https://github.com/Kocoro-lab/ai-agent-book
- 参考实现: https://github.com/Kocoro-lab/Shannon

---

[[20知识库/Agent与工具/MOC|Agent与工具 · MOC]] · [[20知识库/Agent与工具/Agent实践/素材库|Agent实践 · 素材库]]
