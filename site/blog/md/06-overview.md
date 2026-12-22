# 源码篇总览

基于 Pi v1.10.0 源码逐行核对的架构导读。总览页给出全局；12 个包和 apps/p4 各有深挖子页面。CLI 是 coding-agent 、 agent-core 、 pi-ai 、 tui 。 schema 是新的共享底层。 chord 、 durable 、 env 支撑 apps/p4 （以及仍标为原型的 apps/p2 ）。v1.1.0 的 protocol 、 client 、 server 已从仓库删除。共 127 张手绘架构图，每个结论都链接到 v1.10.0 标签中的具体代码行。

| | |
| --- | --- |
| 图 | 4 |
| 阅读 | 约 3 分钟 / 8 min |
| 交互版 | [打开](https://pi-analysis-apv.pages.dev/code/v1.10.0/index.html) |
| 长文版 | [打开](https://pi-analysis-apv.pages.dev/blog/overview/) |
| 版本 | Pi v1.10.0 (`23b38e6`) |

| | |
| --- | --- |
| 个 workspace 包 | 12 |
| 行 TypeScript 源码 | 324k |
| 行测试代码 | 593k |
| 个内置 LLM provider | 44 |
| 个内置工具 | 8 |
| 种扩展事件 | 41 |
| 种 RPC 命令 | 33 |
| 张手绘架构图 | 127 |

*01 Architecture*

## 对应的架构概念

> **一句话结论** 这一页是 v1.10.0 源码快照的目录。先懂为什么，去架构篇；这里按四条架构线对照代码。

### [Pi CLI](https://pi-analysis-apv.pages.dev/blog/architecture/#cli)

`packages/coding-agent`：pi-agent-core + pi-tui，本地 JSONL 会话。

### [Pi Durable](https://pi-analysis-apv.pages.dev/blog/architecture/#durable)

`packages/durable`：原子提交、可插拔存储、park / replay。

### [Pi Roam](https://pi-analysis-apv.pages.dev/blog/architecture/#roam)

`apps/roam`（v1.10.0 快照里仍叫 `apps/p4`）：Chord + Durable，每人一个 Pi。

[打开版本无关的架构篇 →](https://pi-analysis-apv.pages.dev/blog/architecture/)

*02 Packages*

## 12 个包与应用

> **一句话结论** 按四条架构线进入每个包：共享底座、CLI 线、平台线、工程与评测。CLI 是 `coding-agent → agent-core → pi-ai`，外加 `tui`；它不依赖 `chord` 或 `pi-durable`。`apps/p4` 是 chord 与 durable 的产品，v1.11.0 起改名为 `apps/roam`。v1.1.0 里的 `protocol`、`client`、`server` 在 v1.10.0 已经不在仓库里。

### 共享底座

两条运行时都用的库，不是第三条产品线。

### [pi-ai](https://pi-analysis-apv.pages.dev/blog/pi-ai/)

统一的 LLM API：模型目录、认证、44 个 provider 模块、事件流

已完成 · 31,271 LOC 207 tests 2 deps

### [schema](https://pi-analysis-apv.pages.dev/blog/schema/)

不使用 eval 的 JSON Schema 构建器与校验器

已完成 · 4,852 LOC 8 tests 0 deps

### [codemode](https://pi-analysis-apv.pages.dev/blog/codemode/)

沙箱化 JavaScript 执行：唯一能力是调用注入的工具

已完成 · 4,248 LOC 8 tests 0 deps

### [mcp](https://pi-analysis-apv.pages.dev/blog/mcp/)

独立的 Model Context Protocol 客户端

已完成 · 5,863 LOC 18 tests 1 deps

### [telemetry](https://pi-analysis-apv.pages.dev/blog/telemetry/)

与厂商无关的遥测契约与类型化 schema 工具

已完成 · 1,630 LOC 6 tests 0 deps

### CLI 线

单进程终端代理：coding-agent、agent-core、tui。

### [agent-core](https://pi-analysis-apv.pages.dev/blog/agent-core/)

通用 Agent：状态、事件循环、工具执行与钩子

已完成 · 2,549 LOC 5 tests 2 deps

### [tui](https://pi-analysis-apv.pages.dev/blog/tui/)

差分渲染的终端 UI 库

已完成 · 20,613 LOC 50 tests 0 deps

### [coding-agent](https://pi-analysis-apv.pages.dev/blog/coding-agent/)

编码智能体 CLI：工具、会话树、压缩、扩展与运行模式（不依赖 durable）

已完成 · 81,019 LOC 385 tests 6 deps

### 平台线

Durable 与 Chord，以及建在它们上面的 apps/p4（v1.11.0 起改名为 apps/roam / Pi Roam）。

### [durable](https://pi-analysis-apv.pages.dev/blog/durable/)

持久化的会话、任务与文档运行时（分组提交）

已完成 · 36,436 LOC 112 tests 5 deps

### [chord](https://pi-analysis-apv.pages.dev/blog/chord/)

跨进程对象运行时：契约、文档、链接与可热重载的插件

已完成 · 87,329 LOC 320 tests 2 deps

### [p4](https://pi-analysis-apv.pages.dev/blog/p4/)

每人一个 Pi：本机服务器、每会话一个 worker、插件 facet · 快照路径 apps/p4，v1.11.0 改名为 apps/roam

已完成 · 43,677 LOC 712 tests 7 deps

### 工程与评测

远程执行环境与行为评测。

### [env](https://pi-analysis-apv.pages.dev/blog/env/)

Pi Durable 的远程执行环境（经 SSH 部署的小型守护进程）

已完成 · 3,262 LOC 15 tests 2 deps

### [evals](https://pi-analysis-apv.pages.dev/blog/evals/)

私有包：行为评测与成对的文档提升对比（Docker 隔离）

已完成 · 1,449 LOC 6 tests 0 deps

第一版中按包划分的章节已迁移到对应子页面（旧链接 `index.html#loop` 等会自动跳转）：

- [Agent 循环](https://pi-analysis-apv.pages.dev/blog/agent-core/#loop) → `agent-core`
- [工具调用执行](https://pi-analysis-apv.pages.dev/blog/agent-core/#toolexec) → `agent-core`
- [Provider 抽象](https://pi-analysis-apv.pages.dev/blog/pi-ai/#providers) → `pi-ai`
- [会话持久化与分支](https://pi-analysis-apv.pages.dev/blog/coding-agent/#session) → `coding-agent`
- [上下文压缩](https://pi-analysis-apv.pages.dev/blog/coding-agent/#compaction) → `coding-agent`
- [扩展生命周期](https://pi-analysis-apv.pages.dev/blog/coding-agent/#extensions) → `coding-agent`
- [运行模式](https://pi-analysis-apv.pages.dev/blog/coding-agent/#modes) → `coding-agent`
- [TUI 渲染](https://pi-analysis-apv.pages.dev/blog/tui/#tui) → `tui`

## 如何阅读这些图

Run modes pi-coding-agent Extensions pi-agent-core pi-ai pi-tui Infra

- 颜色 = 代码所在的层 / 包，所有页面、图、表与幻灯片一致。
- 圆角容器 = 包或层；卡片 = 类、函数或组件；深色胶囊 = 起止点；红色 = 错误路径。
- 实线箭头 = 调用 / 依赖；虚线 = 事件、异步返回或 devDependency；流动的虚线标出主路径；圆形数字 = 执行顺序。
- 每张图都带图例。鼠标悬停某个组件会高亮它的连线；点击图可放大、滚轮缩放、拖动平移。

*03 pi-coding-agent*

## 包依赖图

> **一句话结论** 12 个 workspace 包，再加上 `apps/`。`pi` 命令在 `pi-coding-agent`，它不依赖 `chord` 或 `pi-durable`。`apps/p4` 才用那两个运行时。

![内部依赖：实线 = dependencies，虚线 = devDependencies](images/packages.svg)

内部依赖：实线 = dependencies，虚线 = devDependencies

### 要点

- `pi-coding-agent` 直接依赖 `pi-agent-core`、`pi-ai`、`pi-tui`、`pi-mcp`、`pi-codemode` 和 `pi-schema`。
- `pi-schema` 没有内部依赖。`pi-tui` 和 `pi-codemode` 也没有。`pi-mcp`、`pi-ai`、`pi-agent-core`、`chord` 都依赖 `pi-schema`。
- `pi-durable` 与 `pi-env` 建在 `chord` 上。v1.1.0 的 `pi-protocol`、`pi-client`、`pi-server` 在 v1.10.0 的 `packages/` 里已经不存在。
- `pi-evals` 用 devDependency 依赖 coding-agent 与 pi-ai。`apps/p2` 的 README 把它标成即将移除的原型。

### 工作原理

1. 根 `package.json` 的 workspaces 包含 `packages/*` 和 `apps/*`。
2. `npm run build` 的顺序是 telemetry → schema → chord → tui → codemode → mcp → ai → durable → env → agent → coding-agent。
3. 图中的边直接取自每个包 `package.json` 里的 `@earendil-works/*` 依赖。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [package.json L15](https://github.com/earendil-works/pi/blob/v1.10.0/package.json#L15) | `scripts.build` | workspace 与构建顺序 |
| [packages/coding-agent/package.json L43](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/package.json#L43) | `dependencies` | CLI 的依赖（没有 durable） |
| [packages/schema/package.json L20](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/package.json#L20) | `sideEffects` | schema 没有运行时依赖 |
| [apps/p4/package.json L84](https://github.com/earendil-works/pi/blob/v1.10.0/apps/p4/package.json#L84) | `dependencies` | p4 依赖 chord 与 durable |

*04 pi-coding-agent*

## 分层架构

> **一句话结论** 请求自上而下穿过四层：运行模式 → `AgentSession` → `Agent` 循环 → `pi-ai` 统一事件流。

![自上而下的四层运行时栈](images/layers.svg)

自上而下的四层运行时栈

### 要点

- **pi-ai**：`providers/all.ts` 引入 44 个 provider 工厂，归一成一套流式事件协议 `AssistantMessageEventStream`。`builtinProviders()` 注册其中 43 个；`googleAiUltraProvider` 需要应用自己的 Google 客户端，单独导出。
- **pi-agent-core**：与具体产品无关的工具调用循环，所有策略通过 `AgentLoopConfig` 钩子注入。
- **pi-coding-agent**：`AgentSession` 组装会话、8 个内置工具、扩展、压缩、设置与模型解析。
- **运行模式**：interactive、print（text / json）和 rpc 共享同一个 `AgentSessionRuntime`；只有 interactive 使用 `pi-tui`。

### 工作原理

1. 模式层调用 `AgentSessionRuntime`，它持有当前 `AgentSession`，并在 new / switch / fork 时整体替换会话。
2. `AgentSession` 把自己的逻辑挂到 `Agent` 的钩子上：`prepareNextTurn`、`prepareRequest`、`finishTurn`、`beforeToolCall` 等。
3. `sdk.ts` 把 `streamFn` 设为 `modelRuntime.streamSimple()`，由 `Models` 注册表找到 provider 和对应的 API 实现。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/coding-agent/src/core/agent-session.ts L432](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session.ts#L432) | `AgentSession` | 核心编排对象（约 4.4k 行） |
| [packages/coding-agent/src/core/agent-session-runtime.ts L74](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session-runtime.ts#L74) | `AgentSessionRuntime` | 会话生命周期与替换 |
| [packages/coding-agent/src/core/sdk.ts L412](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/sdk.ts#L412) | `streamFn` | 把 Agent 接到 ModelRuntime |
| [packages/agent/src/agent.ts L194](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent.ts#L194) | `Agent` | 状态、队列与钩子 |
| [packages/ai/src/models.ts L266](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/models.ts#L266) | `Models` | provider / model 注册表 |

*05 pi-coding-agent*

## 一次提示的完整时序

> **一句话结论** 一次用户输入会经过扩展拦截、两次 LLM 请求和一次工具执行；每条消息在 `message_end` 时写入会话文件。

![Interactive 模式下的一次提示（含一次 bash 工具调用）](images/sequence.svg)

Interactive 模式下的一次提示（含一次 bash 工具调用）

### 要点

- `AgentSession.prompt()` 的顺序：扩展命令 → `input` 事件 → 展开 skill 与 prompt template → 若正在流式输出则排队为 steer / follow-up → 预检压缩 → `before_agent_start` → `agent.prompt()`。
- pi-ai 的流事件（`text_delta`、`toolcall_delta` 等）在 agent 层变成 `message_update`。
- `transformContext` 在 coding agent 中调用 `emitContext()`，扩展可以在每次请求前改写消息。

### 工作原理

1. Interactive 模式订阅会话事件，每个 delta 都触发一次（批处理后的）重绘。
2. `AgentSession` 在每个 `message_end` 时调用 `sessionManager.appendMessage()`，会话文件随每条完成的消息增量写入。
3. 工具结果追加到上下文后，循环自动发起下一次请求，直到模型以 `stop` 结束。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/coding-agent/src/core/agent-session.ts L2224](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session.ts#L2224) | `AgentSession.prompt()` | 提示预处理流水线 |
| [packages/coding-agent/src/core/agent-session.ts L1257](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session.ts#L1257) | `appendMessage` | message_end 时持久化 |
| [packages/coding-agent/src/core/sdk.ts L431](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/sdk.ts#L431) | `emitContext` | transformContext → 扩展 |
| [packages/ai/src/types.ts L860](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/types.ts#L860) | `AssistantMessageEvent` | 12 种流事件 |

*06 pi-coding-agent*

## 核心类型

> **一句话结论** `AgentSessionRuntime` 持有 `AgentSession`，后者组合 `Agent`、`SessionManager`、`ExtensionRunner` 和 `ModelRuntime`。

![主要类与接口及其组合关系](images/classes.svg)

主要类与接口及其组合关系

### 要点

- `Agent` 的钩子都是公开字段（`beforeToolCall`、`prepareRequest`、`finishTurn` …），由上层直接赋值或包装。
- `ModelRuntime` 实现 pi-ai 的 `Models` 接口，并允许扩展通过 `registerProvider` 注册 provider。
- `ExtensionRunner` 在 `AgentSession` 内部创建，`bindCore()` 把会话动作暴露给扩展。

### 工作原理

1. `Agent` 维护 steering 与 follow-up 两个队列（`PendingMessageQueue`），转化为循环的 `getSteeringMessages` / `getFollowUpMessages`。
2. `AgentSessionRuntime.fork()` / `switchSession()` 先发出 `session_before_*` 扩展事件，再拆除当前会话并创建新会话。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/agent/src/agent.ts L194](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent.ts#L194) | `Agent` | 队列、状态与订阅 |
| [packages/coding-agent/src/core/agent-session-runtime.ts L285](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session-runtime.ts#L285) | `fork()` | 会话替换 |
| [packages/coding-agent/src/core/session-manager.ts L999](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/session-manager.ts#L999) | `SessionManager` | JSONL 树存储 |
| [packages/coding-agent/src/core/extensions/runner.ts L365](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/extensions/runner.ts#L365) | `ExtensionRunner` | 事件分发 |
| [packages/coding-agent/src/core/model-runtime.ts L175](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/model-runtime.ts#L175) | `ModelRuntime` | implements Models |

*07 Repository*

## 仓库统计

> **一句话结论** 约 324k 行源码、593k 行测试；`coding-agent` 一个包就占了 25% 的源码，测试代码量与源码相当。

统计自标签 `v1.10.0`（`23b38e6`）：只计 `.ts`（不含 `.d.ts`），排除 node_modules 与 dist；src = `src/` 下，test = `test*/` 下或 `*.test.*`。

| 包 | 源文件 | 源码行 | 测试文件 | 测试行 | 全部 .ts |
| --- | --- | --- | --- | --- | --- |
| [chord](https://pi-analysis-apv.pages.dev/blog/chord/) | 370 | 87,329 | 690 | 165,359 | 1061 |
| [coding-agent](https://pi-analysis-apv.pages.dev/blog/coding-agent/) | 268 | 81,019 | 399 | 86,103 | 771 |
| [p4](https://pi-analysis-apv.pages.dev/blog/p4/) | 214 | 43,677 | 865 | 175,756 | 1869 |
| [durable](https://pi-analysis-apv.pages.dev/blog/durable/) | 111 | 36,436 | 191 | 65,563 | 305 |
| [ai](https://pi-analysis-apv.pages.dev/blog/pi-ai/) | 227 | 31,271 | 215 | 54,578 | 505 |
| [tui](https://pi-analysis-apv.pages.dev/blog/tui/) | 47 | 20,613 | 60 | 22,889 | 107 |
| [mcp](https://pi-analysis-apv.pages.dev/blog/mcp/) | 33 | 5,863 | 20 | 4,650 | 54 |
| [schema](https://pi-analysis-apv.pages.dev/blog/schema/) | 43 | 4,852 | 19 | 3,949 | 63 |
| [codemode](https://pi-analysis-apv.pages.dev/blog/codemode/) | 18 | 4,248 | 10 | 2,897 | 31 |
| [env](https://pi-analysis-apv.pages.dev/blog/env/) | 11 | 3,262 | 21 | 4,828 | 33 |
| [agent](https://pi-analysis-apv.pages.dev/blog/agent-core/) | 6 | 2,549 | 8 | 4,329 | 17 |
| [telemetry](https://pi-analysis-apv.pages.dev/blog/telemetry/) | 8 | 1,630 | 8 | 1,073 | 16 |
| [evals](https://pi-analysis-apv.pages.dev/blog/evals/) | 5 | 1,449 | 7 | 844 | 35 |
| 合计 | 1,361 | 324,198 | 2,513 | 592,818 | 4,867 |

## 延伸

- [路线图与变更日志](https://pi-analysis-apv.pages.dev/blog/roadmap/)
- [▶ 演示模式（20 页）](https://pi-analysis-apv.pages.dev/slides.html)
- [架构篇](https://pi-analysis-apv.pages.dev/blog/architecture/)
- [GitHub · v1.10.0](https://github.com/earendil-works/pi/tree/v1.10.0)

---

# English

An architecture walkthrough checked line by line against the Pi v1.10.0 source. This overview gives the big picture. All 12 packages and apps/p4 have a deep-dive page. The CLI is coding-agent , agent-core , pi-ai and tui . schema is the new shared base. chord , durable and env support apps/p4 (and apps/p2 , still marked as a prototype). protocol , client and server from v1.1.0 are gone from the tree. 127 hand-laid diagrams, and every claim links to the exact lines at tag v1.10.0 .

*4 diagrams · 8 min · [Interactive](https://pi-analysis-apv.pages.dev/code/v1.10.0/index.html) · [Blog](https://pi-analysis-apv.pages.dev/blog/overview/)*

| | |
| --- | --- |
| workspace packages | 12 |
| lines of TS source | 324k |
| lines of tests | 593k |
| built-in LLM providers | 44 |
| built-in tools | 8 |
| extension events | 41 |
| RPC command types | 33 |
| hand-laid diagrams | 127 |

*01 Architecture*

## Matching architecture concepts

> **Takeaway** This page is the v1.10.0 source snapshot index. For the why, open Architecture; here the packages are grouped by four architectural lines.

### [Pi CLI](https://pi-analysis-apv.pages.dev/blog/architecture/#cli)

`packages/coding-agent`: pi-agent-core + pi-tui, local JSONL sessions.

### [Pi Durable](https://pi-analysis-apv.pages.dev/blog/architecture/#durable)

`packages/durable`: atomic commits, pluggable storage, park / replay.

### [Pi Roam](https://pi-analysis-apv.pages.dev/blog/architecture/#roam)

`apps/roam` (still `apps/p4` in the v1.10.0 snapshot): Chord + Durable, one Pi per person.

[Open the version-independent Architecture plane →](https://pi-analysis-apv.pages.dev/blog/architecture/)

*02 Packages*

## 12 packages and the apps

> **Takeaway** Enter each package through four architectural lines: Shared Base, CLI Line, Platform Line, and Engineering & Evals. The CLI is `coding-agent → agent-core → pi-ai`, plus `tui`; it does not depend on `chord` or `pi-durable`. `apps/p4` is the product built on chord and durable, renamed to `apps/roam` in v1.11.0. `protocol`, `client` and `server` from v1.1.0 are not in the v1.10.0 tree.

### Shared Base

Libraries both runtimes use; not a third product line.

### [pi-ai](https://pi-analysis-apv.pages.dev/blog/pi-ai/)

Unified LLM API with automatic model discovery and provider configuration

Done · 31,271 LOC 207 tests 2 deps

### [schema](https://pi-analysis-apv.pages.dev/blog/schema/)

JSON Schema builders and validation without eval

Done · 4,852 LOC 8 tests 0 deps

### [codemode](https://pi-analysis-apv.pages.dev/blog/codemode/)

Sandboxed JavaScript execution where the only capability is calling injected tools

Done · 4,248 LOC 8 tests 0 deps

### [mcp](https://pi-analysis-apv.pages.dev/blog/mcp/)

Standalone Model Context Protocol client for pi and other applications

Done · 5,863 LOC 18 tests 1 deps

### [telemetry](https://pi-analysis-apv.pages.dev/blog/telemetry/)

Vendor-neutral telemetry contracts and typed schema utilities for pi

Done · 1,630 LOC 6 tests 0 deps

### CLI Line

Single-process terminal agent: coding-agent, agent-core, tui.

### [agent-core](https://pi-analysis-apv.pages.dev/blog/agent-core/)

General-purpose agent with transport abstraction, state management, and attachment support

Done · 2,549 LOC 5 tests 2 deps

### [tui](https://pi-analysis-apv.pages.dev/blog/tui/)

Terminal User Interface library with differential rendering for efficient text-based applications

Done · 20,613 LOC 50 tests 0 deps

### [coding-agent](https://pi-analysis-apv.pages.dev/blog/coding-agent/)

Coding agent CLI with read, bash, edit, write tools and session management

Done · 81,019 LOC 385 tests 6 deps

### Platform Line

Durable and Chord, plus apps/p4 built on them (renamed to apps/roam / Pi Roam in v1.11.0).

### [durable](https://pi-analysis-apv.pages.dev/blog/durable/)

Durable conversation, task, and document runtime for Pi

Done · 36,436 LOC 112 tests 5 deps

### [chord](https://pi-analysis-apv.pages.dev/blog/chord/)

Object runtime for apps across processes: contracts, documents, a store, links, plugins with hot reload, HTTP, workers, web and terminal clients

Done · 87,329 LOC 320 tests 2 deps

### [p4](https://pi-analysis-apv.pages.dev/blog/p4/)

One Pi per person: a local server, one worker per session, plugin facets · snapshot path apps/p4; renamed to apps/roam in v1.11.0

Done · 43,677 LOC 712 tests 7 deps

### Engineering & Evals

Remote execution environments and behavioural evals.

### [env](https://pi-analysis-apv.pages.dev/blog/env/)

Remote execution environments for Pi Durable: a small daemon deployed over SSH and its ExecutionEnv client

Done · 3,262 LOC 15 tests 2 deps

### [evals](https://pi-analysis-apv.pages.dev/blog/evals/)

Private package: behavioural evals and paired documentation-lift comparisons (Docker-isolated)

Done · 1,449 LOC 6 tests 0 deps

First-edition sections that belong to one package now live on that package's page (old links such as `index.html#loop` redirect automatically):

- [Agent loop](https://pi-analysis-apv.pages.dev/blog/agent-core/#loop) → `agent-core`
- [Tool call execution](https://pi-analysis-apv.pages.dev/blog/agent-core/#toolexec) → `agent-core`
- [Provider abstraction](https://pi-analysis-apv.pages.dev/blog/pi-ai/#providers) → `pi-ai`
- [Session persistence & branching](https://pi-analysis-apv.pages.dev/blog/coding-agent/#session) → `coding-agent`
- [Compaction](https://pi-analysis-apv.pages.dev/blog/coding-agent/#compaction) → `coding-agent`
- [Extension lifecycle](https://pi-analysis-apv.pages.dev/blog/coding-agent/#extensions) → `coding-agent`
- [Run modes](https://pi-analysis-apv.pages.dev/blog/coding-agent/#modes) → `coding-agent`
- [TUI rendering](https://pi-analysis-apv.pages.dev/blog/tui/#tui) → `tui`

## How to read the diagrams

Run modes pi-coding-agent Extensions pi-agent-core pi-ai pi-tui Infra

- Colour = the layer / package the code lives in, identical across every page, diagram, table and slide.
- Rounded containers = packages or layers; cards = classes, functions or components; dark pill = start / end; red = error path.
- Solid arrow = call / dependency; dashed = event, async return or devDependency; animated dashes mark the main path; numbered circles = execution order.
- Every diagram carries its own legend. Hover a component to highlight its connections; click to enlarge, wheel to zoom, drag to pan.

*03 pi-coding-agent*

## Package dependency graph

> **Takeaway** 12 workspace packages, plus `apps/`. The `pi` command is `pi-coding-agent`, which does not depend on `chord` or `pi-durable`. `apps/p4` is what uses those two runtimes.

![Internal deps: solid = dependencies, dashed = devDependencies](images/packages.svg)

Internal deps: solid = dependencies, dashed = devDependencies

### Key points

- `pi-coding-agent` depends on `pi-agent-core`, `pi-ai`, `pi-tui`, `pi-mcp`, `pi-codemode` and `pi-schema`.
- `pi-schema` has no internal dependencies. Neither do `pi-tui` and `pi-codemode`. `pi-mcp`, `pi-ai`, `pi-agent-core` and `chord` all depend on `pi-schema`.
- `pi-durable` and `pi-env` are built on `chord`. `pi-protocol`, `pi-client` and `pi-server` from v1.1.0 are not under `packages/` at v1.10.0.
- `pi-evals` devDepends on coding-agent and pi-ai. The `apps/p2` README marks that app as a prototype that will be removed.

### How it works

1. The root `package.json` workspaces include `packages/*` and `apps/*`.
2. `npm run build` runs telemetry → schema → chord → tui → codemode → mcp → ai → durable → env → agent → coding-agent.
3. Edges are read from each package's `@earendil-works/*` entries in `package.json`.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [package.json L15](https://github.com/earendil-works/pi/blob/v1.10.0/package.json#L15) | `scripts.build` | workspaces and build order |
| [packages/coding-agent/package.json L43](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/package.json#L43) | `dependencies` | CLI dependencies (no durable) |
| [packages/schema/package.json L20](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/package.json#L20) | `sideEffects` | schema has no runtime dependencies |
| [apps/p4/package.json L84](https://github.com/earendil-works/pi/blob/v1.10.0/apps/p4/package.json#L84) | `dependencies` | p4 depends on chord and durable |

*04 pi-coding-agent*

## Layered architecture

> **Takeaway** A request passes down four layers: run mode → `AgentSession` → the `Agent` loop → `pi-ai`'s normalized event stream.

![The four-layer runtime stack, top to bottom](images/layers.svg)

The four-layer runtime stack, top to bottom

### Key points

- **pi-ai**: `providers/all.ts` imports 44 provider factories and normalizes them into one streaming protocol, `AssistantMessageEventStream`. `builtinProviders()` registers 43 of them; `googleAiUltraProvider` needs the app's own Google client and is exported separately.
- **pi-agent-core** is a product-agnostic tool-calling loop; all policy is injected through `AgentLoopConfig` hooks.
- **pi-coding-agent**: `AgentSession` wires in sessions, 8 built-in tools, extensions, compaction, settings and model resolution.
- **Run modes**: interactive, print (text / json) and rpc share one `AgentSessionRuntime`; only interactive uses `pi-tui`.

### How it works

1. Modes call `AgentSessionRuntime`, which owns the current `AgentSession` and replaces it wholesale on new / switch / fork.
2. `AgentSession` attaches its logic to the `Agent` hooks: `prepareNextTurn`, `prepareRequest`, `finishTurn`, `beforeToolCall` and more.
3. `sdk.ts` sets `streamFn` to `modelRuntime.streamSimple()`; the `Models` registry resolves the provider and its API implementation.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/coding-agent/src/core/agent-session.ts L432](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session.ts#L432) | `AgentSession` | the core orchestrator (~4.4k lines) |
| [packages/coding-agent/src/core/agent-session-runtime.ts L74](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session-runtime.ts#L74) | `AgentSessionRuntime` | session lifecycle and replacement |
| [packages/coding-agent/src/core/sdk.ts L412](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/sdk.ts#L412) | `streamFn` | connects Agent to ModelRuntime |
| [packages/agent/src/agent.ts L194](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent.ts#L194) | `Agent` | state, queues and hooks |
| [packages/ai/src/models.ts L266](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/models.ts#L266) | `Models` | provider / model registry |

*05 pi-coding-agent*

## One prompt, end to end

> **Takeaway** One user prompt passes extension interception, two LLM requests and a tool run; every message is persisted to the session file on `message_end`.

![One prompt in interactive mode, with one bash tool call](images/sequence.svg)

One prompt in interactive mode, with one bash tool call

### Key points

- `AgentSession.prompt()` order: extension commands → `input` event → expand skills and prompt templates → queue as steer / follow-up if streaming → pre-prompt compaction check → `before_agent_start` → `agent.prompt()`.
- pi-ai stream events (`text_delta`, `toolcall_delta`, …) become `message_update` agent events.
- In the coding agent `transformContext` calls `emitContext()`, so extensions can rewrite messages before every request.

### How it works

1. Interactive mode subscribes to session events; each delta triggers a (batched) re-render.
2. `AgentSession` calls `sessionManager.appendMessage()` on every `message_end`, so the session file grows with each completed message.
3. After tool results join the context the loop issues the next request automatically, until the model ends with `stop`.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/coding-agent/src/core/agent-session.ts L2224](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session.ts#L2224) | `AgentSession.prompt()` | prompt preprocessing pipeline |
| [packages/coding-agent/src/core/agent-session.ts L1257](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session.ts#L1257) | `appendMessage` | persists on message_end |
| [packages/coding-agent/src/core/sdk.ts L431](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/sdk.ts#L431) | `emitContext` | transformContext → extensions |
| [packages/ai/src/types.ts L860](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/types.ts#L860) | `AssistantMessageEvent` | the 12 stream event types |

*06 pi-coding-agent*

## Key types

> **Takeaway** `AgentSessionRuntime` owns an `AgentSession`, which composes `Agent`, `SessionManager`, `ExtensionRunner` and `ModelRuntime`.

![Main classes and interfaces and how they compose](images/classes.svg)

Main classes and interfaces and how they compose

### Key points

- `Agent` hooks are public fields (`beforeToolCall`, `prepareRequest`, `finishTurn`, …) that the layer above assigns or wraps.
- `ModelRuntime` implements pi-ai's `Models` interface and lets extensions register providers via `registerProvider`.
- `ExtensionRunner` is created inside `AgentSession`; `bindCore()` exposes session actions to extensions.

### How it works

1. `Agent` keeps two queues (`PendingMessageQueue`) for steering and follow-up and exposes them to the loop as `getSteeringMessages` / `getFollowUpMessages`.
2. `AgentSessionRuntime.fork()` / `switchSession()` emit `session_before_*` extension events, then tear down the current session and create a new one.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/agent/src/agent.ts L194](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent.ts#L194) | `Agent` | queues, state, subscription |
| [packages/coding-agent/src/core/agent-session-runtime.ts L285](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session-runtime.ts#L285) | `fork()` | session replacement |
| [packages/coding-agent/src/core/session-manager.ts L999](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/session-manager.ts#L999) | `SessionManager` | JSONL tree store |
| [packages/coding-agent/src/core/extensions/runner.ts L365](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/extensions/runner.ts#L365) | `ExtensionRunner` | event dispatch |
| [packages/coding-agent/src/core/model-runtime.ts L175](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/model-runtime.ts#L175) | `ModelRuntime` | implements Models |

*07 Repository*

## Repository stats

> **Takeaway** About 324k lines of source and 593k of tests; `coding-agent` alone is 25% of the source, and test code roughly matches source code.

Counted at tag `v1.10.0` (`23b38e6`): `.ts` only (no `.d.ts`), node_modules and dist excluded; src = under `src/`, test = under `test*/` or `*.test.*`.

| Package | src files | src LOC | test files | test LOC | all .ts |
| --- | --- | --- | --- | --- | --- |
| [chord](https://pi-analysis-apv.pages.dev/blog/chord/) | 370 | 87,329 | 690 | 165,359 | 1061 |
| [coding-agent](https://pi-analysis-apv.pages.dev/blog/coding-agent/) | 268 | 81,019 | 399 | 86,103 | 771 |
| [p4](https://pi-analysis-apv.pages.dev/blog/p4/) | 214 | 43,677 | 865 | 175,756 | 1869 |
| [durable](https://pi-analysis-apv.pages.dev/blog/durable/) | 111 | 36,436 | 191 | 65,563 | 305 |
| [ai](https://pi-analysis-apv.pages.dev/blog/pi-ai/) | 227 | 31,271 | 215 | 54,578 | 505 |
| [tui](https://pi-analysis-apv.pages.dev/blog/tui/) | 47 | 20,613 | 60 | 22,889 | 107 |
| [mcp](https://pi-analysis-apv.pages.dev/blog/mcp/) | 33 | 5,863 | 20 | 4,650 | 54 |
| [schema](https://pi-analysis-apv.pages.dev/blog/schema/) | 43 | 4,852 | 19 | 3,949 | 63 |
| [codemode](https://pi-analysis-apv.pages.dev/blog/codemode/) | 18 | 4,248 | 10 | 2,897 | 31 |
| [env](https://pi-analysis-apv.pages.dev/blog/env/) | 11 | 3,262 | 21 | 4,828 | 33 |
| [agent](https://pi-analysis-apv.pages.dev/blog/agent-core/) | 6 | 2,549 | 8 | 4,329 | 17 |
| [telemetry](https://pi-analysis-apv.pages.dev/blog/telemetry/) | 8 | 1,630 | 8 | 1,073 | 16 |
| [evals](https://pi-analysis-apv.pages.dev/blog/evals/) | 5 | 1,449 | 7 | 844 | 35 |
| Total | 1,361 | 324,198 | 2,513 | 592,818 | 4,867 |

## Also see

- [Roadmap & changelog](https://pi-analysis-apv.pages.dev/blog/roadmap/)
- [▶ Presentation (20 slides)](https://pi-analysis-apv.pages.dev/slides.html)
- [Architecture](https://pi-analysis-apv.pages.dev/blog/architecture/)
- [GitHub · v1.10.0](https://github.com/earendil-works/pi/tree/v1.10.0)
