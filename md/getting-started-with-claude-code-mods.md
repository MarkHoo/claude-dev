# Claude Code mods 入门

从一个空文件夹开始构建你的第一个 Claude Code mod，然后看看 API 还能做什么。

- 作者：Addy Osmani（技术团队成员）
- 发布于：2026-10-01
- URL：<https://claude.dev/blog/getting-started-with-claude-code-mods/>

---

mod 是一个在 [Claude Code](https://claude.com/product/claude-code) 会话中运行的小型 JavaScript 或 TypeScript 文件。它可以观察正在发生的事、改变 Claude Code 的行为，或在终端和桌面应用里绘制自己的界面。你不需要先学 API 就能试一个。运行 `claude`，然后描述你想要的 mod。当它询问时允许热重载，这一轮结束时 mod 就出现了。

Claude Code 已经让你能改动它的很多行为：设置、权限规则、斜杠命令、技能和状态栏。mod 走得更远：它们可以重写或替换 Claude Code 的所作所为，并绘制自定义界面。在底层，mod 是随插件一起发布的钩子，每一个都能实时看到你会话中的每一个事件。

这让 mod 成为让 Claude Code 贴合你工作方式的一种途径。你可以加一个你随时查看的读数、在让你紧张的命令前设一道关卡，或做一个按你喜欢的阅读方式来呈现变更的审查视图。

本指南从一个空文件夹构建一个 mod：**Token Weather**，一个画在提示词上方、对上下文窗口的实时天气预报。它大约 80 行。然后我们会浏览两个更大的 mod：**Blast Radius** 和 **Replay Theater**，展示 API 还能做什么。三者的完整代码都在 [anthropics/claude-code-playground](https://github.com/anthropics/claude-code-playground/tree/main/claude-code/mods)。

[视频（终端）：Token Weather、Blast Radius 和 Replay Theater，依次在一个终端会话中演示](https://claude.dev/media/a4e8983c1c68c9549dbf74a7478c8e2b7932e65d881a978d51a5191e2c7ce5ac.mp4) —— 三段演示之间的标题卡出现在深色终端里：Token Weather 的色带从 18% 的 Clear 攀升到 81% 的 Storm，Blast Radius 拦住 rm -rf build 并列出它将删除的 9 个文件，Replay Theater 一步步演示把 greet 重命名为 welcome。

[视频（桌面）：Token Weather、Blast Radius 和 Replay Theater，依次在桌面版 Claude Code 中演示](https://claude.dev/media/22d3a880ab0b467434221682c05a569487d8d5c5adb91de208ef24242d36662d.mp4) —— 同样三段演示之间的标题卡出现在 Claude 桌面应用浅色的 Code 标签里：Token Weather 的色带从 10% 的 Clear 攀升到 77% 的 Storm，一张 Blast Radius 卡片列出 rm -rf build 将删除的 9 个文件，Replay Theater 一步步演示把 greet 重命名为 welcome。

[视频：上下文窗口被填满时 Token Weather 的色带：18% 为 Clear，67% 为 Showers，81% 为 Storm](https://claude.dev/media/1ee841af92c8762c69891048acf16f04442067349d5ae9715970324039765ca0.mp4) —— 一条单行终端色带在三种天气间循环，黄色太阳代表 Clear，蓝色雨伞代表 Showers，粉色闪电代表 Storm，每一种都带着以 200k 为分母的词元数，以及最近几轮的小柱状图。

**需要 Claude Code 2.1.287 或更高版本。** mod 默认开启，无需打开任何开关。每次 Claude Code 加载一个 mod，它会把供你构建用的类型声明写进该 mod 的 `.claude-plugin/types/` 文件夹，这些声明就是你所用版本的权威依据。

## mod 如何工作 {#how-a-mod-works}

mod 是一个 Claude Code 插件，其行为放在一个 JavaScript 或 TypeScript 模块里：

- 这个文件夹是一个普通插件，带有 `.claude-plugin/plugin.json` 清单。
- `hooks/hooks.json` 在 `modules` 下指定一个模块。
- 该模块导出 `register(on, options)`。在其中，`on(event, matcher?, hook)` 添加一个钩子。

每个钩子都是同样的形状：

```javascript
on("tool.call", { tool: "Bash" }, async ($, e, next) => {
  // $    the mods API: ui, session, state, store, fs, process, clock, http, tool, command, model, ...
  // e    this event's input, as plain data
  // next passes e to the other plugins and then to Claude Code's own behavior
  return next(e);
});
```

钩子像中间件一样组成一条链。你的钩子先运行，`next(e)` 把事件交给下一个插件，链的底端则是 Claude Code 照常执行它本来要做的事。一个钩子可以做三件事之一：

*图：一个事件穿过你的钩子、再穿过其他插件、最后到 Claude Code。每一环都调用 next(e) 把它传下去，结果再回流。一个选择“应答”的钩子不调用 next 就直接返回。*

| 动作         | 做法                                            | 例子                                                 |
| ------------ | ----------------------------------------------- | ---------------------------------------------------- |
| **观察**     | `const r = await next(e); /* look */ return r`  | 记录每一次文件编辑。每轮结束后取一个读数。             |
| **重写**     | `return next({ ...e, command: safer })`         | 改变链中后续环节看到的内容。                           |
| **应答**     | `return { deny: "…" }`，不调用 `next`           | 拒绝一次工具调用。自己提供一个命令或工具。             |

事件涵盖工具调用、提交的提示词、轮次的开始与结束、会话的开始与结束、斜杠命令，以及 `ui.render`：界面的每一块在绘制时都会触发它。模块运行在自己的沙箱里，没有 DOM、没有 Node，因此它之外的一切都要通过 `$` 来进行。

**这与设置钩子有何不同。** [设置钩子](https://claude.com/resources/articles/how-to-configure-hooks)为每个事件运行一个 shell 命令，通过 stdin 和 stdout 传递 JSON。mod 只加载一次并留在会话中。它可以保持状态、绘制随事件更新的界面，并回调 Claude Code：打开一个窗格、运行一个进程、注册斜杠命令，或注册一个模型可以调用的工具。

**Claude Code 自己也用它们。** Claude Code 的一些自身功能就是用 mod 构建的，包括对 AGENTS.md 的支持和对话旁的 `/diff` 窗格。它们的源码连同测试都在公开的 [anthropics/claude-code](https://github.com/anthropics/claude-code) 仓库的 `mods/` 下，你可以读一读团队是怎么构建的。

## 构建你的第一个 mod：Token Weather {#build-your-first-mod-token-weather}

Token Weather 在每轮结束后读取上下文窗口的填充程度，并在提示词上方画一行：一个天气图标、百分比、已用词元数占窗口的比例、最近几轮的小图表，以及上一轮增加了多少。

| 已用比例       | 预报           |
| -------------- | -------------- |
| 低于 25%       | ☀ 晴朗         |
| 25–49%         | ☁ 多云         |
| 50–74%         | ☂ 阵雨         |
| 75–89%         | ☇ 暴风雨       |
| 90% 及以上     | ↯ 即将压缩     |

下面看它在真实会话中的样子。每一轮都读取更多文件，色带从 ☀ 晴朗变为 ☂ 阵雨再变为 ☇ 暴风雨：

[视频（终端）：Token Weather 在一个完整终端会话中跨越三轮：200k 窗口的 18%、67%、81%](https://claude.dev/media/eccd73c962a5b22578cf5bfd4fa214f6ecd9e602a1cb8df519db737b99932f05.mp4) —— 一个深色终端窗口，每一轮都让 Claude 读取更多 Python 文件，而提示词上方的色带从黄色的 Clear 变成蓝色的 Showers 再变成粉色的 Storm。

[视频（桌面）：Token Weather 在桌面版 Claude Code 中跨越三轮：200k 窗口的 10%、54%、77%](https://claude.dev/media/96e98ae4d0f6fe3369dbd264e7764764e7b288eeab5b5c246b2acf8c414c235a.mp4) —— Claude 桌面应用浅色的 Code 标签，每一轮都让 Claude 读取某个气象站服务及其日志和读数的更多内容，然后是它的测试，而输入框上方的色带从黄色的 Clear 变成蓝色的 Showers 再变成粉色的 Storm。

### 捷径：让 Claude 来构建 {#the-shortcut-let-claude-build-it}

你可以跳过下面六个步骤。Claude Code 知道怎么写 mod，所以你只要描述想要的那个，让它动手即可。用 `claude` 启动一个会话，粘贴下面的提示词：

```text
Make me a Claude Code mod called token-weather: a live forecast of my context window, shown in the band above the prompt.

What it should show, on one line:
- A weather icon and word for how full the context window is: under 25% ☀ Clear (yellow), 25–49% ☁ Cloudy (cyan), 50–74% ☂ Showers (blue), 75–89% ☇ Storm (magenta), 90% and up ↯ Compact soon (red).
- The percentage used, then the tokens used out of the window, like "134.4k / 200k".
- A small chart of the last 12 turns, drawn with ▁▂▃▄▅▆▇█.
- How much the last turn added, like "▲ +98.3k last turn".

It should update after every turn.
```

Claude 会问一次是否为本次会话打开热重载。允许它，Claude 这一轮结束后色带就出现在提示词上方。从那以后，每次改动都会就地重载，所以你可以不断要求微调（“让 Storm 从 70% 开始”“末尾加上美元成本”）并看着色带变化。这个 mod 只在该会话加载，其文件夹稍后会被清理，所以要保留它的话，把文件夹拷出来，像任何插件一样安装（[第 6 步](https://claude.dev/blog/getting-started-with-claude-code-mods/#step-6-share-it)）。

注意这条提示词只描述了你想看到什么。你不需要懂 API 就能写一个。Claude Code 内置的 mod 编写指南涵盖了怎么做：把状态放在哪里才能在重载后存活、如何用 `claude plugin validate` 检查插件、以及该挂钩哪些事件。改一改“它应该显示什么”那几行，那就是你的 mod，而不是我们的。

如果你更想先看它是怎么拼起来的，或者想核对 Claude 写的东西，请继续往下读。

### 第 1 步：创建文件夹 {#step-1-create-the-folder}

检查你的 Claude Code 是否够新：

```shell
claude --version   # 2.1.287 or later
```

创建这样的布局：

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

`.claude-plugin/plugin.json` 是一个标准插件清单：

```json
{
  "name": "token-weather",
  "version": "0.1.0",
  "description": "A live forecast of the context window, drawn above the prompt.",
  "author": { "name": "You" }
}
```

`hooks/hooks.json` 指向那个模块。一个 mod 恰好有一个：

```json
{
  "modules": ["./token-weather.mjs"]
}
```

### 第 2 步：画点东西 {#step-2-draw-something}

提示词正上方那条色带是一个叫 `AbovePrompt` 的组件。Claude Code 自己不在那里画任何东西，所以它是很好的第一个目标。挂钩它的 `ui.render` 事件，返回一棵元素树：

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

这些元素不是全局变量。`$.ui.resolve(e)` 返回当前正在绘制的界面所对应的构造器，因为 Claude Code 绘制的每一种界面支持的元素集略有不同。JSX 也可以用，以 `h` 作为工厂函数。

加载这个插件启动一个会话：

```shell
claude --plugin-dir ./token-weather
```

“☀ Clear skies”出现在提示词上方。保持会话打开。文件夹受到监视，所以每次保存都会就地重载模块，无需重启。这种快速反馈循环，正是写 mod 的乐趣所在。

**提示：** 熟悉了这个形状之后，就按[那条捷径](https://claude.dev/blog/getting-started-with-claude-code-mods/#the-shortcut-let-claude-build-it)那样向 Claude 描述下一个 mod。它会把插件写到一个在同一会话里热重载的文件夹。

### 第 3 步：读取真实数字并存进 `$.state` {#step-3-read-real-numbers-and-keep-them-in-state}

`$.session.usage()` 返回与状态栏相同的数字。`context.tokens` 是上一次回答所基于的输入，`context.window` 是模型的窗口大小，`context.percent` 是前者除以后者。这个调用是免费的：只有当你要求 `breakdown` 时它才会发一次词元计数请求。

在会话开始时和每轮结束后各取一次读数：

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

两个钩子都先调用 `next(e)` 再进行观察。两者都不改变接下来发生的事。

**把读数放在哪里。** 模块级的 `let readings = []` 看起来是显而易见的选择，但热重载是一次全新的加载：`register` 再次运行、`session.start` 再次触发，模块变量从头开始。要把历史放进 `$.state`。它在宿主中按名字保存值，整个会话都保留，并且能扛过重载。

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

一个状态值要在插件的**类型契约**里声明，那是一个由清单指向的小 `.d.ts` 文件。加上 `types/index.d.ts`：

```typescript
export type TokenWeatherReading = { tokens: number; window: number; percent: number };

declare module "claude-code" {
  interface PluginState {
    "token-weather": { readings: TokenWeatherReading[] };
  }
}
```

然后在 `plugin.json` 里加上 `"types": "./types/index.d.ts"`。如果你跳过这一步，`claude plugin validate` 会报错拦住你，并指出修复方法：`token-weather.readings is not declared: the manifest's types contract must name it in interface PluginState { … }`。

作为回报，你会免费得到重绘。在渲染钩子运行期间发起的 `$.state.get` 会订阅那次绘制，因此之后每一次 `$.state.set` 都会重绘色带。你根本不需要调用 `$.ui.invalidate`。

### 第 4 步：画出预报 {#step-4-draw-the-forecast}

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

有三个细节值得照搬到你自己的 mod 里：

- **组件的 props 在 `e.props` 上。** `hasSurvey` 告诉你有个调查想占用色带，所以钩子用 `next(e)` 让位。`bodyColumns` 是色带的真实宽度，当对话旁停靠着一个窗格时，它比终端要窄。按它来定尺寸。`e` 的顶层只有 `e.component`、`e.surface`、`e.requestId` 和 `e.viewport`。
- **没有东西要画时就让位。** 返回 `next(e)` 把色带交还给 Claude Code 和其他 mod。
- **用单宽符号，别用 emoji。** ☀ ☁ ☂ ☇ ↯ 在每一种终端字体里都能对齐。

保存文件，运行中的会话就会拾取它。在几轮读取大文件之后，色带会从 Clear 走到 Showers 再到 Storm，就像本节开头那段录像一样。

### 第 5 步：验证与测试 {#step-5-validate-and-test}

`claude plugin validate` 会像 Claude Code 一样读取清单和模块源码，并报告模块挂钩和调用了什么：

```text
$ claude plugin validate ./token-weather
  > types ./types/index.d.ts declares state: token-weather.readings
  > ./token-weather.mjs hooks: session.start, turn.complete, ui.render{component=AbovePrompt}
  > ./token-weather.mjs calls: $.session.usage (via takeReading), $.state.get, $.state.set (via takeReading), $.ui.resolve
  > ./token-weather.mjs state writes: token-weather.readings
  > ./token-weather.mjs state reads: token-weather.readings
√ Validation passed
```

`claude plugin test` 用真正的 Claude Code 运行时运行插件的 `*.test.ts` 文件。测试里用 `on` 注册的钩子在链中排在 mod *之后*，并替身模拟 Claude Code 本该回答的内容，因此你能精确控制 `$.session.usage()` 返回什么：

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

这个测试还检查了第 3 步的重绘行为。色带在 `turn.complete` 之后更新，而 mod 从未要求重绘。

### 第 6 步：分享它 {#step-6-share-it}

mod 就是插件，所以发布方式一样。把它放进一个市场，市场可以简单到一个带 `.claude-plugin/marketplace.json` 的文件夹：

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

要把你的版本和成品对比，看看 anthropics/claude-code-playground 里的[完整 Token Weather mod](https://github.com/anthropics/claude-code-playground/tree/main/claude-code/mods/token-weather)。

## 分享你的 mod {#sharing-your-mod}

mod 是 Claude Code 插件，所以你像分享其他任何插件一样分享它，没有新东西要学。把 mod 放进一个带市场文件的 GitHub 仓库，那个仓库就成了你的市场。任何人都能从它安装，你也可以用一次普通的推送来更新它。

安装只需 Claude Code 里的三条命令：

```text
/plugin marketplace add your-org/my-mods
/plugin install token-weather@my-mods
/reload-plugins
```

重新加载时 mod 就启动了。如果它没出现，重启 Claude Code。

mod 是在你机器上、在 Claude Code 内部运行的代码，拥有和 Claude Code 一样的访问权限，而且它由发布者编写，不是 Anthropic。所以要像安装包一样安装 mod：先读仓库，只从你信任的人那里安装。在你运行命令之前，什么都不会被安装。

Claude 目录接受包含 mod 的插件，你可以在 [claude.ai/directory/manage](https://claude.ai/directory/manage) 提交你的插件，这样人们无需你的链接也能找到它。

## 另外两个 mod {#two-more-mods}

Token Weather 只观察并绘制。接下来两个 mod 会介入事件、打开窗格并接收输入。

两者的完整代码都在 anthropics/claude-code-playground：[Blast Radius](https://github.com/anthropics/claude-code-playground/tree/main/claude-code/mods/blast-radius) 和 [Replay Theater](https://github.com/anthropics/claude-code-playground/tree/main/claude-code/mods/replay-theater)，每个都带一份讲解其构建方式的 README。

### Blast Radius：在危险命令运行前看看它会改动什么 {#blast-radius-see-what-a-risky-command-would-change-before-it-runs}

当 Claude 用 `rm -rf`、`git reset --hard`、`git clean`、强制推送或数据库迁移来调用 Bash 时，Blast Radius 会拦住这次调用。它会算出这条命令会触及什么，并打开一个带 **Proceed** 和 **Cancel** 的窗格。按 `2`，Claude 会收到一条带原因的拒绝。按 `1`，命令按原样运行。

[视频（终端）：Blast Radius 拦住 rm -rf build，列出它将删除的 9 个文件（1.1 MB）。Cancel 拒绝它；第二次尝试时，Proceed 运行它。](https://claude.dev/media/75748f2aa5232025acdbe254ddea99a0b573152035fd289437d2953b8f6061e7.mp4) —— 一个深色终端，Claude 被要求删除 build 文件夹，一个黄色边框的 Blast Radius 窗格列出命令名、build/ 下将被删除的文件，并提供带编号的 Proceed 和 Cancel 选项。

[视频（桌面）：在桌面上，Blast Radius 拦住 rm -rf build，列出它将删除的 9 个文件（498 KB）。Cancel 拒绝它；第二次尝试时，Proceed 运行它。](https://claude.dev/media/3a6c6f96319a339b88ae1221b1269daab8c9f01c71184630235abed7aa91ef23.mp4) —— Claude 桌面应用浅色的 Code 标签，Claude 被要求清理旧的构建产物，一张黄色边框的 Blast Radius 卡片列出命令名、build/ 下将被删除的文件，并提供带编号的 Proceed 和 Cancel 选项。

它用了三个钩子：对 Bash 的 `tool.call`，以及对 `Pane` 和 `AbovePrompt` 的 `ui.render`。其核心是上表中的“应答”动作：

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

它教给我们的东西：

- **用 `$.process.run` 做预演。** 报告来自工具自己的命令：`git status --porcelain`、`git clean -n`、`git log HEAD..origin/main`、`showmigrations`。参数以 argv 数组形式传入，所以路径里的任何内容都不会被当成 shell 代码执行。
- **拦住一次调用。** 钩子每次分发有 10 秒自己的时间，但在 `$` 调用里等待的时间不计入。循环靠短暂的 `sleep` 进程等待，直到按钮的 `onPress` 设定决定；当 `next.signal` 中止时（你按了 Esc）它就放弃。
- **带热键的按钮。** `Button({ label: "Proceed", hotkey: "1", onPress })` 可以通过点击、Tab 加 Enter、或数字键触发。
- **降级到色带。** 终端足够宽时会在对话旁停靠一个窗格。当 `$.ui.open` 回答 `isPlaced: false` 时，同一份报告就被画在提示词上方：

![一个没有侧边窗格的终端：提示词上方一个黄色边框的框显示命令、它要丢弃的两个有未提交改动的文件，以及带编号的 Proceed 和 Cancel 选项。](https://claude.dev/media/ac53d89fc2dbe36603c30639b12fdc7edcfba5072b9b417e656a65a2d196cc37.png)

*在 120 列宽时，Blast Radius 把针对 git reset --hard 的报告画在提示词上方的色带里*

它是一张安全网，不是权限系统。它读取命令文本，所以 `$(…)`、别名和调用 `rm` 的脚本都能绕过它。要硬阻断，请用权限规则。

### Replay Theater：一步步回看上一轮的改动 {#replay-theater-step-through-the-last-turns-edits}

在一轮运行期间，Replay Theater 记录每一次 Edit 和 Write 调用：文件，以及改动前后的文本。这一轮结束时，提示词上方出现一条提示。按 `r`（或输入 `/replay`），一个窗格会逐个 diff 地走过这些改动，带一条编号步骤条和 **Prev**、**Next**、**Close** 按钮。

[视频（终端）：Replay Theater：跨 3 个文件、5 处改动的重命名之后的提示，然后在窗格里走完第 1 到 5 步](https://claude.dev/media/e616623b87187bf2439108f0f566448fa74f8cfee6fd5b4c5d8703da2ce4e331.mp4) —— 一段深色终端会话记录，红绿 diff 显示把 greet 重命名为 welcome，提示词上方有一个洋红色 Replay 提示，接着一个洋红色边框的窗格逐个 diff 地走过改动，带 Prev、Next 和 Close 按钮。

[视频（桌面）：桌面上的 Replay Theater：跨 4 个文件、6 处改动的重命名之后的提示，然后在窗格里走完第 1 到 6 步](https://claude.dev/media/3cda5555b57901647c1c4001055481b38482816c883a68ea3a5245e5a4bf8fad.mp4) —— Claude 桌面应用浅色的 Code 标签，Claude 跨四个文件把 greet 重命名为 welcome，输入框上方出现一条带 Replay 按钮的洋红色 Replay 提示，接着一个洋红色边框的窗格逐个 diff 地走过改动，带 Prev、Next 和 Close 按钮。

它从不阻断或改动任何编辑。它只是观察：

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

它教给我们的东西：

- **事件配对。** `turn.start` 和 `turn.complete` 把这些改动框成每轮一次回放，`e.agentId` 把子智能体的轮次排除在分组之外。
- **注册斜杠命令。** 在 `session.start` 里用 `$.command.register`，然后在 `command.run` 里应答它。
- **读取文件。** 对 Write，`$.fs.read` 在写入落地前一刻取得旧内容，这样 diff 才是真实的。
- **摆放位置是界面的事。** 全屏时窗格停靠在右侧。80 列时它以内联方式打开在提示词上方。无论哪种情况，mod 画的都是同一棵树。

![一个高终端窗口，提示词上方有一个洋红色边框的框：一条编号步骤条、文件 greet.js、一行 diff，以及 Prev、Next 和 Close 按钮。](https://claude.dev/media/bb2b908077c752f4e43672b5d5e7b0d262756bf27303d0884634cd142487f996.png)

*80 列时的 Replay Theater，以内联方式画在提示词上方*

## 四个值得保留的习惯 {#four-habits-worth-keeping}

- **依靠 Claude Code 为你写的类型。** 每次加载你的 mod，Claude Code 都会把供你构建用的声明写进该 mod 的 `.claude-plugin/types/` 文件夹，这样你的编辑器和 `tsc -p` 无需额外步骤就能工作。它们是关于每个事件、`$` 上的每个方法、每个元素的 props 的参考依据。
- **从 `e.props` 读 props。** `hasSurvey`、`bodyColumns` 及其他都住在那里，而不是 `e` 本身上。
- **为热重载做设计。** 每次保存都会重新运行 `register` 和 `session.start`，所以把数据放在 `$.state`，而不是模块变量里。
- **画不出来时去看日志。** 运行 `claude --debug`，找一句说某个钩子返回了未通过校验的元素树的信息。

## 你会做什么 mod？ {#what-will-you-mod}

这里的三个 mod 都源自一个问题：*我的上下文有多满？*、*这条命令要删掉什么？*、*Claude 刚刚改了什么？* 你的问题会不一样，这正是重点。一些可以入手的想法：

- 用 `$.session.usage()` 做一个成本或速率限制计量器，作为 `$.ui.status` 的状态栏
- 一个 `prompt.submit` 钩子，给每条提示词加上你团队的约定
- 一个窗格，列出 Claude 本次会话读过的文件，作为它所见过内容的实时地图
- 一个专注计时器，在长轮次结束时用 `$.ui.toast` 发出提示
- 一个针对你技术栈调校过的 `tool.call` 守卫，例如生产环境的 kubectl 上下文或 `terraform apply`

### 分享你做的东西 {#share-what-you-build}

做了一个你每天都在用的 mod？把它连同运行时的 GIF 或截图发到 X 或 LinkedIn，让其他开发者看看什么是可能的。把插件放进一个市场（[分享你的 mod](https://claude.dev/blog/getting-started-with-claude-code-mods/#sharing-your-mod)）并附上链接，这样喜欢它的人用三条命令就能安装。
