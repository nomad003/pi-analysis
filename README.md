# Pi 架构图解

对开源项目 [earendil-works/pi](https://github.com/earendil-works/pi) 的架构分析站点：结构化中英双语文字、手工设计的 SVG 架构图、网页幻灯片。

- 线上地址：https://pi-analysis-apv.pages.dev/
- 架构层（版本无关）：https://pi-analysis-apv.pages.dev/architecture/
- 长文版：https://pi-analysis-apv.pages.dev/blog/ （与交互版同一份 `build/` 数据；仓库里的 Markdown 在 `blog/`）
- 幻灯片：https://pi-analysis-apv.pages.dev/slides.html
- 静态站点文件在 `site/`，直接打开 `site/index.html` 即可离线浏览。

## 两层内容

- **版本无关的架构层**在 `site/architecture/`。写稳定的心智模型和模块边界，不写源码行号。第一篇是「Pi 三大框架：Pi CLI、Pi Durable、Pi Roam」。
- **版本快照**记录某一枚 Pi 标签上的源码事实。当前最新快照是 v1.10.0，页面在站点根目录。冻结快照在 `site/v/<tag>/`。顶部导航的版本切换器由 `build/versions.json` 生成。

## 版本
- v1.10.0：当前最新快照。基于 earendil-works/pi 标签 v1.10.0（23b38e60d，2026-12-11）。`packages/` 有 12 个包，全部深挖：`agent`、`ai`、`chord`、`codemode`、`coding-agent`、`durable`、`env`、`evals`、`mcp`、`schema`（新）、`telemetry`、`tui`。`apps/` 里深挖了 `p4`（另有包装目录 `p4-mac`、`p4-windows`；`p2` / `p2-mac` 在上游 README 里仍标为即将删除的原型，站点只在总览里说明，不单独做深挖）。v1.1.0 的 `client`、`protocol`、`server` 已从上游 `packages/` 删除，站点不再保留它们的页面。117 张源码快照图，另有架构层 4 张概念图。
- v1.1.0：冻结快照，归档在 `site/v/v1.1.0/`。来自本仓库标签 `v1.1.0`（提交 4f562d0）。基于 earendil-works/pi 标签 v1.1.0（abe508e，2026-10-07），14 个包，125 张架构图。
- v1.0.0：首版，基于 pi 提交 4130bd5，12 张 SVG 架构图 + 20 页幻灯片。

上游在 Pi v1.11.0 / Pi Roam Public Alpha 把 `apps/p4` 改名为 `apps/roam`。v1.10.0 快照页仍按当时的路径书写，并注明这次改名。

## 冻结下一枚里程碑快照

`build/` 只服务当前最新快照，不为每个版本复制一份 Python。要把当前站点冻成历史版本：

1. 确认 `site/` 已按该版本重建并提交。
2. 给本仓库打标签（例如 `v1.10.0`）。
3. 运行 `python3 build/snapshot.py v1.10.0` 之前，先把当前 `site/` 里除 `v/` 以外的生成物拷到临时目录；或直接：
   ```bash
   # 在更新 build/ 去分析更新的 Pi 标签之前：
   mkdir -p site/v/v1.10.0
   # 把当前根目录快照（不要带上 site/v/）复制进去，然后：
   python3 -c "import sys; sys.path.insert(0,'build'); import snapshot; print(snapshot.patch_tree(__import__('pathlib').Path('site/v/v1.10.0'), 'v1.10.0'))"
   ```
4. 在 `build/versions.json` 里把新版本标成 `latest`，把旧的最新版改成 `archived`，并写上 `path`: `v/v1.10.0/`。
5. 再改 `build/` 去分析新的 Pi 标签，运行 `PI_OUT=../site python3 build/build.py`。构建会保留 `site/v/`，并给归档页补上返回最新版和架构层的链接。

已有的 v1.1.0 冻结树就是按这个方式从标签 `v1.1.0` 取出的 `site/`，再注入版本横幅与切换器。
