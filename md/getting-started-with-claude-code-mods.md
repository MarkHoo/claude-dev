# Claude Code mods 入门

从空文件夹构建你的第一个 Claude Code 扩展，然后看看 API 还能做些什么。

- 作者：Addy Osmani（技术团队成员）
- 发布日期：2026-10-01
- URL：<https://claude.dev/blog/getting-started-with-claude-code-mods/>

---

mod 是一个在你的 [Claude Code](https://claude.com/product/claude-code) 会话中运行的小型 JavaScript 或 TypeScript 文件。它可以监听正在发生的情况、改变 Claude Code 的行为，或在终端或桌面应用中绘制自己的 UI。你无需学习 API 就能试用一个 mod。运行 `claude`，然后描述你想要的 mod。出现提示时允许热重载，mod 就会在回合结束时显示出来。

Claude Code 已经允许你大幅调整其行为方式：设置、权限规则、斜杠命令、技能以及状态行。模组则更进一步：它们可以改写或替换 Claude Code 的行为，并绘制自定义 UI。在底层，模组是随插件一起提供的钩子，每个模组都能实时看到你会话中的每一个事件。

这让 mods 成为让 Claude Code 适配你工作方式的一种方式：你可以添加一个随时查看的读数面板，在那些让你不放心的命令前设置防护，或者按自己阅读变更的习惯构建一个审查视图。

本指南将从一个空文件夹开始构建一个 **Token Weather** mod：它会把上下文窗口的实时预测绘制在提示词上方，代码大约 80 行。随后，我们将浏览两个更大的 mod，**Blast Radius** 和 **Replay Theater**，展示 API 还能做些什么。这三个 mod 的完整代码都在 [anthropics/claude-code-playground](https://github.com/anthropics/claude-code-playground/tree/main/claude-code/mods) 中。

[视频（终端）：Token Weather、Blast Radius 和 Replay Theater 在单个终端会话中依次呈现](../media/getting-started-with-claude-code-mods/a4e8983c1c68c9549dbf74a7478c8e2b7932e65d881a978d51a5191e2c7ce5ac.mp4) — 深色终端中三个演示之间的标题卡：Token Weather 的等级条从 Clear（18%）一路升至 Storm（81%），Blast Radius 展示 rm -rf build 及其将删除的 9 个文件，Replay Theater 逐步演示将 greet 重命名为 welcome。

[视频（桌面版）：Token Weather、Blast Radius 和 Replay Theater 在桌面版 Claude Code 中依次展示](../media/getting-started-with-claude-code-mods/22d3a880ab0b467434221682c05a569487d8d5c5adb91de208ef24242d36662d.mp4) —— Claude 桌面应用浅色主题 Code 标签页中，同样这三个演示之间的标题卡：Token Weather 的色带从 10% 的 Clear 一路攀升至 77% 的 Storm，Blast Radius 卡片列出 rm -rf build 会删除的 9 个文件，Replay Theater 则逐步演示将 greet 重命名为 welcome。

[视频：随着上下文窗口被填满，Token Weather 的状态条变化：18% 时晴朗，67% 时有阵雨，81% 时有风暴](../media/getting-started-with-claude-code-mods/1ee841af92c8762c69891048acf16f04442067349d5ae9715970324039765ca0.mp4) — 一条单行终端状态条，在三种预报之间循环切换：晴朗用黄色太阳表示，阵雨用蓝色雨伞表示，风暴用粉色闪电表示，每一项都显示各自的 token 数（满额 200k）和一个显示最近几轮的小型柱状图。

**Claude Code 2.1.287 或更高版本。** 模组默认启用，因此无需额外开启任何设置。每次 Claude Code 加载某个模组时，都会将针对你的构建的类型声明写入该模组的 `.claude-plugin/types/` 文件夹，这些声明就是你所用版本的权威依据。

## 模组的工作原理 {#how-a-mod-works}

mod 是一种 Claude Code 插件，其行为由 JavaScript 或 TypeScript 模块实现：

- 该文件夹是一个普通插件，带有 `.claude-plugin/plugin.json` 清单。
- `hooks/hooks.json` 指定 `modules` 下的一个模块。
- 该模块导出 `register(on, options)`。在其中，`on(event, matcher?, hook)` 添加一个钩子。

每个钩子都具有相同的结构：

```javascript
on("tool.call", { tool: "Bash" }, async ($, e, next) => {
  // $    the mods API: ui, session, state, store, fs, process, clock, http, tool, command, model, ...
  // e    this event's input, as plain data
  // next passes e to the other plugins and then to Claude Code's own behavior
  return next(e);
});
```

钩子像中间件一样形成一条链。你的钩子运行，`next(e)` 将事件交给下一个插件，在链条末端，Claude Code 会照常执行它本来就要执行的操作。钩子可以执行以下三种操作之一：

*图：事件先经过你的钩子，再经过其他插件，最后到达 Claude Code。每一方都会调用 next(e) 将其继续传递，结果再沿原路返回。作出响应的钩子会直接返回，而不调用 next。*

| 动作 | 方式 | 示例 |
| ----------- | ---------------------------------------------- | ------------------------------------------------------- |
| **观察** | `const r = await next(e); /* look */ return r` | 记录每一次文件编辑。在每一轮之后读取一次读数。 |
| **重写** | `return next({ ...e, command: safer })` | 改变链路后续部分所看到的内容。 |
| **回答** | `return { deny: "…" }`，不调用 `next` | 拒绝工具调用。由你自己提供命令或工具。 |

这些事件涵盖工具调用、提交的提示词、轮次的开始和结束、会话的开始和结束、斜杠命令以及 `ui.render`：界面绘制时的每一部分。该模块运行在自己的沙箱中，没有 DOM，也没有 Node，因此它外部的一切都要经由 `$`。

**这与设置钩子有何不同。** [设置钩子](https://claude.com/resources/articles/how-to-configure-hooks) 会为每个事件运行一个 shell 命令，并通过 stdin 和 stdout 传递 JSON。mod 只加载一次，并在会话期间持续存在。它可以保留状态、绘制随事件更新的 UI，并回调 Claude Code：打开窗格、运行进程、注册斜杠命令，或注册模型可以调用的工具。

**Claude Code 自己也在使用它们。** Claude Code 自己的部分功能也是以 mod 形式实现的，包括 AGENTS.md 支持以及对话旁边的 `/diff` 窗格。它们的源代码和测试位于公开仓库 [anthropics/claude-code](https://github.com/anthropics/claude-code) 的 `mods/` 路径下，因此你可以从中了解团队是如何构建它们的。

## 构建你的第一个模组：Token Weather {#build-your-first-mod-token-weather}

Token Weather 会在每轮对话后读取上下文窗口的占用情况，并在提示符上方绘制一行内容：天气图标、百分比、窗口内已使用的 token 数、最近几轮的小图表，以及上一轮新增了多少。

| 已用       | 预测           |
| ---------- | -------------- |
| 低于 25%  | ☀ 晴        |
| 25–49%     | ☁ 多云       |
| 50–74%     | ☂ 阵雨      |
| 75–89%     | ☇ 风暴        |
| 90% 及以上 | ↯ 即将压缩 |

来看一个真实会话中的情况：每一轮都会读取更多文件，状态条也随之从 ☀ Clear 填充到 ☂ Showers，再到 ☇ Storm：

[视频（终端）：完整终端会话中三个回合的 Token Weather：占 200k 窗口的 18%，随后为 67%，再到 81%](../media/getting-started-with-claude-code-mods/eccd73c962a5b22578cf5bfd4fa214f6ecd9e602a1cb8df519db737b99932f05.mp4) — 一个深色终端窗口，每一回合都让 Claude 读取更多 Python 文件，而提示词上方的色带从黄色的 Clear 变为蓝色的 Showers，再变为粉色的 Storm。

[视频（桌面端）：三轮对话中 Claude Code 桌面端的 Token Weather：占 200k 窗口的比例依次为 10%、54% 和 77%](../media/getting-started-with-claude-code-mods/96e98ae4d0f6fe3369dbd264e7764764e7b288eeab5b5c246b2acf8c414c235a.mp4) —— Claude 桌面应用的浅色 Code 标签页，其中每一轮都要求 Claude 读取更多气象站服务内容、其日志和读数，然后是测试代码；提示框上方的色带则从黄色的 Clear 变为蓝色的 Showers，再变为粉色的 Storm。

### 捷径：让 Claude 来构建它 {#the-shortcut-let-claude-build-it}

你可以跳过这六个步骤。Claude Code 知道如何编写模组，因此你只需描述想要的模组，让它来完成工作。使用 `claude` 启动会话，并粘贴下面的提示词：

```text
Make me a Claude Code mod called token-weather: a live forecast of my context window, shown in the band above the prompt.

What it should show, on one line:
- A weather icon and word for how full the context window is: under 25% ☀ Clear (yellow), 25–49% ☁ Cloudy (cyan), 50–74% ☂ Showers (blue), 75–89% ☇ Storm (magenta), 90% and up ↯ Compact soon (red).
- The percentage used, then the tokens used out of the window, like "134.4k / 200k".
- A small chart of the last 12 turns, drawn with ▁▂▃▄▅▆▇█.
- How much the last turn added, like "▲ +98.3k last turn".

It should update after every turn.
```

Claude 会询问一次是否为本次会话开启热重载。同意后，当 Claude 完成本轮回复时，横幅会出现在提示符上方。从那以后，每次更改都会就地重载，因此你可以继续提出调整要求（“让 Storm 从 70% 开始”“在末尾加上美元成本”），并观察横幅变化。该模组只会在本次会话中加载，其文件夹稍后会被清理，因此若要保留它，请将该文件夹复制出来，然后像安装其他插件一样安装它（[第 6 步](../posts/getting-started-with-claude-code-mods/#step-6-share-it)）。

注意，提示词只描述你希望看到的内容。你无需了解 API 也能撰写一个提示词。Claude Code 内置的 mod 编写指南会说明具体做法：状态应保存在哪里才能在重新加载后继续保留、如何使用 `claude plugin validate` 检查插件，以及应该挂钩哪些事件。修改 “它应该显示什么” 这些行，它就变成了你的 mod，而不是我们的。

如果你更想先看看它是如何搭建的，或者想检查 Claude 写了什么，请继续阅读。

### 第 1 步：创建文件夹 {#step-1-create-the-folder}

请检查你的 Claude Code 版本是否足够新：

```shell
claude --version   # 2.1.287 or later
```

创建此布局：

```text
token-weather/
├── .claude-plugin/
│   ├── plugin.json
│   └── types/            (written by Claude Code when it loads the mod)
├── hooks/
│   ├── hooks.json
│   └── token-weather.mjs
├── types/
│   └── index.d.ts        (added in step 3)
└── tests/
    └── token-weather.test.ts   (added in step 5)
```

`.claude-plugin/plugin.json` 是一个标准的插件清单：

```json
{
  "name": "token-weather",
  "version": "0.1.0",
  "description": "A live forecast of the context window, drawn above the prompt.",
  "author": { "name": "You" }
}
```

`hooks/hooks.json` 指向该模块。每个 mod 恰好有一个：

```json
{
  "modules": ["./token-weather.mjs"]
}
```

### 第 2 步：绘制一些内容 {#step-2-draw-something}

紧贴输入框上方的横条是一个名为 `AbovePrompt` 的组件。Claude Code 本身不会在那里绘制任何内容，因此它是个不错的首个切入点。挂接其 `ui.render` 事件，并返回一棵元素树：

```javascript
// hooks/token-weather.mjs
export function register(on) {
  on("ui.render", { component: "AbovePrompt" }, ($, e, next) => {
    const { Box, Text } = $.ui.resolve(e);
    return Box({
      paddingX: 1,
      children: [Text({ color: "yellow", bold: true, children: "☀  Clear skies" })],
    });
  });
}
```

这些元素并不是全局变量。`$.ui.resolve(e)` 会返回当前正在绘制的界面所对应的构造函数，因为 Claude Code 绘制的每个界面所支持的集合都略有不同。JSX 同样适用，并使用 `h` 作为工厂函数。

启动一个已加载插件的会话：

```shell
claude --plugin-dir ./token-weather
```

提示输入框上方会显示“☀ 晴空”。保持会话打开。系统会监视该文件夹，因此每次保存都会就地重新加载模块，无需重启。这种快速反馈循环，正是让编写模组充满乐趣的主要原因。

**提示：** 一旦你摸清了结构，就按照 [快捷方式](../posts/getting-started-with-claude-code-mods/#the-shortcut-let-claude-build-it) 的方式向 Claude 描述下一个改动。它会将插件写入一个文件夹，使插件在同一会话中热重载。

### 第 3 步：读取实数并将其保留在 `$.state` 中 {#step-3-read-real-numbers-and-keep-them-in-state}

`$.session.usage()` 返回与状态行相同的数值。`context.tokens` 是生成上一次回复时使用的输入，`context.window` 是模型的上下文窗口，`context.percent` 是二者之比（前者除以后者）。该调用不产生费用：只有当你请求 `breakdown` 时，它才会发送一次 token 计数请求。

会话开始时以及每一轮之后各获取一次读数：

```javascript
on("session.start", async ($, e, next) => {
  const result = await next(e);
  await takeReading($);
  return result;
});

on("turn.complete", async ($, e, next) => {
  const result = await next(e);
  if (!e.agentId) {
    await takeReading($); // main-loop turns only, not subagents
  }
  return result;
});
```

两个钩子都会先调用 `next(e)`，然后再进行观察。两者都不会改变实际发生的情况。

**读数的保存位置。** 模块级的 `let readings = []` 看起来像是显而易见的选择，但热重载实际上是一次全新加载：`register` 会再次运行，`session.start` 会再次触发，而模块变量会被重置。应将历史记录放到 `$.state` 中。它会在整个会话期间在宿主中保存命名值，并且这些值能在重载后继续存在。

```javascript
// Held by the host, so the history survives a hot reload of this file.
const readings = { plugin: "token-weather", key: "readings" };

async function takeReading($) {
  const { context } = await $.session.usage();
  if (!context?.window) return;
  const tokens = context.tokens ?? 0;
  const percent = context.percent ?? Math.round((tokens / context.window) * 100);
  const { value: history = [] } = await $.state.get(readings);
  await $.state.set(readings, [...history, { tokens, window: context.window, percent }].slice(-HISTORY));
}
```

状态值在插件的**类型契约**中声明，该契约是清单指向的一个小型 `.d.ts` 文件。添加 `types/index.d.ts`：

```typescript
export type TokenWeatherReading = { tokens: number; window: number; percent: number };

declare module "claude-code" {
  interface PluginState {
    "token-weather": { readings: TokenWeatherReading[] };
  }
}
```

然后将 `"types": "./types/index.d.ts"` 添加到 `plugin.json`。如果跳过这一步，`claude plugin validate` 会报错并阻止你继续，错误中会指明修复方法：`token-weather.readings is not declared: the manifest's types contract must name it in interface PluginState { … }`。

作为回报，你会自动获得重绘。在渲染 hook 运行期间创建的 `$.state.get` 会让该绘制订阅更新，因此之后每次 `$.state.set` 都会重绘该条带。你无需调用 `$.ui.invalidate`。

### 第 4 步：绘制预测结果 {#step-4-draw-the-forecast}

下面是完整的模块：

```javascript
// Token Weather: a live forecast of the context window, above the prompt.

const HISTORY = 12;
const BARS = "▁▂▃▄▅▆▇█";
const FORECAST = [
  { upTo: 25, icon: "☀", word: "Clear", color: "yellow" },
  { upTo: 50, icon: "☁", word: "Cloudy", color: "cyan" },
  { upTo: 75, icon: "☂", word: "Showers", color: "blue" },
  { upTo: 90, icon: "☇", word: "Storm", color: "magenta" },
  { upTo: Infinity, icon: "↯", word: "Compact soon", color: "red" },
];

// Held by the host, so the history survives a hot reload of this file.
const readings = { plugin: "token-weather", key: "readings" };

export function register(on) {
  on("session.start", async ($, e, next) => {
    const result = await next(e);
    await takeReading($);
    return result;
  });

  on("turn.complete", async ($, e, next) => {
    const result = await next(e);
    if (!e.agentId) {
      await takeReading($); // main-loop turns only, not subagents
    }
    return result;
  });

  on("ui.render", { component: "AbovePrompt" }, async ($, e, next) => {
    const { value: history = [] } = await $.state.get(readings);
    if (e.props.hasSurvey || history.length === 0) {
      return next(e);
    }
    const { Box, Text } = $.ui.resolve(e);
    return band(Box, Text, history, e.props.bodyColumns);
  });
}

async function takeReading($) {
  const { context } = await $.session.usage();
  if (!context?.window) return;
  const tokens = context.tokens ?? 0;
  const percent = context.percent ?? Math.round((tokens / context.window) * 100);
  const { value: history = [] } = await $.state.get(readings);
  await $.state.set(readings, [...history, { tokens, window: context.window, percent }].slice(-HISTORY));
}

function band(Box, Text, history, columns) {
  const now = history[history.length - 1];
  const f = FORECAST.find((b) => now.percent < b.upTo);
  const parts = [
    Text({ color: f.color, bold: true, children: `${f.icon}  ${f.word}` }),
    Text({ children: `  ${now.percent}% of context` }),
    Text({ dimColor: true, children: `  ${short(now.tokens)} / ${short(now.window)}` }),
  ];
  if (columns >= 60) {
    parts.push(Text({ dimColor: true, children: "   last turns " }));
    parts.push(Text({ color: f.color, children: sparkline(history) }));
    if (history.length > 1) {
      parts.push(Text({ dimColor: true, children: trend(history) }));
    }
  }
  return Box({ flexDirection: "row", paddingX: 1, children: parts });
}

function sparkline(history) {
  const top = Math.max(...history.map((r) => r.tokens), 1);
  return history.map((r) => BARS[Math.floor((r.tokens / top) * (BARS.length - 1))]).join("");
}

function trend(history) {
  const delta = history[history.length - 1].tokens - history[history.length - 2].tokens;
  if (delta === 0) return "  steady";
  return delta > 0 ? `  ▲ +${short(delta)} last turn` : `  ▼ ${short(-delta)} last turn`;
}

function short(n) {
  if (n >= 1_000_000) return `${+(n / 1_000_000).toFixed(1)}M`;
  if (n >= 1_000) return `${+(n / 1_000).toFixed(1)}k`;
  return String(n);
}
```

有三个细节值得借鉴到你自己的 mod 中：

- **组件的 props 定义在 `e.props` 上。** `hasSurvey` 表示某个问卷需要这条带区，因此 hook 通过 `next(e)` 让出该带区。`bodyColumns` 是该带区的实际宽度；当某个面板停靠在对话记录旁边时，该带区会比终端窄。按这个宽度设置组件树的尺寸。只有 `e.component`、`e.surface`、`e.requestId` 和 `e.viewport` 位于 `e` 的顶层。
- **没有内容可绘制时，直接跳过。** 返回 `next(e)` 会将该带区的使用权交还给 Claude Code 和其他 mods。
- **使用单宽符号，而不是 emoji。** ☀ ☁ ☂ ☇ ↯ 在每种终端字体中都能对齐。

保存文件后，正在运行的会话就会识别到它。经过几轮读取大文件的对话后，状态条会从 Clear 变为 Showers，再变为 Storm，就像本节开头的录制内容中所示。

### 第 5 步：验证并测试 {#step-5-validate-and-test}

`claude plugin validate` 会以与 Claude Code 读取时相同的方式读取清单文件和模块源码，并报告该模块挂钩和调用的内容：

```text
$ claude plugin validate ./token-weather
  > types ./types/index.d.ts declares state: token-weather.readings
  > ./token-weather.mjs hooks: session.start, turn.complete, ui.render{component=AbovePrompt}
  > ./token-weather.mjs calls: $.session.usage (via takeReading), $.state.get, $.state.set (via takeReading), $.ui.resolve
  > ./token-weather.mjs state writes: token-weather.readings
  > ./token-weather.mjs state reads: token-weather.readings
√ Validation passed
```

`claude plugin test` 会在真实的 Claude Code 运行时上执行插件的 `*.test.ts` 文件。测试通过 `on` 注册的钩子会在链中的 mod *之后*运行，并桩化 Claude Code 本应返回的内容，因此你可以精确控制 `$.session.usage()` 返回什么：

```typescript
// tests/token-weather.test.ts
import { describe, expect, test } from "claude-code/testing";

describe("token-weather", () => {
  test("the band follows the context window", async ($, on) => {
    // Hooks registered here run after the mod and stub what Claude Code would answer.
    let tokens = 36_100;
    on("session.start", ($, e) => ({ cwd: e.cwd }));
    on("session.usage", () => ({
      value: { startedAt: 0, rateLimits: [], context: { tokens, window: 200_000, percent: Math.round(tokens / 2_000) } },
    }));
    on("turn.complete", () => ({ text: "" }));

    await $.session.start({ surface: "terminal", isInteractive: true, cwd: "/work" } as any);
    const ui = await $.ui.mount({
      plugin: "token-weather",
      surface: "terminal",
      component: "AbovePrompt",
      props: { hasSurvey: false, isWorking: false, maxRows: 10, bodyColumns: 120 },
    } as any);
    expect(await ui.find({ type: "Text", text: /Clear/ })).toBeDefined();

    tokens = 134_400;
    await $.turn.complete({ reason: "answer", answer: "ok", durationMs: 1 } as any);
    expect(await ui.find({ type: "Text", text: /Showers/ })).toBeDefined();
    expect(await ui.find({ type: "Text", text: /67% of context/ })).toBeDefined();
    expect(await ui.find({ type: "Text", text: /▲ \+98\.3k last turn/ })).toBeDefined();
    await ui.unmount();
  });
});
```

```text
$ claude plugin test ./token-weather
(pass) token-weather > the band follows the context window
 1 pass
 0 fail
```

该测试还会检查第 3 步中的重绘行为。该条带会在 `turn.complete` 后更新，而模组从未请求重绘。

### 第 6 步：分享它 {#step-6-share-it}

模组是一种插件，因此它的发布方式也相同。将其放入一个市场中；这个市场可以简单到只是一个带有 `.claude-plugin/marketplace.json` 的文件夹：

```json
{
  "name": "my-mods",
  "owner": { "name": "You" },
  "plugins": [{ "name": "token-weather", "source": "./token-weather" }]
}
```

```shell
claude plugin marketplace add ./my-mods
claude plugin install token-weather@my-mods --scope user
```

要将你的版本与已完成版本进行比较，请参阅 anthropics/claude-code-playground 中的 [完整的 Token Weather mod](https://github.com/anthropics/claude-code-playground/tree/main/claude-code/mods/token-weather)。

## 分享你的模组 {#sharing-your-mod}

mod 是 Claude Code 插件，因此你可以像分享其他任何插件一样分享它，不需要额外学习。把这个 mod 放进一个包含 marketplace 文件的 GitHub 仓库，该仓库就会成为你的 marketplace。任何人都可以从中安装，你也可以通过一次普通的 push 来更新它。

在 Claude Code 中，安装只需三条命令：

```text
/plugin marketplace add your-org/my-mods
/plugin install token-weather@my-mods
/reload-plugins
```

重新加载后，模组会启动。如果没有出现，请重启 Claude Code。

mod 是在你的机器上、在 Claude Code 内部运行的代码，具有与 Claude Code 相同的访问权限，并且由其发布者而非 Anthropic 编写。因此，安装 mod 时要像安装包一样：先阅读仓库，并且只安装来自你信任之人的 mod。在你运行命令之前，不会安装任何内容。

Claude 目录接受包含 mod 的插件，你可以在 [claude.ai/directory/manage](https://claude.ai/directory/manage) 提交你的插件，这样人们无需你分享链接也能找到它。

## 另外两个模组 {#two-more-mods}

Token Weather 只负责观察和绘制。接下来的两个模组则会介入事件、打开窗格并接收输入。

两者的完整代码都在 anthropics/claude-code-playground 中：[Blast Radius](https://github.com/anthropics/claude-code-playground/tree/main/claude-code/mods/blast-radius) 和 [Replay Theater](https://github.com/anthropics/claude-code-playground/tree/main/claude-code/mods/replay-theater)，每个项目都附有 README，说明它是如何构建的。

### 影响范围：在执行有风险的命令之前，先查看它会改动哪些内容 {#blast-radius-see-what-a-risky-command-would-change-before-it-runs}

当 Claude 使用 `rm -rf`、`git reset --hard`、`git clean`、强制推送或数据库迁移来调用 Bash 时，Blast Radius 会拦截这次调用。它会判断该命令会影响哪些内容，并打开一个包含 **Proceed** 和 **Cancel** 的窗格。按 `2`，Claude 会收到一条附带原因的拒绝信息。按 `1`，命令会按原样执行。

[视频（终端）：Blast Radius 拦截 rm -rf build，并列出它将删除的 9 个文件（1.1 MB）。Cancel 拒绝执行；第二次尝试时，Proceed 执行了该命令。](../media/getting-started-with-claude-code-mods/75748f2aa5232025acdbe254ddea99a0b573152035fd289437d2953b8f6061e7.mp4) — 一个深色终端，Claude 被要求删除 build 文件夹，带黄色边框的 Blast Radius 窗格显示命令，列出将删除的 build/ 下的文件，并提供带编号的 Proceed 和 Cancel 选项。

[视频（桌面端）：在桌面端，Blast Radius 会暂停 rm -rf build，并列出它将删除的 9 个文件（498 KB）。选择 Cancel 会拒绝执行；第二次尝试时，选择 Proceed 会执行。](../media/getting-started-with-claude-code-mods/3a6c6f96319a339b88ae1221b1269daab8c9f01c71184630235abed7aa91ef23.mp4) — Claude 桌面应用的浅色 Code 标签页，用户要求 Claude 清理旧的构建输出；一张黄色边框的 Blast Radius 卡片标出了该命令，列出 build/ 下它将删除的文件，并提供带编号的 Proceed 和 Cancel 选项。

它使用三个钩子：用于 Bash 的 `tool.call`，以及用于 `Pane` 和 `AbovePrompt` 的 `ui.render`。其核心是上表中的“answer”动作：

```javascript
on("tool.call", { tool: "Bash" }, async ($, e, next) => {
  const risk = classify(String(e.command ?? ""));
  if (risk === null) return next(e);                 // everything else runs as normal

  const report = await measure($, risk, await $.session.cwd());  // git status, git clean -n, du, ...
  held = { command: e.command, risk, report, decision: null };
  const opened = await $.ui.open({ id: "blast-radius", title: "Blast Radius", focus: true });
  if (!opened.isPlaced) held.where = "band";         // too narrow for a pane: draw above the prompt

  while (held.decision === null && !next.signal.aborted) {
    await $.process.run(["sleep", "0.25"]);          // time inside $ calls doesn't count against the hook's time limit
  }
  if (held.decision === "proceed") return next(e);   // let it run
  return { deny: `Blast Radius held this command: the user pressed Cancel. It would have: ${report.summary}.` };
});
```

它教授的内容：

- **`$.process.run` 用于试运行。** 报告来自工具自带的命令：`git status --porcelain`、`git clean -n`、`git log HEAD..origin/main`、`showmigrations`。参数以 argv 数组形式传入，因此路径中的任何内容都不会作为 shell 代码运行。
- **暂停调用。** 每次派发时，钩子有 10 秒的独立计时时间；但在 `$` 调用中等待所花的时间不计入。循环会等待短暂的 `sleep` 进程，直到某个按钮的 `onPress` 确定决策；当 `next.signal` 中止时（你按下了 Esc），它就会放弃等待。
- **带快捷键的按钮。** `Button({ label: "Proceed", hotkey: "1", onPress })` 可通过点击、Tab 和 Enter，或数字键操作。
- **降级为带状显示。** 当终端足够宽时，会在对话记录旁停靠一个窗格。当 `$.ui.open` 应答 `isPlaced: false` 时，同一份报告会绘制在提示框上方：

![一个没有侧边栏的终端：提示符上方一个黄色边框的框显示该命令、该命令将丢弃的两个存在未提交更改的文件，以及带编号的 Proceed 和 Cancel 选项。](../media/getting-started-with-claude-code-mods/ac53d89fc2dbe36603c30639b12fdc7edcfba5072b9b417e656a65a2d196cc37.png)

*当终端宽度为 120 列时，Blast Radius 会在提示符上方的条带区域呈现其针对 git reset --hard 的报告*

这是一道安全网，而不是权限系统。它只读取命令文本，因此 `$(…)`、别名以及调用 `rm` 的脚本都会绕过它。要实现硬性阻断，请使用权限规则。

### Replay Theater：逐步查看上一轮的编辑内容 {#replay-theater-step-through-the-last-turns-edits}

在一轮对话进行期间，Replay Theater 会记录每一次 Edit 和 Write 调用：包括文件以及修改前后的文本。该轮结束后，输入框上方会出现一条提示。按 `r`（或输入 `/replay`），一个面板会按 diff 逐个回放这些编辑，并带有一排编号步骤以及 **Prev**、**Next** 和 **Close** 按钮。

[视频（终端）：Replay Theater：跨 3 个文件的 5 次编辑重命名后的提示，以及窗格中的第 1 至第 5 步](../media/getting-started-with-claude-code-mods/e616623b87187bf2439108f0f566448fa74f8cfee6fd5b4c5d8703da2ce4e331.mp4) — 一段深色终端记录，显示红色和绿色的 diff，将 greet 重命名为 welcome；提示符上方有一条洋红色的 Replay 提示；随后出现一个洋红色边框的窗格，一次展示一个 diff，逐步浏览这些编辑，并带有 Prev、Next 和 Close 按钮。

[视频（桌面端）：桌面端 Replay Theater：跨 4 个文件完成包含 6 处编辑的重命名后的提示，以及窗格中的第 1 至第 6 步](../media/getting-started-with-claude-code-mods/3cda5555b57901647c1c4001055481b38482816c883a68ea3a5245e5a4bf8fad.mp4) — Claude 桌面应用的浅色 Code 标签页中，Claude 跨 4 个文件将 greet 重命名为 welcome；输入框上方出现一条带 Replay 按钮的洋红色 Replay 提示；随后，一个带洋红色边框的窗格逐步演示这些编辑，每次显示一处差异，并带有 Prev、Next 和 Close 按钮。

它绝不会阻止或修改编辑内容。它只是观察：

```javascript
on("tool.call", async ($, e, next) => {
  if (EDIT_TOOLS.has(e.tool)) state.pending.push(...(await stepsFor($, e)));  // old/new text → diff
  return next(e);                                                              // the edit runs untouched
});

on("turn.start", ($, e, next) => { if (!e.agentId) state.pending = []; return next(e); });

on("turn.complete", async ($, e, next) => {
  const r = await next(e);
  if (!e.agentId && state.pending.length) state.replay = state.pending;       // one replay per turn
  return r;
});

on("session.start", async ($, e, next) => {
  const r = await next(e);
  await $.command.register({ name: "replay", description: "Step through the last turn's file edits" });
  return r;
});
on("command.run", { command: "replay" }, async ($, e) => ({ text: (await openReplay($)) ? "Replaying" : "No edits" }));
```

它讲授的内容：

- **事件配对。** `turn.start` 和 `turn.complete` 将编辑操作界定为每轮一次回放，`e.agentId` 则确保子代理轮次不进入该分组。
- **注册斜杠命令。** 在 `session.start` 中注册 `$.command.register`，然后在 `command.run` 上响应它。
- **读取文件。** 对于 Write 操作，`$.fs.read` 会在写入生效前一刻获取旧内容，因此得到的 diff 真实可靠。
- **位置由界面层决定。** 在全屏模式下，窗格停靠在右侧。在 80 列宽度下，它会在提示区上方以内联方式打开。无论哪种方式，该模块都会绘制相同的树状结构。

![一个竖长的终端窗口，提示符上方有一个洋红色边框的框：编号步骤条、文件 greet.js、一行 diff，以及 Prev、Next 和 Close 按钮。](../media/getting-started-with-claude-code-mods/bb2b908077c752f4e43672b5d5e7b0d262756bf27303d0884634cd142487f996.png)

*以 80 列宽度呈现、内联绘制在提示词上方的 Replay Theater*

## 四个值得坚持的习惯 {#four-habits-worth-keeping}

- **善用 Claude Code 为你生成的类型。** 每次加载你的 mod 时，Claude Code 都会把用于当前构建的类型声明写入该 mod 的 `.claude-plugin/types/` 文件夹，因此你的编辑器和 `tsc -p` 无需任何额外步骤即可协同工作。它们可作为所有事件、`$` 上的每个方法以及每个元素 props 的参考依据。
- **从 `e.props` 读取 props。** `hasSurvey`、`bodyColumns` 等其余属性都在那里，而不在 `e` 本身上。
- **为热重载做好设计。** 每次保存都会再次运行 `register` 和 `session.start`，因此要把数据放在 `$.state` 中，而不是模块变量里。
- **绘图没有显示时，查看日志。** 运行 `claude --debug`，查找类似“某个钩子返回了未通过校验的树结构”的日志行。

## 你要修改什么？ {#what-will-you-mod}

这里的三个改造分别源自一个问题：*我的上下文用了多少？*、*这条命令接下来要删除什么？*，以及 *Claude 刚刚改了什么？*你的问题会有所不同，而这正是重点。可以从以下一些思路开始：

- 一个来自 `$.session.usage()` 的成本或限流计量器，以带有 `$.ui.status` 的状态行形式呈现
- 一个 `prompt.submit` hook，把你团队的规范添加到每个提示词中
- 一个列出 Claude 本次会话读取过哪些文件的窗格，作为它已看过内容的实时地图
- 一个专注计时器，当较长回合结束时会发送一条包含 `$.ui.toast` 的 toast 通知
- 一个针对你的技术栈调校的 `tool.call` 防护机制，例如生产环境 kubectl 上下文或 `terraform apply`

### 分享你的成果 {#share-what-you-build}

做了一个你现在每天都在用的 mod？把它连同运行时的 GIF 或截图发布到 X 或 LinkedIn，让其他开发者看到它能做到什么。把这个插件发布到插件市场（[分享你的 mod](../posts/getting-started-with-claude-code-mods/#sharing-your-mod)）并附上链接，这样任何喜欢它的人都能用三条命令安装它。