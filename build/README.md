# 图解 Pi Agent · Pi Agent, Illustrated

A static, bilingual (zh/EN) site and slide decks that walk through the architecture of
[earendil-works/pi](https://github.com/earendil-works/pi). The latest Source Reference snapshot is an
**analysis of Pi v1.10.0**: every fact and link on that snapshot is computed from the source at the
release tag `v1.10.0` (`23b38e60d`).

- Output: `PI_OUT` (default `/workspace/pi-site/`). The copy committed in this repo is `../site/`. Open `index.html`; it works offline over `file://`.
- Live URL: https://pi-analysis-apv.pages.dev/
- Plan, information architecture and package status: [PLAN.md](PLAN.md). The rendered version is `code/v1.10.0/roadmap/index.html`.
- Status: two-plane site. Versionless Architecture at `/arch/`. Latest source snapshot at `/code/v1.10.0/` with 12 packages plus `apps/p4`. `protocol`, `client` and `server` are not in this tag.
- Latest snapshot: `build/` always generates the current Pi tag under `code/v1.10.0/`. Frozen editions live in `../site/code/<tag>/` and are not rebuilt from this tree.
- Architecture plane: `arch.py` writes `arch/` (three frameworks, four mechanism pages, evolution). Conceptual `fw_*` diagrams. No source line numbers. No version switcher.
- Homepage: `lobby.py` writes a full-width editorial cover at `/` with stats, the three frameworks, the two-plane map, guided reading paths, and the version timeline.
- Version switcher: `versions.json` is copied to `assets/versions.json`. The switcher appears only inside `/code/`.
- Build: `PI_OUT=../site python3 build.py`. The same run writes the interactive site, `site/blog/` and `../blog/` (Markdown + SVG), then restores archived snapshots under `site/code/` and writes redirect stubs for the old top-level paths. Verify links: `PI_SITE=../site python3 -c "import shoot2; print(shoot2.link_check())"`. `pages.json` includes the blog pages, redirect stubs and the archived snapshot pages.

## Two-plane information architecture

```
/index.html                      editorial cover: stats, frameworks, two-plane map, reading paths
/arch/                           versionless Architecture plane
/arch/session|tools|extensions|collab|evolution/
/code/v1.10.0/                   latest Source Reference snapshot
/code/v1.10.0/packages|apps|roadmap
/code/v1.1.0/                    frozen Source Reference snapshot
/blog/                           long-form edition
/slides.html                     main deck
```

`/architecture/`, `/v/v1.1.0/`, `/packages/...`, `/apps/p4/` and `/roadmap/` are HTML redirect stubs.

## Milestone snapshot workflow

Do not copy `build/` per version. When a new Pi tag becomes the latest snapshot:

1. Freeze the current latest snapshot (`site/code/<old-latest>/`) in place. If a future layout still writes the latest snapshot at another path, copy that tree into `site/code/<old-latest>/`.
2. Run `python3 snapshot.py` helpers: `snapshot.patch_tree(Path('../site/code/<old-latest>'), '<old-latest>')` so archived pages get the banner, Source-plane switcher, and links back to Home and Architecture.
3. Update `versions.json`: new latest at path `code/<new-latest>/`, previous latest `status: archived` with `path: code/<old-latest>/`.
4. Point `build.py` at the new Pi tag and rebuild. `main()` preserves archived trees under `site/code/` across the rebuild.

`python3 snapshot.py v1.1.0` re-extracts that tag's `site/` from git and patches it into `site/code/v1.1.0/`. Use it only to recreate a missing archive, not as part of the everyday latest-snapshot build.

| file | role |
|---|---|
| `build.py` | multi-page generator: facts and assertions, chrome (top bar, package switcher, breadcrumbs), snapshot pages, redirects, font subsetting |
| `lobby.py` | thin homepage lobby |
| `blog.py` | long-form articles (`site/blog/`) plus Markdown and standalone SVGs (`blog/`), called at the end of `build.py` from the pages just written |
| `content.py` | the 12 first-edition sections (now spread over the source hub and package pages) |
| `deep_agent.py`, `deep_ai.py`, `deep_ca.py`, `deep_tui.py`, `deep_mcp.py`, `deep_cm.py`, `deep_schema.py`, `deep_chord.py`, `deep_durable.py`, `deep_env.py`, `deep_telemetry.py`, `deep_evals.py`, `deep_p4.py` | deep-dive content for the 12 packages and `apps/p4` |
| `pkgmeta.py` | package registry: status, architectural lines, architecture-concept back-links; the facts come from package.json |
| `svgkit.py`, `figkit.py` | diagram toolkit, plus a strict lint for overlaps, crossings and overflow |
| `figs.py`, `figs2.py` | first-edition diagrams |
| `figs3.py`, `figs4.py` | agent-core and pi-ai diagrams |
| `figs5.py`, `figs6.py` | coding-agent (`ca_*`) and tui (`tui_*`) diagrams; facts parsed from the v1.10.0 source |
| `figs7.py`, `figs8.py` | mcp (`mcp_*`) and codemode (`cm_*`) diagrams; facts parsed from the v1.10.0 source |
| `figs9.py`, `figs10.py`, `figs11.py` | chord v2 (`chord_*`), durable (`dur_*`) and env (`env_*`) diagrams |
| `figs15.py`, `figs16.py` | telemetry (`tel_*`) and evals (`ev_*`) diagrams |
| `figs17.py`, `figs18.py` | schema (`sch_*`) and apps/p4 (`p4_*`) diagrams |
| `figs19.py` | version-independent architecture diagrams (`fw_*`) |
| `arch.py` | `/arch/` plane: three frameworks, mechanism pages, evolution |
| `snapshot.py`, `versions.json` | freeze a milestone site tree and drive the Source Reference version switcher |
| `lintp.py` | `python3 lintp.py <prefix> <modules…>`: lint just the diagrams with that key prefix |
| `slides.py` | deck renderer, used for the main deck and the per-package decks |
| `shoot2.py` | link check plus a headless Chromium matrix (light/dark × 1440/1920/390 × zh/EN) |
| `preview.py` | renders single diagrams |
