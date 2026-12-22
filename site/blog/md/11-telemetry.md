# telemetry

与厂商无关的遥测契约与类型化 schema 工具。

| | |
| --- | --- |
| 图 | 8 |
| 阅读 | 约 6 分钟 / 13 min |
| 交互版 | [打开](https://pi-analysis-apv.pages.dev/code/v1.10.0/packages/telemetry/index.html) |
| 长文版 | [打开](https://pi-analysis-apv.pages.dev/blog/telemetry/) |
| 版本 | Pi v1.10.0 (`23b38e6`) |

| | |
| --- | --- |
| 版本 | 1.10.0 |
| 源文件 | 8 |
| 源码行 | 1,630 |
| 测试文件 | 6 |
| 测试用例 | 32 |
| 导出路径 | 3 |

**依赖** 无内部依赖 **被依赖** [pi-ai](https://pi-analysis-apv.pages.dev/blog/pi-ai/) [chord](https://pi-analysis-apv.pages.dev/blog/chord/) [durable](https://pi-analysis-apv.pages.dev/blog/durable/)

> **这个包是什么** `pi-telemetry` 是 pi 的遥测**契约**，而不是遥测系统：一个回调式的 `TelemetryContext.startSpan(options, callback)`，一个同时充当子上下文的 `TelemetrySpan`（属性、事件、状态），两个参考实现（共享的 `NOOP_TELEMETRY_CONTEXT` 与确定性的 `InMemoryTelemetryContext`），一套与测试框架无关的适配器一致性用例，以及把可序列化 schema 变成精确 TypeScript 类型的工具。它不导出任何数据、没有运行时依赖、不用环境上下文；真正对接 OpenTelemetry 或 Sentry 的是适配器。

1,630 行 TypeScript，导入路径包括 `.`、`./render` 与 `./testing`，零运行时依赖。`pi-ai` 在 `ProviderRequestOptions.telemetry` 上接受一个 `TelemetrySpan`，并用 `createTypedSpanStarter` 自己开 span。`chord`、`durable` 等包也依赖这个契约。

*01 Infra*

## 一个契约、两个参考实现、一套一致性测试

> **一句话结论** `index.ts` 声明契约类型、schema 定义与全部类型推导，以及 `createTypedSpanStarter()`；`noop.ts` 是一个冻结的惰性 span；`memory.ts` 是记录到内存的参考适配器，在父 span 已结束或记录失败时退回 no-op。`./testing` 子路径放适配器一致性套件，它是包里唯一使用 Node API（`node:assert/strict`）的部分。

![pi-telemetry 的结构：契约、两个参考上下文与 ./testing](images/tel_arch.svg)

pi-telemetry 的结构：契约、两个参考上下文与 ./testing

### 要点

- 根入口只有 4 个值导出：`defineTelemetrySchema`、`createTypedSpanStarter`、`NOOP_TELEMETRY_CONTEXT` 与 `InMemoryTelemetryContext`，其余全是类型。
- 没有运行时依赖：package.json 只有 `@types/node` 与 `vitest` 两个 devDependencies。
- 别和 coding-agent 的 `core/telemetry.ts` 混淆：那是“安装遥测”开关（`PI_TELEMETRY` 或设置项），与这个包无关。

### 工作原理

1. 可选遥测：函数参数默认 `telemetryContext = NOOP_TELEMETRY_CONTEXT`，调用方想要时再传真实的上下文。
2. 测试：`new InMemoryTelemetryContext()`，跑被测代码，再断言 `getSpans()`。
3. 写适配器：实现 `TelemetryContext`，再用 `./testing` 的 `createTelemetryAdapterConformance()` 验证。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/telemetry/src/index.ts L102](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L102) | `TelemetryContext` | 契约 |
| [packages/telemetry/src/noop.ts L37](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/noop.ts#L37) | `NOOP_TELEMETRY_CONTEXT` | 共享的惰性上下文 |
| [packages/telemetry/src/memory.ts L313](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/memory.ts#L313) | `InMemoryTelemetryContext` | 参考适配器 |
| [packages/telemetry/src/testing/index.ts L1](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/testing/index.ts#L1) | `./testing` | 一致性套件入口 |
| [packages/telemetry/package.json L8](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/package.json#L8) | `exports` | 两个导入路径 |

*02 Infra*

## 公共 API

> **一句话结论** 3 个导入路径。根入口 index.ts 自己声明了大部分 API，并从 noop.ts / memory.ts 再导出两个上下文：合计 8 个值和 52 个类型——值只有两个上下文与两个 schema 函数，其余全是类型（契约、schema 形状与推导工具）。

| 导入路径 | 目标 | 说明 |
| --- | --- | --- |
| `@earendil-works/pi-telemetry` | `./dist/index.js` | 契约类型、no-op 与内存上下文、schema 定义与类型化启动器 |
| `@earendil-works/pi-telemetry/render` | `./dist/render.js` | 把记录渲染成文本 |
| `@earendil-works/pi-telemetry/testing` | `./dist/testing/index.js` | 与测试框架无关的适配器一致性套件（使用 node:assert） |

[package.json · exports L8](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/package.json#L8)

### 常用导出

| 模块 | 常用导出 | 用途 |
| --- | --- | --- |
| [packages/telemetry/src/index.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts) | [`TelemetryContext`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L102) [`TelemetrySpan`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L109) [`SpanOptions`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L24) [`SpanStatus`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L30) | 回调式的 span 契约 |
| [packages/telemetry/src/noop.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/noop.ts) | [`NOOP_TELEMETRY_CONTEXT`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/noop.ts#L37) | 遥测关闭时的默认上下文 |
| [packages/telemetry/src/memory.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/memory.ts) | [`InMemoryTelemetryContext`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/memory.ts#L313) [`RecordedTelemetrySpan`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/memory.ts#L37) | 确定性的内存记录与快照 |
| [packages/telemetry/src/index.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts) | [`defineTelemetrySchema`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L179) [`TelemetrySchemaDefinition`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L172) | 可序列化的 schema |
| [packages/telemetry/src/index.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts) | [`createTypedSpanStarter`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L456) [`TypedSpanStarter`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L425) [`SchemaTelemetrySpan`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L329) | 按 schema 检查的 span 启动器 |

### 子路径 ./testing

| 模块 | 常用导出 | 用途 |
| --- | --- | --- |
| [packages/telemetry/src/testing/conformance.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/testing/conformance.ts) | [`createTelemetryAdapterConformance`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/testing/conformance.ts#L44) | 9 个一致性用例 |
| [packages/telemetry/src/testing/types.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/testing/types.ts) | [`TelemetryAdapterFixture`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/testing/types.ts#L5) [`TelemetryAdapterFixtureFactory`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/testing/types.ts#L14) [`TelemetryAdapterConformanceCase`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/testing/types.ts#L17) | fixture 与用例的类型 |

### 根入口的全部导出（按声明所在模块，逐行链接）

| 来源模块 | 值导出 | 类型导出 |
| --- | --- | --- |
| [packages/telemetry/src/index.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts) | [`defineTelemetrySchema`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L179) [`createTypedSpanStarter`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L456) | [`AttributeValue`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L3) [`SpanAttributes`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L5) [`TelemetryCarrier`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L10) [`TelemetryPropagation`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L13) [`SpanLink`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L19) [`SpanOptions`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L24) [`SpanStatus`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L30) [`StoredSpan`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L36) [`StoredTrace`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L54) [`TraceQuery`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L59) [`MetricQuery`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L74) [`StoredMetric`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L82) [`TelemetryStore`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L95) [`TelemetryContext`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L102) [`TelemetrySpan`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L109) [`TelemetryAttributeType`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L132) [`TelemetryAttributeMetadata`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L134) [`TelemetryAttributeDefinition`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L140) [`TelemetryStartAttributeDefinition`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L150) [`TelemetryEventAttributeDefinition`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L151) [`TelemetryEventDefinition`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L153) [`TelemetryParentDefinition`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L158) [`TelemetrySpanDefinition`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L163) [`TelemetrySchemaDefinition`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L172) [`InferRequiredAndOptionalAttributes`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L229) [`InferStartAttributes`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L239) [`InferOptionalAttributes`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L242) [`ExactTelemetryAttributes`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L247) [`InferEventAttributes`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L250) [`TelemetrySchemaSpanName`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L253) [`TelemetrySchemaSpanStartAttributes`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L260) [`TelemetrySchemaSpanEndAttributes`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L270) [`TelemetrySchemaSpanEventName`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L287) [`TelemetrySchemaSpanEventAttributes`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L302) [`SchemaTelemetrySpan`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L329) [`TelemetrySchemaSpanUnion`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L347) [`TypedSpanStarter`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L425) |
| [packages/telemetry/src/metrics.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/metrics.ts) | — | [`HistogramOptions`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/metrics.ts#L15) [`InstrumentOptions`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/metrics.ts#L10) [`SchemaTelemetryCounter`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/metrics.ts#L102) [`SchemaTelemetryHistogram`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/metrics.ts#L109) [`TelemetryCounter`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/metrics.ts#L20) [`TelemetryHistogram`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/metrics.ts#L28) [`TelemetryMetricAttributeDefinition`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/metrics.ts#L43) [`TelemetryMetricDefinition`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/metrics.ts#L45) [`TelemetryMetrics`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/metrics.ts#L37) [`TelemetryUpDownCounter`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/metrics.ts#L24) [`TypedTelemetryMetrics`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/metrics.ts#L116) |
| [packages/telemetry/src/metrics.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/metrics.ts) | [`createTypedMetrics`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/metrics.ts#L129) | — |
| [packages/telemetry/src/noop.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/noop.ts) | [`NOOP_TELEMETRY_CONTEXT`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/noop.ts#L37) [`NOOP_TELEMETRY_METRICS`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/noop.ts#L13) [`NOOP_TELEMETRY_PROPAGATION`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/noop.ts#L20) | — |
| [packages/telemetry/src/memory.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/memory.ts) | — | [`RecordedTelemetryEvent`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/memory.ts#L27) [`RecordedTelemetryLink`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/memory.ts#L32) [`RecordedTelemetryMeasurement`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/memory.ts#L52) [`RecordedTelemetrySpan`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/memory.ts#L37) |
| [packages/telemetry/src/memory.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/memory.ts) | [`InMemoryTelemetryContext`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/memory.ts#L313) [`telemetryNow`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/memory.ts#L116) | — |

由构建脚本扫描 index.ts 自身的 `export` 声明并展开 `export { … } from` 生成；每个符号链接到 v1.10.0 中的定义行。

*03 Infra*

## span、属性、事件、状态与上下文

> **一句话结论** 一个 span 是一次操作的计时记录，带属性（事实）、事件（时刻）和状态（`ok` / `error`）。`TelemetryContext` 只有一个方法 `startSpan()`；回调拿到的 `TelemetrySpan` 继承自 `TelemetryContext`，所以它本身就是子 span 的父上下文。属性值只能是字符串、数字、布尔或它们的只读数组。

![span、属性、事件、状态，以及作为上下文的 TelemetrySpan](images/tel_model.svg)

span、属性、事件、状态，以及作为上下文的 TelemetrySpan

### 要点

- 没有 `end()`：`startSpan()` 拥有结束时机，回调的返回值或 promise 落定时 span 才结束。
- 父子关系完全靠显式传参：把回调里的 span 传给下层代码。包里没有 `AsyncLocalStorage`。
- span 是诊断数据而不是业务状态：记录与否不能改变操作是否执行、成功或失败。

### 工作原理

1. `ctx.startSpan({ name, attributes }, async (span) => { … span.setAttributes({ found }) … })`。
2. 子 span：在回调里 `span.startSpan({ name: 'child' }, …)`。
3. 预期失败（返回 `{ ok: false }`）要显式 `span.setStatus({ status: 'error', error: { name, message } })`。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/telemetry/src/index.ts L3](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L3) | `AttributeValue` | 属性值 |
| [packages/telemetry/src/index.ts L24](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L24) | `SpanOptions` | 名字与开始属性 |
| [packages/telemetry/src/index.ts L30](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L30) | `SpanStatus` | ok / error |
| [packages/telemetry/src/index.ts L109](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L109) | `TelemetrySpan` | span 即上下文 |

*04 Infra*

## 一次 startSpan() 的生命周期

> **一句话结论** `startSpan()` 同步调用回调恰好一次。回调正常返回或 promise 兑现 → 状态保持 `ok`；同步抛错或 promise 拒绝 → 自动设为 `error { name, message }`——除非回调已经显式 `setStatus()`。`settleSpan()` 只执行一次，记下结束序号；返回的 promise 以同一个值兑现或拒绝。结束之后的记录调用全部静默无效。

![一次 startSpan()：进入回调、自动与显式状态、结束](images/tel_lifecycle.svg)

一次 startSpan()：进入回调、自动与显式状态、结束

### 要点

- 显式状态优先于自动状态：先 `setStatus({ status: 'ok' })` 再抛错，span 仍是 `ok`。
- 父 span 已结束时再开子 span，或创建记录本身失败，都会走 `NOOP_TELEMETRY_CONTEXT`：业务回调照常执行，只是不记录。
- 错误详情的读取是被动的：读 `error.name` 抛错时，状态退回为不带详情的 `error`。

### 工作原理

1. `startInMemorySpan()`：检查父 span → `createSpan()` → `callback(span)` → `Promise.resolve(result).then(settle ok, settle error)`。
2. 同步抛错：先 `settleSpan(…, true, error)`，再 `return Promise.reject(error)`。
3. 每个记录方法开头都是 `if (recordedSpan.settled) return;`，主体包在 `try { … } catch {}` 里。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/telemetry/src/memory.ts L161](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/memory.ts#L161) | `createSpan()` | 一次 span 的全过程 |
| [packages/telemetry/src/memory.ts L273](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/memory.ts#L273) | `settled` | 只结束一次 |
| [packages/telemetry/src/memory.ts L254](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/memory.ts#L254) | `setStatus()` | 自动 error 状态 |
| [packages/telemetry/src/noop.ts L4](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/noop.ts#L4) | `startNoopSpan()` | no-op 的同一套语义 |

*05 Infra*

## 适配器契约与一致性套件

> **一句话结论** README 为适配器列出 9 条规则：同步且只调用一次回调、保留返回值与拒绝值、promise 落定前保持 span 打开、自动与显式状态、`setStatus` 最后一次生效、`setAttributes` 合并、记录方法被动不抛错、结束后调用无效、失败的记录调用整体忽略。`./testing` 的 `createTelemetryAdapterConformance(factory)` 把这些写成 5 组共 9 个与测试框架无关的用例。

![适配器契约的 9 条规则与 9 个一致性用例](images/tel_contract.svg)

适配器契约的 9 条规则与 9 个一致性用例

### 要点

- 用例是普通对象 `{ group, name, run() }`，可以注册进 vitest、node:test 或任何框架；pi 自己的测试把它们挂到 `InMemoryTelemetryContext` 上。
- 被动性用 `Proxy` 检验：读取、枚举、取原型时都抛错的载荷不能让适配器抛错，也不能留下半条记录。
- fixture 的 `getSpans()` 返回规范化的 `RecordedTelemetrySpan[]`，可以先 flush 异步导出器。

### 工作原理

1. `createTelemetryAdapterConformance(async () => ({ context, getSpans, [Symbol.asyncDispose] }))`。
2. `for (const group of new Set(cases.map(c => c.group))) describe(group, () => …it(c.name, () => c.run()))`。
3. 每个用例 `await using fixture = await factory()`：一个用例一个全新的适配器，结束时自动释放。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/telemetry/README.md L123](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/README.md#L123) | `README · Adapter Contract` | 9 条规则 |
| [packages/telemetry/src/testing/conformance.ts L44](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/testing/conformance.ts#L44) | `createTelemetryAdapterConformance()` | 9 个用例 |
| [packages/telemetry/src/testing/conformance.ts L12](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/testing/conformance.ts#L12) | `createCase()` | 读取即抛错的载荷 |
| [packages/telemetry/src/testing/types.ts L5](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/testing/types.ts#L5) | `TelemetryAdapterFixture` | fixture 契约 |
| [packages/telemetry/test/conformance.test.ts L5](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/test/conformance.test.ts#L5) | `conformance.test.ts` | 跑在内存适配器上 |

*06 Infra*

## 内存参考适配器

> **一句话结论** `InMemoryTelemetryContext` 每个实例有一份状态：span 数组、`nextSpanId` 与 `nextEndSequence`。id 按开始顺序分配，`endSequence` 按结束顺序分配，所以嵌套与并发的结果是确定的，不需要时间戳。`getSpans()` 返回分离的快照：属性、数组、事件和状态全部复制，内部的 `explicitStatus` 不暴露。

![InMemoryTelemetryContext：id、结束序号与分离的快照](images/tel_memory.svg)

InMemoryTelemetryContext：id、结束序号与分离的快照

### 要点

- 一致性用例里，`second-child` 同步返回、先结束（endSequence 1），`first-child` 等闸门打开才结束（2），`parent` 最后（3）。
- 回调运行中调用 `getSpans()`：看到 `settled: false` 且没有 `endSequence`。
- 存储无上限且只在本进程内：用于测试与本地诊断，每个测试 new 一个实例。

### 工作原理

1. `createSpan()`：`id: state.nextSpanId++`、`parentId: parent?.id ?? null`、复制开始属性（丢弃 `undefined`）。
2. `mergeAttributes()` 先复制再合并；中途抛错时整个调用被忽略，原属性不变。
3. `getSpans()` 只在结束过的 span 上加 `endSequence` 字段。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/telemetry/src/memory.ts L37](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/memory.ts#L37) | `RecordedTelemetrySpan` | 快照形状 |
| [packages/telemetry/src/memory.ts L161](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/memory.ts#L161) | `createSpan()` | 分配 id |
| [packages/telemetry/src/memory.ts L141](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/memory.ts#L141) | `copyAttributes()` | 合并属性 |
| [packages/telemetry/src/memory.ts L473](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/memory.ts#L473) | `getSpans()` | 分离的快照 |
| [packages/telemetry/test/conformance.test.ts L26](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/test/conformance.test.ts#L26) | `detached snapshots test` | 快照不可变 |

*07 pi-agent-core*

## 可序列化的 schema

> **一句话结论** `TelemetrySchemaDefinition` 是普通 JSON：`version` 加 `spans` 表。每个 span 定义描述、父子规则（`any` / `root_or_external` / 列出的 span）、开始属性（每个都声明 `required`）、结束属性（总是可选）、事件（属性声明 `required`）以及状态规则 `{ default: 'ok', errorWhen }`。属性有 6 种类型，可带封闭集合、示例、`sensitive` 与 `cardinality`。

![可序列化的 schema：span、属性、事件与规则](images/tel_schema.svg)

可序列化的 schema：span、属性、事件与规则

### 要点

- `defineTelemetrySchema()` 是类型化的恒等函数：原样返回参数，不做运行时校验，也不强制父子规则。
- start 与 end 只说明值“何时可知”，最后都落在同一个后端 span 的同一个属性袋里。
- 父子规则、`sensitive`、`cardinality` 都是描述性元数据：适配器不需要理解 schema 对象。

### 工作原理

1. 用 `as const` 写 schema（或内联），让字面量类型保留下来。
2. `values: ['account', 'project']` 让这个属性的类型变成 `'account' | 'project'`；数组用 `elementValues`。
3. 因为是 JSON，schema 可以导出给文档或外部校验工具。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/telemetry/src/index.ts L172](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L172) | `TelemetrySchemaDefinition` | 顶层形状 |
| [packages/telemetry/src/index.ts L163](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L163) | `TelemetrySpanDefinition` | 一个 span 的定义 |
| [packages/telemetry/src/index.ts L140](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L140) | `TelemetryAttributeDefinition` | 6 种属性类型 |
| [packages/telemetry/src/index.ts L158](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L158) | `TelemetryParentDefinition` | 父子规则 |
| [packages/telemetry/src/index.ts L179](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L179) | `defineTelemetrySchema()` | 恒等函数 |

*08 pi-agent-core*

## 类型化的 span 启动器

> **一句话结论** `createTypedSpanStarter(ctx, [A, B])` 把一个父上下文绑定到若干 schema 的合并词汇上。编译期：每个 span 名一个重载，开始属性必须精确（缺 required、多余的键、封闭集合外的值都报错），跨 schema 的重名 span 直接让参数类型失效。运行时它只是 `ctx.startSpan({ name, attributes }, …)`，再把绑定到子 span 的新启动器交给回调。

![createTypedSpanStarter：编译期检查，运行时薄包装](images/tel_typed.svg)

createTypedSpanStarter：编译期检查，运行时薄包装

### 要点

- 回调签名是 `(span, startChildSpan)`：`span` 只接受这个 span 声明的事件和结束属性，`startChildSpan` 已绑定到 `span`。
- 类型为联合的名字（`'operation' | 'request'`）必须先收窄，名字与属性的对应关系才不会丢。
- schema 值只参与类型推导：运行时不检查、不合并、不保留；传一个读取即抛错的数组也不会出错（有测试）。

### 工作原理

1. `const start = createTypedSpanStarter(ctx, [operationSchema, requestSchema])`。
2. `await start('operation', { kind: 'read' }, (_op, child) => child('request', { provider: 'example' }, (req) => …))`。
3. 单独声明的 schema 数组要加 `as const`，才能保持元组类型。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/telemetry/src/index.ts L456](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L456) | `createTypedSpanStarter()` | 入口 |
| [packages/telemetry/src/index.ts L431](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L431) | `bindTypedSpanStarter()` | 运行时的全部实现 |
| [packages/telemetry/src/index.ts L425](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L425) | `TypedSpanStarter` | 按名重载 |
| [packages/telemetry/src/index.ts L400](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L400) | `UniqueTelemetrySchemas` | 拒绝重名 span |
| [packages/telemetry/src/index.ts L247](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L247) | `ExactTelemetryAttributes` | 拒绝多余的键 |

*09 pi-ai*

## 在 pi 里的位置

> **一句话结论** pi-telemetry 拥有契约。`pi-ai` 在 `ProviderRequestOptions.telemetry` 上接受一个 `TelemetrySpan`，并用 `createTypedSpanStarter` 按 `AI_TELEMETRY_SCHEMA` 开 span。`chord` 与 `durable` 各自调用 `defineTelemetrySchema`。`pi-agent-core` 不导入这个包，源码里也没有 `AGENT_TELEMETRY_SCHEMAS`。

![在 pi 里：pi-ai 传递 telemetryContext；分工与安全规则](images/tel_pi.svg)

在 pi 里：pi-ai 传递 telemetryContext；分工与安全规则

### 要点

- pi-ai 的 src 里没有一处 `startSpan`：开 span 的是拿到上下文的 provider 实现或更上层的代码。
- pi-ai 的测试检查了 8 条流式 / 延迟分派路径（provider 与 Models 各 4 条）和图像分派，拿到的都是同一个对象。
- 安全规则：不要把上下文或 span 存进记录、消息、快照或 deferred handle；属性避开提示词、输出、文件内容与凭据。

### 工作原理

1. `streamSimple(model, context, { telemetryContext: span })`：把当前 span 作为这次请求的父上下文。
2. 自定义 provider 在 `stream(model, context, options)` 里读 `options.telemetryContext`，自己决定开哪些子 span。
3. 适配器可以在内部激活后端的环境上下文以便自动埋点，但 pi 代码始终显式传递父上下文。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/ai/src/types.ts L170](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/types.ts#L170) | `ProviderRequestOptions.telemetry` | 选项字段 |
| [packages/ai/src/api/simple-options.ts L61](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/api/simple-options.ts#L61) | `buildBaseOptions()` | 原样传递 |
| [packages/ai/test/telemetry-options.test.ts L83](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/test/telemetry-options.test.ts#L83) | `telemetry-options.test.ts` | 每条分派路径 |
| [packages/telemetry/README.md L497](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/README.md#L497) | `README · Pi Package Integration` | 分工 |
| [packages/telemetry/README.md L513](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/README.md#L513) | `README · Security and Portability` | 安全与可移植性 |

*10 Infra*

## 扩展点

**`TelemetryContext`** 实现它就是一个适配器：把 startSpan 映射到 OpenTelemetry、Sentry、日志或任何后端。

**`createTelemetryAdapterConformance(factory)`** 用 9 个一致性用例验证你的适配器，可注册到任何测试框架。

**`defineTelemetrySchema + createTypedSpanStarter`** 为自己的领域定义封闭的 span 词汇，在编译期检查名字与属性。

**`ProviderRequestOptions.telemetryContext`** 把父 span 交给 pi-ai 的一次请求；provider 实现决定开哪些子 span。

**`InMemoryTelemetryContext`** 在测试里断言你的代码产生了哪些 span、属性、事件与状态。

*11 Infra*

## 测试

> **一句话结论** 两个测试文件：conformance.test.ts 把 9 个一致性用例跑在 InMemoryTelemetryContext 上，并检查快照是分离的；telemetry.test.ts 覆盖 schema 的类型推导（9 处 @ts-expect-error）、多 schema 启动器的父子绑定与 NOOP 上下文。pi-ai 另有 telemetry-options.test.ts 检查 telemetryContext 在每条分派路径上不变。

| 测试文件 | 用例 |
| --- | --- |
| [packages/telemetry/test/render.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/test/render.test.ts) | 10 |
| [packages/telemetry/test/propagation.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/test/propagation.test.ts) | 6 |
| [packages/telemetry/test/store.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/test/store.test.ts) | 6 |
| [packages/telemetry/test/telemetry.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/test/telemetry.test.ts) | 5 |
| [packages/telemetry/test/metrics.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/test/metrics.test.ts) | 4 |
| [packages/telemetry/test/conformance.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/test/conformance.test.ts) | 1 |

用例数 = 源码中 `it(` / `test(` 的出现次数（静态统计，不运行测试）。

*12 Infra*

## 交叉链接

### [pi-ai](https://pi-analysis-apv.pages.dev/blog/pi-ai/)

在请求选项上接受并传递 telemetryContext

已完成

### [agent-core](https://pi-analysis-apv.pages.dev/blog/agent-core/)

README 计划由它拥有 pi 的 AI 请求与 Harness schema

已完成

### [coding-agent](https://pi-analysis-apv.pages.dev/blog/coding-agent/)

同名但无关的“安装遥测”开关

已完成

### [evals](https://pi-analysis-apv.pages.dev/blog/evals/)

另一种观测方式：评测运行的 token、工具调用、耗时与成本

已完成

## 延伸

- [▶ 本包演示（10 页）](https://pi-analysis-apv.pages.dev/code/v1.10.0/packages/telemetry/slides.html)
- [GitHub · packages/telemetry · v1.10.0](https://github.com/earendil-works/pi/tree/v1.10.0/packages/telemetry)

---

# English

Vendor-neutral telemetry contracts and typed schema utilities for pi.

*8 diagrams · 13 min · [Interactive](https://pi-analysis-apv.pages.dev/code/v1.10.0/packages/telemetry/index.html) · [Blog](https://pi-analysis-apv.pages.dev/blog/telemetry/)*

| | |
| --- | --- |
| version | 1.10.0 |
| src files | 8 |
| src LOC | 1,630 |
| test files | 6 |
| test cases | 32 |
| export paths | 3 |

**Depends on** no internal deps **Used by** [pi-ai](https://pi-analysis-apv.pages.dev/blog/pi-ai/) [chord](https://pi-analysis-apv.pages.dev/blog/chord/) [durable](https://pi-analysis-apv.pages.dev/blog/durable/)

> **What this package is** `pi-telemetry` is pi's telemetry **contract**, not a telemetry system: a callback-style `TelemetryContext.startSpan(options, callback)`, a `TelemetrySpan` that doubles as the child context (attributes, events, status), two reference implementations (the shared `NOOP_TELEMETRY_CONTEXT` and the deterministic `InMemoryTelemetryContext`), a runner-independent adapter conformance suite, and utilities that turn serializable schemas into exact TypeScript types. It exports no data, has no runtime dependencies and uses no ambient context; adapters do the actual OpenTelemetry or Sentry work.

1,630 lines of TypeScript, with import paths `.`, `./render` and `./testing`, and no runtime dependencies. `pi-ai` accepts a `TelemetrySpan` on `ProviderRequestOptions.telemetry` and opens spans itself with `createTypedSpanStarter`. `chord`, `durable` and others depend on the same contract.

*01 Infra*

## One contract, two reference contexts, one conformance suite

> **Takeaway** `index.ts` declares the contract types, the schema definitions with all their type inference, and `createTypedSpanStarter()`; `noop.ts` is one frozen inert span; `memory.ts` is the reference adapter that records in memory and falls back to the no-op when the parent has settled or recording fails. The `./testing` subpath holds the adapter conformance suite, the only part of the package that uses a Node API (`node:assert/strict`).

![pi-telemetry: the contract, two reference contexts and ./testing](images/tel_arch.svg)

pi-telemetry: the contract, two reference contexts and ./testing

### Key points

- The root has only 4 value exports — `defineTelemetrySchema`, `createTypedSpanStarter`, `NOOP_TELEMETRY_CONTEXT` and `InMemoryTelemetryContext`; everything else is a type.
- No runtime dependencies: package.json has just two devDependencies, `@types/node` and `vitest`.
- Don't confuse it with coding-agent's `core/telemetry.ts`: that is the install-telemetry switch (`PI_TELEMETRY` or a setting) and has nothing to do with this package.

### How it works

1. Optional telemetry: default a parameter to `telemetryContext = NOOP_TELEMETRY_CONTEXT` and let callers pass a real context when they want one.
2. Tests: `new InMemoryTelemetryContext()`, run the code under test, then assert on `getSpans()`.
3. Writing an adapter: implement `TelemetryContext`, then verify it with `createTelemetryAdapterConformance()` from `./testing`.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/telemetry/src/index.ts L102](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L102) | `TelemetryContext` | the contract |
| [packages/telemetry/src/noop.ts L37](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/noop.ts#L37) | `NOOP_TELEMETRY_CONTEXT` | the shared inert context |
| [packages/telemetry/src/memory.ts L313](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/memory.ts#L313) | `InMemoryTelemetryContext` | the reference adapter |
| [packages/telemetry/src/testing/index.ts L1](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/testing/index.ts#L1) | `./testing` | conformance entry |
| [packages/telemetry/package.json L8](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/package.json#L8) | `exports` | two import paths |

*02 Infra*

## Public API

> **Takeaway** 3 import paths. The root index.ts declares most of the API itself and re-exports the two contexts from noop.ts / memory.ts: 8 values and 52 types in all — the values are just the two contexts and the two schema functions; everything else is a type (the contract, schema shapes and inference utilities).

| Import path | Target | Notes |
| --- | --- | --- |
| `@earendil-works/pi-telemetry` | `./dist/index.js` | contract types, the no-op and in-memory contexts, schema definitions and typed starters |
| `@earendil-works/pi-telemetry/render` | `./dist/render.js` | render recorded spans as text |
| `@earendil-works/pi-telemetry/testing` | `./dist/testing/index.js` | the runner-independent adapter conformance suite (uses node:assert) |

[package.json · exports L8](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/package.json#L8)

### Key exports

| Module | Key exports | Use |
| --- | --- | --- |
| [packages/telemetry/src/index.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts) | [`TelemetryContext`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L102) [`TelemetrySpan`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L109) [`SpanOptions`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L24) [`SpanStatus`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L30) | the callback span contract |
| [packages/telemetry/src/noop.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/noop.ts) | [`NOOP_TELEMETRY_CONTEXT`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/noop.ts#L37) | the default context when telemetry is off |
| [packages/telemetry/src/memory.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/memory.ts) | [`InMemoryTelemetryContext`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/memory.ts#L313) [`RecordedTelemetrySpan`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/memory.ts#L37) | deterministic in-memory recording and snapshots |
| [packages/telemetry/src/index.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts) | [`defineTelemetrySchema`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L179) [`TelemetrySchemaDefinition`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L172) | serializable schemas |
| [packages/telemetry/src/index.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts) | [`createTypedSpanStarter`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L456) [`TypedSpanStarter`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L425) [`SchemaTelemetrySpan`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L329) | span starters checked against schemas |

### Subpath ./testing

| Module | Key exports | Use |
| --- | --- | --- |
| [packages/telemetry/src/testing/conformance.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/testing/conformance.ts) | [`createTelemetryAdapterConformance`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/testing/conformance.ts#L44) | the 9 conformance cases |
| [packages/telemetry/src/testing/types.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/testing/types.ts) | [`TelemetryAdapterFixture`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/testing/types.ts#L5) [`TelemetryAdapterFixtureFactory`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/testing/types.ts#L14) [`TelemetryAdapterConformanceCase`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/testing/types.ts#L17) | fixture and case types |

### Every root export, by declaring module (line-linked)

| Source module | Value exports | Type exports |
| --- | --- | --- |
| [packages/telemetry/src/index.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts) | [`defineTelemetrySchema`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L179) [`createTypedSpanStarter`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L456) | [`AttributeValue`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L3) [`SpanAttributes`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L5) [`TelemetryCarrier`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L10) [`TelemetryPropagation`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L13) [`SpanLink`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L19) [`SpanOptions`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L24) [`SpanStatus`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L30) [`StoredSpan`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L36) [`StoredTrace`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L54) [`TraceQuery`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L59) [`MetricQuery`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L74) [`StoredMetric`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L82) [`TelemetryStore`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L95) [`TelemetryContext`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L102) [`TelemetrySpan`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L109) [`TelemetryAttributeType`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L132) [`TelemetryAttributeMetadata`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L134) [`TelemetryAttributeDefinition`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L140) [`TelemetryStartAttributeDefinition`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L150) [`TelemetryEventAttributeDefinition`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L151) [`TelemetryEventDefinition`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L153) [`TelemetryParentDefinition`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L158) [`TelemetrySpanDefinition`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L163) [`TelemetrySchemaDefinition`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L172) [`InferRequiredAndOptionalAttributes`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L229) [`InferStartAttributes`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L239) [`InferOptionalAttributes`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L242) [`ExactTelemetryAttributes`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L247) [`InferEventAttributes`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L250) [`TelemetrySchemaSpanName`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L253) [`TelemetrySchemaSpanStartAttributes`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L260) [`TelemetrySchemaSpanEndAttributes`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L270) [`TelemetrySchemaSpanEventName`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L287) [`TelemetrySchemaSpanEventAttributes`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L302) [`SchemaTelemetrySpan`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L329) [`TelemetrySchemaSpanUnion`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L347) [`TypedSpanStarter`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L425) |
| [packages/telemetry/src/metrics.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/metrics.ts) | — | [`HistogramOptions`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/metrics.ts#L15) [`InstrumentOptions`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/metrics.ts#L10) [`SchemaTelemetryCounter`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/metrics.ts#L102) [`SchemaTelemetryHistogram`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/metrics.ts#L109) [`TelemetryCounter`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/metrics.ts#L20) [`TelemetryHistogram`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/metrics.ts#L28) [`TelemetryMetricAttributeDefinition`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/metrics.ts#L43) [`TelemetryMetricDefinition`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/metrics.ts#L45) [`TelemetryMetrics`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/metrics.ts#L37) [`TelemetryUpDownCounter`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/metrics.ts#L24) [`TypedTelemetryMetrics`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/metrics.ts#L116) |
| [packages/telemetry/src/metrics.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/metrics.ts) | [`createTypedMetrics`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/metrics.ts#L129) | — |
| [packages/telemetry/src/noop.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/noop.ts) | [`NOOP_TELEMETRY_CONTEXT`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/noop.ts#L37) [`NOOP_TELEMETRY_METRICS`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/noop.ts#L13) [`NOOP_TELEMETRY_PROPAGATION`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/noop.ts#L20) | — |
| [packages/telemetry/src/memory.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/memory.ts) | — | [`RecordedTelemetryEvent`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/memory.ts#L27) [`RecordedTelemetryLink`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/memory.ts#L32) [`RecordedTelemetryMeasurement`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/memory.ts#L52) [`RecordedTelemetrySpan`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/memory.ts#L37) |
| [packages/telemetry/src/memory.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/memory.ts) | [`InMemoryTelemetryContext`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/memory.ts#L313) [`telemetryNow`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/memory.ts#L116) | — |

Generated at build time by scanning index.ts's own `export` declarations and expanding its `export { … } from` statements; each symbol links to its defining line at v1.10.0.

*03 Infra*

## Spans, attributes, events, status and context

> **Takeaway** A span is a timed record of one operation, carrying attributes (facts), events (moments) and a status (`ok` / `error`). `TelemetryContext` has a single method, `startSpan()`; the `TelemetrySpan` the callback receives extends `TelemetryContext`, so it is itself the parent context for child spans. Attribute values are strings, numbers, booleans or readonly arrays of them.

![Spans, attributes, events, status, and TelemetrySpan as the context](images/tel_model.svg)

Spans, attributes, events, status, and TelemetrySpan as the context

### Key points

- There is no `end()`: `startSpan()` owns settlement, and the span ends when the callback's value or promise settles.
- Parentage is purely explicit: pass the callback's span down to lower-level code. There is no `AsyncLocalStorage` in the package.
- A span is diagnostic data, not business state: recording must not change whether an operation runs, succeeds or fails.

### How it works

1. `ctx.startSpan({ name, attributes }, async (span) => { … span.setAttributes({ found }) … })`.
2. A child: `span.startSpan({ name: 'child' }, …)` inside the callback.
3. An expected failure (returning `{ ok: false }`) needs an explicit `span.setStatus({ status: 'error', error: { name, message } })`.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/telemetry/src/index.ts L3](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L3) | `AttributeValue` | attribute values |
| [packages/telemetry/src/index.ts L24](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L24) | `SpanOptions` | name and start attributes |
| [packages/telemetry/src/index.ts L30](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L30) | `SpanStatus` | ok / error |
| [packages/telemetry/src/index.ts L109](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L109) | `TelemetrySpan` | a span is a context |

*04 Infra*

## The life of one startSpan()

> **Takeaway** `startSpan()` calls the callback synchronously, exactly once. A normal return or a resolved promise keeps the status `ok`; a synchronous throw or a rejection sets `error { name, message }` automatically — unless the callback already called `setStatus()`. `settleSpan()` runs once and records the end sequence; the returned promise resolves or rejects with the same value. Recording calls after settlement are silent no-ops.

![One startSpan(): admission, automatic and explicit status, settlement](images/tel_lifecycle.svg)

One startSpan(): admission, automatic and explicit status, settlement

### Key points

- Explicit status beats the automatic one: `setStatus({ status: 'ok' })` and then throw, and the span stays `ok`.
- Starting a child under a settled parent, or a failure while creating the record, goes through `NOOP_TELEMETRY_CONTEXT`: the business callback still runs, it just isn't recorded.
- Reading error details is passive: if reading `error.name` throws, the status falls back to `error` without details.

### How it works

1. `startInMemorySpan()`: check the parent → `createSpan()` → `callback(span)` → `Promise.resolve(result).then(settle ok, settle error)`.
2. A synchronous throw: `settleSpan(…, true, error)` first, then `return Promise.reject(error)`.
3. Every recording method starts with `if (recordedSpan.settled) return;` and wraps its body in `try { … } catch {}`.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/telemetry/src/memory.ts L161](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/memory.ts#L161) | `createSpan()` | one span, start to end |
| [packages/telemetry/src/memory.ts L273](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/memory.ts#L273) | `settled` | settles once |
| [packages/telemetry/src/memory.ts L254](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/memory.ts#L254) | `setStatus()` | automatic error status |
| [packages/telemetry/src/noop.ts L4](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/noop.ts#L4) | `startNoopSpan()` | the same semantics, no recording |

*05 Infra*

## The adapter contract and its conformance suite

> **Takeaway** The README lists 9 rules for adapters: call the callback synchronously and once, preserve return and rejection values, keep the span open until the promise settles, automatic and explicit status, last-write-wins `setStatus`, merging `setAttributes`, passive non-throwing recording, inert calls after settlement, and ignoring a failed recording call whole. `createTelemetryAdapterConformance(factory)` in `./testing` turns them into 9 runner-independent cases in 5 groups.

![The 9 adapter-contract rules and the 9 conformance cases](images/tel_contract.svg)

The 9 adapter-contract rules and the 9 conformance cases

### Key points

- Cases are plain `{ group, name, run() }` objects you can register with vitest, node:test or any runner; pi's own tests run them against `InMemoryTelemetryContext`.
- Passivity is tested with a `Proxy` that throws on read, enumeration and prototype access: the adapter must not throw and must not keep half a record.
- A fixture's `getSpans()` returns normalized `RecordedTelemetrySpan[]` and may flush an async exporter first.

### How it works

1. `createTelemetryAdapterConformance(async () => ({ context, getSpans, [Symbol.asyncDispose] }))`.
2. `for (const group of new Set(cases.map(c => c.group))) describe(group, () => …it(c.name, () => c.run()))`.
3. Each case does `await using fixture = await factory()`: a fresh adapter per case, disposed automatically.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/telemetry/README.md L123](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/README.md#L123) | `README · Adapter Contract` | the 9 rules |
| [packages/telemetry/src/testing/conformance.ts L44](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/testing/conformance.ts#L44) | `createTelemetryAdapterConformance()` | the 9 cases |
| [packages/telemetry/src/testing/conformance.ts L12](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/testing/conformance.ts#L12) | `createCase()` | payloads that throw on read |
| [packages/telemetry/src/testing/types.ts L5](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/testing/types.ts#L5) | `TelemetryAdapterFixture` | the fixture contract |
| [packages/telemetry/test/conformance.test.ts L5](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/test/conformance.test.ts#L5) | `conformance.test.ts` | run against the in-memory adapter |

*06 Infra*

## The in-memory reference adapter

> **Takeaway** Each `InMemoryTelemetryContext` instance has one state: the span array, `nextSpanId` and `nextEndSequence`. Ids follow start order and `endSequence` follows end order, so nesting and concurrency produce deterministic results without timestamps. `getSpans()` returns detached snapshots: attributes, arrays, events and status are all copied, and the internal `explicitStatus` stays hidden.

![InMemoryTelemetryContext: ids, end sequence and detached snapshots](images/tel_memory.svg)

InMemoryTelemetryContext: ids, end sequence and detached snapshots

### Key points

- In the conformance case, `second-child` returns synchronously and ends first (endSequence 1), `first-child` ends once its gate opens (2), and `parent` last (3).
- Calling `getSpans()` while a callback runs shows `settled: false` and no `endSequence`.
- Storage is unbounded and process-local: it is meant for tests and local diagnostics, one fresh instance per test.

### How it works

1. `createSpan()`: `id: state.nextSpanId++`, `parentId: parent?.id ?? null`, copied start attributes (dropping `undefined`).
2. `mergeAttributes()` copies, then merges; if it throws midway the whole call is ignored and the attributes stay unchanged.
3. `getSpans()` adds the `endSequence` field only to settled spans.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/telemetry/src/memory.ts L37](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/memory.ts#L37) | `RecordedTelemetrySpan` | the snapshot shape |
| [packages/telemetry/src/memory.ts L161](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/memory.ts#L161) | `createSpan()` | assigns ids |
| [packages/telemetry/src/memory.ts L141](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/memory.ts#L141) | `copyAttributes()` | merges attributes |
| [packages/telemetry/src/memory.ts L473](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/memory.ts#L473) | `getSpans()` | detached snapshots |
| [packages/telemetry/test/conformance.test.ts L26](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/test/conformance.test.ts#L26) | `detached snapshots test` | snapshots don't leak |

*07 pi-agent-core*

## Serializable schemas

> **Takeaway** A `TelemetrySchemaDefinition` is plain JSON: a `version` plus a `spans` table. Each span declares a description, a parent rule (`any` / `root_or_external` / listed spans), start attributes (each declares `required`), end attributes (always optional), events (whose attributes declare `required`) and a status rule `{ default: 'ok', errorWhen }`. Attributes have 6 types and may carry closed sets, examples, `sensitive` and `cardinality`.

![Serializable schemas: spans, attributes, events and rules](images/tel_schema.svg)

Serializable schemas: spans, attributes, events and rules

### Key points

- `defineTelemetrySchema()` is a typed identity function: it returns its argument, with no runtime validation and no parent-rule enforcement.
- start vs end only says when a value is known; both end up in the same attribute bag of the same backend span.
- Parent rules, `sensitive` and `cardinality` are descriptive metadata: adapters never need to understand schema objects.

### How it works

1. Write the schema `as const` (or inline) so the literal types survive.
2. `values: ['account', 'project']` types the attribute as `'account' | 'project'`; arrays use `elementValues`.
3. Being JSON, a schema can be exported to documentation or external validators.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/telemetry/src/index.ts L172](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L172) | `TelemetrySchemaDefinition` | top-level shape |
| [packages/telemetry/src/index.ts L163](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L163) | `TelemetrySpanDefinition` | one span's definition |
| [packages/telemetry/src/index.ts L140](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L140) | `TelemetryAttributeDefinition` | 6 attribute types |
| [packages/telemetry/src/index.ts L158](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L158) | `TelemetryParentDefinition` | parent rules |
| [packages/telemetry/src/index.ts L179](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L179) | `defineTelemetrySchema()` | identity function |

*08 pi-agent-core*

## Typed span starters

> **Takeaway** `createTypedSpanStarter(ctx, [A, B])` binds one parent context to the combined vocabulary of several schemas. At compile time there is one overload per span name and start attributes must be exact (missing required keys, extra keys and values outside a closed set all fail), while a span name present in two schemas breaks the argument type outright. At run time it is just `ctx.startSpan({ name, attributes }, …)`, handing the callback a new starter bound to the child span.

![createTypedSpanStarter: compile-time checks, a thin run-time wrapper](images/tel_typed.svg)

createTypedSpanStarter: compile-time checks, a thin run-time wrapper

### Key points

- The callback signature is `(span, startChildSpan)`: `span` accepts only this span's declared events and end attributes, and `startChildSpan` is already bound to `span`.
- A union-typed name (`'operation' | 'request'`) must be narrowed first, so the name ↔ attributes correlation is never lost.
- Schema values only drive inference: never inspected, merged or kept at run time; even an array that throws on read is fine (tested).

### How it works

1. `const start = createTypedSpanStarter(ctx, [operationSchema, requestSchema])`.
2. `await start('operation', { kind: 'read' }, (_op, child) => child('request', { provider: 'example' }, (req) => …))`.
3. A separately declared schema array needs `as const` to keep its tuple type.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/telemetry/src/index.ts L456](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L456) | `createTypedSpanStarter()` | entry point |
| [packages/telemetry/src/index.ts L431](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L431) | `bindTypedSpanStarter()` | the whole run-time part |
| [packages/telemetry/src/index.ts L425](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L425) | `TypedSpanStarter` | per-name overloads |
| [packages/telemetry/src/index.ts L400](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L400) | `UniqueTelemetrySchemas` | rejects duplicate names |
| [packages/telemetry/src/index.ts L247](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/src/index.ts#L247) | `ExactTelemetryAttributes` | rejects extra keys |

*09 pi-ai*

## Where it sits in pi

> **Takeaway** pi-telemetry owns the contract. `pi-ai` accepts a `TelemetrySpan` on `ProviderRequestOptions.telemetry` and starts spans with `createTypedSpanStarter` against `AI_TELEMETRY_SCHEMA`. `chord` and `durable` each call `defineTelemetrySchema`. `pi-agent-core` does not import the package, and `AGENT_TELEMETRY_SCHEMAS` is not in its source.

![In pi: pi-ai carries telemetryContext; ownership and security rules](images/tel_pi.svg)

In pi: pi-ai carries telemetryContext; ownership and security rules

### Key points

- There is no `startSpan` anywhere in pi-ai's src: spans are opened by the provider implementation or higher-level code that receives the context.
- pi-ai's tests check 8 streaming / deferred dispatch paths (4 each on the provider and on Models) plus image dispatch, and all receive the very same object.
- Security rules: never store a context or span in records, messages, snapshots or deferred handles; keep prompts, outputs, file contents and credentials out of attributes.

### How it works

1. `streamSimple(model, context, { telemetryContext: span })`: make the current span the parent of this request.
2. A custom provider reads `options.telemetryContext` in `stream(model, context, options)` and decides which child spans to open.
3. An adapter may activate its backend's ambient context internally for auto-instrumentation, but pi code always passes the parent explicitly.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/ai/src/types.ts L170](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/types.ts#L170) | `ProviderRequestOptions.telemetry` | the option field |
| [packages/ai/src/api/simple-options.ts L61](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/src/api/simple-options.ts#L61) | `buildBaseOptions()` | passed through as is |
| [packages/ai/test/telemetry-options.test.ts L83](https://github.com/earendil-works/pi/blob/v1.10.0/packages/ai/test/telemetry-options.test.ts#L83) | `telemetry-options.test.ts` | every dispatch path |
| [packages/telemetry/README.md L497](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/README.md#L497) | `README · Pi Package Integration` | ownership |
| [packages/telemetry/README.md L513](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/README.md#L513) | `README · Security and Portability` | security and portability |

*10 Infra*

## Extension points

**`TelemetryContext`** Implementing it makes an adapter: map startSpan onto OpenTelemetry, Sentry, logs or any backend.

**`createTelemetryAdapterConformance(factory)`** Verify your adapter with the 9 conformance cases, registered with any test runner.

**`defineTelemetrySchema + createTypedSpanStarter`** Define a closed span vocabulary for your domain, with names and attributes checked at compile time.

**`ProviderRequestOptions.telemetryContext`** Hand a parent span to one pi-ai request; the provider implementation decides which child spans to open.

**`InMemoryTelemetryContext`** Assert in tests which spans, attributes, events and statuses your code produced.

*11 Infra*

## Tests

> **Takeaway** Two test files: conformance.test.ts runs the 9 conformance cases against InMemoryTelemetryContext and checks that snapshots are detached; telemetry.test.ts covers schema type inference (9 @ts-expect-error lines), parent binding in multi-schema starters, and the NOOP context. pi-ai adds telemetry-options.test.ts, which checks that telemetryContext survives every dispatch path.

| Test file | cases |
| --- | --- |
| [packages/telemetry/test/render.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/test/render.test.ts) | 10 |
| [packages/telemetry/test/propagation.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/test/propagation.test.ts) | 6 |
| [packages/telemetry/test/store.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/test/store.test.ts) | 6 |
| [packages/telemetry/test/telemetry.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/test/telemetry.test.ts) | 5 |
| [packages/telemetry/test/metrics.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/test/metrics.test.ts) | 4 |
| [packages/telemetry/test/conformance.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/telemetry/test/conformance.test.ts) | 1 |

Cases = occurrences of `it(` / `test(` in the source (static count; tests were not run).

*12 Infra*

## Cross-links

### [pi-ai](https://pi-analysis-apv.pages.dev/blog/pi-ai/)

accepts and propagates telemetryContext on request options

Done

### [agent-core](https://pi-analysis-apv.pages.dev/blog/agent-core/)

the README plans for it to own pi's AI-request and harness schemas

Done

### [coding-agent](https://pi-analysis-apv.pages.dev/blog/coding-agent/)

the unrelated install-telemetry switch of the same name

Done

### [evals](https://pi-analysis-apv.pages.dev/blog/evals/)

another kind of observation: tokens, tool calls, latency and cost of eval runs

Done

## Also see

- [▶ Package slides (10)](https://pi-analysis-apv.pages.dev/code/v1.10.0/packages/telemetry/slides.html)
- [GitHub · packages/telemetry · v1.10.0](https://github.com/earendil-works/pi/tree/v1.10.0/packages/telemetry)
