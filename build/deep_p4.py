# apps/p4 deep dive. Same section schema as the package pages.
U = 'apps/p4/src/'
SLIDE_KEYS = ['p4_arch', 'p4_cmd', 'p4_worker', 'p4_plugins', 'p4_paths', 'p4_stack', 'p4_apps', 'p4_trust']

INTRO = dict(
 takeaway=("p4 是「每人一个 Pi」：本机一个服务器，每个会话一个 worker 进程，命令 `p4` 负责把它拉起来。插件是 Chord 的 facet。会话里的代理跑在 pi-durable 上，而不是 pi-coding-agent。",
           "p4 is one Pi per person: a server on your machine, one worker process per session, and the `p4` command that starts it. Plugins are Chord facets. The agent inside a session runs on pi-durable, not on pi-coding-agent."),
 role=("私有包 `@earendil-works/p4`，版本 0.0.1，要求 Node 26.3.1 或更新。同目录还有原型 `apps/p2`，以及桌面包壳 `p4-mac`、`p4-windows` 和 `p2-mac`。",
       "Private package `@earendil-works/p4`, version 0.0.1, requiring Node 26.3.1 or newer. The same directory also holds the prototype `apps/p2` and the desktop shells `p4-mac`, `p4-windows` and `p2-mac`."),
)

SECTIONS = [
dict(id="p4-arch", group="arch", layer="modes", diagram="p4_arch",
 title=("三个进程", "Three processes"),
 takeaway=("`supervisor.ts` 在后台拉起 `server.ts`。服务器在插件加载之前准备好锁、store、Chord 宿主和到会话 worker 的路由。`runner` 插件为每个会话 fork 一个 `worker.ts`。命令通过数据目录里的 socket 跟它们说话，不走 HTTP。",
           "`supervisor.ts` starts `server.ts` in the background. Before plugins load, the server prepares the lock, the store, the Chord host and the route to session workers. The `runner` plugin forks one `worker.ts` per session. The command talks to them through sockets in the data directory, not over HTTP."),
 points=[
  ("`server.sock` 既是服务器的锁，也是命令通道。`supervisor.sock` 在服务器还没起来时也能找到 supervisor。", "`server.sock` is both the server's lock and the command channel. `supervisor.sock` finds the supervisor even while no server is running."),
  ("store 打开失败时服务器以非 0 退出，supervisor 会再启动它。", "If the store fails to open, the server exits non-zero and the supervisor starts it again."),
 ],
 how=[
  ("`p4` 若服务器没在跑，就让 supervisor 在后台启动它，然后打印端口。", "If the server is not running, `p4` has the supervisor start it in the background, then prints the port."),
  ("有人持有会话上的对象、并且路由放行时，worker 才启动。", "A worker starts when someone holds an object on the session and the route admits them."),
 ],
 files=[
  (U + "server.ts", r"The p4 server's bootstrap", "server.ts", "插件之前的引导", "bootstrap before plugins"),
  (U + "worker.ts", r"A session worker's bootstrap", "worker.ts", "一个会话的进程", "one session's process"),
  (U + "supervisor.ts", r"The background server's supervisor", "supervisor.ts", "崩溃后重启", "restart after a crash"),
  (U + "bin.ts", r"The `p4` command", "bin.ts", "命令", "the command"),
 ]),

dict(id="p4-cmd", group="flows", layer="modes", diagram="p4_cmd",
 title=("命令", "The command"),
 takeaway=("不带子命令（或 `start`）会在后台启动默认 Pi 并打印端口。`server` 在前台跑。`apply` 构建自上次启动或上次 apply 以来改过的插件并 rollout。`restore` 从备份做出一个新的 Pi。默认 Pi 名叫 `default`，端口 8799。",
           "No subcommand (or `start`) starts the default Pi in the background and prints its port. `server` runs it in the foreground. `apply` builds plugins changed since the last start or apply and rolls them out. `restore` makes a new Pi from a backup. The default Pi is named `default`, on port 8799."),
 points=[
  ("`--pi <name>` 选择 Pi。`--dir <path>` 把一个 Pi 的全部文件放进一个目录。", "`--pi <name>` picks a Pi. `--dir <path>` keeps one Pi entirely in one directory."),
  ("`--json` 只对 `paths` 有效，打出一份 JSON。", "`--json` applies only to `paths`, which then prints one JSON object."),
  ("Node 太旧时 `minimum-node.ts` 在做任何事之前退出，提示需要 26.3.1。", "If Node is too old, `minimum-node.ts` exits before anything else and says 26.3.1 is required."),
 ],
 how=[
  ("`p4 status` 看端口、pid、数据目录和版本。", "`p4 status` shows the port, pid, data directory and version."),
  ("`p4 apply` 发布插件；base 的 `src/` 改动会标成需要 `p4 restart`。", "`p4 apply` publishes plugins. Edits under base `src/` are reported as needing `p4 restart`."),
 ],
 files=[
  (U + "bin.ts", r"Commands:", "usage", "子命令列表", "the subcommand list"),
  (U + "files.ts", r"DEFAULT_PORT = 8799", "DEFAULT_PORT", "默认端口", "the default port"),
  (U + "minimum-node.ts", r'MINIMUM_NODE = "26.3.1"', "MINIMUM_NODE", "最低 Node", "minimum Node"),
 ]),

dict(id="p4-worker", group="flows", layer="modes", diagram="p4_worker",
 title=("会话 worker", "Session workers"),
 takeaway=("worker 先拿 Chord 的 `processLock`，这样崩溃后还在关 store 的上一个进程可以先结束。然后它打开这个会话的 store，serve `WorkerRuntime` 和 `WorkerBusy`，用 `createPluginRuntime` 加载插件，再说 `ready`。关闭时先关宿主再关 store，3 秒内没完成就退出。",
           "The worker takes Chord's `processLock` first, so a previous process still closing the store after a crash can finish. It then opens this session's store, serves `WorkerRuntime` and `WorkerBusy`, loads plugins with `createPluginRuntime`, and says `ready`. On shutdown it closes the host, then the store, and exits if that does not finish in 3 seconds."),
 points=[
  ("服务器自己的代码总能持有会话上的对象。其他人要等 `SessionAccess`（base 声明，sessions 插件提供）。", "The server's own code may always hold an object on a session. Anyone else waits for `SessionAccess`, declared by the base and served by the sessions plugin."),
  ("worker 之间互不可达。空闲后被停下；崩溃的会话保持失败，直到重试或 apply。", "Workers cannot reach each other. An idle worker is stopped. A crashed session stays failed until a retry or an apply."),
 ],
 how=[
  ("`ipcLink(process)` 把父进程的 IPC 端口包成 Chord 链接。控制消息走同一条通道。", "`ipcLink(process)` wraps the parent IPC port as a Chord link. Control messages travel on the same channel."),
  ("`createNodePiImages` 来自 `pi-durable` 的 images 入口。", "`createNodePiImages` comes from pi-durable's images entry."),
 ],
 files=[
  (U + "worker.ts", r"export const FORCED_EXIT_MS = 3000", "FORCED_EXIT_MS", "关闭时限", "the shutdown limit"),
  (U + "worker.ts", r"ipcLink\(process as unknown as IpcPort\)", "ipcLink", "和服务器的链接", "the link to the server"),
  (U + "worker.ts", r"createPluginRuntime\(\)", "createPluginRuntime()", "加载已构建的插件", "load plugins that are already built"),
 ]),

dict(id="p4-plugins", group="flows", layer="modes", diagram="p4_plugins",
 title=("插件 API", "The plugin API"),
 takeaway=("插件只从 `@earendil-works/p4/v1`、`/v1/server`、`/v1/worker`、`/v1/web` 以及某个插件的契约入口导入。每个导入方拿到一份打包副本，所以改一个插件就是一次重载。`plugins/` 里每个目录一个插件，包括 runner、harness、sessions、tools。",
           "A plugin imports p4 only through `@earendil-works/p4/v1`, `/v1/server`, `/v1/worker`, `/v1/web`, and a plugin's contract entry. Each importer gets a bundled copy, so editing one plugin is a reload. Each directory under `plugins/` is one plugin, including runner, harness, sessions and tools."),
 points=[
  ("`runner` 为每个会话 fork 一个进程。`harness` 在那个进程里用 Durable 跑代理。", "`runner` forks one process per session. `harness` runs the agent there on Durable."),
  ("`/v1/testing` 提供 `testPlugin` 和 `testServer`，给插件自己的测试用。", "`/v1/testing` provides `testPlugin` and `testServer` for a plugin's own tests."),
  ("base（`src/`）的改动不会热加载。", "Edits to the base (`src/`) are not hot-loaded."),
 ],
 how=[
  ("`p4 apply` 构建改过的插件并 rollout。", "`p4 apply` builds the changed plugins and rolls them out."),
  ("网页 facet 还可以用页面的宿主包，版本与 p4 相同。", "A web facet may also use the page's host packages, at p4's versions."),
 ],
 files=[
  ("apps/p4/package.json", r'"./v1"', "exports", "插件入口", "plugin entries"),
  ("apps/p4/plugins/runner", None, "plugins/runner", "每会话一个进程", "one process per session"),
  ("apps/p4/plugins/harness", None, "plugins/harness", "Durable 上的代理", "the agent on Durable"),
 ]),

dict(id="p4-paths", group="types", layer="modes", diagram="p4_paths",
 title=("文件放在哪", "Where files live"),
 takeaway=("一个 Pi 的配置、数据、日志和缓存分开放。macOS 上配置在 `~/.config/pi/pis/<name>`，数据在 `~/Library/Application Support/Pi/Pis/<name>`。Linux 用 XDG 目录。macOS 不读 `XDG_*`，这样从 Finder 启动的应用和终端里的 `p4` 找到同一个 Pi。",
           "A Pi's config, data, log and cache live apart. On macOS, config is `~/.config/pi/pis/<name>` and data is `~/Library/Application Support/Pi/Pis/<name>`. Linux uses the XDG directories. macOS does not read `XDG_*`, so an app launched from Finder and `p4` in a terminal find the same Pi."),
 points=[
  ("`p4 paths` 打印这些路径。`--json` 打成一个对象。", "`p4 paths` prints the paths. `--json` prints one object."),
  ("`--dir` 把四类文件都放进你给的目录（日志在 `logs/`，缓存在 `cache/`）。", "`--dir` puts all four kinds under the directory you give (logs in `logs/`, cache in `cache/`)."),
 ],
 how=[
  ("默认 Pi 的名字是 `default`。", "The default Pi's name is `default`."),
  ("旧布局 `~/.pi/p4/<name>` 不会自动迁移。README 写了要停掉之后手动移动哪些文件。", "An older layout at `~/.pi/p4/<name>` is not migrated for you. The README says which files to move after you stop it."),
 ],
 files=[
  ("apps/p4/README.md", r"~/.config/pi/pis/<name>", "README", "路径表", "the path table"),
  (U + "files.ts", r"export const DEFAULT_PORT", "files.ts", "端口与路径", "port and paths"),
 ]),

dict(id="p4-stack", group="arch", layer="modes", diagram="p4_stack",
 title=("依赖的包", "Packages it uses"),
 takeaway=("p4 依赖 chord、pi-durable、pi-ai、pi-env、pi-mcp、pi-codemode 和 pi-schema。它不依赖 pi-coding-agent，也不依赖 pi-agent-core。编码工具在 `plugins/tools`，模型循环在 `plugins/harness` 的 Durable 里。",
           "p4 depends on chord, pi-durable, pi-ai, pi-env, pi-mcp, pi-codemode and pi-schema. It does not depend on pi-coding-agent or pi-agent-core. Coding tools live in `plugins/tools`. The model loop is Durable inside `plugins/harness`."),
 points=[
  ("这和 CLI 是两条产品线：`pi` 命令来自 pi-coding-agent，用 JSONL 会话；p4 用 Durable 的存储和 Chord 的进程。", "These are two product lines: the `pi` command comes from pi-coding-agent and uses JSONL sessions; p4 uses Durable's storage and Chord's processes."),
 ],
 how=[
  ("看 `apps/p4/package.json` 的 dependencies。", "Read dependencies in `apps/p4/package.json`."),
 ],
 files=[
  ("apps/p4/package.json", r'"@earendil-works/pi-durable"', "package.json", "依赖 durable 而非 coding-agent", "depends on durable, not coding-agent"),
  ("apps/p4/plugins/harness", None, "plugins/harness", "代理运行时", "the agent runtime"),
 ]),

dict(id="p4-apps", group="arch", layer="modes", diagram="p4_apps",
 title=("同仓库的其他应用", "The other apps in this repo"),
 takeaway=("`apps/p2` 是更早的自托管界面，README 写明它是原型、很快会消失、不要依赖它。`p4-mac` 和 `p4-windows` 是原生窗口，显示本机 p4 的页面。`p2-mac` 是给 p2 的菜单栏应用。",
           "`apps/p2` is the earlier self-hosted UI. Its README says it is a prototype, it will be gone soon, and you should not build on it. `p4-mac` and `p4-windows` are native windows that show the local p4 page. `p2-mac` is a menu-bar app for p2."),
 points=[
  ("p4-mac：SwiftUI WebView，macOS 26.2 或更新，仅 Apple Silicon。Debug 构建不自带运行时。", "p4-mac: SwiftUI WebView, macOS 26.2 or newer, Apple Silicon only. A Debug build ships no runtime."),
  ("p4-windows：WinUI 3。当前窗口显示的是 host-bridge 的占位页；本机 Pi 还在等 Windows 上安全的命令通道。", "p4-windows: WinUI 3. The window currently shows host-bridge stand-in pages. A Pi on this PC still waits for a command channel that is safe on Windows."),
  ("p2 默认端口 8788，数据目录 `~/.pi/p2`。", "p2's default port is 8788 and its data directory is `~/.pi/p2`."),
 ],
 how=[
  ("桌面应用打开已经跑着的页面，它们自己不是服务器。", "The desktop apps open a page that is already running. They are not the server."),
 ],
 files=[
  ("apps/p2/README.md", r"p2 is a prototype", "p2 README", "原型警告", "the prototype warning"),
  ("apps/p4-mac/README.md", r"The macOS app of p4", "p4-mac", "macOS 窗口", "the macOS window"),
  ("apps/p4-windows/README.md", r"For now the Pi is a stand-in", "p4-windows", "当前是占位页", "stand-in pages for now"),
  ("apps/p2-mac/README.md", r"A native macOS app for p2", "p2-mac", "p2 的菜单栏", "p2's menu bar"),
 ]),

dict(id="p4-trust", group="flows", layer="modes", diagram="p4_trust",
 title=("信任边界", "The trust boundary"),
 takeaway=("命令不发送 token。数据目录是私有的，socket 只给这个操作系统用户。同一用户的进程可以 stop 和 apply。p4 还不在 Windows 上跑，因为那里的命名管道会让每个本机用户都能碰到命令通道。",
           "The command sends no token. The data directory is private, so the socket belongs to that OS user. Processes of the same user may stop and apply. p4 does not run on Windows yet, because a named pipe there would let every local user reach the command channel."),
 points=[
  ("supervisor 把崩溃后的重启间隔从 1 秒加倍到最多 30 秒。子进程若跑满 60 秒，下一次等待回到 1 秒。", "The supervisor doubles the post-crash delay from 1 second up to 30 seconds. If the child ran for 60 seconds, the next wait goes back to 1 second."),
  ("退出码 0 表示被停下。`RESTART_EXIT` 表示服务器要求马上再启动。", "Exit code 0 means it was stopped. `RESTART_EXIT` means the server asked to be started again at once."),
 ],
 how=[
  ("`p4 stop` 即使服务器当前没在跑，也能通过 supervisor.sock 找到 supervisor。", "`p4 stop` can find the supervisor through supervisor.sock even while no server is running."),
 ],
 files=[
  ("apps/p4/README.md", r"the trust boundary is the OS user", "README", "信任边界", "the trust boundary"),
  (U + "supervisor.ts", r"FIRST_DELAY_MS = 1000", "FIRST_DELAY_MS", "崩溃后先等 1 秒", "wait 1 second after a crash"),
  (U + "local-socket.ts", r"supervisorSocket", "local-socket.ts", "socket 锁", "the socket locks"),
 ]),
]

EXT_POINTS = [
 ("@earendil-works/p4/v1", ("插件唯一允许的导入面：server、worker、web，以及每个内置插件的契约。", "The only import surface plugins may use: server, worker, web, and each built-in plugin's contract.")),
 ("plugins/<name>", ("一个目录一个插件。改完用 p4 apply 发布。", "One directory per plugin. Publish an edit with p4 apply.")),
 ("SessionAccess", ("谁可以持有一个会话上的对象，从而把它的 worker 拉起来。", "Who may hold an object on a session, and therefore start its worker.")),
 ("testPlugin / testServer", ("/v1/testing：按生产构建测一个 facet，或拉起带真实 worker 的服务器。", "/v1/testing: test one facet as production builds it, or start the real server with real workers.")),
]
XREF = [('chord', ('宿主、facet、ipcLink 和插件 rollout', 'hosts, facets, ipcLink and plugin rollout')),
        ('durable', ('会话 worker 里的代理循环与存储', 'the agent loop and storage inside a session worker')),
        ('schema', ('插件契约的 JSON Schema', 'JSON Schema for plugin contracts')),
        ('coding-agent', ('另一条产品线：pi 命令，不参与 p4 的依赖', 'the other product line: the pi command, not a p4 dependency'))]
