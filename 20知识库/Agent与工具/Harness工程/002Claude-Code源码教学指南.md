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

- [[20知识库/Agent与工具/Harness工程/001Claude-Code工作流|001 · Claude Code 之父的工作流]] — 先看「怎么用」，再看这篇「怎么实现」。
- [[20知识库/Agent与工具/Harness工程/003Harness-Engineering学习档案|003 · Harness Engineering 学习档案]] — harness 概念/生态的中文档案。
- [[20知识库/Agent与工具/Agent实践/001AI-Agent架构全书|Agent实践 001 · AI Agent 架构全书]] — 更抽象的模式层。

## 正文整理（逐章提炼）

### 一、启动与类型体系（第1—4章）

**第1章 项目总览与架构设计。** 架构主线是事件驱动的 `AsyncGenerator` 管道：`processUserInput()` 先分流斜杠命令与普通输入，`query()` 循环调用模型、执行工具，并把工具结果作为 `user` 消息回灌；`QueryEngine.submitMessage()` 再统一产出 `SDKMessage`，供 REPL 或 SDK 消费。`Tool` 提供统一插件契约，配置、模型、权限和 Feature Flag 分层；`feature()` 在 Bun 打包期裁剪分支，GrowthBook 承担运行期灰度。

**第2章 启动流程与初始化。** `cli.tsx` 是轻量快速路径分发器，用动态 `import()` 避免为 `--version` 等请求加载完整 CLI。`init()` 经 memoize 只运行一次，并分两阶段：信任建立前只执行安全初始化，完整环境变量应用、Git 预取等延后到用户确认信任之后，避免项目配置借钩子执行代码。`bootstrap/state.ts` 负责进程级、无响应式的单例，`AppState` 负责任务与 UI 状态；`ToolUseContext` 显式注入工具依赖，REPL 首帧后由 `startDeferredPrefetches()` 利用用户思考时间预热。

**第3章 核心类型体系。** `Tool<Input, Output, P>` 把 Zod 输入校验、`call()`、权限检查、进度、序列化和渲染收在同一契约，`buildTool()` 以保守默认值补齐方法；`Command` 是 prompt/local/local-jsx 三种变体的辨别联合，`Task` 则有统一的任务类型与终止状态判断。权限侧以 `allow/deny/ask` 决策联合和带原因的 `PermissionDecisionReason` 支撑审计，`AppState` 由 `DeepImmutable` 约束更新路径，`SessionId/AgentId` 用品牌类型防误用，Zod v4 同时服务运行时校验和编译期类型推导。

**第4章 状态管理机制。** `store.ts` 用 `getState/setState/subscribe` 与 `Object.is` 短路组成发布—订阅，`setState` 接收更新函数，`onChange` 在通知订阅者前执行；`AppState.tsx` 通过单例 Provider 与 `useSyncExternalStore` 把状态切片接进 React。`onChangeAppState` 以新旧状态差分统一同步权限模式、模型、展开视图和设置等副作用，避免在各修改路径漏发通知；进程级单例仍只保存无需驱动渲染的跨模块事实。

### 二、Agent 循环、工具、权限、命令与 QueryEngine（第5—9章）

**第5章 Agent 循环引擎。** `queryLoop()` 以不可变 `State` 和 `while(true)` 表达续行，`transition` 记录每次继续的原因；七条 `continue` 分别覆盖 context collapse 排空、reactive compact、max_output_tokens 升级与多轮恢复、stop hook 阻断、token budget 继续以及工具调用后的常规下一轮。每轮请求前按从轻到重处理工具结果预算、snip、microcompact、context collapse 和 autocompact，恢复失败时才把被扣押的错误暴露给调用者。工具既可等流结束后交给 `runTools()` 分区并发执行，也可由 `StreamingToolExecutor` 在完整 `tool_use` 到达后立即启动；`QueryDeps` 注入模型调用与压缩依赖，使恢复路径可脱离网络单测。

**第6章 工具系统深度剖析。** 工具契约覆盖执行、输入校验、权限、结果序列化、进度和终端渲染；`buildTool()` 默认不并发、不只读，要求宽松能力显式声明。`FileReadTool` 以 `lazySchema` 延迟初始化输入输出 Schema，借 `readFileState` 与 mtime 去重，并将权限检查拆为工具级 `validateInput()/checkPermissions()` 与外层统一决策。`runTools()` 按 `isConcurrencySafe()` 分并发与串行批次，延迟应用并发批次的 `contextModifier`；流式执行器则让已到达的工具调用提前开工，不必等待整轮响应结束。

**第7章 权限与安全模型。** 权限模式是系统总开关，规则、工具特定检查、模式与分类器等依次进入权限决策；`PermissionResult` 的 allow/deny/ask 允许修改输入，决策原因保留规则、模式、hook、分类器或安全路径等审计线索。`bypassPermissions` 并非无条件放行：工具必须交互、内容级 ask 规则和安全路径仍可拦截。`useCanUseTool` 按 Coordinator Worker、Swarm Worker、推测分类器竞赛和交互弹窗四条路径取决定，规则支持工具名到精确 shell 命令的粒度。

**第8章 命令系统。** `Command` 用 `prompt/local/local-jsx` 区分“展开进模型上下文、本地执行、渲染 Ink 界面”，命令定义延迟加载，`COMMANDS` 经 memoize 与条件注册组装。可用命令由内置、Skills、插件三路聚合后按可用性过滤，`processUserInput()` 再串行完成输入预处理、安全检查、模式判断与分发，以 `shouldQuery` 区分本地命令和模型查询。

**第9章 QueryEngine 与 SDK 接口。** `QueryEngine` 是无状态 `query()` 的有状态封装：在多次 `submitMessage()` 间保留 `mutableMessages`，统一组装系统提示、包装 `canUseTool()` 记录权限拒绝、持久化 transcript，并把内部消息映射为 `SDKMessage`。输入先经过 `processUserInput()`，普通查询进入 `query()` 循环，slash command 则短路；`system.init` 提供会话元数据，`assistant` 传内容，最终 `result` 汇总成本、耗时、用量与拒绝记录。headless 的关键是控制权反转：UI、权限确认与信息征询都经回调和异步生成器交还调用者，程序化会话状态封装在引擎实例内。

### 三、UI、REPL 与 Hooks（第10—13章）

**第10章 自研终端 UI 框架 Ink。** 自研 Ink 分支以 React Reconciler 宿主配置把 React 树落到终端节点 `InkNode` 与 `yogaNode`，Yoga WASM 用字符单元格计算 Flexbox 布局，解决原版全屏刷新、原生依赖与输入控制限制。渲染依次提交组件、算布局、生成输出并与 `previousOutput` 做行级差量，减少流式 token 刷新时的闪屏；输入侧启用原始模式、括号粘贴和鼠标转义序列，文本宽度按 CJK `wcwidth` 语义计算，`Box/Text` 是仅有的宿主原语。

**第11章 REPL 交互式会话。** REPL 把 TaskPanel、MessageList、PermissionDialog、PromptInput、StatusBar 组织成单向状态流；`useLogMessages` 把 `StreamEvent` 批处理、规范化为消息，再由虚拟列表按视口渲染。权限对话框把一次确认转成 Promise，挂起 Agent 的工具调用，提供永久允许、临时允许、拒绝三档；任务面板展示后台任务，主 REPL 借 leader permission bridge 集中代理子 Agent 的确认。输入支持历史、`@` 文件引用、模糊补全、括号粘贴保护与 Ctrl+R 会话搜索，从而把异步执行、流式显示和终端交互收束在一个界面。

**第12章 组件库与设计系统。** `design-system/` 提供 Dialog、Tabs、ThemedBox、FuzzyPicker 等与业务无关的原语，`messages/` 和 `permissions/` 按消息或工具类型选择专属渲染，形成可扩展的策略式 UI 层。主题只暴露语义颜色，由 `useTheme()`/`ThemedBox` 按 Truecolor、256 色、16 色自动降级；FuzzyPicker 以泛型 Props 分离搜索与渲染，结合键盘优先和虚拟列表。权限对话框把通用布局、固定快捷键与工具专属参数展示分开，降低高频确认的认知负担，也便于为新工具补界面。

**第13章 Hooks 层：业务逻辑桥梁。** Hooks 层负责隔离 React 与非 React 世界：`useCanUseTool` 做权限策略路由，`useLogMessages` 以帧级批处理衔接 QueryEngine 事件流，`useCommandQueue` 调度斜杠命令，`useTypeahead` 路由命令与文件补全。`useTextInput` 用码点索引、选区、历史、IME 组合状态实现无 DOM 文本编辑器，`useReplBridge` 对会话做双向增量同步，远程输入经 `enqueueCommand` 注入。`useCanUseTool` 还接入 Coordinator/Swarm 与交互权限处理，保证长异步链路最终回落到 React 状态。

### 四、上下文、MCP、子 Agent 与 Skills（第14—17章）

**第14章 上下文构建与系统提示。** `getSystemContext()` 汇总 Git 快照，`getUserContext()` 汇总按 Managed→User→Project→Local 优先级加载的 CLAUDE.md、`@include` 引用与当前日期；这些动态内容和静态行为指令由 `getSystemPrompt()` 合成为系统提示，静态区放在缓存边界之前、动态区经 `systemPromptSection` 注册与缓存。`memdir` 用 `MEMORY.md` 作为索引，按项目组织跨会话记忆并在提示中注入。窗口管理以 microcompact 清理低价值工具结果、autocompact 生成整段摘要、时间触发微压缩利用缓存冷掉的时机做清理，形成渐进式压缩。

**第15章 MCP 协议集成。** MCP 集成分为配置、连接、工具三层：多作用域配置经环境变量展开、策略白名单/黑名单和去重合并，连接层按 stdio、SSE、HTTP Streamable、WebSocket 等传输建立并缓存连接，处理断线、会话过期与 OAuth。枚举到的远端工具被克隆/包装为 `MCPTool`，以 `mcp__server__tool` 命名透传输入，结果转换后进入与内置工具相同的调用和权限流水线；远程服务器还需要信任、授权与 URL/工具范围约束。结果处理区分文本、图片和资源引用等内容块，IDE 服务器也只暴露更窄的允许工具集。

**第16章 子 Agent 与多 Agent 协作。** `AgentTool` 定位 Agent 定义后，把执行交给与主流程共用 `query()` 的 `runAgent()`；子 Agent 默认隔离消息历史、AbortController 和文件缓存，只按显式接口共享能力。Coordinator 模式通过 `task-notification` 收工作汇报、再委派明确任务；Swarm 用 `TeammateExecutor` 统一 tmux、iTerm2 与 in-process 后端，任务系统统一生命周期；`leaderPermissionBridge` 把进程内伙伴的权限请求冒泡到 Leader REPL。Fork 子 Agent 可继承完整上下文并以不同指令分叉，`bubble` 权限模式和递归检测则限制其请求与再派生边界。

**第17章 Skills 与插件系统。** Skills 是目录化的 `SKILL.md`，从托管、用户、项目等来源并行加载并按 realpath 去重，frontmatter 决定参数、工具白名单、`paths` 条件激活与 `context`；加载结果成为 `Command`，由 `SkillTool` 展开为上下文或交给独立子 Agent。Plugin 用 `{name}@{marketplace}` 标识、可按 user/project/local 安装，遵循 settings-first 写入再物化，组件可为 Skills、MCP 服务器与 Hooks；禁用保留缓存，卸载才清理配置和安装记录。`SkillTool` 对仅含安全元数据的 Skill 自动放行，带 `hooks`、`allowedTools` 等能力声明的 Skill 则要求确认，以防扩展悄悄改变权限边界。

### 五、服务层、配置与周边（第18—20章）

**第18章 服务层：API、分析与 LSP。** `services/api` 通过客户端工厂统一直连、Bedrock、Vertex、Foundry，动态加载对应 SDK，`withRetry` 以带进度消息的异步生成器处理重试、529 退避、模型回退和上下文溢出裁剪。`services/analytics` 用无内部依赖的事件队列等待 sink，避免和遥测调用方循环依赖；LSP 将异步诊断先存注册表、再按文件/全局上限注入下一轮上下文。`services/oauth` 实现 OAuth2 PKCE 的本地回调、令牌刷新与缓存；会话记忆、autoDream、compact 和服务入口也都各有后台职责。

**第19章 配置系统与 Hooks 机制。** 配置由插件基础层、用户、项目、本地、CLI 标志、企业托管共六层合并，普通来源深度合并且数组去重并集，托管来源采用首个有效源胜出，保证企业策略优先。Hooks 将四种命令类型（command、prompt、agent、http）绑定到 27 种生命周期事件，可拦截工具、向模型注入信息或自动决策。退出码 2 是阻断/反馈信号；项目级 hooks 受信任门槛约束，托管策略还能限定只允许托管或插件来源，HTTP 钩子有环境变量白名单与 SSRF 防护；快捷键另由上下文分区的键绑定配置管理。

**第20章 周边功能与工具集。** Bridge 通过轮询工作项、会话传输、JWT 刷新调度和可信设备令牌，把远端对话接到本地 REPL；HybridTransport 用 WebSocket 读、HTTP POST 写并串行批量上传，SSE 传输保有续传位点，Direct Connect 则用本地 HTTP/WebSocket 向 IDE 暴露会话。Vim 模式把输入建模为纯函数状态机，迁移脚本以幂等、条件匹配的方式把旧模型别名和配置字段迁移到新格式；`utils/` 的 bash 解析、权限规则、Swarm 协调、设置、模型与遥测构成系统的通用底座。Buddy 同伴、语音输入和 outputStyles 则补上主题之外的终端体验层。

### 我的判断与局限

- 这套实现最值得借鉴的不是某个数据结构，而是把横切问题放到“单一收口”：`onChangeAppState` 汇聚副作用，`QueryEngine` 汇总会话，工具接口承载并发、权限与渲染，减少调用路径各自补丁造成的语义漂移。
- 分层带来的收益与成本同样明显：类型、契约和显式 context 提高可推理性，也要求每个新工具、命令或扩展点同时兑现权限、取消、状态和 UI 约束；默认关闭、默认隔离是安全前提，不是可省略的样板。
- 正文主要是从源码结构讲设计意图，属于教材式重构，不是对运行时行为的实验验证；并发竞态、性能收益、恢复路径和“生产级”可靠性缺少可复现基准，不能把章节描述当作实测结论。MCP 作用域、CLAUDE.md 层级等叙述还存在计数口径不一，摘要只取机制，不复述数字。
- 我仍会把它的核心启示提炼为：**用类型和不可变状态约束控制流，用依赖注入留测试边界，用显式共享替代隐式全局耦合**；任何声称简化这套系统的改动，都应先证明这些边界没有被悄悄打破。

## 自审 / 存疑

- 本篇依托仓库的 `books/index.md`(目录+阅读建议) 与 20 个中文章节文件名;未逐章通读。
- 指南是社区教学材料、不是 Anthropic 官方文档;源码会随版本变化，读时以手上那份源码为准。
- 仓库说明明确:不附带上游源码，需自备合法副本。
- 站点 URL 里的 `claude-code-cookbook` 与 GitHub 仓库曾用名 `claude-code` 指同一项目(改名并重定向)。

## 全文原文

- 已入库全文: [[原始素材/20261225Claude-Code源码教学指南/source|书稿全文(source.md)]]

## 来源

- 目录页: https://zhu1090093659.github.io/claude-code-cookbook/books/
- 仓库: https://github.com/zhu1090093659/claude-code-cookbook

---

[[20知识库/Agent与工具/MOC|Agent与工具 · MOC]] · [[20知识库/Agent与工具/Harness工程/素材库|Harness工程 · 素材库]]
