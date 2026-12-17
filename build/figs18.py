"""apps/p4 deep-dive diagrams (p4_*). Facts read from /workspace/pi-src/apps at v1.10.0."""
import json
from pathlib import Path
from svgkit import Fig
from figs import reg
from figkit import SRC, lines_of

P4 = SRC / 'apps/p4'
README = (P4 / 'README.md').read_text()
BIN = (P4 / 'src/bin.ts').read_text()
WORKER = (P4 / 'src/worker.ts').read_text()
SERVER = (P4 / 'src/server.ts').read_text()
SUP = (P4 / 'src/supervisor.ts').read_text()

def has(text, *needles, name='text'):
    for n in needles:
        assert n in text, (name, n)

# ============================================================== p4_arch
@reg
def p4_arch():
    has(SERVER, 'The p4 server\'s bootstrap', 'createHost', 'server.sock', name='server.ts')
    has(WORKER, 'A session worker\'s bootstrap', 'ipcLink', 'processLock', name='worker.ts')
    has(SUP, 'The background server\'s supervisor', 'supervisor.sock', name='supervisor.ts')
    plugins = sorted(p.name for p in (P4 / 'plugins').iterdir() if p.is_dir())
    assert 'runner' in plugins and 'harness' in plugins and 'sessions' in plugins
    f = Fig('p4_arch', 1120, 560, (f'p4：一个服务器，每个会话一个 worker（{len(plugins)} 个内置插件）', f'p4: one server, one worker per session ({len(plugins)} built-in plugins)'))
    E = f.edge
    f.node('cmd', 24, 70, 200, 70, 'modes', 'p4', ('经 socket，不走 HTTP', 'socket, not HTTP'), 'terminal', mono=False, tsize=16, ssize=11, strong=True)
    f.node('sup', 280, 70, 240, 70, 'infra', 'supervisor.ts', ('崩溃后再拉起', 'restart after a crash'), 'cpu', tsize=14, ssize=11)
    f.node('srv', 580, 70, 240, 70, 'coding', 'server.ts', ('锁、store、宿主、插件', 'lock, store, host, plugins'), 'cloud', tsize=14, ssize=11, strong=True)
    f.node('wk', 880, 70, 216, 70, 'agent', 'worker.ts', ('一会话一进程', 'one process per session'), 'terminal', tsize=14, ssize=11, strong=True)
    E([(224, 105), (280, 105)], 'cmd', 'sup', 'main', 'modes')
    E([(520, 105), (580, 105)], 'sup', 'srv', 'main', 'infra', flow=True)
    E([(820, 105), (880, 105)], 'srv', 'wk', 'main', 'coding', label='ipcLink', lpos=(850, 92))
    f.group(16, 180, 1088, 300, 'ext', ('进程里各放什么', 'What lives in each process'), None, 'layers', title_mono=False, gid='w')
    f.node('a', 36, 240, 330, 100, 'modes', ('命令', 'Command'), ('server.sock：锁，也是通道', 'server.sock: lock and channel'), 'key', mono=False, tsize=14, ssize=12)
    f.node('b', 390, 240, 340, 100, 'coding', ('服务器', 'Server'), ('插件之前：文件、socket、路由', 'before plugins: files, socket, route'), 'cloud', mono=False, tsize=14, ssize=12)
    f.node('c', 754, 240, 320, 100, 'agent', ('会话 worker', 'Session worker'), ('processLock，然后加载插件', 'processLock, then load plugins'), 'play', mono=False, tsize=14, ssize=12)
    f.legend(24, 520, [('main', ('拉起', 'start')), ('layer:agent', 'worker'), ('layer:coding', 'server')])
    return f

# ============================================================== p4_cmd
@reg
def p4_cmd():
    has(BIN, 'server     Run the Pi\'s server', 'apply      Build the plugins', 'restore    Make a new Pi', name='bin.ts')
    has((P4 / 'src/files.ts').read_text(), 'DEFAULT_PORT = 8799', name='files.ts')
    has((P4 / 'src/minimum-node.ts').read_text(), 'MINIMUM_NODE = "26.3.1"', name='minimum-node.ts')
    cmds = [('（无）/ start', 'start', ('后台拉起，除非已经在跑', 'start in the background unless it runs')),
            ('server', 'server', ('前台跑服务器', 'run the server in the foreground')),
            ('status', 'status', ('端口、pid、数据目录、版本', 'port, pid, data directory, version')),
            ('stop', 'stop', ('停掉，返回时进程已经没了', 'returns once it is gone')),
            ('restart', 'restart', ('先停再后台启动', 'stop, then start in the background')),
            ('apply', 'apply', ('构建改过的插件并 rollout', 'build changed plugins and roll them out')),
            ('list', 'list', ('这台机器上的各个 Pi', 'the Pis on this machine')),
            ('paths', 'paths', ('配置、数据、日志、缓存各在哪', 'where config, data, log and cache are')),
            ('restore', 'restore', ('从备份做出一个新的 Pi', 'make a new Pi from a backup'))]
    f = Fig('p4_cmd', 1120, 560, ('命令 p4：默认 Pi 叫 default，端口 8799', 'The p4 command: the default Pi is named default, on port 8799'))
    for i, (zh, en, d) in enumerate(cmds):
        col, row = i % 3, i // 3
        f.node(f'c{i}', 24 + col * 366, 24 + row * 120, 350, 100, 'modes' if en == 'apply' else 'infra', (zh, en), d, None, mono=False, tsize=15, ssize=12, strong=(en == 'apply'))
    f.text(24, 420, ('Node 至少 26.3.1（minimum-node.ts 的 MINIMUM_NODE，也是 package.json 的 engines）。', 'Node 26.3.1 or newer (MINIMUM_NODE in minimum-node.ts, and engines in package.json).'), 13, 450, cls='strongt', layer='label')
    f.text(24, 456, ('默认 Pi 的端口是 files.ts 里的 DEFAULT_PORT = 8799。其他 Pi 第一次启动时拿一个空闲端口，写进 pi.json。', 'The default Pi\'s port is DEFAULT_PORT = 8799 in files.ts. Any other Pi takes a free port on its first start and keeps it in pi.json.'), 13, 450, cls='muted', layer='label')
    f.text(24, 500, ('命令不带 token：数据目录是私有的，socket 只给目录的主人。p4 目前不在 Windows 上跑，因为那里的命名管道本机用户都能碰到。', 'The command sends no token: the data directory is private, and the socket is for its owner. p4 does not run on Windows yet, where that pipe would be reachable by every local user.'), 12, 450, cls='faint', layer='label')
    return f

# ============================================================== p4_worker
@reg
def p4_worker():
    has(WORKER, 'createPluginRuntime', 'WorkerRuntime', 'FORCED_EXIT_MS = 3000', name='worker.ts')
    has(README, 'A session\'s worker starts when someone holds an object on it', name='README')
    f = Fig('p4_worker', 1120, 500, ('会话 worker：有人持有它上面的对象才启动', 'A session worker starts when someone holds an object on it'))
    E = f.edge
    steps = [
        ('1', 'processLock', ('等上一个 worker 关完', 'wait out the previous close')),
        ('2', ('打开 store', 'Open the store'), ('这个会话自己的一份', 'this session\'s own')),
        ('3', 'WorkerRuntime', ('图像与 code mode', 'images and code mode')),
        ('4', ('加载插件', 'Load plugins'), ('不带 esbuild', 'no esbuild')),
        ('5', 'ready', ('之后才接受 reload', 'reloads are accepted after this')),
    ]
    for i, (n, t, s) in enumerate(steps):
        x = 20 + i * 220
        f.node(f's{i}', x, 80, 200, 90, 'agent', t, s, None, mono=not isinstance(t, tuple), tsize=13, ssize=11, strong=(i == 3))
        f.step(n, x + 8, 60, 'agent')
        if i:
            E([(x - 20, 125), (x, 125)], f's{i-1}', f's{i}', 'main', 'agent', flow=(i == 4))
    f.text(24, 220, ('服务器自己的代码总是可以持有会话上的对象。其他人要等这个会话的 agent thing 放行（SessionAccess，base 声明，sessions 插件提供）。', 'The server\'s own code may always hold an object on a session. Anyone else waits for the session\'s agent thing (SessionAccess, declared by the base, served by the sessions plugin).'), 12, 450, cls='muted', layer='label')
    f.text(24, 270, ('一个 worker 到不了另一个会话的 worker。空闲一段时间后 runner 把它停掉。崩溃或链接丢失的会话保持失败，直到重试或一次 apply。', 'A worker never reaches another session\'s worker. The runner stops it after its idle time. A session whose worker crashed, or whose link was lost, stays failed until a retry or an apply.'), 12, 450, cls='strongt', layer='label')
    f.text(24, 330, ('关闭：先说 closed，再关宿主，再关 store（排着的提交会落定）。3 秒（FORCED_EXIT_MS）内没关完就非 0 退出。', 'Shutdown: say closed, close the host, then the store (queued commits settle). If that does not finish within 3 seconds (FORCED_EXIT_MS) the process exits non-zero.'), 12, 450, cls='faint', layer='label')
    f.text(24, 390, ('worker 从 @earendil-works/pi-durable/images/pi-images/node 引入 createNodePiImages。模型调用在 harness 插件里，用的是 pi-durable，不是 pi-coding-agent。', 'The worker imports createNodePiImages from @earendil-works/pi-durable/images/pi-images/node. Model calls live in the harness plugin, on pi-durable, not pi-coding-agent.'), 12, 450, cls='muted', layer='label')
    f.legend(24, 460, [('main', ('启动顺序', 'start order')), ('layer:agent', 'worker.ts')])
    return f

# ============================================================== p4_plugins
@reg
def p4_plugins():
    j = json.loads((P4 / 'package.json').read_text())
    keys = [k for k in j['exports'] if k.startswith('./v1')]
    assert './v1' in keys and './v1/server' in keys and './v1/worker' in keys and './v1/web' in keys
    plugins = sorted(p.name for p in (P4 / 'plugins').iterdir() if p.is_dir())
    f = Fig('p4_plugins', 1120, 560, (f'插件只从 @earendil-works/p4/v1 进入（{len(plugins)} 个目录）', f'A plugin imports p4 only through @earendil-works/p4/v1 ({len(plugins)} directories)'))
    entries = ['./v1', './v1/server', './v1/worker', './v1/web', './v1/testing']
    for i, e in enumerate(entries):
        f.node(f'e{i}', 24 + i * 218, 24, 206, 56, 'modes', e, None, None, tsize=12, strong=(e == './v1'))
    shown = ['runner', 'harness', 'sessions', 'transcript', 'tools', 'files', 'terminals', 'sign-in', 'secrets', 'environments', 'mcp', 'providers']
    for name in shown:
        assert name in plugins, name
    for i, name in enumerate(shown):
        col, row = i % 4, i // 4
        f.node(f'p{i}', 24 + col * 274, 120 + row * 90, 258, 72, 'ext', 'plugins/' + name, None, None, tsize=13, strong=(name in ('runner', 'harness')))
    f.text(24, 410, ('每个导入方拿到 API 的一份打包副本，所以改一个插件就是一次重载。网页 facet 另外使用页面宿主包，版本跟 p4 一致。', 'Each importer gets its own bundled copy of the API, so editing one plugin is a reload. A web facet also uses the page\'s host packages, at p4\'s versions.'), 12, 450, cls='muted', layer='label')
    f.text(24, 450, ('harness 插件在会话 worker 上跑代理：Durable、各 kind 的部件和工具。runner 负责每个会话一个进程。', 'The harness plugin runs the agent on the session worker: Durable, the kinds\' parts and tools. runner is one process per session.'), 12, 450, cls='strongt', layer='label')
    f.text(24, 500, ('base 的改动（src/，包括 API 模块）不会热加载。apply 把这些文件记成 restart needed。', 'Edits to the base (src/, the API modules included) are not loaded live. apply names those files as restart needed.'), 12, 450, cls='faint', layer='label')
    return f

# ============================================================== p4_paths
@reg
def p4_paths():
    has(README, '~/.config/pi/pis/<name>', '~/Library/Application Support/Pi/Pis/<name>', name='README')
    has(BIN, 'p4 paths says where', name='bin.ts')
    f = Fig('p4_paths', 1120, 480, ('文件分开放：配置、数据、日志、缓存', 'Files are split: config, data, log, cache'))
    rows = [
        ('config', ('pi.json 和 plugins/，你写的东西', 'pi.json and plugins/, what you write'), ('macOS ~/.config/pi/pis/<name>', 'macOS ~/.config/pi/pis/<name>')),
        ('data', ('store、登录、socket。数据目录', 'stores, sign-ins, sockets. The data directory'), ('~/Library/Application Support/Pi/Pis/<name>', '~/Library/Application Support/Pi/Pis/<name>')),
        ('state', ('logs/server.log', 'logs/server.log'), ('~/Library/Logs/Pi/Pis/<name>', '~/Library/Logs/Pi/Pis/<name>')),
        ('cache', ('Node 的编译缓存', 'Node\'s compile cache'), ('~/Library/Caches/Pi/Pis/<name>', '~/Library/Caches/Pi/Pis/<name>')),
    ]
    for i, (k, a, b) in enumerate(rows):
        f.node(f'r{i}', 24, 24 + i * 90, 1072, 78, 'infra', k, a, None, sub2=b, tsize=16, ssize=13, strong=(k == 'data'))
    f.text(24, 400, ('Linux 用 XDG。macOS 不读这些变量，Finder 里的应用和命令找到同一个 Pi。', 'Linux uses XDG. macOS reads none of those variables, so Finder and the command find the same Pi.'), 12, 450, cls='muted', layer='label')
    f.text(24, 446, ('--dir <path> 把一个 Pi 的全部文件放进一个目录。p4 paths --json 打出一份 JSON。', '--dir <path> keeps one Pi entirely in one directory. p4 paths --json prints them as one JSON object.'), 12, 450, cls='faint', layer='label')
    return f

# ============================================================== p4_stack
@reg
def p4_stack():
    j = json.loads((P4 / 'package.json').read_text())
    deps = j['dependencies']
    for name in ('@earendil-works/chord', '@earendil-works/pi-durable', '@earendil-works/pi-ai', '@earendil-works/pi-env', '@earendil-works/pi-mcp', '@earendil-works/pi-codemode', '@earendil-works/pi-schema'):
        assert name in deps, name
    assert '@earendil-works/pi-coding-agent' not in deps
    assert '@earendil-works/pi-agent-core' not in deps
    f = Fig('p4_stack', 1120, 500, ('p4 建在 chord 和 durable 上，不引用 coding-agent', 'p4 is built on chord and durable. It does not depend on coding-agent'))
    f.node('p4', 400, 24, 320, 64, 'modes', '@earendil-works/p4', ('private · 0.0.1', 'private · 0.0.1'), 'terminal', tsize=16, ssize=12, strong=True)
    left = [('chord', '对象、插件、worker 链接'), ('durable', '会话、模型轮次、工具'), ('env', '这台机器上的文件与终端')]
    right = [('pi-ai', '模型 API'), ('pi-mcp', 'MCP 服务器'), ('codemode', '沙箱脚本'), ('schema', '契约的 JSON Schema')]
    en = {'chord': 'objects, plugins, worker link', 'durable': 'sessions, turns, tools', 'env': 'files and terminals on this machine',
          'pi-ai': 'model APIs', 'pi-mcp': 'MCP servers', 'codemode': 'sandboxed scripts', 'schema': 'JSON Schema for contracts'}
    for i, (n, s) in enumerate(left):
        f.node(f'l{i}', 40, 140 + i * 100, 420, 80, 'agent', n, (s, en[n]), None, tsize=16, ssize=13)
    for i, (n, s) in enumerate(right):
        f.node(f'r{i}', 660, 140 + i * 80, 430, 68, 'infra', n, (s, en[n]), None, tsize=15, ssize=12)
    f.text(40, 460, ('package.json 里没有 pi-coding-agent，也没有 pi-agent-core。编码工具在 plugins/tools，代理循环在 plugins/harness 里的 Durable。', 'package.json has neither pi-coding-agent nor pi-agent-core. Coding tools live in plugins/tools. The agent loop is Durable inside plugins/harness.'), 12, 450, cls='strongt', layer='label')
    return f

# ============================================================== p4_apps
@reg
def p4_apps():
    p2 = (SRC / 'apps/p2/README.md').read_text()
    has(p2, 'p2 is a prototype. It will be gone soon.', name='p2')
    mac = (SRC / 'apps/p4-mac/README.md').read_text()
    has(mac, 'The macOS app of p4', 'macOS 26.2', name='p4-mac')
    win = (SRC / 'apps/p4-windows/README.md').read_text()
    has(win, 'For now the Pi is a stand-in.', name='p4-windows')
    p2m = (SRC / 'apps/p2-mac/README.md').read_text()
    has(p2m, 'A native macOS app for p2', name='p2-mac')
    f = Fig('p4_apps', 1120, 520, ('apps/ 里还有 p2，以及两个桌面包壳', 'apps/ also has p2, and two desktop shells'))
    f.node('p4', 24, 24, 520, 110, 'modes', 'apps/p4', ('要维护的应用：命令、服务器、worker、内置插件。', 'The app to keep: the command, the server, the worker, the built-in plugins.'), 'terminal', mono=False, tsize=16, ssize=13, strong=True)
    f.node('p2', 576, 24, 520, 110, 'err', 'apps/p2', ('README：原型，即将消失。默认端口 8788。', 'README: a prototype, going soon. Port 8788.'), 'x', mono=False, tsize=16, ssize=12)
    f.node('m', 24, 170, 340, 110, 'infra', 'apps/p4-mac', ('SwiftUI，macOS 26.2+，Apple Silicon', 'SwiftUI, macOS 26.2+, Apple Silicon'), 'monitor', mono=False, tsize=15, ssize=12)
    f.node('w', 390, 170, 340, 110, 'infra', 'apps/p4-windows', ('WinUI 3，目前是占位页', 'WinUI 3, stand-in pages for now'), 'monitor', mono=False, tsize=15, ssize=12)
    f.node('o', 756, 170, 340, 110, 'agent', 'apps/p2-mac', ('p2 的菜单栏，macOS 14+', 'menu bar for p2, macOS 14+'), 'monitor', mono=False, tsize=15, ssize=12)
    f.text(24, 370, ('p4-mac 和 p4-windows 不是另一个服务器。它们打开已经在这台机器上跑着的 p4 页面。', 'p4-mac and p4-windows are not another server. They open the page of the p4 already running on this machine.'), 13, 450, cls='strongt', layer='label')
    f.text(24, 410, ('p2 同样建在 chord 和 durable 上，但是另一套插件和数据目录。v1.10.0 的 README 把它标成实验性原型。', 'p2 is also built on chord and durable, with its own plugins and data directory. The v1.10.0 README marks it as an experimental prototype.'), 13, 450, cls='muted', layer='label')
    f.text(24, 460, ('仓库里 apps/ 还有 p4-mac、p4-windows、p2-mac 三个包装，它们没有自己的 package.json 工作区包（p2 和 p4 有）。', 'The repo\'s apps/ also has the wrappers p4-mac, p4-windows and p2-mac. Those three have no workspace package.json of their own (p2 and p4 do).'), 12, 450, cls='faint', layer='label')
    return f

# ============================================================== p4_trust
@reg
def p4_trust():
    has(README, 'the trust boundary is the OS user', 'p4 does not run on Windows yet', name='README')
    has(SUP, 'FIRST_DELAY_MS = 1000', 'LONGEST_DELAY_MS = 30_000', name='supervisor.ts')
    f = Fig('p4_trust', 1120, 460, ('谁能动这台 Pi：操作系统用户，加上 supervisor', 'Who can touch this Pi: the OS user, plus the supervisor'))
    f.node('sock', 24, 40, 520, 90, 'modes', 'server.sock / supervisor.sock', ('私有目录里的锁。命令不带 token。', 'A lock in a private directory. No token.'), 'shield', mono=False, tsize=15, ssize=13, strong=True)
    f.node('win', 576, 40, 520, 90, 'err', ('Windows', 'Windows'), ('还不在 Windows 上跑。', 'Does not run on Windows yet.'), 'x', mono=False, tsize=15, ssize=13)
    f.node('sup', 24, 180, 1072, 90, 'infra', 'supervisor.ts', ('崩溃后等 1 秒，加倍，最多 30 秒。跑满 60 秒则清回 1 秒。', 'After a crash wait 1s, doubled, at most 30s. A 60s run resets it.'), 'cpu', mono=False, tsize=15, ssize=13)
    f.legend(24, 420, [('layer:modes', ('socket', 'sockets')), ('layer:err', 'Windows'), ('layer:infra', 'supervisor')])
    return f
