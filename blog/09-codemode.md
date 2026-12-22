# codemode

沙箱化 JavaScript 执行：唯一能力是调用注入的工具。

| | |
| --- | --- |
| 图 | 8 |
| 阅读 | 约 6 分钟 / 13 min |
| 交互版 | [打开](https://pi-analysis-apv.pages.dev/code/v1.10.0/packages/codemode/index.html) |
| 长文版 | [打开](https://pi-analysis-apv.pages.dev/blog/codemode/) |
| 版本 | Pi v1.10.0 (`23b38e6`) |

| | |
| --- | --- |
| 版本 | 1.10.0 |
| 源文件 | 18 |
| 源码行 | 4,248 |
| 测试文件 | 8 |
| 测试用例 | 151 |
| 导出路径 | 8 |

**依赖** 无内部依赖 **被依赖** [coding-agent](https://pi-analysis-apv.pages.dev/blog/coding-agent/) [durable](https://pi-analysis-apv.pages.dev/blog/durable/) [p4](https://pi-analysis-apv.pages.dev/blog/p4/)

> **这个包是什么** `pi-codemode` 让模型写一段 JavaScript 来调用工具，而不是一次调用一个工具。脚本跑在 worker 线程里的 QuickJS 虚拟机（独立的 wasm 实例）中，唯一的能力就是宿主注入的工具与 globals——没有计时器、网络、文件系统或模块。包里还有把 JSON Schema 渲染成 TypeScript 声明的工具，好让模型知道怎么调用。

共 4,248 行 TypeScript，唯一的运行时依赖是 `quickjs-wasi`；不依赖其他 pi 包。pi 内只有 `coding-agent` 的 `codemode` 工具（1,524 行）使用它，而它又是 MCP 工具的默认调用方式。

*01 Extensions*

## 模块结构

> **一句话结论** 三块：宿主侧（`runtime/host.ts` 的 `CodemodeSandbox`、消息协议、wasm 加载）、沙箱内（`runtime/worker.ts` 与在 VM 里执行的 `prelude-source.ts`）、给模型看的文本（`declarations.ts`、`source.ts`、`names.ts`）。一次执行的状态在 `runtime/execution.ts`，QuickJS 驱动在 `runtime/vm.ts`。

![宿主、沙箱内与给模型看的三组模块](images/cm_arch.svg)

宿主、沙箱内与给模型看的三组模块

### 要点

- 最大的文件是 `runtime/prelude-source.ts`：它是一段字符串形式的 JavaScript，在 VM 里搭出 `tools`、`text()`、`store()` 等全部脚本 API。
- `./declarations` 与 `./source` 不加载 wasm，宿主可以只用它们生成工具描述或校验脚本，而不启动沙箱。
- `./worker` 单独导出，是为了打包场景：打包后的宿主把它作为独立入口，再通过 `workerUrl` 传给沙箱。

### 工作原理

1. `new CodemodeSandbox({ tools, globals, timeoutMs, memoryLimitBytes })`。
2. `renderDeclarations({ tools, globals })` 生成放进工具描述的 TypeScript。
3. `parseCodemodeSource(input)` 拆出可选的 `// @options:` 行，再 `sandbox.execute(code, { signal, store })`。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/codemode/src/index.ts L14](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/index.ts#L14) | `export …` | 包入口 |
| [packages/codemode/src/runtime/host.ts L84](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/host.ts#L84) | `CodemodeSandbox` | 沙箱 |
| [packages/codemode/src/runtime/worker.ts L21](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/worker.ts#L21) | `worker main()` | worker 入口 |
| [packages/codemode/src/runtime/prelude-source.ts L56](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/prelude-source.ts#L56) | `PRELUDE_SOURCE` | VM 内的 API |
| [packages/codemode/src/wasm.ts L21](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/wasm.ts#L21) | `loadQuickJSWasm()` | wasm 加载 |

*02 Extensions*

## 公共 API

> **一句话结论** 8 个导入路径。根入口从 10 个模块重新导出 27 个值和 32 个类型；核心只有一个类 `CodemodeSandbox`，其余是声明渲染、源码解析、限额常量和类型。

| 导入路径 | 目标 | 说明 |
| --- | --- | --- |
| `@earendil-works/pi-codemode` | `./dist/index.js` | 沙箱、类型、声明渲染、源码解析与限额 |
| `@earendil-works/pi-codemode/declarations` | `./dist/declarations.js` | 只有声明渲染，不加载 wasm |
| `@earendil-works/pi-codemode/names` | `./dist/names.js` | 工具名变成合法标识符 |
| `@earendil-works/pi-codemode/discovery` | `./dist/discovery.js` | 按名字找到工具 |
| `@earendil-works/pi-codemode/source` | `./dist/source.js` | 只有源码解析与语法 |
| `@earendil-works/pi-codemode/portable` | `./dist/portable.js` | 可移植的再导出 |
| `@earendil-works/pi-codemode/cloudflare` | `./dist/cloudflare.js` | Cloudflare 上的运行时 |
| `@earendil-works/pi-codemode/worker` | `./dist/runtime/worker.js` | worker 入口，供打包时单独引用 |

[package.json · exports L8](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/package.json#L8)

### 常用导出

| 模块 | 常用导出 | 用途 |
| --- | --- | --- |
| [packages/codemode/src/runtime/host.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/host.ts) | [`CodemodeSandbox`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/host.ts#L84) | 沙箱：execute(code) |
| [packages/codemode/src/types.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/types.ts) | [`CodemodeTool`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/types.ts#L14) [`CodemodeResult`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/types.ts#L94) | 工具与结果 |
| [packages/codemode/src/declarations.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/declarations.ts) | [`renderDeclarations`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/declarations.ts#L45) [`renderToolSignature`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/declarations.ts#L76) [`schemaToType`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/declarations.ts#L210) | 给模型的 TypeScript |
| [packages/codemode/src/source.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/source.ts) | [`parseCodemodeSource`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/source.ts#L101) [`CODEMODE_SOURCE_GRAMMAR`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/source.ts#L22) | @options 与 Lark 语法 |
| [packages/codemode/src/names.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/names.ts) | [`toCodemodeIdentifier`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/names.ts#L7) | 工具名 → 标识符 |
| [packages/codemode/src/runtime/prelude-source.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/prelude-source.ts) | [`MAX_OUTPUT_CHARS`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/prelude-source.ts#L50) [`MAX_STORE_VALUE_CHARS`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/prelude-source.ts#L42) | 脚本限额 |

### index.ts 的全部导出（按来源模块）

**展开全部 10 个来源模块** 27 values 32 types

| 来源模块 | 值导出 | 类型导出 |
| --- | --- | --- |
| [packages/codemode/src/declarations.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/declarations.ts) | `DEFAULT_INPUT_SCHEMA_MAX_CHARS` `describeToolOutput` `renderDeclarations` `renderToolOutputType` `renderToolSample` `renderToolSignature` `resolveSchemaRef` `schemaToType` | `RenderDeclarationsOptions` |
| [packages/codemode/src/names.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/names.ts) | `comparableName` `findToolNamed` `pendingNamespaceOf` `toCodemodeIdentifier` | — |
| [packages/codemode/src/runtime/execution.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/execution.ts) | `CodemodeSandboxBase` | — |
| [packages/codemode/src/runtime/host.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/host.ts) | `CodemodeSandbox` | — |
| [packages/codemode/src/runtime/inline.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/inline.ts) | `DEFAULT_INTERRUPT_BUDGET` `InlineCodemodeSandbox` | `InlineCodemodeSandboxOptions` |
| [packages/codemode/src/runtime/prelude-source.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/prelude-source.ts) | `MAX_OUTPUT_CHARS` `MAX_OUTPUT_ITEMS` `MAX_STORE_TOTAL_CHARS` `MAX_STORE_VALUE_CHARS` | — |
| [packages/codemode/src/runtime/remote.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/remote.ts) | `RemoteCodemodeSandbox` `serveCodemodeRemote` | `CodemodeRemote` `CodemodeRemoteExchange` `CodemodeRemoteMessage` `CodemodeRemoteReply` `CodemodeRemoteRequest` `CodemodeServeOptions` `RemoteCodemodeSandboxOptions` |
| [packages/codemode/src/source.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/source.ts) | `CODEMODE_OPTIONS_PREFIX` `CODEMODE_SOURCE_GRAMMAR` `CodemodeSourceError` `parseCodemodeSource` | `CodemodeSourceOptions` `ParsedCodemodeSource` |
| [packages/codemode/src/types.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/types.ts) | — | `CodemodeCall` `CodemodeCallStatus` `CodemodeDeclaredGlobal` `CodemodeDeclaredTool` `CodemodeDuring` `CodemodeError` `CodemodeErrorKind` `CodemodeExecuteOptions` `CodemodeHostCall` `CodemodeJsonSchema` +10 |
| [packages/codemode/src/wasm.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/wasm.ts) | `loadQuickJSWasm` | `CodemodeWasmModule` |

由构建脚本解析 `export { … } from` 语句生成。

*03 Extensions*

## 三层隔离

> **一句话结论** 宿主线程只持有工具表；每次 `execute()` 新建一个 worker 线程，worker 里再创建一个 QuickJS 虚拟机。VM 是独立的 wasm 实例，和宿主的 JavaScript 世界没有共享对象——脚本能做的唯一一件事，就是通过 prelude 闭包里的 `bridge` 请求宿主调用某个工具。

![宿主线程、worker 线程与 QuickJS 虚拟机](images/cm_sandbox.svg)

宿主线程、worker 线程与 QuickJS 虚拟机

### 要点

- worker 的存在是为了不让空转的脚本卡住宿主线程；每次执行都用新 worker，失控的脚本直接被 `terminate()`，不会影响下一次。
- 结束时宿主先把共享的 4 字节 `interrupt` 置 1，再 `terminate()`：VM 的中断处理器会轮询它，因为 Bun 的 `worker.terminate()` 停不住在 wasm 里空转的线程（见 `runtime/protocol.ts`）。
- `maxStackSize` 让深递归变成可捕获的 `RangeError` 而不是 wasm 陷阱；QuickJS 自己写到 fd 1/2 的诊断被丢弃，不会弄乱宿主的 TUI。
- prelude 在脚本运行前冻结所有内建对象，因为它和脚本共用这些对象：被篡改的 `toJSON` 否则可能让 prelude 向宿主发出错误的数据。

### 工作原理

1. 宿主：`new Worker(workerUrl, { workerData })`，workerData 带上编译好的 wasm 模块（结构化克隆时共享代码）。
2. worker：`QuickJS.create({ memoryLimit, maxStackSize, interruptHandler, wasi })` → `vm.newFunction("bridge")` → 求值 prelude。
3. prelude 返回 `{ settle, run, stalled }`，worker 用它们驱动脚本。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/codemode/src/runtime/execution.ts L193](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/execution.ts#L193) | `Execution` | 一次执行 |
| [packages/codemode/src/runtime/host.ts L60](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/host.ts#L60) | `interrupt` | 中断标志 |
| [packages/codemode/src/runtime/vm.ts L170](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/vm.ts#L170) | `QuickJS.create()` | 创建 VM |
| [packages/codemode/src/runtime/vm.ts L133](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/vm.ts#L133) | `discardOutput()` | 丢弃引擎输出 |
| [packages/codemode/src/runtime/prelude-source.ts L66](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/prelude-source.ts#L66) | `lockdown()` | 冻结内建对象 |

*04 Extensions*

## 一次执行

> **一句话结论** `execute(code)` 复制当前的工具表，启动计时器（默认 300,000 ms，包括工具耗时），加载 wasm，再启动 worker。worker 创建 VM、求值 prelude、把脚本包进 `async` 函数后运行。结局只有五种：成功，或 `script`、`timeout`、`aborted`、`sandbox` 四类错误；`finish()` 只执行一次。

![一次 execute() 的步骤与五种结局](images/cm_exec.svg)

一次 execute() 的步骤与五种结局

### 要点

- VM 里没有计时器和 I/O：如果脚本没结束、又没有挂起的工具调用，它就永远不会结束——`stalled()` 在每次 drain 后检查这种情况并立即判失败。
- 脚本包装成 `(async (tools, console) => {<code>\n})`，前缀和脚本同在第一行，所以报错的行号与脚本原文一致。
- `execute()` 不会因为脚本失败而 reject，失败以 `{ ok: false }` 返回，并保留失败前的 output 与 calls。
- `loadQuickJSWasm()` 每个路径只读取并编译一次；加载失败的 Promise 会被移出缓存，下次重试。

### 工作原理

1. `execute(code, { signal, timeoutMs, store })` → `new Execution(…)`：计时器、abort 监听、等待 wasm。
2. `start()` → `new Worker()`；监听 message / error / exit。
3. 收到 `done` 后先解码值与 store 写入，再 `finish()`：中止 pending 调用 → 置 interrupt → terminate → resolve。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/codemode/src/runtime/execution.ts L517](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/execution.ts#L517) | `execute()` | 入口 |
| [packages/codemode/src/runtime/execution.ts L49](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/execution.ts#L49) | `DEFAULT_TIMEOUT_MS` | 默认截止时间 |
| [packages/codemode/src/runtime/execution.ts L426](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/execution.ts#L426) | `finish()` | 唯一的结束点 |
| [packages/codemode/src/runtime/vm.ts L160](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/vm.ts#L160) | `startVm()` | 脚本包装 |
| [packages/codemode/src/runtime/prelude-source.ts L609](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/prelude-source.ts#L609) | `stalled()` | 死等检测 |
| [packages/codemode/src/types.ts L59](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/types.ts#L59) | `CodemodeErrorKind` | 4 类错误 |

*05 Extensions*

## 一次工具调用的往返

> **一句话结论** `await tools.x(args)` 在 VM 里变成 `bridge("call", id, name, argsJson)`，worker 把它转成 `postMessage`，宿主的 `Execution` 查到工具、执行、把结果以 `result` 消息送回，worker 调用 `settle(id)` 并运行挂起的任务，脚本从 `await` 处继续。两边之间只有 JSON 字符串。

![一次工具调用在 VM、worker 与宿主之间的往返](images/cm_bridge.svg)

一次工具调用在 VM、worker 与宿主之间的往返

### 要点

- 工具抛出的错误在脚本里变成同一条消息的 `Error`；返回值必须可 JSON 序列化。
- `result.calls` 记录每次工具调用：先记为 `cancelled`，完成后改成 `ok` 或 `error` 并记下耗时——脚本结束时仍未完成的调用保持 `cancelled`。
- `tools` 是一个代理：访问不存在的工具名会抛 `TypeError`，列出相近的名字（或在不超过 20 个工具时列出全部）。
- globals（如 `searchTools`）走同一条路径，只是 `target: "global"`，且不记入 `calls`。

### 工作原理

1. prelude：`caller("call", name)` 生成函数 → JSON.stringify 参数 → `bridge()` → 返回挂进 `pending` 的 Promise。
2. 宿主：`handleCall()` → `tool.execute(JSON.parse(args), { signal })` → `post({ type: "result", id, ok, payload })`。
3. worker：`settle(id, ok, payload)` → `drain()`。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/codemode/src/runtime/protocol.ts L45](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/protocol.ts#L45) | `WorkerToHostMessage` | worker → 宿主 |
| [packages/codemode/src/runtime/protocol.ts L64](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/protocol.ts#L64) | `HostToWorkerMessage` | 宿主 → worker |
| [packages/codemode/src/runtime/execution.ts L386](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/execution.ts#L386) | `handleCall()` | 执行工具 |
| [packages/codemode/src/runtime/vm.ts L254](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/vm.ts#L254) | `bridge` | VM 内的桥 |
| [packages/codemode/src/runtime/prelude-source.ts L20](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/prelude-source.ts#L20) | `settle()` | 恢复脚本 |

*06 Extensions*

## 脚本 API 与限额

> **一句话结论** 脚本能用的只有：`tools` 与 `ALL_TOOLS`、输出函数 `text()` / `image()` / `console.*`、`exit()`、同步的 `store()` / `load()`、宿主配置的 globals，以及 `return`。输出、store 都有硬限额，超出时在脚本里抛错——宿主会一直保存输出直到脚本结束，没有限额的循环打印会拖垮宿主内存。

![脚本 API、硬限额、锁定与保留名](images/cm_prelude.svg)

脚本 API、硬限额、锁定与保留名

### 要点

- `image()` 接受 base64 的 `data:` URL、`{ image_url }` 对象或 MCP 的 `ImageContent` 块，并且只认 PNG、JPEG、GIF、WebP。
- `store()` / `load()` 作用于传入的 JSON 快照；成功的执行把写入作为 `storeWrites` 交还宿主，持久化由宿主决定。
- 冻结内建对象会破坏“在实例上覆盖原型属性”的普通写法，所以 `name`、`message`、`toJSON` 等常见属性被改成访问器，`this.name = …` 依然可用。

### 工作原理

1. 宿主注册 globals 时，名字必须是标识符或 `ns.member`，且不能与保留名冲突。
2. `ns.member` 形式的 globals 被收进一个冻结的 `ns` 对象。
3. `spread: true` 的 global 收到全部参数组成的数组，而不是第一个参数。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/codemode/src/runtime/prelude-source.ts L50](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/prelude-source.ts#L50) | `MAX_OUTPUT_CHARS` | 输出上限 |
| [packages/codemode/src/runtime/prelude-source.ts L42](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/prelude-source.ts#L42) | `MAX_STORE_VALUE_CHARS` | store 上限 |
| [packages/codemode/src/runtime/prelude-source.ts L503](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/prelude-source.ts#L503) | `image()` | 图片输出 |
| [packages/codemode/src/runtime/prelude-source.ts L386](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/prelude-source.ts#L386) | `store()` | store |
| [packages/codemode/src/runtime/execution.ts L51](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/execution.ts#L51) | `RESERVED_GLOBALS` | 保留名 |

*07 Extensions*

## 公共类型与源码格式

> **一句话结论** `CodemodeTool` 只要 `name` 和 `execute(args, { signal })`；schema 只用来渲染声明，值不会被校验。`CodemodeResult` 是一个按 `ok` 区分的联合：成功带 `value` 与 `storeWrites`，失败带 `CodemodeError`；两者都带 `output` 与 `calls`。脚本源码可以以一行 `// @options:` 开头。

![公共类型与 @options 源码格式](images/cm_types.svg)

公共类型与 @options 源码格式

### 要点

- `@options` 只认 `max_output_tokens` 与 `timeout_ms` 两个字段；该行被替换为空行，行号不变。
- `CODEMODE_SOURCE_GRAMMAR` 是一份 Lark 语法，给支持语法约束采样的模型：脚本可以直接按原文生成，而不是转义成 JSON 字符串。
- 工具的 `signal` 在脚本结束（包括没被 await 的调用）、超时、调用方中止或沙箱关闭时触发。

### 工作原理

1. `parseCodemodeSource(input)` → `{ code, options }`；坏的 options → `CodemodeSourceError`。
2. 把 `options.timeoutMs` 传给 `execute()`，`maxOutputTokens` 由宿主自己执行截断。
3. 检查 `result.ok`，再读 `value` / `error`、`output` 与 `calls`。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/codemode/src/types.ts L14](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/types.ts#L14) | `CodemodeTool` | 工具 |
| [packages/codemode/src/types.ts L94](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/types.ts#L94) | `CodemodeResult` | 结果 |
| [packages/codemode/src/types.ts L135](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/types.ts#L135) | `CodemodeSandboxOptions` | 沙箱选项 |
| [packages/codemode/src/source.ts L101](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/source.ts#L101) | `parseCodemodeSource()` | 源码解析 |
| [packages/codemode/src/source.ts L22](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/source.ts#L22) | `CODEMODE_SOURCE_GRAMMAR` | Lark 语法 |

*08 Extensions*

## TypeScript 声明

> **一句话结论** 模型通过 TypeScript 声明学会调用工具：`renderDeclarations()` 把每个工具渲染成 `declare const tools` 的一个成员 `name(args: T): Promise<R>;`，描述变成文档注释，`schemaToType()` 把 JSON Schema 转成类型。MCP 风格的输出 schema 渲染成 `CallToolResult<T>`。

![从 JSON Schema 到 TypeScript 声明](images/cm_decl.svg)

从 JSON Schema 到 TypeScript 声明

### 要点

- 工具名中不合法的标识符字符变成 `_`（`toCodemodeIdentifier`），所以 `my-tool` 在脚本里是 `tools.my_tool`；原名 `tools["my-tool"]` 同样可用。
- 渲染有上限：输入类型超过 16,000 个字符整个变成 `unknown`；本地 `$ref` 每个 schema 最多展开 32 次，递归引用变成 `unknown`。
- 用到 `CallToolResult<T>` 时要把 `MCP_TYPESCRIPT_PREAMBLE`（MCP 结果类型的定义）一起放进描述。

### 工作原理

1. `renderToolSignature(tool)`：输入类型 + `renderToolOutputType(outputSchema)`。
2. `mcpStructuredContentSchema()` 识别 MCP 结果 schema（content 数组、布尔 isError、对象 _meta）。
3. `renderToolSample()` 输出“描述 + 单个工具的声明”，用于工具列表与 `ALL_TOOLS` 条目。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/codemode/src/declarations.ts L45](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/declarations.ts#L45) | `renderDeclarations()` | 整体声明 |
| [packages/codemode/src/declarations.ts L76](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/declarations.ts#L76) | `renderToolSignature()` | 单个工具 |
| [packages/codemode/src/declarations.ts L210](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/declarations.ts#L210) | `schemaToType()` | Schema → 类型 |
| [packages/codemode/src/declarations.ts L3](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/declarations.ts#L3) | `toCodemodeIdentifier` | 名字再导出 |
| [packages/codemode/src/names.ts L7](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/names.ts#L7) | `toCodemodeIdentifier()` | 名字 → 标识符 |

*09 Extensions*

## 在 pi 中的使用

> **一句话结论** `coding-agent` 把它包装成 `codemode` 工具：模型写脚本，脚本里的每次嵌套调用都经过 agent 循环的工具管线（校验、钩子、权限），而只有脚本自己的输出回到模型。pi 还注入 `searchTools()`、`describeTool()`、`describeNamespace()` 与 `models.*`，并把 `store()` 写入保存为会话条目。

![codemode 工具：嵌套调用、globals 与 store 条目](images/cm_pi.svg)

codemode 工具：嵌套调用、globals 与 store 条目

### 要点

- 脚本可调用 loadout 中所有可调用的工具（包括 deferred 与 codemode 曝光的工具——MCP 工具默认在此），只有 `codemode` 自己除外。它是 `model-only`，脚本不能再启动脚本。
- 嵌套结果交给脚本时：有 `outputSchema` 的工具给 `structuredContent`（带 `isError` 的 MCP 结果也一样），其他工具给文本，失败则 reject。
- `store()` 写入成为 `codemode-store` 自定义条目；下次执行前从根到当前叶子重放，所以每个分支只看到自己路径上的值。
- 沙箱在第一次调用时才加载（worker 与 wasm），启动时没有成本；超时只来自脚本的 `timeout_ms`，否则不限。

### 工作原理

1. `createCodemodeExtension()` 注册不激活的 `codemode` 工具；`--tools`、`defaultTools`、`setActiveTools()` 或 MCP 扩展激活它。
2. 激活时 `prepareCodemodeLoadout()` 用可调用工具的声明替换描述（`inlineBudget` 控制内联多少；`mode: "only"` 列出全部可调用工具，并从请求中去掉激活的 direct 工具的声明）。
3. `executeCodemode()`：解析源码 → `new CodemodeSandbox({ tools, globals })` → `execute(code, { signal, store })` → 截断输出、追加 store 条目。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/coding-agent/src/extensions/codemode/index.ts L37](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/extensions/codemode/index.ts#L37) | `createCodemodeExtension()` | 扩展入口 |
| [packages/coding-agent/src/extensions/codemode/tool.ts L244](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/extensions/codemode/tool.ts#L244) | `createCodemodeToolDefinition()` | 工具定义 |
| [packages/coding-agent/src/extensions/codemode/tool.ts L222](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/extensions/codemode/tool.ts#L222) | `prepareCodemodeLoadout()` | 描述与模式 |
| [packages/coding-agent/src/extensions/codemode/execute.ts L578](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/extensions/codemode/execute.ts#L578) | `ctx.executeTool()` | 嵌套调用 |
| [packages/coding-agent/src/extensions/codemode/execute.ts L841](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/extensions/codemode/execute.ts#L841) | `createDiscoveryGlobals()` | searchTools 等 |
| [packages/coding-agent/src/extensions/codemode/tool.ts L51](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/extensions/codemode/tool.ts#L51) | `CODEMODE_STORE_ENTRY_TYPE` | store 条目 |

*10 Extensions*

## 扩展点

**`CodemodeTool`** name + execute(args, { signal })：脚本里的 tools.<id>。

**`globals`** 顶层函数或 ns.member，如 pi 的 searchTools、models.*。

**`execute(code, { store })`** 传入 load() 的快照，取回 storeWrites 自行持久化。

**`renderDeclarations() · renderToolSample()`** 自己组织给模型的工具描述。

**`CODEMODE_SOURCE_GRAMMAR`** 给支持语法约束的 provider，让脚本按原文生成。

**`wasm · workerUrl`** 打包或 Bun 编译时自带 wasm 与 worker 入口。

**`timeoutMs · memoryLimitBytes`** 每个沙箱或每次执行的资源上限。

*11 Extensions*

## 测试

> **一句话结论** 三个测试文件：沙箱（真实的 worker 与 QuickJS，覆盖工具调用、超时、中止、限额与锁定）、声明渲染与源码解析。

| 测试文件 | 用例 |
| --- | --- |
| [packages/codemode/test/sandbox.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/test/sandbox.test.ts) | 60 |
| [packages/codemode/test/declarations.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/test/declarations.test.ts) | 21 |
| [packages/codemode/test/discovery.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/test/discovery.test.ts) | 18 |
| [packages/codemode/test/deterministic.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/test/deterministic.test.ts) | 17 |
| [packages/codemode/test/ranking.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/test/ranking.test.ts) | 17 |
| [packages/codemode/test/portable.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/test/portable.test.ts) | 7 |
| [packages/codemode/test/worker-lifetime.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/test/worker-lifetime.test.ts) | 6 |
| [packages/codemode/test/source.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/test/source.test.ts) | 5 |

用例数 = 源码中 `it(` / `test(` 的出现次数（静态统计，不运行测试）。

*12 Extensions*

## 交叉链接

### [coding-agent](https://pi-analysis-apv.pages.dev/blog/coding-agent/)

codemode 工具：嵌套调用、globals、store 条目与模式

已完成

### [mcp](https://pi-analysis-apv.pages.dev/blog/mcp/)

MCP 工具默认只能从 codemode 脚本调用

已完成

## 延伸

- [▶ 本包演示（10 页）](https://pi-analysis-apv.pages.dev/code/v1.10.0/packages/codemode/slides.html)
- [GitHub · packages/codemode · v1.10.0](https://github.com/earendil-works/pi/tree/v1.10.0/packages/codemode)

---

# English

Sandboxed JavaScript execution where the only capability is calling injected tools.

*8 diagrams · 13 min · [Interactive](https://pi-analysis-apv.pages.dev/code/v1.10.0/packages/codemode/index.html) · [Blog](https://pi-analysis-apv.pages.dev/blog/codemode/)*

| | |
| --- | --- |
| version | 1.10.0 |
| src files | 18 |
| src LOC | 4,248 |
| test files | 8 |
| test cases | 151 |
| export paths | 8 |

**Depends on** no internal deps **Used by** [coding-agent](https://pi-analysis-apv.pages.dev/blog/coding-agent/) [durable](https://pi-analysis-apv.pages.dev/blog/durable/) [p4](https://pi-analysis-apv.pages.dev/blog/p4/)

> **What this package is** `pi-codemode` lets the model write a piece of JavaScript that calls tools, instead of calling one tool at a time. The script runs in a QuickJS VM (a separate wasm instance) inside a worker thread, and its only capability is the tools and globals the host injects — no timers, network, filesystem or modules. The package also renders JSON Schemas as TypeScript declarations so the model knows how to call them.

4,248 lines of TypeScript; the only runtime dependency is `quickjs-wasi`, and no other pi package. Inside pi, only `coding-agent`'s `codemode` tool (1,524 lines) uses it — which in turn is the default way MCP tools are called.

*01 Extensions*

## Module structure

> **Takeaway** Three blocks: the host side (`CodemodeSandbox` in `runtime/host.ts`, the message protocol, wasm loading), one run's state in `runtime/execution.ts`, the sandbox (`runtime/vm.ts` and `prelude-source.ts`, which runs inside the VM), and model-facing text (`declarations.ts`, `source.ts`, `names.ts`).

![Host, in-sandbox and model-facing module groups](images/cm_arch.svg)

Host, in-sandbox and model-facing module groups

### Key points

- The largest file is `runtime/prelude-source.ts`: JavaScript held in a string that builds the whole script API — `tools`, `text()`, `store()` and the rest — inside the VM.
- `./declarations` and `./source` do not load wasm, so a host can generate tool descriptions or validate scripts without starting a sandbox.
- `./worker` is exported separately for bundling: a bundled host makes it a separate entry and passes it to the sandbox as `workerUrl`.

### How it works

1. `new CodemodeSandbox({ tools, globals, timeoutMs, memoryLimitBytes })`.
2. `renderDeclarations({ tools, globals })` produces the TypeScript that goes into the tool description.
3. `parseCodemodeSource(input)` splits off an optional `// @options:` line, then `sandbox.execute(code, { signal, store })`.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/codemode/src/index.ts L14](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/index.ts#L14) | `export …` | package entry |
| [packages/codemode/src/runtime/host.ts L84](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/host.ts#L84) | `CodemodeSandbox` | the sandbox |
| [packages/codemode/src/runtime/worker.ts L21](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/worker.ts#L21) | `worker main()` | worker entry |
| [packages/codemode/src/runtime/prelude-source.ts L56](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/prelude-source.ts#L56) | `PRELUDE_SOURCE` | the in-VM API |
| [packages/codemode/src/wasm.ts L21](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/wasm.ts#L21) | `loadQuickJSWasm()` | wasm loading |

*02 Extensions*

## Public API

> **Takeaway** 8 import paths. The root re-exports 27 values and 32 types from 10 modules; the core is a single class, `CodemodeSandbox`, and the rest is declaration rendering, source parsing, limit constants and types.

| Import path | Target | Notes |
| --- | --- | --- |
| `@earendil-works/pi-codemode` | `./dist/index.js` | the sandbox, types, declaration rendering, source parsing and limits |
| `@earendil-works/pi-codemode/declarations` | `./dist/declarations.js` | declaration rendering only, no wasm |
| `@earendil-works/pi-codemode/names` | `./dist/names.js` | tool names as legal identifiers |
| `@earendil-works/pi-codemode/discovery` | `./dist/discovery.js` | find a tool by name |
| `@earendil-works/pi-codemode/source` | `./dist/source.js` | source parsing and grammar only |
| `@earendil-works/pi-codemode/portable` | `./dist/portable.js` | the portable re-exports |
| `@earendil-works/pi-codemode/cloudflare` | `./dist/cloudflare.js` | the Cloudflare runtime |
| `@earendil-works/pi-codemode/worker` | `./dist/runtime/worker.js` | the worker entry, referenced separately when bundling |

[package.json · exports L8](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/package.json#L8)

### Key exports

| Module | Key exports | Use |
| --- | --- | --- |
| [packages/codemode/src/runtime/host.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/host.ts) | [`CodemodeSandbox`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/host.ts#L84) | the sandbox: execute(code) |
| [packages/codemode/src/types.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/types.ts) | [`CodemodeTool`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/types.ts#L14) [`CodemodeResult`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/types.ts#L94) | tools and results |
| [packages/codemode/src/declarations.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/declarations.ts) | [`renderDeclarations`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/declarations.ts#L45) [`renderToolSignature`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/declarations.ts#L76) [`schemaToType`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/declarations.ts#L210) | TypeScript for the model |
| [packages/codemode/src/source.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/source.ts) | [`parseCodemodeSource`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/source.ts#L101) [`CODEMODE_SOURCE_GRAMMAR`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/source.ts#L22) | @options and the Lark grammar |
| [packages/codemode/src/names.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/names.ts) | [`toCodemodeIdentifier`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/names.ts#L7) | tool name → identifier |
| [packages/codemode/src/runtime/prelude-source.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/prelude-source.ts) | [`MAX_OUTPUT_CHARS`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/prelude-source.ts#L50) [`MAX_STORE_VALUE_CHARS`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/prelude-source.ts#L42) | script limits |

### Every index.ts export, by source module

**Show all 10 source modules** 27 values 32 types

| Source module | Value exports | Type exports |
| --- | --- | --- |
| [packages/codemode/src/declarations.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/declarations.ts) | `DEFAULT_INPUT_SCHEMA_MAX_CHARS` `describeToolOutput` `renderDeclarations` `renderToolOutputType` `renderToolSample` `renderToolSignature` `resolveSchemaRef` `schemaToType` | `RenderDeclarationsOptions` |
| [packages/codemode/src/names.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/names.ts) | `comparableName` `findToolNamed` `pendingNamespaceOf` `toCodemodeIdentifier` | — |
| [packages/codemode/src/runtime/execution.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/execution.ts) | `CodemodeSandboxBase` | — |
| [packages/codemode/src/runtime/host.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/host.ts) | `CodemodeSandbox` | — |
| [packages/codemode/src/runtime/inline.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/inline.ts) | `DEFAULT_INTERRUPT_BUDGET` `InlineCodemodeSandbox` | `InlineCodemodeSandboxOptions` |
| [packages/codemode/src/runtime/prelude-source.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/prelude-source.ts) | `MAX_OUTPUT_CHARS` `MAX_OUTPUT_ITEMS` `MAX_STORE_TOTAL_CHARS` `MAX_STORE_VALUE_CHARS` | — |
| [packages/codemode/src/runtime/remote.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/remote.ts) | `RemoteCodemodeSandbox` `serveCodemodeRemote` | `CodemodeRemote` `CodemodeRemoteExchange` `CodemodeRemoteMessage` `CodemodeRemoteReply` `CodemodeRemoteRequest` `CodemodeServeOptions` `RemoteCodemodeSandboxOptions` |
| [packages/codemode/src/source.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/source.ts) | `CODEMODE_OPTIONS_PREFIX` `CODEMODE_SOURCE_GRAMMAR` `CodemodeSourceError` `parseCodemodeSource` | `CodemodeSourceOptions` `ParsedCodemodeSource` |
| [packages/codemode/src/types.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/types.ts) | — | `CodemodeCall` `CodemodeCallStatus` `CodemodeDeclaredGlobal` `CodemodeDeclaredTool` `CodemodeDuring` `CodemodeError` `CodemodeErrorKind` `CodemodeExecuteOptions` `CodemodeHostCall` `CodemodeJsonSchema` +10 |
| [packages/codemode/src/wasm.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/wasm.ts) | `loadQuickJSWasm` | `CodemodeWasmModule` |

Generated by parsing the `export { … } from` statements at build time.

*03 Extensions*

## Three layers of isolation

> **Takeaway** The host thread holds only the tool table; each `execute()` creates a worker thread, and the worker creates a QuickJS VM. The VM is a separate wasm instance with no objects shared with the host's JavaScript world — the only thing a script can do is ask the host, through the `bridge` hidden in the prelude's closure, to call a tool.

![The host thread, the worker thread and the QuickJS VM](images/cm_sandbox.svg)

The host thread, the worker thread and the QuickJS VM

### Key points

- The worker exists so that a spinning script never blocks the host thread; a fresh worker per run means a runaway script is simply `terminate()`d and cannot affect the next run.
- On finish the host sets the shared 4-byte `interrupt` to 1 before `terminate()`: the VM's interrupt handler polls it, because Bun's `worker.terminate()` cannot stop a thread spinning in wasm (see `runtime/protocol.ts`).
- `maxStackSize` turns deep recursion into a catchable `RangeError` instead of a wasm trap; QuickJS's own diagnostics on fd 1/2 are discarded so they never garble the host's TUI.
- The prelude freezes every built-in before the script runs because it shares them with the script: a patched `toJSON` could otherwise make the prelude send the host malformed data.

### How it works

1. Host: `new Worker(workerUrl, { workerData })`; workerData carries the compiled wasm module (structured clone shares the code).
2. Worker: `QuickJS.create({ memoryLimit, maxStackSize, interruptHandler, wasi })` → `vm.newFunction("bridge")` → evaluate the prelude.
3. The prelude returns `{ settle, run, stalled }`, which the worker uses to drive the script.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/codemode/src/runtime/execution.ts L193](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/execution.ts#L193) | `Execution` | one run |
| [packages/codemode/src/runtime/host.ts L60](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/host.ts#L60) | `interrupt` | interrupt flag |
| [packages/codemode/src/runtime/vm.ts L170](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/vm.ts#L170) | `QuickJS.create()` | creating the VM |
| [packages/codemode/src/runtime/vm.ts L133](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/vm.ts#L133) | `discardOutput()` | discarding engine output |
| [packages/codemode/src/runtime/prelude-source.ts L66](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/prelude-source.ts#L66) | `lockdown()` | freezing built-ins |

*04 Extensions*

## One execution

> **Takeaway** `execute(code)` copies the current tool table, starts the timer (default 300,000 ms, tool time included), loads wasm and starts the worker. The worker creates the VM, evaluates the prelude, wraps the script in an `async` function and runs it. There are only five endings: success, or one of four errors — `script`, `timeout`, `aborted`, `sandbox`; `finish()` runs exactly once.

![The steps of one execute() and its five endings](images/cm_exec.svg)

The steps of one execute() and its five endings

### Key points

- The VM has no timers or I/O: if the script has not finished and no tool call is pending, it never will — `stalled()` checks for this after every drain and fails it at once.
- The script is wrapped as `(async (tools, console) => {<code>\n})`, with the prefix on the script's first line so reported line numbers match the script as written.
- `execute()` never rejects for script failures; they come back as `{ ok: false }` with the output and calls up to the failure.
- `loadQuickJSWasm()` reads and compiles once per path; a failed load is evicted from the cache and retried next time.

### How it works

1. `execute(code, { signal, timeoutMs, store })` → `new Execution(…)`: timer, abort listener, wait for wasm.
2. `start()` → `new Worker()`; listen for message / error / exit.
3. On `done`, decode the value and store writes first, then `finish()`: abort pending calls → set interrupt → terminate → resolve.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/codemode/src/runtime/execution.ts L517](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/execution.ts#L517) | `execute()` | entry |
| [packages/codemode/src/runtime/execution.ts L49](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/execution.ts#L49) | `DEFAULT_TIMEOUT_MS` | default deadline |
| [packages/codemode/src/runtime/execution.ts L426](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/execution.ts#L426) | `finish()` | the single exit |
| [packages/codemode/src/runtime/vm.ts L160](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/vm.ts#L160) | `startVm()` | script wrapper |
| [packages/codemode/src/runtime/prelude-source.ts L609](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/prelude-source.ts#L609) | `stalled()` | stall detection |
| [packages/codemode/src/types.ts L59](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/types.ts#L59) | `CodemodeErrorKind` | four error kinds |

*05 Extensions*

## One tool call round trip

> **Takeaway** `await tools.x(args)` becomes `bridge("call", id, name, argsJson)` in the VM; the worker turns it into a `postMessage`; the host's `Execution` finds the tool, runs it and sends the result back as a `result` message; the worker calls `settle(id)` and runs pending jobs, and the script resumes after `await`. Only JSON strings cross between them.

![One tool call's round trip between VM, worker and host](images/cm_bridge.svg)

One tool call's round trip between VM, worker and host

### Key points

- An error thrown by a tool becomes an `Error` with the same message in the script; return values must be JSON-serializable.
- `result.calls` records every tool call: it starts as `cancelled` and becomes `ok` or `error` with its duration — calls still running when the script ends stay `cancelled`.
- `tools` is a proxy: an unknown tool name throws a `TypeError` that lists near misses (or, with 20 tools or fewer, all of them).
- Globals (such as `searchTools`) take the same path with `target: "global"` and are not recorded in `calls`.

### How it works

1. Prelude: `caller("call", name)` builds the function → JSON.stringify the args → `bridge()` → return a Promise kept in `pending`.
2. Host: `handleCall()` → `tool.execute(JSON.parse(args), { signal })` → `post({ type: "result", id, ok, payload })`.
3. Worker: `settle(id, ok, payload)` → `drain()`.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/codemode/src/runtime/protocol.ts L45](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/protocol.ts#L45) | `WorkerToHostMessage` | worker → host |
| [packages/codemode/src/runtime/protocol.ts L64](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/protocol.ts#L64) | `HostToWorkerMessage` | host → worker |
| [packages/codemode/src/runtime/execution.ts L386](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/execution.ts#L386) | `handleCall()` | running the tool |
| [packages/codemode/src/runtime/vm.ts L254](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/vm.ts#L254) | `bridge` | the in-VM bridge |
| [packages/codemode/src/runtime/prelude-source.ts L20](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/prelude-source.ts#L20) | `settle()` | resuming the script |

*06 Extensions*

## The script API and its limits

> **Takeaway** All a script gets: `tools` and `ALL_TOOLS`, the output functions `text()` / `image()` / `console.*`, `exit()`, synchronous `store()` / `load()`, host-configured globals, and `return`. Output and the store have hard limits that throw inside the script — the host keeps all output until the script ends, so an unbounded print loop would exhaust host memory.

![The script API, hard limits, lockdown and reserved names](images/cm_prelude.svg)

The script API, hard limits, lockdown and reserved names

### Key points

- `image()` accepts a base64 `data:` URL, an `{ image_url }` object or an MCP `ImageContent` block, and only takes PNG, JPEG, GIF or WebP.
- `store()` / `load()` work on the JSON snapshot passed in; successful runs hand writes back as `storeWrites`, and persisting them is up to the host.
- Freezing built-ins would break ordinary code that overrides prototype properties on instances, so common ones such as `name`, `message` and `toJSON` become accessors and `this.name = …` still works.

### How it works

1. When the host registers globals, names must be identifiers or `ns.member`, and may not clash with the reserved names.
2. Globals named `ns.member` are grouped into a frozen `ns` object.
3. A `spread: true` global receives all arguments as an array instead of the first one.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/codemode/src/runtime/prelude-source.ts L50](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/prelude-source.ts#L50) | `MAX_OUTPUT_CHARS` | output limit |
| [packages/codemode/src/runtime/prelude-source.ts L42](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/prelude-source.ts#L42) | `MAX_STORE_VALUE_CHARS` | store limit |
| [packages/codemode/src/runtime/prelude-source.ts L503](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/prelude-source.ts#L503) | `image()` | image output |
| [packages/codemode/src/runtime/prelude-source.ts L386](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/prelude-source.ts#L386) | `store()` | store |
| [packages/codemode/src/runtime/execution.ts L51](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/runtime/execution.ts#L51) | `RESERVED_GLOBALS` | reserved names |

*07 Extensions*

## Public types and the source format

> **Takeaway** `CodemodeTool` needs only `name` and `execute(args, { signal })`; schemas are used to render declarations, values are not validated against them. `CodemodeResult` is a union on `ok`: success carries `value` and `storeWrites`, failure a `CodemodeError`; both carry `output` and `calls`. Script source may start with a `// @options:` line.

![Public types and the @options source format](images/cm_types.svg)

Public types and the @options source format

### Key points

- `@options` accepts only `max_output_tokens` and `timeout_ms`; the line is replaced with a blank one so line numbers stay put.
- `CODEMODE_SOURCE_GRAMMAR` is a Lark grammar for models with grammar-constrained sampling: the script is generated as raw text instead of an escaped JSON string.
- A tool's `signal` fires when the script finishes (including unawaited calls), times out, the caller aborts, or the sandbox closes.

### How it works

1. `parseCodemodeSource(input)` → `{ code, options }`; bad options → `CodemodeSourceError`.
2. Pass `options.timeoutMs` to `execute()`; `maxOutputTokens` is enforced by the host's own truncation.
3. Check `result.ok`, then read `value` / `error`, `output` and `calls`.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/codemode/src/types.ts L14](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/types.ts#L14) | `CodemodeTool` | a tool |
| [packages/codemode/src/types.ts L94](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/types.ts#L94) | `CodemodeResult` | the result |
| [packages/codemode/src/types.ts L135](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/types.ts#L135) | `CodemodeSandboxOptions` | sandbox options |
| [packages/codemode/src/source.ts L101](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/source.ts#L101) | `parseCodemodeSource()` | source parsing |
| [packages/codemode/src/source.ts L22](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/source.ts#L22) | `CODEMODE_SOURCE_GRAMMAR` | Lark grammar |

*08 Extensions*

## TypeScript declarations

> **Takeaway** The model learns to call tools from TypeScript declarations: `renderDeclarations()` renders each tool as a member `name(args: T): Promise<R>;` of `declare const tools`, descriptions become doc comments, and `schemaToType()` turns JSON Schema into types. MCP-style output schemas render as `CallToolResult<T>`.

![From JSON Schema to TypeScript declarations](images/cm_decl.svg)

From JSON Schema to TypeScript declarations

### Key points

- Characters that are not valid in identifiers become `_` (`toCodemodeIdentifier`), so `my-tool` is `tools.my_tool` in scripts; the original `tools["my-tool"]` works too.
- Rendering is bounded: an input type over 16,000 characters becomes `unknown`; local `$ref`s expand at most 32 times per schema, and recursive references become `unknown`.
- When `CallToolResult<T>` is used, `MCP_TYPESCRIPT_PREAMBLE` (the MCP result type definitions) must go into the description too.

### How it works

1. `renderToolSignature(tool)`: the input type + `renderToolOutputType(outputSchema)`.
2. `mcpStructuredContentSchema()` recognises MCP result schemas (a content array, boolean isError, object _meta).
3. `renderToolSample()` outputs “description + that tool's declaration”, used for tool listings and `ALL_TOOLS` entries.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/codemode/src/declarations.ts L45](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/declarations.ts#L45) | `renderDeclarations()` | all declarations |
| [packages/codemode/src/declarations.ts L76](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/declarations.ts#L76) | `renderToolSignature()` | one tool |
| [packages/codemode/src/declarations.ts L210](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/declarations.ts#L210) | `schemaToType()` | schema → type |
| [packages/codemode/src/declarations.ts L3](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/declarations.ts#L3) | `toCodemodeIdentifier` | re-exported name |
| [packages/codemode/src/names.ts L7](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/src/names.ts#L7) | `toCodemodeIdentifier()` | name → identifier |

*09 Extensions*

## How pi uses it

> **Takeaway** `coding-agent` wraps it as the `codemode` tool: the model writes a script, every nested call goes through the agent loop's tool pipeline (validation, hooks, permissions), and only the script's own output returns to the model. pi also injects `searchTools()`, `describeTool()`, `describeNamespace()` and `models.*`, and saves `store()` writes as session entries.

![The codemode tool: nested calls, globals and store entries](images/cm_pi.svg)

The codemode tool: nested calls, globals and store entries

### Key points

- Scripts can call every callable tool in the loadout (deferred and codemode-exposure tools included — where MCP tools go by default), except `codemode` itself. It is `model-only`: scripts cannot start scripts.
- Nested results reach the script as: `structuredContent` for tools with an `outputSchema` (MCP results with `isError` too), text for other tools, and a rejection on failure.
- `store()` writes become `codemode-store` custom entries; before the next run they are replayed from root to the current leaf, so each branch sees only values from its own path.
- The sandbox (worker and wasm) loads on the first call, so start-up pays nothing; the only timeout is the script's `timeout_ms`, otherwise none.

### How it works

1. `createCodemodeExtension()` registers the inactive `codemode` tool; `--tools`, `defaultTools`, `setActiveTools()` or the MCP extension activate it.
2. On activation, `prepareCodemodeLoadout()` replaces the description with the callable tools' declarations (`inlineBudget` limits how much is inlined; `mode: "only"` lists every callable tool and leaves active direct tools' declarations out of requests).
3. `executeCodemode()`: parse the source → `new CodemodeSandbox({ tools, globals })` → `execute(code, { signal, store })` → truncate output, append store entries.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/coding-agent/src/extensions/codemode/index.ts L37](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/extensions/codemode/index.ts#L37) | `createCodemodeExtension()` | extension entry |
| [packages/coding-agent/src/extensions/codemode/tool.ts L244](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/extensions/codemode/tool.ts#L244) | `createCodemodeToolDefinition()` | tool definition |
| [packages/coding-agent/src/extensions/codemode/tool.ts L222](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/extensions/codemode/tool.ts#L222) | `prepareCodemodeLoadout()` | description and modes |
| [packages/coding-agent/src/extensions/codemode/execute.ts L578](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/extensions/codemode/execute.ts#L578) | `ctx.executeTool()` | nested calls |
| [packages/coding-agent/src/extensions/codemode/execute.ts L841](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/extensions/codemode/execute.ts#L841) | `createDiscoveryGlobals()` | searchTools and friends |
| [packages/coding-agent/src/extensions/codemode/tool.ts L51](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/extensions/codemode/tool.ts#L51) | `CODEMODE_STORE_ENTRY_TYPE` | store entries |

*10 Extensions*

## Extension points

**`CodemodeTool`** name + execute(args, { signal }): tools.<id> in scripts.

**`globals`** Top-level functions or ns.member, like pi's searchTools and models.*.

**`execute(code, { store })`** Pass the load() snapshot in, take storeWrites out and persist them yourself.

**`renderDeclarations() · renderToolSample()`** Build your own tool descriptions for the model.

**`CODEMODE_SOURCE_GRAMMAR`** For providers with grammar sampling, so scripts come out as raw text.

**`wasm · workerUrl`** Ship your own wasm and worker entry when bundling or compiling with Bun.

**`timeoutMs · memoryLimitBytes`** Resource limits per sandbox or per run.

*11 Extensions*

## Tests

> **Takeaway** Three test files: the sandbox (a real worker and QuickJS, covering tool calls, timeouts, aborts, limits and lockdown), declaration rendering and source parsing.

| Test file | cases |
| --- | --- |
| [packages/codemode/test/sandbox.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/test/sandbox.test.ts) | 60 |
| [packages/codemode/test/declarations.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/test/declarations.test.ts) | 21 |
| [packages/codemode/test/discovery.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/test/discovery.test.ts) | 18 |
| [packages/codemode/test/deterministic.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/test/deterministic.test.ts) | 17 |
| [packages/codemode/test/ranking.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/test/ranking.test.ts) | 17 |
| [packages/codemode/test/portable.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/test/portable.test.ts) | 7 |
| [packages/codemode/test/worker-lifetime.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/test/worker-lifetime.test.ts) | 6 |
| [packages/codemode/test/source.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/codemode/test/source.test.ts) | 5 |

Cases = occurrences of `it(` / `test(` in the source (static count; tests were not run).

*12 Extensions*

## Cross-links

### [coding-agent](https://pi-analysis-apv.pages.dev/blog/coding-agent/)

the codemode tool: nested calls, globals, store entries and modes

Done

### [mcp](https://pi-analysis-apv.pages.dev/blog/mcp/)

MCP tools are callable only from codemode scripts by default

Done

## Also see

- [▶ Package slides (10)](https://pi-analysis-apv.pages.dev/code/v1.10.0/packages/codemode/slides.html)
- [GitHub · packages/codemode · v1.10.0](https://github.com/earendil-works/pi/tree/v1.10.0/packages/codemode)
