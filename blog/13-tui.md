# tui

差分渲染的终端 UI 库。

| | |
| --- | --- |
| 图 | 9 |
| 阅读 | 约 6 分钟 / 14 min |
| 交互版 | [打开](https://pi-analysis-apv.pages.dev/code/v1.10.0/packages/tui/index.html) |
| 长文版 | [打开](https://pi-analysis-apv.pages.dev/blog/tui/) |
| 版本 | Pi v1.10.0 (`23b38e6`) |

| | |
| --- | --- |
| 版本 | 1.10.0 |
| 源文件 | 47 |
| 源码行 | 20,613 |
| 测试文件 | 50 |
| 测试用例 | 1,109 |
| 导出路径 | 1 |

**依赖** 无内部依赖 **被依赖** [coding-agent](https://pi-analysis-apv.pages.dev/blog/coding-agent/)

> **这个包是什么** `pi-tui` 是一个独立的终端 UI 库：组件只需实现 `render(width): string[]`，TUI 把组件树渲染成行，再只把变化的部分写进终端。它自带两种屏幕（保留滚动历史的 regular 与备用屏 fullscreen）、Kitty 键盘协议、覆盖层、多行编辑器和自动补全。

没有 pi 内部依赖，`pi-coding-agent` 的 interactive 模式建立在它之上。共 20,613 行 TypeScript、18 个内置组件；package.json 没有 exports 字段，入口是 `dist/index.js`。

*01 pi-tui*

## 模块结构

> **一句话结论** 四块：终端与输入（`terminal.ts`、`stdin-buffer.ts`、`keys.ts`）、渲染核心（`tui.ts` 与两种屏幕）、编辑（`editor.ts` 与自动补全）、文本与图形（宽度计算、Markdown、LaTeX、终端图片）。`components/` 下是可直接使用的组件。

![四组模块与 components/（标签为行数）](images/tui_arch.svg)

四组模块与 components/（标签为行数）

### 要点

- 最大的文件是 `components/editor.ts`：多行编辑、撤销、kill ring、历史、粘贴折叠与补全菜单都在这里。
- `utils.ts` 的 `visibleWidth()` / `truncateToWidth()` 处理 ANSI 序列与全角字符，是所有组件遵守宽度约定的基础。
- `native-platform.ts` 加载可选的原生模块（剪贴板、修饰键状态）；没有时功能降级而不报错。

### 工作原理

1. 创建 `ProcessTerminal`，再用它创建 `TuiMainScreen` 或 `TuiAltScreen`。
2. `addChild()` 组件、`setFocus()` 输入组件，`start()`。
3. 状态变化后调用 `requestRender()`；输入由 TUI 交给获得焦点的组件。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/tui/src/index.ts L193](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/index.ts#L193) | `export …` | 包入口 |
| [packages/tui/src/tui.ts L593](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui.ts#L593) | `TuiBase` | 两种屏幕的共同基类 |
| [packages/tui/src/terminal.ts L164](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/terminal.ts#L164) | `ProcessTerminal` | 真实终端 |
| [packages/tui/src/utils.ts L328](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/utils.ts#L328) | `visibleWidth()` | 可见宽度 |
| [packages/tui/src/components/editor.ts L297](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/components/editor.ts#L297) | `Editor` | 最大的组件 |

*02 pi-tui*

## 公共 API

> **一句话结论** package.json 没有 exports 字段，只有一个入口 `dist/index.js`。`src/index.ts` 从 37 个模块重新导出 97 个值和 87 个类型：组件、TUI 与两种屏幕、终端、按键与键位、编辑器接口、宽度工具和图片。

### 常用导出

| 模块 | 常用导出 | 用途 |
| --- | --- | --- |
| [packages/tui/src/tui.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui.ts) | [`Container`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui.ts#L434) [`CURSOR_MARKER`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui.ts#L209) | 组件模型 |
| [packages/tui/src/tui-main-screen.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui-main-screen.ts) | [`TuiMainScreen`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui-main-screen.ts#L142) | regular 屏幕 |
| [packages/tui/src/tui-alt-screen.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui-alt-screen.ts) | [`TuiAltScreen`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui-alt-screen.ts#L212) | fullscreen 屏幕 |
| [packages/tui/src/terminal.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/terminal.ts) | [`ProcessTerminal`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/terminal.ts#L164) | 真实终端 |
| [packages/tui/src/components/editor.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/components/editor.ts) | [`Editor`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/components/editor.ts#L297) | 多行编辑器 |
| [packages/tui/src/autocomplete.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/autocomplete.ts) | [`CombinedAutocompleteProvider`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/autocomplete.ts#L301) | / · @ · 路径补全 |
| [packages/tui/src/keys.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/keys.ts) | [`matchesKey`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/keys.ts#L909) [`parseKey`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/keys.ts#L1344) | 按键识别 |
| [packages/tui/src/keybindings.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/keybindings.ts) | [`KeybindingsManager`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/keybindings.ts#L231) [`getKeybindings`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/keybindings.ts#L315) | 键位 |
| [packages/tui/src/utils.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/utils.ts) | [`visibleWidth`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/utils.ts#L328) [`truncateToWidth`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/utils.ts#L1269) | 宽度工具 |

### index.ts 的全部导出（按来源模块）

**展开全部 37 个来源模块** 97 values 87 types

| 来源模块 | 值导出 | 类型导出 |
| --- | --- | --- |
| `marked` | `Marked` | `Token` `Tokens` |
| [packages/tui/src/autocomplete.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/autocomplete.ts) | `CombinedAutocompleteProvider` | `AutocompleteItem` `AutocompleteProvider` `AutocompleteSuggestions` `SlashCommand` |
| [packages/tui/src/colors.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/colors.ts) | `backgroundAnsi` `colorToHex` `colorToOkhsl` `colorToOklch` `colorToRgb` `foregroundAnsi` `indexedColor` `mixColors` `okhslColor` `oklchColor` `parseColor` `rgbColor` `styleText` `styleTextWithAnsi` | `Color` `ColorMixSpace` `IndexedColor` `OkhslChannels` `OklchChannels` `OklchColorValue` `RgbColorValue` `TerminalColorMode` `TextAttributes` `TextStyle` |
| [packages/tui/src/components/box.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/components/box.ts) | `Box` | — |
| [packages/tui/src/components/cancellable-loader.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/components/cancellable-loader.ts) | `CancellableLoader` | — |
| [packages/tui/src/components/editor.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/components/editor.ts) | `Editor` | `EditorOptions` `EditorTheme` |
| [packages/tui/src/components/h-stack.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/components/h-stack.ts) | `HStack` | — |
| [packages/tui/src/components/image.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/components/image.ts) | `Image` `setImageTranscoder` | `ImageOptions` `ImageTheme` `ImageTranscoder` |
| [packages/tui/src/components/input.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/components/input.ts) | `Input` | — |
| [packages/tui/src/components/loader.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/components/loader.ts) | `Loader` | `LoaderIndicatorOptions` |
| [packages/tui/src/components/markdown.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/components/markdown.ts) | `Markdown` | `DefaultTextStyle` `MarkdownOptions` `MarkdownTheme` |
| [packages/tui/src/components/mouse-region.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/components/mouse-region.ts) | `MouseRegion` | `MouseRegionHandler` |
| [packages/tui/src/components/scroll-view.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/components/scroll-view.ts) | `ScrollView` | `ScrollViewOptions` `ScrollViewScrollbar` `ScrollViewScrollToOptions` |
| [packages/tui/src/components/select-list.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/components/select-list.ts) | `SelectList` | `SelectItem` `SelectListLayoutOptions` `SelectListTheme` `SelectListTruncatePrimaryContext` |
| [packages/tui/src/components/settings-list.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/components/settings-list.ts) | `SettingsList` | `SettingItem` `SettingsListTheme` |
| [packages/tui/src/components/spacer.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/components/spacer.ts) | `Spacer` | — |
| [packages/tui/src/components/text.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/components/text.ts) | `Text` | — |
| [packages/tui/src/components/truncated-text.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/components/truncated-text.ts) | `TruncatedText` | — |
| [packages/tui/src/components/v-stack.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/components/v-stack.ts) | `VStack` | `StackChild` `StackEntry` `StackEntryOptions` `StackOptions` |
| [packages/tui/src/editor-component.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/editor-component.ts) | — | `EditorComponent` |
| [packages/tui/src/fuzzy.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/fuzzy.ts) | `fuzzyFilter` `fuzzyMatch` | `FuzzyMatch` |
| [packages/tui/src/keybindings.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/keybindings.ts) | `getKeybindings` `getSelectPageIndex` `KeybindingsManager` `setKeybindings` `TUI_KEYBINDINGS` | `Keybinding` `KeybindingConflict` `KeybindingDefinition` `KeybindingDefinitions` `Keybindings` `KeybindingsConfig` |
| [packages/tui/src/keys.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/keys.ts) | `decodeKittyPrintable` `decodePrintableKey` `isKeyRelease` `isKeyRepeat` `isKittyProtocolActive` `Key` `matchesKey` `parseKey` `setKittyProtocolActive` | `KeyEventType` `KeyId` |
| [packages/tui/src/latex.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/latex.ts) | `renderLatex` | `RenderLatexOptions` |
| [packages/tui/src/native-platform.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/native-platform.ts) | `getNativeClipboard` | `NativeClipboard` |
| [packages/tui/src/oklab.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/oklab.ts) | `oklabToOkhslLightness` | — |
| [packages/tui/src/program-resume.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/program-resume.ts) | `formatProgramResume` `formatProgramResumeClear` `takeProgramResumeToken` | `ProgramResumeCommand` `ProgramResumeSender` |
| [packages/tui/src/program-status.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/program-status.ts) | `formatProgramStatus` | `ProgramStatus` |
| [packages/tui/src/stdin-buffer.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/stdin-buffer.ts) | `StdinBuffer` | `StdinBufferEventMap` `StdinBufferOptions` |
| [packages/tui/src/terminal.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/terminal.ts) | `isAppleTerminalSession` `ProcessTerminal` | `Terminal` |
| [packages/tui/src/terminal-colors.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/terminal-colors.ts) | `parseTerminalColorSchemeReport` | `RgbColor` `TerminalColorScheme` `TerminalColors` |
| [packages/tui/src/terminal-image.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/terminal-image.ts) | `allocateImageId` `calculateImageRows` `deleteAllKittyImages` `deleteKittyImage` `detectCapabilities` `encodeITerm2` `encodeKitty` `getCapabilities` `getCellDimensions` `getGifDimensions` `getImageDimensions` `getJpegDimensions` `getPngDimensions` `getTerminalColorMode` +8 | `CellDimensions` `ImageDimensions` `ImageProtocol` `ImageRenderOptions` `TerminalCapabilities` |
| [packages/tui/src/tui.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui.ts) | `Container` `CURSOR_MARKER` `compositeTuiLine` `isFocusable` `isViewportTUI` `renderFakeCursor` | `Component` `Focusable` `OverlayAnchor` `OverlayBounds` `OverlayHandle` `OverlayMargin` `OverlayOptions` `OverlayUnfocusOptions` `SizeValue` `TUI` +9 |
| [packages/tui/src/tui-alt-screen.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui-alt-screen.ts) | `TuiAltScreen` | `TuiAltScreenOptions` |
| [packages/tui/src/tui-main-screen.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui-main-screen.ts) | `TuiMainScreen` | `TuiMainScreenRenderState` |
| [packages/tui/src/utils.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/utils.ts) | `getOsc8LinkAtColumn` `replaceControlCharacters` `sliceByColumn` `stripTerminalSequences` `truncateToWidth` `visibleWidth` `wrapTextWithAnsi` | — |
| [packages/tui/src/wheel-scroll.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/wheel-scroll.ts) | — | `WheelScrollLines` |

由构建脚本解析 `export { … } from` 语句生成。

*03 pi-tui*

## 组件模型

> **一句话结论** `Component` 只有一个必需的渲染方法：`render(width)` 返回字符串数组，每个元素是一行。没有虚拟 DOM、没有布局树——`Container` 把子组件的行依次拼起来，TUI 再对这些行做差分。

![接口、一棵组件树示例、每帧的约定与内置组件](images/tui_component.svg)

接口、一棵组件树示例、每帧的约定与内置组件

### 要点

- 每一行的可见宽度不能超过 `width`；超过时 TUI 抛错并写 `pi-tui-crash.log`，而不是让终端自动换行弄乱画面。
- 获得焦点的组件（`Focusable.focused = true`）在光标处输出零宽的 `CURSOR_MARKER`；TUI 找到它、删掉它，再把硬件光标移过去——输入法候选框因此出现在正确位置。
- 每行末尾都追加 `SEGMENT_RESET`（重置样式并关闭超链接），一行的样式不会漏到下一行。
- `wantsKeyRelease` 默认 false：Kitty 协议的按键释放事件会被过滤，组件需要时再显式打开。

### 工作原理

1. 实现 `render(width)`：用 `visibleWidth()` / `truncateToWidth()` 保证每行不超宽。
2. 需要输入就实现 `handleInput(data)`，用 `matchesKey(data, "ctrl+c")` 等判断按键。
3. 缓存渲染结果时实现 `invalidate()`，主题变化时 TUI 会调用它。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/tui/src/tui.ts L124](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui.ts#L124) | `Component` | 组件接口 |
| [packages/tui/src/tui.ts L193](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui.ts#L193) | `Focusable` | 焦点 |
| [packages/tui/src/tui.ts L209](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui.ts#L209) | `CURSOR_MARKER` | 光标标记 |
| [packages/tui/src/tui.ts L434](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui.ts#L434) | `Container` | 子组件拼接 |
| [packages/tui/src/tui.ts L545](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui.ts#L545) | `TUI` | TUI 接口 |

*04 pi-tui*

## TUI 渲染

> **一句话结论** pi-tui 的组件只需实现 `render(width) → string[]`；渲染器批量合并请求，每帧最多 16 ms 一次，只重写变化的行。

本节沿用第一版的图（原位于总览页），已按 v1.10.0 重新核对。

![从按键 / 事件到终端输出的一帧](images/tui.svg)

从按键 / 事件到终端输出的一帧

### 要点

- `Container` 组合子组件；可选的 `handleInput` / `handleMouse` 处理输入。
- 两种屏幕：`TuiMainScreen`（主屏，保留 scrollback）与 `TuiAltScreen`（备用屏全屏）。
- 内置组件：Editor、Input、Markdown、SelectList、Image、Loader、ScrollView、Stack 等。

### 工作原理

1. `ProcessTerminal` 用 `StdinBuffer` 把批量到达的输入拆成完整的按键序列，交给获得焦点的组件。
2. `requestRender()` 在 `process.nextTick` 中合并请求，`scheduleRender()` 保证两帧间隔 ≥ `MIN_RENDER_INTERVAL_MS`（16 ms）；`force` 会立即渲染。
3. `TuiMainScreen.doRender()` 合成 overlay 后与 `previousLines` 比较，在同步输出（`CSI ?2026h`）中只写出变化的行。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/tui/src/tui.ts L124](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui.ts#L124) | `Component` | 最小组件接口 |
| [packages/tui/src/tui.ts L1150](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui.ts#L1150) | `requestRender()` | 批量与节流 |
| [packages/tui/src/tui-main-screen.ts L142](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui-main-screen.ts#L142) | `TuiMainScreen` | 差分渲染 |
| [packages/tui/src/terminal.ts L164](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/terminal.ts#L164) | `ProcessTerminal` | 终端 I/O |
| [packages/coding-agent/src/modes/interactive/tui-renderer.ts L22](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/modes/interactive/tui-renderer.ts#L22) | `createInteractiveTui()` | 选择屏幕类型 |

*05 pi-tui*

## 差分渲染

> **一句话结论** `requestRender()` 不立即渲染：同一 tick 内的请求被合并，两帧之间至少间隔 16ms；按键则走 `requestImmediateRender()` 立即出帧。regular 屏幕按行比较新旧两帧，只重写第一处到最后一处变化之间的行，并且整个写入包在同步输出序列里。

![渲染调度、帧准备与 regular 屏幕的 7 个判断](images/tui_render.svg)

渲染调度、帧准备与 regular 屏幕的 7 个判断

### 要点

- 宽度变化、高度变化（Termux 除外）、内容变短（开启 `clearOnShrink` 时）以及变化发生在视口上方时，会清屏重绘——终端滚动区里已经滚出去的行无法原地修改。
- 只删了行时不重写任何内容，只清掉尾部多出来的行。
- Kitty 图片占多行：变化区间会扩大到覆盖整张图，避免半张图残留。
- `TUI.fullRedraws` 记录全量重绘次数，可用来检查组件是否引起了不必要的重绘。

### 工作原理

1. 准备一帧：`render(width)` → `compositeOverlays()` → `extractCursorPosition()` → `applyLineResets()`。
2. 依次判断是否需要全量重绘（见图中 7 个判断）。
3. 否则移动光标到 `firstChanged`，逐行写到 `lastChanged`，每行先 `\x1b[2K` 清除。
4. 最后把硬件光标放到 `CURSOR_MARKER` 的位置。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/tui/src/tui.ts L565](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui.ts#L565) | `requestRender()` | 合并与节流 |
| [packages/tui/src/tui.ts L615](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui.ts#L615) | `MIN_RENDER_INTERVAL_MS` | 16ms |
| [packages/tui/src/tui.ts L1167](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui.ts#L1167) | `requestImmediateRender()` | 输入后立即渲染 |
| [packages/tui/src/tui-main-screen.ts L142](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui-main-screen.ts#L142) | `TuiMainScreen` | regular 屏幕 |
| [packages/tui/src/tui-main-screen.ts L351](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui-main-screen.ts#L351) | `doRender()` | 差分逻辑 |

*06 pi-tui*

## 两种屏幕：regular 与 fullscreen

> **一句话结论** regular（`TuiMainScreen`）把内容写进终端自己的滚动区，退出后历史仍在；fullscreen（`TuiAltScreen`）进入备用屏，自己管理滚动、鼠标、选择与搜索，每帧按屏幕行比较。pi-coding-agent 默认用 fullscreen，可在设置里改为 regular。

![regular 与 fullscreen 的对比及备用屏的一帧](images/tui_screens.svg)

regular 与 fullscreen 的对比及备用屏的一帧

### 要点

- 备用屏一帧依次经过：布局帧 → 搜索高亮 → 回到底部提示 → 覆盖层 → 选区 → 短暂提示 → 光标与行尾重置，最后只写变化的行。
- 备用屏开启鼠标报告（`?1000/?1002/?1003/?1004/?1006`），滚轮带加速，选择后可通过 OSC 52 复制。
- 布局用 `HStack` / `VStack` / `ScrollView`，支持 basis / grow / shrink；regular 屏幕不需要这些。

### 工作原理

1. `TuiAltScreen.start()` 写 `\x1b[?1049h` 进入备用屏并开启鼠标。
2. `doRender()` 调 `renderLayoutFrame(root, width, height)` 得到布局与行。
3. 与 `previousScreen` 逐行比较；尺寸变化时整屏重绘。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/tui/src/tui-alt-screen.ts L212](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui-alt-screen.ts#L212) | `TuiAltScreen` | fullscreen 屏幕 |
| [packages/tui/src/tui-alt-screen.ts L1705](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui-alt-screen.ts#L1705) | `doRender()` | 备用屏一帧 |
| [packages/tui/src/layout.ts L398](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/layout.ts#L398) | `renderLayoutFrame()` | 布局帧 |
| [packages/tui/src/wheel-scroll.ts L11](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/wheel-scroll.ts#L11) | `MAX_AUTO_LINES` | 滚轮加速上限 |
| [packages/coding-agent/src/core/settings-manager.ts L1275](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/settings-manager.ts#L1275) | `getTuiMode()` | 默认 fullscreen |

*07 pi-tui*

## 输入与按键

> **一句话结论** stdin 的原始字节先由 `StdinBuffer` 拼成完整的转义序列，再经过 `handleTerminalInput()` 的 8 个步骤——终端回复、输入监听器、调试键、覆盖层焦点修复、按键释放过滤——最后才交给获得焦点的组件。

![从 stdin 字节到组件的 8 步输入分发](images/tui_input.svg)

从 stdin 字节到组件的 8 步输入分发

### 要点

- 单独的 ESC 要等 10ms 才能确定是 Escape 键而不是序列开头；SSH 下默认 100ms，可用 `PI_TUI_ESC_TIMEOUT` 调整。
- 启动时请求 Kitty 键盘协议（flags 7）；终端不回复时改用 modifyOtherKeys，这样 shift+enter 等组合键仍可区分。
- 按键用语义 id 表示（`tui.input.submit`、`tui.editor.undo` …，共 47 个），默认键位可被用户覆盖。

### 工作原理

1. `ProcessTerminal.start()` 打开 raw 模式与括号粘贴，并发送协议查询。
2. `StdinBuffer` 输出完整序列；括号粘贴内容作为一整段交付。
3. `handleTerminalInput(data)` 走完 8 步，调用 `focused.handleInput(data)`，再立即渲染。
4. 组件里用 `getKeybindings().matches(data, id)` 或 `matchesKey(data, "ctrl+c")` 判断。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/tui/src/stdin-buffer.ts L24](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/stdin-buffer.ts#L24) | `StdinBuffer` | 序列重组 |
| [packages/tui/src/terminal.ts L150](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/terminal.ts#L150) | `resolveEscapeTimeoutMs()` | ESC 超时 |
| [packages/tui/src/tui.ts L1211](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui.ts#L1211) | `handleTerminalInput()` | 8 步分发 |
| [packages/tui/src/keys.ts L909](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/keys.ts#L909) | `matchesKey()` | 按键匹配 |
| [packages/tui/src/keybindings.ts L71](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/keybindings.ts#L71) | `TUI_KEYBINDINGS` | 默认键位 |
| [packages/tui/src/keybindings.ts L231](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/keybindings.ts#L231) | `KeybindingsManager` | 可覆盖的绑定 |

*08 pi-tui*

## 编辑器与自动补全

> **一句话结论** `Editor` 是一个完整的多行编辑器：状态是 `{ lines, cursorLine, cursorCol }`，配有快照式撤销、Emacs 风格的 kill ring、最多 100 条历史和大段粘贴折叠。`handleInput()` 按固定顺序尝试 13 类按键；自动补全由可替换的 `AutocompleteProvider` 提供。

![Editor 的状态、按键分支顺序与自动补全](images/tui_editor.svg)

Editor 的状态、按键分支顺序与自动补全

### 要点

- 超过 10 行或 1000 字符的粘贴显示为 `[paste #1 +42 lines]` 这样的标记，提交时再换回原文——编辑器本身保持轻量。
- 内置的 `CombinedAutocompleteProvider` 处理三种情况：行首 `/` 的斜杠命令（模糊匹配）、`@` 文件附件（用 fd 搜索，20ms 防抖）、Tab 路径补全。
- 光标前一个字符是 `\` 时，Enter 会删掉它并插入换行而不是提交——给不支持 shift+enter 的终端用。

### 工作原理

1. `handleInput(data)`：跳转模式 → 括号粘贴 → ctrl+c 交给上层 → 撤销 → 补全菜单 → … → 提交 → 插入字符。
2. 输入触发字符后调用 `provider.getSuggestions(lines, line, col, { signal })`，结果显示在 `SelectList` 中。
3. 确认后 `applyCompletion()` 返回新的文本与光标位置。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/tui/src/components/editor.ts L297](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/components/editor.ts#L297) | `Editor` | 编辑器 |
| [packages/tui/src/components/editor.ts L702](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/components/editor.ts#L702) | `handleInput()` | 按键分支顺序 |
| [packages/tui/src/components/editor.ts L1278](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/components/editor.ts#L1278) | `paste markers` | 粘贴折叠阈值 |
| [packages/tui/src/autocomplete.ts L269](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/autocomplete.ts#L269) | `AutocompleteProvider` | 补全接口 |
| [packages/tui/src/autocomplete.ts L301](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/autocomplete.ts#L301) | `CombinedAutocompleteProvider` | / · @ · 路径 |
| [packages/tui/src/kill-ring.ts L8](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/kill-ring.ts#L8) | `KillRing` | kill / yank |

*09 pi-tui*

## 覆盖层

> **一句话结论** `showOverlay(component, options)` 把一个组件画在其他内容之上并返回 `OverlayHandle`。位置由 9 个锚点、偏移、百分比 row/col 和边距决定；每帧在 `compositeOverlays()` 中按列拼进底层行。覆盖层组成一个栈，关闭时焦点回到打开前的组件。

![覆盖层选项、9 个锚点、合成步骤与焦点栈](images/tui_overlay.svg)

覆盖层选项、9 个锚点、合成步骤与焦点栈

### 要点

- 默认居中，宽度为 `min(80, 可用宽度)`；`width` / `maxHeight` / `row` / `col` 都接受数字或 `"50%"` 这样的百分比。
- `visible(w, h)` 每帧重新求值：终端变小时覆盖层可以自动隐藏，焦点也随之转移。
- `nonCapturing: true` 的覆盖层只显示、不抢焦点，适合状态提示。

### 工作原理

1. `showOverlay()` 记下当前焦点为 `preFocus`，把覆盖层压栈并聚焦（nonCapturing 除外）。
2. 每帧：筛选可见的 → 解析宽度 → `render(width)` 并截到 maxHeight → 用实际高度解析 row/col → `compositeLineAt()`。
3. `hide()` 出栈，焦点交给下一个可见覆盖层或 `preFocus`。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/tui/src/tui.ts L267](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui.ts#L267) | `OverlayOptions` | 位置与尺寸 |
| [packages/tui/src/tui.ts L322](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui.ts#L322) | `OverlayHandle` | 控制句柄 |
| [packages/tui/src/tui.ts L1371](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui.ts#L1371) | `resolveOverlayLayout()` | 布局计算 |
| [packages/tui/src/tui.ts L1506](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui.ts#L1506) | `compositeOverlays()` | 按列拼接 |
| [packages/tui/src/tui.ts L227](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui.ts#L227) | `OverlayAnchor` | 9 个锚点 |

*10 pi-tui*

## 终端能力

> **一句话结论** `ProcessTerminal` 在启动时协商能力（raw 模式、括号粘贴、Kitty 键盘协议或 modifyOtherKeys），运行中用 OSC 序列设置标题、进度和程序状态、查询前景/背景色。图片协议、真彩色和超链接按环境变量识别终端后决定，并可用 `PI_*` 环境变量覆盖。

![启动协商、输出序列与按终端识别的能力](images/tui_terminal.svg)

启动协商、输出序列与按终端识别的能力

### 要点

- 图片：kitty、ghostty、wezterm、warp 用 Kitty 图形协议，iTerm2 用自己的协议；tmux、screen 与其他终端不显示图片。
- 超链接（OSC 8）只在确认支持的终端里开启，否则 URL 会被吞掉；tmux 下会实际探测是否转发。
- DA 查询（`\x1b[c`）用作“查询结束”的哨兵：在它之前没收到 Kitty 回复，就说明终端不支持。

### 工作原理

1. `start(onInput, onResize)`：raw 模式 → `?2004h` → Kitty 查询 → DA。
2. `detectCapabilities()` 根据 `TERM_PROGRAM`、`KITTY_WINDOW_ID`、`TMUX` 等变量给出 images / trueColor / hyperlinks。
3. `stop()` 关闭各模式并恢复原来的 raw 状态。

### 关键文件 · v1.10.0

| 文件 | 符号 | 作用 |
| --- | --- | --- |
| [packages/tui/src/terminal.ts L86](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/terminal.ts#L86) | `Terminal` | 终端接口 |
| [packages/tui/src/terminal.ts L21](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/terminal.ts#L21) | `KITTY_KEYBOARD_PROTOCOL_QUERY` | Kitty 查询 |
| [packages/tui/src/terminal-image.ts L163](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/terminal-image.ts#L163) | `detectCapabilities()` | 能力识别 |
| [packages/tui/src/terminal-colors.ts L1](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/terminal-colors.ts#L1) | `terminal colours` | 颜色查询 |
| [packages/tui/src/program-status.ts L10](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/program-status.ts#L10) | `ProgramStatus` | OSC 7501 |

*11 pi-tui*

## 扩展点

**`Component`** 实现 render(width) 即可成为组件；可选 handleInput / handleMouse。

**`AutocompleteProvider`** 替换或组合补全来源。

**`KeybindingsManager`** 覆盖默认键位，或增加自己的按键 id。

**`showOverlay(component, options)`** 对话框、选择器、提示浮层。

**`addInputListener()`** 在组件之前拦截或改写输入。

**`Terminal`** 实现接口即可在非真实终端上运行（测试、虚拟终端）。

**`PI_IMAGE_PROTOCOL · PI_TRUE_COLOR · PI_HYPERLINKS`** 手动覆盖能力识别结果。

*12 pi-tui*

## 测试

> **一句话结论** 测试集中在按键解析、编辑器行为、差分渲染与覆盖层布局；大部分用虚拟终端断言实际输出的转义序列和屏幕内容。

| 测试文件 | 用例 |
| --- | --- |
| [packages/tui/test/editor.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/test/editor.test.ts) | 199 |
| [packages/tui/test/markdown.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/test/markdown.test.ts) | 114 |
| [packages/tui/test/terminal-image.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/test/terminal-image.test.ts) | 85 |
| [packages/tui/test/tui-alt-screen.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/test/tui-alt-screen.test.ts) | 75 |
| [packages/tui/test/stdin-buffer.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/test/stdin-buffer.test.ts) | 67 |
| [packages/tui/test/keys.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/test/keys.test.ts) | 64 |
| [packages/tui/test/autocomplete.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/test/autocomplete.test.ts) | 44 |
| [packages/tui/test/overlay-non-capturing.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/test/overlay-non-capturing.test.ts) | 44 |
| [packages/tui/test/tui-render.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/test/tui-render.test.ts) | 44 |
| [packages/tui/test/input.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/test/input.test.ts) | 43 |
| [packages/tui/test/terminal.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/test/terminal.test.ts) | 29 |
| [packages/tui/test/overlay-options.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/test/overlay-options.test.ts) | 26 |
| [packages/tui/test/wrap-ansi.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/test/wrap-ansi.test.ts) | 25 |
| [packages/tui/test/latex.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/test/latex.test.ts) | 20 |
| [packages/tui/test/word-navigation.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/test/word-navigation.test.ts) | 19 |
| [packages/tui/test/fuzzy.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/test/fuzzy.test.ts) | 18 |
| [packages/tui/test/layout.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/test/layout.test.ts) | 16 |
| [packages/tui/test/truncate-to-width.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/test/truncate-to-width.test.ts) | 16 |
| [packages/tui/test/bug-regression-isimageline-startswith-bug.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/test/bug-regression-isimageline-startswith-bug.test.ts) | 11 |
| [packages/tui/test/native-clipboard-linux.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/test/native-clipboard-linux.test.ts) | 10 |

另有 30 个测试文件未列出（共 50 个，1109 个用例）。

用例数 = 源码中 `it(` / `test(` 的出现次数（静态统计，不运行测试）。

*13 pi-tui*

## 交叉链接

### [coding-agent](https://pi-analysis-apv.pages.dev/blog/coding-agent/)

interactive 模式如何用 pi-tui 搭出整个界面

已完成

## 延伸

- [▶ 本包演示（10 页）](https://pi-analysis-apv.pages.dev/code/v1.10.0/packages/tui/slides.html)
- [GitHub · packages/tui · v1.10.0](https://github.com/earendil-works/pi/tree/v1.10.0/packages/tui)

---

# English

Terminal User Interface library with differential rendering for efficient text-based applications.

*9 diagrams · 14 min · [Interactive](https://pi-analysis-apv.pages.dev/code/v1.10.0/packages/tui/index.html) · [Blog](https://pi-analysis-apv.pages.dev/blog/tui/)*

| | |
| --- | --- |
| version | 1.10.0 |
| src files | 47 |
| src LOC | 20,613 |
| test files | 50 |
| test cases | 1,109 |
| export paths | 1 |

**Depends on** no internal deps **Used by** [coding-agent](https://pi-analysis-apv.pages.dev/blog/coding-agent/)

> **What this package is** `pi-tui` is a standalone terminal UI library: a component only implements `render(width): string[]`; the TUI renders the tree to lines and writes only what changed. It ships two screens (regular, which keeps scrollback, and fullscreen on the alternate screen), the Kitty keyboard protocol, overlays, a multi-line editor and autocomplete.

No internal pi dependencies; `pi-coding-agent`'s interactive mode is built on it. 20,613 lines of TypeScript and 18 built-in components; package.json has no exports map, the entry is `dist/index.js`.

*01 pi-tui*

## Module structure

> **Takeaway** Four blocks: terminal & input (`terminal.ts`, `stdin-buffer.ts`, `keys.ts`), the render core (`tui.ts` and the two screens), editing (`editor.ts` and autocomplete), and text & graphics (width maths, Markdown, LaTeX, terminal images). `components/` holds ready-to-use components.

![Four module groups and components/ (tags = lines)](images/tui_arch.svg)

Four module groups and components/ (tags = lines)

### Key points

- The largest file is `components/editor.ts`: multi-line editing, undo, the kill ring, history, paste folding and the completion menu all live there.
- `utils.ts`'s `visibleWidth()` / `truncateToWidth()` handle ANSI sequences and wide characters; every component relies on them to respect the width contract.
- `native-platform.ts` loads an optional native module (clipboard, modifier state); without it features degrade instead of failing.

### How it works

1. Create a `ProcessTerminal`, then a `TuiMainScreen` or `TuiAltScreen` on top of it.
2. `addChild()` components, `setFocus()` the input component, `start()`.
3. Call `requestRender()` after state changes; the TUI routes input to the focused component.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/tui/src/index.ts L193](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/index.ts#L193) | `export …` | package entry |
| [packages/tui/src/tui.ts L593](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui.ts#L593) | `TuiBase` | base of both screens |
| [packages/tui/src/terminal.ts L164](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/terminal.ts#L164) | `ProcessTerminal` | the real terminal |
| [packages/tui/src/utils.ts L328](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/utils.ts#L328) | `visibleWidth()` | visible width |
| [packages/tui/src/components/editor.ts L297](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/components/editor.ts#L297) | `Editor` | the largest component |

*02 pi-tui*

## Public API

> **Takeaway** package.json has no exports map — one entry, `dist/index.js`. `src/index.ts` re-exports 97 values and 87 types from 37 modules: components, the TUI and both screens, the terminal, keys and bindings, the editor interface, width helpers and images.

### Key exports

| Module | Key exports | Use |
| --- | --- | --- |
| [packages/tui/src/tui.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui.ts) | [`Container`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui.ts#L434) [`CURSOR_MARKER`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui.ts#L209) | component model |
| [packages/tui/src/tui-main-screen.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui-main-screen.ts) | [`TuiMainScreen`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui-main-screen.ts#L142) | regular screen |
| [packages/tui/src/tui-alt-screen.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui-alt-screen.ts) | [`TuiAltScreen`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui-alt-screen.ts#L212) | fullscreen screen |
| [packages/tui/src/terminal.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/terminal.ts) | [`ProcessTerminal`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/terminal.ts#L164) | the real terminal |
| [packages/tui/src/components/editor.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/components/editor.ts) | [`Editor`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/components/editor.ts#L297) | multi-line editor |
| [packages/tui/src/autocomplete.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/autocomplete.ts) | [`CombinedAutocompleteProvider`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/autocomplete.ts#L301) | / · @ · path completion |
| [packages/tui/src/keys.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/keys.ts) | [`matchesKey`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/keys.ts#L909) [`parseKey`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/keys.ts#L1344) | key recognition |
| [packages/tui/src/keybindings.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/keybindings.ts) | [`KeybindingsManager`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/keybindings.ts#L231) [`getKeybindings`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/keybindings.ts#L315) | bindings |
| [packages/tui/src/utils.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/utils.ts) | [`visibleWidth`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/utils.ts#L328) [`truncateToWidth`](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/utils.ts#L1269) | width helpers |

### Every index.ts export, by source module

**Show all 37 source modules** 97 values 87 types

| Source module | Value exports | Type exports |
| --- | --- | --- |
| `marked` | `Marked` | `Token` `Tokens` |
| [packages/tui/src/autocomplete.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/autocomplete.ts) | `CombinedAutocompleteProvider` | `AutocompleteItem` `AutocompleteProvider` `AutocompleteSuggestions` `SlashCommand` |
| [packages/tui/src/colors.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/colors.ts) | `backgroundAnsi` `colorToHex` `colorToOkhsl` `colorToOklch` `colorToRgb` `foregroundAnsi` `indexedColor` `mixColors` `okhslColor` `oklchColor` `parseColor` `rgbColor` `styleText` `styleTextWithAnsi` | `Color` `ColorMixSpace` `IndexedColor` `OkhslChannels` `OklchChannels` `OklchColorValue` `RgbColorValue` `TerminalColorMode` `TextAttributes` `TextStyle` |
| [packages/tui/src/components/box.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/components/box.ts) | `Box` | — |
| [packages/tui/src/components/cancellable-loader.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/components/cancellable-loader.ts) | `CancellableLoader` | — |
| [packages/tui/src/components/editor.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/components/editor.ts) | `Editor` | `EditorOptions` `EditorTheme` |
| [packages/tui/src/components/h-stack.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/components/h-stack.ts) | `HStack` | — |
| [packages/tui/src/components/image.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/components/image.ts) | `Image` `setImageTranscoder` | `ImageOptions` `ImageTheme` `ImageTranscoder` |
| [packages/tui/src/components/input.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/components/input.ts) | `Input` | — |
| [packages/tui/src/components/loader.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/components/loader.ts) | `Loader` | `LoaderIndicatorOptions` |
| [packages/tui/src/components/markdown.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/components/markdown.ts) | `Markdown` | `DefaultTextStyle` `MarkdownOptions` `MarkdownTheme` |
| [packages/tui/src/components/mouse-region.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/components/mouse-region.ts) | `MouseRegion` | `MouseRegionHandler` |
| [packages/tui/src/components/scroll-view.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/components/scroll-view.ts) | `ScrollView` | `ScrollViewOptions` `ScrollViewScrollbar` `ScrollViewScrollToOptions` |
| [packages/tui/src/components/select-list.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/components/select-list.ts) | `SelectList` | `SelectItem` `SelectListLayoutOptions` `SelectListTheme` `SelectListTruncatePrimaryContext` |
| [packages/tui/src/components/settings-list.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/components/settings-list.ts) | `SettingsList` | `SettingItem` `SettingsListTheme` |
| [packages/tui/src/components/spacer.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/components/spacer.ts) | `Spacer` | — |
| [packages/tui/src/components/text.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/components/text.ts) | `Text` | — |
| [packages/tui/src/components/truncated-text.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/components/truncated-text.ts) | `TruncatedText` | — |
| [packages/tui/src/components/v-stack.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/components/v-stack.ts) | `VStack` | `StackChild` `StackEntry` `StackEntryOptions` `StackOptions` |
| [packages/tui/src/editor-component.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/editor-component.ts) | — | `EditorComponent` |
| [packages/tui/src/fuzzy.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/fuzzy.ts) | `fuzzyFilter` `fuzzyMatch` | `FuzzyMatch` |
| [packages/tui/src/keybindings.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/keybindings.ts) | `getKeybindings` `getSelectPageIndex` `KeybindingsManager` `setKeybindings` `TUI_KEYBINDINGS` | `Keybinding` `KeybindingConflict` `KeybindingDefinition` `KeybindingDefinitions` `Keybindings` `KeybindingsConfig` |
| [packages/tui/src/keys.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/keys.ts) | `decodeKittyPrintable` `decodePrintableKey` `isKeyRelease` `isKeyRepeat` `isKittyProtocolActive` `Key` `matchesKey` `parseKey` `setKittyProtocolActive` | `KeyEventType` `KeyId` |
| [packages/tui/src/latex.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/latex.ts) | `renderLatex` | `RenderLatexOptions` |
| [packages/tui/src/native-platform.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/native-platform.ts) | `getNativeClipboard` | `NativeClipboard` |
| [packages/tui/src/oklab.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/oklab.ts) | `oklabToOkhslLightness` | — |
| [packages/tui/src/program-resume.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/program-resume.ts) | `formatProgramResume` `formatProgramResumeClear` `takeProgramResumeToken` | `ProgramResumeCommand` `ProgramResumeSender` |
| [packages/tui/src/program-status.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/program-status.ts) | `formatProgramStatus` | `ProgramStatus` |
| [packages/tui/src/stdin-buffer.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/stdin-buffer.ts) | `StdinBuffer` | `StdinBufferEventMap` `StdinBufferOptions` |
| [packages/tui/src/terminal.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/terminal.ts) | `isAppleTerminalSession` `ProcessTerminal` | `Terminal` |
| [packages/tui/src/terminal-colors.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/terminal-colors.ts) | `parseTerminalColorSchemeReport` | `RgbColor` `TerminalColorScheme` `TerminalColors` |
| [packages/tui/src/terminal-image.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/terminal-image.ts) | `allocateImageId` `calculateImageRows` `deleteAllKittyImages` `deleteKittyImage` `detectCapabilities` `encodeITerm2` `encodeKitty` `getCapabilities` `getCellDimensions` `getGifDimensions` `getImageDimensions` `getJpegDimensions` `getPngDimensions` `getTerminalColorMode` +8 | `CellDimensions` `ImageDimensions` `ImageProtocol` `ImageRenderOptions` `TerminalCapabilities` |
| [packages/tui/src/tui.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui.ts) | `Container` `CURSOR_MARKER` `compositeTuiLine` `isFocusable` `isViewportTUI` `renderFakeCursor` | `Component` `Focusable` `OverlayAnchor` `OverlayBounds` `OverlayHandle` `OverlayMargin` `OverlayOptions` `OverlayUnfocusOptions` `SizeValue` `TUI` +9 |
| [packages/tui/src/tui-alt-screen.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui-alt-screen.ts) | `TuiAltScreen` | `TuiAltScreenOptions` |
| [packages/tui/src/tui-main-screen.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui-main-screen.ts) | `TuiMainScreen` | `TuiMainScreenRenderState` |
| [packages/tui/src/utils.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/utils.ts) | `getOsc8LinkAtColumn` `replaceControlCharacters` `sliceByColumn` `stripTerminalSequences` `truncateToWidth` `visibleWidth` `wrapTextWithAnsi` | — |
| [packages/tui/src/wheel-scroll.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/wheel-scroll.ts) | — | `WheelScrollLines` |

Generated by parsing the `export { … } from` statements at build time.

*03 pi-tui*

## The component model

> **Takeaway** `Component` has one required render method: `render(width)` returns an array of strings, one per line. No virtual DOM, no layout tree — `Container` concatenates its children's lines, and the TUI diffs those lines.

![Interfaces, an example tree, the per-frame contract and built-in components](images/tui_component.svg)

Interfaces, an example tree, the per-frame contract and built-in components

### Key points

- No line may be wider than `width`; if one is, the TUI throws and writes `pi-tui-crash.log` instead of letting the terminal wrap and corrupt the screen.
- The focused component (`Focusable.focused = true`) emits a zero-width `CURSOR_MARKER` at the cursor; the TUI finds it, strips it and moves the hardware cursor there — so IME candidate windows appear in the right place.
- `SEGMENT_RESET` (reset style, close hyperlinks) is appended to every line, so styles never leak into the next line.
- `wantsKeyRelease` defaults to false: Kitty key-release events are filtered unless a component opts in.

### How it works

1. Implement `render(width)`: use `visibleWidth()` / `truncateToWidth()` so no line is too wide.
2. For input, implement `handleInput(data)` and test keys with `matchesKey(data, "ctrl+c")` and friends.
3. If you cache rendered output, implement `invalidate()`; the TUI calls it when the theme changes.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/tui/src/tui.ts L124](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui.ts#L124) | `Component` | component interface |
| [packages/tui/src/tui.ts L193](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui.ts#L193) | `Focusable` | focus |
| [packages/tui/src/tui.ts L209](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui.ts#L209) | `CURSOR_MARKER` | cursor marker |
| [packages/tui/src/tui.ts L434](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui.ts#L434) | `Container` | child concatenation |
| [packages/tui/src/tui.ts L545](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui.ts#L545) | `TUI` | TUI interface |

*04 pi-tui*

## TUI rendering

> **Takeaway** A pi-tui component only implements `render(width) → string[]`; the renderer batches requests, caps frames at one per 16 ms, and rewrites only changed lines.

This section keeps its first-edition diagram (formerly on the overview page), re-checked against v1.10.0.

![One frame, from keypress or event to terminal output](images/tui.svg)

One frame, from keypress or event to terminal output

### Key points

- `Container` composes children; optional `handleInput` / `handleMouse` handle input.
- Two screens: `TuiMainScreen` (main buffer, keeps scrollback) and `TuiAltScreen` (alternate-screen fullscreen).
- Built-in components: Editor, Input, Markdown, SelectList, Image, Loader, ScrollView, Stack and more.

### How it works

1. `ProcessTerminal` uses `StdinBuffer` to split batched input into complete key sequences for the focused component.
2. `requestRender()` coalesces on `process.nextTick`; `scheduleRender()` keeps frames ≥ `MIN_RENDER_INTERVAL_MS` (16 ms) apart; `force` renders immediately.
3. `TuiMainScreen.doRender()` composites overlays, diffs against `previousLines`, and writes only changed lines inside synchronized output (`CSI ?2026h`).

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/tui/src/tui.ts L124](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui.ts#L124) | `Component` | minimal component interface |
| [packages/tui/src/tui.ts L1150](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui.ts#L1150) | `requestRender()` | batching and throttling |
| [packages/tui/src/tui-main-screen.ts L142](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui-main-screen.ts#L142) | `TuiMainScreen` | differential rendering |
| [packages/tui/src/terminal.ts L164](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/terminal.ts#L164) | `ProcessTerminal` | terminal I/O |
| [packages/coding-agent/src/modes/interactive/tui-renderer.ts L22](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/modes/interactive/tui-renderer.ts#L22) | `createInteractiveTui()` | picks the screen type |

*05 pi-tui*

## Differential rendering

> **Takeaway** `requestRender()` does not render right away: requests in one tick are merged and frames are at least 16 ms apart; key presses use `requestImmediateRender()` for an immediate frame. The regular screen compares old and new frames line by line, rewrites only the lines from the first to the last change, and wraps the whole write in synchronized output.

![Render scheduling, frame preparation and the regular screen's seven checks](images/tui_render.svg)

Render scheduling, frame preparation and the regular screen's seven checks

### Key points

- A width change, a height change (except on Termux), shrinking content (with `clearOnShrink`) or a change above the viewport triggers a full redraw — lines already scrolled into the terminal's history cannot be edited in place.
- If lines were only deleted, nothing is rewritten; the extra tail lines are just cleared.
- Kitty images span several rows: the changed range widens to cover the whole image so no half-image remains.
- `TUI.fullRedraws` counts full redraws, handy for spotting components that cause needless redraws.

### How it works

1. Prepare a frame: `render(width)` → `compositeOverlays()` → `extractCursorPosition()` → `applyLineResets()`.
2. Check, in order, whether a full redraw is needed (the seven checks in the figure).
3. Otherwise move to `firstChanged` and write each line through `lastChanged`, clearing each with `\x1b[2K` first.
4. Finally place the hardware cursor where `CURSOR_MARKER` was.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/tui/src/tui.ts L565](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui.ts#L565) | `requestRender()` | coalesce and throttle |
| [packages/tui/src/tui.ts L615](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui.ts#L615) | `MIN_RENDER_INTERVAL_MS` | 16 ms |
| [packages/tui/src/tui.ts L1167](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui.ts#L1167) | `requestImmediateRender()` | render right after input |
| [packages/tui/src/tui-main-screen.ts L142](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui-main-screen.ts#L142) | `TuiMainScreen` | the regular screen |
| [packages/tui/src/tui-main-screen.ts L351](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui-main-screen.ts#L351) | `doRender()` | the diff logic |

*06 pi-tui*

## Two screens: regular and fullscreen

> **Takeaway** Regular (`TuiMainScreen`) writes into the terminal's own scrollback, so history survives exit; fullscreen (`TuiAltScreen`) switches to the alternate screen and manages scrolling, mouse, selection and search itself, diffing by screen row every frame. pi-coding-agent defaults to fullscreen; settings can switch it to regular.

![Regular vs fullscreen, and one alternate-screen frame](images/tui_screens.svg)

Regular vs fullscreen, and one alternate-screen frame

### Key points

- An alternate-screen frame goes through: layout frame → search highlights → jump-to-end pill → overlays → selection → flashes → cursor and line resets, then only changed rows are written.
- The alternate screen enables mouse reporting (`?1000/?1002/?1003/?1004/?1006`), accelerated wheel scrolling, and copy via OSC 52 after a selection.
- Layout uses `HStack` / `VStack` / `ScrollView` with basis / grow / shrink; the regular screen does without.

### How it works

1. `TuiAltScreen.start()` writes `\x1b[?1049h` to enter the alternate screen and enables the mouse.
2. `doRender()` calls `renderLayoutFrame(root, width, height)` for the layout and lines.
3. Compare row by row with `previousScreen`; redraw the whole screen when the size changes.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/tui/src/tui-alt-screen.ts L212](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui-alt-screen.ts#L212) | `TuiAltScreen` | the fullscreen screen |
| [packages/tui/src/tui-alt-screen.ts L1705](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui-alt-screen.ts#L1705) | `doRender()` | one alt-screen frame |
| [packages/tui/src/layout.ts L398](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/layout.ts#L398) | `renderLayoutFrame()` | layout frame |
| [packages/tui/src/wheel-scroll.ts L11](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/wheel-scroll.ts#L11) | `MAX_AUTO_LINES` | wheel acceleration cap |
| [packages/coding-agent/src/core/settings-manager.ts L1275](https://github.com/earendil-works/pi/blob/v1.10.0/packages/coding-agent/src/core/settings-manager.ts#L1275) | `getTuiMode()` | defaults to fullscreen |

*07 pi-tui*

## Input and keys

> **Takeaway** Raw stdin bytes are first assembled into whole escape sequences by `StdinBuffer`, then pass the eight steps of `handleTerminalInput()` — terminal replies, input listeners, the debug key, overlay focus repair, key-release filtering — before reaching the focused component.

![Eight-step input dispatch from stdin bytes to the component](images/tui_input.svg)

Eight-step input dispatch from stdin bytes to the component

### Key points

- A lone ESC needs 10 ms to be sure it is the Escape key rather than the start of a sequence; 100 ms over SSH, adjustable with `PI_TUI_ESC_TIMEOUT`.
- Start-up requests the Kitty keyboard protocol (flags 7); if the terminal stays silent it falls back to modifyOtherKeys so combos like shift+enter remain distinguishable.
- Keys are referred to by semantic ids (`tui.input.submit`, `tui.editor.undo` …, 47 in total), and users can override the default bindings.

### How it works

1. `ProcessTerminal.start()` enables raw mode and bracketed paste and sends the protocol queries.
2. `StdinBuffer` emits whole sequences; bracketed-paste content is delivered as one chunk.
3. `handleTerminalInput(data)` runs the eight steps, calls `focused.handleInput(data)`, then renders immediately.
4. Inside components, test with `getKeybindings().matches(data, id)` or `matchesKey(data, "ctrl+c")`.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/tui/src/stdin-buffer.ts L24](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/stdin-buffer.ts#L24) | `StdinBuffer` | sequence reassembly |
| [packages/tui/src/terminal.ts L150](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/terminal.ts#L150) | `resolveEscapeTimeoutMs()` | ESC timeout |
| [packages/tui/src/tui.ts L1211](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui.ts#L1211) | `handleTerminalInput()` | eight-step dispatch |
| [packages/tui/src/keys.ts L909](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/keys.ts#L909) | `matchesKey()` | key matching |
| [packages/tui/src/keybindings.ts L71](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/keybindings.ts#L71) | `TUI_KEYBINDINGS` | default bindings |
| [packages/tui/src/keybindings.ts L231](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/keybindings.ts#L231) | `KeybindingsManager` | overridable bindings |

*08 pi-tui*

## The editor and autocomplete

> **Takeaway** `Editor` is a full multi-line editor: its state is `{ lines, cursorLine, cursorCol }`, with snapshot undo, an Emacs-style kill ring, up to 100 history entries and folding of large pastes. `handleInput()` tries 13 kinds of keys in a fixed order; completions come from a swappable `AutocompleteProvider`.

![Editor state, key-branch order and autocomplete](images/tui_editor.svg)

Editor state, key-branch order and autocomplete

### Key points

- Pastes over 10 lines or 1000 characters show as markers like `[paste #1 +42 lines]` and expand back on submit — the editor itself stays light.
- The built-in `CombinedAutocompleteProvider` covers three cases: `/` slash commands at line start (fuzzy matched), `@` file attachments (searched with fd, 20 ms debounce), and Tab path completion.
- When the character before the cursor is `\`, Enter deletes it and inserts a newline instead of submitting — a workaround for terminals without shift+enter.

### How it works

1. `handleInput(data)`: jump mode → bracketed paste → ctrl+c to the parent → undo → completion menu → … → submit → insert text.
2. After a trigger character, `provider.getSuggestions(lines, line, col, { signal })` runs and results show in a `SelectList`.
3. On confirm, `applyCompletion()` returns the new text and cursor position.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/tui/src/components/editor.ts L297](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/components/editor.ts#L297) | `Editor` | the editor |
| [packages/tui/src/components/editor.ts L702](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/components/editor.ts#L702) | `handleInput()` | key-branch order |
| [packages/tui/src/components/editor.ts L1278](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/components/editor.ts#L1278) | `paste markers` | paste-fold threshold |
| [packages/tui/src/autocomplete.ts L269](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/autocomplete.ts#L269) | `AutocompleteProvider` | completion interface |
| [packages/tui/src/autocomplete.ts L301](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/autocomplete.ts#L301) | `CombinedAutocompleteProvider` | / · @ · paths |
| [packages/tui/src/kill-ring.ts L8](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/kill-ring.ts#L8) | `KillRing` | kill / yank |

*09 pi-tui*

## Overlays

> **Takeaway** `showOverlay(component, options)` draws a component on top of everything and returns an `OverlayHandle`. Position comes from nine anchors, offsets, percentage row/col and margins; every frame `compositeOverlays()` splices it into the base lines by column. Overlays form a stack, and closing one returns focus to whatever had it before.

![Overlay options, nine anchors, compositing and the focus stack](images/tui_overlay.svg)

Overlay options, nine anchors, compositing and the focus stack

### Key points

- Default: centred, width `min(80, available)`; `width` / `maxHeight` / `row` / `col` accept a number or a percentage such as `"50%"`.
- `visible(w, h)` is re-evaluated every frame: an overlay can hide itself on small terminals, and focus moves accordingly.
- A `nonCapturing: true` overlay shows without taking focus — good for status pop-ups.

### How it works

1. `showOverlay()` records the current focus as `preFocus`, pushes the overlay and focuses it (unless nonCapturing).
2. Each frame: filter visible → resolve width → `render(width)` cut to maxHeight → resolve row/col with the real height → `compositeLineAt()`.
3. `hide()` pops it; focus goes to the next visible overlay or `preFocus`.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/tui/src/tui.ts L267](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui.ts#L267) | `OverlayOptions` | position and size |
| [packages/tui/src/tui.ts L322](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui.ts#L322) | `OverlayHandle` | control handle |
| [packages/tui/src/tui.ts L1371](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui.ts#L1371) | `resolveOverlayLayout()` | layout maths |
| [packages/tui/src/tui.ts L1506](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui.ts#L1506) | `compositeOverlays()` | column splicing |
| [packages/tui/src/tui.ts L227](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/tui.ts#L227) | `OverlayAnchor` | nine anchors |

*10 pi-tui*

## Terminal capabilities

> **Takeaway** `ProcessTerminal` negotiates capabilities at start-up (raw mode, bracketed paste, Kitty keyboard protocol or modifyOtherKeys) and at run time uses OSC sequences for the title, progress, program status and fg/bg colour queries. Image protocol, truecolor and hyperlinks are decided by recognising the terminal from env vars, with `PI_*` overrides.

![Start-up negotiation, output sequences and per-terminal capabilities](images/tui_terminal.svg)

Start-up negotiation, output sequences and per-terminal capabilities

### Key points

- Images: kitty, ghostty, wezterm and warp use the Kitty graphics protocol, iTerm2 its own; tmux, screen and other terminals show no images.
- Hyperlinks (OSC 8) are enabled only where known to work, since otherwise the URL disappears; under tmux forwarding is actually probed.
- The DA query (`\x1b[c`) is the end-of-queries sentinel: no Kitty reply before it means no support.

### How it works

1. `start(onInput, onResize)`: raw mode → `?2004h` → Kitty query → DA.
2. `detectCapabilities()` derives images / trueColor / hyperlinks from `TERM_PROGRAM`, `KITTY_WINDOW_ID`, `TMUX` and similar variables.
3. `stop()` turns the modes off and restores the previous raw state.

### Key files · v1.10.0

| File | Symbol | Role |
| --- | --- | --- |
| [packages/tui/src/terminal.ts L86](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/terminal.ts#L86) | `Terminal` | terminal interface |
| [packages/tui/src/terminal.ts L21](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/terminal.ts#L21) | `KITTY_KEYBOARD_PROTOCOL_QUERY` | Kitty query |
| [packages/tui/src/terminal-image.ts L163](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/terminal-image.ts#L163) | `detectCapabilities()` | capability detection |
| [packages/tui/src/terminal-colors.ts L1](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/terminal-colors.ts#L1) | `terminal colours` | colour queries |
| [packages/tui/src/program-status.ts L10](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/src/program-status.ts#L10) | `ProgramStatus` | OSC 7501 |

*11 pi-tui*

## Extension points

**`Component`** Implement render(width) to be a component; handleInput / handleMouse are optional.

**`AutocompleteProvider`** Replace or combine completion sources.

**`KeybindingsManager`** Override default bindings or add your own key ids.

**`showOverlay(component, options)`** Dialogs, pickers, pop-ups.

**`addInputListener()`** Intercept or rewrite input before components see it.

**`Terminal`** Implement the interface to run on something other than a real terminal (tests, virtual terminals).

**`PI_IMAGE_PROTOCOL · PI_TRUE_COLOR · PI_HYPERLINKS`** Manually override capability detection.

*12 pi-tui*

## Tests

> **Takeaway** Tests concentrate on key parsing, editor behaviour, differential rendering and overlay layout; most assert the actual escape sequences and screen contents on a virtual terminal.

| Test file | cases |
| --- | --- |
| [packages/tui/test/editor.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/test/editor.test.ts) | 199 |
| [packages/tui/test/markdown.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/test/markdown.test.ts) | 114 |
| [packages/tui/test/terminal-image.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/test/terminal-image.test.ts) | 85 |
| [packages/tui/test/tui-alt-screen.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/test/tui-alt-screen.test.ts) | 75 |
| [packages/tui/test/stdin-buffer.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/test/stdin-buffer.test.ts) | 67 |
| [packages/tui/test/keys.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/test/keys.test.ts) | 64 |
| [packages/tui/test/autocomplete.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/test/autocomplete.test.ts) | 44 |
| [packages/tui/test/overlay-non-capturing.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/test/overlay-non-capturing.test.ts) | 44 |
| [packages/tui/test/tui-render.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/test/tui-render.test.ts) | 44 |
| [packages/tui/test/input.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/test/input.test.ts) | 43 |
| [packages/tui/test/terminal.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/test/terminal.test.ts) | 29 |
| [packages/tui/test/overlay-options.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/test/overlay-options.test.ts) | 26 |
| [packages/tui/test/wrap-ansi.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/test/wrap-ansi.test.ts) | 25 |
| [packages/tui/test/latex.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/test/latex.test.ts) | 20 |
| [packages/tui/test/word-navigation.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/test/word-navigation.test.ts) | 19 |
| [packages/tui/test/fuzzy.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/test/fuzzy.test.ts) | 18 |
| [packages/tui/test/layout.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/test/layout.test.ts) | 16 |
| [packages/tui/test/truncate-to-width.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/test/truncate-to-width.test.ts) | 16 |
| [packages/tui/test/bug-regression-isimageline-startswith-bug.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/test/bug-regression-isimageline-startswith-bug.test.ts) | 11 |
| [packages/tui/test/native-clipboard-linux.test.ts](https://github.com/earendil-works/pi/blob/v1.10.0/packages/tui/test/native-clipboard-linux.test.ts) | 10 |

30 more test files not listed (50 files, 1109 cases in total).

Cases = occurrences of `it(` / `test(` in the source (static count; tests were not run).

*13 pi-tui*

## Cross-links

### [coding-agent](https://pi-analysis-apv.pages.dev/blog/coding-agent/)

how interactive mode builds the whole UI on pi-tui

Done

## Also see

- [▶ Package slides (10)](https://pi-analysis-apv.pages.dev/code/v1.10.0/packages/tui/slides.html)
- [GitHub · packages/tui · v1.10.0](https://github.com/earendil-works/pi/tree/v1.10.0/packages/tui)
