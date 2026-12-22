# 工具与执行

CLI 默认直接调工具。Code Mode 让脚本在沙箱里调注入的工具；Durable 宿主上，checkPark() 可以停掉 VM，等子调用结束后再 replay。

| | |
| --- | --- |
| 图 | 1 |
| 阅读 | 约 1 分钟 / 1 min |
| 交互版 | [打开](https://pi-analysis-apv.pages.dev/arch/tools/index.html) |
| 长文版 | [打开](https://pi-analysis-apv.pages.dev/blog/tools/) |
| 版本 | Pi v1.10.0 (`23b38e6`) |

*01 pi-coding-agent*

## 工具与执行

> **一句话结论** CLI 默认直接调工具。Code Mode 让脚本在沙箱里调注入的工具；Durable 宿主上，checkPark() 可以停掉 VM，等子调用结束后再 replay。

![直接工具调用对照 Code Mode 脚本，以及 checkPark() 的停机与重放](images/fw_tools.svg)

直接工具调用对照 Code Mode 脚本，以及 checkPark() 的停机与重放

### 直接工具调用

- 模型一次点一个工具：read、bash、edit、write，以及 MCP。
- agent-core 在内存循环里执行，等待时占着进程。

### Code Mode 与 park

- 脚本的唯一能力是调用注入的工具。
- 工具可以返回 wait；`checkPark()` 发现只在等已 park 的子调用时停掉 VM。
- 子调用结束后重放脚本，把结果交回去。

[在源码篇查看 v1.10.0 对应实现 → codemode](https://pi-analysis-apv.pages.dev/blog/codemode/)

## 延伸

- [← 架构篇](https://pi-analysis-apv.pages.dev/blog/architecture/)
- [长文版](https://pi-analysis-apv.pages.dev/blog/tools/index.html)

---

# English

The CLI calls tools directly by default. Code Mode lets a script call injected tools in a sandbox; on a Durable host, checkPark() can stop the VM and replay after a sub-call ends.

*1 diagrams · 1 min · [Interactive](https://pi-analysis-apv.pages.dev/arch/tools/index.html) · [Blog](https://pi-analysis-apv.pages.dev/blog/tools/)*

*01 pi-coding-agent*

## Tools & Execution

> **Takeaway** The CLI calls tools directly by default. Code Mode lets a script call injected tools in a sandbox; on a Durable host, checkPark() can stop the VM and replay after a sub-call ends.

![Direct tool calls versus Code Mode scripts, and checkPark() parking and replay](images/fw_tools.svg)

Direct tool calls versus Code Mode scripts, and checkPark() parking and replay

### Direct tool calls

- The model names one tool at a time: read, bash, edit, write, and MCP.
- agent-core runs them in the in-memory loop; waiting holds the process.

### Code Mode and park

- The script’s only capability is calling injected tools.
- A tool may return wait; `checkPark()` stops the VM when the script is waiting only on already-parked sub-calls.
- When a sub-call ends, the script is replayed and the result is delivered.

[See the v1.10.0 implementation in Source → codemode](https://pi-analysis-apv.pages.dev/blog/codemode/)

## Also see

- [← Architecture](https://pi-analysis-apv.pages.dev/blog/architecture/)
- [Blog](https://pi-analysis-apv.pages.dev/blog/tools/index.html)
