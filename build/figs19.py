"""Version-independent architecture diagrams (fw_*). Conceptual layouts; no source line numbers."""
from svgkit import Fig
from figs import reg


@reg
def fw_fork():
    f = Fig('fw_fork', 1120, 640, ('Pi CLI 与 Pi Roam：两条并行运行时，只共享底层',
                                   'Pi CLI and Pi Roam: two parallel runtimes sharing only the base'))
    f.group(16, 16, 532, 292, 'coding', ('Pi CLI', 'Pi CLI'), ('packages/coding-agent', 'packages/coding-agent'),
            'terminal', title_mono=False, gid='cli')
    f.group(572, 16, 532, 292, 'modes', ('Pi Roam', 'Pi Roam'), ('apps/roam · 原 apps/p4', 'apps/roam · formerly apps/p4'),
            'cloud', title_mono=False, gid='roam')
    f.node('ca', 36, 64, 240, 56, 'coding', 'pi-coding-agent', ('命令 pi · AgentSession', 'the pi command · AgentSession'),
           'terminal', strong=True, tsize=13, ssize=11)
    f.node('ag', 36, 140, 240, 48, 'agent', 'pi-agent-core', ('内存循环 runLoop()', 'in-memory runLoop()'), 'loop', tsize=13, ssize=11)
    f.node('tui', 36, 208, 240, 48, 'tui', 'pi-tui', ('终端差分渲染', 'terminal differential render'), 'monitor', tsize=13, ssize=11)
    f.node('noc', 300, 140, 224, 116, 'err', ('不依赖', 'Does not use'), ('pi-durable · chord', 'pi-durable · chord'),
           'x', mono=False, tsize=14, ssize=12)
    f.node('ro', 592, 64, 240, 56, 'modes', 'apps/roam', ('命令 pi-roam · 每人一个 Pi', 'pi-roam · one Pi per person'),
           'cloud', strong=True, tsize=13, ssize=11)
    f.node('du', 592, 140, 240, 48, 'agent', 'pi-durable', ('可恢复状态机', 'resumable state machine'), 'db', tsize=13, ssize=11)
    f.node('ch', 592, 208, 240, 48, 'infra', 'chord', ('跨进程插件宿主', 'cross-process plugin host'), 'hub', tsize=13, ssize=11)
    f.node('nor', 856, 140, 224, 116, 'err', ('不依赖', 'Does not use'), ('pi-agent-core · pi-tui', 'pi-agent-core · pi-tui'),
           'x', mono=False, tsize=14, ssize=12)
    f.edge([f.P('ca', 'bottom'), f.P('ag', 'top')], 'ca', 'ag', 'main', 'coding', flow=True)
    f.edge([f.P('ag', 'bottom'), f.P('tui', 'top')], 'ag', 'tui', 'dep')
    f.edge([f.P('ro', 'bottom'), f.P('du', 'top')], 'ro', 'du', 'main', 'modes', flow=True)
    f.edge([f.P('du', 'bottom'), f.P('ch', 'top')], 'du', 'ch', 'main', 'agent')
    f.group(16, 332, 1088, 196, 'ai', ('共享底层', 'Shared base'), ('两条线都用，但互不调用对方的运行时',
                                                                  'used by both lines; neither calls the other runtime'),
            'layers', title_mono=False, gid='base')
    f.node('ai', 48, 384, 320, 72, 'ai', 'pi-ai', ('统一模型 API', 'unified model API'), 'spark', strong=True, tsize=15, ssize=12)
    f.node('cm', 400, 384, 320, 72, 'ext', 'pi-codemode', ('沙箱脚本调用工具', 'sandboxed scripts call tools'), 'code', strong=True, tsize=15, ssize=12)
    f.node('sch', 752, 384, 320, 72, 'infra', 'pi-schema', ('JSON Schema', 'JSON Schema'), 'braces', strong=True, tsize=15, ssize=12)
    f.edge([(156, 308), (156, 332), (208, 332), (208, 384)], 'tui', 'ai', 'dep', r=8)
    f.edge([(712, 308), (712, 332), (560, 332), (560, 384)], 'ch', 'cm', 'dep', r=8)
    f.text(48, 484, ('CLI 还用 mcp、telemetry 等能力包；Roam 还用 pi-env、pi-mcp。分叉点是运行时，不是这些共享库。',
                     'The CLI also uses mcp, telemetry and other capability packages; Roam also uses pi-env and pi-mcp. The fork is the runtime, not these shared libraries.'),
           12, 500, cls='muted', layer='label')
    f.legend(24, 600, [('main', ('本线主路径', 'this line\'s path')), ('dep', ('依赖', 'depends on')),
                       ('layer:coding', 'Pi CLI'), ('layer:modes', 'Pi Roam'), ('layer:ai', ('共享底层', 'shared base'))])
    return f


@reg
def fw_cli():
    f = Fig('fw_cli', 1120, 560, ('Pi CLI：单进程本地终端编码代理',
                                 'Pi CLI: a single-process local terminal coding agent'))
    f.node('user', 24, 48, 160, 64, 'modes', ('人', 'Person'), ('终端', 'terminal'), 'user', mono=False, tsize=15, ssize=12)
    f.node('tui', 220, 48, 200, 64, 'tui', 'pi-tui', ('按键 → 一帧', 'keys → one frame'), 'monitor', strong=True, tsize=14, ssize=11)
    f.node('ca', 456, 48, 240, 64, 'coding', 'coding-agent', ('AgentSession · 工具', 'AgentSession · tools'), 'terminal', strong=True, tsize=14, ssize=11)
    f.node('ag', 732, 48, 364, 64, 'agent', 'pi-agent-core', ('内存里的 runLoop()', 'runLoop() in memory'), 'loop', strong=True, tsize=14, ssize=11)
    f.edge([f.P('user', 'right'), f.P('tui', 'left')], 'user', 'tui', 'main', 'modes', flow=True)
    f.edge([f.P('tui', 'right'), f.P('ca', 'left')], 'tui', 'ca', 'main', 'tui', flow=True)
    f.edge([f.P('ca', 'right'), f.P('ag', 'left')], 'ca', 'ag', 'main', 'coding', flow=True)
    f.group(16, 148, 1088, 248, 'ai', ('一次提示里会碰到的能力', 'Capabilities one prompt may touch'), None, 'spark', title_mono=False)
    f.node('ai', 40, 204, 240, 72, 'ai', 'pi-ai', ('模型流', 'model stream'), 'spark', tsize=14, ssize=12)
    f.node('tools', 304, 204, 240, 72, 'coding', ('本地工具', 'Local tools'), ('read · bash · edit · write', 'read · bash · edit · write'),
           'tool', mono=False, tsize=14, ssize=12)
    f.node('mcp', 568, 204, 240, 72, 'ext', 'pi-mcp', ('MCP 客户端', 'MCP client'), 'plug', tsize=14, ssize=12)
    f.node('cm', 832, 204, 248, 72, 'ext', 'pi-codemode', ('沙箱 JS', 'sandboxed JS'), 'code', tsize=14, ssize=12)
    f.node('jsonl', 304, 300, 512, 68, 'infra', ('本地 JSONL 会话树', 'Local JSONL session tree'),
           ('进程退出后，会话在磁盘上；循环本身不跨崩溃恢复', 'the session is on disk after exit; the loop itself does not resume a crash'),
           'file', mono=False, tsize=14, ssize=11)
    f.edge([(914, 112), (914, 148), (160, 148), (160, 204)], 'ag', 'ai', 'dep', r=8)
    f.edge([(914, 112), (914, 168), (424, 168), (424, 204)], 'ag', 'tools', 'main', 'coding', flow=True, r=8)
    f.edge([(914, 112), (914, 168), (688, 168), (688, 204)], 'ag', 'mcp', 'dep', r=8)
    f.edge([(914, 112), (914, 168), (956, 168), (956, 204)], 'ag', 'cm', 'dep', r=8)
    f.edge([(424, 276), (424, 300)], 'tools', 'jsonl', 'dep')
    f.text(40, 430, ('没有 pi-durable，也没有 chord。会话是 JSONL 树；压缩、分支、扩展都挂在 AgentSession 上。',
                     'No pi-durable and no chord. The session is a JSONL tree; compaction, branching and extensions hang off AgentSession.'),
           12.5, 520, cls='muted', layer='label')
    f.text(40, 456, ('启动成本低：一个进程、一个终端。适合一个人在本机改代码。',
                     'Low start-up cost: one process, one terminal. Built for one person editing code on this machine.'),
           12.5, 520, cls='strongt', layer='label')
    f.legend(24, 520, [('main', ('一次提示', 'one prompt')), ('dep', ('调用', 'call')),
                       ('layer:coding', 'coding-agent'), ('layer:agent', 'agent-core'), ('layer:tui', 'tui')])
    return f


@reg
def fw_durable():
    f = Fig('fw_durable', 1120, 680, ('Pi Durable：可崩溃恢复的事务状态机',
                                     'Pi Durable: a crash-recoverable transactional state machine'))
    f.node('sub', 24, 40, 200, 64, 'modes', 'submit / abort', ('准入或中止', 'admit or abort'), 'inbox', strong=True, tsize=14, ssize=11)
    f.node('tx', 260, 40, 220, 64, 'coding', 'Tx / commit', ('原子提交', 'atomic commit'), 'check', strong=True, tsize=14, ssize=11)
    f.node('schd', 516, 40, 220, 64, 'agent', ('Scheduler', 'Scheduler'), ('任务所有权与恢复', 'task ownership and recovery'),
           'cpu', mono=False, strong=True, tsize=14, ssize=11)
    f.node('gen', 772, 40, 324, 64, 'ai', ('Generation & Tools', 'Generation & Tools'), ('模型回合与工具调用', 'model turns and tool calls'),
           'spark', mono=False, tsize=14, ssize=11)
    f.edge([f.P('sub', 'right'), f.P('tx', 'left')], 'sub', 'tx', 'main', 'modes', flow=True)
    f.edge([f.P('tx', 'right'), f.P('schd', 'left')], 'tx', 'schd', 'main', 'coding', flow=True)
    f.edge([f.P('schd', 'right'), f.P('gen', 'left')], 'schd', 'gen', 'main', 'agent', flow=True)
    f.group(16, 132, 1088, 168, 'infra', ('可插拔存储', 'Pluggable storage'), ('同一套 Storage 契约', 'one Storage contract'),
            'db', title_mono=False)
    stores = [
        ('mem', 36, 'Memory', ('不落盘', 'in memory')),
        ('jsonl', 248, 'JSONL', ('追加文件', 'append-only files')),
        ('sqln', 460, ('Node SQLite', 'Node SQLite'), ('一个库文件', 'one database file')),
        ('sqlc', 672, ('CF SQLite', 'CF SQLite'), ('Durable Object', 'Durable Object')),
        ('idb', 884, 'IndexedDB', ('浏览器', 'browser')),
    ]
    for nid, x, title, sub in stores:
        f.node(nid, x, 184, 196, 88, 'infra', title, sub, 'db', mono=True, tsize=13, ssize=11)
    f.node('chordst', 36, 316, 1048, 52, 'infra', 'Chord Store', ('文档与复制状态走 chord 的 store；会话提交仍经 Durable 的 Storage',
                                                                'documents and replicated state use chord\'s store; conversation commits still go through Durable Storage'),
           'hub', tsize=14, ssize=11)
    f.edge([(370, 104), (370, 132)], 'tx', 'sqln', 'dep')
    f.group(16, 392, 1088, 196, 'ext', ('Park / Replay', 'Park / Replay'), ('等待时不占进程', 'waiting holds no process'),
            'clock', title_mono=False)
    f.node('park', 36, 444, 340, 112, 'ext', ('工具 park', 'Tool park'),
           ('{ kind: "wait" } 或 sleep', '{ kind: "wait" } or sleep'), 'clock', mono=False, tsize=14, ssize=12)
    f.node('cmpark', 400, 444, 340, 112, 'coding', 'checkPark()',
           ('只等已 park 的调用时停掉 VM', 'parked calls only: stop the VM'),
           'code', tsize=14, ssize=11)
    f.node('wake', 764, 444, 316, 112, 'agent', ('Replay', 'Replay'),
           ('子调用结束后重放再继续', 'sub-call ends: replay, continue'),
           'loop', mono=False, tsize=14, ssize=11)
    f.edge([f.P('park', 'right'), f.P('cmpark', 'left')], 'park', 'cmpark', 'main', 'ext', flow=True)
    f.edge([f.P('cmpark', 'right'), f.P('wake', 'left')], 'cmpark', 'wake', 'main', 'coding', flow=True)
    f.legend(24, 640, [('main', ('提交与恢复', 'commit and resume')), ('dep', ('写入存储', 'write storage')),
                       ('layer:ext', 'park'), ('layer:infra', ('存储', 'storage'))])
    return f


@reg
def fw_roam():
    f = Fig('fw_roam', 1120, 680, ('Pi Roam：自托管的多人代理平台',
                                  'Pi Roam: a self-hosted multiplayer agent platform'))
    f.node('hum', 24, 40, 200, 64, 'modes', ('人 · 浏览器', 'People · browser'), ('本机 / 隧道 / Radius', 'local / tunnel / Radius'),
           'user', mono=False, tsize=14, ssize=11)
    f.node('host', 260, 40, 280, 64, 'infra', 'Chord host', ('热重载 · RPC · delta', 'hot reload · RPC · delta'),
           'hub', strong=True, tsize=14, ssize=11)
    f.node('wk', 576, 40, 250, 64, 'agent', ('会话 worker', 'Session worker'), ('plugins/harness', 'plugins/harness'),
           'terminal', mono=False, strong=True, tsize=14, ssize=11)
    f.node('dur', 862, 40, 234, 64, 'coding', 'pi-durable', ('每会话一份运行时', 'one runtime per session'),
           'db', strong=True, tsize=14, ssize=11)
    f.edge([f.P('hum', 'right'), f.P('host', 'left')], 'hum', 'host', 'main', 'modes', flow=True)
    f.edge([f.P('host', 'right'), f.P('wk', 'left')], 'host', 'wk', 'main', 'infra', flow=True)
    f.edge([f.P('wk', 'right'), f.P('dur', 'left')], 'wk', 'dur', 'main', 'agent', flow=True)
    f.group(16, 132, 1088, 200, 'modes', ('一切皆插件', 'Everything is a plugin'), ('基座之外都在 plugins/', 'beyond the base, everything lives in plugins/'),
            'layers', title_mono=False)
    plugs = [
        ('th', 36, 'things', ('人与代理同一角色', 'people and agents')),
        ('env', 248, 'environments', ('This device · SSH', 'This device · SSH')),
        ('cod', 460, 'coding', ('项目与会话', 'projects and sessions')),
        ('md', 672, 'markdown', ('文档插件', 'document plugin')),
        ('cv', 884, 'canvas', ('共享画板', 'shared boards')),
    ]
    for nid, x, title, sub in plugs:
        f.node(nid, x, 184, 196, 64, 'modes', title, sub, 'box', tsize=13, ssize=10)
    f.node('term', 248, 264, 196, 48, 'ext', 'terminals', ('机器上的终端', 'terminals on a machine'), 'monitor', tsize=13, ssize=11)
    f.node('vcs', 460, 264, 196, 48, 'ext', 'vcs', ('评审与 diff', 'review and diffs'), 'diff', tsize=13, ssize=11)
    f.node('rad', 672, 264, 408, 48, 'ai', ('可选 Radius Roaming', 'optional Radius Roaming'),
           ('主人打开后，经 Radius 远程进入这个 Pi', 'once the owner turns it on, reach this Pi through Radius'),
           'globe', mono=False, tsize=13, ssize=11)
    f.group(16, 356, 1088, 220, 'infra', ('角色对人和代理是同一套', 'One role ladder for people and agents'), None, 'key', title_mono=False)
    roles = [
        ('rv', 36, 'Viewer', ('只读', 'read')),
        ('rp', 304, 'Participant', ('参与，少改配置', 'take part, little config')),
        ('re', 572, 'Editor', ('改这个地方的内容', 'edit this place')),
        ('ra', 840, 'Admin', ('分享、角色、插件', 'share, roles, plugins')),
    ]
    for nid, x, title, sub in roles:
        f.node(nid, x, 412, 244, 72, 'infra', title, sub, 'user', mono=False, tsize=15, ssize=12)
    f.edge([f.P('rv', 'right'), f.P('rp', 'left')], 'rv', 'rp', 'dep')
    f.edge([f.P('rp', 'right'), f.P('re', 'left')], 'rp', 're', 'dep')
    f.edge([f.P('re', 'right'), f.P('ra', 'left')], 're', 'ra', 'dep')
    f.text(36, 516, ('会话里的代理是自己会话的 Editor，对上面传下来的东西最多是 Participant。',
                     'A session\'s agents are Editor of their own session, and at most Participant on what comes from above.'),
           12.5, 520, cls='muted', layer='label')
    f.legend(24, 640, [('main', ('一次打开', 'one open')), ('dep', ('角色升高', 'role increases')),
                       ('layer:modes', 'Roam'), ('layer:infra', 'Chord · roles'), ('layer:agent', 'worker')])
    return f


@reg
def fw_planes():
    f = Fig('fw_planes', 1120, 720, ('两个平面、两条运行时',
                                    'Two planes and two runtime lines'))
    f.group(16, 16, 1088, 168, 'coding', ('两个阅读平面', 'Two reading planes'),
            ('概念不绑版本；源码按快照切换', 'concepts stay versionless; source switches by snapshot'),
            'layers', title_mono=False, gid='planes')
    f.node('archp', 40, 64, 500, 96, 'coding', ('架构篇  /arch/', 'Architecture  /arch/'),
           ('心智模型、机制、演进 · 不写行号', 'mental models, mechanisms, evolution · no line numbers'),
           'layers', mono=False, strong=True, tsize=15, ssize=12)
    f.node('codep', 580, 64, 500, 96, 'agent', ('源码篇  /code/<version>/', 'Source  /code/<version>/'),
           ('按快照对照实现 · 版本切换只在这里', 'read the implementation by snapshot · switch versions here'),
           'file', mono=False, strong=True, tsize=15, ssize=12)
    f.group(16, 204, 532, 292, 'coding', ('Pi CLI', 'Pi CLI'), ('packages/coding-agent', 'packages/coding-agent'),
            'terminal', title_mono=False, gid='cli')
    f.group(572, 204, 532, 292, 'modes', ('Pi Roam', 'Pi Roam'), ('apps/roam · 原 apps/p4', 'apps/roam · formerly apps/p4'),
            'cloud', title_mono=False, gid='roam')
    f.node('ca', 36, 252, 240, 56, 'coding', 'pi-coding-agent', ('命令 pi · AgentSession', 'the pi command · AgentSession'),
           'terminal', strong=True, tsize=13, ssize=11)
    f.node('ag', 36, 324, 240, 48, 'agent', 'pi-agent-core', ('内存循环', 'in-memory loop'), 'loop', tsize=13, ssize=11)
    f.node('tui', 36, 388, 240, 48, 'tui', 'pi-tui', ('终端差分渲染', 'terminal differential render'), 'monitor', tsize=13, ssize=11)
    f.node('noc', 300, 324, 224, 112, 'err', ('不依赖', 'Does not use'), ('pi-durable · chord', 'pi-durable · chord'),
           'x', mono=False, tsize=14, ssize=12)
    f.node('ro', 592, 252, 240, 56, 'modes', 'apps/roam', ('每人一个 Pi', 'one Pi per person'),
           'cloud', strong=True, tsize=13, ssize=11)
    f.node('du', 592, 324, 240, 48, 'agent', 'pi-durable', ('可恢复状态机', 'resumable state machine'), 'db', tsize=13, ssize=11)
    f.node('ch', 592, 388, 240, 48, 'infra', 'chord', ('跨进程插件宿主', 'cross-process plugin host'), 'hub', tsize=13, ssize=11)
    f.node('nor', 856, 324, 224, 112, 'err', ('不依赖', 'Does not use'), ('pi-agent-core · pi-tui', 'pi-agent-core · pi-tui'),
           'x', mono=False, tsize=14, ssize=12)
    f.edge([f.P('ca', 'bottom'), f.P('ag', 'top')], 'ca', 'ag', 'main', 'coding', flow=True)
    f.edge([f.P('ag', 'bottom'), f.P('tui', 'top')], 'ag', 'tui', 'dep')
    f.edge([f.P('ro', 'bottom'), f.P('du', 'top')], 'ro', 'du', 'main', 'modes', flow=True)
    f.edge([f.P('du', 'bottom'), f.P('ch', 'top')], 'du', 'ch', 'main', 'agent')
    f.group(16, 516, 1088, 140, 'ai', ('共享底座', 'Shared Base'),
            ('ai · schema · codemode · mcp · telemetry', 'ai · schema · codemode · mcp · telemetry'),
            'layers', title_mono=False, gid='base')
    f.node('ai', 40, 560, 196, 72, 'ai', 'pi-ai', ('统一模型 API', 'unified model API'), 'spark', tsize=13, ssize=11)
    f.node('sch', 252, 560, 196, 72, 'infra', 'pi-schema', ('JSON Schema', 'JSON Schema'), 'braces', tsize=13, ssize=11)
    f.node('cm', 464, 560, 196, 72, 'ext', 'pi-codemode', ('沙箱脚本', 'sandboxed scripts'), 'code', tsize=13, ssize=11)
    f.node('mcp', 676, 560, 196, 72, 'ext', 'pi-mcp', ('MCP 客户端', 'MCP client'), 'plug', tsize=13, ssize=11)
    f.node('tel', 888, 560, 192, 72, 'infra', 'telemetry', ('遥测契约', 'telemetry contract'), 'stream', tsize=13, ssize=11)
    f.legend(24, 680, [('layer:coding', ('架构篇', 'Architecture')), ('layer:agent', ('源码篇', 'Source')),
                       ('layer:ai', ('共享底座', 'shared base'))])
    return f


@reg
def fw_session():
    f = Fig('fw_session', 1120, 560, ('会话与状态：JSONL 树对照事务状态机',
                                    'Session and state: a JSONL tree versus a transactional state machine'))
    f.group(16, 16, 532, 460, 'coding', ('Pi CLI', 'Pi CLI'), ('本地 JSONL 会话树', 'local JSONL session tree'),
            'file', title_mono=False, gid='cli')
    f.group(572, 16, 532, 460, 'agent', ('Pi Durable', 'Pi Durable'), ('事务状态机', 'transactional state machine'),
            'db', title_mono=False, gid='dur')
    f.node('js', 40, 68, 484, 72, 'coding', ('追加 JSONL', 'Append JSONL'),
           ('进程退出后文件还在；循环本身不跨崩溃续跑', 'the file remains after exit; the loop itself does not resume a crash'),
           'file', mono=False, strong=True, tsize=14, ssize=12)
    f.node('tree', 40, 164, 484, 72, 'infra', ('会话树：分支、压缩、替换', 'Session tree: branch, compact, replace'),
           ('条目挂在 AgentSession 上', 'entries hang off AgentSession'),
           'branch', mono=False, tsize=14, ssize=12)
    f.node('one', 40, 260, 484, 72, 'tui', ('一个人、一个进程', 'One person, one process'),
           ('没有 Tx / commit，也没有可插拔存储', 'no Tx / commit and no pluggable storage'),
           'user', mono=False, tsize=14, ssize=12)
    f.node('tx', 596, 68, 484, 72, 'coding', 'Tx / commit',
           ('先提交再展示；崩溃后从最后一次提交恢复', 'commit before show; resume from the last commit after a crash'),
           'check', strong=True, tsize=14, ssize=12)
    f.node('st', 596, 164, 484, 72, 'infra', ('可插拔存储', 'Pluggable storage'),
           ('Memory · JSONL · SQLite · IndexedDB · Chord Store', 'Memory · JSONL · SQLite · IndexedDB · Chord Store'),
           'db', mono=False, tsize=14, ssize=12)
    f.node('docs', 596, 260, 484, 72, 'ext', ('内置文档', 'Built-in documents'),
           ('会话之外的文档事务走同一套提交', 'document transactions outside the session use the same commit path'),
           'file', mono=False, tsize=14, ssize=12)
    f.text(40, 380, ('CLI 把会话当成可再打开的文件。', 'The CLI treats the session as a file you can reopen.'),
           13, 500, cls='muted', layer='label')
    f.text(596, 380, ('Durable 把会话当成可恢复的状态机。', 'Durable treats the session as a resumable state machine.'),
           13, 500, cls='muted', layer='label')
    f.legend(24, 520, [('layer:coding', 'Pi CLI'), ('layer:agent', 'Pi Durable')])
    return f


@reg
def fw_tools():
    f = Fig('fw_tools', 1120, 560, ('工具与执行：直接调用对照 Code Mode 与 park',
                                  'Tools and execution: direct calls versus Code Mode and park'))
    f.group(16, 16, 532, 460, 'coding', ('直接工具调用', 'Direct tool calls'),
            ('模型一次点一个工具', 'the model names one tool at a time'),
            'tool', title_mono=False, gid='direct')
    f.group(572, 16, 532, 460, 'ext', ('Code Mode', 'Code Mode'),
            ('沙箱脚本调用注入的工具', 'a sandboxed script calls injected tools'),
            'code', title_mono=False, gid='cm')
    f.node('loop', 40, 68, 484, 72, 'agent', 'runLoop()',
           ('模型 → 工具 → 再模型，都在内存里', 'model → tools → model again, all in memory'),
           'loop', strong=True, tsize=14, ssize=12)
    f.node('loc', 40, 164, 484, 72, 'coding', ('本地工具', 'Local tools'),
           ('read · bash · edit · write · MCP', 'read · bash · edit · write · MCP'),
           'tool', mono=False, tsize=14, ssize=12)
    f.node('wait', 40, 260, 484, 72, 'tui', ('等待时占着进程', 'Waiting holds the process'),
           ('CLI 循环不 park VM', 'the CLI loop does not park a VM'),
           'clock', mono=False, tsize=14, ssize=12)
    f.node('script', 596, 68, 484, 72, 'ext', ('脚本执行', 'Script execution'),
           ('唯一能力是调用注入的工具', 'the only capability is calling injected tools'),
           'code', strong=True, tsize=14, ssize=12)
    f.node('park', 596, 164, 484, 72, 'coding', 'checkPark()',
           ('只等已 park 的子调用时停掉 VM', 'parked sub-calls only: stop the VM'),
           'clock', tsize=14, ssize=12)
    f.node('rep', 596, 260, 484, 72, 'agent', ('Replay', 'Replay'),
           ('子调用结束后重放脚本再继续', 'when a sub-call ends, replay the script and continue'),
           'loop', mono=False, tsize=14, ssize=12)
    f.text(40, 380, ('适合短工具、立刻要结果的回合。', 'Fits short tools and turns that need a result now.'),
           13, 500, cls='muted', layer='label')
    f.text(596, 380, ('适合要等外部事件、又不想占着进程的宿主。', 'Fits a host that must wait without holding a process.'),
           13, 500, cls='muted', layer='label')
    f.legend(24, 520, [('layer:coding', ('直接调用', 'direct calls')), ('layer:ext', 'Code Mode')])
    return f


@reg
def fw_ext():
    f = Fig('fw_ext', 1120, 560, ('扩展与进程：单进程扩展对照 Chord 宿主',
                                'Extensions and processes: in-process CLI extensions versus the Chord host'))
    f.group(16, 16, 532, 460, 'coding', ('CLI 扩展', 'CLI extensions'),
            ('和 AgentSession 同一进程', 'same process as AgentSession'),
            'plug', title_mono=False, gid='cli')
    f.group(572, 16, 532, 460, 'infra', ('Chord 宿主', 'Chord host'),
            ('跨进程插件', 'cross-process plugins'),
            'hub', title_mono=False, gid='chord')
    f.node('api', 40, 68, 484, 72, 'coding', 'ExtensionAPI',
           ('事件、工具、命令都挂在同一进程', 'events, tools and commands hang off the same process'),
           'plug', strong=True, tsize=14, ssize=12)
    f.node('load', 40, 164, 484, 72, 'ext', ('启动时加载', 'Load at start-up'),
           ('热重载不是这条线的默认模型', 'hot reload is not the default model on this line'),
           'bolt', mono=False, tsize=14, ssize=12)
    f.node('rpc1', 40, 260, 484, 72, 'agent', ('可选 RPC 模式', 'Optional RPC mode'),
           ('stdin / stdout 上的命令，仍是一个 CLI 进程', 'commands on stdin / stdout; still one CLI process'),
           'msg', mono=False, tsize=14, ssize=12)
    f.node('host', 596, 68, 484, 72, 'infra', ('插件宿主', 'Plugin host'),
           ('热重载 · 契约 · RPC · delta 同步', 'hot reload · contracts · RPC · delta sync'),
           'hub', strong=True, tsize=14, ssize=12)
    f.node('fac', 596, 164, 484, 72, 'modes', ('Facet 生命周期', 'Facet lifecycle'),
           ('插件可替换、可远程', 'plugins can be replaced and reached remotely'),
           'layers', mono=False, tsize=14, ssize=12)
    f.node('doc', 596, 260, 484, 72, 'agent', ('文档与复制状态', 'Documents and replicated state'),
           ('Chord store 同步 delta，不替代 Durable 提交', 'the Chord store syncs deltas; it does not replace Durable commits'),
           'file', mono=False, tsize=14, ssize=12)
    f.text(40, 380, ('CLI 扩展改的是这一次本地会话。', 'CLI extensions change this local session.'),
           13, 500, cls='muted', layer='label')
    f.text(596, 380, ('Chord 让 Roam 把能力拆成可热重载的进程。', 'Chord lets Roam split capabilities into hot-reloadable processes.'),
           13, 500, cls='muted', layer='label')
    f.legend(24, 520, [('layer:coding', ('CLI 扩展', 'CLI extensions')), ('layer:infra', 'Chord')])
    return f


@reg
def fw_collab():
    f = Fig('fw_collab', 1120, 560, ('协作与权限：单人终端对照 Roam 角色',
                                   'Collaboration and roles: a single-user shell versus Roam roles'))
    f.group(16, 16, 532, 460, 'coding', ('Pi CLI', 'Pi CLI'), ('单人本地 shell', 'single-user local shell'),
            'user', title_mono=False, gid='cli')
    f.group(572, 16, 532, 460, 'modes', ('Pi Roam', 'Pi Roam'), ('每人一个 Pi', 'one Pi per person'),
            'cloud', title_mono=False, gid='roam')
    f.node('me', 40, 68, 484, 72, 'coding', ('一个人、一个终端', 'One person, one terminal'),
           ('信任边界就是这台机器上的用户', 'the trust boundary is the user on this machine'),
           'user', mono=False, strong=True, tsize=14, ssize=12)
    f.node('sh', 40, 164, 484, 72, 'agent', ('完整 shell', 'Full shell'),
           ('工具直接跑在本机', 'tools run directly on this machine'),
           'terminal', mono=False, tsize=14, ssize=12)
    f.node('nop', 40, 260, 484, 72, 'tui', ('没有角色阶梯', 'No role ladder'),
           ('没有 Viewer / Participant / Editor / Admin', 'no Viewer / Participant / Editor / Admin'),
           'key', mono=False, tsize=14, ssize=12)
    f.node('roles', 596, 68, 484, 72, 'infra', ('同一套角色', 'One role ladder'),
           ('人和代理：Viewer / Participant / Editor / Admin', 'people and agents: Viewer / Participant / Editor / Admin'),
           'key', mono=False, strong=True, tsize=14, ssize=12)
    f.node('share', 596, 164, 484, 72, 'modes', ('分享与远程机器', 'Sharing and remote machines'),
           ('This device · SSH · 可选 Radius', 'This device · SSH · optional Radius'),
           'globe', mono=False, tsize=14, ssize=12)
    f.node('alpha', 596, 260, 484, 72, 'err', ('Public Alpha：没有沙箱', 'Public Alpha: no sandbox'),
           ('代理在目标机器上仍有完整 shell 权限', 'agents still have full shell access on the target machines'),
           'shield', mono=False, tsize=14, ssize=12)
    f.text(40, 380, ('CLI 不解决多人协作。', 'The CLI does not try to solve multiplayer collaboration.'),
           13, 500, cls='muted', layer='label')
    f.text(596, 380, ('Roam 用角色约束协作，但 Alpha 还没有沙箱。', 'Roam constrains collaboration with roles; the Alpha still has no sandbox.'),
           13, 500, cls='muted', layer='label')
    f.legend(24, 520, [('layer:coding', 'Pi CLI'), ('layer:modes', 'Pi Roam'), ('layer:err', ('Alpha 限制', 'Alpha caveat'))])
    return f


@reg
def fw_evol():
    f = Fig('fw_evol', 1120, 600, ('架构演进：v1.1 → v1.10 → v1.11',
                                 'Architecture evolution: v1.1 → v1.10 → v1.11'))
    f.group(16, 16, 352, 500, 'tui', ('v1.1.0', 'v1.1.0'), ('远程会话三件套还在', 'the remote-session trio is still here'),
            'queue', title_mono=False, gid='v11')
    f.group(384, 16, 352, 500, 'coding', ('v1.10.0', 'v1.10.0'), ('两条运行时拆开', 'the two runtimes split'),
            'layers', title_mono=False, gid='v110')
    f.group(752, 16, 352, 500, 'modes', ('v1.11.0', 'v1.11.0'), ('Roam 公开 Alpha', 'Roam Public Alpha'),
            'cloud', title_mono=False, gid='v111')
    f.node('cps', 36, 68, 312, 80, 'infra', 'client · protocol · server',
           ('远程会话走这三件套', 'remote sessions used this trio'),
           'stream', tsize=13, ssize=11)
    f.node('oldp4', 36, 168, 312, 80, 'modes', 'apps/p4 早期',
           ('平台线尚未成为主叙事', 'the platform line was not yet the main story'),
           'cloud', mono=False, tsize=13, ssize=11)
    f.node('cli1', 36, 268, 312, 80, 'coding', 'coding-agent',
           ('仍是本地 CLI', 'still the local CLI'),
           'terminal', tsize=13, ssize=11)
    f.node('gone', 404, 68, 312, 80, 'err', ('删除三件套', 'Trio removed'),
           ('client / protocol / server 离开 packages/', 'client / protocol / server leave packages/'),
           'x', mono=False, tsize=13, ssize=11)
    f.node('newd', 404, 168, 312, 80, 'agent', 'durable + chord',
           ('成为平台线运行时', 'become the platform-line runtime'),
           'db', tsize=13, ssize=11)
    f.node('sch', 404, 268, 312, 80, 'infra', 'schema',
           ('新的共享底座', 'new shared base'),
           'braces', tsize=13, ssize=11)
    f.node('cli2', 404, 368, 312, 80, 'coding', 'CLI 不再依赖 chord',
           ('coding-agent 回到单进程 JSONL', 'coding-agent is a single-process JSONL loop'),
           'terminal', mono=False, tsize=13, ssize=11)
    f.node('roam', 772, 68, 312, 80, 'modes', 'apps/p4 → apps/roam',
           ('产品名 Pi Roam', 'product name Pi Roam'),
           'cloud', tsize=13, ssize=11)
    f.node('park', 772, 168, 312, 80, 'ext', 'checkPark()',
           ('Code Mode 可停 VM 再 replay', 'Code Mode can stop the VM and replay'),
           'clock', tsize=13, ssize=11)
    f.node('alpha', 772, 268, 312, 80, 'err', ('Public Alpha', 'Public Alpha'),
           ('无沙箱；Windows 仍实验', 'no sandbox; Windows still experimental'),
           'shield', mono=False, tsize=13, ssize=11)
    f.legend(24, 548, [('layer:tui', 'v1.1'), ('layer:coding', 'v1.10'), ('layer:modes', 'v1.11')])
    return f

