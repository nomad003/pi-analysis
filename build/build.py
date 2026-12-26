#!/usr/bin/env python3
"""Build /workspace/pi-site from source-grounded content. Every file link is resolved against /workspace/pi-src."""
import html, json, os, re, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = Path('/workspace/pi-src')
OUT = Path(os.environ.get('PI_OUT', '/workspace/pi-site'))
sys.path.insert(0, str(HERE))
from content import SECTIONS, GROUPS  # noqa
from figs import build_all  # noqa
from svgkit import DEFS  # noqa
FIGS = build_all()
for _k, _f in FIGS.items():
    assert not _f.lint(), (_k, _f.lint())
from slides import SLIDES  # noqa

# The analysed source is the Pi release tag v1.10.0. Every GitHub link points at the tag.
VERSION = '1.10.0'
REF = 'v' + VERSION
CODE = 'code/' + REF  # latest Source Reference snapshot lives here
SHA = subprocess.check_output(['git', '-C', str(SRC), 'rev-parse', 'HEAD'], text=True).strip()
TAG_SHA = subprocess.check_output(['git', '-C', str(SRC), 'rev-parse', REF + '^{commit}'], text=True).strip()
assert SHA == TAG_SHA, f'/workspace/pi-src must be checked out at {REF} ({TAG_SHA[:9]}), found {SHA[:9]}'
SHORT = SHA[:7]
GH = 'https://github.com/earendil-works/pi'
COMMIT_DATE = subprocess.check_output(['git', '-C', str(SRC), 'log', '-1', '--format=%cI'], text=True).strip()
SITE = ('图解 Pi Agent', 'Pi Agent, Illustrated')
SUBTITLE = (f'Pi v{VERSION} 源码分析', f'Analysis of Pi v{VERSION}')

# ---------------------------------------------------------------- facts (computed, then asserted)
def read(p): return (SRC / p).read_text(errors='ignore')

def line_of(path, pattern):
    if pattern is None: return None
    for i, l in enumerate(read(path).splitlines(), 1):
        if re.search(pattern, l): return i
    raise SystemExit(f'pattern not found: {path} :: {pattern}')

def gh(path, line=None):
    kind = 'tree' if (SRC / path).is_dir() else 'blob'
    if not (SRC / path).exists(): raise SystemExit('missing path ' + path)
    return f'{GH}/{kind}/{REF}/{path}' + (f'#L{line}' if line else '')

pkgs = sorted(p.name for p in (SRC / 'packages').iterdir() if (p / 'package.json').exists())
providers = len(re.findall(r'^import \{ \w+Provider \} from "\./', read('packages/ai/src/providers/all.ts'), re.M))
api = read('packages/coding-agent/src/core/extensions/types.ts')
api_block = api[api.index('export interface ExtensionAPI'):]
api_block = api_block[:api_block.index('\n}\n')]
ext_events = sorted(set(re.findall(r'\bon\(\s*event: "([a-z_]+)"', api_block)))
rpc = read('packages/coding-agent/src/modes/rpc/rpc-types.ts')
rpc_block = re.search(r'export type RpcCommand\s*=(.*?);\n\n', rpc, re.S).group(1)
rpc_cmds = sorted(set(re.findall(r'type: "([a-z_]+)"', rpc_block)))
tools = re.findall(r'"(\w+)"', re.search(r'export type ToolName = (.*);', read('packages/coding-agent/src/core/tools/index.ts')).group(1))
ai_events = re.findall(r'type: "([a-z_]+)"', re.search(r'export type AssistantMessageEvent\b(.*?)\n\n', read('packages/ai/src/types.ts'), re.S).group(1))
entry_types = sorted(set(re.findall(r'^\ttype: "([a-z_]+)";', read('packages/coding-agent/src/core/session-manager.ts'), re.M)) - {'session'})
known_api = re.findall(r'\| "([a-z-]+)"', re.search(r'export type KnownApi =(.*?);', read('packages/ai/src/types.ts'), re.S).group(1))
FACTS = dict(apis=len(known_api), packages=len(pkgs), providers=providers, ext_events=len(ext_events), rpc=len(rpc_cmds), tools=len(tools),
             ai_events=len(ai_events), entries=len(entry_types), modes=4)
# providers = provider factories imported by providers/all.ts (44). builtinProviders() returns 43;
# googleAiUltraProvider is exported separately and is not in that list. KnownApi is 11.
EXPECT = dict(apis=11, packages=12, providers=44, ext_events=41, rpc=33, tools=8, ai_events=12, entries=11, modes=4)
assert FACTS == EXPECT, (FACTS, EXPECT)

# repo stats (same method as the original analysis)
def count_stats():
    out = []
    for p in pkgs:
        sf = sl = tf = tl = al = 0
        root = SRC / 'packages' / p
        for dp, dns, fns in os.walk(root):
            dns[:] = [x for x in dns if x not in ('node_modules', 'dist')]
            for f in fns:
                if not f.endswith('.ts') or f.endswith('.d.ts'): continue
                fp = Path(dp) / f; rel = fp.relative_to(root).as_posix(); al += 1
                n = sum(1 for _ in open(fp, errors='ignore'))
                if re.match(r'test[^/]*/', rel) or '.test.' in f: tf += 1; tl += n
                elif rel.startswith('src/'): sf += 1; sl += n
        out.append(dict(pkg=p, src_files=sf, src_loc=sl, test_files=tf, test_loc=tl, all_ts_files=al))
    return out
STATS = count_stats()
SRC_LOC = sum(s['src_loc'] for s in STATS); TEST_LOC = sum(s['test_loc'] for s in STATS)
PKG_LAYER = {'coding-agent': 'coding', 'agent': 'agent', 'ai': 'ai', 'tui': 'tui'}

# ---------------------------------------------------------------- package registry + version check
import pkgmeta, deep_agent, deep_ai, deep_ca, deep_tui, deep_mcp, deep_cm, deep_chord, deep_durable, deep_env, deep_telemetry, deep_evals, deep_schema, deep_p4  # noqa
PK = pkgmeta.load()
PBY = {p['slug']: p for p in PK}
pkg_versions = {p['slug']: p['version'] for p in PK if p.get('root', 'packages') == 'packages'}
assert set(pkg_versions.values()) == {VERSION}, ('package versions differ from', VERSION, pkg_versions)
for _p in PK:
    if _p.get('root') == 'apps':
        root = SRC / 'apps' / _p['dir']
        sf = sl = tf = tl = al = 0
        for dp, dns, fns in os.walk(root):
            dns[:] = [x for x in dns if x not in ('node_modules', 'dist')]
            for f in fns:
                if not f.endswith('.ts') or f.endswith('.d.ts'): continue
                fp = Path(dp) / f; rel = fp.relative_to(root).as_posix(); al += 1
                n = sum(1 for _ in open(fp, errors='ignore'))
                if re.match(r'test[^/]*/', rel) or '.test.' in f: tf += 1; tl += n
                elif rel.startswith('src/'): sf += 1; sl += n
        STATS.append(dict(pkg=_p['dir'], src_files=sf, src_loc=sl, test_files=tf, test_loc=tl, all_ts_files=al))
SRC_LOC = sum(s['src_loc'] for s in STATS); TEST_LOC = sum(s['test_loc'] for s in STATS)
STATS_BY = {s['pkg']: s for s in STATS}
V1 = {s['id']: s for s in SECTIONS}

# ---------------------------------------------------------------- helpers
def md(s):
    s = html.escape(s, quote=False)
    s = re.sub(r'`([^`]+)`', r'<code>\1</code>', s)
    s = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', s)
    return s

def T(pair, tag='span', cls=''):
    zh, en = pair
    c = (' ' + cls) if cls else ''
    return f'<{tag} class="zh{c}" lang="zh-CN">{md(zh)}</{tag}><{tag} class="en{c}" lang="en">{md(en)}</{tag}>'

def fmt(n): return f'{n:,}'
def esc(s): return html.escape(str(s), quote=True)

ICON = {
 'sun': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="12" cy="12" r="4.2"/><path d="M12 2.5v2.2M12 19.3v2.2M4.6 4.6l1.6 1.6M17.8 17.8l1.6 1.6M2.5 12h2.2M19.3 12h2.2M4.6 19.4l1.6-1.6M17.8 6.2l1.6-1.6"/></svg>',
 'moon': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"><path d="M20.5 14.2A8.5 8.5 0 0 1 9.8 3.5a8.5 8.5 0 1 0 10.7 10.7Z"/></svg>',
 'menu': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h10"/></svg>',
 'gh': '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 2a10 10 0 0 0-3.16 19.49c.5.09.68-.22.68-.48v-1.7c-2.78.6-3.37-1.34-3.37-1.34-.45-1.16-1.11-1.470-1.11-1.47-.9-.62.07-.6.07-.6 1 .07 1.53 1.03 1.53 1.03.9 1.52 2.34 1.08 2.91.83.09-.65.35-1.08.63-1.33-2.22-.25-4.550-1.11-4.55-4.94 0-1.09.39-1.98 1.03-2.68-.1-.25-.45-1.27.1-2.64 0 0 .84-.27 2.75 1.02a9.5 9.5 0 0 1 5 0c1.91-1.3 2.75-1.02 2.75-1.02.55 1.37.2 2.39.1 2.64.64.7 1.03 1.59 1.03 2.68 0 3.840-2.34 4.68-4.57 4.93.36.31.68.92.68 1.85v2.75c0 .27.18.58.69.48A10 10 0 0 0 12 2Z"/></svg>',
 'play': '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M8 5.5v13a1 1 0 0 0 1.5.86l10.5-6.5a1 1 0 0 0 0-1.72L9.5 4.64A1 1 0 0 0 8 5.5Z"/></svg>',
 'expand': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M14 4h6v6M10 20H4v-6M20 4l-7 7M4 20l7-7"/></svg>',
 'list': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M9 6h11M9 12h11M9 18h11M4.5 6h.01M4.5 12h.01M4.5 18h.01"/></svg>',
 'gear': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 6h10M18 6h2M4 12h4M12 12h8M4 18h12M20 18h0"/><circle cx="16" cy="6" r="2"/><circle cx="10" cy="12" r="2"/><circle cx="18" cy="18" r="2"/></svg>',
 'file': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5"/></svg>',
 'down': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="m6 9 6 6 6-6"/></svg>',
}
ICON['gh'] = '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 2a10 10 0 0 0-3.16 19.49c.5.09.68-.22.68-.48v-1.7c-2.78.6-3.37-1.34-3.37-1.34-.45-1.16-1.11-1.47-1.11-1.47-.9-.62.07-.6.07-.6 1 .07 1.53 1.03 1.53 1.03.9 1.52 2.34 1.08 2.91.83.09-.65.35-1.08.63-1.33-2.22-.25-4.55-1.11-4.55-4.94 0-1.09.39-1.98 1.03-2.68-.1-.25-.45-1.27.1-2.64 0 0 .84-.27 2.75 1.02a9.5 9.5 0 0 1 5 0c1.91-1.3 2.75-1.02 2.75-1.02.55 1.37.2 2.39.1 2.64.64.7 1.03 1.59 1.03 2.68 0 3.84-2.34 4.68-4.57 4.93.36.31.68.92.68 1.85v2.75c0 .27.18.58.69.48A10 10 0 0 0 12 2Z"/></svg>'
LAYER_NAME = {'modes': 'Run modes', 'coding': 'pi-coding-agent', 'ext': 'Extensions', 'agent': 'pi-agent-core', 'ai': 'pi-ai', 'tui': 'pi-tui', 'infra': 'Infra'}
PKG_LAYER = {p['dir']: p['layer'] for p in PK}

CAPTION = {
 'packages': ('内部依赖：实线 = dependencies，虚线 = devDependencies', 'Internal deps: solid = dependencies, dashed = devDependencies'),
 'layers': ('自上而下的四层运行时栈', 'The four-layer runtime stack, top to bottom'),
 'loop': ('runLoop()：内层循环与外层循环', 'runLoop(): inner and outer loop'),
 'toolexec': ('单个工具调用的处理管道', 'The pipeline for one tool call'),
 'sequence': ('Interactive 模式下的一次提示（含一次 bash 工具调用）', 'One prompt in interactive mode, with one bash tool call'),
 'classes': ('主要类与接口及其组合关系', 'Main classes and interfaces and how they compose'),
 'session': ('一个会话文件中的条目树（示例）', 'The entry tree inside one session file (example)'),
 'compaction': ('三种触发方式共享的压缩路径', 'One compaction path shared by three triggers'),
 'extensions': ('从发现、加载到事件分发', 'From discovery and loading to event dispatch'),
 'modes': ('resolveAppMode() 的分派', 'Dispatch in resolveAppMode()'),
 'providers': ('Provider → API 实现 → 统一事件流', 'Provider → API implementation → normalized event stream'),
 'tui': ('从按键 / 事件到终端输出的一帧', 'One frame, from keypress or event to terminal output'),
 'ac_arch': ('src/ 的 6 个文件、入口与对 pi-ai 的依赖', 'The six files in src/, the entry, and what they use from pi-ai'),
 'ac_state': ('Agent 的运行状态机与守卫', 'The Agent run state machine and its guards'),
 'ac_turn': ('两次请求 + 一次工具调用中的钩子与事件顺序', 'Hook and event order across two requests and one tool call'),
 'ac_events': ('AgentEvent 的嵌套、归约器与 pi-ai 事件映射', 'AgentEvent nesting, the reducer, and the mapping from pi-ai events'),
 'ac_queues': ('两个队列、三个 steering 轮询点与 follow-up', 'Two queues, three steering poll points, and follow-up'),
 'ac_parallel': ('并行与顺序模式的时间线（示意，时长为示例）', 'Parallel vs sequential timelines (illustrative durations)'),
 'ac_proxy': ('StreamFn 的解析与 streamProxy 的往返', 'How the StreamFn is resolved, and the streamProxy round trip'),
 'ac_types': ('核心类型与它们的关系', 'Core types and how they relate'),
 'ai_entry': ('导入路径、得到的内容与加载成本', 'Import paths, what you get, and what it costs to load'),
 'ai_registry': ('ModelsImpl、Provider 与目录刷新', 'ModelsImpl, Provider, and catalog refresh'),
 'ai_pipeline': ('外层流同步返回，setup 在背后异步完成', 'The outer stream returns now; setup completes behind it'),
 'ai_events': ('AssistantMessageEvent 语法与 EventStream 内部', 'AssistantMessageEvent grammar and EventStream internals'),
 'ai_convert': ('transformMessages 的六条规则', 'The six rules of transformMessages'),
 'ai_anthropic': ('Anthropic SSE → 统一事件、停止原因与 thinking 配置', 'Anthropic SSE → unified events, stop reasons and thinking'),
 'ai_budget': ('思考等级、maxTokens 推导与成本公式', 'Thinking levels, maxTokens derivation and the cost formula'),
 'ai_oneshot': ('generateImages() 与 classify()', 'generateImages() and classify()'),
 'ca_arch': ('四个入口、core/ 的主要模块（标签为行数）与依赖', 'Four entry points, the main core/ modules (tags = lines) and dependencies'),
 'ca_startup': ('main() 从参数到运行模式的 14 步', 'The 14 steps in main(), from arguments to run mode'),
 'ca_session': ('AgentSession 为 Agent 的每个钩子安装的实现，以及运行后的外层循环', 'What AgentSession installs into each Agent hook, and the post-run outer loop'),
 'ca_runtime': ('替换会话的 6 步与取消分支', 'The six steps of replacing a session, and the cancel branch'),
 'ca_tools': ('8 个内置工具、截断上限与可替换的 Operations', 'The eight built-in tools, truncation limits and swappable Operations'),
 'ca_jsonl': ('会话文件的位置、内容、条目类型与读写路径', 'Session file location, contents, entry types, and the write and read paths'),
 'ca_extapi': ('pi 对象的方法分组、41 种事件与 ctx', 'Method groups on pi, the 41 events, and ctx'),
 'ca_rpc': ('stdin / stdout 上的五种消息与全部 RPC 命令', 'The five message kinds on stdin / stdout and every RPC command'),
 'ca_config': ('设置合并、资源加载流程与 system prompt 分段', 'Settings merge, the resource load pipeline and system prompt sections'),
 'tui_arch': ('四组模块与 components/（标签为行数）', 'Four module groups and components/ (tags = lines)'),
 'tui_component': ('接口、一棵组件树示例、每帧的约定与内置组件', 'Interfaces, an example tree, the per-frame contract and built-in components'),
 'tui_render': ('渲染调度、帧准备与 regular 屏幕的 7 个判断', 'Render scheduling, frame preparation and the regular screen\'s seven checks'),
 'tui_screens': ('regular 与 fullscreen 的对比及备用屏的一帧', 'Regular vs fullscreen, and one alternate-screen frame'),
 'tui_input': ('从 stdin 字节到组件的 8 步输入分发', 'Eight-step input dispatch from stdin bytes to the component'),
 'tui_editor': ('Editor 的状态、按键分支顺序与自动补全', 'Editor state, key-branch order and autocomplete'),
 'tui_overlay': ('覆盖层选项、9 个锚点、合成步骤与焦点栈', 'Overlay options, nine anchors, compositing and the focus stack'),
 'tui_terminal': ('启动协商、输出序列与按终端识别的能力', 'Start-up negotiation, output sequences and per-terminal capabilities'),
 'mcp_arch': ('三组模块、四个导入路径与 pi 中的使用者', 'Three module groups, the import paths and the user inside pi'),
 'mcp_lifecycle': ('连接状态机、initialize 握手与双方能力', 'The connection state machine, the initialize handshake and both sides\' capabilities'),
 'mcp_requests': ('请求簿记、超时与取消、服务器请求与分页', 'Request bookkeeping, timeouts and cancellation, server requests and paging'),
 'mcp_stdio': ('启动子进程、按行分帧与分阶段关闭', 'Spawning the child, line framing and the staged close'),
 'mcp_http': ('POST 的三种响应、错误映射与 SSE 重连', 'The three POST responses, error mapping and SSE reconnects'),
 'mcp_oauth': ('触发条件、授权流程六步与本地回调服务器', 'Triggers, the six-step flow and the local callback server'),
 'mcp_content': ('结果内容到模型内容的映射与错误类型', 'Mapping result content to model content, and the error types'),
 'mcp_pi': ('配置来源、运行时、工具命名与四种曝光方式', 'Config sources, the runtime, tool naming and the four exposures'),
 'cm_arch': ('宿主、沙箱内与给模型看的三组模块', 'Host, in-sandbox and model-facing module groups'),
 'cm_sandbox': ('宿主线程、worker 线程与 QuickJS 虚拟机', 'The host thread, the worker thread and the QuickJS VM'),
 'cm_exec': ('一次 execute() 的步骤与五种结局', 'The steps of one execute() and its five endings'),
 'cm_bridge': ('一次工具调用在 VM、worker 与宿主之间的往返', 'One tool call\'s round trip between VM, worker and host'),
 'cm_prelude': ('脚本 API、硬限额、锁定与保留名', 'The script API, hard limits, lockdown and reserved names'),
 'cm_types': ('公共类型与 @options 源码格式', 'Public types and the @options source format'),
 'cm_decl': ('从 JSON Schema 到 TypeScript 声明', 'From JSON Schema to TypeScript declarations'),
 'cm_pi': ('codemode 工具：嵌套调用、globals 与 store 条目', 'The codemode tool: nested calls, globals and store entries'),
 'chord_arch': ('chord v2 的源码目录，以及 src 里谁 import 了它', 'chord v2 source directories, and who imports it under src'),
 'chord_facets': ('defineFacet 只声明，createHost 再 load 才激活', 'defineFacet only declares; createHost then load activates'),
 'chord_reload': ('createPlugins 的 rollout：没改的 facet 留着，构建失败留下上一次', 'createPlugins rollout: an unchanged facet stays, a failed build keeps the last one'),
 'chord_services': ('契约、引用、principal 与 Context', 'Contracts, references, principals and Context'),
 'chord_remote': ('memoryLinkPair、ipcLink、webSocketLink 与 worker', 'memoryLinkPair, ipcLink, webSocketLink and workers'),
 'chord_state': ('defineDocument 与 self.tx', 'defineDocument and self.tx'),
 'chord_delta': ('Delta 的 7 种 op 与线上压缩', 'The seven delta ops and on-the-wire compression'),
 'chord_bundle': ('buildFacet 与 createPluginRuntime', 'buildFacet and createPluginRuntime'),
 'dur_arch': ('durable 的模块、子路径与使用者', 'durable modules, subpaths and users'),
 'dur_model': ('概念模型：一切都是提交到存储里的记录', 'The model: everything is a record committed to storage'),
 'dur_run': ('回答一次输入：条目与任务按时间排开', 'One answered input, as entries and tasks over time'),
 'dur_tasks': ('Task：可恢复的状态机与所有权', 'Tasks: a resumable state machine with ownership'),
 'dur_inbox': ('会话忙时的提交：steer、followUp、reject 与 write', 'Submitting to a busy conversation: steer, followUp, reject and write'),
 'dur_docs': ('文档与观察：UI 需要的都是已提交的状态', 'Documents and watching: everything a UI needs is committed state'),
 'dur_storage': ('Writer 把多次提交打成 Storage.commit(batches)', 'The Writer batches commits into Storage.commit(batches)'),
 'dur_ext': ('扩展：工具、提示词段、钩子、包装器与任务', 'Extensions: tools, sections, hooks, wraps and tasks'),
 'env_arch': ('TypeScript 客户端与 Rust 守护进程的模块', 'The modules of the TypeScript client and the Rust daemon'),
 'env_split': ('分工：结果要与远端的 NodeExecutionEnv 一致', 'The split of work: results must match NodeExecutionEnv on the remote machine'),
 'env_ssh': ('经 SSH 连上一台机器：信任、探测、部署与启动', 'Reaching a machine over SSH: trust, detection, deployment and start'),
 'env_frames': ('线上格式：同步行之后只有帧', 'The wire format: after the sync line, only frames'),
 'env_session': ('一条连接的一生：懒启动、心跳与丢失后重启', 'The life of a connection: lazy start, heartbeats and restart after loss'),
 'env_exec': ('exec：命令、输出窗口、溢出文件与取消', 'exec: commands, output windows, spill files and cancellation'),
 'env_files': ('ExecutionEnv 的文件方法与守护进程的 21 个文件 op', "ExecutionEnv file methods and the daemon's 21 file ops"),
 'env_watch': ('文件监视：在文件旁边运行的 NodeFileWatcher', 'Watching: NodeFileWatcher running next to the files'),
 'tel_arch': ('pi-telemetry 的结构：契约、两个参考上下文与 ./testing', 'pi-telemetry: the contract, two reference contexts and ./testing'),
 'tel_model': ('span、属性、事件、状态，以及作为上下文的 TelemetrySpan', 'Spans, attributes, events, status, and TelemetrySpan as the context'),
 'tel_lifecycle': ('一次 startSpan()：进入回调、自动与显式状态、结束', 'One startSpan(): admission, automatic and explicit status, settlement'),
 'tel_contract': ('适配器契约的 9 条规则与 9 个一致性用例', 'The 9 adapter-contract rules and the 9 conformance cases'),
 'tel_memory': ('InMemoryTelemetryContext：id、结束序号与分离的快照', 'InMemoryTelemetryContext: ids, end sequence and detached snapshots'),
 'tel_schema': ('可序列化的 schema：span、属性、事件与规则', 'Serializable schemas: spans, attributes, events and rules'),
 'tel_typed': ('createTypedSpanStarter：编译期检查，运行时薄包装', 'createTypedSpanStarter: compile-time checks, a thin run-time wrapper'),
 'tel_pi': ('在 pi 里：pi-ai 传递 telemetryContext；分工与安全规则', 'In pi: pi-ai carries telemetryContext; ownership and security rules'),
 'ev_arch': ('pi-evals 的结构：运行器、评测定义与镜像构建', 'pi-evals: the runner, eval definitions and the image build'),
 'ev_suites': ('7 个评测：2 个 host 套件与 5 个文档提升套件', 'Seven evals: two host suites and five documentation-lift suites'),
 'ev_pipeline': ('一次 eval:docs：8 个步骤与 .eval/ 下的产物', 'One eval:docs run: eight steps and the artifacts under .eval/'),
 'ev_plan': ('createTaskPlan：用例 × 运行序号 × 两种变体，交替顺序', 'createTaskPlan: case × run × both variants, in alternating order'),
 'ev_docker': ('Dockerfile 的 5 个阶段与每个任务的 docker run', 'The five Dockerfile stages and the per-task docker run'),
 'ev_sandbox': ('三层防护：只读容器、root 自检、降权到 UID 65532', 'Three guards: a read-only container, root self-checks, a drop to UID 65532'),
 'ev_harness': ('runPiCodingAgent：一个用例的一次运行与两种变体的差别', 'runPiCodingAgent: one run of one case, and how the variants differ'),
 'ev_report': ('报告：结果分类、配对、比较与一个算出来的 report.txt', 'The report: outcomes, pairing, comparison and a computed report.txt'),
 'sch_arch': ('pi-schema 的源文件，以及谁 import 了它', 'pi-schema source files, and who imports it'),
 'sch_compile': ('compile 一次，check / errors / validate 三条查询', 'compile once, then check / errors / validate'),
 'sch_builders': ('构建器返回普通 JSON Schema', 'Builders return plain JSON Schema'),
 'sch_errors': ('错误是 JSON Pointer，报在字段上', 'Errors are JSON Pointers, reported on the field'),
 'sch_drafts': ('草案 2020-12 与 7；format 默认只是注解', 'Drafts 2020-12 and 7; format is an annotation by default'),
 'sch_types': ('Static 从构建器推出类型', 'Static infers a type from the builders'),
 'sch_refs': ('$ref 在 compile 时解析', '$ref is resolved at compile time'),
 'sch_pi': ('它在依赖图的底层', 'It sits at the bottom of the dependency graph'),
 'p4_arch': ('命令、supervisor、服务器、会话 worker', 'The command, the supervisor, the server, a session worker'),
 'p4_cmd': ('p4 的子命令', 'Subcommands of p4'),
 'p4_worker': ('一个会话 worker 的启动顺序', 'Start order of one session worker'),
 'p4_plugins': ('插件只从 @earendil-works/p4/v1 导入', 'Plugins import p4 only through @earendil-works/p4/v1'),
 'p4_paths': ('配置、数据、日志、缓存分开放', 'Config, data, log and cache live apart'),
 'p4_stack': ('依赖 chord 与 durable，不依赖 coding-agent', 'Depends on chord and durable, not on coding-agent'),
 'p4_apps': ('p2 原型，以及 macOS / Windows 包壳', 'The p2 prototype, and the macOS / Windows shells'),
 'p4_trust': ('socket 的信任边界是操作系统用户', 'The socket trust boundary is the OS user'),
 'fw_fork': ('两条运行时并行：CLI 走 agent-core + tui，Roam 走 durable + chord，只共享底层',
             'Two parallel runtimes: the CLI uses agent-core + tui, Roam uses durable + chord, and they share only the base'),
 'fw_cli': ('单进程：pi-tui → agent-core 内存循环 → 模型 / 工具 / MCP / codemode → 本地 JSONL 会话树',
            'One process: pi-tui → agent-core in-memory loop → models / tools / MCP / codemode → a local JSONL session tree'),
 'fw_durable': ('submit / abort → 原子提交 → 可插拔存储 → 调度 → 生成与工具 → park / replay',
                'submit / abort → atomic commit → pluggable storage → scheduler → generation and tools → park / replay'),
 'fw_roam': ('Chord 宿主 + 每会话 Durable worker；插件、角色，以及可选的 Radius',
             'A Chord host plus a Durable worker per session; plugins, roles, and optional Radius'),
 'fw_planes': ('两个阅读平面，以及 CLI 与 Roam 两条运行时',
               'Two reading planes, and the CLI and Roam runtime lines'),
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
assert set(CAPTION) == set(FIGS), set(FIGS) ^ set(CAPTION)

def figure(key, title_pair):
    cap = CAPTION[key]
    return (f'<figure class="diagram" id="fig-{key}"><figcaption><span class="cap">{T(cap)}</span>'
            f'<button class="iconbtn expand" type="button" data-i18n-title="放大查看|Enlarge">{ICON["expand"]}</button></figcaption>'
            f'<div class="diagram-body"><div class="swipe-hint">{T(("← 左右滑动查看，点击放大 →", "← swipe to scroll, tap to enlarge →"))}</div>'
            f'<div class="dg" data-dg="{key}" aria-label="{esc(title_pair[1])} diagram">{FIGS[key].svg()}</div></div></figure>')

def flink(path, ln=None, label=None):
    d, _, b = path.rpartition('/')
    lab = label or f'<span class="dir">{esc(d + "/" if d else "")}</span>{esc(b)}'
    return (f'<a class="f" href="{gh(path, ln)}" target="_blank" rel="noopener"><span>{lab}</span>'
            f'{f"<span class=ln>L{ln}</span>" if ln else ""}</a>')

def files_table(files):
    rows = []
    for path, pat, sym, zh, en in files:
        ln = line_of(path, pat)
        rows.append(f'<tr><td>{flink(path, ln)}</td><td class="sym"><code>{esc(sym)}</code></td><td class="col-role">{T((zh, en))}</td></tr>')
    head = f'<thead><tr><th>{T(("文件", "File"))}</th><th>{T(("符号", "Symbol"))}</th><th class="col-role">{T(("作用", "Role"))}</th></tr></thead>'
    return f'<div class="tbl"><table>{head}<tbody>{"".join(rows)}</tbody></table></div>'

def sec_open(i, sid, layer, title, chip=None):
    chip = chip or LAYER_NAME.get(layer, layer)
    return (f'<section class="sec L-{layer}" id="{sid}" aria-labelledby="h-{sid}">'
            f'<div class="sec-meta"><span class="sec-no">{i:02d}</span><span class="chip L-{layer}">{chip}</span></div>'
            f'<h2 id="h-{sid}">{T(title)}<a class="anchor" href="#{sid}" aria-label="link">#</a></h2>')

def section(i, s, moved_from=None):
    L = s['layer']
    pts = ''.join(f'<li>{T(p)}</li>' for p in s['points'])
    how = ''.join(f'<li>{T(p)}</li>' for p in s['how'])
    mv = (f'<p class="note">{T(("本节沿用第一版的图（原位于总览页），已按 v1.10.0 重新核对。", "This section keeps its first-edition diagram (formerly on the overview page), re-checked against v1.10.0."))}</p>') if moved_from else ''
    return sec_open(i, s['id'], L, s['title']) + f'''
<p class="takeaway"><span class="tl">{T(("一句话结论", "Takeaway"))}</span>{T(s["takeaway"])}</p>{mv}
{figure(s["diagram"], s["title"])}
<div class="grid2"><div class="card"><h3>{ICON["list"]}{T(("要点", "Key points"))}</h3><ul>{pts}</ul></div>
<div class="card"><h3>{ICON["gear"]}{T(("工作原理", "How it works"))}</h3><ol>{how}</ol></div></div>
<div class="files"><h3>{ICON["file"]}{T(("关键文件", "Key files"))} <span style="font-weight:500;letter-spacing:0;text-transform:none">· {REF}</span></h3>{files_table(s["files"])}</div>
</section>'''

# ---------------------------------------------------------------- source scanners (all mechanical)
def pkg_dir(pdir):
    """packages/<name> or, for an app that is not also a package, apps/<name>."""
    pkg = SRC / 'packages' / pdir
    app = SRC / 'apps' / pdir
    if (pkg / 'package.json').exists(): return pkg
    if (app / 'package.json').exists(): return app
    return pkg

def ts_files(pdir, sub='src'):
    root = pkg_dir(pdir)
    out = []
    for dp, dns, fns in os.walk(root / sub):
        dns[:] = [x for x in dns if x not in ('node_modules', 'dist')]
        for f in fns:
            if f.endswith('.ts') and not f.endswith('.d.ts'):
                fp = Path(dp) / f
                out.append((fp.relative_to(SRC).as_posix(), sum(1 for _ in open(fp, errors='ignore'))))
    return out

def largest(pdir, n=10):
    return sorted([x for x in ts_files(pdir) if '.test.' not in x[0]], key=lambda x: -x[1])[:n]

TEST_RE = re.compile(r'^\s*(?:it|test)(?:\.each\([^)]*\))?\(\s*["\'`]', re.M)
def tests_of(pdir):
    root = pkg_dir(pdir)
    out = []
    for dp, dns, fns in os.walk(root):
        dns[:] = [x for x in dns if x not in ('node_modules', 'dist')]
        for f in fns:
            if '.test.' in f and f.endswith(('.ts', '.tsx', '.mjs')) and not f.startswith('vitest.'):  # vitest.test.config.ts is config, not tests
                fp = Path(dp) / f; txt = fp.read_text(errors='ignore')
                out.append((fp.relative_to(SRC).as_posix(), len(TEST_RE.findall(txt))))
    return sorted(out, key=lambda x: (-x[1], x[0]))

EXP_RE = re.compile(r'^export (?:declare )?(?:abstract )?(async function|function|class|const|let|type|interface|enum) ([A-Za-z_$][\w$]*)', re.M)
def exports_of(path):
    txt = read(path)
    out = []
    for m in EXP_RE.finditer(txt):
        out.append((m.group(1).replace('async ', ''), m.group(2), txt.count('\n', 0, m.start()) + 1))
    return out

def changelog(pdir):
    p = pkg_dir(pdir) / 'CHANGELOG.md'
    if not p.exists(): return None
    lines = p.read_text().splitlines()
    try: start = next(i for i, l in enumerate(lines) if l.startswith(f'## [{VERSION}]'))
    except StopIteration: return None
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith('## [')), len(lines))
    secs = {}; cur = None
    for l in lines[start + 1:end]:
        if l.startswith('### '): cur = l[4:].strip(); secs[cur] = []
        elif l.startswith('- ') and cur: secs[cur].append(l[2:].strip())
    date = re.search(r'\d{4}-\d{2}-\d{2}', lines[start])
    rel = p.relative_to(SRC).as_posix()
    return dict(line=start + 1, path=rel, secs=secs, date=date.group(0) if date else '')

def clean_bullet(b, n=210):
    b = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', b)
    b = re.sub(r'\s*\((?:#\d+(?:,\s*)?)+\)', '', b)
    b = re.sub(r'\s*\(\s*(?:#?\d+[ ,]*)+\)', '', b)
    b = b.replace('**', '')
    if len(b) > n: b = b[:n].rsplit(' ', 1)[0] + ' …'
    if b.count('`') % 2: b = b.replace('`', '')
    return b

# ---------------------------------------------------------------- page chrome
DEPTH = {}
def rel(prefix, path):  # path relative to site root
    return prefix + path

def status_dot(st): return f'<span class="sd s-{st}">{T(pkgmeta.STATUS_NAME[st])}</span>'

def pkg_folder(slug):
    return 'apps' if PBY[slug].get('root') == 'apps' else 'packages'

def pkg_tree(p):
    return f'{p["root"]}/{p["dir"]}'

def pkg_href(prefix, slug): return f'{prefix}{CODE}/{pkg_folder(slug)}/{slug}/index.html'

def in_source_plane(active):
    return active in ('code', 'pkg', 'roadmap')

def version_switcher(prefix, active):
    if not in_source_plane(active):
        return ''
    import snapshot
    return snapshot.switcher_html(prefix, 'v' + VERSION)

def topbar(prefix, active, cur_slug=None, toc=True):
    menu = []
    by_slug = {p['slug']: p for p in PK}
    for lid, gname, _blurb, slugs in pkgmeta.ARCH_LINES:
        menu.append(f'<div class="g">{T(gname)}</div>')
        for slug in slugs:
            p = by_slug[slug]
            on = ' on' if p['slug'] == cur_slug else ''
            menu.append(f'<a class="L-{p["layer"]}{on}" href="{pkg_href(prefix, p["slug"])}"><span class="dotL"></span><span class="nm">{p["slug"]}</span>{status_dot(p["status"])}</a>')
    n_pkg = sum(1 for p in PK if p.get('root', 'packages') == 'packages')
    menu.append(f'<a class="all" href="{prefix}{CODE}/index.html#pkgs">{T((f"全部 {n_pkg} 个包 →", f"All {n_pkg} packages →"))}</a>')
    cur = f'<span class="cur">· {cur_slug}</span>' if cur_slug else ''
    nav = lambda key, href, lab: f'<a href="{href}"{" class=on" if active == key else ""}>{T(lab)}</a>'
    if active == 'arch':
        badge, badge_title = T(("架构篇", "Architecture")), 'version-independent architecture'
    elif in_source_plane(active):
        badge, badge_title = REF, f'Pi {REF}'
    elif active == 'blog':
        badge, badge_title = T(("长文版", "Blog")), 'long-form articles'
    else:
        badge, badge_title = T(("首页", "Home")), 'version-independent lobby'
    pkgsw = ''
    if in_source_plane(active):
        pkgsw = f'<details class="pkgsw{" on" if active == "pkg" else ""}"><summary>{T(("包", "Packages"))}{cur}{ICON["down"]}</summary><nav class="pkgmenu" aria-label="Packages">{"".join(menu)}</nav></details>'
    code_on = 'code' if in_source_plane(active) else active
    return f'''<header class="topbar"><div class="wrap">
{f'<button class="iconbtn only-mobile" id="toc-btn" type="button" data-i18n-title="目录|Contents">{ICON["menu"]}</button>' if toc else ''}
<a class="brand" href="{prefix}index.html"><span class="logo"><span>π</span></span><span class="t">{T(SITE)}</span><small class="ver" title="{badge_title}">{badge}</small></a>
{pkgsw}
<nav class="topnav">{nav("hub", prefix + "index.html", ("首页", "Home"))}{nav("arch", prefix + "arch/index.html", ("架构篇", "Architecture"))}{nav("code", prefix + CODE + "/index.html", ("源码篇", "Source"))}{nav("blog", prefix + "blog/index.html", ("长文版", "Blog"))}</nav>
{version_switcher(prefix, active)}
<span class="spacer"></span>
<div class="tools">
<a class="btn sm" href="{prefix}slides.html">{ICON["play"].replace("<svg", "<svg width=14 height=14")}<span class="t2">{T(("演示", "Slides"))}</span></a>
<div class="seg" role="group" aria-label="Language"><button type="button" data-set-lang="zh">中</button><button type="button" data-set-lang="en">EN</button></div>
<button class="btn" id="theme-btn" type="button" aria-pressed="false" data-i18n-title="切换明暗|Toggle theme"><span class="when-light"><span class="zh" lang="zh-CN">深色</span><span class="en" lang="en">Dark</span></span><span class="when-dark"><span class="zh" lang="zh-CN">浅色</span><span class="en" lang="en">Light</span></span></button>
<a class="home-link" rel="noreferrer" href="https://nomad003.github.io/"><span class="zh" lang="zh-CN">Nomad 主页</span><span class="en" lang="en">Nomad</span></a>
<a class="btn primary gh" href="{GH}/tree/{REF}" target="_blank" rel="noopener" data-i18n-title="GitHub 源码（{REF}）|Source on GitHub ({REF})">GitHub</a>
</div></div><div class="progress"></div></header>'''

def crumbs(prefix, items):
    out = [f'<a href="{prefix}index.html">{T(SITE)}</a>']
    for href, lab in items[:-1]:
        out.append(f'<span class="sep">/</span><a href="{href}">{T(lab)}</a>')
    out.append(f'<span class="sep">/</span><span class="here">{T(items[-1][1])}</span>')
    return f'<nav class="crumbs" aria-label="Breadcrumb">{"".join(out)}</nav>'

def footer():
    return (f'<footer class="foot"><span>{T((f"{SITE[0]} · {SUBTITLE[0]}：内容依据 earendil-works/pi 发布标签 `{REF}`（`{SHORT}`，{COMMIT_DATE[:10]}）生成，所有源码链接指向该标签。", f"{SITE[1]} · {SUBTITLE[1]}: generated from the earendil-works/pi release tag `{REF}` (`{SHORT}`, {COMMIT_DATE[:10]}); every source link points at that tag."))}</span>'
            f'<span>{T(("离线可用 · 无 CDN 依赖", "Works offline · no CDN"))}</span></footer>')

LIVE = 'https://pi-analysis-apv.pages.dev/'
def HEAD(prefix, title_pair, css, extra='', desc=None, path=''):
    d = desc or f'{SITE[1]} — a source-grounded architecture walkthrough of earendil-works/pi, analysis of Pi {REF} (tag {REF}, {SHORT}).'
    canon = LIVE if path in ('', 'index.html') else LIVE + path
    return f'''<!doctype html>
<html lang="zh-CN" data-theme="light" data-lang="zh"{extra}><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{esc(title_pair[0])}</title>
<meta name="description" content="{esc(d)}">
<link rel="canonical" href="{canon}">
<meta name="pi-version" content="{VERSION}"><meta name="pi-ref" content="{REF} {SHA}">
<meta property="og:title" content="{esc(title_pair[1])}"><meta property="og:description" content="{esc(d)}">
<meta property="og:url" content="{canon}">
<meta name="color-scheme" content="light dark">
<meta name="theme-color" content="#F7F6F3">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='8' fill='%235b63d3'/%3E%3Ctext x='16' y='23' font-size='18' text-anchor='middle' fill='%23ffffff' font-family='serif'%3E%CF%80%3C/text%3E%3C/svg%3E">
<script>
(function () {{
  try {{
    var q = new URLSearchParams(location.search).get("theme");
    var s = localStorage.getItem("theme") || localStorage.getItem("pi-theme");
    var dark = window.matchMedia("(prefers-color-scheme: dark)").matches;
    var t = q === "light" || q === "dark" ? q : (s === "light" || s === "dark" ? s : (document.documentElement.dataset.defaultTheme || (dark ? "dark" : "light")));
    var el = document.documentElement;
    el.setAttribute("data-theme", t);
    el.style.colorScheme = t;
    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute("content", t === "dark" ? "#101012" : "#F7F6F3");
  }} catch (e) {{}}
}})();
</script>
<script src="{prefix}assets/prefs.js"></script>
<link rel="stylesheet" href="{prefix}assets/base.css">{''.join(f'<link rel="stylesheet" href="{prefix}assets/{c}">' for c in css)}
</head>'''

def page(relpath, title_pair, body_html, active, toc_html=None, cur_slug=None, hero='', body_attrs='', extra_css=(), desc=None, rewrite_prefix=True):
    depth = relpath.count('/')
    prefix = '../' * depth
    if rewrite_prefix:
        code_root = prefix + CODE + '/'
        body_html = body_html.replace('{P}', prefix).replace('{C}', code_root)
        hero = hero.replace('{P}', prefix).replace('{C}', code_root)
        toc_html = (toc_html or '').replace('{P}', prefix).replace('{C}', code_root)
    out = HEAD(prefix, title_pair, ['site.css', 'dg.css', *extra_css], desc=desc, path=relpath) + f'''
<body data-title-zh="{esc(title_pair[0])}" data-title-en="{esc(title_pair[1])}"{body_attrs}>
{topbar(prefix, active, cur_slug, toc=bool(toc_html))}
{hero}
<div class="wrap layout{'' if toc_html else ' layout-cover'}">{f'<aside class="toc" aria-label="Contents">{toc_html}</aside>' if toc_html else ''}
<main id="main">{DEFS}{body_html}
{footer()}</main></div>
<script src="{prefix}assets/dg.js"></script><script src="{prefix}assets/site.js"></script>
</body></html>'''
    out = out.replace('&lt;grad&gt;', '<span class="grad">').replace('&lt;/grad&gt;', '</span>').replace('&lt;br&gt;', '<br>')
    dst = OUT / relpath; dst.parent.mkdir(parents=True, exist_ok=True); dst.write_text(out)
    PAGES.append(relpath)
PAGES = []

def toc_build(groups, foot_links):
    out = []
    for gname, items in groups:
        out.append(f'<div class="toc-g">{T(gname)}</div>')
        for i, sid, title, layer in items:
            out.append(f'<a href="#{sid}" class="L-{layer}"><span class="no">{i:02d}</span><span>{T(title)}</span><span class="dot"></span></a>')
    out.append('<div class="toc-foot">' + ''.join(foot_links) + '</div>')
    return ''.join(out)

def pkg_chip(prefix, slug):
    p = PBY[slug]
    return f'<a class="chip L-{p["layer"]}" href="{pkg_href(prefix, slug)}">{slug}</a>'

def facts_row(p):
    st = STATS_BY.get(p['dir'], {})
    tests = tests_of(p['dir'])
    F = [(p['version'], ('版本', 'version')), (fmt(st.get('src_files', 0)), ('源文件', 'src files')), (fmt(st.get('src_loc', 0)), ('源码行', 'src LOC')),
         (str(len(tests)), ('测试文件', 'test files')), (fmt(sum(c for _, c in tests)), ('测试用例', 'test cases')), (str(len(p['exports']) or (0 if p['private'] else 1)), ('导出路径', 'export paths'))]  # a private package without exports has none
    return '<div class="facts">' + ''.join(f'<div class="fact"><div class="n">{n}</div><div class="k">{T(k)}</div></div>' for n, k in F) + '</div>'

def deps_row(prefix, p):
    parts = []
    parts.append(f'<span><b>{T(("依赖", "Depends on"))}</b></span>' + (''.join(pkg_chip(prefix, s) for s in p['dep_slugs']) or f'<span>{T(("无内部依赖", "no internal deps"))}</span>'))
    parts.append(f'<span style="margin-left:10px"><b>{T(("被依赖", "Used by"))}</b></span>' + (''.join(pkg_chip(prefix, s) for s in p['dependents']) or '<span>—</span>'))
    if p['dev_slugs']: parts.append(f'<span style="margin-left:10px"><b>dev</b></span>' + ''.join(pkg_chip(prefix, s) for s in p['dev_slugs']))
    return '<div class="deps">' + ''.join(parts) + '</div>'

def layer_banner(p):
    lid, href, concept = pkgmeta.ARCH_CONCEPT[p['slug']]
    line = pkgmeta.LINE_BY_ID[lid][0]
    extra = ''
    if p['slug'] == 'p4':
        extra = T((" · v1.11.0 起改名为 apps/roam / Pi Roam", " · renamed to apps/roam / Pi Roam in v1.11.0"))
    return (f'<p class="layer-banner">{T(("所属层：", "Layer: "))}{T(line)}{extra}'
            f' · {T(("对应架构专题", "Architecture topic"))} '
            f'<a href="{{P}}{href}">《{T(concept)}》</a></p>')

def pkg_hero(p, lead=None):
    prefix = '{P}'
    return f'''<section class="phero L-{p["layer"]}"><div class="wrap">
{crumbs(prefix, [(prefix + CODE + "/index.html#pkgs", ("源码篇", "Source")), (None, (p["slug"], p["slug"]))])}
{layer_banner(p)}
<div style="display:flex;gap:10px;align-items:center;flex-wrap:wrap"><span class="chip L-{p["layer"]}">{LAYER_NAME.get(p["layer"], p["layer"])}</span>{status_dot(p["status"])}<a class="chip L-infra" href="{gh(pkg_tree(p))}" target="_blank" rel="noopener">{pkg_tree(p)} · {REF}</a></div>
<h1>{p["slug"]}<span class="npm">{p["npm"]}{" · private" if p["private"] else ""}</span></h1>
<p class="lead">{T(lead or (p["desc"][0] + "。", p["desc"][1] + "."))}</p>
<div class="cta blog-cta"><a class="btn sm" href="{prefix}blog/{p["slug"]}/index.html">{T(("长文版", "Blog"))}</a></div>
{facts_row(p)}{deps_row(prefix, p)}
</div></section>'''

def checklist(done_keys, half_keys=()):
    out = []
    for k, name, d in pkgmeta.TEMPLATE:
        cls = 'ok' if k in done_keys else 'half' if k in half_keys else ''
        out.append(f'<li class="{cls}"><b>{T(name)}</b>{T(d)}</li>')
    return f'<ul class="checklist">{"".join(out)}</ul>'

def tests_table(p, n=None):
    t = tests_of(p['dir'])
    rows = t if n is None else t[:n]
    trs = ''.join(f'<tr><td>{flink(path)}</td><td class="num">{c}</td></tr>' for path, c in rows)
    more = f'<p class="note">{T((f"另有 {len(t) - len(rows)} 个测试文件未列出（共 {len(t)} 个，{sum(c for _, c in t)} 个用例）。", f"{len(t) - len(rows)} more test files not listed ({len(t)} files, {sum(c for _, c in t)} cases in total)."))}</p>' if len(rows) < len(t) else ''
    return (f'<div class="tbl"><table><thead><tr><th>{T(("测试文件", "Test file"))}</th><th class="num">{T(("用例", "cases"))}</th></tr></thead><tbody>{trs}</tbody></table></div>{more}'
            f'<p class="note">{T(("用例数 = 源码中 `it(` / `test(` 的出现次数（静态统计，不运行测试）。", "Cases = occurrences of `it(` / `test(` in the source (static count; tests were not run)."))}</p>')

def largest_table(p, n=10):
    trs = ''.join(f'<tr><td>{flink(path)}</td><td class="num">{fmt(c)}</td></tr>' for path, c in largest(p['dir'], n))
    return f'<div class="tbl"><table><thead><tr><th>{T(("源文件（按行数）", "Source file (by lines)"))}</th><th class="num">{T(("行", "lines"))}</th></tr></thead><tbody>{trs}</tbody></table></div>'

def exports_paths_table(p, notes=None):
    pj = f'{p.get("root", "packages")}/{p["dir"]}/package.json'
    j = json.loads(read(pj))
    ex = j.get('exports') or {}
    ln = line_of(pj, r'"exports"') if ex else None
    rows = []
    for k, v in ex.items():
        if k == './package.json': continue
        tgt = v.get('import') if isinstance(v, dict) else v
        note = (notes or {}).get(k)
        rows.append(f'<tr><td><code>{esc(p["npm"] + k[1:])}</code></td><td class="sym"><code>{esc(str(tgt))}</code></td><td class="col-role">{T(note) if note else ""}</td></tr>')
    if not rows: return f'<p class="note">{T(("package.json 没有 exports 字段（使用 main / types）。", "package.json has no exports map (uses main / types)."))}</p>'
    return (f'<div class="tbl"><table><thead><tr><th>{T(("导入路径", "Import path"))}</th><th>{T(("目标", "Target"))}</th><th class="col-role">{T(("说明", "Notes"))}</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>'
            f'<p class="note">{flink(pj, ln, "package.json · exports")}</p>')
# ---------------------------------------------------------------- package pages
GROUP_TOC = {'arch': ('架构', 'Architecture'), 'flows': ('关键流程', 'Key flows'), 'types': ('数据类型', 'Data types'), 'ref': ('参考', 'Reference'), 'v1': ('第一版章节', 'First-edition sections')}

def api_section_agent(i, p):
    files = ['index.ts', 'agent.ts', 'agent-loop.ts', 'proxy.ts', 'stream-fn.ts', 'types.ts']
    rows = []
    idx = read('packages/agent/src/index.ts')
    for f in files[1:]:
        path = 'packages/agent/src/' + f
        ex = exports_of(path)
        if f == 'stream-fn.ts': ex = [e for e in ex if e[1] in idx]
        vals = [e for e in ex if e[0] not in ('type', 'interface')]
        types = [e for e in ex if e[0] in ('type', 'interface')]
        link = lambda e: f'<a href="{gh(path, e[2])}" target="_blank" rel="noopener"><code>{esc(e[1])}</code></a>'
        rows.append(f'<tr><td>{flink(path)}</td><td>{" ".join(link(e) for e in vals) or "—"}</td><td class="col-role">{" ".join(link(e) for e in types) or "—"}</td></tr>')
    nv = sum(1 for f in files[1:] for e in exports_of('packages/agent/src/' + f) if e[0] not in ('type', 'interface'))
    return sec_open(i, 'api', 'agent', ('公共 API', 'Public API')) + f'''
<p class="takeaway"><span class="tl">{T(("一句话结论", "Takeaway"))}</span>{T(("只有一个导入路径 `@earendil-works/pi-agent-core`。日常只需要 `Agent`；需要自己管理状态时直接用 `agentLoop()` / `runAgentLoop()`；`runToolCall()` 让宿主在循环之外复用同一套工具管道。", "There is a single import path, `@earendil-works/pi-agent-core`. Day to day you only need `Agent`; manage state yourself with `agentLoop()` / `runAgentLoop()`; `runToolCall()` lets a host reuse the same tool pipeline outside the loop."))}</p>
<div class="tbl"><table><thead><tr><th>{T(("文件", "File"))}</th><th>{T(("值导出", "Value exports"))}</th><th class="col-role">{T(("类型导出", "Type exports"))}</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>
<p class="note">{T(("由构建脚本扫描 `export` 声明生成，每个符号都链接到 v1.10.0 中的定义行。`getDefaultStreamFn` 未从 index.ts 导出。", "Generated by scanning `export` declarations at build time; each symbol links to its definition at v1.10.0. `getDefaultStreamFn` is not re-exported from index.ts."))}</p>
</section>'''

AI_EXPORT_NOTES = {
 '.': ('核心：类型、`Type`、`createModels`、`createProvider`、事件流、工具函数', 'core: types, `Type`, `createModels`, `createProvider`, event streams, helpers'),
 './models': ('只有 Models 运行时', 'Models runtime only'),
 './session-resources': ('会话级资源', 'session-scoped resources'),
 './compat': ('旧全局 API（已弃用）', 'old global API (deprecated)'),
 './providers/*': ('每个 provider 一个文件；`all` = 全部', 'one file per provider; `all` = everything'),
 './api/*': ('直接使用某个 API 实现（立即加载 SDK）', 'one API implementation directly (eager SDK)'),
 './utils/*': ('event-stream、validation、overflow 等', 'event-stream, validation, overflow …'),
 './oauth': ('OAuth 登录辅助', 'OAuth login helpers'),
 './bedrock-provider': ('Amazon Bedrock（单独入口，依赖 AWS SDK）', 'Amazon Bedrock (separate entry, AWS SDK)'),
 './bun-oauth': ('Bun 运行时的 OAuth 辅助', 'OAuth helpers for Bun'),
 './lazy-bedrock-provider': ('Bedrock 的懒加载入口', 'lazy Bedrock entry'),
 './lazy-oauth': ('OAuth 的懒加载入口', 'lazy OAuth entry'),
}
def api_section_ai(i, p):
    idx = read('packages/ai/src/index.ts')
    n_lines = len([l for l in idx.splitlines() if l.startswith('export')])
    key = ['createModels', 'createProvider', 'calculateCost', 'Type', 'validateToolArguments', 'isContextOverflow', 'AssistantMessageEventStream', 'createAssistantMessageEventStream', 'normalizeContext', 'getSupportedThinkingLevels', 'clampThinkingLevel']
    present = [k for k in key if re.search(rf'\b{k}\b', idx)]
    return sec_open(i, 'api', 'ai', ('公共 API', 'Public API')) + f'''
<p class="takeaway"><span class="tl">{T(("一句话结论", "Takeaway"))}</span>{T((f"{len(p['exports'])} 个导出路径。根入口 `src/index.ts` 有 {n_lines} 条 export 语句；其中最常用的是 " + "、".join(f"`{k}`" for k in present[:8]) + "。", f"{len(p['exports'])} export paths. The root entry `src/index.ts` has {n_lines} export statements; the most used are " + ", ".join(f"`{k}`" for k in present[:8]) + "."))}</p>
{exports_paths_table(p, AI_EXPORT_NOTES)}
</section>'''

def index_exports_table(index_path, base):
    """Group the named re-exports in an index.ts by source module (value vs type)."""
    src = read(index_path)
    mods = {}
    for m in re.finditer(r'export\s+(type\s+)?\{([^}]*)\}\s*from\s*"([^"]+)"', src):
        alltype, names, mod = m.group(1), m.group(2), m.group(3)
        d = mods.setdefault(mod, ([], []))
        for n in names.split(','):
            n = n.strip()
            if not n or n.startswith('//'): continue
            n = re.sub(r'\s*//.*', '', n)
            is_t = bool(alltype) or n.startswith('type ')
            n = n.replace('type ', '').split(' as ')[-1].strip()
            (d[1] if is_t else d[0]).append(n)
    for m in re.finditer(r'export \* from "([^"]+)"', src):
        mods.setdefault(m.group(1), (['*'], []))
    rows = []
    def cell(xs, cap=14):
        if not xs: return '—'
        show = ' '.join(f'<code>{esc(x)}</code>' for x in xs[:cap])
        return show + (f' <span class="note">+{len(xs) - cap}</span>' if len(xs) > cap else '')
    for mod, (v, t) in mods.items():
        if mod.startswith('.'):
            path = base + mod[2:]
            first = f'{flink(path)}'
        else:
            first = f'<code>{esc(mod)}</code>'
        rows.append(f'<tr><td>{first}</td><td>{cell(v)}</td><td class="col-role">{cell(t, 10)}</td></tr>')
    nv = sum(len(v) for v, _ in mods.values()); nt = sum(len(t) for _, t in mods.values())
    tbl = (f'<details class="cl-pkg"><summary><b>{T((f"展开全部 {len(mods)} 个来源模块", f"Show all {len(mods)} source modules"))}</b><span class="cnt"><span>{nv} values</span><span>{nt} types</span></span></summary><div class="body"><div class="tbl"><table><thead><tr><th>{T(("来源模块", "Source module"))}</th><th>{T(("值导出", "Value exports"))}</th><th class="col-role">{T(("类型导出", "Type exports"))}</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div></div></details>')
    return tbl, len(mods), nv, nt

def key_exports_table(index_path, base, picks):
    """picks: [(module, [names], (zh, en))] — verified against the index.ts re-exports."""
    src = read(index_path); rows = []
    for mod, names, note in picks:
        for n in names: assert re.search(r'\b' + re.escape(n) + r'\b', src), (index_path, n)
        path = base + mod
        links = ' '.join(f'<a href="{gh(path, line_of(path, rf"^export (?:declare )?(?:abstract )?(?:async )?(?:function|class|const|interface|type) {n}\b"))}" target="_blank" rel="noopener"><code>{esc(n)}</code></a>' for n in names)
        rows.append(f'<tr><td>{flink(path)}</td><td>{links}</td><td class="col-role">{T(note)}</td></tr>')
    return f'<div class="tbl"><table><thead><tr><th>{T(("模块", "Module"))}</th><th>{T(("常用导出", "Key exports"))}</th><th class="col-role">{T(("用途", "Use"))}</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>'

CA_KEY = [('core/sdk.ts', ['createAgentSession'], ('一次性建好会话', 'build a session in one call')),
          ('core/agent-session-runtime.ts', ['AgentSessionRuntime', 'createAgentSessionRuntime'], ('可替换会话的宿主', 'the host that swaps sessions')),
          ('core/agent-session.ts', ['AgentSession'], ('一次会话', 'one session')),
          ('core/session-manager.ts', ['SessionManager'], ('JSONL 会话树', 'the JSONL session tree')),
          ('core/settings-manager.ts', ['SettingsManager'], ('两层设置', 'two-layer settings')),
          ('core/resource-loader.ts', ['DefaultResourceLoader'], ('扩展 · 技能 · 提示 · 主题', 'extensions · skills · prompts · themes')),
          ('core/tools/index.ts', ['createCodingTools', 'createReadOnlyTools'], ('内置工具', 'built-in tools')),
          ('modes/interactive/interactive-mode.ts', ['InteractiveMode'], ('交互界面', 'the interactive UI')),
          ('modes/rpc/rpc-client.ts', ['RpcClient'], ('RPC 客户端', 'RPC client'))]
TUI_KEY = [('tui.ts', ['Container', 'CURSOR_MARKER'], ('组件模型', 'component model')),
           ('tui-main-screen.ts', ['TuiMainScreen'], ('regular 屏幕', 'regular screen')),
           ('tui-alt-screen.ts', ['TuiAltScreen'], ('fullscreen 屏幕', 'fullscreen screen')),
           ('terminal.ts', ['ProcessTerminal'], ('真实终端', 'the real terminal')),
           ('components/editor.ts', ['Editor'], ('多行编辑器', 'multi-line editor')),
           ('autocomplete.ts', ['CombinedAutocompleteProvider'], ('/ · @ · 路径补全', '/ · @ · path completion')),
           ('keys.ts', ['matchesKey', 'parseKey'], ('按键识别', 'key recognition')),
           ('keybindings.ts', ['KeybindingsManager', 'getKeybindings'], ('键位', 'bindings')),
           ('utils.ts', ['visibleWidth', 'truncateToWidth'], ('宽度工具', 'width helpers'))]

CA_EXPORT_NOTES = {
 '.': ('SDK：createAgentSession、AgentSessionRuntime、SessionManager、工具、扩展类型、主题与组件', 'SDK: createAgentSession, AgentSessionRuntime, SessionManager, tools, extension types, theme and components'),
 './rpc-entry': ('以 RPC 模式启动（等同 pi --mode rpc）', 'start in RPC mode (same as pi --mode rpc)'),
 './client': ('源码入口：客户端（仓库内使用）', 'source entry: client (used inside the repo)'),
 './experimental/plugin': ('源码入口：实验性插件 API', 'source entry: experimental plugin API'),
}
def api_section_ca(i, p):
    j = json.loads(read('packages/coding-agent/package.json'))
    ln = line_of('packages/coding-agent/package.json', r'"exports"')
    rows = []
    for k, v in j['exports'].items():
        if k == './package.json': continue
        tgt = v.get('import') or v.get('source') if isinstance(v, dict) else v
        rows.append(f'<tr><td><code>{esc(p["npm"] + k[1:])}</code></td><td class="sym"><code>{esc(str(tgt))}</code></td><td class="col-role">{T(CA_EXPORT_NOTES.get(k, ("", "")))}</td></tr>')
    bins = ' '.join(f'`{k}` → `{v}`' for k, v in j.get('bin', {}).items())
    tbl, nm, nv, nt = index_exports_table('packages/coding-agent/src/index.ts', 'packages/coding-agent/src/')
    return sec_open(i, 'api', 'coding', ('公共 API', 'Public API')) + f'''
<p class="takeaway"><span class="tl">{T(("一句话结论", "Takeaway"))}</span>{T((f"一个命令（{bins}）加 {len(rows)} 个导入路径。SDK 根入口从 {nm} 个模块重新导出 {nv} 个值和 {nt} 个类型；最常用的是 `createAgentSession`、`createAgentSessionRuntime`、`SessionManager`、`SettingsManager`、`createCodingTools` 和扩展类型。", f"One command ({bins}) plus {len(rows)} import paths. The SDK root re-exports {nv} values and {nt} types from {nm} modules; the most used are `createAgentSession`, `createAgentSessionRuntime`, `SessionManager`, `SettingsManager`, `createCodingTools` and the extension types."))}</p>
<div class="tbl"><table><thead><tr><th>{T(("导入路径", "Import path"))}</th><th>{T(("目标", "Target"))}</th><th class="col-role">{T(("说明", "Notes"))}</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>
<p class="note">{flink("packages/coding-agent/package.json", ln, "package.json · exports")}</p>
<h3 class="subh">{T(("常用导出", "Key exports"))}</h3>{key_exports_table("packages/coding-agent/src/index.ts", "packages/coding-agent/src/", CA_KEY)}
<h3 class="subh">{T(("根入口 index.ts 的全部导出（按来源模块）", "Every root index.ts export, by source module"))}</h3>{tbl}
<p class="note">{T(("由构建脚本解析 `export { … } from` 语句生成；每个模块最多列出 14 个值、10 个类型。", "Generated by parsing the `export { … } from` statements at build time; at most 14 values and 10 types are listed per module."))}</p>
</section>'''

def api_section_tui(i, p):
    tbl, nm, nv, nt = index_exports_table('packages/tui/src/index.ts', 'packages/tui/src/')
    return sec_open(i, 'api', 'tui', ('公共 API', 'Public API')) + f'''
<p class="takeaway"><span class="tl">{T(("一句话结论", "Takeaway"))}</span>{T((f"package.json 没有 exports 字段，只有一个入口 `dist/index.js`。`src/index.ts` 从 {nm} 个模块重新导出 {nv} 个值和 {nt} 个类型：组件、TUI 与两种屏幕、终端、按键与键位、编辑器接口、宽度工具和图片。", f"package.json has no exports map — one entry, `dist/index.js`. `src/index.ts` re-exports {nv} values and {nt} types from {nm} modules: components, the TUI and both screens, the terminal, keys and bindings, the editor interface, width helpers and images."))}</p>
<h3 class="subh">{T(("常用导出", "Key exports"))}</h3>{key_exports_table("packages/tui/src/index.ts", "packages/tui/src/", TUI_KEY)}
<h3 class="subh">{T(("index.ts 的全部导出（按来源模块）", "Every index.ts export, by source module"))}</h3>{tbl}
<p class="note">{T(("由构建脚本解析 `export { … } from` 语句生成。", "Generated by parsing the `export { … } from` statements at build time."))}</p>
</section>'''

MCP_KEY = [('client.ts', ['McpClient'], ('一个服务器连接：握手、请求、分页', 'one server connection: handshake, requests, paging')),
           ('transports/stdio.ts', ['StdioTransport'], ('本地子进程', 'a local child process')),
           ('transports/streamable-http.ts', ['StreamableHttpTransport', 'McpAuthRequiredError'], ('远程 HTTP + SSE', 'remote HTTP + SSE')),
           ('transports/transport.ts', ['McpTransport'], ('自定义传输', 'custom transports')),
           ('protocol/content.ts', ['toLlmContent'], ('结果 → 模型内容', 'results → model content')),
           ('protocol/types.ts', ['LATEST_PROTOCOL_VERSION', 'SUPPORTED_PROTOCOL_VERSIONS'], ('协议版本', 'protocol versions')),
           ('protocol/jsonrpc.ts', ['McpError'], ('JSON-RPC 错误', 'JSON-RPC errors'))]
MCP_OAUTH_KEY = [('flow.ts', ['authorizeMcp'], ('完整的授权流程', 'the full authorization flow')),
                 ('provider.ts', ['McpOAuthProvider'], ('凭据与状态', 'credentials and state')),
                 ('callback.ts', ['OAuthCallbackServer'], ('本地回调服务器', 'local callback server')),
                 ('discovery.ts', ['discoverOAuthServerInfo'], ('元数据发现', 'metadata discovery'))]
CM_KEY = [('runtime/host.ts', ['CodemodeSandbox'], ('沙箱：execute(code)', 'the sandbox: execute(code)')),
          ('types.ts', ['CodemodeTool', 'CodemodeResult'], ('工具与结果', 'tools and results')),
          ('declarations.ts', ['renderDeclarations', 'renderToolSignature', 'schemaToType'], ('给模型的 TypeScript', 'TypeScript for the model')),
          ('source.ts', ['parseCodemodeSource', 'CODEMODE_SOURCE_GRAMMAR'], ('@options 与 Lark 语法', '@options and the Lark grammar')),
          ('names.ts', ['toCodemodeIdentifier'], ('工具名 → 标识符', 'tool name → identifier')),
          ('runtime/prelude-source.ts', ['MAX_OUTPUT_CHARS', 'MAX_STORE_VALUE_CHARS'], ('脚本限额', 'script limits'))]
MCP_EXPORT_NOTES = {'.': ('客户端、传输、协议类型、内容转换与错误', 'client, transports, protocol types, content conversion and errors'),
                    './config-schema': ('MCP 配置的 schema', 'the schema for MCP config'),
                    './oauth': ('OAuth：发现、注册、授权流程、回调服务器与 provider', 'OAuth: discovery, registration, the flow, callback server and provider'),
                    './testing': ('测试用：内存传输对', 'for tests: an in-memory transport pair')}
CM_EXPORT_NOTES = {'.': ('沙箱、类型、声明渲染、源码解析与限额', 'the sandbox, types, declaration rendering, source parsing and limits'),
                   './declarations': ('只有声明渲染，不加载 wasm', 'declaration rendering only, no wasm'),
                   './names': ('工具名变成合法标识符', 'tool names as legal identifiers'),
                   './discovery': ('按名字找到工具', 'find a tool by name'),
                   './source': ('只有源码解析与语法', 'source parsing and grammar only'),
                   './portable': ('可移植的再导出', 'the portable re-exports'),
                   './cloudflare': ('Cloudflare 上的运行时', 'the Cloudflare runtime'),
                   './worker': ('worker 入口，供打包时单独引用', 'the worker entry, referenced separately when bundling')}
def _exports_rows(dir_, p, notes):
    j = json.loads(read(f'packages/{dir_}/package.json'))
    rows = []
    for k, v in j['exports'].items():
        tgt = (v.get('import') or v.get('source')) if isinstance(v, dict) else v
        rows.append(f'<tr><td><code>{esc(p["npm"] + k[1:])}</code></td><td class="sym"><code>{esc(str(tgt))}</code></td><td class="col-role">{T(notes.get(k, ("", "")))}</td></tr>')
    tbl = f'<div class="tbl"><table><thead><tr><th>{T(("导入路径", "Import path"))}</th><th>{T(("目标", "Target"))}</th><th class="col-role">{T(("说明", "Notes"))}</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>'
    return rows, tbl + f'<p class="note">{flink(f"packages/{dir_}/package.json", line_of(f"packages/{dir_}/package.json", r"\"exports\""), "package.json · exports")}</p>'

def api_section_mcp(i, p):
    rows, etbl = _exports_rows('mcp', p, MCP_EXPORT_NOTES)
    tbl, nm, nv, nt = index_exports_table('packages/mcp/src/index.ts', 'packages/mcp/src/')
    return sec_open(i, 'api', p['layer'], ('公共 API', 'Public API')) + f'''
<p class="takeaway"><span class="tl">{T(("一句话结论", "Takeaway"))}</span>{T((f"{len(rows)} 个导入路径。根入口从 {nm} 个模块重新导出 {nv} 个值和 {nt} 个类型：`McpClient`、两种传输、协议类型、`toLlmContent` 与错误类；OAuth 在 `./oauth`，内存传输在 `./testing`。", f"{len(rows)} import paths. The root re-exports {nv} values and {nt} types from {nm} modules: `McpClient`, the two transports, protocol types, `toLlmContent` and the error classes; OAuth lives in `./oauth` and the in-memory transport in `./testing`."))}</p>
{etbl}
<h3 class="subh">{T(("常用导出", "Key exports"))}</h3>{key_exports_table("packages/mcp/src/index.ts", "packages/mcp/src/", MCP_KEY)}
<h3 class="subh">{T(("./oauth 的常用导出", "Key ./oauth exports"))}</h3>{key_exports_table("packages/mcp/src/oauth/index.ts", "packages/mcp/src/oauth/", MCP_OAUTH_KEY)}
<h3 class="subh">{T(("根入口 index.ts 的全部导出（按来源模块）", "Every root index.ts export, by source module"))}</h3>{tbl}
<p class="note">{T(("由构建脚本解析 `export { … } from` 语句生成。", "Generated by parsing the `export { … } from` statements at build time."))}</p>
</section>'''

def api_section_cm(i, p):
    rows, etbl = _exports_rows('codemode', p, CM_EXPORT_NOTES)
    tbl, nm, nv, nt = index_exports_table('packages/codemode/src/index.ts', 'packages/codemode/src/')
    return sec_open(i, 'api', p['layer'], ('公共 API', 'Public API')) + f'''
<p class="takeaway"><span class="tl">{T(("一句话结论", "Takeaway"))}</span>{T((f"{len(rows)} 个导入路径。根入口从 {nm} 个模块重新导出 {nv} 个值和 {nt} 个类型；核心只有一个类 `CodemodeSandbox`，其余是声明渲染、源码解析、限额常量和类型。", f"{len(rows)} import paths. The root re-exports {nv} values and {nt} types from {nm} modules; the core is a single class, `CodemodeSandbox`, and the rest is declaration rendering, source parsing, limit constants and types."))}</p>
{etbl}
<h3 class="subh">{T(("常用导出", "Key exports"))}</h3>{key_exports_table("packages/codemode/src/index.ts", "packages/codemode/src/", CM_KEY)}
<h3 class="subh">{T(("index.ts 的全部导出（按来源模块）", "Every index.ts export, by source module"))}</h3>{tbl}
<p class="note">{T(("由构建脚本解析 `export { … } from` 语句生成。", "Generated by parsing the `export { … } from` statements at build time."))}</p>
</section>'''

CHORD_KEY = [('host/host.ts', ['createHost'], ('创建一个宿主', 'create a host')),
             ('host/facet.ts', ['defineFacet'], ('声明一个 facet', 'declare a facet')),
             ('contracts/declare.ts', ['local'], ('声明本地对象契约', 'declare a local object contract')),
             ('documents/definition.ts', ['defineDocument'], ('对象拥有的 JSON 文档', 'JSON a object owns')),
             ('link/link.ts', ['memoryLinkPair'], ('同进程的一对链接', 'an in-process link pair')),
             ('node/plugins/plugins.ts', ['createPlugins'], ('发现、构建、rollout', 'discover, build, roll out'))]
DUR_KEY = [('session/session.ts', ['createSession'], ('在 Storage 之上打开会话', 'open a session over a Storage')),
           ('harness/harness.ts', ['Harness'], ('带模型、工具与扩展的会话', 'a session with model, tools and extensions')),
           ('tasks.ts', ['defineTask'], ('可恢复的分阶段任务', 'resumable, phased tasks')),
           ('documents.ts', ['defineDoc', 'defineDocFamily'], ('持久化文档', 'durable documents')),
           ('harness/define.ts', ['defineTool', 'defineExtension'], ('工具与扩展', 'tools and extensions')),
           ('harness/inbox.ts', ['InboxDoc'], ('收件箱文档', 'the inbox document')),
           ('storage/memory.ts', ['MemoryStorage'], ('内存存储', 'in-memory storage'))]
ENV_KEY = [('ssh.ts', ['connectSsh'], ('探测、部署并连接', 'detect, deploy and connect')),
           ('ssh.ts', ['scanHostKey', 'acceptHostKey'], ('主机密钥信任', 'host-key trust')),
           ('ssh.ts', ['detectPlatform', 'deployDaemon', 'packagedDaemon'], ('平台探测与守护进程部署', 'platform detection and daemon deployment')),
           ('connection.ts', ['Connection'], ('分帧请求 / 回复连接', 'the framed request / reply connection')),
           ('remote-env.ts', ['RemoteExecutionEnv'], ('远端的 ExecutionEnv', 'an ExecutionEnv on the remote host')),
           ('watch.ts', ['RemoteWatcher'], ('远端文件监视', 'remote file watching'))]
CHORD_EXPORT_NOTES = {'.': ('契约、宿主、文档、链接、store（v2 根入口）', 'contracts, hosts, documents, links, the store (the v2 root)'),
                      './context': ('取消、telemetry span、调用范围的值', 'cancellation, the telemetry span, call-scoped values'),
                      './delta': ('JSON 草稿与增量', 'JSON drafts and deltas'),
                      './plugins': ('发现、esbuild 构建、rollout', 'discovery, the esbuild build, rollout'),
                      './plugins/runtime': ('只加载已构建的插件（worker 用）', 'load already-built plugins (what a worker uses)'),
                      './workers': ('按地址 fork worker', 'fork a worker per address'),
                      './http': ('HTTP 路由与 WebSocket 链接', 'HTTP routes and the WebSocket link'),
                      './package.json': ('包元数据', 'package metadata')}
DUR_EXPORT_NOTES = {'.': ('会话、Harness、任务、文档、扩展与类型', 'sessions, the Harness, tasks, documents, extensions and types'),
                    './env': ('ExecutionEnv 接口（env 包实现它）', 'the ExecutionEnv interface (implemented by env)'),
                    './env/node': ('本机 Node 实现', 'the local Node implementation'),
                    './tools': ('内置工具', 'built-in tools'),
                    './storage/memory': ('内存存储', 'in-memory storage'),
                    './storage/jsonl': ('JSONL 存储', 'JSONL storage'),
                    './storage/jsonl/node': ('JSONL 的 Node 文件后端', 'the Node file backend for JSONL'),
                    './storage/sqlite': ('SQLite 存储', 'SQLite storage'),
                    './storage/sqlite/cloudflare': ('Cloudflare Durable Object SQLite 后端', 'the Cloudflare Durable Object SQLite backend'),
                    './storage/sqlite/node': ('Node SQLite 后端', 'the Node SQLite backend'),
                    './testing': ('测试运行器与一致性套件', 'the test runner and conformance suites'),
                    './package.json': ('包元数据', 'package metadata')}
ENV_EXPORT_NOTES = {'.': ('SSH 部署、连接、远程 ExecutionEnv 与监视', 'SSH deployment, the connection, the remote ExecutionEnv and watching')}

def _api_generic(i, p, dir_, notes, keys, take):
    rows, etbl = _exports_rows(dir_, p, notes)
    tbl, nm, nv, nt = index_exports_table(f'packages/{dir_}/src/index.ts', f'packages/{dir_}/src/')
    return sec_open(i, 'api', p['layer'], ('公共 API', 'Public API')) + f'''
<p class="takeaway"><span class="tl">{T(("一句话结论", "Takeaway"))}</span>{T(take(len([k for k in json.loads(read(f'packages/{dir_}/package.json'))['exports'] if k != './package.json']), nm, nv, nt))}</p>
{etbl}
<h3 class="subh">{T(("常用导出", "Key exports"))}</h3>{key_exports_table(f"packages/{dir_}/src/index.ts", f"packages/{dir_}/src/", keys)}
<h3 class="subh">{T(("根入口 index.ts 的全部导出（按来源模块）", "Every root index.ts export, by source module"))}</h3>{tbl}
<p class="note">{T(("由构建脚本解析 `export { … } from` 语句生成。", "Generated by parsing the `export { … } from` statements at build time."))}</p>
</section>'''

SCHEMA_EXPORT_NOTES = {'.': ('构建器、compile、Validator 与 Static', 'builders, compile, Validator and Static'),
                        './formats': ('可选的 format 检查；不导入则 format 只是注解', 'optional format checks; without this import, format is only an annotation')}
SCHEMA_KEY = [('validator.ts', ['compile', 'Validator'], ('编译成闭包', 'compile to a closure')),
              ('builders.ts', ['obj', 'str', 'union'], ('带类型的 JSON Schema', 'typed JSON Schema'))]
def api_section_schema(i, p):
    return _api_generic(i, p, 'schema', SCHEMA_EXPORT_NOTES, SCHEMA_KEY, lambda r, nm, nv, nt: (
        f"{r} 个导入路径。根入口从 {nm} 个模块导出 {nv} 个值和 {nt} 个类型：构建器、`compile` / `Validator`，以及 `Static`。`./formats` 单独放，避免没人检查 format 时也把检查打进包里。",
        f"{r} import paths. The root exports {nv} values and {nt} types from {nm} modules: the builders, `compile` / `Validator`, and `Static`. `./formats` is separate so format checks stay out of the bundle when nobody asks for them."))

def api_section_p4(i, p):
    j = json.loads(read('apps/p4/package.json'))
    ln = line_of('apps/p4/package.json', r'"exports"')
    rows = []
    notes = {'./v1': ('每种宿主都能用的 API', 'the API every host kind can use'),
             './v1/server': ('只在服务器上用', 'server only'),
             './v1/worker': ('只在会话 worker 上用', 'session worker only'),
             './v1/web': ('只在页面上用', 'the page only'),
             './v1/testing': ('testPlugin 与 testServer', 'testPlugin and testServer')}
    for k, v in j['exports'].items():
        if '*' in k: continue
        tgt = v.get('source') if isinstance(v, dict) else v
        rows.append(f'<tr><td><code>{esc(p["npm"] + k[1:])}</code></td><td class="sym"><code>{esc(str(tgt))}</code></td><td class="col-role">{T(notes.get(k, ("", "")))}</td></tr>')
    stars = [k for k in j['exports'] if '*' in k]
    tbl = f'<div class="tbl"><table><thead><tr><th>{T(("导入路径", "Import path"))}</th><th>{T(("源文件", "Source"))}</th><th class="col-role">{T(("谁用", "Who"))}</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>'
    star = ' '.join(f'<code>{esc(s)}</code>' for s in stars)
    return sec_open(i, 'api', p['layer'], ('公共 API', 'Public API')) + f'''
<p class="takeaway"><span class="tl">{T(("一句话结论", "Takeaway"))}</span>{T(("插件只从这些入口导入。带 `*` 的路径把 `plugins/<name>/contract*.ts` 暴露成 `@earendil-works/p4/v1/…/<plugin>`，每个导入方拿到自己的一份打包副本。", "Plugins import only through these entries. The `*` paths expose `plugins/<name>/contract*.ts` as `@earendil-works/p4/v1/…/<plugin>`. Each importer gets its own bundled copy."))}</p>
{tbl}
<p class="note">{flink("apps/p4/package.json", ln, "package.json · exports")} · {T(("通配：", "Patterns:"))} {star}</p>
<h3 class="subh">{T(("进程入口", "Process entries"))}</h3>
<div class="tbl"><table><thead><tr><th>{T(("文件", "File"))}</th><th>{T(("符号", "Symbol"))}</th><th class="col-role">{T(("作用", "Role"))}</th></tr></thead><tbody>
<tr><td>{flink("apps/p4/src/bin.ts", line_of("apps/p4/src/bin.ts", r"The `p4` command"))}</td><td class="sym"><code>p4</code></td><td class="col-role">{T(("命令", "the command"))}</td></tr>
<tr><td>{flink("apps/p4/src/server.ts", line_of("apps/p4/src/server.ts", r"^import \{"))}</td><td class="sym"><code>server.ts</code></td><td class="col-role">{T(("服务器引导", "server bootstrap"))}</td></tr>
<tr><td>{flink("apps/p4/src/worker.ts", line_of("apps/p4/src/worker.ts", r"function runWorker"))}</td><td class="sym"><code>runWorker</code></td><td class="col-role">{T(("会话进程", "the session process"))}</td></tr>
</tbody></table></div>
</section>'''

def api_section_chord(i, p):
    """v2's root is `export *`, so names are not written in index.ts. Link each symbol at its declaring file."""
    rows, etbl = _exports_rows('chord', p, CHORD_EXPORT_NOTES)
    links = []
    for mod, names, note in CHORD_KEY:
        path = 'packages/chord/src/' + mod
        src = read(path)
        for n in names:
            assert re.search(r'\b' + re.escape(n) + r'\b', src), (path, n)
        linked = ' '.join(f'<a href="{gh(path, line_of(path, rf"^export (?:async )?function {n}"))}" target="_blank" rel="noopener"><code>{esc(n)}</code></a>' for n in names)
        links.append(f'<tr><td>{flink(path)}</td><td>{linked}</td><td class="col-role">{T(note)}</td></tr>')
    ktbl = f'<div class="tbl"><table><thead><tr><th>{T(("模块", "Module"))}</th><th>{T(("常用导出", "Key exports"))}</th><th class="col-role">{T(("用途", "Use"))}</th></tr></thead><tbody>{"".join(links)}</tbody></table></div>'
    return sec_open(i, 'api', p['layer'], ('公共 API', 'Public API')) + f'''
<p class="takeaway"><span class="tl">{T(("一句话结论", "Takeaway"))}</span>{T((f"{len(rows)} 个导入路径。根入口用 `export *` 公开契约、宿主、文档、作业、链接和 store；HTTP、worker、插件构建和网页在各自的子路径，避免把 esbuild 打进浏览器包。", f"{len(rows)} import paths. The root uses `export *` for contracts, the host, documents, jobs, links and the store; HTTP, workers, plugin builds and the web live on their own subpaths so esbuild stays out of a browser bundle."))}</p>
{etbl}
<h3 class="subh">{T(("常用导出", "Key exports"))}</h3>{ktbl}
<p class="note">{T(("根入口是 `export *`，符号定义在各自的模块里；上表链接到 v1.10.0 的声明行。", "The root is `export *`, so each symbol is declared in its own module; the table links to that line at v1.10.0."))}</p>
</section>'''

def api_section_durable(i, p):
    return _api_generic(i, p, 'durable', DUR_EXPORT_NOTES, DUR_KEY, lambda r, nm, nv, nt: (
        f"{r} 个导入路径（另有 `./package.json`）。根入口从 {nm} 个模块重新导出 {nv} 个值和 {nt} 个类型：`createSession`、`Harness`、`defineTask`、`defineDoc` 与扩展 API；执行环境、工具与各存储后端各有自己的子路径。",
        f"{r} import paths (plus `./package.json`). The root re-exports {nv} values and {nt} types from {nm} modules: `createSession`, `Harness`, `defineTask`, `defineDoc` and the extension API; the execution environment, tools and each storage backend have their own subpaths."))

def api_section_env(i, p):
    return _api_generic(i, p, 'env', ENV_EXPORT_NOTES, ENV_KEY, lambda r, nm, nv, nt: (
        f"只有 {r} 个导入路径。index.ts 从 {nm} 个模块导出 {nv} 个值和 {nt} 个类型：SSH 部署与主机密钥、`Connection`、`RemoteExecutionEnv` 与 `RemoteWatcher`。",
        f"Just {r} import path. index.ts exports {nv} values and {nt} types from {nm} modules: SSH deployment and host keys, `Connection`, `RemoteExecutionEnv` and `RemoteWatcher`."))

CLI_EXPORT_NOTES = {'.': ('Client、Chord 传输适配器、错误类与传输契约', 'Client, the Chord transport adapter, error classes and the transport contract'),
                    './unix': ('Node / Bun 专用：Unix socket 传输与本机发现', 'Node / Bun only: the Unix-socket transport and local discovery'),
                    './package.json': ('包元数据', 'package metadata')}
CLI_KEY = [('client.ts', ['Client'], ('连接、请求、订阅、附着', 'connect, request, subscribe, attach')),
           ('client.ts', ['createClientServiceTransport'], ('把路由适配成 Chord 传输', 'adapt a route to a Chord transport')),
           ('errors.ts', ['ServerError', 'DisconnectedError', 'ClientDisposedError'], ('三种错误', 'the three errors')),
           ('transport.ts', ['ByteTransport', 'ByteTransportFactory', 'ByteTransportHandlers'], ('自定义传输', 'custom transports')),
           ('types.ts', ['ClientOptions', 'ServiceSubscription', 'ConnectionStateChange'], ('选项与句柄', 'options and handles'))]
CLI_UNIX_KEY = [('unix.ts', ['createUnixTransportFactory'], ('一个 Unix socket 传输工厂', 'a Unix-socket transport factory')),
                ('unix.ts', ['discoverUnixServers'], ('列出可以握手的本机服务器', 'list local servers that complete a handshake')),
                ('unix.ts', ['UnixTransportOptions', 'UnixServerRoute', 'DiscoverUnixServersOptions'], ('选项与结果类型', 'option and result types'))]
def api_section_client(i, p):
    html = _api_generic(i, p, 'client', CLI_EXPORT_NOTES, CLI_KEY, lambda r, nm, nv, nt: (
        f"{r} 个导入路径（另有 `./package.json`）。根入口从 {nm} 个模块导出 {nv} 个值和 {nt} 个类型：`Client`、`createClientServiceTransport` 与三种错误，其余是类型；Unix socket 传输与发现在 `./unix`。",
        f"{r} import paths (plus `./package.json`). The root exports {nv} values and {nt} types from {nm} modules: `Client`, `createClientServiceTransport` and three errors, the rest are types; the Unix-socket transport and discovery live in `./unix`."))
    unix = f'<h3 class="subh">{T(("子路径 ./unix", "Subpath ./unix"))}</h3>' + key_exports_table('packages/client/src/unix.ts', 'packages/client/src/', CLI_UNIX_KEY)
    k = html.index('<h3 class="subh">', html.index('<h3 class="subh">') + 1)
    return html[:k] + unix + html[k:]

# ---- packages whose index.ts uses `export * from` (protocol, server): expand to the declarations, line-linked
def public_exports(index_path):
    """[(module path, [(kind, name, line)])] for everything index_path makes public, following nested index files."""
    base = index_path.rsplit('/', 1)[0] + '/'
    src = read(index_path); out = []
    for m in re.finditer(r'export\s+(type\s+)?\{([^}]*)\}\s*from\s*"([^"]+)"|export \* from "([^"]+)"', src):
        path = base + (m.group(4) or m.group(3))[2:]
        ex = exports_of(path)
        if m.group(4):
            if re.search(r'export\s+(?:type\s+)?\{[^}]*\}\s*from|export \* from', read(path)): out += public_exports(path)
            else: out.append((path, ex))
            continue
        by = {n: (k, l) for k, n, l in ex}
        picked = []
        for n in m.group(2).split(','):
            n = re.sub(r'\s*//.*', '', n).strip()
            if not n: continue
            n = n.replace('type ', '').split(' as ')[-1].strip()
            assert n in by, (index_path, path, n)
            picked.append((by[n][0], n, by[n][1]))
        out.append((path, picked))
    return out

def public_table(mods):
    rows = []
    for path, ex in mods:
        link = lambda e: f'<a href="{gh(path, e[2])}" target="_blank" rel="noopener"><code>{esc(e[1])}</code></a>'
        vals = [e for e in ex if e[0] not in ('type', 'interface')]; types = [e for e in ex if e[0] in ('type', 'interface')]
        rows.append(f'<tr><td>{flink(path)}</td><td>{" ".join(link(e) for e in vals) or "—"}</td><td class="col-role">{" ".join(link(e) for e in types) or "—"}</td></tr>')
    nv = sum(1 for _, ex in mods for e in ex if e[0] not in ('type', 'interface')); nt = sum(1 for _, ex in mods for e in ex if e[0] in ('type', 'interface'))
    tbl = f'<div class="tbl"><table><thead><tr><th>{T(("来源模块", "Source module"))}</th><th>{T(("值导出", "Value exports"))}</th><th class="col-role">{T(("类型导出", "Type exports"))}</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>'
    return tbl, len(mods), nv, nt

def public_key_table(mods, picks):
    """picks: [([names], (zh, en))]; every name must be public."""
    where = {e[1]: (path, e[2]) for path, ex in mods for e in ex}
    rows = []
    for names, note in picks:
        for n in names: assert n in where, n
        path = where[names[0]][0]
        links = ' '.join(f'<a href="{gh(*where[n])}" target="_blank" rel="noopener"><code>{esc(n)}</code></a>' for n in names)
        rows.append(f'<tr><td>{flink(path)}</td><td>{links}</td><td class="col-role">{T(note)}</td></tr>')
    return f'<div class="tbl"><table><thead><tr><th>{T(("模块", "Module"))}</th><th>{T(("常用导出", "Key exports"))}</th><th class="col-role">{T(("用途", "Use"))}</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>'

def api_section_star(i, p, dir_, notes, picks, take, extra=''):
    rows, etbl = _exports_rows(dir_, p, notes)
    mods = public_exports(f'packages/{dir_}/src/index.ts')
    tbl, nm, nv, nt = public_table(mods)
    n_paths = len([k for k in json.loads(read(f'packages/{dir_}/package.json'))['exports'] if k != './package.json'])
    return sec_open(i, 'api', p['layer'], ('公共 API', 'Public API')) + f"""
<p class="takeaway"><span class="tl">{T(("一句话结论", "Takeaway"))}</span>{T(take(n_paths, nm, nv, nt))}</p>
{etbl}
<h3 class="subh">{T(("常用导出", "Key exports"))}</h3>{public_key_table(mods, picks)}{extra}
<h3 class="subh">{T(("根入口的全部导出（按声明所在模块，逐行链接）", "Every root export, by declaring module (line-linked)"))}</h3>{tbl}
<p class="note">{T(("由构建脚本展开 index.ts 的 `export *` 与 `export { … } from` 并扫描声明生成；每个符号链接到 v1.10.0 中的定义行。", "Generated at build time by expanding the `export *` and `export { … } from` statements in index.ts and scanning the declarations; each symbol links to its definition at v1.10.0."))}</p>
</section>"""

PROTO_EXPORT_NOTES = {'.': ('信封类型、校验与编码、增量解码、分帧与 CBOR', 'envelope types, validation and encoding, incremental decoding, framing and CBOR')}
PROTO_KEY = [(['encodeClientMessage', 'encodeServerMessage'], ('校验并编码一整帧', 'validate and encode one whole frame')),
             (['ClientMessageDecoder', 'ServerMessageDecoder'], ('增量解码并校验', 'decode and validate incrementally')),
             (['parseClientMessage', 'parseServerMessage', 'ProtocolValidationError'], ('只校验，以及唯一的错误类型', 'validation only, and the one error type')),
             (['PROTOCOL_VERSION', 'isServerId'], ('协议版本 8 与 serverId 检查', 'protocol version 8 and the serverId check')),
             (['encodeFrame', 'FrameDecoder', 'DEFAULT_MAX_FRAME_LENGTH'], ('只用分帧', 'framing on its own')),
             (['encodeCbor', 'decodeCbor', 'CborError'], ('只用 CBOR', 'CBOR on its own'))]
def api_section_protocol(i, p):
    return api_section_star(i, p, 'protocol', PROTO_EXPORT_NOTES, PROTO_KEY, lambda r, nm, nv, nt: (
        f"只有 {r} 个导入路径。index.ts 通过 `export *` 与一个具名列表公开了 {nm} 个模块里的 {nv} 个值和 {nt} 个类型：编码 / 解码函数与类、分帧、CBOR，以及从 protocol.ts 选出的信封类型（schema 本身不导出）。",
        f"Just {r} import path. Through `export *` and one named list, index.ts makes {nv} values and {nt} types public from {nm} modules: the encode / decode functions and classes, framing, CBOR, and a selection of envelope types from protocol.ts (the schemas themselves are not exported)."))

SRV_EXPORT_NOTES = {'.': ('Server、ServerHost 契约、监听器契约与错误类', 'Server, the ServerHost contract, the listener contract and error classes'),
                    './testing': ('测试服务器、内存宿主与帧级协议客户端', 'a test server, an in-memory host and a frame-level protocol client'),
                    './unix': ('Node 专用：Unix socket 监听器与预设', 'Node only: the Unix-socket listener and preset')}
SRV_KEY = [(['Server'], ('连接、握手与请求分派', 'connections, handshake and dispatch')),
           (['ServerHost', 'SessionMetadata'], ('应用要实现的宿主', 'the host an app implements')),
           (['RoutedSessionHandle', 'RoutedSessionAttachment'], ('Session 句柄与附着租约', 'Session handle and attachment lease')),
           (['RoutedServerServiceHost', 'RoutedServerPresentation'], ('服务器级服务与附着能力', 'server-wide services and attach capabilities')),
           (['ServerListener'], ('接入传输', 'plug in a transport')),
           (['ServerError', 'SessionNotFoundError', 'SessionAmbiguousError'], ('可越过边界的错误', 'boundary-safe errors'))]
SRV_UNIX_KEY = [('preset.ts', ['createUnixServer'], ('Server + 一个 Unix 监听器', 'Server + one Unix listener')),
                ('listener.ts', ['createUnixListener'], ('单独的 Unix 监听器', 'a Unix listener on its own')),
                ('address.ts', ['getUnixSocketPath'], ('<dir>/<serverId>.sock', '<dir>/<serverId>.sock')),
                ('types.ts', ['UnixListenerOptions', 'UnixServerOptions'], ('选项', 'options'))]
SRV_TEST_KEY = [('server.ts', ['createTestServer'], ('未启动的测试服务器', 'an unstarted test server')),
                ('host.ts', ['TestServerHost', 'TestHarness', 'createTestServerServices', 'Deferred'], ('内存宿主与时序控制', 'in-memory host and timing control')),
                ('client.ts', ['ProtocolTestClient', 'connectUnixTestClient'], ('帧级协议客户端', 'frame-level protocol client'))]
def api_section_server(i, p):
    extra = (f'<h3 class="subh">{T(("子路径 ./unix", "Subpath ./unix"))}</h3>' + key_exports_table('packages/server/src/transports/unix/index.ts', 'packages/server/src/transports/unix/', SRV_UNIX_KEY)
             + f'<h3 class="subh">{T(("子路径 ./testing", "Subpath ./testing"))}</h3>' + key_exports_table('packages/server/src/testing/index.ts', 'packages/server/src/testing/', SRV_TEST_KEY))
    return api_section_star(i, p, 'server', SRV_EXPORT_NOTES, SRV_KEY, lambda r, nm, nv, nt: (
        f"{r} 个导入路径。根入口 index.ts 用 `export *` 公开 {nm} 个模块里的 {nv} 个值和 {nt} 个类型：`Server`、六个错误类、`INTERNAL_SERVER_ERROR_MESSAGE`，其余是宿主与监听器的契约；`SessionRouter` 和 `ByteConnection` 不公开。Unix 传输在 `./unix`，测试工具在 `./testing`。",
        f"{r} import paths. The root index.ts uses `export *` to publish {nv} values and {nt} types from {nm} modules: `Server`, six error classes and `INTERNAL_SERVER_ERROR_MESSAGE`, the rest host and listener contracts; `SessionRouter` and `ByteConnection` stay private. The Unix transport lives in `./unix`, the testing kit in `./testing`."), extra)

TEL_EXPORT_NOTES = {'.': ('契约类型、no-op 与内存上下文、schema 定义与类型化启动器', 'contract types, the no-op and in-memory contexts, schema definitions and typed starters'),
                    './render': ('把记录渲染成文本', 'render recorded spans as text'),
                    './testing': ('与测试框架无关的适配器一致性套件（使用 node:assert）', 'the runner-independent adapter conformance suite (uses node:assert)')}
TEL_KEY = [(['TelemetryContext', 'TelemetrySpan', 'SpanOptions', 'SpanStatus'], ('回调式的 span 契约', 'the callback span contract')),
           (['NOOP_TELEMETRY_CONTEXT'], ('遥测关闭时的默认上下文', 'the default context when telemetry is off')),
           (['InMemoryTelemetryContext', 'RecordedTelemetrySpan'], ('确定性的内存记录与快照', 'deterministic in-memory recording and snapshots')),
           (['defineTelemetrySchema', 'TelemetrySchemaDefinition'], ('可序列化的 schema', 'serializable schemas')),
           (['createTypedSpanStarter', 'TypedSpanStarter', 'SchemaTelemetrySpan'], ('按 schema 检查的 span 启动器', 'span starters checked against schemas'))]
TEL_TEST_KEY = [('conformance.ts', ['createTelemetryAdapterConformance'], ('9 个一致性用例', 'the 9 conformance cases')),
                ('types.ts', ['TelemetryAdapterFixture', 'TelemetryAdapterFixtureFactory', 'TelemetryAdapterConformanceCase'], ('fixture 与用例的类型', 'fixture and case types'))]
def api_section_telemetry(i, p):
    """index.ts declares most of its API itself and re-exports the two contexts: list both, line-linked."""
    ix = 'packages/telemetry/src/index.ts'
    rows, etbl = _exports_rows('telemetry', p, TEL_EXPORT_NOTES)
    mods = [(ix, exports_of(ix))] + public_exports(ix)
    tbl, nm, nv, nt = public_table(mods)
    n_paths = len(rows)
    extra = f'<h3 class="subh">{T(("子路径 ./testing", "Subpath ./testing"))}</h3>' + key_exports_table('packages/telemetry/src/testing/index.ts', 'packages/telemetry/src/testing/', TEL_TEST_KEY)
    take = (f"{n_paths} 个导入路径。根入口 index.ts 自己声明了大部分 API，并从 noop.ts / memory.ts 再导出两个上下文：合计 {nv} 个值和 {nt} 个类型——值只有两个上下文与两个 schema 函数，其余全是类型（契约、schema 形状与推导工具）。",
            f"{n_paths} import paths. The root index.ts declares most of the API itself and re-exports the two contexts from noop.ts / memory.ts: {nv} values and {nt} types in all — the values are just the two contexts and the two schema functions; everything else is a type (the contract, schema shapes and inference utilities).")
    return sec_open(i, 'api', p['layer'], ('公共 API', 'Public API')) + f"""
<p class="takeaway"><span class="tl">{T(("一句话结论", "Takeaway"))}</span>{T(take)}</p>
{etbl}
<h3 class="subh">{T(("常用导出", "Key exports"))}</h3>{public_key_table(mods, TEL_KEY)}{extra}
<h3 class="subh">{T(("根入口的全部导出（按声明所在模块，逐行链接）", "Every root export, by declaring module (line-linked)"))}</h3>{tbl}
<p class="note">{T(("由构建脚本扫描 index.ts 自身的 `export` 声明并展开 `export { … } from` 生成；每个符号链接到 v1.10.0 中的定义行。", "Generated at build time by scanning index.ts's own `export` declarations and expanding its `export { … } from` statements; each symbol links to its defining line at v1.10.0."))}</p>
</section>"""

EV_MODS = [('cli.ts', ('eval:docs 主程序（没有导出）', 'the eval:docs main program (no exports)')), ('plan.ts', ('任务计划', 'the task plan')), ('docker.ts', ('镜像与运行', 'images and runs')),
           ('harness.ts', ('vitest-evals 适配器', 'the vitest-evals adapter')), ('report.ts', ('观测、配对与报告', 'observations, pairing and the report'))]
EV_SCRIPT_NOTES = {'clean': ('删除 .eval/ 下的产物', 'delete the artifacts under .eval/'),
                   'test': ('运行器自身的单元测试（vitest.test.config.ts）', "the runner's own unit tests (vitest.test.config.ts)"),
                   'eval:host': ('在本机跑 host 评测', 'run host evals on this machine'),
                   'eval:audit': ('跑 documentation-audit 项目', 'run the documentation-audit project'),
                   'eval:docs': ('在两个容器变体里成对运行 docs 评测并报告提升', 'run docs evals in pairs in both container variants and report lift'),
                   'eval': ('先 eval:host，再 eval:docs；-- 之后的参数只给 eval:docs', 'eval:host, then eval:docs; flags after -- go to eval:docs only')}
def api_section_evals(i, p):
    """A private package: no exports map. Show the npm scripts and each src/ module's exports, line-linked."""
    pj = 'packages/evals/package.json'
    j = json.loads(read(pj))
    assert j['private'] is True and 'exports' not in j
    srows = ''.join(f'<tr><td><code>npm run {esc(k)}</code></td><td class="sym"><code>{esc(v)}</code></td><td class="col-role">{T(EV_SCRIPT_NOTES[k])}</td></tr>' for k, v in j['scripts'].items())
    assert set(j['scripts']) == set(EV_SCRIPT_NOTES), j['scripts']
    stbl = f'<div class="tbl"><table><thead><tr><th>{T(("脚本", "Script"))}</th><th>{T(("命令", "Command"))}</th><th class="col-role">{T(("用途", "Use"))}</th></tr></thead><tbody>{srows}</tbody></table></div><p class="note">{flink(pj, line_of(pj, r'"scripts"'), "package.json · scripts")}</p>'
    mods = [('packages/evals/src/' + m, exports_of('packages/evals/src/' + m)) for m, _ in EV_MODS]
    tbl, nm, nv, nt = public_table(mods)
    take = (f"pi-evals 是私有包（`private: true`），没有 `exports`，不能被别的包导入；它的“API”是 {len(j['scripts'])} 个 npm 脚本。`src/` 的 {nm} 个模块之间共有 {nv} 个值导出和 {nt} 个类型导出，只给评测文件与运行器内部使用；评测文件只用 `createPiCodingAgentHarness`、`createPiDocumentationEvalHarness` 与 `DOCUMENTATION_EVAL_TOOLS`。",
            f"pi-evals is a private package (`private: true`) with no `exports`, so nothing else can import it; its \"API\" is {len(j['scripts'])} npm scripts. Between them the {nm} modules in `src/` have {nv} value exports and {nt} type exports, used only by eval files and the runner itself; eval files use just `createPiCodingAgentHarness`, `createPiDocumentationEvalHarness` and `DOCUMENTATION_EVAL_TOOLS`.")
    env = [('PI_PROVIDER / PI_MODEL', ('被测模型（也可用 --provider / --model）', 'the model under test (or --provider / --model)')),
           ('PI_EVAL_RUNS_PER_VARIANT', ('每种变体的重复次数（或 --runs-per-variant）', 'repetitions per variant (or --runs-per-variant)')),
           ('-t / --testNamePattern', ('按名字选用例', 'select cases by name')),
           ('PI_EVAL_VARIANT', ('镜像里设置：without_docs / with_docs', 'set in the image: without_docs / with_docs')),
           ('PI_EVAL_CONTAINER · PI_EVAL_SANDBOX_UID/GID', ('容器入口设置；docs 评测缺了就拒绝运行', 'set by the container; docs evals refuse to run without them'))]
    erows = ''.join(f'<tr><td><code>{esc(k)}</code></td><td class="col-role">{T(d)}</td></tr>' for k, d in env)
    etbl = f'<div class="tbl"><table><thead><tr><th>{T(("参数 / 环境变量", "Flag / environment"))}</th><th class="col-role">{T(("作用", "Effect"))}</th></tr></thead><tbody>{erows}</tbody></table></div>'
    return sec_open(i, 'api', p['layer'], ('公共 API', 'Public API')) + f"""
<p class="takeaway"><span class="tl">{T(("一句话结论", "Takeaway"))}</span>{T(take)}</p>
<h3 class="subh">{T(("npm 脚本", "npm scripts"))}</h3>{stbl}
<h3 class="subh">{T(("参数与环境变量", "Flags and environment"))}</h3>{etbl}
<h3 class="subh">{T(("src/ 各模块的导出（逐行链接）", "Exports of each src/ module (line-linked)"))}</h3>{tbl}
<p class="note">{T(("由构建脚本扫描 src/ 下每个模块的 `export` 声明生成；每个符号链接到 v1.10.0 中的定义行。", "Generated at build time by scanning each src/ module's `export` declarations; each symbol links to its defining line at v1.10.0."))}</p>
</section>"""

def ext_section(i, layer, items):
    cards = ''.join(f'<div><b><code>{esc(k)}</code></b>{T(d)}</div>' for k, d in items)
    return sec_open(i, 'ext', layer, ('扩展点', 'Extension points')) + f'<div class="ext-list">{cards}</div></section>'

def tests_section(i, p, n=None, lead=None):
    t = tests_of(p['dir'])
    return sec_open(i, 'tests', p['layer'], ('测试', 'Tests')) + (f'<p class="takeaway"><span class="tl">{T(("一句话结论", "Takeaway"))}</span>{T(lead)}</p>' if lead else '') + tests_table(p, n) + '</section>'

def xref_section(i, p, items, extra=''):
    cards = ''.join(f'<a class="pkgcard L-{PBY[s]["layer"]}" href="{pkg_href("{P}", s)}"><span class="h"><b>{s}</b>{status_dot(PBY[s]["status"])}</span><p>{T(d)}</p></a>' for s, d in items)
    return sec_open(i, 'xref', p['layer'], ('交叉链接', 'Cross-links')) + f'<div class="pkgcards">{cards}</div>{extra}</section>'

def deck_link(slug, n):
    return f'<a href="{{C}}{pkg_folder(slug)}/{slug}/slides.html">▶ {T((f"本包演示（{n} 页）", f"Package slides ({n})"))}</a>'

def build_deep(slug, mod, order, api_fn, test_lead, slides_n):
    p = PBY[slug]
    secs = {s['id']: s for s in mod.SECTIONS}
    body, toc_groups, i = [], {}, 0
    for kind, sid in order:
        i += 1
        if kind == 'sec':
            s = secs[sid]; body.append(section(i, s)); g = s['group']; title, layer = s['title'], s['layer']
        elif kind == 'v1':
            s = V1[sid]; body.append(section(i, s, moved_from='index')); g = 'flows'; title, layer = s['title'], s['layer']
        elif kind == 'api':
            body.append(api_fn(i, p)); g = 'ref'; title, layer = ('公共 API', 'Public API'), p['layer']
        elif kind == 'ext':
            body.append(ext_section(i, p['layer'], mod.EXT_POINTS)); g = 'ref'; title, layer = ('扩展点', 'Extension points'), p['layer']
        elif kind == 'tests':
            body.append(tests_section(i, p, 20, test_lead)); g = 'ref'; title, layer = ('测试', 'Tests'), p['layer']
        elif kind == 'xref':
            body.append(xref_section(i, p, mod.XREF)); g = 'ref'; title, layer = ('交叉链接', 'Cross-links'), p['layer']
        toc_groups.setdefault(g, []).append((i, sid if kind in ('sec', 'v1') else kind, title, layer))
    toc = toc_build([(GROUP_TOC[g], toc_groups[g]) for g in ('arch', 'flows', 'types', 'ref') if g in toc_groups],
                    [deck_link(slug, slides_n), f'<a href="{gh(p.get("root", "packages") + "/" + p["dir"])}" target="_blank" rel="noopener">GitHub · {p.get("root", "packages")}/{p["dir"]} · {REF}</a>'])
    intro = f'<p class="takeaway L-{p["layer"]}" style="--l:var(--{p["layer"]})"><span class="tl">{T(("这个包是什么", "What this package is"))}</span>{T(mod.INTRO["takeaway"])}</p><p class="note">{T(mod.INTRO["role"])}</p>'
    if slug == 'p4':
        intro += f'<p class="takeaway L-modes" style="--l:var(--modes)"><span class="tl">{T(("上游改名", "Upstream rename"))}</span>{T(("Pi v1.11.0 / Pi Roam Public Alpha 把 `apps/p4` 改名为 `apps/roam`（Pi Roam），桌面壳改为 `roam-mac`、`roam-windows`。本页仍按 v1.10.0 快照里的 `apps/p4` 来写。版本无关的说明见", "Pi v1.11.0 / the Pi Roam Public Alpha renamed `apps/p4` to `apps/roam` (Pi Roam), and the desktop shells to `roam-mac` and `roam-windows`. This page still describes `apps/p4` as it exists in the v1.10.0 snapshot. The version-independent write-up is at"))} <a href="{{P}}arch/index.html#roam">{T(("架构 · Pi Roam", "Architecture · Pi Roam"))}</a>{T(("。", "."))}</p>'
    page(f'{CODE}/{pkg_folder(slug)}/{slug}/index.html', (f'{slug} · {SITE[0]}', f'{slug} · {SITE[1]}'), intro + ''.join(body), 'pkg', toc, slug, hero=pkg_hero(p))
    return [s for k, s in order if k == 'sec']

PARTIAL = {
 'coding-agent': dict(v1=['session', 'compaction', 'extensions', 'modes'], hub=['sequence', 'classes'], done={'files', 'tests', 'xref'}, half={'overview', 'arch', 'flows', 'types', 'ext'},
                      lead=('`pi-coding-agent` 是产品本身：`AgentSession` 把 `Agent`、会话树、工具、扩展与模型运行时组装在一起。第一版的 4 个相关章节已迁移到这里；完整的包级深挖（API、设置、工具实现、RPC）在路线图中。', 'The product itself: `AgentSession` assembles `Agent`, the session tree, tools, extensions and the model runtime. The four related first-edition sections now live here; the full package deep dive (API, settings, tool implementations, RPC) is on the roadmap.')),
 'tui': dict(v1=['tui'], hub=[], done={'files', 'tests', 'xref'}, half={'overview', 'flows'},
             lead=('`pi-tui` 是独立的终端 UI 库：组件树渲染成行，差分写入终端。第一版的 TUI 章节已迁移到这里；组件、按键与输入处理的深挖在路线图中。', 'A standalone terminal UI library: the component tree renders to lines and only the diff is written to the terminal. The first-edition TUI section now lives here; components, keys and input handling are on the roadmap.')),
}

def build_partial(slug):
    p = PBY[slug]; cfg = PARTIAL[slug]
    body, items, i = [], [], 0
    for sid in cfg['v1']:
        i += 1; s = V1[sid]; body.append(section(i, s, moved_from='index')); items.append((i, sid, s['title'], s['layer']))
    i += 1; body.append(sec_open(i, 'files-top', p['layer'], ('最大的源文件', 'Largest source files')) + largest_table(p) + '</section>'); items.append((i, 'files-top', ('最大的源文件', 'Largest source files'), p['layer']))
    i += 1; body.append(sec_open(i, 'api', p['layer'], ('导出路径', 'Export paths')) + exports_paths_table(p) + '</section>'); items.append((i, 'api', ('导出路径', 'Export paths'), p['layer']))
    i += 1; body.append(tests_section(i, p, 15)); items.append((i, 'tests', ('测试', 'Tests'), p['layer']))
    i += 1
    xr = [(s, PBY[s]['desc']) for s in (p['dep_slugs'] + p['dependents'])[:6]]
    hub_links = ''.join(f'<li><a href="{{C}}index.html#{h}">{T(V1[h]["title"])}</a></li>' for h in cfg['hub'])
    extra = f'<div class="moved">{T(("总览页上与本包相关的第一版章节：", "First-edition sections about this package that stay on the overview:"))}<ul>{hub_links}</ul></div>' if hub_links else ''
    body.append(xref_section(i, p, xr, extra)); items.append((i, 'xref', ('交叉链接', 'Cross-links'), p['layer']))
    i += 1; body.append(sec_open(i, 'plan', 'infra', ('深挖计划', 'Deep-dive plan'), 'Roadmap') + f'<p class="note">{T(("按包模板的进度（绿 = 完成，半 = 已有第一版内容）：", "Progress against the package template (green = done, half = first-edition content exists):"))}</p>' + checklist(cfg['done'], cfg['half']) + f'<p class="note"><a href="{{C}}roadmap/index.html">{T(("查看完整路线图 →", "See the full roadmap →"))}</a></p></section>')
    items.append((i, 'plan', ('深挖计划', 'Deep-dive plan'), 'infra'))
    toc = toc_build([(GROUP_TOC['v1'], items[:len(cfg['v1'])]), (GROUP_TOC['ref'], items[len(cfg['v1']):])],
                    [f'<a href="{gh(pkg_tree(p))}" target="_blank" rel="noopener">GitHub · {pkg_tree(p)} · {REF}</a>'])
    intro = f'<p class="takeaway" style="--l:var(--{p["layer"]})"><span class="tl">{T(("状态：部分完成", "Status: partial"))}</span>{T(cfg["lead"])}</p>'
    page(f'{CODE}/{pkg_folder(slug)}/{slug}/index.html', (f'{slug} · {SITE[0]}', f'{slug} · {SITE[1]}'), intro + ''.join(body), 'pkg', toc, slug, hero=pkg_hero(p))

def build_stub(slug):
    p = PBY[slug]
    cl = changelog(p['dir'])
    body, items, i = [], [], 0
    def add(sid, title, html_, layer=None):
        nonlocal i; i += 1; layer = layer or p['layer']
        body.append(sec_open(i, sid, layer, title) + html_ + '</section>'); items.append((i, sid, title, layer))
    lead = (f'本页是自动生成的占位页：以下事实全部来自 v1.10.0 的 package.json 与源码扫描；人工撰写的架构图与流程分析尚未开始（见下方模板清单）。',
            'This is a generated placeholder: every fact below comes from package.json and a source scan at v1.10.0; the hand-written diagrams and flow analysis have not started yet (see the template checklist below).')
    body.append(f'<p class="takeaway" style="--l:var(--infra)"><span class="tl">{T(("状态：计划中", "Status: planned"))}</span>{T(lead)}</p>')
    add('api', ('导出路径', 'Export paths'), exports_paths_table(p))
    ext = ''.join(f'<code>{esc(d)}</code> ' for d in p['ext_deps']) or '—'
    add('deps', ('依赖', 'Dependencies'), f'<div class="prose"><p>{T(("外部运行时依赖：", "External runtime dependencies: "))}{ext}</p></div>')
    add('files-top', ('最大的源文件', 'Largest source files'), largest_table(p, 8))
    t = tests_of(p['dir'])
    add('tests', ('测试', 'Tests'), tests_table(p, 10) if t else f'<p class="note">{T(("没有找到 *.test.* 文件。", "No *.test.* files found."))}</p>')
    if cl:
        n = {k: len(v) for k, v in cl['secs'].items()}
        cnt = ' · '.join(f'{k} {v}' for k, v in n.items())
        add('changes', (f'{VERSION} 变更', f'Changes in {VERSION}'), f'<p class="note">{flink(cl["path"], cl["line"], f"CHANGELOG.md · [{VERSION}] · {cl["date"]}")} · {esc(cnt) or "—"}</p>')
    add('plan', ('模板清单', 'Template checklist'), checklist(set()) + f'<p class="note"><a href="{{C}}roadmap/index.html">{T(("查看完整路线图 →", "See the full roadmap →"))}</a></p>', 'infra')
    toc = toc_build([(('占位页', 'Placeholder'), items)], [f'<a href="{gh(pkg_tree(p))}" target="_blank" rel="noopener">GitHub · {pkg_tree(p)} · {REF}</a>'])
    page(f'{CODE}/{pkg_folder(slug)}/{slug}/index.html', (f'{slug} · {SITE[0]}', f'{slug} · {SITE[1]}'), ''.join(body), 'pkg', toc, slug, hero=pkg_hero(p))

# ---------------------------------------------------------------- hub
MOVED = {'loop': 'agent-core', 'toolexec': 'agent-core', 'providers': 'pi-ai', 'session': 'coding-agent', 'compaction': 'coding-agent',
         'extensions': 'coding-agent', 'modes': 'coding-agent', 'tui': 'tui'}
HUB_SECS = ['packages', 'layers', 'sequence', 'classes']
assert set(MOVED) | set(HUB_SECS) == set(V1), 'every first-edition section must have a home'

def pkg_cards(prefix):
    out = []
    by_slug = {p['slug']: p for p in PK}
    for lid, gname, blurb, slugs in pkgmeta.ARCH_LINES:
        out.append(f'<div class="grp-h" id="line-{lid}">{T(gname)}</div><p class="note">{T(blurb)}</p><div class="pkgcards">')
        for slug in slugs:
            p = by_slug[slug]
            st = STATS_BY.get(p['dir'], {})
            note = ''
            if slug == 'p4':
                note = T((" · 快照路径 apps/p4，v1.11.0 改名为 apps/roam", " · snapshot path apps/p4; renamed to apps/roam in v1.11.0"))
            out.append(f'<a class="pkgcard L-{p["layer"]} {p["status"]}" href="{pkg_href(prefix, p["slug"])}"><span class="h"><span class="dotL"></span><b>{p["slug"]}</b>{status_dot(p["status"])}</span>'
                       f'<p>{T((p["desc"][0], p["desc"][1]))}{note}</p><span class="m"><span>{fmt(st.get("src_loc", 0))} LOC</span><span>{len(tests_of(p["dir"]))} tests</span><span>{len(p["dep_slugs"])} deps</span></span></a>')
        out.append('</div>')
    return ''.join(out)

def stats_section(i):
    rows = sorted(STATS, key=lambda x: -x['src_loc'])
    mx = max(s['src_loc'] + s['test_loc'] for s in rows)
    href = {p['dir']: p['slug'] for p in PK}
    bars = ''.join(
        f'<div class="bar L-{PKG_LAYER.get(s["pkg"], "infra")}"><span class="nm">{s["pkg"]}</span><span class="tr">'
        f'<span class="s" style="width:{s["src_loc"] / mx * 100:.2f}%"></span><span class="t" style="width:{s["test_loc"] / mx * 100:.2f}%"></span></span>'
        f'<span class="v">{fmt(s["src_loc"])}</span></div>' for s in rows)
    trs = ''.join(f'<tr><td><a class="chip L-{PKG_LAYER.get(s["pkg"], "infra")}" href="{pkg_href("{P}", href[s["pkg"]])}">{s["pkg"]}</a></td><td class="num">{s["src_files"]}</td><td class="num">{fmt(s["src_loc"])}</td>'
                  f'<td class="num">{s["test_files"]}</td><td class="num">{fmt(s["test_loc"])}</td><td class="num col-role">{s["all_ts_files"]}</td></tr>' for s in rows)
    tot = lambda k: fmt(sum(s[k] for s in STATS))
    trs += f'<tr class="tot"><td>{T(("合计", "Total"))}</td><td class="num">{tot("src_files")}</td><td class="num">{tot("src_loc")}</td><td class="num">{tot("test_files")}</td><td class="num">{tot("test_loc")}</td><td class="num col-role">{tot("all_ts_files")}</td></tr>'
    ca = STATS_BY['coding-agent']
    return sec_open(i, 'stats', 'infra', ('仓库统计', 'Repository stats'), 'Repository') + f'''
<p class="takeaway L-coding"><span class="tl">{T(("一句话结论", "Takeaway"))}</span>{T((f"约 {SRC_LOC/1000:.0f}k 行源码、{TEST_LOC/1000:.0f}k 行测试；`coding-agent` 一个包就占了 {ca['src_loc']/SRC_LOC*100:.0f}% 的源码，测试代码量与源码相当。", f"About {SRC_LOC/1000:.0f}k lines of source and {TEST_LOC/1000:.0f}k of tests; `coding-agent` alone is {ca['src_loc']/SRC_LOC*100:.0f}% of the source, and test code roughly matches source code."))}</p>
<p class="note">{T((f"统计自标签 `{REF}`（`{SHORT}`）：只计 `.ts`（不含 `.d.ts`），排除 node_modules 与 dist；src = `src/` 下，test = `test*/` 下或 `*.test.*`。", f"Counted at tag `{REF}` (`{SHORT}`): `.ts` only (no `.d.ts`), node_modules and dist excluded; src = under `src/`, test = under `test*/` or `*.test.*`."))}</p>
<div class="bars-key"><span><i></i>{T(("源码行数", "src LOC"))}</span><span><i class="t"></i>{T(("测试行数", "test LOC"))}</span></div>
<div class="bars" role="img" aria-label="Lines of code by package">{bars}</div>
<div class="tbl"><table><thead><tr><th>{T(("包", "Package"))}</th><th class="num">{T(("源文件", "src files"))}</th><th class="num">{T(("源码行", "src LOC"))}</th><th class="num">{T(("测试文件", "test files"))}</th><th class="num">{T(("测试行", "test LOC"))}</th><th class="num col-role">{T(("全部 .ts", "all .ts"))}</th></tr></thead><tbody>{trs}</tbody></table></div>
</section>'''

def build_hub(n_slides):
    P = '{P}'
    C = '{C}'
    n_pkg = sum(1 for p in PK if p.get('root', 'packages') == 'packages')
    i = 1
    body = [sec_open(i, 'frameworks', 'coding', ('对应的架构概念', 'Matching architecture concepts'), 'Architecture') + f'''
<p class="takeaway"><span class="tl">{T(("一句话结论", "Takeaway"))}</span>{T(("这一页是 v1.10.0 源码快照的目录。先懂为什么，去架构篇；这里按四条架构线对照代码。", "This page is the v1.10.0 source snapshot index. For the why, open Architecture; here the packages are grouped by four architectural lines."))}</p>
<div class="pkgcards">
<a class="pkgcard L-coding done" href="{P}arch/index.html#cli"><span class="h"><span class="dotL"></span><b>Pi CLI</b></span><p>{T(("`packages/coding-agent`：pi-agent-core + pi-tui，本地 JSONL 会话。", "`packages/coding-agent`: pi-agent-core + pi-tui, local JSONL sessions."))}</p></a>
<a class="pkgcard L-agent done" href="{P}arch/index.html#durable"><span class="h"><span class="dotL"></span><b>Pi Durable</b></span><p>{T(("`packages/durable`：原子提交、可插拔存储、park / replay。", "`packages/durable`: atomic commits, pluggable storage, park / replay."))}</p></a>
<a class="pkgcard L-modes done" href="{P}arch/index.html#roam"><span class="h"><span class="dotL"></span><b>Pi Roam</b></span><p>{T(("`apps/roam`（v1.10.0 快照里仍叫 `apps/p4`）：Chord + Durable，每人一个 Pi。", "`apps/roam` (still `apps/p4` in the v1.10.0 snapshot): Chord + Durable, one Pi per person."))}</p></a>
</div>
<p class="note"><a href="{P}arch/index.html">{T(("打开版本无关的架构篇 →", "Open the version-independent Architecture plane →"))}</a></p>
</section>''']
    i = 2
    body.append(sec_open(i, 'pkgs', 'coding', (f'{n_pkg} 个包与应用', f'{n_pkg} packages and the apps'), 'Packages') + f'''
<p class="takeaway"><span class="tl">{T(("一句话结论", "Takeaway"))}</span>{T(("按四条架构线进入每个包：共享底座、CLI 线、平台线、工程与评测。CLI 是 `coding-agent → agent-core → pi-ai`，外加 `tui`；它不依赖 `chord` 或 `pi-durable`。`apps/p4` 是 chord 与 durable 的产品，v1.11.0 起改名为 `apps/roam`。v1.1.0 里的 `protocol`、`client`、`server` 在 v1.10.0 已经不在仓库里。", "Enter each package through four architectural lines: Shared Base, CLI Line, Platform Line, and Engineering & Evals. The CLI is `coding-agent → agent-core → pi-ai`, plus `tui`; it does not depend on `chord` or `pi-durable`. `apps/p4` is the product built on chord and durable, renamed to `apps/roam` in v1.11.0. `protocol`, `client` and `server` from v1.1.0 are not in the v1.10.0 tree."))}</p>
{pkg_cards(P)}
<div class="moved">{T(("第一版中按包划分的章节已迁移到对应子页面（旧链接 `index.html#loop` 等会自动跳转）：", "First-edition sections that belong to one package now live on that package's page (old links such as `index.html#loop` redirect automatically):"))}<ul>
{"".join(f'<li><a href="{pkg_href(P, s)}#{k}">{T(V1[k]["title"])}</a> → <code>{s}</code></li>' for k, s in MOVED.items())}</ul></div></section>''')
    toc_items = [(1, 'frameworks', ('对应的架构概念', 'Matching architecture concepts'), 'coding'),
                 (2, 'pkgs', (f'{n_pkg} 个包与应用', f'{n_pkg} packages and the apps'), 'coding')]
    legend = f'''<div class="legend" id="legend"><h2>{T(("如何阅读这些图", "How to read the diagrams"))}</h2>
<div class="chips">{''.join(f'<span class="chip L-{k}">{v}</span>' for k, v in LAYER_NAME.items())}</div>
<ul><li>{T(("颜色 = 代码所在的层 / 包，所有页面、图、表与幻灯片一致。", "Colour = the layer / package the code lives in, identical across every page, diagram, table and slide."))}</li>
<li>{T(("圆角容器 = 包或层；卡片 = 类、函数或组件；深色胶囊 = 起止点；红色 = 错误路径。", "Rounded containers = packages or layers; cards = classes, functions or components; dark pill = start / end; red = error path."))}</li>
<li>{T(("实线箭头 = 调用 / 依赖；虚线 = 事件、异步返回或 devDependency；流动的虚线标出主路径；圆形数字 = 执行顺序。", "Solid arrow = call / dependency; dashed = event, async return or devDependency; animated dashes mark the main path; numbered circles = execution order."))}</li>
<li>{T(("每张图都带图例。鼠标悬停某个组件会高亮它的连线；点击图可放大、滚轮缩放、拖动平移。", "Every diagram carries its own legend. Hover a component to highlight its connections; click to enlarge, wheel to zoom, drag to pan."))}</li></ul></div>'''
    for sid in HUB_SECS:
        i += 1; s = V1[sid]; body.append(section(i, s)); toc_items.append((i, sid, s['title'], s['layer']))
    i += 1; body.append(stats_section(i)); toc_items.append((i, 'stats', ('仓库统计', 'Repository stats'), 'infra'))
    toc = toc_build([(('源码篇', 'Source'), toc_items[:2]), (('全局', 'Big picture'), toc_items[2:-1]), (('数据', 'Data'), toc_items[-1:])],
                    [f'<a href="{C}roadmap/index.html">{T(("路线图与变更日志", "Roadmap & changelog"))}</a>',
                     f'<a href="{P}slides.html">▶ {T((f"演示模式（{n_slides} 页）", f"Presentation ({n_slides} slides)"))}</a>',
                     f'<a href="{P}arch/index.html">{T(("架构篇", "Architecture"))}</a>',
                     f'<a href="{GH}/tree/{REF}" target="_blank" rel="noopener">GitHub · {REF}</a>'])
    stat_cards = [(fmt(FACTS['packages']), ('个 workspace 包', 'workspace packages')), (f'{SRC_LOC/1000:.0f}k', ('行 TypeScript 源码', 'lines of TS source')),
                  (f'{TEST_LOC/1000:.0f}k', ('行测试代码', 'lines of tests')), (str(FACTS['providers']), ('个内置 LLM provider', 'built-in LLM providers')),
                  (str(FACTS['tools']), ('个内置工具', 'built-in tools')), (str(FACTS['ext_events']), ('种扩展事件', 'extension events')),
                  (str(FACTS['rpc']), ('种 RPC 命令', 'RPC command types')), (str(len(FIGS)), ('张手绘架构图', 'hand-laid diagrams'))]
    stats = ''.join(f'<div class="stat"><div class="n">{n}</div><div class="k">{T(k)}</div></div>' for n, k in stat_cards)
    stack = f'''<div class="stack" aria-label="layer stack">
<div class="stack-h"><span>{T(("运行时分层", "Runtime layers"))}</span><span>↓ {T(("一次请求", "one request"))}</span></div>
<a class="tier L-modes" href="{pkg_href(P, "coding-agent")}#modes"><b>Run modes</b><span>interactive · print · json · rpc</span></a>
<div class="tier-row"><a class="tier L-coding" href="{pkg_href(P, "coding-agent")}"><b>pi-coding-agent</b><span>AgentSession</span></a><a class="tier L-ext" href="{pkg_href(P, "coding-agent")}#extensions"><b>Extensions</b><span>{FACTS["ext_events"]} events</span></a></div>
<a class="tier L-agent" href="{pkg_href(P, "agent-core")}"><b>pi-agent-core</b><span>Agent · runLoop · tools</span></a>
<a class="tier L-ai" href="{pkg_href(P, "pi-ai")}"><b>pi-ai</b><span>{FACTS["providers"]} providers · {FACTS["ai_events"]} events</span></a>
<a class="tier L-tui" href="{pkg_href(P, "tui")}"><b>pi-tui</b><span>differential renderer</span></a>
</div>'''
    hero = f'''<section class="hero" id="top"><div class="wrap"><div>
<a class="eyebrow" href="{GH}/releases/tag/{REF}" target="_blank" rel="noopener"><b>{REF}</b>{T(SUBTITLE)} · {COMMIT_DATE[:10]}</a>
<h1>{T(("图解 <grad>Pi Agent</grad>", "<grad>Pi Agent</grad>,<br>Illustrated"), cls="h1")}</h1>
<p class="lead">{T((f"基于 Pi v{VERSION} 源码逐行核对的架构导读。总览页给出全局；{FACTS['packages']} 个包和 `apps/p4` 各有深挖子页面。CLI 是 `coding-agent`、`agent-core`、`pi-ai`、`tui`。`schema` 是新的共享底层。`chord`、`durable`、`env` 支撑 `apps/p4`（以及仍标为原型的 `apps/p2`）。v1.1.0 的 `protocol`、`client`、`server` 已从仓库删除。共 {len(FIGS)} 张手绘架构图，每个结论都链接到 `{REF}` 标签中的具体代码行。", f"An architecture walkthrough checked line by line against the Pi v{VERSION} source. This overview gives the big picture. All {FACTS['packages']} packages and `apps/p4` have a deep-dive page. The CLI is `coding-agent`, `agent-core`, `pi-ai` and `tui`. `schema` is the new shared base. `chord`, `durable` and `env` support `apps/p4` (and `apps/p2`, still marked as a prototype). `protocol`, `client` and `server` from v1.1.0 are gone from the tree. {len(FIGS)} hand-laid diagrams, and every claim links to the exact lines at tag `{REF}`."))}</p>
<div class="cta"><a class="btn primary" href="#pkgs">{T((f"浏览 {n_pkg} 个包", f"Browse the {n_pkg} packages"))} →</a><a class="btn" href="{P}arch/index.html">{T(("架构篇", "Architecture"))}</a><a class="btn" href="{P}blog/overview/index.html">{T(("长文版", "Blog"))}</a><a class="btn" href="{P}slides.html">{ICON["play"].replace("<svg", "<svg width=15 height=15")}{T((f"演示模式 · {n_slides} 页", f"Presentation · {n_slides} slides"))}</a></div>
<div class="stats">{stats}</div></div>
{stack}
</div></section>'''
    moved_js = esc(json.dumps({k: f'packages/{s}/index.html#{k}' for k, s in MOVED.items()}))
    page(f'{CODE}/index.html', (f'{SITE[0]} · {SUBTITLE[0]}', f'{SITE[1]} · {SUBTITLE[1]}'), ''.join(body[:2]) + legend + ''.join(body[2:]), 'code', toc, hero=hero, body_attrs=f' data-moved="{moved_js}"')

# ---------------------------------------------------------------- roadmap + changelog
def build_roadmap():
    P = '{P}'
    C = '{C}'
    rows = ''.join(f'<tr><td><a class="chip L-{p["layer"]}" href="{pkg_href(P, p["slug"])}">{p["slug"]}</a></td><td><code>{p["npm"]}</code></td><td>{status_dot(p["status"])}</td><td class="col-role">{T(p["desc"])}</td></tr>' for p in PK)
    cnt = {s: sum(1 for p in PK if p['status'] == s) for s in ('done', 'partial', 'planned')}
    plan = f'''<p class="takeaway"><span class="tl">{T(("一句话结论", "Takeaway"))}</span>{T((f"信息架构 = 一个总览页 + 每个包一个子页面，全部使用同一个包模板。计划已完成：全部 {cnt['done']} 个包都已深挖（9 项模板齐全、各有 10 页演示），全站 {len(FIGS)} 张图。", f"Information architecture = one overview page + one page per package, all following the same package template. The plan is complete: all {cnt['done']} packages are fully covered (all nine template parts, a 10-slide deck each), {len(FIGS)} diagrams site-wide.") if cnt['done'] == len(PK) else (f"信息架构 = 一个总览页 + 每个包一个子页面，全部使用同一个包模板。当前 {cnt['done']} 个完成、{cnt['partial']} 个部分完成、{cnt['planned']} 个计划中（已有自动生成的占位页，链接全部有效）。", f"Information architecture = one overview page + one page per package, all following the same package template. Currently {cnt['done']} done, {cnt['partial']} partial and {cnt['planned']} planned (each already has a generated placeholder page, so every link works)."))}</p>
<div class="tbl"><table><thead><tr><th>{T(("包", "Package"))}</th><th>npm</th><th>{T(("状态", "Status"))}</th><th class="col-role">{T(("定位", "Role"))}</th></tr></thead><tbody>{rows}</tbody></table></div>'''
    tmpl = f'<p class="note">{T(("每个包页面按以下 9 项组织；完成的包页面全部覆盖，占位页显示进度。", "Every package page is organised by these nine parts; finished pages cover all of them, placeholders show progress."))}</p>' + checklist({k for k, *_ in pkgmeta.TEMPLATE})
    assert all(p['status'] == 'done' for p in PK), [p['slug'] for p in PK if p['status'] != 'done']
    nxt = [(('计划已完成', 'Plan complete'), (f'8 批之后，全部 {len(PK)} 个包都已按同一模板完成深挖：{len(FIGS)} 张手绘图（第一版 12 张 + 新增 {len(FIGS) - 12} 张），{len(PK)} 套包演示文稿。没有剩余的批次；之后的工作是随新版本更新。', f'After eight batches all {len(PK)} packages are covered with the same template: {len(FIGS)} hand-laid diagrams (12 from the first edition + {len(FIGS) - 12} new), and {len(PK)} package decks. No batches remain; future work is keeping up with new releases.'))]
    nxt_html = '<ol class="prose">' + ''.join(f'<li><b>{T(a)}</b> — {T(b)}</li>' for a, b in nxt) + '</ol>'
    # site changelog
    site_cl = [
        (('本次更新：整站改到 Pi v1.10.0', 'This update: the site now analyses Pi v1.10.0'), [
            ('源码标签从 v1.1.0（abe508e）换成 v1.10.0（23b38e60d）。`packages/` 现为 12 个包：去掉了 `protocol`、`client`、`server`，新增 `schema`。',
             'The source tag moved from v1.1.0 (abe508e) to v1.10.0 (23b38e60d). `packages/` is now 12 packages: `protocol`, `client` and `server` are gone, and `schema` is new.'),
            ('`pi-coding-agent` 仍是 JSONL 会话上的 AgentSession，四种模式没变，但它不再依赖 chord 或 pi-durable。`apps/p4` 才是建在 chord 与 durable 上的产品；`apps/p2` 的 README 把它标成即将移除的原型。',
             '`pi-coding-agent` is still AgentSession on a JSONL session, and the four modes are unchanged, but it no longer depends on chord or pi-durable. `apps/p4` is the product built on chord and durable; the `apps/p2` README marks that app as a prototype that will be removed.'),
            ('`providers/all.ts` 引入 44 个 provider 工厂，`KnownApi` 有 11 种对话 API。扩展事件仍是 41，RPC 命令仍是 33，内置工具仍是 8（含 powershell）。',
             '`providers/all.ts` imports 44 provider factories, and `KnownApi` has 11 chat APIs. Extension events are still 41, RPC commands are still 33, and there are still 8 built-in tools (including powershell).'),
            ('chord 按 v2 重写了深挖：对象、facet、文档事务、链接和插件 rollout。durable 的存储图改为分组提交：Writer、key 与 gate、延迟提交。',
             'The chord deep dive is rewritten for v2: objects, facets, document transactions, links and plugin rollout. The durable storage diagram now shows group commit: the Writer, keys and gates, and deferred commits.'),
        ]),
        (('更早：telemetry 与 evals 完成（第 8 批），当时按 v1.1.0 覆盖全部 14 个包', 'Earlier: telemetry and evals done (batch 8), covering all 14 packages at v1.1.0'), [('telemetry 深挖：新增 8 张图（契约与两个参考上下文、span 模型、一次 startSpan()、适配器契约与 9 个一致性用例、InMemoryTelemetryContext、可序列化 schema、类型化启动器、在 pi 中的使用）。', 'telemetry deep dive: 8 new diagrams (the contract and two reference contexts, the span model, one startSpan(), the adapter contract and its 9 conformance cases, InMemoryTelemetryContext, serializable schemas, typed starters, how pi uses it).'),
                                     ('evals 深挖：新增 8 张图（三个目录、7 个评测、一次 eval:docs、任务计划、Dockerfile 的 5 个阶段、三层沙箱、一次 harness 运行、报告与一个按 report.ts 规则算出的 report.txt）。', 'evals deep dive: 8 new diagrams (three directories, the seven evals, one eval:docs run, the task plan, the five Dockerfile stages, the three-layer sandbox, one harness run, the report with a report.txt computed by the report.ts rules).'),
                                     ('两个包各有 10 页的演示文稿；evals 是私有包、没有 exports，公共 API 一节改为 npm 脚本、参数与 src/ 各模块的逐行导出表。', 'A 10-slide deck for each package; evals is private with no exports, so its public-API section lists the npm scripts, flags and line-linked exports of each src/ module.'),
                                     (f'路线图计划完成：全部 {len(PK)} 个包已深挖，全站合计 {len(FIGS)} 张图。', f'The roadmap plan is complete: all {len(PK)} packages covered, {len(FIGS)} diagrams site-wide.')]),
        (('上次更新：protocol、client 与 server 完成（第 7 批）', 'Previous update: protocol, client and server done (batch 7)'), [('protocol 深挖：新增 8 张图（三层结构、一条消息的往返、8 种消息、RpcTarget 路由、一条连接上的消息顺序、分帧、严格的 CBOR 子集、与 chord 的分界）。', 'protocol deep dive: 8 new diagrams (three layers, one message there and back, the 8 messages, RpcTarget routes, message order on one connection, framing, the strict CBOR subset, the boundary with chord).'),
                                     ('client 深挖：新增 8 张图（模块、连接状态机、一个请求、服务订阅、附着与 Chord 适配器、字节传输与 Unix 写队列、本机发现、失败语义与恢复）。', 'client deep dive: 8 new diagrams (modules, the connection state machine, one request, service subscriptions, attachments and the Chord adapter, byte transports and the Unix write queue, local discovery, failure semantics and recovery).'),
                                     ('server 深挖：新增 8 张图（模块、ServerHost 契约、连接阶段与握手、请求处理、SessionRouter、附着的释放、Unix 监听器、错误码与测试工具）。', 'server deep dive: 8 new diagrams (modules, the ServerHost contract, connection stages and the handshake, request handling, SessionRouter, attachment release, the Unix listener, error codes and the testing kit).'),
                                     ('三个包各有 10 页的演示文稿；protocol 与 server 的根入口用 `export *`，公共 API 表改为展开到声明所在的模块并逐行链接；当时全站合计 109 张图。', 'A 10-slide deck for each package; protocol and server use `export *` at the root, so their public-API tables expand to the declaring modules with line links; 109 diagrams site-wide at the time.'),
                                     ('telemetry 与 evals 顺延到第 8 批。', 'telemetry and evals move to batch 8.')]),
        (('更早：chord、durable 与 env 完成（第 6 批）', 'Earlier: chord, durable and env done (batch 6)'), [('chord 深挖：新增 8 张图（模块、facet 生命周期、热重载、服务、远程服务、复制状态、增量与草稿、打包与加载）。', 'chord deep dive: 8 new diagrams (modules, the facet lifecycle, hot reload, services, remote services, replicated state, deltas and drafts, bundling and loading).'),
                                     ('durable 深挖：新增 8 张图（模块、数据模型、一次运行、任务、收件箱、文档、存储、扩展）。', 'durable deep dive: 8 new diagrams (modules, the data model, one run, tasks, the inbox, documents, storage, extensions).'),
                                     ('env 深挖：新增 8 张图（模块、TypeScript 与 Rust 的分工、SSH 部署、帧格式、一次连接、命令执行、文件操作、文件监视）。', 'env deep dive: 8 new diagrams (modules, the TypeScript / Rust split, SSH deployment, the frame format, one connection, command execution, file operations, file watching).'),
                                     ('三个包各有 10 页的演示文稿，公共 API 表按 index.ts 的导出自动生成；当时全站合计 85 张图。', 'A 10-slide deck for each package and public-API tables generated from the index.ts exports; 85 diagrams site-wide at the time.')]),
        (('更早：mcp 与 codemode 完成（第 5 批）', 'Earlier: mcp and codemode done (batch 5)'), [('mcp 深挖：新增 8 张图（模块、连接生命周期与握手、请求与分页、stdio 传输、Streamable HTTP、OAuth、结果内容与错误、在 pi 中的使用）。', 'mcp deep dive: 8 new diagrams (modules, connection lifecycle and handshake, requests and paging, the stdio transport, Streamable HTTP, OAuth, result content and errors, how pi uses it).'),
                                     ('codemode 深挖：新增 8 张图（模块、三层隔离、一次执行、工具调用往返、脚本 API 与限额、类型与源码格式、TypeScript 声明、在 pi 中的使用）。', 'codemode deep dive: 8 new diagrams (modules, three layers of isolation, one execution, the tool-call round trip, the script API and limits, types and the source format, TypeScript declarations, how pi uses it).'),
                                     ('两个包各有 10 页的演示文稿。', 'A 10-slide deck for each package.'),
                                     ('演示文稿：较高的图（如 tui 的差分渲染、coding-agent 的会话装配与 JSONL 格式）改用“左文右图”版式，显示得更大。', 'Decks: tall diagrams (such as tui differential rendering, coding-agent session wiring and the JSONL format) now use a text-beside-diagram layout and render larger.'),
                                     ('telemetry 按路线图留在第 7 批。', 'telemetry stays in batch 7, as planned.')]),
        (('更早：coding-agent 与 tui 完成', 'Earlier: coding-agent and tui done'), [(f'coding-agent 深挖：新增 9 张图（模块、CLI 启动、AgentSession 装配、会话替换、内置工具、JSONL 格式、扩展 API、RPC 协议、设置与资源），并保留第一版的 4 节', f'coding-agent deep dive: 9 new diagrams (modules, CLI start-up, AgentSession wiring, session replacement, built-in tools, the JSONL format, the extension API, the RPC protocol, settings and resources), keeping the four first-edition sections.'),
                                     ('tui 深挖：新增 8 张图（模块、组件模型、差分渲染、两种屏幕、输入与按键、编辑器与补全、覆盖层、终端能力）。', 'tui deep dive: 8 new diagrams (modules, the component model, differential rendering, the two screens, input and keys, the editor and autocomplete, overlays, terminal capabilities).'),
                                     ('两个包各有 10 页的演示文稿；两个包的公共 API 表按 index.ts 的导出自动生成。', 'A 10-slide deck for each package; both public-API tables are generated from the index.ts exports.'),
                                     ('修复：中文幻灯片页脚显示英文站名。', 'Fix: Chinese slides showed the English site name in the footer.')]),
        (('信息架构', 'Information architecture'), [('单页 → 总览 + 14 个包子页面 + 路线图；全站顶部导航带包切换器，子页面有面包屑。', 'Single page → overview + 14 package pages + roadmap; a global top nav with a package switcher, breadcrumbs on sub-pages.'),
                                                   ('第一版 12 节全部保留：4 节留在总览，8 节迁到所属包页面；旧锚点自动跳转。', 'All 12 first-edition sections kept: 4 stay on the overview, 8 moved to their package pages; old anchors redirect.')]),
        (('新内容', 'New content'), [('agent-core 与 pi-ai 深挖：新增 16 张手绘图（当时合计 28 张），公共 API、扩展点、测试与交叉链接。', 'agent-core and pi-ai deep dives: 16 new hand-laid diagrams (28 in total at the time), plus public API, extension points, tests and cross-links.'),
                                     ('两个包各自的演示文稿；12 个包的自动占位页。', 'A slide deck for each of the two packages; generated placeholder pages for 12 packages.')]),
        (('源码版本', 'Source version'), [(f'分析对象从开发中的提交 `4130bd5` 改为发布标签 `{REF}`（`{SHORT}`，{COMMIT_DATE[:10]}）；所有 GitHub 链接改为指向该标签，所有行号重新计算。', f'The analysed source moved from the in-progress commit `4130bd5` to the release tag `{REF}` (`{SHORT}`, {COMMIT_DATE[:10]}); every GitHub link now targets the tag and every line number was recomputed.'),
                                          ('v1.1.0 那一版的构建断言过：14 个包的版本都是 1.1.0。当前构建改为断言 12 个包的版本都是 1.10.0，并核对 v1.10.0 的 provider、API、事件和 RPC 计数。', 'The v1.1.0 edition asserted that all 14 package versions were 1.1.0. This build asserts that the 12 package versions are 1.10.0, and checks the v1.10.0 provider, API, event and RPC counts.')]),
        (('名称', 'Name'), [('站点更名为“图解 Pi Agent”。', 'The site is now called “Pi Agent, Illustrated”.')]),
    ]
    site_html = '<div class="grid2">' + ''.join(f'<div class="card"><h3>{ICON["list"]}{T(t)}</h3><ul>{"".join(f"<li>{T(x)}</li>" for x in items)}</ul></div>' for t, items in site_cl) + '</div>'
    # upstream changelog
    ups = []
    tot = {}
    for p in PK:
        cl = changelog(p['dir'])
        if not cl:
            ups.append(f'<div class="cl-pkg L-{p["layer"]}"><div style="padding:12px 16px;font-size:14px"><b class="mono">{p["slug"]}</b> · <span class="note">{T(("没有 CHANGELOG.md", "no CHANGELOG.md"))}</span></div></div>'); continue
        cnts = ''.join(f'<span>{esc(k)} {len(v)}</span>' for k, v in cl['secs'].items())
        for k, v in cl['secs'].items(): tot[k] = tot.get(k, 0) + len(v)
        body = []
        for k in ('Breaking Changes', 'Added', 'Changed', 'Fixed', 'Removed', 'Deprecated'):
            if k not in cl['secs'] or not cl['secs'][k]: continue
            b = cl['secs'][k]; show = b[:4]
            body.append(f'<h4>{esc(k)} · {len(b)}</h4><ul>' + ''.join(f'<li lang="en">{md(clean_bullet(x))}</li>' for x in show) + ('<li class="note">…</li>' if len(b) > len(show) else '') + '</ul>')
        if not body: body.append(f'<p class="note">{T(("该版本没有单独的条目。", "No entries of its own in this release."))}</p>')
        ups.append(f'<details class="cl-pkg"{" open" if p["status"] == "done" else ""}><summary><span class="dotL L-{p["layer"]}"></span><b>{p["slug"]}</b>{status_dot(p["status"])}<span class="cnt">{cnts}</span></summary>'
                   f'<div class="body">{"".join(body)}<p class="note" style="margin-top:10px">{flink(cl["path"], cl["line"], f"CHANGELOG.md · [{VERSION}] · {cl["date"]}")}</p></div></details>')
    tot_s = ' · '.join(f'{k} {v}' for k, v in tot.items())
    ups_html = f'<p class="note">{T((f"Pi v{VERSION} 发布于 {COMMIT_DATE[:10]}。以下摘自各包 CHANGELOG.md 的 `[{VERSION}]` 段（原文为英文，每类最多显示 4 条）。合计：{tot_s}。", f"Pi v{VERSION} was released on {COMMIT_DATE[:10]}. Excerpts from each package's CHANGELOG.md `[{VERSION}]` section (at most four per category). Totals: {tot_s}."))}</p>' + ''.join(ups)
    secs = [('plan', ('站点规划', 'Site plan'), plan, 'coding'), ('template', ('包模板', 'Package template'), tmpl, 'agent'), ('next', ('下一步', 'Next steps'), nxt_html, 'ai'),
            ('changelog-site', ('本版站点变更', 'What changed in this edition'), site_html, 'ext'), ('changelog', (f'Pi {VERSION} 变更日志', f'Pi {VERSION} changelog'), ups_html, 'modes')]
    body, items = [], []
    for i, (sid, title, h, layer) in enumerate(secs, 1):
        body.append(sec_open(i, sid, layer, title, 'Roadmap' if i < 4 else 'Changelog') + h + '</section>'); items.append((i, sid, title, layer))
    toc = toc_build([(('路线图', 'Roadmap'), items[:3]), (('变更日志', 'Changelog'), items[3:])], [f'<a href="{C}index.html">{T(("← 返回源码篇", "← Back to Source"))}</a>'])
    hero = f'''<section class="phero L-coding"><div class="wrap">{crumbs(P, [(C + "index.html", ("源码篇", "Source")), (None, ("路线图", "Roadmap"))])}
<h1>{T(("路线图与变更日志", "Roadmap & changelog"))}<span class="npm">{SITE[1]} · Pi {REF}</span></h1>
<p class="lead">{T(("站点如何组织、每个包的进度，以及这一版相对 v1.1.0 标签的变化。", "How the site is organised, where each package stands, and what changed relative to the v1.1.0 tag."))}</p>
<div class="cta blog-cta"><a class="btn sm" href="{P}blog/roadmap/index.html">{T(("长文版", "Blog"))}</a></div></div></section>'''
    page(f'{CODE}/roadmap/index.html', (f'路线图 · {SITE[0]}', f'Roadmap · {SITE[1]}'), ''.join(body), 'roadmap', toc, hero=hero)

# ---------------------------------------------------------------- slides
def render_deck(relpath, slides=None, **kw):
    from slides import render_slides
    depth = relpath.count('/'); prefix = '../' * depth
    body = render_slides(T=T, md=md, FACTS=FACTS, STATS=STATS, SRC_LOC=SRC_LOC, TEST_LOC=TEST_LOC, SHORT=SHORT, SHA=SHA, GH=GH,
                         COMMIT_DATE=COMMIT_DATE, ICON=ICON, FIGS=FIGS, DEFS=DEFS, PKG_LAYER=PKG_LAYER, LAYER_NAME=LAYER_NAME, fmt=fmt,
                         slides=slides, prefix=prefix, foot=T((f'{SITE[0]} · Pi {REF}', f'{SITE[1]} · Pi {REF}')), ref_url=f'{GH}/tree/{REF}', ref_label=f'github.com/earendil-works/pi · {REF}',
                         eyebrow=f'<b>{REF}</b>{T(SUBTITLE)} · {COMMIT_DATE[:10]}', **kw)
    i = body.index('<body'); i = body.index('>', i) + 1
    body = body[:i] + DEFS + body[i:]
    title = kw.get('deck_title', (f'{SITE[0]} · 演示', f'{SITE[1]} · Slides'))
    dst = OUT / relpath; dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(HEAD(prefix, title, ['slides.css', 'dg.css'], extra=' data-default-theme="dark"', path=relpath) + body)
    PAGES.append(relpath)

def pkg_deck(slug, mod):
    p = PBY[slug]
    secs = {s['diagram']: s for s in mod.SECTIONS}
    sl = [dict(kind='title', h1=(slug, slug), sub=(p['desc'][0], p['desc'][1]), layers=[p['layer']] + [PBY[d]['layer'] for d in p['dep_slugs']][:2])]
    for j, k in enumerate(mod.SLIDE_KEYS, 1):
        s = secs[k]
        kick = (f'{j:02d} · {s["title"][0]}', f'{j:02d} · {s["title"][1]}')
        if FIGS[k].h / FIGS[k].w >= 0.6:   # tall diagrams: text beside the diagram, which then renders larger
            sl.append(dict(kind='side', layer=s['layer'], diagram=k, kicker=kick, title=s['title'], points=s['points'][:2]))
        else:
            sl.append(dict(kind='wide', layer=s['layer'], diagram=k, kicker=kick, title=s['title'], note=s['points'][0]))
    sl.append(dict(kind='close', layer=p['layer'], kicker=('扩展点', 'Extension points'), title=(f'{slug} 的扩展点', f'Where to plug into {slug}'),
                   items=[((k, k), d, p['layer']) for k, d in mod.EXT_POINTS[:5]]))
    render_deck(f'{CODE}/{pkg_folder(slug)}/{slug}/slides.html', sl, back='index.html', deck_title=(f'{slug} · {SITE[0]} · 演示', f'{slug} · {SITE[1]} · Slides'))
    return len(sl)

# ---------------------------------------------------------------- fonts (subset, offline)
def build_fonts(text):
    from fontTools import subset
    from fontTools.ttLib import TTCollection
    fd = OUT / 'assets/fonts'; fd.mkdir(parents=True, exist_ok=True)
    g = '/usr/share/fonts/truetype/sand-box/google'
    latin = 'U+0000-00FF,U+0131,U+0152-0153,U+02C6,U+02DA,U+02DC,U+2000-206F,U+2190-21FF,U+2212,U+2215,U+2260-2265,U+25A0-25FF,U+2713,U+2715,U+FEFF,U+FFFD,U+00D7,U+2208-220C,U+222A,U+2205,U+2026'
    def sub(src, dst, unicodes=None, text=None, idx=0):
        opts = subset.Options(); opts.flavor = 'woff2'; opts.layout_features = ['*']; opts.name_IDs = ['*']; opts.font_number = idx
        f = subset.load_font(src, opts, dontLoadGlyphNames=True)
        s = subset.Subsetter(opts)
        s.populate(unicodes=subset.parse_unicodes(unicodes) if unicodes else [], text=text or '')
        s.subset(f); subset.save_font(f, str(fd / dst), opts)
    sym = ''.join(sorted(set(ch for ch in text if 0x2000 <= ord(ch) < 0x2E80)))
    sub(f'{g}/Inter/Inter-VariableFont_opsz,wght.ttf', 'inter-var.woff2', latin)
    sub(f'{g}/JetBrains Mono/JetBrainsMono-VariableFont_wght.ttf', 'jbmono-var.woff2', latin + ',' + ','.join(f'U+{ord(c):04X}' for c in sym))
    cjk = ''.join(sorted(set(ch for ch in text if ord(ch) >= 0x2E80))) + '，。：；！？（）、《》“”‘’…—「」①②③④'
    for w, file in (('400', 'NotoSansCJK-Regular.ttc'), ('700', 'NotoSansCJK-Bold.ttc')):
        path = f'/usr/share/fonts/opentype/noto/{file}'
        idx = next(i for i, ft in enumerate(TTCollection(path).fonts) if 'SC' in ft['name'].getDebugName(1))
        sub(path, f'cjk-{w}.woff2', None, cjk, idx)
    return len(cjk)

def redirect_stub(relpath, target):
    depth = relpath.count('/')
    prefix = '../' * depth
    href = prefix + target
    html = f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta http-equiv="refresh" content="0; url={esc(href)}">
<link rel="canonical" href="{LIVE}{target}">
<title>Moved · {SITE[1]}</title>
<meta name="theme-color" content="#F7F6F3">
<script>
(function () {{
  try {{
    var q = new URLSearchParams(location.search).get("theme");
    var s = localStorage.getItem("theme") || localStorage.getItem("pi-theme");
    var dark = window.matchMedia("(prefers-color-scheme: dark)").matches;
    var t = q === "light" || q === "dark" ? q : (s === "light" || s === "dark" ? s : (dark ? "dark" : "light"));
    var el = document.documentElement;
    el.setAttribute("data-theme", t);
    el.style.colorScheme = t;
  }} catch (e) {{}}
}})();
</script>
<script src="{prefix}assets/prefs.js"></script>
</head>
<body>
<p><span class="zh" lang="zh-CN">页面已移动到 <a href="{esc(href)}">{esc(target)}</a>。</span>
<span class="en" lang="en">This page has moved to <a href="{esc(href)}">{esc(target)}</a>.</span></p>
</body></html>'''
    dst = OUT / relpath
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(html)
    PAGES.append(relpath)

def write_redirects():
    redirect_stub('architecture/index.html', 'arch/index.html')
    redirect_stub('roadmap/index.html', f'{CODE}/roadmap/index.html')
    for p in PK:
        folder = pkg_folder(p['slug'])
        redirect_stub(f'{folder}/{p["slug"]}/index.html', f'{CODE}/{folder}/{p["slug"]}/index.html')
        redirect_stub(f'{folder}/{p["slug"]}/slides.html', f'{CODE}/{folder}/{p["slug"]}/slides.html')
    frozen = OUT / 'code' / 'v1.1.0'
    if frozen.exists():
        for html in sorted(frozen.rglob('*.html')):
            rel = html.relative_to(frozen).as_posix()
            redirect_stub(f'v/v1.1.0/{rel}', f'code/v1.1.0/{rel}')

def main():
    import tempfile, snapshot
    snap_hold = None
    repo_site = HERE.parent / 'site'
    src = snapshot.existing_archive(OUT) or snapshot.existing_archive(repo_site)
    if src:
        snap_hold = Path(tempfile.mkdtemp()) / 'v1.1.0'
        shutil.copytree(src, snap_hold)
    if OUT.exists(): shutil.rmtree(OUT)
    (OUT / 'assets').mkdir(parents=True)
    for f in (HERE / 'static').iterdir():
        if f.name == 'mmd.js': continue
        shutil.copy(f, OUT / 'assets' / f.name)
    shutil.copy(HERE / 'versions.json', OUT / 'assets' / 'versions.json')
    shutil.copy(HERE / 'versions.json', OUT / 'versions.json')
    (OUT / 'assets/stats.json').write_text(json.dumps(dict(site=SITE[1], version=VERSION, ref=REF, commit=SHA, commit_date=COMMIT_DATE, facts=FACTS, packages=STATS,
                                                         package_status={p['slug']: p['status'] for p in PK}, extension_events=ext_events,
                                                         rpc_commands=rpc_cmds, tools=tools, session_entry_types=entry_types), indent=1))
    n_ac = pkg_deck('agent-core', deep_agent); n_ai = pkg_deck('pi-ai', deep_ai); n_ca = pkg_deck('coding-agent', deep_ca); n_tui = pkg_deck('tui', deep_tui)
    n_mcp = pkg_deck('mcp', deep_mcp); n_cm = pkg_deck('codemode', deep_cm); n_sch = pkg_deck('schema', deep_schema)
    n_ch = pkg_deck('chord', deep_chord); n_du = pkg_deck('durable', deep_durable); n_env = pkg_deck('env', deep_env)
    n_te = pkg_deck('telemetry', deep_telemetry)
    n_ev = pkg_deck('evals', deep_evals)
    n_p4 = pkg_deck('p4', deep_p4)
    build_deep('agent-core', deep_agent, [('sec', 'ac-arch'), ('api', 'api'), ('sec', 'ac-lifecycle'), ('v1', 'loop'), ('sec', 'ac-turn'), ('v1', 'toolexec'),
               ('sec', 'ac-parallel'), ('sec', 'ac-events'), ('sec', 'ac-queues'), ('sec', 'ac-proxy'), ('sec', 'ac-types'), ('ext', 'ext'), ('tests', 'tests'), ('xref', 'xref')],
               api_section_agent, ('4 个测试文件覆盖循环（钩子顺序、队列、并行工具、截断）、Agent 生命周期、端到端与代理流。', 'Four test files cover the loop (hook order, queues, parallel tools, truncation), the Agent lifecycle, end-to-end runs and the proxy stream.'), n_ac)
    build_deep('pi-ai', deep_ai, [('sec', 'ai-entry'), ('sec', 'ai-registry'), ('api', 'api'), ('sec', 'ai-pipeline'), ('v1', 'providers'), ('sec', 'ai-events'),
               ('sec', 'ai-convert'), ('sec', 'ai-anthropic'), ('sec', 'ai-budget'), ('sec', 'ai-oneshot'), ('ext', 'ext'), ('tests', 'tests'), ('xref', 'xref')],
               api_section_ai, ('测试以 provider 为单位组织：每个 API 实现都有流式、工具调用、停止原因与错误路径的测试，另有跨 provider 交接与成本计算测试。', 'Tests are organised per provider: every API implementation has tests for streaming, tool calls, stop reasons and error paths, plus cross-provider handoff and cost tests.'), n_ai)
    build_deep('coding-agent', deep_ca, [('sec', 'ca-arch'), ('api', 'api'), ('sec', 'ca-startup'), ('v1', 'modes'), ('sec', 'ca-session'), ('sec', 'ca-runtime'),
               ('sec', 'ca-tools'), ('sec', 'ca-jsonl'), ('v1', 'session'), ('v1', 'compaction'), ('sec', 'ca-extapi'), ('v1', 'extensions'), ('sec', 'ca-rpc'), ('sec', 'ca-config'),
               ('ext', 'ext'), ('tests', 'tests'), ('xref', 'xref')],
               api_section_ca, ('测试最多的是会话与交互：AgentSession（重试、压缩、排队）、SessionManager 的树与迁移、扩展事件、RPC 协议与各个工具都有独立测试文件。', 'Most tests cover sessions and interaction: AgentSession (retry, compaction, queues), the SessionManager tree and migrations, extension events, the RPC protocol and each tool have their own test files.'), n_ca)
    build_deep('tui', deep_tui, [('sec', 'tui-arch'), ('api', 'api'), ('sec', 'tui-component'), ('v1', 'tui'), ('sec', 'tui-render'), ('sec', 'tui-screens'),
               ('sec', 'tui-input'), ('sec', 'tui-editor'), ('sec', 'tui-overlay'), ('sec', 'tui-terminal'), ('ext', 'ext'), ('tests', 'tests'), ('xref', 'xref')],
               api_section_tui, ('测试集中在按键解析、编辑器行为、差分渲染与覆盖层布局；大部分用虚拟终端断言实际输出的转义序列和屏幕内容。', 'Tests concentrate on key parsing, editor behaviour, differential rendering and overlay layout; most assert the actual escape sequences and screen contents on a virtual terminal.'), n_tui)
    build_deep('mcp', deep_mcp, [('sec', 'mcp-arch'), ('api', 'api'), ('sec', 'mcp-lifecycle'), ('sec', 'mcp-requests'), ('sec', 'mcp-stdio'), ('sec', 'mcp-http'),
               ('sec', 'mcp-oauth'), ('sec', 'mcp-content'), ('sec', 'mcp-pi'), ('ext', 'ext'), ('tests', 'tests'), ('xref', 'xref')],
               api_section_mcp, ('每个模块一个测试文件：客户端（握手、请求、分页、取消）、内容转换、OAuth 流程、stdio 子进程与 Streamable HTTP；大多通过内存传输、测试用子进程或本地 HTTP 服务器端到端验证。', 'One test file per area: the client (handshake, requests, paging, cancellation), content conversion, the OAuth flow, stdio child processes and Streamable HTTP; most run end to end over the in-memory transport, a fixture child process or a local HTTP server.'), n_mcp)
    build_deep('codemode', deep_cm, [('sec', 'cm-arch'), ('api', 'api'), ('sec', 'cm-sandbox'), ('sec', 'cm-exec'), ('sec', 'cm-bridge'), ('sec', 'cm-prelude'),
               ('sec', 'cm-types'), ('sec', 'cm-decl'), ('sec', 'cm-pi'), ('ext', 'ext'), ('tests', 'tests'), ('xref', 'xref')],
               api_section_cm, ('三个测试文件：沙箱（真实的 worker 与 QuickJS，覆盖工具调用、超时、中止、限额与锁定）、声明渲染与源码解析。', 'Three test files: the sandbox (a real worker and QuickJS, covering tool calls, timeouts, aborts, limits and lockdown), declaration rendering and source parsing.'), n_cm)
    build_deep('schema', deep_schema, [('sec', 'sch-arch'), ('api', 'api'), ('sec', 'sch-compile'), ('sec', 'sch-builders'), ('sec', 'sch-errors'),
               ('sec', 'sch-drafts'), ('sec', 'sch-types'), ('sec', 'sch-refs'), ('sec', 'sch-pi'), ('ext', 'ext'), ('tests', 'tests'), ('xref', 'xref')],
               api_section_schema, ('测试覆盖构建器推出的类型、编译出的检查、错误路径、两份草案和官方 JSON Schema 测试套件里接入的核心用例。', 'Tests cover the types the builders infer, the compiled checks, error paths, both drafts, and the official JSON Schema core cases the package wires in.'), n_sch)
    build_deep('chord', deep_chord, [('sec', 'chord-arch'), ('api', 'api'), ('sec', 'chord-facets'), ('sec', 'chord-reload'), ('sec', 'chord-services'), ('sec', 'chord-remote'),
               ('sec', 'chord-state'), ('sec', 'chord-delta'), ('sec', 'chord-bundle'), ('ext', 'ext'), ('tests', 'tests'), ('xref', 'xref')],
               api_section_chord, ('测试按层分文件：宿主与 facet、契约、文档、链接、插件构建与 delta。例子在 test/examples，一层一个主题。', 'Tests are split by layer: the host and facets, contracts, documents, links, plugin builds and delta. Examples live in test/examples, one topic each.'), n_ch)
    build_deep('durable', deep_durable, [('sec', 'dur-arch'), ('api', 'api'), ('sec', 'dur-model'), ('sec', 'dur-run'), ('sec', 'dur-tasks'), ('sec', 'dur-inbox'),
               ('sec', 'dur-docs'), ('sec', 'dur-storage'), ('sec', 'dur-ext'), ('ext', 'ext'), ('tests', 'tests'), ('xref', 'xref')],
               api_section_durable, ('测试覆盖会话与 Harness、任务的恢复与迁移、文档、收件箱、压缩与各个存储后端；存储与执行环境另有可复用的一致性套件（`./testing`），env 包用同一套件验证远程实现。', 'Tests cover sessions and the Harness, task recovery and migration, documents, the inbox, compaction and every storage backend; storage and the execution environment also have reusable conformance suites (`./testing`), which the env package runs against its remote implementation.'), n_du)
    build_deep('env', deep_env, [('sec', 'env-arch'), ('api', 'api'), ('sec', 'env-split'), ('sec', 'env-ssh'), ('sec', 'env-frames'), ('sec', 'env-session'),
               ('sec', 'env-exec'), ('sec', 'env-files'), ('sec', 'env-watch'), ('ext', 'ext'), ('tests', 'tests'), ('xref', 'xref')],
               api_section_env, ('TypeScript 测试跑 durable 的执行环境一致性套件，并与本机 `NodeExecutionEnv` 做差分对比；SSH 测试覆盖主机密钥与部署；守护进程的 Rust 代码另有自己的单元测试。', 'The TypeScript tests run durable\'s execution-environment conformance suite and diff the results against the local `NodeExecutionEnv`; the SSH tests cover host keys and deployment; the daemon\'s Rust code has its own unit tests.'), n_env)
    build_deep('telemetry', deep_telemetry, [('sec', 'tel-arch'), ('api', 'api'), ('sec', 'tel-model'), ('sec', 'tel-lifecycle'), ('sec', 'tel-contract'), ('sec', 'tel-memory'),
               ('sec', 'tel-schema'), ('sec', 'tel-typed'), ('sec', 'tel-pi'), ('ext', 'ext'), ('tests', 'tests'), ('xref', 'xref')],
               api_section_telemetry, ('两个测试文件：conformance.test.ts 把 9 个一致性用例跑在 InMemoryTelemetryContext 上，并检查快照是分离的；telemetry.test.ts 覆盖 schema 的类型推导（9 处 @ts-expect-error）、多 schema 启动器的父子绑定与 NOOP 上下文。pi-ai 另有 telemetry-options.test.ts 检查 telemetryContext 在每条分派路径上不变。', 'Two test files: conformance.test.ts runs the 9 conformance cases against InMemoryTelemetryContext and checks that snapshots are detached; telemetry.test.ts covers schema type inference (9 @ts-expect-error lines), parent binding in multi-schema starters, and the NOOP context. pi-ai adds telemetry-options.test.ts, which checks that telemetryContext survives every dispatch path.'), n_te)
    build_deep('evals', deep_evals, [('sec', 'ev-arch'), ('api', 'api'), ('sec', 'ev-suites'), ('sec', 'ev-pipeline'), ('sec', 'ev-plan'), ('sec', 'ev-docker'),
               ('sec', 'ev-sandbox'), ('sec', 'ev-harness'), ('sec', 'ev-report'), ('ext', 'ext'), ('tests', 'tests'), ('xref', 'xref')],
               api_section_evals, ('六个测试文件只测运行器本身，不调用模型：report.test.ts（12 个用例）覆盖每一种结果分类与会话快照；harness.test.ts（10）覆盖隔离环境、提示词校验与剪掉 <docs>；configured-runtime.test.ts（8）覆盖评分器读取的运行时状态；acme-server.test.ts（5）覆盖夹具服务器；comparison.test.ts（4）覆盖配对、阻塞与报告格式；plan.test.ts（4）覆盖任务展开与身份校验。评测本身（*.eval.ts）不计入。', 'Six test files test only the runner and never call a model: report.test.ts (12 cases) covers every outcome classification and the session snapshot; harness.test.ts (10) covers the isolated environment, prompt verification and cutting <docs>; configured-runtime.test.ts (8) covers the runtime state judges read; acme-server.test.ts (5) covers the fixture server; comparison.test.ts (4) covers pairing, blocking and report formatting; plan.test.ts (4) covers task expansion and identity checks. The evals themselves (*.eval.ts) are not counted.'), n_ev)
    build_deep('p4', deep_p4, [('sec', 'p4-arch'), ('api', 'api'), ('sec', 'p4-cmd'), ('sec', 'p4-worker'), ('sec', 'p4-plugins'),
               ('sec', 'p4-paths'), ('sec', 'p4-stack'), ('sec', 'p4-apps'), ('sec', 'p4-trust'), ('ext', 'ext'), ('tests', 'tests'), ('xref', 'xref')],
               api_section_p4, ('测试在 apps/p4/test，覆盖 base 与整机：单进程里的宿主拓扑，以及带真实 worker 进程的端到端。插件也可以用 /v1/testing 的 testPlugin 与 testServer。', 'Tests live in apps/p4/test and cover the base and the whole app: host topology in one process, and end-to-end runs with real worker processes. A plugin can also use testPlugin and testServer from /v1/testing.'), n_p4)
    for p in PK:
        if p['status'] == 'planned': build_stub(p['slug'])
    render_deck('slides.html')
    build_hub(len(SLIDES)); build_roadmap()
    import arch, lobby
    arch.build(sys.modules[__name__])
    lobby.build(sys.modules[__name__], len(SLIDES))
    dest = OUT / 'code' / 'v1.1.0'
    dest.parent.mkdir(parents=True, exist_ok=True)
    if snap_hold and Path(snap_hold).exists():
        if dest.exists(): shutil.rmtree(dest)
        shutil.copytree(snap_hold, dest)
    else:
        snapshot.archive_from_tag('v1.1.0', dest)
    snapshot.patch_tree(dest, 'v1.1.0')
    write_redirects()
    import blog
    blog.generate(sys.modules[__name__])
    latest_pages = [r for r in PAGES if r.startswith(CODE + '/') or r.startswith('arch/') or r in ('index.html', 'slides.html')]
    text = ''.join((OUT / r).read_text() for r in latest_pages) + ''.join(p.read_text() for p in (OUT / 'assets').glob('*.js'))
    assert 'v1.10.0' in text
    for gone in ('packages/protocol/', 'packages/client/', 'packages/server/'):
        assert gone not in text, gone
    n = build_fonts(text)
    for rel in snapshot.snapshot_pages(OUT):
        if rel not in PAGES: PAGES.append(rel)
    (OUT / 'assets/pages.json').write_text(json.dumps(PAGES, indent=1))
    print('built', OUT, 'pages', len(PAGES), FACTS, 'figs', len(FIGS), 'cjk glyphs', n, 'ref', REF, SHORT)

if __name__ == '__main__': main()
