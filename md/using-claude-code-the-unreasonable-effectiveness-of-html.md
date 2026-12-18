# 使用 Claude Code：HTML 出人意料的有效性

Claude Code 团队成员如何以及为何使用 HTML 而非 Markdown 生成更丰富、更易读、更便于分享的输出

- 作者：Thariq Shihipar（技术团队成员）
- 发布于：2026-05-20
- 网址：<https://claude.dev/blog/using-claude-code-the-unreasonable-effectiveness-of-html/>

---

Markdown 已成为智能体与人类沟通时主要使用的文件格式。它简单、可移植，具备一定的富文本能力，而且易于编辑。Claude 甚至在 Markdown 文件中使用 ASCII 绘制图表方面表现得相当出色。

但随着智能体变得越来越强大，我发现 Markdown 这种格式越来越显得受限。具体来说，我觉得超过一百行的 Markdown 文件很难阅读；我希望能够使用 Claude 生成更丰富的可视化效果、颜色和图表；也希望更轻松地分享这些输出。

我也越来越少亲自编辑这些文件，而是将它们用作规格说明和参考文件。在确实需要修改时，我通常会提示 Claude 来编辑它们，这也抵消了 Markdown 的一大优势。

相反，我开始更倾向于使用 HTML 而不是 Markdown 作为输出格式，也越来越多地看到 Claude Code 团队中的其他人采用这种做法。在这篇文章中，我将分享我们团队为什么以及如何使用 HTML 来生成更丰富、更易读的 Claude Code 输出。如果你想跟着一起实践，也可以开始使用这些适用于常见用例的 [HTML 文件模板](https://thariqs.github.io/html-effectiveness/#code-review)。

## 为什么使用 HTML？ {#why-use-html}

有几个原因让 HTML 比 Markdown 更适合我现在用 Claude Code 做的这类工作，包括需要或涉及以下内容的任务：

### 信息密度 {#information-density}

![一个 HTML 文件可以承载的八类信息：表格、设计、插图、代码、交互、工作流、空间布局和图像。](../media/using-claude-code-the-unreasonable-effectiveness-of-html/2adbcc628e8e032bd17f932e46641d462fb8409cc534d8383eff51b578b75c88.png)

与 Markdown 相比，HTML 能够传达丰富得多的信息。它当然可以处理简单的文档结构，例如标题和格式设置，但它也可以表示各种其他信息，例如：

- 使用表格呈现表格数据
- 使用 CSS 呈现设计数据
- 使用 SVG 绘制插图
- 使用 script 标签呈现代码片段
- 使用带有 JavaScript + CSS 的 HTML 元素实现交互
- 使用 SVG 和 HTML 呈现工作流
- 使用绝对定位和 canvas 呈现空间数据
- 使用 image 标签呈现图像

在我看来，Claude 能读取的几乎任何信息，你都可以用 HTML 高效呈现。这让 HTML 成为该模型向你传达深入信息、并供你审阅的高效方式。

我发现，如果无法做到这一点，模型可能会在 Markdown 中采取更低效的做法，比如绘制 ASCII 图，或者——我最喜欢的——用 Unicode 字符估算颜色。

![一张以 ASCII 形式在 Markdown 代码块中呈现的调色板：十六进制颜色代码旁是由阴影字符块组成的色样。](../media/using-claude-code-the-unreasonable-effectiveness-of-html/518a129fc56fba5dedb9a99265322c521997219a152349f2bdb2fd6a8a307425.png)

*当只能使用 Markdown 时，配色方案是什么样子。*

### 视觉清晰度与易读性 {#visual-clarity-and-ease-of-reading}

![同一份支付服务规范呈现了两种形式：以 Markdown 形式是一个包含标题和段落、需要滚动浏览的 240 行文件；以 HTML 形式则是一个带有 Overview、API 和 Rollout 标签页、延迟目标提示框、按地区划分的交易量图表以及待解决问题列表的页面。](../media/using-claude-code-the-unreasonable-effectiveness-of-html/ba99cabcc8425efafb8240517951542dd40c825d1b902bc4ccdae9cef3981a22.png)

随着 Claude 能够承担更复杂的工作，它也能写出越来越庞大的规格文档和计划。我发现，自己往往不会真正去读超过 100 行的 Markdown 文件，而我当然也无法让组织里的其他人去读它。

但 HTML 文档阅读起来要容易得多，因为 Claude 可以以视觉化的方式组织内容结构，使其非常适合通过标签页、插图和链接进行浏览。它甚至还可以适配移动端，让你根据设备形态获得不同的阅读体验。

### 易于共享 {#ease-of-sharing}

Markdown 文件分享起来相当麻烦，因为大多数浏览器无法很好地原生渲染它们。你往往不得不将它们作为附件添加到电子邮件或消息中。

只要上传 HTML 文件，你就可以[轻松分享链接](https://claude.com/resources/articles/artifacts-in-claude-code)。你的同事可以在任何地方打开它，并轻松引用其中的内容。

如果规范、报告或 PR 说明以 HTML 形式呈现，那么真正有人阅读它的可能性会高得多。

### 双向交互 {#two-way-interactions}

![一个 checkout-button.html 页面，包含用于调整悬停动画时长、缩放和阴影模糊度的滑块、一个弹簧缓动开关，以及一个 “Copy as prompt” 按钮；复制出的值被粘贴到 Claude Code 中，由 Claude Code 更新 CheckoutButton.tsx。](../media/using-claude-code-the-unreasonable-effectiveness-of-html/6bd2866c31e53bad12b2d70bf74e4ad0de4067f464ecc6b33bc00d5d7ae4a8e6.png)

HTML 还可以让你[与文档交互](https://x.com/trq212/status/2017024445244924382)；例如，你可以让它添加滑块或旋钮来调整设计，或者让你调整算法中的不同选项，看看会发生什么。你还可以让它把这些更改复制到提示词中，再粘贴回 Claude Code。

在必要时，这可以让你针对正在处理的具体问题创建独立的编辑环境。

### 数据摄取 {#data-ingestion}

使用 Claude Code 而不是 Claude.ai 或 [Claude Design](https://claude.com/product/design) 来制作 HTML 文件，最大的原因之一就是它能纳入的上下文非常丰富。例如，在撰写本文时，我让 Claude Code 通读我的代码文件夹，找出我生成的所有 HTML 文件，对它们进行分组和分类，然后生成一个 HTML 文件，其中用图示呈现每一种类型。你在本文中看到的图示正是这一过程的直接成果。

除了文件系统之外，Claude Code 还可以通过你的 MCP（如 Slack、Linear 等）、Web 浏览器（借助 [Claude in Chrome](https://claude.com/claude-in-chrome)）以及你的 git 历史记录获取更多上下文。

## 入门 {#getting-started}

值得注意的一点是：要让 Claude 生成这样的 HTML，你其实不需要做太多。你只需提示它“*制作一个 HTML 文件*”或“*制作一个 HTML artifact*”。关键是清楚你希望这个 artifact 实现什么，以及你会如何使用它。随着使用增多，围绕反复出现的模式[构建 skill](../posts/lessons-from-building-claude-code-how-we-use-skills/)可能更合适，但一开始从零开始写提示，是体会它在不同用例中如何运作的好方法。

## 使用场景 {#use-cases}

为了让这种方法更具体，下面列出一些我认为使用 HTML 文件比 Markdown 更合适的[示例用例](https://thariqs.github.io/html-effectiveness/)。你也可以通过 [这里](https://github.com/anthropics/html-effectiveness) 查看这些用例的 GitHub 图库，跟着一起了解。

### 规格、规划与探索 {#specs-planning-and-exploration}

HTML 为 Claude 深入钻研问题提供了丰富的画布。当我开始处理一个问题时，如果我期待的不是一份简单的 Markdown 计划，而是一组相互关联的 HTML 文件。例如，我可能先让 Claude Code 头脑风暴，并创建一些针对不同方案的探索性内容。然后，我会让它朝其中一个方向深入展开，也许是制作一些类型接口的原型或示例。最后，当我感觉方向合适时，我会让它写一份实现计划。当我对计划满意后，我会创建一个新会话，把这些文件全部传入，让它来实现。

在验证时，我还会让验证 agent 读取这些文件，这样它就能更全面地了解所需内容。

![一个标题为“选择一种方法”的 HTML 页面，将三种防抖搜索方法并排展示为 A、B、C 三张卡片，每张卡片都包含代码以及优缺点；其中 B 被选中。](../media/using-claude-code-the-unreasonable-effectiveness-of-html/d4f2739204ee8c10555643038abdbf5783144dc4da089051100d49efd93da15f.png)

*探索：在一页中并列呈现几种方案及其权衡。*

**示例提示词：**

- *我不确定新手引导页面该往哪个方向做。请生成 6 种明显不同的方案——在布局、语气和信息密度上有所区别——并将它们作为一个 HTML 文件以网格形式排布，方便我并排比较。请为每个方案标注其所做的取舍。*
- *在一个 HTML 文件中创建一份详尽的实现计划，务必加入一些原型图，展示数据流，并添加我可能需要审阅的重要代码片段。让它易于阅读和理解。*

**适用场景：**

- 探索在代码中实现某项功能的其他方式
- 同时尝试多种视觉设计方案

### 代码审查与理解 {#code-review-and-understanding}

Markdown 文件中的代码可能难以阅读，但借助 HTML，我们可以渲染 diff、标注、流程图和模块。使用 HTML 来理解智能体编写的代码、审查代码，或向正在审查你代码的人解释 PR。

![PR #482 的 HTML 代码评审，展示了 lib/session.ts 的 diff；特定行带有页边注释，标签为 blocking、nit 和 nice。](../media/using-claude-code-the-unreasonable-effectiveness-of-html/73ee6f9cc3027b599d59b0c54dce81a62bc02fc9d1c22474d6909f22c68752fe.png)

*代码审查：diff 渲染时带有按严重程度标记的旁注。*

**示例提示词：**

*请帮我审查这个 PR，创建一个描述它的 HTML 工件。我不太熟悉流式处理/背压逻辑，所以请重点关注这部分。请用内联页边批注呈现实际 diff，按严重程度对发现项进行颜色编码，并根据需要添加其他有助于清晰传达概念的元素。*

**适用于：**

- 创建 PR
- 审查 PR
- 理解代码中的某个主题

### 设计与原型 {#design-and-prototypes}

Claude Design 基于 HTML，因为 HTML 在设计方面极具表现力，即使你的最终界面并不是 HTML。Claude 可以先用 HTML 勾勒出设计方案，再用你选择的技术栈实现它，例如 React、Swift 等。

你也可以制作交互原型，例如动画、动作等。可以考虑让 Claude 制作滑块、旋钮等控件，以便精确调整到你想要的效果。

![一个 Web 应用的设计令牌页面：带有名称和十六进制色值的色板、字体层级、间距层级，以及主要、次要和幽灵按钮。](../media/using-claude-code-the-unreasonable-effectiveness-of-html/e63f469938d9231d5081a2a5b0a654d1dfe1e714cca971b71e81781255a99904.png)

*设计：设计令牌和组件按实际外观渲染。*

**示例提示词：**

*我想制作一个新结算按钮的原型，点击后会播放一段动画，然后快速变成紫色。请创建一个 HTML 文件，其中包含多个滑块和选项，方便我尝试该动画的不同选项，并提供一个复制按钮，用于复制效果理想的参数。*

**适用场景：**

- 创建设计系统工件
- 调整组件
- 可视化组件库
- 动画原型设计

### 报告、研究与学习 {#reports-research-and-learning}

Claude Code 非常擅长综合多个数据源中的信息，并将其整理成易于阅读的报告。你可以提示 Claude 搜索你的 Slack、代码库、git 历史或互联网，并利用这些信息生成易于阅读的报告。

你可以将其组织成一份长篇 HTML 文档、一个交互式讲解页面，甚至是幻灯片/演示文稿。让 Claude 使用 SVG 绘制示意图，以帮助可视化内容。

![一个题为“速率限制如何工作”的说明页面，包含目录、TL;DR、四个可折叠的请求路径步骤（链接到源代码行）、已读取文件列表以及带标签页的配置代码片段。](../media/using-claude-code-the-unreasonable-effectiveness-of-html/8190e029a7a24a3b92f02ec719cd7a76c6d21323abe0a878e34b1bf883dad609.png)

*Reports：带有导航、可折叠步骤和选项卡式代码片段的说明文档。*

**示例提示词：**

*我不太明白我们的限流器实际是如何工作的。请阅读相关代码，生成一个单独的 HTML 讲解页面：包含令牌桶流程图、带注释的 3–4 段关键代码片段，以及底部的“易踩坑点”部分。让只通读一次的人也能轻松理解。*

**适用场景：**

- 撰写功能摘要
- 生成说明材料
- 起草每周状态报告
- 创建事故报告
- 制作 SVG 插图、流程图和技术示意图

### 自定义编辑界面 {#custom-editing-interfaces}

有时候，仅通过文本框很难描述你想要的东西。遇到这种场景时，我会经常让 Claude 帮我做一个用完即弃的编辑器，专门针对我正在处理的具体对象：它不是产品，也不是可复用工具，而是一个单独的 HTML 文件，专门为这份数据打造。

诀窍始终是设计一个导出收尾：提供一个“复制为 JSON”或“复制为提示词”按钮，把我在界面里做的任何操作重新转换为可以粘贴到 Claude Code 或提交到文件中的内容。你仍然在闭环中，但这个闭环会紧得多。

![一张 flags.yaml 编辑器渲染为表单的截图，切换开关按流式处理和计费分组，其中一个标志位有依赖警告，并带有一个“Copy diff”按钮；剪贴板中仅包含两个更改过的键名，以及一条粘贴到 Claude 的提示。](../media/using-claude-code-the-unreasonable-effectiveness-of-html/b8592b3b6ec79401ee1f46ac6aa9da9b96fb4b6ecd630c03eacf255211da9067.png)

**示例提示词：**

- *我需要重新排定这 30 个 Linear 工单的优先级。生成一个 HTML 文件，把每个工单做成可拖拽卡片，分布在 Now / Next / Later / Cut 各列中。先按你的最佳判断预排序。再加一个“复制为 Markdown”按钮，导出最终排序，并为每个分组附上一行理由。*
- *这是我们的功能开关配置。构建一个基于表单的编辑器：按模块对开关分组，展示它们之间的依赖关系，如果我启用了某个前置条件仍关闭的开关，就发出警告。再加一个“复制 diff”按钮，只给出发生变化的键。*
- *我在调优这个系统提示词。做一个并排编辑器：左侧是可编辑的提示词，变量槽位要高亮显示；右侧有三个示例输入，可实时重新渲染填充后的模板。再加一个字符/token 计数器和复制按钮。*

**适用场景：**

- 重新排序、分类筛选或分组归类任意内容（工单、测试用例、反馈）
- 编辑结构化配置（功能开关、环境变量、带有约束的 JSON/YAML）
- 借助实时预览调整提示词、模板或文案
- 整理数据集——通过/拒绝数据行、为样本打标签、导出所选内容
- 为文档、转录文本或 diff 添加标注并导出标注结果
- 选择那些难以用文字表达的值：颜色、缓动曲线、裁剪区域、cron 调度表达式、正则表达式

## 常见问题 {#frequently-asked-questions}

以下是关于在 Claude Code 中使用 HTML 最常被问到的问题，并附上我在实践中摸索出的一些实用日常习惯：

### 这不是效率更低吗？ {#isnt-it-less-efficient}

虽然 Markdown 通常使用的 token 更少，但我发现，HTML 更强的表达能力，加上我更可能真正读懂它，意味着整体上能得到更好的输出。在 Opus 4.7 的 1MM 上下文窗口中，额外增加的 token 用量其实并不明显。

### 目前什么时候使用 Markdown？ {#when-do-you-use-markdown-for-now}

老实说，我几乎在所有事情上都已经完全不用 Markdown 了，不过我大概算是非常偏向 HTML 最大化主义那一边的。

### 这就是你取代规划的方式吗？ {#is-this-how-youve-replaced-planning}

我发现，与其只制定一份计划，我更倾向于针对计划的不同部分/阶段创建几个不同的 HTML 文件。例如，我可能会先用 HTML 制作一份实现计划，再另建一个文件来探索 UI，最后制作一个列出所有设计的 HTML 组件。我倾向于保留这些文件，既作为日后的参考，也用于验证。

## 借助 Claude 随时掌握进展 {#staying-in-the-loop-with-claude}

说了这么多，其实想说的是：我之所以使用 HTML 而不是 Markdown，真正原因在于它让我觉得自己与 Claude 的协作更紧密，也更能跟上它的进展。随着 Claude 承担的工作越来越多，我注意到自己审阅计划时没那么细致了，因此我希望找到一种方式，持续参与它的决策，而不是直接把决策权交出去。结果证明，HTML 正是这样的方式。现在，我比以往任何时候都更有参与感，也更清楚正在发生什么。

开始使用 [Claude Code](https://claude.com/product/claude-code)。

*本文由技术团队成员 Thariq Shihipar 撰写，表达了他对使用 HTML 文件配合 Claude Code 的个人看法——以及偏爱。*