# env

Pi Durable 的远程执行环境（经 SSH 部署的小型守护进程）。

| | |
| --- | --- |
| 图 | 8 |
| 阅读 | 约 6 分钟 / 14 min |
| 交互版 | [打开](https://pi-analysis-apv.pages.dev/code/v1.10.0/packages/env/index.html) |
| 长文版 | [打开](https://pi-analysis-apv.pages.dev/blog/env/) |
| 版本 | Pi v1.10.0 (`23b38e6`) |

| | |
| --- | --- |
| 版本 | 1.10.0 |
| 源文件 | 11 |
| 源码行 | 3,262 |
| 测试文件 | 15 |
| 测试用例 | 129 |
| 导出路径 | 1 |

**依赖** [chord](https://pi-analysis-apv.pages.dev/blog/chord/) [durable](https://pi-analysis-apv.pages.dev/blog/durable/) **被依赖** [p4](https://pi-analysis-apv.pages.dev/blog/p4/)

> **这个包是什么** `pi-env` 让 agent 的工具在**另一台机器**上运行，而 Durable worker、它的存储和凭据留在本地。它由两半组成：远端的 `pi-env` 守护进程（Rust）在 stdin/stdout 上讲一个分帧协议、执行文件操作和命令；本地的 `RemoteExecutionEnv`（TypeScript）实现 Durable 的 `ExecutionEnv`，结果与在远端机器上运行 `NodeExecutionEnv` 一致——只有错误消息可以不同。连接通常走 SSH：信任主机密钥、探测平台、按 SHA-256 部署守护进程、启动。

3,262 行 TypeScript 客户端加 14,410 行 Rust 守护进程（`daemon/src`）。依赖 `chord` 与 `pi-durable`；只有一个导入路径；包里附带每个支持平台的守护进程二进制（`bin/`）。pi 仓库里目前没有其他包导入它。

*01 Infra*

## 两半：TypeScript 客户端与 Rust 守护进程

> **一句话结论** 本地：`remote-env.ts`（`RemoteExecutionEnv`）、`ssh.ts`（主机密钥、探测、部署、启动）、`connection.ts`（帧、请求 id、心跳、重启）、`watch.ts`（断线后重新打开监视）、`errors.ts`（错误码映射）。远端：`main.rs`（同步行、调度、工作线程池）、`exec.rs` 与 `window.rs`（命令与输出）、`fs.rs` 与 `scan.rs`（文件与行扫描）、`watch.rs`（Durable `NodeFileWatcher` 的移植）、`sys/`（Unix 与 Windows）。

![TypeScript 客户端与 Rust 守护进程的模块](images/env_arch.svg)

TypeScript 客户端与 Rust 守护进程的模块

### 要点

- 支持的远端：Linux、macOS、Android（Termux）与 Windows，x86-64 与 arm64。Windows 上字符串命令像 `NodeExecutionEnv` 那样通过 Git Bash 运行，argv 命令直接运行。
- 测试对 `RemoteExecutionEnv` 跑 Durable 的 env 一致性套件，并把随机操作序列和 Durable 的工具与本机 `NodeExecutionEnv` 比对（differential 测试）。
- `RemoteExecutionEnv` 需要一个 `id`：相同 id 表示看到同样的文件，Durable 的 edit / write 按 id 加路径串行化修改。

### 工作原理

1. `const { connection } = await connectSsh(target)`。
2. `new RemoteExecutionEnv({ connection, id: "pi-env:gpu", cwd: "/home/me/project" })`。
3. 交给 Durable：`Harness.open(storage, { …, env: () => remoteEnv }, ctx)`。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/env/src/index.ts L16](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/index.ts#L16) | `export …` | 包入口 |
| [packages/env/src/remote-env.ts L355](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/remote-env.ts#L355) | `RemoteExecutionEnv` | 客户端环境 |
| [packages/env/src/connection.ts L267](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/connection.ts#L267) | `Connection` | 一条连接 |
| [packages/env/daemon/src/main.rs L559](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/daemon/src/main.rs#L559) | `serve()` | 守护进程主循环 |
| [packages/env/daemon/src/exec.rs L376](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/daemon/src/exec.rs#L376) | `exec::run()` | 命令 |

*02 Infra*

## 公共 API

> **一句话结论** 只有 1 个导入路径。index.ts 从 8 个模块导出 31 个值和 21 个类型：SSH 部署与主机密钥、`Connection`、`RemoteExecutionEnv` 与 `RemoteWatcher`。

| 导入路径 | 目标 | 说明 |
| --- | --- | --- |
| `@earendil-works/pi-env` | `./dist/index.js` | SSH 部署、连接、远程 ExecutionEnv 与监视 |

[package.json · exports L8](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/package.json#L8)

### 常用导出

| 模块 | 常用导出 | 用途 |
| --- | --- | --- |
| [packages/env/src/ssh.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/ssh.ts) | [`connectSsh`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/ssh.ts#L716) | 探测、部署并连接 |
| [packages/env/src/ssh.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/ssh.ts) | [`scanHostKey`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/ssh.ts#L249) [`acceptHostKey`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/ssh.ts#L325) | 主机密钥信任 |
| [packages/env/src/ssh.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/ssh.ts) | [`detectPlatform`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/ssh.ts#L438) [`deployDaemon`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/ssh.ts#L540) [`packagedDaemon`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/ssh.ts#L472) | 平台探测与守护进程部署 |
| [packages/env/src/connection.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/connection.ts) | [`Connection`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/connection.ts#L267) | 分帧请求 / 回复连接 |
| [packages/env/src/remote-env.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/remote-env.ts) | [`RemoteExecutionEnv`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/remote-env.ts#L355) | 远端的 ExecutionEnv |
| [packages/env/src/watch.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/watch.ts) | [`RemoteWatcher`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/watch.ts#L26) | 远端文件监视 |

### 根入口 index.ts 的全部导出（按来源模块）

**展开全部 8 个来源模块** 31 values 21 types

| 来源模块 | 值导出 | 类型导出 |
| --- | --- | --- |
| [packages/env/src/connection.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/connection.ts) | `Connection` `isConnectionLost` `nodePlatform` `RemoteError` | `ConnectionOptions` `RemoteInfo` `Reply` `RequestOptions` `Transport` `TransportEvents` |
| [packages/env/src/list-files.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/list-files.ts) | `LocalExecutionEnv` | `LocalExecutionEnvOptions` |
| [packages/env/src/paths.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/paths.ts) | `envPathsOn` `piFoldersOn` `remoteToolsDir` | `EnvPaths` `PiFolders` |
| [packages/env/src/process.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/process.ts) | `openProcess` `RemoteProcess` | `ProcessOptions` |
| [packages/env/src/remote-env.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/remote-env.ts) | `RemoteExecutionEnv` | `RemoteExecutionEnvOptions` |
| [packages/env/src/ssh.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/ssh.ts) | `acceptHostKey` `connectSsh` `deployDaemon` `detectPlatform` `forgetHostKey` `HostKeyChangedError` `HostKeyUnknownError` `localDaemon` `packagedDaemon` `runDaemon` `SshError` `scanHostKey` `sshArguments` `sshConnection` | `RemotePlatform` `SshConnectOptions` `SshTarget` |
| [packages/env/src/terminal.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/terminal.ts) | `attachTerminal` `closeTerminal` `listTerminals` `openTerminal` `RemoteTerminal` | `AttachTerminalOptions` `KeptTerminal` `TerminalAttached` `TerminalForeground` `TerminalKeep` `TerminalOptions` |
| [packages/env/src/watch.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/watch.ts) | `RemoteWatcher` | `RemoteWatchOptions` |

由构建脚本解析 `export { … } from` 语句生成。

*03 Infra*

## 分工与语义

> **一句话结论** 参照物是远端机器上的 Durable `NodeExecutionEnv`。凡是 Node 在 JavaScript 里做的事——路径解析、取消检查点、错误码映射、`readFile` 的分块与解码、`writeFile` 的 512 KiB 分块、行读取器、超时与结果优先级——都留在客户端；系统调用、进程、溢出文件、行扫描、输出解码和文件监视在守护进程里做。

![分工：结果要与远端的 NodeExecutionEnv 一致](images/env_split.svg)

分工：结果要与远端的 NodeExecutionEnv 一致

### 要点

- `docs/semantics.md` 记录了标准库不遵守、但这里必须遵守的规则：递归 mkdir 遇到已有文件报 `EEXIST`；`rm` 目录不带 recursive 报 `ERR_FS_EISDIR`；`listDir` 按字节序；`mkdtemp` 的前缀用 POSIX `path.join`……
- `tmpdir` 按 `TMPDIR`、`TMP`、`TEMP`、`/tmp` 的顺序（Termux 用 `$PREFIX/tmp`），与远端 Node 的 `os.tmpdir()` 一致。
- 命令输出按流解码为 WHATWG UTF-8（`encoding_rs`），只丢掉开头的 BOM；文件读取保留 BOM——都和 Node 的行为对齐。

### 工作原理

1. 改动任何一边的语义，都要跑 `test/differential.test.ts`：它在两种环境上执行同一串随机操作并比较结果。
2. 自定义环境可以用 Durable 的 `registerEnvConformance()` 自检。
3. 真实 SSH：设置 `PI_ENV_SSH_HOST` 后 `test/ssh-external.test.ts` 在真正的服务器上跑套件。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/env/docs/semantics.md L6](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/docs/semantics.md#L6) | `semantics.md` | 分工表 |
| [packages/env/docs/semantics.md L21](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/docs/semantics.md#L21) | `semantics.md` | 额外规则 |
| [packages/env/src/errors.ts L9](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/errors.ts#L9) | `toFileError()` | 错误码映射 |
| [packages/env/daemon/src/decode.rs L5](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/daemon/src/decode.rs#L5) | `decode.rs` | 输出解码 |
| [packages/env/test/differential.test.ts L9](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/test/differential.test.ts#L9) | `differential.test.ts` | 对比测试 |

*04 Infra*

## 通过 SSH 连接

> **一句话结论** 一次性信任：`scanHostKey()` 用临时 known_hosts 抓到主机密钥，给用户看指纹，`acceptHostKey()` 存进应用自己的 known_hosts（固定的 `HostKeyAlias`）。之后每次连接：`detectPlatform()` 探测系统与架构，`deployDaemon()` 确保远端有内容哈希一致的守护进程，再经 ssh 启动 `pi-env serve --token <hex>`。

![经 SSH 连上一台机器：信任、探测、部署与启动](images/env_ssh.svg)

经 SSH 连上一台机器：信任、探测、部署与启动

### 要点

- 守护进程放在 `~/.pi/mobile/tools/pi-env-<sha256 前 32 位>`：按内容命名，版本之间不会冲突；每次启动前都先校验哈希。
- 上传写到同目录的 `mktemp` 临时文件，哈希一致才 `chmod 700` 并 `mv` 到位，然后删除其他版本（运行中的保持打开直到退出）。远端没有 sha256sum / shasum / openssl 时直接报错。
- ssh 选项锁死：`BatchMode=yes`、不转发任何东西、`ControlMaster=no`、`RemoteCommand=none`、`SendEnv=-*`、主机密钥按应用自己的 known-hosts 文件严格检查。ssh 配置仍决定路由（别名、跳板机），但加不进提示、转发或命令。
- Windows 远端通过 PowerShell 探测与部署（base64 上传、`Get-FileHash`），守护进程通过服务器默认 shell 启动。

### 工作原理

1. `const { lines, fingerprints } = await scanHostKey(target)` → 用户确认 → `await acceptHostKey(target, lines)`。
2. 立即连接：`await connectSsh(target)`；懒连接：`sshConnection(target)`，第一次操作时才探测、部署、连接，失败只是那次操作的错误。
3. POSIX 上 `loginShell: true` 让守护进程经 `$SHELL -l` 启动，命令能看到 `~/.profile` 里的环境。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/env/src/ssh.ts L100](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/ssh.ts#L100) | `sshArguments()` | 锁死的选项 |
| [packages/env/src/ssh.ts L249](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/ssh.ts#L249) | `scanHostKey()` | 抓取主机密钥 |
| [packages/env/src/ssh.ts L438](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/ssh.ts#L438) | `detectPlatform()` | 探测平台 |
| [packages/env/src/ssh.ts L540](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/ssh.ts#L540) | `deployDaemon()` | 部署 |
| [packages/env/src/ssh.ts L703](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/ssh.ts#L703) | `sshConnection()` | 懒连接 |

*05 Infra*

## 线上协议

> **一句话结论** 协议版本 1。shell 启动文件可能先往 stdout 打印东西，所以守护进程的第一行输出是 `PI-ENV <token>`，客户端丢弃它之前的一切；之后 stdout 上只有帧：`u32 length`、`u8 type`、`u32 id`、`u32 jsonLength`、JSON、原始字节，全部大端序，单帧最多 16 MiB。帧类型有 6 种：request、result、error、event、cancel、ping。

![线上格式：同步行之后只有帧](images/env_frames.svg)

线上格式：同步行之后只有帧

### 要点

- 文件内容和命令输出走原始字节负载，不做 base64；更大的传输由客户端拆分。
- 错误是 `{ code, message, syscall?, path? }`，code 是 Node 风格的（`ENOENT`、`ERR_FS_EISDIR`…）或执行错误码；只有 code 属于契约，消息只用于诊断。
- 路径都是绝对路径：客户端先解析相对路径、`~` 和 `file://`。字符串以合法 UTF-8 发送（孤立代理项变成 U+FFFD），和 Node 编码字符串参数的方式一致。
- 第一个请求是 `hello { protocol }`，返回 os、arch、home、tmpdir、cwd、Windows 的 `driveCwds` 和 pid。

### 工作原理

1. 客户端：`Connection.request(op, json, { payload, signal })` 分配 id、写帧、等 result 或 error。
2. 守护进程：`serve_frames()` 读帧，按 type 分派；request 先登记再执行，所以紧随其后的 cancel 不会丢。
3. JSON 解析失败的请求得到 `EINVAL`；帧格式错误直接断开连接。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/env/docs/protocol.md L17](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/docs/protocol.md#L17) | `protocol.md` | 帧格式 |
| [packages/env/src/connection.ts L13](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/connection.ts#L13) | `MAX_FRAME` | 16 MiB |
| [packages/env/src/connection.ts L296](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/connection.ts#L296) | `request()` | 发出请求 |
| [packages/env/daemon/src/frame.rs L14](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/daemon/src/frame.rs#L14) | `frame.rs` | 守护进程的帧 |
| [packages/env/daemon/src/main.rs L466](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/daemon/src/main.rs#L466) | `serve_frames()` | 读帧与分派 |

*06 Infra*

## 连接的生命周期

> **一句话结论** `Connection` 在第一个请求时懒启动守护进程，60 秒内必须完成同步行和 `hello`。之后双方每 5 秒发一次 ping；守护进程 30 秒收不到任何字节就杀掉它启动的所有进程组并退出（stdin 结束时也一样），所以断线会停止远端命令。客户端把丢失的连接上的请求以 `{ code: "unknown", lost: true }` 失败，并在下一个请求时启动新的守护进程。

![一条连接的一生：懒启动、心跳与丢失后重启](images/env_session.svg)

一条连接的一生：懒启动、心跳与丢失后重启

### 要点

- 丢失时正在进行的变更（写入、改名…）结果未知：可能执行了，也可能没有。
- 句柄属于打开它的那个守护进程：旧句柄上的请求直接失败，绝不会落到新进程上。
- `isConnectionLost(err)` 区分"断线"与"守护进程拒绝了请求"；丢失的原因可能是进程退出、帧损坏、30 秒静默或协议版本不符。

### 工作原理

1. `#start()`：启动进程 → 丢弃输出直到 `PI-ENV <token>` → 发 `hello { protocol: 1 }` → 检查版本。
2. 定时器每 5 秒发 ping，并检查 `lastSeen`：超过 30 秒就 `#teardown()`。
3. 监视器在新守护进程上重新打开并报告一次 overflow（见文件监视一节）。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/env/src/connection.ts L380](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/connection.ts#L380) | `#start()` | 启动与同步 |
| [packages/env/src/connection.ts L14](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/connection.ts#L14) | `PING_INTERVAL_MS` | 心跳 |
| [packages/env/src/connection.ts L16](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/connection.ts#L16) | `SILENCE_LIMIT_MS` | 30 秒静默 |
| [packages/env/src/connection.ts L178](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/connection.ts#L178) | `isConnectionLost()` | 判断丢失 |
| [packages/env/daemon/src/main.rs L381](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/daemon/src/main.rs#L381) | `kill_all()` | 杀掉所有进程组 |

*07 Infra*

## 命令与输出

> **一句话结论** `exec` 运行一个 shell 字符串或一个 argv 数组。每条命令有自己的会话（进程组）、默认信号处理和空信号掩码；输出以 `event` 帧按流发送。可选的输出窗口把输出合并并按调用方的提交节奏发送，超出窗口的部分在下一帧报告为 `skipped`；可选的 spill 在越线后把完整原始输出写进一个日志文件。

![exec：命令、输出窗口、溢出文件与取消](images/env_exec.svg)

exec：命令、输出窗口、溢出文件与取消

### 要点

- 调度：结果、错误、ping 和 watch 事件排在命令输出之前，超过 64 KiB 的结果也排到输出后面——慢链路只延迟大块数据，不延迟回复。
- 没有窗口的命令在未发输出超过 4 MiB 时等待，像写满的管道一样拖慢命令。
- 超时、cancel 与 `cleanup()` 都用 SIGKILL 杀整个进程组：取消以 `aborted` 结束；`cleanup()` 用 `{ mode: "kill" }`，命令以退出码 137 结束。
- 进程退出后继续收集输出，直到两个管道都关闭或 100 ms 没有输出；命令结束时管道一定关闭，即使后代进程还开着它们。

### 工作原理

1. `env.exec("npm test", { onOutput, timeout, spill, window }, ctx)`，或 argv：`env.exec(["git", "status"], …)`。
2. 字符串命令：配置的 `shellPath`（不存在则 `shell_unavailable`），否则 `/bin/bash`、`which bash`、`sh`，加 `-c`。
3. 环境变量：默认 `inheritEnv` 时依次叠加守护进程环境、`shellEnv`、`env`；否则只用 `env`。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/env/src/remote-env.ts L895](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/remote-env.ts#L895) | `exec()` | 客户端 |
| [packages/env/daemon/src/exec.rs L156](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/daemon/src/exec.rs#L156) | `kill_group()` | 杀进程组 |
| [packages/env/daemon/src/exec.rs L22](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/daemon/src/exec.rs#L22) | `EXIT_STDIO_GRACE` | 退出后 100 ms |
| [packages/env/daemon/src/window.rs L1](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/daemon/src/window.rs#L1) | `window.rs` | 输出窗口 |
| [packages/env/daemon/src/output.rs L14](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/daemon/src/output.rs#L14) | `BULK_LIMIT` | 4 MiB |

*08 Infra*

## 文件操作

> **一句话结论** `RemoteExecutionEnv` 的文件方法都落在守护进程的 17 个文件 op 上：`lstat`、`realpath`、`write` / `writeChunk`、`truncate`、`fsync`、`rename`、`mkdir`、`rm`、`mkdtemp`、`open`、`pread`、`fstat`、`scanLines`、`opendir`、`readdir`、`close`。文件 op 在 16 个工作线程的固定池里运行；句柄是数字，最多 4096 个。客户端负责分块与流水线：二进制读 256 KiB × 8 个并发，写 512 KiB × 8 个并发。

![ExecutionEnv 的文件方法与守护进程的 21 个文件 op](images/env_files.svg)

ExecutionEnv 的文件方法与守护进程的 21 个文件 op

### 要点

- `write` 默认像递归 mkdir 那样创建缺失的父目录；带 `keep` 时返回句柄供后续 `writeChunk`，一块失败后后续块都报 `EBADF`。
- `open` 有两种：给 `openBinaryReader` 的非阻塞、只限普通文件（`noFollow` 用 `O_NOFOLLOW`）；以及 `mode: "read"` 的阻塞打开，和 Node 的 `open(path, "r")` 一样能读 `/dev/null`、FIFO。
- `readdir` 的名字按 UTF-8 解码（非法字节换成替换字符），原始字节放在 `raw` 里用于排序；`listDir` 每次读最多 1000 项。
- 错误映射与 `NodeExecutionEnv` 相同：`ENOENT` → not_found，`EACCES` / `EPERM` → permission_denied，`ENOTDIR`、`EISDIR`、`EINVAL` 等。

### 工作原理

1. `env.readTextFile(path, ctx)` → `open(mode:"read")` → 按 512 KiB `pread` → `StringDecoder` 解码。
2. `env.writeFile(path, content, ctx)` → `write(keep)` + 多个 `writeChunk`，每块之前检查取消。
3. `openBinaryReader(path).scanLines({ startLine, endLine })` 在守护进程里数行，只把结果传回来。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/env/src/remote-env.ts L42](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/remote-env.ts#L42) | `READ_CHUNK` | 分块大小 |
| [packages/env/src/remote-env.ts L530](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/remote-env.ts#L530) | `readTextFile()` | 读文件 |
| [packages/env/src/remote-env.ts L635](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/remote-env.ts#L635) | `writeFile()` | 写文件 |
| [packages/env/daemon/src/main.rs L51](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/daemon/src/main.rs#L51) | `WORKERS` | 16 个工作线程 |
| [packages/env/daemon/src/main.rs L53](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/daemon/src/main.rs#L53) | `MAX_HANDLES` | 4096 个句柄 |
| [packages/env/daemon/src/fs.rs L14](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/daemon/src/fs.rs#L14) | `fs.rs` | 文件信息与 op |

*09 Infra*

## 文件监视

> **一句话结论** `watch` 在守护进程里运行 Durable `NodeFileWatcher` 的移植，就在文件旁边：原生事件（inotify、FSEvents）只触发一次去抖的重新扫描，变化 = 快照之间的差异加上事件路径；读取不算事件。Windows 与网络、FUSE 文件系统改用轮询。请求一直持续到被取消，先发 `ready`，再发 `change`，或一个之后不再有任何事件的 `error`。

![文件监视：在文件旁边运行的 NodeFileWatcher](images/env_watch.svg)

文件监视：在文件旁边运行的 NodeFileWatcher

### 要点

- 去抖 50 ms（FSEvents 再等 500 ms 稳定）；轮询默认每 2000 ms；最多 10,000 个目录；≤ 256 KiB 的文件比较哈希。
- 原生监视用尽时切换到轮询，并报告 `{ kind: "change", overflow: true, mode: "polling" }`。
- 连接丢失后，客户端的 `RemoteWatcher` 在新守护进程启动后重新打开监视并报告 overflow；重连退避从 1 秒到 30 秒。

### 工作原理

1. `env.watch([{ path, recursive: true, exclude: { hidden, names } }], onChange, ctx)`。
2. 收到 `overflow` 时整体重新读取，不要只依赖路径列表。
3. 关闭：`watcher.close(ctx)` 发 cancel，watch 以 `{}` 结束。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/env/src/watch.ts L26](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/watch.ts#L26) | `RemoteWatcher` | 客户端监视 |
| [packages/env/src/watch.ts L20](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/watch.ts#L20) | `RECONNECT_MAX_MS` | 重连退避 |
| [packages/env/daemon/src/watch.rs L21](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/daemon/src/watch.rs#L21) | `DEBOUNCE` | 去抖 |
| [packages/env/daemon/src/watch.rs L26](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/daemon/src/watch.rs#L26) | `DEFAULT_MAX_DIRECTORIES` | 目录上限 |
| [packages/env/daemon/src/watch.rs L688](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/daemon/src/watch.rs#L688) | `parse_targets()` | 监视目标 |

*10 Infra*

## 扩展点

**`RemoteExecutionEnv({ connection, id, cwd })`** 任何 Connection 都行：ssh、管道或测试里的本地进程。

**`sshConnection / connectSsh(options)`** 懒或立即；binary 可替换，loginShell 可选。

**`scanHostKey · acceptHostKey · forgetHostKey`** 把主机密钥信任交给你的 UI。

**`deployDaemon(target, remote, binary?)`** 单独部署，或部署自己构建的守护进程。

**`PI_ENV_DAEMON`** 测试时指定守护进程二进制（CI 用发布构建）。

*11 Infra*

## 测试

> **一句话结论** TypeScript 测试跑 durable 的执行环境一致性套件，并与本机 `NodeExecutionEnv` 做差分对比；SSH 测试覆盖主机密钥与部署；守护进程的 Rust 代码另有自己的单元测试。

| 测试文件 | 用例 |
| --- | --- |
| [packages/env/test/agent.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/test/agent.test.ts) | 32 |
| [packages/env/test/connection.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/test/connection.test.ts) | 18 |
| [packages/env/test/process.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/test/process.test.ts) | 16 |
| [packages/env/test/ssh.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/test/ssh.test.ts) | 16 |
| [packages/env/test/kept-terminal.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/test/kept-terminal.test.ts) | 12 |
| [packages/env/test/remote.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/test/remote.test.ts) | 12 |
| [packages/env/test/terminal.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/test/terminal.test.ts) | 7 |
| [packages/env/test/remote-abort.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/test/remote-abort.test.ts) | 5 |
| [packages/env/test/file-search.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/test/file-search.test.ts) | 3 |
| [packages/env/test/agent-paths.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/test/agent-paths.test.ts) | 2 |
| [packages/env/test/differential.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/test/differential.test.ts) | 2 |
| [packages/env/test/paths.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/test/paths.test.ts) | 2 |
| [packages/env/test/agent-launchd.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/test/agent-launchd.test.ts) | 1 |
| [packages/env/test/ssh-external.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/test/ssh-external.test.ts) | 1 |
| [packages/env/test/conformance.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/test/conformance.test.ts) | 0 |

用例数 = 源码中 `it(` / `test(` 的出现次数（静态统计，不运行测试）。

*12 Infra*

## 交叉链接

### [durable](https://pi-analysis-apv.pages.dev/blog/durable/)

ExecutionEnv 接口与 NodeExecutionEnv 参照实现

已完成

### [chord](https://pi-analysis-apv.pages.dev/blog/chord/)

每个方法都带 chord Context（取消）

已完成

## 延伸

- [▶ 本包演示（10 页）](https://pi-analysis-apv.pages.dev/code/v1.10.0/packages/env/slides.html)
- [GitHub · packages/env · v1.10.0](https://github.com/earendil-works/pi/tree/v1.10.0/packages/env)

---

# English

Remote execution environments for Pi Durable: a small daemon deployed over SSH and its ExecutionEnv client.

*8 diagrams · 14 min · [Interactive](https://pi-analysis-apv.pages.dev/code/v1.10.0/packages/env/index.html) · [Blog](https://pi-analysis-apv.pages.dev/blog/env/)*

| | |
| --- | --- |
| version | 1.10.0 |
| src files | 11 |
| src LOC | 3,262 |
| test files | 15 |
| test cases | 129 |
| export paths | 1 |

**Depends on** [chord](https://pi-analysis-apv.pages.dev/blog/chord/) [durable](https://pi-analysis-apv.pages.dev/blog/durable/) **Used by** [p4](https://pi-analysis-apv.pages.dev/blog/p4/)

> **What this package is** `pi-env` runs an agent's tools on **another machine** while the Durable worker, its storage and credentials stay local. It has two halves: the remote `pi-env` daemon (Rust) speaks a framed protocol on stdin/stdout and performs file operations and commands; the local `RemoteExecutionEnv` (TypeScript) implements Durable's `ExecutionEnv` with results that match `NodeExecutionEnv` running on the remote machine — only error messages may differ. Connections usually go over SSH: trust the host key, detect the platform, deploy the daemon by SHA-256, start it.

A 3,262-line TypeScript client plus a 14,410-line Rust daemon (`daemon/src`). Depends on `chord` and `pi-durable`; one import path; the package ships a daemon binary for every supported platform (`bin/`). No other package in the pi repo imports it yet.

*01 Infra*

## Two halves: a TypeScript client and a Rust daemon

> **Takeaway** Local: `remote-env.ts` (`RemoteExecutionEnv`), `ssh.ts` (host keys, detection, deployment, launch), `connection.ts` (frames, request ids, pings, restarts), `watch.ts` (reopening watches after a loss) and `errors.ts` (error-code mapping). Remote: `main.rs` (sync line, scheduling, the worker pool), `exec.rs` and `window.rs` (commands and output), `fs.rs` and `scan.rs` (files and line scans), `watch.rs` (a port of Durable's `NodeFileWatcher`) and `sys/` (Unix and Windows).

![The modules of the TypeScript client and the Rust daemon](images/env_arch.svg)

The modules of the TypeScript client and the Rust daemon

### Key points

- Supported remotes: Linux, macOS, Android (Termux) and Windows, on x86-64 and arm64. On Windows, string commands run through Git Bash as `NodeExecutionEnv` runs them; argv commands run directly.
- Tests run Durable's env conformance suite against `RemoteExecutionEnv` and compare random operation sequences and Durable's tools with `NodeExecutionEnv` on the same machine (differential tests).
- `RemoteExecutionEnv` takes an `id`: equal ids see the same files, and Durable's edit / write serialize changes by id plus path.

### How it works

1. `const { connection } = await connectSsh(target)`.
2. `new RemoteExecutionEnv({ connection, id: "pi-env:gpu", cwd: "/home/me/project" })`.
3. Hand it to Durable: `Harness.open(storage, { …, env: () => remoteEnv }, ctx)`.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/env/src/index.ts L16](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/index.ts#L16) | `export …` | package entry |
| [packages/env/src/remote-env.ts L355](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/remote-env.ts#L355) | `RemoteExecutionEnv` | the client environment |
| [packages/env/src/connection.ts L267](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/connection.ts#L267) | `Connection` | one connection |
| [packages/env/daemon/src/main.rs L559](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/daemon/src/main.rs#L559) | `serve()` | the daemon main loop |
| [packages/env/daemon/src/exec.rs L376](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/daemon/src/exec.rs#L376) | `exec::run()` | commands |

*02 Infra*

## Public API

> **Takeaway** Just 1 import path. index.ts exports 31 values and 21 types from 8 modules: SSH deployment and host keys, `Connection`, `RemoteExecutionEnv` and `RemoteWatcher`.

| Import path | Target | Notes |
| --- | --- | --- |
| `@earendil-works/pi-env` | `./dist/index.js` | SSH deployment, the connection, the remote ExecutionEnv and watching |

[package.json · exports L8](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/package.json#L8)

### Key exports

| Module | Key exports | Use |
| --- | --- | --- |
| [packages/env/src/ssh.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/ssh.ts) | [`connectSsh`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/ssh.ts#L716) | detect, deploy and connect |
| [packages/env/src/ssh.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/ssh.ts) | [`scanHostKey`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/ssh.ts#L249) [`acceptHostKey`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/ssh.ts#L325) | host-key trust |
| [packages/env/src/ssh.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/ssh.ts) | [`detectPlatform`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/ssh.ts#L438) [`deployDaemon`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/ssh.ts#L540) [`packagedDaemon`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/ssh.ts#L472) | platform detection and daemon deployment |
| [packages/env/src/connection.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/connection.ts) | [`Connection`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/connection.ts#L267) | the framed request / reply connection |
| [packages/env/src/remote-env.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/remote-env.ts) | [`RemoteExecutionEnv`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/remote-env.ts#L355) | an ExecutionEnv on the remote host |
| [packages/env/src/watch.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/watch.ts) | [`RemoteWatcher`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/watch.ts#L26) | remote file watching |

### Every root index.ts export, by source module

**Show all 8 source modules** 31 values 21 types

| Source module | Value exports | Type exports |
| --- | --- | --- |
| [packages/env/src/connection.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/connection.ts) | `Connection` `isConnectionLost` `nodePlatform` `RemoteError` | `ConnectionOptions` `RemoteInfo` `Reply` `RequestOptions` `Transport` `TransportEvents` |
| [packages/env/src/list-files.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/list-files.ts) | `LocalExecutionEnv` | `LocalExecutionEnvOptions` |
| [packages/env/src/paths.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/paths.ts) | `envPathsOn` `piFoldersOn` `remoteToolsDir` | `EnvPaths` `PiFolders` |
| [packages/env/src/process.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/process.ts) | `openProcess` `RemoteProcess` | `ProcessOptions` |
| [packages/env/src/remote-env.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/remote-env.ts) | `RemoteExecutionEnv` | `RemoteExecutionEnvOptions` |
| [packages/env/src/ssh.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/ssh.ts) | `acceptHostKey` `connectSsh` `deployDaemon` `detectPlatform` `forgetHostKey` `HostKeyChangedError` `HostKeyUnknownError` `localDaemon` `packagedDaemon` `runDaemon` `SshError` `scanHostKey` `sshArguments` `sshConnection` | `RemotePlatform` `SshConnectOptions` `SshTarget` |
| [packages/env/src/terminal.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/terminal.ts) | `attachTerminal` `closeTerminal` `listTerminals` `openTerminal` `RemoteTerminal` | `AttachTerminalOptions` `KeptTerminal` `TerminalAttached` `TerminalForeground` `TerminalKeep` `TerminalOptions` |
| [packages/env/src/watch.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/watch.ts) | `RemoteWatcher` | `RemoteWatchOptions` |

Generated by parsing the `export { … } from` statements at build time.

*03 Infra*

## Split of work and semantics

> **Takeaway** The reference is Durable's `NodeExecutionEnv` on the remote machine. Whatever Node does in JavaScript — path resolution, abort checkpoints, error-code mapping, `readFile` chunking and decoding, `writeFile`'s 512 KiB writes, the line reader, timeouts and result precedence — stays in the client; system calls, processes, spill files, line scans, output decoding and watching happen in the daemon.

![The split of work: results must match NodeExecutionEnv on the remote machine](images/env_split.svg)

The split of work: results must match NodeExecutionEnv on the remote machine

### Key points

- `docs/semantics.md` records rules the standard libraries do not follow but this must: a recursive mkdir over an existing file fails with `EEXIST`; `rm` of a directory without recursive gives `ERR_FS_EISDIR`; `listDir` is in byte order; `mkdtemp` joins its prefix with POSIX `path.join`…
- `tmpdir` follows `TMPDIR`, `TMP`, `TEMP`, then `/tmp` (Termux: `$PREFIX/tmp`), matching the remote Node's `os.tmpdir()`.
- Command output is decoded per stream as WHATWG UTF-8 (`encoding_rs`) with only a leading BOM dropped; file reads keep the BOM — both matching Node.

### How it works

1. Changing semantics on either side means running `test/differential.test.ts`: it runs the same random operation sequence on both environments and compares results.
2. A custom environment can check itself with Durable's `registerEnvConformance()`.
3. Real SSH: with `PI_ENV_SSH_HOST` set, `test/ssh-external.test.ts` runs the suite against a real server.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/env/docs/semantics.md L6](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/docs/semantics.md#L6) | `semantics.md` | the split table |
| [packages/env/docs/semantics.md L21](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/docs/semantics.md#L21) | `semantics.md` | extra rules |
| [packages/env/src/errors.ts L9](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/errors.ts#L9) | `toFileError()` | error-code mapping |
| [packages/env/daemon/src/decode.rs L5](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/daemon/src/decode.rs#L5) | `decode.rs` | output decoding |
| [packages/env/test/differential.test.ts L9](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/test/differential.test.ts#L9) | `differential.test.ts` | differential test |

*04 Infra*

## Connecting over SSH

> **Takeaway** Trust once: `scanHostKey()` captures the host key with a temporary known_hosts, the owner checks the fingerprints, and `acceptHostKey()` stores it in the application's own known_hosts (under a fixed `HostKeyAlias`). Then on each connection: `detectPlatform()` finds the system and architecture, `deployDaemon()` makes sure the remote has a daemon with the matching content hash, and ssh starts `pi-env serve --token <hex>`.

![Reaching a machine over SSH: trust, detection, deployment and start](images/env_ssh.svg)

Reaching a machine over SSH: trust, detection, deployment and start

### Key points

- The daemon lives at `~/.pi/mobile/tools/pi-env-<first 32 of sha256>`: named by content so versions never collide, and its hash is checked before every start.
- The upload goes to a `mktemp` file in the same directory and is `chmod 700`-ed and `mv`-ed into place only if its hash matches; other versions are then removed (running ones stay open until they exit). A remote without sha256sum / shasum / openssl is an error.
- ssh options are pinned: `BatchMode=yes`, no forwarding of any kind, `ControlMaster=no`, `RemoteCommand=none`, `SendEnv=-*`, host keys checked strictly against the application's own known-hosts file. The ssh config still picks the route (aliases, jump hosts) but cannot add prompts, forwarding or commands.
- Windows remotes are detected and deployed through PowerShell (base64 upload, `Get-FileHash`), and the daemon starts through the server's default shell.

### How it works

1. `const { lines, fingerprints } = await scanHostKey(target)` → the owner confirms → `await acceptHostKey(target, lines)`.
2. Eager: `await connectSsh(target)`; lazy: `sshConnection(target)` detects, deploys and connects on the first operation, and a failure is just that operation's error.
3. On POSIX, `loginShell: true` starts the daemon through `$SHELL -l` so commands see the environment from `~/.profile`.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/env/src/ssh.ts L100](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/ssh.ts#L100) | `sshArguments()` | pinned options |
| [packages/env/src/ssh.ts L249](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/ssh.ts#L249) | `scanHostKey()` | capturing the host key |
| [packages/env/src/ssh.ts L438](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/ssh.ts#L438) | `detectPlatform()` | platform detection |
| [packages/env/src/ssh.ts L540](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/ssh.ts#L540) | `deployDaemon()` | deployment |
| [packages/env/src/ssh.ts L703](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/ssh.ts#L703) | `sshConnection()` | lazy connection |

*05 Infra*

## The wire protocol

> **Takeaway** Protocol version 1. Shell startup files may print to stdout first, so the daemon's first output is the line `PI-ENV <token>` and the client discards everything before it; after that stdout carries only frames: `u32 length`, `u8 type`, `u32 id`, `u32 jsonLength`, JSON, raw bytes, all big-endian, at most 16 MiB a frame. There are 6 frame types: request, result, error, event, cancel, ping.

![The wire format: after the sync line, only frames](images/env_frames.svg)

The wire format: after the sync line, only frames

### Key points

- File contents and output travel as raw payload bytes, not base64; larger transfers are split by the client.
- Errors are `{ code, message, syscall?, path? }` with a Node-style code (`ENOENT`, `ERR_FS_EISDIR`…) or an execution code; only codes are part of the contract, messages are diagnostic.
- Paths are absolute: the client resolves relative paths, `~` and `file://` first. Strings are sent as well-formed UTF-8 (lone surrogates become U+FFFD), as Node encodes string arguments.
- The first request is `hello { protocol }`, which returns os, arch, home, tmpdir, cwd, Windows' `driveCwds` and the pid.

### How it works

1. Client: `Connection.request(op, json, { payload, signal })` assigns an id, writes the frame, and waits for result or error.
2. Daemon: `serve_frames()` reads frames and dispatches by type; a request is registered before it runs, so a cancel right after it is never lost.
3. A request whose JSON does not parse gets `EINVAL`; a framing error ends the connection.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/env/docs/protocol.md L17](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/docs/protocol.md#L17) | `protocol.md` | frame format |
| [packages/env/src/connection.ts L13](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/connection.ts#L13) | `MAX_FRAME` | 16 MiB |
| [packages/env/src/connection.ts L296](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/connection.ts#L296) | `request()` | sending a request |
| [packages/env/daemon/src/frame.rs L14](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/daemon/src/frame.rs#L14) | `frame.rs` | the daemon's frames |
| [packages/env/daemon/src/main.rs L466](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/daemon/src/main.rs#L466) | `serve_frames()` | reading and dispatching |

*06 Infra*

## The connection lifecycle

> **Takeaway** `Connection` starts the daemon lazily on the first request, and the sync line plus `hello` must finish within 60 seconds. After that both sides ping every 5 seconds; after 30 seconds without receiving any bytes the daemon kills every process group it started and exits (as it does when stdin ends), so a dropped link stops remote commands. The client fails requests of a lost connection with `{ code: "unknown", lost: true }` and starts a new daemon on the next request.

![The life of a connection: lazy start, heartbeats and restart after loss](images/env_session.svg)

The life of a connection: lazy start, heartbeats and restart after loss

### Key points

- For mutations in flight when the link is lost (writes, renames…), the outcome is unknown: they may or may not have happened.
- Handles belong to the daemon that opened them: requests on old handles fail instead of reaching the new one.
- `isConnectionLost(err)` tells "lost" apart from "the daemon refused the request"; causes are a process exit, a corrupt frame, 30 seconds of silence or a protocol mismatch.

### How it works

1. `#start()`: spawn → discard output until `PI-ENV <token>` → send `hello { protocol: 1 }` → check the version.
2. A timer pings every 5 seconds and checks `lastSeen`: after 30 seconds it calls `#teardown()`.
3. Watchers reopen on the new daemon and report one overflow (see the watching section).

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/env/src/connection.ts L380](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/connection.ts#L380) | `#start()` | start and sync |
| [packages/env/src/connection.ts L14](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/connection.ts#L14) | `PING_INTERVAL_MS` | heartbeat |
| [packages/env/src/connection.ts L16](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/connection.ts#L16) | `SILENCE_LIMIT_MS` | 30 s of silence |
| [packages/env/src/connection.ts L178](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/connection.ts#L178) | `isConnectionLost()` | detecting a loss |
| [packages/env/daemon/src/main.rs L381](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/daemon/src/main.rs#L381) | `kill_all()` | killing every group |

*07 Infra*

## Commands and output

> **Takeaway** `exec` runs a shell string or an argv array. Each command gets its own session (process group), default signal dispositions and an empty signal mask; output goes out as `event` frames per stream. An optional output window coalesces output and paces it like the caller's commits, reporting what overflowed as `skipped` in the next frame; an optional spill writes the complete raw output to a log file once a threshold is crossed.

![exec: commands, output windows, spill files and cancellation](images/env_exec.svg)

exec: commands, output windows, spill files and cancellation

### Key points

- Scheduling: results, errors, pings and watch events go before queued command output, and results above 64 KiB queue behind output too — a slow link delays bulk data, not replies.
- A command without a window waits while more than 4 MiB of output is unsent, slowing it the way a full pipe would.
- Timeout, cancel and `cleanup()` all SIGKILL the process group: a cancel settles as `aborted`; `cleanup()` uses `{ mode: "kill" }`, so the command settles with exit code 137.
- After the process exits, output is still collected until both pipes end or 100 ms pass silently; the pipes are closed when the command settles, even if a descendant keeps them open.

### How it works

1. `env.exec("npm test", { onOutput, timeout, spill, window }, ctx)`, or argv: `env.exec(["git", "status"], …)`.
2. String commands: the configured `shellPath` (missing → `shell_unavailable`), else `/bin/bash`, `which bash`, `sh`, with `-c`.
3. Environment: with `inheritEnv` (the default) the daemon's environment, then `shellEnv`, then `env`; without it, only `env`.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/env/src/remote-env.ts L895](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/remote-env.ts#L895) | `exec()` | client side |
| [packages/env/daemon/src/exec.rs L156](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/daemon/src/exec.rs#L156) | `kill_group()` | killing the group |
| [packages/env/daemon/src/exec.rs L22](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/daemon/src/exec.rs#L22) | `EXIT_STDIO_GRACE` | 100 ms after exit |
| [packages/env/daemon/src/window.rs L1](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/daemon/src/window.rs#L1) | `window.rs` | the output window |
| [packages/env/daemon/src/output.rs L14](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/daemon/src/output.rs#L14) | `BULK_LIMIT` | 4 MiB |

*08 Infra*

## File operations

> **Takeaway** `RemoteExecutionEnv`'s file methods all map onto the daemon's 17 file ops: `lstat`, `realpath`, `write` / `writeChunk`, `truncate`, `fsync`, `rename`, `mkdir`, `rm`, `mkdtemp`, `open`, `pread`, `fstat`, `scanLines`, `opendir`, `readdir`, `close`. File ops run on a fixed pool of 16 worker threads; handles are numbers, at most 4096. The client does chunking and pipelining: binary reads 256 KiB × 8 in flight, writes 512 KiB × 8.

![ExecutionEnv file methods and the daemon's 21 file ops](images/env_files.svg)

ExecutionEnv file methods and the daemon's 21 file ops

### Key points

- `write` creates missing parents like a recursive mkdir by default; with `keep` it returns a handle for later `writeChunk`s, and after a failed chunk later chunks fail with `EBADF`.
- `open` comes in two kinds: nonblocking and regular files only for `openBinaryReader` (`noFollow` uses `O_NOFOLLOW`), and `mode: "read"`, a blocking open like Node's `open(path, "r")` that reads `/dev/null` or a FIFO.
- `readdir` decodes names as UTF-8 (invalid bytes become replacement characters) and keeps the original bytes in `raw` for sorting; `listDir` reads at most 1000 entries at a time.
- Error mapping matches `NodeExecutionEnv`: `ENOENT` → not_found, `EACCES` / `EPERM` → permission_denied, `ENOTDIR`, `EISDIR`, `EINVAL` and so on.

### How it works

1. `env.readTextFile(path, ctx)` → `open(mode:"read")` → `pread` in 512 KiB → decode with `StringDecoder`.
2. `env.writeFile(path, content, ctx)` → `write(keep)` + `writeChunk`s, checking for abort before each.
3. `openBinaryReader(path).scanLines({ startLine, endLine })` counts lines in the daemon and sends back only the result.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/env/src/remote-env.ts L42](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/remote-env.ts#L42) | `READ_CHUNK` | chunk sizes |
| [packages/env/src/remote-env.ts L530](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/remote-env.ts#L530) | `readTextFile()` | reading a file |
| [packages/env/src/remote-env.ts L635](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/remote-env.ts#L635) | `writeFile()` | writing a file |
| [packages/env/daemon/src/main.rs L51](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/daemon/src/main.rs#L51) | `WORKERS` | 16 workers |
| [packages/env/daemon/src/main.rs L53](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/daemon/src/main.rs#L53) | `MAX_HANDLES` | 4096 handles |
| [packages/env/daemon/src/fs.rs L14](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/daemon/src/fs.rs#L14) | `fs.rs` | file info and ops |

*09 Infra*

## Watching

> **Takeaway** `watch` runs a port of Durable's `NodeFileWatcher` in the daemon, next to the files: native events (inotify, FSEvents) only trigger a debounced rescan, and changes are the difference between snapshots plus the event paths; reads are not events. Windows and network or FUSE file systems poll instead. The request lasts until cancelled: first `ready`, then `change`s, or an `error` after which nothing follows.

![Watching: NodeFileWatcher running next to the files](images/env_watch.svg)

Watching: NodeFileWatcher running next to the files

### Key points

- Debounce 50 ms (FSEvents settles another 500 ms); polling every 2000 ms by default; at most 10,000 directories; files ≤ 256 KiB are compared by hash.
- Running out of native watches switches to polling and reports `{ kind: "change", overflow: true, mode: "polling" }`.
- After a lost connection, the client's `RemoteWatcher` reopens the watch once a new daemon starts and reports overflow; reconnect back-off runs from 1 s to 30 s.

### How it works

1. `env.watch([{ path, recursive: true, exclude: { hidden, names } }], onChange, ctx)`.
2. On `overflow`, re-read everything rather than trusting the path list.
3. Close: `watcher.close(ctx)` sends a cancel and the watch finishes with `{}`.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/env/src/watch.ts L26](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/watch.ts#L26) | `RemoteWatcher` | client watcher |
| [packages/env/src/watch.ts L20](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/src/watch.ts#L20) | `RECONNECT_MAX_MS` | reconnect back-off |
| [packages/env/daemon/src/watch.rs L21](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/daemon/src/watch.rs#L21) | `DEBOUNCE` | debounce |
| [packages/env/daemon/src/watch.rs L26](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/daemon/src/watch.rs#L26) | `DEFAULT_MAX_DIRECTORIES` | directory limit |
| [packages/env/daemon/src/watch.rs L688](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/daemon/src/watch.rs#L688) | `parse_targets()` | watch targets |

*10 Infra*

## Extension points

**`RemoteExecutionEnv({ connection, id, cwd })`** Any Connection works: ssh, a pipe or a local process in tests.

**`sshConnection / connectSsh(options)`** Lazy or eager; the binary can be replaced, loginShell is optional.

**`scanHostKey · acceptHostKey · forgetHostKey`** Put host-key trust in your own UI.

**`deployDaemon(target, remote, binary?)`** Deploy on its own, or deploy a daemon you built.

**`PI_ENV_DAEMON`** Point tests at a daemon binary (CI uses release builds).

*11 Infra*

## Tests

> **Takeaway** The TypeScript tests run durable's execution-environment conformance suite and diff the results against the local `NodeExecutionEnv`; the SSH tests cover host keys and deployment; the daemon's Rust code has its own unit tests.

| Test file | cases |
| --- | --- |
| [packages/env/test/agent.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/test/agent.test.ts) | 32 |
| [packages/env/test/connection.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/test/connection.test.ts) | 18 |
| [packages/env/test/process.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/test/process.test.ts) | 16 |
| [packages/env/test/ssh.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/test/ssh.test.ts) | 16 |
| [packages/env/test/kept-terminal.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/test/kept-terminal.test.ts) | 12 |
| [packages/env/test/remote.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/test/remote.test.ts) | 12 |
| [packages/env/test/terminal.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/test/terminal.test.ts) | 7 |
| [packages/env/test/remote-abort.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/test/remote-abort.test.ts) | 5 |
| [packages/env/test/file-search.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/test/file-search.test.ts) | 3 |
| [packages/env/test/agent-paths.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/test/agent-paths.test.ts) | 2 |
| [packages/env/test/differential.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/test/differential.test.ts) | 2 |
| [packages/env/test/paths.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/test/paths.test.ts) | 2 |
| [packages/env/test/agent-launchd.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/test/agent-launchd.test.ts) | 1 |
| [packages/env/test/ssh-external.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/test/ssh-external.test.ts) | 1 |
| [packages/env/test/conformance.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/env/test/conformance.test.ts) | 0 |

Cases = occurrences of `it(` / `test(` in the source (static count; tests were not run).

*12 Infra*

## Cross-links

### [durable](https://pi-analysis-apv.pages.dev/blog/durable/)

the ExecutionEnv interface and the NodeExecutionEnv reference

Done

### [chord](https://pi-analysis-apv.pages.dev/blog/chord/)

every method takes a chord Context (cancellation)

Done

## Also see

- [▶ Package slides (10)](https://pi-analysis-apv.pages.dev/code/v1.10.0/packages/env/slides.html)
- [GitHub · packages/env · v1.10.0](https://github.com/earendil-works/pi/tree/v1.10.0/packages/env)
