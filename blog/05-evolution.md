# 架构演进线

v1.1 还靠 client / protocol / server 做远程会话。v1.10 删掉这三件套，让 durable + chord 成为平台线，CLI 回到单进程。v1.11 把 apps/p4 改名为 apps/roam。

| | |
| --- | --- |
| 图 | 1 |
| 阅读 | 约 1 分钟 / 1 min |
| 交互版 | [打开](https://pi-analysis-apv.pages.dev/arch/evolution/index.html) |
| 长文版 | [打开](https://pi-analysis-apv.pages.dev/blog/evolution/) |
| 版本 | Pi v1.10.0 (`23b38e6`) |

*01 pi-coding-agent*

## 架构演进线

> **一句话结论** v1.1 还靠 client / protocol / server 做远程会话。v1.10 删掉这三件套，让 durable + chord 成为平台线，CLI 回到单进程。v1.11 把 apps/p4 改名为 apps/roam。

![v1.1 的远程三件套，v1.10 拆出 durable + chord，v1.11 把 p4 改名为 Roam](images/fw_evol.svg)

v1.1 的远程三件套，v1.10 拆出 durable + chord，v1.11 把 p4 改名为 Roam

### 为什么删掉三件套

- 远程会话不再走独立的 protocol / client / server 包。
- 平台线改由 durable 的可恢复状态机和 chord 的跨进程宿主承担。

### p4 如何变成 Roam

- v1.10.0 快照里产品目录仍叫 `apps/p4`。
- v1.11.0 / Public Alpha 改名为 `apps/roam`，桌面壳改为 `roam-mac`、`roam-windows`。
- 概念页用 Roam 这个名字；源码篇按各快照当时的路径书写。

[在源码篇查看 v1.10.0 的 apps/p4 →](https://pi-analysis-apv.pages.dev/blog/p4/)

## 延伸

- [← 架构篇](https://pi-analysis-apv.pages.dev/blog/architecture/)
- [长文版](https://pi-analysis-apv.pages.dev/blog/evolution/index.html)

---

# English

v1.1 still used client / protocol / server for remote sessions. v1.10 removed that trio, made durable + chord the platform line, and returned the CLI to one process. v1.11 renamed apps/p4 to apps/roam.

*1 diagrams · 1 min · [Interactive](https://pi-analysis-apv.pages.dev/arch/evolution/index.html) · [Blog](https://pi-analysis-apv.pages.dev/blog/evolution/)*

*01 pi-coding-agent*

## Architecture Evolution

> **Takeaway** v1.1 still used client / protocol / server for remote sessions. v1.10 removed that trio, made durable + chord the platform line, and returned the CLI to one process. v1.11 renamed apps/p4 to apps/roam.

![v1.1 remote trio, v1.10 durable + chord split, v1.11 p4 renamed to Roam](images/fw_evol.svg)

v1.1 remote trio, v1.10 durable + chord split, v1.11 p4 renamed to Roam

### Why the trio left

- Remote sessions no longer go through separate protocol / client / server packages.
- The platform line is now Durable’s resumable state machine plus Chord’s cross-process host.

### How p4 became Roam

- The v1.10.0 snapshot still names the product directory `apps/p4`.
- v1.11.0 / the Public Alpha renamed it to `apps/roam`, with desktop shells `roam-mac` and `roam-windows`.
- Concept pages use the Roam name; Source Reference pages keep the path that existed in that snapshot.

[See apps/p4 in the v1.10.0 Source snapshot →](https://pi-analysis-apv.pages.dev/blog/p4/)

## Also see

- [← Architecture](https://pi-analysis-apv.pages.dev/blog/architecture/)
- [Blog](https://pi-analysis-apv.pages.dev/blog/evolution/index.html)
