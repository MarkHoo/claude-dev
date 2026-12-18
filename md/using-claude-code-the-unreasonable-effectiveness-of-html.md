# 使用 Claude Code：HTML 那种不讲道理的有效性

Claude Code 团队成员为什么、以及如何用 HTML 代替 Markdown，产出更丰富、更可读、也更容易分享的结果。

- 作者：Thariq Shihipar（技术团队成员）
- 发布于：2026-05-20
- URL：<https://claude.dev/blog/using-claude-code-the-unreasonable-effectiveness-of-html/>

---

Markdown 已经成为智能体与人类沟通的主流文件格式。它简单、可移植、具备一定的富文本能力，而且容易编辑。Claude 甚至出人意料地擅长在 Markdown 文件里用 ASCII 画示意图。

但随着智能体越来越强大，我发现 Markdown 成了一种越来越受限的格式。具体说，我发现超过一百行的 Markdown 文件很难读；我想用 Claude 生成更丰富的可视化、颜色和图表；我也希望能更容易地分享这些产出。

我也越来越不是自己在编辑这些文件，而是把它们当作规格和参考文件。真要改的时候，我通常是让 Claude 去改，这就拿掉了 Markdown 最大的好处之一。

于是我开始更倾向于用 HTML 而非 Markdown 作为输出格式，而且越来越多地看到 Claude Code 团队里其他人也这么做。这篇文章分享我们为什么、以及怎么用 HTML 产出更丰富、更可读的 Claude Code 输出。如果你想跟着做，也可以用这些常见场景的 [HTML 文件模板](https://thariqs.github.io/html-effectiveness/#code-review)。

## 为什么用 HTML？ {#why-use-html}

有几件事让 HTML 比 Markdown 更适合我现在用 Claude Code 做的工作，包括那些需要或涉及以下方面的任务：

### 信息密度 {#information-density}

![一个 HTML 文件可以承载的八类信息：表格、设计、插图、代码、交互、工作流、空间布局和图片。](https://claude.dev/media/2adbcc628e8e032bd17f932e46641d462fb8409cc534d8383eff51b578b75c88.png)

与 Markdown 相比，HTML 能传达丰富得多的信息。它当然也能做简单的文档结构，比如标题和格式，但它还能表示各种其他信息，例如：

- 用表格呈现表格数据
- 用 CSS 呈现设计数据
- 用 SVG 呈现插图
- 用 script 标签放代码片段
- 用 HTML 元素加 javascript 和 CSS 做交互
- 用 SVG 和 HTML 画工作流
- 用绝对定位和画布呈现空间数据
- 用 image 标签放图片

在我看来，几乎没有任何一组 Claude 能读懂的信息，是你无法用 HTML 高效表达的。这让模型向你传达深度信息、以及你审阅它，都变得非常高效。

我发现，在没有这种能力时，模型会在 Markdown 里做更低效的事，比如 ASCII 图，或者我最喜欢的：用 Unicode 字符估算颜色。

![一个调色板在 Markdown 代码块里被渲染成 ASCII：十六进制色码旁边是表示色块的阴影字符。](https://claude.dev/media/518a129fc56fba5dedb9a99265322c521997219a152349f2bdb2fd6a8a307425.png)

*当 Markdown 是唯一选项时，调色板长这样。*

### 视觉清晰度与易读性 {#visual-clarity-and-ease-of-reading}

![同一份支付服务规格出现两次。Markdown 版是一个 240 行、满是标题和段落、需要滚动的文件。HTML 版是一个页面，有 Overview、API 和 Rollout 标签页，一个延迟目标提示框，一张按地区划分的量级图表，以及一份待解决问题清单。](https://claude.dev/media/ba99cabcc8425efafb8240517951542dd40c825d1b902bc4ccdae9cef3981a22.png)

随着 Claude 能承担更复杂的工作，它也能写出越来越大的规格和计划。我发现，自己往往不会真的读完超过 100 行的 Markdown 文件，我当然也没法让组织里其他人去读它。

但 HTML 文档读起来容易得多，因为 Claude 可以用视觉方式组织结构，让它最适合用标签页、插图和链接来浏览。它甚至可以响应式适配手机，让你按不同的设备形态用不同方式阅读。

### 易于分享 {#ease-of-sharing}

Markdown 文件相当难分享，因为大多数浏览器不能很好地原生渲染它们。你经常不得不把它们作为附件加到邮件或消息里。

只要上传 HTML 文件，你就[可以轻松分享链接](https://claude.com/resources/articles/artifacts-in-claude-code)。同事可以在任何地方打开，并轻松引用它。

如果你的规格、报告或 PR 说明是 HTML 形式，别人真正读它的概率会高得多。

### 双向交互 {#two-way-interactions}

![一个 checkout-button.html 页面，带有悬停动画时长、缩放和阴影模糊的滑块，一个弹簧缓动开关，以及一个「Copy as prompt」按钮；复制出的值被粘进 Claude Code，后者更新 CheckoutButton.tsx。](https://claude.dev/media/6bd2866c31e53bad12b2d70bf74e4ad0de4067f464ecc6b33bc00d5d7ae4a8e6.png)

HTML 还能让你[与文档交互](https://x.com/trq212/status/2017024445244924382)。比如，你可能想让它加上滑块或旋钮来调整设计，或者让你调整算法里的不同选项，看看会发生什么。你还可以让它把这些改动复制成提示词，再粘回 Claude Code。

在有用的时候，这能让你为正在处理的那个具体问题，做出独立的编辑环境。

### 数据摄取 {#data-ingestion}

用 Claude Code 而不是 Claude.ai 或 [Claude Design](https://claude.com/product/design) 来做 HTML 文件，最大的理由之一是 Claude Code 能摄取的所有上下文。比如写这篇文章时，我让 Claude Code 通读我的代码文件夹，找出我生成过的所有 HTML 文件，分组分类，然后做一个 HTML 文件，用图表表示每一类。你在这篇文章里看到的图，就是这么来的。

除了文件系统，Claude Code 还能通过你的 MCP（比如 Slack、Linear 等）、浏览器（用 [Claude in Chrome](https://claude.com/claude-in-chrome)）和 git 历史，找到更多上下文。

## 上手 {#getting-started}

值得注意的是：你不需要做太多事，就能让 Claude 生成这样的 HTML。你只要提示它「*做一个 HTML 文件*」或「*做一个 HTML 工件*」。关键是知道你希望这个工件做什么、你会怎么用它。随着时间推移，围绕反复出现的模式[建立一项技能](https://claude.dev/blog/lessons-from-building-claude-code-how-we-use-skills/)可能有意义，但从零开始提示，是感受它在不同场景下如何工作的好办法。

## 使用场景 {#use-cases}

为了让这种做法更具体，下面是我认为用 HTML 文件比 Markdown 更合理的一些[示例场景](https://thariqs.github.io/html-effectiveness/)。你也可以看这个 GitHub 图库，里面是这些用法的例子：[点这里](https://github.com/anthropics/html-effectiveness)。

### 规格、规划与探索 {#specs-planning-and-exploration}

HTML 是 Claude 深入一个问题的丰富画布。当我开始处理一个问题时，我期待的不是一份简单的 Markdown 计划，而是一张 HTML 文件组成的网。比如，我可能先让 Claude Code 头脑风暴，创建一些不同选项的探索。然后让它更深入其中一个，也许做几个模型稿或这类界面的例子。最后，等我感觉不错了，再让它写一份实现计划。当我对计划满意时，我会开一个新会话，把这些文件全传进去让它实现。

验证时，我也会让验证智能体读进这些文件，这样它对需要什么就有更宽的上下文。

![一张标题为「选一种方案」的 HTML 页面，把防抖搜索的三种方案并排放成 A、B、C 卡片，每张都有代码和优缺点；B 被选中。](https://claude.dev/media/d4f2739204ee8c10555643038abdbf5783144dc4da089051100d49efd93da15f.png)

*探索：把几种方案连同权衡并排放进一页。*

**示例提示词：**

- *我不确定引导页该往哪个方向走。生成 6 个明显不同的方案——布局、语气和密度都要变——把它们排成一个 HTML 文件里的网格，方便我并排比较。给每个方案标出它所做的权衡。*
- *用 HTML 文件写一份详尽的实现计划，一定要加一些模型稿，展示数据流，并加上我可能想审阅的重要代码片段。让它易读、易消化。*

**用它来做：**

- 探索在代码里实现某件事的其他方式
- 同时试验多种视觉设计

### 代码审查与理解 {#code-review-and-understanding}

代码在 Markdown 文件里很难读，但有了 HTML，我们可以渲染 diff、批注、流程图和模块。用 HTML 来理解智能体写的代码、审查代码，或者向审查你代码的人解释一个 PR。

![一份对 PR #482 的 HTML 代码审查，显示 lib/session.ts 的 diff，特定行旁附着页边批注，标记为 blocking、nit 和 nice。](https://claude.dev/media/73ee6f9cc3027b599d59b0c54dce81a62bc02fc9d1c22474d6909f22c68752fe.png)

*代码审查：diff 被渲染出来，并带有按严重程度标记的页边批注。*

**示例提示词：**

*帮我审查这个 PR：做一个描述它的 HTML 工件。我不太熟悉流式传输和背压逻辑，所以重点放在那。把真实 diff 渲染出来，带内联页边批注，按严重程度给发现上色，再做任何其他有助于讲清概念的东西。*

**用它来做：**

- 创建 PR
- 审查 PR
- 理解代码里的某个主题

### 设计与原型 {#design-and-prototypes}

Claude Design 基于 HTML，因为 HTML 在设计上极具表现力，即使你最终交付的界面不是 HTML。Claude 可以用 HTML 勾画一个设计，再用你选择的语言写出来，无论是 React、Swift 等。

你也可以对交互做原型，比如动画、动作等。可以考虑让 Claude 做滑块、旋钮之类的东西，来精确调出你要的效果。

![一个 Web 应用的设计令牌页面：带名称和十六进制色码的色板、字号阶梯、间距阶梯，以及 primary、secondary 和 ghost 按钮。](https://claude.dev/media/e63f469938d9231d5081a2a5b0a654d1dfe1e714cca971b71e81781255a99904.png)

*设计：令牌和组件按实际看起来的样子渲染出来。*

**示例提示词：**

*我想给一个新的结账按钮做原型：点击时播放一段动画，然后迅速变成紫色。做一个 HTML 文件，带几个滑块和选项，让我试这个动画的不同参数，再给我一个复制按钮，把效果好的参数复制下来。*

**用它来做：**

- 创建设计系统工件
- 调整组件
- 可视化组件库
- 做动画原型

### 报告、研究和学习 {#reports-research-and-learning}

Claude Code 非常擅长综合多个数据源的信息，并把它转成便于阅读的报告。你可以提示 Claude 搜索你的 Slack、代码库、git 历史或互联网，用它生成易读的报告。

你可以把它组装成一份长 HTML 文档、一个交互式讲解页，甚至一个幻灯片演示。让 Claude 用 SVG 画图，帮助可视化。

![一个标题为「限流是如何工作的」的讲解页，有目录、TL;DR、四个可折叠的请求路径步骤并链接到源码行、一份读取文件清单，以及带标签的配置片段。](https://claude.dev/media/8190e029a7a24a3b92f02ec719cd7a76c6d21323abe0a878e34b1bf883dad609.png)

*报告：带导航、可折叠步骤和标签页片段的讲解页。*

**示例提示词：**

*我不理解我们的限流器到底怎么工作。读相关代码，产出一个 HTML 讲解页：一张令牌桶流程图，3–4 段带批注的关键代码，底部加一个「坑」小节。按读一次就能懂的人来优化。*

**用它来做：**

- 写功能总结
- 生成讲解页
- 起草周报
- 创建事故报告
- 产出 SVG 插图、流程图和技术图

### 自定义编辑界面 {#custom-editing-interfaces}

有时候，光靠一个文本框很难描述你想要什么。这种场景里，我常让 Claude 给我做一个一次性编辑器，专门针对我正在处理的那个东西：不是产品，也不是可复用工具，而是一个只为这一份数据打造的 HTML 文件。

诀窍永远是以导出收尾：一个「copy as JSON」或「copy as prompt」按钮，把你在界面里做的东西变回可以粘进 Claude Code 或提交进文件的内容。你仍然留在循环里，但循环紧得多。

![一个 flags.yaml 编辑器被渲染成表单，开关按 streaming 和 billing 分组，其中一个 flag 有依赖警告，还有一个「Copy diff」按钮；剪贴板里只有两个改动的键和一段要粘进 Claude 的提示词。](https://claude.dev/media/b8592b3b6ec79401ee1f46ac6aa9da9b96fb4b6ecd630c03eacf255211da9067.png)

**示例提示词：**

- *我需要重新排这 30 张 Linear 工单的优先级。做一个 HTML 文件，把每张工单做成可拖拽卡片，分到 Now / Next / Later / Cut 几列。先按你的最佳猜测预排。加一个「copy as Markdown」按钮，按每一栏一句理由导出最终顺序。*
- *这是我们的功能开关配置。做一个基于表单的编辑器，按区域给 flag 分组，显示它们之间的依赖；如果我启用某个前置条件还没开的 flag，就警告我。加一个「copy diff」按钮，只给我改动的键。*
- *我在调这段系统提示词。做一个并排编辑器：左边是可编辑提示词，变量槽高亮；右边是三个示例输入，实时重新渲染填好的模板。加一个字符／词元计数器和复制按钮。*

**用它来做：**

- 重排、分类或分桶任何东西（工单、测试用例、反馈）
- 编辑结构化配置（功能开关、环境变量、有约束的 JSON/YAML）
- 带实时预览地调优提示词、模板或文案
- 整理数据集——批准／拒绝行、给样本打标、导出选中的部分
- 给文档、逐字稿或 diff 做批注并导出批注
- 挑选那些用文字很难表达的值：颜色、缓动曲线、裁剪区域、cron 计划、正则

## 常见问题 {#frequently-asked-questions}

这些是我被问得最多的、关于在 Claude Code 里用 HTML 的问题，配上我最终形成的日常习惯：

### 这不是更低效吗？ {#isnt-it-less-efficient}

虽然 Markdown 用的词元往往更少，但我发现 HTML 额外的表现力，以及我真正去读它的概率高得多，让我总体上得到更好的产出。在 Opus 4.7 的 100 万词元上下文窗口下，多用的词元在上下文窗口里其实并不明显。

### 那你现在什么时候还用 Markdown？ {#when-do-you-use-markdown-for-now}

说实话，几乎什么事我都已经不用 Markdown 了，不过我大概属于 HTML 极致主义那一端。

### 这就是你取代规划的方式吗？ {#is-this-how-youve-replaced-planning}

我发现，我不再只有一份计划，而是往往有好几个 HTML 文件，对应计划的不同部分或阶段。比如，我可能用 HTML 写一份实现计划，再做一个文件探索 UI，最后做一个 HTML 组件列出所有设计。我倾向于把这些文件留着，既供未来参考，也用于验证。

## 让自己留在与 Claude 的循环里 {#staying-in-the-loop-with-claude}

以上一切归根结底是：我之所以用 HTML 而不是 Markdown，是因为它让我感觉自己更深度地留在与 Claude 的循环里。随着 Claude 承担更多，我注意到自己读计划没那么仔细了，我想要一种方式，继续参与它的选择，而不是直接把选择扔出去。HTML 恰好就是这个东西。我现在比以往任何时候都更在循环里。

开始使用 [Claude Code](https://claude.com/product/claude-code) 吧。

*本文由技术团队成员 Thariq Shihipar 撰写，表达的是他对在 Claude Code 里使用 HTML 文件的个人观点——以及偏爱。*
