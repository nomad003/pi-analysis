# schema

不使用 eval 的 JSON Schema 构建器与校验器。

| | |
| --- | --- |
| 图 | 8 |
| 阅读 | 约 3 分钟 / 8 min |
| 交互版 | [打开](https://pi-analysis-apv.pages.dev/code/v1.10.0/packages/schema/index.html) |
| 长文版 | [打开](https://pi-analysis-apv.pages.dev/blog/schema/) |
| 版本 | Pi v1.10.0 (`23b38e6`) |

| | |
| --- | --- |
| 版本 | 1.10.0 |
| 源文件 | 43 |
| 源码行 | 4,852 |
| 测试文件 | 8 |
| 测试用例 | 327 |
| 导出路径 | 2 |

**依赖** 无内部依赖 **被依赖** [agent-core](https://pi-analysis-apv.pages.dev/blog/agent-core/) [pi-ai](https://pi-analysis-apv.pages.dev/blog/pi-ai/) [coding-agent](https://pi-analysis-apv.pages.dev/blog/coding-agent/) [mcp](https://pi-analysis-apv.pages.dev/blog/mcp/) [chord](https://pi-analysis-apv.pages.dev/blog/chord/) [durable](https://pi-analysis-apv.pages.dev/blog/durable/) [p4](https://pi-analysis-apv.pages.dev/blog/p4/)

> **这个包是什么** `pi-schema` 把 JSON Schema 编译成普通闭包：不使用 `eval`，没有运行时依赖，校验速度接近生成代码的校验器，也能在严格的内容安全策略下跑。构建器返回的就是 JSON Schema，同时带上它接受的 TypeScript 类型。

4,852 行 TypeScript，两个导入路径（`.` 与 `./formats`）。`src` 里 import 它的有 `p2`（19）、`durable`（10）、`chord`（6）、`ai`（5）、`p4`（2）、`agent`（1）、`coding-agent`（1）、`mcp`（1）。

*01 Infra*

## 模块结构

> **一句话结论** 校验的入口是 `validator.ts` 的 `compile`。`compiler.ts` 把 schema 编成一个检查闭包，`builders.ts` 产生带类型的 JSON Schema，`explain.ts` 在失败时给出路径。`./formats` 是可选的，不导入它就不会检查 `format`。

![pi-schema 的源文件，以及谁 import 了它](images/sch_arch.svg)

pi-schema 的源文件，以及谁 import 了它

### 要点

- package.json 的 dependencies 是空的。
- README 写明压缩后约 8.5 KB（gzip）。

### 工作原理

1. `import { compile, obj, str } from "@earendil-works/pi-schema"`。
2. 需要 format 时再 `import { formats } from "@earendil-works/pi-schema/formats"`。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/schema/src/index.ts L36](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/index.ts#L36) | `index.ts` | 根入口 |
| [packages/schema/src/validator.ts L14](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/validator.ts#L14) | `compile()` | 编译入口 |
| [packages/schema/src/compiler.ts L1](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/compiler.ts#L1) | `compiler.ts` | 闭包编译器 |
| [packages/schema/src/builders.ts L219](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/builders.ts#L219) | `obj()` | 对象构建器 |

*02 Infra*

## 公共 API

> **一句话结论** 2 个导入路径。根入口从 4 个模块导出 24 个值和 14 个类型：构建器、`compile` / `Validator`，以及 `Static`。`./formats` 单独放，避免没人检查 format 时也把检查打进包里。

| 导入路径 | 目标 | 说明 |
| --- | --- | --- |
| `@earendil-works/pi-schema` | `./dist/index.js` | 构建器、compile、Validator 与 Static |
| `@earendil-works/pi-schema/formats` | `./dist/formats/index.js` | 可选的 format 检查；不导入则 format 只是注解 |

[package.json · exports L8](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/package.json#L8)

### 常用导出

| 模块 | 常用导出 | 用途 |
| --- | --- | --- |
| [packages/schema/src/validator.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/validator.ts) | [`compile`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/validator.ts#L14) [`Validator`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/validator.ts#L32) | 编译成闭包 |
| [packages/schema/src/builders.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/builders.ts) | [`obj`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/builders.ts#L219) [`str`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/builders.ts#L44) [`union`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/builders.ts#L121) | 带类型的 JSON Schema |

### 根入口 index.ts 的全部导出（按来源模块）

**展开全部 4 个来源模块** 24 values 14 types

| 来源模块 | 值导出 | 类型导出 |
| --- | --- | --- |
| [packages/schema/src/builders.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/builders.ts) | `arr` `bigint` `bool` `bytes` `int` `lit` `map` `nul` `nullable` `num` `Optional` `obj` `oneOf` `opt` +6 | `Annotations` `BigintBounds` `LengthBounds` `NumberBounds` `Properties` `Schema` `Static` `StaticObject` |
| [packages/schema/src/checks.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/checks.ts) | `equal` | — |
| [packages/schema/src/types.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/types.ts) | — | `Check` `CompileOptions` `FormatCheck` `JsonSchema` `ParseResult` `ValidationError` |
| [packages/schema/src/validator.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/validator.ts) | `CoercingValidator` `compile` `Validator` | — |

由构建脚本解析 `export { … } from` 语句生成。

*03 Infra*

## 编译与三条查询

> **一句话结论** `compile(schema)` 立刻调用 `compileCheck`，得到一个 `Validator`。`check(value)` 是快路径：一个布尔值，多数 schema 不分配内存，而且是可以单独传走的函数。`errors(value)` 在第一次失败时才构建解释器；合法值返回空数组。`validate` 把两者合成 `{ ok, value }` 或 `{ ok: false, errors }`，不修改原值。

![compile 一次，check / errors / validate 三条查询](images/sch_compile.svg)

compile 一次，check / errors / validate 三条查询

### 要点

- `options.coerce === true` 时返回 `CoercingValidator`，多出 `coerce()` 和 `parse()`。
- 解释器被缓存。一个从不失败的 schema 不会为 `errors()` 付钱。

### 工作原理

1. `const read = compile(Read)`。
2. `if (read.check(value)) value.path`。
3. 失败时 `read.errors(value)` 或 `read.validate(value)`。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/schema/src/validator.ts L14](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/validator.ts#L14) | `compile()` | 入口 |
| [packages/schema/src/validator.ts L34](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/validator.ts#L34) | `check` | 快路径 |
| [packages/schema/src/validator.ts L50](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/validator.ts#L50) | `errors()` | 失败时才解释 |

*04 Infra*

## 构建器

> **一句话结论** 构建器返回普通 JSON Schema。`Read` 这种对象可以直接放进工具定义或 `JSON.stringify`。`Static<typeof Read>` 是它接受的类型。`default` 只是注解，校验不会把缺省值填进去。

![构建器返回普通 JSON Schema](images/sch_builders.svg)

构建器返回普通 JSON Schema

### 要点

- `obj` 默认是闭合对象。`{ open: true }` 才允许其他字段。
- 用 `lit()` 字段做标签的对象联合，只检查标签选中的那一支，错误也报在标签上。
- `recursive` 的类型要自己写出来，因为 TypeScript 推不出它。

### 工作原理

1. `const Read = obj({ path: str({ minLength: 1 }), offset: opt(int({ minimum: 1 })), mode: oneOf(["text", "binary"]) })`。
2. 这就是 `{ type: "object", properties, required: ["path", "mode"], additionalProperties: false }`。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/schema/src/builders.ts L219](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/builders.ts#L219) | `obj()` | 对象 |
| [packages/schema/src/builders.ts L44](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/builders.ts#L44) | `str()` | 字符串 |
| [packages/schema/src/builders.ts L121](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/builders.ts#L121) | `union()` | anyOf |
| [packages/schema/src/index.ts L26](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/index.ts#L26) | `Static` | 推出的类型 |

*05 Infra*

## 错误路径

> **一句话结论** 每条错误带 JSON Pointer 路径、keyword 和一句 message。缺字段报在那个字段上（`required` / `missing`），闭合对象里多出来的字段报 `additionalProperties` / `unknown field`。校验从不修改 schema，冻住的 schema 也能用。

![错误是 JSON Pointer，报在字段上](images/sch_errors.svg)

错误是 JSON Pointer，报在字段上

### 要点

- README 的例子：`{ offset: 0, extra: true }` 同时报出缺 `path`、缺 `mode`、`offset` 小于 1，以及未知字段 `extra`。

### 工作原理

1. `read.errors(value)` 返回 `ValidationError[]`。
2. 路径形如 `/offset`，不是点号路径。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/schema/src/explain.ts L23](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/explain.ts#L23) | `Explainer` | 失败时的解释器 |
| [packages/schema/README.md L39](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/README.md#L39) | `README` | 一个具体的错误列表 |

*06 Infra*

## 草案与 format

> **一句话结论** 默认草案是 2020-12，也可以 `draft: "7"`。README 写明通过官方 JSON-Schema-Test-Suite 的 2,222 / 2,223 个核心测试。不传入 `formats` 时，`format` 只是注解，不会被检查。

![草案 2020-12 与 7；format 默认只是注解](images/sch_drafts.svg)

草案 2020-12 与 7；format 默认只是注解

### 要点

- `formats` 覆盖 2020-12 定义的 format，另外还有 `url` 和 `json-pointer-uri-fragment`。可以传入自己的 map。
- 悬空 `$ref` 默认在编译时抛错。`unresolvedRefs: "reject"` 让那个位置拒绝一切值，错误是 `unresolved reference …`，schema 的其余部分仍然工作。

### 工作原理

1. `compile(schema, { draft: "7", formats, unresolvedRefs: "reject" })`。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/schema/README.md L7](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/README.md#L7) | `README` | 测试套件的数字 |
| [packages/schema/src/formats/index.ts L31](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/formats/index.ts#L31) | `formats/` | 可选的 format 检查 |

*07 Infra*

## Static 与 TypeBox

> **一句话结论** `Static` 从构建器的类型形状推出值的类型。它也认识 TypeBox 1.x 的一部分形状（String、Object、Union、Tuple 等），但 pi-schema 不 import TypeBox。`Intersect`、`Cyclic`、`Ref` 在原处变成 `unknown`。`unsafe<T>(schema)` 把类型设成你写的 `T`，运行时不按 `T` 检查。

![Static 从构建器推出类型](images/sch_types.svg)

Static 从构建器推出类型

### 要点

- 不是用这些构建器写出来的 JSON Schema，`Static` 是 `unknown`。

### 工作原理

1. `type Read = Static<typeof Read>`。
2. `unsafe<MyType>(schema)` 在你已经有类型、只想附一份 schema 时用。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/schema/src/index.ts L26](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/index.ts#L26) | `Static` | 类型推导 |
| [packages/schema/src/typebox-static.ts L1](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/typebox-static.ts#L1) | `typebox-static.ts` | 读 TypeBox 的形状 |
| [packages/schema/src/builders.ts L162](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/builders.ts#L162) | `unsafe()` | 不检查的类型 |

*08 Infra*

## $ref

> **一句话结论** `$ref` 在 `compile` 时解析，不是每次 `check` 时再查。本文件里的引用靠 `$id`；别的文档放在 `options.schemas`，按 URI 索引。找不到时默认抛错。

![$ref 在 compile 时解析](images/sch_refs.svg)

$ref 在 compile 时解析

### 要点

- `recursive(id, fn)` 把 `self` 变成 `{ $ref: id }`。同一个 schema 里的递归 id 必须互不相同。
- MCP 服务器的 schema 可能有悬空引用，这时用 `unresolvedRefs: "reject"`。

### 工作原理

1. `compile(schema, { schemas: { "https://example.com/point.json": point } })`。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/schema/src/resolver.ts L59](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/resolver.ts#L59) | `resolver.ts` | 解析 $ref |
| [packages/schema/src/builders.ts L177](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/builders.ts#L177) | `recursive()` | 递归 schema |

*09 Infra*

## 在 Pi 里的位置

> **一句话结论** v1.10.0 里它是共享的底层：`pi-agent-core`、`pi-ai`、`pi-mcp`、`chord`、`pi-durable`、`pi-coding-agent` 和 p4 的依赖里都有它。`pi-coding-agent` 直接依赖它，并不依赖 `pi-durable` 或 `chord`。

![它在依赖图的底层](images/sch_pi.svg)

它在依赖图的底层

### 要点

- chord 从自己的根入口再导出 `obj`、`str` 这些构建器，插件代码通常从 chord 引入它们。

### 工作原理

1. 看每个包的 package.json：`@earendil-works/pi-schema` 出现在 dependencies 里。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/agent/package.json L27](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/package.json#L27) | `agent` | agent-core 的依赖 |
| [packages/coding-agent/package.json L48](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/package.json#L48) | `coding-agent` | CLI 的直接依赖 |
| [packages/chord/package.json L173](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/package.json#L173) | `chord` | 契约用的 schema |

*10 Infra*

## 扩展点

**`compile(schema, options)`** 草案、formats、跨文档 $ref、悬空引用的处理、以及 coerce。

**`formats`** 可选导入。不导入则 format 只是注解。

**`builders`** obj、str、union 等。chord 再导出它们，给插件契约用。

**`unsafe<T>`** 附一份 schema，但类型由你指定。

*11 Infra*

## 测试

> **一句话结论** 测试覆盖构建器推出的类型、编译出的检查、错误路径、两份草案和官方 JSON Schema 测试套件里接入的核心用例。

| 测试文件 | 用例 |
| --- | --- |
| [packages/schema/test/coerce-typebox.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/test/coerce-typebox.test.ts) | 219 |
| [packages/schema/test/coerce.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/test/coerce.test.ts) | 48 |
| [packages/schema/test/validator.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/test/validator.test.ts) | 40 |
| [packages/schema/test/builders.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/test/builders.test.ts) | 9 |
| [packages/schema/test/typebox-static.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/test/typebox-static.test.ts) | 7 |
| [packages/schema/test/shared.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/test/shared.test.ts) | 2 |
| [packages/schema/test/conformance.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/test/conformance.test.ts) | 1 |
| [packages/schema/test/equal.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/test/equal.test.ts) | 1 |

用例数 = 源码中 `it(` / `test(` 的出现次数（静态统计，不运行测试）。

*12 Infra*

## 交叉链接

### [chord](https://pi-analysis-apv.pages.dev/blog/chord/)

契约成员用这些构建器写成 JSON Schema

已完成

### [agent-core](https://pi-analysis-apv.pages.dev/blog/agent-core/)

运行时依赖里新增了 pi-schema

已完成

### [mcp](https://pi-analysis-apv.pages.dev/blog/mcp/)

配置和工具输入用它校验

已完成

### [coding-agent](https://pi-analysis-apv.pages.dev/blog/coding-agent/)

直接依赖 schema，不依赖 durable

已完成

## 延伸

- [▶ 本包演示（10 页）](https://pi-analysis-apv.pages.dev/code/v1.10.0/packages/schema/slides.html)
- [GitHub · packages/schema · v1.10.0](https://github.com/earendil-works/pi/tree/v1.10.0/packages/schema)

---

# English

JSON Schema builders and validation without eval.

*8 diagrams · 8 min · [Interactive](https://pi-analysis-apv.pages.dev/code/v1.10.0/packages/schema/index.html) · [Blog](https://pi-analysis-apv.pages.dev/blog/schema/)*

| | |
| --- | --- |
| version | 1.10.0 |
| src files | 43 |
| src LOC | 4,852 |
| test files | 8 |
| test cases | 327 |
| export paths | 2 |

**Depends on** no internal deps **Used by** [agent-core](https://pi-analysis-apv.pages.dev/blog/agent-core/) [pi-ai](https://pi-analysis-apv.pages.dev/blog/pi-ai/) [coding-agent](https://pi-analysis-apv.pages.dev/blog/coding-agent/) [mcp](https://pi-analysis-apv.pages.dev/blog/mcp/) [chord](https://pi-analysis-apv.pages.dev/blog/chord/) [durable](https://pi-analysis-apv.pages.dev/blog/durable/) [p4](https://pi-analysis-apv.pages.dev/blog/p4/)

> **What this package is** `pi-schema` compiles JSON Schema into plain closures: no `eval`, no runtime dependencies, close to the speed of validators that generate code, and fine under a strict content-security policy. A builder returns JSON Schema and the TypeScript type of the values it accepts.

4,852 lines of TypeScript, two import paths (`.` and `./formats`). Importers under `src` include `p2` (19), `durable` (10), `chord` (6), `ai` (5), `p4` (2), `agent` (1), `coding-agent` (1), `mcp` (1).

*01 Infra*

## Module structure

> **Takeaway** Validation starts at `compile` in `validator.ts`. `compiler.ts` turns a schema into one check closure, `builders.ts` produces typed JSON Schema, and `explain.ts` gives paths when a value fails. `./formats` is optional: if you do not import it, `format` is not checked.

![pi-schema source files, and who imports it](images/sch_arch.svg)

pi-schema source files, and who imports it

### Key points

- package.json has an empty dependencies map.
- The README puts the minified, gzipped size at about 8.5 KB.

### How it works

1. `import { compile, obj, str } from "@earendil-works/pi-schema"`.
2. When you need formats, `import { formats } from "@earendil-works/pi-schema/formats"`.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/schema/src/index.ts L36](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/index.ts#L36) | `index.ts` | the root entry |
| [packages/schema/src/validator.ts L14](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/validator.ts#L14) | `compile()` | the compile entry |
| [packages/schema/src/compiler.ts L1](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/compiler.ts#L1) | `compiler.ts` | the closure compiler |
| [packages/schema/src/builders.ts L219](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/builders.ts#L219) | `obj()` | the object builder |

*02 Infra*

## Public API

> **Takeaway** 2 import paths. The root exports 24 values and 14 types from 4 modules: the builders, `compile` / `Validator`, and `Static`. `./formats` is separate so format checks stay out of the bundle when nobody asks for them.

| Import path | Target | Notes |
| --- | --- | --- |
| `@earendil-works/pi-schema` | `./dist/index.js` | builders, compile, Validator and Static |
| `@earendil-works/pi-schema/formats` | `./dist/formats/index.js` | optional format checks; without this import, format is only an annotation |

[package.json · exports L8](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/package.json#L8)

### Key exports

| Module | Key exports | Use |
| --- | --- | --- |
| [packages/schema/src/validator.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/validator.ts) | [`compile`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/validator.ts#L14) [`Validator`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/validator.ts#L32) | compile to a closure |
| [packages/schema/src/builders.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/builders.ts) | [`obj`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/builders.ts#L219) [`str`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/builders.ts#L44) [`union`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/builders.ts#L121) | typed JSON Schema |

### Every root index.ts export, by source module

**Show all 4 source modules** 24 values 14 types

| Source module | Value exports | Type exports |
| --- | --- | --- |
| [packages/schema/src/builders.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/builders.ts) | `arr` `bigint` `bool` `bytes` `int` `lit` `map` `nul` `nullable` `num` `Optional` `obj` `oneOf` `opt` +6 | `Annotations` `BigintBounds` `LengthBounds` `NumberBounds` `Properties` `Schema` `Static` `StaticObject` |
| [packages/schema/src/checks.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/checks.ts) | `equal` | — |
| [packages/schema/src/types.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/types.ts) | — | `Check` `CompileOptions` `FormatCheck` `JsonSchema` `ParseResult` `ValidationError` |
| [packages/schema/src/validator.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/validator.ts) | `CoercingValidator` `compile` `Validator` | — |

Generated by parsing the `export { … } from` statements at build time.

*03 Infra*

## Compile and the three queries

> **Takeaway** `compile(schema)` calls `compileCheck` immediately and returns a `Validator`. `check(value)` is the fast path: a boolean, no allocation for most schemas, and a plain function you can pass around. `errors(value)` builds the explainer on the first failure and returns an empty array for a valid value. `validate` combines them into `{ ok, value }` or `{ ok: false, errors }` without changing the value.

![compile once, then check / errors / validate](images/sch_compile.svg)

compile once, then check / errors / validate

### Key points

- With `options.coerce === true` you get a `CoercingValidator`, which adds `coerce()` and `parse()`.
- The explainer is cached. A schema whose values always pass never pays for `errors()`.

### How it works

1. `const read = compile(Read)`.
2. `if (read.check(value)) value.path`.
3. On failure, `read.errors(value)` or `read.validate(value)`.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/schema/src/validator.ts L14](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/validator.ts#L14) | `compile()` | the entry |
| [packages/schema/src/validator.ts L34](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/validator.ts#L34) | `check` | the fast path |
| [packages/schema/src/validator.ts L50](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/validator.ts#L50) | `errors()` | explain only on failure |

*04 Infra*

## Builders

> **Takeaway** Builders return plain JSON Schema. An object such as `Read` can go straight into a tool definition or `JSON.stringify`. `Static<typeof Read>` is the type it accepts. `default` is only an annotation; validation does not insert it.

![Builders return plain JSON Schema](images/sch_builders.svg)

Builders return plain JSON Schema

### Key points

- `obj` is a closed object by default. `{ open: true }` allows other fields.
- A union of objects tagged by a `lit()` property checks only the branch the tag selects, and reports the error on the tag.
- You write a `recursive` schema's type yourself, because TypeScript cannot infer it.

### How it works

1. `const Read = obj({ path: str({ minLength: 1 }), offset: opt(int({ minimum: 1 })), mode: oneOf(["text", "binary"]) })`.
2. That is `{ type: "object", properties, required: ["path", "mode"], additionalProperties: false }`.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/schema/src/builders.ts L219](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/builders.ts#L219) | `obj()` | objects |
| [packages/schema/src/builders.ts L44](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/builders.ts#L44) | `str()` | strings |
| [packages/schema/src/builders.ts L121](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/builders.ts#L121) | `union()` | anyOf |
| [packages/schema/src/index.ts L26](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/index.ts#L26) | `Static` | the inferred type |

*05 Infra*

## Error paths

> **Takeaway** Each error carries a JSON Pointer path, a keyword and a message. A missing field is reported on that field (`required` / `missing`). An extra field on a closed object is `additionalProperties` / `unknown field`. Validation never modifies the schema, so a frozen schema works.

![Errors are JSON Pointers, reported on the field](images/sch_errors.svg)

Errors are JSON Pointers, reported on the field

### Key points

- The README's example: `{ offset: 0, extra: true }` reports a missing `path`, a missing `mode`, `offset` below 1, and the unknown field `extra`.

### How it works

1. `read.errors(value)` returns `ValidationError[]`.
2. Paths look like `/offset`, not dotted paths.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/schema/src/explain.ts L23](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/explain.ts#L23) | `Explainer` | the explainer used on failure |
| [packages/schema/README.md L39](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/README.md#L39) | `README` | a concrete error list |

*06 Infra*

## Drafts and formats

> **Takeaway** The default draft is 2020-12; pass `draft: "7"` for the other. The README says it passes 2,222 of the 2,223 core tests in the official JSON-Schema-Test-Suite. Without `formats`, `format` is only an annotation and is not checked.

![Drafts 2020-12 and 7; format is an annotation by default](images/sch_drafts.svg)

Drafts 2020-12 and 7; format is an annotation by default

### Key points

- `formats` covers the formats 2020-12 defines, plus `url` and `json-pointer-uri-fragment`. You can pass your own map.
- A dangling `$ref` throws at compile time by default. `unresolvedRefs: "reject"` fails only values at that place, with `unresolved reference …`, and the rest of the schema still works.

### How it works

1. `compile(schema, { draft: "7", formats, unresolvedRefs: "reject" })`.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/schema/README.md L7](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/README.md#L7) | `README` | the test-suite count |
| [packages/schema/src/formats/index.ts L31](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/formats/index.ts#L31) | `formats/` | optional format checks |

*07 Infra*

## Static and TypeBox

> **Takeaway** `Static` infers the value type from the builders' type shapes. It also reads part of TypeBox 1.x (String, Object, Union, Tuple and others) without importing TypeBox. `Intersect`, `Cyclic` and `Ref` become `unknown` where they stand. `unsafe<T>(schema)` sets the type to the `T` you wrote and does not check `T` at run time.

![Static infers a type from the builders](images/sch_types.svg)

Static infers a type from the builders

### Key points

- JSON Schema that was not built with these builders has `Static` `unknown`.

### How it works

1. `type Read = Static<typeof Read>`.
2. Use `unsafe<MyType>(schema)` when you already have a type and only want to attach a schema.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/schema/src/index.ts L26](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/index.ts#L26) | `Static` | type inference |
| [packages/schema/src/typebox-static.ts L1](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/typebox-static.ts#L1) | `typebox-static.ts` | reads TypeBox's shapes |
| [packages/schema/src/builders.ts L162](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/builders.ts#L162) | `unsafe()` | an unchecked type |

*08 Infra*

## $ref

> **Takeaway** A `$ref` is resolved when you `compile`, not on every `check`. References inside the document use `$id`; other documents go in `options.schemas`, indexed by URI. A miss throws by default.

![$ref is resolved at compile time](images/sch_refs.svg)

$ref is resolved at compile time

### Key points

- `recursive(id, fn)` turns `self` into `{ $ref: id }`. Recursive ids inside one schema must be unique.
- Schemas from MCP servers may contain dangling references. Use `unresolvedRefs: "reject"` for those.

### How it works

1. `compile(schema, { schemas: { "https://example.com/point.json": point } })`.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/schema/src/resolver.ts L59](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/resolver.ts#L59) | `resolver.ts` | resolves $ref |
| [packages/schema/src/builders.ts L177](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/src/builders.ts#L177) | `recursive()` | recursive schemas |

*09 Infra*

## Where it sits in Pi

> **Takeaway** In v1.10.0 it is the shared base: `pi-agent-core`, `pi-ai`, `pi-mcp`, `chord`, `pi-durable`, `pi-coding-agent` and p4 all depend on it. `pi-coding-agent` depends on it directly, and does not depend on `pi-durable` or `chord`.

![It sits at the bottom of the dependency graph](images/sch_pi.svg)

It sits at the bottom of the dependency graph

### Key points

- Chord re-exports builders such as `obj` and `str` from its own root, so plugin code usually imports them from chord.

### How it works

1. Look at each package.json: `@earendil-works/pi-schema` is in dependencies.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/agent/package.json L27](https://github.com/earendil-works/pi/blob/v1.10.0/packages/agent/package.json#L27) | `agent` | an agent-core dependency |
| [packages/coding-agent/package.json L48](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/package.json#L48) | `coding-agent` | a direct CLI dependency |
| [packages/chord/package.json L173](https://github.com/earendil-works/pi/blob/v1.10.0/packages/chord/package.json#L173) | `chord` | schemas for contracts |

*10 Infra*

## Extension points

**`compile(schema, options)`** Draft, formats, cross-document $refs, dangling refs, and coerce.

**`formats`** An optional import. Without it, format is only an annotation.

**`builders`** obj, str, union and the rest. Chord re-exports them for plugin contracts.

**`unsafe<T>`** Attach a schema while you choose the type.

*11 Infra*

## Tests

> **Takeaway** Tests cover the types the builders infer, the compiled checks, error paths, both drafts, and the official JSON Schema core cases the package wires in.

| Test file | cases |
| --- | --- |
| [packages/schema/test/coerce-typebox.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/test/coerce-typebox.test.ts) | 219 |
| [packages/schema/test/coerce.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/test/coerce.test.ts) | 48 |
| [packages/schema/test/validator.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/test/validator.test.ts) | 40 |
| [packages/schema/test/builders.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/test/builders.test.ts) | 9 |
| [packages/schema/test/typebox-static.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/test/typebox-static.test.ts) | 7 |
| [packages/schema/test/shared.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/test/shared.test.ts) | 2 |
| [packages/schema/test/conformance.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/test/conformance.test.ts) | 1 |
| [packages/schema/test/equal.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/schema/test/equal.test.ts) | 1 |

Cases = occurrences of `it(` / `test(` in the source (static count; tests were not run).

*12 Infra*

## Cross-links

### [chord](https://pi-analysis-apv.pages.dev/blog/chord/)

contract members are JSON Schema written with these builders

Done

### [agent-core](https://pi-analysis-apv.pages.dev/blog/agent-core/)

pi-schema is now a runtime dependency

Done

### [mcp](https://pi-analysis-apv.pages.dev/blog/mcp/)

config and tool inputs are checked with it

Done

### [coding-agent](https://pi-analysis-apv.pages.dev/blog/coding-agent/)

depends on schema directly, not on durable

Done

## Also see

- [▶ Package slides (10)](https://pi-analysis-apv.pages.dev/code/v1.10.0/packages/schema/slides.html)
- [GitHub · packages/schema · v1.10.0](https://github.com/earendil-works/pi/tree/v1.10.0/packages/schema)
