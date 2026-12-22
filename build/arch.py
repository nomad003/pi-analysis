"""Version-independent architecture pages.

These pages explain stable mental models and module boundaries. They do not
cite source line numbers, so a later Pi tag can move files without rewriting
the architecture plane. There is no version switcher here.
"""

ARCH_FIGS = ('fw_planes', 'fw_fork', 'fw_cli', 'fw_durable', 'fw_roam',
             'fw_session', 'fw_tools', 'fw_ext', 'fw_collab', 'fw_evol')

CAPTION = {
    'fw_planes': ('两个阅读平面，以及 CLI 与 Roam 两条运行时',
                  'Two reading planes, and the CLI and Roam runtime lines'),
    'fw_fork': ('两条运行时并行：CLI 走 agent-core + tui，Roam 走 durable + chord，只共享底层',
                'Two parallel runtimes: the CLI uses agent-core + tui, Roam uses durable + chord, and they share only the base'),
    'fw_cli': ('单进程：pi-tui → agent-core 内存循环 → 模型 / 工具 / MCP / codemode → 本地 JSONL 会话树',
               'One process: pi-tui → agent-core in-memory loop → models / tools / MCP / codemode → a local JSONL session tree'),
    'fw_durable': ('submit / abort → 原子提交 → 可插拔存储 → 调度 → 生成与工具 → park / replay',
                   'submit / abort → atomic commit → pluggable storage → scheduler → generation and tools → park / replay'),
    'fw_roam': ('Chord 宿主 + 每会话 Durable worker；插件、角色，以及可选的 Radius',
                'A Chord host plus a Durable worker per session; plugins, roles, and optional Radius'),
    'fw_session': ('CLI 把会话写成 JSONL 树；Durable 把会话做成 Tx / commit 状态机',
                   'The CLI writes a JSONL session tree; Durable runs a Tx / commit state machine'),
    'fw_tools': ('直接工具调用对照 Code Mode 脚本，以及 checkPark() 的停机与重放',
                 'Direct tool calls versus Code Mode scripts, and checkPark() parking and replay'),
    'fw_ext': ('CLI 单进程扩展对照 Chord 跨进程插件宿主',
               'In-process CLI extensions versus the Chord cross-process plugin host'),
    'fw_collab': ('单人本地 shell 对照 Roam 的统一角色，以及 Alpha 无沙箱限制',
                  'A single-user local shell versus Roam roles, and the Alpha no-sandbox caveat'),
    'fw_evol': ('v1.1 的远程三件套，v1.10 拆出 durable + chord，v1.11 把 p4 改名为 Roam',
                'v1.1 remote trio, v1.10 durable + chord split, v1.11 p4 renamed to Roam'),
}

MECH = [
    ('session', ('会话与状态', 'Session & State'),
     ('CLI 本地 JSONL 会话树，对照 Durable 的事务状态机。',
      'The CLI local JSONL session tree, versus Durable’s transactional state machine.')),
    ('tools', ('工具与执行', 'Tools & Execution'),
     ('直接工具调用，对照 Code Mode 脚本与 checkPark()。',
      'Direct tool calls, versus Code Mode scripts and checkPark().')),
    ('extensions', ('扩展与进程', 'Extensions & Processes'),
     ('单进程 CLI 扩展，对照 Chord 跨进程插件宿主。',
      'Single-process CLI extensions, versus the Chord cross-process plugin host.')),
    ('collab', ('协作与权限', 'Collaboration & Roles'),
     ('单人本地 shell，对照 Roam 的统一角色与 Alpha 限制。',
      'A single-user local shell, versus Roam roles and the Alpha caveat.')),
]


def build(B):
    T, esc = B.T, B.esc
    P = '{P}'
    C = '{C}'

    def fig(key, title):
        cap = CAPTION[key]
        return (f'<figure class="diagram" id="fig-{key}"><figcaption><span class="cap">{T(cap)}</span>'
                f'<button class="iconbtn expand" type="button" data-i18n-title="放大查看|Enlarge">{B.ICON["expand"]}</button></figcaption>'
                f'<div class="diagram-body"><div class="swipe-hint">{T(("← 左右滑动查看，点击放大 →", "← swipe to scroll, tap to enlarge →"))}</div>'
                f'<div class="dg" data-dg="{key}" aria-label="{esc(title[1])} diagram">{B.FIGS[key].svg()}</div></div></figure>')

    def src_link(zh, en, href):
        return (f'<p class="note src-link"><a href="{href}">{T((zh, en))}</a></p>')

    def mech_cards():
        cards = []
        for slug, title, blurb in MECH:
            cards.append(f'<a class="pkgcard L-coding done" href="{slug}/index.html"><span class="h"><span class="dotL"></span><b>{T(title)}</b></span><p>{T(blurb)}</p></a>')
        cards.append(f'<a class="pkgcard L-agent done" href="evolution/index.html"><span class="h"><span class="dotL"></span><b>{T(("架构演进线", "Architecture Evolution"))}</b></span>'
                     f'<p>{T(("v1.1 → v1.10 → v1.11：为什么删掉三件套，为什么出现 durable + chord，p4 如何变成 Roam。", "v1.1 → v1.10 → v1.11: why the trio left, why durable + chord appeared, and how p4 became Roam."))}</p></a>')
        return '<div class="pkgcards">' + ''.join(cards) + '</div>'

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

    def write_page(rel, title, body, toc, hero, desc):
        B.page(rel, title, body, 'arch', toc, hero=hero, desc=desc)

    # ----- overview -----
    body, toc_items = [], []

    def add(i, sid, title, layer, html):
        body.append(B.sec_open(i, sid, layer, title) + html + '</section>')
        toc_items.append((i, sid, title, layer))

    add(1, 'planes', ('两个平面', 'Two planes'), 'coding', f'''
<p class="takeaway"><span class="tl">{T(("一句话结论", "Takeaway"))}</span>{T(("先分清两个平面：架构篇写稳定的心智模型，源码篇按快照对照实现。架构篇不绑版本，也不出现版本切换器。", "Start with two planes: Architecture holds stable mental models; Source Reference reads one snapshot at a time. Architecture is versionless and has no version switcher."))}</p>
{fig("fw_planes", ("两个平面与两条运行时", "Two planes and two runtimes"))}''')

    add(2, 'fork', ('两条运行时', 'Two runtimes'), 'coding', f'''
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

    add(3, 'cli', ('Pi CLI', 'Pi CLI'), 'coding', f'''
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
{src_link("在源码篇查看 v1.10.0 对应实现 → coding-agent", "See the v1.10.0 implementation in Source → coding-agent", C + "packages/coding-agent/index.html")}''')

    add(4, 'durable', ('Pi Durable', 'Pi Durable'), 'agent', f'''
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
{src_link("在源码篇查看 v1.10.0 对应实现 → durable", "See the v1.10.0 implementation in Source → durable", C + "packages/durable/index.html")}''')

    add(5, 'roam', ('Pi Roam', 'Pi Roam'), 'modes', f'''
<p class="takeaway"><span class="tl">{T(("一句话结论", "Takeaway"))}</span>{T(("Pi Roam 是自托管的多人代理平台，口号是「每人一个 Pi」。Chord 做跨进程插件宿主（热重载、RPC、delta 同步），Durable 在 `plugins/harness` 里给每个会话一个 worker。", "Pi Roam is a self-hosted multiplayer agent platform: one Pi per person. Chord is the cross-process plugin host (hot reload, RPC, delta sync). Durable runs inside `plugins/harness` as one worker per session."))}</p>
{fig("fw_roam", ("Pi Roam", "Pi Roam"))}
<div class="grid2"><div class="card"><h3>{B.ICON["list"]}{T(("要点", "Key points"))}</h3><ul>
<li>{T(("仓库路径现在是 `apps/roam`，桌面壳是 `roam-mac`、`roam-windows`。v1.10.0 快照里它们还叫 `apps/p4`。", "The repo path is now `apps/roam`; the desktop shells are `roam-mac` and `roam-windows`. The v1.10.0 snapshot still calls them `apps/p4`."))}</li>
<li>{T(("`plugins/things` 给人、组和会话代理同一套角色：Viewer、Participant、Editor、Admin。", "`plugins/things` gives people, groups and session agents the same roles: Viewer, Participant, Editor, Admin."))}</li>
<li>{T(("Public Alpha 没有沙箱：代理在目标机器上拥有完整的 shell 权限。", "The Public Alpha has no sandbox: agents have full shell access on the target machines."))}</li>
</ul></div>
<div class="card"><h3>{B.ICON["gear"]}{T(("怎么到达", "How you reach it"))}</h3><ol>
<li>{T(("本机页面，或自己做的隧道。", "The local page, or a tunnel you run yourself."))}</li>
<li>{T(("主人打开后，可选经 Radius Roaming 远程进入。", "Once the owner turns it on, optional Radius Roaming reaches this Pi remotely."))}</li>
<li>{T(("命令走数据目录里的 socket，信任边界是操作系统用户。", "The command talks over a socket in the data directory; the trust boundary is the OS user."))}</li>
</ol></div></div>
{src_link("在源码篇查看 v1.10.0 对应实现 → apps/p4", "See the v1.10.0 implementation in Source → apps/p4", C + "apps/p4/index.html")}''')

    add(6, 'compare', ('对照表', 'Comparison'), 'infra', f'''
<p class="takeaway"><span class="tl">{T(("一句话结论", "Takeaway"))}</span>{T(("三列不是三代产品。CLI 是轻量终端代理，Durable 是可嵌入运行时，Roam 是建在 Durable 与 Chord 上的平台。", "The three columns are not three generations of one product. The CLI is a lightweight terminal agent, Durable is an embeddable runtime, and Roam is the platform built on Durable and Chord."))}</p>
{compare}''')

    add(7, 'why-cli', ('为什么 Roam 不取代 CLI', 'Why Roam does not replace the CLI'), 'ext', f'''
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
</ul></div></div>''')

    add(8, 'mechanisms', ('按问题进入', 'Enter by problem'), 'agent', f'''
<p class="takeaway"><span class="tl">{T(("一句话结论", "Takeaway"))}</span>{T(("机制页按问题组织，不按仓库目录。每页末尾链到源码篇对应实现。", "Mechanism pages are organised by problem, not by repo folder. Each page ends with a link into the matching Source Reference implementation."))}</p>
{mech_cards()}''')

    toc = B.toc_build([(('架构篇', 'Architecture'), toc_items)], [
        f'<a href="{P}index.html">{T(("← 首页", "← Home"))}</a>',
        f'<a href="session/index.html">{T(("会话与状态", "Session & State"))}</a>',
        f'<a href="tools/index.html">{T(("工具与执行", "Tools & Execution"))}</a>',
        f'<a href="extensions/index.html">{T(("扩展与进程", "Extensions & Processes"))}</a>',
        f'<a href="collab/index.html">{T(("协作与权限", "Collaboration & Roles"))}</a>',
        f'<a href="evolution/index.html">{T(("架构演进线", "Architecture Evolution"))}</a>',
        f'<a href="{C}index.html">{T(("源码篇 v1.10.0", "Source v1.10.0"))}</a>',
        f'<a href="{P}blog/architecture/index.html">{T(("长文版", "Blog"))}</a>',
    ])
    hero = f'''<section class="phero L-coding"><div class="wrap">{B.crumbs(P, [(None, ("架构篇", "Architecture"))])}
<div style="display:flex;gap:10px;align-items:center;flex-wrap:wrap"><span class="chip L-coding">{T(("版本无关", "Version-independent"))}</span></div>
<h1>{T(("Pi 三大框架", "Pi three frameworks"))}<span class="npm">Pi CLI · Pi Durable · Pi Roam</span></h1>
<p class="lead">{T(("稳定的心智模型：两条并行运行时、一个可嵌入的 Durable，以及建在 Durable 与 Chord 上的 Roam。不写源码行号。", "Stable mental models: two parallel runtimes, an embeddable Durable, and Roam built on Durable and Chord. No source line numbers."))}</p>
<div class="cta blog-cta"><a class="btn sm" href="{P}blog/architecture/index.html">{T(("长文版", "Blog"))}</a><a class="btn sm" href="{C}index.html">{T(("源码篇", "Source"))}</a></div>
</div></section>'''
    write_page('arch/index.html',
               (f'Pi 三大框架 · {B.SITE[0]}', f'Pi three frameworks · {B.SITE[1]}'),
               ''.join(body), toc, hero,
               'Pi CLI, Pi Durable and Pi Roam: version-independent architecture of the three Pi frameworks.')

    def mech_page(slug, title, lead, fig_key, sections, source_html, blog_slug):
        items = []
        html = [f'<p class="takeaway"><span class="tl">{T(("一句话结论", "Takeaway"))}</span>{T(lead)}</p>',
                fig(fig_key, title)]
        html.extend(sections)
        html.append(source_html)
        toc = B.toc_build([(title, [(1, 'main', title, 'coding')])], [
            f'<a href="../index.html">{T(("← 架构篇", "← Architecture"))}</a>',
            f'<a href="{P}blog/{blog_slug}/index.html">{T(("长文版", "Blog"))}</a>',
        ])
        # wrap as one section so blog extraction keeps the figure
        body = B.sec_open(1, 'main', 'coding', title) + ''.join(html) + '</section>'
        hero = f'''<section class="phero L-coding"><div class="wrap">{B.crumbs(P, [("../index.html", ("架构篇", "Architecture")), (None, title)])}
<div style="display:flex;gap:10px;align-items:center;flex-wrap:wrap"><span class="chip L-coding">{T(("版本无关", "Version-independent"))}</span></div>
<h1>{T(title)}</h1>
<p class="lead">{T(lead)}</p>
<div class="cta blog-cta"><a class="btn sm" href="{P}blog/{blog_slug}/index.html">{T(("长文版", "Blog"))}</a></div>
</div></section>'''
        write_page(f'arch/{slug}/index.html',
                   (f'{title[0]} · {B.SITE[0]}', f'{title[1]} · {B.SITE[1]}'),
                   body, toc, hero, lead[1])

    mech_page(
        'session', ('会话与状态', 'Session & State'),
        ('CLI 把会话写成可再打开的 JSONL 树。Durable 把会话做成 Tx / commit 状态机：先提交再展示，存储可插拔，并带内置文档。',
         'The CLI writes a JSONL tree you can reopen. Durable runs a Tx / commit state machine: commit before show, pluggable storage, and built-in documents.'),
        'fw_session',
        [f'''<div class="grid2"><div class="card"><h3>{B.ICON["list"]}{T(("CLI：本地 JSONL 会话树", "CLI: local JSONL session tree"))}</h3><ul>
<li>{T(("条目追加进会话文件。进程退出后文件还在。", "Entries append to the session file. The file remains after the process exits."))}</li>
<li>{T(("分支、压缩、替换都挂在 AgentSession 上。", "Branching, compaction and replacement hang off AgentSession."))}</li>
<li>{T(("循环本身不跨崩溃续跑。", "The loop itself does not resume a crash."))}</li>
</ul></div>
<div class="card"><h3>{B.ICON["gear"]}{T(("Durable：事务状态机", "Durable: transactional state machine"))}</h3><ul>
<li>{T(("submit / abort 进入一条原子 Tx / commit。", "submit / abort enter one atomic Tx / commit."))}</li>
<li>{T(("存储后端可换：Memory、JSONL、SQLite、IndexedDB、Chord Store。", "Storage backends are swappable: Memory, JSONL, SQLite, IndexedDB, Chord Store."))}</li>
<li>{T(("内置文档走同一套提交，不必另起一套会话文件。", "Built-in documents use the same commit path; they do not need a second session file."))}</li>
</ul></div></div>'''],
        src_link("在源码篇查看 v1.10.0 对应实现 → durable / coding-agent",
                 "See the v1.10.0 implementation in Source → durable / coding-agent",
                 C + "packages/durable/index.html"),
        'session')

    mech_page(
        'tools', ('工具与执行', 'Tools & Execution'),
        ('CLI 默认直接调工具。Code Mode 让脚本在沙箱里调注入的工具；Durable 宿主上，checkPark() 可以停掉 VM，等子调用结束后再 replay。',
         'The CLI calls tools directly by default. Code Mode lets a script call injected tools in a sandbox; on a Durable host, checkPark() can stop the VM and replay after a sub-call ends.'),
        'fw_tools',
        [f'''<div class="grid2"><div class="card"><h3>{B.ICON["list"]}{T(("直接工具调用", "Direct tool calls"))}</h3><ul>
<li>{T(("模型一次点一个工具：read、bash、edit、write，以及 MCP。", "The model names one tool at a time: read, bash, edit, write, and MCP."))}</li>
<li>{T(("agent-core 在内存循环里执行，等待时占着进程。", "agent-core runs them in the in-memory loop; waiting holds the process."))}</li>
</ul></div>
<div class="card"><h3>{B.ICON["gear"]}{T(("Code Mode 与 park", "Code Mode and park"))}</h3><ul>
<li>{T(("脚本的唯一能力是调用注入的工具。", "The script’s only capability is calling injected tools."))}</li>
<li>{T(("工具可以返回 wait；`checkPark()` 发现只在等已 park 的子调用时停掉 VM。", "A tool may return wait; `checkPark()` stops the VM when the script is waiting only on already-parked sub-calls."))}</li>
<li>{T(("子调用结束后重放脚本，把结果交回去。", "When a sub-call ends, the script is replayed and the result is delivered."))}</li>
</ul></div></div>'''],
        src_link("在源码篇查看 v1.10.0 对应实现 → codemode",
                 "See the v1.10.0 implementation in Source → codemode",
                 C + "packages/codemode/index.html"),
        'tools')

    mech_page(
        'extensions', ('扩展与进程', 'Extensions & Processes'),
        ('CLI 扩展和 AgentSession 在同一进程。Chord 是跨进程插件宿主：热重载、契约、RPC 与 delta 同步。',
         'CLI extensions share a process with AgentSession. Chord is a cross-process plugin host: hot reload, contracts, RPC and delta sync.'),
        'fw_ext',
        [f'''<div class="grid2"><div class="card"><h3>{B.ICON["list"]}{T(("CLI 扩展", "CLI extensions"))}</h3><ul>
<li>{T(("ExtensionAPI 把事件、工具、命令挂在同一进程。", "ExtensionAPI hangs events, tools and commands off the same process."))}</li>
<li>{T(("启动时加载。热重载不是这条线的默认模型。", "They load at start-up. Hot reload is not the default model on this line."))}</li>
</ul></div>
<div class="card"><h3>{B.ICON["gear"]}{T(("Chord 宿主", "Chord host"))}</h3><ul>
<li>{T(("插件可热重载，契约约束跨进程调用。", "Plugins can hot-reload; contracts constrain cross-process calls."))}</li>
<li>{T(("RPC 与 delta 同步让远程 facet 跟上状态。", "RPC and delta sync keep remote facets in step."))}</li>
<li>{T(("Chord store 同步文档，不替代 Durable 的会话提交。", "The Chord store syncs documents; it does not replace Durable session commits."))}</li>
</ul></div></div>'''],
        src_link("在源码篇查看 v1.10.0 对应实现 → chord",
                 "See the v1.10.0 implementation in Source → chord",
                 C + "packages/chord/index.html"),
        'extensions')

    mech_page(
        'collab', ('协作与权限', 'Collaboration & Roles'),
        ('CLI 是单人本地 shell。Roam 的口号是「每人一个 Pi」：人和代理共用 Viewer / Participant / Editor / Admin。Public Alpha 还没有沙箱。',
         'The CLI is a single-user local shell. Roam’s line is “one Pi per person”: people and agents share Viewer / Participant / Editor / Admin. The Public Alpha still has no sandbox.'),
        'fw_collab',
        [f'''<div class="grid2"><div class="card"><h3>{B.ICON["list"]}{T(("CLI", "CLI"))}</h3><ul>
<li>{T(("一个人、一个终端。信任边界是这台机器上的用户。", "One person, one terminal. The trust boundary is the user on this machine."))}</li>
<li>{T(("没有角色阶梯。", "There is no role ladder."))}</li>
</ul></div>
<div class="card"><h3>{B.ICON["gear"]}{T(("Roam", "Roam"))}</h3><ul>
<li>{T(("Viewer 只读，Participant 参与，Editor 改内容，Admin 管分享、角色和插件。", "Viewer reads, Participant takes part, Editor edits, Admin manages sharing, roles and plugins."))}</li>
<li>{T(("会话里的代理是自己会话的 Editor。", "A session’s agents are Editor of their own session."))}</li>
<li>{T(("Public Alpha 没有沙箱：代理在目标机器上拥有完整 shell 权限。", "The Public Alpha has no sandbox: agents have full shell access on the target machines."))}</li>
</ul></div></div>'''],
        src_link("在源码篇查看 v1.10.0 对应实现 → apps/p4",
                 "See the v1.10.0 implementation in Source → apps/p4",
                 C + "apps/p4/index.html"),
        'collab')

    mech_page(
        'evolution', ('架构演进线', 'Architecture Evolution'),
        ('v1.1 还靠 client / protocol / server 做远程会话。v1.10 删掉这三件套，让 durable + chord 成为平台线，CLI 回到单进程。v1.11 把 apps/p4 改名为 apps/roam。',
         'v1.1 still used client / protocol / server for remote sessions. v1.10 removed that trio, made durable + chord the platform line, and returned the CLI to one process. v1.11 renamed apps/p4 to apps/roam.'),
        'fw_evol',
        [f'''<div class="grid2"><div class="card"><h3>{B.ICON["list"]}{T(("为什么删掉三件套", "Why the trio left"))}</h3><ul>
<li>{T(("远程会话不再走独立的 protocol / client / server 包。", "Remote sessions no longer go through separate protocol / client / server packages."))}</li>
<li>{T(("平台线改由 durable 的可恢复状态机和 chord 的跨进程宿主承担。", "The platform line is now Durable’s resumable state machine plus Chord’s cross-process host."))}</li>
</ul></div>
<div class="card"><h3>{B.ICON["gear"]}{T(("p4 如何变成 Roam", "How p4 became Roam"))}</h3><ul>
<li>{T(("v1.10.0 快照里产品目录仍叫 `apps/p4`。", "The v1.10.0 snapshot still names the product directory `apps/p4`."))}</li>
<li>{T(("v1.11.0 / Public Alpha 改名为 `apps/roam`，桌面壳改为 `roam-mac`、`roam-windows`。", "v1.11.0 / the Public Alpha renamed it to `apps/roam`, with desktop shells `roam-mac` and `roam-windows`."))}</li>
<li>{T(("概念页用 Roam 这个名字；源码篇按各快照当时的路径书写。", "Concept pages use the Roam name; Source Reference pages keep the path that existed in that snapshot."))}</li>
</ul></div></div>'''],
        src_link("在源码篇查看 v1.10.0 的 apps/p4 →",
                 "See apps/p4 in the v1.10.0 Source snapshot →",
                 C + "apps/p4/index.html"),
        'evolution')
