# 构建 Claude Code 的经验教训：提示缓存至关重要

在 Claude Code 中优化提示缓存的最佳实践，包括如何最有效地组织提示词、使用工具，以及分层叠加压缩机制。

- Author: Thariq Shihipar（技术团队成员）
- Published: 2026-04-30
- URL: <https://claude.dev/blog/lessons-from-building-claude-code-prompt-caching-is-everything/>

---

工程界常说“缓存主宰一切”，同样的规则也适用于智能体。

像 Claude Code 这样长时间运行的智能体产品之所以可行，是因为 [**提示缓存**](https://x.com/RLanceMartin/status/2024573404888911886) 让我们能够复用此前往返调用中的计算结果，并显著降低延迟和成本。

在 Claude Code，我们的整个运行框架都是围绕提示缓存构建的。较高的提示缓存命中率可以降低成本，并帮助我们为订阅套餐提供更宽松的速率限制，因此我们会针对提示缓存命中率设置告警，并在命中率过低时判定为 SEV。

以下是我们在大规模优化提示缓存时学到的经验——这些经验往往有悖直觉。

## 规划你的提示词以便缓存 {#lay-out-your-prompt-for-caching}

![系统提示布局，从上到下：基础系统指令和工具（全局缓存）、CLAUDE.md 和 memory（按项目缓存）、env、MCP 和 output style 等会话状态（按会话缓存），以及每轮都会增长的消息。](../media/lessons-from-building-claude-code-prompt-caching-is-everything/8234c2ef7c2f5624440f380ddbd14ca13d87d3c3827148968c1a83a7d86b73f6.png)

*Claude Code 的系统提示词经过组织，使稳定不变的部分保持在缓存中，只有对话本身随着每一轮交互而增长。*

提示缓存通过前缀匹配来工作——API 会缓存从请求开头到每个 `cache_control` 断点之间的所有内容。这意味着你放置内容的顺序非常重要，你希望尽可能多的请求共享同一个前缀。

如何组织提示词不仅影响缓存命中，也影响输出质量——[提示词工程基础](https://claude.com/blog/best-practices-for-prompt-engineering)是这门实践的另一半。

做到这一点的最佳方式是先静态内容，后动态内容。在 [Claude Code](https://claude.com/product/claude-code) 中，具体体现为：

1. **静态系统提示词** 与工具（全局缓存）
2. **CLAUDE.md**（在项目内缓存）
3. **会话上下文**（在会话内缓存）
4. **对话消息**

这样可以让尽可能多的会话共享缓存命中。

但这种做法可能出人意料地脆弱。我们以前曾出于各种原因打破过这种顺序，包括：在静态 system prompt 中放入详细时间戳、以非确定性方式打乱工具定义的顺序，以及更新工具参数（例如 Agent tool 可以调用哪些智能体）。

## 通过消息进行更新 {#use-messages-for-updates}

有时，你放入提示词中的信息可能会过时，例如其中包含了时间信息，或者用户更改了文件。你可能会想更新提示词，但这会导致缓存未命中，最终可能让用户付出相当高的成本。

可以考虑是否能通过智能体下一轮中的消息传入这些信息。在 Claude Code 中，我们会在下一条用户消息或工具结果中添加一个 \<system-reminder> 标签，其中包含供模型使用的更新信息，这有助于保留缓存。

## 不要在会话中途切换模型 {#dont-change-models-mid-session}

提示缓存是模型各自独有的，这会让提示缓存的计算方式变得相当反直觉。

例如，如果你与 Opus 的对话已经进行到 100k 个 token，而你想问一个相当容易回答的问题，那么切换到 Haiku 实际上会比让 Opus 回答更贵，因为我们需要为 Haiku 重建提示缓存。

如果你需要切换模型，最佳方式是使用子代理；沿用上面的例子，你可以部署一个子代理，提示 Opus 针对需要完成的任务，准备一条发给另一个模型的“交接”消息。我们经常在 Claude Code 的 Explore 代理中这样做，这些代理使用 Haiku。

## 切勿在会话过程中添加或移除工具 {#never-add-or-remove-tools-mid-session}

在会话中途更改工具集，是人们破坏提示缓存最常见的方式之一。这看起来很符合直觉——你只应该向模型提供你认为它当下需要的工具。但由于工具属于缓存前缀的一部分，添加或移除工具都会使整个会话的缓存失效。

### 使用 Plan Mode 设计绕过缓存的方案 {#using-plan-mode-to-design-around-the-cache}

[Plan Mode](https://code.claude.com/docs/en/common-workflows) 是围绕缓存约束设计功能的一个很好的例子。直觉上的做法是：当用户进入 Plan Mode 时，把工具集切换为只包含只读工具，但这会让缓存失效。

相反，我们始终在请求中保留*所有*工具，并将 EnterPlanMode 和 ExitPlanMode 本身也作为工具使用。当用户开启 Plan Mode 时，智能体会收到一条系统消息，说明它正处于 Plan Mode，以及相应指令：探索代码库、不要编辑文件，并在计划完成后调用 ExitPlanMode。工具定义始终不会变化。

这还有一个额外好处：由于 EnterPlanMode 是模型可以自行调用的工具，当它检测到棘手问题时，可以自主进入计划模式，而不会造成任何缓存中断。

### 使用工具搜索来延后，而不是移除 {#use-tool-search-to-defer-instead-of-remove}

同样的原则也适用于我们的[工具搜索工具](https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-search-tool)。Claude Code 可能加载了数十个 MCP 工具，在每次请求中都包含所有这些工具成本会很高，但在对话中途移除它们又会破坏缓存。

我们的解决方案：`defer_loading`。我们没有移除工具，而是发送轻量级占位桩（只有工具名称和 `defer_loading: true`），模型可以在需要时通过工具搜索来“发现”相应工具。只有当模型选择某个工具时，才会加载完整的工具 schema。由于相同的占位桩始终以相同顺序出现，缓存前缀因此保持稳定。

你也可以通过我们的 API 使用[工具搜索工具](https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-search-tool)来简化此操作。

## 在不破坏缓存的情况下压缩上下文 {#compacting-without-breaking-the-cache}

![压缩如何与提示缓存协同工作。之前：system 和 tools，再加上多轮对话，上下文窗口几乎已满。一个分叉的压缩调用复用相同的前缀以命中缓存，价格仅为十分之一，附加“总结这段对话”，并返回约 20k 个 token 的摘要。之后：system 和 tools、一个 compact\_boundary、对话摘要、重新附加的文件和上下文，以及留给新对话的空间。](../media/lessons-from-building-claude-code-prompt-caching-is-everything/75fb66a792d269a2b47976ee5eda71cdd4e8e17aa3fb7ff4049b836113000dfc.png)

*当上下文窗口占满时，Claude Code 会派生一个缓存调用来总结对话，然后用该摘要替代原始消息继续执行。*

[上下文压缩](https://platform.claude.com/docs/en/build-with-claude/compaction)是指上下文窗口耗尽时发生的过程。我们会总结到目前为止的对话，并使用该摘要继续新的会话。

压缩会与提示缓存产生相互作用，而且这种相互作用很容易被弄错。要压缩一段对话，你必须把完整对话发送给模型，让它写出摘要。最简单的做法是使用一次独立的 API 调用，配上单独的系统提示词（类似“总结这段内容”），并且不附带任何工具；但这恰恰是成本陷阱所在。提示缓存只有在请求前缀与已缓存内容从开头起逐字节一致时才会生效。你的主对话是在某个系统提示词和工具集下缓存的；摘要调用则使用不同的系统提示词且不附带工具，因此两者的前缀从第一个 token 起就分叉，缓存完全无法命中。最终，你要为发送进去的整段对话按完整的未缓存输入费率付费——而对话越长（也就越需要压缩），这一次调用就越昂贵。

### 解决方案：缓存安全的 fork {#the-solution-cache-safe-forking}

当我们执行压缩时，会使用与父对话*完全相同*的系统提示词、用户上下文、系统上下文和工具定义。我们会将父对话的消息前置，然后在末尾把压缩提示词作为一条新的用户消息追加进去。

从 API 的角度来看，这个请求与父级的上一次请求几乎完全相同——相同的前缀、相同的工具、相同的历史记录——因此会复用缓存的前缀。唯一新增的 token 是压缩提示词本身。

不过，这也确实意味着我们需要预留一个“压缩缓冲区”，以便上下文窗口中有足够空间容纳压缩后的消息和摘要输出 token。

压缩很棘手，但幸运的是，你不必自己走一遍这些弯路——基于我们从 Claude Code 中积累的经验，我们已经把[压缩](https://platform.claude.com/docs/en/build-with-claude/compaction#prompt-caching)直接内置到 API 中，因此你可以在自己的应用程序中应用这些模式。

## 经验教训 {#lessons-learned}

以下是我们在构建智能体时发现的几种有助于优化提示缓存的模式：

1. **提示词缓存是前缀匹配。** 前缀中任何位置的任何改动都会使其后的所有内容失效。整个系统的设计都要围绕这一约束展开。只要把顺序安排好，大部分缓存就会自然生效。
2. **使用 messages，而不是修改系统提示词。** 你可能会想通过编辑系统提示词来完成诸如进入 plan mode、更改日期等操作，但实际上更好的做法是在对话过程中把这些内容插入 messages。
3. **不要在对话中途更改 tools 或 models。** 通过 tools 表达状态转换（如 plan mode），而不是更改工具集。采用延迟加载工具的方式，而不是移除 tools。
4. **像监控正常运行时间一样监控缓存命中率。** 我们会针对缓存中断设置告警，并将其视为事故。[缓存未命中率仅仅相差几个百分点](../posts/what-a-task-costs-on-opus-5-5/)，就可能显著影响成本和延迟。
5. **Fork 操作需要共享父级前缀。** 如果需要执行旁路计算（压缩、摘要、技能执行），请使用完全相同的缓存安全参数，以便命中父级前缀上的缓存。

Claude Code 从一开始就围绕提示缓存构建；为了在构建智能体时获得最佳效果，我们也建议你这样做。

[*立即开始*](https://code.claude.com/docs/en/overview) *使用 Claude Code。*

*本文由 Claude Code 团队的技术成员 Thariq Shihipar 撰写。*