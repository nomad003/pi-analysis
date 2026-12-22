# 图解 Pi Agent · Pi Agent, Illustrated

A static, bilingual (zh/EN) site and slide decks that walk through the architecture of
[earendil-works/pi](https://github.com/earendil-works/pi). It is an **analysis of Pi v1.10.0**: every
fact and link is computed from the source at the release tag `v1.10.0` (`23b38e60d`).

- Output: `PI_OUT` (default `/workspace/pi-site/`). The copy committed in this repo is `../site/`. Open `index.html`; it works offline over `file://`.
- Live URL: https://pi-analysis-apv.pages.dev/
- Plan, information architecture and package status: [PLAN.md](PLAN.md). The rendered version is `roadmap/index.html`.
- Status: 12 packages plus `apps/p4`, plus the version-independent `/architecture/` page. `protocol`, `client` and `server` are not in this tag.
- Latest snapshot: `build/` always generates the current Pi tag at the site root. Frozen editions live in `../site/v/<tag>/` and are not rebuilt from this tree.
- Architecture layer: `arch.py` writes `architecture/index.html` (Pi CLI, Pi Durable, Pi Roam) with conceptual `fw_*` diagrams. No source line numbers.
- Version switcher: `versions.json` is copied to `assets/versions.json`. The top bar lists Architecture, the latest snapshot, and each archived snapshot.
- Build: `PI_OUT=../site python3 build.py`. The same run writes the interactive site, `site/blog/` and `../blog/` (Markdown + SVG), then restores `site/v/` and patches archived pages. Verify links: `PI_SITE=../site python3 -c "import shoot2; print(shoot2.link_check())"`. `pages.json` includes the blog pages and the archived snapshot pages.

## Milestone snapshot workflow

Do not copy `build/` per version. When a new Pi tag becomes the latest snapshot:

1. Freeze the current generated site (everything under `site/` except `site/v/`) into `site/v/<old-latest>/`.
2. Run `python3 snapshot.py` helpers: `snapshot.patch_tree(Path('../site/v/<old-latest>'), '<old-latest>')` so archived pages get the banner and switcher.
3. Update `versions.json`: new latest at path `""`, previous latest `status: archived` with `path: v/<old-latest>/`.
4. Point `build.py` at the new Pi tag and rebuild. `main()` preserves `site/v/` across the rebuild.

`python3 snapshot.py v1.1.0` re-extracts that tag's `site/` from git and patches it. Use it only to recreate a missing archive, not as part of the everyday latest-snapshot build.

| file | role |
|---|---|
| `build.py` | multi-page generator: facts and assertions, chrome (top bar, package switcher, breadcrumbs), all pages and decks, font subsetting |
| `blog.py` | long-form articles (`site/blog/`) plus Markdown and standalone SVGs (`blog/`), called at the end of `build.py` from the pages just written |
| `content.py` | the 12 first-edition sections (now spread over the hub and package pages) |
| `deep_agent.py`, `deep_ai.py`, `deep_ca.py`, `deep_tui.py`, `deep_mcp.py`, `deep_cm.py`, `deep_schema.py`, `deep_chord.py`, `deep_durable.py`, `deep_env.py`, `deep_telemetry.py`, `deep_evals.py`, `deep_p4.py` | deep-dive content for the 12 packages and `apps/p4` |
| `pkgmeta.py` | package registry: status, grouping, template; the facts come from package.json |
| `svgkit.py`, `figkit.py` | diagram toolkit, plus a strict lint for overlaps, crossings and overflow |
| `figs.py`, `figs2.py` | first-edition diagrams |
| `figs3.py`, `figs4.py` | agent-core and pi-ai diagrams |
| `figs5.py`, `figs6.py` | coding-agent (`ca_*`) and tui (`tui_*`) diagrams; facts parsed from the v1.10.0 source |
| `figs7.py`, `figs8.py` | mcp (`mcp_*`) and codemode (`cm_*`) diagrams; facts parsed from the v1.10.0 source |
| `figs9.py`, `figs10.py`, `figs11.py` | chord v2 (`chord_*`), durable (`dur_*`) and env (`env_*`) diagrams |
| `figs15.py`, `figs16.py` | telemetry (`tel_*`) and evals (`ev_*`) diagrams |
| `figs17.py`, `figs18.py` | schema (`sch_*`) and apps/p4 (`p4_*`) diagrams |
| `figs19.py` | version-independent architecture diagrams (`fw_*`) |
| `arch.py` | `/architecture/` page: three frameworks, comparison, why Roam does not replace the CLI |
| `snapshot.py`, `versions.json` | freeze a milestone site tree and drive the version switcher |
| `lintp.py` | `python3 lintp.py <prefix> <modules…>`: lint just the diagrams with that key prefix |
| `slides.py` | deck renderer, used for the main deck and the per-package decks |
| `shoot2.py` | link check plus a headless Chromium matrix (light/dark × 1440/1920/390 × zh/EN) |
| `preview.py` | renders single diagrams |
