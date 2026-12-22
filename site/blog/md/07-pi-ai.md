# pi-ai

统一的 LLM API：模型目录、认证、44 个 provider 模块、事件流。

| | |
| --- | --- |
| 图 | 9 |
| 阅读 | 约 5 分钟 / 11 min |
| 交互版 | [打开](https://pi-analysis-apv.pages.dev/code/v1.10.0/packages/pi-ai/index.html) |
| 长文版 | [打开](https://pi-analysis-apv.pages.dev/blog/pi-ai/) |
| 版本 | Pi v1.10.0 (`23b38e6`) |

| | |
| --- | --- |
| 版本 | 1.10.0 |
| 源文件 | 227 |
| 源码行 | 31,271 |
| 测试文件 | 207 |
| 测试用例 | 2,061 |
| 导出路径 | 12 |

**依赖** [schema](https://pi-analysis-apv.pages.dev/blog/schema/) [telemetry](https://pi-analysis-apv.pages.dev/blog/telemetry/) **被依赖** [agent-core](https://pi-analysis-apv.pages.dev/blog/agent-core/) [coding-agent](https://pi-analysis-apv.pages.dev/blog/coding-agent/) [durable](https://pi-analysis-apv.pages.dev/blog/durable/) [p4](https://pi-analysis-apv.pages.dev/blog/p4/)

> **这个包是什么** `pi-ai` 把 provider 统一成一个 `Models` 集合与一种事件流：`providers/all.ts` 引入 44 个工厂，`builtinProviders()` 注册 43 个，`googleAiUltraProvider` 单独导出。`KnownApi` 有 11 种对话 API。失败编码成流里的 `error` 事件，而不是异常。

依赖 `pi-telemetry` 和 `pi-schema`。被 `pi-agent-core`、`pi-coding-agent` 和 `pi-durable` 使用。

*01 pi-ai*

## 入口与打包

> **一句话结论** 导入路径决定打包体积：根入口只给核心类型与工厂；`/providers/<id>` 只带一个 provider 的目录，SDK 首次请求时才加载；`/providers/all` 带全部目录但 SDK 依旧懒加载；`/api/<id>` 会立即加载 SDK。

![导入路径、得到的内容与加载成本](images/ai_entry.svg)

导入路径、得到的内容与加载成本

### 要点

- 每个 API 都有一个 `*.lazy.ts`：`lazyApi(() => import("./x.ts"))`，provider 只引用这个包装。
- `/compat` 保留旧的全局 API（`stream`、`complete`、`getModel`），已弃用。
- `bin: pi-ai` 提供 CLI（OAuth 登录、模型列表）。

### 工作原理

1. 应用导入 `builtinModels()` 或若干 `xxxProvider()`。
2. `createProvider({ api: anthropicMessagesApi() })` 只保存懒包装。
3. 第一次 `stream` 时 `import()` 实现模块（及其 SDK），之后由模块缓存去重。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/ai/package.json L13](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/package.json#L13) | `exports` | 9 个导出路径 |
| [packages/ai/src/api/lazy.ts L105](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/api/lazy.ts#L105) | `lazyApi()` | 懒加载 API 模块 |
| [packages/ai/src/api/anthropic-messages.lazy.ts L3](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/api/anthropic-messages.lazy.ts#L3) | `anthropicMessagesApi` | 懒包装示例 |
| [packages/ai/src/providers/all.ts L141](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/providers/all.ts#L141) | `builtinProviders()` | 全部内置 provider |
| [packages/ai/src/providers/all.ts L190](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/providers/all.ts#L190) | `builtinModels()` | 一行得到完整集合 |

*02 pi-ai*

## Models 与 Provider

> **一句话结论** `Models` 是 provider 的集合，也是所有调用的门面：查模型同步完成，凭据存在 `CredentialStore`，动态目录通过 `refresh()` 先发布缓存、再联网更新。`createProvider()` 把一个或多个 API 实现、图像与分类器能力组装成 `Provider`。

![ModelsImpl、Provider 与目录刷新](images/ai_registry.svg)

ModelsImpl、Provider 与目录刷新

### 要点

- 一个 provider 可以按 `model.api` 分派到多个 API（如 Fireworks 同时用 OpenAI 与 Anthropic 兼容 API）。
- 缺少对应 API 时 `dispatch()` 返回一个以 error 结束的流，而不是抛出。
- `getModels()` 只返回对话模型；图像与分类器模型通过 `getAllModels()` 查到。

### 工作原理

1. `createModels({ providers })` 构造 `ModelsImpl`，以 id 为键注册 provider。
2. `refresh()` 对每个有 `fetchModels` 的 provider 调用 `refreshModels(ctx)`。
3. 动态模型按 (type, id) 覆盖基线目录，`getModels()` 始终同步返回合并结果。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/ai/src/models.ts L266](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/models.ts#L266) | `Models` | 集合接口 |
| [packages/ai/src/models.ts L408](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/models.ts#L408) | `ModelsImpl` | 实现 |
| [packages/ai/src/models.ts L158](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/models.ts#L158) | `Provider` | provider 接口 |
| [packages/ai/src/models.ts L1108](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/models.ts#L1108) | `createProvider()` | 组装 provider |
| [packages/ai/src/models.ts L1059](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/models.ts#L1059) | `createModels()` | 构造集合 |

*03 pi-ai*

## 公共 API

> **一句话结论** 12 个导出路径。根入口 `src/index.ts` 有 39 条 export 语句；其中最常用的是 。

| 导入路径 | 目标 | 说明 |
| --- | --- | --- |
| `@earendil-works/pi-ai` | `./dist/index.js` | 核心：类型、`Type`、`createModels`、`createProvider`、事件流、工具函数 |
| `@earendil-works/pi-ai/models` | `./dist/models.js` | 只有 Models 运行时 |
| `@earendil-works/pi-ai/session-resources` | `./dist/session-resources.js` | 会话级资源 |
| `@earendil-works/pi-ai/compat` | `./dist/compat.js` | 旧全局 API（已弃用） |
| `@earendil-works/pi-ai/providers/*` | `./dist/providers/*.js` | 每个 provider 一个文件；`all` = 全部 |
| `@earendil-works/pi-ai/api/*` | `./dist/api/*.js` | 直接使用某个 API 实现（立即加载 SDK） |
| `@earendil-works/pi-ai/utils/*` | `./dist/utils/*.js` | event-stream、validation、overflow 等 |
| `@earendil-works/pi-ai/oauth` | `./dist/oauth.js` | OAuth 登录辅助 |
| `@earendil-works/pi-ai/bedrock-provider` | `./dist/bedrock-provider.js` | Amazon Bedrock（单独入口，依赖 AWS SDK） |
| `@earendil-works/pi-ai/bun-oauth` | `./dist/bun-oauth.js` | Bun 运行时的 OAuth 辅助 |
| `@earendil-works/pi-ai/lazy-bedrock-provider` | `./dist/lazy-bedrock-provider.js` | Bedrock 的懒加载入口 |
| `@earendil-works/pi-ai/lazy-oauth` | `./dist/lazy-oauth.js` | OAuth 的懒加载入口 |

[package.json · exports L13](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/package.json#L13)

*04 pi-ai*

## 一次 streamSimple 调用

> **一句话结论** `models.streamSimple()` 同步返回一个外层流，真正的工作（找 provider、解析认证、加载 API 模块、发请求）在它背后异步进行；任何一步失败都会变成外层流的最后一个 `error` 事件。

![外层流同步返回，setup 在背后异步完成](images/ai_pipeline.svg)

外层流同步返回，setup 在背后异步完成

### 要点

- 认证解析顺序：调用方的 `apiKey` 覆盖 → 已存凭据（OAuth 会先刷新）→ 环境变量。
- `auth.baseUrl` 会覆盖模型的 `baseUrl`（如企业网关）；`transformHeaders` 最后执行。
- `forwardStream()` 把内层事件逐个转发，最后用内层的 `result()` 结束外层流。

### 工作原理

1. `normalizeContext(context)` 同步生成 `TranscriptContext`。
2. `lazyStream(model, setup)` 立即返回外层 `AssistantMessageEventStream`。
3. `setup()`：`requireChatProvider` → `applyAuth` → `provider.streamSimple` → `dispatch` → `lazyApi` 导入 → `api.streamSimple`。
4. 成功则转发；失败则 push 一个 `{ type: "error" }` 并 `end(message)`。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/ai/src/models.ts L344](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/models.ts#L344) | `ModelsImpl.streamSimple` | 门面方法 |
| [packages/ai/src/models.ts L884](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/models.ts#L884) | `applyAuth()` | 认证、headers、baseUrl |
| [packages/ai/src/auth/resolve.ts L33](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/auth/resolve.ts#L33) | `resolveProviderAuth()` | 凭据优先级 |
| [packages/ai/src/api/lazy.ts L65](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/api/lazy.ts#L65) | `lazyStream()` | 外层流 + 异步 setup |
| [packages/ai/src/api/lazy.ts L42](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/api/lazy.ts#L42) | `forwardStream()` | 转发并结束 |
| [packages/ai/src/utils/transcript.ts L30](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/utils/transcript.ts#L30) | `normalizeContext()` | 规范化上下文 |

*05 pi-ai*

## Provider 抽象

> **一句话结论** pi-ai 把 **Provider**（身份、认证、模型目录）与 **API**（线协议）分开：44 个 provider 工厂复用 11 种对话 API。

本节沿用第一版的图（原位于总览页），已按 v1.10.0 重新核对。

![Provider → API 实现 → 统一事件流](images/providers.svg)

Provider → API 实现 → 统一事件流

### 要点

- 每个 provider 一个文件，用 `createProvider()` 创建，并在 `providers/all.ts` 中汇总。
- API 实现位于 `api/`，经 `*.lazy.ts` 中的 `lazyApi()` 包装：模块在第一次流式调用时才 import。
- `KnownApi` 列出 11 种对话 API，其中包括 `google-interactions` 与 `pi-messages`。
- 例：groq、deepseek 走 `openai-completions`；xai 走 `openai-responses`；openrouter 和 github-copilot 同时使用多种 API。

### 工作原理

1. 每个 API 导出 `stream` 与 `streamSimple`，返回 `AssistantMessageEventStream`。
2. 事件共 12 种：`start`、`text_*`、`thinking_*`、`toolcall_*`（各 start / delta / end）、`done`、`error`。
3. `StreamFn` 约定不抛异常：认证、模块加载或请求失败都编码为流中的 `error` 事件（见 `lazyStream()`）。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/ai/src/models.ts L1108](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/models.ts#L1108) | `createProvider()` | provider 工厂 |
| [packages/ai/src/providers/all.ts L4](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/providers/all.ts#L4) | `providers/all.ts` | 44 个 provider 工厂 |
| [packages/ai/src/api/anthropic-messages.ts L1104](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/api/anthropic-messages.ts#L1104) | `streamSimple` | 一个 API 实现示例 |
| [packages/ai/src/types.ts L67](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/types.ts#L67) | `KnownApi` | 11 种对话 API |
| [packages/ai/src/utils/event-stream.ts L97](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/utils/event-stream.ts#L97) | `AssistantMessageEventStream` | 统一事件流 |
| [packages/agent/src/types.ts L20](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L20) | `StreamFn` | 不抛异常的约定 |

*06 pi-ai*

## 事件语法与 EventStream

> **一句话结论** 每个响应都是 `start → (内容块的 start/delta*/end)* → done | error`，每个事件都带当前 partial。`EventStream` 是一个极小的推拉队列：生产者 `push`，消费者 `for await`，`result()` 在终止事件时 resolve。

![AssistantMessageEvent 语法与 EventStream 内部](images/ai_events.svg)

AssistantMessageEvent 语法与 EventStream 内部

### 要点

- 7 种 `StopReason`：`pending` 只出现在 partial 上；`deferred` 表示异步任务，之后用 `streamDeferred(handle)` 取结果。
- 1.1.0：`AssistantMessageEventStream` 自动为最终消息写入 `durationMs`（单调时钟，从流创建开始计时）。
- 终止后 `push` 被忽略——迟到的事件不会污染已完成的消息。

### 工作原理

1. API 实现创建 `AssistantMessageEventStream`，边解析 SSE 边 `push`。
2. 有等待中的消费者就直接交付，否则进入 FIFO 队列。
3. `done` / `error` 时 `isComplete` 为真，`result()` 得到最终 `AssistantMessage`。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/ai/src/types.ts L860](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/types.ts#L860) | `AssistantMessageEvent` | 12 种事件 |
| [packages/ai/src/types.ts L521](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/types.ts#L521) | `StopReason` | 7 种停止原因 |
| [packages/ai/src/utils/event-stream.ts L26](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/utils/event-stream.ts#L26) | `EventStream` | 推拉队列 |
| [packages/ai/src/utils/event-stream.ts L97](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/utils/event-stream.ts#L97) | `AssistantMessageEventStream` | durationMs 计时 |

*07 pi-ai*

## 跨模型消息转换

> **一句话结论** 每次请求前，`transformMessages()` 把任意 provider 产生的历史改写成目标模型能接受的形式：降级图像、处理 thinking 签名、规范化工具调用 id、跳过失败消息、补齐孤立的工具结果。这就是会话中途换模型仍然可行的原因。

![transformMessages 的六条规则](images/ai_convert.svg)

transformMessages 的六条规则

### 要点

- thinking 签名只在同一模型之间有效；跨模型时 thinking 转成普通文本，redacted thinking 直接丢弃。
- 工具调用 id 的映射同时应用到对应的 toolResult，保证配对关系不被破坏。
- 没有结果的工具调用会得到合成的 `isError` 结果——多数 API 要求每个调用都有结果。

### 工作原理

1. 各 API 的 `convertMessages()` 先调用 `transformMessages(messages, model, normalizeToolCallId)`。
2. 然后才把统一消息映射成该 API 的请求格式。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/ai/src/api/transform-messages.ts L91](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/api/transform-messages.ts#L91) | `transformMessages()` | 跨模型转换 |
| [packages/ai/src/utils/transcript.ts L150](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/utils/transcript.ts#L150) | `getToolStateChanges()` | 工具声明的增删 |
| [packages/ai/src/utils/validation.ts L54](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/utils/validation.ts#L54) | `validateToolArguments()` | TypeBox 参数校验 |

*08 pi-ai*

## 一个 API 实现：anthropic-messages

> **一句话结论** 一个 API 实现的全部工作就是：把 SSE 事件翻译成统一事件，维护内容块的 partial，最后映射停止原因并计算成本。`streamSimple` 额外负责把统一的 `reasoning` 等级换算成该 API 的 thinking 参数。

![Anthropic SSE → 统一事件、停止原因与 thinking 配置](images/ai_anthropic.svg)

Anthropic SSE → 统一事件、停止原因与 thinking 配置

### 要点

- 工具参数用 `parseStreamingJson` 增量解析，UI 可以在参数流式到达时就显示。
- `refusal` 与 `sensitive` 被映射为 `error`，`pause_turn` 视为正常 `stop`。
- 请求经过 `retryProviderRequest`，并提供 `onPayload` / `onResponse` 钩子用于调试与改写。

### 工作原理

1. `message_start` → `start`；每个 `content_block_start` → `*_start`；delta → `*_delta`；stop → `*_end`。
2. `message_delta` 带 `stop_reason` 与 usage；结束时 `calculateCost()` 并 push `done`。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/ai/src/api/anthropic-messages.ts L704](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/api/anthropic-messages.ts#L704) | `stream` | SSE → 事件 |
| [packages/ai/src/api/anthropic-messages.ts L1104](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/api/anthropic-messages.ts#L1104) | `streamSimple` | thinking 配置 |
| [packages/ai/src/api/anthropic-messages.ts L1862](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/api/anthropic-messages.ts#L1862) | `mapStopReason()` | 停止原因映射 |
| [packages/ai/src/utils/provider-retry.ts L115](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/utils/provider-retry.ts#L115) | `retryProviderRequest()` | 重试 |

*09 pi-ai*

## 思考等级、预算与成本

> **一句话结论** 统一的思考等级 `off … max` 按模型裁剪；token 型 API 用默认预算表换算，并保证 `maxTokens` 留出至少 1024 个回答 token、不超过上下文窗口。每次响应的 `Usage` 都按模型目录价格（含分层与 1h 缓存写入）计算美元成本。

![思考等级、maxTokens 推导与成本公式](images/ai_budget.svg)

思考等级、maxTokens 推导与成本公式

### 要点

- `xhigh` 与 `max` 只有在模型的 `thinkingLevelMap` 明确声明时才可用；`null` 表示该等级被禁用。
- 分层定价：输入 token（含缓存）超过某层阈值时整次请求按该层计价。
- `isContextOverflow()` 识别各家的“上下文过长”错误，coding-agent 据此压缩后重试。

### 工作原理

1. `clampThinkingLevel(model, level)` 找到最近的受支持等级。
2. `adjustMaxTokensForThinking` + `clampMaxTokensToContext` 计算最终 `maxTokens` 与思考预算。
3. 响应结束时 `calculateCost(model, usage)` 填充 `usage.cost`。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/ai/src/models.ts L1289](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/models.ts#L1289) | `calculateCost()` | 成本计算 |
| [packages/ai/src/models.ts L1318](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/models.ts#L1318) | `getSupportedThinkingLevels()` | 可用思考等级 |
| [packages/ai/src/api/simple-options.ts L85](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/api/simple-options.ts#L85) | `DEFAULT_THINKING_BUDGETS` | 默认预算表 |
| [packages/ai/src/api/simple-options.ts L26](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/api/simple-options.ts#L26) | `clampMaxTokensToContext()` | 不超过上下文窗口 |
| [packages/ai/src/types.ts L485](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/types.ts#L485) | `Usage` | token 与成本 |
| [packages/ai/src/utils/overflow.ts L147](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/utils/overflow.ts#L147) | `isContextOverflow()` | 上下文溢出识别 |

*10 pi-ai*

## 图像与分类器

> **一句话结论** 除对话流之外，`Models` 还有两种一次性 API：`generateImages()` 与 `classify()`。它们返回 Promise 但从不 reject——失败同样编码为结果里的 `stopReason: "error"`。

![generateImages() 与 classify()](images/ai_oneshot.svg)

generateImages() 与 classify()

### 要点

- 分类器 API 有 4 种；1.1.0 新增 `openai-decisions`，以及 `ClassifierContext.images`。
- 问题有三种：`choice`（带概率分布）、`score`、`bool`，每个答案都带置信度或概率。

### 工作原理

1. `createProvider({ images, classifiers })` 按 API 名注册实现。
2. `models.classify(model, context)` 走与流相同的认证路径，然后调用 provider。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/ai/src/types.ts L734](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/types.ts#L734) | `ClassifierContext` | state · images · questions |
| [packages/ai/src/types.ts L765](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/types.ts#L765) | `ClassifierResult` | answers · usage |
| [packages/ai/src/types.ts L702](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/types.ts#L702) | `AssistantImages` | 图像结果 |
| [packages/ai/src/api/openai-decisions.ts L161](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/api/openai-decisions.ts#L161) | `openai-decisions` | 1.1.0 新增 |

*11 pi-ai*

## 扩展点

**`createProvider()`** 注册自定义 provider：任意 baseUrl、自己的目录与认证。

**`ProviderStreams`** 实现 `stream` / `streamSimple` 即可接入一种新的线协议。

**`Model.compat`** 为 OpenAI / Anthropic 兼容服务声明差异（字段名、能力开关）。

**`ApiKeyAuth · OAuth auth`** 自定义登录与凭据解析；`CredentialStore` 可替换为持久化存储。

**`ModelsStore`** 持久化动态目录，启动时先发布缓存。

**`onPayload · onResponse · transformHeaders`** 在发送前检查或改写请求与响应。

*12 pi-ai*

## 测试

> **一句话结论** 测试以 provider 为单位组织：每个 API 实现都有流式、工具调用、停止原因与错误路径的测试，另有跨 provider 交接与成本计算测试。

| 测试文件 | 用例 |
| --- | --- |
| [packages/ai/test/stream.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/test/stream.test.ts) | 194 |
| [packages/ai/test/empty.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/test/empty.test.ts) | 108 |
| [packages/ai/test/unicode-surrogate.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/test/unicode-surrogate.test.ts) | 81 |
| [packages/ai/test/openai-completions-tool-choice.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/test/openai-completions-tool-choice.test.ts) | 49 |
| [packages/ai/test/models-runtime.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/test/models-runtime.test.ts) | 46 |
| [packages/ai/test/abort.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/test/abort.test.ts) | 41 |
| [packages/ai/test/openai-codex-stream.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/test/openai-codex-stream.test.ts) | 39 |
| [packages/ai/test/retry.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/test/retry.test.ts) | 36 |
| [packages/ai/test/image-tool-result.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/test/image-tool-result.test.ts) | 34 |
| [packages/ai/test/context-overflow.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/test/context-overflow.test.ts) | 33 |
| [packages/ai/test/total-tokens.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/test/total-tokens.test.ts) | 32 |
| [packages/ai/test/providers.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/test/providers.test.ts) | 31 |
| [packages/ai/test/streaming-json.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/test/streaming-json.test.ts) | 31 |
| [packages/ai/test/supports-xhigh.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/test/supports-xhigh.test.ts) | 29 |
| [packages/ai/test/tool-call-without-result.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/test/tool-call-without-result.test.ts) | 27 |
| [packages/ai/test/overflow.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/test/overflow.test.ts) | 25 |
| [packages/ai/test/bedrock-thinking-payload.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/test/bedrock-thinking-payload.test.ts) | 24 |
| [packages/ai/test/faux-provider.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/test/faux-provider.test.ts) | 24 |
| [packages/ai/test/tokens.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/test/tokens.test.ts) | 24 |
| [packages/ai/test/openai-completions-prompt-cache.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/test/openai-completions-prompt-cache.test.ts) | 22 |

另有 187 个测试文件未列出（共 207 个，2061 个用例）。

用例数 = 源码中 `it(` / `test(` 的出现次数（静态统计，不运行测试）。

*13 pi-ai*

## 交叉链接

### [agent-core](https://pi-analysis-apv.pages.dev/blog/agent-core/)

StreamFn 的使用方：Agent 循环如何消费这些事件

已完成

### [telemetry](https://pi-analysis-apv.pages.dev/blog/telemetry/)

pi-ai 唯一的运行时依赖

已完成

### [coding-agent](https://pi-analysis-apv.pages.dev/blog/coding-agent/)

ModelRuntime、模型选择与 /login

已完成

## 延伸

- [▶ 本包演示（10 页）](https://pi-analysis-apv.pages.dev/code/v1.10.0/packages/pi-ai/slides.html)
- [GitHub · packages/ai · v1.10.0](https://github.com/earendil-works/pi/tree/v1.10.0/packages/ai)

---

# English

Unified LLM API with automatic model discovery and provider configuration.

*9 diagrams · 11 min · [Interactive](https://pi-analysis-apv.pages.dev/code/v1.10.0/packages/pi-ai/index.html) · [Blog](https://pi-analysis-apv.pages.dev/blog/pi-ai/)*

| | |
| --- | --- |
| version | 1.10.0 |
| src files | 227 |
| src LOC | 31,271 |
| test files | 207 |
| test cases | 2,061 |
| export paths | 12 |

**Depends on** [schema](https://pi-analysis-apv.pages.dev/blog/schema/) [telemetry](https://pi-analysis-apv.pages.dev/blog/telemetry/) **Used by** [agent-core](https://pi-analysis-apv.pages.dev/blog/agent-core/) [coding-agent](https://pi-analysis-apv.pages.dev/blog/coding-agent/) [durable](https://pi-analysis-apv.pages.dev/blog/durable/) [p4](https://pi-analysis-apv.pages.dev/blog/p4/)

> **What this package is** `pi-ai` unifies providers behind one `Models` collection and one event stream: `providers/all.ts` imports 44 factories, `builtinProviders()` registers 43, and `googleAiUltraProvider` is exported on its own. `KnownApi` lists 11 chat APIs. Failures are an `error` event in the stream, not an exception.

Depends on `pi-telemetry` and `pi-schema`. Used by `pi-agent-core`, `pi-coding-agent` and `pi-durable`.

*01 pi-ai*

## Entry points and bundling

> **Takeaway** The import path decides bundle size: the root entry gives core types and factories; `/providers/<id>` brings one provider's catalog and loads its SDK on first request; `/providers/all` bundles every catalog but SDKs stay lazy; `/api/<id>` loads the SDK eagerly.

![Import paths, what you get, and what it costs to load](images/ai_entry.svg)

Import paths, what you get, and what it costs to load

### Key points

- Every API has a `*.lazy.ts`: `lazyApi(() => import("./x.ts"))`; providers only reference that wrapper.
- `/compat` keeps the old global API (`stream`, `complete`, `getModel`) and is deprecated.
- `bin: pi-ai` ships a CLI (OAuth login, model listing).

### How it works

1. The app imports `builtinModels()` or a few `xxxProvider()` factories.
2. `createProvider({ api: anthropicMessagesApi() })` stores only the lazy wrapper.
3. The first `stream` call `import()`s the implementation (and its SDK); the module cache dedupes later loads.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/ai/package.json L13](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/package.json#L13) | `exports` | nine export paths |
| [packages/ai/src/api/lazy.ts L105](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/api/lazy.ts#L105) | `lazyApi()` | lazily loads an API module |
| [packages/ai/src/api/anthropic-messages.lazy.ts L3](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/api/anthropic-messages.lazy.ts#L3) | `anthropicMessagesApi` | an example lazy wrapper |
| [packages/ai/src/providers/all.ts L141](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/providers/all.ts#L141) | `builtinProviders()` | all built-in providers |
| [packages/ai/src/providers/all.ts L190](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/providers/all.ts#L190) | `builtinModels()` | the whole collection in one call |

*02 pi-ai*

## Models and providers

> **Takeaway** `Models` is a collection of providers and the facade for every call: model lookup is synchronous, credentials live in a `CredentialStore`, and dynamic catalogs `refresh()` by publishing the cache first and then updating from the network. `createProvider()` assembles one or more API implementations plus image and classifier capabilities into a `Provider`.

![ModelsImpl, Provider, and catalog refresh](images/ai_registry.svg)

ModelsImpl, Provider, and catalog refresh

### Key points

- One provider can dispatch to several APIs by `model.api` (e.g. Fireworks uses both OpenAI- and Anthropic-compatible APIs).
- With no matching API, `dispatch()` returns a stream that ends in error instead of throwing.
- `getModels()` returns chat models only; image and classifier models are found via `getAllModels()`.

### How it works

1. `createModels({ providers })` builds a `ModelsImpl` keyed by provider id.
2. `refresh()` calls `refreshModels(ctx)` on every provider with `fetchModels`.
3. Dynamic models override baseline entries by (type, id); `getModels()` always returns the merge synchronously.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/ai/src/models.ts L266](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/models.ts#L266) | `Models` | the collection interface |
| [packages/ai/src/models.ts L408](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/models.ts#L408) | `ModelsImpl` | the implementation |
| [packages/ai/src/models.ts L158](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/models.ts#L158) | `Provider` | the provider interface |
| [packages/ai/src/models.ts L1108](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/models.ts#L1108) | `createProvider()` | assembles a provider |
| [packages/ai/src/models.ts L1059](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/models.ts#L1059) | `createModels()` | builds the collection |

*03 pi-ai*

## Public API

> **Takeaway** 12 export paths. The root entry `src/index.ts` has 39 export statements; the most used are .

| Import path | Target | Notes |
| --- | --- | --- |
| `@earendil-works/pi-ai` | `./dist/index.js` | core: types, `Type`, `createModels`, `createProvider`, event streams, helpers |
| `@earendil-works/pi-ai/models` | `./dist/models.js` | Models runtime only |
| `@earendil-works/pi-ai/session-resources` | `./dist/session-resources.js` | session-scoped resources |
| `@earendil-works/pi-ai/compat` | `./dist/compat.js` | old global API (deprecated) |
| `@earendil-works/pi-ai/providers/*` | `./dist/providers/*.js` | one file per provider; `all` = everything |
| `@earendil-works/pi-ai/api/*` | `./dist/api/*.js` | one API implementation directly (eager SDK) |
| `@earendil-works/pi-ai/utils/*` | `./dist/utils/*.js` | event-stream, validation, overflow … |
| `@earendil-works/pi-ai/oauth` | `./dist/oauth.js` | OAuth login helpers |
| `@earendil-works/pi-ai/bedrock-provider` | `./dist/bedrock-provider.js` | Amazon Bedrock (separate entry, AWS SDK) |
| `@earendil-works/pi-ai/bun-oauth` | `./dist/bun-oauth.js` | OAuth helpers for Bun |
| `@earendil-works/pi-ai/lazy-bedrock-provider` | `./dist/lazy-bedrock-provider.js` | lazy Bedrock entry |
| `@earendil-works/pi-ai/lazy-oauth` | `./dist/lazy-oauth.js` | lazy OAuth entry |

[package.json · exports L13](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/package.json#L13)

*04 pi-ai*

## One streamSimple call

> **Takeaway** `models.streamSimple()` returns an outer stream synchronously while the real work (find the provider, resolve auth, load the API module, send the request) happens behind it; a failure at any step becomes the outer stream's final `error` event.

![The outer stream returns now; setup completes behind it](images/ai_pipeline.svg)

The outer stream returns now; setup completes behind it

### Key points

- Auth resolution order: caller `apiKey` override → stored credential (OAuth refreshed first) → environment.
- `auth.baseUrl` overrides the model's `baseUrl` (e.g. enterprise gateways); `transformHeaders` runs last.
- `forwardStream()` forwards inner events one by one and ends the outer stream with the inner `result()`.

### How it works

1. `normalizeContext(context)` builds a `TranscriptContext` synchronously.
2. `lazyStream(model, setup)` immediately returns the outer `AssistantMessageEventStream`.
3. `setup()`: `requireChatProvider` → `applyAuth` → `provider.streamSimple` → `dispatch` → `lazyApi` import → `api.streamSimple`.
4. On success, forward; on failure, push `{ type: "error" }` and `end(message)`.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/ai/src/models.ts L344](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/models.ts#L344) | `ModelsImpl.streamSimple` | the facade method |
| [packages/ai/src/models.ts L884](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/models.ts#L884) | `applyAuth()` | auth, headers, baseUrl |
| [packages/ai/src/auth/resolve.ts L33](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/auth/resolve.ts#L33) | `resolveProviderAuth()` | credential precedence |
| [packages/ai/src/api/lazy.ts L65](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/api/lazy.ts#L65) | `lazyStream()` | outer stream + async setup |
| [packages/ai/src/api/lazy.ts L42](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/api/lazy.ts#L42) | `forwardStream()` | forward and end |
| [packages/ai/src/utils/transcript.ts L30](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/utils/transcript.ts#L30) | `normalizeContext()` | normalize the context |

*05 pi-ai*

## Provider abstraction

> **Takeaway** pi-ai separates a **Provider** (identity, auth, model catalog) from an **API** (wire protocol): 44 provider factories reuse 11 chat APIs.

This section keeps its first-edition diagram (formerly on the overview page), re-checked against v1.10.0.

![Provider → API implementation → normalized event stream](images/providers.svg)

Provider → API implementation → normalized event stream

### Key points

- One file per provider, created with `createProvider()` and collected in `providers/all.ts`.
- API implementations live in `api/`, wrapped by `lazyApi()` in `*.lazy.ts`: a module is imported on its first stream call.
- `KnownApi` lists 11 chat APIs, including `google-interactions` and `pi-messages`.
- e.g. groq and deepseek use `openai-completions`; xai uses `openai-responses`; openrouter and github-copilot use several APIs.

### How it works

1. Every API exports `stream` and `streamSimple`, returning an `AssistantMessageEventStream`.
2. There are 12 event types: `start`, `text_*`, `thinking_*`, `toolcall_*` (start / delta / end each), `done`, `error`.
3. The `StreamFn` contract forbids throwing: auth, module-load and request failures become an `error` event in the stream (see `lazyStream()`).

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/ai/src/models.ts L1108](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/models.ts#L1108) | `createProvider()` | provider factory |
| [packages/ai/src/providers/all.ts L4](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/providers/all.ts#L4) | `providers/all.ts` | the 44 provider factories |
| [packages/ai/src/api/anthropic-messages.ts L1104](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/api/anthropic-messages.ts#L1104) | `streamSimple` | an example API implementation |
| [packages/ai/src/types.ts L67](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/types.ts#L67) | `KnownApi` | the 11 chat APIs |
| [packages/ai/src/utils/event-stream.ts L97](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/utils/event-stream.ts#L97) | `AssistantMessageEventStream` | the normalized stream |
| [packages/agent/src/types.ts L20](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/src/types.ts#L20) | `StreamFn` | the no-throw contract |

*06 pi-ai*

## Event grammar and EventStream

> **Takeaway** Every response is `start → (block start / delta* / end)* → done | error`, and every event carries the current partial. `EventStream` is a tiny push/pull queue: producers `push`, consumers `for await`, and `result()` resolves on the terminal event.

![AssistantMessageEvent grammar and EventStream internals](images/ai_events.svg)

AssistantMessageEvent grammar and EventStream internals

### Key points

- Seven `StopReason`s: `pending` appears only on partials; `deferred` means an async job, fetched later with `streamDeferred(handle)`.
- 1.1.0: `AssistantMessageEventStream` stamps `durationMs` on the final message (monotonic clock from stream creation).
- After termination, `push` is ignored — late events cannot corrupt a finished message.

### How it works

1. API implementations create an `AssistantMessageEventStream` and `push` while parsing SSE.
2. If a consumer is waiting, hand off directly; otherwise enqueue FIFO.
3. On `done` / `error`, `isComplete` is true and `result()` yields the final `AssistantMessage`.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/ai/src/types.ts L860](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/types.ts#L860) | `AssistantMessageEvent` | 12 event types |
| [packages/ai/src/types.ts L521](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/types.ts#L521) | `StopReason` | seven stop reasons |
| [packages/ai/src/utils/event-stream.ts L26](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/utils/event-stream.ts#L26) | `EventStream` | the push/pull queue |
| [packages/ai/src/utils/event-stream.ts L97](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/utils/event-stream.ts#L97) | `AssistantMessageEventStream` | durationMs timing |

*07 pi-ai*

## Cross-model message transform

> **Takeaway** Before every request, `transformMessages()` rewrites history produced by any provider into something the target model accepts: downgrade images, handle thinking signatures, normalize tool-call ids, skip failed messages, fill in orphaned tool results. This is why switching models mid-session works.

![The six rules of transformMessages](images/ai_convert.svg)

The six rules of transformMessages

### Key points

- Thinking signatures are only valid on the same model; across models thinking becomes plain text and redacted thinking is dropped.
- The tool-call id map is applied to matching toolResults too, so pairs stay intact.
- Tool calls without a result get a synthesized `isError` result — most APIs require one per call.

### How it works

1. Each API's `convertMessages()` first calls `transformMessages(messages, model, normalizeToolCallId)`.
2. Only then are unified messages mapped to that API's request format.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/ai/src/api/transform-messages.ts L91](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/api/transform-messages.ts#L91) | `transformMessages()` | cross-model transform |
| [packages/ai/src/utils/transcript.ts L150](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/utils/transcript.ts#L150) | `getToolStateChanges()` | tool declaration diffs |
| [packages/ai/src/utils/validation.ts L54](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/utils/validation.ts#L54) | `validateToolArguments()` | TypeBox argument validation |

*08 pi-ai*

## One API implementation: anthropic-messages

> **Takeaway** An API implementation's whole job: translate SSE events into unified events, maintain content-block partials, then map the stop reason and compute cost. `streamSimple` additionally turns the unified `reasoning` level into this API's thinking parameters.

![Anthropic SSE → unified events, stop reasons and thinking](images/ai_anthropic.svg)

Anthropic SSE → unified events, stop reasons and thinking

### Key points

- Tool arguments are parsed incrementally with `parseStreamingJson`, so a UI can show them while they stream.
- `refusal` and `sensitive` map to `error`; `pause_turn` is treated as a normal `stop`.
- Requests go through `retryProviderRequest` and expose `onPayload` / `onResponse` hooks for debugging and rewriting.

### How it works

1. `message_start` → `start`; each `content_block_start` → `*_start`; deltas → `*_delta`; stop → `*_end`.
2. `message_delta` carries `stop_reason` and usage; at the end `calculateCost()` and push `done`.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/ai/src/api/anthropic-messages.ts L704](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/api/anthropic-messages.ts#L704) | `stream` | SSE → events |
| [packages/ai/src/api/anthropic-messages.ts L1104](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/api/anthropic-messages.ts#L1104) | `streamSimple` | thinking configuration |
| [packages/ai/src/api/anthropic-messages.ts L1862](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/api/anthropic-messages.ts#L1862) | `mapStopReason()` | stop-reason mapping |
| [packages/ai/src/utils/provider-retry.ts L115](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/utils/provider-retry.ts#L115) | `retryProviderRequest()` | retries |

*09 pi-ai*

## Thinking levels, budgets and cost

> **Takeaway** Unified thinking levels `off … max` are clamped per model; token-budget APIs convert them with a default budget table while keeping `maxTokens` at least 1024 answer tokens and within the context window. Every response's `Usage` is priced in USD from the catalog (tiers and 1h cache writes included).

![Thinking levels, maxTokens derivation and the cost formula](images/ai_budget.svg)

Thinking levels, maxTokens derivation and the cost formula

### Key points

- `xhigh` and `max` exist only if the model's `thinkingLevelMap` declares them; `null` disables a level.
- Tiered pricing: when input tokens (cache included) exceed a tier threshold, the whole request uses that tier.
- `isContextOverflow()` recognises each provider's context-overflow error; coding-agent compacts and retries on it.

### How it works

1. `clampThinkingLevel(model, level)` finds the nearest supported level.
2. `adjustMaxTokensForThinking` + `clampMaxTokensToContext` compute the final `maxTokens` and thinking budget.
3. At the end of a response `calculateCost(model, usage)` fills `usage.cost`.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/ai/src/models.ts L1289](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/models.ts#L1289) | `calculateCost()` | cost calculation |
| [packages/ai/src/models.ts L1318](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/models.ts#L1318) | `getSupportedThinkingLevels()` | available thinking levels |
| [packages/ai/src/api/simple-options.ts L85](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/api/simple-options.ts#L85) | `DEFAULT_THINKING_BUDGETS` | default budget table |
| [packages/ai/src/api/simple-options.ts L26](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/api/simple-options.ts#L26) | `clampMaxTokensToContext()` | stay within the context window |
| [packages/ai/src/types.ts L485](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/types.ts#L485) | `Usage` | tokens and cost |
| [packages/ai/src/utils/overflow.ts L147](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/utils/overflow.ts#L147) | `isContextOverflow()` | context-overflow detection |

*10 pi-ai*

## Images and classifiers

> **Takeaway** Beyond chat streams, `Models` has two one-shot APIs: `generateImages()` and `classify()`. They return Promises but never reject — failures are again encoded as `stopReason: "error"` in the result.

![generateImages() and classify()](images/ai_oneshot.svg)

generateImages() and classify()

### Key points

- There are four classifier APIs; 1.1.0 adds `openai-decisions` and `ClassifierContext.images`.
- Questions come in three kinds: `choice` (with a probability distribution), `score` and `bool`; each answer carries confidence or probability.

### How it works

1. `createProvider({ images, classifiers })` registers implementations by API name.
2. `models.classify(model, context)` follows the same auth path as streams, then calls the provider.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/ai/src/types.ts L734](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/types.ts#L734) | `ClassifierContext` | state · images · questions |
| [packages/ai/src/types.ts L765](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/types.ts#L765) | `ClassifierResult` | answers · usage |
| [packages/ai/src/types.ts L702](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/types.ts#L702) | `AssistantImages` | image results |
| [packages/ai/src/api/openai-decisions.ts L161](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/api/openai-decisions.ts#L161) | `openai-decisions` | new in 1.1.0 |

*11 pi-ai*

## Extension points

**`createProvider()`** Register a custom provider: any baseUrl, your own catalog and auth.

**`ProviderStreams`** Implement `stream` / `streamSimple` to add a new wire protocol.

**`Model.compat`** Declare quirks of OpenAI / Anthropic-compatible servers (field names, capability flags).

**`ApiKeyAuth · OAuth auth`** Custom login and credential resolution; swap `CredentialStore` for persistent storage.

**`ModelsStore`** Persist dynamic catalogs and publish the cache at start-up.

**`onPayload · onResponse · transformHeaders`** Inspect or rewrite requests and responses on the way.

*12 pi-ai*

## Tests

> **Takeaway** Tests are organised per provider: every API implementation has tests for streaming, tool calls, stop reasons and error paths, plus cross-provider handoff and cost tests.

| Test file | cases |
| --- | --- |
| [packages/ai/test/stream.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/test/stream.test.ts) | 194 |
| [packages/ai/test/empty.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/test/empty.test.ts) | 108 |
| [packages/ai/test/unicode-surrogate.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/test/unicode-surrogate.test.ts) | 81 |
| [packages/ai/test/openai-completions-tool-choice.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/test/openai-completions-tool-choice.test.ts) | 49 |
| [packages/ai/test/models-runtime.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/test/models-runtime.test.ts) | 46 |
| [packages/ai/test/abort.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/test/abort.test.ts) | 41 |
| [packages/ai/test/openai-codex-stream.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/test/openai-codex-stream.test.ts) | 39 |
| [packages/ai/test/retry.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/test/retry.test.ts) | 36 |
| [packages/ai/test/image-tool-result.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/test/image-tool-result.test.ts) | 34 |
| [packages/ai/test/context-overflow.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/test/context-overflow.test.ts) | 33 |
| [packages/ai/test/total-tokens.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/test/total-tokens.test.ts) | 32 |
| [packages/ai/test/providers.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/test/providers.test.ts) | 31 |
| [packages/ai/test/streaming-json.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/test/streaming-json.test.ts) | 31 |
| [packages/ai/test/supports-xhigh.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/test/supports-xhigh.test.ts) | 29 |
| [packages/ai/test/tool-call-without-result.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/test/tool-call-without-result.test.ts) | 27 |
| [packages/ai/test/overflow.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/test/overflow.test.ts) | 25 |
| [packages/ai/test/bedrock-thinking-payload.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/test/bedrock-thinking-payload.test.ts) | 24 |
| [packages/ai/test/faux-provider.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/test/faux-provider.test.ts) | 24 |
| [packages/ai/test/tokens.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/test/tokens.test.ts) | 24 |
| [packages/ai/test/openai-completions-prompt-cache.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/test/openai-completions-prompt-cache.test.ts) | 22 |

187 more test files not listed (207 files, 2061 cases in total).

Cases = occurrences of `it(` / `test(` in the source (static count; tests were not run).

*13 pi-ai*

## Cross-links

### [agent-core](https://pi-analysis-apv.pages.dev/blog/agent-core/)

the StreamFn consumer: how the agent loop consumes these events

Done

### [telemetry](https://pi-analysis-apv.pages.dev/blog/telemetry/)

pi-ai's only runtime dependency

Done

### [coding-agent](https://pi-analysis-apv.pages.dev/blog/coding-agent/)

ModelRuntime, model selection and /login

Done

## Also see

- [▶ Package slides (10)](https://pi-analysis-apv.pages.dev/code/v1.10.0/packages/pi-ai/slides.html)
- [GitHub · packages/ai · v1.10.0](https://github.com/earendil-works/pi/tree/v1.10.0/packages/ai)
