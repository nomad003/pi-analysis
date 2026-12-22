# coding-agent

编码智能体 CLI：工具、会话树、压缩、扩展与运行模式（不依赖 durable）。

| | |
| --- | --- |
| 图 | 13 |
| 阅读 | 约 8 分钟 / 21 min |
| 交互版 | [打开](https://pi-analysis-apv.pages.dev/code/v1.10.0/packages/coding-agent/index.html) |
| 长文版 | [打开](https://pi-analysis-apv.pages.dev/blog/coding-agent/) |
| 版本 | Pi v1.10.0 (`23b38e6`) |

| | |
| --- | --- |
| 版本 | 1.10.0 |
| 源文件 | 268 |
| 源码行 | 81,019 |
| 测试文件 | 385 |
| 测试用例 | 3,124 |
| 导出路径 | 2 |

**依赖** [agent-core](https://pi-analysis-apv.pages.dev/blog/agent-core/) [pi-ai](https://pi-analysis-apv.pages.dev/blog/pi-ai/) [codemode](https://pi-analysis-apv.pages.dev/blog/codemode/) [mcp](https://pi-analysis-apv.pages.dev/blog/mcp/) [schema](https://pi-analysis-apv.pages.dev/blog/schema/) [tui](https://pi-analysis-apv.pages.dev/blog/tui/) **被依赖** —

> **这个包是什么** `pi-coding-agent` 是产品本身：`pi` 命令、SDK 与 RPC 服务器都从这里出来。它把 `pi-agent-core` 的通用 `Agent` 装配成一个编码智能体——加上会话树（JSONL）、内置工具、扩展系统、设置与资源加载，以及 interactive / print / json / rpc 四种运行模式。

CLI 产品：依赖 `pi-agent-core`、`pi-ai`、`pi-tui`、`pi-mcp`、`pi-codemode`、`pi-schema`。不依赖 `pi-durable`，也不依赖 `chord`。核心类仍是 `AgentSession`（一次会话）和 `AgentSessionRuntime`（可替换会话的宿主）。会话是只追加的 JSONL 树。

*01 pi-coding-agent*

## 模块结构

> **一句话结论** 四个入口共用一个内核：`cli.ts`（`pi` 命令）与 `rpc-entry.ts` 都进入 `main.ts`；`index.ts` 是 SDK 入口。真正的逻辑在 `core/`，三种 UI 形态在 `modes/`。

![四个入口、core/ 的主要模块（标签为行数）与依赖](images/ca_arch.svg)

四个入口、core/ 的主要模块（标签为行数）与依赖

### 要点

- `core/agent-session.ts` 是 core/ 里最大的文件（interactive 模式的 `interactive-mode.ts` 更大）：它持有 `Agent`、`SessionManager`、`ExtensionRunner` 与模型运行时，并负责重试、压缩和排队消息。
- `rpc-entry.ts` 只做一件事：调用 `main(["--mode", "rpc", …])`，并通过 `./rpc-entry` 导出路径对外提供。
- `src/extensions/` 里是随包附带的内置扩展（MCP、codemode、tool-search 等），走的是和用户扩展相同的 API。

### 工作原理

1. `pi` → `setupCli()` → `main(argv)`：解析参数、决定模式、建会话。
2. SDK 用户直接调用 `createAgentSession()` 或 `createAgentSessionRuntime()`，跳过 CLI。
3. 所有模式拿到的都是同一个 `AgentSessionRuntime`，区别只在输入输出方式。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/coding-agent/src/cli/setup.ts L4](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/cli/setup.ts#L4) | `setupCli()` | bin 入口的准备工作 |
| [packages/coding-agent/src/main.ts L606](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/main.ts#L606) | `main()` | CLI 主流程 |
| [packages/coding-agent/src/rpc-entry.ts L13](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/rpc-entry.ts#L13) | `main(["--mode","rpc"])` | RPC 入口 |
| [packages/coding-agent/src/index.ts L269](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/index.ts#L269) | `export …` | SDK 入口 |
| [packages/coding-agent/src/core/agent-session.ts L432](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session.ts#L432) | `AgentSession` | 一次会话的全部状态 |

*02 pi-coding-agent*

## 公共 API

> **一句话结论** 一个命令（`pi` → `dist/bundle/cli.js`）加 2 个导入路径。SDK 根入口从 41 个模块重新导出 156 个值和 315 个类型；最常用的是 `createAgentSession`、`createAgentSessionRuntime`、`SessionManager`、`SettingsManager`、`createCodingTools` 和扩展类型。

| 导入路径 | 目标 | 说明 |
| --- | --- | --- |
| `@earendil-works/pi-coding-agent` | `./dist/index.js` | SDK：createAgentSession、AgentSessionRuntime、SessionManager、工具、扩展类型、主题与组件 |
| `@earendil-works/pi-coding-agent/rpc-entry` | `./dist/bundle/rpc-entry.js` | 以 RPC 模式启动（等同 pi --mode rpc） |

[package.json · exports L14](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/package.json#L14)

### 常用导出

| 模块 | 常用导出 | 用途 |
| --- | --- | --- |
| [packages/coding-agent/src/core/sdk.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/sdk.ts) | [`createAgentSession`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/sdk.ts#L191) | 一次性建好会话 |
| [packages/coding-agent/src/core/agent-session-runtime.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session-runtime.ts) | [`AgentSessionRuntime`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session-runtime.ts#L74) [`createAgentSessionRuntime`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session-runtime.ts#L461) | 可替换会话的宿主 |
| [packages/coding-agent/src/core/agent-session.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session.ts) | [`AgentSession`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session.ts#L432) | 一次会话 |
| [packages/coding-agent/src/core/session-manager.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/session-manager.ts) | [`SessionManager`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/session-manager.ts#L999) | JSONL 会话树 |
| [packages/coding-agent/src/core/settings-manager.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/settings-manager.ts) | [`SettingsManager`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/settings-manager.ts#L274) | 两层设置 |
| [packages/coding-agent/src/core/resource-loader.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/resource-loader.ts) | [`DefaultResourceLoader`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/resource-loader.ts#L355) | 扩展 · 技能 · 提示 · 主题 |
| [packages/coding-agent/src/core/tools/index.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/tools/index.ts) | [`createCodingTools`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/tools/index.ts#L195) [`createReadOnlyTools`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/tools/index.ts#L204) | 内置工具 |
| [packages/coding-agent/src/modes/interactive/interactive-mode.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/modes/interactive/interactive-mode.ts) | [`InteractiveMode`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/modes/interactive/interactive-mode.ts#L581) | 交互界面 |
| [packages/coding-agent/src/modes/rpc/rpc-client.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/modes/rpc/rpc-client.ts) | [`RpcClient`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/modes/rpc/rpc-client.ts#L56) | RPC 客户端 |

### 根入口 index.ts 的全部导出（按来源模块）

**展开全部 41 个来源模块** 156 values 315 types

| 来源模块 | 值导出 | 类型导出 |
| --- | --- | --- |
| [packages/coding-agent/src/cli/args.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/cli/args.ts) | `parseArgs` | `Args` |
| [packages/coding-agent/src/config.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/config.ts) | `CONFIG_DIR_NAME` `getAgentDir` `getDocsPath` `getExamplesPath` `getPackageDir` `getReadmePath` `VERSION` | — |
| [packages/coding-agent/src/core/agent-session.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session.ts) | `AgentSession` `parseSkillBlock` | `AgentSessionConfig` `AgentSessionEvent` `AgentSessionEventListener` `ModelCycleResult` `ParsedSkillBlock` `PromptOptions` `SessionStats` |
| [packages/coding-agent/src/core/auth-storage.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/auth-storage.ts) | `readStoredCredential` | — |
| [packages/coding-agent/src/core/cache-warmer.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/cache-warmer.ts) | — | `CacheWarmingDecision` `CacheWarmingStatus` |
| [packages/coding-agent/src/core/compaction/index.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/compaction/index.ts) | `calculateContextTokens` `collectEntriesForBranchSummary` `compact` `DEFAULT_COMPACTION_SETTINGS` `estimateTokens` `findCutPoint` `findTurnStartIndex` `generateBranchSummary` `generateSummary` `generateSummaryWithUsage` `getLastAssistantUsage` `prepareBranchEntries` `serializeConversation` `shouldCompact` | `BranchPreparation` `BranchSummaryResult` `CollectEntriesResult` `CompactionResult` `CutPointResult` `FileOperations` `GenerateBranchSummaryOptions` |
| [packages/coding-agent/src/core/event-bus.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/event-bus.ts) | `createEventBus` | `EventBus` `EventBusController` |
| [packages/coding-agent/src/core/extensions/index.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/extensions/index.ts) | `createExtensionRuntime` `defineTool` `discoverAndLoadExtensions` `ExtensionRunner` `isBashToolResult` `isEditToolResult` `isFindToolResult` `isGrepToolResult` `isLsToolResult` `isPowerShellToolResult` `isReadToolResult` `isToolCallEventType` `isWriteToolResult` `wrapRegisteredTool` +1 | `AfterProviderResponseEvent` `AgentActivityOutcome` `AgentBeforeSettleEvent` `AgentBeforeSettleEventResult` `AgentEndEvent` `AgentSettledEvent` `AgentStartEvent` `AgentToolResult` `AgentToolUpdateCallback` `AppKeybinding` +142 |
| [packages/coding-agent/src/core/footer-data-provider.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/footer-data-provider.ts) | — | `ReadonlyFooterDataProvider` |
| [packages/coding-agent/src/core/mcp-servers.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/mcp-servers.ts) | — | `RegisteredMcpServer` |
| [packages/coding-agent/src/core/messages.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/messages.ts) | `convertToLlm` | — |
| [packages/coding-agent/src/core/model-registry.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/model-registry.ts) | `ModelRegistry` | — |
| [packages/coding-agent/src/core/model-resolver.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/model-resolver.ts) | `resolveCliModel` `resolveModelScopeWithDiagnostics` | `ModelScopeDiagnostic` `ResolveCliModelResult` `ResolveModelScopeResult` `ScopedModel` |
| [packages/coding-agent/src/core/model-runtime.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/model-runtime.ts) | `CredentialSynchronizationError` `ModelRuntime` | `CreateModelRuntimeOptions` `CredentialSynchronizationOperation` `ModelRuntimeAuthOverrides` |
| [packages/coding-agent/src/core/package-manager.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/package-manager.ts) | `DefaultPackageManager` | `PackageInstallFailure` `PackageManager` `PathMetadata` `ProgressCallback` `ProgressEvent` `ResolvedPaths` `ResolvedResource` |
| [packages/coding-agent/src/core/resource-loader.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/resource-loader.ts) | `DefaultResourceLoader` `loadProjectContextFiles` | `ResourceCollision` `ResourceDiagnostic` `ResourceLoader` |
| [packages/coding-agent/src/core/sdk.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/sdk.ts) | `AgentSessionRuntime` `createAgentSessionFromServices` `createAgentSessionRuntime` `createAgentSessionServices` `createBashTool` `createEditTool` `createFindTool` `createGrepTool` `createLsTool` `createPowerShellTool` `createReadOnlyTools` `createReadTool` `createWriteTool` | `AgentSessionRuntimeDiagnostic` `AgentSessionServices` `CreateAgentSessionFromServicesOptions` `CreateAgentSessionOptions` `CreateAgentSessionResult` `CreateAgentSessionRuntimeFactory` `CreateAgentSessionRuntimeResult` `CreateAgentSessionServicesOptions` `PromptTemplate` |
| [packages/coding-agent/src/core/session-manager.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/session-manager.ts) | `buildContextEntries` `buildSessionContext` `buildSessionProjection` `CURRENT_SESSION_VERSION` `getLatestCompactionEntry` `migrateSessionEntries` `parseSessionEntries` `SessionManager` `sessionEntryToContextMessages` | `BranchSummaryEntry` `CompactionEntry` `ContextEditableContent` `ContextEditEntry` `CustomEntry` `CustomMessageEntry` `FileEntry` `ModelChangeEntry` `NewSessionOptions` `ProjectedSessionEntry` +10 |
| [packages/coding-agent/src/core/settings-manager.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/settings-manager.ts) | `SettingsManager` | `CacheWarmingMode` `CompactionModelOverride` `CompactionSettings` `DefaultProjectTrust` `FullscreenExitOutput` `ImageSettings` `PackageSource` `QuietStartup` `RetrySettings` `SettingsManagerCreateOptions` +1 |
| [packages/coding-agent/src/core/skills.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/skills.ts) | `formatSkillsForPrompt` `loadSkills` `loadSkillsFromDir` | `LoadSkillsFromDirOptions` `LoadSkillsResult` `Skill` `SkillFrontmatter` |
| [packages/coding-agent/src/core/source-info.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/source-info.ts) | `createSyntheticSourceInfo` | — |
| [packages/coding-agent/src/core/tools/edit-diff.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/tools/edit-diff.ts) | `generateDiffString` `generateUnifiedPatch` | `EditDiffResult` |
| [packages/coding-agent/src/core/tools/index.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/tools/index.ts) | `createBashToolDefinition` `createEditToolDefinition` `createFindToolDefinition` `createGrepToolDefinition` `createLocalBashOperations` `createLocalPowerShellOperations` `createLsToolDefinition` `createPowerShellToolDefinition` `createReadToolDefinition` `createWriteToolDefinition` `DEFAULT_MAX_BYTES` `DEFAULT_MAX_LINES` `formatSize` `truncateHead` +3 | `BashOperations` `BashSpawnContext` `BashSpawnHook` `BashToolDetails` `BashToolInput` `BashToolOptions` `EditOperations` `EditToolDetails` `EditToolInput` `EditToolOptions` +28 |
| [packages/coding-agent/src/core/tools/render-utils.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/tools/render-utils.ts) | `formatReadLineRange` | — |
| [packages/coding-agent/src/core/trust-manager.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/trust-manager.ts) | `hasTrustRequiringProjectResources` `ProjectTrustStore` | `ProjectTrustDecision` `ProjectTrustStoreEntry` `ProjectTrustUpdate` |
| [packages/coding-agent/src/core/virtual-models.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/virtual-models.ts) | `VIRTUAL_MODEL_STATE_ENTRY` | `ModelRoute` `ModelRouteReason` `ModelRouteRequest` `VirtualModelDefinition` `VirtualModelStateData` |
| [packages/coding-agent/src/extensions/codemode/index.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/extensions/codemode/index.ts) | `createCodemodeExtension` | `CodemodeExtensionOptions` |
| [packages/coding-agent/src/extensions/codemode/tool.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/extensions/codemode/tool.ts) | — | `CodemodeStoreEntryData` `CodemodeToolDetails` |
| [packages/coding-agent/src/extensions/mcp/config.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/extensions/mcp/config.ts) | — | `LoadedMcpConfig` `McpExposure` `McpServerConfig` `McpServerEntry` |
| [packages/coding-agent/src/extensions/mcp/index.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/extensions/mcp/index.ts) | `createMcpExtension` | `McpExtensionOptions` `McpTransportFactory` |
| [packages/coding-agent/src/extensions/tool-search/index.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/extensions/tool-search/index.ts) | `createToolSearchExtension` | — |
| [packages/coding-agent/src/main.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/main.ts) | `main` | `MainOptions` |
| [packages/coding-agent/src/modes/index.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/modes/index.ts) | `InteractiveMode` `RpcClient` `runPrintMode` `runRpcMode` | `InteractiveModeOptions` `JsonAgentSessionEvent` `ModelInfo` `PrintModeOptions` `RpcClientOptions` `RpcCommand` `RpcEventListener` `RpcExtensionUIRequest` `RpcExtensionUIResponse` `RpcResponse` +1 |
| [packages/coding-agent/src/modes/interactive/components/index.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/modes/interactive/components/index.ts) | `ArminComponent` `AssistantMessageComponent` `BashExecutionComponent` `BorderedLoader` `BranchSummaryMessageComponent` `CompactionSummaryMessageComponent` `CustomEditor` `CustomMessageComponent` `DynamicBorder` `ExtensionEditorComponent` `ExtensionInputComponent` `ExtensionSelectorComponent` `FooterComponent` `keyHint` +17 | `CustomEditorOptions` `RenderDiffOptions` `SettingsCallbacks` `SettingsConfig` `ToolExecutionOptions` `VisualTruncateResult` |
| [packages/coding-agent/src/modes/interactive/theme/theme.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/modes/interactive/theme/theme.ts) | `getLanguageFromPath` `getMarkdownTheme` `getSelectListTheme` `getSettingsListTheme` `highlightCode` `initTheme` `Theme` | `ThemeAppearance` `ThemeBg` `ThemeColor` `ThemeStyle` `ThemeToken` |
| [packages/coding-agent/src/utils/clipboard.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/utils/clipboard.ts) | `copyToClipboard` | — |
| [packages/coding-agent/src/utils/frontmatter.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/utils/frontmatter.ts) | `parseFrontmatter` `stripFrontmatter` | — |
| [packages/coding-agent/src/utils/image-convert.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/utils/image-convert.ts) | `convertToPng` | — |
| [packages/coding-agent/src/utils/image-resize.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/utils/image-resize.ts) | `formatDimensionNote` `resizeImage` | `ResizedImage` |
| [packages/coding-agent/src/utils/mime.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/utils/mime.ts) | `detectSupportedImageMimeTypeFromFile` | — |
| [packages/coding-agent/src/utils/shell.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/utils/shell.ts) | `getPowerShellConfig` `getShellConfig` `SHELL_COMMAND_ENV_VAR` | `ShellConfig` |

由构建脚本解析 `export { … } from` 语句生成；每个模块最多列出 14 个值、10 个类型。

*03 Run modes*

## CLI 启动流程

> **一句话结论** `main()` 是一条直线：先处理一次性命令，再解析参数、决定模式、跑迁移、读设置、建 `SessionManager`、确认项目信任、创建 runtime，最后把 runtime 交给 RPC、interactive 或 print 模式。

![main() 从参数到运行模式的 14 步](images/ca_startup.svg)

main() 从参数到运行模式的 14 步

### 要点

- `resolveAppMode()` 同时看参数和 stdin/stdout 是否为 TTY：`-p`、或 stdin / stdout 任一不是 TTY 时走 print，`--mode json` / `--mode rpc` 显式指定。
- `runMigrations(cwd)` 在任何会话读写之前执行，迁移旧的认证文件、会话目录、工具目录、按键配置与扩展布局。
- 项目信任（`ProjectTrustStore`）决定是否加载 `<cwd>/.pi/` 下的设置与扩展；它在创建 runtime 之前确定。
- `prepareInitialMessage()` 把命令行里的文字、`@file` 附件和管道输入合成第一条用户消息。

### 工作原理

1. `parseArgs(argv)` → `resolveAppMode(parsed, stdinIsTTY, stdoutIsTTY)`。
2. `createSessionManager()`：按 `--no-session` / `--fork` / `--session` / `--resume` / `--continue` 选择内存会话、分叉、打开指定会话或选择器。
3. `createAgentSessionRuntime()` 构造 services 与第一个 `AgentSession`。
4. 按模式分派：`runRpcMode(runtime)`、`new InteractiveMode(runtime).run()` 或 `runPrintMode(runtime, …)`。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/coding-agent/src/cli/args.ts L114](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/cli/args.ts#L114) | `parseArgs()` | 参数解析 |
| [packages/coding-agent/src/main.ts L110](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/main.ts#L110) | `resolveAppMode()` | 选择运行模式 |
| [packages/coding-agent/src/main.ts L253](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/main.ts#L253) | `prepareInitialMessage()` | 第一条消息 |
| [packages/coding-agent/src/main.ts L400](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/main.ts#L400) | `createSessionManager()` | 打开 / 新建会话 |
| [packages/coding-agent/src/migrations.ts L305](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/migrations.ts#L305) | `runMigrations()` | 布局迁移 |
| [packages/coding-agent/src/core/trust-manager.ts L217](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/trust-manager.ts#L217) | `ProjectTrustStore` | 项目信任 |

*04 Run modes*

## 运行模式

> **一句话结论** `resolveAppMode()` 根据参数和 TTY 选出四种模式之一；它们都驱动同一个 `AgentSessionRuntime`。

本节沿用第一版的图（原位于总览页），已按 v1.10.0 重新核对。

![resolveAppMode() 的分派](images/modes.svg)

resolveAppMode() 的分派

### 要点

- `--mode rpc` → rpc；`--mode json` → json；`-p` 或 stdin / stdout 非 TTY → print；否则 interactive。
- RPC 模式读取 JSONL 命令（共 33 种：`prompt`、`steer`、`follow_up`、`abort`、`compact`、`set_model`、`fork`、`get_tree`、`bash` …），回写响应与事件。
- RPC 通过 `extension_ui_request` 把扩展的 UI 请求代理给宿主。

### 工作原理

1. 非 interactive 模式会先接管 stdout，避免日志污染协议输出。
2. 每种模式都调用 `session.bindExtensions()`，传入各自的 `mode` 和 UI 上下文。
3. interactive 模式通过 `createInteractiveTui()` 选择 `TuiMainScreen`（regular）或 `TuiAltScreen`（fullscreen）。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/coding-agent/src/main.ts L110](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/main.ts#L110) | `resolveAppMode()` | 模式选择 |
| [packages/coding-agent/src/modes/rpc/rpc-types.ts L20](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/modes/rpc/rpc-types.ts#L20) | `RpcCommand` | RPC 命令联合类型 |
| [packages/coding-agent/src/modes/rpc/rpc-mode.ts L55](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/modes/rpc/rpc-mode.ts#L55) | `runRpcMode()` | JSONL 服务循环 |
| [packages/coding-agent/src/modes/print-mode.ts L34](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/modes/print-mode.ts#L34) | `runPrintMode()` | 一次性输出 |
| [packages/coding-agent/src/modes/interactive/interactive-mode.ts L581](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/modes/interactive/interactive-mode.ts#L581) | `InteractiveMode` | 终端交互界面 |

*05 pi-coding-agent*

## AgentSession 如何装配 Agent

> **一句话结论** `AgentSession` 不改写 `Agent` 的循环，而是把每个钩子接到编码场景的实现上：`streamFn` 走 `ModelRuntime`，`transformContext` 交给扩展的 `context` 事件，`beforeToolCall` / `afterToolCall` 交给 `tool_call` / `tool_result` 事件，`subscribe()` 把每条消息写进会话文件。

![AgentSession 为 Agent 的每个钩子安装的实现，以及运行后的外层循环](images/ca_session.svg)

AgentSession 为 Agent 的每个钩子安装的实现，以及运行后的外层循环

### 要点

- 事件先交给扩展、再交给 UI 监听器（`_handleAgentEvent`），所以扩展总能先看到并改写。
- 一次运行结束后由 `_handlePostAgentRun()` 决定是否再跑一次：可重试错误 → 退避重试；超出上下文或超过阈值 → 压缩；还有排队消息 → `continue()`。
- 扩展的 `tool_call` 处理器出错时，工具调用会被阻止，而不是放行。
- `turn_end` 是边界点：扩展可以在两轮之间往会话里追加条目。

### 工作原理

1. `createAgentSession()`（sdk.ts）构造 `new Agent({ streamFn, convertToLlm, … })`，再把它交给 `new AgentSession(…)`。
2. `AgentSession` 构造时安装其余钩子并 `agent.subscribe()`。
3. `prompt(text)`：运行中按 `streamingBehavior` 转成 `steer()` / `followUp()`，空闲时开始新一轮。
4. 运行结束 → `_handlePostAgentRun()` → 必要时再次 `continue()`，直到 `agent_settled`。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/coding-agent/src/core/sdk.ts L191](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/sdk.ts#L191) | `createAgentSession()` | 构造 Agent 与 AgentSession |
| [packages/coding-agent/src/core/agent-session.ts L432](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session.ts#L432) | `AgentSession` | 钩子与状态 |
| [packages/coding-agent/src/core/agent-session.ts L2224](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session.ts#L2224) | `prompt()` | 入口 |
| [packages/coding-agent/src/core/agent-session.ts L2110](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session.ts#L2110) | `_handlePostAgentRun()` | 重试 · 压缩 · 排队 |
| [packages/coding-agent/src/core/agent-session.ts L3193](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session.ts#L3193) | `_checkCompaction()` | 自动压缩判断 |
| [packages/coding-agent/src/core/agent-session.ts L1480](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session.ts#L1480) | `subscribe()` | UI 监听 |

*06 pi-coding-agent*

## AgentSessionRuntime：替换会话

> **一句话结论** `/new`、`/resume`、`/fork`、导入都不是在原会话上“改”，而是整个换掉：先问扩展是否取消，再关闭旧 `AgentSession`，用新的 `SessionManager` 和新的 services 建一个新 `AgentSession`，最后让 UI 和扩展重新绑定。

![替换会话的 6 步与取消分支](images/ca_runtime.svg)

替换会话的 6 步与取消分支

### 要点

- `session_before_switch` / `session_before_fork` 返回 `{ cancel: true }` 时，整个替换中止，方法返回 `{ cancelled: true }`。
- 旧会话按 abort → `session_shutdown` → `dispose()` 的顺序关闭；扩展的 TUI 组件被同步卸下。
- 扩展中捕获的旧 `ctx` 在替换后失效；需要在替换后继续工作的扩展应使用 `withSession` 回调里的新 `ctx`。

### 工作原理

1. `switchSession()` / `newSession()` / `fork()` 先触发对应的 `session_before_*` 事件。
2. 打开或新建 `SessionManager`（fork 时 `newSession({ parentSession })` 记录来源）。
3. `createAgentSessionServices()` + `createAgentSessionFromServices()` 建新会话。
4. 替换 runtime 内的 session / services / diagnostics，再 `rebindSession()`。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/coding-agent/src/core/agent-session-runtime.ts L74](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session-runtime.ts#L74) | `AgentSessionRuntime` | 可替换会话的宿主 |
| [packages/coding-agent/src/core/agent-session-runtime.ts L215](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session-runtime.ts#L215) | `switchSession()` | 切换 / 恢复 |
| [packages/coding-agent/src/core/agent-session-runtime.ts L285](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session-runtime.ts#L285) | `fork()` | 分叉 |
| [packages/coding-agent/src/core/agent-session-runtime.ts L461](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session-runtime.ts#L461) | `createAgentSessionRuntime()` | 首次创建 |
| [packages/coding-agent/src/core/agent-session-services.ts L135](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session-services.ts#L135) | `createAgentSessionServices()` | 模型运行时 · 设置 · 资源 |

*07 pi-coding-agent*

## 内置工具

> **一句话结论** 8 个内置工具（read、bash、powershell、edit、write、grep、find、ls），默认启用 read / bash / edit / write。所有输出都经过统一截断（2000 行或 50KB），文件与进程操作通过可替换的 `*Operations` 接口完成。

![8 个内置工具、截断上限与可替换的 Operations](images/ca_tools.svg)

8 个内置工具、截断上限与可替换的 Operations

### 要点

- `read` 从头截断（`truncateHead`），`bash` 从尾截断（`truncateTail`）——命令最后的输出通常最重要。
- `*Operations` 接口让 SDK 宿主把文件系统和 shell 换成远程、容器或测试实现，而不改工具逻辑。
- 扩展用 `pi.registerTool()` 注册的工具与内置工具并列，可通过 `setActiveTools()` 开关。

### 工作原理

1. `createAllTools(cwd, options)` 返回 `Record<ToolName, Tool>`；`createCodingTools()` / `createReadOnlyTools()` 是常用子集。
2. 工具执行结果 → 截断 → 必要时写临时文件并在结果里给出路径。
3. `afterToolCall` 再把结果交给扩展的 `tool_result` 事件。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/coding-agent/src/core/tools/index.ts L95](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/tools/index.ts#L95) | `ToolName` | 8 个工具名 |
| [packages/coding-agent/src/core/tools/index.ts L213](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/tools/index.ts#L213) | `createAllTools()` | 工具工厂 |
| [packages/coding-agent/src/core/tools/truncate.ts L11](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/tools/truncate.ts#L11) | `DEFAULT_MAX_LINES` | 2000 行 / 50KB |
| [packages/coding-agent/src/core/tools/truncate.ts L172](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/tools/truncate.ts#L172) | `truncateTail()` | bash 的尾部截断 |
| [packages/coding-agent/src/core/tools/edit.ts L40](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/tools/edit.ts#L40) | `edit` | 精确替换 |

*08 pi-coding-agent*

## 会话文件：JSONL 格式

> **一句话结论** 每个会话是一个追加写入的 JSONL 文件：第 1 行是会话头（`version: 3`），之后每行一个条目，共 11 种条目类型。条目用 `id` / `parentId` 组成树，分支、标签和压缩摘要都只是新的条目。

![会话文件的位置、内容、条目类型与读写路径](images/ca_jsonl.svg)

会话文件的位置、内容、条目类型与读写路径

### 要点

- 文件按 cwd 分目录存放在 `~/.pi/agent/sessions/` 下，文件名带时间戳与 UUIDv7。
- 写入是惰性的：出现第一条 user 或 assistant 消息之前不落盘，首次写入用 `wx` 标志，避免并发覆盖。
- 读取时按版本迁移（v1 → v2 → v3），必要时整文件重写，然后从叶子沿 `parentId` 回溯得到当前上下文。

### 工作原理

1. `SessionManager.create()` / `open()` → `loadEntriesFromFile()`。
2. `migrateSessionEntries()` 原地升级到 `CURRENT_SESSION_VERSION`。
3. `buildSessionContext()` 处理压缩条目与分支摘要，产出发给模型的消息列表。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/coding-agent/src/core/session-manager.ts L41](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/session-manager.ts#L41) | `CURRENT_SESSION_VERSION` | = 3 |
| [packages/coding-agent/src/core/session-manager.ts L183](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/session-manager.ts#L183) | `SessionEntry` | 11 种条目 |
| [packages/coding-agent/src/core/session-manager.ts L350](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/session-manager.ts#L350) | `migrateSessionEntries()` | 版本迁移 |
| [packages/coding-agent/src/core/session-manager.ts L579](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/session-manager.ts#L579) | `buildSessionContext()` | 树 → 上下文 |
| [packages/coding-agent/src/core/session-manager.ts L999](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/session-manager.ts#L999) | `SessionManager` | 读写与分支 |

*09 pi-coding-agent*

## 会话持久化与分支

> **一句话结论** 会话是只追加的 JSONL 文件；每个条目带 `id` 与 `parentId`，所以一个文件就是一棵树，`leafId` 指向当前位置。

本节沿用第一版的图（原位于总览页），已按 v1.10.0 重新核对。

![一个会话文件中的条目树（示例）](images/session.svg)

一个会话文件中的条目树（示例）

### 要点

- 第 1 行是 `session` 头（`version` 3、`id`、`cwd`、可选 `parentSession`）。
- 11 种条目：message、thinking_level_change、model_change、usage、compaction、branch_summary、custom、custom_message、label、session_info、context_edit。
- 分支不会改写历史：把 leaf 移回旧条目，下一次追加自然形成兄弟分支。
- `context_edit` 只追加，能把某个旧条目从模型上下文中删除（`replacement: null`）或替换其内容。

### 工作原理

1. `branchWithSummary()` 把 leaf 移到分支点，并追加一个 `branch_summary`（`fromId` 指向被放弃的 leaf），记录那条路径做过什么。
2. `buildSessionContext()` 从 leaf 走到根，应用最新的 compaction 与 context_edit，再转换为 LLM 消息。
3. 文件位于 `~/.pi/agent/sessions/<cwd>/`，`custom` 条目供扩展保存状态但不进入上下文，`custom_message` 则会进入。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/coding-agent/src/core/session-manager.ts L43](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/session-manager.ts#L43) | `SessionHeader` | 文件头 |
| [packages/coding-agent/src/core/session-manager.ts L183](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/session-manager.ts#L183) | `SessionEntry` | 条目联合类型 |
| [packages/coding-agent/src/core/session-manager.ts L1639](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/session-manager.ts#L1639) | `branchWithSummary()` | 带摘要的分支 |
| [packages/coding-agent/src/core/session-manager.ts L175](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/session-manager.ts#L175) | `ContextEditEntry` | 追加式上下文编辑 |

*10 pi-coding-agent*

## 上下文压缩

> **一句话结论** 三种触发（manual / threshold / overflow）走同一条路径：保留最近的尾部，用 LLM 总结更早的部分，存为一个 `compaction` 条目。

本节沿用第一版的图（原位于总览页），已按 v1.10.0 重新核对。

![三种触发方式共享的压缩路径](images/compaction.svg)

三种触发方式共享的压缩路径

### 要点

- **threshold**：`contextTokens > contextWindow − reserveTokens`（默认 `reserveTokens` = 16384）。
- **overflow**：provider 返回上下文溢出错误或可恢复的 `length` 截断；删除失败消息、压缩，并只重试一次。
- `findCutPoint()` 保留约 `keepRecentTokens`（默认 20000）的最近内容，并让切点落在轮次边界上。
- 扩展可在 `session_before_compact` 中取消压缩，或直接提供自己的压缩结果。

### 工作原理

1. 自动检查发生在三处：`agent_end` 之后、提交新提示之前，以及 `prepareNextTurn` 中（同一次运行的轮次之间）。
2. token 数优先取最后一条 assistant 的 usage；出错或 usage 为 0 时按 chars/4 估算。
3. `appendCompaction(summary, firstKeptEntryId, tokensBefore, …)` 之后，上下文重建为“摘要 + 保留的消息”。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/coding-agent/src/core/compaction/compaction.ts L267](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/compaction/compaction.ts#L267) | `shouldCompact()` | 阈值判断 |
| [packages/coding-agent/src/core/compaction/compaction.ts L448](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/compaction/compaction.ts#L448) | `findCutPoint()` | 选择保留的尾部 |
| [packages/coding-agent/src/core/agent-session.ts L3193](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session.ts#L3193) | `_checkCompaction()` | 三种自动情形 |
| [packages/coding-agent/src/core/agent-session.ts L3339](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session.ts#L3339) | `_runAutoCompaction()` | 扩展钩子与追加 |
| [packages/coding-agent/src/core/compaction/compaction.ts L126](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/compaction/compaction.ts#L126) | `DEFAULT_COMPACTION_SETTINGS` | 默认 token 参数 |

*11 Extensions*

## 扩展 API：能力面与事件

> **一句话结论** 扩展是一个默认导出函数 `(pi) => { … }`。`pi` 上有 35 个方法（注册工具 / 命令 / 快捷键 / provider / 渲染器，行动，读取），`pi.on()` 可以订阅 41 种事件，其中 18 种的处理器可以返回结果来改写或拦截。

![pi 对象的方法分组、41 种事件与 ctx](images/ca_extapi.svg)

pi 对象的方法分组、41 种事件与 ctx

### 要点

- 每个处理器的第二个参数是 `ctx`：`ExtensionContext` 有 18 个成员（cwd、模型、会话、`ui` …），命令处理器拿到的 `ExtensionCommandContext` 还能新建 / 分叉 / 切换会话。
- `ctx.ui` 有 28 个成员：对话框、通知、状态栏、widget、自定义组件；在 RPC 模式下它们变成 `extension_ui_request`。
- 可拦截事件的典型用法：`input` 改写或接管输入，`tool_call` 阻止工具，`context` 替换本次上下文，`session_before_*` 取消会话操作。

### 工作原理

1. 加载器用 jiti 导入扩展文件，调用工厂函数，把注册内容收集到 `ExtensionRunner`。
2. `AgentSession` 在各个时机调用 `runner.emit*()`；有结果的事件按扩展顺序依次处理。
3. `/reload` 重新执行整个加载过程；旧的 `pi` 与 `ctx` 随之失效。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/coding-agent/src/core/extensions/types.ts L1666](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/extensions/types.ts#L1666) | `ExtensionAPI` | pi 对象 |
| [packages/coding-agent/src/core/extensions/types.ts L356](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/extensions/types.ts#L356) | `ExtensionContext` | 处理器的 ctx |
| [packages/coding-agent/src/core/extensions/types.ts L174](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/extensions/types.ts#L174) | `ExtensionUIContext` | ctx.ui |
| [packages/coding-agent/src/core/extensions/types.ts L623](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/extensions/types.ts#L623) | `ToolDefinition` | registerTool 的参数 |
| [packages/coding-agent/src/core/extensions/runner.ts L365](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/extensions/runner.ts#L365) | `ExtensionRunner` | 事件分发 |
| [packages/coding-agent/src/core/extensions/loader.ts L778](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/extensions/loader.ts#L778) | `loadExtensions()` | 加载 |

*12 Extensions*

## 扩展生命周期

> **一句话结论** 扩展是用 jiti 加载的 TypeScript 模块：工厂函数拿到 `ExtensionAPI` 注册能力，`ExtensionRunner` 在 41 个事件上分发。

本节沿用第一版的图（原位于总览页），已按 v1.10.0 重新核对。

![从发现、加载到事件分发](images/extensions.svg)

从发现、加载到事件分发

### 要点

- 发现来源：全局 `~/.pi/agent/extensions`、项目 `.pi/extensions`、settings 中的 packages，以及命令行 `-e`。
- `register*` 家族：Tool、Command、Shortcut、Flag、Provider、McpServer、MessageRenderer、EntryRenderer、ToolRenderer、VirtualModel 等。
- 可改写数据的事件：`input`、`context`、`before_provider_request`、`tool_call`（可阻止）、`tool_result`、`session_before_compact`（可取消）。

### 工作原理

1. `createAgentSessionServices()` 创建 `DefaultResourceLoader`，`reload()` 解析路径并调用 `loadExtensionsCached()`。
2. 加载期间 `ExtensionRuntime` 的动作方法是会抛错的占位，`registerProvider` 则先排队；`AgentSession` 创建 `ExtensionRunner` 并 `bindCore()` 后换成真实动作。
3. 模式调用 `session.bindExtensions({ uiContext, mode })` 绑定 UI，随后发出 `session_start` 与 `resources_discover`。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/coding-agent/src/core/extensions/loader.ts L888](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/extensions/loader.ts#L888) | `discoverAndLoadExtensions()` | 目录发现 |
| [packages/coding-agent/src/core/resource-loader.ts L749](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/resource-loader.ts#L749) | `loadCurrentExtensionSet()` | 实际加载路径 |
| [packages/coding-agent/src/core/extensions/types.ts L1666](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/extensions/types.ts#L1666) | `ExtensionAPI` | 扩展可用的全部 API |
| [packages/coding-agent/src/core/extensions/runner.ts L422](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/extensions/runner.ts#L422) | `bindCore()` | 接入会话动作 |
| [packages/coding-agent/src/core/agent-session.ts L3500](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session.ts#L3500) | `bindExtensions()` | UI 绑定与 session_start |

*13 Run modes*

## RPC 协议

> **一句话结论** `pi --mode rpc` 把智能体变成一个子进程服务：stdin 每行一个 JSON 命令（33 种，分 11 组），stdout 每行一个 JSON——命令响应、会话事件流、扩展 UI 请求混在同一条流里，靠 `type` 字段区分。

![stdin / stdout 上的五种消息与全部 RPC 命令](images/ca_rpc.svg)

stdin / stdout 上的五种消息与全部 RPC 命令

### 要点

- `prompt` 不等运行结束：预检通过就回响应（带 `disposition`），之后的一切以事件到达。
- 需要回答的扩展 UI（select / confirm / input / editor）发出 `extension_ui_request`，宿主用同一个 `id` 回 `extension_ui_response`；通知类请求不需要回答。
- JSONL 读取器只按 `\n` 切分：JSON 字符串里合法的 U+2028 / U+2029 不会把一行切断（Node 的 readline 会）。
- TypeScript 宿主可以直接用 `RpcClient`，它负责启动子进程、配对请求与响应。

### 工作原理

1. `runRpcMode(runtime)` 接管 stdout，订阅会话事件并逐条输出 `toJsonEvent(event)`。
2. `attachJsonlLineReader(stdin)` 逐行解析命令，`handleCommand()` 按 `type` 分派。
3. 响应形如 `{ type: "response", id, command, success, data | error }`。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/coding-agent/src/modes/rpc/rpc-types.ts L20](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/modes/rpc/rpc-types.ts#L20) | `RpcCommand` | 33 种命令 |
| [packages/coding-agent/src/modes/rpc/rpc-types.ts L116](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/modes/rpc/rpc-types.ts#L116) | `RpcResponse` | 响应 |
| [packages/coding-agent/src/modes/rpc/rpc-mode.ts L55](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/modes/rpc/rpc-mode.ts#L55) | `runRpcMode()` | 服务循环 |
| [packages/coding-agent/src/modes/rpc/jsonl.ts L21](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/modes/rpc/jsonl.ts#L21) | `attachJsonlLineReader()` | 按 \n 切行 |
| [packages/coding-agent/src/modes/rpc/rpc-client.ts L56](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/modes/rpc/rpc-client.ts#L56) | `RpcClient` | TS 客户端 |

*14 pi-coding-agent*

## 设置、资源与 system prompt

> **一句话结论** 配置分全局（`~/.pi/agent/`）和项目（`<cwd>/.pi/`）两层，项目层只在项目受信任时生效。`DefaultResourceLoader.reload()` 依次确定信任、重读设置、解析 pi 包、加载扩展与其余资源；system prompt 由一组有序、可单独替换的分段组成。

![设置合并、资源加载流程与 system prompt 分段](images/ca_config.svg)

设置合并、资源加载流程与 system prompt 分段

### 要点

- `deepMergeSettings(global, project)`：项目值覆盖全局值，嵌套对象逐键合并。
- pi 包可以来自 `npm:`、`git:` 或本地路径，一个包里可以同时带扩展、技能、提示模板和主题。
- `SYSTEM.md` 整段替换默认开头，并去掉 tools / rules / docs 分段；`APPEND_SYSTEM.md` 只追加 `<addendum>`。两者都是项目优先于全局。
- 上下文文件（AGENTS.md、CLAUDE.md …）从全局目录和 cwd 的每一级祖先目录收集，放进 `<project_context>`。

### 工作原理

1. `createAgentSessionServices()` 创建 `SettingsManager`、`ModelRuntime` 与 `DefaultResourceLoader`，并调用 `reload()`。
2. `reload()`：`resolveProjectTrust` → `settingsManager.reload()` → `packageManager.resolve()` → CLI 路径 → `loadFinalExtensionSet()` → 技能 / 提示 / 主题。
3. `buildSystemPromptSections()` 组装 preamble、tools、rules、docs、addendum、project_context、skills、cwd 与扩展追加的分段。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/coding-agent/src/core/settings-manager.ts L145](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/settings-manager.ts#L145) | `deepMergeSettings()` | 两层合并 |
| [packages/coding-agent/src/core/settings-manager.ts L274](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/settings-manager.ts#L274) | `SettingsManager` | 设置读写 |
| [packages/coding-agent/src/core/resource-loader.ts L555](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/resource-loader.ts#L555) | `reload()` | 资源加载流程 |
| [packages/coding-agent/src/core/resource-loader.ts L1260](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/resource-loader.ts#L1260) | `SYSTEM.md` | 项目优先 |
| [packages/coding-agent/src/core/system-prompt.ts L146](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/system-prompt.ts#L146) | `buildSystemPromptSections()` | 分段组装 |

*15 pi-coding-agent*

## 扩展点

**`pi.registerTool()`** 增加模型可调用的工具，与内置工具并列。

**`pi.on(event, handler)`** 41 种事件，18 种可返回结果来改写或拦截。

**`pi.registerCommand() · registerShortcut()`** 斜杠命令与快捷键。

**`pi.registerProvider() · registerVirtualModel()`** 接入新的模型 provider 或虚拟模型路由。

**`ctx.ui.custom() · setWidget()`** 在 TUI 中放入自定义组件。

**`*Operations`** SDK 宿主替换文件系统与 shell 的实现。

**`SYSTEM.md · APPEND_SYSTEM.md · AGENTS.md`** 不写代码也能改 system prompt。

**`--mode rpc`** 作为子进程嵌入任何语言的宿主：33 种 JSONL 命令。

*16 pi-coding-agent*

## 测试

> **一句话结论** 测试最多的是会话与交互：AgentSession（重试、压缩、排队）、SessionManager 的树与迁移、扩展事件、RPC 协议与各个工具都有独立测试文件。

| 测试文件 | 用例 |
| --- | --- |
| [packages/coding-agent/test/package-manager.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/test/package-manager.test.ts) | 146 |
| [packages/coding-agent/test/tools.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/test/tools.test.ts) | 113 |
| [packages/coding-agent/test/prompt-templates.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/test/prompt-templates.test.ts) | 96 |
| [packages/coding-agent/test/args.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/test/args.test.ts) | 90 |
| [packages/coding-agent/test/model-registry.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/test/model-registry.test.ts) | 89 |
| [packages/coding-agent/test/resource-loader.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/test/resource-loader.test.ts) | 60 |
| [packages/coding-agent/test/settings-manager.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/test/settings-manager.test.ts) | 56 |
| [packages/coding-agent/test/suite/agent-session-mcp.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/test/suite/agent-session-mcp.test.ts) | 56 |
| [packages/coding-agent/test/extensions-runner.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/test/extensions-runner.test.ts) | 51 |
| [packages/coding-agent/test/package-command-paths.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/test/package-command-paths.test.ts) | 43 |
| [packages/coding-agent/test/interactive-mode-status.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/test/interactive-mode-status.test.ts) | 41 |
| [packages/coding-agent/test/plan-mode-utils.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/test/plan-mode-utils.test.ts) | 39 |
| [packages/coding-agent/test/session-manager/file-operations.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/test/session-manager/file-operations.test.ts) | 37 |
| [packages/coding-agent/test/mcp-extension.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/test/mcp-extension.test.ts) | 33 |
| [packages/coding-agent/test/extensions-discovery.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/test/extensions-discovery.test.ts) | 32 |
| [packages/coding-agent/test/session-manager/tree-traversal.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/test/session-manager/tree-traversal.test.ts) | 31 |
| [packages/coding-agent/test/auth-storage.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/test/auth-storage.test.ts) | 30 |
| [packages/coding-agent/test/suite/agent-session-codemode.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/test/suite/agent-session-codemode.test.ts) | 30 |
| [packages/coding-agent/test/compaction.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/test/compaction.test.ts) | 29 |
| [packages/coding-agent/test/model-resolver.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/test/model-resolver.test.ts) | 29 |

另有 365 个测试文件未列出（共 385 个，3124 个用例）。

用例数 = 源码中 `it(` / `test(` 的出现次数（静态统计，不运行测试）。

*17 pi-coding-agent*

## 交叉链接

### [agent-core](https://pi-analysis-apv.pages.dev/blog/agent-core/)

AgentSession 装配的 Agent 与循环

已完成

### [pi-ai](https://pi-analysis-apv.pages.dev/blog/pi-ai/)

ModelRuntime 背后的模型与流

已完成

### [tui](https://pi-analysis-apv.pages.dev/blog/tui/)

interactive 模式用的终端 UI 库

已完成

## 延伸

- [▶ 本包演示（10 页）](https://pi-analysis-apv.pages.dev/code/v1.10.0/packages/coding-agent/slides.html)
- [GitHub · packages/coding-agent · v1.10.0](https://github.com/earendil-works/pi/tree/v1.10.0/packages/coding-agent)

---

# English

Coding agent CLI with read, bash, edit, write tools and session management.

*13 diagrams · 21 min · [Interactive](https://pi-analysis-apv.pages.dev/code/v1.10.0/packages/coding-agent/index.html) · [Blog](https://pi-analysis-apv.pages.dev/blog/coding-agent/)*

| | |
| --- | --- |
| version | 1.10.0 |
| src files | 268 |
| src LOC | 81,019 |
| test files | 385 |
| test cases | 3,124 |
| export paths | 2 |

**Depends on** [agent-core](https://pi-analysis-apv.pages.dev/blog/agent-core/) [pi-ai](https://pi-analysis-apv.pages.dev/blog/pi-ai/) [codemode](https://pi-analysis-apv.pages.dev/blog/codemode/) [mcp](https://pi-analysis-apv.pages.dev/blog/mcp/) [schema](https://pi-analysis-apv.pages.dev/blog/schema/) [tui](https://pi-analysis-apv.pages.dev/blog/tui/) **Used by** —

> **What this package is** `pi-coding-agent` is the product: the `pi` command, the SDK and the RPC server all come from here. It turns the generic `Agent` from `pi-agent-core` into a coding agent — adding the session tree (JSONL), built-in tools, the extension system, settings and resource loading, and four run modes: interactive, print, json and rpc.

The CLI product: it depends on `pi-agent-core`, `pi-ai`, `pi-tui`, `pi-mcp`, `pi-codemode` and `pi-schema`. It does not depend on `pi-durable` or `chord`. The central classes are still `AgentSession` (one session) and `AgentSessionRuntime` (the host that can swap sessions). A session is an append-only JSONL tree.

*01 pi-coding-agent*

## Module structure

> **Takeaway** Four entry points share one core: `cli.ts` (the `pi` command) and `rpc-entry.ts` both enter `main.ts`; `index.ts` is the SDK entry. The real logic lives in `core/`; the three UI shapes live in `modes/`.

![Four entry points, the main core/ modules (tags = lines) and dependencies](images/ca_arch.svg)

Four entry points, the main core/ modules (tags = lines) and dependencies

### Key points

- `core/agent-session.ts` is the largest file in core/ (only interactive mode's `interactive-mode.ts` is bigger): it owns the `Agent`, the `SessionManager`, the `ExtensionRunner` and the model runtime, and handles retry, compaction and queued messages.
- `rpc-entry.ts` does one thing: call `main(["--mode", "rpc", …])`; it is published as the `./rpc-entry` export path.
- `src/extensions/` holds the bundled built-in extensions (MCP, codemode, tool-search …); they use the same API as user extensions.

### How it works

1. `pi` → `setupCli()` → `main(argv)`: parse args, pick a mode, build the session.
2. SDK users call `createAgentSession()` or `createAgentSessionRuntime()` directly and skip the CLI.
3. Every mode receives the same `AgentSessionRuntime`; they differ only in how input and output flow.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/coding-agent/src/cli/setup.ts L4](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/cli/setup.ts#L4) | `setupCli()` | bin-entry setup |
| [packages/coding-agent/src/main.ts L606](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/main.ts#L606) | `main()` | the CLI main flow |
| [packages/coding-agent/src/rpc-entry.ts L13](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/rpc-entry.ts#L13) | `main(["--mode","rpc"])` | RPC entry |
| [packages/coding-agent/src/index.ts L269](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/index.ts#L269) | `export …` | SDK entry |
| [packages/coding-agent/src/core/agent-session.ts L432](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session.ts#L432) | `AgentSession` | all state of one session |

*02 pi-coding-agent*

## Public API

> **Takeaway** One command (`pi` → `dist/bundle/cli.js`) plus 2 import paths. The SDK root re-exports 156 values and 315 types from 41 modules; the most used are `createAgentSession`, `createAgentSessionRuntime`, `SessionManager`, `SettingsManager`, `createCodingTools` and the extension types.

| Import path | Target | Notes |
| --- | --- | --- |
| `@earendil-works/pi-coding-agent` | `./dist/index.js` | SDK: createAgentSession, AgentSessionRuntime, SessionManager, tools, extension types, theme and components |
| `@earendil-works/pi-coding-agent/rpc-entry` | `./dist/bundle/rpc-entry.js` | start in RPC mode (same as pi --mode rpc) |

[package.json · exports L14](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/package.json#L14)

### Key exports

| Module | Key exports | Use |
| --- | --- | --- |
| [packages/coding-agent/src/core/sdk.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/sdk.ts) | [`createAgentSession`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/sdk.ts#L191) | build a session in one call |
| [packages/coding-agent/src/core/agent-session-runtime.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session-runtime.ts) | [`AgentSessionRuntime`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session-runtime.ts#L74) [`createAgentSessionRuntime`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session-runtime.ts#L461) | the host that swaps sessions |
| [packages/coding-agent/src/core/agent-session.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session.ts) | [`AgentSession`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session.ts#L432) | one session |
| [packages/coding-agent/src/core/session-manager.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/session-manager.ts) | [`SessionManager`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/session-manager.ts#L999) | the JSONL session tree |
| [packages/coding-agent/src/core/settings-manager.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/settings-manager.ts) | [`SettingsManager`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/settings-manager.ts#L274) | two-layer settings |
| [packages/coding-agent/src/core/resource-loader.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/resource-loader.ts) | [`DefaultResourceLoader`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/resource-loader.ts#L355) | extensions · skills · prompts · themes |
| [packages/coding-agent/src/core/tools/index.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/tools/index.ts) | [`createCodingTools`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/tools/index.ts#L195) [`createReadOnlyTools`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/tools/index.ts#L204) | built-in tools |
| [packages/coding-agent/src/modes/interactive/interactive-mode.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/modes/interactive/interactive-mode.ts) | [`InteractiveMode`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/modes/interactive/interactive-mode.ts#L581) | the interactive UI |
| [packages/coding-agent/src/modes/rpc/rpc-client.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/modes/rpc/rpc-client.ts) | [`RpcClient`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/modes/rpc/rpc-client.ts#L56) | RPC client |

### Every root index.ts export, by source module

**Show all 41 source modules** 156 values 315 types

| Source module | Value exports | Type exports |
| --- | --- | --- |
| [packages/coding-agent/src/cli/args.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/cli/args.ts) | `parseArgs` | `Args` |
| [packages/coding-agent/src/config.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/config.ts) | `CONFIG_DIR_NAME` `getAgentDir` `getDocsPath` `getExamplesPath` `getPackageDir` `getReadmePath` `VERSION` | — |
| [packages/coding-agent/src/core/agent-session.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session.ts) | `AgentSession` `parseSkillBlock` | `AgentSessionConfig` `AgentSessionEvent` `AgentSessionEventListener` `ModelCycleResult` `ParsedSkillBlock` `PromptOptions` `SessionStats` |
| [packages/coding-agent/src/core/auth-storage.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/auth-storage.ts) | `readStoredCredential` | — |
| [packages/coding-agent/src/core/cache-warmer.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/cache-warmer.ts) | — | `CacheWarmingDecision` `CacheWarmingStatus` |
| [packages/coding-agent/src/core/compaction/index.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/compaction/index.ts) | `calculateContextTokens` `collectEntriesForBranchSummary` `compact` `DEFAULT_COMPACTION_SETTINGS` `estimateTokens` `findCutPoint` `findTurnStartIndex` `generateBranchSummary` `generateSummary` `generateSummaryWithUsage` `getLastAssistantUsage` `prepareBranchEntries` `serializeConversation` `shouldCompact` | `BranchPreparation` `BranchSummaryResult` `CollectEntriesResult` `CompactionResult` `CutPointResult` `FileOperations` `GenerateBranchSummaryOptions` |
| [packages/coding-agent/src/core/event-bus.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/event-bus.ts) | `createEventBus` | `EventBus` `EventBusController` |
| [packages/coding-agent/src/core/extensions/index.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/extensions/index.ts) | `createExtensionRuntime` `defineTool` `discoverAndLoadExtensions` `ExtensionRunner` `isBashToolResult` `isEditToolResult` `isFindToolResult` `isGrepToolResult` `isLsToolResult` `isPowerShellToolResult` `isReadToolResult` `isToolCallEventType` `isWriteToolResult` `wrapRegisteredTool` +1 | `AfterProviderResponseEvent` `AgentActivityOutcome` `AgentBeforeSettleEvent` `AgentBeforeSettleEventResult` `AgentEndEvent` `AgentSettledEvent` `AgentStartEvent` `AgentToolResult` `AgentToolUpdateCallback` `AppKeybinding` +142 |
| [packages/coding-agent/src/core/footer-data-provider.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/footer-data-provider.ts) | — | `ReadonlyFooterDataProvider` |
| [packages/coding-agent/src/core/mcp-servers.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/mcp-servers.ts) | — | `RegisteredMcpServer` |
| [packages/coding-agent/src/core/messages.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/messages.ts) | `convertToLlm` | — |
| [packages/coding-agent/src/core/model-registry.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/model-registry.ts) | `ModelRegistry` | — |
| [packages/coding-agent/src/core/model-resolver.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/model-resolver.ts) | `resolveCliModel` `resolveModelScopeWithDiagnostics` | `ModelScopeDiagnostic` `ResolveCliModelResult` `ResolveModelScopeResult` `ScopedModel` |
| [packages/coding-agent/src/core/model-runtime.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/model-runtime.ts) | `CredentialSynchronizationError` `ModelRuntime` | `CreateModelRuntimeOptions` `CredentialSynchronizationOperation` `ModelRuntimeAuthOverrides` |
| [packages/coding-agent/src/core/package-manager.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/package-manager.ts) | `DefaultPackageManager` | `PackageInstallFailure` `PackageManager` `PathMetadata` `ProgressCallback` `ProgressEvent` `ResolvedPaths` `ResolvedResource` |
| [packages/coding-agent/src/core/resource-loader.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/resource-loader.ts) | `DefaultResourceLoader` `loadProjectContextFiles` | `ResourceCollision` `ResourceDiagnostic` `ResourceLoader` |
| [packages/coding-agent/src/core/sdk.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/sdk.ts) | `AgentSessionRuntime` `createAgentSessionFromServices` `createAgentSessionRuntime` `createAgentSessionServices` `createBashTool` `createEditTool` `createFindTool` `createGrepTool` `createLsTool` `createPowerShellTool` `createReadOnlyTools` `createReadTool` `createWriteTool` | `AgentSessionRuntimeDiagnostic` `AgentSessionServices` `CreateAgentSessionFromServicesOptions` `CreateAgentSessionOptions` `CreateAgentSessionResult` `CreateAgentSessionRuntimeFactory` `CreateAgentSessionRuntimeResult` `CreateAgentSessionServicesOptions` `PromptTemplate` |
| [packages/coding-agent/src/core/session-manager.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/session-manager.ts) | `buildContextEntries` `buildSessionContext` `buildSessionProjection` `CURRENT_SESSION_VERSION` `getLatestCompactionEntry` `migrateSessionEntries` `parseSessionEntries` `SessionManager` `sessionEntryToContextMessages` | `BranchSummaryEntry` `CompactionEntry` `ContextEditableContent` `ContextEditEntry` `CustomEntry` `CustomMessageEntry` `FileEntry` `ModelChangeEntry` `NewSessionOptions` `ProjectedSessionEntry` +10 |
| [packages/coding-agent/src/core/settings-manager.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/settings-manager.ts) | `SettingsManager` | `CacheWarmingMode` `CompactionModelOverride` `CompactionSettings` `DefaultProjectTrust` `FullscreenExitOutput` `ImageSettings` `PackageSource` `QuietStartup` `RetrySettings` `SettingsManagerCreateOptions` +1 |
| [packages/coding-agent/src/core/skills.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/skills.ts) | `formatSkillsForPrompt` `loadSkills` `loadSkillsFromDir` | `LoadSkillsFromDirOptions` `LoadSkillsResult` `Skill` `SkillFrontmatter` |
| [packages/coding-agent/src/core/source-info.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/source-info.ts) | `createSyntheticSourceInfo` | — |
| [packages/coding-agent/src/core/tools/edit-diff.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/tools/edit-diff.ts) | `generateDiffString` `generateUnifiedPatch` | `EditDiffResult` |
| [packages/coding-agent/src/core/tools/index.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/tools/index.ts) | `createBashToolDefinition` `createEditToolDefinition` `createFindToolDefinition` `createGrepToolDefinition` `createLocalBashOperations` `createLocalPowerShellOperations` `createLsToolDefinition` `createPowerShellToolDefinition` `createReadToolDefinition` `createWriteToolDefinition` `DEFAULT_MAX_BYTES` `DEFAULT_MAX_LINES` `formatSize` `truncateHead` +3 | `BashOperations` `BashSpawnContext` `BashSpawnHook` `BashToolDetails` `BashToolInput` `BashToolOptions` `EditOperations` `EditToolDetails` `EditToolInput` `EditToolOptions` +28 |
| [packages/coding-agent/src/core/tools/render-utils.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/tools/render-utils.ts) | `formatReadLineRange` | — |
| [packages/coding-agent/src/core/trust-manager.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/trust-manager.ts) | `hasTrustRequiringProjectResources` `ProjectTrustStore` | `ProjectTrustDecision` `ProjectTrustStoreEntry` `ProjectTrustUpdate` |
| [packages/coding-agent/src/core/virtual-models.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/virtual-models.ts) | `VIRTUAL_MODEL_STATE_ENTRY` | `ModelRoute` `ModelRouteReason` `ModelRouteRequest` `VirtualModelDefinition` `VirtualModelStateData` |
| [packages/coding-agent/src/extensions/codemode/index.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/extensions/codemode/index.ts) | `createCodemodeExtension` | `CodemodeExtensionOptions` |
| [packages/coding-agent/src/extensions/codemode/tool.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/extensions/codemode/tool.ts) | — | `CodemodeStoreEntryData` `CodemodeToolDetails` |
| [packages/coding-agent/src/extensions/mcp/config.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/extensions/mcp/config.ts) | — | `LoadedMcpConfig` `McpExposure` `McpServerConfig` `McpServerEntry` |
| [packages/coding-agent/src/extensions/mcp/index.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/extensions/mcp/index.ts) | `createMcpExtension` | `McpExtensionOptions` `McpTransportFactory` |
| [packages/coding-agent/src/extensions/tool-search/index.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/extensions/tool-search/index.ts) | `createToolSearchExtension` | — |
| [packages/coding-agent/src/main.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/main.ts) | `main` | `MainOptions` |
| [packages/coding-agent/src/modes/index.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/modes/index.ts) | `InteractiveMode` `RpcClient` `runPrintMode` `runRpcMode` | `InteractiveModeOptions` `JsonAgentSessionEvent` `ModelInfo` `PrintModeOptions` `RpcClientOptions` `RpcCommand` `RpcEventListener` `RpcExtensionUIRequest` `RpcExtensionUIResponse` `RpcResponse` +1 |
| [packages/coding-agent/src/modes/interactive/components/index.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/modes/interactive/components/index.ts) | `ArminComponent` `AssistantMessageComponent` `BashExecutionComponent` `BorderedLoader` `BranchSummaryMessageComponent` `CompactionSummaryMessageComponent` `CustomEditor` `CustomMessageComponent` `DynamicBorder` `ExtensionEditorComponent` `ExtensionInputComponent` `ExtensionSelectorComponent` `FooterComponent` `keyHint` +17 | `CustomEditorOptions` `RenderDiffOptions` `SettingsCallbacks` `SettingsConfig` `ToolExecutionOptions` `VisualTruncateResult` |
| [packages/coding-agent/src/modes/interactive/theme/theme.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/modes/interactive/theme/theme.ts) | `getLanguageFromPath` `getMarkdownTheme` `getSelectListTheme` `getSettingsListTheme` `highlightCode` `initTheme` `Theme` | `ThemeAppearance` `ThemeBg` `ThemeColor` `ThemeStyle` `ThemeToken` |
| [packages/coding-agent/src/utils/clipboard.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/utils/clipboard.ts) | `copyToClipboard` | — |
| [packages/coding-agent/src/utils/frontmatter.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/utils/frontmatter.ts) | `parseFrontmatter` `stripFrontmatter` | — |
| [packages/coding-agent/src/utils/image-convert.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/utils/image-convert.ts) | `convertToPng` | — |
| [packages/coding-agent/src/utils/image-resize.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/utils/image-resize.ts) | `formatDimensionNote` `resizeImage` | `ResizedImage` |
| [packages/coding-agent/src/utils/mime.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/utils/mime.ts) | `detectSupportedImageMimeTypeFromFile` | — |
| [packages/coding-agent/src/utils/shell.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/utils/shell.ts) | `getPowerShellConfig` `getShellConfig` `SHELL_COMMAND_ENV_VAR` | `ShellConfig` |

Generated by parsing the `export { … } from` statements at build time; at most 14 values and 10 types are listed per module.

*03 Run modes*

## CLI start-up

> **Takeaway** `main()` is a straight line: handle one-shot commands, then parse args, resolve the mode, run migrations, load settings, create the `SessionManager`, settle project trust, create the runtime, and hand it to RPC, interactive or print mode.

![The 14 steps in main(), from arguments to run mode](images/ca_startup.svg)

The 14 steps in main(), from arguments to run mode

### Key points

- `resolveAppMode()` looks at both args and whether stdin/stdout are TTYs: `-p`, or a non-TTY stdin or stdout, means print; `--mode json` / `--mode rpc` are explicit.
- `runMigrations(cwd)` runs before any session I/O and migrates old auth files, session directories, tool dirs, keybinding config and extension layout.
- Project trust (`ProjectTrustStore`) decides whether settings and extensions under `<cwd>/.pi/` load at all; it is settled before the runtime is created.
- `prepareInitialMessage()` combines command-line text, `@file` attachments and piped stdin into the first user message.

### How it works

1. `parseArgs(argv)` → `resolveAppMode(parsed, stdinIsTTY, stdoutIsTTY)`.
2. `createSessionManager()`: in-memory, fork, open a given session or show the picker according to `--no-session` / `--fork` / `--session` / `--resume` / `--continue`.
3. `createAgentSessionRuntime()` builds the services and the first `AgentSession`.
4. Dispatch by mode: `runRpcMode(runtime)`, `new InteractiveMode(runtime).run()` or `runPrintMode(runtime, …)`.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/coding-agent/src/cli/args.ts L114](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/cli/args.ts#L114) | `parseArgs()` | argument parsing |
| [packages/coding-agent/src/main.ts L110](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/main.ts#L110) | `resolveAppMode()` | pick the run mode |
| [packages/coding-agent/src/main.ts L253](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/main.ts#L253) | `prepareInitialMessage()` | the first message |
| [packages/coding-agent/src/main.ts L400](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/main.ts#L400) | `createSessionManager()` | open / create a session |
| [packages/coding-agent/src/migrations.ts L305](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/migrations.ts#L305) | `runMigrations()` | layout migrations |
| [packages/coding-agent/src/core/trust-manager.ts L217](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/trust-manager.ts#L217) | `ProjectTrustStore` | project trust |

*04 Run modes*

## Run modes

> **Takeaway** `resolveAppMode()` picks one of four modes from flags and TTY state; all of them drive the same `AgentSessionRuntime`.

This section keeps its first-edition diagram (formerly on the overview page), re-checked against v1.10.0.

![Dispatch in resolveAppMode()](images/modes.svg)

Dispatch in resolveAppMode()

### Key points

- `--mode rpc` → rpc; `--mode json` → json; `-p` or non-TTY stdin / stdout → print; otherwise interactive.
- RPC mode reads JSONL commands (33 kinds: `prompt`, `steer`, `follow_up`, `abort`, `compact`, `set_model`, `fork`, `get_tree`, `bash`, …) and writes responses and events.
- RPC proxies extension UI requests to the host as `extension_ui_request`.

### How it works

1. Non-interactive modes take over stdout first so logs cannot corrupt protocol output.
2. Each mode calls `session.bindExtensions()` with its own `mode` and UI context.
3. Interactive mode uses `createInteractiveTui()` to pick `TuiMainScreen` (regular) or `TuiAltScreen` (fullscreen).

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/coding-agent/src/main.ts L110](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/main.ts#L110) | `resolveAppMode()` | mode selection |
| [packages/coding-agent/src/modes/rpc/rpc-types.ts L20](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/modes/rpc/rpc-types.ts#L20) | `RpcCommand` | RPC command union |
| [packages/coding-agent/src/modes/rpc/rpc-mode.ts L55](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/modes/rpc/rpc-mode.ts#L55) | `runRpcMode()` | JSONL service loop |
| [packages/coding-agent/src/modes/print-mode.ts L34](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/modes/print-mode.ts#L34) | `runPrintMode()` | one-shot output |
| [packages/coding-agent/src/modes/interactive/interactive-mode.ts L581](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/modes/interactive/interactive-mode.ts#L581) | `InteractiveMode` | terminal UI |

*05 pi-coding-agent*

## How AgentSession wires the Agent

> **Takeaway** `AgentSession` does not rewrite the `Agent` loop; it plugs each hook into a coding-specific implementation: `streamFn` goes through `ModelRuntime`, `transformContext` to the extensions' `context` event, `beforeToolCall` / `afterToolCall` to the `tool_call` / `tool_result` events, and `subscribe()` writes every message into the session file.

![What AgentSession installs into each Agent hook, and the post-run outer loop](images/ca_session.svg)

What AgentSession installs into each Agent hook, and the post-run outer loop

### Key points

- Events reach extensions before UI listeners (`_handleAgentEvent`), so extensions always see and rewrite first.
- After a run, `_handlePostAgentRun()` decides whether to go again: retryable error → back off and retry; context overflow or over threshold → compact; queued messages → `continue()`.
- If an extension's `tool_call` handler throws, the tool call is blocked rather than allowed.
- `turn_end` is a boundary: extensions may append entries to the session between turns.

### How it works

1. `createAgentSession()` (sdk.ts) builds `new Agent({ streamFn, convertToLlm, … })` and passes it to `new AgentSession(…)`.
2. The `AgentSession` constructor installs the remaining hooks and calls `agent.subscribe()`.
3. `prompt(text)`: while running it becomes `steer()` / `followUp()` per `streamingBehavior`; when idle it starts a run.
4. Run ends → `_handlePostAgentRun()` → `continue()` again if needed, until `agent_settled`.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/coding-agent/src/core/sdk.ts L191](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/sdk.ts#L191) | `createAgentSession()` | build Agent and AgentSession |
| [packages/coding-agent/src/core/agent-session.ts L432](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session.ts#L432) | `AgentSession` | hooks and state |
| [packages/coding-agent/src/core/agent-session.ts L2224](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session.ts#L2224) | `prompt()` | entry point |
| [packages/coding-agent/src/core/agent-session.ts L2110](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session.ts#L2110) | `_handlePostAgentRun()` | retry · compact · queue |
| [packages/coding-agent/src/core/agent-session.ts L3193](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session.ts#L3193) | `_checkCompaction()` | auto-compaction check |
| [packages/coding-agent/src/core/agent-session.ts L1480](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session.ts#L1480) | `subscribe()` | UI listeners |

*06 pi-coding-agent*

## AgentSessionRuntime: replacing the session

> **Takeaway** `/new`, `/resume`, `/fork` and import never edit the current session; they replace it: ask extensions whether to cancel, shut down the old `AgentSession`, build a fresh one with a new `SessionManager` and fresh services, then let the UI and extensions rebind.

![The six steps of replacing a session, and the cancel branch](images/ca_runtime.svg)

The six steps of replacing a session, and the cancel branch

### Key points

- If `session_before_switch` / `session_before_fork` returns `{ cancel: true }`, the replacement stops and the method returns `{ cancelled: true }`.
- The old session closes in the order abort → `session_shutdown` → `dispose()`; extension TUI widgets are detached synchronously.
- A captured `ctx` goes stale after replacement; extensions that must keep working should use the fresh `ctx` passed to `withSession`.

### How it works

1. `switchSession()` / `newSession()` / `fork()` first emit the matching `session_before_*` event.
2. Open or create a `SessionManager` (fork records the origin via `newSession({ parentSession })`).
3. `createAgentSessionServices()` + `createAgentSessionFromServices()` build the new session.
4. Swap session / services / diagnostics inside the runtime, then `rebindSession()`.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/coding-agent/src/core/agent-session-runtime.ts L74](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session-runtime.ts#L74) | `AgentSessionRuntime` | the host that swaps sessions |
| [packages/coding-agent/src/core/agent-session-runtime.ts L215](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session-runtime.ts#L215) | `switchSession()` | switch / resume |
| [packages/coding-agent/src/core/agent-session-runtime.ts L285](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session-runtime.ts#L285) | `fork()` | fork |
| [packages/coding-agent/src/core/agent-session-runtime.ts L461](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session-runtime.ts#L461) | `createAgentSessionRuntime()` | first creation |
| [packages/coding-agent/src/core/agent-session-services.ts L135](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session-services.ts#L135) | `createAgentSessionServices()` | model runtime · settings · resources |

*07 pi-coding-agent*

## Built-in tools

> **Takeaway** Eight built-in tools (read, bash, powershell, edit, write, grep, find, ls), with read / bash / edit / write on by default. All output goes through one truncation policy (2000 lines or 50 KB), and file and process access goes through swappable `*Operations` interfaces.

![The eight built-in tools, truncation limits and swappable Operations](images/ca_tools.svg)

The eight built-in tools, truncation limits and swappable Operations

### Key points

- `read` truncates from the head (`truncateHead`), `bash` from the tail (`truncateTail`) — the end of a command's output usually matters most.
- The `*Operations` interfaces let SDK hosts swap the filesystem and shell for remote, container or test implementations without touching tool logic.
- Tools registered by extensions via `pi.registerTool()` sit alongside the built-ins and are toggled with `setActiveTools()`.

### How it works

1. `createAllTools(cwd, options)` returns `Record<ToolName, Tool>`; `createCodingTools()` / `createReadOnlyTools()` are the common subsets.
2. Tool result → truncation → when needed, the full output goes to a temp file and the result names its path.
3. `afterToolCall` then hands the result to the extensions' `tool_result` event.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/coding-agent/src/core/tools/index.ts L95](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/tools/index.ts#L95) | `ToolName` | the eight tool names |
| [packages/coding-agent/src/core/tools/index.ts L213](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/tools/index.ts#L213) | `createAllTools()` | tool factory |
| [packages/coding-agent/src/core/tools/truncate.ts L11](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/tools/truncate.ts#L11) | `DEFAULT_MAX_LINES` | 2000 lines / 50 KB |
| [packages/coding-agent/src/core/tools/truncate.ts L172](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/tools/truncate.ts#L172) | `truncateTail()` | tail truncation for bash |
| [packages/coding-agent/src/core/tools/edit.ts L40](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/tools/edit.ts#L40) | `edit` | exact replacement |

*08 pi-coding-agent*

## The session file: JSONL format

> **Takeaway** Each session is an append-only JSONL file: line 1 is the header (`version: 3`), then one entry per line across 11 entry types. Entries form a tree through `id` / `parentId`; branches, labels and compaction summaries are just more entries.

![Session file location, contents, entry types, and the write and read paths](images/ca_jsonl.svg)

Session file location, contents, entry types, and the write and read paths

### Key points

- Files live under `~/.pi/agent/sessions/`, one directory per cwd, named with a timestamp and a UUIDv7.
- Writes are lazy: nothing hits disk before the first user or assistant message, and the first write uses the `wx` flag to avoid clobbering.
- On load, entries migrate by version (v1 → v2 → v3), the file is rewritten if needed, and the current context is rebuilt by walking `parentId` back from the leaf.

### How it works

1. `SessionManager.create()` / `open()` → `loadEntriesFromFile()`.
2. `migrateSessionEntries()` upgrades in place to `CURRENT_SESSION_VERSION`.
3. `buildSessionContext()` applies compaction entries and branch summaries to produce the messages sent to the model.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/coding-agent/src/core/session-manager.ts L41](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/session-manager.ts#L41) | `CURRENT_SESSION_VERSION` | = 3 |
| [packages/coding-agent/src/core/session-manager.ts L183](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/session-manager.ts#L183) | `SessionEntry` | 11 entry types |
| [packages/coding-agent/src/core/session-manager.ts L350](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/session-manager.ts#L350) | `migrateSessionEntries()` | version migration |
| [packages/coding-agent/src/core/session-manager.ts L579](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/session-manager.ts#L579) | `buildSessionContext()` | tree → context |
| [packages/coding-agent/src/core/session-manager.ts L999](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/session-manager.ts#L999) | `SessionManager` | I/O and branching |

*09 pi-coding-agent*

## Session persistence & branching

> **Takeaway** A session is an append-only JSONL file; every entry has `id` and `parentId`, so one file is a tree and `leafId` marks the current position.

This section keeps its first-edition diagram (formerly on the overview page), re-checked against v1.10.0.

![The entry tree inside one session file (example)](images/session.svg)

The entry tree inside one session file (example)

### Key points

- Line 1 is the `session` header (`version` 3, `id`, `cwd`, optional `parentSession`).
- 11 entry types: message, thinking_level_change, model_change, usage, compaction, branch_summary, custom, custom_message, label, session_info, context_edit.
- Branching never rewrites history: move the leaf to an older entry and the next append becomes a sibling branch.
- `context_edit` is append-only and can drop an earlier entry from model context (`replacement: null`) or replace its content.

### How it works

1. `branchWithSummary()` moves the leaf to the branch point and appends a `branch_summary` (with `fromId` pointing at the abandoned leaf) describing that path.
2. `buildSessionContext()` walks from leaf to root, applies the latest compaction and context edits, and converts entries to LLM messages.
3. Files live under `~/.pi/agent/sessions/<cwd>/`; `custom` entries store extension state outside the context, `custom_message` entries enter it.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/coding-agent/src/core/session-manager.ts L43](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/session-manager.ts#L43) | `SessionHeader` | file header |
| [packages/coding-agent/src/core/session-manager.ts L183](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/session-manager.ts#L183) | `SessionEntry` | entry union type |
| [packages/coding-agent/src/core/session-manager.ts L1639](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/session-manager.ts#L1639) | `branchWithSummary()` | branch with summary |
| [packages/coding-agent/src/core/session-manager.ts L175](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/session-manager.ts#L175) | `ContextEditEntry` | append-only context edit |

*10 pi-coding-agent*

## Compaction

> **Takeaway** Three triggers (manual / threshold / overflow) share one path: keep the recent tail, summarize the rest with the LLM, store it as a `compaction` entry.

This section keeps its first-edition diagram (formerly on the overview page), re-checked against v1.10.0.

![One compaction path shared by three triggers](images/compaction.svg)

One compaction path shared by three triggers

### Key points

- **threshold**: `contextTokens > contextWindow − reserveTokens` (default `reserveTokens` = 16384).
- **overflow**: a context-overflow error or a recoverable `length` stop; drop the failed message, compact, and retry exactly once.
- `findCutPoint()` keeps about `keepRecentTokens` (default 20000) of recent content and puts the cut on a turn boundary.
- Extensions can cancel compaction in `session_before_compact` or supply their own result.

### How it works

1. Automatic checks run in three places: after `agent_end`, before a new prompt, and inside `prepareNextTurn` (between turns of one run).
2. Token counts come from the last assistant usage; on errors or zero usage they are estimated at chars/4.
3. After `appendCompaction(summary, firstKeptEntryId, tokensBefore, …)` the context is rebuilt as summary + kept messages.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/coding-agent/src/core/compaction/compaction.ts L267](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/compaction/compaction.ts#L267) | `shouldCompact()` | threshold test |
| [packages/coding-agent/src/core/compaction/compaction.ts L448](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/compaction/compaction.ts#L448) | `findCutPoint()` | chooses the kept tail |
| [packages/coding-agent/src/core/agent-session.ts L3193](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session.ts#L3193) | `_checkCompaction()` | the automatic cases |
| [packages/coding-agent/src/core/agent-session.ts L3339](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session.ts#L3339) | `_runAutoCompaction()` | extension hook and append |
| [packages/coding-agent/src/core/compaction/compaction.ts L126](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/compaction/compaction.ts#L126) | `DEFAULT_COMPACTION_SETTINGS` | default token budgets |

*11 Extensions*

## The extension API: capabilities and events

> **Takeaway** An extension is a default-exported function `(pi) => { … }`. `pi` has 35 methods (register tools / commands / shortcuts / providers / renderers, act, read), and `pi.on()` subscribes to 41 events, 18 of which let handlers return a result that rewrites or intercepts.

![Method groups on pi, the 41 events, and ctx](images/ca_extapi.svg)

Method groups on pi, the 41 events, and ctx

### Key points

- Every handler's second argument is `ctx`: `ExtensionContext` has 18 members (cwd, model, session, `ui` …); command handlers get `ExtensionCommandContext`, which can also create / fork / switch sessions.
- `ctx.ui` has 28 members: dialogs, notifications, status, widgets, custom components; in RPC mode they become `extension_ui_request`s.
- Typical interceptions: `input` rewrites or handles input, `tool_call` blocks a tool, `context` replaces this request's context, `session_before_*` cancels a session operation.

### How it works

1. The loader imports extension files with jiti, calls the factory, and collects registrations into the `ExtensionRunner`.
2. `AgentSession` calls `runner.emit*()` at each point; result-returning events run through extensions in order.
3. `/reload` reruns the whole load; the old `pi` and `ctx` become stale.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/coding-agent/src/core/extensions/types.ts L1666](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/extensions/types.ts#L1666) | `ExtensionAPI` | the pi object |
| [packages/coding-agent/src/core/extensions/types.ts L356](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/extensions/types.ts#L356) | `ExtensionContext` | the handler ctx |
| [packages/coding-agent/src/core/extensions/types.ts L174](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/extensions/types.ts#L174) | `ExtensionUIContext` | ctx.ui |
| [packages/coding-agent/src/core/extensions/types.ts L623](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/extensions/types.ts#L623) | `ToolDefinition` | registerTool's argument |
| [packages/coding-agent/src/core/extensions/runner.ts L365](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/extensions/runner.ts#L365) | `ExtensionRunner` | event dispatch |
| [packages/coding-agent/src/core/extensions/loader.ts L778](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/extensions/loader.ts#L778) | `loadExtensions()` | loading |

*12 Extensions*

## Extension lifecycle

> **Takeaway** Extensions are TypeScript modules loaded with jiti: a factory receives an `ExtensionAPI` to register capabilities, and `ExtensionRunner` dispatches 41 events.

This section keeps its first-edition diagram (formerly on the overview page), re-checked against v1.10.0.

![From discovery and loading to event dispatch](images/extensions.svg)

From discovery and loading to event dispatch

### Key points

- Sources: global `~/.pi/agent/extensions`, project `.pi/extensions`, packages in settings, and CLI `-e`.
- The `register*` family: Tool, Command, Shortcut, Flag, Provider, McpServer, MessageRenderer, EntryRenderer, ToolRenderer, VirtualModel and more.
- Events that can change data: `input`, `context`, `before_provider_request`, `tool_call` (block), `tool_result`, `session_before_compact` (cancel).

### How it works

1. `createAgentSessionServices()` creates a `DefaultResourceLoader`; `reload()` resolves paths and calls `loadExtensionsCached()`.
2. While loading, `ExtensionRuntime` action methods are throwing stubs and `registerProvider` calls are queued; once `AgentSession` creates the `ExtensionRunner`, `bindCore()` swaps in real actions.
3. The mode calls `session.bindExtensions({ uiContext, mode })` to bind UI, then `session_start` and `resources_discover` fire.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/coding-agent/src/core/extensions/loader.ts L888](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/extensions/loader.ts#L888) | `discoverAndLoadExtensions()` | directory discovery |
| [packages/coding-agent/src/core/resource-loader.ts L749](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/resource-loader.ts#L749) | `loadCurrentExtensionSet()` | the real load path |
| [packages/coding-agent/src/core/extensions/types.ts L1666](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/extensions/types.ts#L1666) | `ExtensionAPI` | the full extension API |
| [packages/coding-agent/src/core/extensions/runner.ts L422](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/extensions/runner.ts#L422) | `bindCore()` | binds session actions |
| [packages/coding-agent/src/core/agent-session.ts L3500](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/agent-session.ts#L3500) | `bindExtensions()` | UI binding and session_start |

*13 Run modes*

## The RPC protocol

> **Takeaway** `pi --mode rpc` turns the agent into a subprocess service: one JSON command per stdin line (33 types in 11 groups), one JSON value per stdout line — command responses, the session event stream and extension UI requests share one stream, told apart by `type`.

![The five message kinds on stdin / stdout and every RPC command](images/ca_rpc.svg)

The five message kinds on stdin / stdout and every RPC command

### Key points

- `prompt` does not wait for the run: it responds once preflight passes (with a `disposition`), and everything after arrives as events.
- Extension UI that needs an answer (select / confirm / input / editor) emits an `extension_ui_request`; the host replies with an `extension_ui_response` carrying the same `id`. Notification-style requests need no answer.
- The JSONL reader splits on `\n` only: U+2028 / U+2029, legal inside JSON strings, never break a line (Node's readline would).
- TypeScript hosts can use `RpcClient`, which spawns the process and pairs requests with responses.

### How it works

1. `runRpcMode(runtime)` takes over stdout, subscribes to session events and writes `toJsonEvent(event)` for each.
2. `attachJsonlLineReader(stdin)` parses commands line by line; `handleCommand()` dispatches on `type`.
3. Responses look like `{ type: "response", id, command, success, data | error }`.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/coding-agent/src/modes/rpc/rpc-types.ts L20](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/modes/rpc/rpc-types.ts#L20) | `RpcCommand` | 33 commands |
| [packages/coding-agent/src/modes/rpc/rpc-types.ts L116](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/modes/rpc/rpc-types.ts#L116) | `RpcResponse` | responses |
| [packages/coding-agent/src/modes/rpc/rpc-mode.ts L55](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/modes/rpc/rpc-mode.ts#L55) | `runRpcMode()` | the service loop |
| [packages/coding-agent/src/modes/rpc/jsonl.ts L21](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/modes/rpc/jsonl.ts#L21) | `attachJsonlLineReader()` | split on \n |
| [packages/coding-agent/src/modes/rpc/rpc-client.ts L56](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/modes/rpc/rpc-client.ts#L56) | `RpcClient` | TS client |

*14 pi-coding-agent*

## Settings, resources and the system prompt

> **Takeaway** Configuration has a global layer (`~/.pi/agent/`) and a project layer (`<cwd>/.pi/`); the project layer applies only to trusted projects. `DefaultResourceLoader.reload()` settles trust, re-reads settings, resolves pi packages, then loads extensions and the other resources; the system prompt is a set of ordered, independently replaceable sections.

![Settings merge, the resource load pipeline and system prompt sections](images/ca_config.svg)

Settings merge, the resource load pipeline and system prompt sections

### Key points

- `deepMergeSettings(global, project)`: project values win, nested objects merge key by key.
- pi packages come from `npm:`, `git:` or local paths; one package can ship extensions, skills, prompt templates and themes together.
- `SYSTEM.md` replaces the default preamble and drops the tools / rules / docs sections; `APPEND_SYSTEM.md` only adds `<addendum>`. For both, project beats global.
- Context files (AGENTS.md, CLAUDE.md …) are collected from the global dir and every ancestor of cwd into `<project_context>`.

### How it works

1. `createAgentSessionServices()` creates the `SettingsManager`, `ModelRuntime` and `DefaultResourceLoader`, and calls `reload()`.
2. `reload()`: `resolveProjectTrust` → `settingsManager.reload()` → `packageManager.resolve()` → CLI paths → `loadFinalExtensionSet()` → skills / prompts / themes.
3. `buildSystemPromptSections()` assembles preamble, tools, rules, docs, addendum, project_context, skills, cwd and extension-added sections.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/coding-agent/src/core/settings-manager.ts L145](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/settings-manager.ts#L145) | `deepMergeSettings()` | two-layer merge |
| [packages/coding-agent/src/core/settings-manager.ts L274](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/settings-manager.ts#L274) | `SettingsManager` | settings I/O |
| [packages/coding-agent/src/core/resource-loader.ts L555](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/resource-loader.ts#L555) | `reload()` | the load pipeline |
| [packages/coding-agent/src/core/resource-loader.ts L1260](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/resource-loader.ts#L1260) | `SYSTEM.md` | project first |
| [packages/coding-agent/src/core/system-prompt.ts L146](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/system-prompt.ts#L146) | `buildSystemPromptSections()` | section assembly |

*15 pi-coding-agent*

## Extension points

**`pi.registerTool()`** Add tools the model can call, alongside the built-ins.

**`pi.on(event, handler)`** 41 events; 18 can return a result to rewrite or intercept.

**`pi.registerCommand() · registerShortcut()`** Slash commands and keyboard shortcuts.

**`pi.registerProvider() · registerVirtualModel()`** Add model providers or virtual-model routing.

**`ctx.ui.custom() · setWidget()`** Put custom components into the TUI.

**`*Operations`** SDK hosts swap the filesystem and shell implementations.

**`SYSTEM.md · APPEND_SYSTEM.md · AGENTS.md`** Change the system prompt without code.

**`--mode rpc`** Embed as a subprocess from any language: 33 JSONL commands.

*16 pi-coding-agent*

## Tests

> **Takeaway** Most tests cover sessions and interaction: AgentSession (retry, compaction, queues), the SessionManager tree and migrations, extension events, the RPC protocol and each tool have their own test files.

| Test file | cases |
| --- | --- |
| [packages/coding-agent/test/package-manager.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/test/package-manager.test.ts) | 146 |
| [packages/coding-agent/test/tools.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/test/tools.test.ts) | 113 |
| [packages/coding-agent/test/prompt-templates.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/test/prompt-templates.test.ts) | 96 |
| [packages/coding-agent/test/args.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/test/args.test.ts) | 90 |
| [packages/coding-agent/test/model-registry.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/test/model-registry.test.ts) | 89 |
| [packages/coding-agent/test/resource-loader.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/test/resource-loader.test.ts) | 60 |
| [packages/coding-agent/test/settings-manager.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/test/settings-manager.test.ts) | 56 |
| [packages/coding-agent/test/suite/agent-session-mcp.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/test/suite/agent-session-mcp.test.ts) | 56 |
| [packages/coding-agent/test/extensions-runner.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/test/extensions-runner.test.ts) | 51 |
| [packages/coding-agent/test/package-command-paths.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/test/package-command-paths.test.ts) | 43 |
| [packages/coding-agent/test/interactive-mode-status.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/test/interactive-mode-status.test.ts) | 41 |
| [packages/coding-agent/test/plan-mode-utils.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/test/plan-mode-utils.test.ts) | 39 |
| [packages/coding-agent/test/session-manager/file-operations.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/test/session-manager/file-operations.test.ts) | 37 |
| [packages/coding-agent/test/mcp-extension.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/test/mcp-extension.test.ts) | 33 |
| [packages/coding-agent/test/extensions-discovery.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/test/extensions-discovery.test.ts) | 32 |
| [packages/coding-agent/test/session-manager/tree-traversal.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/test/session-manager/tree-traversal.test.ts) | 31 |
| [packages/coding-agent/test/auth-storage.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/test/auth-storage.test.ts) | 30 |
| [packages/coding-agent/test/suite/agent-session-codemode.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/test/suite/agent-session-codemode.test.ts) | 30 |
| [packages/coding-agent/test/compaction.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/test/compaction.test.ts) | 29 |
| [packages/coding-agent/test/model-resolver.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/test/model-resolver.test.ts) | 29 |

365 more test files not listed (385 files, 3124 cases in total).

Cases = occurrences of `it(` / `test(` in the source (static count; tests were not run).

*17 pi-coding-agent*

## Cross-links

### [agent-core](https://pi-analysis-apv.pages.dev/blog/agent-core/)

the Agent and loop that AgentSession wires up

Done

### [pi-ai](https://pi-analysis-apv.pages.dev/blog/pi-ai/)

the models and streams behind ModelRuntime

Done

### [tui](https://pi-analysis-apv.pages.dev/blog/tui/)

the terminal UI library used by interactive mode

Done

## Also see

- [▶ Package slides (10)](https://pi-analysis-apv.pages.dev/code/v1.10.0/packages/coding-agent/slides.html)
- [GitHub · packages/coding-agent · v1.10.0](https://github.com/earendil-works/pi/tree/v1.10.0/packages/coding-agent)
