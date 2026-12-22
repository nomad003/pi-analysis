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
| 00 | [Pi 三大框架](00-architecture.md) | 4 | 约 2 分钟 |
| 01 | [全景总览](01-overview.md) | 4 | 约 3 分钟 |
| 02 | [agent-core](02-agent-core.md) | 10 | 约 6 分钟 |
| 03 | [pi-ai](03-pi-ai.md) | 9 | 约 5 分钟 |
| 04 | [coding-agent](04-coding-agent.md) | 13 | 约 8 分钟 |
| 05 | [tui](05-tui.md) | 9 | 约 6 分钟 |
| 06 | [mcp](06-mcp.md) | 8 | 约 6 分钟 |
| 07 | [codemode](07-codemode.md) | 8 | 约 6 分钟 |
| 08 | [schema](08-schema.md) | 8 | 约 3 分钟 |
| 09 | [telemetry](09-telemetry.md) | 8 | 约 6 分钟 |
| 10 | [chord](10-chord.md) | 8 | 约 4 分钟 |
| 11 | [durable](11-durable.md) | 8 | 约 7 分钟 |
| 12 | [env](12-env.md) | 8 | 约 6 分钟 |
| 13 | [p4](13-p4.md) | 8 | 约 4 分钟 |
| 14 | [evals](14-evals.md) | 8 | 约 7 分钟 |
| 15 | [路线图与变更日志](15-roadmap.md) | 0 | 约 4 分钟 |

English titles follow each article under the `English` heading.
