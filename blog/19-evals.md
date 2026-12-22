# evals

私有包：行为评测与成对的文档提升对比（Docker 隔离）。

| | |
| --- | --- |
| 图 | 8 |
| 阅读 | 约 7 分钟 / 14 min |
| 交互版 | [打开](https://pi-analysis-apv.pages.dev/code/v1.10.0/packages/evals/index.html) |
| 长文版 | [打开](https://pi-analysis-apv.pages.dev/blog/evals/) |
| 版本 | Pi v1.10.0 (`23b38e6`) |

| | |
| --- | --- |
| 版本 | 1.10.0 |
| 源文件 | 5 |
| 源码行 | 1,449 |
| 测试文件 | 6 |
| 测试用例 | 42 |
| 导出路径 | 0 |

**依赖** 无内部依赖 **被依赖** — **dev** [pi-ai](https://pi-analysis-apv.pages.dev/blog/pi-ai/) [coding-agent](https://pi-analysis-apv.pages.dev/blog/coding-agent/)

> **这个包是什么** `pi-evals` 是一个**私有**包，用来回答一个具体问题：pi 自带的文档到底有没有帮模型把事做对？它用 `vitest-evals` 写行为评测，主角是“文档提升”评测：同一个用例在两个只差文档的 Docker 镜像里各跑一遍（`without_docs` 是对照组，`with_docs` 是实验组），每次都是一个新容器、一个真实的 `AgentSession`，模型的工具在 UID 65532 下运行、读不到评分器和夹具；最后成对比较通过率，任何一对不完整就不公布结果。另有两个直接在本机跑的 host 评测（冒烟、文档审计）。

1,449 行 TypeScript 运行器（`src/` 的 5 个文件）、7 个评测文件与 2 个夹具（`evals/`）、一个 5 阶段的 Dockerfile 与容器入口（`docker/`）。`private: true`，没有 `exports`，不发布到 npm；通过 `npm run eval -w packages/evals` 使用。被测对象是 `pi-coding-agent`（容器里用 `dist/`，本机通过别名指向源码），用到 `pi-ai` 的 `InMemoryCredentialStore`。包没有 CHANGELOG。

*01 Infra*

## 运行器、评测定义与镜像：三个目录

> **一句话结论** `src/` 是运行器：`cli.ts` 编排一次对比，`docker.ts` 构建两个镜像并运行一侧，`plan.ts` 展开任务，`report.ts` 读 Vitest JSON、配对、算提升，`harness.ts` 是 vitest-evals 适配器。`evals/` 放评测定义和夹具；`docker/` 放镜像构建文件。package.json 只有五个脚本：`test`、`eval:host`、`eval:docs`、`eval` 与 `clean`。

![pi-evals 的结构：运行器、评测定义与镜像构建](images/ev_arch.svg)

pi-evals 的结构：运行器、评测定义与镜像构建

### 要点

- `*.docs.eval.ts` 是文档提升评测，由 `eval:docs` 在容器里成对运行；其余 `*.eval.ts` 是普通的 host 评测，由 `eval:host` 在本机运行。
- 评测文件只依赖 `harness.ts` 的两个工厂：`createPiCodingAgentHarness()`（host）与 `createPiDocumentationEvalHarness()`（docs）。
- `harness.ts` 只从 `report.ts` 拿一个常量 `PI_SESSION_SNAPSHOT_ARTIFACT`：会话快照随结果一起写进 Vitest JSON。

### 工作原理

1. 全部评测：`PI_PROVIDER=… PI_MODEL=… npm run eval -w packages/evals`（先 host，再 docs）。
2. 只跑 host：`npm run eval:host -w packages/evals`；`--` 之后的参数只传给 `eval:docs`。
3. 运行器自身的单元测试：`npm test -w packages/evals`（test/ 下 6 个文件）。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/evals/src/cli.ts L131](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/cli.ts#L131) | `cli.ts` | 编排一次对比 |
| [packages/evals/src/docker.ts L38](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/docker.ts#L38) | `buildImages` | 两个镜像 |
| [packages/evals/src/harness.ts L473](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L473) | `createPiCodingAgentHarness` | vitest-evals 适配器 |
| [packages/evals/package.json L4](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/package.json#L4) | `private` | 不发布 |
| [packages/evals/vitest.evals.config.ts L15](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/vitest.evals.config.ts#L15) | `projects` | docs / host 两个项目 |

*02 Infra*

## 公共 API

> **一句话结论** pi-evals 是私有包（`private: true`），没有 `exports`，不能被别的包导入；它的“API”是 6 个 npm 脚本。`src/` 的 5 个模块之间共有 25 个值导出和 17 个类型导出，只给评测文件与运行器内部使用；评测文件只用 `createPiCodingAgentHarness`、`createPiDocumentationEvalHarness` 与 `DOCUMENTATION_EVAL_TOOLS`。

### npm 脚本

| 脚本 | 命令 | 用途 |
| --- | --- | --- |
| `npm run clean` | `node ../../scripts/package-files.mjs clean .eval` | 删除 .eval/ 下的产物 |
| `npm run eval` | `npm run eval:host && npm run eval:docs --` | 先 eval:host，再 eval:docs；-- 之后的参数只给 eval:docs |
| `npm run eval:host` | `vitest run --config vitest.evals.config.ts --project host` | 在本机跑 host 评测 |
| `npm run eval:audit` | `vitest run --config vitest.evals.config.ts --project audit` | 跑 documentation-audit 项目 |
| `npm run eval:docs` | `node --experimental-strip-types src/cli.ts` | 在两个容器变体里成对运行 docs 评测并报告提升 |
| `npm run test` | `vitest run --config vitest.test.config.ts` | 运行器自身的单元测试（vitest.test.config.ts） |

[package.json · scripts L6](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/package.json#L6)

### 参数与环境变量

| 参数 / 环境变量 | 作用 |
| --- | --- |
| `PI_PROVIDER / PI_MODEL` | 被测模型（也可用 --provider / --model） |
| `PI_EVAL_RUNS_PER_VARIANT` | 每种变体的重复次数（或 --runs-per-variant） |
| `-t / --testNamePattern` | 按名字选用例 |
| `PI_EVAL_VARIANT` | 镜像里设置：without_docs / with_docs |
| `PI_EVAL_CONTAINER · PI_EVAL_SANDBOX_UID/GID` | 容器入口设置；docs 评测缺了就拒绝运行 |

### src/ 各模块的导出（逐行链接）

| 来源模块 | 值导出 | 类型导出 |
| --- | --- | --- |
| [packages/evals/src/cli.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/cli.ts) | — | — |
| [packages/evals/src/plan.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/plan.ts) | [`DOCUMENTATION_VARIANTS`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/plan.ts#L1) [`parseDiscoveredCases`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/plan.ts#L21) [`createTaskPlan`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/plan.ts#L39) | [`DocumentationVariant`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/plan.ts#L2) [`DiscoveredEvalCase`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/plan.ts#L4) [`EvalTask`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/plan.ts#L11) |
| [packages/evals/src/docker.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/docker.ts) | [`buildImages`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/docker.ts#L38) [`requireEvalAuthFile`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/docker.ts#L67) [`createDockerContext`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/docker.ts#L126) [`discoverCases`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/docker.ts#L137) [`runTask`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/docker.ts#L161) | [`BuiltImages`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/docker.ts#L12) |
| [packages/evals/src/harness.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts) | [`resolveModelSelection`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L72) [`applyIsolatedEnvironment`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L84) [`verifySystemPrompt`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L259) [`createPiCodingAgentHarness`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L473) [`createPiCodingAgentHarness`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L476) [`createPiCodingAgentHarness`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L477) [`DOCUMENTATION_EVAL_TOOLS`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L487) [`resolveDocumentationVariant`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L489) [`excludePiDocumentation`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L496) [`createPiDocumentationEvalHarness`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L519) [`createPiDocumentationEvalHarness`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L522) [`createPiDocumentationEvalHarness`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L525) | [`PiCodingAgentInput`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L43) [`PiCodingAgentModelSelection`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L45) [`PiCodingAgentHarnessOptions`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L50) [`PiCodingAgentHarnessWithOutput`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L63) |
| [packages/evals/src/report.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/report.ts) | [`PI_SESSION_SNAPSHOT_ARTIFACT`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/report.ts#L9) [`erroredObservation`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/report.ts#L118) [`readTaskObservation`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/report.ts#L136) [`summarizeEvalObservations`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/report.ts#L360) [`formatEvalComparisonReport`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/report.ts#L437) | [`EvalRunIdentity`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/report.ts#L11) [`ExpectedEvalRun`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/report.ts#L19) [`EvalObservation`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/report.ts#L32) [`PairedMetricSummary`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/report.ts#L36) [`EvalSetComparison`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/report.ts#L43) [`BlockedPair`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/report.ts#L58) [`OperationalMetricTotal`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/report.ts#L60) [`VariantTotals`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/report.ts#L62) [`EvalComparisonReport`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/report.ts#L75) |

由构建脚本扫描 src/ 下每个模块的 `export` 声明生成；每个符号链接到 v1.10.0 中的定义行。

*03 Infra*

## 7 个评测：2 个 host，5 个文档提升

> **一句话结论** host 评测是普通的 vitest-evals 套件：`smoke` 不给工具，只问一个固定答案；`documentation-audit` 用 `it.for` 遍历 coding-agent 的 40 页文档，让模型只读核对实现并提交一个结构化结论。5 个 docs 评测都是“改配置/写扩展 → reload → 检查结果”的真实任务，由 `StructuredOutputJudge`、`ToolCallJudge` 或自定义 `createJudge` 评分，`judgeThreshold: null` 让低分成为数据而不是失败。

![7 个评测：2 个 host 套件与 5 个文档提升套件](images/ev_suites.svg)

7 个评测：2 个 host 套件与 5 个文档提升套件

### 要点

- 每个 docs 用例的输入都是 `[prompt, reload]` 两步：模型改完配置后，harness 调 `session.reload()`，评分器再从运行时里读出真实状态。
- `acme-server.ts` 是本地的 OpenAI 兼容 / NDJSON 流式夹具服务器，供 provider 类用例调用；`configured-runtime.ts` 把运行时状态整理成评分器要比较的结构。
- `vitest.evals.config.ts` 分 `docs` 与 `host` 两个项目：串行、单 worker、5 分钟超时；容器外它把 coding-agent 别名到源码。

### 工作原理

1. 新增 docs 评测：写 `evals/<name>.docs.eval.ts`，用 `createPiDocumentationEvalHarness({ output })` 把结果整理成可比较的 JSON。
2. 评分：确定的结构用 `StructuredOutputJudge({ expected, match: 'strict' })`；还要求某次工具调用就加 `ToolCallJudge`。
3. docs 评测不能在本机直接跑：工厂在容器沙箱外会抛错。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/evals/evals/smoke.eval.ts L5](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/evals/smoke.eval.ts#L5) | `smoke` | 不给工具 |
| [packages/evals/evals/documentation-audit.eval.ts L44](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/evals/documentation-audit.eval.ts#L44) | `documentation-audit` | 40 页文档 |
| [packages/evals/evals/models.docs.eval.ts L30](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/evals/models.docs.eval.ts#L30) | `models` | StructuredOutputJudge |
| [packages/evals/evals/extensions.docs.eval.ts L38](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/evals/extensions.docs.eval.ts#L38) | `extensions` | ToolCallJudge |
| [packages/evals/evals/tui.docs.eval.ts L207](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/evals/tui.docs.eval.ts#L207) | `tui` | 自定义评分器 |
| [packages/evals/evals/acme-server.ts L3](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/evals/acme-server.ts#L3) | `acme-server` | 夹具服务器 |

*04 Infra*

## eval:docs：先写下实验计划，再逐个运行

> **一句话结论** `cli.ts` 依次解析参数、确认 `auth.json` 里有该 provider 的凭据、构建两个镜像（id 必须不同）、在两个镜像里分别发现用例（必须完全相同）、生成任务计划，并把 `protocol.json`（含 sha256 协议摘要）和 `expected-runs.json` 写盘；然后对每个任务启动一个新容器，读回 vitest.json，最后汇总成 report.json / report.txt。

![一次 eval:docs：8 个步骤与 .eval/ 下的产物](images/ev_pipeline.svg)

一次 eval:docs：8 个步骤与 .eval/ 下的产物

### 要点

- 实验设计在运行前就固定：报告按 `expected-runs.json` 检查每一对，而不是只看实际跑出了什么。
- `observations.jsonl` 每个任务之后重写：中途崩溃也保留已完成的观测。一侧失败不会中断计划。
- 存在阻塞对时进程退出码为 1；产物目录 `.eval/<时间戳>_<uuid>/` 权限 0700，且被 git 忽略。

### 工作原理

1. 限定用例：`npm run eval:docs -w packages/evals -- -t "<名字>" <文件>`。
2. 重复次数：`--runs-per-variant 3` 或 `PI_EVAL_RUNS_PER_VARIANT=3`。
3. 复查一次运行：看 `.eval/…/report.txt`，再到 `<variant>/sessions/` 打开原生的 Pi 会话。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/evals/src/cli.ts L129](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/cli.ts#L129) | `requireEvalAuthFile` | 凭据 |
| [packages/evals/src/cli.ts L133](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/cli.ts#L133) | `same image` | 镜像必须不同 |
| [packages/evals/src/cli.ts L148](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/cli.ts#L148) | `compareDiscovery` | 发现结果必须一致 |
| [packages/evals/src/cli.ts L163](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/cli.ts#L163) | `protocolDigest` | 协议摘要 |
| [packages/evals/src/cli.ts L192](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/cli.ts#L192) | `exitCode` | 阻塞即失败 |

*05 Extensions*

## 任务计划：用例 × 运行序号 × 两种变体

> **一句话结论** `createTaskPlan()` 把每个 (用例, 模型, 运行序号) 展开成一对任务：`without_docs` 与 `with_docs`。奇数次运行先跑对照组，偶数次反过来，以减少顺序偏差。用例身份是 `"<评测集> > <用例>"` 两段全名，不允许重复；模型身份是 `provider/model`；每个任务的目录名是身份元组的 sha256。

![createTaskPlan：用例 × 运行序号 × 两种变体，交替顺序](images/ev_plan.svg)

createTaskPlan：用例 × 运行序号 × 两种变体，交替顺序

### 要点

- 用例来自 `vitest list --json`：`parseDiscoveredCases()` 拒绝不是恰好两段的名字和重复身份。
- `runsPerVariant` 必须是正整数，默认 1；模型字符串必须含 `/` 且不在两端。
- 每个 (用例, 模型, 运行序号) 就是报告里的一“对”：对照组与实验组共享同一个用例定义和评分器。

### 工作原理

1. 想要更稳的结论：提高 `--runs-per-variant`，让 flaky 标记有机会出现。
2. 在单元测试里验证计划：`test/plan.test.ts` 覆盖展开顺序与身份校验。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/evals/src/plan.ts L1](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/plan.ts#L1) | `DOCUMENTATION_VARIANTS` | 两种变体 |
| [packages/evals/src/plan.ts L39](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/plan.ts#L39) | `createTaskPlan` | 展开任务 |
| [packages/evals/src/plan.ts L54](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/plan.ts#L54) | `order` | 交替顺序 |
| [packages/evals/src/plan.ts L33](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/plan.ts#L33) | `identity` | 身份不能重复 |
| [packages/evals/src/docker.ts L157](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/docker.ts#L157) | `taskDirectoryName` | 任务目录 |

*06 Extensions*

## 一个 Dockerfile，两个只差文档的目标

> **一句话结论** `builder` 阶段挂载整个仓库，`npm ci --ignore-scripts`、离线构建，再用 `install-runtime.mjs` 把 coding-agent 打包安装到 `/opt/evaluator`；`without-docs-install` 删掉 coding-agent 的 README、CHANGELOG、docs/ 与 examples/。`evaluator` 从干净的 node:24-slim 开始，只拷运行器需要的文件并把评测源码设成 root 专属；两个最终目标只在 `node_modules` 的来源和 `PI_EVAL_VARIANT` 上不同。

![Dockerfile 的 5 个阶段与每个任务的 docker run](images/ev_docker.svg)

Dockerfile 的 5 个阶段与每个任务的 docker run

### 要点

- 两个变体用同一份安装结果：对照组只是在其上删除文档，所以差异只有文档本身。
- 镜像名是 `pi-evals-<仓库路径 sha256 前 12 位>-<variant>:local`；构建后用 `docker image inspect` 取 id，两个 id 相同则直接报错。
- 每个任务一次 `docker run --rm --read-only`：只有 `/tmp` 与 `.vite-temp` 两个 tmpfs 可写，产物目录与只读的 `auth.json` 通过 bind mount 进入。

### 工作原理

1. 构建上下文是仓库根；`Dockerfile.dockerignore` 排除 `.git`、`.eval`、`node_modules`、`dist`、`coverage` 与 `.env*`。
2. 改了 coding-agent 之后重新跑 `eval:docs` 即可：每次都会重新构建两个镜像。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/evals/docker/Dockerfile L1](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/docker/Dockerfile#L1) | `builder` | 构建阶段 |
| [packages/evals/docker/Dockerfile L14](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/docker/Dockerfile#L14) | `without-docs-install` | 删文档 |
| [packages/evals/docker/Dockerfile L21](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/docker/Dockerfile#L21) | `evaluator` | 运行时镜像 |
| [packages/evals/docker/Dockerfile L42](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/docker/Dockerfile#L42) | `with_docs` | 实验组目标 |
| [packages/evals/docker/install-runtime.mjs L26](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/docker/install-runtime.mjs#L26) | `install-runtime.mjs` | 打包安装 |
| [packages/evals/src/docker.ts L101](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/docker.ts#L101) | `docker run` | 只读容器 |

*07 pi-coding-agent*

## 三层防护：模型读不到评分器

> **一句话结论** 容器以 root 启动：`entrypoint.ts` 先核对 `/repo` 的内容完全符合清单、内部依赖不带文档、变体与文档一致、评测源码只属于 root 并实际以 UID 65532 探测读不到、coding-agent 从 `dist/` 解析，然后把凭据交给沙箱用户并启动 vitest。每个用例里 harness 再建临时目录、隔离环境变量、把凭据放进内存、删除 `auth.json`，最后 `setgroups([])` → `setgid` → `setuid(65532)`，此后模型的工具才开始运行。

![三层防护：只读容器、root 自检、降权到 UID 65532](images/ev_sandbox.svg)

三层防护：只读容器、root 自检、降权到 UID 65532

### 要点

- docs 评测只给 `read`、`write`、`edit`、`grep`、`find`、`ls` 六个工具：没有 shell，也没有联网搜索。
- Vitest 转换后的评测模块缓存被设成 0600，降权后 harness 再确认一个也读不到。
- README 明确承认边界：调用 provider 需要联网，因此单靠 Docker 不能证明模型写的代码从不联网。

### 工作原理

1. 评测要在沙箱外跑会失败：`createPiDocumentationEvalHarness()` 要求 `PI_EVAL_CONTAINER=1` 与沙箱 UID/GID。
2. 加新夹具时放在 `evals/` 下：它会自动成为 root 专属、对模型不可读。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/evals/docker/entrypoint.ts L27](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/docker/entrypoint.ts#L27) | `assertWorkspace` | 镜像清单 |
| [packages/evals/docker/entrypoint.ts L80](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/docker/entrypoint.ts#L80) | `assertSandboxCannotRead` | 读取探测 |
| [packages/evals/docker/entrypoint.ts L104](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/docker/entrypoint.ts#L104) | `dist` | 必须用 dist |
| [packages/evals/src/harness.ts L84](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L84) | `applyIsolatedEnvironment` | 环境隔离 |
| [packages/evals/src/harness.ts L156](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L156) | `enterToolSandbox` | 降权 |
| [packages/evals/src/harness.ts L487](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L487) | `DOCUMENTATION_EVAL_TOOLS` | 六个工具 |

*08 pi-coding-agent*

## 一次运行：真实的 AgentSession，跑完即拆

> **一句话结论** `runPiCodingAgent()` 用 `ModelRuntime` 和内存凭据创建服务与会话（`thinkingLevel: "off"`），降权后按输入逐步执行 prompt 或 reload，收集转录事件、系统提示词的 sha256、token、工具调用与（有定价时的）成本，校验系统提示词，再交给 `output()` 或直接返回回答。`finally` 里总是保存 session.jsonl、释放会话、删掉临时目录并还原环境。

![runPiCodingAgent：一个用例的一次运行与两种变体的差别](images/ev_harness.svg)

runPiCodingAgent：一个用例的一次运行与两种变体的差别

### 要点

- 两种变体的唯一区别：`without_docs` 注册一个隐藏的 `before_agent_start` 扩展，用 `excludePiDocumentation` 剪掉系统提示词里的 `<docs>…</docs>`。
- `verifySystemPrompt()` 防止实验悄悄失效：`<rules>` 必须还在，`<docs>` 的有无必须与变体一致。
- 会话里出现任何意外扩展都会报错：只允许 `<inline:…>` 的隐藏扩展。
- 失败时如果已有诊断数据，错误会带上部分结果（`attachHarnessRunToError`），报告据此把这一侧记为 errored。

### 工作原理

1. host 评测直接用 `createPiCodingAgentHarness({ tools, noTools, workspaceFiles, output })`。
2. 评分器需要的东西放进 `output({ response, session, systemPrompt, agentDir })` 的返回值。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/evals/src/harness.ts L274](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L274) | `runPiCodingAgent` | 一次运行 |
| [packages/evals/src/harness.ts L240](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L240) | `promptAgent` | 一个 prompt 步骤 |
| [packages/evals/src/harness.ts L259](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L259) | `verifySystemPrompt` | 提示词校验 |
| [packages/evals/src/harness.ts L496](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L496) | `excludePiDocumentation` | 剪掉 <docs> |
| [packages/evals/src/harness.ts L519](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L519) | `createPiDocumentationEvalHarness` | docs 评测工厂 |

*09 Infra*

## 报告：结果 → 配对 → 比较

> **一句话结论** `readTaskObservation()` 把每个任务归为 scored、unscored、skipped、pending 或 errored；`resolvePair()` 要求每一侧在计划里恰好一次、恰好观测到一次且已评分，否则这一对被阻塞并写明原因。每个评测集的通过率按 score ≥ 1 计算，提升 = 实验组 − 对照组；只要有一对被阻塞就不公布通过率。另有 5 个标记和 tokens / 工具 / 耗时 / 成本的配对均值差。

![报告：结果分类、配对、比较与一个算出来的 report.txt](images/ev_report.svg)

报告：结果分类、配对、比较与一个算出来的 report.txt

### 要点

- 0 分也是 scored：它是数据。只有没有分数才是 unscored。
- 标记：`no-lift`、`negative-delta`、`control-saturated`、`treatment-saturated`，以及同一用例同一侧跨运行结果不同的 `flaky`。
- 运行总量（每个变体的 runs、tokens、工具、耗时、成本）包含出错的运行，并标出有多少次有测量值。

### 工作原理

1. 先看 `report.txt` 的 Pass rate 行；出现 withheld 时到 Blocked pairs 一节找原因。
2. 机器读取用 `report.json`（`schemaVersion: 3`），它带协议摘要，可以和 `protocol.json` 对上。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/evals/src/report.ts L136](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/report.ts#L136) | `readTaskObservation` | 每个任务一个结果 |
| [packages/evals/src/report.ts L250](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/report.ts#L250) | `resolvePair` | 配对 |
| [packages/evals/src/report.ts L337](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/report.ts#L337) | `comparisonFlags` | 5 个标记 |
| [packages/evals/src/report.ts L360](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/report.ts#L360) | `summarizeEvalObservations` | 比较 |
| [packages/evals/src/report.ts L437](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/report.ts#L437) | `formatEvalComparisonReport` | report.txt |

*10 Infra*

## 扩展点

**`evals/<name>.docs.eval.ts`** 新增一个文档提升评测：自动在两个变体里成对运行并进入报告。

**`evals/<name>.eval.ts`** 新增一个 host 评测：普通的 vitest-evals 套件，由 eval:host 在本机运行。

**`createPiDocumentationEvalHarness({ output })`** 把运行后的状态整理成评分器可比较的 JSON。

**`judges: StructuredOutputJudge / ToolCallJudge / createJudge`** 选择或编写评分器；judgeThreshold: null 让分数成为数据。

**`--runs-per-variant · -t · PI_PROVIDER / PI_MODEL`** 控制重复次数、选择用例和被测模型。

*11 Infra*

## 测试

> **一句话结论** 六个测试文件只测运行器本身，不调用模型：report.test.ts（12 个用例）覆盖每一种结果分类与会话快照；harness.test.ts（10）覆盖隔离环境、提示词校验与剪掉 <docs>；configured-runtime.test.ts（8）覆盖评分器读取的运行时状态；acme-server.test.ts（5）覆盖夹具服务器；comparison.test.ts（4）覆盖配对、阻塞与报告格式；plan.test.ts（4）覆盖任务展开与身份校验。评测本身（*.eval.ts）不计入。

| 测试文件 | 用例 |
| --- | --- |
| [packages/evals/test/report.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/test/report.test.ts) | 11 |
| [packages/evals/test/harness.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/test/harness.test.ts) | 10 |
| [packages/evals/test/configured-runtime.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/test/configured-runtime.test.ts) | 8 |
| [packages/evals/test/acme-server.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/test/acme-server.test.ts) | 5 |
| [packages/evals/test/comparison.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/test/comparison.test.ts) | 4 |
| [packages/evals/test/plan.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/test/plan.test.ts) | 4 |

用例数 = 源码中 `it(` / `test(` 的出现次数（静态统计，不运行测试）。

*12 Infra*

## 交叉链接

### [coding-agent](https://pi-analysis-apv.pages.dev/blog/coding-agent/)

被测对象：容器里用 dist/，评测创建真实的 AgentSession

已完成

### [pi-ai](https://pi-analysis-apv.pages.dev/blog/pi-ai/)

InMemoryCredentialStore 与 ModelRuntime 的模型与认证

已完成

### [telemetry](https://pi-analysis-apv.pages.dev/blog/telemetry/)

另一种观测方式：结构化的 span，而不是评测指标

已完成

## 延伸

- [▶ 本包演示（10 页）](https://pi-analysis-apv.pages.dev/code/v1.10.0/packages/evals/slides.html)
- [GitHub · packages/evals · v1.10.0](https://github.com/earendil-works/pi/tree/v1.10.0/packages/evals)

---

# English

Private package: behavioural evals and paired documentation-lift comparisons (Docker-isolated).

*8 diagrams · 14 min · [Interactive](https://pi-analysis-apv.pages.dev/code/v1.10.0/packages/evals/index.html) · [Blog](https://pi-analysis-apv.pages.dev/blog/evals/)*

| | |
| --- | --- |
| version | 1.10.0 |
| src files | 5 |
| src LOC | 1,449 |
| test files | 6 |
| test cases | 42 |
| export paths | 0 |

**Depends on** no internal deps **Used by** — **dev** [pi-ai](https://pi-analysis-apv.pages.dev/blog/pi-ai/) [coding-agent](https://pi-analysis-apv.pages.dev/blog/coding-agent/)

> **What this package is** `pi-evals` is a **private** package that answers one concrete question: does pi's bundled documentation actually help a model get things right? It writes behavioural evals with `vitest-evals`, and its centrepiece is the documentation-lift eval: each case runs in two Docker images that differ only in the docs (`without_docs` is the control, `with_docs` the treatment), every time in a fresh container with a real `AgentSession`, the model's tools running as UID 65532 unable to read judges or fixtures; the arms are then compared in pairs, and nothing is published if any pair is incomplete. Two host evals (smoke, documentation audit) run directly on the machine.

A 1,449-line TypeScript runner (5 files in `src/`), 7 eval files and 2 fixtures (`evals/`), and a 5-stage Dockerfile plus container entrypoint (`docker/`). `private: true`, no `exports`, never published to npm; you use it through `npm run eval -w packages/evals`. The subject under test is `pi-coding-agent` (from `dist/` in containers, aliased to source on the host), and it uses `pi-ai`'s `InMemoryCredentialStore`. The package has no CHANGELOG.

*01 Infra*

## Runner, eval definitions and image: three directories

> **Takeaway** `src/` is the runner: `cli.ts` orchestrates one comparison, `docker.ts` builds the two images and runs one arm, `plan.ts` expands tasks, `report.ts` reads Vitest JSON, pairs arms and computes lift, and `harness.ts` is the vitest-evals adapter. `evals/` holds eval definitions and fixtures; `docker/` holds the image build files. package.json has just five scripts: `test`, `eval:host`, `eval:docs`, `eval` and `clean`.

![pi-evals: the runner, eval definitions and the image build](images/ev_arch.svg)

pi-evals: the runner, eval definitions and the image build

### Key points

- `*.docs.eval.ts` files are documentation-lift evals, run in pairs in containers by `eval:docs`; other `*.eval.ts` files are ordinary host evals run on the machine by `eval:host`.
- Eval files depend only on two factories in `harness.ts`: `createPiCodingAgentHarness()` (host) and `createPiDocumentationEvalHarness()` (docs).
- `harness.ts` takes just one constant from `report.ts`, `PI_SESSION_SNAPSHOT_ARTIFACT`: the session snapshot travels with the result inside the Vitest JSON.

### How it works

1. Everything: `PI_PROVIDER=… PI_MODEL=… npm run eval -w packages/evals` (host first, then docs).
2. Host only: `npm run eval:host -w packages/evals`; flags after `--` go to `eval:docs` only.
3. The runner's own unit tests: `npm test -w packages/evals` (6 files under test/).

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/evals/src/cli.ts L131](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/cli.ts#L131) | `cli.ts` | orchestrates a comparison |
| [packages/evals/src/docker.ts L38](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/docker.ts#L38) | `buildImages` | the two images |
| [packages/evals/src/harness.ts L473](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L473) | `createPiCodingAgentHarness` | the vitest-evals adapter |
| [packages/evals/package.json L4](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/package.json#L4) | `private` | not published |
| [packages/evals/vitest.evals.config.ts L15](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/vitest.evals.config.ts#L15) | `projects` | docs / host projects |

*02 Infra*

## Public API

> **Takeaway** pi-evals is a private package (`private: true`) with no `exports`, so nothing else can import it; its "API" is 6 npm scripts. Between them the 5 modules in `src/` have 25 value exports and 17 type exports, used only by eval files and the runner itself; eval files use just `createPiCodingAgentHarness`, `createPiDocumentationEvalHarness` and `DOCUMENTATION_EVAL_TOOLS`.

### npm scripts

| Script | Command | Use |
| --- | --- | --- |
| `npm run clean` | `node ../../scripts/package-files.mjs clean .eval` | delete the artifacts under .eval/ |
| `npm run eval` | `npm run eval:host && npm run eval:docs --` | eval:host, then eval:docs; flags after -- go to eval:docs only |
| `npm run eval:host` | `vitest run --config vitest.evals.config.ts --project host` | run host evals on this machine |
| `npm run eval:audit` | `vitest run --config vitest.evals.config.ts --project audit` | run the documentation-audit project |
| `npm run eval:docs` | `node --experimental-strip-types src/cli.ts` | run docs evals in pairs in both container variants and report lift |
| `npm run test` | `vitest run --config vitest.test.config.ts` | the runner's own unit tests (vitest.test.config.ts) |

[package.json · scripts L6](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/package.json#L6)

### Flags and environment

| Flag / environment | Effect |
| --- | --- |
| `PI_PROVIDER / PI_MODEL` | the model under test (or --provider / --model) |
| `PI_EVAL_RUNS_PER_VARIANT` | repetitions per variant (or --runs-per-variant) |
| `-t / --testNamePattern` | select cases by name |
| `PI_EVAL_VARIANT` | set in the image: without_docs / with_docs |
| `PI_EVAL_CONTAINER · PI_EVAL_SANDBOX_UID/GID` | set by the container; docs evals refuse to run without them |

### Exports of each src/ module (line-linked)

| Source module | Value exports | Type exports |
| --- | --- | --- |
| [packages/evals/src/cli.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/cli.ts) | — | — |
| [packages/evals/src/plan.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/plan.ts) | [`DOCUMENTATION_VARIANTS`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/plan.ts#L1) [`parseDiscoveredCases`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/plan.ts#L21) [`createTaskPlan`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/plan.ts#L39) | [`DocumentationVariant`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/plan.ts#L2) [`DiscoveredEvalCase`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/plan.ts#L4) [`EvalTask`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/plan.ts#L11) |
| [packages/evals/src/docker.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/docker.ts) | [`buildImages`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/docker.ts#L38) [`requireEvalAuthFile`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/docker.ts#L67) [`createDockerContext`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/docker.ts#L126) [`discoverCases`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/docker.ts#L137) [`runTask`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/docker.ts#L161) | [`BuiltImages`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/docker.ts#L12) |
| [packages/evals/src/harness.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts) | [`resolveModelSelection`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L72) [`applyIsolatedEnvironment`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L84) [`verifySystemPrompt`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L259) [`createPiCodingAgentHarness`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L473) [`createPiCodingAgentHarness`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L476) [`createPiCodingAgentHarness`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L477) [`DOCUMENTATION_EVAL_TOOLS`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L487) [`resolveDocumentationVariant`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L489) [`excludePiDocumentation`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L496) [`createPiDocumentationEvalHarness`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L519) [`createPiDocumentationEvalHarness`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L522) [`createPiDocumentationEvalHarness`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L525) | [`PiCodingAgentInput`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L43) [`PiCodingAgentModelSelection`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L45) [`PiCodingAgentHarnessOptions`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L50) [`PiCodingAgentHarnessWithOutput`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L63) |
| [packages/evals/src/report.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/report.ts) | [`PI_SESSION_SNAPSHOT_ARTIFACT`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/report.ts#L9) [`erroredObservation`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/report.ts#L118) [`readTaskObservation`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/report.ts#L136) [`summarizeEvalObservations`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/report.ts#L360) [`formatEvalComparisonReport`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/report.ts#L437) | [`EvalRunIdentity`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/report.ts#L11) [`ExpectedEvalRun`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/report.ts#L19) [`EvalObservation`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/report.ts#L32) [`PairedMetricSummary`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/report.ts#L36) [`EvalSetComparison`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/report.ts#L43) [`BlockedPair`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/report.ts#L58) [`OperationalMetricTotal`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/report.ts#L60) [`VariantTotals`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/report.ts#L62) [`EvalComparisonReport`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/report.ts#L75) |

Generated at build time by scanning each src/ module's `export` declarations; each symbol links to its defining line at v1.10.0.

*03 Infra*

## Seven evals: two host, five documentation-lift

> **Takeaway** Host evals are ordinary vitest-evals suites: `smoke` gives no tools and asks for one fixed answer; `documentation-audit` uses `it.for` over coding-agent's 40 doc pages, having the model check the implementation read-only and submit a structured verdict. The five docs evals are real tasks — change config or write an extension → reload → inspect the result — scored by `StructuredOutputJudge`, `ToolCallJudge` or a custom `createJudge`; `judgeThreshold: null` makes a low score data rather than a failure.

![Seven evals: two host suites and five documentation-lift suites](images/ev_suites.svg)

Seven evals: two host suites and five documentation-lift suites

### Key points

- Every docs case takes two steps, `[prompt, reload]`: after the model edits config the harness calls `session.reload()`, and the judge reads the real state back from the runtime.
- `acme-server.ts` is a local OpenAI-compatible / NDJSON streaming fixture server for the provider cases; `configured-runtime.ts` shapes runtime state into what judges compare.
- `vitest.evals.config.ts` defines `docs` and `host` projects: sequential, one worker, 5-minute timeouts; outside containers it aliases coding-agent to source.

### How it works

1. A new docs eval: write `evals/<name>.docs.eval.ts` and use `createPiDocumentationEvalHarness({ output })` to shape the result into comparable JSON.
2. Scoring: use `StructuredOutputJudge({ expected, match: 'strict' })` for a fixed structure, and add `ToolCallJudge` when a specific tool call is required.
3. Docs evals cannot run directly on the host: the factory throws outside the container sandbox.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/evals/evals/smoke.eval.ts L5](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/evals/smoke.eval.ts#L5) | `smoke` | no tools |
| [packages/evals/evals/documentation-audit.eval.ts L44](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/evals/documentation-audit.eval.ts#L44) | `documentation-audit` | 40 doc pages |
| [packages/evals/evals/models.docs.eval.ts L30](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/evals/models.docs.eval.ts#L30) | `models` | StructuredOutputJudge |
| [packages/evals/evals/extensions.docs.eval.ts L38](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/evals/extensions.docs.eval.ts#L38) | `extensions` | ToolCallJudge |
| [packages/evals/evals/tui.docs.eval.ts L207](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/evals/tui.docs.eval.ts#L207) | `tui` | a custom judge |
| [packages/evals/evals/acme-server.ts L3](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/evals/acme-server.ts#L3) | `acme-server` | fixture server |

*04 Infra*

## eval:docs: write the plan down first, then run each arm

> **Takeaway** `cli.ts` parses arguments, checks `auth.json` holds the provider's credential, builds the two images (whose ids must differ), discovers cases in both images (which must be identical), builds the task plan, and writes `protocol.json` (with a sha256 protocol digest) and `expected-runs.json`; it then starts a fresh container per task, reads the vitest.json back, and finally summarises into report.json / report.txt.

![One eval:docs run: eight steps and the artifacts under .eval/](images/ev_pipeline.svg)

One eval:docs run: eight steps and the artifacts under .eval/

### Key points

- The design is fixed before anything runs: the report checks each pair against `expected-runs.json`, not just against what happened to run.
- `observations.jsonl` is rewritten after every task, so a crash keeps what finished. One failed arm does not stop the plan.
- With blocked pairs the process exits 1; the artifact directory `.eval/<timestamp>_<uuid>/` is 0700 and git-ignored.

### How it works

1. Narrow it: `npm run eval:docs -w packages/evals -- -t "<name>" <file>`.
2. Repetitions: `--runs-per-variant 3` or `PI_EVAL_RUNS_PER_VARIANT=3`.
3. Review a run: read `.eval/…/report.txt`, then open the native Pi sessions under `<variant>/sessions/`.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/evals/src/cli.ts L129](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/cli.ts#L129) | `requireEvalAuthFile` | credentials |
| [packages/evals/src/cli.ts L133](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/cli.ts#L133) | `same image` | images must differ |
| [packages/evals/src/cli.ts L148](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/cli.ts#L148) | `compareDiscovery` | discoveries must match |
| [packages/evals/src/cli.ts L163](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/cli.ts#L163) | `protocolDigest` | protocol digest |
| [packages/evals/src/cli.ts L192](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/cli.ts#L192) | `exitCode` | blocked means failure |

*05 Extensions*

## The task plan: case × run number × both variants

> **Takeaway** `createTaskPlan()` expands each (case, model, run number) into a pair of tasks, `without_docs` and `with_docs`. Odd runs start with the control and even runs flip, to reduce order bias. A case's identity is its two-part full name `"<eval set> > <case>"`, which must be unique; the model identity is `provider/model`; each task's directory name is the sha256 of its identity tuple.

![createTaskPlan: case × run × both variants, in alternating order](images/ev_plan.svg)

createTaskPlan: case × run × both variants, in alternating order

### Key points

- Cases come from `vitest list --json`: `parseDiscoveredCases()` rejects names that are not exactly two parts and duplicate identities.
- `runsPerVariant` must be a positive integer, default 1; the model string must contain `/`, not at either end.
- Each (case, model, run number) is one "pair" in the report: control and treatment share one case definition and one judge.

### How it works

1. For steadier conclusions: raise `--runs-per-variant` so the flaky flag has a chance to show up.
2. Check the plan in unit tests: `test/plan.test.ts` covers expansion order and identity checks.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/evals/src/plan.ts L1](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/plan.ts#L1) | `DOCUMENTATION_VARIANTS` | the two variants |
| [packages/evals/src/plan.ts L39](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/plan.ts#L39) | `createTaskPlan` | expands tasks |
| [packages/evals/src/plan.ts L54](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/plan.ts#L54) | `order` | alternating order |
| [packages/evals/src/plan.ts L33](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/plan.ts#L33) | `identity` | no duplicate identities |
| [packages/evals/src/docker.ts L157](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/docker.ts#L157) | `taskDirectoryName` | task directory |

*06 Extensions*

## One Dockerfile, two targets that differ only in docs

> **Takeaway** The `builder` stage mounts the whole repository, runs `npm ci --ignore-scripts` and an offline build, then uses `install-runtime.mjs` to pack and install coding-agent into `/opt/evaluator`; `without-docs-install` deletes coding-agent's README, CHANGELOG, docs/ and examples/. `evaluator` starts from a clean node:24-slim, copies only runner files and makes eval sources root-only; the two final targets differ only in where `node_modules` comes from and in `PI_EVAL_VARIANT`.

![The five Dockerfile stages and the per-task docker run](images/ev_docker.svg)

The five Dockerfile stages and the per-task docker run

### Key points

- Both variants share one installation: the control merely deletes docs from it, so the only difference is the documentation.
- Images are named `pi-evals-<first 12 hex of sha256(repo path)>-<variant>:local`; after building, `docker image inspect` reads the id, and equal ids are an error.
- Each task is one `docker run --rm --read-only`: only the `/tmp` and `.vite-temp` tmpfs mounts are writable, and the artifact directory and a read-only `auth.json` come in as bind mounts.

### How it works

1. The build context is the repo root; `Dockerfile.dockerignore` excludes `.git`, `.eval`, `node_modules`, `dist`, `coverage` and `.env*`.
2. After changing coding-agent just rerun `eval:docs`: it rebuilds both images every time.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/evals/docker/Dockerfile L1](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/docker/Dockerfile#L1) | `builder` | build stage |
| [packages/evals/docker/Dockerfile L14](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/docker/Dockerfile#L14) | `without-docs-install` | deletes docs |
| [packages/evals/docker/Dockerfile L21](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/docker/Dockerfile#L21) | `evaluator` | runtime image |
| [packages/evals/docker/Dockerfile L42](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/docker/Dockerfile#L42) | `with_docs` | treatment target |
| [packages/evals/docker/install-runtime.mjs L26](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/docker/install-runtime.mjs#L26) | `install-runtime.mjs` | pack and install |
| [packages/evals/src/docker.ts L101](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/docker.ts#L101) | `docker run` | read-only container |

*07 pi-coding-agent*

## Three guards: the model cannot read its judges

> **Takeaway** The container starts as root: `entrypoint.ts` checks that `/repo` matches an exact allowlist, internal deps carry no docs, the variant matches its docs, eval sources are root-only and an actual read probe as UID 65532 fails, and coding-agent resolves from `dist/`; it then hands credentials to the sandbox user and starts vitest. Inside each case the harness creates a temp root, isolates environment variables, keeps the credential in memory, deletes `auth.json`, and finally `setgroups([])` → `setgid` → `setuid(65532)` — only then do the model's tools run.

![Three guards: a read-only container, root self-checks, a drop to UID 65532](images/ev_sandbox.svg)

Three guards: a read-only container, root self-checks, a drop to UID 65532

### Key points

- Docs evals get only six tools — `read`, `write`, `edit`, `grep`, `find`, `ls`: no shell and no web search.
- Vitest's transformed eval modules are set to 0600, and after dropping privileges the harness confirms none of them is readable.
- The README states the limit plainly: provider calls need the network, so Docker alone cannot prove agent-written code never uses it.

### How it works

1. Running outside the sandbox fails: `createPiDocumentationEvalHarness()` requires `PI_EVAL_CONTAINER=1` and a sandbox UID/GID.
2. Put new fixtures under `evals/`: they automatically become root-only and unreadable to the model.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/evals/docker/entrypoint.ts L27](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/docker/entrypoint.ts#L27) | `assertWorkspace` | image allowlist |
| [packages/evals/docker/entrypoint.ts L80](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/docker/entrypoint.ts#L80) | `assertSandboxCannotRead` | read probe |
| [packages/evals/docker/entrypoint.ts L104](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/docker/entrypoint.ts#L104) | `dist` | must use dist |
| [packages/evals/src/harness.ts L84](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L84) | `applyIsolatedEnvironment` | environment isolation |
| [packages/evals/src/harness.ts L156](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L156) | `enterToolSandbox` | privilege drop |
| [packages/evals/src/harness.ts L487](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L487) | `DOCUMENTATION_EVAL_TOOLS` | six tools |

*08 pi-coding-agent*

## One run: a real AgentSession, torn down afterwards

> **Takeaway** `runPiCodingAgent()` creates services and a session (`thinkingLevel: "off"`) with a `ModelRuntime` and in-memory credentials, drops privileges, runs each input step as a prompt or a reload, collects transcript events, the system prompt's sha256, tokens, tool calls and (when priced) cost, verifies the system prompt, and hands off to `output()` or returns the response. `finally` always saves session.jsonl, disposes the session, removes the temp root and restores the environment.

![runPiCodingAgent: one run of one case, and how the variants differ](images/ev_harness.svg)

runPiCodingAgent: one run of one case, and how the variants differ

### Key points

- The only difference between variants: `without_docs` registers a hidden `before_agent_start` extension that cuts `<docs>…</docs>` out of the system prompt with `excludePiDocumentation`.
- `verifySystemPrompt()` keeps the experiment from silently breaking: `<rules>` must survive and the presence of `<docs>` must match the variant.
- Any unexpected extension in the session is an error: only hidden `<inline:…>` extensions are allowed.
- On failure with diagnostics already collected, the error carries a partial run (`attachHarnessRunToError`), and the report records that arm as errored.

### How it works

1. Host evals use `createPiCodingAgentHarness({ tools, noTools, workspaceFiles, output })` directly.
2. Put whatever the judge needs into the return value of `output({ response, session, systemPrompt, agentDir })`.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/evals/src/harness.ts L274](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L274) | `runPiCodingAgent` | one run |
| [packages/evals/src/harness.ts L240](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L240) | `promptAgent` | one prompt step |
| [packages/evals/src/harness.ts L259](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L259) | `verifySystemPrompt` | prompt check |
| [packages/evals/src/harness.ts L496](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L496) | `excludePiDocumentation` | cuts <docs> |
| [packages/evals/src/harness.ts L519](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/harness.ts#L519) | `createPiDocumentationEvalHarness` | docs eval factory |

*09 Infra*

## The report: outcomes → pairs → comparison

> **Takeaway** `readTaskObservation()` classifies each task as scored, unscored, skipped, pending or errored; `resolvePair()` requires each arm to be planned exactly once, observed exactly once and scored, otherwise the pair is blocked with its reasons. Per eval set, pass rate counts score ≥ 1 and lift = treatment − control; if any pair is blocked, no pass rate is published. There are also five flags and paired mean deltas for tokens / tools / latency / cost.

![The report: outcomes, pairing, comparison and a computed report.txt](images/ev_report.svg)

The report: outcomes, pairing, comparison and a computed report.txt

### Key points

- A score of 0 is still scored — it is data. Only a missing score is unscored.
- Flags: `no-lift`, `negative-delta`, `control-saturated`, `treatment-saturated`, and `flaky` when the same case and arm passes in only some runs.
- Operational totals (runs, tokens, tools, latency, cost per variant) include errored runs and say how many were measured.

### How it works

1. Read the Pass rate line in `report.txt` first; when it says withheld, the Blocked pairs section gives the reasons.
2. For machines use `report.json` (`schemaVersion: 3`); it carries the protocol digest that matches `protocol.json`.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/evals/src/report.ts L136](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/report.ts#L136) | `readTaskObservation` | one outcome per task |
| [packages/evals/src/report.ts L250](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/report.ts#L250) | `resolvePair` | pairing |
| [packages/evals/src/report.ts L337](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/report.ts#L337) | `comparisonFlags` | five flags |
| [packages/evals/src/report.ts L360](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/report.ts#L360) | `summarizeEvalObservations` | comparison |
| [packages/evals/src/report.ts L437](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/src/report.ts#L437) | `formatEvalComparisonReport` | report.txt |

*10 Infra*

## Extension points

**`evals/<name>.docs.eval.ts`** Add a documentation-lift eval: it runs in pairs in both variants and lands in the report automatically.

**`evals/<name>.eval.ts`** Add a host eval: an ordinary vitest-evals suite run on the machine by eval:host.

**`createPiDocumentationEvalHarness({ output })`** Shape the post-run state into JSON a judge can compare.

**`judges: StructuredOutputJudge / ToolCallJudge / createJudge`** Pick or write judges; judgeThreshold: null makes the score data.

**`--runs-per-variant · -t · PI_PROVIDER / PI_MODEL`** Control repetitions, select cases and choose the model under test.

*11 Infra*

## Tests

> **Takeaway** Six test files test only the runner and never call a model: report.test.ts (12 cases) covers every outcome classification and the session snapshot; harness.test.ts (10) covers the isolated environment, prompt verification and cutting <docs>; configured-runtime.test.ts (8) covers the runtime state judges read; acme-server.test.ts (5) covers the fixture server; comparison.test.ts (4) covers pairing, blocking and report formatting; plan.test.ts (4) covers task expansion and identity checks. The evals themselves (*.eval.ts) are not counted.

| Test file | cases |
| --- | --- |
| [packages/evals/test/report.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/test/report.test.ts) | 11 |
| [packages/evals/test/harness.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/test/harness.test.ts) | 10 |
| [packages/evals/test/configured-runtime.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/test/configured-runtime.test.ts) | 8 |
| [packages/evals/test/acme-server.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/test/acme-server.test.ts) | 5 |
| [packages/evals/test/comparison.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/test/comparison.test.ts) | 4 |
| [packages/evals/test/plan.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/evals/test/plan.test.ts) | 4 |

Cases = occurrences of `it(` / `test(` in the source (static count; tests were not run).

*12 Infra*

## Cross-links

### [coding-agent](https://pi-analysis-apv.pages.dev/blog/coding-agent/)

the subject under test: dist/ in containers, evals create real AgentSessions

Done

### [pi-ai](https://pi-analysis-apv.pages.dev/blog/pi-ai/)

InMemoryCredentialStore and ModelRuntime models and auth

Done

### [telemetry](https://pi-analysis-apv.pages.dev/blog/telemetry/)

a different kind of observation: structured spans rather than eval metrics

Done

## Also see

- [▶ Package slides (10)](https://pi-analysis-apv.pages.dev/code/v1.10.0/packages/evals/slides.html)
- [GitHub · packages/evals · v1.10.0](https://github.com/earendil-works/pi/tree/v1.10.0/packages/evals)
