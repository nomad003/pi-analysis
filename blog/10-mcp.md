# mcp

独立的 Model Context Protocol 客户端。

| | |
| --- | --- |
| 图 | 8 |
| 阅读 | 约 6 分钟 / 14 min |
| 交互版 | [打开](https://pi-analysis-apv.pages.dev/code/v1.10.0/packages/mcp/index.html) |
| 长文版 | [打开](https://pi-analysis-apv.pages.dev/blog/mcp/) |
| 版本 | Pi v1.10.0 (`23b38e6`) |

| | |
| --- | --- |
| 版本 | 1.10.0 |
| 源文件 | 33 |
| 源码行 | 5,863 |
| 测试文件 | 18 |
| 测试用例 | 181 |
| 导出路径 | 4 |

**依赖** [schema](https://pi-analysis-apv.pages.dev/blog/schema/) **被依赖** [coding-agent](https://pi-analysis-apv.pages.dev/blog/coding-agent/) [p4](https://pi-analysis-apv.pages.dev/blog/p4/)

> **这个包是什么** `pi-mcp` 是一个独立、无依赖于其他 pi 包的 Model Context Protocol 客户端：`McpClient` 负责 initialize 握手、请求簿记（超时、进度、取消）和分页；两种传输——本地子进程的 stdio 与远程的 Streamable HTTP（POST + SSE、会话、断线续传）；`./oauth` 子入口实现完整的 MCP 授权流程（元数据发现、PKCE、动态注册、刷新与 step-up）。

共 5,863 行 TypeScript，唯一的运行时依赖是 `cross-spawn`。默认协议版本 `2025-11-25`，兼容 4 个版本。pi 内部只有 `coding-agent` 的内置 MCP 扩展（4,011 行）使用它。

*01 Extensions*

## 模块结构

> **一句话结论** 三块：客户端与协议（`client.ts` 加上 `protocol/` 下的 JSON-RPC、类型与内容转换）、传输（`transports/` 下的统一接口与三种实现）、OAuth（`oauth/`，作为 `./oauth` 单独导出）。`./testing` 只导出一对内存传输。

![三组模块、四个导入路径与 pi 中的使用者](images/mcp_arch.svg)

三组模块、四个导入路径与 pi 中的使用者

### 要点

- 最大的文件是 `client.ts`；其次是 `transports/streamable-http.ts`——HTTP 传输要处理会话、SSE 解析、认证重试和断线续传。
- 客户端只依赖 `McpTransport` 接口：`start` / `send` / `close` 加三个监听（message、error、close）。换传输不用改客户端。
- 认证通过一个很小的 `AuthProvider` 接口注入：`token()` 与可选的 `onUnauthorized()`。OAuth 只是它的一种实现（`adaptOAuthProvider`）。

### 工作原理

1. 创建 `StdioTransport({ command, args })` 或 `StreamableHttpTransport({ url, authProvider })`。
2. `new McpClient({ name, version })`，再 `await client.connect(transport)`。
3. `listTools()` / `callTool()` / `readResource()`；把结果交给 `toLlmContent()` 变成模型能读的内容。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/mcp/src/index.ts L9](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/index.ts#L9) | `export …` | 包入口 |
| [packages/mcp/src/client.ts L267](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/client.ts#L267) | `McpClient` | 客户端 |
| [packages/mcp/src/transports/transport.ts L9](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/transports/transport.ts#L9) | `McpTransport` | 传输接口 |
| [packages/mcp/src/auth-provider.ts L13](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/auth-provider.ts#L13) | `AuthProvider` | 认证接口 |
| [packages/mcp/src/oauth/index.ts L34](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/oauth/index.ts#L34) | `./oauth` | OAuth 入口 |

*02 Extensions*

## 公共 API

> **一句话结论** 4 个导入路径。根入口从 15 个模块重新导出 32 个值和 66 个类型：`McpClient`、两种传输、协议类型、`toLlmContent` 与错误类；OAuth 在 `./oauth`，内存传输在 `./testing`。

| 导入路径 | 目标 | 说明 |
| --- | --- | --- |
| `@earendil-works/pi-mcp` | `./dist/index.js` | 客户端、传输、协议类型、内容转换与错误 |
| `@earendil-works/pi-mcp/config-schema` | `./dist/config-schema.js` | MCP 配置的 schema |
| `@earendil-works/pi-mcp/oauth` | `./dist/oauth/index.js` | OAuth：发现、注册、授权流程、回调服务器与 provider |
| `@earendil-works/pi-mcp/testing` | `./dist/testing/index.js` | 测试用：内存传输对 |

[package.json · exports L8](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/package.json#L8)

### 常用导出

| 模块 | 常用导出 | 用途 |
| --- | --- | --- |
| [packages/mcp/src/client.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/client.ts) | [`McpClient`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/client.ts#L267) | 一个服务器连接：握手、请求、分页 |
| [packages/mcp/src/transports/stdio.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/transports/stdio.ts) | [`StdioTransport`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/transports/stdio.ts#L83) | 本地子进程 |
| [packages/mcp/src/transports/streamable-http.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/transports/streamable-http.ts) | [`StreamableHttpTransport`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/transports/streamable-http.ts#L272) [`McpAuthRequiredError`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/transports/streamable-http.ts#L181) | 远程 HTTP + SSE |
| [packages/mcp/src/transports/transport.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/transports/transport.ts) | [`McpTransport`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/transports/transport.ts#L20) | 自定义传输 |
| [packages/mcp/src/protocol/content.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/protocol/content.ts) | [`toLlmContent`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/protocol/content.ts#L112) | 结果 → 模型内容 |
| [packages/mcp/src/protocol/types.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/protocol/types.ts) | [`LATEST_PROTOCOL_VERSION`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/protocol/types.ts#L4) [`SUPPORTED_PROTOCOL_VERSIONS`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/protocol/types.ts#L9) | 协议版本 |
| [packages/mcp/src/protocol/jsonrpc.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/protocol/jsonrpc.ts) | [`McpError`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/protocol/jsonrpc.ts#L53) | JSON-RPC 错误 |

### ./oauth 的常用导出

| 模块 | 常用导出 | 用途 |
| --- | --- | --- |
| [packages/mcp/src/oauth/flow.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/oauth/flow.ts) | [`authorizeMcp`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/oauth/flow.ts#L468) | 完整的授权流程 |
| [packages/mcp/src/oauth/provider.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/oauth/provider.ts) | [`McpOAuthProvider`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/oauth/provider.ts#L53) | 凭据与状态 |
| [packages/mcp/src/oauth/callback.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/oauth/callback.ts) | [`OAuthCallbackServer`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/oauth/callback.ts#L34) | 本地回调服务器 |
| [packages/mcp/src/oauth/discovery.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/oauth/discovery.ts) | [`discoverOAuthServerInfo`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/oauth/discovery.ts#L148) | 元数据发现 |

### 根入口 index.ts 的全部导出（按来源模块）

**展开全部 15 个来源模块** 32 values 66 types

| 来源模块 | 值导出 | 类型导出 |
| --- | --- | --- |
| [packages/mcp/src/auth-provider.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/auth-provider.ts) | — | `AuthProvider` `McpFetch` `UnauthorizedContext` |
| [packages/mcp/src/client.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/client.ts) | `McpClient` `McpInitializeRejectedError` | `McpClientOptions` `McpExtensionResultHandler` `McpRequestOptions` `McpSubscription` |
| [packages/mcp/src/config.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/config.ts) | `isMcpServerOverride` `validateMcpServerConfig` | `McpHttpServerConfig` `McpOAuthConfig` `McpServerConfig` `McpServerConfigOptions` `McpServerConfigResult` `McpStdioServerConfig` |
| [packages/mcp/src/input-schema.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/input-schema.ts) | `isMcpInputSchemaDeclarable` `normalizeMcpInputSchema` | — |
| [packages/mcp/src/model-content.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/model-content.ts) | `toMcpModelContent` | `McpModelContentOptions` |
| [packages/mcp/src/naming.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/naming.ts) | `createMcpToolName` `mcpNamespace` `mcpServerSummary` | — |
| [packages/mcp/src/output-limit.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/output-limit.ts) | `limitMcpContent` `MCP_OUTPUT_MAX_BYTES` | `LimitedMcpContent` `McpOutputSaver` |
| [packages/mcp/src/protocol/content.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/protocol/content.ts) | `toLlmContent` | `AudioContent` `BlobResourceContents` `CallToolResult` `ContentAnnotations` `ContentBlock` `EmbeddedResourceContent` `ImageContent` `LlmContent` `ResourceLinkContent` `TextContent` +1 |
| [packages/mcp/src/protocol/jsonrpc.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/protocol/jsonrpc.ts) | `isJsonRpcNotification` `isJsonRpcRequest` `isJsonRpcResponse` `JSON_RPC_ERROR_CODES` `McpAbortError` `McpConnectionClosedError` `McpError` `McpTimeoutError` `parseJsonRpcMessage` | `JsonRpcErrorObject` `JsonRpcErrorResponse` `JsonRpcId` `JsonRpcMessage` `JsonRpcNotification` `JsonRpcRequest` `JsonRpcResponse` `JsonRpcSuccessResponse` |
| [packages/mcp/src/protocol/types.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/protocol/types.ts) | `LATEST_PROTOCOL_VERSION` `STATELESS_PROTOCOL_VERSION` `SUPPORTED_PROTOCOL_VERSIONS` | `CancelledNotification` `ClientCapabilities` `Implementation` `InitializeParams` `InitializeResult` `ListResourcesResult` `ListResourceTemplatesResult` `ListToolsResult` `LoggingLevel` `McpProtocolMode` +11 |
| [packages/mcp/src/result-schema.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/result-schema.ts) | `createMcpResultSchema` | — |
| [packages/mcp/src/transports/pipe.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/transports/pipe.ts) | `PipeTransport` | `McpPipe` `McpPipeHandlers` `PipeTransportOptions` |
| [packages/mcp/src/transports/stdio.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/transports/stdio.ts) | `StdioTransport` | `StdioTransportOptions` |
| [packages/mcp/src/transports/streamable-http.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/transports/streamable-http.ts) | `McpAuthRequiredError` `McpHttpError` `McpSessionExpiredError` `StreamableHttpTransport` | `StreamableHttpTransportOptions` |
| [packages/mcp/src/transports/transport.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/transports/transport.ts) | — | `McpTransport` `McpTransportCloseListener` `McpTransportErrorListener` `McpTransportMessageListener` `McpTransportSendOptions` |

由构建脚本解析 `export { … } from` 语句生成。

*03 Extensions*

## 连接与握手

> **一句话结论** `connect(transport)` 只能调用一次：状态从 `idle` 到 `connecting`，启动传输，发送 `initialize`（默认协议版本 `2025-11-25`），校验服务器选定的版本是否在支持列表中，再发 `notifications/initialized`，状态变为 `connected`。任何一步失败都会 `close()`，状态进入不可逆的 `closed`。

![连接状态机、initialize 握手与双方能力](images/mcp_lifecycle.svg)

连接状态机、initialize 握手与双方能力

### 要点

- 支持的版本：`2025-11-25`、`2025-06-18`、`2025-03-26`、`2024-11-05`。服务器选了别的版本时连接直接失败，而不是“尽量兼容”。
- 协商出的版本通过 `setProtocolVersion()` 交给传输：HTTP 传输此后在每个请求上带 `MCP-Protocol-Version` 头。
- 配置了 `roots` 时自动声明 `roots` 能力，并响应服务器的 `roots/list` 请求；`ping` 永远内置。
- 握手结果保存在 `serverInfo`、`serverCapabilities`、`instructions` 与 `protocolVersion` 上，供宿主展示或决策。

### 工作原理

1. 订阅传输的 message / error / close；传输错误只上报，真正让请求失败的是传输关闭。
2. `transport.start()` → `initialize` 请求（不可取消）→ `validateInitializeResult()` → 版本检查。
3. `setProtocolVersion?.(v)` → `notifications/initialized` → `state = "connected"`。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/mcp/src/client.ts L339](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/client.ts#L339) | `connect()` | 握手 |
| [packages/mcp/src/client.ts L72](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/client.ts#L72) | `ClientState` | 4 个状态 |
| [packages/mcp/src/protocol/types.ts L9](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/protocol/types.ts#L9) | `SUPPORTED_PROTOCOL_VERSIONS` | 支持的版本 |
| [packages/mcp/src/protocol/types.ts L38](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/protocol/types.ts#L38) | `ClientCapabilities` | 客户端能力 |
| [packages/mcp/src/protocol/types.ts L46](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/protocol/types.ts#L46) | `ServerCapabilities` | 服务器能力 |

*04 Extensions*

## 请求、超时与取消

> **一句话结论** 每个请求拿到一个递增的整数 id，记进 `pending` 表并启动超时（默认 30,000 ms）。响应、超时、`signal` 中止与传输关闭是四种结局；后两者之外的取消都会通知服务器 `notifications/cancelled`。反方向，服务器发来的请求交给注册的处理器，每个都有自己的 `AbortSignal`。

![请求簿记、超时与取消、服务器请求与分页](images/mcp_requests.svg)

请求簿记、超时与取消、服务器请求与分页

### 要点

- 传了 `onProgress` 时，请求的 `_meta.progressToken` 就是它的 id；每条 `notifications/progress` 都会重新计时——持续报进度的长任务不会超时。
- `initialize` 例外：规范禁止取消它，所以中止或超时只在本地 reject。
- 没有处理器的服务器请求得到 `-32601 Method not found`；处理器抛出 `McpError` 时原样返回 code 与 data，其他异常变成 `-32603`。
- `listTools()` 等方法跟着 `nextCursor` 自动翻页：重复的 cursor 抛错，最多 1,000 页。

### 工作原理

1. `request(method, params, { signal, timeoutMs, onProgress })` → `requestInternal()`。
2. `pending.set(id, entry)` → `armTimeout()` → `transport.send()`；发送失败立即 reject。
3. `handleMessage()` 按响应 / 请求 / 通知分派；`handleResponse()` 删除 pending 并 resolve 或 reject `McpError`。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/mcp/src/client.ts L743](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/client.ts#L743) | `requestInternal()` | 发出请求 |
| [packages/mcp/src/client.ts L915](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/client.ts#L915) | `armTimeout()` | 超时与重新计时 |
| [packages/mcp/src/client.ts L923](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/client.ts#L923) | `cancelPending()` | notifications/cancelled |
| [packages/mcp/src/client.ts L844](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/client.ts#L844) | `handleRequest()` | 服务器请求 |
| [packages/mcp/src/client.ts L58](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/client.ts#L58) | `MAX_LIST_PAGES` | 分页上限 |
| [packages/mcp/src/protocol/jsonrpc.ts L45](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/protocol/jsonrpc.ts#L45) | `JSON_RPC_ERROR_CODES` | 错误码 |

*05 Extensions*

## stdio 传输

> **一句话结论** `StdioTransport` 用 `cross-spawn` 启动服务器进程（非 Windows 上放进独立的进程组），每条消息是一行 JSON。关闭遵循规范：先关 stdin 让服务器自己退出，500 ms 后对整个进程组发 SIGTERM，再过 2 秒发 SIGKILL。

![启动子进程、按行分帧与分阶段关闭](images/mcp_stdio.svg)

启动子进程、按行分帧与分阶段关闭

### 要点

- 用进程组是为了 `npx`、`uvx` 这类包装命令：只杀包装进程会留下真正的服务器。Windows 上改用 `taskkill /T /F`。
- 宿主进程退出时，退出钩子对所有仍存活的进程组发 SIGTERM——即使宿主忘了关闭传输。
- stdout 按 0x0a 切分；单行超过 16 MiB 丢弃并报错；stderr 只保留最后 64 KiB，同时回调 `onStderr`。
- 默认继承宿主的环境变量再叠加 `env`；`inheritEnv: false` 时只用 `env`。

### 工作原理

1. `start()`：`crossSpawn()` → 登记进程组 → 等待 `spawn` 或 `error` 事件。
2. `send()`：写入 `JSON.stringify(message) + "\n"`。
3. `close()`：`stdin.end()` → SIGTERM（宽限期后）→ SIGKILL（`closeTimeoutMs` 后）；子进程 close 后再对进程组补一次 SIGTERM。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/mcp/src/transports/stdio.ts L83](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/transports/stdio.ts#L83) | `StdioTransport` | stdio 传输 |
| [packages/mcp/src/transports/stdio.ts L20](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/transports/stdio.ts#L20) | `killProcessTree()` | 杀进程组 |
| [packages/mcp/src/transports/stdio.ts L10](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/transports/stdio.ts#L10) | `STDIN_CLOSE_GRACE_MS` | 宽限期 |
| [packages/mcp/src/transports/stdio.ts L132](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/transports/stdio.ts#L132) | `readStdout()` | 按行分帧 |
| [packages/mcp/src/transports/transport.ts L3](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/transports/transport.ts#L3) | `DEFAULT_MAX_MESSAGE_BYTES` | 16 MiB |

*06 Extensions*

## Streamable HTTP 传输

> **一句话结论** 所有消息都 POST 到同一个 URL。通知和响应得到 202；请求的回复要么是 JSON（单条或一批），要么是一条 SSE 流。握手完成后再打开一条 GET 的 SSE 流接收服务器主动发来的消息。两种流断开时按退避策略重连，并用 `Last-Event-ID` 续传。

![POST 的三种响应、错误映射与 SSE 重连](images/mcp_http.svg)

POST 的三种响应、错误映射与 SSE 重连

### 要点

- 会话：服务器在响应头里给出 `Mcp-Session-Id`，之后每个请求都带上；带着会话 id 收到 404 → `McpSessionExpiredError`。
- 401（或 403 且 `error="insufficient_scope"`）先交给 `authProvider.onUnauthorized()` 一次，然后用新凭据重发；仍失败就抛 `McpAuthRequiredError`。
- 重试只针对 408、429、5xx 与网络错误；认证、会话和协议错误不重试。响应流无法续传时，只为那一个请求合成一条 `-32603` 错误响应。
- `close()` 带会话 id 发 `DELETE`（1 秒超时，复用最后一个 token，不触发刷新）。

### 工作原理

1. `send()`：`authorizedFetch("POST")` → `checkResponse()` → `captureSession()` → 按消息类型和 Content-Type 分支。
2. `consumeSseStream()` 解析 `data:` / `event:` / `id:` / `retry:`，单个事件同样限制在 16 MiB。
3. `runGetStream()` 循环：`openSseStream(lastEventId)`（405 = 服务器不提供）→ 读到断开 → `reconnectDelay()` → 重连。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/mcp/src/transports/streamable-http.ts L272](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/transports/streamable-http.ts#L272) | `StreamableHttpTransport` | HTTP 传输 |
| [packages/mcp/src/transports/streamable-http.ts L47](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/transports/streamable-http.ts#L47) | `consumeSseStream()` | SSE 解析 |
| [packages/mcp/src/transports/streamable-http.ts L402](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/transports/streamable-http.ts#L402) | `authorizedFetch()` | 认证重试 |
| [packages/mcp/src/transports/streamable-http.ts L492](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/transports/streamable-http.ts#L492) | `consumeResponseStream()` | 响应流续传 |
| [packages/mcp/src/transports/streamable-http.ts L544](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/transports/streamable-http.ts#L544) | `runGetStream()` | GET 流 |
| [packages/mcp/src/transports/streamable-http.ts L210](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/transports/streamable-http.ts#L210) | `isTransientStatus()` | 可重试状态 |

*07 Extensions*

## OAuth 授权

> **一句话结论** `authorizeMcp()` 是整个 MCP 授权规范的实现：从 401 的 `WWW-Authenticate` 出发发现受保护资源与授权服务器的元数据，确定 resource 与 scope，取得客户端身份（已存、Client ID Metadata Document 或动态注册），能刷新就刷新，否则发起 PKCE 授权跳转；回调带回 code 后再调用一次完成换取。

![触发条件、授权流程六步与本地回调服务器](images/mcp_oauth.svg)

触发条件、授权流程六步与本地回调服务器

### 要点

- `adaptOAuthProvider()` 把它包装成传输用的 `AuthProvider`：并发的 401 共用一次授权；如果出错请求用的 token 已经被别人换掉了，就直接重试——轮换的 refresh token 不能用两次。
- 403 `insufficient_scope` 是 step-up：跳过刷新，请求“已授予 ∪ 挑战要求”的 scope。
- 出错恢复：`invalid_client` / `unauthorized_client` 清空所有凭据重来一次；`invalid_grant` 只清令牌重来一次。
- 安全检查：授权服务器必须支持 PKCE S256；带 code 回来时校验 `iss`（RFC 9207）；protected resource 必须与服务器 URL 匹配；状态按精确的 serverUrl 存取。

### 工作原理

1. 宿主实现或使用 `McpOAuthProvider`（可注入持久化的 `McpOAuthStateStore`）。
2. 传输里用 `adaptOAuthProvider(provider)`；需要用户登录时请求以 `McpOAuthAuthorizationRequiredError` 失败。
3. 登录：`OAuthCallbackServer.listen()` → `authorizeMcp()` 返回 "REDIRECT" 并打开浏览器 → 拿到回调 → 带 `authorizationCode` 再调一次 `authorizeMcp()`。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/mcp/src/oauth/flow.ts L468](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/oauth/flow.ts#L468) | `authorizeMcp()` | 入口与错误恢复 |
| [packages/mcp/src/oauth/flow.ts L339](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/oauth/flow.ts#L339) | `runFlow()` | 完整流程 |
| [packages/mcp/src/oauth/flow.ts L500](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/oauth/flow.ts#L500) | `adaptOAuthProvider()` | 接到传输上 |
| [packages/mcp/src/oauth/discovery.ts L148](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/oauth/discovery.ts#L148) | `discoverOAuthServerInfo()` | 元数据发现 |
| [packages/mcp/src/oauth/provider.ts L53](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/oauth/provider.ts#L53) | `McpOAuthProvider` | 默认 provider |
| [packages/mcp/src/oauth/callback.ts L34](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/oauth/callback.ts#L34) | `OAuthCallbackServer` | 本地回调 |

*08 Extensions*

## 内容转换与错误类型

> **一句话结论** `toLlmContent()` 把 `CallToolResult` 变成模型 API 接受的两种块：文本与图片。文本、图片和内嵌的文本 / 图片资源原样转换；音频、资源链接和其他二进制资源变成一行占位文字；没有内容块却有 `structuredContent` 时输出它的 JSON。

![结果内容到模型内容的映射与错误类型](images/mcp_content.svg)

结果内容到模型内容的映射与错误类型

### 要点

- `LlmContent` 的形状与 `pi-ai` 的 `TextContent` / `ImageContent` 一致，但 `pi-mcp` 并不依赖 `pi-ai`。
- 错误按类型区分：超时、中止、连接关闭、HTTP 状态（及其两个子类：需要认证、会话过期）与需要登录。除这两个子类外都直接继承 `Error`。
- `McpError` 携带 JSON-RPC 的 `code` 与 `data`，处理器抛出它可以向服务器返回任意错误码。

### 工作原理

1. `callTool()` 校验结果形状，缺失的 `content` 补成 `[]`。
2. `toLlmContent(result)` 逐块转换；`isError` 由调用方自行决定如何呈现。
3. 用 `instanceof` 区分错误：例如 `McpSessionExpiredError` 时重新连接。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/mcp/src/protocol/content.ts L112](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/protocol/content.ts#L112) | `toLlmContent()` | 结果 → 模型内容 |
| [packages/mcp/src/protocol/content.ts L63](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/protocol/content.ts#L63) | `ContentBlock` | 5 种内容块 |
| [packages/mcp/src/protocol/jsonrpc.ts L53](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/protocol/jsonrpc.ts#L53) | `McpError` | JSON-RPC 错误 |
| [packages/mcp/src/transports/streamable-http.ts L169](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/transports/streamable-http.ts#L169) | `McpHttpError` | HTTP 错误 |
| [packages/mcp/src/oauth/errors.ts L50](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/oauth/errors.ts#L50) | `McpOAuthAuthorizationRequiredError` | 需要登录 |

*09 Extensions*

## 在 pi 中的使用

> **一句话结论** `coding-agent` 的内置 MCP 扩展读取全局和受信任项目的 `mcp.json`（格式与其他 MCP 客户端相同），以及扩展用 `pi.registerMcpServer()` 注册的服务器，在后台连接，并把工具注册为 `mcp__<server>__<tool>`。默认的 exposure 是 `codemode`：MCP 工具不进模型的工具声明，只能在 codemode 脚本里调用。

![配置来源、运行时、工具命名与四种曝光方式](images/mcp_pi.svg)

配置来源、运行时、工具命名与四种曝光方式

### 要点

- 四种 exposure：`codemode`（默认）、`deferred`（`tool_search` 加载后才声明）、`direct`（立即声明）、`hidden`；`toolExposure` 可以按工具覆盖。
- 项目的 `mcp.json` 不能设置 `auth`——仓库不能决定凭据发往哪里。只写 enabled / exposure 的项目条目只覆盖全局同名服务器的这几项。
- 连接从不自己弹浏览器：只用存下的 token 和 refresh token；需要登录时在 `/mcp` 中完成，凭据存在 `<agent-dir>/mcp-auth.json`。
- 每次 MCP 调用都走 pi 的工具管线，`tool_call` / `tool_result` 钩子和权限扩展照常生效。

### 工作原理

1. `loadMcpConfig()`：全局 `mcp.json` → 受信任项目的 `.pi/mcp.json` → 合并与校验。
2. `runtime.ts`：有 `command` → `StdioTransport`，有 `url` → `StreamableHttpTransport`；`new McpClient()` 并 `connect()`。
3. `createMcpToolName()` 生成工具名（超过 64 字符或冲突时加 8 位哈希）；资源通过 `list_mcp_resources` 等 3 个工具访问。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/coding-agent/src/extensions/mcp/index.ts L315](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/extensions/mcp/index.ts#L315) | `createMcpExtension()` | 扩展入口 |
| [packages/coding-agent/src/extensions/mcp/config.ts L138](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/extensions/mcp/config.ts#L138) | `loadMcpConfig()` | 读取 mcp.json |
| [packages/coding-agent/src/extensions/mcp/runtime.ts L132](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/extensions/mcp/runtime.ts#L132) | `StdioTransport` | 选择传输 |
| [packages/mcp/src/naming.ts L18](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/naming.ts#L18) | `createMcpToolName()` | 工具命名 |
| [packages/coding-agent/src/core/mcp-servers.ts L62](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/mcp-servers.ts#L62) | `McpExposure` | 4 种 exposure |
| [packages/coding-agent/src/extensions/mcp/oauth.ts L10](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/extensions/mcp/oauth.ts#L10) | `mcp-auth.json` | 凭据存储 |

*10 Extensions*

## 扩展点

**`McpTransport`** 实现 start / send / close 与三个监听即可接入新的传输。

**`AuthProvider`** token() 加可选的 onUnauthorized()：任何认证方案。

**`OAuthClientProvider · McpOAuthStateStore`** 自定义 OAuth 状态的存储与跳转方式。

**`client.setRequestHandler(method, fn)`** 响应服务器发来的请求（如 sampling、elicitation）。

**`client.onNotification(method, fn)`** 监听 list_changed 等通知。

**`McpClientOptions.roots`** 声明 roots 能力并提供根目录列表。

**`createInMemoryTransportPair()`** ./testing：在同一进程里测试客户端与服务器。

*11 Extensions*

## 测试

> **一句话结论** 每个模块一个测试文件：客户端（握手、请求、分页、取消）、内容转换、OAuth 流程、stdio 子进程与 Streamable HTTP；大多通过内存传输、测试用子进程或本地 HTTP 服务器端到端验证。

| 测试文件 | 用例 |
| --- | --- |
| [packages/mcp/test/client.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/test/client.test.ts) | 35 |
| [packages/mcp/test/streamable-http.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/test/streamable-http.test.ts) | 30 |
| [packages/mcp/test/sign-in.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/test/sign-in.test.ts) | 26 |
| [packages/mcp/test/oauth.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/test/oauth.test.ts) | 15 |
| [packages/mcp/test/pipe.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/test/pipe.test.ts) | 15 |
| [packages/mcp/test/auth-provider.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/test/auth-provider.test.ts) | 8 |
| [packages/mcp/test/http-headers.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/test/http-headers.test.ts) | 8 |
| [packages/mcp/test/config.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/test/config.test.ts) | 7 |
| [packages/mcp/test/loopback.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/test/loopback.test.ts) | 6 |
| [packages/mcp/test/naming.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/test/naming.test.ts) | 6 |
| [packages/mcp/test/input-schema.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/test/input-schema.test.ts) | 4 |
| [packages/mcp/test/lines.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/test/lines.test.ts) | 4 |
| [packages/mcp/test/model-content.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/test/model-content.test.ts) | 4 |
| [packages/mcp/test/output-limit.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/test/output-limit.test.ts) | 4 |
| [packages/mcp/test/stdio.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/test/stdio.test.ts) | 3 |
| [packages/mcp/test/config-schema.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/test/config-schema.test.ts) | 2 |
| [packages/mcp/test/content.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/test/content.test.ts) | 2 |
| [packages/mcp/test/result-schema.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/test/result-schema.test.ts) | 2 |

用例数 = 源码中 `it(` / `test(` 的出现次数（静态统计，不运行测试）。

*12 Extensions*

## 交叉链接

### [coding-agent](https://pi-analysis-apv.pages.dev/blog/coding-agent/)

内置 MCP 扩展：mcp.json、exposure、/mcp 与 OAuth 登录

已完成

### [codemode](https://pi-analysis-apv.pages.dev/blog/codemode/)

MCP 工具默认在 codemode 脚本里调用

已完成

## 延伸

- [▶ 本包演示（10 页）](https://pi-analysis-apv.pages.dev/code/v1.10.0/packages/mcp/slides.html)
- [GitHub · packages/mcp · v1.10.0](https://github.com/earendil-works/pi/tree/v1.10.0/packages/mcp)

---

# English

Standalone Model Context Protocol client for pi and other applications.

*8 diagrams · 14 min · [Interactive](https://pi-analysis-apv.pages.dev/code/v1.10.0/packages/mcp/index.html) · [Blog](https://pi-analysis-apv.pages.dev/blog/mcp/)*

| | |
| --- | --- |
| version | 1.10.0 |
| src files | 33 |
| src LOC | 5,863 |
| test files | 18 |
| test cases | 181 |
| export paths | 4 |

**Depends on** [schema](https://pi-analysis-apv.pages.dev/blog/schema/) **Used by** [coding-agent](https://pi-analysis-apv.pages.dev/blog/coding-agent/) [p4](https://pi-analysis-apv.pages.dev/blog/p4/)

> **What this package is** `pi-mcp` is a standalone Model Context Protocol client that depends on no other pi package: `McpClient` handles the initialize handshake, request bookkeeping (timeouts, progress, cancellation) and paging; two transports — stdio for local child processes and Streamable HTTP for remote servers (POST + SSE, sessions, resumable streams); and the `./oauth` entry implements the full MCP authorization flow (metadata discovery, PKCE, dynamic registration, refresh and step-up).

5,863 lines of TypeScript; the only runtime dependency is `cross-spawn`. Default protocol version `2025-11-25`, 4 versions supported. Inside pi, only `coding-agent`'s built-in MCP extension (4,011 lines) uses it.

*01 Extensions*

## Module structure

> **Takeaway** Three blocks: client & protocol (`client.ts` plus JSON-RPC, types and content conversion in `protocol/`), transports (one interface and three implementations in `transports/`), and OAuth (`oauth/`, exported separately as `./oauth`). `./testing` exports only an in-memory transport pair.

![Three module groups, the import paths and the user inside pi](images/mcp_arch.svg)

Three module groups, the import paths and the user inside pi

### Key points

- The largest file is `client.ts`, followed by `transports/streamable-http.ts` — the HTTP transport handles sessions, SSE parsing, auth retries and stream resumption.
- The client depends only on the `McpTransport` interface: `start` / `send` / `close` plus three listeners (message, error, close). Swapping transports never touches the client.
- Auth is injected through a tiny `AuthProvider` interface: `token()` and an optional `onUnauthorized()`. OAuth is just one implementation of it (`adaptOAuthProvider`).

### How it works

1. Create a `StdioTransport({ command, args })` or a `StreamableHttpTransport({ url, authProvider })`.
2. `new McpClient({ name, version })`, then `await client.connect(transport)`.
3. `listTools()` / `callTool()` / `readResource()`; pass results to `toLlmContent()` to get model-ready content.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/mcp/src/index.ts L9](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/index.ts#L9) | `export …` | package entry |
| [packages/mcp/src/client.ts L267](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/client.ts#L267) | `McpClient` | the client |
| [packages/mcp/src/transports/transport.ts L9](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/transports/transport.ts#L9) | `McpTransport` | transport interface |
| [packages/mcp/src/auth-provider.ts L13](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/auth-provider.ts#L13) | `AuthProvider` | auth interface |
| [packages/mcp/src/oauth/index.ts L34](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/oauth/index.ts#L34) | `./oauth` | OAuth entry |

*02 Extensions*

## Public API

> **Takeaway** 4 import paths. The root re-exports 32 values and 66 types from 15 modules: `McpClient`, the two transports, protocol types, `toLlmContent` and the error classes; OAuth lives in `./oauth` and the in-memory transport in `./testing`.

| Import path | Target | Notes |
| --- | --- | --- |
| `@earendil-works/pi-mcp` | `./dist/index.js` | client, transports, protocol types, content conversion and errors |
| `@earendil-works/pi-mcp/config-schema` | `./dist/config-schema.js` | the schema for MCP config |
| `@earendil-works/pi-mcp/oauth` | `./dist/oauth/index.js` | OAuth: discovery, registration, the flow, callback server and provider |
| `@earendil-works/pi-mcp/testing` | `./dist/testing/index.js` | for tests: an in-memory transport pair |

[package.json · exports L8](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/package.json#L8)

### Key exports

| Module | Key exports | Use |
| --- | --- | --- |
| [packages/mcp/src/client.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/client.ts) | [`McpClient`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/client.ts#L267) | one server connection: handshake, requests, paging |
| [packages/mcp/src/transports/stdio.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/transports/stdio.ts) | [`StdioTransport`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/transports/stdio.ts#L83) | a local child process |
| [packages/mcp/src/transports/streamable-http.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/transports/streamable-http.ts) | [`StreamableHttpTransport`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/transports/streamable-http.ts#L272) [`McpAuthRequiredError`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/transports/streamable-http.ts#L181) | remote HTTP + SSE |
| [packages/mcp/src/transports/transport.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/transports/transport.ts) | [`McpTransport`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/transports/transport.ts#L20) | custom transports |
| [packages/mcp/src/protocol/content.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/protocol/content.ts) | [`toLlmContent`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/protocol/content.ts#L112) | results → model content |
| [packages/mcp/src/protocol/types.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/protocol/types.ts) | [`LATEST_PROTOCOL_VERSION`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/protocol/types.ts#L4) [`SUPPORTED_PROTOCOL_VERSIONS`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/protocol/types.ts#L9) | protocol versions |
| [packages/mcp/src/protocol/jsonrpc.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/protocol/jsonrpc.ts) | [`McpError`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/protocol/jsonrpc.ts#L53) | JSON-RPC errors |

### Key ./oauth exports

| Module | Key exports | Use |
| --- | --- | --- |
| [packages/mcp/src/oauth/flow.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/oauth/flow.ts) | [`authorizeMcp`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/oauth/flow.ts#L468) | the full authorization flow |
| [packages/mcp/src/oauth/provider.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/oauth/provider.ts) | [`McpOAuthProvider`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/oauth/provider.ts#L53) | credentials and state |
| [packages/mcp/src/oauth/callback.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/oauth/callback.ts) | [`OAuthCallbackServer`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/oauth/callback.ts#L34) | local callback server |
| [packages/mcp/src/oauth/discovery.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/oauth/discovery.ts) | [`discoverOAuthServerInfo`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/oauth/discovery.ts#L148) | metadata discovery |

### Every root index.ts export, by source module

**Show all 15 source modules** 32 values 66 types

| Source module | Value exports | Type exports |
| --- | --- | --- |
| [packages/mcp/src/auth-provider.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/auth-provider.ts) | — | `AuthProvider` `McpFetch` `UnauthorizedContext` |
| [packages/mcp/src/client.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/client.ts) | `McpClient` `McpInitializeRejectedError` | `McpClientOptions` `McpExtensionResultHandler` `McpRequestOptions` `McpSubscription` |
| [packages/mcp/src/config.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/config.ts) | `isMcpServerOverride` `validateMcpServerConfig` | `McpHttpServerConfig` `McpOAuthConfig` `McpServerConfig` `McpServerConfigOptions` `McpServerConfigResult` `McpStdioServerConfig` |
| [packages/mcp/src/input-schema.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/input-schema.ts) | `isMcpInputSchemaDeclarable` `normalizeMcpInputSchema` | — |
| [packages/mcp/src/model-content.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/model-content.ts) | `toMcpModelContent` | `McpModelContentOptions` |
| [packages/mcp/src/naming.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/naming.ts) | `createMcpToolName` `mcpNamespace` `mcpServerSummary` | — |
| [packages/mcp/src/output-limit.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/output-limit.ts) | `limitMcpContent` `MCP_OUTPUT_MAX_BYTES` | `LimitedMcpContent` `McpOutputSaver` |
| [packages/mcp/src/protocol/content.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/protocol/content.ts) | `toLlmContent` | `AudioContent` `BlobResourceContents` `CallToolResult` `ContentAnnotations` `ContentBlock` `EmbeddedResourceContent` `ImageContent` `LlmContent` `ResourceLinkContent` `TextContent` +1 |
| [packages/mcp/src/protocol/jsonrpc.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/protocol/jsonrpc.ts) | `isJsonRpcNotification` `isJsonRpcRequest` `isJsonRpcResponse` `JSON_RPC_ERROR_CODES` `McpAbortError` `McpConnectionClosedError` `McpError` `McpTimeoutError` `parseJsonRpcMessage` | `JsonRpcErrorObject` `JsonRpcErrorResponse` `JsonRpcId` `JsonRpcMessage` `JsonRpcNotification` `JsonRpcRequest` `JsonRpcResponse` `JsonRpcSuccessResponse` |
| [packages/mcp/src/protocol/types.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/protocol/types.ts) | `LATEST_PROTOCOL_VERSION` `STATELESS_PROTOCOL_VERSION` `SUPPORTED_PROTOCOL_VERSIONS` | `CancelledNotification` `ClientCapabilities` `Implementation` `InitializeParams` `InitializeResult` `ListResourcesResult` `ListResourceTemplatesResult` `ListToolsResult` `LoggingLevel` `McpProtocolMode` +11 |
| [packages/mcp/src/result-schema.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/result-schema.ts) | `createMcpResultSchema` | — |
| [packages/mcp/src/transports/pipe.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/transports/pipe.ts) | `PipeTransport` | `McpPipe` `McpPipeHandlers` `PipeTransportOptions` |
| [packages/mcp/src/transports/stdio.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/transports/stdio.ts) | `StdioTransport` | `StdioTransportOptions` |
| [packages/mcp/src/transports/streamable-http.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/transports/streamable-http.ts) | `McpAuthRequiredError` `McpHttpError` `McpSessionExpiredError` `StreamableHttpTransport` | `StreamableHttpTransportOptions` |
| [packages/mcp/src/transports/transport.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/transports/transport.ts) | — | `McpTransport` `McpTransportCloseListener` `McpTransportErrorListener` `McpTransportMessageListener` `McpTransportSendOptions` |

Generated by parsing the `export { … } from` statements at build time.

*03 Extensions*

## Connecting and the handshake

> **Takeaway** `connect(transport)` can be called once: the state goes from `idle` to `connecting`, the transport starts, `initialize` is sent (default protocol version `2025-11-25`), the server's chosen version is checked against the supported list, `notifications/initialized` is sent, and the state becomes `connected`. Any failure calls `close()` and the state becomes the final `closed`.

![The connection state machine, the initialize handshake and both sides' capabilities](images/mcp_lifecycle.svg)

The connection state machine, the initialize handshake and both sides' capabilities

### Key points

- Supported versions: `2025-11-25`, `2025-06-18`, `2025-03-26`, `2024-11-05`. A server that picks another version fails the connection outright instead of a best-effort fallback.
- The negotiated version goes to the transport via `setProtocolVersion()`: from then on the HTTP transport sends an `MCP-Protocol-Version` header on every request.
- With a `roots` option the `roots` capability is declared automatically and the server's `roots/list` requests are answered; `ping` is always built in.
- Handshake results are kept on `serverInfo`, `serverCapabilities`, `instructions` and `protocolVersion` for the host to show or act on.

### How it works

1. Subscribe to the transport's message / error / close; transport errors are only reported — what fails requests is the transport closing.
2. `transport.start()` → the `initialize` request (not cancellable) → `validateInitializeResult()` → version check.
3. `setProtocolVersion?.(v)` → `notifications/initialized` → `state = "connected"`.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/mcp/src/client.ts L339](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/client.ts#L339) | `connect()` | the handshake |
| [packages/mcp/src/client.ts L72](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/client.ts#L72) | `ClientState` | four states |
| [packages/mcp/src/protocol/types.ts L9](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/protocol/types.ts#L9) | `SUPPORTED_PROTOCOL_VERSIONS` | supported versions |
| [packages/mcp/src/protocol/types.ts L38](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/protocol/types.ts#L38) | `ClientCapabilities` | client capabilities |
| [packages/mcp/src/protocol/types.ts L46](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/protocol/types.ts#L46) | `ServerCapabilities` | server capabilities |

*04 Extensions*

## Requests, timeouts and cancellation

> **Takeaway** Each request gets an increasing integer id, an entry in the `pending` map and a timeout (default 30,000 ms). A response, a timeout, a `signal` abort and the transport closing are the four endings; timeouts and aborts also tell the server with `notifications/cancelled`. In the other direction, server requests go to registered handlers, each with its own `AbortSignal`.

![Request bookkeeping, timeouts and cancellation, server requests and paging](images/mcp_requests.svg)

Request bookkeeping, timeouts and cancellation, server requests and paging

### Key points

- With `onProgress`, the request's `_meta.progressToken` is its id; every `notifications/progress` re-arms the timeout — long tasks that keep reporting never time out.
- `initialize` is the exception: the spec forbids cancelling it, so an abort or timeout only rejects locally.
- Server requests without a handler get `-32601 Method not found`; a handler that throws `McpError` returns its code and data as is, any other exception becomes `-32603`.
- `listTools()` and friends follow `nextCursor` automatically: a repeated cursor throws, and there are at most 1,000 pages.

### How it works

1. `request(method, params, { signal, timeoutMs, onProgress })` → `requestInternal()`.
2. `pending.set(id, entry)` → `armTimeout()` → `transport.send()`; a failed send rejects at once.
3. `handleMessage()` dispatches responses / requests / notifications; `handleResponse()` removes the pending entry and resolves or rejects with `McpError`.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/mcp/src/client.ts L743](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/client.ts#L743) | `requestInternal()` | sending a request |
| [packages/mcp/src/client.ts L915](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/client.ts#L915) | `armTimeout()` | timeouts and re-arming |
| [packages/mcp/src/client.ts L923](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/client.ts#L923) | `cancelPending()` | notifications/cancelled |
| [packages/mcp/src/client.ts L844](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/client.ts#L844) | `handleRequest()` | server requests |
| [packages/mcp/src/client.ts L58](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/client.ts#L58) | `MAX_LIST_PAGES` | paging limit |
| [packages/mcp/src/protocol/jsonrpc.ts L45](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/protocol/jsonrpc.ts#L45) | `JSON_RPC_ERROR_CODES` | error codes |

*05 Extensions*

## The stdio transport

> **Takeaway** `StdioTransport` starts the server with `cross-spawn` (in its own process group on non-Windows), one JSON message per line. Shutdown follows the spec: close stdin and let the server exit, SIGTERM the whole process group after 500 ms, SIGKILL two seconds later.

![Spawning the child, line framing and the staged close](images/mcp_stdio.svg)

Spawning the child, line framing and the staged close

### Key points

- Process groups exist for wrapper commands such as `npx` and `uvx`: killing only the wrapper would leave the real server running. Windows uses `taskkill /T /F` instead.
- When the host exits, an exit hook SIGTERMs every live process group — even if the host forgot to close the transport.
- stdout is split at 0x0a; a line over 16 MiB is dropped with an error; stderr keeps only its last 64 KiB and also goes to `onStderr`.
- By default the host's environment is inherited and `env` layered on top; `inheritEnv: false` uses `env` alone.

### How it works

1. `start()`: `crossSpawn()` → register the process group → wait for `spawn` or `error`.
2. `send()`: write `JSON.stringify(message) + "\n"`.
3. `close()`: `stdin.end()` → SIGTERM (after the grace period) → SIGKILL (after `closeTimeoutMs`); after the child closes, the group gets one more SIGTERM.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/mcp/src/transports/stdio.ts L83](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/transports/stdio.ts#L83) | `StdioTransport` | the stdio transport |
| [packages/mcp/src/transports/stdio.ts L20](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/transports/stdio.ts#L20) | `killProcessTree()` | killing the group |
| [packages/mcp/src/transports/stdio.ts L10](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/transports/stdio.ts#L10) | `STDIN_CLOSE_GRACE_MS` | grace period |
| [packages/mcp/src/transports/stdio.ts L132](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/transports/stdio.ts#L132) | `readStdout()` | line framing |
| [packages/mcp/src/transports/transport.ts L3](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/transports/transport.ts#L3) | `DEFAULT_MAX_MESSAGE_BYTES` | 16 MiB |

*06 Extensions*

## The Streamable HTTP transport

> **Takeaway** Every message is POSTed to the same URL. Notifications and responses get 202; a request is answered with JSON (one message or a batch) or an SSE stream. After the handshake a GET SSE stream is opened for messages the server initiates. Both kinds of stream reconnect with back-off when they drop, resuming with `Last-Event-ID`.

![The three POST responses, error mapping and SSE reconnects](images/mcp_http.svg)

The three POST responses, error mapping and SSE reconnects

### Key points

- Sessions: the server returns `Mcp-Session-Id` in a response header and every later request carries it; a 404 with a session id → `McpSessionExpiredError`.
- A 401 (or a 403 with `error="insufficient_scope"`) goes to `authProvider.onUnauthorized()` once, then the request is retried with the new credentials; if it still fails, `McpAuthRequiredError` is thrown.
- Only 408, 429, 5xx and network errors are retried; auth, session and protocol errors are not. When a response stream cannot resume, a synthetic `-32603` error response fails just that one request.
- `close()` sends `DELETE` with the session id (1-second timeout, reusing the last token so no refresh is triggered).

### How it works

1. `send()`: `authorizedFetch("POST")` → `checkResponse()` → `captureSession()` → branch on message kind and Content-Type.
2. `consumeSseStream()` parses `data:` / `event:` / `id:` / `retry:`; a single event is capped at 16 MiB too.
3. `runGetStream()` loops: `openSseStream(lastEventId)` (405 = server offers none) → read until it drops → `reconnectDelay()` → reconnect.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/mcp/src/transports/streamable-http.ts L272](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/transports/streamable-http.ts#L272) | `StreamableHttpTransport` | the HTTP transport |
| [packages/mcp/src/transports/streamable-http.ts L47](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/transports/streamable-http.ts#L47) | `consumeSseStream()` | SSE parsing |
| [packages/mcp/src/transports/streamable-http.ts L402](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/transports/streamable-http.ts#L402) | `authorizedFetch()` | auth retry |
| [packages/mcp/src/transports/streamable-http.ts L492](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/transports/streamable-http.ts#L492) | `consumeResponseStream()` | response-stream resumption |
| [packages/mcp/src/transports/streamable-http.ts L544](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/transports/streamable-http.ts#L544) | `runGetStream()` | the GET stream |
| [packages/mcp/src/transports/streamable-http.ts L210](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/transports/streamable-http.ts#L210) | `isTransientStatus()` | retryable statuses |

*07 Extensions*

## OAuth authorization

> **Takeaway** `authorizeMcp()` implements the whole MCP authorization spec: starting from a 401's `WWW-Authenticate`, it discovers protected-resource and authorization-server metadata, settles resource and scope, obtains a client identity (stored, a Client ID Metadata Document, or dynamic registration), refreshes if it can, and otherwise starts a PKCE redirect; when the callback brings back a code, a second call completes the exchange.

![Triggers, the six-step flow and the local callback server](images/mcp_oauth.svg)

Triggers, the six-step flow and the local callback server

### Key points

- `adaptOAuthProvider()` wraps it as the transport's `AuthProvider`: concurrent 401s share one authorization; if the failing request's token was already replaced, it simply retries — a rotating refresh token cannot be used twice.
- A 403 `insufficient_scope` is a step-up: refresh is skipped and the scope requested is “granted ∪ challenged”.
- Recovery: `invalid_client` / `unauthorized_client` wipe all credentials and rerun once; `invalid_grant` wipes the tokens only and reruns once.
- Safety checks: the authorization server must support PKCE S256; `iss` is checked when a code comes back (RFC 9207); the protected resource must match the server URL; state is stored per exact serverUrl.

### How it works

1. The host implements or uses `McpOAuthProvider` (optionally with a persistent `McpOAuthStateStore`).
2. Use `adaptOAuthProvider(provider)` in the transport; when the user must sign in, requests fail with `McpOAuthAuthorizationRequiredError`.
3. Sign-in: `OAuthCallbackServer.listen()` → `authorizeMcp()` returns "REDIRECT" and opens the browser → receive the callback → call `authorizeMcp()` again with `authorizationCode`.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/mcp/src/oauth/flow.ts L468](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/oauth/flow.ts#L468) | `authorizeMcp()` | entry and recovery |
| [packages/mcp/src/oauth/flow.ts L339](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/oauth/flow.ts#L339) | `runFlow()` | the full flow |
| [packages/mcp/src/oauth/flow.ts L500](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/oauth/flow.ts#L500) | `adaptOAuthProvider()` | plugging into transports |
| [packages/mcp/src/oauth/discovery.ts L148](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/oauth/discovery.ts#L148) | `discoverOAuthServerInfo()` | metadata discovery |
| [packages/mcp/src/oauth/provider.ts L53](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/oauth/provider.ts#L53) | `McpOAuthProvider` | default provider |
| [packages/mcp/src/oauth/callback.ts L34](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/oauth/callback.ts#L34) | `OAuthCallbackServer` | loopback callback |

*08 Extensions*

## Content conversion and error types

> **Takeaway** `toLlmContent()` turns a `CallToolResult` into the two block kinds model APIs accept: text and images. Text, images and embedded text / image resources convert directly; audio, resource links and other binary resources become a one-line placeholder; a result with no content blocks but `structuredContent` yields its JSON.

![Mapping result content to model content, and the error types](images/mcp_content.svg)

Mapping result content to model content, and the error types

### Key points

- `LlmContent` has the same shape as `pi-ai`'s `TextContent` / `ImageContent`, yet `pi-mcp` does not depend on `pi-ai`.
- Errors are told apart by type: timeouts, aborts, closed connections, HTTP statuses (with two subclasses: auth required and session expired) and required sign-in. Apart from those two subclasses, all extend `Error` directly.
- `McpError` carries the JSON-RPC `code` and `data`; a handler that throws it can return any error code to the server.

### How it works

1. `callTool()` validates the result shape and defaults a missing `content` to `[]`.
2. `toLlmContent(result)` converts block by block; how to present `isError` is up to the caller.
3. Tell errors apart with `instanceof`: e.g. reconnect on `McpSessionExpiredError`.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/mcp/src/protocol/content.ts L112](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/protocol/content.ts#L112) | `toLlmContent()` | result → model content |
| [packages/mcp/src/protocol/content.ts L63](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/protocol/content.ts#L63) | `ContentBlock` | five block kinds |
| [packages/mcp/src/protocol/jsonrpc.ts L53](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/protocol/jsonrpc.ts#L53) | `McpError` | JSON-RPC error |
| [packages/mcp/src/transports/streamable-http.ts L169](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/transports/streamable-http.ts#L169) | `McpHttpError` | HTTP errors |
| [packages/mcp/src/oauth/errors.ts L50](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/oauth/errors.ts#L50) | `McpOAuthAuthorizationRequiredError` | sign-in required |

*09 Extensions*

## How pi uses it

> **Takeaway** `coding-agent`'s built-in MCP extension reads the global and trusted-project `mcp.json` (same shape as other MCP clients) plus servers extensions register with `pi.registerMcpServer()`, connects in the background, and registers tools as `mcp__<server>__<tool>`. The default exposure is `codemode`: MCP tools stay out of the model's tool declarations and are called from codemode scripts.

![Config sources, the runtime, tool naming and the four exposures](images/mcp_pi.svg)

Config sources, the runtime, tool naming and the four exposures

### Key points

- Four exposures: `codemode` (default), `deferred` (declared once `tool_search` loads them), `direct` (declared right away) and `hidden`; `toolExposure` overrides per tool.
- A project `mcp.json` cannot set `auth` — a repository must not choose where credentials go. A project entry with only enabled / exposure just overrides those fields of the global server of the same name.
- Connections never open a browser on their own: they use the stored token and refresh token; sign-in happens in `/mcp`, and credentials live in `<agent-dir>/mcp-auth.json`.
- Every MCP call runs through pi's tool pipeline, so `tool_call` / `tool_result` hooks and permission extensions apply as usual.

### How it works

1. `loadMcpConfig()`: global `mcp.json` → the trusted project's `.pi/mcp.json` → merge and validate.
2. `runtime.ts`: `command` → `StdioTransport`, `url` → `StreamableHttpTransport`; `new McpClient()` and `connect()`.
3. `createMcpToolName()` builds tool names (an 8-hex hash suffix when longer than 64 characters or clashing); resources go through `list_mcp_resources` and two other tools.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/coding-agent/src/extensions/mcp/index.ts L315](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/extensions/mcp/index.ts#L315) | `createMcpExtension()` | extension entry |
| [packages/coding-agent/src/extensions/mcp/config.ts L138](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/extensions/mcp/config.ts#L138) | `loadMcpConfig()` | reading mcp.json |
| [packages/coding-agent/src/extensions/mcp/runtime.ts L132](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/extensions/mcp/runtime.ts#L132) | `StdioTransport` | choosing a transport |
| [packages/mcp/src/naming.ts L18](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/src/naming.ts#L18) | `createMcpToolName()` | tool naming |
| [packages/coding-agent/src/core/mcp-servers.ts L62](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/mcp-servers.ts#L62) | `McpExposure` | four exposures |
| [packages/coding-agent/src/extensions/mcp/oauth.ts L10](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/extensions/mcp/oauth.ts#L10) | `mcp-auth.json` | credential storage |

*10 Extensions*

## Extension points

**`McpTransport`** Implement start / send / close and three listeners to add a transport.

**`AuthProvider`** token() plus an optional onUnauthorized(): any auth scheme.

**`OAuthClientProvider · McpOAuthStateStore`** Customise how OAuth state is stored and how redirects happen.

**`client.setRequestHandler(method, fn)`** Answer requests from the server (e.g. sampling, elicitation).

**`client.onNotification(method, fn)`** Listen for notifications such as list_changed.

**`McpClientOptions.roots`** Declare the roots capability and provide the roots.

**`createInMemoryTransportPair()`** ./testing: test a client and a server in one process.

*11 Extensions*

## Tests

> **Takeaway** One test file per area: the client (handshake, requests, paging, cancellation), content conversion, the OAuth flow, stdio child processes and Streamable HTTP; most run end to end over the in-memory transport, a fixture child process or a local HTTP server.

| Test file | cases |
| --- | --- |
| [packages/mcp/test/client.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/test/client.test.ts) | 35 |
| [packages/mcp/test/streamable-http.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/test/streamable-http.test.ts) | 30 |
| [packages/mcp/test/sign-in.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/test/sign-in.test.ts) | 26 |
| [packages/mcp/test/oauth.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/test/oauth.test.ts) | 15 |
| [packages/mcp/test/pipe.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/test/pipe.test.ts) | 15 |
| [packages/mcp/test/auth-provider.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/test/auth-provider.test.ts) | 8 |
| [packages/mcp/test/http-headers.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/test/http-headers.test.ts) | 8 |
| [packages/mcp/test/config.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/test/config.test.ts) | 7 |
| [packages/mcp/test/loopback.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/test/loopback.test.ts) | 6 |
| [packages/mcp/test/naming.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/test/naming.test.ts) | 6 |
| [packages/mcp/test/input-schema.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/test/input-schema.test.ts) | 4 |
| [packages/mcp/test/lines.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/test/lines.test.ts) | 4 |
| [packages/mcp/test/model-content.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/test/model-content.test.ts) | 4 |
| [packages/mcp/test/output-limit.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/test/output-limit.test.ts) | 4 |
| [packages/mcp/test/stdio.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/test/stdio.test.ts) | 3 |
| [packages/mcp/test/config-schema.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/test/config-schema.test.ts) | 2 |
| [packages/mcp/test/content.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/test/content.test.ts) | 2 |
| [packages/mcp/test/result-schema.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/mcp/test/result-schema.test.ts) | 2 |

Cases = occurrences of `it(` / `test(` in the source (static count; tests were not run).

*12 Extensions*

## Cross-links

### [coding-agent](https://pi-analysis-apv.pages.dev/blog/coding-agent/)

the built-in MCP extension: mcp.json, exposure, /mcp and OAuth sign-in

Done

### [codemode](https://pi-analysis-apv.pages.dev/blog/codemode/)

MCP tools are called from codemode scripts by default

Done

## Also see

- [▶ Package slides (10)](https://pi-analysis-apv.pages.dev/code/v1.10.0/packages/mcp/slides.html)
- [GitHub · packages/mcp · v1.10.0](https://github.com/earendil-works/pi/tree/v1.10.0/packages/mcp)
