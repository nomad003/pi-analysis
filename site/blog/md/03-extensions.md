# 扩展与进程

CLI 扩展和 AgentSession 在同一进程。Chord 是跨进程插件宿主：热重载、契约、RPC 与 delta 同步。

| | |
| --- | --- |
| 图 | 1 |
| 阅读 | 约 1 分钟 / 1 min |
| 交互版 | [打开](https://pi-analysis-apv.pages.dev/arch/extensions/index.html) |
| 长文版 | [打开](https://pi-analysis-apv.pages.dev/blog/extensions/) |
| 版本 | Pi v1.10.0 (`23b38e6`) |

*01 pi-coding-agent*

## 扩展与进程

> **一句话结论** CLI 扩展和 AgentSession 在同一进程。Chord 是跨进程插件宿主：热重载、契约、RPC 与 delta 同步。

![CLI 单进程扩展对照 Chord 跨进程插件宿主](images/fw_ext.svg)

CLI 单进程扩展对照 Chord 跨进程插件宿主

### CLI 扩展

- ExtensionAPI 把事件、工具、命令挂在同一进程。
- 启动时加载。热重载不是这条线的默认模型。

### Chord 宿主

- 插件可热重载，契约约束跨进程调用。
- RPC 与 delta 同步让远程 facet 跟上状态。
- Chord store 同步文档，不替代 Durable 的会话提交。

[在源码篇查看 v1.10.0 对应实现 → chord](https://pi-analysis-apv.pages.dev/blog/chord/)

## 延伸

- [← 架构篇](https://pi-analysis-apv.pages.dev/blog/architecture/)
- [长文版](https://pi-analysis-apv.pages.dev/blog/extensions/index.html)

---

# English

CLI extensions share a process with AgentSession. Chord is a cross-process plugin host: hot reload, contracts, RPC and delta sync.

*1 diagrams · 1 min · [Interactive](https://pi-analysis-apv.pages.dev/arch/extensions/index.html) · [Blog](https://pi-analysis-apv.pages.dev/blog/extensions/)*

*01 pi-coding-agent*

## Extensions & Processes

> **Takeaway** CLI extensions share a process with AgentSession. Chord is a cross-process plugin host: hot reload, contracts, RPC and delta sync.

![In-process CLI extensions versus the Chord cross-process plugin host](images/fw_ext.svg)

In-process CLI extensions versus the Chord cross-process plugin host

### CLI extensions

- ExtensionAPI hangs events, tools and commands off the same process.
- They load at start-up. Hot reload is not the default model on this line.

### Chord host

- Plugins can hot-reload; contracts constrain cross-process calls.
- RPC and delta sync keep remote facets in step.
- The Chord store syncs documents; it does not replace Durable session commits.

[See the v1.10.0 implementation in Source → chord](https://pi-analysis-apv.pages.dev/blog/chord/)

## Also see

- [← Architecture](https://pi-analysis-apv.pages.dev/blog/architecture/)
- [Blog](https://pi-analysis-apv.pages.dev/blog/extensions/index.html)
