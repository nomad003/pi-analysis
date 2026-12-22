# 图解 Pi Agent · 长文版

与网站交互版同一份 `build/` 数据生成的长文（中文在前，英文在后）。交互版：https://pi-analysis-apv.pages.dev/ · 长文版：https://pi-analysis-apv.pages.dev/blog/

Pi v1.10.0（`23b38e6`）。图是独立 SVG（浅色、中文标签；英文文本在 SVG 里，`text.en` 默认隐藏）。重新生成：`PI_OUT=../site python3 build/build.py`。

这些 `.md` 可以直接在 GitHub 阅读，也可以整夹复制到其它平台。微信等不显示 SVG 时，用本地工具批量转 PNG（不随仓库提交，避免体积）：

```bash
for f in blog/images/*.svg; do rsvg-convert -w 1600 "$f" -o "${f%.svg}.png"; done
# 然后把文中的 images/xxx.svg 换成 images/xxx.png
```

`rsvg-convert` 来自 `librsvg2-bin`。也可以用 `resvg` 或 `cairosvg`。

| | 长文 | 图 | 阅读 |
| --- | --- | --- | --- |
| 00 | [Pi 三大框架](00-architecture.md) | 5 | 约 3 分钟 |
| 01 | [会话与状态](01-session.md) | 1 | 约 1 分钟 |
| 02 | [工具与执行](02-tools.md) | 1 | 约 1 分钟 |
| 03 | [扩展与进程](03-extensions.md) | 1 | 约 1 分钟 |
| 04 | [协作与权限](04-collab.md) | 1 | 约 1 分钟 |
| 05 | [架构演进线](05-evolution.md) | 1 | 约 1 分钟 |
| 06 | [源码篇总览](06-overview.md) | 4 | 约 3 分钟 |
| 07 | [pi-ai](07-pi-ai.md) | 9 | 约 5 分钟 |
| 08 | [schema](08-schema.md) | 8 | 约 3 分钟 |
| 09 | [codemode](09-codemode.md) | 8 | 约 6 分钟 |
| 10 | [mcp](10-mcp.md) | 8 | 约 6 分钟 |
| 11 | [telemetry](11-telemetry.md) | 8 | 约 6 分钟 |
| 12 | [agent-core](12-agent-core.md) | 10 | 约 6 分钟 |
| 13 | [tui](13-tui.md) | 9 | 约 6 分钟 |
| 14 | [coding-agent](14-coding-agent.md) | 13 | 约 8 分钟 |
| 15 | [durable](15-durable.md) | 8 | 约 7 分钟 |
| 16 | [chord](16-chord.md) | 8 | 约 4 分钟 |
| 17 | [p4](17-p4.md) | 8 | 约 4 分钟 |
| 18 | [env](18-env.md) | 8 | 约 6 分钟 |
| 19 | [evals](19-evals.md) | 8 | 约 7 分钟 |
| 20 | [路线图与变更日志](20-roadmap.md) | 0 | 约 4 分钟 |

English titles follow each article under the `English` heading.
