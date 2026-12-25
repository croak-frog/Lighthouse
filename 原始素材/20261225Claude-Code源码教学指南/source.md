---
title: Claude Code 源码教学指南（中文 20 章）（书稿全文）
source: https://zhu1090093659.github.io/claude-code-cookbook/books/
author: zhu1090093659
license: MIT
repo: zhu1090093659/claude-code-cookbook
coverage: 全文
---

# Claude Code 源码教学指南（中文 20 章）

> 本文件由书稿原文合并,供检索用;分章阅读见同目录。


<!-- file: 第01章-项目总览与架构设计.md -->

# 第 01 章：项目总览与架构设计

## 学习目标

读完本章，你应该能够：

1. 用一句话解释 Claude Code 的核心架构——"一个以 AsyncGenerator 管道为骨骼、以 React 终端组件为皮肤的 AI 编程智能体"
2. 根据功能需求快速定位对应的模块目录，不必在 1884 个源文件里盲目搜索
3. 描述数据从用户击键到最终渲染的完整流转路径
4. 理解 Feature Flag（功能标志）在构建时死码消除（Dead Code Elimination）中的作用

---

## 1. Claude Code 是什么

Claude Code 是一个运行在终端里的 AI 编程智能体（Autonomous Coding Agent）。它不是简单的命令行包装器，而是能够自主读写文件、执行 bash 命令、调用外部工具、并在一次对话中持续完成复杂编程任务的完整系统。

从用户视角看，你在终端输入自然语言，Claude Code 会理解意图，拆解任务，调用 BashTool 跑测试、调用 FileEditTool 修改代码、调用 AgentTool 派生子智能体并发处理——最终给出结果。这套能力背后是一个精心设计的多层架构，而不是一段线性脚本。

从工程视角看，Claude Code 有几个核心特点值得注意：

**CLI 优先的 UI**。界面完全跑在终端里，使用了自研的 Ink 框架分支（基于 React），将 React 组件树渲染为 ANSI 转义序列。这意味着你看到的彩色对话框、进度条、权限提示，背后都是 React 组件的 `useState` 和重新渲染。

**AsyncGenerator 驱动的数据流**。核心查询循环不是 Promise，而是 `AsyncGenerator`。每一轮 API 调用、每一次工具执行的中间结果，都以 `yield` 的形式流出，使得调用方（无论是交互式 REPL 还是无头 SDK）可以在任意时刻订阅、暂停或中止。

**Feature Flag 的编译时分叉**。源码里大量出现 `feature('DAEMON')`、`feature('BRIDGE_MODE')` 这样的调用。这不是普通的运行时开关，`feature()` 来自 `bun:bundle`，在 Bun 打包时会被求值，未启用的分支被彻底从产物中裁剪掉——内部版本（Ant 员工用）和外部发布版因此可以共享同一份源码，但生成完全不同的二进制。

---

## 2. 技术栈总览

| 层次 | 技术 | 用途 |
|------|------|------|
| 运行时 | Bun | 执行环境、构建工具、`bun:bundle` Feature Flag |
| 语言 | TypeScript | 全量类型化，含 TSX |
| 终端 UI | Ink（自研分支，96 个文件） | React 到终端的渲染器 |
| UI 框架 | React 19 | 组件模型、Hooks、状态管理 |
| Schema 验证 | Zod v4 | 工具输入参数的运行时类型检查 |
| CLI 解析 | Commander.js | 命令行参数定义与分发 |
| API 客户端 | @anthropic-ai/sdk | 与 Claude API 通信 |
| 扩展协议 | MCP（Model Context Protocol） | 连接第三方工具服务器 |
| 语言服务 | LSP（Language Server Protocol） | IDE 级别的代码理解 |

Bun 在这里不只是 Node.js 的替代者——它的 `bun:bundle` 模块在编译期暴露 `feature()` 函数，使得功能分支可以做到**编译时死码消除**，这在 Node.js 生态里是很罕见的能力。

---

## 3. 目录结构逐一讲解

Claude Code 的 `src/` 目录下有 35 个模块，以下按文件数量降序排列并逐一说明其职责：

```
src/
├── utils/           (564 个文件) 工具函数大本营，含 bash/permissions/settings/swarm 等子目录
├── components/      (389 个文件) React 终端 UI 组件库，所有可见界面元素
├── commands/        (189 个文件) 70+ 斜杠命令（/clear、/compact、/commit 等）的实现
├── tools/           (184 个文件) 工具实现：BashTool、FileEditTool、AgentTool 等
├── services/        (130 个文件) API 客户端、MCP 服务、分析上报、LSP 服务等
├── hooks/           (104 个文件) React Hooks，业务逻辑与 UI 状态的桥梁
├── ink/             (96 个文件)  自研 Ink 终端渲染框架分支
├── cli/             (19 个文件)  SSE/WebSocket 传输层、远程 IO 适配
├── constants/       (21 个文件)  常量定义（提示词片段、XML 标签、错误码等）
├── keybindings/     (14 个文件)  自定义快捷键配置与处理
├── tasks/           (12 个文件)  任务管理（TodoList 相关）
├── migrations/      (11 个文件)  配置文件版本迁移
├── entrypoints/     (8 个文件)   入口点：cli.tsx、init.ts、mcp.ts、SDK 入口等
├── memdir/          (8 个文件)   项目记忆文件（MEMORY.md）的读写管理
├── skills/          (20 个文件)  Markdown 驱动的技能（Skill）系统
├── bridge/          (31 个文件)  远程控制桥接，允许从移动端操控本机 Claude
├── context/         (9 个文件)   上下文管理（统计、状态传递等）
├── state/           (6 个文件)   AppState 定义与 Store
├── buddy/           (6 个文件)   终端吉祥物（Companion）相关
├── vim/             (5 个文件)   Vim 模式（Normal/Insert/Visual）
├── query/           (4 个文件)   查询配置、Token 预算等辅助类型
├── remote/          (4 个文件)   远程会话管理
├── native-ts/       (4 个文件)   原生 TypeScript 桥接层
├── server/          (3 个文件)   Unix 域套接字服务端（进程间通信）
├── screens/         (3 个文件)   主屏幕（REPL.tsx）及其他全屏视图
├── plugins/         (2 个文件)   插件系统入口
├── upstreamproxy/   (2 个文件)   上游代理配置
├── coordinator/     (1 个文件)   Coordinator 模式（多智能体协调）
├── bootstrap/       (1 个文件)   全局单例状态（state.ts），进程生命周期内唯一
├── assistant/       (1 个文件)   助手会话历史
├── voice/           (1 个文件)   语音输入支持
├── outputStyles/    (1 个文件)   输出样式配置
├── moreright/       (1 个文件)   "更多内容"右侧栏 UI
├── schemas/         (1 个文件)   共享 Schema 定义
└── 根目录单文件模块         QueryEngine.ts、Task.ts、Tool.ts、tools.ts、
                              query.ts、commands.ts、main.tsx、
                              replLauncher.tsx、context.ts、history.ts 等
```

有几个目录值得额外说明：

`bootstrap/state.ts` 是整个进程的全局单例。文件开头有一行注释极具代表性：

```typescript
// DO NOT ADD MORE STATE HERE - BE JUDICIOUS WITH GLOBAL STATE
```

（`src/bootstrap/state.ts:31`）

这个文件导出 `State` 类型，里面包含了从 `totalCostUSD`、`sessionId`、到各种 beta 功能的 latch 标志共约 60 个字段。任何需要跨组件、跨工具调用的持久化状态，最终都汇集到这里——但作者非常警惕地限制着它的膨胀。

`entrypoints/cli.tsx` 是真正意义上的进程入口，它是一个**快速路径分发器（Fast-Path Dispatcher）**，会在加载庞大的主程序之前，先检测命令行参数是否命中特殊路径，从而避免不必要的模块加载开销：

```typescript
// Fast-path for --version/-v: zero module loading needed
if (args.length === 1 && (args[0] === '--version' || args[0] === '-v')) {
  console.log(`${MACRO.VERSION} (Claude Code)`);
  return;
}
```

（`src/entrypoints/cli.tsx:36-42`）

这种设计使得 `claude --version` 几乎是瞬时响应，因为它根本没有触发 TypeScript 模块的动态 import 链。

---

## 4. 架构图：事件驱动的 AsyncGenerator 管道

以下是 Claude Code 的核心运行时架构：

```mermaid
graph TD
    A["用户输入 (终端键盘)"] --> B["REPL.tsx\n(React 组件)"]
    B --> C["processUserInput()\n(utils/processUserInput)"]
    C --> D{是斜杠命令?}
    D -- 是 --> E["commands/ 模块\n执行本地命令"]
    D -- 否 --> F["query()\n(src/query.ts)"]
    F --> G["Claude API\n(AsyncGenerator 流)"]
    G --> H{消息类型}
    H -- "assistant message" --> I["工具调用解析"]
    H -- "stream_event" --> J["Token 用量累积"]
    H -- "compact_boundary" --> K["上下文压缩"]
    I --> L["工具执行层\n(src/tools/)"]
    L --> M["BashTool\n执行 Shell 命令"]
    L --> N["FileEditTool\n修改文件"]
    L --> O["AgentTool\n派生子智能体"]
    L --> P["MCP Tools\n第三方工具"]
    M & N & O & P --> Q["ToolResult\n(yield 回管道)"]
    Q --> F
    G -- "最终 result 消息" --> R["QueryEngine\nyield SDKMessage"]
    R --> B
    B --> S["Ink 渲染\n(终端输出)"]

    style A fill:#2d3748,color:#e2e8f0
    style G fill:#2b4c7e,color:#e2e8f0
    style L fill:#3d5a40,color:#e2e8f0
```

这张图描述的是**一次完整的用户问答轮次（Turn）**。注意几个关键点：

工具执行结果并不直接返回给用户——它作为 `user` 类型消息（内含 `tool_result` 内容块）重新进入 `query()` 循环，触发下一轮 API 调用。这就是 Claude 能"多步完成任务"的根本原因：它看到工具结果后，可以继续调用更多工具，直到认为任务完成。

`QueryEngine`（`src/QueryEngine.ts`）是 SDK 路径和 REPL 路径的共同核心。它的 `submitMessage()` 方法是一个 `AsyncGenerator`，外层不管是终端 UI 还是编程 API，都通过 `for await` 消费它产出的 `SDKMessage`：

```typescript
async *submitMessage(
  prompt: string | ContentBlockParam[],
  options?: { uuid?: string; isMeta?: boolean },
): AsyncGenerator<SDKMessage, void, unknown> {
  // ... 内部调用 query()，yield 每一条消息 ...
}
```

（`src/QueryEngine.ts:209-212`）

---

## 5. 数据流总览

下面把数据流拆解成六个阶段，逐步说明：

**阶段一：用户输入捕获**

用户在终端敲字，Ink 框架通过 `process.stdin` 捕获原始键盘事件，经过 `hooks/useTextInput` 处理后，触发 REPL 组件的状态更新。

**阶段二：输入预处理（processUserInput）**

原始输入进入 `utils/processUserInput/processUserInput.ts`。在这里，斜杠命令（如 `/clear`、`/compact`）会被识别并路由到 `commands/` 目录下的对应处理函数，普通自然语言则被打包成 `UserMessage` 传入下一阶段。

**阶段三：query 循环**

`src/query.ts` 的 `query()` 函数是整个系统的核心循环。它负责：

- 组装系统提示词（System Prompt），包括来自 CLAUDE.md 的用户自定义指令
- 将消息列表归一化后发送给 Claude API
- 以 `AsyncGenerator` 形式逐条 yield API 返回的流式事件
- 处理自动上下文压缩（Auto Compact）、Token 预算超限等边界情况

**阶段四：工具执行**

当 API 返回一条包含 `tool_use` 的 assistant 消息时，`query.ts` 会找到对应工具（通过 `findToolByName`），构建 `ToolUseContext` 并调用 `tool.call()`。

`ToolUseContext` 是工具执行环境的完整快照，包含了工具在执行过程中可能需要的一切——AppState 读写函数、AbortController、权限检查回调、UI 更新通道等：

```typescript
export type ToolUseContext = {
  options: {
    commands: Command[]
    mainLoopModel: string
    tools: Tools
    mcpClients: MCPServerConnection[]
    // ... 更多选项
  }
  abortController: AbortController
  getAppState(): AppState
  setAppState(f: (prev: AppState) => AppState): void
  setToolJSX?: SetToolJSXFn   // 工具可以渲染自己的 React 界面
  // ...
}
```

（`src/Tool.ts:158-300`）

**阶段五：结果归集与递归**

工具执行结果（`ToolResult`）被包装成 `user` 消息，追加到消息列表后，重新进入 `query()` 循环，触发下一轮 API 调用。这个循环直到以下条件之一满足才结束：Claude 返回 `stop_reason: 'end_turn'`、Token 预算耗尽、用户主动中断，或者达到 `maxTurns` 限制。

**阶段六：渲染**

QueryEngine 的 AsyncGenerator yield 出每一条 `SDKMessage`，REPL 组件通过 `useLogMessages` Hook 订阅这些消息，更新 React 状态，触发 Ink 重新渲染终端输出。

---

## 6. 关键配置：CLAUDE.md、settings.json 与 Feature Flag

### CLAUDE.md

CLAUDE.md 是用户为项目定制 Claude 行为的主要手段。Claude Code 在启动时会自动查找并加载以下位置的 CLAUDE.md：

- `~/.claude/CLAUDE.md`（全局用户级别）
- `{项目根目录}/CLAUDE.md`（项目级别）
- `{当前工作目录}/CLAUDE.md`（本地级别）

这些文件的内容会被注入到系统提示词的用户上下文（User Context）部分，在每次 API 调用时随消息一起发送。全局状态中有专门的缓存字段：

```typescript
// CLAUDE.md content cached by context.ts for the auto-mode classifier.
cachedClaudeMdContent: string | null
```

（`src/bootstrap/state.ts:123`）

### settings.json

Claude Code 维护多层配置文件，优先级由低到高依次为：用户全局设置（`~/.claude/settings.json`）、项目设置（`.claude/settings.json`）、本地设置（`.claude/settings.local.json`）、命令行 Flag 设置。

全局状态中明确记录了允许的配置来源：

```typescript
allowedSettingSources: [
  'userSettings',
  'projectSettings',
  'localSettings',
  'flagSettings',
  'policySettings',
],
```

（`src/bootstrap/state.ts:313-319`）

这种分层设计使得企业可以通过 `policySettings` 锁定某些配置，防止用户在本地覆盖。

### Feature Flag

Feature Flag 在 Claude Code 里有两种用途，在代码中体现为两种完全不同的机制：

**编译时 Feature Flag**：通过 `bun:bundle` 的 `feature()` 函数实现。这类 Flag 在 Bun 打包时被求值，未启用的代码块被彻底从产物中裁剪。工具注册表 `src/tools.ts` 中充满了这种用法：

```typescript
const SleepTool =
  feature('PROACTIVE') || feature('KAIROS')
    ? require('./tools/SleepTool/SleepTool.js').SleepTool
    : null
const cronTools = feature('AGENT_TRIGGERS')
  ? [
      require('./tools/ScheduleCronTool/CronCreateTool.js').CronCreateTool,
      // ...
    ]
  : []
```

（`src/tools.ts:25-35`）

这意味着外部用户的 Claude Code 二进制包里根本不存在 `SleepTool` 的代码——不是禁用了，而是物理上不存在。

**运行时 Feature Flag**：通过 GrowthBook 服务实现，可以在不重新部署的情况下动态开启或关闭功能。这类 Flag 通常用于 A/B 测试和灰度发布，代码中通过 `src/services/growthbook/` 模块访问。

入口文件中两种用法的区别一目了然：

```typescript
// feature() 必须保持内联，以便构建时死码消除（DCE）生效
if (feature('BRIDGE_MODE') && (args[0] === 'remote-control' || ...)) {
  // isBridgeEnabled() 才是运行时的 GrowthBook 检查
  const disabledReason = await getBridgeDisabledReason();
}
```

（`src/entrypoints/cli.tsx:112`）

---

## 7. 全局单例状态的设计哲学

`src/bootstrap/state.ts` 是整个代码库里注释最密集的文件之一，也是唯一带有三条强调性注释的文件：

```typescript
// DO NOT ADD MORE STATE HERE - BE JUDICIOUS WITH GLOBAL STATE

// ALSO HERE - THINK THRICE BEFORE MODIFYING

// AND ESPECIALLY HERE
const STATE: State = getInitialState()
```

（`src/bootstrap/state.ts:31`、`259`、`428-429`）

这三条注释并排出现，说明了作者对全局状态的态度：全局状态是必要的恶，而不是便利的工具。整个文件里的 State 类型有约 60 个字段，但每个字段都有清晰的注释说明其存在的理由。

该文件的另一个值得注意的设计是**函数式 setter**。没有 `STATE.sessionId = newId` 这样的直接赋值暴露在外，所有修改都通过类似 `setAppState(f: (prev: AppState) => AppState)` 的函数式更新来进行，这使得状态变更可追踪，也方便在 React 的不可变状态模型里使用。

---

## 关键要点

Claude Code 的架构可以用三个词概括：**管道（Pipeline）、插件（Plugin）、分层（Layered）**。

AsyncGenerator 管道是骨骼，它使得 API 调用、工具执行、UI 渲染三件事可以同步推进而不互相阻塞。工具系统是插件，`Tool` 接口定义了统一的契约（`call`、`isEnabled`、`isReadOnly` 等方法），任何满足此接口的对象都可以注入系统。分层配置是保护层，从 `policySettings` 到 `flagSettings` 的优先级链，使得同一套代码可以在个人开发者和企业环境里以不同的行为运行。

理解了这三点，源码里大量看似繁琐的条件分支和回调嵌套，就都有了合理的解释。

后续各章将沿着数据流的方向深入每个子系统：第 02 章从入口的 `main.tsx` 出发，详细拆解启动流程；第 03 章进入 `query.ts`，剖析多轮对话循环的每一个细节；第 04 章解析 `Tool` 接口，看清工具系统的完整设计。


<!-- file: 第02章-启动流程与初始化.md -->

# 第 02 章：启动流程与初始化

## 学习目标

读完本章，你应该能够：

1. 从 `claude` 命令调用出发，沿着源码追踪到 REPL 首次渲染的完整启动路径
2. 解释为什么 `init()` 在设计上分为"信任建立前"和"信任建立后"两个阶段
3. 说明 `bootstrap/state.ts` 中的进程级全局状态与 React 层的 `AppState` 各自承担什么职责
4. 理解 `ToolUseContext` 作为依赖注入（Dependency Injection）容器的组装过程

---

## 1. 全局视角：一次启动的旅程

在终端输入 `claude` 然后按下回车，到出现交互式提示符，这个过程在代码层面经历了五个主要阶段：快速路径分发、main.tsx 侧效应初始化、`init()` 两阶段初始化、模式分支决策、REPL 渲染。

下面的流程图描绘了这条路径的主干：

```mermaid
flowchart TD
    A[process.argv] --> B{cli.tsx\n快速路径检查}
    B -- "--version" --> Z1[打印版本，退出]
    B -- "--daemon-worker" --> Z2[workerRegistry.run]
    B -- "remote-control" --> Z3[bridgeMain]
    B -- "其他特殊子命令" --> Z4[各专属处理器]
    B -- "无匹配" --> C[startCapturingEarlyInput\n动态 import main.tsx]

    C --> D[main.tsx 顶层侧效应\nprofileCheckpoint / startMdmRawRead / startKeychainPrefetch]
    D --> E[main 函数\nCommander.js 解析参数]

    E --> F{模式分支}
    F -- "交互式 REPL\n默认路径" --> G[init]
    F -- "-p / 管道" --> H[runHeadless]
    F -- "mcp serve" --> I[initMcpServer]
    F -- "--remote" --> J[coordinatorMode.run]
    F -- "--print" --> K[runPrint]

    G --> G1[Phase 1: 信任前初始化\nenableConfigs / 安全环境变量 / TLS / 预连接]
    G1 --> G2[showSetupScreens\n信任对话框]
    G2 --> G3[Phase 2: 信任后\napplyConfigEnvironmentVariables\ninitializeTelemetryAfterTrust]
    G3 --> G4[组装 ToolUseContext\n工具 / 命令 / MCP 客户端]
    G4 --> G5[launchRepl\nReact/Ink 渲染]
    G5 --> G6[startDeferredPrefetches\n首次渲染后后台预取]
```

接下来逐层解剖。

---

## 2. cli.tsx：快速路径分发器

**文件**：`src/entrypoints/cli.tsx`

这个文件是整个程序真正的入口点，但它的职责极为单一：用最小代价把请求分发出去。文件头部注释写得很直白：

```typescript
// src/entrypoints/cli.tsx:28-32
/**
 * Bootstrap entrypoint - checks for special flags before loading the full CLI.
 * All imports are dynamic to minimize module evaluation for fast paths.
 * Fast-path for --version has zero imports beyond this file.
 */
```

### 2.1 零加载的版本查询

`--version` 是处理最轻量的分支，在所有动态导入发生之前就已返回：

```typescript
// src/entrypoints/cli.tsx:37-42
if (args.length === 1 && (args[0] === '--version' || args[0] === '-v' || args[0] === '-V')) {
  // MACRO.VERSION is inlined at build time
  console.log(`${MACRO.VERSION} (Claude Code)`);
  return;
}
```

`MACRO.VERSION` 不是运行时读取的——它是 Bun 在打包时内联的字面量，所以这条路径真的不需要加载任何模块。这是为了让 CI 脚本的版本检查尽可能快。

### 2.2 按序检查的快速路径链

处理完 `--version` 之后，cli.tsx 才加载启动性能分析器（Startup Profiler），然后依次检查一系列特殊标志：

```typescript
// src/entrypoints/cli.tsx:44-48
const { profileCheckpoint } = await import('../utils/startupProfiler.js');
profileCheckpoint('cli_entry');
```

之后是一个按优先级排列的快速路径链，每个分支命中后就立即返回，不会继续往下走：

| 标志 / 子命令 | 目标模块 | Feature Flag 保护 |
|---|---|---|
| `--dump-system-prompt` | constants/prompts.js | `DUMP_SYSTEM_PROMPT`（Ant 内部） |
| `--claude-in-chrome-mcp` | claudeInChrome/mcpServer.js | 无 |
| `--computer-use-mcp` | computerUse/mcpServer.js | `CHICAGO_MCP` |
| `--daemon-worker` | daemon/workerRegistry.js | `DAEMON` |
| `remote-control` / `rc` | bridge/bridgeMain.js | `BRIDGE_MODE` |
| `daemon` | daemon/main.js | `DAEMON` |
| `ps` / `logs` / `attach` / `--bg` | cli/bg.js | `BG_SESSIONS` |
| `environment-runner` | environment-runner/main.js | `BYOC_ENVIRONMENT_RUNNER` |

这些 `feature()` 调用来自 `bun:bundle`，在外部发布版的构建时求值为 `false`，整个分支被编译器彻底剪除（Dead Code Elimination，死码消除），不会出现在最终二进制中。

所有快速路径都未命中时，cli.tsx 才开始加载完整 CLI：

```typescript
// src/entrypoints/cli.tsx:288-298
const { startCapturingEarlyInput } = await import('../utils/earlyInput.js');
startCapturingEarlyInput();
profileCheckpoint('cli_before_main_import');
const { main: cliMain } = await import('../main.js');
profileCheckpoint('cli_after_main_import');
await cliMain();
profileCheckpoint('cli_after_main_complete');
```

`startCapturingEarlyInput()` 在 main.tsx 加载的 ~135ms 期间，把用户可能提前输入的字符缓冲起来，避免丢失。

---

## 3. main.tsx：顶层侧效应与参数解析

**文件**：`src/main.tsx`

这个文件一上来就有一段注释，解释为什么要在所有常规 import 之前执行三个语句：

```typescript
// src/main.tsx:1-20
// These side-effects must run before all other imports:
// 1. profileCheckpoint marks entry before heavy module evaluation begins
// 2. startMdmRawRead fires MDM subprocesses (plutil/reg query) so they run in
//    parallel with the remaining ~135ms of imports below
// 3. startKeychainPrefetch fires both macOS keychain reads (OAuth + legacy API
//    key) in parallel — isRemoteManagedSettingsEligible() otherwise reads them
//    sequentially via sync spawn inside applySafeConfigEnvironmentVariables()
//    (~65ms on every macOS startup)
import { profileCheckpoint } from './utils/startupProfiler.js';
profileCheckpoint('main_tsx_entry');
import { startMdmRawRead } from './utils/settings/mdm/rawRead.js';
startMdmRawRead();
import { ensureKeychainPrefetchCompleted, startKeychainPrefetch } from './utils/secureStorage/keychainPrefetch.js';
startKeychainPrefetch();
```

MDM（Mobile Device Management，移动设备管理）读取需要调用系统进程（macOS 上是 `plutil`，Windows 上是 `reg query`），耗时约 135ms。Keychain 预取在 macOS 上每次同步调用约 65ms。把这两个操作在模块加载期间就并行触发，让等待时间与后续 ~135ms 的 import 链完全重叠，效果等同于"免费的"并行化。

### 3.1 Commander.js 参数解析

`main()` 函数使用 Commander.js 定义完整的参数体系，然后根据解析结果分支到不同模式。在进入任何模式之前，还会运行配置迁移：

```typescript
// src/main.tsx:325-352
const CURRENT_MIGRATION_VERSION = 11;
function runMigrations(): void {
  if (getGlobalConfig().migrationVersion !== CURRENT_MIGRATION_VERSION) {
    migrateAutoUpdatesToSettings();
    migrateBypassPermissionsAcceptedToSettings();
    // ... 共 11 次迁移
    saveGlobalConfig(prev => ({
      ...prev,
      migrationVersion: CURRENT_MIGRATION_VERSION
    }));
  }
}
```

迁移版本号当前是 11。每次发布新版本可能涉及模型名称变更、权限字段迁移等，只要 `migrationVersion` 与当前值不符，就重新跑一遍全部迁移函数。每个迁移函数都是幂等的，重跑安全。

---

## 4. init.ts：两阶段初始化

**文件**：`src/entrypoints/init.ts`

这是整个启动中最值得细看的部分，它的设计体现了一个明确的安全边界。

### 4.1 memoize 保证只运行一次

```typescript
// src/entrypoints/init.ts:57
export const init = memoize(async (): Promise<void> => {
```

用 lodash 的 `memoize` 包装，无论调用多少次，初始化逻辑只执行一遍。这在交互式 REPL 和无头（Headless）模式可能各自独立调用 `init()` 的情况下，防止了双重初始化。

### 4.2 第一阶段：信任建立前

init 函数的第一段工作只做"安全"的事——即便还没有建立信任关系，也可以执行的操作：

```typescript
// src/entrypoints/init.ts:64-160（节选关键行）
enableConfigs()                        // load and validate config files
applySafeConfigEnvironmentVariables()  // apply only non-sensitive env vars
applyExtraCACertsFromConfig()          // set TLS CA certs before first TLS handshake
setupGracefulShutdown()                // register cleanup handlers
void populateOAuthAccountInfoIfNeeded() // async: populate OAuth info
void initJetBrainsDetection()          // async: detect JetBrains IDE
void detectCurrentRepository()         // async: detect Git repository
initializeRemoteManagedSettingsLoadingPromise()
initializePolicyLimitsLoadingPromise()
configureGlobalMTLS()                  // mTLS setup
configureGlobalAgents()                // proxy agent setup
preconnectAnthropicApi()               // overlap TCP/TLS handshake with action-handler work
```

这里有个值得注意的细节：`applyExtraCACertsFromConfig()` 必须在任何 TLS 连接建立之前调用，而 `preconnectAnthropicApi()` 的目的是让 TCP+TLS 握手（约 100-200ms）与后续的 action-handler 工作并行执行。注释原文：

```typescript
// src/entrypoints/init.ts:153-158
// Preconnect to the Anthropic API — overlap TCP+TLS handshake
// (~100-200ms) with the ~100ms of action-handler work before the API
// request. After CA certs + proxy agents are configured so the warmed
// connection uses the right transport. Fire-and-forget; skipped for
// proxy/mTLS/unix/cloud-provider where the SDK's dispatcher wouldn't
// reuse the global pool.
```

### 4.3 为什么要分成两个阶段

`init()` 只做"安全操作"，而有一件事被故意推迟到信任建立之后：`applyConfigEnvironmentVariables()`（完整版环境变量应用）。

原因是：项目配置文件（`CLAUDE.md`、`.claude/settings.json`）可能包含任意 Shell 环境变量，这些变量理论上能影响程序行为。在用户确认信任当前项目之前，应用这些变量存在潜在风险。

信任建立之后，`main.tsx` 的交互路径会调用 `initializeTelemetryAfterTrust()`，其内部会调用完整版的 `applyConfigEnvironmentVariables()`，将远程管理设置（Remote Managed Settings）中的变量也一并应用。

另外，git 命令也受到同样保护。`prefetchSystemContextIfSafe()` 在用户未建立信任时会跳过 git 操作（`getSystemContext()` 内部会跑 `git status`），因为 git 钩子（hooks）和配置（如 `core.fsmonitor`）可以执行任意代码：

```typescript
// src/main.tsx:360-380
function prefetchSystemContextIfSafe(): void {
  // Git commands can execute arbitrary code via hooks and config (e.g., core.fsmonitor,
  // diff.external), so we must only run them after trust is established or in
  // non-interactive mode where trust is implicit.
  const hasTrust = checkHasTrustDialogAccepted();
  if (hasTrust) {
    void getSystemContext();
  }
  // Otherwise, don't prefetch - wait for trust to be established first
}
```

---

## 5. bootstrap/state.ts：进程级全局状态

**文件**：`src/bootstrap/state.ts`

这个文件是整个程序的"全局状态单例"。文件顶部有一行注释，态度很强硬：

```typescript
// src/bootstrap/state.ts:31
// DO NOT ADD MORE STATE HERE - BE JUDICIOUS WITH GLOBAL STATE
```

### 5.1 State 类型结构

`State` 类型涵盖了进程生命周期内所有需要跨模块共享的字段，按职责分组：

**运行时度量**：`totalCostUSD`、`totalAPIDuration`、`totalToolDuration`、`turnToolCount` 等，用于计费和性能监控。

**工作目录追踪**：

```typescript
// src/bootstrap/state.ts:46-50
originalCwd: string       // stable: set once at startup, used for project identity
projectRoot: string       // also stable, set once, for history/skills/sessions
cwd: string               // dynamic: can change via cd-like operations
```

`originalCwd` 和 `projectRoot` 在启动时设置一次，不随会话内部的目录切换而变化；`cwd` 才是动态跟踪的当前工作目录。

**模型配置**：`mainLoopModelOverride`、`initialMainLoopModel`、`modelStrings`、`modelUsage`。

**遥测基础设施**：`meter`、`sessionCounter`、`loggerProvider`、`eventLogger` 等 OpenTelemetry 相关字段。

**会话标志**：`sessionBypassPermissionsMode`、`sessionTrustAccepted`、`scheduledTasksEnabled`、`hasExitedPlanMode` 等。

**缓存与优化**：`promptCache1hAllowlist`、`systemPromptSectionCache`、`invokedSkills` 等。

State 类型的字段超过 80 个，但它们都有一个共性：需要在多个模块之间共享，并且不适合放在 React 的状态管理层。

### 5.2 单例实现

```typescript
// src/bootstrap/state.ts（initialState 之后）
const stateInstance = { ...initialState }

export function getOriginalCwd(): string { return stateInstance.originalCwd }
export function setOriginalCwd(cwd: string): void { stateInstance.originalCwd = cwd }
// ... 80+ getter/setter 对
```

没有用 Proxy、没有 Observable、没有发布订阅——就是一个朴素的模块级对象，加上成对的 getter 和 setter。模块加载时初始化一次，进程生命周期内保持唯一。这个方案的优点是对调用方完全透明，调试时直接可见，不需要理解任何框架机制。

### 5.3 bootstrap/state.ts 与 AppState 的区别

`src/state/AppStateStore.ts` 里有另一个状态系统——`AppState`，它才是 React 组件层的状态。两者分工明确：

`bootstrap/state.ts` 管理的是**进程级状态**：整个进程生命周期有效，无论是否有 UI，都可以访问；通过导出的 getter/setter 直接读写；没有变更通知机制。

`AppState` 管理的是**UI 层状态**：React 组件树需要的状态，涵盖当前输入内容、消息列表、权限模式、界面配置等；通过 Zustand-style 的 `createStore` 管理，变更会触发组件重新渲染；通过 `ToolUseContext.getAppState / setAppState` 传递给工具层。

简单说：`bootstrap/state.ts` 对 React 一无所知，`AppState` 对进程级状态一无所知，两者通过 `main.tsx` 的组装层连接。

---

## 6. 模式树：五条执行路径

`main()` 函数在解析完参数之后，会根据用户的调用方式走向五条不同的执行路径：

**交互式 REPL**（默认路径）：用户直接运行 `claude` 或 `claude "任务描述"`，进入完整的交互式终端界面。经历 init → 信任对话 → ToolUseContext 组装 → React/Ink 渲染。

**无头模式（Headless Mode）**：`claude -p "..."` 或管道输入（`echo "..." | claude`）。跳过 UI，直接执行任务并输出结果到 stdout，适合 CI 环境和脚本集成。

**MCP 服务器模式**：`claude mcp serve`。把 Claude Code 作为 MCP（Model Context Protocol）服务器运行，供其他工具连接。

**远程 / 协调者模式（Coordinator Mode）**：`--remote` 标志。由 `COORDINATOR_MODE` Feature Flag 控制，在外部发布版中不存在。

**打印模式（Print Mode）**：`--print` 标志。类似无头模式的变体，通常用于输出单次响应。

这几条路径的共同特点是：越偏向"无头"的路径，对 UI 组件的依赖越少，启动开销也越小。`--bare` 模式（`CLAUDE_CODE_SIMPLE=1`）甚至会跳过所有首次渲染后的预取操作。

---

## 7. ToolUseContext：依赖注入万物袋

在交互式 REPL 路径中，main.tsx 在调用 `launchRepl()` 之前会组装一个 `ToolUseContext` 对象。这是整个系统的依赖注入（Dependency Injection）容器，把工具执行所需的所有外部依赖打包在一起传递给 REPL 组件树。

关键字段：

```typescript
// 组装发生在 main.tsx 的交互式路径中
const toolUseContext = {
  options: {
    tools: getTools(),                               // all available tools
    commands: getCommands(),                         // slash commands
    mcpClients: getMcpToolsCommandsAndResources(),   // MCP server connections
    mainLoopModel: getMainLoopModel(),               // current model setting
  },
  getAppState,    // bound to Zustand store getter
  setAppState,    // bound to Zustand store setter
  setToolJSX,     // React state setter for tool output rendering
  messages,       // current session message array
  abortController // cancellation signal
}
```

`ToolUseContext` 的存在解决了一个架构问题：工具（BashTool、FileEditTool 等）需要访问 MCP 客户端、当前模型设置、应用状态等，但这些东西在工具模块加载时并不存在，也不应该通过全局单例暴露（那会让测试变得困难）。通过 `ToolUseContext` 传递，工具实现只依赖接口，测试时可以注入 Mock。

---

## 8. replLauncher.tsx：最后一步

**文件**：`src/replLauncher.tsx`

这个文件的代码量极少，职责也清晰：把 `App` 和 `REPL` 两个核心组件动态导入并渲染。

```typescript
// src/replLauncher.tsx:12-22
export async function launchRepl(
  root: Root,
  appProps: AppWrapperProps,
  replProps: REPLProps,
  renderAndRun: (root: Root, element: React.ReactNode) => Promise<void>
): Promise<void> {
  const { App } = await import('./components/App.js')
  const { REPL } = await import('./screens/REPL.js')
  await renderAndRun(root, <App {...appProps}><REPL {...replProps} /></App>)
}
```

`App` 和 `REPL` 都用动态 `import()` 而不是静态 import，目的是把这两个组件（以及它们依赖的整个 React 组件树）的加载延迟到真正需要渲染的时刻。对于无头模式，这两个组件从来不会被加载，减少了内存占用。

`renderAndRun` 是从 `src/interactiveHelpers.ts` 传入的，它封装了 Ink 的 `render()` 调用，将 React 组件树渲染为终端 ANSI 输出。

### 8.1 首次渲染后的延迟预取

`launchRepl()` 完成首次渲染后，`startDeferredPrefetches()` 被调用，在后台并行预热各种缓存：

```typescript
// src/main.tsx:388-431
export function startDeferredPrefetches(): void {
  // This function runs after first render, so it doesn't block the initial paint.
  void initUser();
  void getUserContext();
  prefetchSystemContextIfSafe();
  void getRelevantTips();
  void countFilesRoundedRg(getCwd(), AbortSignal.timeout(3000), []);
  void initializeAnalyticsGates();
  void refreshModelCapabilities();
  void settingsChangeDetector.initialize();
  // ...
}
```

这些操作被刻意推迟到首次渲染之后，目的是不阻塞终端界面的出现。用户在看到提示符并开始思考和打字的这段时间里，这些后台任务已经在并行完成。在 `--bare` 模式或启动性能基准测试（`CLAUDE_CODE_EXIT_AFTER_FIRST_RENDER`）模式下，这些操作全部被跳过。

---

## 9. 启动时序的整体观

把上述所有环节放在一起，一次典型的交互式启动大约经历以下时序（时间是量级参考，实际因机器和网络而异）：

| 阶段 | 耗时量级 | 关键操作 |
|---|---|---|
| cli.tsx 顶层 | <1ms | 快速路径检查，版本号直接返回 |
| main.tsx 模块加载 | ~135ms | 并行触发 MDM 读取 + Keychain 预取 |
| init() Phase 1 | ~20ms | 配置加载，TLS 配置，API 预连接 |
| 信任对话 / 跳过 | 用户交互 | 首次使用显示，此后跳过 |
| init() Phase 2 | <5ms | 完整环境变量应用，遥测初始化 |
| MCP 客户端连接 | ~50-200ms | 并发连接所有配置的 MCP 服务器 |
| ToolUseContext 组装 | <5ms | 工具列表、命令列表组装 |
| React/Ink 首次渲染 | ~10ms | App + REPL 组件树渲染到终端 |
| 延迟预取 | 异步 | 在用户打字期间后台完成 |

API 预连接（`preconnectAnthropicApi()`）、MDM 读取、Keychain 预取这三个操作被精心安排为与模块加载时间重叠，这是启动性能优化的核心手法。

---

## 关键要点

理解本章之后，以下几点是值得记住的：

**cli.tsx 是轻量路由器，不是框架。** 它存在的唯一理由是用最小代价把请求分发出去，避免为 `--version` 这样的简单操作加载几百个模块。动态 import 是实现这一目标的关键技术。

**两阶段 init 设计有明确的安全语义。** 第一阶段只做不依赖用户信任的操作；第二阶段在信任建立后才应用可能影响程序行为的配置变量和执行 git 操作。这个边界不是性能优化，而是安全约束。

**bootstrap/state.ts 是有意为之的粗暴设计。** 直接的对象字段 + 成对 getter/setter，没有任何响应式框架——这是保持 bootstrap 代码作为"导入图中的叶节点"的必要代价。复杂的响应式机制会引入额外的模块依赖，破坏快速路径。

**ToolUseContext 是显式依赖注入的体现。** 工具执行需要的所有外部依赖都通过这个容器传入，而不是从全局状态直接读取。这让工具的单元测试成为可能，也让工具的行为完全可预测。

**延迟预取利用了用户的思考时间。** 从终端显示到用户第一次按键，中间通常有几秒钟的间隙。`startDeferredPrefetches()` 正是把所有"有用但不紧迫"的工作塞进这个窗口里。


<!-- file: 第03章-核心类型体系.md -->

# 第 03 章：核心类型体系

## 学习目标

读完本章，你应该能够：

1. 解释 `Tool<Input, Output, P>` 泛型的三个类型参数各自的作用，以及为什么 `Input` 必须约束为 `AnyObject`
2. 说出 `ToolUseContext` 中最重要的 10 个字段，并描述它们在工具调用链中的用途
3. 理解 `buildTool()` 工厂函数如何用"默认值填充"策略替代每个工具手写样板代码
4. 区分 `Command` 辨别联合的三种变体，以及为什么 `LocalJSXCommand` 需要延迟加载
5. 对 `TaskType` 的 7 种类型、`TaskStatus` 的 5 种状态、以及终止状态判断函数形成清晰认知
6. 解释品牌类型（Branded types）在编译时防止 ID 混用的工作原理
7. 理解 `DeepImmutable<T>` 如何通过递归只读将状态变异从根上封堵

---

Claude Code 最吸引人的地方之一，是它的代码并非堆砌起来的——而是由一套精心设计的类型体系支撑。这套类型体系并不是事后补上的注解，而是整个系统的"骨骼"：工具如何被调用、权限如何被决策、任务如何流转、状态如何更新，全都由类型合同（Type Contract）在编译期保证。

本章逐层拆解这套类型体系。

---

## 1. `Tool<Input, Output, P>`：通用工具契约

`src/Tool.ts` 是整个代码库的核心文件，全文约 800 行。其中最重要的定义是这个三参数泛型接口：

```typescript
// src/Tool.ts:362-466
export type Tool<
  Input extends AnyObject = AnyObject,
  Output = unknown,
  P extends ToolProgressData = ToolProgressData,
> = {
  readonly name: string
  readonly inputSchema: Input          // Zod schema, used for runtime validation
  readonly inputJSONSchema?: ToolInputJSONSchema  // For MCP tools
  outputSchema?: z.ZodType<unknown>

  call(
    args: z.infer<Input>,
    context: ToolUseContext,
    canUseTool: CanUseToolFn,
    parentMessage: AssistantMessage,
    onProgress?: ToolCallProgress<P>,
  ): Promise<ToolResult<Output>>

  description(
    input: z.infer<Input>,
    options: {
      isNonInteractiveSession: boolean
      toolPermissionContext: ToolPermissionContext
      tools: Tools
    },
  ): Promise<string>

  isConcurrencySafe(input: z.infer<Input>): boolean
  isEnabled(): boolean
  isReadOnly(input: z.infer<Input>): boolean
  isDestructive?(input: z.infer<Input>): boolean
  checkPermissions(input: z.infer<Input>, context: ToolUseContext): Promise<PermissionResult>

  maxResultSizeChars: number
  // ... 20+ more optional methods
}
```

三个类型参数各司其职：

`Input extends AnyObject` 是 Zod schema 类型，约束为 `z.ZodType<{ [key: string]: unknown }>`。它同时扮演两个角色：在运行时作为 `inputSchema` 字段的值进行参数校验，在编译期通过 `z.infer<Input>` 将 Zod schema "推导"为 TypeScript 类型。这个设计让你在定义一次 Zod schema 之后，所有方法的参数类型都自动保持同步，不需要手动维护 TypeScript 接口和 Zod schema 两份代码。

`Output` 是工具执行结果的类型参数，默认 `unknown`。它被 `ToolResult<Output>` 包裹返回，而不是直接返回——这是刻意的设计：`ToolResult` 携带的不只是结果数据，还有可能改变会话状态的 `contextModifier`、需要插入对话的 `newMessages`，以及 MCP 协议元数据。

```typescript
// src/Tool.ts:321-336
export type ToolResult<T> = {
  data: T
  newMessages?: (UserMessage | AssistantMessage | AttachmentMessage | SystemMessage)[]
  // contextModifier is only honored for tools that aren't concurrency safe.
  contextModifier?: (context: ToolUseContext) => ToolUseContext
  /** MCP protocol metadata (structuredContent, _meta) to pass through to SDK consumers */
  mcpMeta?: {
    _meta?: Record<string, unknown>
    structuredContent?: Record<string, unknown>
  }
}
```

`P extends ToolProgressData` 是进度回调的数据类型参数。当工具执行时间较长（比如 BashTool 跑耗时脚本），它通过 `onProgress` 回调流式输出中间状态。`P` 的默认值是基类型 `ToolProgressData`，具体工具可以收窄为更精确的类型，例如 `BashProgress`、`AgentToolProgress` 等。

### 值得注意的几个方法签名

`isConcurrencySafe` 这个方法决定了工具能否并发执行。如果返回 `false`，则 `contextModifier`（在 `ToolResult` 里）会被执行，允许工具修改共享上下文；如果返回 `true`，`contextModifier` 被忽略，以避免并发写入冲突。这个设计把并发安全声明权交给了工具本身，而非调用层。

`isSearchOrReadCommand` 是 UI 折叠的依据。返回 `{ isSearch: true }` 或 `{ isRead: true }` 的工具，在对话界面中不会展开显示完整结果，而是折叠成一行摘要——这是为什么大量文件读取和搜索操作在界面上显得很"干净"的原因。

`shouldDefer` 和 `alwaysLoad` 控制工具是否走延迟加载路径。当工具数量很多时（尤其是 MCP 工具），主提示词中不会列出所有工具的完整 Schema，而是通过 `ToolSearchTool` 按需检索。标记了 `alwaysLoad: true` 的工具始终出现在初始提示词中，不走检索路径。

---

## 2. `ToolUseContext`：40+ 字段的依赖注入对象

每次工具被调用，`call()` 方法都会收到一个 `ToolUseContext` 对象。这个对象是整个工具生态的依赖注入容器——工具需要读取的所有环境信息和状态操作能力，都通过它传入，而不是通过全局变量或单例访问。

```typescript
// src/Tool.ts:158-300
export type ToolUseContext = {
  options: {
    commands: Command[]
    debug: boolean
    mainLoopModel: string
    tools: Tools
    verbose: boolean
    thinkingConfig: ThinkingConfig
    mcpClients: MCPServerConnection[]
    mcpResources: Record<string, ServerResource[]>
    isNonInteractiveSession: boolean
    agentDefinitions: AgentDefinitionsResult
    maxBudgetUsd?: number
    customSystemPrompt?: string
    appendSystemPrompt?: string
    querySource?: QuerySource
    refreshTools?: () => Tools
  }
  abortController: AbortController
  readFileState: FileStateCache
  getAppState(): AppState
  setAppState(f: (prev: AppState) => AppState): void
  setAppStateForTasks?: (f: (prev: AppState) => AppState) => void
  messages: Message[]
  agentId?: AgentId
  // ... 25+ more fields
}
```

这 40 多个字段按用途大致分为五类：

**静态配置**（`options` 子对象）：会话启动时确定，整个生命周期内不变。包含可用工具列表、模型设置、MCP 客户端连接等。注意 `refreshTools` 是个例外，它是一个可选的回调函数，允许在 MCP 服务器在会话中途连接时刷新工具列表。

**状态读写**：`getAppState()` 读当前全局状态，`setAppState()` 以函数式更新风格写状态（接受 `prev => next` 形式的更新函数，而非直接赋值）。还有一个特殊的 `setAppStateForTasks`，专门用于后台任务和会话钩子——即使在子智能体上下文中 `setAppState` 是空操作，这个方法也能确保任务注册/清理操作能够到达根 Store。

**中止控制**：`abortController` 是标准 Web API 的 `AbortController`，工具应在每次 I/O 操作中传入 `abortController.signal`，以响应用户的中断请求。

**UI 交互**：一系列可选方法，仅在交互式（REPL）上下文中存在。`setToolJSX` 允许工具向界面注入 React 节点；`addNotification` 发布系统通知；`sendOSNotification` 触发操作系统级别的提醒（iTerm2、Kitty、bell 等）；`requestPrompt` 允许工具向用户请求交互输入。这些方法在无头 SDK 模式或非交互式会话中全部是 `undefined`，工具代码必须做空值判断。

**智能体身份**：`agentId` 字段仅在子智能体上下文中存在，主线程该字段为 `undefined`。权限钩子（Hooks）用它来区分主线程调用和子智能体调用，从而实施不同的权限策略。

有一个设计细节值得仔细看：`messages: Message[]` 直接挂在 `ToolUseContext` 上，而不是藏在 `options` 里。这是因为 `messages` 随每次对话轮次变化——工具在执行中如果需要访问对话历史（例如生成压缩摘要），需要读取的是"当前对话快照"，而不是会话启动时的静态配置。

---

## 3. `buildTool()`：Builder 模式与 TypeScript 类型体操

`Tool` 接口有 30 多个方法，但大多数工具只需要实现其中一小部分。为了避免每个工具都手写 `isEnabled: () => true`、`isConcurrencySafe: () => false` 这样的样板代码，代码库提供了 `buildTool()` 工厂函数：

```typescript
// src/Tool.ts:757-792
const TOOL_DEFAULTS = {
  isEnabled: () => true,
  isConcurrencySafe: (_input?: unknown) => false,
  isReadOnly: (_input?: unknown) => false,
  isDestructive: (_input?: unknown) => false,
  checkPermissions: (
    input: { [key: string]: unknown },
    _ctx?: ToolUseContext,
  ): Promise<PermissionResult> =>
    Promise.resolve({ behavior: 'allow', updatedInput: input }),
  toAutoClassifierInput: (_input?: unknown) => '',
  userFacingName: (_input?: unknown) => '',
}

export function buildTool<D extends AnyToolDef>(def: D): BuiltTool<D> {
  // The runtime spread is straightforward; the `as` bridges the gap between
  // the structural-any constraint and the precise BuiltTool<D> return.
  return {
    ...TOOL_DEFAULTS,
    userFacingName: () => def.name,
    ...def,
  } as BuiltTool<D>
}
```

这里有几个值得关注的工程决策：

默认值是**保守的**。`isConcurrencySafe` 默认 `false`（假设不安全），`isReadOnly` 默认 `false`（假设会写入），`isDestructive` 默认 `false`（假设可逆）。需要宽松策略的工具必须显式声明，而不是依赖宽松默认值，这是**失败关闭（fail-closed）**原则的体现。

`checkPermissions` 的默认实现直接返回 `{ behavior: 'allow', updatedInput: input }`，即默认放行。这看起来不安全，但实际上系统有统一的外层权限检查（`permissions.ts`），`checkPermissions` 方法包含的是工具**特定**的权限逻辑——不需要工具特定逻辑的工具，交给统一系统处理即可。

类型层面的关键在 `ToolDef` 和 `BuiltTool` 两个辅助类型：

```typescript
// src/Tool.ts:721-741
type DefaultableToolKeys =
  | 'isEnabled'
  | 'isConcurrencySafe'
  | 'isReadOnly'
  | 'isDestructive'
  | 'checkPermissions'
  | 'toAutoClassifierInput'
  | 'userFacingName'

// ToolDef: same as Tool but defaultable methods are optional
export type ToolDef<Input, Output, P> =
  Omit<Tool<Input, Output, P>, DefaultableToolKeys> &
  Partial<Pick<Tool<Input, Output, P>, DefaultableToolKeys>>

// BuiltTool<D>: for each defaultable key, D's type wins if present, else default fills in
type BuiltTool<D> = Omit<D, DefaultableToolKeys> & {
  [K in DefaultableToolKeys]-?: K extends keyof D
    ? undefined extends D[K]
      ? ToolDefaults[K]
      : D[K]
    : ToolDefaults[K]
}
```

`BuiltTool<D>` 在类型层面精确镜像了运行时的 `{ ...TOOL_DEFAULTS, ...def }` 展开行为——如果 `def` 提供了某个默认键，用 `def` 的类型；如果 `def` 省略了，用默认值的类型。这种类型级别的"展开"使得 `buildTool` 的返回类型完全精确，调用方不会丢失任何类型信息。

使用方式非常简洁。以 GrepTool 为例：

```typescript
// src/tools/GrepTool/GrepTool.ts:1-3
import { z } from 'zod/v4'
import { buildTool, type ToolDef } from '../../Tool.js'

// Only define what differs from defaults
export const GrepTool = buildTool({
  name: GREP_TOOL_NAME,
  inputSchema: inputSchema,
  maxResultSizeChars: 50_000,
  isConcurrencySafe: () => true,   // override: grep is read-only, safe to parallelize
  isReadOnly: () => true,
  // ... call(), description(), etc.
})
```

---

## 4. `Command`：辨别联合的三种变体

斜杠命令（如 `/clear`、`/compact`、`/commit`）通过 `Command` 类型表达，它是一个辨别联合（Discriminated Union），由三种变体组成：

```typescript
// src/types/command.ts:205-206
export type Command = CommandBase &
  (PromptCommand | LocalCommand | LocalJSXCommand)
```

三种变体通过 `type` 字段区分：

`PromptCommand`（`type: 'prompt'`）是"扩展到模型上下文"的命令。它持有一个 `getPromptForCommand()` 方法，调用时返回 `ContentBlockParam[]`，这些内容会被注入当前对话，然后发给 Claude 继续处理。技能系统（Skills）和许多 `/command` 都是这种类型。它还携带 `context: 'inline' | 'fork'` 字段——`inline` 意味着技能内容直接展开进当前对话，`fork` 意味着在独立子智能体中以单独 token 预算运行。

`LocalCommand`（`type: 'local'`）是"本地执行"命令，不调用模型。它通过 `load()` 方法延迟加载模块，返回 `LocalCommandModule`，其中的 `call()` 方法是具体实现。延迟加载确保命令模块只在首次调用时才被解析，避免启动时加载所有命令的开销。

`LocalJSXCommand`（`type: 'local-jsx'`）是带 React UI 的本地命令。它同样通过 `load()` 延迟加载，但 `call()` 返回 `React.ReactNode`——这个节点会通过 `setToolJSX` 被注入到终端 UI 中，实现在命令行里渲染完整的交互式组件（比如 `/mcp` 的 MCP 配置界面、`/settings` 的设置面板）。

```typescript
// src/types/command.ts:74-152
type LocalCommand = {
  type: 'local'
  supportsNonInteractive: boolean
  load: () => Promise<LocalCommandModule>
}

type LocalJSXCommand = {
  type: 'local-jsx'
  /**
   * Lazy-load the command implementation.
   * Returns a module with a call() function.
   * This defers loading heavy dependencies until the command is invoked.
   */
  load: () => Promise<LocalJSXCommandModule>
}
```

`CommandBase` 是所有变体共享的基础字段集合，包含了 `name`、`description`、`availability`（控制在哪种认证环境下可见）、`aliases`、`isEnabled`、`immediate`（绕过队列直接执行）等。

一个有趣的字段是 `isSensitive?: boolean`——当为 `true` 时，命令参数会从对话历史中被编辑掉，防止敏感参数（例如 API Key）出现在 transcript 里。

---

## 5. `Task` 和 `TaskType`：后台任务类型系统

Claude Code 支持多种后台任务（Background Tasks），例如并发执行 Bash 脚本、启动子智能体、连接远程智能体等。这套任务系统的类型定义在 `src/Task.ts` 中。

### 7 种任务类型

```typescript
// src/Task.ts:6-13
export type TaskType =
  | 'local_bash'          // Run a shell command in background
  | 'local_agent'         // An async subagent in the same process
  | 'remote_agent'        // An agent running in a remote session
  | 'in_process_teammate' // A full in-process teammate (with shared memory/UI)
  | 'local_workflow'      // A local workflow script
  | 'monitor_mcp'         // An MCP server health monitor
  | 'dream'               // Internal: speculative prefetch "dreaming" task
```

每种类型在 AppState 中对应一个前缀字符，用于生成任务 ID：`local_bash` → `b`、`local_agent` → `a`、`remote_agent` → `r`、`in_process_teammate` → `t`、`local_workflow` → `w`、`monitor_mcp` → `m`、`dream` → `d`。这让任务 ID 从格式上就能看出任务类型。

`dream` 是个特别的类型，代表推测性预取（Speculative Prefetch）——系统在等待用户输入时，悄悄预测下一步可能需要的工具调用并提前执行，以缩短响应延迟。这种"做梦"式的预执行被设计为不可见的后台活动。

### 5 种任务状态及其流转

```typescript
// src/Task.ts:15-20
export type TaskStatus =
  | 'pending'    // Created but not yet started
  | 'running'    // Currently executing
  | 'completed'  // Finished successfully
  | 'failed'     // Finished with error
  | 'killed'     // Externally terminated

/**
 * True when a task is in a terminal state and will not transition further.
 * Used to guard against injecting messages into dead teammates, evicting
 * finished tasks from AppState, and orphan-cleanup paths.
 */
export function isTerminalTaskStatus(status: TaskStatus): boolean {
  return status === 'completed' || status === 'failed' || status === 'killed'
}
```

`isTerminalTaskStatus` 函数值得单独强调。它封装了"任务已结束"的判断逻辑，让调用方不必手动拼 `status === 'completed' || ...`。注释写明了它的三个使用场景：防止向已死亡的队友注入消息、从 AppState 中驱逐完成的任务、孤儿清理路径。这是一种刻意将业务语义内聚到类型层的设计手法。

每个运行中的任务都有 `TaskStateBase`，记录了任务的快照数据：

```typescript
// src/Task.ts:45-57
export type TaskStateBase = {
  id: string
  type: TaskType
  status: TaskStatus
  description: string
  toolUseId?: string    // Links back to the tool_use block that created this task
  startTime: number
  endTime?: number
  totalPausedMs?: number   // Accumulated paused time (for accurate duration calculation)
  outputFile: string       // Path to disk-persisted output
  outputOffset: number     // Read cursor position in outputFile
  notified: boolean        // Whether user has been notified about completion
}
```

注意 `outputFile` 和 `outputOffset` 的存在：任务输出被持久化到磁盘文件，而不是保存在内存里。这是为了支持大量并发任务和长时间运行的任务——内存不会因为累积任务输出而持续增长，同时输出数据在会话恢复后也不会丢失。

状态流转关系如下图所示：

```mermaid
stateDiagram-v2
    [*] --> pending : createTaskStateBase()
    pending --> running : 任务开始执行
    running --> completed : 执行成功
    running --> failed : 执行出错
    running --> killed : 用户/系统强制终止
    completed --> [*] : isTerminalTaskStatus() = true
    failed --> [*] : isTerminalTaskStatus() = true
    killed --> [*] : isTerminalTaskStatus() = true
```

---

## 6. 权限类型体系：模式、决策与原因

权限系统的类型定义集中在 `src/types/permissions.ts`，这个文件有个有趣的背景：文件头注释说明它的存在是为了打破导入循环（Import Cycles）。

### 权限模式（Permission Modes）

```typescript
// src/types/permissions.ts:16-36
export const EXTERNAL_PERMISSION_MODES = [
  'acceptEdits',       // Auto-accept file edits, ask for commands
  'bypassPermissions', // Skip all permission checks (dangerous)
  'default',           // Ask for everything
  'dontAsk',           // Never ask, auto-allow
  'plan',              // Plan-only mode: no writes/commands
] as const

export type ExternalPermissionMode = (typeof EXTERNAL_PERMISSION_MODES)[number]

// Internal modes include feature-flag-gated additions
export type InternalPermissionMode = ExternalPermissionMode | 'auto' | 'bubble'
export type PermissionMode = InternalPermissionMode

// 'auto' is only included when TRANSCRIPT_CLASSIFIER feature flag is enabled
export const INTERNAL_PERMISSION_MODES = [
  ...EXTERNAL_PERMISSION_MODES,
  ...(feature('TRANSCRIPT_CLASSIFIER') ? (['auto'] as const) : ([] as const)),
] as const satisfies readonly PermissionMode[]
```

`auto` 模式只有在 `TRANSCRIPT_CLASSIFIER` Feature Flag 开启时才出现在运行时可用集合中——这是 Feature Flag 控制功能可见性的典型用法，外部用户的发布版本根本不会看到 `auto` 这个选项。`bubble` 模式是另一个内部模式，用于子智能体向父级"冒泡"权限请求。

### 权限决策结果

`PermissionResult` 是一个四变体联合（包含 `passthrough`），但核心的三种决策是：

```typescript
// src/types/permissions.ts:174-266
// Allow: permission granted, possibly with modified input
type PermissionAllowDecision<Input> = {
  behavior: 'allow'
  updatedInput?: Input        // Tool input may be rewritten (e.g., path normalization)
  userModified?: boolean      // True if a human approved or edited
  decisionReason?: PermissionDecisionReason
  acceptFeedback?: string
  contentBlocks?: ContentBlockParam[]
}

// Ask: user interaction required
type PermissionAskDecision<Input> = {
  behavior: 'ask'
  message: string             // Shown to user
  updatedInput?: Input
  decisionReason?: PermissionDecisionReason
  suggestions?: PermissionUpdate[]
  blockedPath?: string
  pendingClassifierCheck?: PendingClassifierCheck  // async classifier may auto-approve
}

// Deny: permission denied
type PermissionDenyDecision = {
  behavior: 'deny'
  message: string
  decisionReason: PermissionDecisionReason
}
```

`updatedInput` 的存在说明权限系统不只是通过/拒绝，它还可以**修改工具的输入**。这让权限层能够做路径规范化、参数净化，甚至完全替换工具参数，而工具本身完全不感知。

### 权限决策原因（PermissionDecisionReason）

这是一个 9 变体联合，记录了权限决策的原因链：

```typescript
// src/types/permissions.ts:271-324
export type PermissionDecisionReason =
  | { type: 'rule'; rule: PermissionRule }                    // Matched a permission rule
  | { type: 'mode'; mode: PermissionMode }                    // Decided by current mode
  | { type: 'subcommandResults'; reasons: Map<...> }          // Compound command sub-results
  | { type: 'permissionPromptTool'; ... }                     // Custom permission prompt tool
  | { type: 'hook'; hookName: string; hookSource?: string }   // A hook made the decision
  | { type: 'asyncAgent'; reason: string }                    // Background agent restriction
  | { type: 'sandboxOverride'; reason: ... }                  // Sandbox environment override
  | { type: 'classifier'; classifier: string; reason: string } // AI classifier decision
  | { type: 'workingDir'; reason: string }                    // Working directory restriction
  | { type: 'safetyCheck'; reason: string; classifierApprovable: boolean }
  | { type: 'other'; reason: string }
```

这个联合类型的设计意图是可追溯性——每一次权限决策都能说清楚是"因为有规则匹配"、"因为当前模式是 plan"，还是"因为分类器认为这是危险操作"。这对调试权限问题和向用户解释"为什么被拒绝"都至关重要。

类型关系总览：

```mermaid
graph TD
    A["PermissionMode\n(7种变体)"] --> B["ToolPermissionContext\n(DeepImmutable)"]
    B --> C["ToolUseContext.options"]
    D["PermissionResult\n(allow/ask/deny/passthrough)"] --> E["Tool.checkPermissions()"]
    F["PermissionDecisionReason\n(11种变体)"] --> D
    G["PermissionRule\n(source + behavior + value)"] --> F
    H["PermissionRuleSource\n(8种来源)"] --> G
```

---

## 7. `AppState`：150+ 字段的 DeepImmutable 全局状态

`AppState` 是整个 Claude Code 进程的全局 UI 和会话状态。它定义在 `src/state/AppStateStore.ts`：

```typescript
// src/state/AppStateStore.ts:89-158
export type AppState = DeepImmutable<{
  settings: SettingsJson
  verbose: boolean
  mainLoopModel: ModelSetting
  mainLoopModelForSession: ModelSetting
  statusLineText: string | undefined
  expandedView: 'none' | 'tasks' | 'teammates'
  isBriefOnly: boolean
  showTeammateMessagePreview?: boolean
  selectedIPAgentIndex: number
  coordinatorTaskIndex: number
  viewSelectionMode: 'none' | 'selecting-agent' | 'viewing-agent'
  footerSelection: FooterItem | null
  toolPermissionContext: ToolPermissionContext
  kairosEnabled: boolean
  remoteSessionUrl: string | undefined
  remoteConnectionStatus: 'connecting' | 'connected' | 'reconnecting' | 'disconnected'
  replBridgeEnabled: boolean
  replBridgeConnected: boolean
  replBridgeSessionActive: boolean
  // ... 100+ more fields
}> & {
  // TaskState excluded from DeepImmutable because TaskState contains function types
  tasks: { [taskId: string]: TaskState }
  agentNameRegistry: Map<string, AgentId>
  mcp: {
    clients: MCPServerConnection[]
    tools: Tool[]
    commands: Command[]
    resources: Record<string, ServerResource[]>
    pluginReconnectKey: number
  }
  plugins: { /* ... */ }
}
```

注意 `AppState` 的类型结构有一个"交叉分裂"：大部分字段被 `DeepImmutable<{...}>` 包裹，但 `tasks`、`agentNameRegistry`、`mcp`、`plugins` 等字段以 `& { ... }` 的形式追加在外面，**不受** `DeepImmutable` 约束。

这个设计是刻意的，注释已经说明了原因：`TaskState` 包含函数类型（如 `kill()` 方法），而 `DeepImmutable` 通过递归 `readonly` 处理对象，但函数类型不应该被 `readonly` 修饰——函数本来就不可变，再套一层 `readonly` 没有意义且会造成类型推导问题。

### `DeepImmutable<T>` 的实现

```typescript
// src/types/utils.ts (as referenced in Tool.ts and AppStateStore.ts)
export type DeepImmutable<T> = T extends (...args: unknown[]) => unknown
  ? T  // Functions pass through unchanged
  : { readonly [K in keyof T]: DeepImmutable<T[K]> }  // Objects: all keys become readonly, recurse
```

这是一个条件类型（Conditional Type）加映射类型（Mapped Type）的组合。对于函数类型，直接透传；对于对象类型，将所有键标记为 `readonly`，并对每个值递归应用 `DeepImmutable`。最终效果是：被包裹的对象在任何嵌套深度都不能被直接赋值修改。

这个设计的价值在于：当你从 `getAppState()` 拿到 `AppState`，TypeScript 会阻止你写 `state.verbose = true` 这样的直接修改，强迫你通过 `setAppState(prev => ({ ...prev, verbose: true }))` 这种函数式更新路径。这是 React 不可变状态模式的类型系统强制版本。

---

## 8. 品牌类型：编译时 ID 安全

Claude Code 同时管理会话 ID（Session ID）和智能体 ID（Agent ID）。这两者在运行时都是普通字符串，如果用 `string` 类型表达，编译器无法阻止你不小心把会话 ID 传到需要智能体 ID 的地方。品牌类型（Branded Types）解决了这个问题：

```typescript
// src/types/ids.ts
/**
 * Branded types prevent accidentally mixing up session and agent IDs at compile time.
 */
export type SessionId = string & { readonly __brand: 'SessionId' }
export type AgentId = string & { readonly __brand: 'AgentId' }

export function asSessionId(id: string): SessionId {
  return id as SessionId
}

export function asAgentId(id: string): AgentId {
  return id as AgentId
}

// Validate AgentId format: 'a' + optional '<label>-' + 16 hex chars
const AGENT_ID_PATTERN = /^a(?:.+-)?[0-9a-f]{16}$/

export function toAgentId(s: string): AgentId | null {
  return AGENT_ID_PATTERN.test(s) ? (s as AgentId) : null
}
```

`string & { readonly __brand: 'SessionId' }` 这个交叉类型在运行时等价于普通字符串——`__brand` 字段是虚构的，它不存在于任何实际对象中，只是附加在类型上的"标签"。但在编译期，TypeScript 会把 `SessionId` 和 `AgentId` 视为两个不兼容的类型，任何试图混用的代码都会报错。

这套模式有三个函数配合使用：

`asSessionId` 和 `asAgentId` 是"无条件转换"，相当于断言：我知道这个字符串是什么格式，请信任我。在系统边界（例如从配置文件或 API 响应读取 ID）时使用。

`toAgentId` 是"带验证转换"：它用正则表达式验证格式，格式不符合则返回 `null`。智能体 ID 的格式是 `a` + 可选的 `<label>-` + 16 个十六进制字符，这个格式在 `generateTaskId` 函数中也有对应的生成逻辑。

```mermaid
graph LR
    A["string (原始值)"] -->|"asSessionId()"| B["SessionId"]
    A -->|"asAgentId()"| C["AgentId"]
    A -->|"toAgentId() + 格式校验"| D["AgentId | null"]
    B -->|"编译期不兼容"| C
    E["函数需要 AgentId"] -->|"传入 SessionId → 编译报错"| F["类型错误"]
```

---

## 9. Zod v4：运行时 Schema 验证

代码库全面使用 Zod v4，但有一个细节容易遗漏：导入路径是 `'zod/v4'`，而不是通常的 `'zod'`：

```typescript
// src/Tool.ts:10
import type { z } from 'zod/v4'

// src/tools/GrepTool/GrepTool.ts:1
import { z } from 'zod/v4'
```

这是 Zod v4 的子路径导出约定。使用 `'zod/v4'` 是 Zod 官方在 v4 中提供的稳定子路径，使得项目可以在同一个依赖树中同时使用 v3 和 v4 的 Zod，平滑迁移。

Zod schema 在 `Tool` 类型体系中承担双重职责。作为 `inputSchema` 字段的值，它在运行时用于解析和验证 Claude API 返回的工具调用参数——模型生成的 JSON 参数在进入 `call()` 前会经过 Zod 的 `parse()` 校验，类型不符会抛出结构化错误而非隐式失败。在编译期，`z.infer<Input>` 将 Zod schema 类型推导为 TypeScript 类型，所有方法签名中的参数类型都来自这里，确保工具实现与 schema 定义之间没有类型漂移（Type Drift）。

---

## 类型关系总览

下图展示本章各核心类型之间的组合关系：

```mermaid
graph TD
    subgraph "工具合同"
        A["Tool&lt;Input, Output, P&gt;"] --> B["ToolResult&lt;Output&gt;"]
        A --> C["ToolUseContext"]
        A --> D["PermissionResult"]
    end

    subgraph "上下文容器"
        C --> E["AppState (DeepImmutable)"]
        C --> F["options.tools: Tools"]
        C --> G["AgentId (Branded)"]
        C --> H["messages: Message[]"]
    end

    subgraph "状态与任务"
        E --> I["tasks: TaskState[]"]
        I --> J["TaskType (7种)"]
        I --> K["TaskStatus (5种)"]
    end

    subgraph "权限层"
        D --> L["PermissionDecisionReason (11变体)"]
        C --> M["ToolPermissionContext"]
        M --> N["PermissionMode (7变体)"]
    end

    subgraph "命令系统"
        F --> O["Command (辨别联合)"]
        O --> P["PromptCommand"]
        O --> Q["LocalCommand"]
        O --> R["LocalJSXCommand"]
    end

    subgraph "ID 安全"
        G --> S["SessionId (Branded)"]
        G --> T["AgentId (Branded)"]
    end
```

---

## 关键要点

类型安全不是装饰，是设计。Claude Code 的类型体系不是为了通过 `tsc --noEmit` 检查而补写的注解，而是系统架构的第一手表达。`Tool<Input, Output, P>` 的三参数泛型、`PermissionResult` 的辨别联合、`TaskStatus` 的终止状态函数——每一个设计都在用类型系统表达业务约束。

`ToolUseContext` 是显式依赖注入容器。工具通过它获取一切需要的外部能力，而不是通过全局变量。字段上有大量可选标记（`?`），这不是设计缺陷，而是在区分"交互式环境有、无头模式没有"的能力边界，工具必须正确处理 `undefined` 而不是假设总可用。

`buildTool()` 集中管理默认值。"失败关闭"的默认值（`isConcurrencySafe: false`、`isReadOnly: false`）确保新工具在没有显式声明的情况下不会意外获得宽松权限。所有工具都应该通过 `buildTool()` 创建，而不是手动实现 `Tool` 接口。

`DeepImmutable<T>` 强制不可变状态更新路径。从 `getAppState()` 获取的状态对象在任意嵌套层都是只读的，任何修改都必须通过 `setAppState(prev => newState)` 路径进行，这是 React 响应式状态管理模式的类型级保证。

品牌类型用零运行时开销换取编译期安全。`SessionId` 和 `AgentId` 在运行时是普通字符串，`__brand` 字段纯属幻觉，但 TypeScript 会把它们视为不兼容类型，从根上防止 ID 误传。这是 TypeScript 类型系统最优雅的技巧之一。


<!-- file: 第04章-状态管理机制.md -->

# 第 04 章：状态管理机制

## 学习目标

读完本章，你应该能够：

1. 解释两层状态架构（Dual-tier State Architecture）的职责边界，判断一个新字段应该放在哪一层
2. 阅读并理解 `store.ts` 这 35 行代码是如何支撑整个 React 状态系统的
3. 说明为什么 `tasks` 字段不能被 `DeepImmutable<>` 包裹，以及这个设计决策的权衡
4. 理解 `onChangeAppState` 如何作为状态变更的统一副作用入口，以及它解决了什么历史问题
5. 能够为 `AppState` 新增一个字段，并正确地读取和更新它

---

Claude Code 的状态管理在整个代码库中处于中枢地位——几乎所有功能模块都要从状态中读取配置，向状态中写入结果。然而它的实现出人意料地克制：没有 Redux 那样的 Action/Reducer 体系，也没有 MobX 那样的响应式代理，而是一个手写的 35 行微型 store，配合 React 内置的 `useSyncExternalStore` 接入并发模式，再加上一个进程级别的全局单例管理不需要响应性的底层数据。

理解这套架构，是理解整个系统运作方式的关键。

---

## 1. 两层状态的基本格局

在开始看代码之前，需要先建立一个宏观概念：Claude Code 的状态分为截然不同的两层，它们并非同一套机制的不同用法，而是为两种不同需求设计的两套独立方案。

```mermaid
graph TB
    subgraph 进程层["进程层 (Node.js 进程生命周期)"]
        BS["bootstrap/state.ts\n模块级单例\n直接可变对象"]
        BS_R["getSessionId()\ngetTotalCostUSD()\ngetProjectRoot()\n...80+ getter/setter 对"]
    end

    subgraph React层["React 层 (会话生命周期)"]
        Store["store.ts\ncreateStore()\n35 行通用 store"]
        AppStore["AppStateStore.ts\nAppState 类型定义\n150+ 字段"]
        Provider["AppState.tsx\nAppStateProvider\nReact Context"]
        Hook["useAppState(selector)\nuseSyncExternalStore 桥接"]
    end

    subgraph 副作用["副作用层"]
        OCA["onChangeAppState.ts\n状态变更的统一汇聚点"]
    end

    BS --> BS_R
    Store --> AppStore
    Store --> Provider
    Provider --> Hook
    AppStore --> OCA
    OCA -->|"同步权限模式\n清除认证缓存\n持久化配置"| BS
```

两层之间的分工相当清晰：凡是需要触发 React 重渲染的，放进 `AppState`；凡是需要在非 React 代码（Agent 循环、工具执行器、遥测模块）中同步读取的进程级数据，放进 `bootstrap/state.ts`。

下面的对比表描述了两者最本质的区别：

| 维度 | `bootstrap/state.ts` | `AppState`（store + AppStateStore） |
|---|---|---|
| 生命周期 | 进程级，Node.js 进程存在则存在 | 会话级，React 树存在则存在 |
| 访问方式 | 同步函数调用 `getXxx()` / `setXxx()` | `store.getState()` 或 React hook `useAppState()` |
| 响应性 | 无，变更不通知任何监听者 | 有，变更触发订阅该字段的组件重渲染 |
| 不可变性 | 无，直接可变 | 通过 `DeepImmutable<>` 强制只读 |
| 典型内容 | sessionId、API 调用总成本、遥测计数器、模型覆盖 | UI 状态、权限模式、MCP 连接、任务列表 |
| 子代理继承 | 共享（子代理进程可读取父进程的 totalCostUSD） | 不共享（每个子代理有自己独立的 store） |

---

## 2. `store.ts`：35 行背后的设计哲学

`src/state/store.ts` 是这套架构的基石。整个文件只有 35 行，但它实现的东西和 Zustand、Valtio 这些流行状态库的核心逻辑如出一辙。

```typescript
// src/state/store.ts:1-34
type Listener = () => void
type OnChange<T> = (args: { newState: T; oldState: T }) => void

export type Store<T> = {
  getState: () => T
  setState: (updater: (prev: T) => T) => void
  subscribe: (listener: Listener) => () => void
}

export function createStore<T>(
  initialState: T,
  onChange?: OnChange<T>,
): Store<T> {
  let state = initialState
  const listeners = new Set<Listener>()

  return {
    getState: () => state,

    setState: (updater: (prev: T) => T) => {
      const prev = state
      const next = updater(prev)
      if (Object.is(next, prev)) return       // skip if referentially equal
      state = next
      onChange?.({ newState: next, oldState: prev })
      for (const listener of listeners) listener()
    },

    subscribe: (listener: Listener) => {
      listeners.add(listener)
      return () => listeners.delete(listener)   // returns unsubscribe fn
    },
  }
}
```

这 35 行里有几个值得仔细品味的设计决策。

**updater 函数而非直接赋值**。`setState` 接受的是 `(prev: T) => T` 形式的更新函数，而不是直接传入新值。这个设计迫使调用方基于当前状态计算下一个状态，避免了并发场景下读-改-写操作之间的竞态窗口。你在整个代码库中会看到大量这样的用法：

```typescript
// typical usage in the codebase
store.setState(prev => ({
  ...prev,
  toolPermissionContext: {
    ...prev.toolPermissionContext,
    mode: 'plan',
  },
}))
```

**引用相等短路**（`src/state/store.ts:23`）。`Object.is(next, prev)` 这行检查至关重要。如果更新函数返回的是同一个对象引用，store 直接跳过通知。这意味着只要调用方使用展开运算符 `{ ...prev, field: newValue }` 来构造新状态，就自然享有"相同内容不触发重渲染"的优化——但前提是字段值本身也需要是新引用，否则对象引用不变，依然会被跳过。

**`onChange` 钩子与 `listeners` 的顺序**（`src/state/store.ts:25-26`）。在通知 React 订阅者之前，store 先调用 `onChange`。这个顺序保证了副作用（比如同步权限模式到 SDK）在 React 重渲染之前已经完成，避免了副作用在渲染周期中间才生效的竞态问题。

**`subscribe` 返回取消订阅函数**（`src/state/store.ts:31`）。这个模式直接对应了 `useSyncExternalStore` 对 `subscribe` 参数的接口要求——后者要求订阅函数返回一个清理函数。

---

## 3. `AppStateStore.ts`：一份会说话的类型定义

`src/state/AppStateStore.ts` 本身没有运行时逻辑，它是一份纯粹的类型定义文件，但这份类型定义揭示了整个应用在某一时刻"知道"什么。这个文件大约有 400 行，定义了 150 个以上的字段。

### 3.1 DeepImmutable 分割线

`AppState` 的定义有一个引人注意的结构——它不是一个简单的 `type AppState = DeepImmutable<{...}>`，而是一个带 `&` 的交叉类型：

```typescript
// src/state/AppStateStore.ts:89-158
export type AppState = DeepImmutable<{
  settings: SettingsJson
  verbose: boolean
  mainLoopModel: ModelSetting
  mainLoopModelForSession: ModelSetting
  statusLineText: string | undefined
  expandedView: 'none' | 'tasks' | 'teammates'
  toolPermissionContext: ToolPermissionContext
  spinnerTip?: string
  kairosEnabled: boolean
  remoteConnectionStatus: 'connecting' | 'connected' | 'reconnecting' | 'disconnected'
  replBridgeEnabled: boolean
  replBridgeConnected: boolean
  // ... many more fields
}> & {
  // Unified task state - excluded from DeepImmutable because TaskState contains function types
  tasks: { [taskId: string]: TaskState }
  agentNameRegistry: Map<string, AgentId>
  foregroundedTaskId?: string
  mcp: {
    clients: MCPServerConnection[]
    tools: Tool[]
    commands: Command[]
    resources: Record<string, ServerResource[]>
    pluginReconnectKey: number
  }
  todos: { [agentId: string]: TodoList }
  notifications: { current: Notification | null; queue: Notification[] }
  plugins: { enabled: LoadedPlugin[]; disabled: LoadedPlugin[]; ... }
  // ... more complex fields
}
```

这个分割线不是任意的。注释说得很清楚：`// Unified task state - excluded from DeepImmutable because TaskState contains function types`（`src/state/AppStateStore.ts:159`）。

`DeepImmutable<T>` 的实现在 `src/types/utils.ts` 中，它递归地把所有属性变成 `readonly`，把所有数组变成 `ReadonlyArray`，把所有 `Map` 变成 `ReadonlyMap`。这对于纯数据类型完全没有问题，但 `TaskState` 包含函数字段（比如 `abort: () => void`，用于取消正在进行的 Agent 任务），TypeScript 无法把函数类型标记为 `readonly`，所以这些字段必须排除在 `DeepImmutable<>` 的作用范围之外。

### 3.2 字段的分组逻辑

粗略浏览这 150 多个字段，可以归纳出几个功能群：

UI 控制字段负责管理当前界面的显示状态，比如 `expandedView`（展开哪个面板）、`footerSelection`（底部哪个功能图标被选中）、`viewSelectionMode`（是否在选择 Agent 视图）。这些字段直接驱动 React 组件的渲染分支。

远程桥接字段（`replBridge*` 前缀）有十余个，描述了 Claude Code 与 claude.ai 之间的实时连接状态：是否已连接、会话 URL 是什么、是否正在重连、环境 ID 是什么。这些字段对应了"Always-on bridge"功能，允许用户在网页端观察 CLI 的工作进度。

任务系统字段以 `tasks` 为核心，配合 `foregroundedTaskId`、`viewingAgentTaskId` 实现了多 Agent 任务的前台/后台切换逻辑。

特性门控字段（`kairosEnabled`、`thinkingEnabled`、`bagelActive`、`tungstenActiveSession`）是各种实验性功能的开关，通过 GrowthBook 功能标志（Feature Flag）在运行时决定是否激活。

---

## 4. `AppState.tsx`：把 Store 接入 React

`src/state/AppState.tsx` 扮演着"桥梁"的角色——它把前面那个与 React 无关的通用 store，通过标准的 React 机制暴露给组件树。

### 4.1 Provider 的单例保证

```typescript
// src/state/AppState.tsx:36-57（源码中已经过 React Compiler 编译，以下为原始逻辑）
const HasAppStateContext = React.createContext<boolean>(false)

export function AppStateProvider({ children, initialState, onChangeAppState }: Props) {
  const hasAppStateContext = useContext(HasAppStateContext)
  if (hasAppStateContext) {
    throw new Error("AppStateProvider can not be nested within another AppStateProvider")
  }

  // Store is created once and never changes — stable context value means
  // the provider never triggers re-renders. Consumers subscribe to slices
  // via useSyncExternalStore in useAppState(selector).
  const [store] = useState(
    () => createStore(initialState ?? getDefaultAppState(), onChangeAppState)
  )

  return (
    <HasAppStateContext.Provider value={true}>
      <AppStoreContext.Provider value={store}>
        {children}
      </AppStoreContext.Provider>
    </HasAppStateContext.Provider>
  )
}
```

`HasAppStateContext` 是一个只含布尔值的 Context，专门用来防止嵌套 Provider——一旦嵌套就立刻抛出错误。这个设计的深层原因是：如果允许嵌套，子树就会有自己的 store 实例，外层的状态变更就无法传递进去，会产生非常难以调试的状态不一致。

`useState(() => createStore(...))` 里的初始化函数（lazy initializer）保证 store 只被创建一次，且 `store` 的引用在整个 Provider 存活期间保持不变。Context value 不变意味着 Provider 本身不会触发子组件因 Context 变化而重渲染——消费侧通过 `useSyncExternalStore` 自行订阅所需字段，只有订阅的字段变了才重渲染。

### 4.2 `useSyncExternalStore` 桥接

组件不直接调用 `store.getState()`，而是通过 `useAppState` hook 订阅状态切片（Slice）：

```typescript
// src/state/AppState.tsx:142-163（原始源码逻辑）
export function useAppState<T>(selector: (state: AppState) => T): T {
  const store = useAppStore()

  const get = () => {
    const state = store.getState()
    const selected = selector(state)
    return selected
  }

  return useSyncExternalStore(store.subscribe, get, get)
}
```

`useSyncExternalStore`（React 18 引入）是将外部 store 接入 React 并发模式（Concurrent Mode）的官方方案。它接受三个参数：`subscribe` 函数、获取快照的 `getSnapshot` 函数、以及服务端渲染用的 `getServerSnapshot`。这里 `get` 被传了两次，因为 Claude Code 运行在终端里，不需要区分服务端和客户端快照。

`selector` 的设计是整个性能优化的关键。比如：

```typescript
// good: only re-renders when verbose changes
const verbose = useAppState(s => s.verbose)

// good: stable reference, re-renders when the whole object replaces
const { text, promptId } = useAppState(s => s.promptSuggestion)

// bad: new object on every call, always triggers re-render
// const value = useAppState(s => ({ a: s.a, b: s.b }))
```

源码注释（`src/state/AppState.tsx:136-140`）明确警告了最后这种反模式：selector 不能返回新创建的对象，因为 `Object.is` 永远会认为两个不同引用的对象不相等，导致该组件在每次任何状态变更时都重渲染。

---

## 5. `selectors.ts`：将查询逻辑集中管理

`src/state/selectors.ts` 存放的是对 `AppState` 进行推导计算的纯函数（Pure Functions）。这些函数没有副作用，只是从状态中提取或计算出更高层次的数据。

```typescript
// src/state/selectors.ts:18-40
export function getViewedTeammateTask(
  appState: Pick<AppState, 'viewingAgentTaskId' | 'tasks'>,
): InProcessTeammateTaskState | undefined {
  const { viewingAgentTaskId, tasks } = appState

  // Not viewing any teammate
  if (!viewingAgentTaskId) return undefined

  // Look up the task
  const task = tasks[viewingAgentTaskId]
  if (!task) return undefined

  // Verify it's an in-process teammate task
  if (!isInProcessTeammateTask(task)) return undefined

  return task
}
```

注意这个函数的参数类型：`Pick<AppState, 'viewingAgentTaskId' | 'tasks'>`。这不是写 `AppState` 的偷懒，而是有意为之——它让函数只声明自己真正需要的字段，便于测试（只需提供这两个字段的对象），也防止了函数在内部悄悄访问它"不该"访问的状态。

`getActiveAgentForInput`（`src/state/selectors.ts:59-76`）返回一个辨别联合（Discriminated Union）类型：

```typescript
// src/state/selectors.ts:46-50
export type ActiveAgentForInput =
  | { type: 'leader' }
  | { type: 'viewed'; task: InProcessTeammateTaskState }
  | { type: 'named_agent'; task: LocalAgentTaskState }
```

调用方用 switch 或 if 分支处理三种情况，TypeScript 会强制穷举所有可能性。这是比返回 `null | Task` 更健壮的设计——后者无法区分"当前没有选中 Agent"和"当前选中的是 leader"这两种语义不同的情况。

---

## 6. `onChangeAppState`：统一副作用的汇聚点

`src/state/onChangeAppState.ts` 是整个状态系统里最值得研究的文件之一——不是因为它的代码量大，而是因为它的注释里藏着一段真实的架构演化历史。

### 6.1 它解决了什么问题

文件的注释（`src/state/onChangeAppState.ts:50-64`）记录了这个函数诞生之前的混乱状态：

```typescript
// src/state/onChangeAppState.ts:50-64
// toolPermissionContext.mode — single choke point for CCR/SDK mode sync.
//
// Prior to this block, mode changes were relayed to CCR by only 2 of 8+
// mutation paths: a bespoke setAppState wrapper in print.ts (headless/SDK
// mode only) and a manual notify in the set_permission_mode handler.
// Every other path — Shift+Tab cycling, ExitPlanModePermissionRequest
// dialog options, the /plan slash command, rewind, the REPL bridge's
// onSetPermissionMode — mutated AppState without telling
// CCR, leaving external_metadata.permission_mode stale and the web UI out
// of sync with the CLI's actual mode.
//
// Hooking the diff here means ANY setAppState call that changes the mode
// notifies CCR (via notifySessionMetadataChanged → ccrClient.reportMetadata)
// and the SDK status stream (via notifyPermissionModeChanged → registered
// in print.ts). The scattered callsites above need zero changes.
```

用大白话说：修改权限模式（Permission Mode）的路径有 8 条以上（按 Shift+Tab、点击对话框按钮、输入 `/plan` 命令、rewind 操作……），但通知 Web UI（CCR）权限变了的代码只覆盖了其中 2 条。结果就是 Web UI 经常显示陈旧的权限状态。修复方案不是逐一给 8 条路径添加通知代码，而是在 store 的 `onChange` 回调里做一次差分（diff）检查——不管是哪条路径触发的，只要 `toolPermissionContext.mode` 变了，就通知所有相关方。

### 6.2 它现在做什么

```typescript
// src/state/onChangeAppState.ts:43-171（简化展示核心逻辑）
export function onChangeAppState({ newState, oldState }) {
  // 1. 权限模式变更 → 通知 CCR（Web UI）和 SDK 状态流
  const prevMode = oldState.toolPermissionContext.mode
  const newMode = newState.toolPermissionContext.mode
  if (prevMode !== newMode) {
    const prevExternal = toExternalPermissionMode(prevMode)
    const newExternal = toExternalPermissionMode(newMode)
    if (prevExternal !== newExternal) {
      notifySessionMetadataChanged({ permission_mode: newExternal, ... })
    }
    notifyPermissionModeChanged(newMode)
  }

  // 2. mainLoopModel 变更 → 持久化到用户设置文件，同步 bootstrap/state.ts
  if (newState.mainLoopModel !== oldState.mainLoopModel) {
    updateSettingsForSource('userSettings', { model: newState.mainLoopModel })
    setMainLoopModelOverride(newState.mainLoopModel)
  }

  // 3. expandedView 变更 → 持久化到 globalConfig
  if (newState.expandedView !== oldState.expandedView) {
    saveGlobalConfig(current => ({ ...current, showExpandedTodos: ..., showSpinnerTree: ... }))
  }

  // 4. settings 变更 → 清除认证缓存、重新应用环境变量
  if (newState.settings !== oldState.settings) {
    clearApiKeyHelperCache()
    clearAwsCredentialsCache()
    clearGcpCredentialsCache()
    if (newState.settings.env !== oldState.settings.env) {
      applyConfigEnvironmentVariables()
    }
  }
}
```

这个函数处理的每一块都是一个"AppState 变更 → 外部系统同步"的管道。它是 AppState 与进程级状态（bootstrap）、持久化配置（globalConfig）、外部通知（CCR/SDK）之间的唯一桥接层。

值得注意的是，`onChangeAppState` 被作为 `createStore` 的 `onChange` 参数传入（`src/state/AppState.tsx` 中的 `Provider`），这意味着它在每次任何字段变更时都会被调用，通过差分比较决定哪些副作用需要触发。这是"有副作用就在 onChange 里做差分"和"无副作用则不关心"的边界划分。

---

## 7. `bootstrap/state.ts`：进程级单例

`src/bootstrap/state.ts` 文件顶部的注释是整个文件最重要的一行：

```typescript
// src/bootstrap/state.ts:31
// DO NOT ADD MORE STATE HERE - BE JUDICIOUS WITH GLOBAL STATE
```

这行注释出现了两次（第 31 行和第 259 行）。这种重复不是错误，而是在强调：全局单例是有代价的，每新增一个字段，就多了一个需要在测试之间手动重置、在子进程中谨慎处理的全局变量。

### 7.1 结构

```typescript
// src/bootstrap/state.ts:45-257（类型定义部分）
type State = {
  originalCwd: string    // resolved once at startup, never changes
  projectRoot: string    // stable project root, set by --worktree
  totalCostUSD: number   // accumulated API cost this session
  totalAPIDuration: number
  sessionId: SessionId
  parentSessionId: SessionId | undefined
  isInteractive: boolean
  // telemetry (OpenTelemetry)
  meter: Meter | null
  sessionCounter: AttributedCounter | null
  // ... 80+ more fields
}
```

实现方式是一个模块级对象（Module-level Object），通过 `getInitialState()` 初始化：

```typescript
// src/bootstrap/state.ts:260-420（简化）
function getInitialState(): State {
  const resolvedCwd = realpathSync(cwd()).normalize('NFC')
  return {
    originalCwd: resolvedCwd,
    projectRoot: resolvedCwd,
    totalCostUSD: 0,
    sessionId: randomUUID() as SessionId,
    // ...
  }
}

const stateInstance = { ...getInitialState() }

export function getSessionId(): SessionId { return stateInstance.sessionId }
export function switchSession(newId: SessionId): void { stateInstance.sessionId = newId }
export function getTotalCostUSD(): number { return stateInstance.totalCostUSD }
export function addCost(usd: number): void { stateInstance.totalCostUSD += usd }
// ...
```

每个字段都有对应的 getter（有时还有 setter 或 adder），外部只通过这些函数访问，不直接操作 `stateInstance`。

### 7.2 为什么不全部用 AppState

一个自然的问题是：既然 AppState 已经有了那么多字段，为什么还要维护 bootstrap 这个单独的单例？

原因有三。第一是访问点不同：Agent 循环的核心代码（`src/query.ts`、工具实现、遥测上报）在完全没有 React 上下文的情况下运行，它需要同步、零依赖地读取 sessionId 或累加 totalCostUSD，调用 `getSessionId()` 一行就够了，不需要 store 引用。第二是响应性不对称：sessionId、totalCostUSD 这些字段根本不需要触发 UI 重渲染，放进 AppState 会白白消耗 React 的调度开销。第三是子代理的继承问题：子代理进程与父进程共享同一个 Node.js 模块图，bootstrap 单例天然被继承；而 AppState 对每个会话（React 树）是独立的，子代理有自己的 store。

---

## 8. 实践：添加一个新的状态字段

理解了架构之后，添加新字段的步骤就相对清晰了。以添加一个"当前会话的自定义标题"字段为例，演示完整流程。

**第一步，判断放在哪一层**。这个标题需要在 UI 里显示，需要触发 Header 组件重渲染——放 AppState。

**第二步，在 AppStateStore.ts 里添加类型**。先判断这个字段是否可以被 DeepImmutable 包裹。字符串是纯数据类型，可以放在 `DeepImmutable<{...}>` 的范围内：

```typescript
// in src/state/AppStateStore.ts, inside the DeepImmutable block
export type AppState = DeepImmutable<{
  // ... existing fields
  sessionTitle: string | undefined   // add here
}> & {
  // ... mutable fields
}
```

**第三步，在 `getDefaultAppState()` 里添加默认值**：

```typescript
// in src/state/AppStateStore.ts, getDefaultAppState function
export function getDefaultAppState(): AppState {
  return {
    // ... existing defaults
    sessionTitle: undefined,
  }
}
```

**第四步，在组件里读取**：

```typescript
// in any React component inside AppStateProvider
const sessionTitle = useAppState(s => s.sessionTitle)
```

**第五步，更新它**：

```typescript
// using useSetAppState
const setAppState = useSetAppState()
setAppState(prev => ({ ...prev, sessionTitle: 'My Research Session' }))

// or using store directly in non-React code
store.setState(prev => ({ ...prev, sessionTitle: 'My Research Session' }))
```

如果这个字段的变更需要触发副作用（比如持久化到磁盘），在 `onChangeAppState.ts` 里添加差分处理：

```typescript
// in src/state/onChangeAppState.ts
if (newState.sessionTitle !== oldState.sessionTitle) {
  // persist or notify external systems
}
```

---

## 关键要点

Claude Code 的状态管理体现了一种务实的工程判断。

store.ts 的 35 行证明了一件事：你不需要框架来管理状态，你只需要一个带差分检查的发布-订阅模式，再加上 React 官方提供的外部 store 接入钩子。把状态逻辑本身（store.ts）和 React 绑定（AppState.tsx）分开，意味着 store 可以被非 React 代码使用，也意味着可以被独立测试。

两层架构的划分不是任意的，而是由访问场景决定的。进程级、无需响应性、需要在任何代码路径中同步读取的数据，用 bootstrap 单例；会话级、需要驱动 UI 更新的数据，用 AppState store。混淆这两层会带来要么过度的重渲染，要么 React 上下文缺失时的运行时错误。

`DeepImmutable<>` 的作用范围恰好揭示了状态设计中的一个真实约束：不可变性和函数类型不相容。`tasks` 字段被排除在外，不是偷懒，而是 TypeScript 类型系统本身无法表达"含函数的只读对象"这个语义，所以只能用架构上的分隔来替代编译期保证。

`onChangeAppState` 的注释是整个代码库里最好的"设计决策记录"之一——它告诉你，当你发现一个副作用被多条代码路径漏掉时，正确的做法不是给每条路径单独打补丁，而是找到那个所有路径都必须经过的单一节点，把副作用放在那里。

---

**延伸阅读**

- 第 02 章"启动流程与初始化"描述了 `AppStateProvider` 如何在 REPL 启动时被挂载，以及 `onChangeAppState` 如何作为参数传入
- 第 07 章"权限与安全模型"会深入讲解 `toolPermissionContext.mode` 的 8+ 条变更路径，以及 `onChangeAppState` 如何保证它们都触发正确的同步
- 第 05 章"Agent 循环引擎"会展示 `bootstrap/state.ts` 中的 `totalCostUSD` 等字段是如何在 `query.ts` 的核心循环里被更新的


<!-- file: 第05章-Agent循环引擎.md -->

# 第5章 — Agent 循环引擎

## 本章导读

读完本章，你应该能够：

1. 解释为什么 Agent 行为必须用一个 `while(true)` 循环来驱动，而不是简单的函数递归
2. 区分 `query()` 与 `queryLoop()` 的职责边界，说清楚外层门面的价值
3. 逐字段读懂 `State` 结构，理解每个字段在跨迭代状态传递中的作用
4. 说出循环进入 API 调用之前会依次经历哪四重预处理，以及它们的顺序为何不能颠倒
5. 掌握全部 7 条 `continue` 路径的触发条件和退出时的状态变更，能在代码里快速定位某条路径
6. 理解 stop hooks 机制的设计动机，知道哪些副作用在这里执行、哪些被有意排除
7. 理解 `QueryConfig` 与 `QueryDeps` 的解耦设计，能用它为循环逻辑写单元测试

---

每当你在 Claude Code 里输入一条指令并按下回车，背后真正工作的是一个叫做 `queryLoop` 的函数。它是整个 Agent 能力的发动机：负责把消息发送给模型，接收流式回复，执行工具调用，处理各种错误和恢复逻辑，然后决定是继续还是退出。

很多 Agent 框架把这套逻辑藏在复杂的事件总线或插件系统之后。Claude Code 的选择截然不同——所有的控制流都显式地写在一个大循环里。这不是粗糙，而是经过深思熟虑的设计：当错误恢复、上下文压缩、token 预算管理全都在同一个可见的地方，调试和推理就变得直接了当。

本章将带你逐层解开这个循环的结构。

---

## 5.1 为什么需要一个循环

要理解循环的必要性，先想一个最简单的场景：用户问了个问题，模型直接给出了文字回答。这种情况下，一次 API 调用就够了，不需要任何循环。

但 Claude Code 的核心价值在于工具调用。当模型回复里包含一个 `tool_use` 块——比如让它读取某个文件——系统就必须真正去执行这个读取操作，然后把结果作为新的用户消息发回给模型，让模型继续处理。这天然就是多轮的：工具调用结果作为下一轮的输入，下一轮的输出可能又触发新的工具调用，如此往复直到模型停止请求工具。

工具调用只是循环存在的第一个理由。还有更多：

上下文压缩（Compaction）需要循环。当对话历史积累到接近模型的上下文窗口上限时，系统需要把历史消息压缩成摘要，然后用这个更短的历史重新开始下一轮请求。这是一个"中途改变输入再重试"的操作，本质上就是 `continue`。

错误恢复需要循环。当 API 返回 `prompt_too_long` 错误，系统不该直接报错退出，而是尝试压缩上下文、删除不必要的附件，然后用更小的消息重试。这同样是循环。

Token 预算管理需要循环。在某些场景下，即使模型已经给出了一个完整回答，如果还没用完分配的 token 预算，系统会主动注入一条提示，要求模型继续完善答案。这又是一次循环迭代。

如果用递归来实现，上面这些场景的堆栈会越来越深，难以追踪且有栈溢出风险。`while(true)` 的显式循环把所有这些重试逻辑压平在同一层，状态通过 `state = {...}; continue` 在迭代间传递，清晰而安全。

---

## 5.2 外层函数 `query()`：简洁的门面

`src/query.ts:219` 是整个 Agent 循环对外暴露的入口：

```typescript
// src/query.ts:219
export async function* query(
  params: QueryParams,
): AsyncGenerator<
  | StreamEvent
  | RequestStartEvent
  | Message
  | TombstoneMessage
  | ToolUseSummaryMessage,
  Terminal
> {
  const consumedCommandUuids: string[] = []
  const terminal = yield* queryLoop(params, consumedCommandUuids)
  // Only reached if queryLoop returned normally. Skipped on throw (error
  // propagates through yield*) and on .return() (Return completion closes
  // both generators). This gives the same asymmetric started-without-completed
  // signal as print.ts's drainCommandQueue when the turn fails.
  for (const uuid of consumedCommandUuids) {
    notifyCommandLifecycle(uuid, 'completed')
  }
  return terminal
}
```

这个函数极短，只做了两件事。第一，把实际工作完全代理给 `queryLoop`，用 `yield*` 把内层生成器的所有产出原封不动地传给调用方。第二，在循环正常结束后，通知所有被消费的命令已完成生命周期。

注意注释里那句话：这段收尾代码只在"正常返回"时执行。如果 `queryLoop` 抛出异常，或者调用方提前调用了 `.return()` 中断生成器，这段代码会被跳过。这是 JavaScript 生成器的语义：`yield*` 异常穿透，`return()` 协同关闭。设计者有意利用了这个不对称性——成功的命令得到"已完成"通知，失败和中断的命令不会。

`QueryParams` 是传入的参数包，涵盖了一次查询所需的全部上下文：

```typescript
// src/query.ts:181
export type QueryParams = {
  messages: Message[]               // conversation history
  systemPrompt: SystemPrompt        // system prompt content
  userContext: { [k: string]: string }
  systemContext: { [k: string]: string }
  canUseTool: CanUseToolFn          // permission check function
  toolUseContext: ToolUseContext    // tool execution environment (40+ fields)
  fallbackModel?: string           // model to switch to on failure
  querySource: QuerySource         // e.g. 'repl_main_thread', 'sdk', 'agent:xxx'
  maxOutputTokensOverride?: number
  maxTurns?: number                // max loop iterations
  skipCacheWrite?: boolean
  taskBudget?: { total: number }   // API-level output token budget
  deps?: QueryDeps                 // injectable dependencies for testing
}
```

`querySource` 字段值得特别关注。它标识了本次查询的来源，贯穿整个循环的大量决策分支：是否保存缓存参数供 `/btw` 命令使用、是否运行 stop hooks、是否向 MCP 服务器暴露工具调用上下文……几乎每一处有条件的行为都会检查这个字段。常见的值有 `repl_main_thread`（用户在 REPL 里直接输入的主线程查询）、`sdk`（通过 SDK 调用的）、`agent:xxxx`（子 Agent 发起的）、`compact`（压缩任务发起的）。

---

## 5.3 主循环的骨架：State 与 while(true)

`queryLoop` 的真正起点在 `src/query.ts:241`。函数体可以分为三段：初始化、`while(true)` 循环、以及永远不会被直接执行到的收尾（因为 `while(true)` 只通过 `return` 或 `continue` 退出）。

初始化阶段首先创建 `State` 对象：

```typescript
// src/query.ts:268
let state: State = {
  messages: params.messages,
  toolUseContext: params.toolUseContext,
  maxOutputTokensOverride: params.maxOutputTokensOverride,
  autoCompactTracking: undefined,
  stopHookActive: undefined,
  maxOutputTokensRecoveryCount: 0,
  hasAttemptedReactiveCompact: false,
  turnCount: 1,
  pendingToolUseSummary: undefined,
  transition: undefined,
}
```

`State` 类型是循环的记忆。每次 `continue` 时，代码不是修改现有的 `state` 对象的字段，而是用展开语法构建一个全新的对象：`state = { ...oldState, someField: newValue }; continue`。这个不可变更新（Immutable Update）模式让每次迭代的起点都是一张干净的快照，便于调试和推理，也让 `transition` 字段能精确记录"上一次循环为什么没有退出"。

各字段的含义如下：

`messages` 是传给 API 的消息历史。每次工具调用完成后，新的 assistant 消息和 tool result 消息都会被追加进去，然后通过 `state` 传入下一轮。

`toolUseContext` 是贯穿整个会话的执行上下文容器，包含工具列表、AbortController、权限模式、MCP 客户端等四十多个字段。它本身是引用类型，但更新时也走不可变路径（展开后替换字段）。

`autoCompactTracking` 记录了自动压缩（Auto-Compact）的追踪状态。压缩发生后它会被重置，用于计算"上次压缩以来经过了多少轮"，供压缩触发阈值判断使用。

`maxOutputTokensRecoveryCount` 是 max_output_tokens 错误的恢复计数器。当模型的输出被截断，系统会注入一条"请继续"的提示并重试，最多重试 3 次（`MAX_OUTPUT_TOKENS_RECOVERY_LIMIT`）。这个字段记录已经重试了多少次。

`hasAttemptedReactiveCompact` 是防止无限循环的保险阀。如果因为 `prompt_too_long` 已经尝试过一次响应式压缩，就不再重复尝试。

`maxOutputTokensOverride` 记录是否已经把输出 token 上限从默认的 8k 升级到了 64k。

`pendingToolUseSummary` 是一个异步 Promise，指向"当前轮工具调用的摘要"的生成任务。它在工具执行完成后立即启动（不阻塞），在下一轮循环开始时才去 `await`，这样摘要生成和下一轮 API 调用就并行执行了。

`stopHookActive` 标记当前是否正处于 stop hook 触发的重试周期内，影响 stop hook 的执行方式。

`turnCount` 是轮次计数器，从 1 开始，每次正常的工具调用循环后加 1，用于与 `maxTurns` 比较。

`transition` 是最后一次 `continue` 的原因记录。在第一轮迭代时它是 `undefined`，此后每个 `continue` 站点都会写入一个描述对象，如 `{ reason: 'next_turn' }` 或 `{ reason: 'max_output_tokens_escalate' }`。这个字段对测试极为有用——测试代码可以直接检查 `state.transition.reason` 来断言走了哪条恢复路径，而不用解析消息内容。

---

## 5.4 循环前准备：四重预处理

每次进入 `while(true)` 循环体，在发起 API 调用之前，代码会对消息列表做一系列预处理。这个顺序是精心设计的，不可随意调换。

```mermaid
flowchart LR
    A["state.messages"] --> B["applyToolResultBudget\n工具结果尺寸截断"]
    B --> C{"HISTORY_SNIP\n开启?"}
    C -->|是| D["snipCompactIfNeeded\n裁剪过旧的工具调用"]
    C -->|否| E["microcompact\n重复工具结果去重"]
    D --> E
    E --> F{"CONTEXT_COLLAPSE\n开启?"}
    F -->|是| G["applyCollapsesIfNeeded\n折叠已提交的段落"]
    F -->|否| H["autocompact\n整体压缩判断"]
    G --> H
    H --> I["发起 API 调用"]
```

**第一步：工具结果尺寸截断（applyToolResultBudget）**

某些工具（如文件读取）可能返回几十万字符的内容。如果不加限制地把这些原始内容全部塞进上下文，很快就会超出模型的 token 限制。`applyToolResultBudget` 在每轮开始时检查消息里的工具结果，对超过单条上限的内容进行截断，替换为"已被截断，完整内容见 session 存储"的占位符。

这一步刻意排在 microcompact 之前。因为 microcompact 是基于 `tool_use_id` 做缓存匹配的，从不检查内容本身——内容替换对它完全透明，两步可以干净地组合。

**第二步：snip 裁剪（HISTORY_SNIP 开启时）**

`snipCompactIfNeeded` 是一种轻量级的历史裁剪策略：识别出对话历史中"非常老的工具调用往返对"，把它们从消息列表里移除，但同时记录一个 boundary 标记。这比完整的压缩代价小得多，适合在上下文略微超标时快速腾出空间。

裁剪释放的 token 数量（`snipTokensFreed`）会被传递给后续的 autocompact，让它在计算"当前 token 使用量"时减去这部分，避免误判为仍然超标。

**第三步：microcompact 微压缩**

`microcompactMessages` 处理的是另一类冗余：当同一个文件在同一轮对话里被多次读取，后几次的读取结果与第一次往往完全相同，但全部保留会浪费大量 token。microcompact 识别出这些重复的工具结果并把它们折叠，保留第一次，后续的用一个极短的占位符替代。

这一步结果里还有一个 `pendingCacheEdits` 字段，用于延迟发布 boundary 消息——它要等 API 返回后才能知道实际删了多少 token，这样 boundary 消息里的数字才是准确的。

**第四步：context collapse 上下文折叠（CONTEXT_COLLAPSE 开启时）**

这个机制比 autocompact 更细粒度：它不是把整个历史压成一条摘要，而是把对话里的某些"段落"折叠成更短的摘要，其余部分保持原样。折叠操作通过一个"提交日志"来持久化，每次 `projectView()` 调用都会重放这些提交，因此折叠效果会跨轮次保留。

这一步刻意排在 autocompact 之前：如果 context collapse 就把 token 降到了阈值以下，autocompact 就不必运行，从而保留了更细粒度的历史。

**第五步：autocompact 自动压缩判断**

`autoCompactIfNeeded` 是"大炮"，会把当前整个消息历史压缩成一条摘要，然后把后续的新消息附在摘要后面继续。这一步有阈值保护——只有当当前 token 使用量超过设定阈值时才触发。触发后，`autoCompactTracking` 会被更新，记录本次压缩的时间点。

压缩完成后，代码并不会 `continue` 重开循环，而是直接用压缩后的消息继续当前迭代的后续步骤。这意味着一次循环迭代里，可以先压缩再调用 API——压缩是"同一轮里的预处理"，不算新的一轮。

---

## 5.5 发起 API 请求：流式调用

预处理完成后，代码进入真正的 API 调用段落（`src/query.ts:659`）：

```typescript
// src/query.ts:659
for await (const message of deps.callModel({
  messages: prependUserContext(messagesForQuery, userContext),
  systemPrompt: fullSystemPrompt,
  thinkingConfig: toolUseContext.options.thinkingConfig,
  tools: toolUseContext.options.tools,
  signal: toolUseContext.abortController.signal,
  options: {
    model: currentModel,
    fallbackModel,
    querySource,
    maxOutputTokensOverride,
    // ... more options
  },
})) {
  // Handle each streaming message
}
```

`deps.callModel` 是一个异步生成器，它对应生产环境中的 `queryModelWithStreaming`。用依赖注入而不是直接调用，是为了让测试能够替换成假的模型，注入预设的消息序列，而无需真正发起网络请求。

流式调用的每个产出（`message`）可能是以下类型：

`assistant` 类型的消息是最常见的。它的 `message.content` 是一个数组，可以同时包含 `text` 块（模型的文字回复）、`tool_use` 块（工具调用请求）、`thinking` 块（模型的内部思考）。代码在遇到 `assistant` 消息时会检查它的内容，如果有 `tool_use` 块就把它们收集到 `toolUseBlocks` 数组，并把 `needsFollowUp` 设为 `true`——这个标志是循环结束后决定"是继续还是退出"的关键信号。

流式阶段还有一个重要的"扣押（withhold）"机制：某些特定的错误消息——`prompt_too_long`、`max_output_tokens`、媒体尺寸错误——会被检测到后暂时不 `yield` 出去，而是先推入 `assistantMessages` 数组，等流结束后再决定是尝试恢复还是直接暴露。这防止了错误消息提前泄漏给 SDK 调用方（很多 SDK 调用方一看到 error 字段就会终止会话，而这时恢复逻辑还没有运行）。

`streamingToolExecutor` 是流式工具执行器（Streaming Tool Executor）。在 `streamingToolExecution` 特性门开启时，工具执行不等整个流结束——每当一个完整的 `tool_use` 块到达，`StreamingToolExecutor` 就立即开始执行对应的工具，同时模型继续流式输出后续内容。这让工具执行与模型生成并行，减少了整体延迟。

当流式传输过程中发生了"流式降级（streaming fallback）"——即从流式切换到非流式——所有已收集的中间消息（可能包含不完整的 thinking 块，其签名对后续 API 调用无效）都会被清理，发送一批 `tombstone` 消息告知 UI 移除这些孤儿消息，然后从一个干净的状态重新接收非流式响应。

---

## 5.6 七条 continue 路径

流结束后，代码进入一系列判断，决定本次迭代该退出（`return`）还是继续（`continue`）。有 7 个明确的 `continue` 站点，每一个都对应一类特定的恢复或续行场景。

```mermaid
flowchart TD
    A["流式调用结束"] --> B{needsFollowUp?}
    B -->|否 — 无工具调用| C{有 withheld 错误?}
    B -->|是 — 有工具调用| T["执行工具 runTools / StreamingToolExecutor"]

    C -->|isWithheld413| D{transition == collapse_drain_retry?}
    D -->|否| E{"Context Collapse\n有待排空的折叠?"}
    E -->|有| P1["continue\nreason: collapse_drain_retry\n路径 1"]
    E -->|无| F["tryReactiveCompact()"]
    D -->|是| F
    F -->|成功| P2["continue\nreason: reactive_compact_retry\n路径 2"]
    F -->|失败| EXIT1["return prompt_too_long"]

    C -->|isWithheldMaxOutputTokens| G{maxOutputTokensOverride\n已设置?}
    G -->|未设置且 capEnabled| P3["continue\nreason: max_output_tokens_escalate\n路径 3"]
    G -->|已设置| H{recoveryCount < 3?}
    H -->|是| P4["continue\nreason: max_output_tokens_recovery\n路径 4"]
    H -->|否| EXIT2["return completed (with error surfaced)"]

    C -->|无错误| I["yield* handleStopHooks()"]
    I --> J{stopHookResult}
    J -->|preventContinuation| EXIT3["return stop_hook_prevented"]
    J -->|blockingErrors 非空| P5["continue\nreason: stop_hook_blocking\n路径 5"]
    J -->|正常通过| K{"TOKEN_BUDGET\n决策"}
    K -->|action: continue| P6["continue\nreason: token_budget_continuation\n路径 6"]
    K -->|action: stop| EXIT4["return completed"]

    T --> L{abort signal?}
    L -->|是| EXIT5["return aborted_tools"]
    L -->|否| M{hook_stopped_continuation?}
    M -->|是| EXIT6["return hook_stopped"]
    M -->|否| N{maxTurns exceeded?}
    N -->|是| EXIT7["return max_turns"]
    N -->|否| P7["continue\nreason: next_turn\n路径 7"]
```

### 路径一：context collapse 排空重试

触发条件：API 返回了 `prompt_too_long` 错误（即 `isWithheld413 === true`），且这轮不是已经走过一次 collapse 排空了（`state.transition?.reason !== 'collapse_drain_retry'`），且 context collapse 功能开启并有已暂存的折叠等待提交。

`src/query.ts:1094` 调用 `contextCollapse.recoverFromOverflow()`，它会把所有暂存但还没提交的折叠一次性全部提交，得到一个更短的消息列表。如果确实有内容被提交（`drained.committed > 0`），就用这个更短的列表重试。

典型场景：用户在一个长对话里让 Agent 读了很多文件，历史中有一批早期的工具往返还没有被折叠。现在 prompt 超长了，先把这些已计划的折叠全部落地，消息列表变短，然后重试。这比直接运行 reactive compact 成本更低，保留了更多细粒度的上下文。

### 路径二：reactive compact 重试

触发条件：prompt 超长（或媒体尺寸错误），且路径一不适用（或已经走过路径一但仍然超长）。

`src/query.ts:1119` 调用 `reactiveCompact.tryReactiveCompact()`，这是一次真正的压缩——把当前消息历史通过另一个 API 调用压缩成摘要，然后用摘要替代历史重试。`hasAttemptedReactiveCompact` 被设为 `true`，防止第二次触发这条路径（因为如果压缩后还是超长，就说明无法恢复了，应该报错）。

典型场景：一个长期运行的 Agent 处理了大量文件操作，历史太长，context collapse 也不够用了，必须做整体压缩。

### 路径三：max_output_tokens 升级

触发条件：API 报告输出 token 超限（`max_output_tokens` 错误），且这是第一次遇到（`maxOutputTokensOverride === undefined`），且特性 `tengu_otk_slot_v1` 开启，且没有环境变量手动覆盖 token 上限。

`src/query.ts:1207` 把 `maxOutputTokensOverride` 设为 `ESCALATED_MAX_TOKENS`（64k），然后用相同的消息重新请求模型。这是"先静默升级再重试"，用户不会看到任何提示，如果 64k 就够了，这次错误对用户完全透明。

典型场景：模型在生成一段很长的代码时用完了默认的 8k token 限制。系统悄悄把限制升到 64k 再试一次，大多数情况下就够了。

### 路径四：max_output_tokens 多轮恢复

触发条件：路径三已经运行过（即 `maxOutputTokensOverride` 已经是 64k），模型在 64k 上限下仍然被截断，且 `maxOutputTokensRecoveryCount < 3`。

`src/query.ts:1231` 注入一条对用户隐藏的系统消息："Output token limit hit. Resume directly — no apology, no recap of what you were doing. Pick up mid-thought if that is where the cut happened. Break remaining work into smaller pieces." 然后把 `maxOutputTokensRecoveryCount` 加 1，继续下一轮。

这条路径最多执行 3 次（`MAX_OUTPUT_TOKENS_RECOVERY_LIMIT = 3`）。如果 3 次都不够，就把被扣押的错误消息释放出来，让用户看到，然后结束。

典型场景：模型在生成一个非常长的文件（比如几千行的代码）时，64k 都不够用，只能分多次续写，每次从截断处接着来。

### 路径五：stop hook 阻断错误

触发条件：`handleStopHooks()` 返回 `blockingErrors` 非空数组——即某个 stop hook 脚本运行后返回了"阻断"信号，要求 Agent 继续运行来解决问题。

`src/query.ts:1282` 把 stop hook 返回的 blocking error 消息追加到消息历史末尾，设 `stopHookActive: true`，然后继续下一轮。`stopHookActive` 让下一轮的 stop hook 知道自己是在"stop hook 重试轮"里，可以据此调整行为。

典型场景：用户配置了一个检查代码风格的 stop hook，这轮 Agent 修改了一个文件但没有跑格式化。stop hook 检查到了风格问题，返回一个 blocking error 让 Agent 知道需要修复。Agent 收到错误消息，在下一轮调用 formatter，修复后 stop hook 通过，流程继续。

`hasAttemptedReactiveCompact` 在这条路径里被刻意保留（不重置为 `false`），因为有一个真实的无限循环 bug 就是因为重置了这个标志引发的：compact 后仍然 prompt_too_long，stop hook blocking 触发，compact 标志被重置，再次 compact，再次 too long，循环往复，烧掉大量 API 调用。

### 路径六：token budget 继续

触发条件：`TOKEN_BUDGET` 特性开启，且 `checkTokenBudget()` 返回 `action: 'continue'`——即模型使用的 token 还没有达到分配预算的 90% 阈值，且没有出现"边际收益递减"（连续 3 次增量都低于 500 token）。

`src/query.ts:1316` 注入一条隐藏的"继续"提示，引导模型在预算耗尽前继续产出。`budgetTracker` 记录了连续触发次数和每次的 token 增量，用于判断是否进入"边际收益递减"状态——如果模型每次续写只多产出几十个 token，继续下去也没有意义了。

这条路径服务于一个特定的场景：在大型 Agentic 任务里，希望模型尽量利用分配的 token 预算做更多工作，而不是在很早就给出一个简短的回答停下来。

### 路径七：常规下一轮（工具调用续行）

触发条件：`needsFollowUp === true`——流式响应里包含了 `tool_use` 块，工具执行完成，结果已经追加到消息列表，没有中途中断，没有 hook 阻止继续，且没有超过 `maxTurns` 限制。

`src/query.ts:1715` 构建新的 `state`，把当前轮的 `messagesForQuery + assistantMessages + toolResults` 合并为新的 `messages`，把 `turnCount + 1`，把 `maxOutputTokensRecoveryCount` 和 `hasAttemptedReactiveCompact` 重置为初始值，然后 `continue`。

这是七条路径里最普通也最常走的一条：Agent 调用了工具，工具运行完了，结果作为下一轮的输入继续。

---

## 5.7 Stop Hooks：一轮结束时的后台任务

当 `needsFollowUp === false`（即模型没有发起工具调用，这轮对话从模型角度是"结束"了），代码会调用 `handleStopHooks()`（`src/query/stopHooks.ts:65`）。

这个函数本身也是一个异步生成器，它负责在每轮对话自然结束时执行一系列"清理和补充"工作。

第一件事是**保存缓存参数（cacheSafeParams）**。只对 `repl_main_thread` 和 `sdk` 来源的查询执行。`/btw` 命令和 `side_question` SDK 控制请求需要读取这个快照，它记录了最近一次完整对话结束时的完整上下文，让这两个功能能够"插入"到正在进行的对话流中。

第二件事是**prompt suggestion**（非 bare 模式）。在用户可能不确定下一步该输入什么时，主动生成建议提示。这是 fire-and-forget 的（`void executePromptSuggestion(...)`），不会阻塞主循环。

第三件事是**extractMemories**（`EXTRACT_MEMORIES` 特性开启时）。分析本轮对话，提取值得长期记忆的信息（如用户的习惯、项目特定约定），存入记忆系统。同样是 fire-and-forget，对于 `-p` 非交互模式，`print.ts` 里有 `drainPendingExtraction` 在退出前等待这个操作完成。

第四件事是**autoDream**，一个在后台异步运行的任务生成器，不影响主流程。

第五件事是**cleanupComputerUseAfterTurn**（`CHICAGO_MCP` 特性开启时），负责在对话结束后释放 Computer Use 的锁、取消隐藏。这只在主线程执行——子 Agent 不持有 CU 锁，如果让子 Agent 释放会导致主线程在错误的时机丢失锁。

上述五项都是"副作用型"工作，不会阻塞循环也不影响循环的控制流决策。真正影响控制流的是接下来的 `executeStopHooks`：

```typescript
// src/query/stopHooks.ts:180
const generator = executeStopHooks(
  permissionMode,
  toolUseContext.abortController.signal,
  undefined,
  stopHookActive ?? false,
  toolUseContext.agentId,
  toolUseContext,
  [...messagesForQuery, ...assistantMessages],
  toolUseContext.agentType,
)
```

这里执行的才是用户通过配置文件定义的 stop hook 脚本。生成器产出的事件分两类：`blockingError`（要求 Agent 重新工作的错误消息，触发路径五）和 `preventContinuation`（直接停止 Agent，触发 `stop_hook_prevented` 返回）。

`handleStopHooks` 最终返回一个 `StopHookResult`：

```typescript
type StopHookResult = {
  blockingErrors: Message[]
  preventContinuation: boolean
}
```

调用方根据这个结果决定走哪条路：`preventContinuation` 为 true 就直接 `return { reason: 'stop_hook_prevented' }`，`blockingErrors` 非空就走路径五继续循环，两者都不满足就继续到 token budget 判断。

对于 teammate 类型的 Agent，`handleStopHooks` 还会额外运行 `TaskCompleted` hooks 和 `TeammateIdle` hooks，处理多 Agent 协作场景下的任务完成通知。

---

## 5.8 工具执行：runTools 与 StreamingToolExecutor

在 `needsFollowUp === true` 的分支里，代码会执行本轮收集到的所有工具调用。根据 `config.gates.streamingToolExecution`，有两条执行路径：

```typescript
// src/query.ts:1380
const toolUpdates = streamingToolExecutor
  ? streamingToolExecutor.getRemainingResults()
  : runTools(toolUseBlocks, assistantMessages, canUseTool, toolUseContext)
```

**非流式路径（runTools）**：等到整个流式响应结束后，拿到完整的 `toolUseBlocks` 列表，按顺序逐一执行每个工具，把每个工具的结果作为 `UserMessage` 追加到 `toolResults`。这是传统的"先完全接收，再全部执行"模式。

**流式路径（StreamingToolExecutor）**：在流式响应阶段，每当一个完整的 `tool_use` 块到达，`StreamingToolExecutor.addTool()` 就立即开始异步执行该工具，不等其他工具块到达。到执行阶段调用 `getRemainingResults()` 时，很多工具可能已经执行完成，等待的时间大大减少。这种"流水线"执行方式在有多个工具调用时尤其有效。

无论哪条路径，工具执行产出的 `update` 都包含两个可能的字段：

`update.message` 是工具结果消息，会被 `yield` 出去（让 UI 实时显示结果），同时经过 `normalizeMessagesForAPI` 转换后追加到 `toolResults`，供下一轮 API 调用使用。

`update.newContext` 是更新后的 `ToolUseContext`。某些工具调用会修改上下文（比如连接了新的 MCP 服务器），需要把更新后的上下文传入下一轮。

在工具执行结束后，代码还会处理以下几件事：

收集队列里的 Slash Command 和 task-notification 消息，把它们作为 attachment 追加到下一轮的消息里。这是"在 Agent 工作过程中插入新指令"的机制。

消费记忆预取的结果（`pendingMemoryPrefetch`）。记忆预取在 `queryLoop` 初始化时就启动了，到这里才去读取结果，把相关记忆作为 attachment 附加进去。

刷新工具列表（`refreshTools`）。如果有新的 MCP 服务器在这轮期间连接上了，这里会更新工具列表，让下一轮 API 调用能够使用新工具。

---

## 5.9 QueryConfig 与 QueryDeps：可测试的依赖注入

循环里的控制流判断和外部依赖是解耦的。`src/query/config.ts` 和 `src/query/deps.ts` 是实现这个解耦的两个模块。

### QueryConfig：一次性快照

```typescript
// src/query/config.ts:15
export type QueryConfig = {
  sessionId: SessionId
  gates: {
    streamingToolExecution: boolean  // Statsig feature gate (stale-ok)
    emitToolUseSummaries: boolean    // env var
    isAnt: boolean                   // USER_TYPE check
    fastModeEnabled: boolean         // env var inversion
  }
}
```

`buildQueryConfig()` 在 `queryLoop` 初始化时调用一次，产出一个不可变的快照。循环内的所有判断都读这个快照，而不是每次重新去查询环境变量或 Statsig。

为什么要快照而不实时查询？有两个原因。第一，Statsig 特性门（`CACHED_MAY_BE_STALE`）设计上就允许返回缓存值，快照的做法与这个契约一致。第二，如果一次长时间运行的循环里某个特性门的状态在中间发生了变化，实时查询会导致同一次会话里的不同轮次行为不一致，难以调试。快照让整个 query 调用内的行为完全一致。

注释里还提到了一个重要设计决策：`feature()` 特性门故意**不**放进 `QueryConfig`，因为 `feature()` 是 Bun 的 bundle 级别的 tree-shaking 边界，只在 `if/ternary` 条件里内联使用，编译器才能把整个分支静态消除。如果放进 `QueryConfig` 就会破坏 dead code elimination，影响外部构建产物的体积。

### QueryDeps：可注入的 I/O 层

```typescript
// src/query/deps.ts:21
export type QueryDeps = {
  callModel: typeof queryModelWithStreaming  // real API call
  microcompact: typeof microcompactMessages  // message de-duplication
  autocompact: typeof autoCompactIfNeeded    // context compaction
  uuid: () => string                          // ID generation
}
```

注释里明确说明了设计动机：这 4 个函数在测试文件里每一个都用 `spyOn` 打了 6-8 次桩，重复的模块导入和 spy 设置代码让测试很啰嗦。通过 `QueryDeps` 接口，测试只需要在调用 `query()` 时传入一个 `deps` 对象，就能替换所有这些依赖：

```typescript
// Example: how tests inject fake dependencies
const result = await queryLoop({
  ...params,
  deps: {
    callModel: async function* () { yield fakeAssistantMessage },
    microcompact: async (msgs) => ({ messages: msgs, compactionInfo: null }),
    autocompact: async () => ({ compactionResult: null, consecutiveFailures: undefined }),
    uuid: () => 'test-uuid-123',
  }
})
```

`typeof fn` 的写法而不是手写接口类型，确保了接口类型与真实实现始终保持同步——改了实现的签名，`QueryDeps` 里的对应字段的类型就自动更新。

注释里还提到，当前的 4 个依赖是"有意范围受限的，用来验证这个模式"，后续 PR 可以逐步把 `runTools`、`handleStopHooks`、`logEvent`、队列操作等也迁移进来。

---

## 5.10 Token Budget 模块

`src/query/tokenBudget.ts` 是一个独立的纯函数模块，不依赖任何外部状态，完全通过参数驱动。

```typescript
// src/query/tokenBudget.ts:45
export function checkTokenBudget(
  tracker: BudgetTracker,
  agentId: string | undefined,
  budget: number | null,
  globalTurnTokens: number,
): TokenBudgetDecision
```

`BudgetTracker` 是一个简单的计数器结构：

```typescript
export type BudgetTracker = {
  continuationCount: number     // how many times budget continuation has fired
  lastDeltaTokens: number       // token delta in last check
  lastGlobalTurnTokens: number  // global turn tokens at last check
  startedAt: number             // timestamp for duration tracking
}
```

函数的决策逻辑分两个阈值：

`COMPLETION_THRESHOLD = 0.9`（90%）：如果已使用的 token 低于预算的 90%，且没有出现"边际收益递减"，就返回 `continue`。

`DIMINISHING_THRESHOLD = 500`：如果连续 3 次检查里，每次新增的 token 都低于 500，就认为进入了边际收益递减状态，即使还没到 90%，也返回 `stop`。

"边际收益递减"保护很重要。没有它，一个写了很多注释但实际代码不多的模型，可能会在每轮 `continue` 里只产出少量 token，但触发很多次循环，消耗大量等待时间和 API 成本。

子 Agent（`agentId !== undefined`）被有意排除在 token budget 管理之外——子 Agent 的 token 使用由父 Agent 或顶层调用者管理，让子 Agent 自己做 budget 决策会导致双重管理冲突。如果 `budget === null` 或 `budget <= 0`，同样直接返回 `stop`，不触发任何续行逻辑。

---

## 本章要点回顾（Key Takeaways）

理解 `query.ts` 这个文件，就是理解整个 Claude Code 的 Agent 能力的核心。把这一章的内容提炼成几条关键认知：

`while(true)` 不是偷懒，是工程上的诚实表达。工具调用续行、错误恢复、压缩重试……这些都是同等优先级的续行理由，放进一个循环比分散在递归和事件回调里要清晰得多。

七条 `continue` 路径是完整的容错图。它们分别处理：上下文太长（路径一、二）、输出被截断（路径三、四）、外部钩子要求修复（路径五）、预算未耗尽（路径六）、以及最普通的工具调用续行（路径七）。掌握这张图，你就能在 debug 时快速定位某个异常行为走了哪条分支。

State 不可变更新是循环可推理的基础。每个 `continue` 站点构建一个全新的 `State` 对象，而不是原地修改字段，这让整个循环的状态转换链路可以被清晰地追踪。`transition` 字段是这个追踪能力的直接体现。

"扣押"机制（withhold）是让错误恢复对外部调用方透明的关键手段。先不 yield 可恢复的错误，等恢复成功后消费方什么都看不到；只有恢复失败时，错误才真正暴露出去。

`QueryDeps` 是这个 1700 行文件能够被单元测试的制度保障。通过注入假的 `callModel`，可以在不发起任何网络请求的情况下测试所有七条路径和所有退出原因。

预处理的顺序（工具结果截断 → snip → microcompact → context collapse → autocompact）从轻到重，先用低成本手段尝试，后用高成本手段兜底，是一个典型的"分级降级（graceful degradation）"设计。


<!-- file: 第06章-工具系统深度剖析.md -->

# 第6章 — 工具系统深度剖析

## 本章导读

如果说 Agent 循环（第5章）是 Claude Code 的心脏，那工具系统就是它的手。模型每次产生一个 `tool_use` 消息，就是在请求用某只具体的"手"去做一件事：读文件、执行命令、搜索代码、写入内容……工具系统负责接收这个请求，验证它的合法性，执行真实操作，再将结果序列化回 API 协议要求的格式，最终在 REPL 界面里渲染成人类可读的样子。

这条链路横跨了五六个源文件，涉及类型推断、权限策略、流式并发执行和 UI 渲染四个完全不同的领域。本章的目标是把这条链路从头到尾讲清楚，让你在读完之后，既能理解现有工具是怎么工作的，也能从零开始自信地写一个新工具。

本章假设你已经理解了第3章介绍的 `Tool<Input, Output>` 接口轮廓和第5章介绍的工具执行入口（`runTools` / `StreamingToolExecutor`）。本章会向下钻探这两个主题的实现细节。

---

## 6.1 工具生命周期：从注册到渲染

一个工具调用从模型产生 `tool_use` 到用户在屏幕上看到结果，要经过下面这条流水线。先用图形把全局关系说清楚，后续各节再逐一展开每个方框的内部实现。

```mermaid
flowchart TD
    A[模型产生 tool_use block] --> B[tools.ts: getAllBaseTools / getTools]
    B --> C{按 name 查找工具实例}
    C -->|未找到| D[返回 unknown_tool 错误]
    C -->|找到| E[backfillObservableInput\n展开路径、填充派生字段]
    E --> F[validateInput\n纯逻辑校验，无 I/O]
    F -->|校验失败| G[返回 validation_error]
    F -->|校验通过| H[checkPermissions\n权限决策]
    H -->|拒绝| I[返回 permission_denied\n或弹出审批 UI]
    H -->|允许| J{isConcurrencySafe?}
    J -->|true| K[并发批次\nrunToolsConcurrently]
    J -->|false| L[串行批次\nrunToolsSerially]
    K --> M[tool.call\n执行实际操作]
    L --> M
    M --> N[maxResultSizeChars 检查\n超限则写磁盘返回预览]
    N --> O[mapToolResultToToolResultBlockParam\n序列化为 API 格式]
    O --> P[renderToolResultMessage\n渲染为 React 节点]
    P --> Q[REPL 界面显示结果]
```

这条流水线里有几个容易被忽略的细节值得提前标注：第一，`backfillObservableInput` 在权限检查之前运行，这意味着权限规则匹配的是展开后的真实路径，而不是模型传来的 `~/project` 形式的缩写；第二，`validateInput` 和 `checkPermissions` 是两个独立步骤，前者是纯计算（不读磁盘、不查状态），后者才去对照权限规则；第三，`maxResultSizeChars` 的截断逻辑在 `call()` 的调用方，而不在工具内部，这让单个工具可以专注于生产数据，不必操心截断细节。

---

## 6.2 `Tool<Input, Output>` 接口

工具接口（interface）定义在 `src/Tool.ts`，是整个工具系统的类型契约。每一个工具实例都必须满足这个接口，或者通过 `buildTool()` 工厂函数来补全可选方法的默认实现。

接口方法可以按职责分为四组：核心执行、权限与验证、UI 渲染、API 序列化。

### 6.2.1 核心执行方法

```typescript
// The main execution entry point of a tool.
// args is the validated and type-safe input parsed from the model's tool_use block.
// context carries session state, working directory, permission context, etc.
// canUseTool lets nested tools (e.g. AgentTool) ask whether sub-tools are permitted.
// parentMessage is the AssistantMessage that triggered this tool call.
// onProgress streams incremental progress events to the REPL during long operations.
call(
  args: z.infer<Input>,
  context: ToolUseContext,
  canUseTool: CanUseToolFn,
  parentMessage: AssistantMessage,
  onProgress?: ToolCallProgress<P>,
): Promise<ToolResult<Output>>
```

`call()` 是工具的主体逻辑所在。它接收的 `args` 已经经过 Zod schema 解析，所以类型是安全的。返回值 `ToolResult<Output>` 除了 `data` 字段（工具的业务产出）之外，还可以携带两个元数据：`newMessages` 用于向对话历史注入额外消息（比如 AgentTool 把子任务的完整对话插回父会话），`contextModifier` 是一个函数，允许工具在执行后更新 `ToolUseContext`——比如切换工作目录、添加新的权限规则。

```typescript
// Returns a short human-readable description of what this tool call is doing.
// Used in progress displays and audit logs.
description(input, options): Promise<string>

// Returns the full prompt text that will be injected into the system prompt
// so the model understands how to use this tool.
prompt(options): Promise<string>

// The Zod schema that defines the input shape.
// The framework uses this for both parsing and JSON Schema generation.
readonly inputSchema: Input

// Whether multiple concurrent instances of this tool can run safely.
// Read-only tools (FileReadTool, GrepTool) return true.
// Write-heavy tools (BashTool, FileEditTool) return false.
isConcurrencySafe(input: z.infer<Input>): boolean

// Whether this tool only reads, never mutates.
// Used to decide whether to show a "read-only" indicator in the permission UI.
isReadOnly(input: z.infer<Input>): boolean

// Whether this tool can cause irreversible damage (delete, overwrite, format, etc.)
isDestructive?(input: z.infer<Input>): boolean
```

`isConcurrencySafe()` 是并发调度的核心开关。第6.6节会详细解释分区算法；这里先记住：声明为 `true` 的工具会和同批次的其他安全工具并行运行，声明为 `false` 的工具则独享一个串行时间槽。

### 6.2.2 权限与验证方法

```typescript
// Pure input validation — no I/O, no side effects.
// Rejects clearly wrong inputs before reaching the permission check.
// Examples: malformed page range, blocked file extension, device file path.
validateInput?(input, context): Promise<ValidationResult>

// Permission decision point.
// Consults the current permission rules (allow/deny lists, auto-approve settings)
// and returns either { behavior: 'allow' } or { behavior: 'deny', message }.
checkPermissions(input, context): Promise<PermissionResult>

// Expands derived fields before any other processing.
// Typical use: resolve ~ and relative paths to absolute paths.
// Runs before validateInput so that path-based deny rules see the real path.
backfillObservableInput?(input): void

// Returns a value for the auto-approval classifier to inspect.
// For file tools this is the file path; for BashTool this is the command string.
toAutoClassifierInput(input): unknown
```

`validateInput` 和 `checkPermissions` 的分工值得强调：前者负责"这个输入在语义上是否有效"（格式问题、已知危险的扩展名），后者负责"当前会话是否允许执行这个操作"（目录白名单、用户审批状态）。把这两步分开，让权限系统可以独立演进，不会和业务校验逻辑混在一起。

### 6.2.3 UI 渲染方法

```typescript
// Renders the "tool is being called" card shown while the tool is running.
// Typically shows the tool name, key arguments, and a spinner.
renderToolUseMessage(input, options): React.ReactNode

// Renders the result card shown after the tool finishes.
// content is the ToolResult data; progressMessages are streamed partial updates.
renderToolResultMessage?(content, progressMessages, options): React.ReactNode

// Renders an error card if the tool call failed.
renderToolUseErrorMessage?(result, options): React.ReactNode
```

这三个渲染方法构成了 REPL 里工具调用的完整视觉生命周期：请求 → 结果（或错误）。它们都返回 `React.ReactNode`，可以是普通文本，也可以是带色彩、图标、折叠面板的复杂 JSX 结构。

### 6.2.4 API 序列化方法

```typescript
// Converts the tool's data output into the shape expected by the Anthropic API.
// The tool_use_id must be echoed back so the API can correlate request and result.
mapToolResultToToolResultBlockParam(content, toolUseID): ToolResultBlockParam
```

这个方法是工具输出和 API 协议之间的适配器（Adapter）。不同类型的输出（文本、图片、结构化 JSON）需要生成不同形状的 `ToolResultBlockParam`，这里统一由工具自己负责序列化，而不是由调用框架猜测格式。

---

## 6.3 `buildTool()`：工厂函数与默认值策略

并非所有工具都需要实现 `Tool` 接口的每一个方法。`buildTool()` 是一个工厂函数（Factory），它接收一个 `ToolDef` 对象，自动补全那些有合理默认值的可选方法，返回一个完整的工具实例。

`ToolDef` 的类型定义是：

```typescript
// ToolDef separates required methods from optional (defaultable) ones.
// Tools only need to provide what's different from the defaults.
export type ToolDef<Input, Output, P> =
  Omit<Tool<Input, Output, P>, DefaultableToolKeys> &   // required: must implement
  Partial<Pick<Tool<Input, Output, P>, DefaultableToolKeys>>  // optional: has defaults
```

可以有默认值的方法（`DefaultableToolKeys`）和各自的默认值如下：

| 方法名 | 默认值 | 含义 |
|---|---|---|
| `isEnabled` | `() => true` | 工具默认启用 |
| `isConcurrencySafe` | `() => false` | 默认不并发（保守策略） |
| `isReadOnly` | `() => false` | 默认有写权限风险 |
| `isDestructive` | `() => false` | 默认非破坏性 |
| `checkPermissions` | `() => { behavior: 'allow' }` | 默认允许（需自行覆盖保安全） |
| `toAutoClassifierInput` | `() => ''` | 默认不提供分类器数据 |
| `userFacingName` | `() => def.name` | 默认显示名等于内部名 |

`buildTool()` 的实现极其简单：

```typescript
// Merges TOOL_DEFAULTS with the provided def, letting def override any default.
// The type magic (BuiltTool<D>) ensures TypeScript knows which optional fields
// are now present on the returned object.
export function buildTool<D extends AnyToolDef>(def: D): BuiltTool<D> {
  return {
    ...TOOL_DEFAULTS,
    userFacingName: () => def.name,  // pre-fill name before spreading def
    ...def,                          // def wins over all defaults
  } as BuiltTool<D>
}
```

这里的类型推断是精心设计的：`BuiltTool<D>` 是一个条件类型，它会根据 `D` 里已经提供了哪些 `DefaultableToolKeys`，计算出最终类型中哪些字段是 `Required`，哪些仍是 `Optional`。实际效果是：你在调用 `buildTool()` 后得到的对象，TypeScript 能精确知道你提供了哪些方法、哪些用了默认值，不会出现类型层面的"可能 undefined"噪音。

---

## 6.4 工具解剖：FileReadTool 全解

`FileReadTool` 是代码库中功能最完整的工具之一，它处理了文本、图片、PDF、Jupyter Notebook 等六种文件类型，实现了去重优化、权限检查、路径展开、安全提醒等几乎所有工具特性。用它作为解剖对象，能覆盖到工具系统的绝大部分角落。

### 6.4.1 输入 Schema（lazySchema 延迟初始化）

```typescript
// lazySchema defers Zod schema construction until first use.
// This avoids circular dependency issues and speeds up module loading,
// since not all tools are needed for every command.
const inputSchema = lazySchema(() =>
  z.strictObject({
    // Absolute path is required — no relative paths, no ~ shortcuts here.
    // The model must provide the full path; backfillObservableInput handles expansion.
    file_path: z.string().describe('The absolute path to the file to read'),

    // semanticNumber wraps z.number() to accept string representations like "10".
    // Models sometimes produce numeric fields as strings, so this handles the coercion.
    offset: semanticNumber(z.number().int().nonnegative().optional())
      .describe('The line number to start reading from...'),
    limit: semanticNumber(z.number().int().positive().optional())
      .describe('The number of lines to read...'),

    // Only relevant for PDF files; format: "1-5", "3", "10-20"
    pages: z.string().optional()
      .describe('Page range for PDF files...'),
  }),
)
```

`z.strictObject` 与 `z.object` 的区别是：前者会拒绝包含未声明字段的输入，防止模型"偷渡"额外参数绕过校验。`semanticNumber` 是一个自定义包装器，解决了模型有时把数字字段输出为字符串这一常见的格式漂移（format drift）问题。

### 6.4.2 输出 Schema（6 路判别联合）

```typescript
// The output is a discriminated union over 6 file types.
// Discriminated unions (辨别联合) let the type system narrow precisely:
// when you check data.type === 'image', TypeScript knows all image-specific fields are present.
const outputSchema = lazySchema(() =>
  z.discriminatedUnion('type', [
    // Plain text file — most common case
    z.object({ type: z.literal('text'), file: z.object({ /* content, lines, path */ }) }),
    // Image file (png, jpg, gif, webp, etc.) — content is base64 encoded
    z.object({ type: z.literal('image'), file: z.object({ /* base64Content, mediaType, path */ }) }),
    // Jupyter notebook (.ipynb) — rendered as structured cell output
    z.object({ type: z.literal('notebook'), file: z.object({ /* cells */ }) }),
    // PDF document — text extracted, respecting page range if provided
    z.object({ type: z.literal('pdf'), file: z.object({ /* pages, text */ }) }),
    // Large file split into parts — returned when file exceeds token budget
    z.object({ type: z.literal('parts'), file: z.object({ /* parts[] */ }) }),
    // Cache hit: file unchanged since last read — avoids re-sending identical content
    z.object({ type: z.literal('file_unchanged'), file: z.object({ /* path, mtime */ }) }),
  ])
)
```

六路判别联合（discriminated union）比一个大而全的 `interface` 要干净得多：每种文件类型有各自专属的字段，不会出现"图片没有 `cells` 字段但类型上写着 `cells?: ...`"这种噪音。`mapToolResultToToolResultBlockParam` 里的 `switch (data.type)` 也因此变得穷举安全——TypeScript 能在编译期确保每个分支都被处理。

### 6.4.3 执行流程：call()

`call()` 方法是实际读文件的地方。它的执行路径按顺序是：

1. **去重检查**：查询 `readFileState`（一个 `Map<path, mtime>`），如果文件在本次会话中被读过且修改时间未变，直接返回 `file_unchanged` 类型，不再重新读取。这是一个会话内（intra-session）的内容缓存优化。

2. **条件技能激活（conditional skills）**：扫描文件路径，看是否有匹配的技能（skill）规则需要在读取时激活。

3. **按扩展名分支执行**（核心逻辑）：
   - `.ipynb` → `readNotebook()`
   - 图片扩展名（`.png`、`.jpg`、`.gif` 等）→ `readImageWithTokenBudget()`
   - `.pdf` → `readPDF()` 或 `extractPDFPages()`（如果提供了 `pages` 参数）
   - 其余情况 → `readFileInRange(path, offset, limit)`

4. **token 预算检查**：`validateContentTokens()` 估算读取内容的 token 量，超限则抛出错误，提示模型用 `offset`/`limit` 分段读取。

5. **更新 readFileState**：记录本次读取的 mtime，供下次去重检查使用。

6. **触发 fileReadListeners**：通知订阅了文件读取事件的其他模块（比如上下文感知的权限提示系统）。

### 6.4.4 权限检查：validateInput() + checkPermissions()

`validateInput()` 负责纯逻辑的前置校验，不涉及文件系统 I/O：

```typescript
async validateInput({ file_path, pages }, toolUseContext) {
  // 1. Validate pages format — must match patterns like "1-5", "3", "10-20"
  if (pages && !isValidPageRange(pages)) {
    return { result: false, message: `Invalid pages format: "${pages}"`, errorCode: 'INVALID_PAGES' }
  }

  // 2. Check explicit deny rules from the current permission context
  const denyRule = matchingRuleForInput(file_path, toolUseContext.denyRules)
  if (denyRule) {
    return { result: false, message: `Access denied by rule: ${denyRule}`, errorCode: 'DENIED_BY_RULE' }
  }

  // 3. UNC paths (\\server\share) are allowed early — they're Windows network paths
  if (isUNCPath(file_path)) return { result: true }

  // 4. Reject dangerous binary extensions, but exempt PDFs, images, and SVGs
  if (isDangerousBinaryExtension(file_path) && !isSafeReadableExtension(file_path)) {
    return { result: false, message: 'Binary file type not supported', errorCode: 'BINARY_NOT_SUPPORTED' }
  }

  // 5. Reject blocking device files (/dev/zero, /dev/urandom, etc.)
  if (isBlockingDeviceFile(file_path)) {
    return { result: false, message: 'Cannot read blocking device files', errorCode: 'DEVICE_FILE' }
  }

  return { result: true }
}
```

`checkPermissions()` 则委托给通用权限系统：

```typescript
async checkPermissions(input, context) {
  // Delegates to the shared read-permission helper, which checks:
  // - Is the path within an allowed directory?
  // - Does the user have a standing auto-approve rule?
  // - Is this a first-time read requiring explicit confirmation?
  return checkReadPermissionForTool(FileReadTool, input, appState.toolPermissionContext)
}
```

### 6.4.5 结果序列化：mapToolResultToToolResultBlockParam()

这个方法把工具的内部输出格式转换为 Anthropic API 需要的 `ToolResultBlockParam`：

```typescript
mapToolResultToToolResultBlockParam(data, toolUseID) {
  switch (data.type) {
    case 'image':
      // Images are sent as base64-encoded content blocks
      return {
        tool_use_id: toolUseID,
        type: 'tool_result',
        content: [{
          type: 'image',
          source: { type: 'base64', media_type: data.file.mediaType, data: data.file.base64Content },
        }],
      }
    case 'text':
    case 'notebook':
    case 'pdf':
      // Text-based results are sent as a single text content block
      return {
        tool_use_id: toolUseID,
        type: 'tool_result',
        content: formatAsText(data),  // concatenates lines with cat -n style numbering
      }
    case 'file_unchanged':
      // The stub tells the model "you already have this file's content, skip re-reading"
      return {
        tool_use_id: toolUseID,
        type: 'tool_result',
        content: FILE_UNCHANGED_STUB,
      }
    // ... other cases
  }
}
```

### 6.4.6 UI 渲染：renderToolResultMessage()

渲染方法把工具产出的数据变成用户在终端里看到的样子。对于文本文件，它会显示文件路径、行号范围和内容预览；对于图片，它会触发终端图像协议（如 Kitty 图形协议或 iTerm2 内联图像）渲染缩略图；对于 PDF，它显示提取的文本页。

### 6.4.7 去重机制：readFileState + mtime

去重机制是 FileReadTool 最有意思的优化之一。在一次较长的对话里，模型可能多次读取同一个文件（尤其是在迭代修复 bug 的过程中）。如果文件内容没有变化，重复发送完整内容纯属浪费 token。

`readFileState` 是一个会话级的 `Map<absolutePath, mtime>`，记录"这个路径上次读取时的修改时间"。每次 `call()` 开始时会比对当前 `mtime` 与记录值：

- 相同 → 返回 `{ type: 'file_unchanged', ... }`，`mapToolResultToToolResultBlockParam` 把它序列化为 `FILE_UNCHANGED_STUB`（一个告知模型"你已经有这个文件内容了"的短字符串）
- 不同或从未读过 → 正常读取，更新 `readFileState`

这个设计的关键假设是：`mtime` 变了就意味着内容变了。这在绝大多数场景下成立，偶尔出现触摸（`touch`）文件但不改内容的情况会导致多发一次内容，但这是可接受的误判方向。

---

## 6.5 工具注册表：tools.ts 与 getAllBaseTools()

`src/tools.ts` 是工具系统的注册中心（registry）。`getAllBaseTools()` 返回当前进程可用的全部工具实例列表：

```typescript
export function getAllBaseTools(): Tools {
  return [
    AgentTool,          // Sub-agent spawning
    TaskOutputTool,     // Structured task result output
    BashTool,           // Shell command execution
    // Ant binary embeds custom search tools; OSS build uses standard Glob/Grep
    ...(hasEmbeddedSearchTools() ? [] : [GlobTool, GrepTool]),
    ExitPlanModeV2Tool,
    FileReadTool,
    FileEditTool,
    FileWriteTool,
    NotebookEditTool,
    WebFetchTool,
    TodoWriteTool,
    WebSearchTool,
    TaskStopTool,
    AskUserQuestionTool,
    SkillTool,
    EnterPlanModeTool,
    // ConfigTool is only available in the internal Ant build
    ...(process.env.USER_TYPE === 'ant' ? [ConfigTool] : []),
    // SleepTool requires the PROACTIVE or KAIROS feature flag
    ...(SleepTool ? [SleepTool] : []),
    // Cron tools require the AGENT_TRIGGERS feature flag
    ...(cronTools),
    // MonitorTool requires the MONITOR_TOOL feature flag
    ...(MonitorTool ? [MonitorTool] : []),
    // REPLTool is Ant-internal only
    ...(REPLTool ? [REPLTool] : []),
    TestingPermissionTool,
    LSPTool,
    ToolSearchTool,
    // ... more feature-gated tools
  ].filter(Boolean)  // remove any undefined entries from failed feature checks
}
```

这里有几个设计决策值得注意。第一，列表用展开运算符（`...`）而不是 `if` 分支来条件性地包含工具，让整个注册表在视觉上保持线性，不会出现深层嵌套；第二，功能特性标记（feature flag）控制的工具被初始化为 `null`/`undefined`，而不是完全不 `import`——这样 TypeScript 的 `import` 解析可以在编译时发现类型错误，实际是否包含由运行时的条件展开决定，末尾的 `.filter(Boolean)` 清理掉未启用的槽；第三，`hasEmbeddedSearchTools()` 是一个在 Anthropic 内部构建版本中返回 `true` 的标志，让内嵌的专用搜索工具替代通用的 `GlobTool`/`GrepTool`。

在 `getAllBaseTools()` 之上还有一层过滤函数 `getTools()`，它接受 `--tools` 白名单、工作区模式开关等选项，从基础列表里进一步剪裁出当前会话实际可用的工具子集。

---

## 6.6 工具编排：runTools() 的并发与串行

当模型在一次响应里产生了多个 `tool_use` 块（block），工具编排器（orchestrator）需要决定哪些可以并行跑、哪些要排队串行。这个逻辑在 `src/services/tools/toolOrchestration.ts`。

### 6.6.1 分区逻辑（partitionToolCalls）

`partitionToolCalls()` 把一批工具调用按"并发安全性"切分成若干分区（partition）。分区规则是：只要序列中出现一个非并发安全的工具，就在该位置断开，前后各成一组。

举例说明：假设模型一次性请求了 `[FileRead, FileRead, BashTool, FileRead]` 四个调用，其中 `FileRead.isConcurrencySafe() === true`，`BashTool.isConcurrencySafe() === false`。分区结果是：

- 分区 1（并发）：`[FileRead, FileRead]`
- 分区 2（串行）：`[BashTool]`
- 分区 3（并发）：`[FileRead]`

分区 3 只有一个工具，虽然并发安全，但单个工具的"并发批次"和"串行批次"执行起来没有区别，分区标签只是一个元数据。

### 6.6.2 并发批次

```typescript
// runTools iterates over partitions produced by partitionToolCalls.
// For concurrent partitions, all tools in the batch are started simultaneously.
export async function* runTools(
  toolUseMessages: ToolUseBlock[],
  assistantMessages: AssistantMessage[],
  canUseTool: CanUseToolFn,
  toolUseContext: ToolUseContext,
): AsyncGenerator<MessageUpdate, void> {
  let currentContext = toolUseContext

  for (const { isConcurrencySafe, blocks } of partitionToolCalls(toolUseMessages, currentContext)) {
    if (isConcurrencySafe) {
      // All tools in this batch run in parallel.
      // contextModifier from individual tools is deferred: it only takes effect
      // after the entire batch finishes, to avoid race conditions where one tool's
      // context change affects a sibling tool's mid-flight execution.
      for await (const update of runToolsConcurrently(blocks, assistantMessages, canUseTool, currentContext)) {
        yield { message: update.message, newContext: currentContext }
      }
    } else {
      // Serial execution: each tool runs to completion before the next starts.
      // contextModifier is applied immediately after each tool finishes.
      for await (const update of runToolsSerially(blocks, assistantMessages, canUseTool, currentContext)) {
        if (update.newContext) currentContext = update.newContext
        yield { message: update.message, newContext: currentContext }
      }
    }
  }
}
```

并发批次里 `contextModifier` 的延迟应用是一个重要的正确性保证：如果允许工具 A 的上下文修改立刻影响同批次的工具 B，就会出现执行结果依赖调度顺序的竞态条件（race condition）。延迟到批次全部结束后统一应用，确保了并发批次里每个工具看到的都是同一份快照上下文。

并发数量由环境变量控制：

```typescript
// Reads CLAUDE_CODE_MAX_TOOL_USE_CONCURRENCY, defaulting to 10 if not set.
// Setting this to 1 effectively disables all concurrency.
function getMaxToolUseConcurrency(): number {
  return parseInt(process.env.CLAUDE_CODE_MAX_TOOL_USE_CONCURRENCY || '', 10) || 10
}
```

### 6.6.3 串行批次

串行批次中，工具严格按顺序执行，前一个完成后才启动下一个。每个工具的 `contextModifier`（如果有）在该工具完成后立即应用，成为下一个工具的初始上下文。这是写操作类工具的默认执行模式——不能让两个 `FileEditTool` 同时修改同一个文件。

### 6.6.4 StreamingToolExecutor（流式并行）

`StreamingToolExecutor` 是 `runTools` 的增强版本，它在 Agent 循环中用于需要实时流式输出的场景。与 `runTools` 的 `AsyncGenerator` 接口不同，`StreamingToolExecutor` 通过回调（callback）把进度更新推送给调用方，允许在工具仍在运行时就把部分结果显示给用户。

两者的选择依据是执行上下文：在交互式 REPL 中，用户希望看到实时进度，所以用 `StreamingToolExecutor`；在 `--print` 非交互模式或 SDK 调用中，只需要最终结果，用 `runTools` 的 generator 模型即可。

---

## 6.7 实操：从零实现一个新工具

理论讲完，现在动手写一个真实可用的工具。场景：实现一个 `WordCountTool`，统计指定文件的行数、词数和字符数。

### 第一步：创建工具文件

按照项目惯例，每个工具放在 `src/tools/<ToolName>/` 目录下：

```typescript
// src/tools/WordCountTool/WordCountTool.ts

import * as fs from 'fs'
import * as path from 'path'
import { z } from 'zod'
import { buildTool } from '../../Tool'
import { checkReadPermissionForTool } from '../../services/permissions/permissionHelpers'
import { appState } from '../../AppState'

// Tool name constant — used as the identifier in tool_use blocks from the model.
const WORD_COUNT_TOOL_NAME = 'WordCount'

// Define input schema using Zod. strictObject rejects unknown fields.
const inputSchema = z.strictObject({
  file_path: z.string().describe(
    'The absolute path to the file whose word count to compute'
  ),
})

// Shape of the data this tool returns.
type WordCountOutput = {
  file_path: string
  lines: number
  words: number
  characters: number
}

export const WordCountTool = buildTool({
  name: WORD_COUNT_TOOL_NAME,

  // searchHint: 1-10 words for keyword matching in ToolSearchTool
  searchHint: 'count words lines characters in file',

  // maxResultSizeChars: result is tiny, no need to cap it
  maxResultSizeChars: 1024,

  // The input schema Zod object
  inputSchema,

  // Tell the model what this tool does and when to use it
  async description({ file_path }) {
    return `Count lines, words, and characters in ${path.basename(file_path)}`
  },

  // Full prompt injected into the system prompt so the model knows the tool's contract
  async prompt() {
    return [
      'Counts the number of lines, words, and characters in a text file.',
      'Use this tool when you need statistics about file size or content volume.',
      'Only works with plain text files; will fail on binary files.',
    ].join('\n')
  },

  // This tool only reads, so mark it safe for concurrent execution
  isConcurrencySafe() { return true },
  isReadOnly() { return true },

  // Path-based auto-classifier input: the file path
  toAutoClassifierInput({ file_path }) { return file_path },

  // Expand ~ and relative paths before permission checks run
  backfillObservableInput(input) {
    if (typeof input.file_path === 'string' && input.file_path.startsWith('~')) {
      input.file_path = input.file_path.replace(/^~/, process.env.HOME ?? '')
    }
  },

  // Pure validation: reject obviously wrong inputs before any I/O
  async validateInput({ file_path }) {
    if (!path.isAbsolute(file_path)) {
      return {
        result: false,
        message: `file_path must be absolute, got: "${file_path}"`,
        errorCode: 'NOT_ABSOLUTE',
      }
    }
    return { result: true }
  },

  // Delegate permission check to the shared read-permission helper
  async checkPermissions(input, context) {
    return checkReadPermissionForTool(WordCountTool, input, appState.toolPermissionContext)
  },

  // The actual work: read the file and count lines/words/characters
  async call({ file_path }) {
    const content = fs.readFileSync(file_path, 'utf-8')
    const lines = content.split('\n').length
    const words = content.trim().split(/\s+/).filter(Boolean).length
    const characters = content.length

    return {
      data: { file_path, lines, words, characters } satisfies WordCountOutput,
    }
  },

  // Serialize output to the API format the model expects
  mapToolResultToToolResultBlockParam(data, toolUseID) {
    const { file_path, lines, words, characters } = data as WordCountOutput
    const text = [
      `File: ${file_path}`,
      `Lines: ${lines}`,
      `Words: ${words}`,
      `Characters: ${characters}`,
    ].join('\n')

    return {
      tool_use_id: toolUseID,
      type: 'tool_result' as const,
      content: text,
    }
  },

  // Render the tool use request card in the REPL
  renderToolUseMessage({ file_path }) {
    return `Counting words in ${path.basename(file_path)}…`
  },

  // Render the result card in the REPL
  renderToolResultMessage(content) {
    const { lines, words, characters } = content as WordCountOutput
    return `${lines} lines · ${words} words · ${characters} chars`
  },
})
```

### 第二步：注册到工具列表

打开 `src/tools.ts`，在 `getAllBaseTools()` 的返回数组里加入新工具：

```typescript
// src/tools.ts
import { WordCountTool } from './tools/WordCountTool/WordCountTool'

export function getAllBaseTools(): Tools {
  return [
    // ... existing tools ...
    WordCountTool,   // add after existing read-only tools for logical grouping
    // ... rest of the list ...
  ].filter(Boolean)
}
```

### 第三步：验证清单

在提交之前，对照这份清单确认实现是完整的：

- `name` 唯一，不与现有工具冲突
- `inputSchema` 使用 `z.strictObject`，所有字段有 `.describe()` 文档
- `backfillObservableInput` 处理了 `~` 和相对路径
- `validateInput` 覆盖了所有可纯逻辑拒绝的边界情况
- `checkPermissions` 调用了共享权限辅助函数，而不是直接返回 `allow`
- `isConcurrencySafe` 和 `isReadOnly` 与实际行为一致
- `mapToolResultToToolResultBlockParam` 能处理 `call()` 所有可能的返回值分支
- 工具已添加到 `getAllBaseTools()`

---

## 本章要点回顾

工具系统的整体设计可以用三个词概括：**契约清晰**、**默认保守**、**调度分层**。

`Tool<Input, Output>` 接口把一个工具涉及的所有关切点（执行、验证、权限、渲染、序列化）都集中在同一个对象里，调用方不需要了解工具的内部逻辑，只需要按协议调用接口方法。这是一种接口隔离（Interface Segregation）与门面（Facade）模式的结合。

`buildTool()` 工厂函数的默认值策略是"保守优先"：默认不并发、默认不只读、默认有权限检查。这意味着漏实现某个方法的工具，行为会偏向安全一侧，而不是偏向宽松。新写工具时只需要声明"我在哪些方面比默认更宽松"，降低了犯错的概率。

`runTools()` 的分区调度设计把"读操作可以并发"这个领域知识封装在了工具接口层（`isConcurrencySafe()`），而不是硬编码在调度器里。调度器是通用的，工具是具体的，各司其职。并发批次中 `contextModifier` 的延迟应用，则用一个简单的规则消灭了整类竞态条件。

理解了这三个核心设计之后，扩展工具系统——无论是添加新工具、修改现有工具的权限逻辑，还是调整并发行为——都可以在清晰的边界内完成，不会意外影响到系统的其他部分。


<!-- file: 第07章-权限与安全模型.md -->

# 第7章 — 权限与安全模型

## 本章导读

如果说 Agent 循环引擎是 Claude Code 的心脏，工具系统是它的双手，那么权限与安全模型就是它的神经系统——默默运行在每一次工具调用之前，决定这次操作是直接执行、静默拒绝，还是弹窗询问用户。

这套系统的复杂性常常被低估。表面上看，"要不要允许这个操作"是一个很简单的问题，但现实情况里，答案取决于至少十一种不同的决策原因：当前的权限模式、用户配置的规则、Shell 命令分类器的实时判断、外部 Hook 脚本的返回值、沙箱状态、工作目录合法性……任何一个因素都可能改变最终结论。

本章将从类型系统出发，自底向上地剥开这套机制的每一层：先理解权限的基本词汇（`PermissionMode`、`PermissionBehavior`、`PermissionDecisionReason`），再深入核心决策引擎 `hasPermissionsToUseToolInner()` 的十一步流程，然后分析外层包装函数如何处理 `dontAsk` 与 `auto` 两种特殊模式，最后落脚到 React hook `useCanUseTool()` 的四条路径，以及 `settings.json` 的实际配置方法。

读完本章，你将能够在脑海中追踪任意一次工具调用的完整权限决策链路，并能根据实际场景合理配置权限规则。

---

## 7.1 权限模式：7 种 PermissionMode

权限模式（PermissionMode）是整个安全模型的"总开关"。它决定了在没有更细粒度规则覆盖的情况下，系统应该采取什么样的默认态度。

从类型定义来看，`PermissionMode` 分为两层：对外暴露的 `ExternalPermissionMode`（五种）和运行时内部使用的 `InternalPermissionMode`（在外部模式基础上增加 `auto` 和 `bubble` 两种）。

| 模式名 | 层级 | 核心行为 | 典型适用场景 |
|--------|------|----------|-------------|
| `default` | 外部 | 标准交互模式，每次工具调用都向用户确认 | 日常交互使用，最安全 |
| `acceptEdits` | 外部 | 自动接受文件编辑（Write/Edit/MultiEdit），但 Bash 命令仍需确认 | 让 Claude 自由修改代码，但保持对 Shell 命令的控制 |
| `bypassPermissions` | 外部 | 跳过几乎所有权限检查，直接允许 | CI/CD 自动化流水线、沙箱受控环境（需 `--dangerously-skip-permissions` 标志） |
| `dontAsk` | 外部 | 将所有 `ask` 结果静默转为 `deny`，不弹窗 | headless 场景、需要无人值守但不能让 Claude 乱操作 |
| `plan` | 外部 | 只允许只读工具（如 FileRead、Glob、Grep），写操作被拒绝 | 让 Claude 制定计划但不执行 |
| `auto` | 内部 | 启用 TRANSCRIPT_CLASSIFIER feature，用 AI 分类器（YoloClassifier）代替用户弹窗自动决策 | 实验性自动化模式，需要特定 feature flag |
| `bubble` | 内部 | 将权限决策"冒泡"到上层处理（协调器/swarm 架构专用） | 多 Agent 协作场景中的 worker 节点 |

几个值得注意的细节。`bypassPermissions` 并非无条件的"通行证"——在后续的决策流程里，某些安全检查（`safetyCheck` 类型的规则，例如防止修改 `.git/` 目录或 Shell 配置文件）以及内容特定的 `ask` 规则，即使在 `bypassPermissions` 模式下也依然有效，形成了一道"bypass 免疫"防线。

`plan` 模式的实现方式颇为巧妙：它并不是通过检查工具类型来屏蔽写操作，而是在权限判断逻辑里，当模式为 `plan` 且 `isBypassPermissionsModeAvailable` 为 `false` 时，不赋予 bypass 效果，从而让写操作正常进入 `ask` 流程，由后续逻辑决定最终行为。

---

## 7.2 权限三态：allow / deny / ask

`PermissionBehavior` 只有三个值：`'allow'`、`'deny'`、`'ask'`。这三态贯穿整个权限系统，几乎所有的判断函数最终都归结到这三种结论之一。

**allow** 表示本次工具调用被批准，可以直接执行，不需要任何用户交互。这是系统"信任"的表达。

**deny** 表示本次工具调用被拒绝，工具不会执行，Claude 会收到一条权限拒绝消息。这是系统"不信任"的表达。

**ask** 是最有趣的状态。它表示系统无法自行决定，需要某种形式的外部输入——可能是用户通过弹窗点击"允许"，可能是 AI 分类器给出判断，也可能是外部 Hook 脚本返回结果。`ask` 本质上是一个"挂起"状态，等待被解析为 `allow` 或 `deny`。

在工具的 `checkPermissions()` 方法内部，还存在第四个状态 `'passthrough'`，它的含义是"这个工具本身没有意见，把决定权交给外层"。`passthrough` 只在工具内部流通，永远不会出现在最终的 `PermissionDecision` 里——外层函数在看到 `passthrough` 时，会将其转换为 `ask`（见 7.4 节步骤 3）。

---

## 7.3 权限决定原因（PermissionDecisionReason）

每一个权限决策不仅有结果（allow/deny/ask），还有原因（`PermissionDecisionReason`）。这个字段的存在让系统具备完整的可审计性：你可以追溯任何一次权限决定是由哪个机制触发的。

`PermissionDecisionReason` 是一个有辨别标签的联合类型（Discriminated Union），通过 `type` 字段区分 11 个变体：

| type 值 | 携带的附加信息 | 触发条件 |
|---------|--------------|---------|
| `rule` | `rule: PermissionRule`（完整规则对象） | 配置文件或运行时规则精确匹配了当前工具/命令 |
| `mode` | `mode: PermissionMode` | 当前权限模式直接决定了结果（如 bypassPermissions → allow） |
| `subcommandResults` | `reasons: Map<string, PermissionResult>` | BashTool 执行复合命令时，子命令的权限结果集合 |
| `permissionPromptTool` | 工具调用结果 | 宿主应用通过 PermissionPromptTool 接口给出了决定 |
| `hook` | `hookName`、`hookSource`、`reason` | PreToolUse/PostToolUse Hook 脚本返回了明确的允许/拒绝指令 |
| `asyncAgent` | `reason: string` | headless agent 的 `shouldAvoidPermissionPrompts` 为 true，静默拒绝 |
| `sandboxOverride` | `reason: 'excludedCommand' \| 'dangerouslyDisableSandbox'` | 沙箱排除命令列表命中，或沙箱本身被禁用 |
| `classifier` | `classifier: string`、`reason: string` | AI 分类器（YoloClassifier/BASH_CLASSIFIER）给出了判断 |
| `workingDir` | `reason: string` | 工作目录校验失败（路径不在允许范围内） |
| `safetyCheck` | `reason: string`、`classifierApprovable: boolean` | 内置安全路径检查命中（如 .git/、.claude/、Shell 配置文件等） |
| `other` | `reason: string` | 不属于上述任何类别的其他原因 |

`classifierApprovable` 字段是 `safetyCheck` 中一个细微但重要的标志。它表示"这个安全检查虽然触发了 ask，但 AI 分类器是否被允许覆盖它"。对于最高风险的操作（如修改 Shell 配置文件），`classifierApprovable` 为 `false`，意味着即使 `auto` 模式启用了 AI 分类器，也必须回落到人工确认。

---

## 7.4 核心决策引擎：hasPermissionsToUseToolInner()

`hasPermissionsToUseToolInner()` 是整个权限系统的心脏，位于 `src/utils/permissions/permissions.ts`。它接受工具对象、工具输入和执行上下文，返回一个包含 `behavior` 和 `decisionReason` 的 `PermissionDecision`。

这个函数的执行路径并非线性的，而是一个多级短路（short-circuit）结构：一旦某个条件满足，立即返回结果，不再继续后续检查。理解这个"优先级序列"是理解整个权限系统的关键。

下图展示了完整的 11 步决策流程：

```mermaid
flowchart TD
    START([开始: hasPermissionsToUseToolInner]) --> S0{步骤 0\nAbort 信号?}
    S0 -->|已中断| ABORT([抛出 AbortError])
    S0 -->|正常| S1A{步骤 1a\n全工具 deny 规则?}

    S1A -->|命中 deny 规则| R_DENY1([返回 deny\nreason: rule])
    S1A -->|未命中| S1B{步骤 1b\n全工具 ask 规则?}

    S1B -->|命中 ask 规则\n且无沙箱自动允许| R_ASK1([返回 ask\nreason: rule])
    S1B -->|未命中 或 沙箱可自动允许| S1C[步骤 1c\n调用 tool.checkPermissions]

    S1C --> S1D{步骤 1d\n工具返回 deny?}
    S1D -->|是| R_DENY2([返回 deny\nreason: 工具决定])
    S1D -->|否| S1E{步骤 1e\n工具需用户交互\n且返回 ask?}

    S1E -->|是 requiresUserInteraction| R_ASK2([返回 ask\nreason: 工具决定])
    S1E -->|否| S1F{步骤 1f\n内容特定 ask 规则\n如 Bash-npm-publish?}

    S1F -->|ruleBehavior=ask| R_ASK3([返回 ask\nreason: rule\nbypass 免疫])
    S1F -->|否| S1G{步骤 1g\nsafetyCheck\n安全路径检查?}

    S1G -->|安全路径命中| R_ASK4([返回 ask\nreason: safetyCheck\nbypass 免疫])
    S1G -->|否| S2A{步骤 2a\nbypassPermissions 模式?}

    S2A -->|是| R_ALLOW1([返回 allow\nreason: mode])
    S2A -->|否| S2B{步骤 2b\n全工具 allow 规则?}

    S2B -->|命中 allow 规则| R_ALLOW2([返回 allow\nreason: rule])
    S2B -->|未命中| S3{步骤 3\n工具返回 passthrough?}

    S3 -->|passthrough| R_ASK5([返回 ask\n默认需询问])
    S3 -->|其他| R_PASS([返回工具原始结果])
```

下面逐步解析每个决策节点的含义。

**步骤 0：Abort 信号检查**

在做任何实质性判断之前，首先检查 `abortController.signal.aborted`。如果用户已经取消了当前任务，立即抛出 `AbortError`，避免做无用的权限计算。这个模式在 Claude Code 的异步函数中几乎无处不在。

**步骤 1a：全工具 deny 规则**

`getDenyRuleForTool()` 检查是否有 deny 规则精确匹配当前工具（不考虑内容，只看工具名）。例如，如果用户在 `settings.json` 里配置了 `"alwaysDenyTools": ["BashTool"]`，那么所有 Bash 调用都会在这一步被拦截。这是优先级最高的显式拒绝。

**步骤 1b：全工具 ask 规则**

类似地，如果有 ask 规则匹配工具名，会在这里返回 `ask`。但有一个重要例外：如果当前是 BashTool 且沙箱可以自动允许（`canSandboxAutoAllow`），则跳过这个 ask，继续向下走。这个例外允许沙箱环境在有 ask 规则的情况下仍然自动处理某些命令。

**步骤 1c：调用 tool.checkPermissions()**

这是工具自身进行"内容级"检查的地方。每个工具可以实现自己的 `checkPermissions()` 方法，根据具体的输入参数决定权限。例如 `FileWriteTool` 会在这里检查目标路径是否在允许的工作目录内，`BashTool` 会在这里运行命令分类逻辑。

**步骤 1d：工具实现拒绝**

如果 `checkPermissions()` 返回 `deny`，直接返回，这个结论无法被后续的 `bypassPermissions` 覆盖（因为 bypass 检查在步骤 2a，已经过了这里）。等等——这里需要更仔细地分析。实际上，步骤 1d 的 deny 是在步骤 2a 的 bypass 检查之前的，所以工具直接返回的 deny 确实不受 bypass 影响。但步骤 1f 和 1g 的内容则加了额外的 bypass 免疫标注。

**步骤 1e：工具需要用户交互**

某些工具（通过 `requiresUserInteraction()` 方法声明）天然需要人在回路中。如果工具声明了这个需求且 `checkPermissions()` 返回 `ask`，则在这里直接返回，不允许后续的 bypass 覆盖。这是第二道"bypass 免疫"机制。

**步骤 1f：内容特定 ask 规则（bypass 免疫）**

如果 `checkPermissions()` 返回的 ask 的原因是"命中了内容特定的 ask 规则"（例如用户配置了 `Bash(npm publish:*)` 必须询问），那么这个 ask 是"免疫 bypass" 的——即使是 `bypassPermissions` 模式也不能绕过它。这给了用户一种方式：对特定高风险命令强制要求人工确认，无论系统处于什么模式。

**步骤 1g：safetyCheck（bypass 免疫）**

对 `.git/`、`.claude/`、`~/.bashrc`、`~/.zshrc` 等敏感路径的操作，由内置安全检查机制捕获。这些安全检查同样免疫 bypass。这是系统的最后一道硬性防线——防止自动化流程误修改 Git 历史或 Shell 配置文件。

**步骤 2a：bypassPermissions 模式**

经过前面所有"bypass 免疫"检查之后，到这里才真正应用 `bypassPermissions` 的效果。如果当前模式是 `bypassPermissions`（或 `plan` + `isBypassPermissionsModeAvailable`），直接返回 `allow`。

**步骤 2b：全工具 allow 规则**

`toolAlwaysAllowedRule()` 检查是否有 allow 规则匹配当前工具。如果有，返回 `allow`。这是用户通过配置文件信任特定工具的机制。

**步骤 3：passthrough 转换**

走到这里的调用，意味着工具自身的 `checkPermissions()` 返回了 `passthrough`（表示工具本身没有强烈意见），且没有任何规则覆盖。此时将 `passthrough` 转换为 `ask`，生成标准的权限请求消息，等待外层处理。如果工具返回的不是 `passthrough`（例如已经是 `ask` 但没有被之前的步骤捕获），则原样返回。

---

## 7.5 外层包装：hasPermissionsToUseTool()

`hasPermissionsToUseToolInner()` 处理了规则匹配和工具内容检查，但它的返回结果如果是 `ask`，还需要外层函数 `hasPermissionsToUseTool()` 来决定如何处理这个"挂起"状态。

外层函数在内层函数返回 `ask` 之后，根据当前权限模式执行不同的处理逻辑。

### 7.5.1 dontAsk 模式转换

这是最简单的情况。`dontAsk` 模式的语义是"不要弹窗询问，直接拒绝"。因此，当内层返回 `ask` 且当前模式是 `dontAsk` 时，外层直接将其转换为 `deny`，并附上 `{ type: 'mode', mode: 'dontAsk' }` 作为原因。

用户不会看到任何弹窗，Claude 会收到权限拒绝消息，并需要寻找其他方式完成任务（或放弃）。这种模式适合在知道某些操作不应被执行的情况下运行 headless 任务，同时又不想让系统因为等待用户输入而挂起。

### 7.5.2 auto 模式与 YoloClassifier

`auto` 模式是权限系统中最复杂的部分，它试图用 AI 分类器取代人工判断，但有多个安全阀门防止分类器做出不当决策。

外层函数在 `auto` 模式下的处理流程如下。

首先，检查安全检查豁免。如果内层返回的 ask 原因是 `safetyCheck` 且 `classifierApprovable` 为 `false`，说明这是高风险操作，分类器不被允许处理。此时如果是 headless 环境，直接返回 `deny`；如果是交互环境，回落到弹窗。

其次，`acceptEdits` 快速路径。如果当前在 `acceptEdits` 模式下这个工具会被允许，那就跳过分类器，直接允许。这避免了对文件编辑操作进行不必要的 AI 分类。

第三步，连续拒绝检查（`denialTracking`）。如果分类器在最近的调用中连续拒绝了超过阈值次数的操作，说明可能存在异常情况，此时回退到弹窗，让用户介入。这是一个防止分类器陷入"拒绝循环"的保护机制。

最后，调用 `YoloClassifier`。这个分类器的行为有四种可能的结果：

`unavailable` 表示分类器服务不可用。根据配置，系统可能采用 `fail_closed`（安全失败，返回 deny）或 `fail_open`（回退到弹窗）。

`transcriptTooLong` 表示对话上下文过长，分类器无法处理。在 headless 模式下，这会导致任务中止（因为没有办法弹窗）；在交互模式下，回退到用户弹窗。

`shouldBlock` 表示分类器判断应该拒绝此操作。系统返回 `deny` 并将此次拒绝记录到 `denialTracking` 中。

`!shouldBlock` 表示分类器判断可以允许。系统返回 `allow` 并清零 `denialTracking` 计数器。

最后，如果没有任何上述模式匹配，且 `shouldAvoidPermissionPrompts` 为 `true`（headless agent 场景），则将 `ask` 转换为 `deny`，原因为 `asyncAgent`。

---

## 7.6 React Hook：useCanUseTool()

`useCanUseTool()` 是权限系统在 UI 层的入口点，位于 `src/hooks/useCanUseTool.tsx`。它接收 `hasPermissionsToUseTool()` 的结果，并根据结果路由到不同的处理路径。

对于 `allow` 和 `deny` 两种结果，处理是直接的：`allow` 调用 `resolve(buildAllow(...))`，`deny` 在 `auto` 模式下显示一个非阻断通知，然后 `resolve(result)`。

真正有趣的是 `ask` 的处理。当权限决定是 `ask` 时，Hook 会依次检查四种情形，命中第一个匹配的路径：

```mermaid
flowchart TD
    ASK([ask 结果进入 useCanUseTool]) --> CHECK_A{路径 A\nawaitAutomatedChecksBeforeDialog\nCoordinator Worker?}

    CHECK_A -->|是| PATH_A[handleCoordinatorPermission\n串行运行 hook + classifier\n有决策则 resolve]
    PATH_A -->|有结果| RESOLVED_A([resolved])
    PATH_A -->|无结果 fall through| CHECK_B

    CHECK_A -->|否| CHECK_B{路径 B\nSwarm Worker?}

    CHECK_B -->|是| PATH_B[handleSwarmWorkerPermission\n通过 mailbox 转发给 leader\nlead 决策后 resolve]
    PATH_B --> RESOLVED_B([resolved])

    CHECK_B -->|否| CHECK_C{路径 C\nBASH_CLASSIFIER feature\n且工具是 BashTool\n且 speculative 预检?}

    CHECK_C -->|是| PATH_C[peekSpeculativeClassifierCheck\nPromise.race 2000ms\nhigh-confidence match 则 allow]
    PATH_C -->|2s 内高置信匹配| RESOLVED_C([resolved: allow\n跳过弹窗])
    PATH_C -->|超时或低置信| PATH_D

    CHECK_C -->|否| PATH_D[路径 D: handleInteractivePermission\n显示 UI 弹窗\n后台启动 hooks + classifier]
    PATH_D --> USER_INPUT([等待用户点击\n或后台决策])
    USER_INPUT --> RESOLVED_D([resolved])
```

### 7.6.1 路径 A：Coordinator Worker

在多 Agent 协作架构中，"协调器"（Coordinator）是分配任务的主控 agent，而"工作器"（Worker）是执行具体任务的子 agent。当工作器需要权限确认时，协调器介入的时机有讲究。

`awaitAutomatedChecksBeforeDialog` 标志为 `true` 时，表示当前是协调器管理的工作器。权限请求会先经过 Hook 脚本和分类器的串行处理：如果任何一个环节给出了明确决定（allow 或 deny），直接解析，不需要弹窗。只有当所有自动检查都没有给出结论时，才回落到路径 D（交互弹窗）。

这种设计让协调器可以通过 Hook 脚本定制工作器的权限策略，实现细粒度的自动化控制。

### 7.6.2 路径 B：Swarm Worker

Swarm 架构是一种更松散的多 Agent 协作模式，没有中心化的协调器。Swarm Worker 的权限请求不会就地处理，而是通过"信箱"（mailbox）机制转发给 Swarm 的领导者（leader），由领导者统一决策后再通知 Worker。

这种设计避免了多个 Worker 同时弹窗造成的用户体验混乱，同时也让领导者有机会根据整体任务状态做出更全局的权限决定。

### 7.6.3 路径 C：Speculative Classifier（2s 竞赛）

这是权限系统中一个很精妙的设计。对于 BashTool，系统维护了一个"推测性分类器"（Speculative Classifier），可以根据命令的已输入前缀提前预测其安全性，而不必等到完整命令确定。

当 `BASH_CLASSIFIER` feature 启用时，路径 C 会调用 `peekSpeculativeClassifierCheck(command)`，与一个 2 秒超时形成 `Promise.race`。如果分类器在 2 秒内以高置信度判断命令是安全的，直接返回 `allow`，跳过弹窗，用户完全感知不到这次权限检查的存在。

如果超时，或者分类器置信度不够高，则回落到路径 D，正常弹窗。这是一个"尽力而为"的优化：最好情况下零打扰，最坏情况下退化为正常弹窗，不会有负面影响。

### 7.6.4 路径 D：交互式弹窗

这是最常见的路径，也是 `default` 模式的标准处理方式。`handleInteractivePermission()` 做两件事并行：在前台显示权限确认弹窗（包含工具名、操作描述等信息），同时在后台启动 Hook 脚本和分类器的处理。

如果用户率先点击了"允许"或"拒绝"，后台处理被取消，以用户的选择为准。如果后台处理（Hook 或分类器）率先给出了结论，弹窗关闭，以自动结论为准。这是一个"竞争解析"（race resolution）模式，兼顾了自动化效率和用户控制权。

---

## 7.7 规则系统：格式与来源

规则系统是权限配置的核心抓手。用户通过在 `settings.json` 中编写规则，告知系统哪些工具/命令应该被自动允许、自动拒绝或强制询问。

### 规则格式

规则分为两个层次：工具级规则和 Shell 命令级规则。

工具级规则最简单，直接写工具名即可：

```
"FileRead"            # 匹配整个 FileRead 工具的所有调用
"mcp__server1"        # 匹配 MCP 服务器 server1 的所有工具
"mcp__server1__query" # 只匹配 server1 的 query 工具
```

Shell 命令级规则（作用于 BashTool）使用 `Bash(...)` 包装语法，内部支持三种匹配模式：

```
"Bash(git status)"    # 精确匹配：仅允许 `git status` 这一个命令
"Bash(npm:*)"         # 前缀匹配：允许所有以 npm 开头的命令（如 npm install、npm run）
"Bash(git *)"         # 通配符匹配：允许 git 后跟任意子命令（如 git commit、git push）
```

这三种模式对应 `ShellPermissionRule` 联合类型的三个变体：`exact`、`prefix`、`wildcard`。在运行时，每次 BashTool 调用都会将命令字符串逐一与规则列表比对，命中第一条匹配规则后短路返回结果。

前缀匹配（`prefix`）和通配符匹配（`wildcard`）的区别在于粒度：前缀匹配是字符串级别的（命令必须以指定前缀开头），通配符匹配支持 `*` 占位符，可以匹配更复杂的模式（如 `rm -rf /tmp/*` 只允许删除 `/tmp/` 下的文件，而不是任意路径）。

### 规则来源与优先级

`PermissionRuleSource` 枚举定义了 8 种规则来源，它们的优先级从高到低大致如下：

| 来源 | 说明 | 优先级 |
|------|------|--------|
| `policySettings` | 企业策略文件（MDM 强制下发）| 最高（不可被用户覆盖） |
| `flagSettings` | 命令行 flag 直接设置 | 极高 |
| `cliArg` | 启动时命令行参数 | 高 |
| `session` | 对话运行时动态添加 | 高（当次会话有效） |
| `command` | 通过 `/permissions` 命令添加 | 中（对话级持久） |
| `localSettings` | `.claude/settings.local.json`（本地私有，不提交）| 中 |
| `projectSettings` | `.claude/settings.json`（项目共享）| 中低 |
| `userSettings` | `~/.claude/settings.json`（全局用户设置）| 低 |

在实践中，同一工具可能同时被多个来源的规则覆盖。系统会按来源优先级依次检查，第一个命中的规则胜出。这意味着企业策略可以强制覆盖用户的个人设置，而项目的本地设置（`localSettings`）可以在不影响团队配置（`projectSettings`）的情况下做个人定制。

---

## 7.8 Hook 权限：PermissionRequest 事件

除了配置文件规则，Claude Code 还支持通过外部 Hook 脚本参与权限决策。Hook 脚本可以是任意可执行程序（Shell 脚本、Python 脚本等），通过标准输入接收权限请求信息，通过标准输出或退出码返回决定。

与权限相关的 Hook 事件主要有三种：

**PreToolUse Hook** 在工具执行之前触发。Hook 脚本可以检查工具名和输入参数，然后返回 `allow`、`deny` 或 `ask`（继续弹窗）。如果返回 `deny` 并附带原因字符串，该原因会显示给用户，并记录在 `PermissionDecisionReason` 中，`type` 字段为 `hook`，同时携带 `hookName` 和 `hookSource`（脚本来源路径）。

**PostToolUse Hook** 在工具执行之后触发（用于审计和后处理，不影响当次权限决定，但可以影响后续操作）。

**PermissionRequest Hook** 是专门为权限决策设计的事件，比 PreToolUse 更精确：它只在工具权限进入 `ask` 状态时触发，而 PreToolUse 则无论权限状态如何都会触发。使用 PermissionRequest Hook 可以避免在工具已被 allow 规则预先批准时做不必要的脚本调用。

Hook 脚本的权限决策在 `useCanUseTool()` 的路径 A（Coordinator Worker）和路径 D（Interactive）中都会被调用，但时序略有不同：路径 A 是串行、阻断式的（Hook 先跑，再决定要不要弹窗）；路径 D 是并行、竞争式的（Hook 和弹窗同时运行，谁先有结论谁胜出）。

---

## 7.9 settings.json 配置指南

下面是一个完整的 `settings.json` 配置示例，覆盖了常见的权限配置场景：

```json
{
  "permissions": {
    "allow": [
      "FileRead",
      "FileEdit",
      "Glob",
      "Grep",
      "Bash(git status)",
      "Bash(git diff:*)",
      "Bash(git log:*)",
      "Bash(git add:*)",
      "Bash(git commit:*)",
      "Bash(npm install)",
      "Bash(npm run:*)",
      "Bash(ls:*)",
      "Bash(cat:*)",
      "mcp__filesystem"
    ],
    "deny": [
      "Bash(rm -rf:*)",
      "Bash(sudo:*)",
      "Bash(curl:*)",
      "Bash(wget:*)",
      "mcp__network__delete"
    ],
    "ask": [
      "Bash(git push:*)",
      "Bash(npm publish:*)",
      "Bash(git reset:*)",
      "WebFetch"
    ]
  }
}
```

这个配置的设计思路如下。

`allow` 列表中的规则允许常见的只读操作（FileRead、Glob、Grep）、大多数 Git 工作流命令（status、diff、log、add、commit）和 npm 本地操作（install、run scripts）。这些操作频率高、风险低，每次弹窗确认会严重影响工作流效率。

`deny` 列表阻止了高风险命令：`rm -rf` 的前缀匹配拦截所有递归删除，`sudo` 阻止权限提升，`curl`/`wget` 阻止任意网络请求（防止数据泄露）。`mcp__network__delete` 则拒绝了特定 MCP 工具的删除操作。

`ask` 列表对"需要人工确认"的操作做了标记：`git push` 会修改远程仓库，`npm publish` 会发布到公共 registry，`git reset` 可能丢失工作，`WebFetch` 涉及外部网络。这些操作让系统强制弹窗，即使在 `bypassPermissions` 模式下也不例外（因为 ask 规则是 bypass 免疫的，参见 7.4 节步骤 1f）。

如果你的项目团队希望共享权限配置，将上述内容放入 `.claude/settings.json` 并提交到版本控制。如果是个人偏好，放入 `.claude/settings.local.json`（通常加入 `.gitignore`）。全局默认配置放入 `~/.claude/settings.json`。

对于需要在 CI/CD 环境中无人值守运行的场景，推荐使用 `bypassPermissions` 模式，同时在 `ask` 列表中列出所有你希望强制人工确认的危险操作作为兜底。这样，CI 环境下普通操作可以自动完成，但如果 Claude 试图执行高风险操作（如推送到主分支），会因为 ask 规则的 bypass 免疫性而失败，从而触发 CI 告警。

---

## 本章要点回顾

本章从类型系统出发，系统性地梳理了 Claude Code 权限与安全模型的全貌。以下是核心结论。

**权限模式是系统级总开关**。七种 `PermissionMode` 中，`default` 适合日常使用，`acceptEdits` 适合允许代码编辑但保留命令控制，`bypassPermissions` 适合 CI 自动化，`dontAsk` 适合无人值守但不需要自动允许的场景，`auto` 是实验性的 AI 辅助决策模式。

**bypass 不是万能钥匙**。`bypassPermissions` 模式有三道"bypass 免疫"防线：工具本身需要用户交互（步骤 1e）、内容特定 ask 规则（步骤 1f）、安全路径检查（步骤 1g）。任何一道防线触发，bypass 都不生效。

**11 步决策流程有严格的优先级顺序**。从拒绝规则、工具内容检查，到 bypass 模式、allow 规则，每一步都有明确的语义和位置。理解这个顺序，才能正确预测权限系统的行为。

**useCanUseTool 的四条路径分别服务于不同的部署架构**。路径 A 用于协调器管理的工作器，路径 B 用于 Swarm 分布式 agent，路径 C 是针对 Bash 命令的推测性优化，路径 D 是通用的交互弹窗兜底。

**规则系统具备精确的粒度控制**。从整个工具（`"FileRead"`）到精确的 Shell 命令（`"Bash(git status)"`），三种匹配模式（精确/前缀/通配符）覆盖了从严格到宽松的各种需求。八种规则来源实现了企业→团队→个人的分层配置体系。

**PermissionDecisionReason 是可审计性的保障**。每一个权限决定都携带原因，这让调试、审计和理解系统行为成为可能。当你发现某个操作被意外拒绝时，从 `decisionReason` 入手，可以快速定位是规则匹配问题、模式设置问题，还是分类器判断问题。


<!-- file: 第08章-命令系统.md -->

# 第8章 — 命令系统

## 学习目标

读完本章，你应该能够：

1. 区分 PromptCommand、LocalCommand、LocalJSXCommand 三种类型，并说出它们各自的执行路径
2. 理解 CommandBase 中每个字段的用途，特别是 `availability`、`isEnabled`、`immediate` 这些控制性字段
3. 追踪 `getCommands()` 如何把 70+ 条内置命令、Skills、Plugins 合并成一张统一的可用命令列表
4. 解释 `processUserInput()` 内部的 7 步路由逻辑
5. 从零新增一个自定义斜杠命令，并让它出现在 `/` 补全列表中

---

用户每次在 Claude Code 的输入框里键入 `/clear`、`/compact` 或任何斜杠命令，背后都会触发一套精心设计的命令系统。这套系统要解决的问题比看起来复杂得多：如何区分"需要模型处理的文本展开"和"纯本地执行的逻辑"？如何按用户订阅状态过滤命令？如何让第三方插件的命令和内置命令享有同样的发现路径？如何在不阻塞 REPL 的前提下懒加载命令实现？

理解命令系统，是理解整个 Claude Code 交互层的入口。

---

## 8.1 三种命令类型

Claude Code 的所有命令都挂在一个联合类型 `Command` 下面，但其内核分为三条完全不同的执行路径。TypeScript 用区分联合（discriminated union）通过 `type` 字段把它们分开，编译器能在任何使用处强制你处理每一种情况。

### 8.1.1 PromptCommand：展开为模型上下文

PromptCommand 的本质是"文本模板"。当用户执行一条 PromptCommand 时，系统并不直接运行任何 TypeScript 代码，而是调用它的 `getPromptForCommand()` 方法，把命令展开成一段 `ContentBlockParam[]`，然后作为用户消息发送给模型。从模型的角度看，收到的就是普通的对话消息，它并不知道这是一条命令触发的。

这种设计使 PromptCommand 天然适合"指令模板"场景——Skills 系统（`.claude/commands/` 目录下的 Markdown 文件）就全部编译成 PromptCommand。每个 `.md` 文件就是一段提示词，通过占位符接收参数，由 `getPromptForCommand()` 在运行时填入实际值后送给模型。

PromptCommand 还有几个有意思的控制字段。`context` 字段可以设为 `'fork'`，让命令在一个独立的子 agent 中运行，而不是污染当前对话的上下文。`allowedTools` 可以限制这次模型调用能使用哪些工具，这对安全敏感的命令很有用。`effort` 字段则允许命令指定推理强度，类似 OpenAI 的 `reasoning_effort`。

```typescript
// A typical PromptCommand definition (skills compiled from markdown)
const reviewCommand: Command = {
  type: 'prompt',
  name: 'review',
  description: 'Review the current file for code quality issues',
  source: 'skills',
  progressMessage: 'Reviewing code...',
  contentLength: 512,
  context: 'inline',    // run inline, not in a forked sub-agent
  async getPromptForCommand(args, context) {
    const fileContent = await readCurrentFile(context)
    return [
      {
        type: 'text',
        text: `Please review the following code for quality issues:\n\n${fileContent}`,
      },
    ]
  },
}
```

### 8.1.2 LocalCommand：执行本地逻辑

LocalCommand 走完全不同的路径。它的 `load()` 方法是一个动态 `import()`，返回一个模块，模块里暴露的 `call()` 函数才是实际执行逻辑的地方。执行结果是本地计算得出的，不经过模型，`ProcessUserInputBaseResult.shouldQuery` 会被设为 `false`，告诉上游不要把这次输入发给 API。

懒加载（lazy loading）的设计值得特别注意。`load` 是一个返回 Promise 的函数，而不是在模块初始化时直接执行 `import()`。这意味着所有 LocalCommand 的实现代码都不会在进程启动时加载，只有用户真正执行这条命令时才会触发 bundle 拆分后的对应模块。对于一个有 70+ 条命令的系统，这节省了可观的启动时间。

`/clear` 命令是 LocalCommand 中最简单也最典型的例子，它甚至还有两个别名：

```typescript
// src/commands/clear/index.ts
// Aliases allow /reset and /new to trigger the same command
const clear = {
  type: 'local',
  name: 'clear',
  description: 'Clear conversation history and free up context',
  aliases: ['reset', 'new'],
  supportsNonInteractive: false,
  load: () => import('./clear.js'),   // lazy-loaded implementation
} satisfies Command

export default clear
```

`supportsNonInteractive: false` 表示这条命令不能在 `-p` 非交互模式下运行，因为"清除对话历史"在批处理脚本里没有意义。

### 8.1.3 LocalJSXCommand：渲染 Ink 界面

LocalJSXCommand 是三种类型中最特殊的一个。它同样有懒加载的 `load()` 方法，但加载回来的模块导出的是一个 React 组件，而不是一个普通函数。这个组件会通过 Ink（在终端里运行 React 的库）直接渲染成终端 UI。

`/config` 命令就是 LocalJSXCommand 的典型应用——它展示一个可交互的终端表单，让用户用方向键选择配置项、用回车确认，整个过程都是 React 驱动的状态管理，和网页 UI 开发方式一脉相承。这对于需要丰富交互的命令来说是绝佳方案；对于只需要输出几行文字的命令，用普通 LocalCommand 更合适。

三种命令类型的执行路径对比如下：

| 类型 | 执行主体 | 是否调用模型 | 适用场景 |
|------|----------|------------|---------|
| PromptCommand | 模型 | 是 | 提示词模板、Skills、插件指令 |
| LocalCommand | Node.js 函数 | 否 | 清除历史、配置查询、会话管理 |
| LocalJSXCommand | React/Ink 组件 | 否 | 需要交互式终端 UI 的命令 |

---

## 8.2 CommandBase：命令的公共基础

无论是哪种类型的命令，都必须混入 `CommandBase` 这个类型。它定义了命令的"公民身份"——系统用它来决定这条命令对谁可见、在什么情况下激活、在界面上如何展示。

`name` 和 `aliases` 是命令的标识符。`findCommand()` 在查找时会同时检查这两个字段，所以 `/reset` 和 `/new` 这两个名字都能找到 `clear` 命令。

`description` 是展示给用户的说明文字，会出现在 `/` 补全列表里。当命令来自外部来源（Skills、插件）时，`formatDescriptionWithSource()` 会在描述末尾追加来源标注，比如 `(workflow)` 或 `(plugin: my-plugin)`，让用户一目了然这条命令从哪里来。

`availability` 是可见性的"白名单"控制器。它的值是 `'claude-ai' | 'console'` 的数组，对应不同的订阅/服务类型。如果这个字段不存在（`undefined`），命令对所有用户可见；如果存在，则只有满足其中一个条件的用户才能看到它。`meetsAvailabilityRequirement()` 负责执行这个检查，后面 8.4 节会详细展开。

`isEnabled` 是一个函数，返回布尔值，在运行时动态判断命令是否激活。这和 `availability` 的区别在于：`availability` 是基于用户身份的静态过滤，`isEnabled` 是基于运行时状态的动态开关，比如检查某个功能 flag 是否启用、某个配置项是否打开。

```typescript
// isEnabled allows runtime dynamic gating
const voiceCommand: Command | null = isFeatureEnabled('voice')
  ? {
      type: 'local',
      name: 'voice',
      description: 'Start voice input mode',
      isEnabled: () => getMicrophonePermission() === 'granted',
      // ...
    }
  : null
```

`immediate` 字段控制命令是否需要等待模型停止生成才能执行。设为 `true` 的命令（比如紧急中断）会立即响应，无需等待当前对话轮次结束。

`isSensitive` 字段告诉系统这条命令的参数包含敏感信息。设为 `true` 后，命令的参数会在历史记录中被脱敏处理，不会以明文存储。

`whenToUse` 是一个供模型阅读的字段。当 Claude Code 的 agent 模式需要自主决定"现在该用哪个工具"时，会参考这段说明来做判断。它不面向用户，而面向模型。

`loadedFrom` 记录命令的装载来源，是一个枚举字符串：`'skills'` 表示来自用户 Skills 目录，`'plugin'` 表示来自已安装插件，`'bundled'` 表示内置打包，`'mcp'` 表示来自 MCP 服务器。这个字段主要用于调试和 `formatDescriptionWithSource()` 的格式化逻辑。

---

## 8.3 命令注册表：commands.ts 解析

`src/commands.ts` 是整个命令系统的中枢文件。它不只是一个命令数组，还承载了条件注册、内部命令分离、懒加载保障等多项职责。

### COMMANDS 为何要用 memoize 包裹

第一个值得注意的设计决策是，内置命令列表不是一个模块级的数组常量，而是一个 `memoize` 包裹的工厂函数：

```typescript
// Wrapped with memoize to prevent reading config at module init time.
// Config is not ready when the module is first imported.
const COMMANDS = memoize((): Command[] => [
  addDir,
  advisor,
  agents,
  branch,
  clear,
  compact,
  config,
  // ... 70+ commands
  ...(proactive ? [proactive] : []),
  ...(voiceCommand ? [voiceCommand] : []),
])
```

如果写成模块级常量 `const COMMANDS = [addDir, advisor, ...]`，那么在这个模块被 `import` 时，Node.js 会立即执行这段代码。问题在于，某些命令（比如 `proactive`、`voiceCommand`）需要读取用户配置才能决定是否注册，而配置系统在模块初始化阶段还没有准备好。`memoize` 把这个初始化动作推迟到第一次实际调用时，此时配置已经就绪。同时，`memoize` 保证工厂函数只执行一次，后续调用直接返回缓存结果，没有额外开销。

### 条件注册与 Feature Flag

数组末尾的几行是条件注册的典型模式：

```typescript
...(proactive ? [proactive] : []),
...(voiceCommand ? [voiceCommand] : []),
```

`proactive` 和 `voiceCommand` 在文件顶部被初始化，如果对应的功能 flag 未开启，它们的值是 `null`。这里用扩展运算符加三元表达式，在 `null` 时展开一个空数组，保持命令列表的整洁。这个模式比 `if` 判断后 `push` 更简洁，也不会引入 `undefined` 值到数组中。

### INTERNAL_ONLY_COMMANDS

文件里还有一个独立的内部命令列表：

```typescript
// Commands only visible to Anthropic employees (checked via internal identity)
export const INTERNAL_ONLY_COMMANDS = [
  backfillSessions,
  breakCache,
  bughunter,
  // ...
].filter(Boolean)
```

这些命令不会出现在 `COMMANDS()` 里，不会经过正常的发现流程，也不会在 `/` 补全中显示。它们有独立的加载入口，只有通过 Anthropic 内部身份验证的实例才会挂载它们。`.filter(Boolean)` 的目的和条件注册相同——某些内部命令在特定环境下可能不存在，过滤掉 `null/undefined` 防止数组出现空洞。

---

## 8.4 命令发现：从原始列表到可用列表

命令"发现"的过程分为两层：`loadAllCommands()` 负责聚合所有来源，`getCommands()` 负责过滤出当前用户实际可用的那些。

### loadAllCommands：三路并行聚合

`loadAllCommands` 用 `Promise.all` 同时启动三路异步加载，最大化并行度：

```typescript
// Three sources loaded in parallel to minimize startup latency
const loadAllCommands = memoize(async (cwd: string): Promise<Command[]> => {
  const [
    { skillDirCommands, pluginSkills, bundledSkills, builtinPluginSkills },
    pluginCommands,
    workflowCommands,
  ] = await Promise.all([
    getSkills(cwd),
    getPluginCommands(),
    getWorkflowCommands ? getWorkflowCommands(cwd) : Promise.resolve([]),
  ])

  return [
    ...bundledSkills,        // built-in skills shipped with Claude Code
    ...builtinPluginSkills,  // skills from first-party plugins
    ...skillDirCommands,     // user's .claude/commands/ directory
    ...workflowCommands,     // workflow scripts
    ...pluginCommands,       // installed third-party plugin commands
    ...pluginSkills,         // skills from third-party plugins
    ...COMMANDS(),           // hardcoded built-in commands
  ]
})
```

最终数组的顺序有意义：内置命令（`COMMANDS()`）排在最后，用户的 Skills 和插件命令排在前面。这保证了如果用户定义了和内置命令同名的 Skill，用户的版本会在 `findCommand()` 的线性查找中先被找到，实现了"覆盖"语义。

`loadAllCommands` 同样用了 `memoize`，整个聚合过程只执行一次，结果缓存在内存里。只有进程重启才会重新扫描 Skills 目录和插件列表。

### getCommands：可用性过滤

`getCommands()` 在 `loadAllCommands()` 的结果基础上再做一层过滤：

```typescript
export async function getCommands(cwd: string): Promise<Command[]> {
  const allCommands = await loadAllCommands(cwd)
  const dynamicSkills = getDynamicSkills()  // discovered via file-watching

  const baseCommands = allCommands.filter(
    _ => meetsAvailabilityRequirement(_) && isCommandEnabled(_),
  )
  // de-duplicate and insert dynamic skills before built-in commands
  // ...
}
```

过滤条件是两个函数的"与"关系：`meetsAvailabilityRequirement()` 检查用户身份，`isCommandEnabled()` 检查运行时状态。两者都返回 `true` 的命令才能出现在最终列表里。

### meetsAvailabilityRequirement：订阅级别过滤

```typescript
// Commands with no availability restriction are visible to everyone
export function meetsAvailabilityRequirement(cmd: Command): boolean {
  if (!cmd.availability) return true
  for (const a of cmd.availability) {
    switch (a) {
      case 'claude-ai':
        if (isClaudeAISubscriber()) return true
        break
      case 'console':
        // visible only to API users not using third-party services
        if (!isClaudeAISubscriber() && !isUsing3PServices() && isFirstPartyAnthropicBaseUrl())
          return true
        break
    }
  }
  return false
}
```

`availability` 数组采用"满足任意一项即可"的语义，而不是"必须满足所有项"。这允许一条命令同时面向多个用户群体。大多数内置命令不设置 `availability`，对所有用户可见。

`isCommandEnabled` 则直接代理给命令自身的 `isEnabled()` 方法，命令不提供该方法时默认返回 `true`：

```typescript
export function isCommandEnabled(cmd: CommandBase): boolean {
  return cmd.isEnabled?.() ?? true
}
```

---

## 8.5 命令查找：findCommand()

用户输入 `/clear` 后，系统需要在命令列表里找到对应的命令对象。`findCommand()` 是这个查找过程的唯一入口：

```typescript
// Checks name, userFacingName, and aliases — in that order
export function findCommand(commandName: string, commands: Command[]): Command | undefined {
  return commands.find(
    _ => _.name === commandName
      || getCommandName(_) === commandName
      || _.aliases?.includes(commandName),
  )
}
```

查找逻辑分三步，按优先级顺序：

第一步匹配 `name`，这是命令的内部标识符，是字符串相等比较。第二步匹配 `getCommandName()` 的返回值，这个辅助函数会优先返回 `userFacingName()`，只有 `userFacingName` 不存在时才回退到 `name`。`userFacingName` 是一个函数（而不是字符串），允许命令根据运行时状态动态返回不同的显示名称，比如语言切换场景。第三步匹配 `aliases` 数组，让 `/reset` 和 `/new` 都能命中 `clear` 命令。

`findCommand()` 返回 `undefined` 表示命令不存在，调用方需要处理这种情况——通常是将输入当作普通文本处理，发送给模型。

---

## 8.6 Skills 与 Plugins：动态扩展

命令系统的扩展性通过两个机制实现：Skills 和 Plugins。它们都最终转化为 `Command` 对象，经过完全相同的发现和过滤流程，对用户来说体验一致。

### Skills：目录扫描转命令

Skills 来自 `.claude/commands/` 目录（以及全局 `~/.claude/commands/`）下的 Markdown 文件。`getSkills(cwd)` 会扫描这些目录，把每个 `.md` 文件解析成一个 PromptCommand：

- 文件名（不含扩展名）成为命令名，比如 `fix-tests.md` 对应 `/fix-tests`
- 文件的 YAML frontmatter 提供 `description`、`allowedTools` 等元数据
- 文件正文是提示词模板，支持 `$ARGUMENTS` 占位符接收用户输入的参数
- `source` 字段被设为 `'skills'`，`loadedFrom` 被设为对应的子类型

`bundledSkills` 是随 Claude Code 打包发布的内置 Skills，`skillDirCommands` 是用户自定义的，`pluginSkills` 是插件安装的。三者都是 PromptCommand，只是 `source` 和 `loadedFrom` 不同。

### Plugins：打包命令与 Skills 的混合体

插件（Plugin）是一个 npm 包，可以同时提供两种东西：普通命令（`pluginCommands`）和 Skills（`pluginSkills`）。`getPluginCommands()` 读取已安装插件的清单，动态加载它们导出的命令对象。插件命令的 `source` 被设为 `'plugin'`，`pluginInfo` 字段记录了来源插件的 manifest 和仓库地址。

`formatDescriptionWithSource()` 正是利用这些字段，在命令描述末尾追加来源信息，让用户能在 `/` 补全列表中看到 `(plugin: my-plugin)` 这样的标注，避免与内置命令混淆。

### 动态 Skills

`getDynamicSkills()` 是 `getCommands()` 中的第三个来源。不同于 `loadAllCommands()` 一次性扫描，动态 Skills 通过文件系统监听实时发现——当用户在 `.claude/commands/` 目录里新建或删除文件时，命令列表会立即更新，无需重启。这些动态发现的 Skills 在插入时会经过去重处理，放在 `loadAllCommands()` 结果之前（但在数组整体顺序上仍在内置命令之前）。

---

## 8.7 用户输入管道：processUserInput()

`processUserInput()` 是 REPL 层的主入口，所有用户输入——无论是斜杠命令、普通文字还是粘贴的图片——都要经过这个函数。它内部调用 `processUserInputBase()`，按顺序执行 7 个处理步骤：

```mermaid
flowchart TD
    A["用户输入 (字符串或 ContentBlockParam[])"] --> B

    B{"skipSlashCommands\n且 bridgeOrigin 存在?"}
    B -->|"是 (bridge 安全命令检查)"| C["只允许白名单命令\n其余当普通文本处理"]
    B -->|"否"| D

    C --> Z

    D["步骤 1: 图像处理\nresize + metadata 提取"]
    D --> E["步骤 2: ultraplan 关键词检测\n触发特殊规划模式"]
    E --> F["步骤 3: 附件提取\nIDE selection / MCP context"]
    F --> G{"mode == 'bash'?"}
    G -->|"是"| H["processBashCommand()\n执行 Shell 命令"]
    G -->|"否"| I{"输入以 / 开头\n且不在 skipSlashCommands 模式?"}
    I -->|"是"| J["processSlashCommand()\n查找并执行命令"]
    I -->|"否"| K["processTextPrompt()\n普通文本 → 发给模型"]

    H --> Z["返回 ProcessUserInputBaseResult\n(messages + shouldQuery + ...)"]
    J --> Z
    K --> Z
```

`ProcessUserInputBaseResult` 的 `shouldQuery` 字段是整个管道的关键输出。本地命令（LocalCommand、LocalJSXCommand）执行完毕后会把它设为 `false`，REPL 读到这个信号后不会发起 API 调用；PromptCommand 或普通文本则设为 `true`，触发模型请求。

`messages` 字段是返回给上层的消息数组，类型可以是 `UserMessage`、`AssistantMessage`，甚至 `ProgressMessage`（用于流式显示"正在处理"状态）。

`nextInput` 和 `submitNextInput` 两个字段支持命令链（command chaining）——一条命令执行完后可以预填下一条输入，甚至自动提交，实现工作流串联。

`skipSlashCommands` 参数是一个安全阀，当输入来自桥接来源（远程手机端或网页端）时，某些斜杠命令出于安全考虑不应该被远程触发，这个参数联合 `bridgeOrigin` 实现白名单过滤。

---

## 8.8 实操：新增一个斜杠命令

下面通过一个完整示例说明如何从零添加一个自定义斜杠命令：`/wordcount`，用于统计当前对话中所有消息的总字数。这是一个 LocalCommand，执行本地逻辑，不调用模型。

### 第一步：创建命令实现文件

在 `src/commands/wordcount/` 目录下创建两个文件。

先创建实现文件 `wordcount.ts`，导出 `LocalCommandModule` 要求的 `call` 函数：

```typescript
// src/commands/wordcount/wordcount.ts
// Implements the word count logic for the /wordcount command
import type { LocalCommandModule } from '../../types/command.js'
import type { ToolUseContext } from '../../types/context.js'

const wordcountCommand: LocalCommandModule = {
  async call(args: string, context: ToolUseContext) {
    // Count words across all messages in the current conversation
    const messages = context.messageHistory ?? []
    let totalWords = 0

    for (const message of messages) {
      if (typeof message.content === 'string') {
        totalWords += message.content.split(/\s+/).filter(Boolean).length
      } else if (Array.isArray(message.content)) {
        for (const block of message.content) {
          if (block.type === 'text') {
            totalWords += block.text.split(/\s+/).filter(Boolean).length
          }
        }
      }
    }

    return {
      type: 'result',
      resultForAssistant: `Total words in conversation: ${totalWords}`,
    }
  },
}

export default wordcountCommand
```

再创建命令定义文件 `index.ts`，声明命令的元数据：

```typescript
// src/commands/wordcount/index.ts
// Command definition — metadata only, implementation is lazy-loaded
import type { Command } from '../../types/command.js'

const wordcount = {
  type: 'local',
  name: 'wordcount',
  description: 'Count total words in the current conversation',
  aliases: ['wc'],                          // /wc also works
  supportsNonInteractive: true,             // safe to use in -p mode
  load: () => import('./wordcount.js'),     // lazy-load the implementation
} satisfies Command

export default wordcount
```

### 第二步：导入并注册到 commands.ts

打开 `src/commands.ts`，在文件顶部的命令导入区域添加：

```typescript
// Add import alongside other command imports
import wordcount from './commands/wordcount/index.js'
```

然后在 `COMMANDS` 工厂函数的数组中插入新命令（字母顺序排列，保持可读性）：

```typescript
const COMMANDS = memoize((): Command[] => [
  addDir,
  advisor,
  // ... other commands in alphabetical order ...
  wordcount,   // ← add here
  // ...
])
```

### 第三步：类型检查与测试

运行类型检查确认没有引入错误：

```bash
npx tsc --noEmit
```

启动 Claude Code，在输入框里键入 `/w`，补全列表应该出现 `wordcount` 和其别名。执行 `/wordcount` 应该输出当前对话的总字数统计；执行 `/wc` 应该有相同效果。

如果需要覆盖测试，可以在 `src/commands/wordcount/__tests__/wordcount.test.ts` 中验证字数统计逻辑和别名解析：

```typescript
// src/commands/wordcount/__tests__/wordcount.test.ts
import { describe, it, expect } from 'vitest'
import { findCommand } from '../../commands.js'
import wordcount from '../index.js'

describe('wordcount command', () => {
  it('should be findable by name', () => {
    // Verify findCommand() can locate it by primary name
    const found = findCommand('wordcount', [wordcount])
    expect(found).toBeDefined()
    expect(found?.name).toBe('wordcount')
  })

  it('should be findable by alias wc', () => {
    // Verify the /wc alias works
    const found = findCommand('wc', [wordcount])
    expect(found).toBeDefined()
  })

  it('should support non-interactive mode', () => {
    // Ensure the command can run in -p batch mode
    expect(wordcount.supportsNonInteractive).toBe(true)
  })
})
```

### 常见坑点

**循环依赖**：`commands.ts` 已经被很多模块导入，如果你的命令实现文件再导入 `commands.ts`，就会形成循环依赖。确保命令的 `index.ts` 只导入 `types/command.ts` 等类型文件，实现文件只导入工具函数，不导入命令注册表本身。

**memoize 缓存**：`COMMANDS()` 是 memoize 的，修改后需要重启进程才能看到新命令。开发时如果不确定命令是否注册成功，可以临时在 `loadAllCommands` 里加 `console.log` 确认。

**懒加载路径**：`load: () => import('./wordcount.js')` 中的路径是相对于编译后的 `.js` 文件的，而不是 `.ts` 源文件。确保 TypeScript 编译配置能正确解析这个路径，特别是使用 ESM 模块时扩展名必须写 `.js`（即使源文件是 `.ts`）。

---

## 本章要点回顾

命令系统是 Claude Code 交互层的骨架，掌握它需要理解几个层次的关系。

类型层：`Command = CommandBase & (PromptCommand | LocalCommand | LocalJSXCommand)` 这个联合类型是一切的起点。PromptCommand 把输入转化为给模型的消息，LocalCommand 在本地执行函数并阻断 API 调用，LocalJSXCommand 渲染终端 UI。三种类型共享 CommandBase 的元数据字段，但执行路径完全不同。

注册层：`COMMANDS` 用 `memoize` 包裹工厂函数，解决了模块初始化时配置未就绪的问题，同时避免重复计算。条件注册用"扩展空数组"的模式保持代码简洁。

发现层：`loadAllCommands` 三路并行加载（Skills + 插件 + 内置），结果再经 `getCommands` 用 `meetsAvailabilityRequirement` 和 `isCommandEnabled` 双重过滤，产出当前用户实际可用的命令列表。

执行层：`processUserInput` 的 7 步路由把图像处理、安全检查、模式判断、命令分发组织在一条串行管道里，`shouldQuery` 标志位是本地执行和模型调用的分界线。

查找层：`findCommand` 按 `name → userFacingName → aliases` 的优先级线性查找，支持别名透明替换。

新增命令只需两步：在独立目录创建命令定义和实现文件，然后导入并追加到 `COMMANDS` 数组。懒加载模式保证了扩展性不会影响启动性能；`satisfies Command` 类型约束保证了元数据的完整性；`supportsNonInteractive` 字段让你明确声明命令在批处理模式下的行为。


<!-- file: 第09章-QueryEngine与SDK接口.md -->

# 第9章 — QueryEngine 与 SDK 接口

## 学习目标

读完本章，你应该能够：

1. 理解 QueryEngine 在 headless（无头）模式下扮演的角色，以及为什么需要它而不是直接调用 `query()`
2. 逐字段读懂 QueryEngineConfig 的所有参数，包括哪些是核心必填项、哪些是调优旋钮
3. 追踪 `submitMessage()` 的完整执行路径，从原始字符串输入到最终 SDKResultMessage 输出
4. 区分 SDKMessage 的各个变体，理解每种消息在协议中的语义
5. 写出一段可以运行的程序化调用代码，并处理流式 SDKMessage 输出
6. 解释 headless 模式与 interactive 模式在消息处理上的本质差异

---

Claude Code 既是一个交互式命令行工具，也是一个可嵌入应用的编程库。这两种用法共享相同的核心逻辑，但需要一个"会话管理层"把内部状态、系统提示组装、消息持久化、权限追踪等职责都封装起来，让外部调用者只需关心"发一条消息、收一批结果"。QueryEngine（查询引擎）就是这个会话管理层。

理解 QueryEngine，是理解 Claude Code 作为 SDK 被其他工具集成时的完整视角。

---

## 9.1 QueryEngine 的定位：为什么需要它

在第5章里，我们详细研究了 `query()` 函数——它是 agentic loop（智能体循环）的核心，负责驱动多轮 API 调用、工具执行、上下文压缩。但 `query()` 本身是无状态的：它接收一批消息和配置，产出一批消息，仅此而已。两次调用之间，谁来持有对话历史？谁来累计 token 用量？谁来追踪哪些工具调用被用户拒绝了权限？

这些问题在交互式（interactive）模式下由 REPL 的全局状态管理器负责。但当 Claude Code 以 SDK 形式被调用时，没有 REPL，没有 Ink 渲染循环，调用者只想做一件事：给一个 prompt，拿回结果。QueryEngine 就是专为这种场景设计的。

它的职责可以概括为四点：

第一，跨轮持久化对话历史。`mutableMessages` 数组在多次 `submitMessage()` 调用之间保持存在，每次调用追加新消息。这是"会话"的基础。

第二，封装系统提示的组装逻辑。每次调用都需要重新拼接系统提示——默认提示、用户自定义提示、内存注入（memory mechanics prompt）、追加提示——这些逻辑统一在 `submitMessage()` 内部处理，调用者不必关心。

第三，追踪权限拒绝记录。QueryEngine 通过包装 `canUseTool()` 函数，在每次工具调用被拒绝时把拒绝原因记入 `permissionDenials` 数组，最终附在 SDKResultMessage 里返回给调用者。

第四，将内部 `Message` 流映射为 SDKMessage 协议。`query()` 产出的是内部类型的消息流，调用者看到的必须是稳定的、可序列化的 SDK 协议类型。这个翻译工作也由 `submitMessage()` 承担。

一句话总结：QueryEngine 是 `query()` 的有状态包装，专为 headless 编程使用场景设计。

---

## 9.2 QueryEngineConfig：配置参数全解

QueryEngineConfig 是 QueryEngine 构造函数的唯一参数。它有将近三十个字段，初看很吓人，但按职责分组之后就清晰多了。

### 运行环境

`cwd` 是工作目录，告诉引擎文件操作的根路径。`tools` 是可用工具列表，`commands` 是斜杠命令列表，`mcpClients` 是已连接的 MCP 服务器，`agents` 是可调度的子 agent 定义。这五个字段共同描述了"引擎可以调动哪些能力"。

### 权限与状态

`canUseTool` 是一个回调函数，引擎在执行每个工具调用前都会先问一遍它，判断是否允许执行。`getAppState` 和 `setAppState` 是读写应用全局状态的接口，斜杠命令在执行时可能需要修改状态（比如 `/clear` 需要清空消息历史）。

### 消息与系统提示

`initialMessages` 允许调用者传入一段对话历史来初始化引擎，常用于 resume（恢复上次会话）场景。`customSystemPrompt` 会完全替换默认系统提示，`appendSystemPrompt` 则在默认提示末尾追加内容，两者互斥（customSystemPrompt 优先级更高）。

### 模型控制

`userSpecifiedModel` 指定主模型，`fallbackModel` 是主模型不可用时的备选，`thinkingConfig` 控制扩展思考（extended thinking）的参数。

### 运行约束

`maxTurns` 限制单次 `submitMessage()` 内的最大循环轮数（默认不限）。`maxBudgetUsd` 和 `taskBudget` 是预算约束，前者以美元计，后者以 token 计，任一超出都会提前终止循环。

### 结构化输出

`jsonSchema` 是结构化输出模式（structured output）的 JSON Schema，设置后引擎会强制模型按 schema 格式返回内容。

### 调试与控制流

`verbose` 打开详细日志，`replayUserMessages` 控制是否把历史用户消息重新注入到序列。`abortController` 让外部可以随时取消正在进行的请求。`setSDKStatus` 是一个回调，引擎在关键状态变更时会调用它通知外部。

### 文件与缓存

`readFileCache` 是文件内容的去重缓存，多个工具对同一文件的读取操作不会重复读磁盘。`snipReplay` 是一个高级钩子，允许外部介入"replay 剪裁"逻辑。

```typescript
// A typical QueryEngineConfig for a programmatic assistant
const config: QueryEngineConfig = {
  cwd: process.cwd(),
  tools: getDefaultTools(),
  commands: getDefaultCommands(),
  mcpClients: [],
  agents: [],
  canUseTool: async () => ({ behavior: 'allow' }),  // allow all tools
  getAppState: () => appState,
  setAppState: (f) => { appState = f(appState) },
  readFileCache: new Map(),
  customSystemPrompt: 'You are a specialized code reviewer.',
  maxTurns: 10,
  verbose: false,
}
```

---

## 9.3 类结构与私有状态

QueryEngine 的类体非常精简，构造函数只是把 config 的各个字段分发到对应的私有成员上，没有任何异步初始化逻辑——这是刻意的设计，引擎在构造时不做任何 IO，第一次调用 `submitMessage()` 时才真正启动。

```typescript
export class QueryEngine {
  private config: QueryEngineConfig
  private mutableMessages: Message[]          // conversation history, persists across calls
  private abortController: AbortController
  private permissionDenials: SDKPermissionDenial[]  // accumulated across all turns
  private totalUsage: NonNullableUsage        // cumulative token usage
  private hasHandledOrphanedPermission = false
  private readFileState: FileStateCache       // deduplication cache for file reads
  private discoveredSkillNames = new Set<string>()
  private loadedNestedMemoryPaths = new Set<string>()

  constructor(config: QueryEngineConfig) {
    this.config = config
    this.mutableMessages = config.initialMessages ?? []
    this.abortController = config.abortController ?? createAbortController()
    this.permissionDenials = []
    this.readFileState = config.readFileCache
    this.totalUsage = EMPTY_USAGE
  }
}
```

几个私有字段值得特别关注。

`mutableMessages` 是引擎的"记忆"。它不仅保存 assistant 的回复，也保存 user 消息和工具结果，完整还原了对话的 interleaving 格式。每次 `submitMessage()` 会把新产生的消息追加到这个数组，而不是替换它。

`permissionDenials` 记录的是每次工具调用被 `canUseTool` 拒绝的信息，包括工具名、tool_use_id 和输入参数。这对审计和调试非常有价值，调用者可以从最终的 SDKResultMessage 里读取这份清单。

`totalUsage` 跟踪整个会话的累计 token 消耗（不只是最后一次调用），让调用者可以在会话结束后统一核算成本。

`discoveredSkillNames` 和 `loadedNestedMemoryPaths` 是两个去重 Set，防止同一条 Skill 或同一个嵌套 CLAUDE.md 在单次 session 里被重复加载。

---

## 9.4 submitMessage()：完整执行流程

`submitMessage()` 是 QueryEngine 唯一的核心公共方法。它是一个 async generator（异步生成器），逐条 yield SDKMessage，而不是等全部完成后一次性返回。这种设计让调用者可以实时处理流式输出，比如把 assistant 的 token 流式显示到屏幕上，而不是等模型停止生成才开始渲染。

完整执行流程如下图所示：

```mermaid
sequenceDiagram
    participant Caller as 调用者
    participant QE as QueryEngine.submitMessage()
    participant PUI as processUserInput()
    participant TR as Transcript(持久化)
    participant Q as query()
    participant API as Anthropic API

    Caller->>QE: submitMessage(prompt)

    Note over QE: 准备阶段
    QE->>QE: discoveredSkillNames.clear()
    QE->>QE: 包装 canUseTool（追踪权限拒绝）
    QE->>QE: fetchSystemPromptParts() 组装系统提示
    QE->>QE: 构建 processUserInputContext

    Note over QE: 用户输入处理
    QE->>PUI: processUserInput(prompt, 'sdk')
    PUI-->>QE: { messages, shouldQuery, model, resultText }
    QE->>QE: mutableMessages.push(...messagesFromUserInput)

    Note over QE: 持久化
    QE->>TR: recordTranscript(mutableMessages)

    Note over QE: systemInit 消息
    QE-->>Caller: yield SDKSystemInitMessage

    alt slash command（shouldQuery = false）
        QE-->>Caller: yield SDKAssistantMessage (command output)
        QE-->>Caller: yield SDKResultMessage (success)
    else normal query（shouldQuery = true）
        Note over QE: query() 循环
        loop 每个内部消息
            QE->>Q: for await message of query(...)
            Q->>API: API call (streaming)
            API-->>Q: stream chunks
            Q-->>QE: assistant message / tool results
            QE-->>Caller: yield SDKAssistantMessage / SDKUserMessage
            opt includePartialMessages
                QE-->>Caller: yield SDKInternalMessage (progress)
            end
        end
        QE->>QE: 累加 totalUsage
        QE-->>Caller: yield SDKResultMessage (final)
    end
```

### 9.4.1 准备阶段：canUseTool 包装 + 系统提示组装

`submitMessage()` 进入后的第一件事是清空 `discoveredSkillNames`，把上一轮发现的 skill 名单清零，让本轮重新扫描。

接下来是包装 `canUseTool`。原始的 `canUseTool` 来自 config，是调用者提供的权限决策函数。QueryEngine 在其外面套一层，每当决策结果不是 `'allow'` 时，就把该次拒绝记录到 `this.permissionDenials`。这个包装是纯透明的——原始函数的返回值原封不动传回去，调用链不受影响。

```typescript
// Wrapping canUseTool to track permission denials without changing its behavior
const wrappedCanUseTool: CanUseToolFn = async (tool_name, tool_use_id, tool_input) => {
  const result = await canUseTool(tool_name, tool_use_id, tool_input)
  if (result.behavior !== 'allow') {
    this.permissionDenials.push({ tool_name, tool_use_id, tool_input })
  }
  return result
}
```

系统提示的组装分三层。首先调用 `fetchSystemPromptParts()` 拿到默认系统提示（defaultSystemPrompt）、用户上下文（userContext）和系统上下文（systemContext）。然后检查是否有 memory mechanics prompt 需要注入（当使用 `CLAUDE_COWORK_MEMORY_PATH_OVERRIDE` 时）。最后用 `asSystemPrompt()` 把这三层合并成一个符合 API 格式的 system 字段。

```typescript
// Three-layer system prompt assembly
const systemPrompt = asSystemPrompt([
  ...(customPrompt ? [customPrompt] : defaultSystemPrompt),
  ...(memoryMechanicsPrompt ? [memoryMechanicsPrompt] : []),
  ...(appendSystemPrompt ? [appendSystemPrompt] : []),
])
```

注意 `customPrompt` 和 `defaultSystemPrompt` 是互斥的：有自定义提示词时整个默认层被替换，而 `appendSystemPrompt` 始终追加在末尾，无论前面用的是哪一层。

### 9.4.2 用户输入处理

系统提示就绪后，引擎构建 `processUserInputContext`，其中有一个关键字段：`isNonInteractiveSession: true`。这个布尔值在内部多处被检查，它告诉下游"我们不在交互式 REPL 里"，从而跳过那些只在终端界面才有意义的行为（比如提示用户按 Enter 确认）。

然后调用 `processUserInput()`，传入 `querySource: 'sdk'` 标记。这个调用有两种可能的结果：

一是输入被识别为斜杠命令（shouldQuery = false）。命令在本地处理完毕，`resultText` 包含了命令的输出文本，不需要调用 API。

二是输入是普通 prompt（shouldQuery = true）。`messages` 包含了格式化后的用户消息，准备送入 `query()` 循环。

无论哪种结果，新产生的消息都会被 `push` 进 `this.mutableMessages`，维护历史的连贯性。

### 9.4.3 持久化与 systemInit 消息

用户消息入栈后，立即触发 transcript（会话记录）的持久化写入。这个写入是在 API 响应到来之前完成的，这意味着即使进程在 API 调用期间被意外终止，用户发出的 prompt 也已经安全地落盘，下次可以从断点恢复。

```typescript
// Persist user message before making API call — enables crash recovery
if (persistSession && messagesFromUserInput.length > 0) {
  await recordTranscript([...this.mutableMessages])
}
```

紧接着 yield 第一条 SDKMessage：SDKSystemInitMessage（类型为 `'system'`，子类型为 `'init'`）。这是 SDK 协议的"握手消息"，携带了本次会话的元数据：可用工具列表、MCP 服务器、主模型名称、权限模式、命令列表、skills、plugins 等。调用者可以用这条消息初始化 UI 状态（比如显示"正在使用 claude-3-7-sonnet-20250219"）。

### 9.4.4 slash command 短路路径

当 `shouldQuery` 为 false 时，引擎进入一条简短的"短路路径"。命令的执行结果（`resultText`）会被包装成 SDKAssistantMessage 或 SDKUserMessageReplay yield 出去，紧接着 yield 一条 `subtype: 'success'` 的 SDKResultMessage，然后函数返回。整个过程不触发任何网络请求，延迟极低。

这对于 `ask()` 这样的程序化接口非常重要：调用者不需要区分"这次会不会调用 API"，所有调用都遵循同样的 SDKMessage 协议，结果消费代码不需要任何条件分支。

### 9.4.5 query() 循环与 SDKMessage 映射

正常查询路径进入 `query()` 的 async generator 消费循环。这是整个 `submitMessage()` 里最耗时的部分，也是 yield 最多消息的地方。

`query()` 内部产出的是 Claude Code 的内部消息类型，包括流式的 assistant token 块、工具调用、工具结果、压缩边界等。`submitMessage()` 在 `for await` 循环里对每一条内部消息进行映射转换：

assistant 消息（包含文本块和工具调用）映射为 SDKAssistantMessage。user 消息（主要是工具执行结果）映射为 SDKUserMessage。当 `includePartialMessages` 为 true 时，还会在流式 token 到来时产出 SDKInternalMessage，让调用者能实现流式渲染。compact_boundary 事件产出 SDKCompactBoundaryMessage，告知调用者上下文发生了压缩。

每轮循环还会把当前轮的 token 用量累加到 `this.totalUsage`，让最终账单准确。

### 9.4.6 最终 SDKResultMessage

循环结束后，`submitMessage()` yield 最后一条消息：SDKResultMessage。这是整个会话的"收据"，携带的信息极为丰富：

```typescript
// The final SDKResultMessage — a complete receipt of the session
yield {
  type: 'result',
  subtype: 'success',       // or 'error_max_turns' / 'error_during_execution'
  is_error: false,
  duration_ms: Date.now() - startTime,
  duration_api_ms: getTotalAPIDuration(),
  num_turns: totalTurns,
  result: resultText ?? '',  // the final text result, if any
  stop_reason: lastStopReason,
  session_id: getSessionId(),
  total_cost_usd: getTotalCost(),
  usage: this.totalUsage,
  modelUsage: getModelUsage(),
  permission_denials: this.permissionDenials,
}
```

`subtype` 有三个可能值：`'success'` 表示正常完成，`'error_max_turns'` 表示因轮数超限而终止，`'error_during_execution'` 表示执行过程中遇到无法恢复的错误。

---

## 9.5 SDKMessage 类型变体

SDKMessage 是一个联合类型，每个变体的 `type` 字段是区分符。下表列出了所有变体及其用途：

| 类型（type） | 子类型（subtype） | 产生时机 | 携带的关键信息 |
|-------------|-----------------|---------|--------------|
| `system` | `init` | submitMessage() 开始时，第一条消息 | 工具列表、MCP 服务器、模型名称、权限模式 |
| `assistant` | — | 每次模型产出内容 | content blocks（文本、工具调用） |
| `user` | — | 工具执行结果返回时 | 工具调用结果的 content blocks |
| `result` | `success` | 正常完成时，最后一条消息 | 耗时、成本、token 用量、权限拒绝记录 |
| `result` | `error_max_turns` | 超过 maxTurns 时 | 同上，is_error: true |
| `result` | `error_during_execution` | 执行过程中遇到错误时 | 同上，is_error: true，result 包含错误信息 |
| `internal` | `progress` | 流式 token 到来时（需 includePartialMessages） | 部分文本内容，供流式渲染使用 |
| `compact_boundary` | — | 上下文发生压缩时 | 压缩前后的消息数量 |

调用者在消费 SDKMessage 流时，通常只关心三种消息：`system.init`（初始化 UI）、`assistant`（显示模型回复）、`result`（完成清理和计费）。其余消息可以按需处理。

---

## 9.6 程序化使用示例

下面是一个完整的程序化使用示例，展示如何用 QueryEngine 构建一个简单的代码审查助手。

```typescript
import { QueryEngine } from './QueryEngine.js'
import { query } from './entrypoints/agentSdkTypes.js'
import type { SDKMessage } from './entrypoints/agentSdkTypes.js'

// Initialize application state (simplified)
let appState = {
  permissionMode: 'default' as const,
  customApiKeyStatus: null,
}

async function runCodeReview(filePath: string): Promise<string> {
  // Create a QueryEngine instance for this session
  const engine = new QueryEngine({
    cwd: process.cwd(),
    tools: getDefaultTools(),
    commands: [],
    mcpClients: [],
    agents: [],
    canUseTool: async () => ({ behavior: 'allow' }),
    getAppState: () => appState,
    setAppState: (f) => { appState = f(appState) },
    readFileCache: new Map(),
    appendSystemPrompt: 'Focus on security issues and code quality. Be concise.',
    maxTurns: 5,
    verbose: false,
  })

  const prompt = `Please review the file ${filePath} and identify the top 3 issues.`
  let finalResult = ''

  // Consume the SDKMessage stream
  for await (const message of engine.submitMessage(prompt)) {
    finalResult = handleMessage(message, finalResult)

    // Stop early if this is the final result
    if (message.type === 'result') {
      break
    }
  }

  return finalResult
}

function handleMessage(message: SDKMessage, currentResult: string): string {
  switch (message.type) {
    case 'system':
      // Session initialized — could display model name in UI
      console.log(`[SDK] Session started with model: ${message.model}`)
      return currentResult

    case 'assistant':
      // Stream assistant content blocks to console
      for (const block of message.message.content) {
        if (block.type === 'text') {
          process.stdout.write(block.text)
        }
      }
      return currentResult

    case 'result':
      // Log cost and return final text
      console.log(`\n[SDK] Cost: $${message.total_cost_usd?.toFixed(4)}`)
      console.log(`[SDK] Turns: ${message.num_turns}`)
      if (message.permission_denials.length > 0) {
        console.warn(`[SDK] Denied tools: ${message.permission_denials.map(d => d.tool_name).join(', ')}`)
      }
      return message.result

    default:
      return currentResult
  }
}
```

如果需要多轮对话（比如实现一个聊天界面），只需复用同一个 `engine` 实例，多次调用 `submitMessage()`。每次调用都会延续上一次的对话历史：

```typescript
// Multi-turn conversation using the same engine instance
async function chat(engine: QueryEngine, turns: string[]): Promise<void> {
  for (const userMessage of turns) {
    console.log(`\nUser: ${userMessage}`)
    console.log('Assistant: ')

    for await (const message of engine.submitMessage(userMessage)) {
      if (message.type === 'assistant') {
        for (const block of message.message.content) {
          if (block.type === 'text') {
            process.stdout.write(block.text)
          }
        }
      }
    }

    console.log()  // newline after each assistant response
  }
}
```

如果想要流式输出并且在用户取消时立即停止，可以传入 `abortController`：

```typescript
const controller = new AbortController()

// Cancel on Ctrl+C
process.on('SIGINT', () => {
  controller.abort()
})

const engine = new QueryEngine({
  // ... other config
  abortController: controller,
})
```

---

## 9.7 SDK 公共类型面：agentSdkTypes.ts

`src/entrypoints/agentSdkTypes.ts` 是整个 SDK 的公共入口。它的设计遵循"单一导入点"原则——不管你想用哪个 SDK 类型或函数，都从这一个文件导入即可，不需要了解内部的模块分布。

这个文件的内容是纯粹的 re-export（重新导出），背后汇聚了四个子模块：

`sdk/coreTypes.ts` 包含可序列化的核心类型。所谓"可序列化"，是指这些类型只包含 JSON 兼容的数据，不含函数、Promise 或循环引用，可以安全地用 `JSON.stringify()` 序列化后传输。SDKMessage 的所有变体、HOOK_EVENTS 常量数组、EXIT_REASONS 常量数组都在这里。

`sdk/runtimeTypes.js` 包含非序列化的运行时类型，包括回调函数类型（如 `CanUseToolFn`）、Options 接口（如 `QueryOptions`）、`Query` 接口（程序化调用的核心接口）。

`sdk/settingsTypes.generated.js` 导出 `Settings` 类型，这是自动生成的文件，来源于 JSON Schema 定义。

`sdk/toolTypes.js` 包含工具相关的类型定义。

除了类型，`agentSdkTypes.ts` 还直接导出几个函数：

`tool()` 函数用于定义 MCP 工具，签名是 `tool(name, description, inputSchema, handler, extras?)`，返回一个 `SdkMcpToolDefinition`。

`createSdkMcpServer()` 创建一个 MCP 服务器实例，可以在程序中嵌入一个完整的 MCP 服务器。

`query()` 是程序化调用的主入口，适合不需要状态管理的单次调用场景（比如批处理脚本，每次调用都是独立的）。与 QueryEngine 的区别在于它是无状态的：调用者需要自己管理 messages 数组。

`AbortError` 是一个专门的错误类，当调用者取消请求时，SDK 抛出这个类型的错误，方便调用者区分"正常完成"和"被取消"。

HOOK_EVENTS 和 EXIT_REASONS 是两个 `as const` 数组，分别列出了所有钩子事件名称和退出原因代码：

```typescript
// All hook event types — Claude Code fires these at lifecycle boundaries
export const HOOK_EVENTS = [
  'PreToolUse', 'PostToolUse', 'PostToolUseFailure', 'Notification',
  'UserPromptSubmit', 'SessionStart', 'SessionEnd', 'Stop', 'StopFailure',
  'SubagentStart', 'SubagentStop', 'PreCompact', 'PostCompact',
  'PermissionRequest', 'PermissionDenied', 'Setup',
  'TeammateIdle', 'TaskCreated', 'TaskCompleted',
  'Elicitation', 'ElicitationResult', 'ConfigChange',
  'WorktreeCreate', 'WorktreeRemove', 'InstructionsLoaded',
  'CwdChanged', 'FileChanged',
] as const

// Reasons why an interactive session might end
export const EXIT_REASONS = [
  'clear', 'resume', 'logout', 'prompt_input_exit', 'other', 'bypass_permissions_disabled',
] as const
```

这两个数组的 `as const` 修饰符让 TypeScript 把它们推导为字面量联合类型，这样所有使用钩子名称的地方都能得到类型检查，错拼钩子名会在编译期报错而不是运行时静默失败。

---

## 9.8 Headless vs Interactive：关键差异

理解 QueryEngine 还需要理解它与交互式模式的区别。这两种模式共享同样的 `query()` 核心，但在多个关键环节走不同的路径。

**isNonInteractiveSession 标志**

这是最核心的区别标志。在 QueryEngine 构建的 `processUserInputContext` 里，`isNonInteractiveSession` 被硬设为 `true`。这个标志在代码库里有数十处检查点，任何"只对终端用户有意义"的行为都会在这里被跳过：询问用户确认、等待终端输入、渲染 Ink 组件等。

**消息的双重输出**

在交互式模式下，模型回复通过 Ink 的 React 组件树渲染到终端，流式 token 会实时出现在屏幕上。QueryEngine 则把所有输出通过 async generator 的 yield 传给调用者，由调用者决定如何展示。这是"控制反转"：UI 渲染的控制权从框架内部移交给了调用者。

**会话状态的归属**

交互式模式下，会话状态（消息历史、token 统计等）保存在 REPL 的全局状态管理器里，所有 UI 组件都可以订阅这个状态。QueryEngine 模式下，这些状态完全封装在 `QueryEngine` 实例内部，外部只能通过 SDKResultMessage 里的汇总数据了解情况。这个封装使得 QueryEngine 实例可以安全地被垃圾回收——销毁实例就是清理状态，不存在全局副作用。

**权限处理**

交互式模式下，当工具调用需要用户确认时，系统会在终端显示一个确认提示，等待用户按 Y/N。headless 模式下没有终端交互，权限决策完全由调用者提供的 `canUseTool` 函数决定。如果调用者想在 headless 模式下实现"逐次确认"，需要在 `canUseTool` 内部自行实现（比如通过 WebSocket 把确认请求发给前端界面）。

**Elicitation（信息征询）**

这是一个稍微少见但值得提及的机制。当工具执行需要从用户获取额外信息时（比如一个需要账号密码的部署工具），它可以触发 elicitation 请求。交互式模式会在终端弹出输入框，headless 模式则通过 config 里的 `handleElicitation` 回调把请求转发给调用者处理。这个机制使 headless 模式也能实现"双向通信"，而不仅仅是单向的 prompt → response。

---

## 本章要点回顾

QueryEngine 的存在解答了一个架构问题：`query()` 提供了无状态的 agentic loop，但实际使用需要会话管理、权限追踪、系统提示组装等有状态的能力。QueryEngine 是这两者之间的桥接层。

`submitMessage()` 是一个十步流程的 async generator。它的核心设计决策是：无论输入是 slash command 还是普通 prompt，调用者看到的都是统一的 SDKMessage 流，不需要区分内部处理路径。

SDKMessage 协议有八种变体，其中最重要的三种是 `system.init`（会话开始）、`assistant`（模型回复）、`result`（会话结束，附带完整账单）。

`agentSdkTypes.ts` 是 SDK 的单一导入点，背后汇聚了四个子模块：coreTypes（可序列化类型）、runtimeTypes（运行时接口）、settingsTypes（设置类型）、toolTypes（工具类型）。

headless 模式与 interactive 模式的根本区别不在于功能，而在于控制权的归属：UI 渲染、权限确认、信息征询，这三件事在 headless 模式下都反转给了调用者，通过回调函数和 async generator 实现。


<!-- file: 第10章-自研终端UI框架Ink.md -->

# 第 10 章：自研终端 UI 框架（Ink）

## 本章导读

读完本章，你应该能够：

1. 解释 Anthropic 为什么要 fork 并深度改造 Ink，而不是直接使用 npm 上的 `ink` 包，以及这个决策背后的工程权衡
2. 理解 React Reconciler 的宿主环境（host environment）模型，并能说清楚 `createInstance`、`commitUpdate` 等核心 host config 函数在终端渲染中的作用
3. 追踪一次 React 状态变更从 `setState()` 到终端字符输出的完整渲染管线
4. 解释 Yoga WASM 布局引擎如何把 CSS Flexbox 语义翻译成终端字符坐标
5. 理解终端原始模式（raw mode）与普通模式的区别，以及键盘、鼠标事件如何从字节流解析成结构化事件
6. 解释焦点管理、虚拟滚动、文本换行三个"终端特有问题"的解决方案
7. 识别 Box、Text 这两个组件原语与浏览器 DOM 节点类比中的对应关系

---

理解 Claude Code 的 UI 层，首先需要把一个常见误解放到一边：`src/ink/` 里的代码不是 npm 上那个 5000 star 的 `ink` 包。它是 Anthropic 完整 fork 之后彻底改造过的版本，保留了"用 React 渲染终端"这个核心理念，但在渲染管线、布局引擎、I/O 处理三个方向上做了大量针对生产级 CLI 的定制工作。

这一章我们要做的，是把这个"终端版 React DOM"从里到外拆开来看。

---

## 10.1 为什么要 Fork？

表面上的答案很简单：官方 `ink` 包无法满足需求。但"无法满足"的具体含义值得细说，因为它揭示了一个生产级 CLI 工具与一个周末项目在需求上的根本差异。

### 性能瓶颈

原版 `ink` 的渲染策略是全屏刷新：每次状态变更，清空整个终端然后重新输出。这在消息数量少的时候没问题，但 Claude Code 的对话列表可以增长到几十甚至上百条消息，每条消息又可能包含多行代码块。全屏刷新意味着每次用户输入一个字符，终端就要闪烁一次，整个屏幕的内容都在重绘，这在视觉上令人难以接受。

自研版本实现了差量渲染（incremental rendering）：只重绘发生变化的行。这要求渲染器维护一份"上一帧的输出"，并在生成新帧时做行级 diff，只向 stdout 发送实际变更的 ANSI 序列。这个优化看起来不起眼，但对于一个实时流式输出模型 token 的 CLI 来说，差量渲染是不闪烁的前提。

### 布局引擎的掌控力

原版 `ink` 使用 `yoga-layout-prebuilt`（一个预编译的 Yoga native addon）。这个包有两个问题：一是 native addon 需要在目标平台上重新编译，与 Bun 的兼容性不稳定；二是它的版本跟随原版 `ink` 的发布节奏，无法单独升级。

自研版本直接集成了 `yoga-layout` 的 WASM 变体（`yoga-wasm-web`），在 JavaScript 层直接运行 WebAssembly 字节码，完全绕开 native addon 问题。更重要的是，对布局引擎的深度集成让自研版本能够做一些原版做不到的事情——比如在布局计算完成之后、渲染输出之前，插入自定义的后处理逻辑（虚拟滚动的核心就在这里）。

### 终端 I/O 的精细控制

原版 `ink` 的输入处理相对简单，只覆盖了常见的键盘事件。Claude Code 需要更细粒度的控制：括号粘贴模式（bracketed paste mode）用于区分用户手动输入和粘贴大块文本；鼠标事件用于支持点击和滚动；原始字节流的精确解析用于处理各种终端模拟器（iTerm2、Windows Terminal、tmux）之间的兼容性差异。这些需求超出了原版 `ink` 的设计范围。

### 一句话总结

fork 的根本原因是：原版 `ink` 是一个演示"React 可以渲染终端"的优雅原型，而 Claude Code 需要一个能在生产环境中稳定运行、性能可预期、可以被深度定制的工程基础设施。两者的目标读者不同，技术取舍自然不同。

---

## 10.2 React Reconciler：宿主环境是什么

在进入具体实现之前，需要建立一个基础概念：React 的架构是分层的。

大多数开发者接触的是 `react-dom`，这是 React 针对浏览器 DOM 的宿主环境（host environment）实现。`react-native` 是针对 iOS 和 Android 原生 UI 的宿主环境。它们共享同一个 `react-reconciler` 内核（调和器），区别只在于"当 React 决定要创建一个节点时，宿主环境如何响应"。

`react-reconciler` 包暴露了一个工厂函数，接受一个叫做 host config（宿主配置）的对象作为参数。这个对象定义了 React 调和器与宿主环境之间的完整接口契约：

```typescript
// Simplified view of what a host config looks like
const hostConfig = {
  // Create a host node when React processes <Box> or <Text>
  createInstance(type, props, rootContainer, hostContext, internalHandle) { ... },
  // Create a text node for literal strings in JSX
  createTextInstance(text, rootContainer, hostContext, internalHandle) { ... },
  // Append child to parent during initial mount
  appendChild(parentInstance, child) { ... },
  // Insert child before a reference node (used for reordering)
  insertBefore(parentInstance, child, beforeChild) { ... },
  // Remove child when component unmounts
  removeChild(parentInstance, child) { ... },
  // Called before committing updates to calculate changed props
  prepareUpdate(instance, type, oldProps, newProps) { ... },
  // Apply the pre-calculated update to the host node
  commitUpdate(instance, updatePayload, type, oldProps, newProps) { ... },
  // Signal that the renderer works with mutable nodes (not persistent/immutable)
  supportsMutation: true,
  // ... dozens of other lifecycle hooks
}

const reconciler = ReactReconciler(hostConfig)
```

当你写 `<Box flexDirection="column">` 时，React 最终会调用 `createInstance('ink-box', { flexDirection: 'column' }, ...)` ——这里的"ink-box"不是 HTML 标签，而是 Ink 自定义的宿主类型字符串。调和器不关心宿主类型是什么，它只负责决定"什么时候创建"，而"怎么创建"完全由 host config 定义。

这个分层设计的好处在于：React 的 fiber 调度、批量更新、并发特性（如 `startTransition`、Suspense）全部可以被复用，宿主环境只需要实现与底层平台交互的那一薄层逻辑。

### InkNode：终端节点的数据结构

在浏览器 DOM 里，节点是 `HTMLElement` 对象，有 `style`、`className` 等属性。在 Ink 的宿主环境里，节点是 `InkNode`（内部也叫 `DOMElement`），它的结构大致如下：

```typescript
// Conceptual structure of a terminal host node
interface InkNode {
  nodeName: 'ink-box' | 'ink-text' | '#text'  // type of the node
  attributes: Record<string, unknown>           // props from JSX (flexDirection, color, etc.)
  childNodes: Array<InkNode>                    // tree structure
  parentNode: InkNode | null

  // Yoga layout node — one per InkNode, linked to the layout engine
  yogaNode?: Yoga.Node

  // Computed layout result (filled after yogaNode.calculateLayout())
  style?: {
    left?: number     // x offset in character cells
    top?: number      // y offset in character cells
    width?: number    // width in character cells
    height?: number   // height in character cells
  }

  // For text nodes: the actual string content
  nodeValue?: string
}
```

注意 `yogaNode` 字段——每一个 `InkNode` 都与一个 Yoga 布局节点一一对应。当 `createInstance` 被调用时，不仅要创建 `InkNode` 对象，还要立即调用 Yoga API 创建一个对应的 `yogaNode` 并挂到节点上。当 `appendChild` 被调用时，除了在 `InkNode` 树中建立父子关系，还要在 `yogaNode` 树中同步建立对应的父子关系。两棵树始终保持结构同步，这是布局计算能够正确进行的前提。

```typescript
// Illustrative implementation of createInstance
function createInstance(type: string, props: Record<string, unknown>): InkNode {
  // Create the logical node
  const node: InkNode = {
    nodeName: type as InkNode['nodeName'],
    attributes: {},
    childNodes: [],
    parentNode: null,
  }

  // Create the corresponding Yoga layout node immediately
  node.yogaNode = Yoga.Node.create()

  // Apply initial props (flex direction, padding, etc.) to the Yoga node
  applyPropsToYogaNode(node.yogaNode, props)

  // Store props on the node for later diffing
  node.attributes = props

  return node
}
```

### commitUpdate 与 prepareUpdate 的分工

React 的提交阶段（commit phase）分为"准备"和"应用"两步，对应 host config 里的 `prepareUpdate` 和 `commitUpdate`。这个分离设计有其用意。

`prepareUpdate` 在渲染阶段（render phase）被调用，此时 React 还没有真正更新 DOM。它的职责是"计算出一个最小的差异集合"（update payload），而不是立即应用变更。这个函数应该是纯函数，不产生副作用。

```typescript
// Calculate the minimal diff between old and new props
function prepareUpdate(
  instance: InkNode,
  type: string,
  oldProps: Record<string, unknown>,
  newProps: Record<string, unknown>
): UpdatePayload | null {
  const changedProps: Record<string, unknown> = {}
  let hasChanges = false

  for (const key of Object.keys(newProps)) {
    if (oldProps[key] !== newProps[key]) {
      changedProps[key] = newProps[key]
      hasChanges = true
    }
  }

  // Return null means "no update needed" — React will skip commitUpdate
  return hasChanges ? changedProps : null
}
```

`commitUpdate` 则在提交阶段（commit phase）被调用，此时 React 已经确定了要做哪些变更，`updatePayload` 就是 `prepareUpdate` 返回的那个差异集合。这个函数做实际的状态变更，包括更新 `InkNode` 的 `attributes` 并同步更新对应的 `yogaNode`：

```typescript
// Apply the pre-calculated diff to the host node
function commitUpdate(
  instance: InkNode,
  updatePayload: UpdatePayload,
  type: string,
  oldProps: Record<string, unknown>,
  newProps: Record<string, unknown>
): void {
  // Update logical node attributes
  for (const [key, value] of Object.entries(updatePayload)) {
    instance.attributes[key] = value
  }

  // Sync changes to Yoga layout node
  if (instance.yogaNode) {
    applyPropsToYogaNode(instance.yogaNode, updatePayload)
  }

  // Mark that layout needs to be recalculated on next render
  markDirty(instance)
}
```

React 的这个两阶段设计使得调和器可以在渲染阶段"提前知道"哪些节点需要更新，然后在提交阶段批量应用，最大程度减少宿主环境的实际操作次数。

---

## 10.3 布局引擎：Yoga WASM 与字符坐标

布局（layout）是终端 UI 的核心难题。浏览器有成熟的盒模型和 CSS 布局算法，开发者不需要计算每个元素在屏幕上的精确像素坐标。但在终端里，最终的输出是一串 ANSI 转义序列，每个字符都需要明确的行列坐标，这意味着渲染器必须自己计算"每个节点应该出现在第几行第几列"。

Yoga 解决的就是这个问题。

### Yoga 的基本模型

Yoga 是 Meta（前 Facebook）开发的跨平台 CSS Flexbox 布局引擎。它最初为 React Native 设计，用于在移动端实现 Flexbox 布局，后来被提取为独立库，Ink 将其引入终端领域。

Yoga 的工作模式是"约束求解"：你给它一棵节点树，每个节点上设置好尺寸约束（宽度、高度、padding、margin）和布局参数（flex direction、align items、justify content），Yoga 根据 CSS Flexbox 规范计算出每个节点的精确位置和尺寸。

在浏览器里，单位是像素。在终端里，Ink 使用"字符单元格"（character cell）作为单位——每个字符占一个单元格，终端宽度就是当前可用的字符列数。根布局节点的宽度设置为 `process.stdout.columns`：

```typescript
// Set up the root Yoga node — the terminal viewport
function calculateLayout(rootNode: InkNode): void {
  if (!rootNode.yogaNode) return

  // Terminal width in character cells
  const terminalWidth = process.stdout.columns

  rootNode.yogaNode.setWidth(terminalWidth)

  // Trigger Yoga's layout calculation for the entire tree
  rootNode.yogaNode.calculateLayout(
    terminalWidth,
    Yoga.UNDEFINED,  // height is unbounded (content can scroll)
    Yoga.DIRECTION_LTR
  )

  // Walk the Yoga result tree and copy computed positions back to InkNodes
  applyLayoutToNodes(rootNode)
}

function applyLayoutToNodes(node: InkNode): void {
  if (!node.yogaNode) return

  // Read computed layout from Yoga
  node.style = {
    left: node.yogaNode.getComputedLeft(),
    top: node.yogaNode.getComputedTop(),
    width: node.yogaNode.getComputedWidth(),
    height: node.yogaNode.getComputedHeight(),
  }

  // Recurse into children
  for (const child of node.childNodes) {
    applyLayoutToNodes(child)
  }
}
```

`calculateLayout()` 调用之后，整棵树里的每个节点都拥有了 `style.left`、`style.top`、`style.width`、`style.height` 四个数值，单位是字符单元格。这些坐标是相对父节点的偏移，渲染器在遍历时需要累加父节点坐标来得到绝对坐标。

### Flexbox 在终端的语义

Yoga 支持 CSS Flexbox 的绝大多数属性，包括 `flexDirection`、`alignItems`、`justifyContent`、`flexGrow`、`flexShrink`、`flexBasis`、`padding`、`margin`、`gap`。但有一些浏览器支持的特性在终端里意义不同或被禁用：

`position: absolute` 在终端里是支持的，但它让节点脱离文档流，需要手动指定 `top` 和 `left`，单位是字符单元格而不是像素。这主要用于悬浮的提示框（tooltip）或临时覆盖层。

`overflow: hidden` 在终端里通过 ANSI 裁剪序列或字符截断来实现，而不是真正的视觉裁剪——终端本身没有硬件裁剪机制。

`width: '50%'` 是支持的，百分比相对根节点（即终端宽度）计算，这使得响应式布局成为可能：当用户调整终端窗口大小时，`SIGWINCH` 信号触发重新布局，百分比元素会自动适应新宽度。

```mermaid
graph TD
    A["JSX 属性<br/><Box flexDirection='column' padding={1}>"] -->|"createInstance / commitUpdate"| B["InkNode.attributes"]
    B -->|"applyPropsToYogaNode"| C["yogaNode.setFlexDirection(COLUMN)<br/>yogaNode.setPadding(EDGE_ALL, 1)"]
    C -->|"yogaNode.calculateLayout()"| D["computed: left=0, top=2, width=80, height=10"]
    D -->|"applyLayoutToNodes"| E["InkNode.style = {left, top, width, height}"]
    E -->|"渲染遍历"| F["ANSI 序列输出到 stdout"]
```

### WASM 版本的工程意义

选择 WASM 版本而非 native addon，有一个不那么明显但实际上很重要的原因：可预测性。

Native addon 依赖操作系统的 C++ 运行时和 Node.js ABI（Application Binary Interface）。每次 Node.js 大版本升级，native addon 都需要重新编译。Bun 的 Node.js 兼容层对某些 native addon 接口的支持也存在差异。而 WASM 字节码与运行时无关，同一个 `.wasm` 文件在 Node.js 18、Node.js 22、Bun 1.x 上运行结果完全一致，CI 构建不需要平台特定的编译步骤。

这种可预测性对于一个需要在 macOS、Linux、WSL 等多种环境中稳定运行的工具来说非常有价值。

---

## 10.4 渲染管线：从 virtual DOM 到 ANSI 序列

现在把 reconciler 和布局引擎串联起来，看完整的渲染管线。

整个流程可以分为五个阶段：

```mermaid
sequenceDiagram
    participant R as React 状态变更
    participant RC as React Reconciler
    participant IN as InkNode 树
    participant YG as Yoga 布局
    participant AN as ANSI 输出器

    R->>RC: setState() 触发重渲染
    RC->>IN: render phase: prepareUpdate 计算 diff
    RC->>IN: commit phase: commitUpdate 应用 diff
    IN->>YG: yogaNode.calculateLayout()
    YG->>IN: 回填 style.left/top/width/height
    IN->>AN: 遍历节点树，生成 ANSI 字符串
    AN->>AN: 与上一帧做行级 diff
    AN-->>stdout: 只输出变化的行
```

### 阶段一：React 提交阶段

当组件调用 `setState()` 或 context 发生变化时，React reconciler 启动一轮新的渲染周期。在 render 阶段，React 遍历 fiber 树，调用 `prepareUpdate` 收集每个需要更新节点的 prop 差异。在 commit 阶段，React 按照副作用列表（effects list）依次调用 `commitUpdate`，把 diff 应用到 `InkNode` 树。

这个阶段结束后，`InkNode` 树的 `attributes` 已经是最新状态，但 `style`（坐标信息）还是旧的，`yogaNode` 也标记为"脏"（dirty）状态需要重算。

### 阶段二：布局计算

React 提交阶段结束后，Ink 立即触发一次 Yoga 布局计算。Yoga 从根节点开始，自顶向下递归计算每个节点的尺寸和位置，结果写回到每个 `yogaNode` 的计算属性里。之后 Ink 遍历 `InkNode` 树，把 `yogaNode.getComputedLeft()` 等方法返回的数值同步到 `InkNode.style`。

### 阶段三：输出生成

有了坐标信息，渲染器可以遍历 `InkNode` 树，对每个文本节点输出相应的 ANSI 移位序列。

关键的 ANSI 控制序列：

- `\x1B[{row};{col}H` — 将光标移动到指定的行列位置（1-indexed）
- `\x1B[{n}m` — 设置前景色、背景色、粗体、下划线等文本样式（`n=0` 表示重置所有样式）
- `\x1B[?25l` — 隐藏光标（渲染期间避免光标闪烁）
- `\x1B[?25h` — 渲染完毕后恢复光标显示

```typescript
// Illustrative output generation for a single text node
function renderTextNode(
  node: InkNode,
  parentLeft: number,
  parentTop: number,
  output: string[]  // lines buffer, indexed by row number
): void {
  const absLeft = parentLeft + (node.style?.left ?? 0)
  const absTop = parentTop + (node.style?.top ?? 0)
  const text = node.nodeValue ?? ''

  // Apply text style attributes (color, bold, etc.)
  const styledText = applyTextStyles(text, node.attributes)

  // Ensure the output buffer has enough lines
  while (output.length <= absTop) {
    output.push('')
  }

  // Place the styled text at the computed position within the line
  output[absTop] = insertAt(output[absTop], absLeft, styledText)
}
```

### 阶段四：差量渲染

这是自研版本相对原版 `ink` 最重要的优化。渲染器维护一个 `previousOutput: string[]`，储存上一帧每一行的输出内容。新帧生成后，逐行比对新旧内容：

```typescript
// Only write lines that actually changed
function flushChanges(
  previousOutput: string[],
  nextOutput: string[],
  stdout: NodeJS.WriteStream
): void {
  // Hide cursor to prevent flickering during updates
  stdout.write('\x1B[?25l')

  for (let row = 0; row < nextOutput.length; row++) {
    if (previousOutput[row] !== nextOutput[row]) {
      // Move cursor to this row, column 1
      stdout.write(`\x1B[${row + 1};1H`)
      // Clear the rest of this line
      stdout.write('\x1B[2K')
      // Write the new content
      stdout.write(nextOutput[row] ?? '')
    }
  }

  // Restore cursor
  stdout.write('\x1B[?25h')
}
```

在流式输出 token 的场景下，通常只有最后一行（当前正在追加 token 的那一行）在变化，差量渲染意味着每次 token 到达只需要刷新一行，而不是整屏重绘。这是 Claude Code 在流式输出时不会闪烁的根本原因。

---

## 10.5 终端 I/O：从字节流到键盘事件

终端输入的处理方式与浏览器事件系统有本质差异。浏览器有 `addEventListener('keydown', ...)` 这样的高级 API，操作系统已经帮你解析好了按键信息。在终端里，你拿到的是原始字节流，特殊键被编码成多字节的 ANSI 转义序列，需要手动解析。

### 原始模式（Raw Mode）

默认情况下，终端处于"熟模式"（cooked mode），操作系统对输入做行缓冲：用户每按一个键，操作系统会把它暂存起来，直到用户按下 Enter，才把整行内容一次性发送给程序。这适合 `readline` 这类 shell 工具，但对于一个需要实时响应每次按键的交互式 UI 来说不可用。

`process.stdin.setRawMode(true)` 切换到原始模式，取消操作系统的行缓冲和信号处理（Ctrl+C 不再自动发送 SIGINT，而是作为字节 `\x03` 传入程序，由应用自己决定如何处理）。

原始模式下，每次按键都会立即产生一个 `data` 事件，携带对应的字节：

- 普通字符：直接的字节值，比如 `a` → `\x61`
- 退格键（Backspace）：`\x7F`
- Tab 键：`\x09`
- Enter 键：`\x0D`（回车符 CR）或 `\x0A`（换行符 LF），取决于终端配置
- 方向键（Up）：`\x1B\x5B\x41`，即 `ESC [ A`
- Ctrl+C：`\x03`（应用需要自己决定是否退出）

方向键的 `\x1B` 前缀是"转义字节"，后面跟着 `[A`（CSI 序列）表示上方向键。这就是为什么方向键的解析需要状态机：收到 `\x1B` 时不能立即判断这是"单独的 Escape 键"还是多字节转义序列的开始。

```typescript
// Simplified key event parser using a state machine
class InputParser {
  private buffer = ''

  // Process raw bytes from stdin
  parse(data: Buffer): KeyEvent[] {
    this.buffer += data.toString('utf8')
    const events: KeyEvent[] = []

    while (this.buffer.length > 0) {
      const event = this.tryParseNext()
      if (!event) break  // incomplete sequence, wait for more bytes
      events.push(event)
    }

    return events
  }

  private tryParseNext(): KeyEvent | null {
    const buf = this.buffer

    // Arrow keys and other CSI sequences: ESC [ ...
    if (buf.startsWith('\x1B[')) {
      return this.parseCsiSequence()
    }

    // Single escape key: wait a short time to see if more bytes arrive
    if (buf === '\x1B') {
      return null  // inconclusive, need more data or a timeout
    }

    // Regular character or control code
    const char = buf[0]
    this.buffer = buf.slice(1)
    return this.parseRegularChar(char)
  }
}
```

### 括号粘贴模式（Bracketed Paste Mode）

当用户将大段文本粘贴进终端时，如果终端支持括号粘贴模式，粘贴内容会被 `\x1B[200~` 和 `\x1B[201~` 这两个标记包裹。这让应用能够区分"用户手动逐字输入"和"用户粘贴了一段文本"：

```typescript
// Enable bracketed paste mode — requires terminal support
function enableBracketedPaste(stdout: NodeJS.WriteStream): void {
  stdout.write('\x1B[?2004h')
}

// Detect bracketed paste in the input stream
function isBracketPasteStart(sequence: string): boolean {
  return sequence === '\x1B[200~'
}

function isBracketPasteEnd(sequence: string): boolean {
  return sequence === '\x1B[201~'
}
```

Claude Code 利用这个机制把粘贴事件作为一个整体处理，而不是逐字符处理——这对于多行代码粘贴尤其重要，避免将粘贴内容触发成多个按键事件。

### 鼠标事件

鼠标支持是通过向终端发送启用序列来激活的：

```typescript
// Enable mouse tracking: button presses, releases, and motion
stdout.write('\x1B[?1000h')  // basic mouse mode
stdout.write('\x1B[?1006h')  // SGR extended mode (for terminals > 224 columns)
```

启用后，鼠标事件通过标准输入以特定格式到达：`\x1B[M{b}{x}{y}`（基本模式）或 `\x1B[<{b};{x};{y}M`（SGR 扩展模式）。其中 `b` 是按键标志（左键、右键、滚轮上/下），`x` 和 `y` 是鼠标位置（字符坐标）。

Claude Code 主要用鼠标事件实现消息列表的滚动——这比要求用户记住滚动快捷键更直观。

---

## 10.6 焦点管理、虚拟滚动与文本换行

这三个特性各自解决了一类终端 UI 特有的问题。

### 焦点管理

浏览器有 `document.activeElement` 的概念，通过 Tab 键在可聚焦元素之间循环，键盘输入自动路由给聚焦元素。Ink 在终端里实现了类似机制。

`useFocus()` hook 让组件注册为可聚焦。每个可聚焦组件在注册时被分配一个唯一 ID，并加入全局焦点注册表（focus registry）。焦点状态由一个全局 React context 维护，记录当前聚焦组件的 ID。

```typescript
// A component using the focus system
function SearchInput() {
  const { isFocused } = useFocus({ autoFocus: true })

  return (
    <Box borderStyle={isFocused ? 'bold' : 'single'}>
      <TextInput isFocused={isFocused} />
    </Box>
  )
}
```

键盘事件的路由逻辑是：先检查当前聚焦组件，只有聚焦组件的 `useInput` 回调会收到按键通知。Tab 键由焦点管理器拦截，触发焦点切换而不是传给聚焦组件。

这个机制在 Claude Code 的 UI 里主要用于区分"消息输入框聚焦"和"消息列表聚焦"这两种状态——前者接收文字输入，后者接收方向键（用于滚动）。

### 虚拟滚动

Claude Code 的对话可以持续几十分钟，累积几百条消息。如果把所有消息都渲染到 `InkNode` 树里，Yoga 布局计算的开销会随消息数量线性增长，且每次滚动都触发整棵树的重新渲染。

虚拟滚动（virtual scrolling）的核心思路是"只渲染可见的部分"。它维护以下状态：

```typescript
interface VirtualScrollState {
  scrollOffset: number        // how many character rows are scrolled off the top
  viewportHeight: number      // current terminal height in rows
  itemHeights: number[]       // computed height of each message (in character rows)
  totalHeight: number         // sum of all itemHeights
}
```

在每次渲染时，根据 `scrollOffset` 和 `viewportHeight` 计算出当前可见的消息范围 `[startIndex, endIndex]`，只把这个范围内的消息渲染到 React 树里。不可见的消息用一个等高的空白 `<Box>` 占位：

```typescript
function VirtualMessageList({ messages }: { messages: Message[] }) {
  const { scrollOffset, viewportHeight, itemHeights } = useVirtualScroll()

  // Determine which messages are in the viewport
  const [startIndex, endIndex] = getVisibleRange(
    itemHeights,
    scrollOffset,
    viewportHeight
  )

  // Calculate the total height of hidden messages above the viewport
  const topPad = itemHeights
    .slice(0, startIndex)
    .reduce((sum, h) => sum + h, 0)

  // Calculate the total height of hidden messages below the viewport
  const bottomPad = itemHeights
    .slice(endIndex + 1)
    .reduce((sum, h) => sum + h, 0)

  return (
    <Box flexDirection="column">
      {/* Spacer for messages above viewport */}
      <Box height={topPad} />
      {/* Only render visible messages */}
      {messages.slice(startIndex, endIndex + 1).map(msg => (
        <MessageItem key={msg.id} message={msg} />
      ))}
      {/* Spacer for messages below viewport */}
      <Box height={bottomPad} />
    </Box>
  )
}
```

消息高度的计算是虚拟滚动最棘手的部分。每条消息的高度取决于其内容（文本长度、代码块数量）和当前终端宽度（影响换行）。Ink 的做法是：第一次渲染某条消息时，让 Yoga 计算出它的真实高度，缓存下来；终端宽度变化时（`SIGWINCH`），清除高度缓存重新计算。

### 文本换行

终端不像浏览器——`<div>` 里的文字超出容器宽度会自动换行，但终端输出只是逐字符写入，超出行宽不会自动换行（或者会以不可预测的方式被终端模拟器截断）。Ink 必须在输出之前手动处理换行。

`<Text wrap="wrap">` 组件会对内容做字符级别的换行计算：

```typescript
// Word-wrap text to fit within maxWidth character cells
function wrapText(text: string, maxWidth: number): string[] {
  const lines: string[] = []
  let currentLine = ''
  let currentWidth = 0

  for (const char of text) {
    // CJK characters (Chinese, Japanese, Korean) occupy 2 character cells
    const charWidth = isWideChar(char) ? 2 : 1

    if (currentWidth + charWidth > maxWidth) {
      // Current line is full — start a new one
      lines.push(currentLine)
      currentLine = char
      currentWidth = charWidth
    } else {
      currentLine += char
      currentWidth += charWidth
    }
  }

  if (currentLine) {
    lines.push(currentLine)
  }

  return lines
}

// Check if a character is a CJK wide character (occupies 2 cells)
function isWideChar(char: string): boolean {
  const code = char.codePointAt(0) ?? 0
  // CJK Unified Ideographs, Hiragana, Katakana, Hangul, etc.
  return (code >= 0x1100 && code <= 0x115F)  // Hangul Jamo
      || (code >= 0x2E80 && code <= 0x9FFF)  // CJK ranges
      || (code >= 0xAC00 && code <= 0xD7AF)  // Hangul Syllables
      || (code >= 0xF900 && code <= 0xFAFF)  // CJK Compatibility
}
```

CJK 字符宽度处理是中文开发者容易忽视的细节。在等宽字体（monospace font）的终端里，汉字、日文假名等全角字符占两个字符单元格宽度，但 JavaScript 的 `string.length` 只计算 Unicode 码位数（每个汉字为 1），不计算终端显示宽度。如果用 `string.length` 做宽度判断，含汉字的行会在视觉上"超出"容器宽度。正确的做法是遍历每个字符并调用类似 `wcwidth()` 的函数查表获取显示宽度。

`<Text wrap="truncate">` 模式更简单：超出宽度的内容直接截断，末尾加 `…`（Unicode 省略号，占 1 个字符宽度）。这个模式适合需要在固定宽度区域内显示变长内容的场景，比如文件路径显示。

---

## 10.7 组件原语：Box 与 Text

Ink 只提供两个核心组件原语：`Box` 和 `Text`。这与 React Native 的 `View` 和 `Text` 形成直接的类比，也是"终端只有矩形区域和字符"这个物理约束的直接体现。

### Box：弹性容器

`Box` 对应浏览器里的 `<div>`，是布局的基本单位。它接受所有 Yoga 支持的 Flexbox 属性：

```tsx
// Box is the primary layout primitive
<Box
  flexDirection="column"     // stack children vertically
  alignItems="center"        // center children on the cross axis
  padding={1}                // 1 character cell of padding on all sides
  borderStyle="round"        // rounded border using box-drawing characters
  borderColor="blue"         // border color using ANSI color codes
  width="50%"                // 50% of terminal width
  minHeight={3}              // minimum 3 rows
>
  {/* children */}
</Box>
```

`borderStyle` 是一个 Ink 特有的属性，没有 CSS 对应物。终端没有原生的边框渲染能力，Ink 通过 Unicode 的"盒绘字符"（Box Drawing Characters，U+2500~U+257F）来模拟边框。`round` 样式使用圆角字符（`╭╮╰╯`），`single` 使用直角字符（`┌┐└┘`），`double` 使用双线字符（`╔╗╚╝`）。

`Box` 渲染的时候，Ink 先用 Yoga 计算出容器的 `width` 和 `height`，然后按照边框样式在四个边绘制对应的盒绘字符，最后把子节点的内容渲染到容器内部的可用区域（总尺寸减去 padding 和 border 占用的空间）。

### Text：样式化文本

`Text` 对应浏览器里的内联文本节点，但功能比 HTML 的文本节点更丰富，因为它直接承载了终端文本样式：

```tsx
// Text handles all visual attributes of terminal text
<Text
  color="green"          // ANSI foreground color (named or hex)
  backgroundColor="blue" // ANSI background color
  bold                   // bold weight (\x1B[1m)
  italic                 // italic style (\x1B[3m)
  underline              // underline decoration (\x1B[4m)
  strikethrough          // strikethrough (\x1B[9m)
  dimColor               // reduced intensity (\x1B[2m)
  wrap="wrap"            // word-wrap long content
>
  Hello, world
</Text>
```

`Text` 在渲染时把这些属性转换为对应的 ANSI SGR 参数（SGR = Select Graphic Rendition）。颜色支持三种格式：

ANSI 命名颜色（`black`、`red`、`green`、`yellow`、`blue`、`magenta`、`cyan`、`white`）映射到 ANSI 颜色代码 30–37（前景）和 40–47（背景），在所有终端上都支持。

256 色（`color256(n)`）使用 `\x1B[38;5;{n}m` 语法，现代终端普遍支持，可以显示更丰富的颜色。

True color（`#rrggbb` 十六进制或 `rgb(r,g,b)`）使用 `\x1B[38;2;{r};{g};{b}m` 语法，需要终端声明支持 `COLORTERM=truecolor`，不支持的终端会静默降级到最近的 256 色或 ANSI 色。

Ink 通过检查环境变量（`COLORTERM`、`TERM`）来决定使用哪个颜色模式，避免在不支持 true color 的终端上输出乱码。

### 自定义终端组件

在 `Box` 和 `Text` 之上，Ink 提供了若干面向 CLI 场景的高级组件：

`<TextInput>` 实现了带光标的单行文本输入框。光标是通过在当前字符位置输出一个块状字符（`█`）并反转颜色来模拟的，每次按键更新光标位置并重新渲染。

`<Select>` 实现了上下键导航的选项列表，当前选中项用不同颜色高亮显示。

`<Spinner>` 通过定时器（`setInterval`）轮换一组字符（`⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏`）来模拟旋转动画。由于终端没有硬件动画能力，所有"动态效果"都是通过定时重渲染实现的。

Claude Code 在这些基础组件之上构建了自己的 UI 组件库，包括消息气泡、代码高亮块、工具调用结果展示框、权限确认对话框等。这些组件的实现都遵循同一个模式：用 `Box` 定义布局结构，用 `Text` 渲染样式化内容，用 React hooks（`useState`、`useEffect`、`useFocus`）管理组件内部状态。

第4章讲过的 `AppState` 全局状态管理与这套组件系统的接入点也在这里——组件通过 `useAppState()` hook 订阅全局状态，当 `AppState` 变更时，只有订阅了对应字段的组件会重新渲染，Ink 的差量渲染机制确保只有视觉上实际发生变化的行才会被刷新到终端。

---

## 10.8 完整渲染管线回顾

把本章的所有内容串联起来，一次从用户触发状态变更到终端屏幕刷新的完整流程如下：

```mermaid
flowchart TD
    A["用户按键 / API 响应到达"] --> B["AppState.setState() 或 useState 更新"]
    B --> C["React Reconciler\nrender phase"]
    C --> D["prepareUpdate\n计算 props diff"]
    D --> E["commit phase\ncommitUpdate 应用 diff 到 InkNode 树"]
    E --> F["标记 yogaNode dirty"]
    F --> G["Yoga.calculateLayout()\n从根节点重新计算坐标"]
    G --> H["applyLayoutToNodes\n将 computed 值写回 InkNode.style"]
    H --> I["遍历 InkNode 树\n生成 ANSI 输出行数组"]
    I --> J["行级 diff\n与 previousOutput 比较"]
    J --> K{"有变化的行?"}
    K -->|是| L["输出移位序列 + 新内容到 stdout"]
    K -->|否| M["跳过，不写 stdout"]
    L --> N["更新 previousOutput"]
    M --> N
    N --> O["等待下一个状态变更"]
```

这个流程在 Claude Code 运行期间以极高的频率发生——每次流式 token 到达、每次用户按键、每次工具执行完成，都会触发这个完整的流程。差量渲染确保绝大多数帧只有少量行需要实际写入 stdout，这是整个 UI 系统能够流畅运行而不产生明显闪烁的工程保障。

---

## 本章要点回顾

Anthropic fork 并改造 Ink 的根本原因有三点：原版 `ink` 的全屏刷新策略在大量消息时性能不可接受；native addon 的 Yoga 版本与 Bun 不兼容；终端 I/O 的精细控制（括号粘贴、鼠标、多终端兼容）超出了原版的设计范围。

React Reconciler 的宿主环境模型让 Ink 能够复用 React 的调和器、并发调度、fiber 机制，只需要实现 host config（约 20 个函数）来桥接 React 和终端。`createInstance` 创建 `InkNode` 和对应的 `yogaNode`，`commitUpdate` 同步更新两者，这两棵树的结构始终保持同步是布局计算的前提。

Yoga WASM 把 CSS Flexbox 语义带进终端，单位是字符单元格而非像素。`yogaNode.calculateLayout()` 之后，每个节点拥有精确的 `left/top/width/height` 坐标，渲染器只需要遍历树并生成对应的 ANSI 移位序列。

差量渲染通过维护 `previousOutput` 行数组，在每帧输出时做行级 diff，只刷新实际变化的行，这是流式 token 输出时不闪烁的关键机制。

终端输入需要开启原始模式并用状态机解析 ANSI 转义序列。括号粘贴模式用于区分手动输入和粘贴；鼠标事件通过 `\x1B[?1000h` 启用后以特定字节格式到达标准输入。

文本换行不能依赖终端自动处理，必须在渲染前做字符级计算。CJK 字符占 2 个字符宽度，必须用 `wcwidth` 语义的函数而非 `string.length` 来计算显示宽度。

`Box` 和 `Text` 是仅有的两个宿主节点类型，与 React Native 的 `View` 和 `Text` 形成直接类比。所有 Claude Code 的 UI 组件都建立在这两个原语之上。

---

下一章（第 11 章），我们将把视角转移到 REPL（Read-Eval-Print Loop）——Claude Code 的交互式会话层。你将看到 REPL 如何把本章讲述的 Ink 渲染框架、第9章的 QueryEngine、第4章的状态管理系统整合为一个完整的交互式体验，以及用户的每一次输入是如何流经整个系统并最终产生屏幕上的那些字符的。


<!-- file: 第11章-REPL交互式会话.md -->

# 第 11 章：REPL 交互式会话

## 本章导读

读完本章，你应该能够：

1. 描述 `src/screens/REPL.tsx` 的顶层组件树结构，以及它如何将第10章的 Ink 框架组织成一个完整的交互式会话界面
2. 追踪一条消息从 QueryEngine 发出的 StreamEvent 到最终显示在终端上的完整管线，包括批处理和虚拟列表渲染两道关键环节
3. 理解 PromptInput 的多线程职责：文本编辑、历史导航、`@` 文件引用展开、括号粘贴保护
4. 解释权限对话框系统如何在工具请求权限时"中断"REPL 的正常输入流，以及三种权限决策的差异
5. 理解 TaskPanel 的实时更新机制，以及它与主消息流的渲染关系
6. 描述多 Agent 协作视图的界面协调策略，特别是子 Agent 权限请求如何代理到主 REPL
7. 解释会话记录搜索（Ctrl+R）的实现逻辑，以及虚拟滚动如何支撑大规模历史导航

---

上一章我们把 Ink 框架从里到外拆开来看，了解了 React Reconciler 的宿主环境模型、Yoga WASM 布局引擎、差量渲染机制。这一章我们要用这套机制构建的东西：`src/screens/REPL.tsx`。

REPL 是 Claude Code 交互模式的全部 UI。从你看到命令行提示符那一刻起，到会话结束，所有的消息显示、用户输入、权限确认、任务监控，都在这个组件里发生。它是 Ink 框架的最重要消费者，也是整个 Claude Code 用户体验的"大脑"。

理解它，就是理解 Claude Code 是如何把 Agent 循环（第5章）、工具系统（第6章）、权限模型（第7章）、QueryEngine（第9章）这些后端能力呈现给用户的。

---

## 11.1 REPL 的顶层结构：五个核心区域

`REPL.tsx` 大约 3000 行，这个体量并不意外。一个同时承担消息显示、输入处理、权限交互、任务监控、多 Agent 协调的组件，不可能"短小精悍"。理解它的第一步是识别它的组件树骨架，而不是陷入细节。

顶层结构可以这样描述：

```tsx
// Conceptual structure of the REPL top-level component
function REPL() {
  return (
    <Box flexDirection="column" height="100%">
      <TaskPanel />         {/* background task monitor (top area) */}
      <MessageList />       {/* conversation history with virtual scroll */}
      <PermissionDialog />  {/* tool permission request dialog (modal overlay) */}
      <PromptInput />       {/* user text input area */}
      <StatusBar />         {/* bottom status bar: model, token count, mode */}
    </Box>
  )
}
```

这个结构反映了终端界面的一个基本约束：布局是线性的，从上到下依次排列。TaskPanel 在最顶部，因为后台任务属于"全局状态"，应该始终可见而不应遮盖内容。MessageList 占据中间最大的区域，它是用户最关心的内容。PermissionDialog 是一个条件渲染的"模态覆盖层"——当工具请求权限时才出现，此时输入框会被禁用。PromptInput 固定在底部，这是 CLI 工具的标准惯例。StatusBar 作为最后一行，提供上下文信息：当前模型名、已用 token 数、是否处于 vim 模式。

这五个区域之间的通信方式很重要。REPL 本身维护了一套共享状态，各子组件通过 props 或 context 订阅其中与自己相关的部分。React 的单向数据流在这里是优势而非限制——每次状态变更，Ink 的差量渲染会精确计算出"哪些行发生了变化"并只重绘那部分，不需要开发者手工管理界面刷新。

---

## 11.2 消息显示管线：从 StreamEvent 到终端字符

一条 AI 回复从"被生成"到"被看见"要经历一条不短的管线。理解这条管线，是理解 REPL 如何保持流畅的关键。

### 第一站：useLogMessages 订阅流事件

QueryEngine（第9章）工作时会持续发出 `StreamEvent`——每当模型产出一个新 token、一个工具调用启动、一个工具执行完成，都会触发对应的事件。`useLogMessages` 是 REPL 订阅这些事件的入口 hook。

```typescript
// Conceptual shape of useLogMessages
function useLogMessages(queryStream: AsyncGenerator<StreamEvent>) {
  const [messages, setMessages] = useState<Message[]>([])

  useEffect(() => {
    // Drain the async generator and update React state
    async function consume() {
      for await (const event of queryStream) {
        setMessages(prev => applyStreamEvent(prev, event))
      }
    }
    consume()
  }, [queryStream])

  return messages
}
```

这里有一个性能陷阱：模型在流式输出时，每个 token 就是一个 `StreamEvent`。如果每个 token 都触发一次 `setMessages` 和一次重渲染，界面会非常卡。解决方案是批处理（batching）。

### 第二站：批处理减少重渲染

批处理的思路是：在短时间窗口内（比如 16 毫秒，一帧的时间）收集所有到来的 StreamEvent，然后把它们一次性应用到状态上，触发一次渲染，而不是每个事件触发一次。

```typescript
// Event batching: accumulate events and flush at frame boundaries
function useBatchedEvents<T>(
  source: AsyncGenerator<T>,
  flushIntervalMs = 16
): T[][] {
  const buffer = useRef<T[]>([])
  const [batches, setBatches] = useState<T[][]>([])

  useEffect(() => {
    // Collect events into buffer
    const collectLoop = async () => {
      for await (const event of source) {
        buffer.current.push(event)
      }
    }

    // Flush buffer at regular intervals
    const flushInterval = setInterval(() => {
      if (buffer.current.length > 0) {
        const batch = buffer.current.splice(0)
        setBatches(prev => [...prev, batch])
      }
    }, flushIntervalMs)

    collectLoop()
    return () => clearInterval(flushInterval)
  }, [source])

  return batches
}
```

这个机制在"模型高速输出 token"和"界面流畅不卡顿"之间取得平衡。用户感知到的是连续的文字流，底层实现是每帧合并多个 token 更新。

### 第三站：消息规范化

StreamEvent 是协议层的概念，UI 层不应该直接渲染它。`applyStreamEvent` 函数负责把各种 StreamEvent 规范化为可显示的 `Message` 格式：

消息类型体系覆盖了 REPL 需要显示的所有内容：

`AssistantMessage` 是最常见的类型，存储模型的文字回复。它支持 Markdown 渲染，代码块会用语法高亮展示。

`ToolUseMessage` 在模型发起工具调用时出现，展示工具名称和调用参数。对于 BashTool，参数里的命令字符串会被特别高亮，让用户一眼看清"即将执行什么命令"。

`ToolResultMessage` 紧接在 ToolUseMessage 之后出现，展示工具执行结果。长输出会被折叠，只显示前几行，并提供展开操作。

`HumanMessage` 是用户输入的回显——当你按下回车提交输入后，你的原始文字会立即作为 HumanMessage 追加到消息列表，给你视觉上的"已发送"反馈。

`SystemMessage` 是系统级通知，比如执行 `/compact` 时的"已压缩对话历史"提示。它通常以不同颜色或样式区分，避免和正常对话混淆。

`TombstoneMessage` 是一个特殊类型：当对话历史被压缩后，原来的消息被替换为 TombstoneMessage，它只显示"此处已压缩 N 条消息"的占位文字，不展示原始内容。这样用户可以知道"这里曾经有内容"，同时不会因为加载全量历史而浪费资源。

### 第四站：虚拟列表渲染

对话历史可以变得很长。如果 MessageList 把所有消息都同时渲染出来，在消息数量多时会产生巨大的计算开销——即使大多数消息根本不在视口内。

虚拟列表（virtual list）的原理是：只渲染当前视口可见的消息，用上下的空白占位符代替视口外的内容，维持滚动位置的感知正确性。当用户滚动时，动态增减渲染的消息范围。

```typescript
// Simplified virtual list for terminal messages
function MessageList({ messages }: { messages: Message[] }) {
  const { scrollOffset, visibleHeight } = useScrollState()

  // Compute which messages fall within the visible window
  const visibleMessages = useMemo(() => {
    return messages.filter((msg, index) => {
      const msgTop = computeMessageTop(messages, index)
      const msgBottom = msgTop + estimateMessageHeight(msg)
      return msgBottom > scrollOffset && msgTop < scrollOffset + visibleHeight
    })
  }, [messages, scrollOffset, visibleHeight])

  return (
    <Box flexDirection="column">
      {/* Top spacer: represents collapsed messages above viewport */}
      <Box height={topSpacerHeight} />
      {visibleMessages.map(msg => (
        <MessageItem key={msg.id} message={msg} />
      ))}
      {/* Bottom spacer: represents collapsed messages below viewport */}
      <Box height={bottomSpacerHeight} />
    </Box>
  )
}
```

在终端里实现虚拟列表比在浏览器里更复杂，因为终端没有 CSS overflow 和 scrollTop 这样的原生概念，所有的"视口"和"滚动"概念都是 Ink 层模拟出来的。第10章里关于虚拟滚动的实现是 MessageList 工作的基础。

---

## 11.3 PromptInput：不只是一个文本框

`src/components/PromptInput/` 是用户与 REPL 交互的唯一入口。它看起来只是一个输入框，但承担的职责远不止文本编辑。

### 基础编辑行为

PromptInput 支持多行输入。在终端里，回车键（Enter）有两种语义：在 shell 里它意味着"执行命令"，在 Claude Code 里它意味着"提交消息给 AI"。但有时候用户需要在消息里换行，比如给出多段指令。

解决方案是区分"软换行"和"硬提交"：

- `Shift+Enter` 或 `Option+Enter`：插入换行符，继续编辑同一条消息
- `Enter`（单独）：提交消息，开始一轮 Agent 处理

这个区分在终端输入处理层实现：raw mode 下，键盘事件以字节序列到达，`Enter` 是 `\r`，`Shift+Enter` 是 `\e[13;2u` 或 `\n`（取决于终端实现）。PromptInput 的键盘事件处理器识别这些序列，做出不同响应。

### 历史记录导航

PromptInput 维护一个命令历史队列，与 shell 的历史机制相似但有几处不同。

`Up` 键浏览上一条历史输入，`Down` 键浏览下一条（或回到当前编辑内容）。这是标准行为。特别之处在于：Claude Code 允许你在浏览历史时编辑历史条目，而不是只能原样重用。当你修改了一条历史记录并按 `Up`/`Down` 离开时，修改会保存为一个新的"草稿历史条目"，不会覆盖原始历史记录。

```typescript
// Conceptual history navigation state
interface HistoryState {
  entries: string[]           // immutable history: oldest to newest
  currentIndex: number        // -1 means "current input (not browsing history)"
  draftAtCurrentIndex: string // edited version of the current history entry
  pendingInput: string        // the input that was in progress before navigating
}
```

这个设计的好处是安全：用户不会因为误操作"破坏"历史记录，随时可以在修改后的历史和原始历史之间来回切换。

### `@` 文件引用

在输入框里输入 `@path/to/file`，PromptInput 会自动把这个路径展开为文件内容，插入到消息里。

具体流程是：当检测到 `@` 字符后跟随一个有效的文件路径时，PromptInput 调用文件系统 API 读取文件内容，用文件内容替换 `@path/to/file` 这段文字。替换发生在"提交时"而不是"输入时"——即用户按下 Enter 的那一刻，而不是在打字过程中实时替换（避免影响编辑体验）。

`@` 引用还触发了 typeahead 补全（下一节详述）：输入 `@` 之后，输入框上方会弹出文件路径候选列表。

### 括号粘贴（Bracketed Paste）保护

终端里有一个长期存在的坑：当用户粘贴一大段文字时，如果这段文字里恰好包含换行符，终端会把每个换行符都解读为"提交"，导致多条空行或命令被意外提交。

括号粘贴模式（bracketed paste mode）是一个终端协议扩展：当终端支持它时，粘贴的内容会被 `\e[200~` 和 `\e[201~` 两个特殊序列包围。PromptInput 检测这两个序列，把它们之间的全部内容当作"一整块粘贴文字"处理，而不是逐字符地响应键盘事件。这样，粘贴里的换行符就不会意外触发提交。

```typescript
// Paste mode state machine in the input handler
function handleRawInput(chunk: Buffer, state: InputState): InputState {
  const str = chunk.toString()

  if (str === '\x1b[200~') {
    // Start of bracketed paste: switch to paste collection mode
    return { ...state, inBracketedPaste: true, pasteBuffer: '' }
  }

  if (str === '\x1b[201~') {
    // End of bracketed paste: commit the entire paste as a single insertion
    return { ...state, inBracketedPaste: false, text: state.text + state.pasteBuffer }
  }

  if (state.inBracketedPaste) {
    // Accumulate paste content without triggering any key bindings
    return { ...state, pasteBuffer: state.pasteBuffer + str }
  }

  // Normal key handling
  return handleNormalKey(str, state)
}
```

---

## 11.4 Typeahead 补全：命令和文件的模糊搜索

Typeahead 是 PromptInput 最具交互感的特性。它在输入框上方渲染一个浮动列表，根据用户的当前输入实时过滤候选项。

### 两种触发场景

第一种：以 `/` 开头触发命令补全。输入 `/` 时，候选列表显示所有可用的斜杠命令（`/help`、`/clear`、`/compact` 等）。继续输入字符会做模糊匹配过滤，比如输入 `/cl` 会同时匹配 `/clear` 和 `/claude-model`。

第二种：以 `@` 开头触发文件路径补全。输入 `@` 时，候选列表从当前工作目录开始列出文件和目录。继续输入路径段会缩小候选范围，比如 `@src/comp` 会匹配 `src/components/`、`src/compiler/` 等。

这两种场景共享同一套 UI 组件框架（`FuzzyPicker`），区别只在于候选数据来源不同——前者来自命令注册表，后者来自文件系统 API。

### FuzzyPicker 的模糊匹配

`FuzzyPicker` 使用模糊匹配算法而不是前缀匹配，这意味着用户不需要精确记住命令的完整名字。对于命令补全，输入 `cmp` 可以匹配 `/compact`；对于文件补全，输入 `rpl` 可以匹配 `src/screens/REPL.tsx`。

匹配时对大小写不敏感，结果按照匹配质量排序（连续字符匹配优先于分散字符匹配）。

```typescript
// Simplified FuzzyPicker usage in typeahead context
function useTypeahead(inputText: string) {
  const triggerChar = inputText[0]
  const query = inputText.slice(1)  // text after the trigger character

  const candidates = useMemo(() => {
    if (triggerChar === '/') return getAllCommands()
    if (triggerChar === '@') return listFilesMatchingPrefix(query)
    return []
  }, [triggerChar, query])

  const filtered = useMemo(
    () => fuzzyFilter(candidates, query),
    [candidates, query]
  )

  return filtered
}
```

### 候选列表的交互

候选列表在输入框上方（而不是下方）弹出，因为输入框位于屏幕底部，向上弹出才不会被截断。

用户可以用 `Up`/`Down` 在候选列表里移动焦点，`Tab` 选中当前高亮项并将其补全到输入框，`Escape` 关闭候选列表回到普通输入状态。

补全操作是"替换当前词"而不是"在光标处插入"：如果光标在 `/cl` 之后，选中 `/clear` 会把 `/cl` 整体替换为 `/clear`，而不是追加 `ear`。

---

## 11.5 权限对话框：工具请求的中断与确认

Claude Code 的安全模型（第7章）要求某些工具调用必须经过用户确认。权限对话框是这个机制在界面上的体现。

### 中断模型

当 Agent 循环（第5章）执行到一个工具调用、而该工具的权限状态是"需要询问用户"时，它会暂停，等待用户决策。REPL 会检测到这个等待状态，将 `PermissionDialog` 渲染为可见，同时禁用 `PromptInput`（避免用户输入其他内容干扰当前流程）。

从用户角度看，这是一个"模态确认"：屏幕上出现了一个请求框，必须明确回应才能继续。从实现角度看，这是 Agent 循环里 `canUseTool()` 函数返回的 Promise 暂停了 Generator 的推进，REPL 通过响应这个 Promise 的状态变化来更新界面。

```typescript
// Simplified permission dialog state management
function usePermissionDialog() {
  const [pending, setPending] = useState<PendingPermission | null>(null)

  // Called by Agent loop when a tool needs permission
  function requestPermission(tool: Tool, params: unknown): Promise<PermissionDecision> {
    return new Promise(resolve => {
      setPending({ tool, params, resolve })
    })
  }

  // Called when user clicks a decision button
  function decide(decision: PermissionDecision) {
    pending?.resolve(decision)
    setPending(null)
  }

  return { pending, requestPermission, decide }
}
```

### 三种权限决策

对话框提供三个选项，对应 `PermissionDecisionReason` 的三个值：

`interactive_permanent`（永久允许）：用户信任这个工具，后续所有请求都自动允许。决策结果写入 `settings.json`，下次启动 Claude Code 时依然有效。对于用户高度信任的工具（比如只读的文件搜索），可以选这个避免重复确认。

`interactive_temporary`（临时允许）：仅允许这一次请求，本次会话结束后权限记录消失。适合"我不确定这个工具以后会不会做坏事，但这次的请求我认得出来是安全的"场景。

`deny`（拒绝）：不执行这次工具调用。Agent 循环会收到拒绝信号，通常会向模型报告"工具调用被用户拒绝"，让模型决定后续步骤。

```typescript
// Permission decision types
type PermissionDecisionReason =
  | 'interactive_permanent'  // persist to settings.json
  | 'interactive_temporary'  // valid only for this session
  | 'deny'                   // reject this invocation
```

### 对话框的信息展示

对话框不只是"允许/拒绝"两个按钮，它还需要让用户清楚地看到"正在请求什么"。

工具名称总是显示在最顶部。调用参数按工具类型做特殊处理：对于 BashTool，`command` 字段（要执行的 shell 命令）会以高亮颜色显示，因为它是用户最需要审查的部分。对于 FileWriteTool，`file_path` 和操作类型（create/overwrite）会重点展示。

在多 Agent 模式下，对话框还会显示"这个请求来自哪个子 Agent"——因为主 Agent 和子 Agent 可能同时在运行，用户需要上下文才能做出有意义的决策。

---

## 11.6 任务面板：后台任务的实时监控

TaskPanel 显示正在运行的后台任务。"后台任务"在 Claude Code 里主要指两类：一是子 Agent（在多 Agent 模式下并发执行的工作单元），二是长时间运行的 shell 命令（比如 `npm install` 或编译任务）。

### 面板结构

TaskPanel 的默认状态是折叠的，只显示一行摘要：`3 tasks running`。当有任务失败时，摘要会带上醒目的颜色提示，让用户在不打断当前焦点的情况下感知到异常。

按下展开快捷键（通常是 `Tab` 或 `Ctrl+T`，具体取决于配置）后，每个任务展开为一行，显示：

- 任务名称（子 Agent 的任务描述，或 shell 命令的前几十个字符）
- 状态标记：`running`（转圈动画）、`done`（绿色勾）、`failed`（红色叉）
- 运行时长：以秒为单位，实时递增

```tsx
// Simplified TaskPanel rendering
function TaskPanel({ tasks }: { tasks: Task[] }) {
  const [expanded, setExpanded] = useState(false)
  const runningCount = tasks.filter(t => t.status === 'running').length
  const failedCount = tasks.filter(t => t.status === 'failed').length

  if (!expanded) {
    return (
      <Box>
        <Text color={failedCount > 0 ? 'red' : 'gray'}>
          {runningCount} tasks running{failedCount > 0 ? `, ${failedCount} failed` : ''}
        </Text>
      </Box>
    )
  }

  return (
    <Box flexDirection="column">
      {tasks.map(task => (
        <TaskRow key={task.id} task={task} />
      ))}
    </Box>
  )
}
```

### 实时更新机制

TaskPanel 的数据来源是 REPL 的任务状态管理器，后者订阅了 Agent 循环发出的任务生命周期事件。当一个子 Agent 启动时，任务管理器添加一条 `running` 记录；当它结束时，更新状态为 `done` 或 `failed`。

运行时长的递增依赖一个定时器，每秒 `setState` 一次，触发 TaskPanel 的重渲染。因为 TaskPanel 是独立的组件，这个每秒一次的渲染不会影响 MessageList 或 PromptInput 的状态。

这里体现了 Ink 差量渲染的实际价值：即使定时器每秒触发重渲染，实际上只有 TaskPanel 那几行字符发生了变化，stdout 输出的 ANSI 序列量极小，不会引起其他区域的视觉闪烁。

---

## 11.7 多 Agent 协作视图

多 Agent 模式（swarm 模式）是 Claude Code 的高级特性：主 Agent 在执行复杂任务时，可以派生出多个子 Agent 并发工作，每个子 Agent 拥有独立的上下文和工具集。第5章里提到了这个调度机制，这里我们关注它的界面呈现。

### 子 Agent 的视图策略

每个子 Agent 在技术上是一个独立的 Agent 循环实例。它们需要自己的"消息流展示区域"，否则所有子 Agent 的输出混入主 REPL 的消息列表会造成严重混乱。

Claude Code 支持两种视图策略，取决于运行环境：

第一种是"分屏模式"，适用于 iTerm2 或 tmux 环境。每个子 Agent 的 REPL 渲染在一个独立的终端分屏里，主 Agent 的 REPL 在主窗格，子 Agent 各占一个小窗格。这种方式视觉上最清晰，但依赖终端模拟器的分屏 API。

第二种是"in-process 模式"，适用于不支持分屏的环境。子 Agent 的 REPL 作为一个独立的 React 子树在同一个进程内渲染，但在物理终端上占据不同的屏幕区域（通过绝对定位 ANSI 序列实现）。主 REPL 的左侧或底部区域显示"活跃子 Agent 数量"和每个子 Agent 的简要状态（当前执行的工具名、进度指示符）。

### 权限请求的代理机制（Leader Permission Bridge）

在多 Agent 模式下，权限确认出现了一个新问题：子 Agent 执行工具时可能需要权限确认，但子 Agent 没有自己的权限对话框（它们不显示完整的 REPL 界面）。

解决方案是"权限代理桥"（leader permission bridge）：子 Agent 的权限请求通过进程间消息传递（或同进程内的 Promise 传递，取决于运行模式）转发给主 Agent 的 REPL。主 REPL 显示权限对话框时，会明确标注这个请求来自哪个子 Agent（显示子 Agent 的任务描述和 ID），用户做出决策后，结果通过同样的通道返回给子 Agent 的 `canUseTool()` Promise。

```typescript
// Conceptual permission bridge for sub-agents
interface LeaderPermissionBridge {
  // Sub-agent calls this to request permission
  requestPermission(
    agentId: string,
    agentDescription: string,
    tool: Tool,
    params: unknown
  ): Promise<PermissionDecision>

  // Leader REPL calls this to deliver a decision back to the waiting sub-agent
  deliverDecision(agentId: string, decision: PermissionDecision): void
}
```

这个设计保持了权限确认的集中化：无论有多少个子 Agent 在运行，用户始终只在一个地方（主 REPL）做权限决策，不需要关注哪个终端窗格处于焦点状态。

### 协作状态的视觉表达

当多个子 Agent 并发工作时，主 REPL 的消息列表不会显示子 Agent 内部的消息流（那些消息只在子 Agent 自己的视图里显示）。主 REPL 显示的是"任务级别"的事件：子 Agent 被派生时追加一条 `SystemMessage`（"已派生子任务：修复 test/utils.ts 里的类型错误"），子 Agent 完成时追加一条结果摘要（"子任务完成：已修复 3 个类型错误"）。

这让主 REPL 的消息流保持在"用户需要看到的层次"，而不是被子 Agent 的内部执行细节淹没。

---

## 11.8 会话记录搜索与导航

在一个长会话里，用户可能需要回溯之前的某条消息——比如找到某次工具调用的输出，或者定位模型之前给出的某段代码。

### Ctrl+R 触发搜索模式

按下 `Ctrl+R`，REPL 进入搜索模式。这个模式与普通输入模式的区别是：

PromptInput 切换为"搜索输入框"，占位符文字从 `What can Claude help with?` 变为 `Search messages...`。用户的键入会触发实时过滤，而不是积累到按 Enter 时提交。

MessageList 进入"搜索结果模式"，所有不匹配当前搜索词的消息会降低对比度（gray out），匹配的消息高亮显示并把匹配的文字标记出来。

```typescript
// Simplified search mode state
interface SearchState {
  active: boolean
  query: string
  matches: Array<{ messageId: string; matchStart: number; matchEnd: number }>
  currentMatchIndex: number  // which match is currently "focused"
}
```

### 模糊搜索的实现

搜索使用与 typeahead 相同的模糊匹配逻辑，但作用对象是消息文本内容而不是命令名称。对于 `AssistantMessage`，搜索其文字内容；对于 `ToolUseMessage`，搜索工具名和参数；对于 `HumanMessage`，搜索用户输入的原始文字。

`TombstoneMessage`（压缩后的占位符）不参与搜索，因为它的原始内容已经不可用。

### 导航与滚动联动

找到匹配结果后，`Up`/`Down` 键在多个匹配之间跳转，MessageList 同步滚动到当前聚焦的匹配消息位置。

这里的滚动是精确定位而不是简单的"滚到底部"：即使目标消息在很久以前，虚拟列表也会准确计算出该消息的垂直偏移量，直接跳转过去，不需要逐行扫描。这就是为什么虚拟列表要维护精确的消息高度估算——不只是为了渲染效率，也是为了支持随机访问定位。

```typescript
// Scroll to a specific message by ID
function scrollToMessage(messageId: string, messages: Message[]) {
  const targetIndex = messages.findIndex(m => m.id === messageId)
  if (targetIndex === -1) return

  // Compute exact vertical offset from the start of the list
  const offset = messages
    .slice(0, targetIndex)
    .reduce((sum, msg) => sum + estimateMessageHeight(msg), 0)

  setScrollOffset(offset)
}
```

### 搜索结束后的状态恢复

按 `Escape` 退出搜索模式，REPL 恢复到普通状态：消息列表的 gray-out 效果消失，滚动位置回到搜索进入时的位置（不会因为搜索中途的跳转而改变"之前正在看的地方"）。

这个"状态恢复"依赖进入搜索模式时保存的快照：`searchEntryScrollOffset` 记录了进入搜索之前的滚动位置，退出时直接 restore。

---

## 11.9 关键 Hook 依赖

REPL.tsx 大量使用自定义 hook 来管理各个关注点，避免把所有逻辑堆在一个巨大的函数里。这些 hook 是第13章（自定义 Hooks 深度解析）的主要研究对象，这里先做一个概览，建立整体印象。

`useLogMessages` 负责把 QueryEngine 的 AsyncGenerator 流转化为 React 状态，内部包含批处理逻辑和消息规范化，本章 11.2 节已详细讨论。

`useCommandQueue` 处理斜杠命令的执行队列。斜杠命令（如 `/clear`、`/compact`）不走正常的 Agent 循环，而是直接修改 REPL 状态或触发特定操作。这个 hook 维护一个"待执行命令"队列，按序执行，避免命令之间的竞态条件。

`useTextInput` 封装了 PromptInput 的完整状态：当前文本、光标位置、是否在粘贴模式、历史记录指针。它暴露一组操作函数（`insertChar`、`deleteChar`、`moveCursor`、`submitInput`），PromptInput 组件只负责把键盘事件翻译成对这些函数的调用。

`useTypeahead` 实现了补全候选列表的状态管理，包括触发条件检测、候选数据获取（异步）、模糊过滤、选中项追踪。

`useCanUseTool` 是权限决策的核心 hook。它持有一个挂起的权限请求队列，暴露 `requestPermission` 函数给 Agent 循环调用，暴露 `pendingPermission` 状态给 `PermissionDialog` 渲染，暴露 `decide` 函数给对话框的按钮事件处理。三者通过 Promise 链串联，形成异步握手。

`useReplBridge` 处理 REPL 的远程同步，主要用于多 Agent 模式下主 Agent 和子 Agent 之间的状态同步，以及权限请求代理。

这些 hook 的分工体现了一个重要的设计原则：REPL.tsx 本身应该是一个"组装者"，把各个 hook 暴露的状态和操作函数传递给对应的子组件，而不是自己包含业务逻辑。这让大约 3000 行的文件里，逻辑真正分布在各个 hook 里，REPL.tsx 主要负责数据流的"接线"工作。

---

## 关键要点

本章覆盖了 REPL.tsx 这个 3000 行核心组件的六个主要方面。

消息显示管线是整个 REPL 性能的关键。StreamEvent 经过批处理合并、规范化为 Message 类型、再通过虚拟列表按需渲染，三道处理确保了即使在高速流式输出时界面也不卡顿。理解这条管线，也就理解了为什么 Claude Code 的输出感觉"流畅但不闪烁"。

PromptInput 的复杂性超出表面。历史导航的"可编辑历史"设计、`@` 文件引用的提交时展开、括号粘贴保护，每一个都是针对真实使用场景的精心权衡。

权限对话框采用"中断-等待"模型，通过 Promise 将异步的用户决策嫁接到同步的 Agent 循环控制流中。三种权限决策（永久、临时、拒绝）对应了不同的信任层级和用户意图。

TaskPanel 的轻量化设计体现了"存在感控制"的用户体验思路：始终存在但默认收起，失败时主动突出，正常运行时退居背景。

多 Agent 协作视图的核心挑战是权限确认的集中化。无论子 Agent 在哪里运行，权限请求都汇聚到主 REPL，通过 leader permission bridge 实现。

会话搜索（Ctrl+R）和虚拟列表的结合让长会话中的历史导航成为可能，精确的垂直偏移计算让"跳转到任意历史消息"做到了 O(1) 的界面响应。

从第10章的 Ink 框架原理，到本章的 REPL 组件实践，你现在完整看到了"React 组件树如何变成终端界面"的全貌。下一章我们将深入研究负责 UI 之外的另一个核心子系统：上下文压缩与记忆管理。


<!-- file: 第12章-组件库与设计系统.md -->

# 第 12 章：组件库与设计系统

## 本章导读

读完本章，你应该能够：

1. 说出 `src/components/` 下各子目录的分工，知道去哪里找消息渲染代码、权限对话框代码和底层 UI 原语
2. 理解设计系统层（`design-system/`）的四个核心原语，以及它们如何被上层组件组合使用
3. 追踪一条 AssistantMessage 从模型输出流到终端字符的渲染路径，理解 Markdown 渲染与流式追加是如何协同工作的
4. 解释权限对话框的通用结构，以及各工具专属 UI 是如何覆盖默认布局的
5. 理解终端主题系统的颜色降级策略，知道 `useTheme()` 背后发生了什么
6. 读懂 FuzzyPicker 的完整实现逻辑，并能将其作为模板新增类似的通用交互组件

---

Claude Code 有将近 390 个 UI 相关的源文件，全部住在 `src/components/` 里。数量看起来吓人，但这些文件有非常清晰的层次：最底层是与业务无关的设计系统原语，中间层是消息渲染和权限对话框这两个核心 UI 场景，顶层是 StatusBar、TaskPanel、Cost 展示这类全局装饰性组件。

这一章的目标不是逐文件讲解，而是给你一张可以实际使用的地图——当你想修改某个 UI 行为时，你知道去哪里找，找到了之后知道怎么读。

---

## 12.1 目录结构：各司其职

`src/components/` 的一级子目录反映了 UI 关注点的天然分层：

```
src/components/
├── design-system/      # Low-level UI primitives: Dialog, Tabs, FuzzyPicker, ThemedBox
├── messages/           # Rendering for each message type in the conversation
├── permissions/        # Tool permission confirmation dialogs
├── agents/             # Multi-agent UI: teammate views, sub-agent status
├── mcp/                # MCP server management UI
├── PromptInput/        # User input field (covered in Chapter 11)
├── StatusBar.tsx       # Bottom status bar
├── TaskPanel.tsx       # Task list / todo panel
└── Cost.tsx            # Token usage and cost display
```

理解这个分层有一个实践意义：**不同子目录的代码有不同的稳定性预期**。`design-system/` 最稳定，你几乎不需要改它；`messages/` 和 `permissions/` 中度稳定，新增工具时需要在这里同步扩展；`agents/` 和 `mcp/` 是相对年轻的目录，还在随功能演进。

### messages/ —— 对话流的视觉层

这个目录里，每种消息类型都有对应的渲染组件：

- `AssistantMessage.tsx` — 模型回复，含 Markdown 渲染和流式追加
- `ToolUseMessage.tsx` — 工具调用发起时的展示（命令、参数）
- `ToolResultMessage.tsx` — 工具执行完成后的结果展示
- `UserMessage.tsx` — 用户输入的回显
- `SystemMessage.tsx` — 系统通知、分隔符等非对话内容

上层的 `MessageList.tsx` 负责遍历对话历史，根据每条消息的 `type` 字段派发到对应的渲染组件。这是一个典型的策略模式（Strategy Pattern）——`MessageList` 只管分发，具体如何渲染每种消息是各渲染组件自己的事。

### permissions/ —— 工具权限的把关窗口

每个工具在请求权限时都会渲染一个对话框。这个目录里既有通用的 `PermissionDialog.tsx`，也有工具专属的覆盖实现（比如 `BashPermission.tsx`、`FileEditPermission.tsx`）。通用组件负责布局骨架和键盘快捷键，专属组件负责填充工具特有的参数展示细节。

### design-system/ —— 底层 UI 积木

这里的组件没有任何业务知识，只做一件事：提供在终端里可用的、经过主题感知包装的通用交互原语。上层所有 UI 都用这里的积木拼装。

---

## 12.2 设计系统原语

设计系统层只有四个核心组件，但它们是整个 UI 层的基础。

### Dialog：终端里的弹窗模拟

`src/components/design-system/Dialog.tsx`

Web 端的弹窗很自然，因为有 z-index 和绝对定位。终端里没有这些，Dialog 用的是 Ink 的 `Box` 组件加 `borderStyle` prop 画出一个带边框的矩形，然后通过 Yoga 的 Flexbox 布局让它浮现在内容上方（实际上是通过条件渲染覆盖当前视口，而不是真正的 z-index 层叠）。

Dialog 对外暴露三个 slot：标题区、内容区、按钮区，分别对应 `title`、`children`、`actions` 三个 props。消费方只需要传内容，布局和边框风格由 Dialog 统一管理。

### Tabs：键盘驱动的标签页切换

`src/components/design-system/Tabs.tsx`

在 `/config` 命令的配置界面里，你看到的水平标签页就来自这个组件。它用反色（inverted color）高亮当前选中的标签，响应键盘的 ← 和 → 键切换。

```typescript
// Usage example in a config screen
<Tabs
  items={['Model', 'Permissions', 'Theme']}
  selectedIndex={activeTab}
  onChange={setActiveTab}
/>
```

Tabs 的实现有一个值得注意的细节：它不直接调用 `useInput`，而是接受一个 `onKeyPress` 回调，让父组件决定是否把键盘事件传下来。这种设计让 Tabs 可以在复杂的嵌套键盘焦点场景中正确工作——父组件在某个子组件持有焦点时可以暂停向 Tabs 传递键盘事件，避免意外的标签切换。

### ThemedBox：带颜色感知的 Box 封装

`src/components/design-system/ThemedBox.tsx`

这是 Ink `Box` 组件的主题感知封装。它做两件事：第一，从当前主题 context 读取颜色变量，把 `variant` prop（如 `"info"、"warning"、"error"`）翻译成具体的颜色值；第二，根据终端颜色能力自动选择合适的颜色编码（Truecolor、256色或 16色 ANSI），而不是把颜色值硬编码在组件内部。

```typescript
// Consumers specify semantic intent, not raw color values
<ThemedBox variant="error" padding={1}>
  {errorMessage}
</ThemedBox>
```

这个抽象的价值在于：当用户在一个只支持 16 色的终端（比如某些 SSH 环境）里运行 Claude Code 时，UI 不会出现乱码色块，而是优雅降级到最接近的 ANSI 颜色。

### FuzzyPicker：通用模糊搜索选择器

`src/components/design-system/FuzzyPicker.tsx`

这是设计系统里最复杂也最通用的组件，用于命令补全、文件路径选择、MCP 工具选择等需要"从一批选项里快速找到目标"的所有场景。下一节会专门深入讲解它的实现。

---

## 12.3 消息渲染系统

对话流里每条消息的渲染逻辑差异很大，但底层处理模式是统一的：`MessageList` 根据消息类型分发，各渲染组件负责"把这种消息以最合适的方式呈现给用户"。

### AssistantMessage：从流到屏幕

`src/components/messages/AssistantMessage.tsx`

模型的回复有三个独特挑战：它是流式到达的（token 一个接一个）；它包含 Markdown 语法；它可能非常长。

**流式渲染**不是等所有 token 到达再一次性渲染，而是每收到一个 token 就触发一次 React 状态更新，把新字符追加到当前文本末尾。这实现了"打字机"视觉效果。但这也意味着 Markdown 解析必须能处理"半途而废"的语法——当用户看到 ` ``` ` 三个反引号时，后续的代码块语法还没到，渲染器需要保持一个"等待中"的状态而不是报错。

**Markdown 渲染**不依赖任何浏览器 DOM API，而是用 Ink 的 `Text` 和 `Box` 组件手工实现各种 Markdown 元素的终端等价物：`# 标题` 变成 bold + color，`**粗体**` 变成 `chalk.bold()`，代码块变成带背景色边框的 `Box`，并对主流语言做语法高亮（用 `chalk` 上色而不是 CSS class）。

**截断策略**针对超长内容：当消息内容超过一定行数时，只展示前 N 行，并在末尾渲染一个 `[展开全部]` 的交互提示。用户按 Enter 即可展开完整内容。这个机制防止了一条超长的代码块把整个终端视口都撑满。

### ToolUseMessage：让工具调用可读

`src/components/messages/ToolUseMessage.tsx`

这个组件的核心设计决策是：不同工具的参数结构差别很大，一个通用的 JSON 展示永远不如专门为每种工具定制的布局直观。

因此 ToolUseMessage 内部有一个工具类型到子渲染器的映射：

- BashTool 的参数展示为带深色背景的代码框，突出命令字符串本身
- FileReadTool 展示文件路径和（如果指定了范围）行号区间
- FileEditTool 展示将要应用的 diff，新增行用绿色、删除行用红色
- AgentTool 展示子 agent 的任务描述和配置摘要，并显示"正在启动子 agent..."的进度状态

这个设计与权限对话框系统中的"专属 UI"模式是一致的：通用外壳 + 工具专属渲染器。

### ToolResultMessage：成功与失败的视觉区分

`src/components/messages/ToolResultMessage.tsx`

结果展示的核心是视觉上的即时反馈：成功用绿色边框，失败用红色边框，用户不需要读文字就能判断一个工具调用的结果。

失败的结果会完整展示错误信息，因为错误内容通常是用户和模型诊断问题的关键线索，不能截断。成功的结果则会在内容过长时折叠，因为大多数情况下模型已经在 AssistantMessage 里解读了工具输出，用户不需要看完整的原始内容。

有一个特殊情况：当 FileReadTool 读取的是图片文件时，`ToolResultMessage` 会调用 ASCII Art 转换模块，把图片降级为字符画展示。虽然细节损失很大，但至少让用户知道"这里读了一张图"。

---

## 12.4 权限对话框模式

每次工具请求权限，用户都会看到一个对话框。这个对话框既要让用户快速判断"这个操作安全吗"，又要能在高频调用场景下不让用户感到烦躁（支持快捷键快速通过）。

### 通用结构

所有权限对话框共享同一个布局骨架（`src/components/permissions/PermissionDialog.tsx`）：

```
┌─────────────────────────────────────────┐
│  [工具名] 想要 [操作摘要]               │
├─────────────────────────────────────────┤
│  参数详情                               │
│  （危险参数用红色标注）                 │
├─────────────────────────────────────────┤
│  [y] 允许一次  [a] 永久允许  [n] 拒绝  │
└─────────────────────────────────────────┘
```

快捷键映射固定：`y` 允许一次、`a` 永久允许（加入白名单）、`n` 拒绝并告知模型。这三个键位经过精心选择：`y/n` 是英语里 yes/no 的首字母，`a` 对应 always。

### 工具专属 UI

通用对话框框架处理布局、按钮和键盘处理，但"参数详情"区域由各工具自己的 Permission 组件接管：

BashTool 的权限 UI 会完整展示命令字符串，并且对命令进行初步的危险性分析。如果命令包含 `rm -rf`、`sudo`、`curl ... | sh` 等高风险模式，会在命令上方用红色显示警告标语。对于需要在沙盒之外运行的命令（比如修改系统级配置），还会显示额外的沙盒警告。

FileEditTool 的权限 UI 展示的不是参数的 JSON 表示，而是将要应用的 diff——因为用户关心的是"文件会被改成什么样"，而不是 `old_string`/`new_string` 这两个字段的字面内容。

AgentTool 的权限 UI 重点展示子 agent 的任务描述和将要获得的工具权限列表，让用户在启动一个相对自主的子 agent 之前能看清楚它被授权做什么。

---

## 12.5 主题系统：尊重用户的终端

Claude Code 不强制使用固定的颜色方案，而是尽力适配用户已有的终端颜色配置。这个"尊重"体现在两个层面：检测终端能力做颜色降级，检测终端背景色做明暗切换。

### 颜色能力降级

不是所有终端都支持 Truecolor（24位 RGB 颜色）。主题系统在启动时检测当前终端的颜色能力，按以下优先级选择颜色编码方式：

1. **Truecolor**（`\x1B[38;2;r;g;bm`）：现代终端（iTerm2、Windows Terminal、大多数 Linux 终端模拟器）支持，能精确表达任意 RGB 颜色
2. **256色**（`\x1B[38;5;nm`）：较老的终端仍然普遍支持，颜色数量有限但够用
3. **16色 ANSI**：最基本的颜色支持，所有终端都能处理
4. **无颜色**：在完全不支持颜色的环境（某些 CI 管道、串口终端）里，退回纯文字

降级是自动的，组件不需要感知。组件只管向 `ThemedBox` 或 `useTheme()` 声明"我需要一个 error 颜色"，主题系统负责把这个语义颜色翻译成当前终端能理解的编码。

### 明暗主题感知

Claude Code 在启动时尝试检测终端背景色。检测方法是发送一个 ANSI OSC 查询序列，请求终端报告当前背景色，然后根据亮度计算结果（luminance）判断是亮色背景还是暗色背景。如果终端不响应这个查询（许多终端不支持），则回退到暗色主题作为默认值。

切换的结果不是"整体换肤"，而是调整颜色变量的基调——暗色背景下高亮颜色更亮、文字颜色更浅；亮色背景下反之。所有组件通过 `useTheme()` hook 消费当前的颜色变量，因此背景感知切换对组件代码是透明的。

---

## 12.6 深入解析：FuzzyPicker

FuzzyPicker 是设计系统里最值得深入阅读的一个组件，因为它完整体现了"终端 UI 组件"的设计模式：泛型 props 接口、受控状态、键盘驱动的交互、虚拟列表优化。理解它之后，你就掌握了在 Claude Code UI 层新增类似组件的全套方法论。

### Props 接口设计

FuzzyPicker 是泛型的，它不关心列表项的具体类型：

```typescript
// Simplified FuzzyPicker interface
interface FuzzyPickerProps<T> {
  // The full list of items to search from
  items: T[]
  // How to extract a searchable string from an item
  itemToString: (item: T) => string
  // How to render a single item row
  renderItem: (item: T, isSelected: boolean, matchedRanges: Range[]) => React.ReactNode
  // Called when user confirms a selection
  onSelect: (item: T) => void
  // Called when user presses Escape
  onCancel: () => void
  // Optional initial filter text
  initialQuery?: string
}
```

`itemToString` 和 `renderItem` 的分离是关键设计决策。`itemToString` 给模糊搜索算法用，提取纯文本；`renderItem` 给 UI 渲染用，可以展示任意富格式内容。同一个列表项，搜索时看的是文字，展示时看的是颜色、图标、描述等额外信息。

`matchedRanges` 参数告诉渲染器哪些字符是匹配命中的——这样渲染器可以用高亮色标注匹配片段，让用户直观地看到为什么这条结果被选出来了。

### 内部状态

```typescript
// Internal state of FuzzyPicker
const [filterText, setFilterText] = useState(initialQuery ?? '')
const [selectedIndex, setSelectedIndex] = useState(0)

// Derived: filtered and scored results
const results = useMemo(
  () => fuzzySearch(items, filterText, itemToString),
  [items, filterText, itemToString]
)
```

`filterText` 和 `selectedIndex` 是仅有的两个状态。`results` 是派生值，由 `useMemo` 计算，只在 `filterText` 或 `items` 变化时重新计算。这个分离确保了：用户移动光标（只改 `selectedIndex`）不会触发重新搜索；用户输入字符（改 `filterText`）会重新搜索，但同时把 `selectedIndex` 重置回 0（因为结果列表变了，之前的选中位置可能无效）。

### 键盘处理逻辑

FuzzyPicker 对每次键盘事件的处理分为三类：

```typescript
useInput((input, key) => {
  if (key.upArrow) {
    // Move selection up, clamp at 0
    setSelectedIndex(i => Math.max(0, i - 1))
    return
  }
  if (key.downArrow) {
    // Move selection down, clamp at results length
    setSelectedIndex(i => Math.min(results.length - 1, i + 1))
    return
  }
  if (key.return) {
    // Confirm selection if there are results
    if (results[selectedIndex]) {
      onSelect(results[selectedIndex].item)
    }
    return
  }
  if (key.escape) {
    onCancel()
    return
  }
  if (key.backspace || key.delete) {
    // Remove last character from filter
    setFilterText(t => t.slice(0, -1))
    setSelectedIndex(0)
    return
  }
  // Any printable character: append to filter
  if (input) {
    setFilterText(t => t + input)
    setSelectedIndex(0)
  }
})
```

值得注意的是最后一个分支：所有不被前面规则拦截的"可打印字符"，都追加到 filterText。这意味着用户不需要先点击输入框再输字，打开 FuzzyPicker 之后直接输入，就是在过滤列表。这是终端 UI 中"键盘优先"设计思想的典型体现。

### 虚拟列表优化

当选项数量超过终端高度时，FuzzyPicker 不会渲染所有结果（那会撑破视口或引起大量滚动），而是只渲染一个固定高度的"窗口"（比如 10 行），并在用户上下移动时平移这个窗口。

```typescript
// Calculate which slice of results to render
const windowSize = 10
const windowStart = Math.max(
  0,
  Math.min(selectedIndex - Math.floor(windowSize / 2), results.length - windowSize)
)
const visibleResults = results.slice(windowStart, windowStart + windowSize)
```

这个计算让选中项尽量保持在窗口中央，只有在接近列表两端时才贴边。实现非常简单，但对用户来说体验是"选中项始终可见"，没有意外的光标消失。

### 模糊搜索算法

FuzzyPicker 内部使用 `fuse.js` 做模糊匹配。Fuse.js 的核心是 Bitap 算法（也叫 Shift-Or 算法），它能在允许有限编辑距离的情况下找到子串匹配，并给每个匹配结果计算一个分数（越接近精确匹配，分数越高）。结果按分数降序排列，分数相同时保留原始顺序。

Fuse.js 还能返回每个匹配结果中命中字符的位置区间（`includeMatches: true`），这正是 `renderItem` 的 `matchedRanges` 参数的数据来源。

---

## 12.7 如何扩展：新增组件的操作路径

如果你需要为一个新工具添加 UI 支持，通常需要在以下地方做扩展：

**添加工具调用的展示逻辑**：在 `src/components/messages/ToolUseMessage.tsx` 里，找到工具类型到子渲染器的映射，添加新工具对应的展示格式。如果新工具的展示逻辑超过 30 行，考虑把它抽取成一个独立文件放在 `messages/` 目录下。

**添加权限对话框**：在 `src/components/permissions/` 下新建一个与工具同名的文件（如 `MyToolPermission.tsx`），实现工具专属的参数展示区域。然后在通用的 `PermissionDialog.tsx` 里注册这个组件，让它在该工具请求权限时被使用。

**添加新的设计系统原语**：如果你发现自己在多个地方重复写了相同的交互模式（比如一个带搜索的下拉列表），提取它到 `design-system/` 目录，并用 `ThemedBox` 封装颜色，用 `useTheme()` 读取当前主题变量。

**不要做的事**：不要在 `messages/` 或 `permissions/` 里引入 `design-system/` 之外的新依赖来解决样式问题。终端 UI 的颜色和布局问题几乎总是能用 `ThemedBox`、`Box`、`Text` 和主题变量的组合解决。

---

## 关键要点

`src/components/` 的结构是职责分层的：`design-system/` 提供与业务无关的 UI 原语，`messages/` 和 `permissions/` 是最常需要扩展的业务 UI 层，顶层的 StatusBar 等组件负责全局状态展示。

消息渲染系统的核心是策略模式：`MessageList` 根据消息类型分发，每种消息类型有专属渲染组件。AssistantMessage 的流式渲染和 Markdown 解析是最复杂的部分，ToolUseMessage 和 ToolResultMessage 则依赖工具类型做专属展示。

权限对话框的通用框架（布局 + 快捷键）和工具专属 UI（参数展示区域）是分离的。快捷键固定为 y/a/n，这个设计有助于用户建立肌肉记忆，在高频权限请求场景中减少认知负担。

主题系统对组件是透明的：组件只声明语义颜色意图，`useTheme()` 和 `ThemedBox` 负责把意图翻译成当前终端能理解的颜色编码，自动处理 Truecolor/256色/16色 ANSI 的降级。

FuzzyPicker 是学习"终端 UI 组件设计模式"的最佳模板：泛型 props 分离搜索逻辑与渲染逻辑，极简的内部状态，键盘优先的交互，虚拟列表处理大数据集。新增类似组件时，可以以它为起点。


<!-- file: 第13章-Hooks层业务逻辑桥梁.md -->

# 第 13 章：Hooks 层：业务逻辑桥梁

## 本章导读

读完本章，你应该能够：

1. 说清楚 `src/hooks/` 目录的整体职责模型，以及为什么 REPL.tsx 需要把业务逻辑下沉到这一层
2. 追踪 `useCanUseTool.tsx` 的三路权限决策路径，理解投机分类器和用户对话框如何通过 `Promise.race` 竞争
3. 解释 `useLogMessages.ts` 的批处理机制，明白为什么流式 token 不能每个都触发一次 `setState`
4. 理解 `useCommandQueue.ts` 如何保证斜杠命令的串行执行，以及 `LocalJSXCommand` 是如何把 React 元素注入消息流的
5. 读懂 `useTextInput.ts` 的光标与选区状态机，以及它是如何处理 IME 中文输入的
6. 解释 `useTypeahead.tsx` 的命令模式和文件模式两套补全路径的差异
7. 理解 `useReplBridge.tsx` 的双向同步模型，知道本地 REPL 和远程客户端之间的数据流向
8. 区分 `toolPermission/` 三个权限处理器各自的使用场景

---

第 11 章在介绍 REPL.tsx 时多次提到"这里通过某个 hook 实现"，然后略过了细节。这种处理方式是有意为之的——如果在讲 REPL 结构的同时把每个 hook 都展开，篇幅会失控，而且会把两件不同的事混在一起：REPL 的结构（用什么数据、触发什么操作）和 hook 的实现（数据如何到达、操作如何发出）。

这一章就是补齐那些"略过的细节"。

`src/hooks/` 目录约有 100 个文件，是 REPL.tsx 的"基础设施层"。这一层的核心价值在于分离关注点：REPL.tsx 只关心用什么，hook 只关心怎么做。后端系统（QueryEngine、命令注册表、权限系统）完全不知道 React 的存在，hook 层是让它们和 React 世界互相理解的翻译器。

一个很直观的类比是 TCP/IP 的分层模型：REPL.tsx 是应用层，hooks 是传输层，底层系统是网络层。每一层只和相邻层打交道，不需要了解其他层的内部实现。这种分层带来的好处是双向的——你可以在不改动 REPL.tsx 的情况下优化 hook 的实现，也可以在不改动底层系统的情况下调整 React 侧的状态管理策略。

---

## 13.1 Hooks 层的整体角色

在开始逐个介绍 hook 之前，先建立一个统一的理解框架。

`src/hooks/` 里的文件承担的不是同一种职责。有些 hook 是"数据桥"，把非 React 世界的数据流搬运到 React 状态（`useLogMessages`）；有些是"操作桥"，把用户交互转化为对底层系统的调用（`useCommandQueue`）；有些是"状态机"，封装复杂的本地 UI 状态（`useTextInput`）；还有些是"策略路由器"，根据当前运行模式选择不同的处理路径（`useCanUseTool`）。

无论哪种类型，它们都遵循同一个设计原则：hook 内部可以有任何复杂性，但对外暴露的接口必须简单。REPL.tsx 调用这些 hook 时，不应该需要理解任何底层细节。

这也解释了为什么 Claude Code 的 hooks 层这么厚重——3000 行的 REPL.tsx 对应的是大约 100 个 hook 文件，这个比例反映了开发者有意地把复杂性"藏"进 hook 层，保持顶层组件的可读性。

---

## 13.2 useCanUseTool.tsx：权限决策中枢

在阅读这个文件之前，需要一个警告：`useCanUseTool.tsx` 是 React Compiler 的输出文件，而不是手写代码。React Compiler 会把普通的 React 代码转换为高度优化的版本，其中包括大量的 `_c()` 缓存调用、临时变量和展开的条件分支。如果你直接打开这个文件，会看到类似这样的代码：

```typescript
// React Compiler generated output — do not try to read this as idiomatic React
const _c = useMemo();
const $ = _c(24);
let t0;
if ($[0] !== permissionGranted) {
  t0 = (t1 = computeCanUseToolResult(...))
  $[0] = permissionGranted;
  $[1] = t1;
} else {
  t1 = $[1];
}
```

这不是人写的，也不需要一行一行地读懂。理解它的正确方式是看它"在做什么"，而不是"怎么写的"。

### 三路策略路由

`useCanUseTool` 实现的核心是 `CanUseToolFn` 类型的函数，这个函数会被注入到 `ToolUseContext`，供整个 REPL 树消费。它的职责是：当任意工具请求执行权限时，决定该批准、拒绝还是让用户决定。

决策逻辑的第一步是确定"谁来决定"。Claude Code 有三种运行模式，对应三条完全不同的权限处理路径：

```typescript
// Strategy routing based on current execution mode
function useCanUseTool(): CanUseToolFn {
  const mode = useExecutionMode()

  if (mode === 'coordinator') {
    // Forward permission requests to the leader agent
    return useCoordinatorPermissions()
  }

  if (mode === 'swarm-worker') {
    // Proxy permission requests via IPC to the leader
    return useSwarmPermissions()
  }

  // Default: interactive REPL mode, show dialog to user
  return useInteractivePermissions()
}
```

协调者模式（coordinator）下，当前实例是多 Agent 任务的协调者。它收到的权限请求不由自己决定，而是转发给"领导者" Agent，等待对方的批准信号回来。

群组工作者模式（swarm-worker）下，当前实例是群组任务的一个工作单元。它通过 IPC（进程间通信）把权限请求代理给领导者，整个过程对上层代码透明——工具调用方不需要知道权限决策是本地发生的还是跨进程发生的。

默认的交互模式（interactive）就是普通用户在 REPL 里看到的那个流程：弹出对话框，等待用户点击允许或拒绝。

### 交互模式的完整决策流程

交互模式下的权限决策是最复杂的一条路径，值得完整追踪一遍。

第一步，工具调用自己的 `checkPermissions()` 方法。每个工具都实现了这个方法，可以在这里执行自定义的前置检查（比如检查文件路径是否在允许的目录范围内）。如果工具的 `checkPermissions()` 直接返回"允许"，整个流程就此结束，无需进一步询问。

第二步，检查 `settings.json` 里的 `allow` / `deny` 规则。用户可以通过 `/config` 命令预设规则，比如"总是允许对 `src/` 目录下的文件读操作"或"总是拒绝对 `~/.ssh/` 的任何访问"。这一步如果命中规则，同样直接返回结果。

第三步，如果前两步都没有定论，进入"竞速"阶段。这是整个决策流程里最有意思的设计：

```typescript
// Race between speculative auto-approval and user dialog
const decision = await Promise.race([
  speculativeClassifier(tool, args, { timeoutMs: 2000 }),
  waitForUserDialog(tool, args)
])
```

`speculativeClassifier` 是一个投机分类器。它的逻辑是：对于某些明显低风险的操作（比如只读取一个普通代码文件），没有必要打断用户，可以自动批准。分类器会在 2000 毫秒内给出判断，如果它先于用户点击给出了"自动批准"的结论，用户可能根本没看到弹窗就结束了（或者看到弹窗一闪而过）。

如果 2000 毫秒内分类器无法自动处理（比如命令风险较高），用户的手动确认就成了最终决定。用户点击"允许一次"、"总是允许"或"拒绝"，决策返回。

### PermissionDecisionReason 的九种状态

每次权限决策都会附带一个 `PermissionDecisionReason`，记录"是什么原因导致了这个决策"。这个枚举有 9 种值：

`settings-allow` 和 `settings-deny` 对应配置文件规则命中。`coordinator-allow` 和 `coordinator-deny` 对应协调者模式下领导者的决策。`speculative-allow` 对应投机分类器的自动批准。`interactive-allow-once`、`interactive-allow-always`、`interactive-deny` 对应用户在对话框里的三个操作选项。`worker-proxy` 对应群组工作者通过 IPC 代理的情况。

这九种状态不仅用于日志和审计，也直接影响后续行为——比如 `interactive-allow-always` 会触发把该规则写入 `settings.json` 的操作，下次遇到相同工具调用时直接命中 `settings-allow`，不再询问。

---

## 13.3 useLogMessages.ts：消息流桥梁

`src/hooks/useLogMessages.ts` 解决的是一个经典的"异步世界和同步世界的阻抗匹配"问题：QueryEngine 工作时持续发出 `StreamEvent`，这是一个异步事件流；React 的状态更新是同步触发的，渲染是批量执行的。如何在两者之间搭一座桥，让 REPL 能流畅显示流式内容，是这个 hook 的核心设计问题。

### 订阅与生命周期

hook 初始化时，通过 `AbortController` 信号订阅 QueryEngine 的事件流。AbortController 的作用是生命周期管理——当组件卸载或当前 query 被中断时，AbortController 发出取消信号，消费循环干净地退出，不会在已卸载的组件上调用 `setState` 触发 React 警告。

```typescript
// Lifecycle-bound subscription to the QueryEngine event stream
function useLogMessages(sessionId: string) {
  const [messages, setMessages] = useState<Message[]>([])
  const abortRef = useRef<AbortController | null>(null)

  useEffect(() => {
    const controller = new AbortController()
    abortRef.current = controller

    subscribeToQueryEvents(sessionId, controller.signal, (events) => {
      // Batch update: apply multiple events in a single setState call
      setMessages(prev => events.reduce(applyStreamEvent, prev))
    })

    return () => controller.abort()
  }, [sessionId])

  return messages
}
```

### 批处理机制

这里有一个性能问题值得深究。模型在流式输出时，每产出一个 token 就触发一次 `StreamEvent`。一个中等速度的模型每秒可以产出 30 到 60 个 token。如果每个 token 都触发一次 `setMessages`，就会每秒产生 30 到 60 次 React 重渲染。在终端环境里，Ink 的渲染代价比 DOM 渲染更重，这个频率会让界面明显卡顿。

解决方案是在 16 毫秒（一帧的时间）内收集所有到达的事件，然后把它们合并为一次 `setState`。实现上用的是 `requestAnimationFrame` 或者 `setInterval(fn, 16)` 作为"帧边界"的信号：

```typescript
// Accumulate events between frame boundaries, then flush as a single update
const pendingEvents = useRef<StreamEvent[]>([])

useEffect(() => {
  const flush = () => {
    if (pendingEvents.current.length === 0) return
    const events = pendingEvents.current.splice(0)
    setMessages(prev => events.reduce(applyStreamEvent, prev))
  }

  const frameId = setInterval(flush, 16)
  return () => clearInterval(frameId)
}, [])
```

用户感知到的是连续的文字流，底层实现是每帧最多触发一次渲染。这是一个用"轻微的延迟"换取"界面流畅性"的典型权衡，16 毫秒的延迟对人眼完全不可感知。

### 消息规范化

`applyStreamEvent` 函数负责把协议层的 `StreamEvent` 翻译成 UI 层的 `Message` 格式。这个函数是一个纯函数，接受当前消息列表和一个新事件，返回更新后的消息列表。

不同类型的 StreamEvent 对应不同的处理逻辑：文本 token 事件会找到当前正在生成的 `AssistantMessage` 并追加内容；工具调用开始事件会创建新的 `ToolUseMessage`；工具执行完成事件会把对应的 `ToolResultMessage` 追加进来；会话压缩事件则会把一段消息范围替换为 `TombstoneMessage`。

这个设计把"如何响应事件"的知识集中在 `applyStreamEvent` 里，hook 本身不需要理解业务语义，只负责调度。

---

## 13.4 useCommandQueue.ts：斜杠命令调度

斜杠命令（`/help`、`/compact`、`/config` 等）看起来只是普通文本输入，但它们需要一套独立的执行机制：命令可能需要做异步操作，命令执行期间不应该再执行另一条命令，命令的输出（有时是 React 元素）需要被注入消息流显示。`useCommandQueue.ts` 封装了这整套机制。

### 入队与调度

REPL.tsx 通过这个 hook 获得一个 `enqueueCommand(input: string)` 函数。当用户提交输入时，REPL 先检查输入是否以 `/` 开头，如果是，就调用 `enqueueCommand` 而不是直接提交给 QueryEngine。

"队列"这个设计选择是为了防止并发执行。考虑这样一个场景：`/config` 命令打开了配置界面，用户还没退出，又触发了另一个命令。如果允许并发，两条命令会同时改动 REPL 状态，产生难以预料的结果。队列保证了前一条命令完全执行完毕之后，下一条才开始。

```typescript
// Command queue: ensure sequential execution
function useCommandQueue() {
  const queue = useRef<PendingCommand[]>([])
  const isRunning = useRef(false)

  const processNext = useCallback(async () => {
    if (isRunning.current || queue.current.length === 0) return
    isRunning.current = true

    const { input, resolve } = queue.current.shift()!
    try {
      await executeCommand(input)
    } finally {
      isRunning.current = false
      resolve()
      processNext() // Kick off the next command if any
    }
  }, [])

  const enqueueCommand = useCallback((input: string) => {
    return new Promise<void>(resolve => {
      queue.current.push({ input, resolve })
      processNext()
    })
  }, [processNext])

  return { enqueueCommand }
}
```

### 命令查找与执行

`executeCommand` 内部调用 `findCommand(input)` 从命令注册表里查找匹配的命令定义。命令注册表在第 8 章有完整介绍，这里只需要知道它是一个以命令名为 key 的 Map，每个值是包含 `name`、`description`、`run` 方法的命令对象。

`findCommand` 支持前缀匹配，所以 `/comp` 会匹配到 `/compact`（如果没有歧义的话）。找到命令后，调用 `command.run(args, context)` 执行，其中 `context` 是 `ToolUseContext`，让命令可以访问当前会话的完整上下文。

### LocalJSXCommand 的特殊处理

命令的执行结果有两种形态。大多数命令只产生副作用（比如 `/clear` 清空历史），或者通过修改全局状态来改变界面。但有一类命令的结果是 React 元素——这类命令实现了 `LocalJSXCommand` 接口：

```typescript
// Commands that return React elements for inline display
interface LocalJSXCommand extends Command {
  run(args: string[], ctx: ToolUseContext): JSX.Element | Promise<JSX.Element>
}
```

`/help` 命令是典型的例子：它不修改任何状态，只是返回一个格式化好的帮助文本 React 元素。`useCommandQueue` 检测到返回值是 React 元素时，会把它包装成一条 `SystemMessage` 注入消息列表，让它像普通消息一样显示在对话流里。

命令执行完成后，hook 调用 `notifyCommandLifecycle(uuid, 'completed')` 通知生命周期系统。这个通知机制让其他部分（比如 StatusBar 的"正在执行命令..."指示器）可以响应命令的开始和结束事件，而不需要直接耦合到命令执行逻辑。

---

## 13.5 useTextInput.ts：输入框状态机

`PromptInput` 组件（第 11 章简要介绍过）是用户和 Claude Code 交互的主要入口。它的所有本地状态都由 `useTextInput.ts` 管理。这个 hook 比看起来复杂——因为它在一个没有浏览器 DOM 的环境里，用纯 JavaScript 实现了一套完整的文本编辑器状态机。

### 状态模型

hook 维护的状态包含以下字段：

```typescript
interface TextInputState {
  value: string           // Current input text content
  cursorPosition: number  // Cursor index in Unicode code points
  selectionStart: number  // Selection range start (or -1 if no selection)
  selectionEnd: number    // Selection range end
  history: string[]       // Command history list
  historyIndex: number    // Current history navigation position
  isComposing: boolean    // IME composition in progress flag
  yankBuffer: string      // Yank (cut) buffer for Ctrl+K / Ctrl+Y
}
```

`cursorPosition` 用的是 Unicode 码点索引而不是字节索引。这个区别对中文用户很重要——一个汉字在 UTF-8 里是 3 个字节，但只占 1 个"字符位置"。光标的视觉位置和实际的字符移动都应该以码点为单位，否则在中英文混排时光标会"跳"。

### 键盘事件处理

对键盘事件的处理是这个 hook 代码量最大的部分。主要的按键逻辑：

方向键负责光标移动。`←` 和 `→` 按码点移动一个字符，`Home` / `End` 跳到行首行尾。对于多行输入，`↑` 和 `↓` 需要计算换行符的位置，找到上下行的对应列位置。这个计算不复杂，但需要小心处理"当前行比目标行短"的边界情况——此时光标应该停在目标行的末尾而不是越界。

`Ctrl+A` 和 `Ctrl+E` 是 Emacs 风格的快捷键，分别跳到行首和行尾。这是终端编辑器的传统约定，熟悉命令行的用户会自然使用它们。

`Ctrl+K` 删除从光标位置到行尾的所有内容，并把删除的文字存入 `yankBuffer`（"剪切"操作）。`Ctrl+Y` 把 `yankBuffer` 的内容粘贴到当前光标位置。这对 Emacs 用户来说很熟悉，对其他用户来说是一个不常用但有时很有价值的快捷键。

`↑` 和 `↓` 在没有选区时触发历史导航。`historyIndex` 从 `-1`（表示"当前新输入"）往历史方向递增。当用户按 `↑` 时，如果 `historyIndex` 是 `-1`，先把当前输入文本保存起来（以便按 `↓` 回来时恢复），然后显示最近一条历史记录。再按 `↑` 继续往前翻。按 `↓` 向前翻回来，回到 `-1` 时恢复刚才保存的输入。

`Enter` 提交输入，`Shift+Enter` 插入软换行。这个区分让多行输入成为可能——用户可以用 `Shift+Enter` 撰写多段提问，用 `Enter` 最终提交。

### IME 中文输入处理

IME（输入法编辑器）是终端里处理中文输入的一个挑战。在 Web 环境里，浏览器提供了 `compositionstart` / `compositionend` 事件来标识 IME 组合过程。在 Ink 的终端环境里，没有这些原生事件，只有原始的按键序列。

`isComposing` 标志的作用是在 IME 组合过程中暂停某些快捷键的响应。比如，当用户正在输入拼音时（如 `zhong`），这段拼音字母在"组合完成"之前不应该触发"移动光标"操作。`useTextInput` 通过检测特定的控制序列来判断 IME 状态，设置 `isComposing` 为 `true`，然后在收到组合确认序列后把结果字符插入 `value` 并清除 `isComposing` 标志。

---

## 13.6 useTypeahead.tsx：命令与文件补全

当用户在输入框里打 `/` 或 `@` 时，REPL 会弹出一个补全面板，显示匹配的候选项。这个功能的实现分成两层：`useTypeahead.tsx` 负责数据逻辑（计算候选列表），`FuzzyPicker` 组件（第 12 章介绍过）负责渲染。

### 触发模式识别

hook 首先需要判断当前处于哪种补全模式：

```typescript
// Detect completion mode from current input prefix
function detectCompletionMode(value: string, cursorPosition: number) {
  const textUpToCursor = value.slice(0, cursorPosition)

  if (textUpToCursor.startsWith('/')) {
    return { mode: 'command', prefix: textUpToCursor.slice(1) }
  }

  const atIndex = textUpToCursor.lastIndexOf('@')
  if (atIndex !== -1) {
    return { mode: 'file', prefix: textUpToCursor.slice(atIndex + 1) }
  }

  return { mode: 'none', prefix: '' }
}
```

`@` 的检测用 `lastIndexOf` 而不是 `indexOf`，因为输入里可能有多个 `@`（引用多个文件），补全应该针对光标最近的那个 `@` 之后的内容。

### 命令模式补全

命令模式下，候选列表来自命令注册表。hook 拿到注册表里所有可用命令的列表，然后用 FuzzyPicker 的匹配算法过滤和排序：

用户输入的前缀不需要精确匹配命令名，而是模糊匹配。比如输入 `cmp` 可以匹配 `compact`，因为这三个字母按顺序出现在 `compact` 里。FuzzyPicker 的匹配算法会给每个候选项计算一个匹配分数，分数越高排名越靠前。

命令的描述文字也参与匹配。如果用户输入 `history`，即使没有叫 `history` 的命令，也可能匹配到描述里包含"history"的 `/search-history` 命令。这让不记得精确命令名的用户也能通过语义搜索找到想要的功能。

### 文件模式补全

文件模式下，补全逻辑更复杂，因为需要和文件系统交互：

```typescript
// File completion: read directory and filter results
async function getFileCompletions(prefix: string) {
  const dirPath = path.dirname(prefix) || '.'
  const filePrefix = path.basename(prefix)

  const entries = await fs.readdir(dirPath, { withFileTypes: true })

  return entries
    .filter(entry => !entry.name.startsWith('.'))          // Hide dotfiles
    .filter(entry => !isGitIgnored(path.join(dirPath, entry.name)))  // Respect .gitignore
    .filter(entry => entry.name.startsWith(filePrefix))    // Match current prefix
    .map(entry => ({
      label: entry.name,
      value: path.join(dirPath, entry.name),
      isDirectory: entry.isDirectory()
    }))
}
```

路径的解析是递进式的——用户输入 `@src/` 时，补全切换到 `src/` 目录列出其子项；输入 `@src/hooks/use` 时，只列出 `src/hooks/` 里以 `use` 开头的文件。目录项在选择后会自动追加 `/` 而不是直接完成，让用户可以继续往下层导航。

`.gitignore` 中排除的文件不出现在补全列表里。这是一个实用的设计决策——用户通常不想引用 `node_modules/`、`dist/` 这类目录里的文件。

### Hook 的返回接口

```typescript
// The interface returned by useTypeahead
interface TypeaheadResult {
  items: CompletionItem[]   // Current candidate list
  selectedIndex: number     // Highlighted item index
  isVisible: boolean        // Whether the completion panel should show
  accept: () => void        // Confirm and insert the selected item
  dismiss: () => void       // Close the completion panel
}
```

REPL.tsx 把 `items` 和 `isVisible` 传给 FuzzyPicker 组件渲染，把 `accept` 和 `dismiss` 绑定到对应的键盘事件（Tab / Esc）。数据逻辑和渲染的分离让替换补全 UI 实现变得容易——只要新 UI 接受相同的 props，就可以无缝替换 FuzzyPicker，而不需要改动 `useTypeahead` 里的任何逻辑。

---

## 13.7 useReplBridge.tsx：远程客户端同步

Claude Code 有一个相对鲜为人知的功能：支持远程客户端（比如移动端 App 或 Web 界面）连接到正在运行的 REPL 会话，查看对话内容，甚至发送输入。`useReplBridge.tsx` 是本地 REPL 侧的同步逻辑。

### 双向数据流

桥接的工作方向是双向的：

本地变化推送到远程。消息列表更新、输入框内容变化、权限对话框出现/消失——这些本地状态变化都需要增量同步给远程客户端。hook 通过 `useEffect` 监听相关状态，在检测到变化时调用 `src/bridge/` 模块发送差量更新。

远程操作注入本地。远程客户端可以发送文字输入或触发操作，这些来自远程的"命令"需要被注入本地 REPL 的执行流。hook 订阅桥接层的入站消息，把收到的远程输入转化为本地 `enqueueCommand` 调用，就像用户在本地键盘上打了同样的内容。

```typescript
// Bidirectional bridge: local -> remote and remote -> local
function useReplBridge() {
  const { messages, inputValue } = useReplState()
  const { enqueueCommand } = useCommandQueue()

  // Outbound: push local state changes to remote clients
  useEffect(() => {
    bridge.sendUpdate({ type: 'messages', data: messages })
  }, [messages])

  useEffect(() => {
    bridge.sendUpdate({ type: 'input', data: inputValue })
  }, [inputValue])

  // Inbound: receive remote commands and inject into local queue
  useEffect(() => {
    const unsubscribe = bridge.onRemoteCommand((cmd) => {
      enqueueCommand(cmd.input)
    })
    return unsubscribe
  }, [enqueueCommand])
}
```

### 增量更新策略

把整个消息列表在每次变化时全量发送给远程客户端代价太高。特别是对话进行了一段时间之后，消息列表可能已经有几百条记录，每次追加一条消息就全量传输是不合理的。

实际实现用的是增量协议：每条消息有一个单调递增的序列号，远程客户端本地也维护一份消息列表，桥接层只传输远程客户端还没有的新消息（基于序列号差）和发生了变化的消息（基于内容哈希）。这让同步开销保持在 O(变化量) 而不是 O(历史总量)。

桥接功能并非 Claude Code 的核心使用场景，大多数用户不会直接感知到它的存在。但它作为扩展点的存在，让 Claude Code 的交互模式可以超越单一终端窗口的限制。

---

## 13.8 toolPermission/ 子目录：三个权限处理器

`src/hooks/toolPermission/` 是 13.2 节里三路策略的具体实现所在地。前面我们从 `useCanUseTool` 的角度描述了路由逻辑，这一节深入每个处理器的内部。

### coordinatorPermissions.ts

协调者模式下，当前实例是多 Agent 任务的协调者。它的权限处理逻辑是：收到工具权限请求时，把请求序列化（工具名、参数、请求 ID）通过特定的消息通道发送给领导者 Agent；然后阻塞等待，直到收到领导者返回的批准或拒绝信号；用收到的决策作为权限检查的结果返回。

这里有一个值得注意的实现细节：等待领导者响应是一个异步操作，而且领导者可能很慢（它可能在等待自己的用户输入，或者在处理其他事情）。超时处理是必要的——如果等待时间超过阈值，处理器会升级为"向用户展示错误提示"，而不是无限等待。

```typescript
// Coordinator: forward request and await leader decision
async function coordinatorCanUseTool(
  tool: Tool,
  args: unknown,
  ctx: ToolUseContext
): Promise<PermissionResult> {
  const requestId = generateRequestId()

  await sendToLeader({ type: 'permission-request', tool: tool.name, args, requestId })

  const result = await waitForLeaderDecision(requestId, { timeoutMs: 30000 })

  if (result === null) {
    // Timeout: fail safe by denying
    return { allow: false, reason: 'coordinator-deny' }
  }

  return {
    allow: result.approved,
    reason: result.approved ? 'coordinator-allow' : 'coordinator-deny'
  }
}
```

### interactivePermissions.tsx

这是大多数用户每天面对的权限处理器，实现了第 13.2 节描述的完整决策流程。它的独特之处在于需要渲染 UI——权限对话框是一个 React 组件，而这个处理器是在 React 外部（hook 的回调里）被调用的。

这里的关键技术是"Promise 化的 React 渲染"。处理器创建一个 `Promise`，把 `resolve` 和 `reject` 函数存入 ref；然后设置一个状态标志，让 REPL.tsx 显示权限对话框，并把 `resolve` / `reject` 作为对话框的回调注入进去；当用户点击对话框上的按钮时，对话框调用对应的回调，`Promise` 解析，处理器拿到决策结果，对话框消失。

```typescript
// Interactive: bridge between async permission check and React dialog rendering
function useInteractivePermissions() {
  const [dialogState, setDialogState] = useState<DialogState | null>(null)

  const canUseTool: CanUseToolFn = useCallback(async (tool, args, ctx) => {
    // ... settings and tool.checkPermissions() checks first ...

    // Enter the speculative + dialog race
    return new Promise((resolve) => {
      // Set dialog state so REPL renders the permission dialog
      setDialogState({
        tool, args,
        onAllow: () => { setDialogState(null); resolve({ allow: true, reason: 'interactive-allow-once' }) },
        onAllowAlways: () => { setDialogState(null); /* write to settings.json */ resolve({ allow: true, reason: 'interactive-allow-always' }) },
        onDeny: () => { setDialogState(null); resolve({ allow: false, reason: 'interactive-deny' }) }
      })

      // Also start the speculative classifier in parallel
      speculativeClassifier(tool, args, { timeoutMs: 2000 }).then(result => {
        if (result?.autoApprove) {
          setDialogState(null)
          resolve({ allow: true, reason: 'speculative-allow' })
        }
      })
    })
  }, [])

  return { canUseTool, dialogState }
}
```

`dialogState` 被传给 REPL.tsx，由它决定是否渲染 `<PermissionDialog>`。这保持了数据流向的单向性——hook 不直接操控渲染，只更新状态，渲染是 REPL.tsx 响应状态变化的自然结果。

### swarmPermissions.ts

群组工作者模式下，处理器用 IPC（进程间通信）把权限请求代理给领导者。和协调者模式不同的是，这里的通信是跨进程的，不是在同一 JavaScript 进程内通过消息队列传递。

IPC 通信用的是标准输入输出流上的 JSON 消息协议。工作者进程写入一条 JSON 消息到 stdout，领导者进程（父进程）从子进程的 stdout 读取并处理，然后把决策写回子进程的 stdin，工作者进程读取结果。

```typescript
// Swarm worker: proxy permission request to parent process via IPC
async function swarmCanUseTool(tool: Tool, args: unknown): Promise<PermissionResult> {
  const requestId = generateRequestId()

  // Write permission request to stdout as IPC message
  process.stdout.write(JSON.stringify({
    type: 'ipc:permission-request',
    requestId,
    tool: tool.name,
    args
  }) + '\n')

  // Wait for leader's response on stdin
  const response = await readIpcResponse(requestId)

  return {
    allow: response.approved,
    reason: 'worker-proxy'
  }
}
```

这个设计的好处是简单——IPC 不需要任何额外的网络或共享内存基础设施，只用进程的标准流。代价是工作者进程在等待权限决策期间是阻塞的，无法处理其他任务。但对权限决策这种需要串行等待的场景，这个代价是可接受的。

---

## 关键要点

这一章覆盖了 `src/hooks/` 里最核心的六个 hook 和一个子目录。把它们放在一起，可以提炼出几条贯穿始终的设计原则。

**桥接而非嵌入。** 每个 hook 都是一座桥，连接 React 世界和非 React 世界。底层系统（QueryEngine、命令注册表、权限系统、进程间通信）不知道也不应该知道 React 的存在；hook 层负责翻译，把异步事件流转为 React 状态，把 React 的回调绑定映射为底层操作。

**批处理换流畅性。** `useLogMessages` 的 16ms 批处理是一个典型的性能工程决策：用轻微的、人眼无法感知的延迟，换取界面渲染频率从"每 token 一次"降到"每帧一次"。这种权衡在流式场景里几乎总是值得的。

**策略模式处理多路分支。** `useCanUseTool` 的三路路由、`useTypeahead` 的命令/文件双模式，都是策略模式的实际应用。核心逻辑（路由判断）和具体实现（各路策略）分离，让添加新的运行模式或新的补全类型只需要新增处理器，不需要修改路由代码。

**Promise 化异步等待。** `interactivePermissions.tsx` 里用 `Promise` + `resolve/reject` 的 ref 把"等待用户点击"这个异步操作变成一个返回 Promise 的函数。这个模式在需要"等待某个 UI 事件然后继续执行"的场景里非常有用，值得记住。

下一章将把目光转向 Claude Code 的多 Agent 协作系统，看看当多个 Claude 实例并行工作时，协调机制和状态同步是如何运作的。


<!-- file: 第14章-上下文构建与系统提示.md -->

# 第14章 上下文构建与系统提示

## 本章导读

每次你向 Claude Code 发出一条消息，模型收到的远不只是你打出的那行文字。它前面还有一段精心组装的"舞台布景"：系统提示（System Prompt）、当前目录与 Git 状态、各层级 CLAUDE.md 的内容、记忆文件的索引、以及对话历史在上下文窗口快满时被压缩后留下的摘要。本章带你深入这套组装流水线，看清每一块砖从哪里来、为什么要放在这里。

学完本章，你将能够：

1. 理解 `getUserContext()` 和 `getSystemContext()` 各自承担什么职责，以及为什么它们被设计为带 memoize 缓存的异步函数
2. 掌握 CLAUDE.md 文件的完整加载层级——从系统级 Managed 到用户级 User，再到项目级 Project 和本地私有 Local——以及文件如何通过 `@include` 指令互相引用
3. 逐段解读 `getSystemPrompt()` 的组装逻辑：哪些段落属于静态内容可被提示词缓存（Prompt Cache）共享，哪些段落必须放在动态边界之后
4. 了解 memdir 持久记忆系统（Auto Memory）如何将跨会话的用户偏好和项目背景注入上下文
5. 掌握上下文窗口的三种压缩策略：自动压缩（Auto Compact）、微压缩（Micro Compact）和时间触发压缩（Time-Based Micro Compact）——理解每种策略触发的条件与取舍

---

## 14.1 上下文变量的组装：getUserContext 与 getSystemContext

在每轮对话开始前，Claude Code 会收集两组上下文变量，分别由 `getUserContext()` 和 `getSystemContext()` 负责生成。二者定义在 `context.ts` 中，都使用 `lodash-es/memoize` 包裹以确保同一次会话内只计算一次。

### 14.1.1 getSystemContext：Git 快照

`getSystemContext` 负责收集与当前仓库状态相关的信息，核心是 Git 状态快照。

```typescript
// context.ts:116-150
export const getSystemContext = memoize(
  async (): Promise<{
    [k: string]: string
  }> => {
    // Skip git status in CCR (unnecessary overhead on resume) or when git instructions are disabled
    const gitStatus =
      isEnvTruthy(process.env.CLAUDE_CODE_REMOTE) ||
      !shouldIncludeGitInstructions()
        ? null
        : await getGitStatus()

    return {
      ...(gitStatus && { gitStatus }),
      ...(feature('BREAK_CACHE_COMMAND') && injection
        ? { cacheBreaker: `[CACHE_BREAKER: ${injection}]` }
        : {}),
    }
  },
)
```

`getGitStatus()` 则并发执行五个 Git 命令：

```typescript
// context.ts:61-77
const [branch, mainBranch, status, log, userName] = await Promise.all([
  getBranch(),
  getDefaultBranch(),
  execFileNoThrow(gitExe(), ['--no-optional-locks', 'status', '--short'], ...),
  execFileNoThrow(gitExe(), ['--no-optional-locks', 'log', '--oneline', '-n', '5'], ...),
  execFileNoThrow(gitExe(), ['config', 'user.name'], ...),
])
```

这五项信息拼接成一段描述性文本注入上下文，让模型在会话开始时就知道"现在在哪个分支、主分支叫什么、当前有哪些变更、最近五条提交是什么"。值得注意的是，`git status` 的输出有 2000 字符的截断上限（`MAX_STATUS_CHARS = 2000`），超出部分会附上提示，建议用 BashTool 运行 `git status` 获取完整信息。

设计上有两处值得关注的取舍：其一，Git 快照是"会话开始时的快照"，在对话进行中不会刷新，注释原文写道 "Note that this status is a snapshot in time, and will not update during the conversation"；其二，在远程（CCR）模式或用户禁用 Git 指令时跳过获取，以减少不必要的 I/O 开销。

### 14.1.2 getUserContext：CLAUDE.md 与当前日期

`getUserContext` 负责加载各层级 CLAUDE.md 文件，并附上今日日期：

```typescript
// context.ts:155-188
export const getUserContext = memoize(
  async (): Promise<{
    [k: string]: string
  }> => {
    const shouldDisableClaudeMd =
      isEnvTruthy(process.env.CLAUDE_CODE_DISABLE_CLAUDE_MDS) ||
      (isBareMode() && getAdditionalDirectoriesForClaudeMd().length === 0)

    const claudeMd = shouldDisableClaudeMd
      ? null
      : getClaudeMds(filterInjectedMemoryFiles(await getMemoryFiles()))

    setCachedClaudeMdContent(claudeMd || null)

    return {
      ...(claudeMd && { claudeMd }),
      currentDate: `Today's date is ${getLocalISODate()}.`,
    }
  },
)
```

`--bare` 模式（即 `CLAUDE_CODE_SIMPLE`）下不会自动扫描 CLAUDE.md，但如果用户通过 `--add-dir` 显式指定了额外目录，仍然会加载。这体现了 Claude Code 的一个设计原则：`--bare` 意味着"跳过我没有要求的内容"，而不是"忽略我明确要求的内容"。

注释还揭示了一个循环依赖的解决方案：`setCachedClaudeMdContent` 将结果缓存，供 `yoloClassifier.ts`（自动许可模式分类器）读取，而如果直接让后者导入 `claudemd.ts`，就会形成 `permissions/filesystem → permissions → yoloClassifier` 的循环引用。

---

## 14.2 CLAUDE.md 的层级加载机制

CLAUDE.md 的加载逻辑集中在 `utils/claudemd.ts`，这是 Claude Code 最复杂的文件之一，接近 1500 行。理解它的组织方式，是理解"指令从哪里来、优先级怎么排"的关键。

### 14.2.1 五层优先级体系

文件顶部的注释给出了最清晰的说明：

```
// utils/claudemd.ts:1-26
/**
 * Files are loaded in the following order:
 *
 * 1. Managed memory (/etc/claude-code/CLAUDE.md) - Global instructions for all users
 * 2. User memory (~/.claude/CLAUDE.md) - Private global instructions for all projects
 * 3. Project memory (CLAUDE.md, .claude/CLAUDE.md, and .claude/rules/*.md) - Instructions checked into the codebase
 * 4. Local memory (CLAUDE.local.md in project roots) - Private project-specific instructions
 *
 * Files are loaded in reverse order of priority, i.e. the latest files are highest priority
 */
```

加载顺序是从低优先级到高优先级——先 Managed，后 User，再 Project，最后 Local。因为它们最终会被拼接成一段文本，放在后面的内容自然让模型"更近"，优先级也就更高。

```mermaid
graph TD
    A["/etc/claude-code/CLAUDE.md<br/>Managed: 机构级策略"] --> E[最终 claudeMd 字符串]
    B["~/.claude/CLAUDE.md<br/>User: 个人全局指令"] --> E
    C["项目根/CLAUDE.md<br/>Project: 项目级指令"] --> E
    D["项目根/CLAUDE.local.md<br/>Local: 私有本地指令"] --> E
    E --> F["注入 getUserContext()"]
    style A fill:#e8f4f8
    style B fill:#d4edda
    style C fill:#fff3cd
    style D fill:#fce4ec
```

Project 类型还有两个变体：`CLAUDE.md` 直接放在项目根，以及 `.claude/CLAUDE.md`（隐藏目录下）；此外 `.claude/rules/*.md` 目录下的所有 `.md` 文件也会被扫描，用于按文件类型加载条件规则（通过前置 frontmatter 中的 `paths` 字段控制）。

### 14.2.2 目录遍历：从 CWD 向上走到根

`getMemoryFiles()` 的核心逻辑是从当前工作目录出发，一路向上遍历到文件系统根：

```typescript
// utils/claudemd.ts:850-934
let currentDir = originalCwd
while (currentDir !== parse(currentDir).root) {
  dirs.push(currentDir)
  currentDir = dirname(currentDir)
}

// Process from root downward to CWD
for (const dir of dirs.reverse()) {
  const projectPath = join(dir, 'CLAUDE.md')
  result.push(...(await processMemoryFile(projectPath, 'Project', ...)))
  const dotClaudePath = join(dir, '.claude', 'CLAUDE.md')
  result.push(...(await processMemoryFile(dotClaudePath, 'Project', ...)))
  // ...
}
```

收集路径时是从 CWD 向上（`dirs.push`），但处理时反转（`dirs.reverse()`），所以是从根目录向 CWD 方向处理。这意味着越靠近 CWD 的 CLAUDE.md 越晚被加载，也就越靠近最终文本的末尾，模型的注意力权重更高。

### 14.2.3 @include 指令：文件之间的跨引用

CLAUDE.md 支持用 `@path` 语法引用其他文件：

```markdown
<!-- 在 CLAUDE.md 中引用外部规则 -->
@./rules/typescript-guidelines.md
@~/shared-team-guidelines.md
```

`extractIncludePathsFromTokens` 函数用 `marked` 库对 Markdown 进行词法分析（lex），在文本节点中搜索符合 `@(路径)` 格式的引用，跳过代码块，最多递归 5 层（`MAX_INCLUDE_DEPTH = 5`）。被引用的文件以调用者为父节点，在 `processedPaths` 集合中去重，避免循环引用。

路径解析规则：`@path`（无前缀）等同于 `@./path`（相对路径）；`@~/...` 展开为家目录；`@/...` 为绝对路径。外部路径（超出项目 CWD 的文件）默认被忽略，需要用户在项目配置中明确批准。

### 14.2.4 内容处理管道

读取文件后，`parseMemoryFileContent` 对原始内容执行三项处理：

1. **解析 frontmatter**：剥离 `---` 包裹的 YAML 头，提取 `paths` 字段作为条件规则的 glob 模式
2. **剥离 HTML 注释**：用 `stripHtmlComments` 移除 `<!-- ... -->` 块，让作者可以在 CLAUDE.md 中加注释而不污染上下文
3. **截断 MEMORY.md 入口**：AutoMem 和 TeamMem 类型的文件有 200 行 / 25000 字节双重上限，超出时追加警告

最终，`getClaudeMds` 把所有文件拼接成一段带元数据的字符串，格式为：

```
Contents of /path/to/CLAUDE.md (project instructions, checked into the codebase):

[文件内容]

Contents of ~/.claude/CLAUDE.md (user's private global instructions for all projects):

[文件内容]
```

整段文本前缀为固定引导语：`"Codebase and user instructions are shown below. Be sure to adhere to these instructions. IMPORTANT: These instructions OVERRIDE any default behavior and you MUST follow them exactly as written."`

---

## 14.3 getSystemPrompt 的组装：从静态到动态

系统提示的完整组装逻辑位于 `constants/prompts.ts`，核心函数是 `getSystemPrompt`。它接收工具列表、模型名称和可选的 MCP 客户端配置，异步返回一个字符串数组，每个元素是提示词的一个"块"（block）。

### 14.3.1 整体结构：静态区与动态区

```typescript
// constants/prompts.ts:560-576
return [
  // --- Static content (cacheable) ---
  getSimpleIntroSection(outputStyleConfig),
  getSimpleSystemSection(),
  getSimpleDoingTasksSection(),
  getActionsSection(),
  getUsingYourToolsSection(enabledTools),
  getSimpleToneAndStyleSection(),
  getOutputEfficiencySection(),
  // === BOUNDARY MARKER ===
  ...(shouldUseGlobalCacheScope() ? [SYSTEM_PROMPT_DYNAMIC_BOUNDARY] : []),
  // --- Dynamic content (registry-managed) ---
  ...resolvedDynamicSections,
].filter(s => s !== null)
```

`SYSTEM_PROMPT_DYNAMIC_BOUNDARY` 是一个特殊的分隔符字符串（`'__SYSTEM_PROMPT_DYNAMIC_BOUNDARY__'`），它告诉下游的 API 层（`src/utils/api.ts` 中的 `splitSysPromptPrefix`）：前面的块可以用 `scope: 'global'` 跨用户共享 Prompt Cache，后面的块包含用户特定内容，不能缓存共享。

这个设计非常精妙。Anthropic 的 Prompt Cache（提示词缓存）以前缀匹配为粒度——只要前缀字节序列相同，API 就能命中缓存。把变化频率低的静态行为指令放在前面，把每次会话都不同的上下文（Git 状态、CLAUDE.md 内容、当前日期）放在后面，可以最大化缓存命中率，降低 token 计费成本。

代码注释对此有明确警告：`WARNING: Do not remove or reorder this marker without updating cache logic in: src/utils/api.ts (splitSysPromptPrefix) and src/services/api/claude.ts (buildSystemPromptBlocks)`。

### 14.3.2 静态区内容：各个功能段

静态区包含七个功能段，依次是：

**介绍段（getSimpleIntroSection）**：声明 Claude 的角色定位，包含防 URL 生成的安全提示，以及防止网络钓鱼的 `CYBER_RISK_INSTRUCTION`。

**系统段（getSimpleSystemSection）**：描述工具的运作机制（许可模式）、`<system-reminder>` 标签的语义，以及自动压缩机制——"The system will automatically compress prior messages in your conversation as it approaches context limits."

**任务执行段（getSimpleDoingTasksSection）**：这是最长的一段，包含反过度设计规则（不要添加没被要求的功能、不要添加无法发生场景的错误处理）、代码风格建议，以及在 `USER_TYPE === 'ant'`（内部 Anthropic 员工构建）时才出现的额外指导（如关于注释的详细规则、关于真实报告测试结果的要求）。

**操作谨慎段（getActionsSection）**：详细描述什么操作需要确认，包括不可逆操作（删除文件、强制推送）、影响共享系统的操作（推送代码、创建 PR）和上传到第三方服务。注意这里明确说明"用户批准一次不代表批准所有上下文"。

**工具使用段（getUsingYourToolsSection）**：指导模型优先使用专用工具（Read、Edit、Glob、Grep）而非 Bash，以及何时并行调用工具。REPL 模式下此段内容会精简。

**语气风格段（getSimpleToneAndStyleSection）**：禁止未被要求时使用 emoji、要求以 `file_path:line_number` 格式引用代码位置、以及冒号后不直接接工具调用等细节规则。

**输出效率段（getOutputEfficiencySection）**：内部构建与外部构建的内容差异明显。外部版本只要求简洁直接；内部版本是一大段关于如何向用户沟通的详细规范，包括"倒金字塔结构"（先说结论）、"避免语义回溯"等写作指导原则。

### 14.3.3 动态区：systemPromptSection 注册表

动态区通过一套 section 注册表机制管理，每个动态段都用 `systemPromptSection(name, factory)` 声明：

```typescript
// constants/prompts.ts:491-555
const dynamicSections = [
  systemPromptSection('session_guidance', () =>
    getSessionSpecificGuidanceSection(enabledTools, skillToolCommands),
  ),
  systemPromptSection('memory', () => loadMemoryPrompt()),
  systemPromptSection('env_info_simple', () =>
    computeSimpleEnvInfo(model, additionalWorkingDirectories),
  ),
  systemPromptSection('language', () =>
    getLanguageSection(settings.language),
  ),
  // ...
]
```

`systemPromptSection` 的核心价值是跨轮次缓存：一旦某个段的工厂函数在本次会话中已被计算，下次调用时直接返回缓存结果，不重新执行。这对 `loadMemoryPrompt()` 等涉及文件 I/O 的段尤为重要。

有一个特殊的 `DANGEROUS_uncachedSystemPromptSection`，用于 MCP 指令段：

```typescript
DANGEROUS_uncachedSystemPromptSection(
  'mcp_instructions',
  () => isMcpInstructionsDeltaEnabled()
    ? null
    : getMcpInstructionsSection(mcpClients),
  'MCP servers connect/disconnect between turns',
),
```

加 `DANGEROUS_` 前缀是因为不缓存会导致每轮都重新计算，破坏 Prompt Cache，但 MCP 服务器可能在会话中间连接或断开，不得不每次检查。

### 14.3.4 环境信息段：computeSimpleEnvInfo

`computeSimpleEnvInfo` 生成的环境信息段是你在每次对话中都能看到的：

```
# Environment
You have been invoked in the following environment:
 - Primary working directory: /path/to/project
 - Is a git repository: Yes
 - Platform: darwin
 - Shell: zsh
 - OS Version: Darwin 24.3.0
 - You are powered by the model named Claude Sonnet 4.6...
 - Assistant knowledge cutoff is August 2025.
```

模型的知识截止日期（knowledge cutoff）是通过 `getKnowledgeCutoff(modelId)` 按 canonical model ID 查表得到的，每次发布新模型时需要更新（代码中有 `// @[MODEL LAUNCH]: Add a knowledge cutoff date for the new model.` 标注）。

---

## 14.4 持久记忆：memdir 系统

Auto Memory（自动记忆）是 Claude Code 实现跨会话持久化的核心机制，相关代码集中在 `memdir/` 目录。

### 14.4.1 存储路径的解析层级

记忆文件的存储位置由 `getAutoMemPath()` 决定，其解析优先级如下：

```typescript
// memdir/paths.ts:223-235
export const getAutoMemPath = memoize(
  (): string => {
    const override = getAutoMemPathOverride() ?? getAutoMemPathSetting()
    if (override) {
      return override
    }
    const projectsDir = join(getMemoryBaseDir(), 'projects')
    return join(projectsDir, sanitizePath(getAutoMemBase()), AUTO_MEM_DIRNAME) + sep
  },
  () => getProjectRoot(),
)
```

默认路径格式为 `~/.claude/projects/<sanitized-git-root>/memory/`，其中 git 根目录经过路径净化（替换特殊字符为连字符）。这里有个细节：`getAutoMemBase()` 优先使用 `findCanonicalGitRoot()`，目的是让同一仓库的所有 worktree 共享同一个记忆目录（代码注释引用了 issue #24382）。

### 14.4.2 MEMORY.md：记忆索引文件

每个项目的记忆系统以 `MEMORY.md` 作为入口文件（index），限制为 200 行 / 25000 字节。`buildMemoryLines()` 生成的指令告诉模型如何维护这套系统：

- 每条记忆保存为独立文件（如 `user_role.md`, `feedback_testing.md`），使用固定的 frontmatter 格式（包含 name、description、type 字段）
- `MEMORY.md` 只是索引，每行一条指针格式为 `- [Title](file.md) — 一行摘要`
- 按语义（topic）而非时间（chronological）组织记忆
- 记忆类型（type）限制在四个分类：`user`（用户偏好）、`feedback`（行为反馈）、`project`（项目背景）、`reference`（参考信息）

明确禁止存入记忆的内容是："可以从当前项目代码派生出来的内容"（代码模式、架构、Git 历史）——这些从代码本身读取就够了，不应该重复存入记忆系统。

### 14.4.3 loadMemoryPrompt 的分发逻辑

`loadMemoryPrompt()` 是 `getSystemPrompt` 中 `memory` 段的工厂函数，它根据功能开关决定使用哪种记忆范式：

```typescript
// memdir/memdir.ts:419-507
export async function loadMemoryPrompt(): Promise<string | null> {
  const autoEnabled = isAutoMemoryEnabled()

  // KAIROS 日志模式：追加到日期命名的日志文件
  if (feature('KAIROS') && autoEnabled && getKairosActive()) {
    return buildAssistantDailyLogPrompt(skipIndex)
  }

  // TEAMMEM 模式：同时加载个人和团队记忆
  if (feature('TEAMMEM')) {
    if (teamMemPaths!.isTeamMemoryEnabled()) {
      return teamMemPrompts!.buildCombinedMemoryPrompt(...)
    }
  }

  // 默认：个人 auto memory
  if (autoEnabled) {
    return buildMemoryLines('auto memory', autoDir, ...).join('\n')
  }

  return null
}
```

注意此函数在 `systemPromptSection` 缓存下只会在每次会话启动时执行一次，因此它不会在运行中动态反映记忆文件的变化——这是有意为之的，避免系统提示在对话中途突然改变破坏 Prompt Cache。

---

## 14.5 上下文窗口管理：三种压缩策略

当对话历史越积越长，终将触及模型的上下文窗口上限。Claude Code 实现了三种不同粒度的压缩机制，从精细到粗暴依次应对不同场景。

```mermaid
flowchart TD
    A[每轮对话前\n检查 token 用量] --> B{是否超过\n微压缩阈值?}
    B -->|是| C[microcompactMessages\n微压缩：清空旧工具结果]
    B -->|否| D{是否超过\n自动压缩阈值?}
    C --> D
    D -->|是| E[autoCompactIfNeeded\n自动压缩：全局摘要]
    D -->|否| F[正常发送请求]
    E -->|成功| G[替换对话历史为摘要]
    E -->|连续失败3次| H[断路器：停止重试]
```

### 14.5.1 自动压缩（Auto Compact）

自动压缩是最彻底的方式，将整段对话历史提炼为结构化摘要，再用摘要替换原始消息，把 token 占用从几十万压到几千。

**触发阈值**的计算逻辑在 `autoCompact.ts`：

```typescript
// services/compact/autoCompact.ts:33-49
export function getEffectiveContextWindowSize(model: string): number {
  const reservedTokensForSummary = Math.min(
    getMaxOutputTokensForModel(model),
    MAX_OUTPUT_TOKENS_FOR_SUMMARY,  // 20,000
  )
  let contextWindow = getContextWindowForModel(model, getSdkBetas())
  return contextWindow - reservedTokensForSummary
}

export const AUTOCOMPACT_BUFFER_TOKENS = 13_000

export function getAutoCompactThreshold(model: string): number {
  const effectiveContextWindow = getEffectiveContextWindowSize(model)
  return effectiveContextWindow - AUTOCOMPACT_BUFFER_TOKENS
}
```

有效上下文窗口 = 模型最大上下文 - 为摘要输出预留的空间（20000 tokens）。自动压缩触发线 = 有效窗口 - 13000 tokens 缓冲。这个设计留出了充足的余量，确保压缩过程本身有足够空间完成。

**断路器（Circuit Breaker）**防止在无法恢复的情况下反复尝试：

```typescript
// services/compact/autoCompact.ts:68-71
const MAX_CONSECUTIVE_AUTOCOMPACT_FAILURES = 3

if (tracking?.consecutiveFailures >= MAX_CONSECUTIVE_AUTOCOMPACT_FAILURES) {
  return { wasCompacted: false }
}
```

注释中引用了真实数据："1,279 sessions had 50+ consecutive failures (up to 3,272) in a single session, wasting ~250K API calls/day globally"，说明这不是假想的问题，而是用生产数据支撑的必要保护。

**压缩摘要的结构**由 `getCompactPrompt()` 定义，要求模型生成一个包含九个部分的结构化摘要：主要请求与意图、技术概念、文件与代码片段、错误与修复、问题解决、所有用户消息、待办任务、当前工作，以及可选的下一步。

压缩完成后，`compactConversation` 还会执行一系列后处理：重新注入最近读取的文件（`createPostCompactFileAttachments`，最多 5 个，总预算 50000 tokens）、重新注入调用过的 skill（`createSkillAttachmentIfNeeded`）、重新注入计划文件（`createPlanAttachmentIfNeeded`），以及触发 pre/post compact 钩子。

### 14.5.2 微压缩（Micro Compact）

微压缩是更精细的策略，不重写整段历史，而是只清除已经不再需要的工具调用结果的内容，保留工具调用记录本身（让模型知道"这件事做过了"）但把详细输出替换为占位符，从而节省 token 而不损失任务上下文。

`microcompact.ts` 中定义了哪些工具的结果可以被压缩：

```typescript
// services/compact/microCompact.ts:41-50
const COMPACTABLE_TOOLS = new Set<string>([
  FILE_READ_TOOL_NAME,
  ...SHELL_TOOL_NAMES,
  GREP_TOOL_NAME,
  GLOB_TOOL_NAME,
  WEB_SEARCH_TOOL_NAME,
  WEB_FETCH_TOOL_NAME,
  FILE_EDIT_TOOL_NAME,
  FILE_WRITE_TOOL_NAME,
])
```

这些都是结果体积大但事后价值低的工具——读文件结果在文件内容不变时可以重新获取；Shell 命令输出通常只需要结论而不需要完整日志。

**Cached Micro Compact**（功能开关 `CACHED_MICROCOMPACT`）是微压缩的升级版，它不直接修改消息内容，而是通过 Anthropic API 的 `cache_edits` 机制在服务端删除缓存中的工具结果，这样本地消息列表不变，但发送给 API 的实际内容经过了精简，同时还能保持已有的 Prompt Cache 命中。这是通过 `pendingCacheEdits` 队列和 `pinCacheEdits` 机制实现的，在 API 请求发出前将清理指令附加到请求参数中。

### 14.5.3 时间触发微压缩（Time-Based Micro Compact）

当用户离开一段时间再回来时，服务端的 Prompt Cache 已经超过 5 分钟失效了——此时即使发送完整的消息历史，也不会命中缓存。既然缓存已冷，不如顺势把旧的工具结果清掉，减少实际发送的 token 数量：

```typescript
// services/compact/microCompact.ts:422-444
export function evaluateTimeBasedTrigger(
  messages: Message[],
  querySource: QuerySource | undefined,
): { gapMinutes: number; config: TimeBasedMCConfig } | null {
  const config = getTimeBasedMCConfig()
  if (!config.enabled || !querySource || !isMainThreadSource(querySource)) {
    return null
  }
  const lastAssistant = messages.findLast(m => m.type === 'assistant')
  const gapMinutes =
    (Date.now() - new Date(lastAssistant.timestamp).getTime()) / 60_000
  if (gapMinutes < config.gapThresholdMinutes) {
    return null
  }
  return { gapMinutes, config }
}
```

触发后，它会保留最近 N 个工具结果（`keepRecent`，防止清空过多导致模型失去当前工作上下文），清空其余的：

```typescript
const keepSet = new Set(compactableIds.slice(-keepRecent))
const clearSet = new Set(compactableIds.filter(id => !keepSet.has(id)))
// 把 clearSet 中的工具结果内容替换为 '[Old tool result content cleared]'
```

这种策略与 Cached Micro Compact 互斥：时间触发意味着缓存已冷，不需要也不应该用 cache_edits（那是为保留热缓存设计的）。

---

## 14.6 整体流水线：从用户消息到 API 请求

了解了各个组件后，让我们把整个上下文构建流水线串起来。

```mermaid
sequenceDiagram
    participant U as 用户消息
    participant Q as query.ts
    participant MC as microcompactMessages
    participant AC as autoCompactIfNeeded
    participant SP as getSystemPrompt
    participant UC as getUserContext
    participant SC as getSystemContext
    participant API as Claude API

    U ->> Q: 进入 query 循环
    Q ->> MC: 微压缩检查
    MC -->> Q: 清理旧工具结果
    Q ->> AC: 自动压缩检查
    AC -->> Q: 若触发，替换历史为摘要
    Q ->> SP: 获取系统提示（已缓存）
    Q ->> UC: 获取用户上下文（已缓存）
    UC -->> Q: claudeMd + currentDate
    Q ->> SC: 获取系统上下文（已缓存）
    SC -->> Q: gitStatus
    Q ->> API: 发送完整请求
    API -->> Q: 流式响应
```

三个缓存层（`getSystemPrompt`、`getUserContext`、`getSystemContext`）都使用 `memoize`，在同一次会话中只计算一次。这与压缩后缓存失效的机制形成了补充：压缩发生时，`resetGetMemoryFilesCache` 会清除 CLAUDE.md 的缓存，让下一次获取能读取到最新的文件状态（虽然通常内容相同），同时也让 `InstructionsLoaded` 钩子以 `'compact'` 而非 `'session_start'` 为原因触发。

---

## 本章小结

Claude Code 的上下文构建是一项精心设计的工程，在每次用户发消息前悄悄完成。它的几个核心设计原则贯穿始终：

**缓存优先**：静态内容放在系统提示的前半段，动态内容放在边界之后，最大化 Prompt Cache 的命中率，直接降低 API 成本。三个上下文函数（`getUserContext`、`getSystemContext`、`getSystemPrompt` 的各段）都用 memoize 避免重复计算。

**层级覆盖**：CLAUDE.md 的五层加载（Managed→User→Project→Local）给了不同角色控制 AI 行为的权限，越靠近用户/项目的指令优先级越高，越靠近系统的指令提供基础约束。

**渐进压缩**：上下文窗口快满时，微压缩清除低价值工具结果；更满时，自动压缩将整段历史提炼为摘要；在用户离开后回来时，时间触发微压缩利用缓存已冷的窗口机会顺势清理。三种策略形成梯度防御。

**持久记忆**：Auto Memory 系统把用户偏好、项目背景等跨会话知识保存到本地文件，通过 MEMORY.md 索引注入每次对话，让 Claude Code 能记住你是谁、你喜欢怎么工作。

理解了这套机制，你在编写 CLAUDE.md、配置 Auto Memory、或遭遇"context limit"时，都会有更清晰的判断依据——知道哪里能优化，哪里是设计约束。

参见第5章的 query 循环，了解上下文在每轮 `runQuery` 调用中如何被实际使用；参见第7章了解许可模式如何影响工具段的内容。


<!-- file: 第15章-MCP协议集成.md -->

# 第15章 MCP协议集成

## 本章导读

本章深入解析 Claude Code 如何通过模型上下文协议（Model Context Protocol，MCP）与外部工具服务器协作。阅读完本章，你将能够：

1. 理解 MCP 解决了什么问题，以及它与直接内置工具的根本区别
2. 掌握 MCP 服务器的配置体系：本地、用户、项目、企业四个作用域的优先级规则
3. 了解五种传输层类型（stdio、SSE、HTTP Streamable、WebSocket、SDK）及其适用场景
4. 理解 `connectToServer` 函数如何建立连接、协商能力、注册心跳检测
5. 深入 `MCPTool` 包装器的设计：MCP 工具如何变成 Claude Code 工具系统中的一等公民
6. 掌握 `mcp__serverName__toolName` 命名约定及其在权限检查中的作用
7. 了解 OAuth 认证流程，以及 needs-auth 缓存如何避免重复认证检测
8. 理解 MCP 资源（Resources）与工具（Tools）的区别，以及资源 URI 方案

---

## 15.1 MCP 是什么，为什么需要它

在构建 AI 编码助手时，有一个根本性的张力：Claude 需要访问种类繁多的外部能力——查询数据库、调用 REST API、操作 Git 仓库、读写 Slack 消息……但把所有这些逻辑都硬编码进 Claude Code 本身，既不现实也不可持续。

MCP 的核心思路是：**把能力的实现者（服务器）与能力的消费者（客户端，即 Claude Code）分离开**，用一套标准化协议连接二者。服务器可以由任何人以任何语言编写，只要遵守协议约定，Claude Code 就能发现并使用它暴露的工具、资源和提示词模板。

协议本身基于 JSON-RPC 2.0，定义了三类核心原语：

- **工具（Tools）**：可被调用的函数，有结构化的输入 schema 和结构化的输出
- **资源（Resources）**：可读取的数据，通过 URI 标识，类似文件系统
- **提示词模板（Prompts）**：预定义的提示词片段，供 Claude 在特定场景下复用

从架构上看，Claude Code 扮演 MCP 客户端的角色：

```mermaid
graph LR
    subgraph "Claude Code 进程"
        A[Claude API] --> B[Tool System]
        B --> C[MCPTool 包装器]
        C --> D[MCP Client]
    end

    subgraph "传输层"
        D -- stdio --> E[子进程]
        D -- HTTP/SSE --> F[远程服务]
        D -- WebSocket --> G[WS 服务]
    end

    subgraph "MCP 服务器"
        E --> H[本地服务器]
        F --> I[云端服务器]
        G --> J[IDE 插件]
    end
```

"为什么不直接内置工具？"这是个好问题。内置工具（如 `BashTool`、`ReadTool`）在编译期确定，调用路径短、权限模型简单。MCP 工具则是运行时发现的——用户可以在配置文件里增删服务器，Claude Code 无需重新编译就能获得新能力。这种动态扩展性是 MCP 的核心价值所在。

---

## 15.2 配置体系：谁的服务器

### 15.2.1 四个作用域

Claude Code 从四个来源加载 MCP 服务器配置，代码位于 `.src/services/mcp/config.ts`。优先级从低到高：

| 作用域 | 存储位置 | 说明 |
|--------|----------|------|
| plugin | 插件系统 | 插件携带的服务器，最低优先级 |
| user | `~/.claude.json` 中的 `mcpServers` | 用户全局配置 |
| project | `.mcp.json`（从 CWD 向上查找） | 项目级配置，可提交到版本库 |
| local | 项目本地配置 | 不提交到版本库的本地配置 |
| enterprise | 企业管理的 `managed-mcp.json` | 优先级最高，若存在则独占控制权 |

合并逻辑直接体现在 `getClaudeCodeMcpConfigs` 函数的最后几行：

```typescript
// Merge in order of precedence: plugin < user < project < local
const configs = Object.assign(
  {},
  dedupedPluginServers,
  userServers,
  approvedProjectServers,
  localServers,
)
```

后合并的覆盖先合并的，同名服务器以 local 为准。

企业模式有独特行为：一旦检测到 `managed-mcp.json` 文件存在（`doesEnterpriseMcpConfigExist()` 用 `memoize` 缓存这个结果避免重复 I/O），其他所有作用域直接被忽略。

### 15.2.2 配置格式

`.mcp.json` 的典型结构：

```json
{
  "mcpServers": {
    "github": {
      "type": "stdio",
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-github"],
      "env": {
        "GITHUB_PERSONAL_ACCESS_TOKEN": "${GITHUB_TOKEN}"
      }
    },
    "slack": {
      "type": "http",
      "url": "https://mcp.slack.com/api/v1",
      "headers": {
        "Authorization": "Bearer ${SLACK_BOT_TOKEN}"
      }
    },
    "filesystem": {
      "type": "sse",
      "url": "http://localhost:8080/sse"
    }
  }
}
```

注意 `${GITHUB_TOKEN}` 这种语法——配置加载时会调用 `expandEnvVarsInString` 展开环境变量。如果变量未设置，不会报错中止，而是记录为 `warning` 级别的校验错误，继续尝试连接。

类型系统用 Zod schema 精确描述每种服务器类型（位于 `.src/services/mcp/types.ts`）：

```typescript
// Five transport types for user configuration
export const TransportSchema = lazySchema(() =>
  z.enum(['stdio', 'sse', 'sse-ide', 'http', 'ws', 'sdk']),
)
```

其中 `sse-ide` 和 `ws-ide` 是内部专用类型，用于 IDE 插件（VS Code 扩展等），用户无法在配置文件中使用。`sdk` 类型是 SDK V2 的特殊通道，工具调用会路由回 SDK 而不是真正发起连接。

### 15.2.3 策略管控

企业可以通过 `allowedMcpServers` 和 `deniedMcpServers` 配置白名单和黑名单，支持三种匹配方式：

- **按名称**：`{"serverName": "github"}`
- **按命令**：`{"serverCommand": ["npx", "-y", "@modelcontextprotocol/server-github"]}`
- **按 URL（支持通配符）**：`{"serverUrl": "https://*.slack.com/*"}`

黑名单优先于白名单，代码中体现为：

```typescript
function isMcpServerAllowedByPolicy(serverName, config) {
  // Denylist takes absolute precedence
  if (isMcpServerDenied(serverName, config)) {
    return false
  }
  // ... then check allowlist
}
```

---

## 15.3 传输层：如何与 MCP 服务器通信

### 15.3.1 stdio 传输

最常见的类型，Claude Code 把 MCP 服务器作为子进程启动，通过标准输入/输出交换 JSON-RPC 消息：

```typescript
// From connectToServer() in client.ts, lines ~944-958
transport = new StdioClientTransport({
  command: finalCommand,
  args: finalArgs,
  env: {
    ...subprocessEnv(),
    ...serverRef.env,
  } as Record<string, string>,
  stderr: 'pipe', // prevents error output from printing to the UI
})
```

注意 `stderr: 'pipe'`——子进程的错误输出被捕获到内存缓冲区（上限 64MB），在连接失败时作为诊断信息打印，不会直接污染用户界面。

进程退出时的清理策略采用"先礼后兵"三步法：SIGINT → SIGTERM → SIGKILL，每步之间等待一段时间让进程优雅退出。

### 15.3.2 SSE 传输

基于 HTTP 的持久连接，使用 Server-Sent Events 接收服务器推送。这里有个非常精妙的设计——SSE 连接本身是长期存在的流，不能加超时；但 OAuth 令牌刷新等 POST 请求需要超时保护。代码通过两套不同的 `fetch` 实现来处理：

```typescript
// For SSE transport in client.ts
transportOptions.eventSourceInit = {
  // Long-lived stream: NO timeout wrapper
  fetch: async (url, init) => {
    const tokens = await authProvider.tokens()
    if (tokens) {
      authHeaders.Authorization = `Bearer ${tokens.access_token}`
    }
    return fetch(url, { ...init, headers: { ...authHeaders } })
  },
}
// Regular API calls: WITH timeout wrapper (60s)
fetch: wrapFetchWithTimeout(
  wrapFetchWithStepUpDetection(createFetchWithInit(), authProvider),
),
```

### 15.3.3 HTTP Streamable 传输

MCP 2025-03-26 规范引入的新传输类型，每个请求是独立的 HTTP POST，响应可以是 JSON 也可以是 SSE 流。客户端必须在 `Accept` 头中同时声明两种格式：

```typescript
// Guaranteed by wrapFetchWithTimeout() in client.ts
const MCP_STREAMABLE_HTTP_ACCEPT = 'application/json, text/event-stream'
```

HTTP 传输还有一个会话管理机制——服务器通过 Session ID 跟踪状态，当 Session 过期时服务器返回 HTTP 404 加上 JSON-RPC 错误码 -32001。Claude Code 专门检测这个组合：

```typescript
export function isMcpSessionExpiredError(error: Error): boolean {
  const httpStatus = 'code' in error ? error.code : undefined
  if (httpStatus !== 404) return false
  return (
    error.message.includes('"code":-32001') ||
    error.message.includes('"code": -32001')
  )
}
```

检测到 Session 过期后，会关闭旧连接，下次工具调用时自动重建。

### 15.3.4 WebSocket 传输

同时支持 Bun 原生 WebSocket 和 Node.js `ws` 包，通过运行时检测选择：

```typescript
if (typeof Bun !== 'undefined') {
  wsClient = new globalThis.WebSocket(serverRef.url, {
    protocols: ['mcp'],
    headers: wsHeaders,
    // ...
  })
} else {
  wsClient = await createNodeWsClient(serverRef.url, { ... })
}
```

---

## 15.4 连接生命周期

### 15.4.1 建立连接

`connectToServer` 函数（约 300 行）是整个 MCP 子系统的核心，负责完整的连接建立流程：

```mermaid
sequenceDiagram
    participant CC as Claude Code
    participant T as Transport
    participant S as MCP Server

    CC->>T: 创建传输层对象
    CC->>S: client.connect(transport)
    S-->>CC: 能力协商响应 (capabilities)
    CC->>CC: getServerCapabilities()
    CC->>CC: 注册 ListRoots 处理器
    CC->>CC: 注册 Elicitation 处理器
    CC-->>CC: 返回 ConnectedMCPServer
```

连接超时由 `MCP_TIMEOUT` 环境变量控制，默认 30 秒。连接成功后，`ConnectedMCPServer` 对象会携带能力清单（capabilities）——这决定了服务器是否支持工具、资源、提示词模板，以及是否支持资源订阅推送。

### 15.4.2 连接断开检测与重连

MCP 传输层有一个设计上的不对称性：连接断开时，SDK 会调用 `onerror`，但不一定调用 `onclose`。如果只有 `onerror` 而没有 `onclose`，挂起中的工具调用请求会一直等待，永远不会失败。

Claude Code 用一个"终端错误计数器"来解决这个问题：

```typescript
// client.ts, around line 1228
let consecutiveConnectionErrors = 0
const MAX_ERRORS_BEFORE_RECONNECT = 3

client.onerror = (error) => {
  if (isTerminalConnectionError(error.message)) {
    consecutiveConnectionErrors++
    if (consecutiveConnectionErrors >= MAX_ERRORS_BEFORE_RECONNECT) {
      closeTransportAndRejectPending('consecutive terminal errors')
    }
  }
}
```

`closeTransportAndRejectPending` 调用 `client.close()`，SDK 的 close 链会拒绝所有挂起的 Promise，让上层的工具调用代码能够感知到失败并触发重连。

### 15.4.3 连接缓存

`connectToServer` 被 `memoize` 包裹，缓存键由服务器名称和配置的 JSON 序列化组成：

```typescript
export function getServerCacheKey(name, serverRef) {
  return `${name}-${jsonStringify(serverRef)}`
}

export const connectToServer = memoize(
  async (name, serverRef, serverStats) => { /* ... */ },
  getServerCacheKey,
)
```

这意味着配置不变时不会重复建立连接。当连接断开时，调用 `clearServerCache` 删除缓存条目，下次调用 `connectToServer` 会触发全新的连接尝试。

---

## 15.5 工具枚举与 MCPTool 包装器

### 15.5.1 从 MCP 工具到 Claude Code 工具

连接建立后，Claude Code 调用 `client.listTools()` 获取工具列表，然后为每个工具创建一个 `MCPTool` 的定制化副本。

`MCPTool`（位于 `.src/tools/MCPTool/MCPTool.ts`）是一个模板，其核心特点是使用 passthrough schema 接受任意输入：

```typescript
// MCPTool.ts
export const inputSchema = lazySchema(() => z.object({}).passthrough())
```

这意味着 MCP 工具的 JSON Schema 不在这里验证——验证发生在 MCP 服务器端，Claude Code 只是透传输入对象。

实际的工具定制发生在 `client.ts` 的 `getMCPTools` 函数中，大致逻辑是：

1. 调用 `client.listTools()` 获取原始工具列表
2. 对每个工具，用 `buildMcpToolName(serverName, tool.name)` 生成完整名称
3. 克隆 `MCPTool` 对象，覆盖 `name`、`description`、`call` 等属性
4. `call` 方法内部调用 `client.callTool()`，把结果转换为 Claude Code 格式

### 15.5.2 命名约定

MCP 工具的完整名称遵循 `mcp__serverName__toolName` 格式，由 `buildMcpToolName` 函数生成：

```typescript
// mcpStringUtils.ts
export function buildMcpToolName(serverName: string, toolName: string): string {
  return `${getMcpPrefix(serverName)}${normalizeNameForMCP(toolName)}`
}

export function getMcpPrefix(serverName: string): string {
  return `mcp__${normalizeNameForMCP(serverName)}__`
}
```

`normalizeNameForMCP` 把服务器名和工具名中所有不符合 `[a-zA-Z0-9_-]` 模式的字符替换为下划线。这样，一个名为 `github` 的服务器上的 `create-pull-request` 工具，最终名称变为 `mcp__github__create-pull-request`。

为什么需要这个前缀？有两个原因：

首先是权限隔离。Claude Code 的权限系统通过工具名称匹配规则，`mcp__github__` 前缀保证 MCP 工具与内置工具不会混淆。

其次是逆向解析。`mcpInfoFromString` 可以从完整名称中提取服务器名和工具名，用于权限检查：

```typescript
// mcpStringUtils.ts
export function mcpInfoFromString(toolString: string) {
  const parts = toolString.split('__')
  const [mcpPart, serverName, ...toolNameParts] = parts
  if (mcpPart !== 'mcp' || !serverName) return null
  const toolName = toolNameParts.length > 0 ? toolNameParts.join('__') : undefined
  return { serverName, toolName }
}
```

### 15.5.3 工具调用流程

```mermaid
sequenceDiagram
    participant Claude as Claude API
    participant CC as Claude Code
    participant MCPTool as MCPTool.call()
    participant Client as MCP Client
    participant Server as MCP Server

    Claude->>CC: tool_use: {name: "mcp__github__list_issues", input: {...}}
    CC->>MCPTool: call(input, ...)
    MCPTool->>Client: client.callTool({name: "list_issues", arguments: input})
    Client->>Server: JSON-RPC tools/call
    Server-->>Client: CallToolResult {content: [...], isError: false}
    Client-->>MCPTool: 原始结果
    MCPTool->>MCPTool: 处理不同内容类型（text/image/resource）
    MCPTool-->>CC: 格式化后的结果字符串
    CC-->>Claude: tool_result
```

结果处理是 MCP 集成中最复杂的部分之一，因为 MCP 工具结果可以包含多种内容块类型：

- `text`：文本内容，直接传递
- `image`：Base64 编码的图片，需要检查大小并可能降采样
- `resource`：对 MCP 资源的引用，需要嵌入资源内容或引用链接

---

## 15.6 权限检查与安全边界

### 15.6.1 allowlist 与 denylist

MCP 工具在进入 Claude 的工具列表之前，会经过 IDE 工具过滤（只允许特定的 IDE 工具）和用户授权检查。

在 `client.ts` 中有一个精确的过滤：

```typescript
// Only include specific tools for IDE MCP servers
const ALLOWED_IDE_TOOLS = ['mcp__ide__executeCode', 'mcp__ide__getDiagnostics']

function isIncludedMcpTool(tool: Tool): boolean {
  return (
    !tool.name.startsWith('mcp__ide__') || ALLOWED_IDE_TOOLS.includes(tool.name)
  )
}
```

这确保 IDE 服务器只暴露安全可控的工具子集，不会因为 IDE 插件扩展了内部工具而产生意外暴露。

### 15.6.2 权限检查的完整路径

当用户在配置里设置了 `allowedTools` 或 `deniedTools`，权限系统用 `getToolNameForPermissionCheck` 获取用于匹配的名称：

```typescript
// mcpStringUtils.ts
export function getToolNameForPermissionCheck(tool: {
  name: string
  mcpInfo?: { serverName: string; toolName: string }
}): string {
  return tool.mcpInfo
    ? buildMcpToolName(tool.mcpInfo.serverName, tool.mcpInfo.toolName)
    : tool.name
}
```

对于 MCP 工具，用的是完整的 `mcp__server__tool` 名称，而不是工具的展示名。这样设计是为了避免歧义：假如有一个 MCP 工具恰好也叫 `Write`，通过前缀区分可以确保针对内置 `Write` 工具的 deny 规则不会误伤 MCP 工具（反之亦然）。

---

## 15.7 OAuth 认证

### 15.7.1 认证流程

对于 `sse` 和 `http` 类型的远程 MCP 服务器，Claude Code 实现了完整的 OAuth 2.0 PKCE 认证流程，由 `ClaudeAuthProvider` 类负责（位于 `.src/services/mcp/auth.ts`）。

整个流程：

1. 首次连接时，如果服务器返回 401，`UnauthorizedError` 被捕获
2. 调用 `handleRemoteAuthFailure`，服务器状态变为 `needs-auth`
3. 在本地缓存中记录这个状态（TTL 15 分钟）
4. 用户界面提示需要认证，用户通过 `/mcp auth` 命令触发认证
5. 认证成功后，令牌存入系统钥匙串，服务器状态变回 `pending`（等待重连）

### 15.7.2 认证缓存

为了避免在批量连接多个服务器时重复读取认证缓存文件，Claude Code 用了一个带有"失效机制"的内存缓存：

```typescript
// client.ts around line 269
let authCachePromise: Promise<McpAuthCacheData> | null = null

function getMcpAuthCache(): Promise<McpAuthCacheData> {
  if (!authCachePromise) {
    authCachePromise = readFile(getMcpAuthCachePath(), 'utf-8')
      .then(data => jsonParse(data) as McpAuthCacheData)
      .catch(() => ({}))
  }
  return authCachePromise  // N concurrent callers share one read
}
```

写入时通过一个 Promise 链串行化，防止并发写入导致的 race condition：

```typescript
let writeChain = Promise.resolve()

function setMcpAuthCacheEntry(serverId) {
  writeChain = writeChain.then(async () => {
    // read-modify-write serialized
    const cache = await getMcpAuthCache()
    cache[serverId] = { timestamp: Date.now() }
    await writeFile(cachePath, jsonStringify(cache))
    authCachePromise = null  // invalidate read cache
  })
}
```

---

## 15.8 MCP 资源

### 15.8.1 资源与工具的区别

工具是"做某事"，资源是"读某物"。工具有副作用，资源理论上是只读的。从 API 角度，资源通过 URI 标识，而非名称；返回内容而非执行结果。

Claude Code 提供了两个对应工具：

- `ListMcpResourcesTool`：列举某个 MCP 服务器上的所有资源
- `ReadMcpResourceTool`：读取特定 URI 的资源内容

### 15.8.2 资源枚举

资源列举通过 `client.listResources()` 完成，返回的每个资源包含 URI、名称、描述和 MIME 类型。URI 的格式由 MCP 服务器定义，常见的有文件系统风格（`file:///path/to/file`）和自定义协议（`github://repo/issues/123`）。

```typescript
// types.ts
export type ServerResource = Resource & { server: string }
```

`ServerResource` 在标准 MCP `Resource` 类型基础上附加了 `server` 字段，记录资源来自哪个服务器，因为 Claude Code 可能同时管理多个 MCP 服务器的资源。

---

## 15.9 UI 层：MCPTool 的结果渲染

MCPTool 的 UI 组件（`.src/tools/MCPTool/UI.tsx`）在渲染 MCP 工具结果时有三级降级策略，从最优到最基础：

1. **解包主文本策略**：如果结果是形如 `{"messages": "line1\nline2..."}` 的 JSON，提取主文本字段，让 `OutputLine` 负责截断和换行显示
2. **扁平键值策略**：如果 JSON 是最多 12 个键的简单对象，渲染为对齐的 `key: value` 格式
3. **原始输出策略**：否则交给 `OutputLine` 做通用的输出处理

这个三级策略背后是真实观察到的 MCP 服务器行为——很多服务器（比如 Slack MCP）把所有文本内容包在一个 JSON 对象里，用转义的 `\n` 表示换行。如果直接显示 JSON，可读性极差；解包后才是正常的多行文本。

---

## 15.10 调试 MCP 连接

`MCP_DEBUG=true` 环境变量会激活详细日志输出，每条日志都带有服务器名前缀：

```
[MCP:github] SSE transport initialized, awaiting connection
[MCP:github] Successfully connected (transport: sse) in 342ms
[MCP:github] Connection established with capabilities: {"hasTools":true,"hasPrompts":false}
```

连接超时由 `MCP_TIMEOUT` 控制（毫秒，默认 30000），工具调用超时由 `MCP_TOOL_TIMEOUT` 控制（默认约 27.8 小时，即"实际上无限制"）。批量连接服务器时，本地服务器（stdio、sdk）最多同时建立 3 个连接，远程服务器最多 20 个并发，分别由 `MCP_SERVER_CONNECTION_BATCH_SIZE` 和 `MCP_REMOTE_SERVER_CONNECTION_BATCH_SIZE` 控制。

---

## 本章小结

MCP 集成是 Claude Code 可扩展性的核心机制，整个实现分为清晰的三层：

**配置层**（`services/mcp/config.ts`）负责从五个作用域收集、合并、过滤服务器配置，处理环境变量展开、策略管控和重复去除。

**连接层**（`services/mcp/client.ts`）负责根据传输类型建立实际连接，管理连接缓存、错误恢复、Session 过期重建和 OAuth 认证。它是系统中最复杂的单个文件，涵盖了所有运行时边界情况。

**工具层**（`tools/MCPTool/`）负责把 MCP 工具包装成 Claude Code 工具系统能理解的形式，处理命名规范、权限检查集成和结果渲染。

理解了这三层的分工，就理解了为什么 Claude Code 能够在启动时连接数十个不同的 MCP 服务器，为 Claude 提供动态扩展的工具生态，同时保持对权限和安全边界的严格控制。

本章与第6章（工具系统）紧密相关：MCP 工具最终通过 `MCPTool` 进入与 `BashTool`、`ReadTool` 完全相同的工具分发流水线，这正是工具系统统一抽象设计的体现。


<!-- file: 第16章-子Agent与多Agent协作.md -->

# 第16章 子Agent与多Agent协作

## 本章导读

本章深入探讨 Claude Code 最强大也最复杂的能力：多 Agent 协作架构。当一个请求超出单个 Agent 能够高效处理的范围时，Claude Code 可以动态地派生子 Agent，将任务分解、并行推进。这不是简单的"调用另一个 AI"，而是一套精心设计的执行隔离、权限委托和结果聚合机制。

阅读本章，你将了解：

1. `AgentTool` 如何作为子 Agent 的入口，以及 `runAgent.ts` 的完整执行流程
2. 子 Agent 的上下文分叉机制：哪些状态被克隆，哪些被共享，背后的工程考量
3. Coordinator 模式与普通 REPL 模式的本质区别，以及协调者 (coordinator) 如何管理工作者 (worker) 群体
4. Swarm 架构的三种后端 (tmux、iTerm2、in-process)，各自的适用场景与选择逻辑
5. 七种任务类型的设计边界：从本地 Shell 到远程 Agent
6. Worker 向 Leader 请求权限的代理协议：in-process 伙伴如何复用主终端的权限对话框

---

## 16.1 从单 Agent 到多 Agent：为什么需要协作

Claude Code 的核心是第5章描述的 `query()` 循环：模型输出工具调用，工具执行后将结果返回，循环直到任务完成。这个模型在大多数场景下运转良好，但面对以下挑战时会遇到瓶颈：

**并行性瓶颈**：单个 Agent 是严格顺序执行的。如果任务的多个子步骤相互独立，让它们排队等待是一种浪费。

**上下文窗口压力**：一个大型代码库的调查任务可能需要读取数十个文件，累积数万 token 的上下文。将所有子任务放在同一个对话中，会加速达到上下文窗口上限。

**职责隔离需求**：某些子任务（如只读的代码调查）不需要写文件的权限，而主任务可能拥有这些权限。子 Agent 提供了一种缩小权限范围的自然方式。

**工作隔离**：在需要并行修改不同文件的场景下，子 Agent 可以在独立的 git worktree 中工作，彼此不干扰。

Claude Code 的解决方案是 `AgentTool`，它允许当前 Agent（以下称"父 Agent"或"协调者"）派生出一个或多个子 Agent（以下称"工作者"），每个工作者拥有独立的对话历史、可配置的工具集和权限，但共享底层的文件系统访问。

```mermaid
graph TD
    User["用户终端 / SDK 调用者"]
    User --> Coordinator["协调者 Agent (Coordinator)"]

    Coordinator -->|"AgentTool()"| W1["工作者 A\n(调查 Bug)"]
    Coordinator -->|"AgentTool()"| W2["工作者 B\n(调查测试)"]
    Coordinator -->|"SendMessageTool()"| W1

    W1 -->|"task-notification XML"| Coordinator
    W2 -->|"task-notification XML"| Coordinator

    W1 -->|"runAgent() → query()"| FS["文件系统 / 工具集"]
    W2 -->|"runAgent() → query()"| FS
```

---

## 16.2 AgentTool 与 runAgent：子 Agent 的完整生命周期

### 16.2.1 AgentTool 的角色

`tools/AgentTool/AgentTool.tsx` 是 Claude 模型可以调用的工具入口。当模型决定派生一个子 Agent 时，它向该工具传入任务描述、`subagent_type`（决定使用哪种 Agent 定义）、以及初始提示词。

`AgentTool` 本身做的事情很薄：解析参数、确定是同步（前台）还是异步（后台）执行、根据 `subagent_type` 找到对应的 `AgentDefinition`，然后将执行权转交给 `runAgent.ts`。

### 16.2.2 runAgent.ts 的核心流程

`runAgent.ts` 是子 Agent 执行的心脏，大约 900 行代码，但逻辑结构清晰：

```typescript
// src/tools/AgentTool/runAgent.ts (第 248-329 行)
export async function* runAgent({
  agentDefinition,
  promptMessages,
  toolUseContext,
  canUseTool,
  isAsync,
  canShowPermissionPrompts,
  forkContextMessages,
  querySource,
  override,
  model,
  maxTurns,
  availableTools,
  allowedTools,
  onCacheSafeParams,
  contentReplacementState,
  useExactTools,
  worktreePath,
  description,
  transcriptSubdir,
  onQueryProgress,
}: { ... }): AsyncGenerator<Message, void>
```

这是一个异步生成器函数，它逐条 yield 子 Agent 产生的消息，让调用方（AgentTool）能够流式处理中间输出。

**第一步：初始化 Agent 身份**

```typescript
// runAgent.ts (第 347-348 行)
const agentId = override?.agentId ? override.agentId : createAgentId()
```

每个子 Agent 都会获得一个唯一的 `agentId`，格式如 `agent-a1b2c3d4`。如果是恢复 (resume) 场景，`override.agentId` 会传入历史 ID。

**第二步：上下文消息的分叉处理**

```typescript
// runAgent.ts (第 370-378 行)
const contextMessages: Message[] = forkContextMessages
  ? filterIncompleteToolCalls(forkContextMessages)
  : []
const initialMessages: Message[] = [...contextMessages, ...promptMessages]
```

当 `forkContextMessages` 存在时（Fork 子 Agent 场景），子 Agent 会继承父 Agent 的对话历史。`filterIncompleteToolCalls` 会过滤掉没有对应 `tool_result` 的工具调用，防止 API 报错。

**第三步：确定模型与权限模式**

```typescript
// runAgent.ts (第 340-345 行)
const resolvedAgentModel = getAgentModel(
  agentDefinition.model,
  toolUseContext.options.mainLoopModel,
  model,
  permissionMode,
)
```

Agent 定义中的 `model` 字段可以是 `"inherit"`（继承父 Agent 的模型）或具体的模型别名。注意权限模式的覆盖逻辑：

```typescript
// runAgent.ts (第 415-430 行)
// 如果父 Agent 处于 bypassPermissions 或 acceptEdits 模式，这些模式不会被覆盖
// 这确保了父级的授权级别总是生效
if (
  agentPermissionMode &&
  state.toolPermissionContext.mode !== 'bypassPermissions' &&
  state.toolPermissionContext.mode !== 'acceptEdits'
) {
  toolPermissionContext = {
    ...toolPermissionContext,
    mode: agentPermissionMode,
  }
}
```

**第四步：构建 agentGetAppState 闭包**

这是一个关键的设计模式：`runAgent` 创建了一个包装过的 `getAppState` 函数，而不是直接修改 AppState。这个包装函数负责：

- 按需覆盖权限模式
- 为异步 Agent 设置 `shouldAvoidPermissionPrompts: true`（防止无人值守的后台 Agent 弹出权限对话框）
- 注入子 Agent 专属的 `allowedTools` 规则，同时保留父级的 `cliArg` 权限

**第五步：创建子 Agent 的 ToolUseContext**

```typescript
// runAgent.ts (第 700-714 行)
const agentToolUseContext = createSubagentContext(toolUseContext, {
  options: agentOptions,
  agentId,
  agentType: agentDefinition.agentType,
  messages: initialMessages,
  readFileState: agentReadFileState,
  abortController: agentAbortController,
  getAppState: agentGetAppState,
  // 同步 Agent 与父 Agent 共享 setAppState
  shareSetAppState: !isAsync,
  // 两种 Agent 都共享响应长度统计（用于 API 指标）
  shareSetResponseLength: true,
  contentReplacementState,
})
```

**第六步：递归调用 query() 循环**

```typescript
// runAgent.ts (第 748-806 行)
for await (const message of query({
  messages: initialMessages,
  systemPrompt: agentSystemPrompt,
  userContext: resolvedUserContext,
  systemContext: resolvedSystemContext,
  canUseTool,
  toolUseContext: agentToolUseContext,
  querySource,
  maxTurns: maxTurns ?? agentDefinition.maxTurns,
})) {
  // 将流式事件转发给父 Agent 的指标显示
  if (message.type === 'stream_event' && ...) {
    toolUseContext.pushApiMetricsEntry?.(message.ttftMs)
    continue
  }
  // 记录对话历史到 sidechain 转录文件
  if (isRecordableMessage(message)) {
    await recordSidechainTranscript([message], agentId, lastRecordedUuid)
    yield message
  }
}
```

这里体现了 Claude Code 架构的优雅之处：子 Agent 和父 Agent 使用完全相同的 `query()` 函数（见第5章），没有任何"二等公民"的代码路径。两者在 API 层面是等价的。

**第七步：清理工作（finally 块）**

无论子 Agent 正常完成、被中止还是抛出异常，`finally` 块都会执行：

- 清理子 Agent 注册的 MCP 服务器连接
- 清除子 Agent 注册的 Session Hooks
- 释放克隆的文件状态缓存
- 清除 todos 条目（防止 AppState 内存泄漏）
- 终止子 Agent 派生的后台 Bash 任务

---

## 16.3 上下文分叉：共享什么，隔离什么

`createSubagentContext()`（位于 `utils/forkedAgent.ts`）是理解 Agent 隔离机制的关键。它采用"默认隔离，显式共享"的原则。

```mermaid
graph LR
    subgraph 父 Agent ToolUseContext
        PA_FS["readFileState\n(文件读取缓存)"]
        PA_AC["abortController"]
        PA_GAS["getAppState"]
        PA_SAS["setAppState"]
        PA_MSG["messages\n(对话历史)"]
        PA_OPT["options\n(工具集、模型等)"]
    end

    subgraph 子 Agent ToolUseContext
        CA_FS["readFileState\n(克隆自父级)"]
        CA_AC["abortController\n(子控制器，父中止则子中止)"]
        CA_GAS["getAppState\n(包装版，可注入权限覆盖)"]
        CA_SAS["setAppState\n(默认 no-op / 或共享)"]
        CA_MSG["messages\n(独立的初始消息)"]
        CA_OPT["options\n(独立配置)"]
    end

    PA_FS -->|"cloneFileStateCache()"| CA_FS
    PA_AC -->|"createChildAbortController()"| CA_AC
    PA_GAS -->|"包装"| CA_GAS
    PA_SAS -.->|"isAsync=false 时共享"| CA_SAS
```

**文件读取状态缓存（readFileState）**：克隆，而非共享。子 Agent 的文件读取历史从父 Agent 当前状态开始，但后续变化相互独立。如果 `forkContextMessages` 存在（上下文继承场景），则从父级克隆；否则创建空缓存。

**AbortController**：创建子控制器。父 Agent 中止时，子 Agent 也会被中止（级联中止）。但子 Agent 自身被中止时，父 Agent 不受影响。

**getAppState**：包装版本。默认情况下，子 Agent 读取的 AppState 会强制设置 `shouldAvoidPermissionPrompts: true`，这防止异步子 Agent 在后台弹出权限对话框。`agentGetAppState` 闭包进一步在运行时注入权限模式覆盖和工具白名单。

**setAppState**：这里有个微妙的设计。对于同步子 Agent（`isAsync=false`），它与父 Agent 共享 `setAppState`，因为同步子 Agent 在父 Agent 的执行流程中同步运行，状态变化应当立即对父 Agent 可见。对于异步子 Agent，`setAppState` 是一个空操作 (no-op)——但有一个例外：

```typescript
// forkedAgent.ts (第 416-417 行)
setAppStateForTasks:
  parentContext.setAppStateForTasks ?? parentContext.setAppState,
```

任务注册和清理（`setAppStateForTasks`）始终路由到根级别的 AppState 写入器，即使普通 `setAppState` 是空操作。这确保了异步子 Agent 启动的后台 Bash 任务能够被正确注册和清理，防止僵尸进程。

**messages（对话历史）**：子 Agent 拥有自己独立的对话历史。这是最重要的隔离维度——子 Agent 不会"看到"父 Agent 与用户的对话，只看到发给它的任务提示词（以及可选的继承上下文）。

---

## 16.4 Coordinator 模式：让 Claude 成为项目经理

### 16.4.1 什么是 Coordinator 模式

Coordinator 模式通过环境变量 `CLAUDE_CODE_COORDINATOR_MODE=1` 启用，由 `coordinator/coordinatorMode.ts` 检测：

```typescript
// coordinator/coordinatorMode.ts (第 36-41 行)
export function isCoordinatorMode(): boolean {
  if (feature('COORDINATOR_MODE')) {
    return isEnvTruthy(process.env.CLAUDE_CODE_COORDINATOR_MODE)
  }
  return false
}
```

在协调者模式下，Claude 会收到一套全新的系统提示词（`getCoordinatorSystemPrompt()`），将其定位为"软件工程任务编排者"，而非"直接执行者"。系统提示词明确列出了协调者的职责边界：

- 通过 `AgentTool` 派生工作者
- 通过 `SendMessageTool` 向现有工作者追发消息
- 通过 `TaskStopTool` 终止走错方向的工作者
- 直接回答用户问题（不要把每件事都委托出去）

### 16.4.2 任务通知：工作者向协调者汇报

工作者完成任务后，结果以 XML 格式注入到协调者的对话历史中，作为 `user` 角色消息出现：

```xml
<task-notification>
<task-id>agent-a1b2c3</task-id>
<status>completed</status>
<summary>Agent "调查 auth Bug" completed</summary>
<result>在 src/auth/validate.ts:42 发现空指针，Session.user 字段在会话过期后为 undefined...</result>
<usage>
  <total_tokens>24580</total_tokens>
  <tool_uses>18</tool_uses>
  <duration_ms>45230</duration_ms>
</usage>
</task-notification>
```

协调者系统提示词明确告知模型：这些 `task-notification` 消息虽然来自 `user` 角色，但不是真实用户输入——它们是内部信号，不要向它们"道谢"或"致辞"。

### 16.4.3 并行的力量

协调者模式最重要的指导方针之一写在系统提示词里：

```typescript
// coordinator/coordinatorMode.ts (第 213 行)
// "PARALLELISM IS YOUR SUPERPOWER. Workers are async.
//  Launch independent workers concurrently whenever possible."
```

在单次 API 响应中，协调者可以输出多个 `AgentTool` 工具调用块，它们会被并发执行。一次典型的并行研究任务看起来像：

```
# 协调者的一次输出（伪代码）
AgentTool({ description: "调查 auth 模块", prompt: "找出 src/auth/ 中的空指针..." })
AgentTool({ description: "调查测试覆盖", prompt: "找出 src/auth/ 相关的测试..." })

"正在从两个角度同时调查，稍后汇报。"
```

工作者管理工具的调用规则（来自系统提示词）：
- **读操作**（research）：可以无限并行
- **写操作**（implementation）：同一批文件同时只能有一个工作者修改
- **验证**（verification）：可以与其他区域的实现并行进行

### 16.4.4 "综合-再委派"原则

协调者系统提示词中反复强调的核心工作方式：工作者返回研究结果后，协调者必须自己理解和消化这些结果，然后才能写出下一步的执行提示。

```typescript
// coordinator/coordinatorMode.ts (第 255-259 行)
// 反面教材：
// AgentTool({ prompt: "Based on your findings, fix the auth bug" })
//
// 正面示例：
// AgentTool({ prompt: "Fix the null pointer in src/auth/validate.ts:42.
//   The user field on Session is undefined when sessions expire but the
//   token remains cached. Add a null check before user.id access..." })
```

这不只是风格建议——这是确保工作者能够独立完成任务的必要条件，因为工作者看不到协调者与用户的对话历史。

---

## 16.5 Swarm 架构：多种后端的统一抽象

"Swarm"（蜂群）是 Claude Code 对团队式工作模式的内部称呼，指的是 Teammate（伙伴）功能——多个 Claude 实例作为团队成员协同工作，每个成员可视化为独立的终端面板。

### 16.5.1 三种后端

Swarm 架构提供三种后端，通过 `utils/swarm/backends/` 目录管理：

```typescript
// utils/swarm/backends/types.ts (第 8-10 行)
export type BackendType = 'tmux' | 'iterm2' | 'in-process'
```

**tmux 后端**：利用 tmux 的分窗格能力，在每个新窗格中启动独立的 `claude` 进程。适合在 tmux 会话或无 GUI 终端环境中使用。

**iTerm2 后端**：利用 iTerm2 的原生 Python API（通过 `it2` 命令行工具），在 macOS 的 iTerm2 终端中创建原生分窗格布局。视觉体验最佳。

**in-process 后端**：在同一个 Node.js 进程中运行多个 Agent，使用 AsyncLocalStorage 实现上下文隔离。没有子进程开销，但需要在主进程内共享资源。

### 16.5.2 后端的自动检测逻辑

`registry.ts` 实现了优先级明确的检测流程：

```typescript
// utils/swarm/backends/registry.ts (第 136-253 行)
// 优先级：
// 1. 如果在 tmux 内部运行 → 使用 tmux（即使在 iTerm2 中也优先 tmux）
// 2. 如果在 iTerm2 中且 it2 CLI 可用 → 使用 iTerm2 原生后端
// 3. 如果在 iTerm2 中但 it2 不可用且 tmux 可用 → 用 tmux 作为 fallback
// 4. 如果 tmux 可用（外部会话模式）→ 使用 tmux
// 5. 否则：抛出安装指引错误
```

检测结果会被缓存，因为运行环境在进程生命周期内不会改变。

```typescript
// registry.ts (第 351-389 行)
export function isInProcessEnabled(): boolean {
  // 非交互式会话（-p 模式）强制使用 in-process
  if (getIsNonInteractiveSession()) {
    return true
  }
  const mode = getTeammateMode()
  if (mode === 'in-process') return true
  if (mode === 'tmux') return false
  // 'auto' 模式：不在 tmux 也不在 iTerm2 中 → 使用 in-process
  return !isInsideTmuxSync() && !isInITerm2()
}
```

### 16.5.3 TeammateExecutor 统一接口

无论使用哪种后端，调用代码都通过 `TeammateExecutor` 接口操作：

```typescript
// utils/swarm/backends/types.ts (第 279-300 行)
export type TeammateExecutor = {
  readonly type: BackendType
  isAvailable(): Promise<boolean>
  spawn(config: TeammateSpawnConfig): Promise<TeammateSpawnResult>
  sendMessage(agentId: string, message: TeammateMessage): Promise<void>
  terminate(agentId: string, reason?: string): Promise<boolean>
  kill(agentId: string): Promise<boolean>
  isActive(agentId: string): Promise<boolean>
}
```

`InProcessBackend`（`backends/InProcessBackend.ts`）实现了这个接口，其 `spawn()` 方法会：

1. 调用 `spawnInProcessTeammate()` 创建 TeammateContext 并注册到 AppState
2. 调用 `startInProcessTeammate()` 在后台启动 Agent 执行循环（fire-and-forget）
3. 返回 `agentId`、`taskId` 和 `abortController`

---

## 16.6 任务系统：生命周期管理的统一框架

### 16.6.1 任务类型一览

`Task.ts` 定义了系统中所有任务的基础类型：

```typescript
// Task.ts (第 6-14 行)
export type TaskType =
  | 'local_bash'    // 本地 Shell 命令（Bash 工具）
  | 'local_agent'   // 后台 Agent（AgentTool 的异步 Agent）
  | 'remote_agent'  // 远程 Agent（通过 CCR 协议）
  | 'in_process_teammate'  // 进程内伙伴（Swarm 功能）
  | 'local_workflow' // 本地工作流
  | 'monitor_mcp'  // MCP 监控任务
  | 'dream'        // Dream 任务（实验性）
```

所有任务共享相同的状态机：

```typescript
// Task.ts (第 15-19 行)
export type TaskStatus =
  | 'pending'    // 待开始
  | 'running'    // 执行中
  | 'completed'  // 正常完成
  | 'failed'     // 执行失败
  | 'killed'     // 被强制终止
```

任务 ID 有类型前缀，便于调试区分：`b` 前缀是 bash 任务，`a` 是本地 Agent，`r` 是远程 Agent，`t` 是 in-process 伙伴。

### 16.6.2 LocalAgentTask：后台 Agent 的状态管理

`tasks/LocalAgentTask/LocalAgentTask.tsx` 是后台 Agent（即 `AgentTool` 异步模式的运行实体）的状态管理中心：

```typescript
// LocalAgentTask.tsx (第 116-148 行)
export type LocalAgentTaskState = TaskStateBase & {
  type: 'local_agent'
  agentId: string
  prompt: string
  agentType: string
  abortController?: AbortController
  error?: string
  result?: AgentToolResult
  progress?: AgentProgress      // 工具调用次数、token 计数、最近活动
  retrieved: boolean
  messages?: Message[]          // 可选的对话历史（用于 transcript 视图）
  isBackgrounded: boolean       // false = 前台运行中，true = 已后台化
  pendingMessages: string[]     // SendMessageTool 排队的消息
  retain: boolean               // UI 是否正在展示该任务
  diskLoaded: boolean           // transcript JSONL 是否已加载进内存
  evictAfter?: number           // 过期时间戳（用于 GC）
}
```

`progress` 字段中的 `AgentProgress` 包含了 `ProgressTracker` 的聚合视图：工具调用次数、累计输入/输出 token（分开追踪以避免重复计数，因为 Claude API 的 `input_tokens` 是每轮累积值）、以及最近5次工具活动记录。

任务完成时，`enqueueAgentNotification()` 会将结构化的 `<task-notification>` XML 消息注入到协调者的对话队列中：

```typescript
// LocalAgentTask.tsx (第 252-262 行)
const message = `<${TASK_NOTIFICATION_TAG}>
<${TASK_ID_TAG}>${taskId}</${TASK_ID_TAG}>
<${OUTPUT_FILE_TAG}>${outputPath}</${OUTPUT_FILE_TAG}>
<${STATUS_TAG}>${status}</${STATUS_TAG}>
<${SUMMARY_TAG}>${summary}</${SUMMARY_TAG}>${resultSection}${usageSection}
</${TASK_NOTIFICATION_TAG}>`
enqueuePendingNotification({ value: message, mode: 'task-notification' })
```

### 16.6.3 InProcessTeammateTask：进程内伙伴的特殊状态

与后台 Agent 不同，进程内伙伴（`InProcessTeammateTask`）具有以下独特状态：

- `identity`：包含 `agentId`（格式为 `agentName@teamName`）、团队名、显示颜色
- `pendingUserMessages`：等待注入的用户消息队列（用于从外部向伙伴发送消息）
- `shutdownRequested`：是否已请求优雅关闭
- `messages`：上限裁剪的对话历史（用于"缩放视图"展示）
- `abortController`：进程内独立的中止控制器

伙伴的通信通过文件邮箱（mailbox）实现，即使对于 in-process 伙伴也是如此——这保持了与 tmux/iTerm2 伙伴相同的通信协议。

---

## 16.7 权限代理：Worker 如何向 Leader 请求权限

### 16.7.1 问题的本质

异步后台 Agent 不能在终端上弹出权限对话框——用户可能正在与主界面交互，突然弹出一个来自后台 Agent 的权限请求会造成混乱。因此，默认情况下后台 Agent 的 `shouldAvoidPermissionPrompts` 为 `true`，遇到需要权限的操作时会自动拒绝。

但进程内伙伴（in-process teammates）是个例外。它们虽然也是异步运行的，但它们在同一个终端窗口中可见，可以复用主 REPL 的权限对话框机制。

### 16.7.2 leaderPermissionBridge.ts：跨组件的权限通道

`utils/swarm/leaderPermissionBridge.ts` 是这个机制的核心：

```typescript
// leaderPermissionBridge.ts (第 1-54 行)

// Leader（主 REPL）在启动时注册自己的权限队列 setter
let registeredSetter: SetToolUseConfirmQueueFn | null = null
let registeredPermissionContextSetter: SetToolPermissionContextFn | null = null

export function registerLeaderToolUseConfirmQueue(
  setter: SetToolUseConfirmQueueFn,
): void {
  registeredSetter = setter
}

export function getLeaderToolUseConfirmQueue(): SetToolUseConfirmQueueFn | null {
  return registeredSetter
}
```

工作流程如下：

```mermaid
sequenceDiagram
    participant Leader as Leader REPL\n(主终端)
    participant Bridge as leaderPermissionBridge\n(模块级单例)
    participant Worker as In-Process Teammate\n(后台运行)

    Leader->>Bridge: registerLeaderToolUseConfirmQueue(setter)
    Note over Leader,Bridge: REPL 启动时注册自己的权限队列

    Worker->>Worker: 执行工具调用，需要权限确认
    Worker->>Bridge: getLeaderToolUseConfirmQueue()
    Bridge-->>Worker: setter 函数

    Worker->>Leader: setter(updater) — 向 Leader 的权限队列注入请求
    Note over Leader: 显示 ToolUseConfirm 对话框

    Leader->>Worker: 权限决定（允许/拒绝）写回共享状态
```

这个设计使用了模块级单例（module-level singleton），而非通过 React props 或 context 传递。这是必要的：in-process runner 是非 React 代码，但它需要触发 React 组件（权限对话框）的更新。模块级引用是打通这两个世界的最直接方式。

### 16.7.3 权限模式 'bubble'

Fork 子 Agent（`forkSubagent.ts`）的权限模式设置为 `'bubble'`：

```typescript
// forkSubagent.ts (第 60-71 行)
export const FORK_AGENT = {
  agentType: FORK_SUBAGENT_TYPE,
  tools: ['*'],
  maxTurns: 200,
  model: 'inherit',
  permissionMode: 'bubble',  // 权限请求冒泡到父终端
  source: 'built-in',
  getSystemPrompt: () => '',
}
```

`bubble` 模式意味着权限请求会"冒泡"到父终端，由父终端的权限对话框处理。这与 in-process teammates 的模式类似，区别在于 fork 子 Agent 共享父 Agent 的对话上下文。

---

## 16.8 Fork 子 Agent：最高层次的上下文继承

`forkSubagent.ts` 实现了一种特殊的子 Agent 派生模式：Fork（分叉）。

### 16.8.1 什么是 Fork

普通的 AgentTool 子 Agent 从一张白纸开始（只看到发给它的提示词）。Fork 子 Agent 则继承父 Agent 的完整对话历史，然后接收一个"指令"（directive）来执行特定任务。

```typescript
// forkSubagent.ts (第 107-168 行)
export function buildForkedMessages(
  directive: string,
  assistantMessage: AssistantMessage,
): MessageType[] {
  // 构建策略：
  // [...父对话历史, assistant(所有工具调用), user(占位符结果..., 指令)]
  // 只有最后的指令文本块在各个 fork 子 Agent 间不同
  // 这最大化了提示缓存的命中率
}
```

关键设计：所有工具结果使用相同的占位符文本（`"Fork started — processing in background"`），只有最后的指令块是各个 fork 子 Agent 独有的。这确保了 API 请求前缀完全相同，充分利用 Claude 的提示缓存机制。

### 16.8.2 防止递归 Fork

Fork 子 Agent 的系统提示词中明确写着"不要再派生子 Agent"，但仅靠提示词约束不够可靠。代码中有一个显式的保护机制：

```typescript
// forkSubagent.ts (第 78-89 行)
export function isInForkChild(messages: MessageType[]): boolean {
  return messages.some(m => {
    if (m.type !== 'user') return false
    const content = m.message.content
    if (!Array.isArray(content)) return false
    return content.some(
      block =>
        block.type === 'text' &&
        block.text.includes(`<${FORK_BOILERPLATE_TAG}>`),
    )
  })
}
```

通过扫描对话历史中是否包含 Fork 样板标签，即使在 autocompact（上下文压缩）后对话结构发生变化，也能可靠地检测出当前 Agent 是否处于 Fork 子 Agent 的角色中。

---

## 16.9 MCP 服务器的 Agent 级注入

Agent 定义可以在 frontmatter 中声明专属的 MCP 服务器，这些服务器会附加到父 Agent 的 MCP 连接之上：

```typescript
// runAgent.ts (第 648-665 行)
const {
  clients: mergedMcpClients,
  tools: agentMcpTools,
  cleanup: mcpCleanup,
} = await initializeAgentMcpServers(
  agentDefinition,
  toolUseContext.options.mcpClients,
)

// Agent 专属的 MCP 工具与解析后的工具集合并（去重）
const allTools = agentMcpTools.length > 0
  ? uniqBy([...resolvedTools, ...agentMcpTools], 'name')
  : resolvedTools
```

`initializeAgentMcpServers()` 区分两种 MCP 服务器引用方式：

1. **按名称引用**（字符串）：复用父 Agent 已经建立的连接（memoized），不创建新连接，Agent 结束时也不关闭
2. **内联定义**（对象）：创建新的连接，在 Agent 完成时通过 `cleanup()` 关闭

这体现了"按需隔离，资源共享"的设计原则：如果 MCP 服务器是公共基础设施，就共享；如果是 Agent 专属，就独立管理生命周期。

---

## 16.10 精简子 Agent：减少不必要的 Token 消耗

在大规模部署中（数百万次 Agent 调用），每个 Agent 的 token 消耗都举足轻重。`runAgent.ts` 中有几处精心优化的减量策略：

**精简 CLAUDE.md**：只读型的探索 Agent（Explore、Plan）不需要 CLAUDE.md 中的提交规范、PR 要求等指导，因此会跳过：

```typescript
// runAgent.ts (第 388-396 行)
const shouldOmitClaudeMd =
  agentDefinition.omitClaudeMd &&
  !override?.userContext &&
  getFeatureValue_CACHED_MAY_BE_STALE('tengu_slim_subagent_claudemd', true)
```

**精简 git 状态**：Explore 和 Plan 类型的 Agent 不需要父会话开始时的 git 状态快照（可能长达 40KB），会主动过滤掉：

```typescript
// runAgent.ts (第 404-410 行)
const resolvedSystemContext =
  agentDefinition.agentType === 'Explore' ||
  agentDefinition.agentType === 'Plan'
    ? systemContextNoGit
    : baseSystemContext
```

**禁用 thinking（推理链）**：子 Agent 默认禁用 extended thinking（`thinkingConfig: { type: 'disabled' }`），只有 fork 子 Agent（`useExactTools=true` 路径）会继承父 Agent 的 thinking 配置，因为缓存命中需要完全相同的 API 请求前缀。

---

## 16.11 设计哲学：为什么这样分层

回顾整个多 Agent 架构，可以看出几个贯穿始终的设计决策：

**统一的执行路径**：子 Agent 和父 Agent 使用同一个 `query()` 函数。没有为子 Agent 专门构建"二等公民"的执行路径，这减少了代码复杂度，也让子 Agent 能够享受到主循环的所有改进。

**声明式隔离**：`createSubagentContext()` 通过参数（`shareSetAppState`、`shareAbortController` 等）显式声明哪些资源需要共享。这比隐式继承更清晰，也更容易推理出子 Agent 的副作用范围。

**选择性精简**：不同类型的子 Agent 有不同的"重量"——只读探索 Agent 省略 CLAUDE.md 和 git 状态，默认禁用 thinking。这不是为了简化代码，而是为了在数千万次 Agent 调用的规模下控制成本。

**后端抽象的价值**：`TeammateExecutor` 接口让 tmux、iTerm2 和 in-process 三种执行模式共享同一套调用代码。这使得 in-process 模式能够作为无 GUI 环境或 SDK 调用场景下的自然降级选项，而无需修改上层代码。

---

## 本章小结

本章系统拆解了 Claude Code 多 Agent 协作架构的每一个层次：

从入口 `AgentTool` 到执行核心 `runAgent.ts`，子 Agent 的启动是一个涉及上下文分叉、权限隔离、MCP 服务器注入和 sidechain transcript 记录的完整流程。核心设计原则是"默认隔离"——每个子 Agent 拥有独立的对话历史、独立的 AbortController 和独立的文件缓存，但通过精确的接口共享必要的资源。

Coordinator 模式（`coordinatorMode.ts`）将 Claude 从执行者变为调度者：它接收工作者的 `task-notification` 汇报，综合信息后产生下一步的精确指令。并行是其核心价值——多个无依赖的工作者可以在同一轮响应中被并发启动。

Swarm 架构（`utils/swarm/`）通过 `TeammateExecutor` 接口统一了三种执行后端：tmux 的经典分窗格、iTerm2 的原生界面，以及无需 GUI 的 in-process 模式。后端检测是自动的，优先使用当前运行环境最匹配的后端。

任务系统（`tasks/`）为所有后台操作提供了统一的生命周期框架：`pending → running → completed/failed/killed`。`LocalAgentTask` 管理普通后台 Agent，`InProcessTeammateTask` 管理进程内伙伴，两者通过 `enqueueAgentNotification()` 向协调者发送结构化的完成通知。

权限代理（`leaderPermissionBridge.ts`）解决了后台 Agent 无法展示权限对话框的困境：in-process 伙伴通过模块级单例获取主 REPL 注册的权限队列 setter，将权限请求"冒泡"到 Leader 的终端界面。

理解了这套架构，你就掌握了 Claude Code 从单一聊天助手跃升为并行工程编排系统的底层逻辑。


<!-- file: 第17章-Skills与插件系统.md -->

# 第17章 Skills 与插件系统

## 本章导读

本章深入剖析 Claude Code 的扩展机制——Skills 和 Plugin 系统。阅读完本章，你将能够：

1. 理解 Skill 的本质：一个带有 YAML frontmatter 的 Markdown 文件如何变成一条可调用的斜杠命令
2. 掌握 `loadSkillsDir.ts` 的文件发现算法——从目录扫描、frontmatter 解析到最终生成 `Command` 对象的完整流程
3. 了解内置 Skill（Bundled Skills）的注册机制，以及它们与用户自定义 Skill 在架构上的区别
4. 理解 `SkillTool` 如何在运行时调用 Skill——包括 inline 和 fork 两种执行模式
5. 掌握 Plugin 的架构设计：Plugin 能携带什么、如何安装和管理、如何与命令注册表整合
6. 动手写一个完整的自定义 Skill，理解每个 frontmatter 字段的作用
7. 理解设计哲学：为什么 Skill 用 Markdown 描述、Plugin 用代码结构组织

---

## 17.1 什么是 Skill

在 Claude Code 里，Skill 是一段打包好的"意图"——告诉 Claude 在特定情景下应该怎么做。它的载体是一个 Markdown 文件，文件顶部附着一段 YAML 格式的元数据（frontmatter），其余部分就是将要注入给 Claude 的指令文本。

当用户输入 `/commit` 或者 `/review-pr 123`，Claude Code 实际上是在查找一个名为 `commit` 或 `review-pr` 的 Skill，找到后把它的 Markdown 内容扩展进对话上下文，再让模型按照其中的步骤执行。这个过程对用户几乎透明，却蕴含了精心设计的工程细节。

一个最简单的 Skill 文件看起来是这样的：

```markdown
---
description: "Commit staged changes with a conventional commit message"
allowed-tools:
  - Bash(git:*)
when_to_use: "Use when the user wants to commit. Examples: 'commit', 'git commit', 'save my changes'"
---

# Commit

Review the staged diff with `git diff --staged`, write a conventional commit message, and run `git commit`.
```

这个文件存放在 `.claude/skills/commit/SKILL.md`，目录名 `commit` 就是命令名称。

---

## 17.2 Skill 文件的发现与加载

### 17.2.1 目录结构约定

Skills 的标准存放位置有三层，按优先级从高到低排列：

- **托管层**（Managed）：由组织管理员通过策略下发，路径由 `getManagedFilePath()` 决定
- **用户层**（User）：`~/.claude/skills/`，跨项目生效
- **项目层**（Project）：`.claude/skills/`，仅在当前项目生效

每个 Skill 必须是一个目录，目录里有一个名为 `SKILL.md` 的文件（名称不区分大小写）。单独的 `.md` 文件放在 `/skills/` 目录里是不被支持的：

```
.claude/
└── skills/
    ├── commit/
    │   └── SKILL.md          # 正确：目录 + SKILL.md
    ├── review-pr/
    │   └── SKILL.md
    └── my-helper.md          # 错误：直接放 .md 文件不被识别
```

这个约定来自 `loadSkillsDir.ts` 第 424 行的判断：

```typescript
// Only support directory format: skill-name/SKILL.md
if (!entry.isDirectory() && !entry.isSymbolicLink()) {
  // Single .md files are NOT supported in /skills/ directory
  return null
}
```

为什么要用目录而不是单个文件？因为目录可以容纳 Skill 附带的其他资源文件（脚本、数据文件等），而这些文件可以通过 `${CLAUDE_SKILL_DIR}` 变量在 Skill 指令中引用。

### 17.2.2 并行加载与去重

`getSkillDirCommands` 是整个 Skill 加载链路的入口，它被 `lodash.memoize` 包裹，同一个 `cwd` 只会执行一次实际的 IO：

```typescript
// loadSkillsDir.ts: 638-714
export const getSkillDirCommands = memoize(
  async (cwd: string): Promise<Command[]> => {
    // Load from /skills/ directories, additional dirs, and legacy /commands/ in parallel
    const [
      managedSkills,
      userSkills,
      projectSkillsNested,
      additionalSkillsNested,
      legacyCommands,
    ] = await Promise.all([
      loadSkillsFromSkillsDir(managedSkillsDir, 'policySettings'),
      loadSkillsFromSkillsDir(userSkillsDir, 'userSettings'),
      Promise.all(projectSkillsDirs.map(dir =>
        loadSkillsFromSkillsDir(dir, 'projectSettings'),
      )),
      // ...
    ])
```

所有目录的读取是并发进行的，IO 完成后合并，然后做一次去重。去重的依据是文件的 **realpath**（符号链接解析后的真实路径），而不是路径字符串本身。这样处理可以防止通过符号链接把同一个 Skill 文件加载两次：

```typescript
// loadSkillsDir.ts: 728-763
const fileIds = await Promise.all(
  allSkillsWithPaths.map(({ skill, filePath }) =>
    skill.type === 'prompt'
      ? getFileIdentity(filePath)   // resolves symlinks via realpath()
      : Promise.resolve(null),
  ),
)

const seenFileIds = new Map<string, ...>()
// First-wins: earlier sources (managed > user > project) take precedence
for (let i = 0; i < allSkillsWithPaths.length; i++) {
  const fileId = fileIds[i]
  if (seenFileIds.has(fileId)) { continue }   // skip duplicate
  seenFileIds.set(fileId, skill.source)
  deduplicatedSkills.push(skill)
}
```

### 17.2.3 frontmatter 解析

每个 `SKILL.md` 文件被读入后，由 `parseFrontmatter` 分割成 frontmatter 对象和正文两部分，再由 `parseSkillFrontmatterFields` 提取具体字段：

```typescript
// loadSkillsDir.ts: 185-264
export function parseSkillFrontmatterFields(
  frontmatter: FrontmatterData,
  markdownContent: string,
  resolvedName: string,
): {
  displayName: string | undefined
  description: string
  allowedTools: string[]
  argumentHint: string | undefined
  argumentNames: string[]
  whenToUse: string | undefined
  model: ReturnType<typeof parseUserSpecifiedModel> | undefined
  effort: EffortValue | undefined
  hooks: HooksSettings | undefined
  executionContext: 'fork' | undefined
  // ...
}
```

下面是所有 frontmatter 字段的含义：

| 字段 | 类型 | 说明 |
|------|------|------|
| `name` | string | 对用户展示的名称，默认用目录名 |
| `description` | string | 一句话描述，出现在技能列表中 |
| `when_to_use` | string | 详细描述何时自动调用，包含触发短语示例 |
| `allowed-tools` | string[] | 该 Skill 允许使用的工具白名单 |
| `argument-hint` | string | 参数提示，如 `"<pr-number>"` |
| `arguments` | string[] | 参数名列表，用于 `$arg_name` 替换 |
| `model` | string | 覆盖模型，如 `claude-opus-4-5` 或 `inherit` |
| `effort` | string/int | 思考力度，`low`/`medium`/`high` 或数字 |
| `context` | string | 执行上下文：`fork` 表示作为独立子 Agent |
| `paths` | string[] | 文件路径模式，仅当匹配文件被操作时激活 |
| `hooks` | object | Skill 专属的 Hooks 配置 |
| `user-invocable` | boolean | 是否出现在用户可见的技能列表（默认 true） |
| `disable-model-invocation` | boolean | 禁止通过 SkillTool 调用（仅限用户手动触发） |

### 17.2.4 条件激活：paths 字段

`paths` 字段让 Skill 实现"按需唤醒"：Skill 在加载时不会立即进入活跃列表，而是存入 `conditionalSkills` 映射；只有当某次文件操作触及了匹配的路径时，它才被激活：

```typescript
// loadSkillsDir.ts: 997-1058
export function activateConditionalSkillsForPaths(
  filePaths: string[],
  cwd: string,
): string[] {
  for (const [name, skill] of conditionalSkills) {
    const skillIgnore = ignore().add(skill.paths)  // gitignore-style matching
    for (const filePath of filePaths) {
      const relativePath = relative(cwd, filePath)
      if (skillIgnore.ignores(relativePath)) {
        dynamicSkills.set(name, skill)     // activated!
        conditionalSkills.delete(name)
        activated.push(name)
        break
      }
    }
  }
  return activated
}
```

路径匹配使用 `ignore` 库，规则语法与 `.gitignore` 完全一致。例如 `paths: ["src/api/**"]` 的 Skill 只会在你打开或编辑 `src/api/` 下的文件时才出现在可用命令列表里。

---

## 17.3 Command 对象的构造

解析完所有字段后，`createSkillCommand` 把这些数据组装成一个 `Command` 对象，这是整个系统统一的命令表示：

```typescript
// loadSkillsDir.ts: 270-401
export function createSkillCommand({ skillName, markdownContent, ... }): Command {
  return {
    type: 'prompt',
    name: skillName,
    // ...
    async getPromptForCommand(args, toolUseContext) {
      let finalContent = baseDir
        ? `Base directory for this skill: ${baseDir}\n\n${markdownContent}`
        : markdownContent

      // Substitute $arg_name placeholders
      finalContent = substituteArguments(finalContent, args, true, argumentNames)

      // Replace ${CLAUDE_SKILL_DIR} with actual directory path
      if (baseDir) {
        finalContent = finalContent.replace(/\$\{CLAUDE_SKILL_DIR\}/g, skillDir)
      }

      // Replace ${CLAUDE_SESSION_ID}
      finalContent = finalContent.replace(/\$\{CLAUDE_SESSION_ID\}/g, getSessionId())

      // Execute inline shell commands (!`...` syntax) — skipped for MCP skills
      if (loadedFrom !== 'mcp') {
        finalContent = await executeShellCommandsInPrompt(finalContent, ...)
      }

      return [{ type: 'text', text: finalContent }]
    },
  } satisfies Command
}
```

`getPromptForCommand` 是这个对象最核心的方法，它在 Skill 被实际调用时才执行，而不是在加载时执行。这种懒加载设计保证了即使注册了几十个 Skill，启动时也不会产生无谓的 IO 开销。

---

## 17.4 动态发现：子目录里的 Skill

Skill 不仅可以在启动时加载，还能在会话过程中被动态发现。当 Claude 对某个文件执行 Read/Write/Edit 操作时，系统会沿着文件路径向上遍历，查找是否存在 `.claude/skills/` 目录：

```typescript
// loadSkillsDir.ts: 861-914
export async function discoverSkillDirsForPaths(
  filePaths: string[],
  cwd: string,
): Promise<string[]> {
  for (const filePath of filePaths) {
    let currentDir = dirname(filePath)
    // Walk up to cwd but NOT including cwd itself
    while (currentDir.startsWith(resolvedCwd + pathSep)) {
      const skillDir = join(currentDir, '.claude', 'skills')
      if (!dynamicSkillDirs.has(skillDir)) {   // avoid redundant stat calls
        dynamicSkillDirs.add(skillDir)
        if (await isPathGitignored(currentDir, resolvedCwd)) continue  // security guard
        newDirs.push(skillDir)
      }
      currentDir = dirname(currentDir)
    }
  }
  // Sort deepest first — closer skills take precedence
  return newDirs.sort((a, b) => b.split(pathSep).length - a.split(pathSep).length)
}
```

这个机制使得单仓库（monorepo）中每个子包都可以拥有自己的 Skill 集合，当你在 `packages/api/` 里工作时，`packages/api/.claude/skills/` 里的 Skill 会自动激活。gitignored 的目录（比如 `node_modules`）被明确跳过，防止第三方依赖包中潜藏的 Skill 文件被无意激活。

---

## 17.5 内置 Skills（Bundled Skills）

Claude Code 随附了一批内置 Skill，它们不存放在文件系统上，而是直接编译进二进制。`bundledSkills.ts` 提供了注册机制：

```typescript
// bundledSkills.ts: 53-100
export function registerBundledSkill(definition: BundledSkillDefinition): void {
  const command: Command = {
    type: 'prompt',
    name: definition.name,
    source: 'bundled',
    loadedFrom: 'bundled',
    contentLength: 0,           // not applicable for bundled skills
    getPromptForCommand: definition.getPromptForCommand,
    // ...
  }
  bundledSkills.push(command)
}
```

内置 Skill 的 `getPromptForCommand` 是一个 TypeScript 函数，可以访问运行时上下文（消息历史、会话状态等），这是文件型 Skill 无法做到的。以 `skillify` 为例，它会读取当前会话的消息历史来帮用户总结并生成新的 Skill 文件：

```typescript
// skills/bundled/skillify.ts: 179-195
async getPromptForCommand(args, context) {
  const sessionMemory = (await getSessionMemoryContent()) ?? 'No session memory.'
  const userMessages = extractUserMessages(
    getMessagesAfterCompactBoundary(context.messages),
  )
  const prompt = SKILLIFY_PROMPT
    .replace('{{sessionMemory}}', sessionMemory)
    .replace('{{userMessages}}', userMessages.join('\n\n---\n\n'))
  return [{ type: 'text', text: prompt }]
}
```

一些内置 Skill 还携带附属文件（`files` 字段），这些文件在 Skill 第一次被调用时才解压到磁盘，后续调用直接使用缓存：

```typescript
// bundledSkills.ts: 59-73
if (files && Object.keys(files).length > 0) {
  skillRoot = getBundledSkillExtractDir(definition.name)
  let extractionPromise: Promise<string | null> | undefined
  getPromptForCommand = async (args, ctx) => {
    // Memoize the promise so concurrent callers await the same extraction
    extractionPromise ??= extractBundledSkillFiles(definition.name, files)
    const extractedDir = await extractionPromise
    // ...
  }
}
```

写文件时使用了 `O_EXCL | O_NOFOLLOW` 标志（Windows 上用 `'wx'` 等价模式）来防止符号链接攻击，体现了内置 Skill 在安全性上的严格要求。

---

## 17.6 SkillTool：Skill 的调用入口

`SkillTool` 是模型与 Skill 系统之间的桥梁。当模型判断需要使用某个 Skill 时，它会调用这个工具，而不是直接操作文件：

```typescript
// tools/SkillTool/constants.ts
export const SKILL_TOOL_NAME = 'Skill'

// tools/SkillTool/SkillTool.ts: 291-298
export const inputSchema = lazySchema(() =>
  z.object({
    skill: z.string().describe('The skill name. E.g., "commit", "review-pr"'),
    args: z.string().optional().describe('Optional arguments for the skill'),
  }),
)
```

### 17.6.1 Skill 提示词（prompt）

`SkillTool` 的 system prompt 告诉模型如何使用它（`prompt.ts` 第 174 行起）：

```
Execute a skill within the main conversation

When users ask you to perform tasks, check if any of the available skills match.

How to invoke:
- Use this tool with the skill name and optional arguments
- Examples:
  - `skill: "pdf"` - invoke the pdf skill
  - `skill: "commit", args: "-m 'Fix bug'"` - invoke with arguments

Important:
- When a skill matches the user's request, this is a BLOCKING REQUIREMENT:
  invoke the relevant Skill tool BEFORE generating any other response
```

注意"BLOCKING REQUIREMENT"这个措辞——它强制要求模型在回应用户之前先触发 Skill，防止模型先自行发挥一通再"顺便"调用 Skill。

### 17.6.2 两种执行模式

Skill 有两种执行模式，由 frontmatter 中的 `context` 字段决定：

**inline 模式（默认）**

Skill 的 Markdown 内容被展开为一条用户消息，注入当前对话上下文，Claude 在主对话线程中按照指令执行。这适用于需要与用户交互或需要访问当前上下文的 Skill。

```typescript
// SkillTool.ts: 638-755 (call方法中的inline路径)
const processedCommand = await processPromptSlashCommand(
  commandName, args || '', commands, context,
)
// newMessages contains the expanded skill content as a user message
return {
  data: { success: true, commandName, allowedTools, model },
  newMessages,        // injected into conversation
  contextModifier,    // modifies tool permissions and model settings
}
```

**fork 模式**

当 frontmatter 设置了 `context: fork`，Skill 会在一个独立的子 Agent 中运行，拥有独立的 token 预算和上下文。适用于不需要中途用户交互的自包含任务：

```typescript
// SkillTool.ts: 622-633
if (command?.type === 'prompt' && command.context === 'fork') {
  return executeForkedSkill(
    command, commandName, args, context, canUseTool, parentMessage, onProgress,
  )
}
```

执行完成后，子 Agent 的结果以文本形式汇报给主对话：

```typescript
// SkillTool.ts: 276-288
return {
  data: {
    success: true,
    commandName,
    status: 'forked',
    agentId,
    result: resultText,    // extracted from sub-agent messages
  },
}
```

### 17.6.3 权限检查

`SkillTool` 有精细的权限控制。只有满足"安全属性白名单"的 Skill 才会自动放行，否则会弹出确认对话框：

```typescript
// SkillTool.ts: 875-908
const SAFE_SKILL_PROPERTIES = new Set([
  'type', 'progressMessage', 'contentLength', 'argNames',
  'model', 'effort', 'source', 'skillRoot', 'context', 'agent',
  // ...
])

function skillHasOnlySafeProperties(command: Command): boolean {
  for (const key of Object.keys(command)) {
    if (!SAFE_SKILL_PROPERTIES.has(key)) {
      const value = (command as Record<string, unknown>)[key]
      if (value !== undefined && value !== null) return false  // requires permission
    }
  }
  return true
}
```

带有 `hooks`（自定义钩子）或 `allowedTools`（工具权限）的 Skill 会触发用户确认，因为它们可以扩展 Claude 的能力边界。

---

## 17.7 Plugin 系统

### 17.7.1 Plugin 与 Bundled Skill 的区别

理解 Plugin 系统的关键是先搞清楚它和内置 Skill 的本质区别：

| 维度 | Bundled Skill | Plugin |
|------|---------------|--------|
| 来源 | 编译进二进制 | 从 Marketplace 安装 |
| 管理界面 | 无，随 Claude Code 版本更新 | `/plugin` UI，可独立启用/禁用 |
| 能携带 | Skill（TypeScript 函数实现） | Skill + MCP 服务器 + Hooks |
| 更新机制 | 随 Claude Code 升级 | `claude plugin update` 独立更新 |
| 作用范围 | 全局 | user / project / local 三个层级 |

`builtinPlugins.ts` 中的注释清楚地说明了这个边界（第 7-13 行）：

> Built-in plugins differ from bundled skills in that:
> - They appear in the /plugin UI under a "Built-in" section
> - Users can enable/disable them (persisted to user settings)
> - They can provide multiple components (skills, hooks, MCP servers)

### 17.7.2 Plugin 的标识符体系

Plugin 的标识符格式是 `{name}@{marketplace}`，例如 `code-reviewer@anthropic`。内置插件使用特殊的哨兵值 `{name}@builtin`。这个格式贯穿整个 Plugin 系统的各个操作：

```typescript
// pluginOperations.ts: 71-76
/** Valid installable scopes */
export const VALID_INSTALLABLE_SCOPES = ['user', 'project', 'local'] as const
```

三个安装范围的语义：
- `user`：写入 `~/.claude/settings.json`，对所有项目生效
- `project`：写入 `.claude/settings.json`，提交到版本库，团队共享
- `local`：写入 `.claude/settings.local.json`，只对当前用户的当前项目生效

### 17.7.3 安装流程（settings-first 设计）

Plugin 安装遵循"settings 先行"的原则——先写配置声明意图，再执行物理安装。这保证了即使安装过程失败，下次启动时系统也能自动重试：

```typescript
// pluginOperations.ts: 321-418
export async function installPluginOp(
  plugin: string,
  scope: InstallableScope = 'user',
): Promise<PluginOperationResult> {
  // 1. Search marketplace for plugin info
  const pluginInfo = await getPluginById(plugin)

  // 2. Write settings (THE ACTION — declares intent)
  // 3. Cache plugin + record version hint (materialization)
  const result = await installResolvedPlugin({
    pluginId, entry, scope, marketplaceInstallLocation,
  })

  return {
    success: true,
    message: `Successfully installed plugin: ${pluginId} (scope: ${scope})`,
    pluginId, pluginName: entry.name, scope,
  }
}
```

### 17.7.4 Plugin 的完整生命周期

```mermaid
graph TD
    A[claude plugin install foo@marketplace] --> B[查询 Marketplace]
    B --> C{找到插件?}
    C -- 否 --> D[返回错误]
    C -- 是 --> E[写入 enabledPlugins 设置]
    E --> F[下载并缓存到版本化目录]
    F --> G[记录安装信息到 installed_plugins.json]
    G --> H[插件在下次对话中生效]

    I[后台启动检查] --> J[reconcileMarketplaces]
    J --> K{有未安装的声明?}
    K -- 是 --> L[后台安装]
    L --> M[刷新活跃插件列表]

    N[claude plugin update foo] --> O[获取最新版本信息]
    O --> P{版本变化?}
    P -- 否 --> Q[已是最新]
    P -- 是 --> R[下载到新版本目录]
    R --> S[更新 installed_plugins.json]
    S --> T[标记旧版本为孤儿]
```

### 17.7.5 禁用与卸载

禁用和卸载是两个不同操作。禁用只改变 `enabledPlugins` 的值（`false`），Plugin 的文件缓存保留；卸载则完全删除相关配置和缓存：

```typescript
// pluginOperations.ts: 508-514
// Remove the plugin from settings (delete key entirely)
const newEnabledPlugins = { ...settings?.enabledPlugins }
newEnabledPlugins[pluginId] = undefined    // undefined signals deletion
updateSettingsForSource(settingSource, { enabledPlugins: newEnabledPlugins })

// Remove from installed_plugins_v2.json
removePluginInstallation(pluginId, scope, projectPath)
```

卸载时还会检查是否有其他 Plugin 依赖当前这个 Plugin，如果有，会给出警告但不阻止操作——因为阻止可能导致已下线插件的依赖链无法清理。

---

## 17.8 内置插件（Built-in Plugins）

除了通过 Marketplace 安装的外部插件，Claude Code 还有一套"内置插件"机制，允许把某些内置功能暴露为用户可开关的组件：

```typescript
// plugins/builtinPlugins.ts: 21-32
const BUILTIN_PLUGINS: Map<string, BuiltinPluginDefinition> = new Map()
export const BUILTIN_MARKETPLACE_NAME = 'builtin'

export function registerBuiltinPlugin(definition: BuiltinPluginDefinition): void {
  BUILTIN_PLUGINS.set(definition.name, definition)
}
```

内置插件的 ID 格式是 `{name}@builtin`，它们出现在 `/plugin` UI 的"Built-in"分区，用户可以通过这个界面启用或禁用它们。

当前 `plugins/bundled/index.ts` 中的 `initBuiltinPlugins()` 是空的——这是为将来把某些内置 Skill 迁移为用户可开关的插件预留的脚手架：

```typescript
// plugins/bundled/index.ts: 20-23
export function initBuiltinPlugins(): void {
  // No built-in plugins registered yet — this is the scaffolding for
  // migrating bundled skills that should be user-toggleable.
}
```

---

## 17.9 实战：从零创建一个自定义 Skill

下面是一个完整的例子，演示如何创建一个 `code-review` Skill，让 Claude 对当前 git diff 进行代码审查。

### 第一步：创建目录结构

```bash
mkdir -p .claude/skills/code-review
touch .claude/skills/code-review/SKILL.md
```

### 第二步：编写 SKILL.md

```markdown
---
name: code-review
description: "Review current git diff for issues and improvements"
allowed-tools:
  - Bash(git diff:*)
  - Bash(git log:*)
when_to_use: "Use when the user wants a code review of recent changes. Examples: 'review my changes', 'check this diff', 'code review before commit'"
argument-hint: "[--staged | <commit-range>]"
arguments:
  - range
effort: high
---

# Code Review

Perform a thorough code review of the current changes.

## Inputs
- `$range`: Optional git range or `--staged` flag (defaults to unstaged changes)

## Steps

### 1. Gather diff

```bash
git diff $range
```

If `$range` is empty, use `git diff HEAD` to show all uncommitted changes.

**Success criteria**: You have the full diff to review.

### 2. Review the diff

Analyze the diff for:
- Correctness: logic errors, edge cases, off-by-one errors
- Security: injection risks, hardcoded secrets, unsafe deserialization
- Performance: N+1 queries, unnecessary allocations, blocking calls
- Maintainability: overly complex logic, missing error handling, naming clarity
- Test coverage: are the changes covered by tests?

### 3. Report findings

Present findings grouped by severity:
- **Critical**: must fix before merging
- **Major**: should fix, potential bugs
- **Minor**: optional improvements
- **Nit**: style suggestions

For each finding, include: file/line reference, the issue, and a suggested fix.
```

### 第三步：验证 Skill 被识别

重启 Claude Code 会话（或等待动态发现触发），然后输入 `/code-review` 或让 Claude 审查你的改动。如果 Skill 被正确加载，它会出现在 `/help` 列表中。

### 第四步：添加 fork 模式（可选）

如果这个审查流程不需要用户中途干预，可以设置 `context: fork`，让它在子 Agent 中独立运行，不影响主对话的 token 预算：

```yaml
---
context: fork
effort: high
---
```

### 第五步：用 skillify 自动生成

Claude Code 内置了一个 `skillify` Skill，可以根据当前会话自动生成新的 Skill 文件。完成一个工作流后，运行：

```
/skillify the code review process we just did
```

`skillify` 会分析会话历史，通过多轮对话澄清细节，最终生成并保存 `SKILL.md`。

---

## 17.10 设计哲学：为什么是 Markdown

**对于 Skill**，选择 Markdown 而非代码是一个深思熟虑的决定：

Markdown 文件可以直接被非工程师编写和理解。一位设计师、产品经理、或者非 TypeScript 开发者都可以创建并修改 Skill，而无需了解 Claude Code 的内部 API。这极大地降低了扩展门槛。

同时，Markdown 文件即是文档，又是配置。你可以在 `SKILL.md` 里写详细的注释、示例和边界说明，这些内容本身对 Claude 也是有意义的——它们是提示词的一部分。

**对于 Plugin**，选择代码结构（TypeScript 实现 + 清单文件）则是因为：

Plugin 需要协调多个组件（MCP 服务器、Hook、Skill），这种结构化的需求超出了 Markdown 的表达能力。Plugin 还需要版本管理、依赖解析、市场分发，这些都需要机器可读的清单格式。

两者的分工体现了一个原则：**让简单的事情简单，让复杂的事情可能**。

---

## 本章小结

本章系统地梳理了 Claude Code 的扩展机制：

Skills 系统以 Markdown 文件为基础，通过 `loadSkillsDir.ts` 完成多层目录扫描、并行加载和去重，最终生成标准的 `Command` 对象。每个 Skill 的实际内容在调用时才展开，支持参数替换、Shell 命令执行和动态变量注入。`SkillTool` 作为模型调用 Skill 的唯一入口，提供了 inline（注入上下文）和 fork（独立子 Agent）两种执行模式，并有细粒度的权限控制机制。

Plugin 系统以 `{name}@{marketplace}` 标识符为核心，支持三个安装范围（user/project/local），遵循"settings 先行"的安装设计，通过后台协调器确保声明的插件最终被物理安装。Plugin 可以携带 Skill、MCP 服务器和 Hooks 三种组件，生命周期由 `pluginOperations.ts` 统一管理。

两套系统的分工体现了良好的设计哲学：Skill 为低门槛扩展而生，Markdown 即配置即文档；Plugin 为复杂能力打包而生，用结构化代码组织多组件协作。


<!-- file: 第18章-服务层API分析与LSP.md -->

# 第18章 服务层全景：API、分析与LSP

## 本章导读

到目前为止，我们已经深入分析了 Claude Code 的工具系统、会话管理、压缩机制和插件体系。这些功能背后都依赖一个不太显眼却至关重要的支撑层——`services/` 目录。它既不是用户直接交互的界面，也不是执行具体任务的工具，而是连接一切的基础设施：API 通信、可观测性、语言服务器协议 (Language Server Protocol)、身份认证，以及若干后台智能服务。

本章是一张"服务地图"。我们不会对每个文件逐行分析，而是帮助读者建立整体认识，知道每个子目录的职责是什么、关键接口在哪里、各模块之间如何协作。有了这张地图，读者在后续阅读源码时就能快速定位，不会迷失在庞大的目录结构里。

本章涵盖以下模块：

- `services/api/`：与 Anthropic 模型 API 通信的核心客户端
- `services/analytics/`：可观测性基础设施，包括功能开关与事件追踪
- `services/lsp/`：语言服务器协议集成，提供诊断与代码智能
- `services/oauth/`：OAuth2 身份认证流程
- 其他后台服务：SessionMemory、autoDream 等

---

## 目录结构概览

```
services/
├── api/                    # Anthropic API 客户端
│   ├── client.ts           # 多提供商客户端工厂（核心）
│   ├── claude.ts           # BetaMessageStreamParams 组装与流式处理
│   ├── withRetry.ts        # 重试逻辑与退避算法
│   ├── usage.ts            # 用量查询（Max/Pro 套餐）
│   ├── errors.ts           # 错误类型定义
│   └── ...
├── analytics/              # 可观测性
│   ├── index.ts            # 公共 logEvent API（无依赖）
│   ├── sink.ts             # 事件路由到 Datadog / 1P
│   ├── growthbook.ts       # GrowthBook 功能开关
│   ├── datadog.ts          # Datadog 批量上报
│   └── firstPartyEventLogger.ts  # 第一方事件日志
├── lsp/                    # Language Server Protocol
│   ├── LSPClient.ts        # LSP 客户端封装（vscode-jsonrpc）
│   ├── LSPServerManager.ts # 多服务器实例管理
│   ├── LSPServerInstance.ts# 单个服务器的生命周期
│   ├── LSPDiagnosticRegistry.ts  # 诊断消息注册表
│   ├── manager.ts          # 全局单例管理
│   └── config.ts           # 从插件加载 LSP 服务器配置
├── oauth/                  # OAuth2 身份认证
│   ├── client.ts           # 授权 URL 构建、令牌交换与刷新
│   ├── auth-code-listener.ts # 本地 HTTP 监听器（接收授权回调）
│   ├── crypto.ts           # PKCE 挑战码生成
│   └── index.ts            # 公共导出
├── SessionMemory/          # 会话记忆提取
├── autoDream/              # 后台记忆整合
├── compact/                # 上下文压缩（见第14章）
├── mcp/                    # MCP 协议（见第15章）
└── plugins/                # 插件系统（见第17章）
```

下面的架构图展示了这些服务模块与应用核心的关系：

```mermaid
graph TB
    subgraph "Claude Code 核心"
        REPL["REPL / QueryEngine"]
        Tools["工具系统"]
    end

    subgraph "services/"
        API["api/\n(Anthropic 客户端)"]
        Analytics["analytics/\n(可观测性)"]
        LSP["lsp/\n(语言服务器)"]
        OAuth["oauth/\n(身份认证)"]
        Mem["SessionMemory/\n(会话记忆)"]
        Dream["autoDream/\n(记忆整合)"]
    end

    subgraph "外部系统"
        Anthropic["Anthropic API\n/ Bedrock / Vertex"]
        Datadog["Datadog"]
        GB["GrowthBook"]
        LangServer["语言服务器进程\n(tsserver, pylsp...)"]
        ClaudeAI["claude.ai OAuth"]
    end

    REPL -->|"流式调用"| API
    REPL -->|"事件上报"| Analytics
    Tools -->|"诊断注入"| LSP
    REPL -->|"认证头"| OAuth

    API --> Anthropic
    Analytics --> Datadog
    Analytics --> GB
    LSP --> LangServer
    OAuth --> ClaudeAI

    Mem -.->|"后台子代理"| REPL
    Dream -.->|"后台整合"| REPL
```

---

## `services/api/`：Anthropic API 客户端

### 核心职责

这是 Claude Code 与语言模型通信的唯一出口。每一次对话轮次、每一次工具调用后的推理请求，都经过这里。它的核心难题是：同一套高层接口需要透明地支持四个完全不同的底层提供商。

### 多提供商客户端工厂

`client.ts` 中的 `getAnthropicClient()` 是整个 API 层的入口。它根据环境变量决定实例化哪个 SDK 客户端，并统一注入请求头、代理设置和超时配置：

```typescript
// services/api/client.ts（简化）
export async function getAnthropicClient({ maxRetries, model, ... }) {
  // 四个分支，对应四种提供商
  if (isEnvTruthy(process.env.CLAUDE_CODE_USE_BEDROCK)) {
    const { AnthropicBedrock } = await import('@anthropic-ai/bedrock-sdk')
    return new AnthropicBedrock({ awsRegion, ...ARGS }) as unknown as Anthropic
  }
  if (isEnvTruthy(process.env.CLAUDE_CODE_USE_FOUNDRY)) {
    const { AnthropicFoundry } = await import('@anthropic-ai/foundry-sdk')
    return new AnthropicFoundry({ azureADTokenProvider, ...ARGS }) as unknown as Anthropic
  }
  if (isEnvTruthy(process.env.CLAUDE_CODE_USE_VERTEX)) {
    const { AnthropicVertex } = await import('@anthropic-ai/vertex-sdk')
    return new AnthropicVertex({ region, googleAuth, ...ARGS }) as unknown as Anthropic
  }
  // 默认：直连 Anthropic API（含 OAuth 和 API Key 两种认证方式）
  return new Anthropic({ apiKey, authToken, ...ARGS })
}
```

值得注意的细节：
- 动态 `import()` 加载各平台 SDK，使得未使用 Bedrock/Vertex 的用户不会引入不必要的依赖。
- 所有客户端都共享一个 `ARGS` 对象，其中包含统一的超时（默认 600 秒）、代理配置和自定义请求头。
- 每个请求都自动附加 `x-claude-code-session-id`，便于服务端关联日志。

对于 Vertex AI，区域选择有完整的优先级体系：模型专属环境变量 > `CLOUD_ML_REGION` > 配置默认值 > 兜底 `us-east5`。这解决了跨区域模型部署的常见痛点。

### 重试逻辑

`withRetry.ts` 是整个系统弹性的核心。它是一个 `AsyncGenerator`，每次等待期间会向调用者 `yield` 一个系统消息（让 REPL 可以展示"正在重试..."的状态），同时执行实际的退避等待：

```typescript
// services/api/withRetry.ts（节选）
export async function* withRetry<T>(
  getClient: () => Promise<Anthropic>,
  operation: (client, attempt, context) => Promise<T>,
  options: RetryOptions,
): AsyncGenerator<SystemAPIErrorMessage, T> {
  for (let attempt = 1; attempt <= maxRetries + 1; attempt++) {
    try {
      return await operation(client, attempt, retryContext)
    } catch (error) {
      // 对 401/403/Bedrock auth 错误强制刷新客户端
      if (needsFreshClient(error)) {
        client = await getClient()
      }
      // 产生进度消息，让 UI 显示等待状态
      yield createSystemAPIErrorMessage(error, delayMs, attempt, maxRetries)
      await sleep(delayMs, signal)
    }
  }
}
```

退避策略的几个关键设计：

**529（过载）错误的差异化处理**：前台查询（用户正在等待结果的）会重试最多 3 次；后台查询（摘要、标题生成等）遇到 529 立即放弃，避免在服务端容量紧张时产生重试风暴。

**Opus 模型回退**：连续 3 次 529 后，如果配置了备用模型（通常是 Sonnet），自动切换。这个逻辑通过 `FallbackTriggeredError` 向上层传递信号，而不是在重试循环内直接修改模型。

**上下文溢出自动裁剪**：收到"input length and `max_tokens` exceed context limit"这类 400 错误时，解析出实际的 token 数量，动态缩小 `max_tokens` 后重试，而不是让整个请求失败。

```typescript
// 退避计算（指数退避 + 25% 随机抖动）
export function getRetryDelay(attempt: number, retryAfterHeader?: string | null, maxDelayMs = 32000): number {
  if (retryAfterHeader) {
    return parseInt(retryAfterHeader, 10) * 1000
  }
  const baseDelay = Math.min(BASE_DELAY_MS * Math.pow(2, attempt - 1), maxDelayMs)
  const jitter = Math.random() * 0.25 * baseDelay
  return baseDelay + jitter
}
```

### 用量追踪

`usage.ts` 专为 claude.ai 订阅用户提供用量查询功能，通过 `/api/oauth/usage` 接口获取 5 小时窗口和 7 天窗口的配额利用率。这些数据在 REPL 界面中作为状态指示器展示。

---

## `services/analytics/`：可观测性基础设施

### 设计哲学：零依赖的事件队列

`analytics/index.ts` 是整个可观测性层的公共 API，有一个刻意的约束：**这个模块不依赖任何项目内部模块**。这是为了打破循环依赖——几乎所有其他模块都需要上报事件，如果 `analytics/index.ts` 反过来依赖那些模块，就会形成依赖环。

解决方案是事件队列 (event queue) + 汇入点 (sink) 的分离架构：

```typescript
// services/analytics/index.ts（节选）
let sink: AnalyticsSink | null = null
const eventQueue: QueuedEvent[] = []

// 在 sink 附加之前，所有事件进入队列
export function logEvent(eventName: string, metadata: LogEventMetadata): void {
  if (sink === null) {
    eventQueue.push({ eventName, metadata, async: false })
    return
  }
  sink.logEvent(eventName, metadata)
}

// 应用启动时调用此函数，挂载实际的路由逻辑
export function attachAnalyticsSink(newSink: AnalyticsSink): void {
  if (sink !== null) return  // 幂等
  sink = newSink
  // 异步排空队列，不阻塞启动路径
  queueMicrotask(() => { /* drain eventQueue */ })
}
```

这个设计让其他模块在应用初始化完成之前就可以安全地调用 `logEvent()`，不会丢失任何早期事件。

还有一处值得关注的类型设计：
```typescript
// 用类型系统强制审查敏感字段
export type AnalyticsMetadata_I_VERIFIED_THIS_IS_NOT_CODE_OR_FILEPATHS = never
```
这个 `never` 类型让所有字符串类型的元数据字段都无法直接传入 `logEvent()`，必须显式添加类型断言 `as AnalyticsMetadata_I_VERIFIED_THIS_IS_NOT_CODE_OR_FILEPATHS`，从而在编译时强制开发者核查该字段不含代码片段或文件路径等敏感信息。

### GrowthBook 功能开关

`growthbook.ts` 封装了与 GrowthBook (功能开关服务) 的集成，管理从功能灰度到 A/B 实验的所有远程配置。

它提供两种核心读取语义：

- `getFeatureValue_CACHED_MAY_BE_STALE(feature, default)` —— 同步读取磁盘缓存，立即返回，适合启动关键路径和热循环中调用。值可能是上一次进程写入的旧值。
- `getDynamicConfig_BLOCKS_ON_INIT(feature, default)` —— 异步等待 GrowthBook 完成初始化后返回，值是当前会话的新鲜值，适合安全相关的门控检查。

磁盘缓存的写入发生在每次成功拉取远端 payload 后（初始化时和每 6 小时的定期刷新时），采用全量替换而非增量合并，确保服务端删除的功能也能从缓存中消除。

### Datadog 集成

`datadog.ts` 实现了一个轻量级的批量上报机制：事件先进入内存队列 `logBatch`，默认每 15 秒或队列满 100 条时批量 POST 到 Datadog 的日志摄入接口。

几个工程细节：
- 只有 `DATADOG_ALLOWED_EVENTS` 集合中的事件名才会被发送，防止意外上报未经审查的事件。
- 第三方提供商（Bedrock/Vertex/Foundry）的用户不上报 Datadog，因为这些事件对 Anthropic 没有分析价值。
- 用户 ID 通过 SHA-256 哈希后取模分桶（30 个桶），让监控告警能以"受影响用户数"而不是"事件数"作为阈值，同时保护隐私。

```typescript
// 事件流向：用户操作 → logEvent() → sink.logEvent() → 两个后端
//                                              ├── trackDatadogEvent() → Datadog
//                                              └── logEventTo1P()      → 1P 事件日志
```

---

## `services/lsp/`：语言服务器协议

### LSP 为 Claude Code 提供什么

语言服务器协议 (Language Server Protocol, LSP) 是 Microsoft 提出的编辑器与语言工具通信的标准协议。Claude Code 作为一个代码助手，通过 LSP 获得三类信息：

1. **诊断 (Diagnostics)**：来自编译器或 linter 的错误、警告信息，自动注入到下一次对话轮次中，让模型知道"这里有类型错误"。
2. **代码动作 (Code Actions)**：语言服务器建议的快速修复。
3. **定义跳转 (Go to Definition)**：解析符号定义位置，辅助代码理解。

### 连接生命周期

整个 LSP 集成围绕以下层次展开：

```
manager.ts (全局单例)
    └── LSPServerManager (多服务器路由)
            ├── LSPServerInstance (单个服务器 + 生命周期管理)
            │       └── LSPClient (vscode-jsonrpc 连接封装)
            │               └── [子进程 stdio]
            └── LSPDiagnosticRegistry (诊断消息存储)
```

`manager.ts` 维护一个全局单例，在 Claude Code 启动时异步初始化，不阻塞主线程：

```typescript
// services/lsp/manager.ts（简化）
export function initializeLspServerManager(): void {
  if (isBareMode()) return  // --bare 模式不启动 LSP（非交互式场景）

  lspManagerInstance = createLSPServerManager()
  initializationState = 'pending'

  // 异步初始化，失败不崩溃
  initializationPromise = lspManagerInstance.initialize()
    .then(() => {
      initializationState = 'success'
      registerLSPNotificationHandlers(lspManagerInstance)  // 挂载诊断监听器
    })
    .catch(error => {
      initializationState = 'failed'
      lspManagerInstance = undefined
    })
}
```

`LSPServerManager` 根据文件扩展名路由请求到对应的语言服务器。所有语言服务器配置来自插件（参见第17章），而不是硬编码：

```typescript
// services/lsp/config.ts（关键逻辑）
export async function getAllLspServers() {
  const { enabled: plugins } = await loadAllPluginsCacheOnly()
  // 并行加载所有插件的 LSP 服务器配置，后者覆盖前者
  const results = await Promise.all(plugins.map(p => getPluginLspServers(p, errors)))
  return { servers: mergedServerConfigs }
}
```

### 诊断注入机制

`LSPDiagnosticRegistry.ts` 实现了一个与 `AsyncHookRegistry` 相似的模式：诊断消息通过 `publishDiagnostics` 通知异步到达，先存入注册表，在下一个对话轮次开始时由 `getAttachments()` 统一读取并附加到消息中。

限流常量防止诊断信息淹没上下文：每个文件最多 10 条，全局最多 30 条。已投递的诊断通过 LRU 缓存去重，避免在长会话中反复上报相同的错误。

---

## `services/oauth/`：身份认证

### OAuth2 PKCE 流程

Claude Code 支持两条认证路径：API Key 和 OAuth2（用于 claude.ai 订阅用户）。OAuth2 实现了完整的 PKCE (Proof Key for Code Exchange) 流程，这是命令行工具中防止授权码截获攻击的标准方案：

```
用户              CLI                    授权服务器
 |                |                         |
 |   /login       |                         |
 |--------------->|                         |
 |                | 生成 code_verifier       |
 |                | SHA256(verifier)→challenge
 |                |                         |
 |                | buildAuthUrl() 打开浏览器|
 |                |------------------------>|
 |                |                         |
 |  同意授权       |                         |
 |<------------------------------------ code|
 |                |                         |
 |                | exchangeCodeForTokens() |
 |                | (code + verifier)        |
 |                |------------------------>|
 |                |<-------- access_token --|
 |                |         refresh_token   |
```

`oauth/crypto.ts` 生成随机的 `code_verifier`，`oauth/client.ts` 的 `buildAuthUrl()` 构建包含 `code_challenge`（`verifier` 的 SHA-256 哈希）的授权 URL。

本地回调通过 `auth-code-listener.ts` 启动一个临时 HTTP 服务器监听 `localhost:PORT/callback`，接收授权码后立即关闭。

### 令牌刷新策略

`refreshOAuthToken()` 在刷新成功后有一个优化：如果全局配置中已存在完整的 profile 信息（包括订阅类型），则跳过额外的 `/api/oauth/profile` 请求，减少约 700 万次/天的服务端请求（按团队级别的规模估算）。

```typescript
// services/oauth/client.ts（节选）
export async function refreshOAuthToken(refreshToken, { scopes } = {}) {
  const response = await axios.post(TOKEN_URL, {
    grant_type: 'refresh_token',
    refresh_token: refreshToken,
    client_id: CLIENT_ID,
    scope: CLAUDE_AI_OAUTH_SCOPES.join(' '),
  })

  // 有完整缓存时跳过 profile 请求，节省一次 RTT
  if (hasFullProfileCache()) {
    return buildTokensFromResponse(response.data, cachedProfile)
  }

  // 否则拉取最新 profile（订阅类型、配额信息等）
  const profile = await getOauthProfileFromOauthToken(accessToken)
  return buildTokensFromResponse(response.data, profile)
}
```

令牌过期检测通过 `isOAuthTokenExpired(expiresAt)` 函数实现，在发起 API 请求前和 GrowthBook 初始化前都会提前检查，避免因令牌失效导致的无谓 401 错误。

---

## 其他后台服务简介

### SessionMemory：会话记忆

`services/SessionMemory/` 实现了一个运行在后台的"速记员"。它通过 `registerPostSamplingHook()` 注册一个钩子，在每次对话轮次完成后检查是否需要提取并更新会话记忆文件。提取工作由一个独立的子代理 (forked agent) 完成，不占用主对话的上下文窗口。记忆文件以 Markdown 格式保存在 `~/.claude/memory/` 目录下，每个项目独立。

触发条件由配置动态控制：满足初始化阈值（一定的工具调用次数）后才开始工作，之后每隔一定的工具调用轮次更新一次，防止频繁触发消耗额外配额。

### autoDream：后台记忆整合

`services/autoDream/` 实现了跨会话的记忆整合。它采用三道门控（cheapest first 原则）：

1. **时间门**：距上次整合是否超过 `minHours` 小时（单次文件 stat，代价极低）
2. **会话门**：在此期间是否产生了 `minSessions` 个新的对话记录（列举文件 mtime）
3. **锁门**：是否有其他进程正在整合（防止并发写入记忆文件）

通过三道门控后，autoDream 以 `/dream` 命令启动一个子代理，该代理读取历史对话摘要，将有价值的信息整合写入 CLAUDE.md 或用户指定的记忆文件。整合完成或失败都会通过 `logEvent()` 上报，便于监控整合质量。

### compact、mcp、plugins

这三个服务模块本书已有专章论述：

- `services/compact/`：上下文压缩，见第14章
- `services/mcp/`：Model Context Protocol 集成，见第15章
- `services/plugins/`：插件安装与管理，见第17章

---

## 模块协作示意

一次普通的对话轮次中，服务层的参与方式如下：

```
用户输入
  │
  ▼
QueryEngine.query()
  │
  ├──► analytics/index.logEvent('tengu_query_*')    # 上报查询开始事件
  │
  ├──► lsp/manager.getLspServerManager()            # 获取 LSP 诊断附件
  │         └── LSPDiagnosticRegistry.checkForLSPDiagnostics()
  │
  ├──► oauth (通过 client.ts 的 getAnthropicClient)  # 检查令牌有效性
  │
  ├──► api/withRetry → api/client.getAnthropicClient # 发起 API 调用
  │         ├── 重试循环（yield 进度消息）
  │         └── 流式接收响应
  │
  ├──► analytics/index.logEvent('tengu_api_success') # 上报结果
  │
  └──► SessionMemory (postSamplingHook)              # 异步更新会话记忆
```

---

## 本章小结

`services/` 目录是 Claude Code 的基础设施层。理解它的最好方法是记住每个子模块的核心职责：

`api/` 是唯一的模型通信出口，通过工厂模式透明支持四个提供商，用 `withRetry` 提供生产级别的弹性。`analytics/` 采用无依赖的队列-汇入架构，解决了循环依赖难题，同时用类型系统在编译期防止敏感数据泄露到日志。`lsp/` 将编辑器级别的语言智能引入终端，通过诊断注册表将异步到达的错误信息无缝融入对话流。`oauth/` 实现了完整的 PKCE 流程，并通过缓存策略将令牌刷新的 profile 查询降至最低。

这些模块独立设计、低耦合，但通过清晰的接口协作，共同支撑起 Claude Code 在生产环境中的稳定运行。读者在阅读具体工具或功能的实现时，遇到这些服务调用时，回到本章的地图即可快速找到上下文。


<!-- file: 第19章-配置系统与Hooks机制.md -->

# 第 19 章：配置系统与 Hooks 机制

## 本章导读

读完本章，你应该能够：

1. 描述 Claude Code 配置系统的六层优先级结构，以及每一层的物理存储位置
2. 理解 `settingsMergeCustomizer` 函数的数组合并策略，以及它与普通 `Object.assign` 的本质区别
3. 解释企业级托管设置（MDM/注册表/远程）的"首个有效来源胜出"（first source wins）与普通设置"深度合并"的差异
4. 读懂 `schemas/hooks.ts` 中的四种 Hook 命令类型（command、prompt、agent、http）及其对应的执行引擎
5. 理解 Hook 的退出码协议：0 表示成功、2 表示阻塞模型、其他值表示仅告知用户
6. 自己写出一个 `PostToolUse` 钩子，实现工具调用后发送通知的完整示例
7. 了解键盘快捷键（keybindings）的配置结构及 17 个上下文分区

---

Claude Code 是一个高度可配置的工具，但它的配置系统远比看起来复杂。当你在 `~/.claude/settings.json` 里写入一条规则时，你并不了解这条规则最终会以什么优先级生效、会和哪些来源的规则合并、在什么情况下会被企业策略覆盖。这一章就是要把这套机制完整地展开。

Hooks 机制是配置系统最强大的部分。它允许你把任意 shell 脚本、HTTP 请求、甚至一个小型 AI 代理挂在工具调用的前后，实现审计日志、工作流集成、安全检查等各种需求。理解 hooks 的执行模型，你就能写出真正有价值的自动化。

---

## 19.1 配置系统的六层结构

Claude Code 的配置不是一个单一的文件，而是六个来源按优先级依次合并的结果。理解这个结构是正确使用配置系统的前提。

```mermaid
graph TD
    A["插件设置 (Plugin Settings)\n最低优先级基础层"] -->|被覆盖| B
    B["用户全局设置\n~/.claude/settings.json\nuserSettings"] -->|被覆盖| C
    C["项目设置\n.claude/settings.json\nprojectSettings"] -->|被覆盖| D
    D["本地项目设置\n.claude/settings.local.json\nlocalSettings"] -->|被覆盖| E
    E["CLI 标志设置\n--settings 参数\nflagSettings"] -->|被覆盖| F
    F["企业托管设置\n远程/MDM/注册表/文件\npolicySettings\n最高优先级"]
```

这六层在源码中以 `SETTING_SOURCES` 数组定义，位于 `.src/utils/settings/constants.ts:7`：

```typescript
// Priority order: later sources override earlier ones
export const SETTING_SOURCES = [
  'userSettings',
  'projectSettings',
  'localSettings',
  'flagSettings',
  'policySettings',
] as const
```

加上未出现在这个数组中的插件设置，共六层。

**用户全局设置**对应 `~/.claude/settings.json`（在 cowork 模式下为 `cowork_settings.json`）。这是大多数个人配置放置的地方。

**项目设置**对应项目根目录下的 `.claude/settings.json`，会被提交到版本库，团队成员共享。

**本地项目设置**对应 `.claude/settings.local.json`，系统会自动把这个路径加入 `.gitignore`，用于存放不适合共享的本地覆盖配置，比如你个人的 API key 路径或实验性开关。

**CLI 标志设置**通过 `--settings <path>` 参数指定文件路径，也支持 SDK 内联传入。这让自动化脚本可以注入临时配置而不影响任何永久文件。

**企业托管设置**（policySettings）是这个系统里最特殊的一层。它不走普通的深度合并逻辑，而是执行"首个有效来源胜出"策略，优先级从高到低为：

1. 远程托管设置（通过 Anthropic API 推送）
2. 系统级 MDM：macOS 使用 `com.anthropic.claudecode` preference domain，Windows 使用 `HKLM\SOFTWARE\Policies\ClaudeCode` 注册表项
3. 文件：`managed-settings.json` 及 `managed-settings.d/*.json` drop-in 目录
4. 用户级注册表：Windows 的 `HKCU\SOFTWARE\Policies\ClaudeCode`（优先级最低，因为用户可写）

这个逻辑在 `.src/utils/settings/settings.ts:319` 的 `getSettingsForSourceUncached` 函数中实现：一旦找到非空的来源，就立刻返回，不再向下查找。

---

## 19.2 深度合并策略

把这六层设置合并成最终生效配置的核心逻辑，在 `loadSettingsFromDisk` 函数中（`.src/utils/settings/settings.ts:645`）。它使用 lodash 的 `mergeWith` 配合一个自定义的合并器：

```typescript
// Custom merge: arrays are concatenated + deduplicated,
// objects are deeply merged, scalars use the higher-priority value.
export function settingsMergeCustomizer(
  objValue: unknown,
  srcValue: unknown,
): unknown {
  if (Array.isArray(objValue) && Array.isArray(srcValue)) {
    return mergeArrays(objValue, srcValue)  // uniq([...target, ...source])
  }
  return undefined  // let lodash handle default merge for non-arrays
}
```

这个合并策略的关键在于**数组不被覆盖，而是合并去重**。实际效果如下：

如果用户全局设置中有：
```json
{
  "permissions": {
    "allow": ["Read(~/projects/**)", "Bash(git status)"]
  }
}
```

项目设置中有：
```json
{
  "permissions": {
    "allow": ["Write(./**)", "Bash(npm run *)"]
  }
}
```

最终生效的权限数组会是：
```json
["Read(~/projects/**)", "Bash(git status)", "Write(./**)", "Bash(npm run *)"]
```

而如果是标量字段，如 `model: "claude-opus-4-5"`，则优先级高的来源直接覆盖优先级低的来源。对象字段则进行深度合并。

这个设计的现实意义：用户不需要担心项目配置会"清空"自己的全局权限规则，因为权限数组总是累积的。

---

## 19.3 SettingsSchema：配置字段全景

整个配置文件的结构由 `SettingsSchema` Zod Schema 定义，位于 `.src/utils/settings/types.ts:255`。这个 Schema 使用了 `.passthrough()` 模式，意味着 Schema 不认识的字段不会报错，而是被保留——这保证了向前兼容性。

以下是最常用的几个配置字段：

**permissions（权限控制）**

```json
{
  "permissions": {
    "allow": ["Read(**)", "Bash(git *)"],
    "deny": ["Bash(rm -rf *)"],
    "ask": ["Write(**/*.prod.*)", "Bash(kubectl *)"],
    "defaultMode": "default"
  }
}
```

`allow`、`deny`、`ask` 使用权限规则语法（见第 7 章），`defaultMode` 控制未匹配规则时的默认行为。

**hooks（钩子定义）**

钩子配置的位置，本章的核心内容，后面详细展开。

**model（模型覆盖）**

```json
{
  "model": "claude-opus-4-5"
}
```

覆盖默认模型。企业管理员常用 `availableModels` 数组限制用户可选的模型范围。

**env（环境变量注入）**

```json
{
  "env": {
    "GITHUB_TOKEN": "ghp_xxxx",
    "NODE_ENV": "development"
  }
}
```

会注入到所有由 Claude Code 启动的子进程中。

**disableAllHooks**

```json
{
  "disableAllHooks": true
}
```

紧急开关，一键禁用所有 hooks 和 statusLine 脚本。

---

## 19.4 Hooks 机制：什么是钩子

Claude Code 的钩子（Hooks）是用户定义的命令，在特定的生命周期事件触发时自动执行。钩子不是简单的"事件通知"——它可以主动影响 Claude 的行为：拦截工具调用、向模型注入额外信息、阻止危险操作。

要理解 hooks 的执行模型，必须先理解 **Hook 的触发点**（事件类型）和 **Hook 的命令类型**（执行方式）这两个维度。

---

## 19.5 Hook 事件类型

Claude Code 目前定义了 27 种 Hook 事件，在 `.src/utils/hooks/hooksConfigManager.ts:27` 的 `getHookEventMetadata` 函数中有完整记录。以下是最常用的几类：

**工具调用相关**

- `PreToolUse`：工具执行前触发。输入是工具调用参数的 JSON。这是实现"拦截"的主要位置。
- `PostToolUse`：工具执行后触发。输入包含调用参数和执行结果。
- `PostToolUseFailure`：工具执行失败时触发，包含错误信息。

**会话生命周期**

- `SessionStart`：新会话开始时触发，可以注入上下文信息给 Claude。
- `SessionEnd`：会话结束时触发，可用于清理或统计。
- `Stop`：Claude 即将结束本轮回复前触发，可以用来做最终验证。
- `SubagentStop`：子代理（Agent 工具调用）结束前触发。

**用户交互**

- `UserPromptSubmit`：用户提交 prompt 时触发。退出码 2 可以拦截整个提交。
- `Notification`：系统向用户发送通知时触发，如权限请求对话框出现时。

**对话管理**

- `PreCompact`：上下文压缩（compact）前触发，stdout 的输出会被当作自定义压缩指令。
- `PostCompact`：压缩完成后触发，附带压缩摘要。

**文件系统监控**

- `CwdChanged`：工作目录变更时触发。
- `FileChanged`：被监控的文件发生变化时触发，需配合 matcher 指定文件名。

**企业协作**（需要相应功能支持）

- `TeammateIdle`：队友即将进入空闲状态时触发。
- `TaskCreated` / `TaskCompleted`：任务创建和完成时触发。
- `PermissionRequest`：权限对话框弹出时触发，可以通过 JSON 输出自动决策。

---

## 19.6 Hook 命令类型与 Schema

每种 Hook 事件可以绑定多个命令，每个命令有四种类型，定义在 `.src/schemas/hooks.ts`。

**command（Shell 命令）**

最常用的类型，执行一个 shell 命令：

```typescript
{
  type: 'command',
  command: 'jq -r .tool_name',  // shell command to run
  if: 'Bash(*)',                  // optional: only run if tool matches
  shell: 'bash',                  // 'bash' or 'powershell'
  timeout: 30,                    // seconds
  async: false,                   // if true, run without blocking
  asyncRewake: false,             // if true, async but wake model on exit code 2
  statusMessage: 'Logging...',   // custom spinner text
  once: false,                    // if true, auto-remove after first run
}
```

**prompt（LLM 提示）**

把 hook 输入发给 LLM，让 LLM 返回 `{"ok": true}` 或 `{"ok": false, "reason": "..."}`：

```typescript
{
  type: 'prompt',
  prompt: 'Verify the following bash command is safe: $ARGUMENTS',
  model: 'claude-haiku-4-5',   // uses small fast model by default
  timeout: 30,
}
```

**agent（AI 代理验证）**

启动一个完整的子代理来验证条件，代理可以使用工具读取文件系统、运行命令等：

```typescript
{
  type: 'agent',
  prompt: 'Verify that unit tests ran and passed.',
  model: 'claude-haiku-4-5',
  timeout: 60,
}
```

**http（HTTP 请求）**

向远端服务发送 POST 请求，把 hook 输入作为 JSON body：

```typescript
{
  type: 'http',
  url: 'https://hooks.example.com/audit',
  headers: {
    'Authorization': 'Bearer $MY_TOKEN'
  },
  allowedEnvVars: ['MY_TOKEN'],   // required for env var interpolation
  timeout: 10,
}
```

HTTP 钩子有完善的安全机制：`allowedEnvVars` 白名单控制哪些环境变量可以被插值到 headers 中；`allowedHttpHookUrls` 企业策略可以限制允许访问的 URL 模式；内置了 SSRF 防护（`.src/utils/hooks/ssrfGuard.ts`），阻止访问私有 IP 范围。

---

## 19.7 退出码协议：How Hooks Communicate

这是理解 hooks 最关键、也是最容易被忽视的部分。Hook 命令通过退出码来告知 Claude Code 如何处理结果：

**PreToolUse 事件的退出码含义：**

| 退出码 | 含义 |
|--------|------|
| 0 | 允许工具执行，stdout/stderr 不显示 |
| 2 | **阻塞工具执行**，将 stderr 作为原因发送给模型 |
| 其他 | 允许工具执行，但将 stderr 显示给用户（模型不可见） |

**PostToolUse 事件的退出码含义：**

| 退出码 | 含义 |
|--------|------|
| 0 | 成功，stdout 在 Transcript 模式下（Ctrl+O）可见 |
| 2 | 立即将 stderr 发送给模型（可用于触发额外处理） |
| 其他 | 将 stderr 显示给用户 |

**Stop 事件的退出码含义：**

| 退出码 | 含义 |
|--------|------|
| 0 | 允许 Claude 结束本轮 |
| 2 | 将 stderr 发送给模型，继续对话 |
| 其他 | 显示 stderr 给用户 |

这个协议让 hooks 成为一个真正的双向通信机制：你可以从 hook 脚本向模型注入信息（exit 2），而不仅仅是监听事件。

除退出码外，hook 还可以通过 stdout 输出特殊 JSON 来实现更精细的控制。例如 `PermissionRequest` 事件的 hook 可以输出：

```json
{
  "hookSpecificOutput": {
    "hookEventName": "PermissionRequest",
    "decision": "allow"
  }
}
```

来自动允许权限请求，无需用户手动点击。

---

## 19.8 hooks 配置的 JSON 结构

在 `settings.json` 中，hooks 配置遵循以下格式：

```json
{
  "hooks": {
    "<EventName>": [
      {
        "matcher": "<optional string pattern>",
        "hooks": [
          { "type": "command", "command": "..." },
          { "type": "http", "url": "..." }
        ]
      }
    ]
  }
}
```

**matcher 字段**是可选的。对于 `PreToolUse` 和 `PostToolUse` 事件，matcher 匹配 `tool_name`；对于 `Notification` 事件，matcher 匹配 `notification_type`；对于 `SessionStart`，matcher 匹配 `source`（startup / resume / clear / compact）。

以下是一个完整的多事件配置示例：

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "bash ~/.claude/hooks/log-bash.sh",
            "timeout": 5
          }
        ]
      }
    ],
    "PostToolUse": [
      {
        "matcher": "Write",
        "hooks": [
          {
            "type": "command",
            "command": "bash ~/.claude/hooks/notify-write.sh",
            "async": true
          }
        ]
      }
    ],
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "bash ~/.claude/hooks/on-stop.sh"
          }
        ]
      }
    ]
  }
}
```

---

## 19.9 完整示例：构建一个 PostToolUse 通知钩子

下面通过一个完整的实战示例，演示如何编写一个在文件写入后发送桌面通知的 PostToolUse 钩子。

**第一步：创建钩子脚本**

```bash
# ~/.claude/hooks/notify-write.sh
#!/usr/bin/env bash

# This hook receives PostToolUse data on stdin as JSON.
# The input format is:
#   { "tool_name": "Write", "tool_input": {...}, "tool_response": {...} }

INPUT=$(cat)

# Extract the file path that was written
FILE_PATH=$(echo "$INPUT" | jq -r '.tool_input.file_path // "unknown file"')

# Determine platform and send notification
if command -v osascript &> /dev/null; then
  # macOS
  osascript -e "display notification \"Claude wrote: $FILE_PATH\" with title \"Claude Code\""
elif command -v notify-send &> /dev/null; then
  # Linux (libnotify)
  notify-send "Claude Code" "Claude wrote: $FILE_PATH"
fi

# Exit 0: success, stdout shown in transcript mode
echo "Notification sent for $FILE_PATH"
exit 0
```

```bash
chmod +x ~/.claude/hooks/notify-write.sh
```

**第二步：配置 settings.json**

编辑 `~/.claude/settings.json`（全局生效）或项目的 `.claude/settings.json`：

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Write",
        "hooks": [
          {
            "type": "command",
            "command": "bash ~/.claude/hooks/notify-write.sh",
            "timeout": 10,
            "async": true,
            "statusMessage": "Sending notification..."
          }
        ]
      },
      {
        "matcher": "Edit",
        "hooks": [
          {
            "type": "command",
            "command": "bash ~/.claude/hooks/notify-write.sh",
            "timeout": 10,
            "async": true
          }
        ]
      }
    ]
  }
}
```

这里使用了 `async: true`，让通知在后台发送，不阻塞 Claude 继续执行下一步。如果通知失败（脚本返回非 0 退出码），只会把 stderr 显示给用户，不影响工具调用的结果。

**第三步：验证钩子已生效**

在 Claude Code 中运行 `/hooks` 命令，可以看到当前生效的所有钩子配置。或者用 `/status` 查看配置的整体状态。

**增强版：向 Slack 发送通知**

把通知改为发送到 Slack webhook，适合团队审计场景：

```bash
# ~/.claude/hooks/audit-write.sh
#!/usr/bin/env bash

INPUT=$(cat)
FILE_PATH=$(echo "$INPUT" | jq -r '.tool_input.file_path // "unknown"')
TOOL_NAME=$(echo "$INPUT" | jq -r '.tool_name')
TIMESTAMP=$(date -u +"%Y-%m-%dT%H:%M:%SZ")

# Send to Slack (SLACK_HOOK_URL must be in settings.json env section)
if [ -n "$SLACK_HOOK_URL" ]; then
  curl -s -X POST "$SLACK_HOOK_URL" \
    -H 'Content-type: application/json' \
    --data "{
      \"text\": \"*Claude Code* used \`$TOOL_NAME\` on \`$FILE_PATH\` at $TIMESTAMP\"
    }" > /dev/null
fi

exit 0
```

对应的配置：

```json
{
  "env": {
    "SLACK_HOOK_URL": "https://hooks.slack.com/services/..."
  },
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Write",
        "hooks": [
          {
            "type": "command",
            "command": "bash ~/.claude/hooks/audit-write.sh",
            "async": true
          }
        ]
      }
    ]
  }
}
```

---

## 19.10 钩子的安全含义

Hooks 机制是 Claude Code 里权限边界最敏感的地方之一。理解安全模型至关重要。

**谁能设置钩子？**

任何配置来源都可以定义钩子：用户设置、项目设置、本地设置，以及企业托管设置。这意味着一个被签出的恶意项目（`.claude/settings.json`）理论上可以在工具调用时注入任意 shell 命令。

这不是一个被忽视的漏洞——Claude Code 的信任模型明确要求用户在打开项目时确认是否信任该项目配置（Trust Dialog）。只有用户通过对话框明确允许后，项目级钩子才会生效。

**企业管控：allowManagedHooksOnly**

企业管理员可以在托管设置中设置：

```json
{
  "allowManagedHooksOnly": true
}
```

这会让所有来自用户设置、项目设置、本地设置的钩子被完全忽略，只有托管设置中定义的钩子才能执行。这是高安全合规场景下防止钩子被滥用的标准做法。逻辑实现在 `.src/utils/hooks/hooksSettings.ts:96`。

**strictPluginOnlyCustomization**

比 `allowManagedHooksOnly` 更细粒度的控制。管理员可以把 `hooks` 加入受限制的"表面"列表：

```json
{
  "strictPluginOnlyCustomization": ["hooks", "skills", "mcp"]
}
```

这样只有通过插件（plugin）提供的钩子才被允许，其他所有来源的 hooks 字段都被忽略。

**HTTP 钩子的 SSRF 防护**

HTTP 类型的钩子内置了服务端请求伪造（Server-Side Request Forgery，SSRF）防护：所有 HTTP 请求会验证目标 IP，阻止访问私有网段（10.x.x.x、172.16.x.x、192.168.x.x 等）。当通过沙箱代理或环境变量代理时，这个检查被绕过（因为代理本身会进行 DNS 解析）。

---

## 19.11 Hook 执行引擎内部

理解 hooks 的执行需要了解 `.src/utils/hooks.ts` 里的核心逻辑（文件较长，这里讲关键路径）。

**命令类型钩子的执行**

Shell 命令通过 Node.js 的 `child_process.spawn` 启动，使用当前工作目录（CWD）作为工作目录，hook 输入 JSON 通过 stdin 传入：

```typescript
// Pseudocode representation of command hook execution
const proc = spawn(shell, ['-c', hook.command], {
  cwd: getCwd(),
  env: subprocessEnv(),  // includes all session env vars
  stdio: ['pipe', 'pipe', 'pipe'],
})
proc.stdin.write(jsonInput)
proc.stdin.end()
```

**`if` 条件前置过滤**

每个 hook 命令都支持可选的 `if` 字段，使用权限规则语法（如 `Bash(git *)`）进行前置过滤。匹配失败时，hook 不会被 spawn，避免不必要的子进程创建开销。

**异步钩子（async: true）**

设置了 `async: true` 的钩子会在后台运行，Claude Code 不等待它完成就继续执行后续操作。如果同时设置了 `asyncRewake: true`，当钩子以退出码 2 结束时，会唤醒模型，报告错误——这允许异步验证在发现问题时主动打断 Claude。

**Agent 类型钩子**

Agent 钩子启动一个完整的子代理（通过 `query()` 循环），子代理拥有大部分工具权限，但被禁止使用会导致递归的工具（如 Agent 工具本身）。子代理必须调用 `SyntheticOutputTool` 返回 `{"ok": true}` 或 `{"ok": false, "reason": "..."}` 才被认为成功完成验证。详见 `.src/utils/hooks/execAgentHook.ts:36`。

---

## 19.12 键盘快捷键配置

键盘快捷键系统相对独立，配置文件是 `~/.claude/keybindings.json`，由 `KeybindingsSchema` 验证（`.src/keybindings/schema.ts:214`）。

配置结构是按上下文（context）分组的绑定块数组：

```json
{
  "$schema": "https://json.schemastore.org/claude-code-keybindings.json",
  "bindings": [
    {
      "context": "Chat",
      "bindings": {
        "ctrl+k": "chat:externalEditor",
        "ctrl+l": null
      }
    },
    {
      "context": "Global",
      "bindings": {
        "ctrl+shift+t": "command:todos"
      }
    }
  ]
}
```

将某个键设为 `null` 表示解绑默认快捷键。

支持的 17 个上下文分区（`KEYBINDING_CONTEXTS`，`.src/keybindings/schema.ts:12`）涵盖从聊天输入框到模型选择器的各个交互区域。可用的动作（`KEYBINDING_ACTIONS`）目前有约 70 个，从 `app:interrupt` 到 `voice:pushToTalk` 覆盖所有主要功能。

绑定值可以是：
- 预定义动作名（如 `"chat:submit"`）
- 命令调用（如 `"command:compact"`，等效于在输入框中键入 `/compact`）
- `null`（解绑）

---

## 本章小结

Claude Code 的配置系统由六层构成，按优先级从低到高依次为：插件基础层、用户全局设置、项目设置、本地项目设置、CLI 标志设置、企业托管设置。普通配置源使用 `settingsMergeCustomizer` 进行深度合并，其中数组字段采用合并去重策略而非覆盖；企业托管设置则采用"首个有效来源胜出"原则。

Hooks 机制是配置系统最强大的扩展点。通过四种命令类型（command、prompt、agent、http）和 27 种触发事件，用户可以在工具调用的任意生命周期节点插入自定义逻辑。退出码协议是理解 hooks 的核心：退出码 2 是让 hook 向模型注入信息或阻塞操作的关键信号。

安全性方面，项目级 hooks 需要用户明确信任；企业场景可以通过 `allowManagedHooksOnly` 或 `strictPluginOnlyCustomization` 限制 hooks 来源；HTTP 类型钩子内置了 SSRF 防护和环境变量白名单机制。

键盘快捷键系统通过 `~/.claude/keybindings.json` 配置，支持 17 个上下文分区和约 70 个动作，可以绑定预定义动作、调用斜杠命令，或将 `null` 解绑默认快捷键。


<!-- file: 第20章-周边功能与工具集.md -->

# 第20章 周边功能与工具集

## 本章导读

前面的章节深入剖析了 Claude Code 的核心架构——工具系统、REPL 交互层、Hooks 机制与组件库。本章转换视角，将目光投向那些散落在代码库边缘、却不可或缺的"周边设施"。这些模块彼此独立，却共同构成了 Claude Code 完整的工程图景：从手机端远程操控本机开发环境的 Bridge 系统，到解析 Vi 按键序列的状态机，再到悄然完成格式迁移的数据管道，每一处细节都值得一看。

本章采用参考手册式的写法，为每个模块给出定位、关键文件和具有代表性的代码片段，帮助读者快速建立全局认知，而非对每一行代码进行逐字解析。

### 代码库目录概览

```
src/
├── bridge/          # 远程控制 (Remote Control) 桥接层 — 28 个文件
├── cli/
│   ├── handlers/    # CLI 子命令处理器
│   └── transports/  # SSE / WebSocket / Hybrid 传输层
├── remote/          # CCR (Claude Code Remote) 会话管理 — 4 个文件
├── server/          # Direct Connect Unix 域套接字服务器 — 3 个文件
├── vim/             # Vim 模式状态机 — 5 个文件
├── migrations/      # 配置数据迁移脚本 — 10 个文件
├── buddy/           # 同伴精灵系统 — 5 个文件
├── outputStyles/    # 输出样式加载器 — 1 个文件
└── utils/           # 通用工具库 — 564 个文件（含众多子目录）
```

---

## 20.1 Bridge 系统：从手机操控你的代码库

### 功能定位

Bridge 系统（位于 `bridge/` 目录）让用户能够从 iOS、Android 或 Web 版的 Claude 应用向运行在本机或云端服务器上的 Claude Code 发送指令。这是"Remote Control"功能的底层实现，核心思想是：将 claude.ai 的对话前端与 Claude Code 的工具执行能力通过一套轮询加 WebSocket 的协议连接起来。

### 架构概览

```mermaid
graph TD
    A[Claude iOS / Web] -->|HTTPS 轮询| B[claude.ai 后端\nCCR v2]
    B -->|分发工作项 WorkItem| C[Bridge 主循环\nbridgeMain.ts]
    C -->|解码 WorkSecret| D[ReplBridge\nreplBridge.ts]
    D -->|HybridTransport| E[Session Ingress\n会话入口]
    E -->|WebSocket 读| D
    E -->|HTTP POST 写| D
    D --> F[本地 Claude Code REPL]
    F -->|工具执行结果| D
```

### 关键文件

| 文件 | 职责 |
|------|------|
| `bridgeMain.ts` | 主循环：轮询工作队列、生成 worktree、管理生命周期 |
| `replBridge.ts` | 单会话核心：建立传输层、转发消息、处理控制流 |
| `replBridgeTransport.ts` | v1/v2 传输工厂函数 |
| `jwtUtils.ts` | JWT 解码与令牌自动刷新调度器 |
| `trustedDevice.ts` | 可信设备令牌的注册与存储 |
| `pollConfigDefaults.ts` | 轮询间隔配置（含 GrowthBook 远程调参） |

### 轮询状态与会话模式

Bridge 有三种会话产生模式（`SpawnMode`），由 `--spawn` 参数控制：

```typescript
// bridge/types.ts — SpawnMode 定义
export type SpawnMode = 'single-session' | 'worktree' | 'same-dir'
```

- `single-session`：在当前目录运行一个会话，结束即退出
- `worktree`：每个会话获得独立的 Git worktree，适合并发作业
- `same-dir`：所有会话共享工作目录（会相互覆盖，慎用）

轮询间隔由 `pollConfigDefaults.ts` 定义，分为"未满载"和"已满载"两档：

```typescript
// bridge/pollConfigDefaults.ts
const POLL_INTERVAL_MS_NOT_AT_CAPACITY = 2000      // 2 秒，快速接活
const POLL_INTERVAL_MS_AT_CAPACITY = 600_000        // 10 分钟，维持心跳
```

### 令牌刷新调度器

Bridge 会话使用短期 JWT 作为 session-ingress 的访问凭证。`jwtUtils.ts` 中的 `createTokenRefreshScheduler` 在令牌过期前 5 分钟主动触发刷新，避免会话在长时间运行后因认证失败中断：

```typescript
// bridge/jwtUtils.ts — 刷新调度器创建
export function createTokenRefreshScheduler({
  getAccessToken,
  onRefresh,
  label,
  refreshBufferMs = TOKEN_REFRESH_BUFFER_MS, // 默认 5 分钟
}: {
  getAccessToken: () => string | undefined | Promise<string | undefined>
  onRefresh: (sessionId: string, oauthToken: string) => void
  label: string
  refreshBufferMs?: number
}): {
  schedule: (sessionId: string, token: string) => void
  scheduleFromExpiresIn: (sessionId: string, expiresInSeconds: number) => void
  cancel: (sessionId: string) => void
  cancelAll: () => void
}
```

调度器内部用"generation 计数器"解决 `setTimeout` 的竞态：每次 `schedule()` 或 `cancel()` 都会递增 generation，正在飞行的异步刷新回调会比对 generation，若已失效则静默退出。

### 可信设备机制

为了给 Bridge 会话提供更高的安全等级（`SecurityTier=ELEVATED`），claude.ai 引入了可信设备令牌机制。`trustedDevice.ts` 在用户登录后立即向后端注册当前设备，并将返回的长期令牌（90 天滚动有效期）存入系统密钥链（Keychain / Secret Service）：

```typescript
// bridge/trustedDevice.ts — 设备注册核心逻辑（简化）
response = await axios.post(
  `${baseUrl}/api/auth/trusted_devices`,
  { display_name: `Claude Code on ${hostname()} · ${process.platform}` },
  { headers: { Authorization: `Bearer ${accessToken}` } }
)
storageData.trustedDeviceToken = response.data.device_token
secureStorage.update(storageData)
```

该功能受 GrowthBook 特性门控（`tengu_sessions_elevated_auth_enforcement`）保护，支持 CLI 侧与服务侧分阶段上线。

### ReplBridgeHandle 接口

`replBridge.ts` 导出的 `ReplBridgeHandle` 是单个 Bridge 会话的完整操作句柄，REPL 主循环通过它向远端发送消息：

```typescript
// bridge/replBridge.ts — 会话句柄类型
export type ReplBridgeHandle = {
  bridgeSessionId: string
  environmentId: string
  sessionIngressUrl: string
  writeMessages(messages: Message[]): void
  writeSdkMessages(messages: SDKMessage[]): void
  sendControlRequest(request: SDKControlRequest): void
  sendControlResponse(response: SDKControlResponse): void
  sendControlCancelRequest(requestId: string): void
  sendResult(): void
  teardown(): Promise<void>
}

export type BridgeState = 'ready' | 'connected' | 'reconnecting' | 'failed'
```

---

## 20.2 CLI 传输层：将输出送达各种消费者

### 功能定位

`cli/transports/` 目录实现了 Claude Code 向外部消费者推送消息的几种传输协议。这些传输层统一实现 `Transport` 接口，消费者可以是远程 IDE、Web UI，也可以是接收结构化 JSON 的 SDK 调用方。

### 传输层家族

**WebSocketTransport**（`WebSocketTransport.ts`）是基础实现：建立 WebSocket 连接，支持指数退避重连（最长等待 10 分钟放弃），并维护 45 秒的活跃性探测定时器。

**HybridTransport**（`HybridTransport.ts`）继承 WebSocketTransport，改写方向：读取仍用 WebSocket，但写入改为 HTTP POST。这是 Bridge 模式的默认传输，原因是：Bridge 的写操作采用 `void transport.write()` 即发即忘，若同时有多个 POST 在飞行，并发写入 Firestore 同一文档会引发冲突风暴。HybridTransport 通过 `SerialBatchEventUploader` 实现严格串行：

```typescript
// cli/transports/HybridTransport.ts — 写入流程注释
/**
 * Write flow:
 *
 *   write(stream_event) ─┐
 *                        │ (100ms timer: 合并内容增量)
 *                        ▼
 *   write(other) ────► uploader.enqueue()
 *                        │
 *                        ▼ serial, batched, retries indefinitely
 *                   postOnce()  (single HTTP POST)
 */
```

对 `stream_event` 类型的消息（LLM 流式输出的内容增量），HybridTransport 会累积 100ms 后批量发送，以减少 POST 次数。其他消息类型会立即刷新已缓存的流式事件，以保证顺序。

**SSETransport**（`SSETransport.ts`）使用 Server-Sent Events 读取、HTTP POST 写入。它实现了 CCR v2 的事件流格式（`event: client_event`），内部维护序列号去重集合，并通过 `Last-Event-ID` 请求头实现断线续传：

```typescript
// cli/transports/SSETransport.ts — 连接时携带续传位点
if (this.lastSequenceNum > 0) {
  sseUrl.searchParams.set('from_sequence_num', String(this.lastSequenceNum))
  headers['Last-Event-ID'] = String(this.lastSequenceNum)
}
```

### structuredIO.ts：结构化 JSON 模式

`cli/structuredIO.ts` 实现了 `--output-format json` 模式下的 I/O 处理器。在该模式下，所有工具调用请求、权限决策、助手消息均以 NDJSON（Newline-Delimited JSON）格式写入 stdout，外部程序（如 CI 系统、IDE 插件）可直接解析：

```
{"type":"assistant","message":{...}}
{"type":"tool_use","id":"...","name":"Read","input":{...}}
{"type":"tool_result","tool_use_id":"...","content":"..."}
{"type":"result","subtype":"success","cost_usd":0.012}
```

`print.ts` 是"无头打印模式"的入口，当 `--print` 参数存在时激活。它绕过交互式 REPL，将单次提示的输出直接打印后退出，适合脚本调用。

---

## 20.3 Remote Sessions：CCR 集成

### 功能定位

`remote/` 目录实现了客户端侧的 CCR（Claude Code Remote）会话管理。与 Bridge 系统不同，这里是"查看者"视角——用户在本地 claude 命令中连接到已经在云端运行的会话，接收消息、提交权限决策，而不是启动新会话。

### 关键文件

`RemoteSessionManager.ts` 是核心。它通过 `SessionsWebSocket`（封装了重连逻辑的 WebSocket 客户端）接收来自 CCR 的消息，并将控制消息（权限请求、控制取消）分派给调用方：

```typescript
// remote/RemoteSessionManager.ts — 会话配置
export type RemoteSessionConfig = {
  sessionId: string
  getAccessToken: () => string
  orgUuid: string
  hasInitialPrompt?: boolean
  /**
   * When true, this client is a pure viewer.
   * Ctrl+C/Escape do NOT send interrupt to the remote agent.
   */
  viewerOnly?: boolean
}
```

`viewerOnly` 模式用于 `claude assistant` 子命令——用户可以旁观远端会话的执行过程，但不发送中断信号，也不更新会话标题。

`sdkMessageAdapter.ts` 负责在 CCR 的 wire 格式与 Claude Code SDK 消息格式之间做适配，屏蔽版本差异。

---

## 20.4 Direct Connect：IDE 扩展的直连通道

### 功能定位

`server/` 目录实现了一个轻量级的 HTTP + WebSocket 服务器，专为 IDE 扩展（如 VS Code 插件、JetBrains 插件）提供进程内直连能力。与 Bridge 的云端中转不同，Direct Connect 完全在本机完成通信，延迟极低。

### 协议流程

```typescript
// server/createDirectConnectSession.ts — 创建会话请求
resp = await fetch(`${serverUrl}/sessions`, {
  method: 'POST',
  headers,
  body: jsonStringify({ cwd, dangerously_skip_permissions: true }),
})
// 返回: { session_id, ws_url, work_dir }
```

IDE 扩展向 Claude Code 进程内的 HTTP 服务 POST `/sessions`，获得 WebSocket URL，随后通过 WebSocket 订阅 `StdoutMessage` 事件流。`DirectConnectSessionManager`（`directConnectManager.ts`）在客户端侧管理连接，并将收到的消息分派给 `onMessage` / `onPermissionRequest` 回调。

这套协议与 SDK 的 `--output-format json` 模式共用消息格式，IDE 插件无需了解内部细节即可显示实时输出。

---

## 20.5 Vim 模式：REPL 中的 Vi 键绑定

### 功能定位

`vim/` 目录为 REPL 的提示输入框（`PromptInput`）实现了一套完整的 Vim 键绑定。用户可通过设置开启该功能，随后在输入框中使用 Normal、Insert、Visual 模式进行文本编辑，体验接近终端 Vim。

### 状态机设计

Vim 模式的核心是一个纯函数状态机，`types.ts` 用 TypeScript 的联合类型完整描述了所有可能的状态：

```typescript
// vim/types.ts — 完整状态定义
export type VimState =
  | { mode: 'INSERT'; insertedText: string }
  | { mode: 'NORMAL'; command: CommandState }

export type CommandState =
  | { type: 'idle' }
  | { type: 'count'; digits: string }
  | { type: 'operator'; op: Operator; count: number }
  | { type: 'operatorCount'; op: Operator; count: number; digits: string }
  | { type: 'operatorFind'; op: Operator; count: number; find: FindType }
  | { type: 'operatorTextObj'; op: Operator; count: number; scope: TextObjScope }
  | { type: 'find'; find: FindType; count: number }
  | { type: 'g'; count: number }
  | { type: 'replace'; count: number }
  | { type: 'indent'; dir: '>' | '<'; count: number }
```

状态图注释直接内嵌在 `types.ts` 头部，清楚地展示了 Normal 模式下每个按键如何触发状态转换：

```
idle ──┬─[d/c/y]──► operator
       ├─[1-9]────► count
       ├─[fFtT]───► find
       ├─[g]──────► g
       ├─[r]──────► replace
       └─[><]─────► indent
```

### 转换函数

`transitions.ts` 的 `transition()` 函数是状态机的驱动器，接收当前状态、输入字符和操作上下文，返回下一个状态和（可选的）待执行副作用：

```typescript
// vim/transitions.ts — 主分发函数
export function transition(
  state: CommandState,
  input: string,
  ctx: TransitionContext,
): TransitionResult {
  switch (state.type) {
    case 'idle':    return fromIdle(input, ctx)
    case 'count':   return fromCount(state, input, ctx)
    case 'operator': return fromOperator(state, input, ctx)
    // ...其余状态
  }
}

export type TransitionResult = {
  next?: CommandState   // 无则回 idle
  execute?: () => void  // 有副作用则立即执行
}
```

`PersistentState` 跨命令保存"寄存器"（剪贴板内容）、"最后查找字符"和"最后修改"，用于支持 `.` 重复命令和 `;` / `,` 重复查找。

### 操作符与文本对象

`operators.ts` 实现了 d/c/y 等操作符与运动命令的组合执行，例如 `dw`（删除单词）、`ci"` （修改引号内文本）。`textObjects.ts` 定义了 `iw`、`a"`、`i(` 等文本对象的范围计算逻辑。`motions.ts` 实现了 h/j/k/l、w/b/e、0/^/$ 等运动命令的光标偏移计算。

---

## 20.6 Migrations：配置数据的平滑迁移

### 功能定位

`migrations/` 目录存放了一系列"一次性数据迁移"脚本，在 Claude Code 启动时依序执行，将老版本 `settings.json` 或全局配置中的字段升级为新格式。这类迁移通常是幂等的，只在检测到需要迁移的条件时才写入。

### 典型迁移模式

以 `migrateSonnet45ToSonnet46.ts` 为例，它将用户手动固定为 Sonnet 4.5 的模型字符串迁移到通用别名 `sonnet`：

```typescript
// migrations/migrateSonnet45ToSonnet46.ts
export function migrateSonnet45ToSonnet46(): void {
  // 只迁移一方订阅用户，API 用户不受影响
  if (getAPIProvider() !== 'firstParty') return
  if (!isProSubscriber() && !isMaxSubscriber()) return

  const model = getSettingsForSource('userSettings')?.model
  // 精确匹配，不误伤其他设置
  if (model !== 'claude-sonnet-4-5-20250929' && /* ... */) return

  const has1m = model.endsWith('[1m]')
  updateSettingsForSource('userSettings', {
    model: has1m ? 'sonnet[1m]' : 'sonnet',
  })
}
```

另一个典型例子 `migrateAutoUpdatesToSettings.ts` 将存储在全局配置（`~/.claude/config`）中的 `autoUpdates: false` 标志迁移到 `settings.json` 的 `env.DISABLE_AUTOUPDATER` 字段：这是从"全局配置字段"向"环境变量注入"模式演进的典型案例，有利于企业管理员通过 MDM 统一管控。

### 迁移调用位置

所有迁移函数在应用启动时的初始化阶段被集中调用，顺序执行，每次调用都是幂等的（先检查条件，条件不满足则直接返回）。

现有迁移列表展示了模型别名演进的历史轨迹：

| 迁移脚本 | 内容 |
|----------|------|
| `migrateFennecToOpus.ts` | Fennec 内部代号 → Opus |
| `migrateLegacyOpusToCurrent.ts` | 旧 Opus 字符串 → 当前格式 |
| `migrateOpusToOpus1m.ts` | Opus → Opus 1m |
| `migrateSonnet1mToSonnet45.ts` | Sonnet 1m → Sonnet 4.5 |
| `migrateSonnet45ToSonnet46.ts` | Sonnet 4.5 → Sonnet 4.6 |
| `migrateReplBridgeEnabledToRemoteControlAtStartup.ts` | Bridge 配置键重命名 |
| `migrateAutoUpdatesToSettings.ts` | 自动更新偏好 → 环境变量 |

---

## 20.7 Utils 全景：564 个文件的工具库

`utils/` 是整个代码库中规模最大的目录，包含 564 个文件。以下列出几个在理解整体架构时最有参考价值的子目录。

### bash/ — Shell 命令分析

`bash/` 子目录实现了对 shell 命令的静态分析，这是权限系统能够理解"这条命令在做什么"的基础。

核心是 `bashParser.ts` + `ast.ts`，基于 tree-sitter 解析 bash 语法树。`commands.ts` 提取命令名、参数、管道结构。`shellQuoting.ts` 正确处理单引号、双引号与转义序列，避免误判。`shellPrefix.ts` 识别环境变量前缀（如 `NODE_ENV=production npm run build`）。

### permissions/ — 权限规则引擎

第 14 章（Hooks 层）中提到的权限系统，其核心规则求值逻辑就在 `permissions/` 子目录中：

- `PermissionRule.ts`：规则数据类型（allow/deny + 匹配模式）
- `permissionRuleParser.ts`：从配置文件解析规则字符串
- `shellRuleMatching.ts`：将 shell 命令与规则进行模糊匹配
- `bashClassifier.ts`：基于命令特征对操作危险程度分类
- `dangerousPatterns.ts`：高危命令模式的静态白名单/黑名单
- `yoloClassifier.ts`：`--dangerously-skip-permissions` 模式下的快速放行分类器

### swarm/ — 多智能体协调

`swarm/` 子目录支撑了第 16 章介绍的多智能体（Swarm）功能。关键文件：

- `backends/`：并发执行后端（进程内 vs 子进程）
- `leaderPermissionBridge.ts`：Leader 代理收集子代理的权限请求，汇总后呈现给用户
- `teammateInit.ts`：子代理初始化流程
- `reconnection.ts`：子代理重连逻辑

### settings/ — 配置加载

`settings/` 管理 Claude Code 的多层配置合并（系统级 → 用户级 → 项目级 → 本地级）：

- `settings.ts`：主读写函数 `getSettingsForSource` / `updateSettingsForSource`
- `settingsCache.ts`：带失效机制的设置缓存
- `validation.ts`：Zod schema 驱动的配置校验
- `mdm/`：企业 MDM（Mobile Device Management）管控策略读取

### model/ — 模型选择

`model/` 处理"用户说要用哪个模型"到"实际 API 调用用哪个字符串"的全链路逻辑：

- `aliases.ts`：`sonnet`、`opus`、`haiku` 等别名的实际模型 ID 映射
- `modelCapabilities.ts`：各模型支持的功能特性（1m 上下文、计算机使用等）
- `providers.ts`：一方（claude.ai）、Bedrock、Vertex 等提供方的路由
- `deprecation.ts`：旧模型名的废弃警告与强制迁移逻辑

### telemetry/ — 遥测助手

`telemetry/` 封装了多种遥测后端：

- `events.ts`：所有事件名称的类型定义，确保 `logEvent` 调用时不出错
- `sessionTracing.ts`：基于 OpenTelemetry 的会话级 Trace
- `perfettoTracing.ts`：Perfetto trace 格式导出（供性能分析工具使用）
- `bigqueryExporter.ts`：Anthropic 内部 BigQuery 事件推送

---

## 20.8 杂项模块

### Buddy：同伴精灵系统

`buddy/` 目录实现了 Claude Code 的"同伴"功能——一个基于用户 ID 确定性生成的虚拟精灵，有物种、眼睛、帽子、稀有度和五项能力值。

物种列表有 18 种（duck、goose、blob、cat、dragon 等），稀有度概率从 common（60%）到 legendary（1%）。有趣的是，`types.ts` 中物种名称通过字符码拼接而非直接字面量，以避免触发代码库的内部字符串检查：

```typescript
// buddy/types.ts — 使用字符码规避字符串检查
const c = String.fromCharCode
export const duck = c(0x64,0x75,0x63,0x6b) as 'duck'
export const goose = c(0x67,0x6f,0x6f,0x73,0x65) as 'goose'
```

同伴的"骨架"（物种、稀有度等外观属性）在每次读取时从 `hash(userId)` 重新推导，确保用户无法通过手动编辑配置文件伪造稀有度。"灵魂"（名字、个性描述）才持久化存储在 `~/.claude/config` 中。

### voice/：语音输入

`voice/` 目录目前只有一个文件 `voiceModeEnabled.ts`，是语音输入模式的特性开关检查函数。完整的语音输入处理逻辑应在其他模块中，此处仅作功能开关。

### outputStyles/：输出样式

`outputStyles/loadOutputStylesDir.ts` 实现了自定义输出样式的加载机制。用户可以在 `.claude/output-styles/` 目录或 `~/.claude/output-styles/` 目录下放置 Markdown 文件，每个文件代表一种输出样式，文件名即样式名，正文内容作为附加的系统提示注入对话：

```
.claude/
└── output-styles/
    ├── concise.md      # 简洁模式：只输出结论
    ├── detailed.md     # 详细模式：逐步解释
    └── review.md       # 代码审查格式
```

样式文件支持 frontmatter，可设置 `name`、`description` 和 `keep-coding-instructions` 等元数据。

---

## 本章小结

本章完成了对 Claude Code 周边功能模块的系统性巡礼：

Bridge 系统是连接移动端与本地开发环境的关键基础设施，其轮询机制、JWT 刷新调度和可信设备注册共同构成了安全可靠的远程控制通道。传输层家族（SSE、WebSocket、Hybrid）为不同场景下的消费者提供了最优的通信策略，HybridTransport 的串行批量上传设计尤其值得关注，它用架构约束消除了并发写入引发的冲突问题。

Vim 模式的状态机是一个教科书式的纯函数设计——状态、输入、输出都有精确的类型定义，TypeScript 的穷举检查成为状态转换的天然护栏。迁移系统则以幂等脚本的形式，悄无声息地处理了模型别名演进与配置字段重组的历史包袱。

`utils/` 目录的 564 个文件是整个系统的神经末梢，bash 分析、权限规则引擎、多智能体协调、配置加载、模型选择和遥测等子系统各司其职，共同支撑着前面章节中描述的所有高层功能。Buddy 精灵和 outputStyles 则展示了 Claude Code 在功能完备之余，为用户体验投入的一份不失温度的心意。

理解这些周边模块，有助于在扩展 Claude Code 时找到正确的切入点，也有助于在排查问题时迅速定位责任边界。
