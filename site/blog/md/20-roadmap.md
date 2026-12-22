# 路线图与变更日志

站点如何组织、每个包的进度，以及这一版相对 v1.1.0 标签的变化。

| | |
| --- | --- |
| 图 | 0 |
| 阅读 | 约 4 分钟 / 11 min |
| 交互版 | [打开](https://pi-analysis-apv.pages.dev/code/v1.10.0/roadmap/index.html) |
| 长文版 | [打开](https://pi-analysis-apv.pages.dev/blog/roadmap/) |
| 版本 | Pi v1.10.0 (`23b38e6`) |

*01 Roadmap*

## 站点规划

> **一句话结论** 信息架构 = 一个总览页 + 每个包一个子页面，全部使用同一个包模板。计划已完成：全部 13 个包都已深挖（9 项模板齐全、各有 10 页演示），全站 127 张图。

| 包 | npm | 状态 | 定位 |
| --- | --- | --- | --- |
| [agent-core](https://pi-analysis-apv.pages.dev/blog/agent-core/) | `@earendil-works/pi-agent-core` | 已完成 | 通用 Agent：状态、事件循环、工具执行与钩子 |
| [pi-ai](https://pi-analysis-apv.pages.dev/blog/pi-ai/) | `@earendil-works/pi-ai` | 已完成 | 统一的 LLM API：模型目录、认证、44 个 provider 模块、事件流 |
| [coding-agent](https://pi-analysis-apv.pages.dev/blog/coding-agent/) | `@earendil-works/pi-coding-agent` | 已完成 | 编码智能体 CLI：工具、会话树、压缩、扩展与运行模式（不依赖 durable） |
| [tui](https://pi-analysis-apv.pages.dev/blog/tui/) | `@earendil-works/pi-tui` | 已完成 | 差分渲染的终端 UI 库 |
| [mcp](https://pi-analysis-apv.pages.dev/blog/mcp/) | `@earendil-works/pi-mcp` | 已完成 | 独立的 Model Context Protocol 客户端 |
| [codemode](https://pi-analysis-apv.pages.dev/blog/codemode/) | `@earendil-works/pi-codemode` | 已完成 | 沙箱化 JavaScript 执行：唯一能力是调用注入的工具 |
| [schema](https://pi-analysis-apv.pages.dev/blog/schema/) | `@earendil-works/pi-schema` | 已完成 | 不使用 eval 的 JSON Schema 构建器与校验器 |
| [telemetry](https://pi-analysis-apv.pages.dev/blog/telemetry/) | `@earendil-works/pi-telemetry` | 已完成 | 与厂商无关的遥测契约与类型化 schema 工具 |
| [chord](https://pi-analysis-apv.pages.dev/blog/chord/) | `@earendil-works/chord` | 已完成 | 跨进程对象运行时：契约、文档、链接与可热重载的插件 |
| [durable](https://pi-analysis-apv.pages.dev/blog/durable/) | `@earendil-works/pi-durable` | 已完成 | 持久化的会话、任务与文档运行时（分组提交） |
| [env](https://pi-analysis-apv.pages.dev/blog/env/) | `@earendil-works/pi-env` | 已完成 | Pi Durable 的远程执行环境（经 SSH 部署的小型守护进程） |
| [evals](https://pi-analysis-apv.pages.dev/blog/evals/) | `@earendil-works/pi-evals` | 已完成 | 私有包：行为评测与成对的文档提升对比（Docker 隔离） |
| [p4](https://pi-analysis-apv.pages.dev/blog/p4/) | `@earendil-works/p4` | 已完成 | 每人一个 Pi：本机服务器、每会话一个 worker、插件 facet |

*02 Roadmap*

## 包模板

每个包页面按以下 9 项组织；完成的包页面全部覆盖，占位页显示进度。

- ✓ **概览** 定位、依赖、规模、一句话结论
- ✓ **公共 API** 导出路径与导出符号（逐行链接）
- ✓ **内部架构图** 模块 / 文件之间的结构
- ✓ **关键流程** 时序、状态机、数据流
- ✓ **数据类型** 核心接口与它们的关系
- ✓ **扩展点** 宿主可以替换或注入的地方
- ✓ **关键文件** 链接到 v1.10.0 的具体行
- ✓ **测试** 测试文件与用例数
- ✓ **交叉链接** 相关包与相关章节

*03 Roadmap*

## 下一步

1. **计划已完成** — 8 批之后，全部 13 个包都已按同一模板完成深挖：127 张手绘图（第一版 12 张 + 新增 115 张），13 套包演示文稿。没有剩余的批次；之后的工作是随新版本更新。

*04 Changelog*

## 本版站点变更

### 本次更新：整站改到 Pi v1.10.0

- 源码标签从 v1.1.0（abe508e）换成 v1.10.0（23b38e60d）。`packages/` 现为 12 个包：去掉了 `protocol`、`client`、`server`，新增 `schema`。
- `pi-coding-agent` 仍是 JSONL 会话上的 AgentSession，四种模式没变，但它不再依赖 chord 或 pi-durable。`apps/p4` 才是建在 chord 与 durable 上的产品；`apps/p2` 的 README 把它标成即将移除的原型。
- `providers/all.ts` 引入 44 个 provider 工厂，`KnownApi` 有 11 种对话 API。扩展事件仍是 41，RPC 命令仍是 33，内置工具仍是 8（含 powershell）。
- chord 按 v2 重写了深挖：对象、facet、文档事务、链接和插件 rollout。durable 的存储图改为分组提交：Writer、key 与 gate、延迟提交。

### 更早：telemetry 与 evals 完成（第 8 批），当时按 v1.1.0 覆盖全部 14 个包

- telemetry 深挖：新增 8 张图（契约与两个参考上下文、span 模型、一次 startSpan()、适配器契约与 9 个一致性用例、InMemoryTelemetryContext、可序列化 schema、类型化启动器、在 pi 中的使用）。
- evals 深挖：新增 8 张图（三个目录、7 个评测、一次 eval:docs、任务计划、Dockerfile 的 5 个阶段、三层沙箱、一次 harness 运行、报告与一个按 report.ts 规则算出的 report.txt）。
- 两个包各有 10 页的演示文稿；evals 是私有包、没有 exports，公共 API 一节改为 npm 脚本、参数与 src/ 各模块的逐行导出表。
- 路线图计划完成：全部 13 个包已深挖，全站合计 127 张图。

### 上次更新：protocol、client 与 server 完成（第 7 批）

- protocol 深挖：新增 8 张图（三层结构、一条消息的往返、8 种消息、RpcTarget 路由、一条连接上的消息顺序、分帧、严格的 CBOR 子集、与 chord 的分界）。
- client 深挖：新增 8 张图（模块、连接状态机、一个请求、服务订阅、附着与 Chord 适配器、字节传输与 Unix 写队列、本机发现、失败语义与恢复）。
- server 深挖：新增 8 张图（模块、ServerHost 契约、连接阶段与握手、请求处理、SessionRouter、附着的释放、Unix 监听器、错误码与测试工具）。
- 三个包各有 10 页的演示文稿；protocol 与 server 的根入口用 `export *`，公共 API 表改为展开到声明所在的模块并逐行链接；当时全站合计 109 张图。
- telemetry 与 evals 顺延到第 8 批。

### 更早：chord、durable 与 env 完成（第 6 批）

- chord 深挖：新增 8 张图（模块、facet 生命周期、热重载、服务、远程服务、复制状态、增量与草稿、打包与加载）。
- durable 深挖：新增 8 张图（模块、数据模型、一次运行、任务、收件箱、文档、存储、扩展）。
- env 深挖：新增 8 张图（模块、TypeScript 与 Rust 的分工、SSH 部署、帧格式、一次连接、命令执行、文件操作、文件监视）。
- 三个包各有 10 页的演示文稿，公共 API 表按 index.ts 的导出自动生成；当时全站合计 85 张图。

### 更早：mcp 与 codemode 完成（第 5 批）

- mcp 深挖：新增 8 张图（模块、连接生命周期与握手、请求与分页、stdio 传输、Streamable HTTP、OAuth、结果内容与错误、在 pi 中的使用）。
- codemode 深挖：新增 8 张图（模块、三层隔离、一次执行、工具调用往返、脚本 API 与限额、类型与源码格式、TypeScript 声明、在 pi 中的使用）。
- 两个包各有 10 页的演示文稿。
- 演示文稿：较高的图（如 tui 的差分渲染、coding-agent 的会话装配与 JSONL 格式）改用“左文右图”版式，显示得更大。
- telemetry 按路线图留在第 7 批。

### 更早：coding-agent 与 tui 完成

- coding-agent 深挖：新增 9 张图（模块、CLI 启动、AgentSession 装配、会话替换、内置工具、JSONL 格式、扩展 API、RPC 协议、设置与资源），并保留第一版的 4 节
- tui 深挖：新增 8 张图（模块、组件模型、差分渲染、两种屏幕、输入与按键、编辑器与补全、覆盖层、终端能力）。
- 两个包各有 10 页的演示文稿；两个包的公共 API 表按 index.ts 的导出自动生成。
- 修复：中文幻灯片页脚显示英文站名。

### 信息架构

- 单页 → 总览 + 14 个包子页面 + 路线图；全站顶部导航带包切换器，子页面有面包屑。
- 第一版 12 节全部保留：4 节留在总览，8 节迁到所属包页面；旧锚点自动跳转。

### 新内容

- agent-core 与 pi-ai 深挖：新增 16 张手绘图（当时合计 28 张），公共 API、扩展点、测试与交叉链接。
- 两个包各自的演示文稿；12 个包的自动占位页。

### 源码版本

- 分析对象从开发中的提交 `4130bd5` 改为发布标签 `v1.10.0`（`23b38e6`，2026-12-11）；所有 GitHub 链接改为指向该标签，所有行号重新计算。
- v1.1.0 那一版的构建断言过：14 个包的版本都是 1.1.0。当前构建改为断言 12 个包的版本都是 1.10.0，并核对 v1.10.0 的 provider、API、事件和 RPC 计数。

### 名称

- 站点更名为“图解 Pi Agent”。

*05 Changelog*

## Pi 1.10.0 变更日志

Pi v1.10.0 发布于 2026-12-11。以下摘自各包 CHANGELOG.md 的 `[1.10.0]` 段（原文为英文，每类最多显示 4 条）。合计：Added 10 · Fixed 10 · New Features 3 · Breaking Changes 3 · Changed 5。

**agent-core** 已完成

该版本没有单独的条目。

[CHANGELOG.md · (1.10.0) · 2026-12-11 L3](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/CHANGELOG.md#L3)

**pi-ai** 已完成 Added 2 Fixed 1

#### Added · 2

- Added the `claudeCodeToolNames` option (`anthropicProvider({ claudeCodeToolNames: false })`, `anthropicMessagesApi(settings)`, or per request on `AnthropicOptions`) to send tools under their own names with an …
- Added GPT-6.3 Astra (`gpt-6.3-astra`) to the OpenAI and OpenAI Codex providers with official pricing ($8 input, $0.40 cached input, $10 cache writes, $40 output; long-context tier above 272k), tool search, …

#### Fixed · 1

- Fixed Qwen Token Plan models with a thinking toggle (qwen3.8, DeepSeek V4, Kimi K3.1) clamping thinking level `off` to `low`, and capped thinking on toggle-only qwen3.6/qwen3.7 models with `thinking_budget` …

[CHANGELOG.md · (1.10.0) · 2026-12-11 L3](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/CHANGELOG.md#L3)

**coding-agent** 已完成 New Features 3 Breaking Changes 1 Added 2 Changed 4 Fixed 5

#### Breaking Changes · 1

- The `codemode` tool's `reachesTools` returns no tools: its scripts wait for tools that are still coming through pending namespaces, so an extension that registers tools late from its `tool_call` handler no …

#### Added · 2

- Added GPT-6.3 Astra (`gpt-6.3-astra`) to the `openai` and `openai-codex` providers. It rejects reasoning effort `none` and `minimal`, so thinking level `off` is unavailable
- Added `pi.registerPendingNamespace(namespace, ready)` and `pi.getPendingNamespaces()` to declare a tool namespace whose tools are still coming, named `<namespace>__<tool>`; `ready` resolves once they are …

#### Changed · 4

- Codemode scripts no longer wait for MCP servers they might reach before they start. A server with `codemode` or `deferred` tools is a pending namespace while it connects without tools registered (its first …
- The one-time Pi to Radius intro no longer plays on startup.
- Made regular-mode rendering of long transcripts faster: rows above the screen whose line did not change reuse the last frame's result. A frame of a 50,000-line transcript takes about 8 ms instead of 57 ms, and …
- Made wrapping, truncation and overlay compositing of non-ASCII text faster by skipping `Intl.Segmenter` for characters that always stand alone, including Greek and Cyrillic (#6665, #12990 by @petrroll)

#### Fixed · 5

- Fixed the system prompt's `model` section naming the previous model after a model switch for extensions: `before_agent_start` (`event.systemPrompt`, `systemPromptOptions`, `ctx.getSystemPrompt()`) and …
- Fixed llama.cpp thinking levels: models whose chat template reports reasoning effort levels (llama.cpp's `chat_template_caps.reasoning_effort_levels`, such as Qwen3.8 with `low`, `medium`, `xhigh`) now offer …
- Fixed the cache miss notice blaming a model switch after cache warming on providers whose returned model ID differs from the configured one (e.g. GitHub Copilot `claude-opus-5.5` served as `claude-opus-5-5`) …
- Fixed the same `AGENTS.md` being added to the system prompt twice when the agent dir and an ancestor directory reach it through a symlink or, on Windows, in different casing (`PI_CODING_AGENT_DIR=C:\Temp\demo` …
- …

[CHANGELOG.md · (1.10.0) · 2026-12-11 L3](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/CHANGELOG.md#L3)

**tui** 已完成 Fixed 2

#### Fixed · 2

- Fixed slow wrapping, truncation and overlay compositing of non-ASCII text: they ran `Intl.Segmenter` on every non-ASCII run instead of splitting characters that always stand alone, and Greek and Cyrillic now …
- Fixed regular mode processing and comparing every transcript line on every frame (working indicator, typing, streaming): rows above the screen whose line did not change reuse the last frame's result, and lines …

[CHANGELOG.md · (1.10.0) · 2026-12-11 L3](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/CHANGELOG.md#L3)

**mcp** 已完成

该版本没有单独的条目。

[CHANGELOG.md · (1.10.0) · 2026-12-11 L3](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/CHANGELOG.md#L3)

**codemode** 已完成 Added 2

#### Added · 2

- Pending namespaces: `CodemodeExecuteOptions.pendingNamespaces` names namespaces whose tools may arrive while a script runs, such as an MCP server that is still connecting. A member under one that `tools` lacks …
- Members compare by their `__`-separated segments without case and punctuation also once a namespace's tools are there (`tools.MCP.Docs.Search`), and a member that matches a tool that way wins over a namespace …

[CHANGELOG.md · (1.10.0) · 2026-12-11 L3](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/CHANGELOG.md#L3)

**schema** 已完成

该版本没有单独的条目。

[CHANGELOG.md · (1.10.0) · 2026-12-11 L3](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/CHANGELOG.md#L3)

**telemetry** 已完成

该版本没有单独的条目。

[CHANGELOG.md · (1.10.0) · 2026-12-11 L3](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/CHANGELOG.md#L3)

**chord** 已完成 Breaking Changes 1 Added 1

#### Breaking Changes · 1

- A build refuses another path of a host package's package than the kind lists (`react-dom/client` where `react-dom` is a host package, `@base-ui/react/menu` beside `@base-ui/react/accordion`), from the plugin's …

#### Added · 1

- Files an app's API publishes (`AppApi.files`: the API package's directory, its own modules, the build's conditions): an import of a subpath of a listed API version that is none of its modules …

[CHANGELOG.md · (1.10.0) · 2026-12-11 L3](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/CHANGELOG.md#L3)

**durable** 已完成 Added 1

#### Added · 1

- Pending namespaces: `ToolNamespace.pending` marks a namespace whose tools may still arrive (an MCP server connecting), and `Extension.namespaces` declares namespaces besides an extension's own and its tools'. …

[CHANGELOG.md · (1.10.0) · 2026-12-11 L3](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/CHANGELOG.md#L3)

**env** 已完成 Breaking Changes 1 Added 2 Changed 1 Fixed 2

#### Breaking Changes · 1

- pi-env keeps its files where each platform expects them (`docs/paths.md`): the deployed daemon goes to the remote's Tools folder (`~/Library/Application Support/Pi/Tools` on macOS, `~/.local/share/pi/tools` on …

#### Added · 2

- `pi-env paths [--state DIR] [--json]` prints the agent's data and state directories and the Tools folder.
- `piFoldersOn(platform, env, home)`, `envPathsOn(platform, env, home)` and `remoteToolsDir(remote)`: the family folders of Pi's tools per kind (config, data, state, cache) and pi-env's folders on any platform, …

#### Changed · 1

- File search (`searchQuery`) ranks names starting with the query with names equal to it, shallower entries first and an equal name before a start at the same depth: `dev` finds `Development/` before a `DEV.md` …

#### Fixed · 2

- `detectPlatform` refuses a remote home that is not an absolute path, and starting a daemon on Windows through cmd.exe refuses a path with characters cmd.exe interprets.
- Input written to a kept terminal right after `openTerminal` or `attachTerminal` returned could be dropped: the daemon reported the terminal before `ptyWrite` could reach it.

[CHANGELOG.md · (1.10.0) · 2026-12-11 L3](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/CHANGELOG.md#L3)

**evals** · 没有 CHANGELOG.md

**p4** · 没有 CHANGELOG.md

## 延伸

- [← 返回源码篇](https://pi-analysis-apv.pages.dev/blog/overview/)

---

# English

How the site is organised, where each package stands, and what changed relative to the v1.1.0 tag.

*0 diagrams · 11 min · [Interactive](https://pi-analysis-apv.pages.dev/code/v1.10.0/roadmap/index.html) · [Blog](https://pi-analysis-apv.pages.dev/blog/roadmap/)*

*01 Roadmap*

## Site plan

> **Takeaway** Information architecture = one overview page + one page per package, all following the same package template. The plan is complete: all 13 packages are fully covered (all nine template parts, a 10-slide deck each), 127 diagrams site-wide.

| Package | npm | Status | Role |
| --- | --- | --- | --- |
| [agent-core](https://pi-analysis-apv.pages.dev/blog/agent-core/) | `@earendil-works/pi-agent-core` | Done | General-purpose agent with transport abstraction, state management, and attachment support |
| [pi-ai](https://pi-analysis-apv.pages.dev/blog/pi-ai/) | `@earendil-works/pi-ai` | Done | Unified LLM API with automatic model discovery and provider configuration |
| [coding-agent](https://pi-analysis-apv.pages.dev/blog/coding-agent/) | `@earendil-works/pi-coding-agent` | Done | Coding agent CLI with read, bash, edit, write tools and session management |
| [tui](https://pi-analysis-apv.pages.dev/blog/tui/) | `@earendil-works/pi-tui` | Done | Terminal User Interface library with differential rendering for efficient text-based applications |
| [mcp](https://pi-analysis-apv.pages.dev/blog/mcp/) | `@earendil-works/pi-mcp` | Done | Standalone Model Context Protocol client for pi and other applications |
| [codemode](https://pi-analysis-apv.pages.dev/blog/codemode/) | `@earendil-works/pi-codemode` | Done | Sandboxed JavaScript execution where the only capability is calling injected tools |
| [schema](https://pi-analysis-apv.pages.dev/blog/schema/) | `@earendil-works/pi-schema` | Done | JSON Schema builders and validation without eval |
| [telemetry](https://pi-analysis-apv.pages.dev/blog/telemetry/) | `@earendil-works/pi-telemetry` | Done | Vendor-neutral telemetry contracts and typed schema utilities for pi |
| [chord](https://pi-analysis-apv.pages.dev/blog/chord/) | `@earendil-works/chord` | Done | Object runtime for apps across processes: contracts, documents, a store, links, plugins with hot reload, HTTP, workers, web and terminal clients |
| [durable](https://pi-analysis-apv.pages.dev/blog/durable/) | `@earendil-works/pi-durable` | Done | Durable conversation, task, and document runtime for Pi |
| [env](https://pi-analysis-apv.pages.dev/blog/env/) | `@earendil-works/pi-env` | Done | Remote execution environments for Pi Durable: a small daemon deployed over SSH and its ExecutionEnv client |
| [evals](https://pi-analysis-apv.pages.dev/blog/evals/) | `@earendil-works/pi-evals` | Done | Private package: behavioural evals and paired documentation-lift comparisons (Docker-isolated) |
| [p4](https://pi-analysis-apv.pages.dev/blog/p4/) | `@earendil-works/p4` | Done | One Pi per person: a local server, one worker per session, plugin facets |

*02 Roadmap*

## Package template

Every package page is organised by these nine parts; finished pages cover all of them, placeholders show progress.

- ✓ **Overview** role, deps, size, one-line takeaway
- ✓ **Public API** export paths and exported symbols (line-linked)
- ✓ **Internal architecture** structure between modules and files
- ✓ **Key flows** sequences, state machines, data flow
- ✓ **Data types** core interfaces and how they relate
- ✓ **Extension points** where a host can plug in or replace behaviour
- ✓ **Key files** links to exact lines at v1.10.0
- ✓ **Tests** test files and case counts
- ✓ **Cross-links** related packages and sections

*03 Roadmap*

## Next steps

1. **Plan complete** — After eight batches all 13 packages are covered with the same template: 127 hand-laid diagrams (12 from the first edition + 115 new), and 13 package decks. No batches remain; future work is keeping up with new releases.

*04 Changelog*

## What changed in this edition

### This update: the site now analyses Pi v1.10.0

- The source tag moved from v1.1.0 (abe508e) to v1.10.0 (23b38e60d). `packages/` is now 12 packages: `protocol`, `client` and `server` are gone, and `schema` is new.
- `pi-coding-agent` is still AgentSession on a JSONL session, and the four modes are unchanged, but it no longer depends on chord or pi-durable. `apps/p4` is the product built on chord and durable; the `apps/p2` README marks that app as a prototype that will be removed.
- `providers/all.ts` imports 44 provider factories, and `KnownApi` has 11 chat APIs. Extension events are still 41, RPC commands are still 33, and there are still 8 built-in tools (including powershell).
- The chord deep dive is rewritten for v2: objects, facets, document transactions, links and plugin rollout. The durable storage diagram now shows group commit: the Writer, keys and gates, and deferred commits.

### Earlier: telemetry and evals done (batch 8), covering all 14 packages at v1.1.0

- telemetry deep dive: 8 new diagrams (the contract and two reference contexts, the span model, one startSpan(), the adapter contract and its 9 conformance cases, InMemoryTelemetryContext, serializable schemas, typed starters, how pi uses it).
- evals deep dive: 8 new diagrams (three directories, the seven evals, one eval:docs run, the task plan, the five Dockerfile stages, the three-layer sandbox, one harness run, the report with a report.txt computed by the report.ts rules).
- A 10-slide deck for each package; evals is private with no exports, so its public-API section lists the npm scripts, flags and line-linked exports of each src/ module.
- The roadmap plan is complete: all 13 packages covered, 127 diagrams site-wide.

### Previous update: protocol, client and server done (batch 7)

- protocol deep dive: 8 new diagrams (three layers, one message there and back, the 8 messages, RpcTarget routes, message order on one connection, framing, the strict CBOR subset, the boundary with chord).
- client deep dive: 8 new diagrams (modules, the connection state machine, one request, service subscriptions, attachments and the Chord adapter, byte transports and the Unix write queue, local discovery, failure semantics and recovery).
- server deep dive: 8 new diagrams (modules, the ServerHost contract, connection stages and the handshake, request handling, SessionRouter, attachment release, the Unix listener, error codes and the testing kit).
- A 10-slide deck for each package; protocol and server use `export *` at the root, so their public-API tables expand to the declaring modules with line links; 109 diagrams site-wide at the time.
- telemetry and evals move to batch 8.

### Earlier: chord, durable and env done (batch 6)

- chord deep dive: 8 new diagrams (modules, the facet lifecycle, hot reload, services, remote services, replicated state, deltas and drafts, bundling and loading).
- durable deep dive: 8 new diagrams (modules, the data model, one run, tasks, the inbox, documents, storage, extensions).
- env deep dive: 8 new diagrams (modules, the TypeScript / Rust split, SSH deployment, the frame format, one connection, command execution, file operations, file watching).
- A 10-slide deck for each package and public-API tables generated from the index.ts exports; 85 diagrams site-wide at the time.

### Earlier: mcp and codemode done (batch 5)

- mcp deep dive: 8 new diagrams (modules, connection lifecycle and handshake, requests and paging, the stdio transport, Streamable HTTP, OAuth, result content and errors, how pi uses it).
- codemode deep dive: 8 new diagrams (modules, three layers of isolation, one execution, the tool-call round trip, the script API and limits, types and the source format, TypeScript declarations, how pi uses it).
- A 10-slide deck for each package.
- Decks: tall diagrams (such as tui differential rendering, coding-agent session wiring and the JSONL format) now use a text-beside-diagram layout and render larger.
- telemetry stays in batch 7, as planned.

### Earlier: coding-agent and tui done

- coding-agent deep dive: 9 new diagrams (modules, CLI start-up, AgentSession wiring, session replacement, built-in tools, the JSONL format, the extension API, the RPC protocol, settings and resources), keeping the four first-edition sections.
- tui deep dive: 8 new diagrams (modules, the component model, differential rendering, the two screens, input and keys, the editor and autocomplete, overlays, terminal capabilities).
- A 10-slide deck for each package; both public-API tables are generated from the index.ts exports.
- Fix: Chinese slides showed the English site name in the footer.

### Information architecture

- Single page → overview + 14 package pages + roadmap; a global top nav with a package switcher, breadcrumbs on sub-pages.
- All 12 first-edition sections kept: 4 stay on the overview, 8 moved to their package pages; old anchors redirect.

### New content

- agent-core and pi-ai deep dives: 16 new hand-laid diagrams (28 in total at the time), plus public API, extension points, tests and cross-links.
- A slide deck for each of the two packages; generated placeholder pages for 12 packages.

### Source version

- The analysed source moved from the in-progress commit `4130bd5` to the release tag `v1.10.0` (`23b38e6`, 2026-12-11); every GitHub link now targets the tag and every line number was recomputed.
- The v1.1.0 edition asserted that all 14 package versions were 1.1.0. This build asserts that the 12 package versions are 1.10.0, and checks the v1.10.0 provider, API, event and RPC counts.

### Name

- The site is now called “Pi Agent, Illustrated”.

*05 Changelog*

## Pi 1.10.0 changelog

Pi v1.10.0 was released on 2026-12-11. Excerpts from each package's CHANGELOG.md `[1.10.0]` section (at most four per category). Totals: Added 10 · Fixed 10 · New Features 3 · Breaking Changes 3 · Changed 5.

**agent-core** Done

No entries of its own in this release.

[CHANGELOG.md · (1.10.0) · 2026-12-11 L3](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/CHANGELOG.md#L3)

**pi-ai** Done Added 2 Fixed 1

#### Added · 2

- Added the `claudeCodeToolNames` option (`anthropicProvider({ claudeCodeToolNames: false })`, `anthropicMessagesApi(settings)`, or per request on `AnthropicOptions`) to send tools under their own names with an …
- Added GPT-6.3 Astra (`gpt-6.3-astra`) to the OpenAI and OpenAI Codex providers with official pricing ($8 input, $0.40 cached input, $10 cache writes, $40 output; long-context tier above 272k), tool search, …

#### Fixed · 1

- Fixed Qwen Token Plan models with a thinking toggle (qwen3.8, DeepSeek V4, Kimi K3.1) clamping thinking level `off` to `low`, and capped thinking on toggle-only qwen3.6/qwen3.7 models with `thinking_budget` …

[CHANGELOG.md · (1.10.0) · 2026-12-11 L3](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/CHANGELOG.md#L3)

**coding-agent** Done New Features 3 Breaking Changes 1 Added 2 Changed 4 Fixed 5

#### Breaking Changes · 1

- The `codemode` tool's `reachesTools` returns no tools: its scripts wait for tools that are still coming through pending namespaces, so an extension that registers tools late from its `tool_call` handler no …

#### Added · 2

- Added GPT-6.3 Astra (`gpt-6.3-astra`) to the `openai` and `openai-codex` providers. It rejects reasoning effort `none` and `minimal`, so thinking level `off` is unavailable
- Added `pi.registerPendingNamespace(namespace, ready)` and `pi.getPendingNamespaces()` to declare a tool namespace whose tools are still coming, named `<namespace>__<tool>`; `ready` resolves once they are …

#### Changed · 4

- Codemode scripts no longer wait for MCP servers they might reach before they start. A server with `codemode` or `deferred` tools is a pending namespace while it connects without tools registered (its first …
- The one-time Pi to Radius intro no longer plays on startup.
- Made regular-mode rendering of long transcripts faster: rows above the screen whose line did not change reuse the last frame's result. A frame of a 50,000-line transcript takes about 8 ms instead of 57 ms, and …
- Made wrapping, truncation and overlay compositing of non-ASCII text faster by skipping `Intl.Segmenter` for characters that always stand alone, including Greek and Cyrillic (#6665, #12990 by @petrroll)

#### Fixed · 5

- Fixed the system prompt's `model` section naming the previous model after a model switch for extensions: `before_agent_start` (`event.systemPrompt`, `systemPromptOptions`, `ctx.getSystemPrompt()`) and …
- Fixed llama.cpp thinking levels: models whose chat template reports reasoning effort levels (llama.cpp's `chat_template_caps.reasoning_effort_levels`, such as Qwen3.8 with `low`, `medium`, `xhigh`) now offer …
- Fixed the cache miss notice blaming a model switch after cache warming on providers whose returned model ID differs from the configured one (e.g. GitHub Copilot `claude-opus-5.5` served as `claude-opus-5-5`) …
- Fixed the same `AGENTS.md` being added to the system prompt twice when the agent dir and an ancestor directory reach it through a symlink or, on Windows, in different casing (`PI_CODING_AGENT_DIR=C:\Temp\demo` …
- …

[CHANGELOG.md · (1.10.0) · 2026-12-11 L3](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/CHANGELOG.md#L3)

**tui** Done Fixed 2

#### Fixed · 2

- Fixed slow wrapping, truncation and overlay compositing of non-ASCII text: they ran `Intl.Segmenter` on every non-ASCII run instead of splitting characters that always stand alone, and Greek and Cyrillic now …
- Fixed regular mode processing and comparing every transcript line on every frame (working indicator, typing, streaming): rows above the screen whose line did not change reuse the last frame's result, and lines …

[CHANGELOG.md · (1.10.0) · 2026-12-11 L3](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/CHANGELOG.md#L3)

**mcp** Done

No entries of its own in this release.

[CHANGELOG.md · (1.10.0) · 2026-12-11 L3](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/CHANGELOG.md#L3)

**codemode** Done Added 2

#### Added · 2

- Pending namespaces: `CodemodeExecuteOptions.pendingNamespaces` names namespaces whose tools may arrive while a script runs, such as an MCP server that is still connecting. A member under one that `tools` lacks …
- Members compare by their `__`-separated segments without case and punctuation also once a namespace's tools are there (`tools.MCP.Docs.Search`), and a member that matches a tool that way wins over a namespace …

[CHANGELOG.md · (1.10.0) · 2026-12-11 L3](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/CHANGELOG.md#L3)

**schema** Done

No entries of its own in this release.

[CHANGELOG.md · (1.10.0) · 2026-12-11 L3](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/CHANGELOG.md#L3)

**telemetry** Done

No entries of its own in this release.

[CHANGELOG.md · (1.10.0) · 2026-12-11 L3](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/CHANGELOG.md#L3)

**chord** Done Breaking Changes 1 Added 1

#### Breaking Changes · 1

- A build refuses another path of a host package's package than the kind lists (`react-dom/client` where `react-dom` is a host package, `@base-ui/react/menu` beside `@base-ui/react/accordion`), from the plugin's …

#### Added · 1

- Files an app's API publishes (`AppApi.files`: the API package's directory, its own modules, the build's conditions): an import of a subpath of a listed API version that is none of its modules …

[CHANGELOG.md · (1.10.0) · 2026-12-11 L3](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/CHANGELOG.md#L3)

**durable** Done Added 1

#### Added · 1

- Pending namespaces: `ToolNamespace.pending` marks a namespace whose tools may still arrive (an MCP server connecting), and `Extension.namespaces` declares namespaces besides an extension's own and its tools'. …

[CHANGELOG.md · (1.10.0) · 2026-12-11 L3](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/CHANGELOG.md#L3)

**env** Done Breaking Changes 1 Added 2 Changed 1 Fixed 2

#### Breaking Changes · 1

- pi-env keeps its files where each platform expects them (`docs/paths.md`): the deployed daemon goes to the remote's Tools folder (`~/Library/Application Support/Pi/Tools` on macOS, `~/.local/share/pi/tools` on …

#### Added · 2

- `pi-env paths [--state DIR] [--json]` prints the agent's data and state directories and the Tools folder.
- `piFoldersOn(platform, env, home)`, `envPathsOn(platform, env, home)` and `remoteToolsDir(remote)`: the family folders of Pi's tools per kind (config, data, state, cache) and pi-env's folders on any platform, …

#### Changed · 1

- File search (`searchQuery`) ranks names starting with the query with names equal to it, shallower entries first and an equal name before a start at the same depth: `dev` finds `Development/` before a `DEV.md` …

#### Fixed · 2

- `detectPlatform` refuses a remote home that is not an absolute path, and starting a daemon on Windows through cmd.exe refuses a path with characters cmd.exe interprets.
- Input written to a kept terminal right after `openTerminal` or `attachTerminal` returned could be dropped: the daemon reported the terminal before `ptyWrite` could reach it.

[CHANGELOG.md · (1.10.0) · 2026-12-11 L3](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/CHANGELOG.md#L3)

**evals** · no CHANGELOG.md

**p4** · no CHANGELOG.md

## Also see

- [← Back to Source](https://pi-analysis-apv.pages.dev/blog/overview/)
