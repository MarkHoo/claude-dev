# Claude 5 代模型的上下文工程新规则

针对能力更强的模型，我们移除了 Claude Code 系统提示词中超过 80% 的内容。如何将我们学到的经验应用到你的上下文工程实践中，无论是在 Claude Code 中还是在你自己的智能体中。

- 作者：Thariq Shihipar（技术团队成员）
- 发布日期：2026-07-24
- 链接：<https://claude.dev/blog/the-new-rules-of-context-engineering-for-claude-5-generation-models/>

---

我之前写过文章，讨论如何最有效地[为最新一代 Claude 5 模型编写提示词](https://claude.com/blog/a-field-guide-to-claude-fable-finding-your-unknowns)，以及如何通过与这些模型迭代协作来发现你想构建什么。

但当你向 Claude 发送消息时，提示词只是它获得的上下文中的一小部分。你的大部分上下文由系统提示词、Skills、CLAUDE.md 文件、记忆以及其他来源组装而成。我们称之为[上下文工程](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)，它对你使用 Claude Code 或构建自己的智能体时生成的结果有着重要影响。

与提示词不同，上下文通常会跨许多请求使用，因此它不能过于具体。你如何为 Claude 构建这些通用提示词和指导原则，尤其是在你不知道用户的提示词可能是什么的情况下？

随着 Claude 自身能力不断演进，这一点可能难得出人意料。最近，我们注意到，针对最新一代 Claude 模型的提示方式发生了巨大变化。对于 Claude Opus 5 和 Claude Fable 5 等模型，我们将 [Claude Code](https://claude.com/product/claude-code) 的系统提示词删除了 80% 以上，而我们的编码评测结果没有出现可衡量的下降。

以下是我们在提示这类新模型方面学到的经验，以及你如何利用这些经验来更新你的上下文工程实践。我们已将这些最佳实践整理到 `claude doctor` 中；在 Claude Code 中使用命令 `/doctor`，将你的 skills 和 CLAUDE.md 文件调整到合适规模。

## 解除 Claude 的束缚 {#unhobbling-claude}

总体而言，我们发现自己对 Claude Code 的限制过多，既来自我们的系统提示词，也来自 CLAUDE.md 文件和技能。

例如，当我们查看自己内部使用 Claude Code 的会话记录时，会看到同一个请求中出现多条相互冲突的信息：系统提示、技能和用户请求彼此冲突，产生诸如“酌情保留文档”或“不要添加注释”这样的指令。

![一张图展示了一个汇总的上下文，其中包含一行系统提示“酌情保留文档”、一行技能指令“不要添加注释”，以及一条用户请求“只要让它像旧版本那样工作就行”。](../media/the-new-rules-of-context-engineering-for-claude-5-generation-models/a0c1f3923f1e92004785e35257d3feed5081264767d0a99fa5eb397e2fb6f2e2.png)

通常，Claude 可以理解用户意图并得出正确答案，但在决定采取何种行动之前，Claude 必须更仔细地思考这些重叠且相互冲突的信息。

虽然这些约束曾经是避免最坏情况所必需的，但我们后来发现，[可以删除其中许多约束](../posts/unhobbling-agent-harnesses/)，转而让模型利用周围上下文和判断力。

此外，Claude Code 现在拥有更多工具。过去，Claude 依赖 CLAUDE.md 作为记忆、信息和指导的来源。现在，我们有了 memory、artifacts 和 skills，Claude 可以利用它们开辟跨会话加载和共享上下文的新方式。

## 过去与现在 {#then-and-now}

此前有不少上下文工程最佳实践其实是误区，包括：

![六条旧规则被划掉，每条都指向其替代方案：给 Claude 规则 → 赋予 Claude 判断力；给 Claude 示例 → 设计接口；把所有信息前置 → 使用渐进式披露；重复说明 → 简洁的工具描述；将记忆放在 CLAUDE.md 文件中 → 自动记忆；简单规范 → 丰富参考资料。](../media/the-new-rules-of-context-engineering-for-claude-5-generation-models/aaa82d5934e084f1e509ac1679c26d0d2338d6c995c1c2f349fc12b8a0fd1a9c.png)

### 然后：为 Claude 提供规则 {#then-give-claude-rules}

### 现在：让 Claude 自行判断 {#now-let-claude-use-judgement}

在我们首次推出 Claude Code 时，我们需要确保 Claude 避免最坏情况，例如删除文件。这意味着我们会给出特别强硬的指导，而这些指导可能并不总是正确。例如，以前我们会在系统提示词中说：

*在代码中：默认不写注释。绝不编写多段文档字符串或多行注释块——最多一行简短注释。除非用户要求，否则不要创建规划、决策或分析文档——应基于对话上下文工作，而不是中间文件。*

但对于某些类型的提示词来说，这条指导原则并不适用。以文档为例，用户可能有自己的偏好，或者非常复杂的代码中的某些特定部分可能需要多行注释块。

不过，如果没有这些针对较旧模型的护栏，Claude 编写的注释在很多情况下都会出错，我们不得不接受这种权衡。但较新模型的判断力更强，即使没有明确规则，也能很好地处理这些决策。

在新的系统提示词中，我们写道：*编写代码时要让它读起来与周围代码一致：在注释密度、命名和惯用写法上保持一致。*

### 然后：向 Claude 提供示例 {#then-give-claude-examples}

### 现在：设计接口 {#now-design-interfaces}

使用工具的首要规则一直是给 Claude 提供如何使用工具的示例。而在我们最新的模型中，我们发现提供示例实际上会将它们限制在特定的探索空间内。

![之前：一段约 9,100 个字符的 TodoWrite 工具描述，包含使用时机清单和完整示例。之后：一段简短描述，“为当前会话创建并更新任务列表”，其中包含 pending、in_progress 和 completed 的状态枚举，以及一条规则：一次只能有一个任务处于 in_progress 状态。](../media/the-new-rules-of-context-engineering-for-claude-5-generation-models/8bb6f9365532bb8b19443ad00f230444087a452f776232d05045f1c6c63c3de8.png)

与其使用示例，不如更多思考你的工具、脚本和文件的设计——Claude 有哪些参数，如何让这些参数更具表达力？

例如，在 Todo tool 示例中，仅将 status 列为一个取值为 pending、in_progress 和 completed 的枚举，就会向 Claude 提示如何使用它。关于始终只让一个待办项处于 in_progress 状态的说明，有助于明确我们期望的行为。

### 当时：把所有内容都放在开头 {#then-put-it-all-upfront}

### 现在：使用渐进式披露 {#now-use-progressive-disclosure}

由于 Claude Code 专注于编码，我们的系统提示词中包含了关于如何进行代码审查和验证的详细信息。这些信息并非总是必需，但一旦需要，它们就是关键信息。

从那以后，Claude Code 已经非常善于运用渐进式披露——在恰当的时间加载恰当的上下文。例如，我们将验证和代码审查拆分成独立的 skills，Claude Code 可以有选择地调用它们。

但渐进式披露并不只适用于技能；我们也将其用于工具。我们的一些工具采用“延迟加载”，这意味着智能体在使用这些工具之前，必须先通过 ToolSearch 搜索它们的完整定义。这使我们能够拥有更多工具（例如我们的 Task tools），而这些工具在需要之前不会占用上下文。

同样的原则也适用于你自己的 CLAUDE.md 和 Skill.md 文件。一个常见的误解是，你希望把这些文件做成一个集中式仓库，收纳你*可能*遇到的每一种已知实践，因为否则 Claude 就找不到它们。其实，更应考虑[采用一棵可在适当时机加载的文件树](../posts/lessons-from-building-claude-code-how-we-use-skills/#use-the-file-system-and-progressive-disclosure)。

### 然后：重复你自己 {#then-repeat-yourself}

### 现在：简单的工具描述 {#now-simple-tool-descriptions}

早期的 Claude 模型有时可能需要反复给出指令，并且相比上下文窗口开头，更可能遵循上下文窗口末尾的指令。这意味着，我们的系统提示有时会在主系统提示中加入对工具的引用，同时也会在工具描述中写明指令。

我们发现，可以删除这些重复示例，并将关于如何使用工具的说明放在工具描述中，而不是系统提示词中。

### 当时：CLAUDE.md 文件中的记忆 {#then-memory-in-claudemd-files}

### 现在：Auto-memory {#now-auto-memory}

过去，我们鼓励用户使用 # 快捷键，将内容自动写入他们的 `CLAUDE.md`，从而保存到 Claude 的记忆中。现在，Claude 会自动保存与工作和你本人相关的记忆。

### 当时：简单的规格 {#then-simple-specs}

### 现在：丰富的引用 {#now-rich-references}

在计划模式下，Claude Code  heavily relied on Markdown 文件来保存计划。将这些文件作为计划存储，有助于 Claude 在需要时参考它们。另一个类似的最佳实践是将规格说明存储在代码库中，以便 Claude 在较长期的项目中工作时参考。

不过我们发现，Claude 能够处理越来越复杂的引用内容。它不再局限于简单的 Markdown 文件，而是可以引用由我们新推出的 artifacts 功能创建的 [HTML artifacts](../posts/using-claude-code-the-unreasonable-effectiveness-of-html/)。

你也可以用代码形式为 Claude 提供参考材料。规格说明也可以是一套详细的测试套件，或另一个代码库中 Claude 可能会移植过来的某个函数。

评分准则是另一种形式的参考依据。借助[动态工作流](https://claude.com/blog/a-harness-for-every-task-dynamic-workflows-in-claude-code)并依据这些准则启动验证智能体，Claude 可以尝试验证你在特定领域的判断标准（例如，好的 API 设计应该是什么样）。

## 将其应用到你的场景中 {#applying-this-to-your-context}

综合来看，当你构建自己的上下文时，具体会是什么样？

![上下文窗口被画成一叠内容：最上面是你的提示词，然后是通过 @ 提及的文件、规范、设计稿、代码库和产物等参考资料，接着是系统提示词、CLAUDE.md 文件、技能和记忆。](../media/the-new-rules-of-context-engineering-for-claude-5-generation-models/6c6b396594b664244e31fe5ba0c37619accc4777be823e699906c7a641dfcc60.png)

### 系统提示词 {#system-prompt}

系统提示词与产品上下文紧密相关。它会告诉 Claude 当前运行在哪个产品中，以及正在做什么。对于 Claude Code，你可能永远不会修改它，但如果你正在[构建自己的智能体框架](https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop)，这里就是你应该投入大量时间的地方。

### CLAUDE.md {#claudemd}

让 CLAUDE.md 保持精简，简要说明仓库的用途，但把大部分篇幅用于说明代码库中的坑点和容易踩雷的地方。例如，你的代码可能采用这样的组织方式：类型统一放在一个单体文件中，且只放在那里。避免写明那些 Claude 通过查看文件系统或仓库就能知道的“显而易见”事项。

大量使用渐进式披露。例如，如果你有多条关于如何验证工作的专门说明，就创建一个 verification skill，并在你的 CLAUDE.md 中引用它。

### 技能 {#skills}

可以把[技能看作轻量级指南](../posts/lessons-from-building-claude-code-how-we-use-skills/)，让 Claude 在需要时查找信息。除非是在极其重要的领域，否则不要对它们施加过多限制。

对于较长的技能，应尽可能采用渐进式披露——将其拆分为多个文件并分离出去。

技能最好能体现特定于你、你的团队或产品的观点、知识或最佳实践。

### 参考文献 {#references}

你可以通过 @ 提及文件，将它们包含为参考资料。参考资料使 Claude 能够查阅有关当前计划的深入信息。

这些信息可能位于规格文件、模型稿，甚至整个代码库中。通常，你应优先选择代码形式的文件，因为它们能以 Claude 非常熟悉的语言提供清晰、高保真的指令。例如，相比对设计的文字描述或截图，设计的 HTML 原型稿通常能带来更好的效果。

## 尝试简化 {#try-simplifying}

在你的系统提示词、技能以及 CLAUDE.md 文件中，你可能需要像我们一样进行简化。我们推出了一个名为 `claude doctor` 的新命令，它也能帮助你自动完成这项工作。如果想进一步了解如何专门针对更高级的模型编写提示词，请查看我们的 [Fable 实战指南](https://claude.com/blog/a-field-guide-to-claude-fable-finding-your-unknowns)。

*本文由 Anthropic 技术团队成员 Thariq Shihipar 撰写。*