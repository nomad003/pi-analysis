# agent-core

通用 Agent：状态、事件循环、工具执行与钩子。

| | |
| --- | --- |
| 图 | 10 |
| 阅读 | 约 6 分钟 / 13 min |
| 交互版 | [打开](https://pi-analysis-apv.pages.dev/code/v1.10.0/packages/agent-core/index.html) |
| 长文版 | [打开](https://pi-analysis-apv.pages.dev/blog/agent-core/) |
| 版本 | Pi v1.10.0 (`23b38e6`) |

| | |
| --- | --- |
| 版本 | 1.10.0 |
| 源文件 | 6 |
| 源码行 | 2,549 |
| 测试文件 | 5 |
| 测试用例 | 88 |
| 导出路径 | 1 |

**依赖** [pi-ai](https://pi-analysis-apv.pages.dev/blog/pi-ai/) [schema](https://pi-analysis-apv.pages.dev/blog/schema/) **被依赖** [coding-agent](https://pi-analysis-apv.pages.dev/blog/coding-agent/)

> **这个包是什么** `pi-agent-core` 是一个与“编码”无关的通用 Agent 内核：一个 `Agent` 类管状态和队列，一个 `runLoop()` 驱动“请求 → 工具 → 下一轮”，所有策略（上下文变换、权限、压缩、何时停）都通过 `AgentLoopConfig` 钩子注入。

位于 `pi-ai`（模型与流）之上、`pi-coding-agent`（CLI）之下。运行时依赖是 `pi-ai` 和 `pi-schema`。

*01 pi-agent-core*

## 模块结构

> **一句话结论** 6 个源文件、单一导出入口：`agent.ts`（有状态的外壳）调用 `agent-loop.ts`（无状态的循环），两者共享 `types.ts`；`proxy.ts` 与 `stream-fn.ts` 提供可替换的 `StreamFn`。

![src/ 的 6 个文件、入口与对 pi-ai 的依赖](images/ac_arch.svg)

src/ 的 6 个文件、入口与对 pi-ai 的依赖

### 要点

- `index.ts` 只有 5 行：`export *` 四个模块，再单独导出 `setDefaultStreamFn`（`getDefaultStreamFn` 不导出）。
- 循环本身不持有状态：`agentLoop()` 返回 `EventStream<AgentEvent, AgentMessage[]>`，`runAgentLoop()` 接受一个 `emit` 回调——`Agent` 用的是后者。
- 对 `pi-ai` 的依赖集中在四处：transcript 工具（工具声明 / system 基线）、`validateToolArguments`、`EventStream` 与类型。

### 工作原理

1. 宿主构造 `new Agent({ initialState, streamFn, convertToLlm, … })`。
2. `prompt()` / `continue()` 把当前状态拍成 `AgentContext` 快照，连同由选项组装的 `AgentLoopConfig` 交给 `runAgentLoop()`。
3. 循环通过 `emit` 发出 `AgentEvent`；`Agent.processEvents()` 先更新自身状态，再依次 await 订阅者。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/agent/src/index.ts L4](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/index.ts#L4) | `export *` | 唯一入口 |
| [packages/agent/src/agent.ts L194](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent.ts#L194) | `Agent` | 状态、队列、生命周期 |
| [packages/agent/src/agent-loop.ts L111](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L111) | `runAgentLoop` | 循环入口（emit 版本） |
| [packages/agent/src/stream-fn.ts L11](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/stream-fn.ts#L11) | `setDefaultStreamFn` | 全局默认 StreamFn |
| [packages/agent/src/types.ts L193](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L193) | `AgentLoopConfig` | 所有钩子的定义 |

*02 pi-agent-core*

## 公共 API

> **一句话结论** 只有一个导入路径 `@earendil-works/pi-agent-core`。日常只需要 `Agent`；需要自己管理状态时直接用 `agentLoop()` / `runAgentLoop()`；`runToolCall()` 让宿主在循环之外复用同一套工具管道。

| 文件 | 值导出 | 类型导出 |
| --- | --- | --- |
| [packages/agent/src/agent.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent.ts) | [`Agent`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent.ts#L194) | [`AgentInitialState`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent.ts#L79) [`AgentOptions`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent.ts#L115) |
| [packages/agent/src/agent-loop.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts) | [`DEFAULT_AGENT_IDENTITY`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L41) [`agentLoop`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L47) [`agentLoopContinue`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L80) [`runAgentLoop`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L111) [`runAgentLoopContinue`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L137) [`runToolCall`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L814) | [`AgentEventSink`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L35) [`ToolCallHooks`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L684) [`RunToolCallOptions`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L793) |
| [packages/agent/src/proxy.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/proxy.ts) | [`streamProxy`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/proxy.ts#L108) | [`ProxyAssistantMessageEvent`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/proxy.ts#L22) [`ProxyStreamOptions`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/proxy.ts#L63) |
| [packages/agent/src/stream-fn.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/stream-fn.ts) | [`setDefaultStreamFn`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/stream-fn.ts#L11) | — |
| [packages/agent/src/types.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts) | — | [`StreamFn`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L33) [`ToolExecutionMode`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L47) [`QueueMode`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L55) [`AgentToolCall`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L58) [`BeforeToolCallResult`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L66) [`AfterToolCallResult`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L92) [`BeforeToolCallContext`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L107) [`AfterToolCallContext`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L119) [`AgentTurnContext`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L135) [`AgentTurnDecision`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L147) [`FinishTurn`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L155) [`AgentLoopTurnUpdate`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L161) [`PrepareRequestContext`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L173) [`AgentRequestUpdate`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L180) [`PrepareRequest`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L186) [`PrepareNextTurnContext`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L191) [`AgentLoopConfig`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L193) [`ThinkingLevel`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L349) [`CustomAgentMessages`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L365) [`AgentMessage`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L374) [`AgentState`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L382) [`AgentToolResult`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L424) [`AgentToolCallOutcome`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L449) [`AgentToolUpdateCallback`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L463) [`AgentToolParams`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L469) [`AgentTool`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L478) [`AgentContext`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L514) [`AgentEvent`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L528) |

由构建脚本扫描 `export` 声明生成，每个符号都链接到 v1.10.0 中的定义行。`getDefaultStreamFn` 未从 index.ts 导出。

*03 pi-agent-core*

## 运行生命周期

> **一句话结论** 同一时刻最多一个活动运行：`runWithLifecycle()` 建立 `AbortController` 与 `isStreaming`，执行失败会被转换成一条合成的 error 助手消息而不是向上抛出，`finishRun()` 总在最后清理。

![Agent 的运行状态机与守卫](images/ac_state.svg)

Agent 的运行状态机与守卫

### 要点

- `prompt()` 在运行中调用会抛错，提示改用 `steer()` 或 `followUp()`——这是唯一的并发入口约束。
- `isStreaming` 在 `agent_end` 监听器全部完成后才变回 false，所以 `waitForIdle()` 返回时 UI 一定已经处理完最后的事件。
- `handleRunFailure()` 依次发出 `message_start/end`（error 消息）、`turn_end`、`agent_end`，订阅者看到的事件序列与正常结束同构。
- `reset()` 运行中抛错；空闲时清空消息与队列，但保留 system 基线消息。

### 工作原理

1. `prompt(input)` 把字符串 / 图像规范化成 user 消息，调用 `runPromptMessages()`。
2. `runWithLifecycle(executor)` 创建 `AbortController`，置 `isStreaming = true`，执行 `executor(signal)`。
3. 异常 → `handleRunFailure(error, aborted)`；`stopReason` 取 `aborted` 或 `error`。
4. `finally` → `finishRun()`：`isStreaming = false`、清 `streamingMessage` / `pendingToolCalls`、resolve 空闲等待者。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/agent/src/agent.ts L382](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent.ts#L382) | `prompt()` | 入口与并发检查 |
| [packages/agent/src/agent.ts L393](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent.ts#L393) | `continue()` | 从现有上下文恢复 |
| [packages/agent/src/agent.ts L517](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent.ts#L517) | `runWithLifecycle()` | AbortController 与 isStreaming |
| [packages/agent/src/agent.ts L542](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent.ts#L542) | `handleRunFailure()` | 合成 error 消息 |
| [packages/agent/src/agent.ts L560](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent.ts#L560) | `finishRun()` | 清理并唤醒等待者 |
| [packages/agent/src/agent.ts L364](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent.ts#L364) | `reset()` | 保留 system 基线 |

*04 pi-agent-core*

## Agent 循环

> **一句话结论** `runLoop` 是两层嵌套循环：内层处理工具调用与 steering 消息，外层在 follow-up 消息到达时重新启动。

本节沿用第一版的图（原位于总览页），已按 v1.10.0 重新核对。

![runLoop()：内层循环与外层循环](images/loop.svg)

runLoop()：内层循环与外层循环

### 要点

- **Steering**：Agent 运行中用户插入的消息，在当前轮的工具执行完成后、下一次 LLM 请求之前注入。
- **Follow-up**：只在 Agent 本该停止时才投递，触发外层循环。
- `stopReason` 为 `length` 时，该消息中所有工具调用直接判为失败，因为参数可能被截断。
- `finishTurn` 可返回 `end`（立即结束）或 `continue`（在无新消息时追加一次仅含上下文的轮次）。

### 工作原理

1. 开始时先轮询一次 `getSteeringMessages()`，因为用户可能在等待时已经输入。
2. 从第二轮起调用 `prepareNextTurn()`；coding agent 在这里做阈值压缩并刷新工具清单。
3. `prepareRequest()` 可覆盖 model 与 thinking level，然后 `streamAssistantResponse()` 依次执行 `transformContext` → `convertToLlm` → `getApiKey` → `streamFn`。
4. 若所有工具结果都带 `terminate: true`，内层循环在本轮后停止。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/agent/src/agent-loop.ts L172](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L172) | `runLoop()` | 双层循环本体 |
| [packages/agent/src/agent-loop.ts L390](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L390) | `streamAssistantResponse()` | 上下文转换与流式请求 |
| [packages/agent/src/types.ts L193](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L193) | `AgentLoopConfig` | 所有循环钩子的类型 |
| [packages/coding-agent/src/core/agent-session.ts L976](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session.ts#L976) | `finishTurn` | coding agent 的轮次收尾 |

*05 pi-agent-core*

## 钩子调用顺序

> **一句话结论** 一轮 = 一次 LLM 响应 + 它请求的工具。钩子的调用顺序是固定的：`prepareRequest → transformContext → convertToLlm → getApiKey → streamFn`，工具侧 `prepareArguments → validate → beforeToolCall → execute → afterToolCall`，轮末 `finishTurn → getSteeringMessages → prepareNextTurn`。

![两次请求 + 一次工具调用中的钩子与事件顺序](images/ac_turn.svg)

两次请求 + 一次工具调用中的钩子与事件顺序

### 要点

- `transformContext` 作用于 `AgentMessage[]`（可含自定义消息），`convertToLlm` 再把它们转成 pi-ai 的 `Message[]`——压缩、裁剪放前者，格式转换放后者。
- `getApiKey` 每次请求都调用，让短期 OAuth token 在长时间工具执行期间也能刷新。
- `finishTurn` 返回 `{ action: "end" }` 可以在本轮后直接结束（跳过 steering 轮询）；`prepareNextTurn` 可以替换模型、工具、上下文。
- 工具集合变化时，`declareToolChanges` 在发送前插入带 `toolsAdded/Removed` 的 system 消息，保证 transcript 自描述。

### 工作原理

1. 开始：发 `agent_start`、`turn_start`，把提示消息作为 `message_start/end` 发出。
2. 请求：`streamAssistantResponse()` 依次调用请求侧钩子，把 pi-ai 事件映射为 `message_*`。
3. 工具：每个 toolCall 经 `prepareToolCall()` → `executePreparedToolCall()` → `finalizeExecutedToolCall()`。
4. 轮末：`turn_end`，轮询 steering；有消息或有工具结果就进入下一轮，否则检查 follow-up，最后 `agent_end`。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/agent/src/agent-loop.ts L172](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L172) | `runLoop()` | 内外两层循环 |
| [packages/agent/src/agent-loop.ts L390](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L390) | `streamAssistantResponse()` | 请求侧钩子与事件映射 |
| [packages/agent/src/agent-loop.ts L342](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L342) | `declareToolChanges()` | 工具变化写入 transcript |
| [packages/agent/src/agent-loop.ts L708](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L708) | `prepareToolCall()` | 查找 · 参数 · 校验 · beforeToolCall |
| [packages/agent/src/agent-loop.ts L862](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L862) | `finalizeExecutedToolCall()` | afterToolCall 字段合并 |
| [packages/agent/src/types.ts L155](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L155) | `FinishTurn` | end \| continue |

*06 pi-agent-core*

## 工具调用执行

> **一句话结论** 每个工具调用都走同一条管道：查找 → 参数准备 → schema 校验 → `beforeToolCall` → 执行 → `afterToolCall`；任何失败都变成错误结果，而不是异常。

本节沿用第一版的图（原位于总览页），已按 v1.10.0 重新核对。

![单个工具调用的处理管道](images/toolexec.svg)

单个工具调用的处理管道

### 要点

- 参数用工具的 TypeBox schema 通过 `validateToolArguments()` 校验。
- coding agent 把 `beforeToolCall` / `afterToolCall` 映射为扩展事件 `tool_call`（可阻止）和 `tool_result`（可改写结果）。
- 模式为 `ToolExecutionMode = "sequential" | "parallel"`；只要批次中有一个工具声明 `executionMode: "sequential"`，整批就串行。
- `runToolCall()` 对外导出，供调用其他工具的工具复用同一套钩子（例如权限检查）。

### 工作原理

1. 并行模式下，准备阶段（含 `beforeToolCall`）按源顺序逐个进行，执行阶段并发。
2. `tool_execution_end` 在每个工具完成时发出；`ToolResultMessage` 则按原始顺序统一发出。
3. 执行中的 `onUpdate` 回调被转成 `tool_execution_update` 事件，用于流式显示 bash 输出等。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/agent/src/agent-loop.ts L708](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L708) | `prepareToolCall()` | 查找、校验与 beforeToolCall |
| [packages/agent/src/agent-loop.ts L592](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L592) | `executeToolCallsParallel()` | 并发执行与有序结果 |
| [packages/agent/src/agent-loop.ts L814](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L814) | `runToolCall()` | 可复用的单次调用 |
| [packages/coding-agent/src/core/agent-session.ts L756](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session.ts#L756) | `emitToolCall` | 接入扩展事件 |
| [packages/coding-agent/src/core/tools/index.ts L95](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/tools/index.ts#L95) | `ToolName` | 8 个内置工具 |

*07 pi-agent-core*

## 工具批的并发与顺序

> **一句话结论** 默认并行：准备阶段按顺序（含 `beforeToolCall`），执行并发，`afterToolCall` 后逐个发 `tool_execution_end`，所有结果到齐再按原顺序写 toolResult。任一工具声明 `executionMode: "sequential"` 时整批退化为顺序执行。

![并行与顺序模式的时间线（示意，时长为示例）](images/ac_parallel.svg)

并行与顺序模式的时间线（示意，时长为示例）

### 要点

- 立即结果（未知工具、参数校验失败、被 `beforeToolCall` 阻止）不进入执行，直接得到 error 结果。
- 1.1.0 新增：每个结果带 `durationMs`（`performance.now()` 计时），出现在 `AgentToolCallOutcome` 与 `tool_execution_end` 上。
- 只有批内每个最终结果都 `terminate: true` 时，循环才会在本批后停止——一个工具不能单方面结束对话。
- 输出被截断（`stopReason: "length"`）时，不执行任何工具调用，而是为每个调用写入失败结果。

### 工作原理

1. `executeToolCalls()` 根据 `config.toolExecution` 与各工具的 `executionMode` 选择顺序或并行。
2. 并行：逐个 `prepareToolCall()`，把可执行的放入 `Promise.all`。
3. 每个完成后 `finalizeExecutedToolCall()` 并立即发 `tool_execution_end`。
4. 全部完成后按原顺序 `createToolResultMessage()` 并发出消息事件。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/agent/src/agent-loop.ts L518](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L518) | `executeToolCalls()` | 选择执行模式 |
| [packages/agent/src/agent-loop.ts L592](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L592) | `executeToolCallsParallel()` | 并行批 |
| [packages/agent/src/agent-loop.ts L540](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L540) | `executeToolCallsSequential()` | 顺序批 |
| [packages/agent/src/agent-loop.ts L690](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L690) | `shouldTerminateToolBatch()` | 全体 terminate 才停止 |
| [packages/agent/src/agent-loop.ts L488](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L488) | `failToolCallsFromTruncatedMessage()` | 截断时的处理 |
| [packages/agent/src/agent-loop.ts L814](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L814) | `runToolCall()` | 无事件地复用同一管道 |

*08 pi-agent-core*

## AgentEvent 事件流

> **一句话结论** 所有可观察的行为都是事件：运行、轮次、消息、工具执行四个层次，严格嵌套。pi-ai 的 12 种流事件在这一层被压缩成 `message_start / update / end` 三种。

![AgentEvent 的嵌套、归约器与 pi-ai 事件映射](images/ac_events.svg)

AgentEvent 的嵌套、归约器与 pi-ai 事件映射

### 要点

- `message_update` 同时携带 `assistantMessageEvent`（原始 pi-ai 事件），UI 可以按 delta 精细渲染。
- 并行工具模式下 `tool_execution_end` 按完成顺序发出，但 toolResult 消息按调用的原始顺序发出。
- `Agent` 的归约器在调用订阅者之前更新状态，所以监听器里读 `agent.state` 总是最新的。

### 工作原理

1. 流开始（`start`）：把 partial 推入上下文并发 `message_start`。
2. 每个 delta：用新的 partial 替换上下文末尾，发 `message_update`。
3. `done` / `error`：取 `result()`，盖上 `thinkingLevel`，发 `message_end`。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/agent/src/types.ts L528](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L528) | `AgentEvent` | 全部事件联合类型 |
| [packages/agent/src/agent.ts L575](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent.ts#L575) | `processEvents()` | 状态归约器 |
| [packages/agent/src/agent.ts L275](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent.ts#L275) | `subscribe()` | 按顺序 await 的监听器 |
| [packages/agent/src/agent-loop.ts L162](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L162) | `createAgentStream()` | agentLoop() 的 EventStream |

*09 pi-coding-agent*

## Steering 与 Follow-up

> **一句话结论** 运行中用户的新输入有两种语义：`steer()` 在当前轮工具结束后、下一次请求前插入；`followUp()` 等到 Agent 本来要停下时才开始新一轮。两个队列都可以一次取一条或全部。

![两个队列、三个 steering 轮询点与 follow-up](images/ac_queues.svg)

两个队列、三个 steering 轮询点与 follow-up

### 要点

- 默认模式都是 `one-at-a-time`：每个轮询点只取一条，剩下的留到下一轮，避免一次塞入大量插话。
- steering 有三个轮询点：运行开始、`turn_end` 之后、`prepareNextTurn` 之后（仅当前一次为空）。
- `continue()` 遇到末尾是 assistant 时会先消费 steering，否则消费 follow-up，两者都空则抛错。

### 工作原理

1. `steer(m)` / `followUp(m)` 只是 `enqueue`，不会打断正在进行的流或工具。
2. 循环通过 `getSteeringMessages` / `getFollowUpMessages` 钩子拉取，`Agent` 用两个私有 `PendingMessageQueue` 实现它们。
3. 取到的消息作为 user 消息写入上下文并发出 `message_start/end`，然后开始新一轮请求。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/agent/src/agent.ts L149](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent.ts#L149) | `PendingMessageQueue` | one-at-a-time \| all |
| [packages/agent/src/agent.ts L308](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent.ts#L308) | `steer()` | 运行中插话 |
| [packages/agent/src/agent.ts L313](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent.ts#L313) | `followUp()` | 停下之后再做 |
| [packages/agent/src/types.ts L55](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L55) | `QueueMode` | 队列模式 |

*10 pi-agent-core*

## StreamFn 与代理

> **一句话结论** Agent 从不直接依赖某个 provider：它只调用一个 `StreamFn`。可以传入 `models.streamSimple`，也可以用 `streamProxy` 把请求转发到你自己的服务端——客户端从 SSE 事件重建 partial，得到与直连相同的 `AssistantMessageEventStream`。

![StreamFn 的解析与 streamProxy 的往返](images/ac_proxy.svg)

StreamFn 的解析与 streamProxy 的往返

### 要点

- 解析顺序：`AgentOptions.streamFn` → `setDefaultStreamFn()` 安装的全局默认 → 都没有则抛出 “No default stream function configured”。
- 1.1.0 破坏性变更：`streamProxy` 与所有 `StreamFn` 必须返回 `AssistantMessageEventStream`（以便统一计时 `durationMs`）。
- 代理只序列化 11 个可序列化选项；服务端发的事件不含 partial，以节省带宽。

### 工作原理

1. `streamProxy(model, ctx, { proxyUrl, authToken })` 向 `{proxyUrl}/api/stream` 发 POST。
2. 读取 SSE `data:` 行，`processProxyEvent()` 把每个事件应用到本地 partial 上并推入流。
3. HTTP 错误、EOF 无终止事件、abort 都被编码成 error 事件，不会抛出。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/agent/src/proxy.ts L108](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/proxy.ts#L108) | `streamProxy()` | 代理 StreamFn |
| [packages/agent/src/proxy.ts L261](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/proxy.ts#L261) | `processProxyEvent()` | 客户端重建 partial |
| [packages/agent/src/proxy.ts L91](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/proxy.ts#L91) | `buildProxyRequestOptions()` | 可序列化选项 |
| [packages/agent/src/stream-fn.ts L15](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/stream-fn.ts#L15) | `getDefaultStreamFn()` | 未配置时抛错 |
| [packages/agent/src/types.ts L33](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L33) | `StreamFn` | 不抛异常的约定 |

*11 pi-agent-core*

## 数据类型

> **一句话结论** `AgentMessage` 是 pi-ai `Message` 与可声明合并的 `CustomAgentMessages` 的联合：宿主可以把自己的消息类型（如 artifact、通知）放进会话，只要 `convertToLlm` 知道如何把它们转成 LLM 消息。

![核心类型与它们的关系](images/ac_types.svg)

核心类型与它们的关系

### 要点

- `AgentState` 的 `tools` 与 `messages` 赋值时复制数组；`pendingToolCalls` 每次替换为新的 `Set`，方便 UI 做引用比较。
- `AgentTool` 继承 pi-ai `Tool`，增加 `label`、`execute()`、可选 `prepareArguments()` 与 `executionMode`。
- `AfterToolCallResult` 按字段合并：替换 `content` 但不给 `structuredContent` 时，旧的 `structuredContent` 会被丢弃，避免两者不一致。

### 工作原理

1. 扩展消息类型：`declare module "@earendil-works/pi-agent-core" { interface CustomAgentMessages { … } }`。
2. 工具返回 `AgentToolResult<T>`：`content` 给模型，`details` 给 UI / 日志。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/agent/src/types.ts L382](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L382) | `AgentState` | 公开状态 |
| [packages/agent/src/types.ts L365](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L365) | `CustomAgentMessages` | 声明合并扩展点 |
| [packages/agent/src/types.ts L478](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L478) | `AgentTool` | 工具定义 |
| [packages/agent/src/types.ts L424](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L424) | `AgentToolResult` | content + details |
| [packages/agent/src/types.ts L449](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L449) | `AgentToolCallOutcome` | 含 durationMs |
| [packages/agent/src/types.ts L66](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L66) | `BeforeToolCallResult` | block / terminate |

*12 pi-agent-core*

## 扩展点

**`streamFn`** 替换模型调用：直连、代理、录制回放、测试桩。

**`convertToLlm · transformContext`** 自定义消息 → LLM 消息；压缩、裁剪、注入上下文。

**`beforeToolCall · afterToolCall`** 权限审批、阻止、改写结果、终止。

**`prepareRequest · prepareNextTurn · finishTurn`** 每轮改模型 / 工具 / 选项，决定是否继续。

**`getApiKey`** 每次请求取凭据（短期 OAuth token）。

**`CustomAgentMessages`** 声明合并，增加会话里的消息种类。

**`AgentTool.prepareArguments · executionMode`** 修正模型给出的参数；强制顺序执行。

**`subscribe()`** 按顺序 await 的事件监听器，拿到运行的 AbortSignal。

*13 pi-agent-core*

## 测试

> **一句话结论** 4 个测试文件覆盖循环（钩子顺序、队列、并行工具、截断）、Agent 生命周期、端到端与代理流。

| 测试文件 | 用例 |
| --- | --- |
| [packages/agent/test/agent-loop.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/test/agent-loop.test.ts) | 38 |
| [packages/agent/test/agent.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/test/agent.test.ts) | 35 |
| [packages/agent/test/e2e.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/test/e2e.test.ts) | 10 |
| [packages/agent/test/proxy.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/test/proxy.test.ts) | 4 |
| [packages/agent/test/agent-tool-typebox.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/test/agent-tool-typebox.test.ts) | 1 |

用例数 = 源码中 `it(` / `test(` 的出现次数（静态统计，不运行测试）。

*14 pi-agent-core*

## 交叉链接

### [pi-ai](https://pi-analysis-apv.pages.dev/blog/pi-ai/)

流与模型来自 pi-ai：StreamFn 背后的完整链路

已完成

### [coding-agent](https://pi-analysis-apv.pages.dev/blog/coding-agent/)

AgentSession 如何用 Agent 组装编码智能体

已完成

## 延伸

- [▶ 本包演示（10 页）](https://pi-analysis-apv.pages.dev/code/v1.10.0/packages/agent-core/slides.html)
- [GitHub · packages/agent · v1.10.0](https://github.com/earendil-works/pi/tree/v1.10.0/packages/agent)

---

# English

General-purpose agent with transport abstraction, state management, and attachment support.

*10 diagrams · 13 min · [Interactive](https://pi-analysis-apv.pages.dev/code/v1.10.0/packages/agent-core/index.html) · [Blog](https://pi-analysis-apv.pages.dev/blog/agent-core/)*

| | |
| --- | --- |
| version | 1.10.0 |
| src files | 6 |
| src LOC | 2,549 |
| test files | 5 |
| test cases | 88 |
| export paths | 1 |

**Depends on** [pi-ai](https://pi-analysis-apv.pages.dev/blog/pi-ai/) [schema](https://pi-analysis-apv.pages.dev/blog/schema/) **Used by** [coding-agent](https://pi-analysis-apv.pages.dev/blog/coding-agent/)

> **What this package is** `pi-agent-core` is a general agent kernel that knows nothing about coding: an `Agent` class owns state and queues, `runLoop()` drives request → tools → next turn, and every policy (context transforms, permissions, compaction, when to stop) is injected through `AgentLoopConfig` hooks.

Sits above `pi-ai` (models and streams) and below `pi-coding-agent` (the CLI). Runtime dependencies: `pi-ai` and `pi-schema`.

*01 pi-agent-core*

## Module structure

> **Takeaway** Six source files and a single export entry: `agent.ts` (the stateful shell) calls `agent-loop.ts` (the stateless loop), both share `types.ts`; `proxy.ts` and `stream-fn.ts` provide swappable `StreamFn`s.

![The six files in src/, the entry, and what they use from pi-ai](images/ac_arch.svg)

The six files in src/, the entry, and what they use from pi-ai

### Key points

- `index.ts` is five lines: `export *` from four modules plus `setDefaultStreamFn` alone (`getDefaultStreamFn` stays internal).
- The loop holds no state: `agentLoop()` returns an `EventStream<AgentEvent, AgentMessage[]>`, `runAgentLoop()` takes an `emit` callback — `Agent` uses the latter.
- The `pi-ai` dependency is concentrated in four places: transcript helpers (tool declarations, system baseline), `validateToolArguments`, `EventStream`, and types.

### How it works

1. The host constructs `new Agent({ initialState, streamFn, convertToLlm, … })`.
2. `prompt()` / `continue()` snapshot state into an `AgentContext` and pass it, with an `AgentLoopConfig` assembled from the options, to `runAgentLoop()`.
3. The loop emits `AgentEvent`s via `emit`; `Agent.processEvents()` updates its own state first, then awaits subscribers in order.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/agent/src/index.ts L4](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/index.ts#L4) | `export *` | the only entry point |
| [packages/agent/src/agent.ts L194](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent.ts#L194) | `Agent` | state, queues, lifecycle |
| [packages/agent/src/agent-loop.ts L111](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L111) | `runAgentLoop` | loop entry (emit flavour) |
| [packages/agent/src/stream-fn.ts L11](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/stream-fn.ts#L11) | `setDefaultStreamFn` | global default StreamFn |
| [packages/agent/src/types.ts L193](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L193) | `AgentLoopConfig` | every hook's definition |

*02 pi-agent-core*

## Public API

> **Takeaway** There is a single import path, `@earendil-works/pi-agent-core`. Day to day you only need `Agent`; manage state yourself with `agentLoop()` / `runAgentLoop()`; `runToolCall()` lets a host reuse the same tool pipeline outside the loop.

| File | Value exports | Type exports |
| --- | --- | --- |
| [packages/agent/src/agent.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent.ts) | [`Agent`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent.ts#L194) | [`AgentInitialState`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent.ts#L79) [`AgentOptions`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent.ts#L115) |
| [packages/agent/src/agent-loop.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts) | [`DEFAULT_AGENT_IDENTITY`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L41) [`agentLoop`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L47) [`agentLoopContinue`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L80) [`runAgentLoop`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L111) [`runAgentLoopContinue`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L137) [`runToolCall`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L814) | [`AgentEventSink`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L35) [`ToolCallHooks`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L684) [`RunToolCallOptions`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L793) |
| [packages/agent/src/proxy.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/proxy.ts) | [`streamProxy`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/proxy.ts#L108) | [`ProxyAssistantMessageEvent`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/proxy.ts#L22) [`ProxyStreamOptions`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/proxy.ts#L63) |
| [packages/agent/src/stream-fn.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/stream-fn.ts) | [`setDefaultStreamFn`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/stream-fn.ts#L11) | — |
| [packages/agent/src/types.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts) | — | [`StreamFn`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L33) [`ToolExecutionMode`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L47) [`QueueMode`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L55) [`AgentToolCall`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L58) [`BeforeToolCallResult`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L66) [`AfterToolCallResult`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L92) [`BeforeToolCallContext`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L107) [`AfterToolCallContext`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L119) [`AgentTurnContext`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L135) [`AgentTurnDecision`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L147) [`FinishTurn`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L155) [`AgentLoopTurnUpdate`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L161) [`PrepareRequestContext`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L173) [`AgentRequestUpdate`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L180) [`PrepareRequest`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L186) [`PrepareNextTurnContext`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L191) [`AgentLoopConfig`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L193) [`ThinkingLevel`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L349) [`CustomAgentMessages`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L365) [`AgentMessage`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L374) [`AgentState`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L382) [`AgentToolResult`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L424) [`AgentToolCallOutcome`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L449) [`AgentToolUpdateCallback`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L463) [`AgentToolParams`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L469) [`AgentTool`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L478) [`AgentContext`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L514) [`AgentEvent`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L528) |

Generated by scanning `export` declarations at build time; each symbol links to its definition at v1.10.0. `getDefaultStreamFn` is not re-exported from index.ts.

*03 pi-agent-core*

## Run lifecycle

> **Takeaway** At most one active run at a time: `runWithLifecycle()` sets up the `AbortController` and `isStreaming`; executor failures become a synthesized error assistant message instead of propagating, and `finishRun()` always cleans up.

![The Agent run state machine and its guards](images/ac_state.svg)

The Agent run state machine and its guards

### Key points

- `prompt()` throws while a run is active, pointing at `steer()` or `followUp()` — the single concurrency rule at the entry.
- `isStreaming` turns false only after all `agent_end` listeners settle, so when `waitForIdle()` resolves the UI has handled the final events.
- `handleRunFailure()` emits `message_start/end` (the error message), `turn_end` and `agent_end`, so subscribers see the same event shape as a normal ending.
- `reset()` throws while running; when idle it clears messages and queues but keeps the system baseline message.

### How it works

1. `prompt(input)` normalizes string / images into user messages and calls `runPromptMessages()`.
2. `runWithLifecycle(executor)` creates an `AbortController`, sets `isStreaming = true`, runs `executor(signal)`.
3. On exception → `handleRunFailure(error, aborted)`; `stopReason` becomes `aborted` or `error`.
4. `finally` → `finishRun()`: `isStreaming = false`, clear `streamingMessage` / `pendingToolCalls`, resolve idle waiters.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/agent/src/agent.ts L382](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent.ts#L382) | `prompt()` | entry and concurrency check |
| [packages/agent/src/agent.ts L393](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent.ts#L393) | `continue()` | resume from existing context |
| [packages/agent/src/agent.ts L517](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent.ts#L517) | `runWithLifecycle()` | AbortController and isStreaming |
| [packages/agent/src/agent.ts L542](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent.ts#L542) | `handleRunFailure()` | synthesize the error message |
| [packages/agent/src/agent.ts L560](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent.ts#L560) | `finishRun()` | cleanup and wake waiters |
| [packages/agent/src/agent.ts L364](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent.ts#L364) | `reset()` | keeps the system baseline |

*04 pi-agent-core*

## Agent loop

> **Takeaway** `runLoop` is two nested loops: the inner one drains tool calls and steering messages, the outer one restarts when follow-up messages arrive.

This section keeps its first-edition diagram (formerly on the overview page), re-checked against v1.10.0.

![runLoop(): inner and outer loop](images/loop.svg)

runLoop(): inner and outer loop

### Key points

- **Steering** messages typed while the agent runs are injected after the current turn's tools finish, before the next LLM request.
- **Follow-up** messages are delivered only when the agent would otherwise stop, and drive the outer loop.
- On `stopReason: "length"` every tool call in that message fails, because its arguments may be truncated.
- `finishTurn` can return `end` (stop now) or `continue` (run one more context-only turn when nothing else is queued).

### How it works

1. It first polls `getSteeringMessages()`, since the user may have typed while waiting.
2. From the second turn it calls `prepareNextTurn()`; the coding agent compacts at threshold and refreshes the tool loadout here.
3. `prepareRequest()` may override model and thinking level; then `streamAssistantResponse()` runs `transformContext` → `convertToLlm` → `getApiKey` → `streamFn`.
4. If every tool result carries `terminate: true`, the inner loop stops after this turn.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/agent/src/agent-loop.ts L172](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L172) | `runLoop()` | the two nested loops |
| [packages/agent/src/agent-loop.ts L390](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L390) | `streamAssistantResponse()` | context transform and streaming call |
| [packages/agent/src/types.ts L193](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L193) | `AgentLoopConfig` | types for every loop hook |
| [packages/coding-agent/src/core/agent-session.ts L976](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session.ts#L976) | `finishTurn` | coding agent's end-of-turn hook |

*05 pi-agent-core*

## Hook call order

> **Takeaway** A turn = one LLM response + the tools it asks for. Hooks fire in a fixed order: `prepareRequest → transformContext → convertToLlm → getApiKey → streamFn`; for tools `prepareArguments → validate → beforeToolCall → execute → afterToolCall`; at turn end `finishTurn → getSteeringMessages → prepareNextTurn`.

![Hook and event order across two requests and one tool call](images/ac_turn.svg)

Hook and event order across two requests and one tool call

### Key points

- `transformContext` works on `AgentMessage[]` (custom messages included); `convertToLlm` then turns them into pi-ai `Message[]` — pruning belongs in the former, format conversion in the latter.
- `getApiKey` is called on every request, so short-lived OAuth tokens can refresh during long tool runs.
- `finishTurn` returning `{ action: "end" }` stops after this turn (skipping the steering poll); `prepareNextTurn` can swap model, tools or context.
- When the tool set changes, `declareToolChanges` inserts a system message with `toolsAdded/Removed` before sending, keeping the transcript self-describing.

### How it works

1. Start: emit `agent_start`, `turn_start`, then the prompt messages as `message_start/end`.
2. Request: `streamAssistantResponse()` runs the request-side hooks and maps pi-ai events onto `message_*`.
3. Tools: each toolCall goes through `prepareToolCall()` → `executePreparedToolCall()` → `finalizeExecutedToolCall()`.
4. Turn end: `turn_end`, poll steering; continue if there are messages or tool results, else check follow-ups, then `agent_end`.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/agent/src/agent-loop.ts L172](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L172) | `runLoop()` | the inner and outer loop |
| [packages/agent/src/agent-loop.ts L390](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L390) | `streamAssistantResponse()` | request hooks and event mapping |
| [packages/agent/src/agent-loop.ts L342](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L342) | `declareToolChanges()` | tool changes into the transcript |
| [packages/agent/src/agent-loop.ts L708](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L708) | `prepareToolCall()` | find · args · validate · beforeToolCall |
| [packages/agent/src/agent-loop.ts L862](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L862) | `finalizeExecutedToolCall()` | afterToolCall field merge |
| [packages/agent/src/types.ts L155](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L155) | `FinishTurn` | end \| continue |

*06 pi-agent-core*

## Tool call execution

> **Takeaway** Every tool call runs one pipeline — lookup → prepare → schema validation → `beforeToolCall` → execute → `afterToolCall` — and every failure becomes an error result, never a throw.

This section keeps its first-edition diagram (formerly on the overview page), re-checked against v1.10.0.

![The pipeline for one tool call](images/toolexec.svg)

The pipeline for one tool call

### Key points

- Arguments are validated against the tool's TypeBox schema via `validateToolArguments()`.
- The coding agent maps `beforeToolCall` / `afterToolCall` to the extension events `tool_call` (can block) and `tool_result` (can rewrite).
- `ToolExecutionMode = "sequential" | "parallel"`; if any tool in the batch declares `executionMode: "sequential"`, the whole batch runs sequentially.
- `runToolCall()` is exported so tools that call other tools reuse the same hooks (e.g. permission checks).

### How it works

1. In parallel mode, preparation (including `beforeToolCall`) runs one by one in source order; execution runs concurrently.
2. `tool_execution_end` fires as each tool finishes; `ToolResultMessage`s are emitted afterwards in the original order.
3. `onUpdate` during execution becomes `tool_execution_update` events, used to stream bash output and similar.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/agent/src/agent-loop.ts L708](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L708) | `prepareToolCall()` | lookup, validation, beforeToolCall |
| [packages/agent/src/agent-loop.ts L592](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L592) | `executeToolCallsParallel()` | concurrent execution, ordered results |
| [packages/agent/src/agent-loop.ts L814](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L814) | `runToolCall()` | reusable single call |
| [packages/coding-agent/src/core/agent-session.ts L756](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session.ts#L756) | `emitToolCall` | bridges to extension events |
| [packages/coding-agent/src/core/tools/index.ts L95](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/tools/index.ts#L95) | `ToolName` | the 8 built-in tools |

*07 pi-agent-core*

## Tool batches: concurrency and order

> **Takeaway** Parallel by default: preparation runs in order (including `beforeToolCall`), execution is concurrent, `tool_execution_end` fires as each finalizes, and toolResults are written in source order once all settle. If any tool declares `executionMode: "sequential"` the whole batch runs sequentially.

![Parallel vs sequential timelines (illustrative durations)](images/ac_parallel.svg)

Parallel vs sequential timelines (illustrative durations)

### Key points

- Immediate outcomes (unknown tool, failed validation, blocked by `beforeToolCall`) skip execution and get an error result directly.
- New in 1.1.0: every result carries `durationMs` (timed with `performance.now()`), on `AgentToolCallOutcome` and `tool_execution_end`.
- The loop stops after a batch only if every finalized result has `terminate: true` — a single tool can't end the conversation on its own.
- When output was truncated (`stopReason: "length"`), no tool call runs; each gets a failure result instead.

### How it works

1. `executeToolCalls()` picks sequential or parallel from `config.toolExecution` and each tool's `executionMode`.
2. Parallel: `prepareToolCall()` one by one, putting runnable calls into `Promise.all`.
3. Each completion is finalized and immediately emits `tool_execution_end`.
4. After all settle, `createToolResultMessage()` in source order and emit the message events.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/agent/src/agent-loop.ts L518](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L518) | `executeToolCalls()` | chooses the execution mode |
| [packages/agent/src/agent-loop.ts L592](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L592) | `executeToolCallsParallel()` | the parallel batch |
| [packages/agent/src/agent-loop.ts L540](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L540) | `executeToolCallsSequential()` | the sequential batch |
| [packages/agent/src/agent-loop.ts L690](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L690) | `shouldTerminateToolBatch()` | stop only if all terminate |
| [packages/agent/src/agent-loop.ts L488](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L488) | `failToolCallsFromTruncatedMessage()` | handling truncation |
| [packages/agent/src/agent-loop.ts L814](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L814) | `runToolCall()` | reuse the pipeline without events |

*08 pi-agent-core*

## The AgentEvent stream

> **Takeaway** Everything observable is an event, in four strictly nested levels: run, turn, message, tool execution. pi-ai's 12 stream event types collapse into `message_start / update / end` here.

![AgentEvent nesting, the reducer, and the mapping from pi-ai events](images/ac_events.svg)

AgentEvent nesting, the reducer, and the mapping from pi-ai events

### Key points

- `message_update` also carries `assistantMessageEvent` (the raw pi-ai event), so a UI can render per delta.
- In parallel tool mode `tool_execution_end` fires in completion order, but toolResult messages are emitted in source order.
- `Agent`'s reducer updates state before calling subscribers, so `agent.state` read inside a listener is always current.

### How it works

1. Stream start (`start`): push the partial into context and emit `message_start`.
2. Each delta: replace the context tail with the new partial and emit `message_update`.
3. `done` / `error`: take `result()`, stamp `thinkingLevel`, emit `message_end`.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/agent/src/types.ts L528](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L528) | `AgentEvent` | the full event union |
| [packages/agent/src/agent.ts L575](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent.ts#L575) | `processEvents()` | the state reducer |
| [packages/agent/src/agent.ts L275](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent.ts#L275) | `subscribe()` | listeners awaited in order |
| [packages/agent/src/agent-loop.ts L162](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent-loop.ts#L162) | `createAgentStream()` | the EventStream behind agentLoop() |

*09 pi-coding-agent*

## Steering and follow-up

> **Takeaway** New input during a run has two meanings: `steer()` lands after the current turn's tools and before the next request; `followUp()` waits until the agent would otherwise stop. Each queue drains one-at-a-time or all at once.

![Two queues, three steering poll points, and follow-up](images/ac_queues.svg)

Two queues, three steering poll points, and follow-up

### Key points

- Both default to `one-at-a-time`: each poll takes one message and leaves the rest for later turns, so a burst of nudges doesn't arrive at once.
- Steering is polled at three points: run start, after `turn_end`, and after `prepareNextTurn` (only if the previous poll was empty).
- `continue()` with an assistant tail consumes steering first, then follow-ups, and throws if both are empty.

### How it works

1. `steer(m)` / `followUp(m)` just `enqueue`; they never interrupt the in-flight stream or tool.
2. The loop pulls through the `getSteeringMessages` / `getFollowUpMessages` hooks, which `Agent` implements with two private `PendingMessageQueue`s.
3. Drained messages enter the context as user messages with `message_start/end`, then a new request starts.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/agent/src/agent.ts L149](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent.ts#L149) | `PendingMessageQueue` | one-at-a-time \| all |
| [packages/agent/src/agent.ts L308](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent.ts#L308) | `steer()` | nudge mid-run |
| [packages/agent/src/agent.ts L313](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/agent.ts#L313) | `followUp()` | after it stops |
| [packages/agent/src/types.ts L55](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L55) | `QueueMode` | queue mode |

*10 pi-agent-core*

## StreamFn and the proxy

> **Takeaway** The agent never depends on a provider directly: it only calls a `StreamFn`. Pass `models.streamSimple`, or use `streamProxy` to forward requests to your own server — the client rebuilds the partial from SSE events and gets the same `AssistantMessageEventStream` as a direct call.

![How the StreamFn is resolved, and the streamProxy round trip](images/ac_proxy.svg)

How the StreamFn is resolved, and the streamProxy round trip

### Key points

- Resolution: `AgentOptions.streamFn` → the global default from `setDefaultStreamFn()` → otherwise throw “No default stream function configured”.
- Breaking in 1.1.0: `streamProxy` and every `StreamFn` must return `AssistantMessageEventStream` (so `durationMs` is timed uniformly).
- The proxy serializes only 11 serializable options; server events omit the partial to save bandwidth.

### How it works

1. `streamProxy(model, ctx, { proxyUrl, authToken })` POSTs to `{proxyUrl}/api/stream`.
2. Read SSE `data:` lines; `processProxyEvent()` applies each event to the local partial and pushes it.
3. HTTP errors, EOF without a terminal event, and aborts are all encoded as error events — never thrown.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/agent/src/proxy.ts L108](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/proxy.ts#L108) | `streamProxy()` | the proxy StreamFn |
| [packages/agent/src/proxy.ts L261](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/proxy.ts#L261) | `processProxyEvent()` | rebuild the partial client-side |
| [packages/agent/src/proxy.ts L91](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/proxy.ts#L91) | `buildProxyRequestOptions()` | serializable options |
| [packages/agent/src/stream-fn.ts L15](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/stream-fn.ts#L15) | `getDefaultStreamFn()` | throws when unset |
| [packages/agent/src/types.ts L33](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L33) | `StreamFn` | the never-throw contract |

*11 pi-agent-core*

## Data types

> **Takeaway** `AgentMessage` is the union of pi-ai `Message` and the declaration-mergeable `CustomAgentMessages`: hosts can put their own message kinds (artifacts, notifications) into the session, as long as `convertToLlm` knows how to turn them into LLM messages.

![Core types and how they relate](images/ac_types.svg)

Core types and how they relate

### Key points

- `AgentState.tools` and `messages` copy on assignment; `pendingToolCalls` is replaced with a new `Set` each time so UIs can compare by reference.
- `AgentTool` extends pi-ai `Tool` with `label`, `execute()`, optional `prepareArguments()` and `executionMode`.
- `AfterToolCallResult` merges field by field: replacing `content` without `structuredContent` drops the old `structuredContent`, so the two never disagree.

### How it works

1. Extend messages: `declare module "@earendil-works/pi-agent-core" { interface CustomAgentMessages { … } }`.
2. Tools return `AgentToolResult<T>`: `content` for the model, `details` for UI / logs.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/agent/src/types.ts L382](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L382) | `AgentState` | public state |
| [packages/agent/src/types.ts L365](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L365) | `CustomAgentMessages` | declaration-merge extension point |
| [packages/agent/src/types.ts L478](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L478) | `AgentTool` | tool definition |
| [packages/agent/src/types.ts L424](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L424) | `AgentToolResult` | content + details |
| [packages/agent/src/types.ts L449](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L449) | `AgentToolCallOutcome` | with durationMs |
| [packages/agent/src/types.ts L66](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L66) | `BeforeToolCallResult` | block / terminate |

*12 pi-agent-core*

## Extension points

**`streamFn`** Swap the model call: direct, proxy, record/replay, test stubs.

**`convertToLlm · transformContext`** Custom messages → LLM messages; compaction, pruning, context injection.

**`beforeToolCall · afterToolCall`** Approval, blocking, rewriting results, terminating.

**`prepareRequest · prepareNextTurn · finishTurn`** Change model / tools / options per turn and decide whether to continue.

**`getApiKey`** Fetch credentials per request (short-lived OAuth tokens).

**`CustomAgentMessages`** Declaration merging adds message kinds to the session.

**`AgentTool.prepareArguments · executionMode`** Repair model-supplied args; force sequential execution.

**`subscribe()`** In-order awaited listeners that receive the run's AbortSignal.

*13 pi-agent-core*

## Tests

> **Takeaway** Four test files cover the loop (hook order, queues, parallel tools, truncation), the Agent lifecycle, end-to-end runs and the proxy stream.

| Test file | cases |
| --- | --- |
| [packages/agent/test/agent-loop.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/test/agent-loop.test.ts) | 38 |
| [packages/agent/test/agent.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/test/agent.test.ts) | 35 |
| [packages/agent/test/e2e.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/test/e2e.test.ts) | 10 |
| [packages/agent/test/proxy.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/test/proxy.test.ts) | 4 |
| [packages/agent/test/agent-tool-typebox.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/test/agent-tool-typebox.test.ts) | 1 |

Cases = occurrences of `it(` / `test(` in the source (static count; tests were not run).

*14 pi-agent-core*

## Cross-links

### [pi-ai](https://pi-analysis-apv.pages.dev/blog/pi-ai/)

streams and models come from pi-ai: the full chain behind a StreamFn

Done

### [coding-agent](https://pi-analysis-apv.pages.dev/blog/coding-agent/)

how AgentSession assembles a coding agent from Agent

Done

## Also see

- [▶ Package slides (10)](https://pi-analysis-apv.pages.dev/code/v1.10.0/packages/agent-core/slides.html)
- [GitHub · packages/agent · v1.10.0](https://github.com/earendil-works/pi/tree/v1.10.0/packages/agent)
