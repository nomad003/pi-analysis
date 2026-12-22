# Pi 架构图解

对开源项目 [earendil-works/pi](https://github.com/earendil-works/pi) 的架构分析站点：结构化中英双语文字、手工设计的 SVG 架构图、网页幻灯片。

- 线上地址：https://pi-analysis-apv.pages.dev/
- 首页（版本无关入口）：https://pi-analysis-apv.pages.dev/
- 架构篇（版本无关）：https://pi-analysis-apv.pages.dev/arch/
- 源码篇（当前快照）：https://pi-analysis-apv.pages.dev/code/v1.10.0/
- 长文版：https://pi-analysis-apv.pages.dev/blog/ （与交互版同一份 `build/` 数据；仓库里的 Markdown 在 `blog/`）
- 幻灯片：https://pi-analysis-apv.pages.dev/slides.html
- 静态站点文件在 `site/`，直接打开 `site/index.html` 即可离线浏览。

## 两个平面

站点按变化频率拆成两个正交平面：

- **架构篇**在 `site/arch/`。写稳定的心智模型和模块边界，不写源码行号，也不放版本切换器。入口是三大框架，下面按问题分成会话与状态、工具与执行、扩展与进程、协作与权限，以及 `v1.1 → v1.10 → v1.11` 演进线。
- **源码篇**在 `site/code/<version>/`。每一枚目录是一份源码快照。版本切换器只出现在这个平面，由 `build/versions.json` 驱动。当前最新快照是 `v1.10.0`；冻结快照是 `v1.1.0`。
- **首页** `/` 是导读封面：全宽排版、真实统计、三大框架速览、两个阅读平面、按意图阅读路径、版本演进，以及长文版和幻灯片。它不再同时充当某一版的包目录，也不放左侧目录栏。
- **长文版** `/blog/` 与 **幻灯片** `/slides.html` 是衍生视图，仍由同一次 `build/` 生成。

旧路径留了跳转页：`/architecture/`、`/v/v1.1.0/`、`/packages/...`、`/apps/p4/`、`/roadmap/`。

## 版本
- v1.10.0：当前最新快照，页面在 `site/code/v1.10.0/`。基于 earendil-works/pi 标签 v1.10.0（23b38e60d，2026-12-11）。`packages/` 有 12 个包，全部深挖：`agent`、`ai`、`chord`、`codemode`、`coding-agent`、`durable`、`env`、`evals`、`mcp`、`schema`（新）、`telemetry`、`tui`。`apps/` 里深挖了 `p4`（另有包装目录 `p4-mac`、`p4-windows`；`p2` / `p2-mac` 在上游 README 里仍标为即将删除的原型，站点只在总览里说明，不单独做深挖）。v1.1.0 的 `client`、`protocol`、`server` 已从上游 `packages/` 删除，最新快照不再保留它们的页面。源码篇索引按四条架构线分组：共享底座、CLI 线、平台线、工程与评测。
- v1.1.0：冻结快照，归档在 `site/code/v1.1.0/`。来自本仓库标签 `v1.1.0`（提交 4f562d0）。基于 earendil-works/pi 标签 v1.1.0（abe508e，2026-10-07），14 个包，125 张架构图。
- v1.0.0：首版，基于 pi 提交 4130bd5，12 张 SVG 架构图 + 20 页幻灯片。

上游在 Pi v1.11.0 / Pi Roam Public Alpha 把 `apps/p4` 改名为 `apps/roam`。v1.10.0 快照页仍按当时的路径书写，并注明这次改名。

## 冻结下一枚里程碑快照

`build/` 只服务当前最新快照，不为每个版本复制一份 Python。要把当前站点冻成历史版本：

1. 确认 `site/` 已按该版本重建并提交。
2. 给本仓库打标签（例如 `v1.10.0`）。
3. 在更新 `build/` 去分析更新的 Pi 标签之前，把当前最新快照冻进源码篇：
   ```bash
   mkdir -p site/code/v1.10.0
   # 若当前最新快照已经在 site/code/v1.10.0/，只需保留该目录。
   python3 -c "import sys; sys.path.insert(0,'build'); import snapshot; print(snapshot.patch_tree(__import__('pathlib').Path('site/code/v1.10.0'), 'v1.10.0'))"
   ```
4. 在 `build/versions.json` 里把新版本标成 `latest`，路径写成 `code/<new>/`；把旧的最新版改成 `archived`，路径写成 `code/<old>/`。
5. 再改 `build/` 去分析新的 Pi 标签，运行 `PI_OUT=../site python3 build/build.py`。构建会保留 `site/code/<archived>/`，并给归档页补上源码篇版本切换器，以及回到首页和架构篇的链接。

已有的 v1.1.0 冻结树就是从标签 `v1.1.0` 取出的旧 `site/`，再注入版本横幅与切换器，并迁到 `site/code/v1.1.0/`。
