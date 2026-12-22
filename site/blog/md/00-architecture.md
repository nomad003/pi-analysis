# Pi 三大框架

稳定的心智模型：两条并行运行时、一个可嵌入的 Durable，以及建在 Durable 与 Chord 上的 Roam。不写源码行号。

| | |
| --- | --- |
| 图 | 5 |
| 阅读 | 约 3 分钟 / 5 min |
| 交互版 | [打开](https://pi-analysis-apv.pages.dev/arch/index.html) |
| 长文版 | [打开](https://pi-analysis-apv.pages.dev/blog/architecture/) |
| 版本 | Pi v1.10.0 (`23b38e6`) |

*01 pi-coding-agent*

## 两个平面

> **一句话结论** 先分清两个平面：架构篇写稳定的心智模型，源码篇按快照对照实现。架构篇不绑版本，也不出现版本切换器。

![两个阅读平面，以及 CLI 与 Roam 两条运行时](images/fw_planes.svg)

两个阅读平面，以及 CLI 与 Roam 两条运行时

*02 pi-coding-agent*

## 两条运行时

> **一句话结论** Pi CLI 与 Pi Roam 是两条并行产品线。CLI 建在 pi-agent-core 与 pi-tui 上，不依赖 pi-durable 或 chord。Roam（原 apps/p4）建在 pi-durable 与 chord 上，不依赖 pi-agent-core 或 pi-tui。它们只共享底层：pi-ai、pi-codemode、pi-schema。

![两条运行时并行：CLI 走 agent-core + tui，Roam 走 durable + chord，只共享底层](images/fw_fork.svg)

两条运行时并行：CLI 走 agent-core + tui，Roam 走 durable + chord，只共享底层

### 怎么读这张图

- 左边是 `pi` 命令：coding-agent → agent-core，旁边是 tui。
- 右边是 `pi-roam`：apps/roam → durable → chord。
- 底下三块是共享库，不是第三条产品线。

### 这一层不绑版本

- 这里写的是边界和心智模型，不写源码行号。行号属于各版本快照页。
- v1.10.0 快照里应用目录仍叫 `apps/p4`；v1.11.0 起上游改名为 `apps/roam`。

*03 pi-coding-agent*

## Pi CLI

> **一句话结论** Pi CLI 是单进程的本地终端编码代理：pi-tui 把按键变成一帧，pi-agent-core 在内存里跑循环，模型、本地工具、MCP 与 codemode 都从这条循环出去，会话落在本地 JSONL 树。

![单进程：pi-tui → agent-core 内存循环 → 模型 / 工具 / MCP / codemode → 本地 JSONL 会话树](images/fw_cli.svg)

单进程：pi-tui → agent-core 内存循环 → 模型 / 工具 / MCP / codemode → 本地 JSONL 会话树

### 要点

- 入口是 `packages/coding-agent`，命令名 `pi`。
- 不依赖 pi-durable，也不依赖 chord。
- 四种模式仍是 interactive、print、json、rpc。

### 工作原理

1. TUI 或 RPC 把一次提示交给 AgentSession。
2. agent-core 在内存里循环：模型 → 工具 → 再模型。
3. 会话条目追加进 JSONL 树；进程没了，文件还在。

[在源码篇查看 v1.10.0 对应实现 → coding-agent](https://pi-analysis-apv.pages.dev/blog/coding-agent/)

*04 pi-agent-core*

## Pi Durable

> **一句话结论** Pi Durable 是可崩溃恢复的事务状态机：submit / abort 进入一条原子 Tx / commit，写入可插拔存储，再由 Scheduler 跑 Generation 与 Tools。等待时可以 park，醒来后 replay。

![submit / abort → 原子提交 → 可插拔存储 → 调度 → 生成与工具 → park / replay](images/fw_durable.svg)

submit / abort → 原子提交 → 可插拔存储 → 调度 → 生成与工具 → park / replay

### 要点

- 存储后端：Memory、JSONL、Node SQLite、Cloudflare SQLite、IndexedDB，以及 Chord Store。
- 一切先提交再展示。进程在回合中间死去，重新打开存储就从停下的地方继续。
- 它可以单独嵌入，不必带上 CLI 或 Roam。

### v1.11.0 的脚本 park

1. 工具可以返回 `{ kind: "wait" }`，调用不再占着进程。
2. codemode 的 `checkPark()` 发现脚本只在等已经 park 的子调用时，停掉 VM，把这次 park 存下来。
3. 子调用结束后重放脚本，把结果交回去，再继续。

[在源码篇查看 v1.10.0 对应实现 → durable](https://pi-analysis-apv.pages.dev/blog/durable/)

*05 Run modes*

## Pi Roam

> **一句话结论** Pi Roam 是自托管的多人代理平台，口号是「每人一个 Pi」。Chord 做跨进程插件宿主（热重载、RPC、delta 同步），Durable 在 `plugins/harness` 里给每个会话一个 worker。

![Chord 宿主 + 每会话 Durable worker；插件、角色，以及可选的 Radius](images/fw_roam.svg)

Chord 宿主 + 每会话 Durable worker；插件、角色，以及可选的 Radius

### 要点

- 仓库路径现在是 `apps/roam`，桌面壳是 `roam-mac`、`roam-windows`。v1.10.0 快照里它们还叫 `apps/p4`。
- `plugins/things` 给人、组和会话代理同一套角色：Viewer、Participant、Editor、Admin。
- Public Alpha 没有沙箱：代理在目标机器上拥有完整的 shell 权限。

### 怎么到达

1. 本机页面，或自己做的隧道。
2. 主人打开后，可选经 Radius Roaming 远程进入。
3. 命令走数据目录里的 socket，信任边界是操作系统用户。

[在源码篇查看 v1.10.0 对应实现 → apps/p4](https://pi-analysis-apv.pages.dev/blog/p4/)

*06 Infra*

## 对照表

> **一句话结论** 三列不是三代产品。CLI 是轻量终端代理，Durable 是可嵌入运行时，Roam 是建在 Durable 与 Chord 上的平台。

| 维度 | Pi CLI | Pi Durable | Pi Roam |
| --- | --- | --- | --- |
| 仓库路径 | `packages/coding-agent` | `packages/durable` | `apps/roam`（原 `apps/p4`） |
| 定位 | 单进程本地终端编码代理 | 可嵌入的可恢复运行时 | 自托管多人代理平台，每人一个 Pi |
| 运行时依赖 | pi-agent-core、pi-tui；不用 durable / chord | chord、pi-ai、pi-codemode、pi-schema | pi-durable、chord；不用 agent-core / tui |
| 执行模型 | 内存 runLoop，四种运行模式 | 任务状态机，调度器持有所有权 | 服务器 + 每会话一个 worker |
| 持久化 | 本地 JSONL 会话树 | Memory、JSONL、Node/CF SQLite、IndexedDB、Chord Store | 每会话 Durable 存储 + Chord 文档 |
| 崩溃恢复 / park | 会话文件可再打开；循环本身不跨崩溃续跑 | 从最后一次提交恢复；工具与 codemode 可 park | worker 崩溃后会话失败，直到重试或 apply |
| 协作 / 角色 | 一个人、一个终端 | 由宿主决定谁能提交 | Viewer / Participant / Editor / Admin，人和代理同一套 |
| 典型用途 | 本机改代码、脚本、RPC | 要跨崩溃、跨进程等待的宿主 | 多人会话、插件、远程机器 |

*07 Extensions*

## 为什么 Roam 不取代 CLI

> **一句话结论** Roam 解决的是多人、插件和远程机器。CLI 解决的是一个人在终端里立刻开始改代码。交互成本和架构边界都不同，Public Alpha 也还没准备好接过 CLI 的日常。

### 交互与启动成本

- CLI：一个命令、一个进程、一个终端。
- Roam：先拉起服务器和 worker，再在浏览器里进会话。
- 脚本、CI、RPC 仍然更适合 `pi` 的 print / json / rpc 模式。

### 解开的架构

- 轻量 CLI 与可扩展平台分开演进。
- Durable 可以单独嵌入别的宿主，不必经过 Roam。
- CLI 不背上 chord 插件宿主，Roam 也不背上 pi-tui。

*08 pi-agent-core*

## 按问题进入

> **一句话结论** 机制页按问题组织，不按仓库目录。每页末尾链到源码篇对应实现。

### [会话与状态](https://pi-analysis-apv.pages.dev/blog/session/)

CLI 本地 JSONL 会话树，对照 Durable 的事务状态机。

### [工具与执行](https://pi-analysis-apv.pages.dev/blog/tools/)

直接工具调用，对照 Code Mode 脚本与 checkPark()。

### [扩展与进程](https://pi-analysis-apv.pages.dev/blog/extensions/)

单进程 CLI 扩展，对照 Chord 跨进程插件宿主。

### [协作与权限](https://pi-analysis-apv.pages.dev/blog/collab/)

单人本地 shell，对照 Roam 的统一角色与 Alpha 限制。

### [架构演进线](https://pi-analysis-apv.pages.dev/blog/evolution/)

v1.1 → v1.10 → v1.11：为什么删掉三件套，为什么出现 durable + chord，p4 如何变成 Roam。

## 延伸

- [← 首页](https://pi-analysis-apv.pages.dev/index.html)
- [会话与状态](https://pi-analysis-apv.pages.dev/blog/session/)
- [工具与执行](https://pi-analysis-apv.pages.dev/blog/tools/)
- [扩展与进程](https://pi-analysis-apv.pages.dev/blog/extensions/)
- [协作与权限](https://pi-analysis-apv.pages.dev/blog/collab/)
- [架构演进线](https://pi-analysis-apv.pages.dev/blog/evolution/)
- [源码篇 v1.10.0](https://pi-analysis-apv.pages.dev/blog/overview/)
- [长文版](https://pi-analysis-apv.pages.dev/blog/architecture/index.html)

---

# English

Stable mental models: two parallel runtimes, an embeddable Durable, and Roam built on Durable and Chord. No source line numbers.

*5 diagrams · 5 min · [Interactive](https://pi-analysis-apv.pages.dev/arch/index.html) · [Blog](https://pi-analysis-apv.pages.dev/blog/architecture/)*

*01 pi-coding-agent*

## Two planes

> **Takeaway** Start with two planes: Architecture holds stable mental models; Source Reference reads one snapshot at a time. Architecture is versionless and has no version switcher.

![Two reading planes, and the CLI and Roam runtime lines](images/fw_planes.svg)

Two reading planes, and the CLI and Roam runtime lines

*02 pi-coding-agent*

## Two runtimes

> **Takeaway** Pi CLI and Pi Roam are two parallel product lines. The CLI is built on pi-agent-core and pi-tui, and does not depend on pi-durable or chord. Roam (formerly apps/p4) is built on pi-durable and chord, and does not depend on pi-agent-core or pi-tui. They share only the base: pi-ai, pi-codemode and pi-schema.

![Two parallel runtimes: the CLI uses agent-core + tui, Roam uses durable + chord, and they share only the base](images/fw_fork.svg)

Two parallel runtimes: the CLI uses agent-core + tui, Roam uses durable + chord, and they share only the base

### How to read this

- Left: the `pi` command, coding-agent → agent-core, with tui beside it.
- Right: `pi-roam`, apps/roam → durable → chord.
- The three blocks at the bottom are shared libraries, not a third product line.

### This layer is not a snapshot

- These pages keep boundaries and mental models. Line numbers belong on the versioned snapshot pages.
- The v1.10.0 snapshot still uses `apps/p4`; from v1.11.0 upstream renamed it to `apps/roam`.

*03 pi-coding-agent*

## Pi CLI

> **Takeaway** Pi CLI is a single-process local terminal coding agent: pi-tui turns keys into a frame, pi-agent-core runs the loop in memory, models, local tools, MCP and codemode leave from that loop, and the session lands in a local JSONL tree.

![One process: pi-tui → agent-core in-memory loop → models / tools / MCP / codemode → a local JSONL session tree](images/fw_cli.svg)

One process: pi-tui → agent-core in-memory loop → models / tools / MCP / codemode → a local JSONL session tree

### Key points

- The entry is `packages/coding-agent`; the command is `pi`.
- It depends on neither pi-durable nor chord.
- The four modes are still interactive, print, json and rpc.

### How it works

1. The TUI or RPC hands one prompt to AgentSession.
2. agent-core loops in memory: model → tools → model again.
3. Session entries append to the JSONL tree; the file remains after the process is gone.

[See the v1.10.0 implementation in Source → coding-agent](https://pi-analysis-apv.pages.dev/blog/coding-agent/)

*04 pi-agent-core*

## Pi Durable

> **Takeaway** Pi Durable is a crash-recoverable transactional state machine: submit / abort enter one atomic Tx / commit, write to pluggable storage, then the Scheduler runs Generation and Tools. Waiting can park; waking replays.

![submit / abort → atomic commit → pluggable storage → scheduler → generation and tools → park / replay](images/fw_durable.svg)

submit / abort → atomic commit → pluggable storage → scheduler → generation and tools → park / replay

### Key points

- Storage backends: Memory, JSONL, Node SQLite, Cloudflare SQLite, IndexedDB, and Chord Store.
- Everything is committed before it is shown. If the process dies mid-turn, reopening storage continues where it stopped.
- It can be embedded on its own, without the CLI or Roam.

### Codemode parking in v1.11.0

1. A tool may return `{ kind: "wait" }`; the call no longer holds a process.
2. Codemode's `checkPark()` sees that the script is waiting only on already-parked sub-calls, stops the VM, and stores that park.
3. When a sub-call ends, the script is replayed, the result is delivered, and execution continues.

[See the v1.10.0 implementation in Source → durable](https://pi-analysis-apv.pages.dev/blog/durable/)

*05 Run modes*

## Pi Roam

> **Takeaway** Pi Roam is a self-hosted multiplayer agent platform: one Pi per person. Chord is the cross-process plugin host (hot reload, RPC, delta sync). Durable runs inside `plugins/harness` as one worker per session.

![A Chord host plus a Durable worker per session; plugins, roles, and optional Radius](images/fw_roam.svg)

A Chord host plus a Durable worker per session; plugins, roles, and optional Radius

### Key points

- The repo path is now `apps/roam`; the desktop shells are `roam-mac` and `roam-windows`. The v1.10.0 snapshot still calls them `apps/p4`.
- `plugins/things` gives people, groups and session agents the same roles: Viewer, Participant, Editor, Admin.
- The Public Alpha has no sandbox: agents have full shell access on the target machines.

### How you reach it

1. The local page, or a tunnel you run yourself.
2. Once the owner turns it on, optional Radius Roaming reaches this Pi remotely.
3. The command talks over a socket in the data directory; the trust boundary is the OS user.

[See the v1.10.0 implementation in Source → apps/p4](https://pi-analysis-apv.pages.dev/blog/p4/)

*06 Infra*

## Comparison

> **Takeaway** The three columns are not three generations of one product. The CLI is a lightweight terminal agent, Durable is an embeddable runtime, and Roam is the platform built on Durable and Chord.

| Dimension | Pi CLI | Pi Durable | Pi Roam |
| --- | --- | --- | --- |
| Repo path | `packages/coding-agent` | `packages/durable` | `apps/roam`（formerly `apps/p4`） |
| Positioning | Single-process local terminal coding agent | Embeddable resumable runtime | Self-hosted multiplayer agent platform, one Pi per person |
| Runtime deps | pi-agent-core and pi-tui; no durable / chord | chord, pi-ai, pi-codemode, pi-schema | pi-durable and chord; no agent-core / tui |
| Execution | In-memory runLoop, four run modes | Task state machine; the scheduler owns live work | A server plus one worker per session |
| Persistence | Local JSONL session tree | Memory, JSONL, Node/CF SQLite, IndexedDB, Chord Store | Per-session Durable storage plus Chord documents |
| Crash recovery / park | The session file can be reopened; the loop itself does not resume a crash | Resume from the last commit; tools and codemode can park | A crashed worker fails the session until retry or apply |
| Collaboration / roles | One person, one terminal | The host decides who may submit | Viewer / Participant / Editor / Admin, the same ladder for people and agents |
| Typical use | Edit code locally, scripts, RPC | A host that must survive crashes and wait without a process | Shared sessions, plugins, remote machines |

*07 Extensions*

## Why Roam does not replace the CLI

> **Takeaway** Roam is for many people, plugins and remote machines. The CLI is for one person starting to edit code in a terminal at once. The interaction cost and the architecture boundary differ, and the Public Alpha is not ready to take over the CLI's daily work.

### Interaction and start-up cost

- CLI: one command, one process, one terminal.
- Roam: start the server and a worker, then enter a session in the browser.
- Scripts, CI and RPC still fit `pi`'s print / json / rpc modes better.

### A decoupled architecture

- The lightweight CLI and the extensible platform evolve apart.
- Durable can be embedded in another host without going through Roam.
- The CLI does not carry the chord plugin host; Roam does not carry pi-tui.

*08 pi-agent-core*

## Enter by problem

> **Takeaway** Mechanism pages are organised by problem, not by repo folder. Each page ends with a link into the matching Source Reference implementation.

### [Session & State](https://pi-analysis-apv.pages.dev/blog/session/)

The CLI local JSONL session tree, versus Durable’s transactional state machine.

### [Tools & Execution](https://pi-analysis-apv.pages.dev/blog/tools/)

Direct tool calls, versus Code Mode scripts and checkPark().

### [Extensions & Processes](https://pi-analysis-apv.pages.dev/blog/extensions/)

Single-process CLI extensions, versus the Chord cross-process plugin host.

### [Collaboration & Roles](https://pi-analysis-apv.pages.dev/blog/collab/)

A single-user local shell, versus Roam roles and the Alpha caveat.

### [Architecture Evolution](https://pi-analysis-apv.pages.dev/blog/evolution/)

v1.1 → v1.10 → v1.11: why the trio left, why durable + chord appeared, and how p4 became Roam.

## Also see

- [← Home](https://pi-analysis-apv.pages.dev/index.html)
- [Session & State](https://pi-analysis-apv.pages.dev/blog/session/)
- [Tools & Execution](https://pi-analysis-apv.pages.dev/blog/tools/)
- [Extensions & Processes](https://pi-analysis-apv.pages.dev/blog/extensions/)
- [Collaboration & Roles](https://pi-analysis-apv.pages.dev/blog/collab/)
- [Architecture Evolution](https://pi-analysis-apv.pages.dev/blog/evolution/)
- [Source v1.10.0](https://pi-analysis-apv.pages.dev/blog/overview/)
- [Blog](https://pi-analysis-apv.pages.dev/blog/architecture/index.html)
