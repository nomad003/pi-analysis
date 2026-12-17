# 图解 Pi Agent · Pi Agent, Illustrated — site plan

Analysis of **Pi v1.10.0**: the source under analysis is the release tag
[`v1.10.0`](https://github.com/earendil-works/pi/releases/tag/v1.10.0) (`23b38e60d`, 2026-12-11).
Every number, diagram and GitHub line link is computed from `/workspace/pi-src` checked out at that tag.
`build.py` refuses to build if HEAD isn't the tag, if any `packages/*/package.json` version isn't `1.10.0`
(apps keep their own versions), or if the core counts drift.

`packages/` has 12 packages. `protocol`, `client` and `server` from the v1.1.0 edition are gone.
`schema` is new. `apps/p4` has a deep dive; `apps/p2` is still marked in its README as a prototype
that will be gone soon, so the hub mentions it and does not give it a page.
Core counts at this tag: 44 provider modules (43 from `builtinProviders()` plus `googleAiUltraProvider`),
11 KnownApi values, 41 extension events, 33 RPC commands, 8 tools, 12 assistant stream events,
11 session entry types, 4 modes.

The previous site edition is preserved on this repo's `v1.1.0` tag (commit `4f562d0`). That edition
analysed Pi v1.1.0 (`abe508e`). Live URL stays `https://pi-analysis-apv.pages.dev/`.

## Information architecture

```
/index.html                     overview hub: hero, 12 package cards plus apps/p4, big-picture sections, repo stats
/packages/<slug>/index.html     one page per package (12)
/apps/p4/index.html             the p4 app deep dive
/packages/<slug>/slides.html    per-package deck
/apps/p4/slides.html            p4 deck
/roadmap/index.html             this plan + the Pi changelog + the changes in this site edition
/slides.html                    main deck
/blog/index.html                long-form index, same source as the pages above
/blog/<slug>/index.html         one expanded article per overview, package, p4 and roadmap
/assets/                        css, js, subset fonts, stats.json, pages.json
```

`blog/` at the repo root is the Markdown export of those articles (`00-overview.md` …) plus standalone SVGs in `blog/images/`. `build/blog.py` writes it in the same run, from the HTML just generated, so the two editions stay on the same facts.

Shared chrome on every page:
- the top bar (brand `图解 Pi Agent` + `v1.10.0` badge, a **package switcher** dropdown with status dots that is also visible on mobile, Overview, Roadmap, Slides, language, theme, GitHub at the tag)
- breadcrumbs on sub-pages
- a per-page TOC with scrollspy (a drawer on mobile)
- a footer naming the tag

Old first-edition anchors (`index.html#loop`, …) redirect to their new homes.

## Packages and status

Statuses:
- **done**: full deep dive.
- **partial**: hosts the moved first-edition sections plus generated reference; the deep dive is planned.
- **planned**: a generated placeholder with package.json facts, export paths, largest files, tests, the 1.1.0 changelog link and the template checklist. Every link stays valid.

| page | npm | dir | status | internal deps | role |
|---|---|---|---|---|---|
| [agent-core](../site/packages/agent-core/index.html) | `@earendil-works/pi-agent-core` | `packages/agent` | **done** | pi-ai, pi-schema | General-purpose agent loop |
| [pi-ai](../site/packages/pi-ai/index.html) | `@earendil-works/pi-ai` | `packages/ai` | **done** | pi-schema, telemetry | Unified LLM API |
| [coding-agent](../site/packages/coding-agent/index.html) | `@earendil-works/pi-coding-agent` | `packages/coding-agent` | **done** | agent-core, pi-ai, codemode, mcp, pi-schema, tui | Coding agent CLI. Does not depend on chord or pi-durable |
| [tui](../site/packages/tui/index.html) | `@earendil-works/pi-tui` | `packages/tui` | **done** | — | Terminal UI library |
| [mcp](../site/packages/mcp/index.html) | `@earendil-works/pi-mcp` | `packages/mcp` | **done** | pi-schema | MCP client |
| [codemode](../site/packages/codemode/index.html) | `@earendil-works/pi-codemode` | `packages/codemode` | **done** | — | Sandboxed JavaScript that calls injected tools |
| [schema](../site/packages/schema/index.html) | `@earendil-works/pi-schema` | `packages/schema` | **done** | — | JSON Schema compiled to closures. New in this edition |
| [telemetry](../site/packages/telemetry/index.html) | `@earendil-works/pi-telemetry` | `packages/telemetry` | **done** | — | Vendor-neutral telemetry contracts |
| [chord](../site/packages/chord/index.html) | `@earendil-works/chord` | `packages/chord` | **done** | pi-schema, telemetry | Chord v2: objects, facets, documents, links |
| [durable](../site/packages/durable/index.html) | `@earendil-works/pi-durable` | `packages/durable` | **done** | chord, pi-ai, codemode, pi-schema, telemetry | Durable sessions, tasks and documents. Group commit via Writer |
| [env](../site/packages/env/index.html) | `@earendil-works/pi-env` | `packages/env` | **done** | chord, durable | Remote execution environments over SSH |
| [evals](../site/packages/evals/index.html) | `@earendil-works/pi-evals` | `packages/evals` | **done** | coding-agent, pi-ai (dev) | Private behavioural evals |
| [p4](../site/apps/p4/index.html) | `@earendil-works/p4` | `apps/p4` | **done** | chord, pi-durable, pi-ai, pi-env, pi-mcp, codemode, pi-schema | Server plus a worker per session. Not `pi-coding-agent` |

## Per-package template

1. **Overview** — role, deps, size, one-line takeaway
2. **Public API** — export paths and exported symbols (line-linked)
3. **Internal architecture** — structure between modules and files
4. **Key flows** — sequences, state machines, data flow
5. **Data types** — core interfaces and how they relate
6. **Extension points** — where a host can plug in or replace behaviour
7. **Key files** — links to exact lines at v1.10.0
8. **Tests** — test files and case counts
9. **Cross-links** — related packages and sections

## First edition → this edition

| first-edition section | now on |
|---|---|
| packages, layers, sequence, classes | overview hub |
| loop, toolexec | packages/agent-core |
| providers | packages/pi-ai |
| session, compaction, extensions, modes | packages/coding-agent |
| tui | packages/tui |

The v1.10.0 edition has 117 diagrams and 29 pages. The protocol, client and server diagrams from the v1.1.0 edition are gone with those packages. `schema` and `apps/p4` each add a deep dive.

## New diagrams

- **agent-core** (`figs3.py`):
  - `ac_arch`: modules and the pi-ai surface
  - `ac_state`: run state machine and guards
  - `ac_turn`: hook call order sequence
  - `ac_events`: event nesting, the reducer and the pi-ai mapping
  - `ac_queues`: steering and follow-up
  - `ac_parallel`: tool batch timelines
  - `ac_proxy`: StreamFn resolution and streamProxy
  - `ac_types`: UML of the types
- **pi-ai** (`figs4.py`):
  - `ai_entry`: entry points and lazy loading
  - `ai_registry`: Models, Provider and refresh
  - `ai_pipeline`: streamSimple end to end
  - `ai_events`: event grammar and EventStream
  - `ai_convert`: transformMessages
  - `ai_anthropic`: SSE to events
  - `ai_budget`: thinking, maxTokens and cost
  - `ai_oneshot`: images and classifiers
- **coding-agent** (`figs5.py`):
  - `ca_arch`: entry points, core/ modules with line counts, dependencies
  - `ca_startup`: the 14 steps of main() and mode dispatch
  - `ca_session`: what AgentSession installs into each Agent hook; the post-run loop
  - `ca_runtime`: AgentSessionRuntime session replacement and cancel branch
  - `ca_tools`: the 8 built-in tools, truncation limits, Operations
  - `ca_jsonl`: session file location, sample lines, entry types, write/read paths
  - `ca_extapi`: ExtensionAPI method groups, the 41 events (18 interceptable), ctx surfaces
  - `ca_rpc`: stdin/stdout message kinds and the 33 RPC commands
  - `ca_config`: settings merge + trust, ResourceLoader.reload(), system prompt sections
- **tui** (`figs6.py`):
  - `tui_arch`: four module groups and components/
  - `tui_component`: Component/Focusable/Container/TUI, example tree, per-frame contract
  - `tui_render`: render scheduling, frame prep, TuiMainScreen's seven checks
  - `tui_screens`: regular vs fullscreen, the alt-screen frame pipeline
  - `tui_input`: stdin → StdinBuffer → handleTerminalInput (8 steps) → keys/keybindings
  - `tui_editor`: Editor state, handleInput order, autocomplete
  - `tui_overlay`: OverlayOptions, 9 anchors, compositing, focus stack
  - `tui_terminal`: start-up negotiation, OSC outputs, capability table
- **mcp** (`figs7.py`):
  - `mcp_arch`: three module groups, the three import paths, coding-agent's extensions/mcp
  - `mcp_lifecycle`: connection state machine, initialize handshake, Client/ServerCapabilities
  - `mcp_requests`: pending-request bookkeeping, 30 s timeout and cancel, server→client requests, paging
  - `mcp_stdio`: spawn, newline framing and limits, the staged close (0 / 500 / 2,500 ms)
  - `mcp_http`: headers, the three POST responses, error mapping, SSE reconnect back-off
  - `mcp_oauth`: triggers, the six-step flow, recovery, loopback callback server, provider state
  - `mcp_content`: toLlmContent mapping, error classes, JSON-RPC codes
  - `mcp_pi`: config sources, runtime, tool naming (64-char limit), the four exposures
- **codemode** (`figs8.py`):
  - `cm_arch`: host / in-sandbox / model-facing modules, four import paths
  - `cm_sandbox`: host thread, per-run worker, QuickJS VM, the shared interrupt flag
  - `cm_exec`: one execute() and its five endings
  - `cm_bridge`: one tool call's round trip (VM → worker → host → back)
  - `cm_prelude`: the script API, hard limits, lockdown, reserved names
  - `cm_types`: public types and the `// @options:` source format
  - `cm_decl`: JSON Schema → TypeScript declarations, with a worked example
  - `cm_pi`: the codemode tool in coding-agent: nested calls, globals, store entries, modes
- **chord** (`figs9.py`):
  - `chord_arch`: modules, the five import paths, coding-agent's experimental services
  - `chord_facets`: one facet generation: setup → validate → wire → activate → release
  - `chord_reload`: `FacetHost.reload(facets)`: new generation, stable handles, rollback
  - `chord_services`: service tokens, modes, stable handles, Context
  - `chord_remote`: provider ⇄ transport ⇄ binding: catalogue, subscribe, calls, updates
  - `chord_state`: how one `change()` on replicated state becomes a new value remotely
  - `chord_delta`: the seven delta ops and on-the-wire compression
  - `chord_bundle`: esbuild → manifest → integrity-checked loading in `node:vm`
- **durable** (`figs10.py`):
  - `dur_arch`: modules, the 11 import paths, storage backends, tools and testing
  - `dur_model`: everything is a record committed to storage
  - `dur_run`: one answered input as entries and tasks over time
  - `dur_tasks`: `defineTask`: a resumable state machine with ownership
  - `dur_inbox`: submitting to a busy conversation: steer / followUp / reject / write
  - `dur_docs`: documents and watches
  - `dur_storage`: one `commit(writes)` interface, four backends
  - `dur_ext`: tools, sections, hooks, wraps, tasks
- **env** (`figs11.py`):
  - `env_arch`: the TypeScript client and the Rust daemon
  - `env_split`: what runs where; results must match `NodeExecutionEnv` remotely
  - `env_ssh`: host-key trust → platform detection → deployment → start
  - `env_frames`: the sync line, then frames; requests and replies
  - `env_session`: lazy start, heartbeats, restart after loss
  - `env_exec`: shell choice, output window, spill files, cancellation
  - `env_files`: ExecutionEnv file methods → the daemon's 17 file ops, handles, limits
  - `env_watch`: `NodeFileWatcher` running next to the files
- **protocol** (`figs12.py`):
  - `proto_arch`: envelope schemas, codec, framing, CBOR; deps and users
  - `proto_pipe`: validate → CBOR → frame → bytes → split → decode → validate
  - `proto_messages`: protocol version 8: 3 client and 5 server messages
  - `proto_targets`: RpcTarget: serverId / sessionId / attachmentId, rejected routes
  - `proto_handshake`: message order on one connection (sequence diagram)
  - `proto_frame`: the u32 length prefix and FrameDecoder states
  - `proto_cbor`: the strict CBOR subset, limits, a hello encoded byte by byte (computed)
  - `proto_chord`: envelope for protocol, call for chord, data for the app
- **client** (`figs13.py`):
  - `cli_arch`: Client, Connection, ByteTransport, `./unix`; deps and coding-agent users
  - `cli_lifecycle`: disconnected → connecting → connected; handshake failures; cleanup
  - `cli_request`: guards, `request-N`, pending map, abort → cancel, settlement
  - `cli_subscribe`: buffered until snapshot, then `start()` (sequence diagram)
  - `cli_attach`: out-of-band attachment, `createClientServiceTransport`, `#targetIsCurrent`
  - `cli_transport`: the ByteTransport contract, the Unix write queue, the radius relay
  - `cli_discover`: `discoverUnixServers`: readdir → filter → ≤16 probes → sorted routes
  - `cli_errors`: five rejections and app-driven recovery
- **server** (`figs14.py`):
  - `srv_arch`: Server, SessionRouter, listeners, `./unix`, `./testing`; users
  - `srv_host`: the ServerHost contract (UML)
  - `srv_conn`: awaitingHello → handshaking → ready → closing → closed
  - `srv_request`: handleRequest checks, routing, subscriptions, toProtocolError, cancel
  - `srv_router`: per-client queue, acquire/open, lease, publishAttachment, admission
  - `srv_release`: six triggers, one `releaseAttachment` path, shutdown
  - `srv_unix`: private bind, hard-link publish, chmod, identity-checked cleanup (bind hash computed)
  - `srv_errors`: the five ServerError subclasses (parsed), the `./testing` kit, test counts

- **telemetry** (`figs15.py`):
  - `tel_arch`: index.ts contract, noop.ts, memory.ts, `./testing`; 4 value exports
  - `tel_model`: spans, attributes, events, status; TelemetrySpan extends TelemetryContext (UML)
  - `tel_lifecycle`: one `startSpan()`: admission, automatic and explicit status, settlement
  - `tel_contract`: the 9 adapter-contract rules and the 9 conformance cases (parsed)
  - `tel_memory`: InMemoryTelemetryContext ids, end sequence, detached snapshots
  - `tel_schema`: serializable schema definitions (UML)
  - `tel_typed`: `createTypedSpanStarter`: compile-time checks, thin runtime wrapper
  - `tel_pi`: pi-ai carries `telemetryContext`; ownership and security rules
- **evals** (`figs16.py`):
  - `ev_arch`: `src/` runner, `evals/`, `docker/`, package.json scripts and devDependencies
  - `ev_suites`: 2 host + 5 docs suites parsed from describeEval / it, judges per suite
  - `ev_pipeline`: the 8 steps of `eval:docs` and the `.eval/` artifacts
  - `ev_plan`: `createTaskPlan` worked example (2 cases × 3 runs → 12 tasks, alternating order)
  - `ev_docker`: the 5 Dockerfile stages, `buildImages()`, the per-task `docker run`
  - `ev_sandbox`: docker run → entrypoint.ts (root) → harness drop to UID 65532; what the model can see
  - `ev_harness`: `runPiCodingAgent` steps, `promptAgent`, the documentation harness, system-prompt sections
  - `ev_report`: outcomes → `resolvePair` → comparison + flags; a report.txt computed with the report.ts rules

Decks: diagrams with height/width ≥ 0.6 (tui_render, ca_session, ca_jsonl, …) use the `side` layout (two points beside the diagram) instead of `wide`, so they render at roughly 0.9× instead of 0.7×.

## Next batches

Done: agent-core, pi-ai (batches 1–2), coding-agent, tui (batches 3–4), mcp, codemode (batch 5), chord, durable, env (batch 6), protocol, client, server (batch 7), telemetry, evals (batch 8).

**Plan complete**: all 14 packages are covered, with 125 diagrams in total. No batches remain; future work is keeping up with new releases.

To promote a package, add `deep_<pkg>.py` (same schema as `deep_agent.py`) and `figsN.py`, then set the status in `pkgmeta.py`.

## Build and verify

```
python3 build.py                          # → /workspace/pi-site (asserts tag, versions, facts, diagram lint)
python3 shoot2.py /workspace/pi-shots/rN  # link check + Chromium matrix + screenshots
python3 preview.py /tmp/dg ac_arch,ai_entry   # iterate on single diagrams
```

The upstream `main` branch was not pulled. It has moved past the tag, and it also removes the `client`, `protocol` and `server` packages.
