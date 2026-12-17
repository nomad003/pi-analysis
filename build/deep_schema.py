# pi-schema deep dive.
from pkgsrc import Pkg, users_of
S = Pkg('packages/schema/src/')
U = 'packages/schema/src/'
SLIDE_KEYS = ['sch_arch', 'sch_compile', 'sch_builders', 'sch_errors', 'sch_drafts', 'sch_types', 'sch_refs', 'sch_pi']
_US = users_of('@earendil-works/pi-schema')
_USZ = '、'.join(f'`{a}`（{b}）' for a, b in _US)
_USE = ', '.join(f'`{a}` ({b})' for a, b in _US)

INTRO = dict(
 takeaway=("`pi-schema` 把 JSON Schema 编译成普通闭包：不使用 `eval`，没有运行时依赖，校验速度接近生成代码的校验器，也能在严格的内容安全策略下跑。构建器返回的就是 JSON Schema，同时带上它接受的 TypeScript 类型。",
           "`pi-schema` compiles JSON Schema into plain closures: no `eval`, no runtime dependencies, close to the speed of validators that generate code, and fine under a strict content-security policy. A builder returns JSON Schema and the TypeScript type of the values it accepts."),
 role=(f"{S.total():,} 行 TypeScript，两个导入路径（`.` 与 `./formats`）。`src` 里 import 它的有 {_USZ}。",
       f"{S.total():,} lines of TypeScript, two import paths (`.` and `./formats`). Importers under `src` include {_USE}."),
)

SECTIONS = [
dict(id="sch-arch", group="arch", layer="infra", diagram="sch_arch",
 title=("模块结构", "Module structure"),
 takeaway=("校验的入口是 `validator.ts` 的 `compile`。`compiler.ts` 把 schema 编成一个检查闭包，`builders.ts` 产生带类型的 JSON Schema，`explain.ts` 在失败时给出路径。`./formats` 是可选的，不导入它就不会检查 `format`。",
           "Validation starts at `compile` in `validator.ts`. `compiler.ts` turns a schema into one check closure, `builders.ts` produces typed JSON Schema, and `explain.ts` gives paths when a value fails. `./formats` is optional: if you do not import it, `format` is not checked."),
 points=[
  ("package.json 的 dependencies 是空的。", "package.json has an empty dependencies map."),
  ("README 写明压缩后约 8.5 KB（gzip）。", "The README puts the minified, gzipped size at about 8.5 KB."),
 ],
 how=[
  ("`import { compile, obj, str } from \"@earendil-works/pi-schema\"`。", "`import { compile, obj, str } from \"@earendil-works/pi-schema\"`."),
  ("需要 format 时再 `import { formats } from \"@earendil-works/pi-schema/formats\"`。", "When you need formats, `import { formats } from \"@earendil-works/pi-schema/formats\"`."),
 ],
 files=[
  (U + "index.ts", r"CoercingValidator, compile, Validator", "index.ts", "根入口", "the root entry"),
  (U + "validator.ts", r"^export function compile", "compile()", "编译入口", "the compile entry"),
  (U + "compiler.ts", r"a schema to one check closure", "compiler.ts", "闭包编译器", "the closure compiler"),
  (U + "builders.ts", r"^export function obj", "obj()", "对象构建器", "the object builder"),
 ]),

dict(id="sch-compile", group="flows", layer="infra", diagram="sch_compile",
 title=("编译与三条查询", "Compile and the three queries"),
 takeaway=("`compile(schema)` 立刻调用 `compileCheck`，得到一个 `Validator`。`check(value)` 是快路径：一个布尔值，多数 schema 不分配内存，而且是可以单独传走的函数。`errors(value)` 在第一次失败时才构建解释器；合法值返回空数组。`validate` 把两者合成 `{ ok, value }` 或 `{ ok: false, errors }`，不修改原值。",
           "`compile(schema)` calls `compileCheck` immediately and returns a `Validator`. `check(value)` is the fast path: a boolean, no allocation for most schemas, and a plain function you can pass around. `errors(value)` builds the explainer on the first failure and returns an empty array for a valid value. `validate` combines them into `{ ok, value }` or `{ ok: false, errors }` without changing the value."),
 points=[
  ("`options.coerce === true` 时返回 `CoercingValidator`，多出 `coerce()` 和 `parse()`。", "With `options.coerce === true` you get a `CoercingValidator`, which adds `coerce()` and `parse()`."),
  ("解释器被缓存。一个从不失败的 schema 不会为 `errors()` 付钱。", "The explainer is cached. A schema whose values always pass never pays for `errors()`."),
 ],
 how=[
  ("`const read = compile(Read)`。", "`const read = compile(Read)`."),
  ("`if (read.check(value)) value.path`。", "`if (read.check(value)) value.path`."),
  ("失败时 `read.errors(value)` 或 `read.validate(value)`。", "On failure, `read.errors(value)` or `read.validate(value)`."),
 ],
 files=[
  (U + "validator.ts", r"^export function compile", "compile()", "入口", "the entry"),
  (U + "validator.ts", r"readonly check:", "check", "快路径", "the fast path"),
  (U + "validator.ts", r"errors\(value: unknown\)", "errors()", "失败时才解释", "explain only on failure"),
 ]),

dict(id="sch-builders", group="types", layer="infra", diagram="sch_builders",
 title=("构建器", "Builders"),
 takeaway=("构建器返回普通 JSON Schema。`Read` 这种对象可以直接放进工具定义或 `JSON.stringify`。`Static<typeof Read>` 是它接受的类型。`default` 只是注解，校验不会把缺省值填进去。",
           "Builders return plain JSON Schema. An object such as `Read` can go straight into a tool definition or `JSON.stringify`. `Static<typeof Read>` is the type it accepts. `default` is only an annotation; validation does not insert it."),
 points=[
  ("`obj` 默认是闭合对象。`{ open: true }` 才允许其他字段。", "`obj` is a closed object by default. `{ open: true }` allows other fields."),
  ("用 `lit()` 字段做标签的对象联合，只检查标签选中的那一支，错误也报在标签上。", "A union of objects tagged by a `lit()` property checks only the branch the tag selects, and reports the error on the tag."),
  ("`recursive` 的类型要自己写出来，因为 TypeScript 推不出它。", "You write a `recursive` schema's type yourself, because TypeScript cannot infer it."),
 ],
 how=[
  ("`const Read = obj({ path: str({ minLength: 1 }), offset: opt(int({ minimum: 1 })), mode: oneOf([\"text\", \"binary\"]) })`。", "`const Read = obj({ path: str({ minLength: 1 }), offset: opt(int({ minimum: 1 })), mode: oneOf([\"text\", \"binary\"]) })`."),
  ("这就是 `{ type: \"object\", properties, required: [\"path\", \"mode\"], additionalProperties: false }`。", "That is `{ type: \"object\", properties, required: [\"path\", \"mode\"], additionalProperties: false }`."),
 ],
 files=[
  (U + "builders.ts", r"^export function obj", "obj()", "对象", "objects"),
  (U + "builders.ts", r"^export function str", "str()", "字符串", "strings"),
  (U + "builders.ts", r"^export function union", "union()", "anyOf", "anyOf"),
  (U + "index.ts", r"type Static", "Static", "推出的类型", "the inferred type"),
 ]),

dict(id="sch-errors", group="flows", layer="infra", diagram="sch_errors",
 title=("错误路径", "Error paths"),
 takeaway=("每条错误带 JSON Pointer 路径、keyword 和一句 message。缺字段报在那个字段上（`required` / `missing`），闭合对象里多出来的字段报 `additionalProperties` / `unknown field`。校验从不修改 schema，冻住的 schema 也能用。",
           "Each error carries a JSON Pointer path, a keyword and a message. A missing field is reported on that field (`required` / `missing`). An extra field on a closed object is `additionalProperties` / `unknown field`. Validation never modifies the schema, so a frozen schema works."),
 points=[
  ("README 的例子：`{ offset: 0, extra: true }` 同时报出缺 `path`、缺 `mode`、`offset` 小于 1，以及未知字段 `extra`。", "The README's example: `{ offset: 0, extra: true }` reports a missing `path`, a missing `mode`, `offset` below 1, and the unknown field `extra`."),
 ],
 how=[
  ("`read.errors(value)` 返回 `ValidationError[]`。", "`read.errors(value)` returns `ValidationError[]`."),
  ("路径形如 `/offset`，不是点号路径。", "Paths look like `/offset`, not dotted paths."),
 ],
 files=[
  (U + "explain.ts", r"export class Explainer", "Explainer", "失败时的解释器", "the explainer used on failure"),
  ("packages/schema/README.md", r'path: "/offset", keyword: "minimum"', "README", "一个具体的错误列表", "a concrete error list"),
 ]),

dict(id="sch-drafts", group="flows", layer="infra", diagram="sch_drafts",
 title=("草案与 format", "Drafts and formats"),
 takeaway=("默认草案是 2020-12，也可以 `draft: \"7\"`。README 写明通过官方 JSON-Schema-Test-Suite 的 2,222 / 2,223 个核心测试。不传入 `formats` 时，`format` 只是注解，不会被检查。",
           "The default draft is 2020-12; pass `draft: \"7\"` for the other. The README says it passes 2,222 of the 2,223 core tests in the official JSON-Schema-Test-Suite. Without `formats`, `format` is only an annotation and is not checked."),
 points=[
  ("`formats` 覆盖 2020-12 定义的 format，另外还有 `url` 和 `json-pointer-uri-fragment`。可以传入自己的 map。", "`formats` covers the formats 2020-12 defines, plus `url` and `json-pointer-uri-fragment`. You can pass your own map."),
  ("悬空 `$ref` 默认在编译时抛错。`unresolvedRefs: \"reject\"` 让那个位置拒绝一切值，错误是 `unresolved reference …`，schema 的其余部分仍然工作。", "A dangling `$ref` throws at compile time by default. `unresolvedRefs: \"reject\"` fails only values at that place, with `unresolved reference …`, and the rest of the schema still works."),
 ],
 how=[
  ("`compile(schema, { draft: \"7\", formats, unresolvedRefs: \"reject\" })`。", "`compile(schema, { draft: \"7\", formats, unresolvedRefs: \"reject\" })`."),
 ],
 files=[
  ("packages/schema/README.md", r"2,222 of the 2,223", "README", "测试套件的数字", "the test-suite count"),
  (U + "formats/index.ts", r"export", "formats/", "可选的 format 检查", "optional format checks"),
 ]),

dict(id="sch-types", group="types", layer="infra", diagram="sch_types",
 title=("Static 与 TypeBox", "Static and TypeBox"),
 takeaway=("`Static` 从构建器的类型形状推出值的类型。它也认识 TypeBox 1.x 的一部分形状（String、Object、Union、Tuple 等），但 pi-schema 不 import TypeBox。`Intersect`、`Cyclic`、`Ref` 在原处变成 `unknown`。`unsafe<T>(schema)` 把类型设成你写的 `T`，运行时不按 `T` 检查。",
           "`Static` infers the value type from the builders' type shapes. It also reads part of TypeBox 1.x (String, Object, Union, Tuple and others) without importing TypeBox. `Intersect`, `Cyclic` and `Ref` become `unknown` where they stand. `unsafe<T>(schema)` sets the type to the `T` you wrote and does not check `T` at run time."),
 points=[
  ("不是用这些构建器写出来的 JSON Schema，`Static` 是 `unknown`。", "JSON Schema that was not built with these builders has `Static` `unknown`."),
 ],
 how=[
  ("`type Read = Static<typeof Read>`。", "`type Read = Static<typeof Read>`."),
  ("`unsafe<MyType>(schema)` 在你已经有类型、只想附一份 schema 时用。", "Use `unsafe<MyType>(schema)` when you already have a type and only want to attach a schema."),
 ],
 files=[
  (U + "index.ts", r"type Static", "Static", "类型推导", "type inference"),
  (U + "typebox-static.ts", r"TypeBox", "typebox-static.ts", "读 TypeBox 的形状", "reads TypeBox's shapes"),
  (U + "builders.ts", r"^export function unsafe", "unsafe()", "不检查的类型", "an unchecked type"),
 ]),

dict(id="sch-refs", group="flows", layer="infra", diagram="sch_refs",
 title=("$ref", "$ref"),
 takeaway=("`$ref` 在 `compile` 时解析，不是每次 `check` 时再查。本文件里的引用靠 `$id`；别的文档放在 `options.schemas`，按 URI 索引。找不到时默认抛错。",
           "A `$ref` is resolved when you `compile`, not on every `check`. References inside the document use `$id`; other documents go in `options.schemas`, indexed by URI. A miss throws by default."),
 points=[
  ("`recursive(id, fn)` 把 `self` 变成 `{ $ref: id }`。同一个 schema 里的递归 id 必须互不相同。", "`recursive(id, fn)` turns `self` into `{ $ref: id }`. Recursive ids inside one schema must be unique."),
  ("MCP 服务器的 schema 可能有悬空引用，这时用 `unresolvedRefs: \"reject\"`。", "Schemas from MCP servers may contain dangling references. Use `unresolvedRefs: \"reject\"` for those."),
 ],
 how=[
  ("`compile(schema, { schemas: { \"https://example.com/point.json\": point } })`。", "`compile(schema, { schemas: { \"https://example.com/point.json\": point } })`."),
 ],
 files=[
  (U + "resolver.ts", r"\$ref", "resolver.ts", "解析 $ref", "resolves $ref"),
  (U + "builders.ts", r"^export function recursive", "recursive()", "递归 schema", "recursive schemas"),
 ]),

dict(id="sch-pi", group="arch", layer="infra", diagram="sch_pi",
 title=("在 Pi 里的位置", "Where it sits in Pi"),
 takeaway=("v1.10.0 里它是共享的底层：`pi-agent-core`、`pi-ai`、`pi-mcp`、`chord`、`pi-durable`、`pi-coding-agent` 和 p4 的依赖里都有它。`pi-coding-agent` 直接依赖它，并不依赖 `pi-durable` 或 `chord`。",
           "In v1.10.0 it is the shared base: `pi-agent-core`, `pi-ai`, `pi-mcp`, `chord`, `pi-durable`, `pi-coding-agent` and p4 all depend on it. `pi-coding-agent` depends on it directly, and does not depend on `pi-durable` or `chord`."),
 points=[
  ("chord 从自己的根入口再导出 `obj`、`str` 这些构建器，插件代码通常从 chord 引入它们。", "Chord re-exports builders such as `obj` and `str` from its own root, so plugin code usually imports them from chord."),
 ],
 how=[
  ("看每个包的 package.json：`@earendil-works/pi-schema` 出现在 dependencies 里。", "Look at each package.json: `@earendil-works/pi-schema` is in dependencies."),
 ],
 files=[
  ("packages/agent/package.json", r'"@earendil-works/pi-schema"', "agent", "agent-core 的依赖", "an agent-core dependency"),
  ("packages/coding-agent/package.json", r'"@earendil-works/pi-schema"', "coding-agent", "CLI 的直接依赖", "a direct CLI dependency"),
  ("packages/chord/package.json", r'"@earendil-works/pi-schema"', "chord", "契约用的 schema", "schemas for contracts"),
 ]),
]

EXT_POINTS = [
 ("compile(schema, options)", ("草案、formats、跨文档 $ref、悬空引用的处理、以及 coerce。", "Draft, formats, cross-document $refs, dangling refs, and coerce.")),
 ("formats", ("可选导入。不导入则 format 只是注解。", "An optional import. Without it, format is only an annotation.")),
 ("builders", ("obj、str、union 等。chord 再导出它们，给插件契约用。", "obj, str, union and the rest. Chord re-exports them for plugin contracts.")),
 ("unsafe<T>", ("附一份 schema，但类型由你指定。", "Attach a schema while you choose the type.")),
]
XREF = [('chord', ('契约成员用这些构建器写成 JSON Schema', 'contract members are JSON Schema written with these builders')),
        ('agent-core', ('运行时依赖里新增了 pi-schema', 'pi-schema is now a runtime dependency')),
        ('mcp', ('配置和工具输入用它校验', 'config and tool inputs are checked with it')),
        ('coding-agent', ('直接依赖 schema，不依赖 durable', 'depends on schema directly, not on durable'))]
