# chord v2 deep dive. Same section schema as deep_agent.py.
from pkgsrc import users_of
U = 'packages/chord/src/'
SLIDE_KEYS = ['chord_arch', 'chord_facets', 'chord_reload', 'chord_services', 'chord_remote', 'chord_state', 'chord_delta', 'chord_bundle']
_US = users_of('@earendil-works/chord')
_USZ = '、'.join(f'`{a}`（{b} 个文件）' for a, b in _US)
_USE = ', '.join(f'`{a}` ({b} files)' for a, b in _US)

INTRO = dict(
 takeaway=("`chord` v2 是一个跨进程的对象运行时：插件用 facet 声明对象类型，宿主激活它们，调用方拿到的是引用而不是对象。文档在事务里修改，链接把同一套引用带到另一个进程，rollout 可以在宿主还在跑的时候换掉插件代码。",
           "`chord` v2 is an object runtime across processes: plugins declare object types with facets, the host activates them, and callers hold references rather than objects. Documents change in transactions, links carry the same references into another process, and a rollout can swap plugin code while hosts keep running."),
 role=(f"运行时依赖只有 `pi-schema` 与 `pi-telemetry`。`src` 里 import 它的是 {_USZ}。`pi-coding-agent` 不依赖它。",
       f"Runtime dependencies are only `pi-schema` and `pi-telemetry`. Importers under `src` are {_USE}. `pi-coding-agent` does not depend on it."),
)

SECTIONS = [
dict(id="chord-arch", group="arch", layer="infra", diagram="chord_arch",
 title=("模块结构", "Module structure"),
 takeaway=("根入口把契约、宿主、文档、作业、链接和 store `export *` 出来。HTTP、worker、插件构建、网页和终端都是单独的子路径，这样浏览器包不会带上 esbuild。",
           "The root `export *`s contracts, the host, documents, jobs, links and the store. HTTP, workers, plugin builds, the web and the terminal are separate subpaths, so a browser bundle does not pull in esbuild."),
 points=[
  ("`src/index.ts` 第一行写明这是 chord v2，并且是实验性的。", "The first line of `src/index.ts` says this is chord v2, and experimental."),
  ("`pi-coding-agent` 的 `src` 里没有任何 chord import。chord 的用户是 durable、env 和 apps（p4、p2）。", "`pi-coding-agent`'s `src` has no chord import. Chord's users are durable, env and the apps (p4, p2)."),
  ("内部依赖只有两个：`pi-schema`（契约和文档的 JSON Schema）和 `pi-telemetry`。", "Two internal dependencies: `pi-schema` (JSON Schema for contracts and documents) and `pi-telemetry`."),
 ],
 how=[
  ("应用从 `@earendil-works/chord` 引入 `createHost`、`defineFacet`、`local`。", "An app imports `createHost`, `defineFacet` and `local` from `@earendil-works/chord`."),
  ("Node 侧的插件与 worker 从 `@earendil-works/chord/plugins` 和 `@earendil-works/chord/workers` 引入。", "Node-side plugins and workers come from `@earendil-works/chord/plugins` and `@earendil-works/chord/workers`."),
  ("取消和 span 从 `@earendil-works/chord/context` 来，`BACKGROUND_CONTEXT` 不取消、span 是空操作。", "Cancellation and spans come from `@earendil-works/chord/context`. `BACKGROUND_CONTEXT` never cancels and uses a no-op span."),
 ],
 files=[
  (U + "index.ts", r"Chord \(`@earendil-works/chord`, v2", "index.ts", "v2 根入口", "the v2 root"),
  (U + "host/host.ts", r"^export function createHost", "createHost()", "创建一个宿主", "create a host"),
  (U + "host/facet.ts", r"^export function defineFacet", "defineFacet()", "声明一个 facet", "declare a facet"),
  (U + "contracts/declare.ts", r"^export function local", "local()", "声明本地契约", "declare a local contract"),
 ]),

dict(id="chord-facets", group="flows", layer="infra", diagram="chord_facets",
 title=("Facet 与宿主", "Facets and the host"),
 takeaway=("`defineFacet` 的工厂只声明：`host.serve` 一种类型，返回成员的实现。`createHost` 再 `load` 才会激活。`host.get` 返回的引用在解析之后是活的，state 有值，method 可以调用。",
           "`defineFacet`'s factory only declares: `host.serve` a type and return the member implementations. Nothing activates until `createHost` then `load`. The reference from `host.get` is live once it resolves: state has values and methods can be called."),
 points=[
  ("空 params 的对象在 load 时激活，一直活到宿主关闭。带 params 的对象在有引用时才活。", "An object with empty params activates at load and lives until the host closes. An object with params lives while it is referenced."),
  ("`host.hold` 立刻给一个引用，状态会经过 loading，然后 live。", "`host.hold` returns a reference at once; its state goes through loading, then live."),
  ("最后一个 `release()` 结束对象。`host.close` 先关链接，再以原因 `close` 关掉 native。", "The last `release()` ends the object. `host.close` closes links, then natives with reason `close`."),
 ],
 how=[
  ("`const facet = defineFacet((host) => { host.serve(Greeter, ({ language }) => ({ … })) })`。", "`const facet = defineFacet((host) => { host.serve(Greeter, ({ language }) => ({ … })) })`."),
  ("`const host = createHost({ principal, onError })`，然后 `await host.load([{ name, facet }], context)`。", "`const host = createHost({ principal, onError })`, then `await host.load([{ name, facet }], context)`."),
  ("`const german = await host.get(Greeter, { language: \"de\" }, context)`，用完 `german.release()`。", "`const german = await host.get(Greeter, { language: \"de\" }, context)`, then `german.release()`."),
 ],
 files=[
  (U + "host/facet.ts", r"^export function defineFacet", "defineFacet()", "工厂只声明", "the factory only declares"),
  (U + "host/host.ts", r"^export function createHost", "createHost()", "宿主", "the host"),
  (U + "host/README.md", r"await host.load\(", "host/README.md", "注释过的例子", "the commented example"),
 ]),

dict(id="chord-reload", group="flows", layer="infra", diagram="chord_reload",
 title=("插件重载", "Plugin reload"),
 takeaway=("`createPlugins` 发现插件、用 esbuild 的 `buildFacet` 构建，并按 host kind 维持当前脚本集。`rollout` 按步骤重载宿主：没改的插件仍是同一个 facet 对象，构建失败则留下上次加载成功的 facet。",
           "`createPlugins` discovers plugins, builds them with esbuild's `buildFacet`, and keeps the current script set per host kind. `rollout` reloads hosts step by step: an unchanged plugin stays the same facet object, and a failed build keeps the facet that loaded last time."),
 points=[
  ("rollout 的每一步对它的每个宿主给出一个结果：`reloaded` 带报告，或者这一步失败。", "Each rollout step yields one result per host: `reloaded` with a report, or the step failed."),
  ("worker 不跑 esbuild。它用 `createPluginRuntime` 加载已经构建好的脚本。", "A worker does not run esbuild. It loads already-built scripts with `createPluginRuntime`."),
  ("p4 的 `p4 apply` 用这条路径发布改过的插件；base 源码（`src/`）的改动记为需要重启，不会热加载。", "p4's `p4 apply` publishes changed plugins on this path. Edits to base source (`src/`) are recorded as restart needed and are not hot-loaded."),
 ],
 how=[
  ("`createPlugins(options, context)` 拿到发现、构建、安装和监视。", "`createPlugins(options, context)` covers discovery, builds, installs and the watcher."),
  ("`buildFacet` 在 `node/plugins/build.ts`，用 esbuild，并对照应用的 API。", "`buildFacet` in `node/plugins/build.ts` uses esbuild and checks the result against the app's API."),
  ("`rollout` 按应用给出的步骤顺序跑，一步里每个宿主一个结果。", "`rollout` runs the app's steps in order, one result per host in a step."),
 ],
 files=[
  (U + "node/plugins/plugins.ts", r"^export function createPlugins", "createPlugins()", "发现、构建、rollout", "discover, build, roll out"),
  (U + "node/plugins/build.ts", r"^export async function buildFacet", "buildFacet()", "esbuild", "esbuild"),
  (U + "node/plugins/runtime.ts", r"^export function createPluginRuntime", "createPluginRuntime()", "worker 侧加载", "load on the worker side"),
 ]),

dict(id="chord-services", group="types", layer="infra", diagram="chord_services",
 title=("契约、引用与 principal", "Contracts, references, principals"),
 takeaway=("对象类型是一个运行时的契约：名字、版本、选出实例的 params、成员，以及它住在哪种宿主上。契约用 `pi-schema` 的构建器写成 JSON Schema。调用方持有引用；每次调用都带一个 principal，对象按 principal key 分开保存。",
           "An object type is a runtime contract: a name, a version, params that select the instance, members, and which host kind it lives on. Contracts are JSON Schema written with `pi-schema` builders. Callers hold a reference; every call carries a principal, and objects are kept per principal key."),
 points=[
  ("`local(name, { version, params, members })` 声明一个本地契约。成员可以是 state、method、event 等。", "`local(name, { version, params, members })` declares a local contract. Members can be state, methods, events and so on."),
  ("链接负责盖上 principal。宿主自己的请求用 `createHost({ principal })` 里的那个。", "Links stamp the principal. The host's own requests use the one in `createHost({ principal })`."),
  ("`Context` 同时带着 `abortSignal` 和 `telemetry`。适配器属于宿主，不会放进 Context。", "`Context` carries both an `abortSignal` and `telemetry`. Adapters belong to hosts and are never placed in a Context."),
 ],
 how=[
  ("从 `@earendil-works/chord` 引入 `local`、`method`、`obj`、`str`，和 schema 构建器是同一包。", "Import `local`, `method`, `obj` and `str` from `@earendil-works/chord`; the schema builders ship in the same package."),
  ("`await host.get(Type, params, context)` 得到引用。", "`await host.get(Type, params, context)` returns the reference."),
  ("方法调用把 context 放在最后：`greet({ name }, context)`。", "A method takes the context last: `greet({ name }, context)`."),
 ],
 files=[
  (U + "contracts/declare.ts", r"^export function local", "local()", "本地契约", "a local contract"),
  (U + "context/index.ts", r"BACKGROUND_CONTEXT", "BACKGROUND_CONTEXT", "不取消的上下文", "a context that never cancels"),
  (U + "index.ts", r'export \* from "./contracts/index.ts"', "contracts", "根入口再导出", "re-exported from the root"),
 ]),

dict(id="chord-remote", group="flows", layer="infra", diagram="chord_remote",
 title=("链接与 worker", "Links and workers"),
 takeaway=("一条 `Link` 把引用带到另一个进程，调用方式不变。同进程用 `memoryLinkPair()`，Node IPC 用 `ipcLink(port)`，浏览器用 `webSocketLink(socket)`。`createWorkers` 按地址 fork worker，用时才起，空闲就停。",
           "A `Link` carries references into another process without changing how you call them. `memoryLinkPair()` stays in-process, `ipcLink(port)` is Node IPC, and `webSocketLink(socket)` is the browser. `createWorkers` forks one worker per address, started on demand and stopped when idle."),
 points=[
  ("p4 的会话 worker 用 `ipcLink`：控制消息走同一条 IPC 通道，跟在链接帧旁边。", "p4's session worker uses `ipcLink`: control messages travel on the same IPC channel, beside the link's frames."),
  ("worker 入口是 `workerMain`，从 `@earendil-works/chord/workers/child` 引入，这样 worker 包不必带上 esbuild。", "The worker entry is `workerMain`, imported from `@earendil-works/chord/workers/child`, so the worker bundle does not include esbuild."),
  ("可寻址的宿主按 host kind 区分。服务器把某个 kind 的持有转到那个地址的 worker。", "Addressable hosts are distinguished by host kind. A server routes a hold of a worker kind to the worker of that address."),
 ],
 how=[
  ("`const [a, b] = memoryLinkPair()`，测试里两边互为对端。", "`const [a, b] = memoryLinkPair()`: in tests each side is the other's peer."),
  ("`ipcLink(process)` 把当前进程的 IPC 端口包成一条链接。p4 的 `worker.ts` 这样做。", "`ipcLink(process)` wraps the current process's IPC port as a link. p4's `worker.ts` does this."),
  ("`createWorkers` 在 `@earendil-works/chord/workers`。", "`createWorkers` lives in `@earendil-works/chord/workers`."),
 ],
 files=[
  (U + "link/link.ts", r"^export function memoryLinkPair", "memoryLinkPair()", "同进程的一对", "an in-process pair"),
  (U + "link/ipc.ts", r"^export function ipcLink", "ipcLink()", "Node IPC", "Node IPC"),
  (U + "link/websocket.ts", r"^export function webSocketLink", "webSocketLink()", "WebSocket", "WebSocket"),
  ("apps/p4/src/worker.ts", r"ipcLink\(process as unknown as IpcPort\)", "worker.ts", "p4 的会话 worker", "p4's session worker"),
 ]),

dict(id="chord-state", group="flows", layer="infra", diagram="chord_state",
 title=("文档与事务", "Documents and transactions"),
 takeaway=("`defineDocument` 声明对象拥有的一份 JSON。`self.document` 在激活时挂上它；`self.tx` 在草稿上修改，提交之后观察者才看得到。`self.derive` 从别的 watchable 算出一个值。需要持久化时，文档写进这个宿主的 store。",
           "`defineDocument` declares JSON an object owns. `self.document` attaches it at activation; `self.tx` edits a draft, and observers see it after the commit. `self.derive` computes a value from other watchables. When a document persists, it is written to that host's store."),
 points=[
  ("文档可以是单例，也可以按字符串 key 或按某种 host 地址分成多份。", "A document can be a singleton, or many per object, keyed by a string or by an address of a host kind."),
  ("durable 使用 chord 的文档和 Context，但会话的提交线是它自己的 `Writer`，不是 chord 的 store。", "Durable uses Chord documents and Context, but a session's commit line is its own `Writer`, not Chord's store."),
  ("`persist: true` 的文档存在宿主 store 里，可以按地址导出和导入。", "A document with `persist: true` lives in the host store and can be exported and imported per address."),
 ],
 how=[
  ("`const NotesDoc = defineDocument(\"notes\", { schema, persist: true })`。", "`const NotesDoc = defineDocument(\"notes\", { schema, persist: true })`."),
  ("工厂里 `const notes = self.document(NotesDoc)`。", "In the factory, `const notes = self.document(NotesDoc)`."),
  ("`await self.tx(async (tx) => { (await tx.draft(notes)).list.push({ text }) }, ctx)`。", "`await self.tx(async (tx) => { (await tx.draft(notes)).list.push({ text }) }, ctx)`."),
 ],
 files=[
  (U + "documents/definition.ts", r"^export function defineDocument", "defineDocument()", "声明文档", "declare a document"),
  (U + "host/README.md", r"self\.tx\(async \(tx\) =>", "self.tx", "事务例子", "the transaction example"),
  (U + "store/index.ts", r"export", "store/", "宿主的 store", "the host store"),
 ]),

dict(id="chord-delta", group="types", layer="infra", diagram="chord_delta",
 title=("JSON 增量", "JSON deltas"),
 takeaway=("`@earendil-works/chord/delta` 仍是那套事务性的 JSON 追踪：7 种 op（`r s d a t p m`），一批里路径第二次出现才编号，缩短的元组复用上一个 op 的路径。超过 4,096 个 op 就折叠成一个替换根。",
           "`@earendil-works/chord/delta` is still the transactional JSON tracker: 7 ops (`r s d a t p m`), a path is numbered only on its second use in a batch, and a shortened tuple reuses the previous op's path. More than 4,096 ops fold into one root replacement."),
 points=[
  ("字符串如果只是在末尾追加，会变成 `a`；旧值的后缀是新值的前缀时，用 `t` 再加 `a`。重叠扫描最多 65,536 个字符。", "A string that only grows at the end becomes `a`. When the old suffix is the new prefix, the diff emits `t` then `a`. The overlap scan stops at 65,536 characters."),
  ("这套编码给复制的 JSON 用，例如 durable 观察会话时带上的 op。它不负责对象的激活。", "This encoding is for replicated JSON, such as the ops Durable attaches when you watch a conversation. It does not activate objects."),
 ],
 how=[
  ("`track()` 得到一份草稿；`prepare` / `adopt` 把修改收成 op。", "`track()` gives a draft; `prepare` / `adopt` turn the edits into ops."),
  ("编码器在一批内维护路径字典；替换、关闭或重新 hydrate 时清空。", "The encoder keeps a path dictionary for one batch; it is cleared on replace, close or re-hydrate."),
 ],
 files=[
  (U + "delta/index.ts", r"export type Op =", "Op", "7 种 op", "the 7 ops"),
  (U + "delta/tracker.ts", r"MAX_DELTA_OPERATIONS = 4_096", "MAX_DELTA_OPERATIONS", "4,096 之后折叠", "fold after 4,096"),
  (U + "delta/diff.ts", r"DEFAULT_OVERLAP_SCAN = 65_536", "DEFAULT_OVERLAP_SCAN", "字符串重叠扫描", "string overlap scan"),
 ]),

dict(id="chord-bundle", group="flows", layer="infra", diagram="chord_bundle",
 title=("插件如何进进程", "How a plugin enters a process"),
 takeaway=("服务器和开发进程用 `@earendil-works/chord/plugins`：`buildFacet` 调用 esbuild，`createPlugins` 负责发现和 rollout。worker 只用 `@earendil-works/chord/plugins/runtime` 的 `createPluginRuntime`，加载已经构建好的脚本。",
           "The server and dev processes use `@earendil-works/chord/plugins`: `buildFacet` calls esbuild, and `createPlugins` discovers and rolls out. A worker uses only `createPluginRuntime` from `@earendil-works/chord/plugins/runtime` and loads scripts that are already built."),
 points=[
  ("esbuild、`ws` 和 `react` 是可选 peer，只在用到 `/plugins`、`/http`、`/tui` 或 `/react` 时才需要。", "esbuild, `ws` and `react` are optional peers, needed only when you use `/plugins`, `/http`, `/tui` or `/react`."),
  ("p4 把插件 API 收成 `@earendil-works/p4/v1` 等入口，每个导入方拿到自己的一份打包副本，所以改一个插件就是一次重载。", "p4 exposes the plugin API as `@earendil-works/p4/v1` and related entries. Each importer gets its own bundled copy, so editing one plugin is a reload."),
 ],
 how=[
  ("开发：改插件 → `buildFacet` → rollout 到正在跑的宿主。", "In development: edit a plugin → `buildFacet` → roll it out to the running hosts."),
  ("worker 启动：`createPluginRuntime()`，再 `host.load` 已经构建好的 facet。", "On worker start: `createPluginRuntime()`, then `host.load` the facets that were already built."),
 ],
 files=[
  (U + "node/plugins/build.ts", r"^export async function buildFacet", "buildFacet()", "esbuild", "esbuild"),
  (U + "node/plugins/plugins.ts", r"^export function createPlugins", "createPlugins()", "发现与 rollout", "discovery and rollout"),
  (U + "node/plugins/runtime.ts", r"^export function createPluginRuntime", "createPluginRuntime()", "不含 esbuild", "without esbuild"),
 ]),
]

EXT_POINTS = [
 ("defineFacet(setup)", ("为一个宿主声明要 serve 的类型。工厂只声明，宿主才激活。", "Declare the types one host serves. The factory only declares; the host activates.")),
 ("local(name, spec)", ("用 pi-schema 写一个对象契约。", "Write an object contract with pi-schema.")),
 ("defineDocument(name, options)", ("声明对象拥有的 JSON，可选持久化。", "Declare JSON an object owns, optionally persisted.")),
 ("createPlugins / buildFacet", ("在 Node 里发现、构建并 rollout 插件。", "Discover, build and roll out plugins on Node.")),
 ("Link", ("memoryLinkPair、ipcLink 或 webSocketLink，把引用带到另一个进程。", "memoryLinkPair, ipcLink or webSocketLink, to carry references into another process.")),
 ("@earendil-works/chord/delta", ("单独使用 JSON 追踪和线上编码。", "Use the JSON tracker and the wire encoding on their own.")),
]
XREF = [('schema', ('契约和文档的 JSON Schema 构建器与校验', 'JSON Schema builders and validation for contracts and documents')),
        ('durable', ('会话提交线在 Writer；文档和 Context 来自 chord', 'the session commit line is the Writer; documents and Context come from chord')),
        ('p4', ('服务器、每会话一个 worker、插件 facet', 'the server, one worker per session, plugin facets')),
        ('env', ('远程执行环境的客户端，依赖 chord 与 durable', 'the remote execution client; depends on chord and durable'))]
