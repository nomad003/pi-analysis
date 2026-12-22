"""Version-independent architecture pages.

These pages explain stable mental models and module boundaries. They do not
cite source line numbers, so a later Pi tag can move files without rewriting
the architecture layer.
"""

ARCH_FIGS = ('fw_fork', 'fw_cli', 'fw_durable', 'fw_roam')

CAPTION = {
    'fw_fork': ('两条运行时并行：CLI 走 agent-core + tui，Roam 走 durable + chord，只共享底层',
                'Two parallel runtimes: the CLI uses agent-core + tui, Roam uses durable + chord, and they share only the base'),
    'fw_cli': ('单进程：pi-tui → agent-core 内存循环 → 模型 / 工具 / MCP / codemode → 本地 JSONL 会话树',
               'One process: pi-tui → agent-core in-memory loop → models / tools / MCP / codemode → a local JSONL session tree'),
    'fw_durable': ('submit / abort → 原子提交 → 可插拔存储 → 调度 → 生成与工具 → park / replay',
                   'submit / abort → atomic commit → pluggable storage → scheduler → generation and tools → park / replay'),
    'fw_roam': ('Chord 宿主 + 每会话 Durable worker；插件、角色，以及可选的 Radius',
                'A Chord host plus a Durable worker per session; plugins, roles, and optional Radius'),
}


def build(B):
    T, md, esc = B.T, B.md, B.esc
    P = '{P}'

    def fig(key, title):
        cap = CAPTION[key]
        return (f'<figure class="diagram" id="fig-{key}"><figcaption><span class="cap">{T(cap)}</span>'
                f'<button class="iconbtn expand" type="button" data-i18n-title="放大查看|Enlarge">{B.ICON["expand"]}</button></figcaption>'
                f'<div class="diagram-body"><div class="swipe-hint">{T(("← 左右滑动查看，点击放大 →", "← swipe to scroll, tap to enlarge →"))}</div>'
                f'<div class="dg" data-dg="{key}" aria-label="{esc(title[1])} diagram">{B.FIGS[key].svg()}</div></div></figure>')

    def rows(pairs):
        return ''.join(f'<tr><td>{T(a)}</td><td>{T(b)}</td><td>{T(c)}</td><td class="col-role">{T(d)}</td></tr>' for a, b, c, d in pairs)

    compare = f'''<div class="tbl"><table>
<thead><tr>
<th>{T(("维度", "Dimension"))}</th>
<th>Pi CLI</th>
<th>Pi Durable</th>
<th class="col-role">Pi Roam</th>
</tr></thead>
<tbody>
<tr><td>{T(("仓库路径", "Repo path"))}</td><td><code>packages/coding-agent</code></td><td><code>packages/durable</code></td><td class="col-role"><code>apps/roam</code>（{T(("原", "formerly"))} <code>apps/p4</code>）</td></tr>
<tr><td>{T(("定位", "Positioning"))}</td><td>{T(("单进程本地终端编码代理", "Single-process local terminal coding agent"))}</td><td>{T(("可嵌入的可恢复运行时", "Embeddable resumable runtime"))}</td><td class="col-role">{T(("自托管多人代理平台，每人一个 Pi", "Self-hosted multiplayer agent platform, one Pi per person"))}</td></tr>
<tr><td>{T(("运行时依赖", "Runtime deps"))}</td><td>{T(("pi-agent-core、pi-tui；不用 durable / chord", "pi-agent-core and pi-tui; no durable / chord"))}</td><td>{T(("chord、pi-ai、pi-codemode、pi-schema", "chord, pi-ai, pi-codemode, pi-schema"))}</td><td class="col-role">{T(("pi-durable、chord；不用 agent-core / tui", "pi-durable and chord; no agent-core / tui"))}</td></tr>
<tr><td>{T(("执行模型", "Execution"))}</td><td>{T(("内存 runLoop，四种运行模式", "In-memory runLoop, four run modes"))}</td><td>{T(("任务状态机，调度器持有所有权", "Task state machine; the scheduler owns live work"))}</td><td class="col-role">{T(("服务器 + 每会话一个 worker", "A server plus one worker per session"))}</td></tr>
<tr><td>{T(("持久化", "Persistence"))}</td><td>{T(("本地 JSONL 会话树", "Local JSONL session tree"))}</td><td>{T(("Memory、JSONL、Node/CF SQLite、IndexedDB、Chord Store", "Memory, JSONL, Node/CF SQLite, IndexedDB, Chord Store"))}</td><td class="col-role">{T(("每会话 Durable 存储 + Chord 文档", "Per-session Durable storage plus Chord documents"))}</td></tr>
<tr><td>{T(("崩溃恢复 / park", "Crash recovery / park"))}</td><td>{T(("会话文件可再打开；循环本身不跨崩溃续跑", "The session file can be reopened; the loop itself does not resume a crash"))}</td><td>{T(("从最后一次提交恢复；工具与 codemode 可 park", "Resume from the last commit; tools and codemode can park"))}</td><td class="col-role">{T(("worker 崩溃后会话失败，直到重试或 apply", "A crashed worker fails the session until retry or apply"))}</td></tr>
<tr><td>{T(("协作 / 角色", "Collaboration / roles"))}</td><td>{T(("一个人、一个终端", "One person, one terminal"))}</td><td>{T(("由宿主决定谁能提交", "The host decides who may submit"))}</td><td class="col-role">{T(("Viewer / Participant / Editor / Admin，人和代理同一套", "Viewer / Participant / Editor / Admin, the same ladder for people and agents"))}</td></tr>
<tr><td>{T(("典型用途", "Typical use"))}</td><td>{T(("本机改代码、脚本、RPC", "Edit code locally, scripts, RPC"))}</td><td>{T(("要跨崩溃、跨进程等待的宿主", "A host that must survive crashes and wait without a process"))}</td><td class="col-role">{T(("多人会话、插件、远程机器", "Shared sessions, plugins, remote machines"))}</td></tr>
</tbody></table></div>'''

    body = []
    toc_items = []

    def add(i, sid, title, layer, html):
        body.append(B.sec_open(i, sid, layer, title) + html + '</section>')
        toc_items.append((i, sid, title, layer))

    add(1, 'fork', ('两条运行时', 'Two runtimes'), 'coding', f'''
<p class="takeaway"><span class="tl">{T(("一句话结论", "Takeaway"))}</span>{T(("Pi CLI 与 Pi Roam 是两条并行产品线。CLI 建在 pi-agent-core 与 pi-tui 上，不依赖 pi-durable 或 chord。Roam（原 apps/p4）建在 pi-durable 与 chord 上，不依赖 pi-agent-core 或 pi-tui。它们只共享底层：pi-ai、pi-codemode、pi-schema。", "Pi CLI and Pi Roam are two parallel product lines. The CLI is built on pi-agent-core and pi-tui, and does not depend on pi-durable or chord. Roam (formerly apps/p4) is built on pi-durable and chord, and does not depend on pi-agent-core or pi-tui. They share only the base: pi-ai, pi-codemode and pi-schema."))}</p>
{fig("fw_fork", ("依赖与运行时分叉", "Dependency and runtime fork"))}
<div class="grid2"><div class="card"><h3>{B.ICON["list"]}{T(("怎么读这张图", "How to read this"))}</h3><ul>
<li>{T(("左边是 `pi` 命令：coding-agent → agent-core，旁边是 tui。", "Left: the `pi` command, coding-agent → agent-core, with tui beside it."))}</li>
<li>{T(("右边是 `pi-roam`：apps/roam → durable → chord。", "Right: `pi-roam`, apps/roam → durable → chord."))}</li>
<li>{T(("底下三块是共享库，不是第三条产品线。", "The three blocks at the bottom are shared libraries, not a third product line."))}</li>
</ul></div>
<div class="card"><h3>{B.ICON["gear"]}{T(("这一层不绑版本", "This layer is not a snapshot"))}</h3><ul>
<li>{T(("这里写的是边界和心智模型，不写源码行号。行号属于各版本快照页。", "These pages keep boundaries and mental models. Line numbers belong on the versioned snapshot pages."))}</li>
<li>{T(("v1.10.0 快照里应用目录仍叫 `apps/p4`；v1.11.0 起上游改名为 `apps/roam`。", "The v1.10.0 snapshot still uses `apps/p4`; from v1.11.0 upstream renamed it to `apps/roam`."))}</li>
</ul></div></div>''')

    add(2, 'cli', ('Pi CLI', 'Pi CLI'), 'coding', f'''
<p class="takeaway"><span class="tl">{T(("一句话结论", "Takeaway"))}</span>{T(("Pi CLI 是单进程的本地终端编码代理：pi-tui 把按键变成一帧，pi-agent-core 在内存里跑循环，模型、本地工具、MCP 与 codemode 都从这条循环出去，会话落在本地 JSONL 树。", "Pi CLI is a single-process local terminal coding agent: pi-tui turns keys into a frame, pi-agent-core runs the loop in memory, models, local tools, MCP and codemode leave from that loop, and the session lands in a local JSONL tree."))}</p>
{fig("fw_cli", ("Pi CLI", "Pi CLI"))}
<div class="grid2"><div class="card"><h3>{B.ICON["list"]}{T(("要点", "Key points"))}</h3><ul>
<li>{T(("入口是 `packages/coding-agent`，命令名 `pi`。", "The entry is `packages/coding-agent`; the command is `pi`."))}</li>
<li>{T(("不依赖 pi-durable，也不依赖 chord。", "It depends on neither pi-durable nor chord."))}</li>
<li>{T(("四种模式仍是 interactive、print、json、rpc。", "The four modes are still interactive, print, json and rpc."))}</li>
</ul></div>
<div class="card"><h3>{B.ICON["gear"]}{T(("工作原理", "How it works"))}</h3><ol>
<li>{T(("TUI 或 RPC 把一次提示交给 AgentSession。", "The TUI or RPC hands one prompt to AgentSession."))}</li>
<li>{T(("agent-core 在内存里循环：模型 → 工具 → 再模型。", "agent-core loops in memory: model → tools → model again."))}</li>
<li>{T(("会话条目追加进 JSONL 树；进程没了，文件还在。", "Session entries append to the JSONL tree; the file remains after the process is gone."))}</li>
</ol></div></div>
<p class="note">{T(("当前最新快照上的深挖：", "Deep dive on the current latest snapshot: "))}
<a href="{P}packages/coding-agent/index.html">coding-agent</a> ·
<a href="{P}packages/agent-core/index.html">agent-core</a> ·
<a href="{P}packages/tui/index.html">tui</a> ·
<a href="{P}packages/pi-ai/index.html">pi-ai</a></p>''')

    add(3, 'durable', ('Pi Durable', 'Pi Durable'), 'agent', f'''
<p class="takeaway"><span class="tl">{T(("一句话结论", "Takeaway"))}</span>{T(("Pi Durable 是可崩溃恢复的事务状态机：submit / abort 进入一条原子 Tx / commit，写入可插拔存储，再由 Scheduler 跑 Generation 与 Tools。等待时可以 park，醒来后 replay。", "Pi Durable is a crash-recoverable transactional state machine: submit / abort enter one atomic Tx / commit, write to pluggable storage, then the Scheduler runs Generation and Tools. Waiting can park; waking replays."))}</p>
{fig("fw_durable", ("Pi Durable", "Pi Durable"))}
<div class="grid2"><div class="card"><h3>{B.ICON["list"]}{T(("要点", "Key points"))}</h3><ul>
<li>{T(("存储后端：Memory、JSONL、Node SQLite、Cloudflare SQLite、IndexedDB，以及 Chord Store。", "Storage backends: Memory, JSONL, Node SQLite, Cloudflare SQLite, IndexedDB, and Chord Store."))}</li>
<li>{T(("一切先提交再展示。进程在回合中间死去，重新打开存储就从停下的地方继续。", "Everything is committed before it is shown. If the process dies mid-turn, reopening storage continues where it stopped."))}</li>
<li>{T(("它可以单独嵌入，不必带上 CLI 或 Roam。", "It can be embedded on its own, without the CLI or Roam."))}</li>
</ul></div>
<div class="card"><h3>{B.ICON["gear"]}{T(("v1.11.0 的脚本 park", "Codemode parking in v1.11.0"))}</h3><ol>
<li>{T(("工具可以返回 `{ kind: \"wait\" }`，调用不再占着进程。", "A tool may return `{ kind: \"wait\" }`; the call no longer holds a process."))}</li>
<li>{T(("codemode 的 `checkPark()` 发现脚本只在等已经 park 的子调用时，停掉 VM，把这次 park 存下来。", "Codemode's `checkPark()` sees that the script is waiting only on already-parked sub-calls, stops the VM, and stores that park."))}</li>
<li>{T(("子调用结束后重放脚本，把结果交回去，再继续。", "When a sub-call ends, the script is replayed, the result is delivered, and execution continues."))}</li>
</ol></div></div>
<p class="note">{T(("当前最新快照上的深挖：", "Deep dive on the current latest snapshot: "))}
<a href="{P}packages/durable/index.html">durable</a> ·
<a href="{P}packages/chord/index.html">chord</a></p>''')

    add(4, 'roam', ('Pi Roam', 'Pi Roam'), 'modes', f'''
<p class="takeaway"><span class="tl">{T(("一句话结论", "Takeaway"))}</span>{T(("Pi Roam 是自托管的多人代理平台，口号是「每人一个 Pi」。Chord 做跨进程插件宿主（热重载、RPC、delta 同步），Durable 在 `plugins/harness` 里给每个会话一个 worker。", "Pi Roam is a self-hosted multiplayer agent platform: one Pi per person. Chord is the cross-process plugin host (hot reload, RPC, delta sync). Durable runs inside `plugins/harness` as one worker per session."))}</p>
{fig("fw_roam", ("Pi Roam", "Pi Roam"))}
<div class="grid2"><div class="card"><h3>{B.ICON["list"]}{T(("要点", "Key points"))}</h3><ul>
<li>{T(("仓库路径现在是 `apps/roam`，桌面壳是 `roam-mac`、`roam-windows`。v1.10.0 快照里它们还叫 `apps/p4`。", "The repo path is now `apps/roam`; the desktop shells are `roam-mac` and `roam-windows`. The v1.10.0 snapshot still calls them `apps/p4`."))}</li>
<li>{T(("`plugins/things` 给人、组和会话代理同一套角色：Viewer、Participant、Editor、Admin。", "`plugins/things` gives people, groups and session agents the same roles: Viewer, Participant, Editor, Admin."))}</li>
<li>{T(("`plugins/environments` 覆盖 This device 与 SSH 主机。Coding、Markdown、Canvas、Terminal、VCS 都是插件。", "`plugins/environments` covers This device and SSH hosts. Coding, Markdown, Canvas, Terminal and VCS are plugins."))}</li>
</ul></div>
<div class="card"><h3>{B.ICON["gear"]}{T(("怎么到达", "How you reach it"))}</h3><ol>
<li>{T(("本机页面，或自己做的隧道。", "The local page, or a tunnel you run yourself."))}</li>
<li>{T(("主人打开后，可选经 Radius Roaming 远程进入。", "Once the owner turns it on, optional Radius Roaming reaches this Pi remotely."))}</li>
<li>{T(("命令走数据目录里的 socket，信任边界是操作系统用户。", "The command talks over a socket in the data directory; the trust boundary is the OS user."))}</li>
</ol></div></div>
<p class="note">{T(("v1.10.0 快照上的深挖（当时还叫 p4）：", "Deep dive on the v1.10.0 snapshot (still named p4 there): "))}
<a href="{P}apps/p4/index.html">apps/p4</a></p>''')

    add(5, 'compare', ('对照表', 'Comparison'), 'infra', f'''
<p class="takeaway"><span class="tl">{T(("一句话结论", "Takeaway"))}</span>{T(("三列不是三代产品。CLI 是轻量终端代理，Durable 是可嵌入运行时，Roam 是建在 Durable 与 Chord 上的平台。", "The three columns are not three generations of one product. The CLI is a lightweight terminal agent, Durable is an embeddable runtime, and Roam is the platform built on Durable and Chord."))}</p>
{compare}''')

    add(6, 'why-cli', ('为什么 Roam 不取代 CLI', 'Why Roam does not replace the CLI'), 'ext', f'''
<p class="takeaway"><span class="tl">{T(("一句话结论", "Takeaway"))}</span>{T(("Roam 解决的是多人、插件和远程机器。CLI 解决的是一个人在终端里立刻开始改代码。交互成本和架构边界都不同，Public Alpha 也还没准备好接过 CLI 的日常。", "Roam is for many people, plugins and remote machines. The CLI is for one person starting to edit code in a terminal at once. The interaction cost and the architecture boundary differ, and the Public Alpha is not ready to take over the CLI's daily work."))}</p>
<div class="grid2"><div class="card"><h3>{B.ICON["list"]}{T(("交互与启动成本", "Interaction and start-up cost"))}</h3><ul>
<li>{T(("CLI：一个命令、一个进程、一个终端。", "CLI: one command, one process, one terminal."))}</li>
<li>{T(("Roam：先拉起服务器和 worker，再在浏览器里进会话。", "Roam: start the server and a worker, then enter a session in the browser."))}</li>
<li>{T(("脚本、CI、RPC 仍然更适合 `pi` 的 print / json / rpc 模式。", "Scripts, CI and RPC still fit `pi`'s print / json / rpc modes better."))}</li>
</ul></div>
<div class="card"><h3>{B.ICON["gear"]}{T(("解开的架构", "A decoupled architecture"))}</h3><ul>
<li>{T(("轻量 CLI 与可扩展平台分开演进。", "The lightweight CLI and the extensible platform evolve apart."))}</li>
<li>{T(("Durable 可以单独嵌入别的宿主，不必经过 Roam。", "Durable can be embedded in another host without going through Roam."))}</li>
<li>{T(("CLI 不背上 chord 插件宿主，Roam 也不背上 pi-tui。", "The CLI does not carry the chord plugin host; Roam does not carry pi-tui."))}</li>
</ul></div></div>
<div class="card" style="margin-top:18px"><h3>{B.ICON["list"]}{T(("Public Alpha 的现状", "Public Alpha caveats"))}</h3><ul>
<li>{T(("还没有完整的 TUI。Roam 的界面是浏览器页面，不是 pi-tui。", "There is no full TUI yet. Roam's UI is a browser page, not pi-tui."))}</li>
<li>{T(("没有沙箱：代理在目标机器上拥有完整的 shell 权限。", "There is no sandboxing: agents have full shell access on the target machines."))}</li>
<li>{T(("Windows 仍是实验性的，而且偏服务器侧；SSH 主机在 Windows 上会拒绝。", "Windows is still experimental and server-oriented; SSH hosts refuse on Windows."))}</li>
</ul></div>''')

    toc = B.toc_build([(('架构', 'Architecture'), toc_items)], [
        f'<a href="{P}index.html">{T(("← 最新快照总览", "← Latest snapshot overview"))}</a>',
        f'<a href="{P}packages/coding-agent/index.html">Pi CLI · coding-agent</a>',
        f'<a href="{P}packages/durable/index.html">Pi Durable</a>',
        f'<a href="{P}apps/p4/index.html">Pi Roam · v1.10.0 p4</a>',
        f'<a href="{P}blog/architecture/index.html">{T(("长文版", "Blog"))}</a>',
    ])
    hero = f'''<section class="phero L-coding"><div class="wrap">{B.crumbs(P, [(None, ("三大框架", "Three frameworks"))])}
<div style="display:flex;gap:10px;align-items:center;flex-wrap:wrap"><span class="chip L-coding">{T(("版本无关", "Version-independent"))}</span></div>
<h1>{T(("Pi 三大框架", "Pi three frameworks"))}<span class="npm">Pi CLI · Pi Durable · Pi Roam</span></h1>
<p class="lead">{T(("稳定的心智模型：两条并行运行时、一个可嵌入的 Durable，以及建在 Durable 与 Chord 上的 Roam。不写源码行号。", "Stable mental models: two parallel runtimes, an embeddable Durable, and Roam built on Durable and Chord. No source line numbers."))}</p>
<div class="cta blog-cta"><a class="btn sm" href="{P}blog/architecture/index.html">{T(("长文版", "Blog"))}</a><a class="btn sm" href="{P}index.html">{T(("最新快照", "Latest snapshot"))}</a></div>
</div></section>'''
    B.page('architecture/index.html',
           (f'Pi 三大框架 · {B.SITE[0]}', f'Pi three frameworks · {B.SITE[1]}'),
           ''.join(body), 'arch', toc, hero=hero,
           desc='Pi CLI, Pi Durable and Pi Roam: version-independent architecture of the three Pi frameworks.')
