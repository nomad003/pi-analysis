# chord

跨进程对象运行时：契约、文档、链接与可热重载的插件。

| | |
| --- | --- |
| 图 | 8 |
| 阅读 | 约 4 分钟 / 11 min |
| 交互版 | [打开](https://pi-analysis-apv.pages.dev/code/v1.10.0/packages/chord/index.html) |
| 长文版 | [打开](https://pi-analysis-apv.pages.dev/blog/chord/) |
| 版本 | Pi v1.10.0 (`23b38e6`) |

| | |
| --- | --- |
| 版本 | 1.10.0 |
| 源文件 | 370 |
| 源码行 | 87,329 |
| 测试文件 | 320 |
| 测试用例 | 4,645 |
| 导出路径 | 26 |

**依赖** [schema](https://pi-analysis-apv.pages.dev/blog/schema/) [telemetry](https://pi-analysis-apv.pages.dev/blog/telemetry/) **被依赖** [durable](https://pi-analysis-apv.pages.dev/blog/durable/) [env](https://pi-analysis-apv.pages.dev/blog/env/) [p4](https://pi-analysis-apv.pages.dev/blog/p4/)

> **这个包是什么** `chord` v2 是一个跨进程的对象运行时：插件用 facet 声明对象类型，宿主激活它们，调用方拿到的是引用而不是对象。文档在事务里修改，链接把同一套引用带到另一个进程，rollout 可以在宿主还在跑的时候换掉插件代码。

运行时依赖只有 `pi-schema` 与 `pi-telemetry`。`src` 里 import 它的是 `durable`（67 个文件）、`p4`（42 个文件）、`p2`（41 个文件）、`env`（4 个文件）。`pi-coding-agent` 不依赖它。

*01 Infra*

## 模块结构

> **一句话结论** 根入口把契约、宿主、文档、作业、链接和 store `export *` 出来。HTTP、worker、插件构建、网页和终端都是单独的子路径，这样浏览器包不会带上 esbuild。

![chord v2 的源码目录，以及 src 里谁 import 了它](images/chord_arch.svg)

chord v2 的源码目录，以及 src 里谁 import 了它

### 要点

- `src/index.ts` 第一行写明这是 chord v2，并且是实验性的。
- `pi-coding-agent` 的 `src` 里没有任何 chord import。chord 的用户是 durable、env 和 apps（p4、p2）。
- 内部依赖只有两个：`pi-schema`（契约和文档的 JSON Schema）和 `pi-telemetry`。

### 工作原理

1. 应用从 `@earendil-works/chord` 引入 `createHost`、`defineFacet`、`local`。
2. Node 侧的插件与 worker 从 `@earendil-works/chord/plugins` 和 `@earendil-works/chord/workers` 引入。
3. 取消和 span 从 `@earendil-works/chord/context` 来，`BACKGROUND_CONTEXT` 不取消、span 是空操作。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/chord/src/index.ts L1](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/index.ts#L1) | `index.ts` | v2 根入口 |
| [packages/chord/src/host/host.ts L583](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/host/host.ts#L583) | `createHost()` | 创建一个宿主 |
| [packages/chord/src/host/facet.ts L114](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/host/facet.ts#L114) | `defineFacet()` | 声明一个 facet |
| [packages/chord/src/contracts/declare.ts L331](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/contracts/declare.ts#L331) | `local()` | 声明本地契约 |

*02 Infra*

## 公共 API

> **一句话结论** 27 个导入路径。根入口用 `export *` 公开契约、宿主、文档、作业、链接和 store；HTTP、worker、插件构建和网页在各自的子路径，避免把 esbuild 打进浏览器包。

| 导入路径 | 目标 | 说明 |
| --- | --- | --- |
| `@earendil-works/chord` | `./dist/index.js` | 契约、宿主、文档、链接、store（v2 根入口） |
| `@earendil-works/chord/context` | `./dist/context/index.js` | 取消、telemetry span、调用范围的值 |
| `@earendil-works/chord/delta` | `./dist/delta/index.js` | JSON 草稿与增量 |
| `@earendil-works/chord/json` | `./dist/json.js` |  |
| `@earendil-works/chord/watch` | `./dist/watch.js` |  |
| `@earendil-works/chord/output` | `./dist/output.js` |  |
| `@earendil-works/chord/sqlite` | `./dist/sqlite/index.js` |  |
| `@earendil-works/chord/sqlite/node` | `./dist/sqlite/node.js` |  |
| `@earendil-works/chord/sqlite/cloudflare` | `./dist/sqlite/cloudflare.js` |  |
| `@earendil-works/chord/telemetry-sqlite` | `./dist/telemetry-sqlite/index.js` |  |
| `@earendil-works/chord/telemetry-sqlite/node` | `./dist/telemetry-sqlite/node.js` |  |
| `@earendil-works/chord/telemetry-ingest` | `./dist/telemetry-ingest/index.js` |  |
| `@earendil-works/chord/http` | `./dist/node/http/index.js` | HTTP 路由与 WebSocket 链接 |
| `@earendil-works/chord/workers` | `./dist/node/workers/index.js` | 按地址 fork worker |
| `@earendil-works/chord/compression` | `./dist/node/compression.js` |  |
| `@earendil-works/chord/workers/child` | `./dist/node/workers/child.js` |  |
| `@earendil-works/chord/plugins` | `./dist/node/plugins/index.js` | 发现、esbuild 构建、rollout |
| `@earendil-works/chord/plugins/runtime` | `./dist/node/plugins/runtime.js` | 只加载已构建的插件（worker 用） |
| `@earendil-works/chord/app` | `./dist/node/app/index.js` |  |
| `@earendil-works/chord/app/files` | `./dist/node/app/files-entry.js` |  |
| `@earendil-works/chord/web` | `./dist/web/index.js` |  |
| `@earendil-works/chord/surfaces` | `./dist/node/surfaces/index.js` |  |
| `@earendil-works/chord/react` | `./dist/react/index.js` |  |
| `@earendil-works/chord/tui` | `./dist/tui/index.js` |  |
| `@earendil-works/chord/tui/launcher` | `./dist/node/tui/index.js` |  |
| `@earendil-works/chord/sync` | `./dist/sync/index.js` |  |
| `@earendil-works/chord/package.json` | `./package.json` | 包元数据 |

[package.json · exports L8](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/package.json#L8)

### 常用导出

| 模块 | 常用导出 | 用途 |
| --- | --- | --- |
| [packages/chord/src/host/host.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/host/host.ts) | [`createHost`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/host/host.ts#L583) | 创建一个宿主 |
| [packages/chord/src/host/facet.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/host/facet.ts) | [`defineFacet`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/host/facet.ts#L114) | 声明一个 facet |
| [packages/chord/src/contracts/declare.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/contracts/declare.ts) | [`local`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/contracts/declare.ts#L331) | 声明本地对象契约 |
| [packages/chord/src/documents/definition.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/documents/definition.ts) | [`defineDocument`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/documents/definition.ts#L61) | 对象拥有的 JSON 文档 |
| [packages/chord/src/link/link.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/link/link.ts) | [`memoryLinkPair`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/link/link.ts#L19) | 同进程的一对链接 |
| [packages/chord/src/node/plugins/plugins.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/node/plugins/plugins.ts) | [`createPlugins`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/node/plugins/plugins.ts#L222) | 发现、构建、rollout |

根入口是 `export *`，符号定义在各自的模块里；上表链接到 v1.10.0 的声明行。

*03 Infra*

## Facet 与宿主

> **一句话结论** `defineFacet` 的工厂只声明：`host.serve` 一种类型，返回成员的实现。`createHost` 再 `load` 才会激活。`host.get` 返回的引用在解析之后是活的，state 有值，method 可以调用。

![defineFacet 只声明，createHost 再 load 才激活](images/chord_facets.svg)

defineFacet 只声明，createHost 再 load 才激活

### 要点

- 空 params 的对象在 load 时激活，一直活到宿主关闭。带 params 的对象在有引用时才活。
- `host.hold` 立刻给一个引用，状态会经过 loading，然后 live。
- 最后一个 `release()` 结束对象。`host.close` 先关链接，再以原因 `close` 关掉 native。

### 工作原理

1. `const facet = defineFacet((host) => { host.serve(Greeter, ({ language }) => ({ … })) })`。
2. `const host = createHost({ principal, onError })`，然后 `await host.load([{ name, facet }], context)`。
3. `const german = await host.get(Greeter, { language: "de" }, context)`，用完 `german.release()`。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/chord/src/host/facet.ts L114](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/host/facet.ts#L114) | `defineFacet()` | 工厂只声明 |
| [packages/chord/src/host/host.ts L583](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/host/host.ts#L583) | `createHost()` | 宿主 |
| [packages/chord/src/host/README.md L64](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/host/README.md#L64) | `host/README.md` | 注释过的例子 |

*04 Infra*

## 插件重载

> **一句话结论** `createPlugins` 发现插件、用 esbuild 的 `buildFacet` 构建，并按 host kind 维持当前脚本集。`rollout` 按步骤重载宿主：没改的插件仍是同一个 facet 对象，构建失败则留下上次加载成功的 facet。

![createPlugins 的 rollout：没改的 facet 留着，构建失败留下上一次](images/chord_reload.svg)

createPlugins 的 rollout：没改的 facet 留着，构建失败留下上一次

### 要点

- rollout 的每一步对它的每个宿主给出一个结果：`reloaded` 带报告，或者这一步失败。
- worker 不跑 esbuild。它用 `createPluginRuntime` 加载已经构建好的脚本。
- p4 的 `p4 apply` 用这条路径发布改过的插件；base 源码（`src/`）的改动记为需要重启，不会热加载。

### 工作原理

1. `createPlugins(options, context)` 拿到发现、构建、安装和监视。
2. `buildFacet` 在 `node/plugins/build.ts`，用 esbuild，并对照应用的 API。
3. `rollout` 按应用给出的步骤顺序跑，一步里每个宿主一个结果。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/chord/src/node/plugins/plugins.ts L222](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/node/plugins/plugins.ts#L222) | `createPlugins()` | 发现、构建、rollout |
| [packages/chord/src/node/plugins/build.ts L115](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/node/plugins/build.ts#L115) | `buildFacet()` | esbuild |
| [packages/chord/src/node/plugins/runtime.ts L97](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/node/plugins/runtime.ts#L97) | `createPluginRuntime()` | worker 侧加载 |

*05 Infra*

## 契约、引用与 principal

> **一句话结论** 对象类型是一个运行时的契约：名字、版本、选出实例的 params、成员，以及它住在哪种宿主上。契约用 `pi-schema` 的构建器写成 JSON Schema。调用方持有引用；每次调用都带一个 principal，对象按 principal key 分开保存。

![契约、引用、principal 与 Context](images/chord_services.svg)

契约、引用、principal 与 Context

### 要点

- `local(name, { version, params, members })` 声明一个本地契约。成员可以是 state、method、event 等。
- 链接负责盖上 principal。宿主自己的请求用 `createHost({ principal })` 里的那个。
- `Context` 同时带着 `abortSignal` 和 `telemetry`。适配器属于宿主，不会放进 Context。

### 工作原理

1. 从 `@earendil-works/chord` 引入 `local`、`method`、`obj`、`str`，和 schema 构建器是同一包。
2. `await host.get(Type, params, context)` 得到引用。
3. 方法调用把 context 放在最后：`greet({ name }, context)`。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/chord/src/contracts/declare.ts L331](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/contracts/declare.ts#L331) | `local()` | 本地契约 |
| [packages/chord/src/context/index.ts L78](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/context/index.ts#L78) | `BACKGROUND_CONTEXT` | 不取消的上下文 |
| [packages/chord/src/index.ts L5](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/index.ts#L5) | `contracts` | 根入口再导出 |

*06 Infra*

## 链接与 worker

> **一句话结论** 一条 `Link` 把引用带到另一个进程，调用方式不变。同进程用 `memoryLinkPair()`，Node IPC 用 `ipcLink(port)`，浏览器用 `webSocketLink(socket)`。`createWorkers` 按地址 fork worker，用时才起，空闲就停。

![memoryLinkPair、ipcLink、webSocketLink 与 worker](images/chord_remote.svg)

memoryLinkPair、ipcLink、webSocketLink 与 worker

### 要点

- p4 的会话 worker 用 `ipcLink`：控制消息走同一条 IPC 通道，跟在链接帧旁边。
- worker 入口是 `workerMain`，从 `@earendil-works/chord/workers/child` 引入，这样 worker 包不必带上 esbuild。
- 可寻址的宿主按 host kind 区分。服务器把某个 kind 的持有转到那个地址的 worker。

### 工作原理

1. `const [a, b] = memoryLinkPair()`，测试里两边互为对端。
2. `ipcLink(process)` 把当前进程的 IPC 端口包成一条链接。p4 的 `worker.ts` 这样做。
3. `createWorkers` 在 `@earendil-works/chord/workers`。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/chord/src/link/link.ts L19](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/link/link.ts#L19) | `memoryLinkPair()` | 同进程的一对 |
| [packages/chord/src/link/ipc.ts L26](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/link/ipc.ts#L26) | `ipcLink()` | Node IPC |
| [packages/chord/src/link/websocket.ts L30](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/link/websocket.ts#L30) | `webSocketLink()` | WebSocket |
| [apps/p4/src/worker.ts L39](https://github.com/earendil-works/pi/blob/v1.10.0/apps/p4/src/worker.ts#L39) | `worker.ts` | p4 的会话 worker |

*07 Infra*

## 文档与事务

> **一句话结论** `defineDocument` 声明对象拥有的一份 JSON。`self.document` 在激活时挂上它；`self.tx` 在草稿上修改，提交之后观察者才看得到。`self.derive` 从别的 watchable 算出一个值。需要持久化时，文档写进这个宿主的 store。

![defineDocument 与 self.tx](images/chord_state.svg)

defineDocument 与 self.tx

### 要点

- 文档可以是单例，也可以按字符串 key 或按某种 host 地址分成多份。
- durable 使用 chord 的文档和 Context，但会话的提交线是它自己的 `Writer`，不是 chord 的 store。
- `persist: true` 的文档存在宿主 store 里，可以按地址导出和导入。

### 工作原理

1. `const NotesDoc = defineDocument("notes", { schema, persist: true })`。
2. 工厂里 `const notes = self.document(NotesDoc)`。
3. `await self.tx(async (tx) => { (await tx.draft(notes)).list.push({ text }) }, ctx)`。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/chord/src/documents/definition.ts L61](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/documents/definition.ts#L61) | `defineDocument()` | 声明文档 |
| [packages/chord/src/host/README.md L34](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/host/README.md#L34) | `self.tx` | 事务例子 |
| [packages/chord/src/store/index.ts L1](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/store/index.ts#L1) | `store/` | 宿主的 store |

*08 Infra*

## JSON 增量

> **一句话结论** `@earendil-works/chord/delta` 仍是那套事务性的 JSON 追踪：7 种 op（`r s d a t p m`），一批里路径第二次出现才编号，缩短的元组复用上一个 op 的路径。超过 4,096 个 op 就折叠成一个替换根。

![Delta 的 7 种 op 与线上压缩](images/chord_delta.svg)

Delta 的 7 种 op 与线上压缩

### 要点

- 字符串如果只是在末尾追加，会变成 `a`；旧值的后缀是新值的前缀时，用 `t` 再加 `a`。重叠扫描最多 65,536 个字符。
- 这套编码给复制的 JSON 用，例如 durable 观察会话时带上的 op。它不负责对象的激活。

### 工作原理

1. `track()` 得到一份草稿；`prepare` / `adopt` 把修改收成 op。
2. 编码器在一批内维护路径字典；替换、关闭或重新 hydrate 时清空。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/chord/src/delta/index.ts L32](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/delta/index.ts#L32) | `Op` | 7 种 op |
| [packages/chord/src/delta/tracker.ts L130](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/delta/tracker.ts#L130) | `MAX_DELTA_OPERATIONS` | 4,096 之后折叠 |
| [packages/chord/src/delta/diff.ts L4](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/delta/diff.ts#L4) | `DEFAULT_OVERLAP_SCAN` | 字符串重叠扫描 |

*09 Infra*

## 插件如何进进程

> **一句话结论** 服务器和开发进程用 `@earendil-works/chord/plugins`：`buildFacet` 调用 esbuild，`createPlugins` 负责发现和 rollout。worker 只用 `@earendil-works/chord/plugins/runtime` 的 `createPluginRuntime`，加载已经构建好的脚本。

![buildFacet 与 createPluginRuntime](images/chord_bundle.svg)

buildFacet 与 createPluginRuntime

### 要点

- esbuild、`ws` 和 `react` 是可选 peer，只在用到 `/plugins`、`/http`、`/tui` 或 `/react` 时才需要。
- p4 把插件 API 收成 `@earendil-works/p4/v1` 等入口，每个导入方拿到自己的一份打包副本，所以改一个插件就是一次重载。

### 工作原理

1. 开发：改插件 → `buildFacet` → rollout 到正在跑的宿主。
2. worker 启动：`createPluginRuntime()`，再 `host.load` 已经构建好的 facet。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/chord/src/node/plugins/build.ts L115](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/node/plugins/build.ts#L115) | `buildFacet()` | esbuild |
| [packages/chord/src/node/plugins/plugins.ts L222](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/node/plugins/plugins.ts#L222) | `createPlugins()` | 发现与 rollout |
| [packages/chord/src/node/plugins/runtime.ts L97](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/node/plugins/runtime.ts#L97) | `createPluginRuntime()` | 不含 esbuild |

*10 Infra*

## 扩展点

**`defineFacet(setup)`** 为一个宿主声明要 serve 的类型。工厂只声明，宿主才激活。

**`local(name, spec)`** 用 pi-schema 写一个对象契约。

**`defineDocument(name, options)`** 声明对象拥有的 JSON，可选持久化。

**`createPlugins / buildFacet`** 在 Node 里发现、构建并 rollout 插件。

**`Link`** memoryLinkPair、ipcLink 或 webSocketLink，把引用带到另一个进程。

**`@earendil-works/chord/delta`** 单独使用 JSON 追踪和线上编码。

*11 Infra*

## 测试

> **一句话结论** 测试按层分文件：宿主与 facet、契约、文档、链接、插件构建与 delta。例子在 test/examples，一层一个主题。

| 测试文件 | 用例 |
| --- | --- |
| [packages/chord/test/host/object.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/test/host/object.test.ts) | 109 |
| [packages/chord/test/host/list.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/test/host/list.test.ts) | 106 |
| [packages/chord/test/node/plugins/plugins.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/test/node/plugins/plugins.test.ts) | 101 |
| [packages/chord/test/remote/remote-object.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/test/remote/remote-object.test.ts) | 101 |
| [packages/chord/test/host/reference.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/test/host/reference.test.ts) | 94 |
| [packages/chord/test/host/admission.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/test/host/admission.test.ts) | 87 |
| [packages/chord/test/host/follow.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/test/host/follow.test.ts) | 85 |
| [packages/chord/test/host/host.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/test/host/host.test.ts) | 84 |
| [packages/chord/test/remote/provider.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/test/remote/provider.test.ts) | 79 |
| [packages/chord/test/node/workers/workers.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/test/node/workers/workers.test.ts) | 77 |
| [packages/chord/test/node/plugins/watcher.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/test/node/plugins/watcher.test.ts) | 75 |
| [packages/chord/test/delta-tracker/tracker.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/test/delta-tracker/tracker.test.ts) | 74 |
| [packages/chord/test/remote/hold.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/test/remote/hold.test.ts) | 74 |
| [packages/chord/test/host/ordered-list.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/test/host/ordered-list.test.ts) | 73 |
| [packages/chord/test/host/adapted.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/test/host/adapted.test.ts) | 61 |
| [packages/chord/test/host/ordered-source.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/test/host/ordered-source.test.ts) | 61 |
| [packages/chord/test/jobs/job.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/test/jobs/job.test.ts) | 57 |
| [packages/chord/test/link/message.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/test/link/message.test.ts) | 54 |
| [packages/chord/test/remote/relay.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/test/remote/relay.test.ts) | 54 |
| [packages/chord/test/host/route.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/test/host/route.test.ts) | 52 |

另有 300 个测试文件未列出（共 320 个，4645 个用例）。

用例数 = 源码中 `it(` / `test(` 的出现次数（静态统计，不运行测试）。

*12 Infra*

## 交叉链接

### [schema](https://pi-analysis-apv.pages.dev/blog/schema/)

契约和文档的 JSON Schema 构建器与校验

已完成

### [durable](https://pi-analysis-apv.pages.dev/blog/durable/)

会话提交线在 Writer；文档和 Context 来自 chord

已完成

### [p4](https://pi-analysis-apv.pages.dev/blog/p4/)

服务器、每会话一个 worker、插件 facet

已完成

### [env](https://pi-analysis-apv.pages.dev/blog/env/)

远程执行环境的客户端，依赖 chord 与 durable

已完成

## 延伸

- [▶ 本包演示（10 页）](https://pi-analysis-apv.pages.dev/code/v1.10.0/packages/chord/slides.html)
- [GitHub · packages/chord · v1.10.0](https://github.com/earendil-works/pi/tree/v1.10.0/packages/chord)

---

# English

Object runtime for apps across processes: contracts, documents, a store, links, plugins with hot reload, HTTP, workers, web and terminal clients.

*8 diagrams · 11 min · [Interactive](https://pi-analysis-apv.pages.dev/code/v1.10.0/packages/chord/index.html) · [Blog](https://pi-analysis-apv.pages.dev/blog/chord/)*

| | |
| --- | --- |
| version | 1.10.0 |
| src files | 370 |
| src LOC | 87,329 |
| test files | 320 |
| test cases | 4,645 |
| export paths | 26 |

**Depends on** [schema](https://pi-analysis-apv.pages.dev/blog/schema/) [telemetry](https://pi-analysis-apv.pages.dev/blog/telemetry/) **Used by** [durable](https://pi-analysis-apv.pages.dev/blog/durable/) [env](https://pi-analysis-apv.pages.dev/blog/env/) [p4](https://pi-analysis-apv.pages.dev/blog/p4/)

> **What this package is** `chord` v2 is an object runtime across processes: plugins declare object types with facets, the host activates them, and callers hold references rather than objects. Documents change in transactions, links carry the same references into another process, and a rollout can swap plugin code while hosts keep running.

Runtime dependencies are only `pi-schema` and `pi-telemetry`. Importers under `src` are `durable` (67 files), `p4` (42 files), `p2` (41 files), `env` (4 files). `pi-coding-agent` does not depend on it.

*01 Infra*

## Module structure

> **Takeaway** The root `export *`s contracts, the host, documents, jobs, links and the store. HTTP, workers, plugin builds, the web and the terminal are separate subpaths, so a browser bundle does not pull in esbuild.

![chord v2 source directories, and who imports it under src](images/chord_arch.svg)

chord v2 source directories, and who imports it under src

### Key points

- The first line of `src/index.ts` says this is chord v2, and experimental.
- `pi-coding-agent`'s `src` has no chord import. Chord's users are durable, env and the apps (p4, p2).
- Two internal dependencies: `pi-schema` (JSON Schema for contracts and documents) and `pi-telemetry`.

### How it works

1. An app imports `createHost`, `defineFacet` and `local` from `@earendil-works/chord`.
2. Node-side plugins and workers come from `@earendil-works/chord/plugins` and `@earendil-works/chord/workers`.
3. Cancellation and spans come from `@earendil-works/chord/context`. `BACKGROUND_CONTEXT` never cancels and uses a no-op span.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/chord/src/index.ts L1](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/index.ts#L1) | `index.ts` | the v2 root |
| [packages/chord/src/host/host.ts L583](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/host/host.ts#L583) | `createHost()` | create a host |
| [packages/chord/src/host/facet.ts L114](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/host/facet.ts#L114) | `defineFacet()` | declare a facet |
| [packages/chord/src/contracts/declare.ts L331](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/contracts/declare.ts#L331) | `local()` | declare a local contract |

*02 Infra*

## Public API

> **Takeaway** 27 import paths. The root uses `export *` for contracts, the host, documents, jobs, links and the store; HTTP, workers, plugin builds and the web live on their own subpaths so esbuild stays out of a browser bundle.

| Import path | Target | Notes |
| --- | --- | --- |
| `@earendil-works/chord` | `./dist/index.js` | contracts, hosts, documents, links, the store (the v2 root) |
| `@earendil-works/chord/context` | `./dist/context/index.js` | cancellation, the telemetry span, call-scoped values |
| `@earendil-works/chord/delta` | `./dist/delta/index.js` | JSON drafts and deltas |
| `@earendil-works/chord/json` | `./dist/json.js` |  |
| `@earendil-works/chord/watch` | `./dist/watch.js` |  |
| `@earendil-works/chord/output` | `./dist/output.js` |  |
| `@earendil-works/chord/sqlite` | `./dist/sqlite/index.js` |  |
| `@earendil-works/chord/sqlite/node` | `./dist/sqlite/node.js` |  |
| `@earendil-works/chord/sqlite/cloudflare` | `./dist/sqlite/cloudflare.js` |  |
| `@earendil-works/chord/telemetry-sqlite` | `./dist/telemetry-sqlite/index.js` |  |
| `@earendil-works/chord/telemetry-sqlite/node` | `./dist/telemetry-sqlite/node.js` |  |
| `@earendil-works/chord/telemetry-ingest` | `./dist/telemetry-ingest/index.js` |  |
| `@earendil-works/chord/http` | `./dist/node/http/index.js` | HTTP routes and the WebSocket link |
| `@earendil-works/chord/workers` | `./dist/node/workers/index.js` | fork a worker per address |
| `@earendil-works/chord/compression` | `./dist/node/compression.js` |  |
| `@earendil-works/chord/workers/child` | `./dist/node/workers/child.js` |  |
| `@earendil-works/chord/plugins` | `./dist/node/plugins/index.js` | discovery, the esbuild build, rollout |
| `@earendil-works/chord/plugins/runtime` | `./dist/node/plugins/runtime.js` | load already-built plugins (what a worker uses) |
| `@earendil-works/chord/app` | `./dist/node/app/index.js` |  |
| `@earendil-works/chord/app/files` | `./dist/node/app/files-entry.js` |  |
| `@earendil-works/chord/web` | `./dist/web/index.js` |  |
| `@earendil-works/chord/surfaces` | `./dist/node/surfaces/index.js` |  |
| `@earendil-works/chord/react` | `./dist/react/index.js` |  |
| `@earendil-works/chord/tui` | `./dist/tui/index.js` |  |
| `@earendil-works/chord/tui/launcher` | `./dist/node/tui/index.js` |  |
| `@earendil-works/chord/sync` | `./dist/sync/index.js` |  |
| `@earendil-works/chord/package.json` | `./package.json` | package metadata |

[package.json · exports L8](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/package.json#L8)

### Key exports

| Module | Key exports | Use |
| --- | --- | --- |
| [packages/chord/src/host/host.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/host/host.ts) | [`createHost`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/host/host.ts#L583) | create a host |
| [packages/chord/src/host/facet.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/host/facet.ts) | [`defineFacet`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/host/facet.ts#L114) | declare a facet |
| [packages/chord/src/contracts/declare.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/contracts/declare.ts) | [`local`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/contracts/declare.ts#L331) | declare a local object contract |
| [packages/chord/src/documents/definition.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/documents/definition.ts) | [`defineDocument`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/documents/definition.ts#L61) | JSON a object owns |
| [packages/chord/src/link/link.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/link/link.ts) | [`memoryLinkPair`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/link/link.ts#L19) | an in-process link pair |
| [packages/chord/src/node/plugins/plugins.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/node/plugins/plugins.ts) | [`createPlugins`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/node/plugins/plugins.ts#L222) | discover, build, roll out |

The root is `export *`, so each symbol is declared in its own module; the table links to that line at v1.10.0.

*03 Infra*

## Facets and the host

> **Takeaway** `defineFacet`'s factory only declares: `host.serve` a type and return the member implementations. Nothing activates until `createHost` then `load`. The reference from `host.get` is live once it resolves: state has values and methods can be called.

![defineFacet only declares; createHost then load activates](images/chord_facets.svg)

defineFacet only declares; createHost then load activates

### Key points

- An object with empty params activates at load and lives until the host closes. An object with params lives while it is referenced.
- `host.hold` returns a reference at once; its state goes through loading, then live.
- The last `release()` ends the object. `host.close` closes links, then natives with reason `close`.

### How it works

1. `const facet = defineFacet((host) => { host.serve(Greeter, ({ language }) => ({ … })) })`.
2. `const host = createHost({ principal, onError })`, then `await host.load([{ name, facet }], context)`.
3. `const german = await host.get(Greeter, { language: "de" }, context)`, then `german.release()`.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/chord/src/host/facet.ts L114](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/host/facet.ts#L114) | `defineFacet()` | the factory only declares |
| [packages/chord/src/host/host.ts L583](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/host/host.ts#L583) | `createHost()` | the host |
| [packages/chord/src/host/README.md L64](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/host/README.md#L64) | `host/README.md` | the commented example |

*04 Infra*

## Plugin reload

> **Takeaway** `createPlugins` discovers plugins, builds them with esbuild's `buildFacet`, and keeps the current script set per host kind. `rollout` reloads hosts step by step: an unchanged plugin stays the same facet object, and a failed build keeps the facet that loaded last time.

![createPlugins rollout: an unchanged facet stays, a failed build keeps the last one](images/chord_reload.svg)

createPlugins rollout: an unchanged facet stays, a failed build keeps the last one

### Key points

- Each rollout step yields one result per host: `reloaded` with a report, or the step failed.
- A worker does not run esbuild. It loads already-built scripts with `createPluginRuntime`.
- p4's `p4 apply` publishes changed plugins on this path. Edits to base source (`src/`) are recorded as restart needed and are not hot-loaded.

### How it works

1. `createPlugins(options, context)` covers discovery, builds, installs and the watcher.
2. `buildFacet` in `node/plugins/build.ts` uses esbuild and checks the result against the app's API.
3. `rollout` runs the app's steps in order, one result per host in a step.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/chord/src/node/plugins/plugins.ts L222](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/node/plugins/plugins.ts#L222) | `createPlugins()` | discover, build, roll out |
| [packages/chord/src/node/plugins/build.ts L115](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/node/plugins/build.ts#L115) | `buildFacet()` | esbuild |
| [packages/chord/src/node/plugins/runtime.ts L97](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/node/plugins/runtime.ts#L97) | `createPluginRuntime()` | load on the worker side |

*05 Infra*

## Contracts, references, principals

> **Takeaway** An object type is a runtime contract: a name, a version, params that select the instance, members, and which host kind it lives on. Contracts are JSON Schema written with `pi-schema` builders. Callers hold a reference; every call carries a principal, and objects are kept per principal key.

![Contracts, references, principals and Context](images/chord_services.svg)

Contracts, references, principals and Context

### Key points

- `local(name, { version, params, members })` declares a local contract. Members can be state, methods, events and so on.
- Links stamp the principal. The host's own requests use the one in `createHost({ principal })`.
- `Context` carries both an `abortSignal` and `telemetry`. Adapters belong to hosts and are never placed in a Context.

### How it works

1. Import `local`, `method`, `obj` and `str` from `@earendil-works/chord`; the schema builders ship in the same package.
2. `await host.get(Type, params, context)` returns the reference.
3. A method takes the context last: `greet({ name }, context)`.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/chord/src/contracts/declare.ts L331](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/contracts/declare.ts#L331) | `local()` | a local contract |
| [packages/chord/src/context/index.ts L78](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/context/index.ts#L78) | `BACKGROUND_CONTEXT` | a context that never cancels |
| [packages/chord/src/index.ts L5](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/index.ts#L5) | `contracts` | re-exported from the root |

*06 Infra*

## Links and workers

> **Takeaway** A `Link` carries references into another process without changing how you call them. `memoryLinkPair()` stays in-process, `ipcLink(port)` is Node IPC, and `webSocketLink(socket)` is the browser. `createWorkers` forks one worker per address, started on demand and stopped when idle.

![memoryLinkPair, ipcLink, webSocketLink and workers](images/chord_remote.svg)

memoryLinkPair, ipcLink, webSocketLink and workers

### Key points

- p4's session worker uses `ipcLink`: control messages travel on the same IPC channel, beside the link's frames.
- The worker entry is `workerMain`, imported from `@earendil-works/chord/workers/child`, so the worker bundle does not include esbuild.
- Addressable hosts are distinguished by host kind. A server routes a hold of a worker kind to the worker of that address.

### How it works

1. `const [a, b] = memoryLinkPair()`: in tests each side is the other's peer.
2. `ipcLink(process)` wraps the current process's IPC port as a link. p4's `worker.ts` does this.
3. `createWorkers` lives in `@earendil-works/chord/workers`.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/chord/src/link/link.ts L19](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/link/link.ts#L19) | `memoryLinkPair()` | an in-process pair |
| [packages/chord/src/link/ipc.ts L26](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/link/ipc.ts#L26) | `ipcLink()` | Node IPC |
| [packages/chord/src/link/websocket.ts L30](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/link/websocket.ts#L30) | `webSocketLink()` | WebSocket |
| [apps/p4/src/worker.ts L39](https://github.com/earendil-works/pi/blob/v1.10.0/apps/p4/src/worker.ts#L39) | `worker.ts` | p4's session worker |

*07 Infra*

## Documents and transactions

> **Takeaway** `defineDocument` declares JSON an object owns. `self.document` attaches it at activation; `self.tx` edits a draft, and observers see it after the commit. `self.derive` computes a value from other watchables. When a document persists, it is written to that host's store.

![defineDocument and self.tx](images/chord_state.svg)

defineDocument and self.tx

### Key points

- A document can be a singleton, or many per object, keyed by a string or by an address of a host kind.
- Durable uses Chord documents and Context, but a session's commit line is its own `Writer`, not Chord's store.
- A document with `persist: true` lives in the host store and can be exported and imported per address.

### How it works

1. `const NotesDoc = defineDocument("notes", { schema, persist: true })`.
2. In the factory, `const notes = self.document(NotesDoc)`.
3. `await self.tx(async (tx) => { (await tx.draft(notes)).list.push({ text }) }, ctx)`.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/chord/src/documents/definition.ts L61](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/documents/definition.ts#L61) | `defineDocument()` | declare a document |
| [packages/chord/src/host/README.md L34](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/host/README.md#L34) | `self.tx` | the transaction example |
| [packages/chord/src/store/index.ts L1](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/store/index.ts#L1) | `store/` | the host store |

*08 Infra*

## JSON deltas

> **Takeaway** `@earendil-works/chord/delta` is still the transactional JSON tracker: 7 ops (`r s d a t p m`), a path is numbered only on its second use in a batch, and a shortened tuple reuses the previous op's path. More than 4,096 ops fold into one root replacement.

![The seven delta ops and on-the-wire compression](images/chord_delta.svg)

The seven delta ops and on-the-wire compression

### Key points

- A string that only grows at the end becomes `a`. When the old suffix is the new prefix, the diff emits `t` then `a`. The overlap scan stops at 65,536 characters.
- This encoding is for replicated JSON, such as the ops Durable attaches when you watch a conversation. It does not activate objects.

### How it works

1. `track()` gives a draft; `prepare` / `adopt` turn the edits into ops.
2. The encoder keeps a path dictionary for one batch; it is cleared on replace, close or re-hydrate.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/chord/src/delta/index.ts L32](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/delta/index.ts#L32) | `Op` | the 7 ops |
| [packages/chord/src/delta/tracker.ts L130](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/delta/tracker.ts#L130) | `MAX_DELTA_OPERATIONS` | fold after 4,096 |
| [packages/chord/src/delta/diff.ts L4](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/delta/diff.ts#L4) | `DEFAULT_OVERLAP_SCAN` | string overlap scan |

*09 Infra*

## How a plugin enters a process

> **Takeaway** The server and dev processes use `@earendil-works/chord/plugins`: `buildFacet` calls esbuild, and `createPlugins` discovers and rolls out. A worker uses only `createPluginRuntime` from `@earendil-works/chord/plugins/runtime` and loads scripts that are already built.

![buildFacet and createPluginRuntime](images/chord_bundle.svg)

buildFacet and createPluginRuntime

### Key points

- esbuild, `ws` and `react` are optional peers, needed only when you use `/plugins`, `/http`, `/tui` or `/react`.
- p4 exposes the plugin API as `@earendil-works/p4/v1` and related entries. Each importer gets its own bundled copy, so editing one plugin is a reload.

### How it works

1. In development: edit a plugin → `buildFacet` → roll it out to the running hosts.
2. On worker start: `createPluginRuntime()`, then `host.load` the facets that were already built.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/chord/src/node/plugins/build.ts L115](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/node/plugins/build.ts#L115) | `buildFacet()` | esbuild |
| [packages/chord/src/node/plugins/plugins.ts L222](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/node/plugins/plugins.ts#L222) | `createPlugins()` | discovery and rollout |
| [packages/chord/src/node/plugins/runtime.ts L97](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/src/node/plugins/runtime.ts#L97) | `createPluginRuntime()` | without esbuild |

*10 Infra*

## Extension points

**`defineFacet(setup)`** Declare the types one host serves. The factory only declares; the host activates.

**`local(name, spec)`** Write an object contract with pi-schema.

**`defineDocument(name, options)`** Declare JSON an object owns, optionally persisted.

**`createPlugins / buildFacet`** Discover, build and roll out plugins on Node.

**`Link`** memoryLinkPair, ipcLink or webSocketLink, to carry references into another process.

**`@earendil-works/chord/delta`** Use the JSON tracker and the wire encoding on their own.

*11 Infra*

## Tests

> **Takeaway** Tests are split by layer: the host and facets, contracts, documents, links, plugin builds and delta. Examples live in test/examples, one topic each.

| Test file | cases |
| --- | --- |
| [packages/chord/test/host/object.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/test/host/object.test.ts) | 109 |
| [packages/chord/test/host/list.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/test/host/list.test.ts) | 106 |
| [packages/chord/test/node/plugins/plugins.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/test/node/plugins/plugins.test.ts) | 101 |
| [packages/chord/test/remote/remote-object.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/test/remote/remote-object.test.ts) | 101 |
| [packages/chord/test/host/reference.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/test/host/reference.test.ts) | 94 |
| [packages/chord/test/host/admission.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/test/host/admission.test.ts) | 87 |
| [packages/chord/test/host/follow.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/test/host/follow.test.ts) | 85 |
| [packages/chord/test/host/host.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/test/host/host.test.ts) | 84 |
| [packages/chord/test/remote/provider.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/test/remote/provider.test.ts) | 79 |
| [packages/chord/test/node/workers/workers.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/test/node/workers/workers.test.ts) | 77 |
| [packages/chord/test/node/plugins/watcher.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/test/node/plugins/watcher.test.ts) | 75 |
| [packages/chord/test/delta-tracker/tracker.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/test/delta-tracker/tracker.test.ts) | 74 |
| [packages/chord/test/remote/hold.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/test/remote/hold.test.ts) | 74 |
| [packages/chord/test/host/ordered-list.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/test/host/ordered-list.test.ts) | 73 |
| [packages/chord/test/host/adapted.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/test/host/adapted.test.ts) | 61 |
| [packages/chord/test/host/ordered-source.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/test/host/ordered-source.test.ts) | 61 |
| [packages/chord/test/jobs/job.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/test/jobs/job.test.ts) | 57 |
| [packages/chord/test/link/message.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/test/link/message.test.ts) | 54 |
| [packages/chord/test/remote/relay.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/test/remote/relay.test.ts) | 54 |
| [packages/chord/test/host/route.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/test/host/route.test.ts) | 52 |

300 more test files not listed (320 files, 4645 cases in total).

Cases = occurrences of `it(` / `test(` in the source (static count; tests were not run).

*12 Infra*

## Cross-links

### [schema](https://pi-analysis-apv.pages.dev/blog/schema/)

JSON Schema builders and validation for contracts and documents

Done

### [durable](https://pi-analysis-apv.pages.dev/blog/durable/)

the session commit line is the Writer; documents and Context come from chord

Done

### [p4](https://pi-analysis-apv.pages.dev/blog/p4/)

the server, one worker per session, plugin facets

Done

### [env](https://pi-analysis-apv.pages.dev/blog/env/)

the remote execution client; depends on chord and durable

Done

## Also see

- [▶ Package slides (10)](https://pi-analysis-apv.pages.dev/code/v1.10.0/packages/chord/slides.html)
- [GitHub · packages/chord · v1.10.0](https://github.com/earendil-works/pi/tree/v1.10.0/packages/chord)
