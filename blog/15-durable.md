# durable

持久化的会话、任务与文档运行时（分组提交）。

| | |
| --- | --- |
| 图 | 8 |
| 阅读 | 约 7 分钟 / 17 min |
| 交互版 | [打开](https://pi-analysis-apv.pages.dev/code/v1.10.0/packages/durable/index.html) |
| 长文版 | [打开](https://pi-analysis-apv.pages.dev/blog/durable/) |
| 版本 | Pi v1.10.0 (`23b38e6`) |

| | |
| --- | --- |
| 版本 | 1.10.0 |
| 源文件 | 111 |
| 源码行 | 36,436 |
| 测试文件 | 112 |
| 测试用例 | 1,611 |
| 导出路径 | 22 |

**依赖** [chord](https://pi-analysis-apv.pages.dev/blog/chord/) [pi-ai](https://pi-analysis-apv.pages.dev/blog/pi-ai/) [codemode](https://pi-analysis-apv.pages.dev/blog/codemode/) [schema](https://pi-analysis-apv.pages.dev/blog/schema/) [telemetry](https://pi-analysis-apv.pages.dev/blog/telemetry/) **被依赖** [env](https://pi-analysis-apv.pages.dev/blog/env/) [p4](https://pi-analysis-apv.pages.dev/blog/p4/)

> **这个包是什么** `pi-durable` 是一个**可持久化、可恢复**的 agent 运行时：会话的一切——转录条目、类型化文档、任务、排队的提交——都通过一条原子提交线写进存储；模型调用、工具调用和压缩都是每一步都存检查点的任务，进程崩溃后从最后一个检查点继续。UI 需要的一切都是已提交的状态，用 chord 的复制状态观察。

共 36,436 行 TypeScript，其中 harness（运行 agent 的部分）12,668 行。依赖 `chord`、`pi-ai`、`diff` 与 `typebox`。导入它的包：`p2`（21 个文件）、`p4`（9 个文件）、`env`（5 个文件）——`coding-agent` 的用法都在 `src/experimental/` 下；`env` 实现了它的 `ExecutionEnv`。

*01 Infra*

## 模块结构

> **一句话结论** 自下而上：根目录的核心类型（`Storage`、`TaskState`、条目与文档定义）、`session/`（唯一的提交线与观察）、`harness/`（调度器和三个内置任务，最大的一块）、`storage/`（Memory、SQLite、JSONL 与 Cloudflare 后端）、`env/` 与 `tools/`（执行环境与 read / write / edit / bash），以及给自定义后端用的 `testing/` 一致性套件。

![durable 的模块、子路径与使用者](images/dur_arch.svg)

durable 的模块、子路径与使用者

### 要点

- 11 个导入路径让宿主只加载需要的部分：例如 `./storage/sqlite` 与 `./storage/jsonl` 的可移植核心不依赖 Node API，可以跑在 Bun 或 Cloudflare Durable Object 上。
- 最大的文件是 `harness/scheduler.ts`：它拥有所有活任务的调度、恢复、所有权与中止。
- 包根会加载 TypeBox（工具参数校验用 pi-ai 的 `validateToolArguments()`）；README 给出的代价约 23 MB 峰值 RSS，tree-shaken 打包后约 4 MB。

### 工作原理

1. `const harness = await Harness.open(storage, { models, registry }, ctx)`。
2. `const root = await harness.root(ctx, { agent })`，然后 `root.submit({ type: "input", content }, ctx)`。
3. `await (await …submit(…)).wait(ctx)` 得到 `done` 或带原因的 `unanswered`。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/durable/src/index.ts L41](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/index.ts#L41) | `export …` | 包入口 |
| [packages/durable/src/harness/harness.ts L608](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/harness.ts#L608) | `Harness` | Harness.open() |
| [packages/durable/src/types.ts L1379](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/types.ts#L1379) | `Storage` | 存储接口 |
| [packages/durable/src/session/session.ts L219](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/session/session.ts#L219) | `SessionImpl` | 提交线 |
| [packages/durable/src/harness/scheduler.ts L318](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/scheduler.ts#L318) | `TaskScheduler` | 任务调度 |

*02 Infra*

## 公共 API

> **一句话结论** 22 个导入路径（另有 `./package.json`）。根入口从 27 个模块重新导出 48 个值和 200 个类型：`createSession`、`Harness`、`defineTask`、`defineDoc` 与扩展 API；执行环境、工具与各存储后端各有自己的子路径。

| 导入路径 | 目标 | 说明 |
| --- | --- | --- |
| `@earendil-works/pi-durable` | `./dist/index.js` | 会话、Harness、任务、文档、扩展与类型 |
| `@earendil-works/pi-durable/env` | `./dist/env/index.js` | ExecutionEnv 接口（env 包实现它） |
| `@earendil-works/pi-durable/env/node` | `./dist/env/node.js` | 本机 Node 实现 |
| `@earendil-works/pi-durable/codemode` | `./dist/codemode/index.js` |  |
| `@earendil-works/pi-durable/tool-search` | `./dist/tool-search/index.js` |  |
| `@earendil-works/pi-durable/tools` | `./dist/tools/index.js` | 内置工具 |
| `@earendil-works/pi-durable/images` | `./dist/images/index.js` |  |
| `@earendil-works/pi-durable/images/fit` | `./dist/images/fit.js` |  |
| `@earendil-works/pi-durable/images/node` | `./dist/images/node.js` |  |
| `@earendil-works/pi-durable/images/cloudflare` | `./dist/images/cloudflare.js` |  |
| `@earendil-works/pi-durable/images/pi-images` | `./dist/images/pi-images/index.js` |  |
| `@earendil-works/pi-durable/images/pi-images/node` | `./dist/images/pi-images/node.js` |  |
| `@earendil-works/pi-durable/images/pi-images/cloudflare` | `./dist/images/pi-images/cloudflare.js` |  |
| `@earendil-works/pi-durable/storage/memory` | `./dist/storage/memory.js` | 内存存储 |
| `@earendil-works/pi-durable/storage/indexeddb` | `./dist/storage/indexeddb.js` |  |
| `@earendil-works/pi-durable/storage/jsonl` | `./dist/storage/jsonl/index.js` | JSONL 存储 |
| `@earendil-works/pi-durable/storage/jsonl/node` | `./dist/storage/jsonl/node.js` | JSONL 的 Node 文件后端 |
| `@earendil-works/pi-durable/storage/store` | `./dist/storage/store/index.js` |  |
| `@earendil-works/pi-durable/storage/sqlite` | `./dist/storage/sqlite/index.js` | SQLite 存储 |
| `@earendil-works/pi-durable/storage/sqlite/cloudflare` | `./dist/storage/sqlite/cloudflare.js` | Cloudflare Durable Object SQLite 后端 |
| `@earendil-works/pi-durable/storage/sqlite/node` | `./dist/storage/sqlite/node.js` | Node SQLite 后端 |
| `@earendil-works/pi-durable/testing` | `./dist/testing/index.js` | 测试运行器与一致性套件 |
| `@earendil-works/pi-durable/package.json` | `./package.json` | 包元数据 |

[package.json · exports L8](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/package.json#L8)

### 常用导出

| 模块 | 常用导出 | 用途 |
| --- | --- | --- |
| [packages/durable/src/session/session.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/session/session.ts) | [`createSession`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/session/session.ts#L143) | 在 Storage 之上打开会话 |
| [packages/durable/src/harness/harness.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/harness.ts) | [`Harness`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/harness.ts#L606) | 带模型、工具与扩展的会话 |
| [packages/durable/src/tasks.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/tasks.ts) | [`defineTask`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/tasks.ts#L5) | 可恢复的分阶段任务 |
| [packages/durable/src/documents.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/documents.ts) | [`defineDoc`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/documents.ts#L39) [`defineDocFamily`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/documents.ts#L60) | 持久化文档 |
| [packages/durable/src/harness/define.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/define.ts) | [`defineTool`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/define.ts#L22) [`defineExtension`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/define.ts#L15) | 工具与扩展 |
| [packages/durable/src/harness/inbox.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/inbox.ts) | [`InboxDoc`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/inbox.ts#L24) | 收件箱文档 |
| [packages/durable/src/storage/memory.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/storage/memory.ts) | [`MemoryStorage`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/storage/memory.ts#L239) | 内存存储 |

### 根入口 index.ts 的全部导出（按来源模块）

**展开全部 27 个来源模块** 48 values 200 types

| 来源模块 | 值导出 | 类型导出 |
| --- | --- | --- |
| `@earendil-works/chord/watch` | — | `NativeWatchCall` `WatchCall` `WatchEnd` `WatchHandle` |
| [packages/durable/src/documents.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/documents.ts) | `defineDoc` `defineDocFamily` | — |
| [packages/durable/src/entries.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/entries.ts) | `AssistantEntry` `CompactionEntry` `defineEntry` `ResetEntry` `SystemEntry` `ToolResultEntry` `UserEntry` | — |
| [packages/durable/src/errors.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/errors.ts) | `ConversationBusy` `ConversationIdle` `ReadAfterWrite` `ReadOnlySession` `SessionFailed` `StorageRequestError` | — |
| [packages/durable/src/harness/agent.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/agent.ts) | `AgentDoc` `configure` `DEFAULT_COMPACTION_POLICY` `DEFAULT_PROGRESS_POLICY` `DEFAULT_RESTART_LIMIT` `DEFAULT_RETRY_POLICY` | — |
| [packages/durable/src/harness/compaction.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/compaction.ts) | `CompactionTask` | `CompactionCheckpoint` `CompactionInput` `SummaryRequest` |
| [packages/durable/src/harness/define.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/define.ts) | `defineExtension` `defineTool` `hook` `hookTask` `section` `wrapSection` `wrapTool` | — |
| [packages/durable/src/harness/generation.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/generation.ts) | `GenerationTask` | `GenerationCheckpoint` `GenerationInput` `GenerationResult` |
| [packages/durable/src/harness/harness.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/harness.ts) | `DEFAULT_HARNESS_IDENTITY` `Harness` | — |
| [packages/durable/src/harness/inbox.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/inbox.ts) | `InboxDoc` | `InboxItem` `InboxState` |
| [packages/durable/src/harness/live.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/live.ts) | `LiveDoc` | `CompactionFailure` `CompactionStatus` `LiveRun` `LiveState` `NestedToolSlot` `NestedToolSummary` `RunFailure` `RunFailureReason` `ToolSlot` |
| [packages/durable/src/harness/provider.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/provider.ts) | `ProviderDoc` | `ProviderState` |
| [packages/durable/src/harness/registry.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/registry.ts) | `createRegistry` | — |
| [packages/durable/src/harness/registry-reader.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/registry-reader.ts) | `registryReader` | — |
| [packages/durable/src/harness/scheduler.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/scheduler.ts) | — | `BlockedReason` |
| [packages/durable/src/harness/task-graph.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/task-graph.ts) | — | `TaskGraph` `TaskGraphNode` `TaskGraphState` `TaskGraphWatch` |
| [packages/durable/src/harness/telemetry.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/telemetry.ts) | `DURABLE_TELEMETRY_SCHEMA` | — |
| [packages/durable/src/harness/tool.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/tool.ts) | `NestedCallDoc` `ToolTask` | `NestedCallState` `ToolTaskCheckpoint` `ToolTaskInput` `ToolTaskResult` |
| [packages/durable/src/harness/transcript.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/transcript.ts) | `ConversationTranscript` | `ConversationTranscriptOptions` `EntryLoader` `TranscriptItem` `TranscriptView` |
| [packages/durable/src/harness/types.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/types.ts) | — | `AfterFailedRun` `AfterToolsDecision` `Agent` `AgentChange` `AgentState` `AnyTask` `CompactionHooks` `CompactionPolicy` `CompactionReason` `CompactionResult` +55 |
| [packages/durable/src/harness/usage.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/usage.ts) | `UsageDoc` | `UsageState` |
| [packages/durable/src/harness/view.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/view.ts) | — | `ConversationView` `ConversationWindow` |
| [packages/durable/src/session/session.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/session/session.ts) | `createSession` | — |
| [packages/durable/src/signals.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/signals.ts) | `defineSignal` `SubmissionSettled` | `SignalDefinition` `SignalKey` `SignalResult` `SignalState` `SignalToken` |
| [packages/durable/src/storage/memory.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/storage/memory.ts) | `MemoryStorage` | — |
| [packages/durable/src/tasks.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/tasks.ts) | `defineTask` | — |
| [packages/durable/src/types.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/types.ts) | `ROOT_CONVERSATION_ID` | `CheckpointInfo` `CommitChange` `CommitObservation` `CommitObserver` `CommitOptions` `CommitPersistence` `CommitPublication` `CommitResult` `CommonDocDefinition` `ContextEdit` +82 |

由构建脚本解析 `export { … } from` 语句生成。

*03 Infra*

## 概念模型

> **一句话结论** Harness 打开一份存储；Session 是唯一的原子提交线，提交之前什么都不会被看到。一个 Conversation 由不可变的**条目**（`pi.user`、`pi.assistant`、`pi.system`、`pi.tool-result`、`pi.reset`、`pi.compaction`）、类型化的**文档**（`pi.agent`、`pi.provider`、`pi.live`、`pi.inbox`、`pi.usage` 与你自己的）、**任务**和**提交**组成；它用什么跑（模型、扩展、工具、cwd）存在 `pi.agent` 文档里，按名字对照 Registry 解析。

![概念模型：一切都是提交到存储里的记录](images/dur_model.svg)

概念模型：一切都是提交到存储里的记录

### 要点

- `conversation.commit(tx => …)` 可以在一次原子写入里追加条目、改文档、建任务——要么全部存下，要么全不存。
- `Conversation` 句柄不持有状态，按 `id` 比较；模型只看到最新一个 `pi.reset` 之后的条目，旧条目仍留在存储里。
- Registry 不被存储：扩展被卸载后，选它的会话只是暂时拿不到它，名字仍保留，重新安装就恢复。
- `settings`（重试、压缩、进度间隔、排队模式…）每次使用时读取、从不存储，所以可以用 getter 让它实时生效。

### 工作原理

1. `defineEntry("app.note")`、`defineDoc({ kind, version, scope, history, fork, initial })` 定义你自己的记录。
2. `root.configure({ model, tools, cwd, … }, ctx)` 在一次提交里改 `pi.agent`；`null` 把字段清回宿主默认。
3. `harness.createConversation()` / `root.fork(entryId, …)` 建更多会话；分叉拿到新的 provider 会话 ID。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/durable/src/entries.ts L15](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/entries.ts#L15) | `UserEntry …` | 内置条目 |
| [packages/durable/src/documents.ts L54](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/documents.ts#L54) | `defineDoc()` | 文档定义 |
| [packages/durable/src/session/transaction.ts L257](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/session/transaction.ts#L257) | `Transaction` | 一次提交 |
| [packages/durable/src/harness/agent.ts L47](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/agent.ts#L47) | `AgentDoc` | pi.agent |
| [packages/durable/src/harness/agent.ts L69](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/agent.ts#L69) | `resolveSettings()` | settings 默认值 |

*04 Infra*

## 回答一次输入

> **一句话结论** `submit(input)` 先提交一个 `pi.user` 条目，再由内置的 `pi.generation` 任务调用模型：它在提示词或工具变化时写 `pi.system`，写下带工具调用的 `pi.assistant`，为每个调用建一个归它所有的 `pi.tool` 任务并等待；工具结果写成 `pi.tool-result` 后，下一个 generation 接手，直到模型给出最终回答，submission 变为 done。

![回答一次输入：条目与任务按时间排开](images/dur_run.svg)

回答一次输入：条目与任务按时间排开

### 要点

- generation 的检查点阶段：prepare → request → retry（退避重试，默认最多 3 次）→ poll（延迟回答，默认每 5000 ms）→ tools。
- pi.tool 在运行 `execute()` 前先提交意图。崩溃后只有声明 `replay: "safe"` 的工具会重跑；其余给模型一个 interrupted 错误结果，附带已提交的输出。
- 部分回答和工具输出默认最多每 100 ms 提交一次，所以崩溃最多丢这么一个窗口。
- 上下文过长被拒时，generation 先压缩再重试一次；`reserveTokens` 之上的请求会等一次压缩完成。

### 工作原理

1. 重启：用同一个存储 `Harness.open()`，`harness.root(ctx)` 拿到同一个根会话，`harness.resume()` 启动调度器。
2. 提交时带 `requestId`：重启后同一个请求再提交会拿到原来那个 submission，不会提交两次。
3. `harness.submission(id)` 按 ID 重新拿到一个 submission，再 `wait()`。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/durable/src/harness/generation.ts L184](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/generation.ts#L184) | `GenerationTask` | pi.generation |
| [packages/durable/src/harness/generation.ts L72](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/generation.ts#L72) | `GenerationCheckpoint` | 5 个阶段 |
| [packages/durable/src/harness/tool.ts L171](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/tool.ts#L171) | `ToolTask` | pi.tool |
| [packages/durable/src/harness/tool.ts L289](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/tool.ts#L289) | `interrupted` | 崩溃后的工具 |
| [packages/durable/src/harness/agent.ts L23](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/agent.ts#L23) | `DEFAULT_RETRY_POLICY` | 重试默认值 |
| [packages/durable/src/harness/harness.ts L309](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/harness.ts#L309) | `resume()` | 启动调度器 |

*05 Infra*

## 任务：状态机与所有权

> **一句话结论** 任务状态只有 5 种：`pending`（可调度）、`running`（一次内存中的调用）、`waiting`（等 `on` 里的任务，策略 failFast 或 allSettled）、`completing`（结果已定，等它拥有的工作结束）、`terminal`（永久结果）。结果也只有 5 种：completed、failed、aborted、orphaned、faulted。每个任务都有主人：它的会话，或另一个任务。

![Task：可恢复的状态机与所有权](images/dur_tasks.svg)

Task：可恢复的状态机与所有权

### 要点

- 每次状态转换都在 Session 的提交线上串行完成；重启后 `running` 的任务显示为 `pending`，直到再次运行。
- `orphaned` 表示定义或迁移不可用（例如扩展没装回来）；`faulted` 是运行时发现的违约，如未捕获的异常或没有持久进展。
- 中止自下而上：先中止它拥有的工作，等那些结束后才运行它自己的 abort 处理——每个任务只撤销自己的效果。
- `{ background: true }` 的任务是边界：它拥有的工作不受父中止影响，也不让父会话忙碌（subagent 的后台模式就靠它）。

### 工作原理

1. `defineTask({ name, version, initial, phases, abort, migrate? })` 定义任务：每个阶段返回下一个状态（running / waiting / terminal）；`abort` 在中止标记后必须提交一个终态结果。
2. 在 `runtime.commit()` 里 `tx.createTask(Kind, input, { ownership: { kind: "task", taskId } })` 建子任务，再返回 `{ status: "waiting", on, policy }`。
3. `harness.taskGraph(ctx)` 把所有活任务显示为一个 chord state；`harness.inspect()` 报告被缺失定义阻塞的任务。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/durable/src/types.ts L686](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/types.ts#L686) | `TaskState` | 5 种状态 |
| [packages/durable/src/types.ts L649](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/types.ts#L649) | `TaskOutcome` | 5 种结果 |
| [packages/durable/src/harness/scheduler.ts L81](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/scheduler.ts#L81) | `LIVE_STATUSES` | 活状态 |
| [packages/durable/src/tasks.ts L5](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/tasks.ts#L5) | `defineTask()` | 定义任务 |
| [packages/durable/src/harness/task-graph.ts L100](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/task-graph.ts#L100) | `TaskGraphView` | 任务图 |

*06 Infra*

## 会话忙时的提交

> **一句话结论** run 进行时会话是忙的。这时的输入进入 `pi.inbox` 文档：`whenBusy: "steer"` 在当前工具轮之后放入并加入正在跑的工作；默认的 followUp 在 run 回答后放入并开启下一个 run；`"reject"` 直接抛 `ConversationBusy`。`{ type: "write", entry }` 只追加条目，不问模型。

![会话忙时的提交：steer、followUp、reject 与 write](images/dur_inbox.svg)

会话忙时的提交：steer、followUp、reject 与 write

### 要点

- `steeringMode` / `followUpMode` 默认 `"one-at-a-time"`：每轮放一条；设为 `"all"` 时一次放入全部排队项。
- run 失败时排队项留在 inbox，等下一次提交时按先后放入。
- `root.abort(ctx)` 撤回排队的输入（排队的写入保留）、中止当前工作的所有任务，并在会话空闲时返回。
- `reset()` 忙时也像写入一样排队；在工具轮中放入时会结束当前 run。工具可以用 `control: { handoff }` 请求同样的事。

### 工作原理

1. `root.submit({ type: "input", content, whenBusy: "steer" }, ctx)`。
2. UI 直接从 `view.docs["pi.inbox"]` 画出排队区；`submission.abort(ctx)` 撤回一条。
3. 内部：`admitSubmission()` 判断忙闲 → 写入 inbox；每个轮次边界 `prepareBoundary()` / `applyBoundary()` 决定放入哪些。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/durable/src/harness/submissions.ts L221](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/submissions.ts#L221) | `admitSubmission()` | 接收提交 |
| [packages/durable/src/harness/inbox.ts L24](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/inbox.ts#L24) | `InboxDoc` | pi.inbox |
| [packages/durable/src/harness/inbox.ts L80](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/inbox.ts#L80) | `applyBoundary()` | 轮次边界 |
| [packages/durable/src/harness/inbox.ts L182](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/inbox.ts#L182) | `withdrawQueuedInputs()` | abort 时撤回 |
| [packages/durable/src/harness/types.ts L290](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/types.ts#L290) | `QueueMode` | 排队模式 |

*07 Infra*

## 文档与观察

> **一句话结论** 文档是和条目一起提交的类型化 JSON。内置的 5 个都按会话存放：`pi.agent`（可回溯，分叉时取分叉点的值）、`pi.provider`（每个会话一个 UUIDv7 的 `sessionId`，转给 pi-ai 用于提示缓存与会话亲和）、`pi.live`、`pi.inbox`、`pi.usage`。UI 用 `viewState()` 拿到 entries + docs 的只读 chord state，或用 `watch()` 拿到每次提交的精确 op。

![文档与观察：UI 需要的都是已提交的状态](images/dur_docs.svg)

文档与观察：UI 需要的都是已提交的状态

### 要点

- `history: "rewindable"` 的文档可以用 `snapshotAsOf()` 读旧值；`fork` 决定分叉时的初值：initial、current 或 asOf。
- 慢的 `watch()` 消费者最多积压 100 帧，之后整队换成一帧完整的最新视图；迟到或重连的客户端从当前视图开始，不重放历史。
- `watchEvents()`（实验性）把提交转换成 coding-agent 风格的事件（message_start、tool_execution_start…）；落后超过 100 批时收到一个新的 snapshot 事件。
- `HarnessOptions.conversationCreated(tx, conversation)` 在每个创建或分叉会话的提交里运行，适合给每个会话放上你自己的文档。

### 工作原理

1. `const view = await root.viewState(ctx); view.subscribe(v => render(v))`。
2. `const w = await root.watch(ctx); render(w.value); w.start(async (value, ops) => send(ops))`——把 op 发给远端客户端重放。
3. 自己的文档：`(await tx.doc(Todos, root.id)).items.push("…")`；读：`harness.snapshot(Todos, root.id, ctx)`。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/durable/src/harness/view.ts L150](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/view.ts#L150) | `ConversationViews` | viewState / watch |
| [packages/durable/src/harness/view.ts L69](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/view.ts#L69) | `DEFAULT_WINDOW_MIN` | 窗口默认 50 条 |
| [packages/durable/src/harness/view.ts L55](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/view.ts#L55) | `ConversationWindow` | 条目窗口 |
| [packages/durable/src/session/writer.ts L82](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/session/writer.ts#L82) | `Writer` | 分组提交 |
| [packages/durable/src/harness/live.ts L206](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/live.ts#L206) | `pi.live` | 运行中的工作 |
| [packages/durable/src/harness/provider.ts L13](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/provider.ts#L13) | `pi.provider` | 会话身份 |

*08 Infra*

## 存储后端

> **一句话结论** 所有后端实现同一个 `Storage` 接口：`commit(writes, ctx)` 原子地写入一批 `StorageWrite`（8 种：conversation、entry、task、submission 与 document 的 create / copy / change / retire），返回单调递增的 Seq；其余都是按 ID 读取或分页扫描。Memory 不持久化；SQLite 是一个 WAL 模式的数据库文件；JSONL 是一个目录里的追加文件；Cloudflare 版本用一个 Durable Object 的 SQLite。

![Writer 把多次提交打成 Storage.commit(batches)](images/dur_storage.svg)

Writer 把多次提交打成 Storage.commit(batches)

### 要点

- SQLite：`journal_mode = WAL`、`synchronous = NORMAL`、`wal_autocheckpoint` 1000 页、busy 超时 5000 ms——提交能挺过进程崩溃，断电可能丢最新一个。
- JSONL：每次提交在 `main.jsonl` 追加一行 `{ format: 1, type: "commit", seq, writes }` 标记；任务与文档的大内容写进 `task-<id>.jsonl` / `doc-<id>.jsonl` 旁路文件；`{ fsync: true }` 在标记前刷盘。
- 同一时刻只有一个进程拥有一个存储，没有跨进程锁。
- 自定义后端可以用 `registerStorageConformance()` 跑共享的一致性套件，任何 Vitest / Jest 兼容的 runner 都行。

### 工作原理

1. `openNodeSqliteStorage("./session.sqlite")` 或 `openNodeJsonlStorage(dir, ctx)`，交给 `Harness.open()`。
2. 非 Node 环境：给可移植核心一个异步的 `SqliteDatabase` 外观（exec / run / get / all / transaction / close）或一个 `FileSystem`。
3. Cloudflare：`openDurableObjectSqliteStorage(ctx.storage)`。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/durable/src/types.ts L946](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/types.ts#L946) | `StorageWrite` | 8 种写入 |
| [packages/durable/src/storage/memory.ts L239](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/storage/memory.ts#L239) | `MemoryStorage` | 内存 |
| [packages/durable/src/storage/sqlite/node.ts L15](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/storage/sqlite/node.ts#L15) | `openNodeSqliteStorage()` | SQLite（Node） |
| [packages/durable/src/storage/sqlite/migrations.ts L33](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/storage/sqlite/migrations.ts#L33) | `entries` | SQLite 表结构 |
| [packages/durable/src/storage/jsonl/storage.ts L262](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/storage/jsonl/storage.ts#L262) | `JsonlStorage` | JSONL |
| [packages/durable/src/storage/sqlite/cloudflare.ts L10](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/storage/sqlite/cloudflare.ts#L10) | `openDurableObjectSqliteStorage()` | Cloudflare |

*09 Infra*

## 扩展、钩子与重载

> **一句话结论** Harness 运行的代码（内置任务之外）都来自安装在 Registry 里的命名扩展。一个扩展可以带 `tools`、`sections`（系统提示词段）、`hooks`（挂在 GenerationTask、ToolTask、CompactionTask 上）、`wraps`（按名字装饰工具或段）和 `tasks`。默认每个会话按安装顺序选用全部扩展。

![扩展：工具、提示词段、钩子、包装器与任务](images/dur_ext.svg)

扩展：工具、提示词段、钩子、包装器与任务

### 要点

- 钩子：generation 有 `beforeRequest`、`afterResponse`、`onYield`（`{ continue }` 让 run 继续）、`afterTools`；工具有 `beforeTool`（`{ block }` 或改参数）、`afterTool`；压缩有 `beforeCompact`。
- 段与工具的变化存成转录里按位置的 `pi.system` 条目，只重发变化的部分，让 provider 的提示缓存保持命中；每次都变的段会破坏缓存。
- 同名工具后安装的覆盖先安装的；`wrapTool()` 装饰最后胜出的那个。工具结果带 `control: { terminate: true }` 且整轮都这样时，run 不再请求模型就结束。
- 重载：同名 `install()` 原地替换。已开始的工作保留它拿到的代码；每个任务阶段开始时从 Registry 解析一次钩子与 agent，下一阶段才用新代码。

### 工作原理

1. `defineExtension({ name, tools: [defineTool({ name, parameters, execute })], sections: [section("cwd", i => i.env?.cwd)] })`。
2. `registry.install(ext)`；只想在部分会话生效时，用 `configure({ extensions: { add: [Ext] } })` 选上。
3. `@earendil-works/pi-durable/tools` 的 `CodingTools` 一次装上 read、write、edit、bash，它们只通过调用的执行环境访问文件与进程。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/durable/src/harness/define.ts L15](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/define.ts#L15) | `defineExtension()` | 定义扩展 |
| [packages/durable/src/harness/define.ts L40](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/define.ts#L40) | `hook()` | 钩子 |
| [packages/durable/src/harness/registry.ts L119](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/registry.ts#L119) | `createRegistry()` | Registry |
| [packages/durable/src/harness/registry.ts L8](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/registry.ts#L8) | `BUILTIN_TASKS` | 三个内置任务 |
| [packages/durable/src/harness/prompt.ts L70](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/prompt.ts#L70) | `planSystemEntry()` | 系统条目 |
| [packages/durable/src/tools/index.ts L40](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/tools/index.ts#L40) | `CodingTools` | 内置工具 |

*10 Infra*

## 扩展点

**`defineExtension({ tools, sections, hooks, wraps, tasks })`** 把功能打包成一个可安装、可重载的扩展。

**`defineTool({ parameters, execute, replay })`** TypeBox 参数；replay: "safe" 让崩溃后重跑。

**`hook(Task, { … })`** 观察或调整内置任务：beforeTool、onYield、beforeCompact…

**`defineDoc / defineEntry / defineTask`** 你自己的文档、条目和持久任务。

**`Storage`** 实现 commit + 读取接口，用一致性套件验证。

**`ExecutionEnv`** FileSystem + exec：例如 env 包的 RemoteExecutionEnv。

**`HarnessOptions.env / settings`** 每次调用构建环境；实时读取的运行策略。

*11 Infra*

## 测试

> **一句话结论** 测试覆盖会话与 Harness、任务的恢复与迁移、文档、收件箱、压缩与各个存储后端；存储与执行环境另有可复用的一致性套件（`./testing`），env 包用同一套件验证远程实现。

| 测试文件 | 用例 |
| --- | --- |
| [packages/durable/test/harness-compaction.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/test/harness-compaction.test.ts) | 103 |
| [packages/durable/test/harness-structured.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/test/harness-structured.test.ts) | 56 |
| [packages/durable/test/harness-tasks.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/test/harness-tasks.test.ts) | 49 |
| [packages/durable/test/codemode.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/test/codemode.test.ts) | 47 |
| [packages/durable/test/env-node.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/test/env-node.test.ts) | 45 |
| [packages/durable/test/harness-tools.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/test/harness-tools.test.ts) | 42 |
| [packages/durable/test/harness-inbox.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/test/harness-inbox.test.ts) | 37 |
| [packages/durable/test/harness-ownership.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/test/harness-ownership.test.ts) | 37 |
| [packages/durable/test/harness-nested-tools.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/test/harness-nested-tools.test.ts) | 35 |
| [packages/durable/test/session-group-commit.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/test/session-group-commit.test.ts) | 34 |
| [packages/durable/test/tools.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/test/tools.test.ts) | 33 |
| [packages/durable/test/jsonl-storage.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/test/jsonl-storage.test.ts) | 31 |
| [packages/durable/test/harness-after-run.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/test/harness-after-run.test.ts) | 29 |
| [packages/durable/test/tools-images.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/test/tools-images.test.ts) | 29 |
| [packages/durable/test/session-watches.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/test/session-watches.test.ts) | 28 |
| [packages/durable/test/session-documents.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/test/session-documents.test.ts) | 27 |
| [packages/durable/test/harness-generation.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/test/harness-generation.test.ts) | 26 |
| [packages/durable/test/harness-tasks-recovery.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/test/harness-tasks-recovery.test.ts) | 25 |
| [packages/durable/test/session-deferred-commits.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/test/session-deferred-commits.test.ts) | 25 |
| [packages/durable/test/harness-storage-failure.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/test/harness-storage-failure.test.ts) | 24 |

另有 92 个测试文件未列出（共 112 个，1611 个用例）。

用例数 = 源码中 `it(` / `test(` 的出现次数（静态统计，不运行测试）。

*12 Infra*

## 交叉链接

### [chord](https://pi-analysis-apv.pages.dev/blog/chord/)

viewState / watch 返回 chord 复制状态；每个调用带 chord Context

已完成

### [env](https://pi-analysis-apv.pages.dev/blog/env/)

在另一台机器上实现 ExecutionEnv

已完成

### [pi-ai](https://pi-analysis-apv.pages.dev/blog/pi-ai/)

generation 通过 pi-ai 调用模型，并转发 sessionId

已完成

### [coding-agent](https://pi-analysis-apv.pages.dev/blog/coding-agent/)

src/experimental 下的 durable 运行时与 vacation 模式

已完成

## 延伸

- [▶ 本包演示（10 页）](https://pi-analysis-apv.pages.dev/code/v1.10.0/packages/durable/slides.html)
- [GitHub · packages/durable · v1.10.0](https://github.com/earendil-works/pi/tree/v1.10.0/packages/durable)

---

# English

Durable conversation, task, and document runtime for Pi.

*8 diagrams · 17 min · [Interactive](https://pi-analysis-apv.pages.dev/code/v1.10.0/packages/durable/index.html) · [Blog](https://pi-analysis-apv.pages.dev/blog/durable/)*

| | |
| --- | --- |
| version | 1.10.0 |
| src files | 111 |
| src LOC | 36,436 |
| test files | 112 |
| test cases | 1,611 |
| export paths | 22 |

**Depends on** [chord](https://pi-analysis-apv.pages.dev/blog/chord/) [pi-ai](https://pi-analysis-apv.pages.dev/blog/pi-ai/) [codemode](https://pi-analysis-apv.pages.dev/blog/codemode/) [schema](https://pi-analysis-apv.pages.dev/blog/schema/) [telemetry](https://pi-analysis-apv.pages.dev/blog/telemetry/) **Used by** [env](https://pi-analysis-apv.pages.dev/blog/env/) [p4](https://pi-analysis-apv.pages.dev/blog/p4/)

> **What this package is** `pi-durable` is a **persistent, resumable** agent runtime: everything about a conversation — transcript entries, typed documents, tasks, queued submissions — is written to storage through one line of atomic commits; model calls, tool calls and compactions are tasks that checkpoint every step, so after a crash a process continues from the last checkpoint. Everything a UI needs is committed state, watched as chord replicated state.

36,436 lines of TypeScript, 12,668 of them in the harness (the part that runs agents). Depends on `chord`, `pi-ai`, `diff` and `typebox`. Imported by `p2` (21 files), `p4` (9 files), `env` (5 files) — `coding-agent`'s uses are all under `src/experimental/`; `env` implements its `ExecutionEnv`.

*01 Infra*

## Module structure

> **Takeaway** Bottom up: core types at the root (`Storage`, `TaskState`, entry and document definitions), `session/` (the single commit line and observation), `harness/` (the scheduler and three built-in tasks, the biggest part), `storage/` (Memory, SQLite, JSONL and Cloudflare backends), `env/` and `tools/` (execution environments and read / write / edit / bash), and `testing/` conformance suites for custom backends.

![durable modules, subpaths and users](images/dur_arch.svg)

durable modules, subpaths and users

### Key points

- 11 import paths let a host load only what it needs: the portable cores `./storage/sqlite` and `./storage/jsonl`, for example, need no Node APIs and run on Bun or in Cloudflare Durable Objects.
- The largest file is `harness/scheduler.ts`: it owns scheduling, recovery, ownership and abort for every live task.
- The package root loads TypeBox (tool arguments are validated with pi-ai's `validateToolArguments()`); the README puts the cost at about 23 MB of peak RSS, about 4 MB tree-shaken.

### How it works

1. `const harness = await Harness.open(storage, { models, registry }, ctx)`.
2. `const root = await harness.root(ctx, { agent })`, then `root.submit({ type: "input", content }, ctx)`.
3. `await (await …submit(…)).wait(ctx)` gives `done` or `unanswered` with a reason.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/durable/src/index.ts L41](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/index.ts#L41) | `export …` | package entry |
| [packages/durable/src/harness/harness.ts L608](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/harness.ts#L608) | `Harness` | Harness.open() |
| [packages/durable/src/types.ts L1379](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/types.ts#L1379) | `Storage` | the storage interface |
| [packages/durable/src/session/session.ts L219](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/session/session.ts#L219) | `SessionImpl` | the commit line |
| [packages/durable/src/harness/scheduler.ts L318](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/scheduler.ts#L318) | `TaskScheduler` | task scheduling |

*02 Infra*

## Public API

> **Takeaway** 22 import paths (plus `./package.json`). The root re-exports 48 values and 200 types from 27 modules: `createSession`, `Harness`, `defineTask`, `defineDoc` and the extension API; the execution environment, tools and each storage backend have their own subpaths.

| Import path | Target | Notes |
| --- | --- | --- |
| `@earendil-works/pi-durable` | `./dist/index.js` | sessions, the Harness, tasks, documents, extensions and types |
| `@earendil-works/pi-durable/env` | `./dist/env/index.js` | the ExecutionEnv interface (implemented by env) |
| `@earendil-works/pi-durable/env/node` | `./dist/env/node.js` | the local Node implementation |
| `@earendil-works/pi-durable/codemode` | `./dist/codemode/index.js` |  |
| `@earendil-works/pi-durable/tool-search` | `./dist/tool-search/index.js` |  |
| `@earendil-works/pi-durable/tools` | `./dist/tools/index.js` | built-in tools |
| `@earendil-works/pi-durable/images` | `./dist/images/index.js` |  |
| `@earendil-works/pi-durable/images/fit` | `./dist/images/fit.js` |  |
| `@earendil-works/pi-durable/images/node` | `./dist/images/node.js` |  |
| `@earendil-works/pi-durable/images/cloudflare` | `./dist/images/cloudflare.js` |  |
| `@earendil-works/pi-durable/images/pi-images` | `./dist/images/pi-images/index.js` |  |
| `@earendil-works/pi-durable/images/pi-images/node` | `./dist/images/pi-images/node.js` |  |
| `@earendil-works/pi-durable/images/pi-images/cloudflare` | `./dist/images/pi-images/cloudflare.js` |  |
| `@earendil-works/pi-durable/storage/memory` | `./dist/storage/memory.js` | in-memory storage |
| `@earendil-works/pi-durable/storage/indexeddb` | `./dist/storage/indexeddb.js` |  |
| `@earendil-works/pi-durable/storage/jsonl` | `./dist/storage/jsonl/index.js` | JSONL storage |
| `@earendil-works/pi-durable/storage/jsonl/node` | `./dist/storage/jsonl/node.js` | the Node file backend for JSONL |
| `@earendil-works/pi-durable/storage/store` | `./dist/storage/store/index.js` |  |
| `@earendil-works/pi-durable/storage/sqlite` | `./dist/storage/sqlite/index.js` | SQLite storage |
| `@earendil-works/pi-durable/storage/sqlite/cloudflare` | `./dist/storage/sqlite/cloudflare.js` | the Cloudflare Durable Object SQLite backend |
| `@earendil-works/pi-durable/storage/sqlite/node` | `./dist/storage/sqlite/node.js` | the Node SQLite backend |
| `@earendil-works/pi-durable/testing` | `./dist/testing/index.js` | the test runner and conformance suites |
| `@earendil-works/pi-durable/package.json` | `./package.json` | package metadata |

[package.json · exports L8](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/package.json#L8)

### Key exports

| Module | Key exports | Use |
| --- | --- | --- |
| [packages/durable/src/session/session.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/session/session.ts) | [`createSession`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/session/session.ts#L143) | open a session over a Storage |
| [packages/durable/src/harness/harness.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/harness.ts) | [`Harness`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/harness.ts#L606) | a session with model, tools and extensions |
| [packages/durable/src/tasks.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/tasks.ts) | [`defineTask`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/tasks.ts#L5) | resumable, phased tasks |
| [packages/durable/src/documents.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/documents.ts) | [`defineDoc`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/documents.ts#L39) [`defineDocFamily`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/documents.ts#L60) | durable documents |
| [packages/durable/src/harness/define.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/define.ts) | [`defineTool`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/define.ts#L22) [`defineExtension`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/define.ts#L15) | tools and extensions |
| [packages/durable/src/harness/inbox.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/inbox.ts) | [`InboxDoc`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/inbox.ts#L24) | the inbox document |
| [packages/durable/src/storage/memory.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/storage/memory.ts) | [`MemoryStorage`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/storage/memory.ts#L239) | in-memory storage |

### Every root index.ts export, by source module

**Show all 27 source modules** 48 values 200 types

| Source module | Value exports | Type exports |
| --- | --- | --- |
| `@earendil-works/chord/watch` | — | `NativeWatchCall` `WatchCall` `WatchEnd` `WatchHandle` |
| [packages/durable/src/documents.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/documents.ts) | `defineDoc` `defineDocFamily` | — |
| [packages/durable/src/entries.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/entries.ts) | `AssistantEntry` `CompactionEntry` `defineEntry` `ResetEntry` `SystemEntry` `ToolResultEntry` `UserEntry` | — |
| [packages/durable/src/errors.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/errors.ts) | `ConversationBusy` `ConversationIdle` `ReadAfterWrite` `ReadOnlySession` `SessionFailed` `StorageRequestError` | — |
| [packages/durable/src/harness/agent.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/agent.ts) | `AgentDoc` `configure` `DEFAULT_COMPACTION_POLICY` `DEFAULT_PROGRESS_POLICY` `DEFAULT_RESTART_LIMIT` `DEFAULT_RETRY_POLICY` | — |
| [packages/durable/src/harness/compaction.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/compaction.ts) | `CompactionTask` | `CompactionCheckpoint` `CompactionInput` `SummaryRequest` |
| [packages/durable/src/harness/define.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/define.ts) | `defineExtension` `defineTool` `hook` `hookTask` `section` `wrapSection` `wrapTool` | — |
| [packages/durable/src/harness/generation.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/generation.ts) | `GenerationTask` | `GenerationCheckpoint` `GenerationInput` `GenerationResult` |
| [packages/durable/src/harness/harness.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/harness.ts) | `DEFAULT_HARNESS_IDENTITY` `Harness` | — |
| [packages/durable/src/harness/inbox.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/inbox.ts) | `InboxDoc` | `InboxItem` `InboxState` |
| [packages/durable/src/harness/live.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/live.ts) | `LiveDoc` | `CompactionFailure` `CompactionStatus` `LiveRun` `LiveState` `NestedToolSlot` `NestedToolSummary` `RunFailure` `RunFailureReason` `ToolSlot` |
| [packages/durable/src/harness/provider.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/provider.ts) | `ProviderDoc` | `ProviderState` |
| [packages/durable/src/harness/registry.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/registry.ts) | `createRegistry` | — |
| [packages/durable/src/harness/registry-reader.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/registry-reader.ts) | `registryReader` | — |
| [packages/durable/src/harness/scheduler.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/scheduler.ts) | — | `BlockedReason` |
| [packages/durable/src/harness/task-graph.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/task-graph.ts) | — | `TaskGraph` `TaskGraphNode` `TaskGraphState` `TaskGraphWatch` |
| [packages/durable/src/harness/telemetry.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/telemetry.ts) | `DURABLE_TELEMETRY_SCHEMA` | — |
| [packages/durable/src/harness/tool.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/tool.ts) | `NestedCallDoc` `ToolTask` | `NestedCallState` `ToolTaskCheckpoint` `ToolTaskInput` `ToolTaskResult` |
| [packages/durable/src/harness/transcript.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/transcript.ts) | `ConversationTranscript` | `ConversationTranscriptOptions` `EntryLoader` `TranscriptItem` `TranscriptView` |
| [packages/durable/src/harness/types.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/types.ts) | — | `AfterFailedRun` `AfterToolsDecision` `Agent` `AgentChange` `AgentState` `AnyTask` `CompactionHooks` `CompactionPolicy` `CompactionReason` `CompactionResult` +55 |
| [packages/durable/src/harness/usage.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/usage.ts) | `UsageDoc` | `UsageState` |
| [packages/durable/src/harness/view.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/view.ts) | — | `ConversationView` `ConversationWindow` |
| [packages/durable/src/session/session.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/session/session.ts) | `createSession` | — |
| [packages/durable/src/signals.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/signals.ts) | `defineSignal` `SubmissionSettled` | `SignalDefinition` `SignalKey` `SignalResult` `SignalState` `SignalToken` |
| [packages/durable/src/storage/memory.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/storage/memory.ts) | `MemoryStorage` | — |
| [packages/durable/src/tasks.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/tasks.ts) | `defineTask` | — |
| [packages/durable/src/types.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/types.ts) | `ROOT_CONVERSATION_ID` | `CheckpointInfo` `CommitChange` `CommitObservation` `CommitObserver` `CommitOptions` `CommitPersistence` `CommitPublication` `CommitResult` `CommonDocDefinition` `ContextEdit` +82 |

Generated by parsing the `export { … } from` statements at build time.

*03 Infra*

## The model

> **Takeaway** A Harness opens one storage; the Session is the single line of atomic commits, and nothing is shown before it is stored. A Conversation is made of immutable **entries** (`pi.user`, `pi.assistant`, `pi.system`, `pi.tool-result`, `pi.reset`, `pi.compaction`), typed **documents** (`pi.agent`, `pi.provider`, `pi.live`, `pi.inbox`, `pi.usage` and your own), **tasks** and **submissions**; what it runs with (model, extensions, tools, cwd) is stored in the `pi.agent` document by name and resolved against the Registry.

![The model: everything is a record committed to storage](images/dur_model.svg)

The model: everything is a record committed to storage

### Key points

- `conversation.commit(tx => …)` can append entries, edit documents and create tasks in one atomic write — all of it is stored or none of it.
- A `Conversation` handle holds no state; compare by `id`. The model sees entries from the newest `pi.reset` on; older ones stay in storage.
- The Registry is not stored: after an extension is uninstalled, conversations that select it just stop getting it; the name stays and reinstalling restores it.
- `settings` (retry, compaction, progress intervals, queue modes…) are read at every use and never stored, so getters make them live.

### How it works

1. `defineEntry("app.note")` and `defineDoc({ kind, version, scope, history, fork, initial })` define your own records.
2. `root.configure({ model, tools, cwd, … }, ctx)` changes `pi.agent` in one commit; `null` clears a field back to the host default.
3. `harness.createConversation()` / `root.fork(entryId, …)` create more conversations; a fork gets a fresh provider session ID.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/durable/src/entries.ts L15](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/entries.ts#L15) | `UserEntry …` | built-in entries |
| [packages/durable/src/documents.ts L54](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/documents.ts#L54) | `defineDoc()` | document definitions |
| [packages/durable/src/session/transaction.ts L257](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/session/transaction.ts#L257) | `Transaction` | one commit |
| [packages/durable/src/harness/agent.ts L47](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/agent.ts#L47) | `AgentDoc` | pi.agent |
| [packages/durable/src/harness/agent.ts L69](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/agent.ts#L69) | `resolveSettings()` | settings defaults |

*04 Infra*

## Answering one input

> **Takeaway** `submit(input)` first commits a `pi.user` entry; the built-in `pi.generation` task then calls the model: it writes `pi.system` when the prompt or tools changed, writes the `pi.assistant` with tool calls, creates one owned `pi.tool` task per call and waits; once results are written as `pi.tool-result`, the next generation takes over until the model answers and the submission is done.

![One answered input, as entries and tasks over time](images/dur_run.svg)

One answered input, as entries and tasks over time

### Key points

- Generation checkpoint phases: prepare → request → retry (back-off, up to 3 by default) → poll (deferred answers, every 5000 ms by default) → tools.
- pi.tool commits its intent before `execute()` runs. After a crash only tools declared `replay: "safe"` rerun; others give the model an interrupted error result with the output committed so far.
- Partial answers and tool output are committed at most every 100 ms by default, so a crash loses at most that window.
- When a provider rejects a request for being too long, generation compacts and retries once; above `reserveTokens`, the next request waits for a compaction.

### How it works

1. Restart: `Harness.open()` on the same storage, `harness.root(ctx)` returns the same root, `harness.resume()` starts the scheduler.
2. Submit with a `requestId`: after a restart the same request returns the existing submission instead of submitting twice.
3. `harness.submission(id)` reacquires a submission by ID; then `wait()`.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/durable/src/harness/generation.ts L184](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/generation.ts#L184) | `GenerationTask` | pi.generation |
| [packages/durable/src/harness/generation.ts L72](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/generation.ts#L72) | `GenerationCheckpoint` | the 5 phases |
| [packages/durable/src/harness/tool.ts L171](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/tool.ts#L171) | `ToolTask` | pi.tool |
| [packages/durable/src/harness/tool.ts L289](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/tool.ts#L289) | `interrupted` | a tool after a crash |
| [packages/durable/src/harness/agent.ts L23](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/agent.ts#L23) | `DEFAULT_RETRY_POLICY` | retry defaults |
| [packages/durable/src/harness/harness.ts L309](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/harness.ts#L309) | `resume()` | starting the scheduler |

*05 Infra*

## Tasks: state machine and ownership

> **Takeaway** A task has only 5 states: `pending` (eligible), `running` (one in-memory invocation), `waiting` (on the tasks in `on`, policy failFast or allSettled), `completing` (outcome decided, waiting for owned work) and `terminal` (a permanent receipt). Outcomes are also 5: completed, failed, aborted, orphaned, faulted. Every task has an owner: its conversation, or another task.

![Tasks: a resumable state machine with ownership](images/dur_tasks.svg)

Tasks: a resumable state machine with ownership

### Key points

- Every transition is serialized on the Session's commit line; after a restart, tasks that were `running` show as `pending` until they run again.
- `orphaned` means the definition or migration is unavailable (e.g. the extension was not reinstalled); `faulted` is a contract failure the runtime detects, such as an uncaught throw or no durable progress.
- Abort runs bottom-up: owned work is aborted first and the task's own abort handler runs only once that is done — each task undoes its own effects.
- A `{ background: true }` task is a boundary: its work survives the parent's abort and does not keep the parent busy (background subagents rely on it).

### How it works

1. `defineTask({ name, version, initial, phases, abort, migrate? })` defines a task: each phase returns the next state (running / waiting / terminal); `abort` must commit a terminal outcome after an abort mark.
2. Inside `runtime.commit()`, `tx.createTask(Kind, input, { ownership: { kind: "task", taskId } })` creates children; then return `{ status: "waiting", on, policy }`.
3. `harness.taskGraph(ctx)` shows every live task as one chord state; `harness.inspect()` reports tasks blocked by a missing definition.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/durable/src/types.ts L686](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/types.ts#L686) | `TaskState` | the 5 states |
| [packages/durable/src/types.ts L649](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/types.ts#L649) | `TaskOutcome` | the 5 outcomes |
| [packages/durable/src/harness/scheduler.ts L81](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/scheduler.ts#L81) | `LIVE_STATUSES` | live states |
| [packages/durable/src/tasks.ts L5](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/tasks.ts#L5) | `defineTask()` | defining a task |
| [packages/durable/src/harness/task-graph.ts L100](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/task-graph.ts#L100) | `TaskGraphView` | the task graph |

*06 Infra*

## Submitting to a busy conversation

> **Takeaway** A conversation is busy while a run is going. Input then goes into the `pi.inbox` document: `whenBusy: "steer"` is placed after the current tool round and joins the running work; the default followUp is placed when the run answers and starts the next run; `"reject"` throws `ConversationBusy`. `{ type: "write", entry }` only appends an entry without asking the model.

![Submitting to a busy conversation: steer, followUp, reject and write](images/dur_inbox.svg)

Submitting to a busy conversation: steer, followUp, reject and write

### Key points

- `steeringMode` / `followUpMode` default to `"one-at-a-time"`: one per turn; `"all"` places every queued item at once.
- If a run fails, queued items stay in the inbox until the next submission places them, oldest first.
- `root.abort(ctx)` withdraws queued inputs (queued writes stay), aborts every task of the current work and resolves once the conversation is idle.
- `reset()` is queued like a write while busy; placed during a tool round, it ends the current run. A tool can request the same with `control: { handoff }`.

### How it works

1. `root.submit({ type: "input", content, whenBusy: "steer" }, ctx)`.
2. A UI draws its queue straight from `view.docs["pi.inbox"]`; `submission.abort(ctx)` withdraws one.
3. Internally: `admitSubmission()` checks busy → writes the inbox; at each turn boundary `prepareBoundary()` / `applyBoundary()` decide what is placed.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/durable/src/harness/submissions.ts L221](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/submissions.ts#L221) | `admitSubmission()` | admitting a submission |
| [packages/durable/src/harness/inbox.ts L24](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/inbox.ts#L24) | `InboxDoc` | pi.inbox |
| [packages/durable/src/harness/inbox.ts L80](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/inbox.ts#L80) | `applyBoundary()` | turn boundaries |
| [packages/durable/src/harness/inbox.ts L182](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/inbox.ts#L182) | `withdrawQueuedInputs()` | withdrawal on abort |
| [packages/durable/src/harness/types.ts L290](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/types.ts#L290) | `QueueMode` | queue modes |

*07 Infra*

## Documents and watching

> **Takeaway** Documents are typed JSON committed together with entries. The 5 built-in ones are per conversation: `pi.agent` (rewindable; a fork takes the value at the fork entry), `pi.provider` (one UUIDv7 `sessionId` per conversation, forwarded to pi-ai for prompt caching and session affinity), `pi.live`, `pi.inbox` and `pi.usage`. A UI gets entries + docs as a read-only chord state with `viewState()`, or each commit's exact ops with `watch()`.

![Documents and watching: everything a UI needs is committed state](images/dur_docs.svg)

Documents and watching: everything a UI needs is committed state

### Key points

- Documents with `history: "rewindable"` can be read as of the past with `snapshotAsOf()`; `fork` decides a fork's start value: initial, current or asOf.
- A slow `watch()` consumer keeps at most 100 undelivered frames, then they become one frame with the whole newest view; late or reconnecting clients start from the current view, nothing is replayed.
- `watchEvents()` (experimental) turns commits into coding-agent style events (message_start, tool_execution_start…); more than 100 batches behind, it delivers a fresh snapshot event.
- `HarnessOptions.conversationCreated(tx, conversation)` runs in every commit that creates or forks a conversation — the place to give every conversation your own documents.

### How it works

1. `const view = await root.viewState(ctx); view.subscribe(v => render(v))`.
2. `const w = await root.watch(ctx); render(w.value); w.start(async (value, ops) => send(ops))` — ship ops to a remote client to replay.
3. Your own document: `(await tx.doc(Todos, root.id)).items.push("…")`; read: `harness.snapshot(Todos, root.id, ctx)`.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/durable/src/harness/view.ts L150](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/view.ts#L150) | `ConversationViews` | viewState / watch |
| [packages/durable/src/harness/view.ts L69](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/view.ts#L69) | `DEFAULT_WINDOW_MIN` | window default of 50 |
| [packages/durable/src/harness/view.ts L55](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/view.ts#L55) | `ConversationWindow` | the entry window |
| [packages/durable/src/session/writer.ts L82](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/session/writer.ts#L82) | `Writer` | group commit |
| [packages/durable/src/harness/live.ts L206](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/live.ts#L206) | `pi.live` | running work |
| [packages/durable/src/harness/provider.ts L13](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/provider.ts#L13) | `pi.provider` | session identity |

*08 Infra*

## Storage backends

> **Takeaway** Every backend implements one `Storage` interface: `commit(writes, ctx)` atomically writes a batch of `StorageWrite`s (8 kinds: conversation, entry, task, submission, and document create / copy / change / retire) and returns an increasing Seq; everything else is reads by ID or paged scans. Memory persists nothing; SQLite is one WAL-mode database file; JSONL is append-only files in a directory; the Cloudflare one uses a Durable Object's SQLite.

![The Writer batches commits into Storage.commit(batches)](images/dur_storage.svg)

The Writer batches commits into Storage.commit(batches)

### Key points

- SQLite: `journal_mode = WAL`, `synchronous = NORMAL`, `wal_autocheckpoint` 1000 pages, a 5000 ms busy timeout — commits survive process crashes; power loss may drop the newest.
- JSONL: each commit appends one `{ format: 1, type: "commit", seq, writes }` marker to `main.jsonl`; task and document payloads go to `task-<id>.jsonl` / `doc-<id>.jsonl` sidecars; `{ fsync: true }` flushes before the marker.
- One process owns a storage at a time; there is no cross-process locking.
- A custom backend can run the shared suite with `registerStorageConformance()` under any Vitest- or Jest-compatible runner.

### How it works

1. `openNodeSqliteStorage("./session.sqlite")` or `openNodeJsonlStorage(dir, ctx)`, passed to `Harness.open()`.
2. Outside Node: give a portable core an async `SqliteDatabase` facade (exec / run / get / all / transaction / close) or a `FileSystem`.
3. Cloudflare: `openDurableObjectSqliteStorage(ctx.storage)`.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/durable/src/types.ts L946](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/types.ts#L946) | `StorageWrite` | the 8 writes |
| [packages/durable/src/storage/memory.ts L239](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/storage/memory.ts#L239) | `MemoryStorage` | memory |
| [packages/durable/src/storage/sqlite/node.ts L15](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/storage/sqlite/node.ts#L15) | `openNodeSqliteStorage()` | SQLite (Node) |
| [packages/durable/src/storage/sqlite/migrations.ts L33](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/storage/sqlite/migrations.ts#L33) | `entries` | SQLite schema |
| [packages/durable/src/storage/jsonl/storage.ts L262](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/storage/jsonl/storage.ts#L262) | `JsonlStorage` | JSONL |
| [packages/durable/src/storage/sqlite/cloudflare.ts L10](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/storage/sqlite/cloudflare.ts#L10) | `openDurableObjectSqliteStorage()` | Cloudflare |

*09 Infra*

## Extensions, hooks and reload

> **Takeaway** Code the Harness runs, other than its built-in tasks, comes from named extensions installed in a Registry. An extension may bring `tools`, `sections` (system-prompt sections), `hooks` (on GenerationTask, ToolTask, CompactionTask), `wraps` (decorating a tool or section by name) and `tasks`. By default every conversation selects every installed extension, in install order.

![Extensions: tools, sections, hooks, wraps and tasks](images/dur_ext.svg)

Extensions: tools, sections, hooks, wraps and tasks

### Key points

- Hooks: generation has `beforeRequest`, `afterResponse`, `onYield` (`{ continue }` keeps the run going), `afterTools`; tools have `beforeTool` (`{ block }` or rewrite arguments), `afterTool`; compaction has `beforeCompact`.
- Section and tool changes are stored as positional `pi.system` entries, and only changes are resent, keeping provider prompt caches warm; a section that changes every time defeats that.
- A later extension's same-name tool replaces an earlier one; `wrapTool()` decorates whichever won. When every result of a round returns `control: { terminate: true }`, the run ends without another model request.
- Reload: `install()` with an installed name replaces in place. Started work keeps the code it took; each task phase resolves hooks and the agent once at its start, and the next phase uses the new code.

### How it works

1. `defineExtension({ name, tools: [defineTool({ name, parameters, execute })], sections: [section("cwd", i => i.env?.cwd)] })`.
2. `registry.install(ext)`; to limit it to some conversations, select it with `configure({ extensions: { add: [Ext] } })`.
3. `CodingTools` from `@earendil-works/pi-durable/tools` installs read, write, edit and bash at once; they touch files and processes only through the call's environment.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/durable/src/harness/define.ts L15](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/define.ts#L15) | `defineExtension()` | defining an extension |
| [packages/durable/src/harness/define.ts L40](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/define.ts#L40) | `hook()` | hooks |
| [packages/durable/src/harness/registry.ts L119](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/registry.ts#L119) | `createRegistry()` | the Registry |
| [packages/durable/src/harness/registry.ts L8](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/registry.ts#L8) | `BUILTIN_TASKS` | the three built-in tasks |
| [packages/durable/src/harness/prompt.ts L70](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/harness/prompt.ts#L70) | `planSystemEntry()` | a system entry |
| [packages/durable/src/tools/index.ts L40](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/src/tools/index.ts#L40) | `CodingTools` | built-in tools |

*10 Infra*

## Extension points

**`defineExtension({ tools, sections, hooks, wraps, tasks })`** Package functionality as an installable, reloadable extension.

**`defineTool({ parameters, execute, replay })`** TypeBox parameters; replay: "safe" reruns after a crash.

**`hook(Task, { … })`** Observe or adjust built-in tasks: beforeTool, onYield, beforeCompact…

**`defineDoc / defineEntry / defineTask`** Your own documents, entries and durable tasks.

**`Storage`** Implement commit + the read interface, verify with the conformance suite.

**`ExecutionEnv`** FileSystem + exec: e.g. the env package's RemoteExecutionEnv.

**`HarnessOptions.env / settings`** Build the environment per call; run policy read live.

*11 Infra*

## Tests

> **Takeaway** Tests cover sessions and the Harness, task recovery and migration, documents, the inbox, compaction and every storage backend; storage and the execution environment also have reusable conformance suites (`./testing`), which the env package runs against its remote implementation.

| Test file | cases |
| --- | --- |
| [packages/durable/test/harness-compaction.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/test/harness-compaction.test.ts) | 103 |
| [packages/durable/test/harness-structured.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/test/harness-structured.test.ts) | 56 |
| [packages/durable/test/harness-tasks.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/test/harness-tasks.test.ts) | 49 |
| [packages/durable/test/codemode.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/test/codemode.test.ts) | 47 |
| [packages/durable/test/env-node.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/test/env-node.test.ts) | 45 |
| [packages/durable/test/harness-tools.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/test/harness-tools.test.ts) | 42 |
| [packages/durable/test/harness-inbox.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/test/harness-inbox.test.ts) | 37 |
| [packages/durable/test/harness-ownership.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/test/harness-ownership.test.ts) | 37 |
| [packages/durable/test/harness-nested-tools.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/test/harness-nested-tools.test.ts) | 35 |
| [packages/durable/test/session-group-commit.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/test/session-group-commit.test.ts) | 34 |
| [packages/durable/test/tools.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/test/tools.test.ts) | 33 |
| [packages/durable/test/jsonl-storage.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/test/jsonl-storage.test.ts) | 31 |
| [packages/durable/test/harness-after-run.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/test/harness-after-run.test.ts) | 29 |
| [packages/durable/test/tools-images.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/test/tools-images.test.ts) | 29 |
| [packages/durable/test/session-watches.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/test/session-watches.test.ts) | 28 |
| [packages/durable/test/session-documents.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/test/session-documents.test.ts) | 27 |
| [packages/durable/test/harness-generation.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/test/harness-generation.test.ts) | 26 |
| [packages/durable/test/harness-tasks-recovery.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/test/harness-tasks-recovery.test.ts) | 25 |
| [packages/durable/test/session-deferred-commits.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/test/session-deferred-commits.test.ts) | 25 |
| [packages/durable/test/harness-storage-failure.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/durable/test/harness-storage-failure.test.ts) | 24 |

92 more test files not listed (112 files, 1611 cases in total).

Cases = occurrences of `it(` / `test(` in the source (static count; tests were not run).

*12 Infra*

## Cross-links

### [chord](https://pi-analysis-apv.pages.dev/blog/chord/)

viewState / watch return chord replicated states; every call takes a chord Context

Done

### [env](https://pi-analysis-apv.pages.dev/blog/env/)

implements ExecutionEnv on another machine

Done

### [pi-ai](https://pi-analysis-apv.pages.dev/blog/pi-ai/)

generation calls models through pi-ai and forwards the sessionId

Done

### [coding-agent](https://pi-analysis-apv.pages.dev/blog/coding-agent/)

the durable runtime and vacation mode under src/experimental

Done

## Also see

- [▶ Package slides (10)](https://pi-analysis-apv.pages.dev/code/v1.10.0/packages/durable/slides.html)
- [GitHub · packages/durable · v1.10.0](https://github.com/earendil-works/pi/tree/v1.10.0/packages/durable)
