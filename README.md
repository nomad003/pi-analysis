# Pi 架构图解

对开源项目 [earendil-works/pi](https://github.com/earendil-works/pi) 的架构分析站点：结构化中英双语文字、手工设计的 SVG 架构图、网页幻灯片。

- 线上地址：https://pi-analysis-apv.pages.dev/
- 长文版：https://pi-analysis-apv.pages.dev/blog/ （与交互版同一份 `build/` 数据；仓库里的 Markdown 在 `blog/`）
- 幻灯片：https://pi-analysis-apv.pages.dev/slides.html
- 静态站点文件在 `site/`，直接打开 `site/index.html` 即可离线浏览。

## 版本
- v1.10.0：当前站点。基于 earendil-works/pi 标签 v1.10.0（23b38e60d，2026-12-11）。`packages/` 有 12 个包，全部深挖：`agent`、`ai`、`chord`、`codemode`、`coding-agent`、`durable`、`env`、`evals`、`mcp`、`schema`（新）、`telemetry`、`tui`。`apps/` 里深挖了 `p4`（另有包装目录 `p4-mac`、`p4-windows`；`p2` / `p2-mac` 在上游 README 里仍标为即将删除的原型，站点只在总览里说明，不单独做深挖）。v1.1.0 的 `client`、`protocol`、`server` 已从上游 `packages/` 删除，站点不再保留它们的页面。117 张架构图，29 个页面。
- v1.1.0：上一版快照，本仓库标签 `v1.1.0`（提交 4f562d0）。基于 earendil-works/pi 标签 v1.1.0（abe508e，2026-10-07），14 个包，125 张架构图。
- v1.0.0：首版，基于 pi 提交 4130bd5，12 张 SVG 架构图 + 20 页幻灯片。
