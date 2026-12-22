# 协作与权限

CLI 是单人本地 shell。Roam 的口号是「每人一个 Pi」：人和代理共用 Viewer / Participant / Editor / Admin。Public Alpha 还没有沙箱。

| | |
| --- | --- |
| 图 | 1 |
| 阅读 | 约 1 分钟 / 1 min |
| 交互版 | [打开](https://pi-analysis-apv.pages.dev/arch/collab/index.html) |
| 长文版 | [打开](https://pi-analysis-apv.pages.dev/blog/collab/) |
| 版本 | Pi v1.10.0 (`23b38e6`) |

*01 pi-coding-agent*

## 协作与权限

> **一句话结论** CLI 是单人本地 shell。Roam 的口号是「每人一个 Pi」：人和代理共用 Viewer / Participant / Editor / Admin。Public Alpha 还没有沙箱。

![单人本地 shell 对照 Roam 的统一角色，以及 Alpha 无沙箱限制](images/fw_collab.svg)

单人本地 shell 对照 Roam 的统一角色，以及 Alpha 无沙箱限制

### CLI

- 一个人、一个终端。信任边界是这台机器上的用户。
- 没有角色阶梯。

### Roam

- Viewer 只读，Participant 参与，Editor 改内容，Admin 管分享、角色和插件。
- 会话里的代理是自己会话的 Editor。
- Public Alpha 没有沙箱：代理在目标机器上拥有完整 shell 权限。

[在源码篇查看 v1.10.0 对应实现 → apps/p4](https://pi-analysis-apv.pages.dev/blog/p4/)

## 延伸

- [← 架构篇](https://pi-analysis-apv.pages.dev/blog/architecture/)
- [长文版](https://pi-analysis-apv.pages.dev/blog/collab/index.html)

---

# English

The CLI is a single-user local shell. Roam’s line is “one Pi per person”: people and agents share Viewer / Participant / Editor / Admin. The Public Alpha still has no sandbox.

*1 diagrams · 1 min · [Interactive](https://pi-analysis-apv.pages.dev/arch/collab/index.html) · [Blog](https://pi-analysis-apv.pages.dev/blog/collab/)*

*01 pi-coding-agent*

## Collaboration & Roles

> **Takeaway** The CLI is a single-user local shell. Roam’s line is “one Pi per person”: people and agents share Viewer / Participant / Editor / Admin. The Public Alpha still has no sandbox.

![A single-user local shell versus Roam roles, and the Alpha no-sandbox caveat](images/fw_collab.svg)

A single-user local shell versus Roam roles, and the Alpha no-sandbox caveat

### CLI

- One person, one terminal. The trust boundary is the user on this machine.
- There is no role ladder.

### Roam

- Viewer reads, Participant takes part, Editor edits, Admin manages sharing, roles and plugins.
- A session’s agents are Editor of their own session.
- The Public Alpha has no sandbox: agents have full shell access on the target machines.

[See the v1.10.0 implementation in Source → apps/p4](https://pi-analysis-apv.pages.dev/blog/p4/)

## Also see

- [← Architecture](https://pi-analysis-apv.pages.dev/blog/architecture/)
- [Blog](https://pi-analysis-apv.pages.dev/blog/collab/index.html)
