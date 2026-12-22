# 会话与状态

CLI 把会话写成可再打开的 JSONL 树。Durable 把会话做成 Tx / commit 状态机：先提交再展示，存储可插拔，并带内置文档。

| | |
| --- | --- |
| 图 | 1 |
| 阅读 | 约 1 分钟 / 1 min |
| 交互版 | [打开](https://pi-analysis-apv.pages.dev/arch/session/index.html) |
| 长文版 | [打开](https://pi-analysis-apv.pages.dev/blog/session/) |
| 版本 | Pi v1.10.0 (`23b38e6`) |

*01 pi-coding-agent*

## 会话与状态

> **一句话结论** CLI 把会话写成可再打开的 JSONL 树。Durable 把会话做成 Tx / commit 状态机：先提交再展示，存储可插拔，并带内置文档。

![CLI 把会话写成 JSONL 树；Durable 把会话做成 Tx / commit 状态机](images/fw_session.svg)

CLI 把会话写成 JSONL 树；Durable 把会话做成 Tx / commit 状态机

### CLI：本地 JSONL 会话树

- 条目追加进会话文件。进程退出后文件还在。
- 分支、压缩、替换都挂在 AgentSession 上。
- 循环本身不跨崩溃续跑。

### Durable：事务状态机

- submit / abort 进入一条原子 Tx / commit。
- 存储后端可换：Memory、JSONL、SQLite、IndexedDB、Chord Store。
- 内置文档走同一套提交，不必另起一套会话文件。

[在源码篇查看 v1.10.0 对应实现 → durable / coding-agent](https://pi-analysis-apv.pages.dev/blog/durable/)

## 延伸

- [← 架构篇](https://pi-analysis-apv.pages.dev/blog/architecture/)
- [长文版](https://pi-analysis-apv.pages.dev/blog/session/index.html)

---

# English

The CLI writes a JSONL tree you can reopen. Durable runs a Tx / commit state machine: commit before show, pluggable storage, and built-in documents.

*1 diagrams · 1 min · [Interactive](https://pi-analysis-apv.pages.dev/arch/session/index.html) · [Blog](https://pi-analysis-apv.pages.dev/blog/session/)*

*01 pi-coding-agent*

## Session & State

> **Takeaway** The CLI writes a JSONL tree you can reopen. Durable runs a Tx / commit state machine: commit before show, pluggable storage, and built-in documents.

![The CLI writes a JSONL session tree; Durable runs a Tx / commit state machine](images/fw_session.svg)

The CLI writes a JSONL session tree; Durable runs a Tx / commit state machine

### CLI: local JSONL session tree

- Entries append to the session file. The file remains after the process exits.
- Branching, compaction and replacement hang off AgentSession.
- The loop itself does not resume a crash.

### Durable: transactional state machine

- submit / abort enter one atomic Tx / commit.
- Storage backends are swappable: Memory, JSONL, SQLite, IndexedDB, Chord Store.
- Built-in documents use the same commit path; they do not need a second session file.

[See the v1.10.0 implementation in Source → durable / coding-agent](https://pi-analysis-apv.pages.dev/blog/durable/)

## Also see

- [← Architecture](https://pi-analysis-apv.pages.dev/blog/architecture/)
- [Blog](https://pi-analysis-apv.pages.dev/blog/session/index.html)
