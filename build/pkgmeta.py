"""Registry of all workspace packages. Mechanical facts come from package.json at build time; status/prose is editorial."""
import json
from pathlib import Path
SRC = Path('/workspace/pi-src')

# slug -> (dir, layer, status, zh blurb, en blurb [None = package.json description], group)
# status: done = full deep dive · partial = hosts moved v1 sections, deep dive planned · planned = generated stub
PKGS = [
 ('agent-core',   'agent',        'agent',  'done',    '通用 Agent：状态、事件循环、工具执行与钩子', None, 'core'),
 ('pi-ai',        'ai',           'ai',     'done',    '统一的 LLM API：模型目录、认证、44 个 provider 模块、事件流', None, 'core'),
 ('coding-agent', 'coding-agent', 'coding', 'done',    '编码智能体 CLI：工具、会话树、压缩、扩展与运行模式（不依赖 durable）', None, 'core'),
 ('tui',          'tui',          'tui',    'done',    '差分渲染的终端 UI 库', None, 'core'),
 ('mcp',          'mcp',          'ext',    'done',    '独立的 Model Context Protocol 客户端', None, 'capabilities'),
 ('codemode',     'codemode',     'ext',    'done',    '沙箱化 JavaScript 执行：唯一能力是调用注入的工具', None, 'capabilities'),
 ('schema',       'schema',       'infra',  'done',    '不使用 eval 的 JSON Schema 构建器与校验器', 'JSON Schema builders and validation without eval', 'capabilities'),
 ('telemetry',    'telemetry',    'infra',  'done'   , '与厂商无关的遥测契约与类型化 schema 工具', None, 'capabilities'),
 ('chord',        'chord',        'infra',  'done'   , '跨进程对象运行时：契约、文档、链接与可热重载的插件', None, 'runtime'),
 ('durable',      'durable',      'infra',  'done'   , '持久化的会话、任务与文档运行时（分组提交）', None, 'runtime'),
 ('env',          'env',          'infra',  'done'   , 'Pi Durable 的远程执行环境（经 SSH 部署的小型守护进程）', None, 'runtime'),
 ('evals',        'evals',        'infra',  'done',    '私有包：行为评测与成对的文档提升对比（Docker 隔离）', 'Private package: behavioural evals and paired documentation-lift comparisons (Docker-isolated)', 'tooling'),
 ('p4',           'p4',           'modes',  'done',    '每人一个 Pi：本机服务器、每会话一个 worker、插件 facet', 'One Pi per person: a local server, one worker per session, plugin facets', 'apps', 'apps'),
]
GROUP_NAME = {'core': ('核心栈', 'Core stack'), 'capabilities': ('能力包', 'Capabilities'), 'runtime': ('持久化与运行时', 'Durable runtime'),
              'apps': ('应用', 'Apps'), 'tooling': ('工具链', 'Tooling')}
# Four architectural lines for the Source Reference index. Order is the reading order.
ARCH_LINES = [
    ('base', ('共享底座', 'Shared Base'),
     ('两条运行时都用的库，不是第三条产品线。', 'Libraries both runtimes use; not a third product line.'),
     ['pi-ai', 'schema', 'codemode', 'mcp', 'telemetry']),
    ('cli', ('CLI 线', 'CLI Line'),
     ('单进程终端代理：coding-agent、agent-core、tui。', 'Single-process terminal agent: coding-agent, agent-core, tui.'),
     ['agent-core', 'tui', 'coding-agent']),
    ('platform', ('平台线', 'Platform Line'),
     ('Durable 与 Chord，以及建在它们上面的 apps/p4（v1.11.0 起改名为 apps/roam / Pi Roam）。',
      'Durable and Chord, plus apps/p4 built on them (renamed to apps/roam / Pi Roam in v1.11.0).'),
     ['durable', 'chord', 'p4']),
    ('eng', ('工程与评测', 'Engineering & Evals'),
     ('远程执行环境与行为评测。', 'Remote execution environments and behavioural evals.'),
     ['env', 'evals']),
]
# slug -> (line id, architecture concept path under site root, concept title)
ARCH_CONCEPT = {
    'pi-ai': ('base', 'arch/index.html', ('三大框架', 'Three frameworks')),
    'schema': ('base', 'arch/index.html', ('三大框架', 'Three frameworks')),
    'codemode': ('base', 'arch/tools/index.html', ('工具与执行', 'Tools & Execution')),
    'mcp': ('base', 'arch/tools/index.html', ('工具与执行', 'Tools & Execution')),
    'telemetry': ('base', 'arch/index.html', ('三大框架', 'Three frameworks')),
    'agent-core': ('cli', 'arch/tools/index.html', ('工具与执行', 'Tools & Execution')),
    'tui': ('cli', 'arch/index.html#cli', ('Pi CLI', 'Pi CLI')),
    'coding-agent': ('cli', 'arch/session/index.html', ('会话与状态', 'Session & State')),
    'durable': ('platform', 'arch/session/index.html', ('会话与状态', 'Session & State')),
    'chord': ('platform', 'arch/extensions/index.html', ('扩展与进程', 'Extensions & Processes')),
    'p4': ('platform', 'arch/collab/index.html', ('协作与权限', 'Collaboration & Roles')),
    'env': ('eng', 'arch/index.html#roam', ('Pi Roam', 'Pi Roam')),
    'evals': ('eng', 'arch/index.html', ('三大框架', 'Three frameworks')),
}
LINE_BY_ID = {lid: (name, blurb, slugs) for lid, name, blurb, slugs in ARCH_LINES}
STATUS_NAME = {'done': ('已完成', 'Done'), 'partial': ('部分完成', 'Partial'), 'planned': ('计划中', 'Planned')}

def load():
    out = []
    by_npm = {}
    for row in PKGS:
        slug, d, layer, status, zh, en, group = row[:7]
        root = row[7] if len(row) > 7 else 'packages'
        j = json.loads((SRC / root / d / 'package.json').read_text())
        deps = sorted(k for k in j.get('dependencies', {}) if k.startswith('@earendil-works/'))
        dev = sorted(k for k in j.get('devDependencies', {}) if k.startswith('@earendil-works/'))
        ex = j.get('exports'); exports = [k for k in ex] if isinstance(ex, dict) else []
        exports = [e for e in exports if e != './package.json']
        b = j.get('bin'); bins = list(b) if isinstance(b, dict) else ([j['name'].split('/')[-1]] if b else [])
        p = dict(slug=slug, dir=d, root=root, layer=layer, status=status, group=group, npm=j['name'], version=j.get('version'), private=j.get('private', False),
                 desc=(zh, en or j.get('description') or ''), deps=deps, dev=dev, exports=exports, bins=bins,
                 ext_deps=sorted(k for k in j.get('dependencies', {}) if not k.startswith('@earendil-works/')))
        out.append(p); by_npm[p['npm']] = p
    for p in out:
        p['dep_slugs'] = [by_npm[n]['slug'] for n in p['deps'] if n in by_npm]
        p['dev_slugs'] = [by_npm[n]['slug'] for n in p['dev'] if n in by_npm]
    for p in out:
        p['dependents'] = [q['slug'] for q in out if p['slug'] in q['dep_slugs']]
        p['dev_dependents'] = [q['slug'] for q in out if p['slug'] in q['dev_slugs']]
    dirs = sorted(x.name for x in (SRC / 'packages').iterdir() if (x / 'package.json').exists())
    assert sorted(p['dir'] for p in out if p['root'] == 'packages') == dirs, ('package list drifted', dirs)
    app_dirs = sorted(x.name for x in (SRC / 'apps').iterdir() if (x / 'package.json').exists())
    assert set(p['dir'] for p in out if p['root'] == 'apps') <= set(app_dirs), ('app list drifted', app_dirs)
    return out

# The per-package template every deep dive follows (also rendered on the roadmap and stub pages).
TEMPLATE = [
 ('overview', ('概览', 'Overview'), ('定位、依赖、规模、一句话结论', 'role, deps, size, one-line takeaway')),
 ('api', ('公共 API', 'Public API'), ('导出路径与导出符号（逐行链接）', 'export paths and exported symbols (line-linked)')),
 ('arch', ('内部架构图', 'Internal architecture'), ('模块 / 文件之间的结构', 'structure between modules and files')),
 ('flows', ('关键流程', 'Key flows'), ('时序、状态机、数据流', 'sequences, state machines, data flow')),
 ('types', ('数据类型', 'Data types'), ('核心接口与它们的关系', 'core interfaces and how they relate')),
 ('ext', ('扩展点', 'Extension points'), ('宿主可以替换或注入的地方', 'where a host can plug in or replace behaviour')),
 ('files', ('关键文件', 'Key files'), ('链接到 v1.10.0 的具体行', 'links to exact lines at v1.10.0')),
 ('tests', ('测试', 'Tests'), ('测试文件与用例数', 'test files and case counts')),
 ('xref', ('交叉链接', 'Cross-links'), ('相关包与相关章节', 'related packages and sections')),
]
