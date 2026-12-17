"""chord v2 deep-dive diagrams (chord_*). Facts read from /workspace/pi-src/packages/chord at v1.10.0."""
import re
from svgkit import Fig, maxw
from figs import reg
from figkit import lines_of
from pkgsrc import Pkg, users_of

K = Pkg('packages/chord/src/')

def op_verbs():
    blk = re.search(r'export type Op =(.*?);\n', K.src('delta/index.ts'), re.S).group(1)
    return re.findall(r'readonly \["(\w)"', blk)

def has(path, *needles):
    K.has(path, *needles)

# ============================================================== chord_arch
@reg
def chord_arch():
    tot = K.total()
    ex = K.exports()
    deps = K.pkg()['dependencies']
    assert '@earendil-works/pi-schema' in deps and '@earendil-works/pi-telemetry' in deps, deps
    assert './plugins' in ex and './workers' in ex and './http' in ex and '.' in ex, ex
    has('index.ts', 'export * from "./host/index.ts"', 'export * from "./contracts/index.ts"', 'Chord (`@earendil-works/chord`, v2')
    users = users_of('@earendil-works/chord')
    assert 'coding-agent' not in dict(users), users
    assert {'durable', 'env', 'p4'} <= {n for n, _ in users}, users
    dirs = ['host', 'contracts', 'documents', 'store', 'link', 'jobs', 'node', 'delta', 'registries', 'state']
    f = Fig('chord_arch', 1120, 640, (f'chord v2（{tot:,} 行）：对象运行时，不是旧的 facet 宿主', f'chord v2 ({tot:,} lines): an object runtime, not the old facet host'))
    f.group(16, 52, 700, 470, 'infra', 'packages/chord/src', (f'{len(ex)} 个导入路径', f'{len(ex)} import paths'), 'layers', title_mono=False, gid='src')
    for i, d in enumerate(dirs):
        col, row = i % 2, i // 2
        x, y = 32 + col * 340, 108 + row * 78
        n = K.count(d + '/')
        loc = K.total(d + '/')
        f.node(f'd{i}', x, y, 324, 64, 'infra' if d != 'node' else 'modes', d + '/', (f'{n} 个文件 · {loc:,} 行', f'{n} files · {loc:,} lines'), None, tsize=13, ssize=10, strong=(d in ('host', 'node')))
    f.group(732, 52, 372, 470, 'agent', ('谁在用', 'Who uses it'), ('src 里的 import', 'imports under src'), 'hub', title_mono=False, gid='use')
    for i, (name, n) in enumerate(users[:8]):
        f.node(f'u{i}', 748, 108 + i * 48, 340, 40, 'coding' if name in ('p4', 'p2') else 'agent', name, (f'{n} 个文件 import chord', f'{n} files import chord'), None, tsize=12, ssize=9.5, strong=(name == 'p4'))
    f.text(32, 548, ('根入口 export * 契约、宿主、文档、作业、链接、注册表与 store。Node 组件在子路径。', 'The root export *s contracts, hosts, documents, jobs, links, registries and the store. Node pieces are subpaths.'), 10, 450, cls='muted', layer='label')
    f.text(32, 568, ('pi-coding-agent 不依赖 chord。使用者是 durable、env，以及 apps/p4 与 apps/p2。', 'pi-coding-agent does not depend on chord. Users are durable, env, and apps/p4 and apps/p2.'), 10, 450, cls='strongt', layer='label')
    f.text(32, 600, ('依赖只有 pi-schema 与 pi-telemetry。', 'Its only internal dependencies are pi-schema and pi-telemetry.'), 10, 600, cls='faint', layer='label')
    f.legend(24, 624, [('layer:infra', ('库', 'library')), ('layer:modes', 'node/'), ('layer:coding', ('应用', 'apps')), ('layer:agent', ('包', 'packages'))])
    return f

# ============================================================== chord_facets
@reg
def chord_facets():
    has('host/facet.ts', 'export function defineFacet')
    has('host/host.ts', 'export function createHost', 'async load(')
    has('contracts/declare.ts', 'export function local')
    f = Fig('chord_facets', 1120, 560, ('一个 facet 只声明；宿主负责激活', 'A facet only declares; the host activates'))
    E = f.edge
    steps = [
        ('1', 'local()', ('名字、params、成员', 'name, params, members'), 'braces'),
        ('2', 'defineFacet()', ('host.serve(Type, factory)', 'host.serve(Type, factory)'), 'plug'),
        ('3', 'createHost()', ('principal · onError · 超时', 'principal · onError · timeouts'), 'cpu'),
        ('4', 'host.load()', ('装上插件 facet', 'install plugin facets'), 'play'),
        ('5', 'host.get()', ('拿到活的引用', 'a live reference'), 'check'),
    ]
    for i, (n, t, s, ic) in enumerate(steps):
        x = 24 + i * 220
        f.node(f's{i}', x, 80, 200, 72, 'infra', t, s, ic, tsize=13, ssize=10, strong=(i in (1, 4)))
        f.step(n, x + 8, 64, 'infra')
        if i:
            E([(x - 20, 116), (x, 116)], f's{i-1}', f's{i}', 'main', 'infra', flow=(i == 4))
    f.group(16, 190, 1088, 300, 'agent', ('工厂里能做的事（host/README 的例子）', 'What a factory may do (the host README example)'), 'host/README.md', 'code', title_mono=False, gid='ex')
    rows = [
        ('self.document(Doc)', ('这个对象拥有的文档', 'a document this object owns')),
        ('self.get(Other, params)', ('另一对象的引用，先于自己变活', 'a reference that is live before this object')),
        ('self.derive([src], fn)', ('从 watchable 算出的值', 'a value computed from watchables')),
        ('self.tx(async tx => …)', ('在事务里改文档草稿', 'edit a document draft in a transaction')),
        ('self.open(start, close)', ('激活时打开、结束时关闭的 native', 'a native opened at activation, closed at the end')),
        ('notes.release()', ('最后一个引用放开，对象结束', 'the last release ends the object')),
    ]
    for i, (a, b) in enumerate(rows):
        col, row = i % 2, i // 2
        f.text(40 + col * 540, 250 + row * 70, a, 12, 650, True, cls='strongt', layer='label')
        f.text(40 + col * 540, 272 + row * 70, b, 11, 450, cls='muted', layer='label')
    f.legend(24, 530, [('main', ('调用顺序', 'call order')), ('layer:infra', ('宿主 API', 'host API'))])
    return f

# ============================================================== chord_reload
@reg
def chord_reload():
    has('node/plugins/plugins.ts', 'export function createPlugins', 'unchanged plugins as the same facet objects', 'a failed build or evaluation keeping the')
    has('node/plugins/build.ts', 'export async function buildFacet')
    f = Fig('chord_reload', 1120, 560, ('插件重载：按宿主逐步 rollout', 'Plugin reload: a rollout, host by host'))
    E = f.edge
    f.node('disc', 24, 80, 240, 64, 'infra', ('发现', 'Discover'), ('插件根目录里的包', 'packages under plugin roots'), 'file', mono=False, tsize=13, ssize=10)
    f.node('bld', 300, 80, 250, 64, 'modes', 'buildFacet()', ('esbuild，对照应用的 API', 'esbuild, checked against the app API'), 'bolt', tsize=13, ssize=10, strong=True)
    f.node('set', 586, 80, 250, 64, 'agent', ('当前脚本集', 'Current script set'), ('按 host kind 各一份', 'one set per host kind'), 'layers', mono=False, tsize=13, ssize=10)
    f.node('roll', 872, 80, 224, 64, 'coding', 'rollout()', ('每个宿主一个结果', 'one result per host'), 'play', tsize=13, ssize=10, strong=True)
    E([(264, 112), (300, 112)], 'disc', 'bld', 'main', 'infra')
    E([(550, 112), (586, 112)], 'bld', 'set', 'main', 'modes')
    E([(836, 112), (872, 112)], 'set', 'roll', 'main', 'agent', flow=True)
    f.group(16, 180, 1088, 310, 'ext', ('一次 rollout 保住什么', 'What one rollout keeps'), 'node/plugins/plugins.ts', 'shield', title_mono=False, gid='k')
    keep = [
        ('没改的插件', 'Unchanged plugin', ('仍是同一个 facet 对象', 'the same facet object')),
        ('构建或求值失败', 'Build or eval failed', ('留下上次加载成功的 facet', 'the previously loaded facet stays')),
        ('已删掉的插件', 'Plugin removed', ('这一份集合里不再有它', 'left out of this set')),
        ('数据与连接', 'Data and links', ('宿主继续跑', 'hosts keep running')),
    ]
    for i, (t, s, d) in enumerate(keep):
        x = 36 + i * 268
        f.node(f'k{i}', x, 240, 252, 88, 'ext', (t, s), d, None, mono=False, tsize=13, ssize=10.5, strong=(i == 1))
    f.text(36, 360, ('createPlugins 发现、构建、安装并监视。rollout 按应用给出的步骤顺序重载，一步里每个宿主一个结果。', 'createPlugins discovers, builds, installs and watches. rollout reloads in the app\'s step order, one result per host in a step.'), 11, 450, cls='muted', layer='label')
    f.text(36, 388, ('p4 的 `p4 apply` 走的就是这条路：改过的插件重新构建并 rollout；base（src/）改了则记为需要重启。', 'p4 apply is this path: changed plugins are rebuilt and rolled out; a base (src/) edit is recorded as restart needed.'), 11, 450, cls='strongt', layer='label')
    f.text(36, 440, ('worker 侧用 @earendil-works/chord/plugins/runtime 的 createPluginRuntime，不带 esbuild。', 'A worker uses createPluginRuntime from @earendil-works/chord/plugins/runtime, without esbuild.'), 11, 450, cls='faint', layer='label')
    f.legend(24, 530, [('main', ('构建到重载', 'build to reload')), ('layer:ext', ('保住的状态', 'what is kept'))])
    return f

# ============================================================== chord_services
@reg
def chord_services():
    has('contracts/declare.ts', 'Declares a local contract')
    has('index.ts', 'export * from "./contracts/index.ts"')
    f = Fig('chord_services', 1120, 560, ('契约是运行时的值，引用不是对象本身', 'A contract is a runtime value; a reference is not the object'))
    f.group(16, 52, 520, 420, 'infra', ('一个对象类型', 'One object type'), 'contracts/declare.ts · local()', 'braces', title_mono=False, gid='c')
    bits = [
        ('name', ('稳定的名字，例如 example.greeter', 'a stable name, e.g. example.greeter')),
        ('version', ('契约版本', 'the contract version')),
        ('params', ('用 pi-schema 写出的参数，选出实例', 'params written with pi-schema, selecting the instance')),
        ('members', ('state、method、event…', 'state, method, event…')),
        ('host', ('它住在哪一种宿主上', 'which host kind it lives on')),
    ]
    for i, (t, s) in enumerate(bits):
        f.node(f'b{i}', 36, 108 + i * 68, 480, 56, 'infra', t, s, None, mono=True, tsize=13, ssize=11)
    f.group(556, 52, 548, 420, 'agent', ('调用时拿到的东西', 'What a call gets'), None, 'key', title_mono=False, gid='r')
    f.node('ref', 576, 120, 508, 72, 'agent', ('引用', 'Reference'), ('host.get 解析后是活的、已灌好的', 'live once host.get resolves'), 'branch', mono=False, tsize=14, ssize=11, strong=True)
    f.node('pr', 576, 220, 508, 72, 'coding', ('principal', 'Principal'), ('链接盖上它；对象按 principal key 分开保存', 'links stamp it; objects are kept per principal key'), 'user', mono=False, tsize=14, ssize=11)
    f.node('ctx', 576, 320, 508, 72, 'ext', 'Context', ('每次调用都带：取消与当前 telemetry span', 'every call takes one: cancellation and the current telemetry span'), 'clock', mono=False, tsize=14, ssize=11)
    f.text(576, 420, ('schema 构建器从 @earendil-works/chord 再导出，底下是 pi-schema。', 'Schema builders are re-exported from @earendil-works/chord; underneath they are pi-schema.'), 11, 450, cls='muted', layer='label')
    f.legend(24, 520, [('layer:infra', ('契约', 'contract')), ('layer:agent', ('引用', 'reference')), ('layer:coding', 'principal')])
    return f

# ============================================================== chord_remote
@reg
def chord_remote():
    has('link/link.ts', 'export function memoryLinkPair')
    has('link/ipc.ts', 'export function ipcLink')
    has('link/websocket.ts', 'export function webSocketLink')
    f = Fig('chord_remote', 1120, 520, ('跨进程：一条 Link，同一套引用', 'Across processes: one Link, the same references'))
    E = f.edge
    f.node('mem', 40, 90, 320, 80, 'infra', 'memoryLinkPair()', ('同进程的一对，测试与嵌入用', 'a pair in one process, for tests and embedding'), 'hub', tsize=13, ssize=11)
    f.node('ipc', 400, 90, 320, 80, 'modes', 'ipcLink(port)', ('Node IPC。p4 的会话 worker 用它', 'Node IPC. p4 session workers use it'), 'terminal', tsize=13, ssize=11, strong=True)
    f.node('ws', 760, 90, 320, 80, 'agent', 'webSocketLink(socket)', ('浏览器与服务器', 'browser and server'), 'globe', tsize=13, ssize=11)
    f.node('w', 40, 240, 500, 88, 'coding', 'createWorkers()', ('一种 host kind 的每个地址一个 fork，用时才起，空闲就停', 'one fork per address of a host kind, started on demand, stopped when idle'), 'cpu', mono=False, tsize=14, ssize=11, strong=True)
    f.node('child', 580, 240, 500, 88, 'ext', 'workerMain()', ('worker 入口，从 /workers/child 引入，不带 esbuild', 'the worker entry, imported from /workers/child, without esbuild'), 'play', mono=False, tsize=14, ssize=11)
    E([(290, 240), (290, 210), (400, 210), (400, 170)], 'w', 'ipc', 'main', 'coding', r=8)
    E([(830, 328), (580, 328)], 'child', 'w', 'dep')
    f.text(40, 370, ('引用在本地和跨链接上是同一种东西：get 解析之后就能读 state、调 method。', 'A reference is the same locally and across a link: once get resolves you can read state and call methods.'), 12, 450, cls='muted', layer='label')
    f.text(40, 400, ('p4：服务器是一个宿主，每个会话的 worker 是另一个进程里的宿主，中间是 ipcLink。', 'p4: the server is one host, each session worker is a host in another process, and ipcLink sits between them.'), 12, 450, cls='strongt', layer='label')
    f.text(40, 450, ('HTTP（/http）、网页（/web）和终端（/tui）是可选子路径，不在根入口里。', 'HTTP (/http), the web (/web) and the terminal (/tui) are optional subpaths, not in the root entry.'), 12, 450, cls='faint', layer='label')
    f.legend(24, 490, [('main', ('worker 接到 IPC', 'a worker on IPC')), ('layer:modes', 'ipcLink'), ('layer:coding', 'workers')])
    return f

# ============================================================== chord_state
@reg
def chord_state():
    has('documents/definition.ts', 'export function defineDocument')
    has('host/facet.ts', 'self.tx') if False else has('host/README.md', 'self.tx(async (tx) =>')
    f = Fig('chord_state', 1120, 520, ('文档：对象拥有的 JSON，在事务里改', 'Documents: JSON an object owns, changed in a transaction'))
    E = f.edge
    f.node('def', 24, 80, 250, 72, 'infra', 'defineDocument()', ('名字 + schema + 是否持久化', 'name + schema + whether it persists'), 'file', tsize=13, ssize=11)
    f.node('own', 310, 80, 250, 72, 'agent', 'self.document(Doc)', ('激活时挂到这个对象上', 'attached to this object at activation'), 'db', tsize=13, ssize=11, strong=True)
    f.node('tx', 596, 80, 250, 72, 'coding', 'self.tx(…)', ('草稿上改，提交后才看得见', 'edit a draft; visible after commit'), 'diff', tsize=13, ssize=11, strong=True)
    f.node('der', 882, 80, 214, 72, 'ext', 'self.derive()', ('从 watchable 算出的值', 'a value from watchables'), 'spark', tsize=13, ssize=11)
    E([(274, 116), (310, 116)], 'def', 'own', 'main', 'infra')
    E([(560, 116), (596, 116)], 'own', 'tx', 'main', 'agent', flow=True)
    E([(846, 116), (882, 116)], 'tx', 'der', 'dep')
    f.group(16, 190, 1088, 250, 'infra', ('和 durable 的分界', 'The boundary with durable'), None, 'branch', title_mono=False, gid='b')
    f.node('ch', 40, 250, 480, 100, 'infra', 'chord 的 store', ('表与文档，按地址导出', 'tables and documents, exported per address'), 'db', mono=False, tsize=14, ssize=12)
    f.node('du', 580, 250, 490, 100, 'agent', 'pi-durable 的 Session', ('Writer 把提交打成 Storage.commit(batches)', 'Writer batches into Storage.commit(batches)'), 'stack', mono=False, tsize=14, ssize=12)
    f.legend(24, 480, [('main', ('声明到修改', 'declare to edit')), ('layer:infra', 'chord'), ('layer:agent', 'pi-durable')])
    return f

# ============================================================== chord_delta : kept, still true at v1.10.0
@reg
def chord_delta():
    V = op_verbs(); assert V == list('rsdatpm'), V
    K.has('delta/tracker.ts', 'const MAX_DELTA_OPERATIONS = 4_096;', 'const MAX_SIMPLE_OBJECT_NODES = 128;', 'return [["r", cloneNode(context.root!)]];')
    K.has('delta/index.ts', 'let nextId = 0;', 'out.push(["#", id, path]); // second use: define, then reference', 'Arity omission is scoped to a batch.')
    K.has('delta/diff.ts', 'const DEFAULT_OVERLAP_SCAN = 65_536;')
    K.has('delta/index.ts', '["#", id, path]    defines an id, emitted on a path\'s SECOND use', 'a shortened tuple  reuses the previous op\'s path; arity disambiguates')
    f = Fig('chord_delta', 1120, 560, ('Delta：7 种 op 与线上压缩', 'Delta: 7 ops and on-the-wire compression'))
    f.group(16, 52, 540, 380, 'coding', ('Op（delta/index.ts）', 'Op (delta/index.ts)'), None, 'diff', title_mono=False, gid='ops')
    D = [('["r", value]', ('替换根', 'replace the root')),
         ('["s", path, value]', ('设置字段 / 下标', 'set a field / index')),
         ('["d", path]', ('删除字段', 'delete a field')),
         ('["a", path, str]', ('字符串末尾追加', 'append to a string')),
         ('["t", path, n]', ('字符串去掉前 n 个字符', 'drop the first n chars of a string')),
         ('["p", path, start, del, items]', ('数组 splice', 'array splice')),
         ('["m", path, perm]', ('数组重排：new[i] = old[perm[i]]', 'reorder: new[i] = old[perm[i]]'))]
    for i, (a, b) in enumerate(D):
        y = 98 + i * 46
        f.chip(32, y, a[2], 'coding', size=11, h=24)
        f.text(70, y + 16, a, 10.2, 600, True, cls='strongt', layer='label')
        f.text(310, y + 16, b, 9.6, 450, cls='muted', layer='label')
        if i:
            f.raw(f'<line class="rule" x1="32" y1="{y - 10}" x2="540" y2="{y - 10}"/>', 'label')
    f.group(572, 52, 532, 184, 'agent', ('字符串怎样变成 op', 'How a string change becomes ops'), None, 'code', title_mono=False, gid='str')
    f.text(588, 108, ('新值以旧值开头', 'new starts with old'), 9.8, 600, cls='strongt', layer='label')
    f.text(800, 108, '→ ["a", path, tail]', 9.8, 600, True, cls='muted', layer='label')
    f.text(588, 138, ('旧值的后缀是新值的前缀', 'old suffix = new prefix'), 9.8, 600, cls='strongt', layer='label')
    f.text(800, 138, '→ ["t", …] + ["a", …]', 9.8, 600, True, cls='muted', layer='label')
    f.text(588, 156, ('（重叠扫描最多 65,536 字符：滚动日志）', '(overlap scan up to 65,536 chars: rolling logs)'), 9.2, 450, cls='faint', layer='label')
    f.text(588, 186, ('其他情况', 'anything else'), 9.8, 600, cls='strongt', layer='label')
    f.text(800, 186, '→ ["s", path, new]', 9.8, 600, True, cls='muted', layer='label')
    f.text(588, 220, ('超过 4,096 个 op → 折叠成一个 ["r", 整个根]', 'more than 4,096 ops → fold into one ["r", whole root]'), 9.5, 600, cls='err', layer='label')
    f.group(572, 252, 532, 180, 'ext', ('WireOp：只多两种压缩', 'WireOp: just two compressions'), None, 'compress', title_mono=False, gid='wire')
    f.text(588, 308, ('["#", id, path]：路径第二次出现时定义一个编号', '["#", id, path]: defines an id on a path\'s second use'), 9.6, 500, cls='strongt', layer='label')
    f.text(588, 330, ('之后用数字代替该路径', 'later ops reference it by number'), 9.4, 450, cls='muted', layer='label')
    f.text(588, 356, ('缩短的元组：同一批内复用上一个 op 的路径', 'shortened tuples reuse the previous op\'s path (within a batch)'), 9.6, 500, cls='strongt', layer='label')
    f.text(588, 386, ('每个订阅一对编解码器；替换、关闭、重新 hydrate 时清空。', 'one codec pair per subscription; cleared on replace, close, rehydrate.'), 9.4, 450, cls='muted', layer='label')
    codebox = __import__('figkit', fromlist=['codebox']).codebox
    codebox(f, 16, 448, 1088, [(0, 'draft.output += "done\\n"; draft.count += 1;', 'muted'),
                               (0, '→ [["a", ["output"], "done\\n"], ["s", ["count"], 3]]', '')],
            ('例：两次修改，路径各用一次，线上不编号', 'Example: two edits, each path used once, no ids on the wire'))
    return f

# ============================================================== chord_bundle
@reg
def chord_bundle():
    has('node/plugins/build.ts', 'export async function buildFacet')
    has('node/plugins/plugins.ts', 'export function createPlugins')
    has('node/plugins/runtime.ts', 'export function createPluginRuntime')
    f = Fig('chord_bundle', 1120, 520, ('插件怎么进进程：构建、运行时、重载', 'How a plugin enters a process: build, runtime, reload'))
    E = f.edge
    f.node('src', 24, 90, 240, 80, 'coding', ('插件源码', 'Plugin source'), ('一个 facet 工厂', 'one facet factory'), 'file', mono=False, tsize=14, ssize=11)
    f.node('es', 310, 90, 250, 80, 'modes', 'buildFacet()', ('esbuild，只在 /plugins', 'esbuild, only on /plugins'), 'bolt', tsize=14, ssize=11, strong=True)
    f.node('rt', 610, 90, 250, 80, 'agent', 'createPluginRuntime()', ('加载已构建的脚本，不再调用 esbuild', 'loads built scripts; no esbuild'), 'play', tsize=13, ssize=11, strong=True)
    f.node('ho', 900, 90, 196, 80, 'infra', 'host.load', ('激活或换上新 facet', 'activate or swap'), 'layers', tsize=13, ssize=11)
    E([(264, 130), (310, 130)], 'src', 'es', 'main', 'coding')
    E([(560, 130), (610, 130)], 'es', 'rt', 'main', 'modes')
    E([(860, 130), (900, 130)], 'rt', 'ho', 'main', 'agent', flow=True)
    f.group(16, 210, 1088, 230, 'ext', ('两条入口', 'Two entries'), None, 'branch', title_mono=False, gid='two')
    f.node('srv', 40, 270, 500, 100, 'modes', ('服务器 / 开发', 'Server / dev'), ('/plugins：发现、构建、rollout', '/plugins: discover, build, roll out'), 'cpu', mono=False, tsize=14, ssize=12)
    f.node('wk', 580, 270, 490, 100, 'agent', ('worker', 'Worker'), ('/plugins/runtime：只加载已构建的脚本', '/plugins/runtime: load built scripts'), 'terminal', mono=False, tsize=14, ssize=12)
    f.legend(24, 480, [('main', ('源码到宿主', 'source to host')), ('layer:modes', '/plugins'), ('layer:agent', '/plugins/runtime')])
    return f
