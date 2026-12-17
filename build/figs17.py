"""pi-schema deep-dive diagrams (sch_*). Facts read from /workspace/pi-src/packages/schema at v1.10.0."""
import json
from svgkit import Fig
from figs import reg
from figkit import SRC
from pkgsrc import Pkg, users_of

S = Pkg('packages/schema/src/')
README = (SRC / 'packages/schema/README.md').read_text()

def has(path, *needles):
    S.has(path, *needles)

# ============================================================== sch_arch
@reg
def sch_arch():
    tot = S.total()
    ex = S.exports()
    assert list(ex) == ['.', './formats'], ex
    deps = S.pkg().get('dependencies', {})
    assert deps == {}, deps
    users = users_of('@earendil-works/pi-schema')
    assert 'agent' in dict(users) and 'coding-agent' in dict(users), users
    files = ['validator.ts', 'compiler.ts', 'builders.ts', 'explain.ts', 'checks.ts', 'coerce.ts', 'resolver.ts', 'types.ts']
    f = Fig('sch_arch', 1120, 600, (f'pi-schema（{tot:,} 行）：编译成闭包的 JSON Schema', f'pi-schema ({tot:,} lines): JSON Schema compiled to closures'))
    f.group(16, 52, 700, 430, 'infra', 'src/', ('零运行时依赖', 'no runtime dependencies'), 'braces', title_mono=False, gid='src')
    for i, name in enumerate(files):
        col, row = i % 2, i // 2
        f.node(f'f{i}', 36 + col * 340, 112 + row * 86, 320, 70, 'infra', name, (f'{S.loc(name):,} 行', f'{S.loc(name):,} lines'), None, tsize=13, ssize=11, strong=(name in ('validator.ts', 'compiler.ts', 'builders.ts')))
    f.group(732, 52, 372, 430, 'agent', ('谁在用', 'Who imports it'), None, 'hub', title_mono=False, gid='u')
    for i, (name, n) in enumerate(users[:7]):
        f.node(f'u{i}', 748, 108 + i * 50, 340, 42, 'coding' if name in ('p4', 'coding-agent') else 'agent', name, (f'{n} 个文件', f'{n} files'), None, tsize=12, ssize=10)
    f.text(32, 510, ('两个导入路径：根入口是构建器与 compile；`./formats` 是可选的 format 检查。', 'Two import paths: the root is the builders and compile; `./formats` is the optional format checks.'), 11, 450, cls='muted', layer='label')
    f.text(32, 540, ('其中包括 agent、ai、mcp、chord、durable、coding-agent 和 p4。它不 import 任何 pi 包。', 'Importers include agent, ai, mcp, chord, durable, coding-agent and p4. It imports no pi package.'), 11, 450, cls='strongt', layer='label')
    f.legend(24, 580, [('layer:infra', 'src'), ('layer:agent', ('使用方', 'importers'))])
    return f

# ============================================================== sch_compile
@reg
def sch_compile():
    has('validator.ts', 'export function compile', 'readonly check: (value: unknown) => value is T', 'errors(value: unknown): ValidationError[]')
    has('compiler.ts', 'a schema to one check closure, built once')
    f = Fig('sch_compile', 1120, 480, ('compile 一次，之后 check 不再解释 schema', 'compile once; later checks do not interpret the schema'))
    E = f.edge
    f.node('b', 24, 90, 240, 80, 'ext', ('构建器或任意 schema', 'Builders or any schema'), ('得到普通 JSON Schema', 'you get plain JSON Schema'), 'braces', mono=False, tsize=13, ssize=11)
    f.node('c', 310, 90, 240, 80, 'infra', 'compile(schema)', ('compileCheck → 一个闭包', 'compileCheck → one closure'), 'bolt', tsize=14, ssize=11, strong=True)
    f.node('k', 596, 90, 240, 80, 'agent', 'check(value)', ('布尔值，快路径', 'boolean, fast path'), 'check', tsize=14, ssize=11, strong=True)
    f.node('e', 882, 90, 214, 80, 'err', 'errors(value)', ('第一次失败才解释', 'explain on first failure'), 'x', tsize=14, ssize=11)
    E([(264, 130), (310, 130)], 'b', 'c', 'main', 'ext', flow=True)
    E([(550, 130), (596, 130)], 'c', 'k', 'main', 'infra', flow=True)
    E([(836, 150), (882, 150)], 'k', 'e', 'dep')
    f.group(16, 210, 1088, 200, 'infra', ('三条路', 'Three ways to ask'), 'validator.ts', 'queue', title_mono=False, gid='w')
    f.node('w1', 40, 270, 320, 90, 'agent', 'check(value)', ('通过则收窄成 Static', 'success narrows to Static'), 'check', mono=False, tsize=14, ssize=12)
    f.node('w2', 400, 270, 320, 90, 'err', 'errors(value)', ('JSON Pointer 路径。合法值返回 []。', 'JSON Pointer paths. A valid value returns [].'), 'x', mono=False, tsize=14, ssize=12)
    f.node('w3', 760, 270, 320, 90, 'coding', 'validate(value)', ('ok 与 value，或 errors', 'ok and value, or errors'), 'flag', mono=False, tsize=14, ssize=12)
    f.legend(24, 450, [('main', ('编译', 'compile')), ('dep', ('解释失败', 'explain a failure'))])
    return f

# ============================================================== sch_builders
@reg
def sch_builders():
    has('builders.ts', 'export function obj', 'export function str', 'export function union')
    has('index.ts', 'export {\n\ttype Annotations,\n\tarr,')
    f = Fig('sch_builders', 1120, 520, ('构建器返回普通 JSON Schema，并带上 Static 类型', 'Builders return plain JSON Schema, typed as Static'))
    rows = [
        ('str / num / int / bool / nul', ('字符串、数字、整数、布尔、null', 'string, number, integer, boolean, null')),
        ('lit(value) / oneOf([...])', ('const 与 enum', 'const and enum')),
        ('obj({ ... }, { open })', ('默认闭合；open: true 允许其他字段', 'closed by default; open: true allows other fields')),
        ('opt(schema)', ('可选属性', 'an optional property')),
        ('arr / tuple / map', ('数组、定长元组、字符串键的映射', 'arrays, fixed tuples, string-keyed maps')),
        ('union / nullable', ('anyOf；nullable 是 schema 或 null', 'anyOf; nullable is the schema or null')),
        ('bytes / bigint', ('Uint8Array 与 bigint，带上下界', 'Uint8Array and bigint, with bounds')),
        ('recursive(id, fn)', ('$id 与 $ref；类型要自己写', '$id and $ref; you write the type yourself')),
    ]
    for i, (a, b) in enumerate(rows):
        col, row = i % 2, i // 2
        f.node(f'b{i}', 24 + col * 548, 24 + row * 100, 520, 80, 'infra', a, b, None, mono=True, tsize=13, ssize=12)
    f.text(24, 450, ('每个构建器还可以带 title、description、examples、deprecated、default。default 只是注解，校验不会填它。', 'Every builder also takes title, description, examples, deprecated and default. A default is an annotation; validation never inserts it.'), 12, 450, cls='muted', layer='label')
    f.text(24, 490, ('obj 的联合如果用 lit() 字段做标签，只跑标签选中的那一支。', 'A union of objects tagged by a lit() property runs only the branch the tag selects.'), 12, 450, cls='strongt', layer='label')
    return f

# ============================================================== sch_errors
@reg
def sch_errors():
    assert 'path: "/offset", keyword: "minimum"' in README
    assert 'unknown field' in README
    f = Fig('sch_errors', 1120, 480, ('错误报在字段上，用 JSON Pointer', 'Errors are reported on the field, as JSON Pointers'))
    codebox = __import__('figkit', fromlist=['codebox']).codebox
    codebox(f, 24, 24, 520, [
        (0, 'read.errors({ offset: 0, extra: true })', 'strongt'),
        (0, '// path /offset  keyword minimum', 'muted'),
        (0, '// path /extra   keyword additionalProperties', 'muted'),
        (0, '// path /path    keyword required  "missing"', 'muted'),
    ], ('README 里的 Read 例子', 'The Read example in the README'))
    f.group(580, 24, 516, 400, 'err', ('报告规则', 'How a failure is reported'), 'explain.ts', 'x', title_mono=False, gid='r')
    rules = [
        ('缺字段', 'A missing field', ('报在这个字段上，keyword 是 required', 'reported on that field, keyword required')),
        ('多出来的字段', 'An unknown field', ('闭合对象报 additionalProperties', 'a closed object reports additionalProperties')),
        ('值不对', 'A bad value', ('报在这个值上，例如 minimum', 'reported on that value, for example minimum')),
        ('不修改 schema', 'Schemas are not modified', ('冻住的 schema 也可以校验', 'a frozen schema still validates')),
    ]
    for i, (zh, en, d) in enumerate(rules):
        f.node(f'r{i}', 600, 80 + i * 80, 476, 68, 'err', (zh, en), d, None, mono=False, tsize=13, ssize=11)
    return f

# ============================================================== sch_drafts
@reg
def sch_drafts():
    assert 'Passes 2,222 of the 2,223 core tests' in README
    has('types.ts', '"2020-12"')
    f = Fig('sch_drafts', 1120, 460, ('两份草案；format 默认只是注解', 'Two drafts; format is an annotation unless you opt in'))
    f.node('d1', 24, 80, 520, 100, 'infra', 'draft: "2020-12"', ('默认。README 写明通过官方核心测试 2,222 / 2,223。', 'The default. The README says it passes 2,222 of 2,223 official core tests.'), 'check', mono=False, tsize=16, ssize=12, strong=True)
    f.node('d2', 576, 80, 520, 100, 'agent', 'draft: "7"', ('同一套 compile，换草案。', 'The same compile, the other draft.'), 'flag', mono=False, tsize=16, ssize=12)
    f.node('fmt', 24, 220, 1072, 120, 'ext', 'import { formats } from "@earendil-works/pi-schema/formats"', ('不传 formats 时，format 只是注解，按 2020-12 的规定不检查。传了才检查 date-time、email、uri、uuid 等。', 'Without formats, format is only an annotation and is not checked, as 2020-12 specifies. Pass it to check date-time, email, uri, uuid and the rest.'), 'plug', mono=False, tsize=14, ssize=12)
    f.text(24, 380, ('unresolvedRefs 默认 "throw"：编译时 $ref 指向不存在的东西就抛错。设为 "reject" 则那个位置拒绝一切值，其余 schema 仍然工作。', 'unresolvedRefs defaults to "throw": a $ref that names nothing throws at compile time. "reject" fails only values at that place; the rest of the schema still works.'), 12, 450, cls='muted', layer='label')
    f.text(24, 420, ('MCP 服务器交来的 schema 可能有悬空 $ref，适合用 "reject"。', 'Schemas from MCP servers may contain dangling $refs; "reject" is for that case.'), 12, 450, cls='strongt', layer='label')
    return f

# ============================================================== sch_types
@reg
def sch_types():
    has('index.ts', 'type Static,')
    has('typebox-static.ts', 'TypeBox')
    f = Fig('sch_types', 1120, 440, ('Static<typeof Schema> 是构建器推出的类型', 'Static<typeof Schema> is the type the builders infer'))
    f.node('s', 24, 80, 500, 110, 'infra', 'type Read = Static<typeof Read>', ('obj、opt、oneOf 推出对象类型', 'obj, opt, oneOf infer the object type'), 'braces', mono=False, tsize=15, ssize=13, strong=True)
    f.node('t', 560, 80, 536, 110, 'agent', 'TypeBox 1.x 的形状', ('不 import TypeBox。Intersect 等变成 unknown。', 'Does not import TypeBox. Intersect and others become unknown.'), 'plug', mono=False, tsize=15, ssize=12)
    f.node('u', 24, 260, 1072, 100, 'ext', 'unsafe<T>(schema)', ('schema 原样保留，类型是你写的 T，运行时不按 T 检查。其他来源的 JSON Schema 对象，Static 是 unknown。', 'The schema is kept as given and the type is the T you wrote; nothing checks T at run time. Other JSON Schema objects have Static unknown.'), 'shield', mono=False, tsize=15, ssize=12)
    return f

# ============================================================== sch_refs
@reg
def sch_refs():
    has('resolver.ts', '$ref')
    f = Fig('sch_refs', 1120, 420, ('$ref：编译时解析，不在每次校验时查找', '$ref: resolved at compile time, not on every check'))
    E = f.edge
    f.node('a', 24, 100, 300, 90, 'infra', ('本文件的 $ref', 'A $ref in this document'), ('$id 与 recursive() 的 id', '$id and recursive() ids'), 'branch', mono=False, tsize=14, ssize=12)
    f.node('b', 400, 100, 320, 90, 'agent', 'schemas: { uri: doc }', ('别的文档，按 URI 交给 compile', 'other documents, passed to compile by URI'), 'file', mono=False, tsize=14, ssize=12)
    f.node('c', 790, 100, 300, 90, 'err', 'unresolvedRefs', ('"throw" 或 "reject"', '"throw" or "reject"'), 'x', tsize=14, ssize=12, strong=True)
    E([(324, 145), (400, 145)], 'a', 'b', 'main', 'infra')
    E([(720, 145), (790, 145)], 'b', 'c', 'dep')
    f.text(24, 240, ('compile 的 options.schemas 提供其他文档。缺了的引用在默认情况下让这次编译抛错。', 'compile\'s options.schemas supplies other documents. A missing reference throws the compile by default.'), 13, 450, cls='muted', layer='label')
    f.text(24, 280, ('"reject" 把那个位置编成永远失败的检查，错误文案是 unresolved reference，schema 的其余部分照常。', '"reject" compiles that place to a check that always fails, with the message unresolved reference. The rest of the schema still runs.'), 13, 450, cls='strongt', layer='label')
    f.text(24, 340, ('recursive 的 id 在同一份 schema 里的递归模式之间必须唯一。', 'A recursive schema\'s id must be unique among the recursive schemas inside one schema.'), 13, 450, cls='faint', layer='label')
    f.legend(24, 390, [('main', ('能解析', 'resolves')), ('dep', ('悬空', 'dangling'))])
    return f

# ============================================================== sch_pi
@reg
def sch_pi():
    j = json.loads((SRC / 'packages/agent/package.json').read_text())
    assert '@earendil-works/pi-schema' in j['dependencies']
    ca = json.loads((SRC / 'packages/coding-agent/package.json').read_text())
    assert '@earendil-works/pi-schema' in ca['dependencies']
    assert '@earendil-works/pi-durable' not in ca['dependencies']
    f = Fig('sch_pi', 1120, 480, ('它坐在几乎每个包下面', 'It sits under almost every package'))
    f.node('sch', 440, 36, 240, 64, 'infra', 'pi-schema', ('构建器 · compile · formats', 'builders · compile · formats'), 'braces', tsize=16, ssize=11, strong=True)
    nodes = [
        ('ag', 24, 180, 'pi-agent-core', ('工具参数的 schema', 'schemas for tool arguments')),
        ('ai', 250, 180, 'pi-ai', ('模型与请求的类型', 'types for models and requests')),
        ('mcp', 476, 180, 'pi-mcp', ('配置与输入 schema', 'config and input schemas')),
        ('ch', 702, 180, 'chord', ('契约成员', 'contract members')),
        ('du', 24, 300, 'pi-durable', ('工具与文档', 'tools and documents')),
        ('ca', 250, 300, 'pi-coding-agent', ('直接依赖，不经由 durable', 'a direct dependency, not via durable')),
        ('p4', 476, 300, 'p4', ('插件契约', 'plugin contracts')),
    ]
    for i, (k, x, y, t, s) in enumerate(nodes):
        sub = s if k != 'ca' else ('直接依赖，不经由 durable', 'direct dep, not via durable')
        f.node(k, x, y, 210, 70, 'coding' if k in ('ca', 'p4') else 'agent', t, sub, None, mono=False, tsize=13, ssize=11, strong=(k == 'ca'))
    f.text(24, 410, ('coding-agent 的 package.json 依赖 pi-schema，不依赖 pi-durable，也不依赖 chord。', 'coding-agent\'s package.json depends on pi-schema. It does not depend on pi-durable or chord.'), 13, 450, cls='strongt', layer='label')
    f.text(24, 446, ('chord 把构建器从自己的根入口再导出，所以插件作者通常从 chord 引入 obj 和 str。', 'Chord re-exports the builders from its own root, so plugin authors usually import obj and str from chord.'), 13, 450, cls='muted', layer='label')
    return f
