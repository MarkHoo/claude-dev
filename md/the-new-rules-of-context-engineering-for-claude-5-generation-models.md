# Claude 5 世代模型的上下文工程新规则

我们为更高级的模型删掉了 Claude Code 系统提示词中 80% 以上的内容。如何把这些经验应用到你自己的上下文工程里——无论你用的是 Claude Code，还是在搭自己的智能体。

- 作者：Thariq Shihipar（技术团队成员）
- 发布于：2026-07-24
- URL：<https://claude.dev/blog/the-new-rules-of-context-engineering-for-claude-5-generation-models/>

---

我之前写过一篇关于如何最好地[提示新一代 Claude 5 模型](https://claude.com/blog/a-field-guide-to-claude-fable-finding-your-unknowns)，以及如何通过迭代与它们一起搞清楚你要构建什么。

但当你给 Claude 发一条消息时，提示词只是它拿到上下文里的一小部分。你的上下文大部分来自系统提示词、Skills、CLAUDE.md 文件、记忆以及其他来源。我们称之为[上下文工程](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)，它对你用 Claude Code 生成的结果，或搭自己的智能体时的结果，影响很大。

和一条提示词不同，上下文会跨很多请求通用，因此它不能写得那么具体。你该如何为 Claude 构建这些通用的提示与指导，尤其是在你不知道用户会发来什么提示词的时候？

随着 Claude 自身能力演进，这件事可能出奇地难。最近，我们注意到提示新一代 Claude 模型的方式出现了巨大跃迁。我们删掉了 [Claude Code](https://claude.com/product/claude-code) 系统提示词中 80% 以上的内容，面向 Claude Opus 5 和 Claude Fable 5 这类模型，在我们的编码评测里没有可测量的损失。

以下是我们学到的、关于如何提示这类新模型的经验，以及如何用它来更新你的上下文工程。我们把这些最佳实践放进了 `claude doctor`；在 Claude Code 里运行 `/doctor` 命令，就能为你的技能和 CLAUDE.md 文件调整到合适的体量。

## 给 Claude 松绑 {#unhobbling-claude}

总体而言，我们发现自己过度约束了 Claude Code——既通过系统提示词，也通过 CLAUDE.md 文件和技能。

比如，当我们阅读内部使用 Claude Code 的记录时，会在同一个请求里看到好几条互相冲突的信息：系统提示词说「酌情保留文档」，技能说「不要加注释」，用户请求又说「让它像以前一样跑起来」，彼此打架。

![一份拼装好的上下文，里面同时有系统提示词的一行「酌情保留文档」、技能的一行「不要加注释」，以及用户请求「只要让它像旧版一样工作」。](https://claude.dev/media/a0c1f3923f1e92004785e35257d3feed5081264767d0a99fa5eb397e2fb6f2e2.png)

一般来说，Claude 能理解用户意图，得出正确答案，但在决定怎么做之前，它必须先更仔细地琢磨这些重叠又冲突的信息。

虽然这些约束曾经是避免最坏情况所必需的，但我们后来发现[可以删掉其中很多条](https://claude.dev/blog/unhobbling-agent-harnesses/)，让模型改用周围上下文和自己的判断力。

此外，Claude Code 现在有了更多工具。过去 Claude 依赖 CLAUDE.md 作为记忆、信息和指导的来源。现在我们有了记忆、工件和技能，Claude 可以用它们创造新的方式，跨会话加载和共享上下文。

## 过去与现在 {#then-and-now}

过去不少上下文工程最佳实践已经成了神话，包括：

![六条旧规则被划掉，每条都指向替代方案：给 Claude 规则 → 给 Claude 判断力；给 Claude 示例 → 设计界面；一股脑放在前面 → 渐进式披露；重复自己 → 简洁的工具描述；把记忆放在 CLAUDE.md → 自动记忆；简单规格 → 丰富引用。](https://claude.dev/media/aaa82d5934e084f1e509ac1679c26d0d2338d6c995c1c2f349fc12b8a0fd1a9c.png)

### 过去：给 Claude 规则 {#then-give-claude-rules}

### 现在：让 Claude 运用判断力 {#now-let-claude-use-judgement}

Claude Code 刚推出时，我们需要确保 Claude 避开最坏情况，比如删文件。这意味着我们会给出特别强烈的指导，而这些指导未必总是成立。例如，过去我们在系统提示词里写：

*在代码里：默认不写注释。永远不要写多段落文档字符串或多行注释块——最多一行短注释。除非用户要求，否则不要创建规划、决策或分析文档——从会话上下文工作，而不是中间文件。*

但对某些提示词子集来说，这条指导是错的。在文档场景下，用户可能有自己的偏好；非常复杂的代码里，某些特定部分也可能需要多行注释块。

尽管如此，对于旧模型，如果没有这些护栏，Claude 写出的注释在很多情况下都是错的，我们不得不接受这种权衡。但新模型判断力更好，不需要显式规则也能处理好这些决定。

在新的系统提示词里，我们写的是：*写出的代码要读起来像周围的代码：匹配它的注释密度、命名和惯用法。*

### 过去：给 Claude 示例 {#then-give-claude-examples}

### 现在：设计界面 {#now-design-interfaces}

工具使用的头号规则，是给 Claude 示例，告诉它怎么用。但在最新模型上，我们发现给示例实际上会把它约束在某个探索空间里。

![之前：TodoWrite 工具描述约 9100 字符，全是用的时候该怎么做的清单和完整示例。之后：一句简短描述「为当前会话创建并更新任务列表」，加上 pending、in\_progress 和 completed 的状态枚举，以及一条规则：同一时间只能有一个任务处于 in\_progress。](https://claude.dev/media/8bb6f9365532bbedf1e509ac1679c26d0d2338d6c995c1c2f349fc12b8a0fd1a9c.png)

与其给示例，不如多想想你的工具、脚本和文件该怎么设计——Claude 有哪些参数，这些参数怎样能更有表达力？

比如，在上面那个 Todo 工具的例子里，仅仅把状态列成 pending、in_progress 和 completed 之间的枚举，就向 Claude 暗示了该怎么用它。那条「同一时间只能有一项处于 in_progress」的指令，则帮助界定我们期望的行为。

### 过去：一股脑放在前面 {#then-put-it-all-upfront}

### 现在：使用渐进式披露 {#now-use-progressive-disclosure}

因为 Claude Code 专注编码，我们的系统提示词曾包含关于如何做代码审查和验证的详细信息。这些信息并非总是需要，但一旦需要，就是关键信息。

从那以后，Claude Code 已经非常擅长使用渐进式披露——在合适的时机加载合适的上下文。例如，我们把验证和代码审查移进了各自的技能，Claude Code 可以选择性调用。

但渐进式披露不只适用于技能，我们也把它用在工具上。我们的一些工具是「延迟加载」的，这意味着智能体在使用前，必须用 ToolSearch 搜索它们的完整定义。这让我们可以拥有更多工具（比如 Task 工具），而它们在需要之前不会占用上下文。

同样的做法可以用在你自己的 CLAUDE.md 和 Skill.md 文件上。一个常见误区是，你希望把它们变成一座中央仓库，装进你*可能*遇到的每一种已知实践，因为不然 Claude 就找不到。其实，[考虑建一棵能在正确时机加载的文件树](https://claude.dev/blog/lessons-from-building-claude-code-how-we-use-skills/#use-the-file-system-and-progressive-disclosure)。

### 过去：重复自己 {#then-repeat-yourself}

### 现在：简洁的工具描述 {#now-simple-tool-descriptions}

早期的 Claude 模型有时需要重复的指令，或者更容易听从上下文窗口末尾的指令，而不是开头的指令。这意味着我们的系统提示词有时会在主提示词里引用工具，同时在工具描述里也写上指令。

我们发现可以删掉这些重复示例，把工具使用说明放到工具描述里，而不是系统提示词里。

### 过去：把记忆放在 CLAUDE.md 文件里 {#then-memory-in-claudemd-files}

### 现在：自动记忆 {#now-auto-memory}

过去我们鼓励用户把东西存进 Claude 的记忆，用 # 快捷键自动写入他们的 `CLAUDE.md`。现在，Claude 会自动保存与工作和你相关的记忆。

### 过去：简单规格 {#then-simple-specs}

### 现在：丰富引用 {#now-rich-references}

在规划模式下，Claude Code 很大程度上依赖带计划的 Markdown 文件。把这些文件当成计划存起来，有助于 Claude 在需要时参考。另一条类似的最佳实践，是把规格存进代码库，供 Claude 在跨较长时间的项目里工作时参考。

但我们发现，Claude 能处理越来越复杂的引用。它不再只引用简单的 Markdown 文件，还能引用由我们新的工件功能生成的 [HTML 工件](https://claude.dev/blog/using-claude-code-the-unreasonable-effectiveness-of-html/)。

你也可以用代码的形式给 Claude 引用。一份规格也可以是详细的测试套件，或者是另一个代码库里 Claude 可能要移植的某个函数。

评分标准（rubric）是引用的另一种形式。评分标准让 Claude 能尝试验证你在某个领域的品味（比如好的 API 设计长什么样）：用[动态工作流](https://claude.com/blog/a-harness-for-every-task-dynamic-workflows-in-claude-code)拉起一批带这些评分标准的验证智能体。

## 应用到你自己的上下文里 {#applying-this-to-your-context}

把这一切放在一起，你拼装上下文时会是什么样？

![上下文窗口被画成一摞：最上面是你的提示词，其次是 @ 提及的文件、规格、模型稿、代码库和工件等引用，再往下是系统提示词、CLAUDE.md 文件、技能和记忆。](https://claude.dev/media/6c6b396594b664244e31fe5ba0c37619accc4777be823e699906c7a641dfcc60.png)

### 系统提示词 {#system-prompt}

系统提示词与产品上下文强绑定。它告诉 Claude 它运行在什么产品里、在做什么。对 Claude Code 来说，你大概率永远不会改它；但如果你在[搭建自己的智能体 harness](https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop)，这里就是值得花大量时间打磨的地方。

### CLAUDE.md {#claudemd}

让 CLAUDE.md 保持轻量，简要说明你的仓库是做什么的，但把大部分词元花在代码库内部的坑上。比如，你可以把类型都放在一个单文件里、别处不放。避免陈述 Claude 只要看文件系统或仓库就能明白的「显而易见」的事。

大量使用渐进式披露。比如，如果你有好几条关于如何验证工作的独特指令，就做一项验证技能，再从 CLAUDE.md 里引用它。

### Skills {#skills}

把[技能当作轻量指南](https://claude.dev/blog/lessons-from-building-claude-code-how-we-use-skills/)，让 Claude 在需要时找到信息。除非是在极其重要的领域，否则别把它们写得过度受限。

对长技能，尽量使用渐进式披露——拆成很多文件，再分别展开。

最好的技能，是编码了你、你的团队或产品特有的观点、知识或最佳实践。

### 引用 {#references}

你可以用 @ 提及文件，把它们作为引用包含进来。引用让 Claude 能参考关于当前计划的深度信息。

这些信息可能在规格文件、模型稿，甚至整个代码库里。一般来说，你应该优先选择代码里的文件，因为那能用 Claude 非常熟悉的语言，给它清晰、高保真的指令。比如，一份设计的 HTML 模型稿，通常比文字描述或截图效果更好。

## 试试简化 {#try-simplifying}

在你的系统提示词、技能和 CLAUDE.md 文件里，你可能也需要像我们一样做减法。我们推出了一条新命令 `claude doctor`，它也能帮你自动做这件事。更详细地了解如何针对更高级的模型做提示，请看我们的 [Fable 实战指南](https://claude.com/blog/a-field-guide-to-claude-fable-finding-your-unknowns)。

*本文由 Anthropic 技术团队成员 Thariq Shihipar 撰写。*
