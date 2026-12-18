# 像智能体一样观察：我们如何在 Claude Code 中设计工具

了解 Claude Code 团队如何从模型视角出发设计、测试和演进工具。

- 作者：Thariq Shihipar（技术人员）
- 发布日期：2026-04-10
- URL：<https://claude.dev/blog/seeing-like-an-agent/>

---

构建智能体框架时，最难的部分之一就是构造它的工具。

Claude 的所有行动都通过[工具调用](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview)完成，但在 Claude API 中，可以使用 [bash](https://platform.claude.com/docs/en/agents-and-tools/tool-use/bash-tool)、[skills](https://code.claude.com/docs/en/skills) 和 [code execution](https://platform.claude.com/docs/en/agents-and-tools/tool-use/code-execution-tool) 等原语以多种方式构造工具。（你可以在 [@RLanceMartin 的新文章](https://x.com/RLanceMartin/status/2027450018513490419) 中进一步了解 Claude API 的编程式工具调用。）

那么，你会如何设计智能体的工具？是给它一个通用工具，比如 bash 或代码执行？还是给它五十个专用工具，每个用例一个？

要设身处地地从模型的角度思考，想象你拿到了一道很难的数学题。你会想要哪些工具来解决它？这取决于你自己的技能组合！

纸笔是最低配置，但你会受限于手动计算。计算器会更好，但你需要知道如何操作更高级的功能。最快且最强大的选择是计算机，但你必须知道如何使用它来编写并执行代码。

这是一个用于设计你的智能体的实用框架。你希望为它提供贴合其自身能力的工具。但你怎么知道这些能力是什么呢？你需要留心观察、阅读它的输出并不断实验。你会学会像智能体一样看待问题。

如果你正在构建智能体，就会遇到我们曾遇到的同样问题：什么时候该添加工具，什么时候该移除工具，以及如何区分这两种情况。下面是我们在构建 Claude Code 时给出的答案，也包括我们最初判断错的地方。

## 使用 AskUserQuestion 工具改进需求引导 {#improving-elicitation-with-the-askuserquestion-tool}

![图表标题为“找到最佳平衡点”：从“没有结构”到“过于死板”的连续范围。修改后的 Markdown 输出位于“没有结构”一端附近（自由但杂乱，难以格式化）。一个 ExitPlanTool 参数位于“过于死板”一端附近（计划已经形成，因此提问来得太晚）。AskUserQuestion 工具在中间被突出显示（结构化、可组合，并且有清晰的界面呈现）。](../media/seeing-like-an-agent/047bf332e6ff4962c8faee154feb4060e1f5a2b0cc73cf5235f9ce8c1d9e3890.png)

在开发 AskUserQuestion 工具时，我们的目标是提升 Claude 提问的能力（通常称为引导式提问）。

虽然 Claude 可以直接以纯文本提问，但我们发现，回答这些问题似乎会耗费不必要的时间。我们怎样才能降低这种摩擦，并提升用户与 Claude 之间沟通的带宽呢？

### 尝试 1：编辑 ExitPlanTool {#attempt-1-editing-the-exitplantool}

我们尝试的第一种方法，是给 ExitPlanTool 增加一个参数，使其除了计划之外还能返回一组问题。这是最容易实现的修复方案，但却让 Claude 感到困惑，因为我们同时要求它给出一份计划和一组关于该计划的问题。如果用户的回答与计划中的内容冲突怎么办？Claude 是否需要调用 ExitPlanTool 两次？我们知道这种做法行不通，于是只得重新思考方案。（你可以在[我们关于提示缓存的文章](https://x.com/trq212/status/2024574133011673516)中了解更多我们为何创建 ExitPlanTool 的原因）

### 尝试 2：更改输出格式 {#attempt-2-changing-output-format}

接下来，我们尝试更新 Claude 的输出指令，使其使用一种稍作修改的 Markdown 格式来提问。例如，我们可以要求它输出一份以项目符号列出的问题列表，并在括号中给出备选项。然后，我们可以解析这些问题，并将它们格式化为面向用户的 UI。

Claude 通常能生成这种格式，但并不稳定。它可能会追加多余的句子、遗漏选项，或者完全舍弃这种结构。于是转向下一种方法。

### 第 3 次尝试：AskUserQuestion 工具 {#attempt-3-the-askuserquestion-tool}

![Claude Code 终端中的 AskUserQuestion 工具：包含 Paradigm、Theme、Snacks、Indentation 和 Submit 标签页，显示问题“这个项目你更喜欢哪种编程范式？”，以及带编号的选项：函数式、面向对象、过程式、混合式、自行输入和聊聊这个问题。](../media/seeing-like-an-agent/155e8e285e14309b55a9f5342ffd62d3bfb45be1a66d48c2496818836cb4062a.png)

最终，我们确定创建一款 Claude 可以随时调用的工具，但会特意提示它在 plan mode 期间调用。当该工具触发时，我们会显示一个模态框来展示问题，并阻塞智能体的循环，直到用户作答。

这个工具让我们能够提示 Claude 生成结构化输出，并帮助我们确保 Claude 为用户提供多个选项。它还为用户提供了组合这一功能的方式，例如在 [Agent SDK](https://platform.claude.com/docs/en/agent-sdk/overview) 中调用它，或在 skills 中引用它。

最重要的是，Claude 似乎很愿意调用这个工具，而且我们发现它的输出效果很好。毕竟，如果 Claude 不理解如何调用某个工具，即便它设计得再好也无法发挥作用。

这就是 Claude Code 中引导机制的最终形态吗？我们并不这么认为。随着 Claude 能力不断提升，服务于它的工具也必须随之演进。下一节将展示一个案例：某个曾经很有帮助的工具开始产生阻碍。

### 能力更新：任务与待办事项 {#updating-with-capabilities-tasks-todos}

![图示，标题为“从待办事项到任务”：左侧是一个智能体，旁边有一份清单（设置项目、编写测试、实现功能、部署）。一支标有“模型能力提升”的箭头指向右侧；右侧，Agent A 和 Agent B 共享带有依赖关系的任务：Task 1 和 Task 2 已完成，并汇入正在进行的 Task 3，其后是 Task 4。](../media/seeing-like-an-agent/6ec2a2426b22bc0a627a34ed01cf7db43d6b9ea3b67f824363f8b3511e4e52e8.png)

当我们首次推出 Claude Code 时，我们意识到模型需要一个[待办事项列表](https://platform.claude.com/docs/en/agent-sdk/todo-tracking)来帮助它不偏离任务。可以在开始时写下待办事项，并在模型完成工作后逐项勾选。为此，我们为 Claude 提供了 TodoWrite 工具，用于写入或更新待办事项，并将其显示给用户。

但即便如此，我们经常发现 Claude 会忘记自己该做什么。为适应这种情况，我们每 5 轮插入一次系统提醒，提醒 Claude 其目标。

随着模型能力不断提升，它们发现待办事项列表存在局限。收到待办事项列表提醒会让 Claude 认为，它必须坚持按列表执行，而不是在意识到需要改变方向时修改列表。我们还看到，Opus 4.5 在使用子代理方面也明显更好了，但子代理该如何在共享的待办事项列表上协同呢？

看到这一点后，我们用 [Task tool](https://x.com/trq212/status/2014480496013803643) 取代了 TodoWrite 功能。待办事项的重点是让模型按计划推进，而任务则帮助智能体相互沟通。任务可以包含依赖项、跨子智能体共享更新，模型也可以修改和删除这些任务。

随着模型能力不断提升，模型曾经需要的工具现在可能反而成为限制。持续重新审视关于需要哪些工具的既有假设非常重要。/posts/the-new-rules-of-context-engineering-for-claude-5-generation-models/ 这也是为什么坚持支持一小组能力特征相当相似的模型很有用。

## 设计搜索界面 {#designing-a-search-interface}

我们构建的影响最深远的工具，是那些让 Claude 能够自行找到所需上下文的工具。

Claude Code 最初在内部发布时，我们使用了 RAG：向量数据库会预先为代码库建立索引，框架会在每次响应前检索相关代码片段并交给 Claude。尽管 RAG 强大且快速，但它需要建立索引和配置，并且在许多不同环境中可能很脆弱。最重要的是，这些上下文是*交给* Claude 的，而不是 Claude 自己找到的。

但是，如果 Claude 能在网络上搜索，为什么它不能也搜索你的代码库呢？通过给 Claude 提供一个 Grep 工具，我们可以让它自行搜索文件并构建上下文。

随着 Claude 变得更智能，在获得合适工具的情况下，它会越来越擅长构建自己的上下文。

我们推出 [Agent Skills](https://agentskills.io/home) 时，正式确立了渐进式披露的理念，即智能体能够通过探索逐步发现相关上下文。

Claude 现在可以读取技能文件，而这些文件又可以引用其他文件，模型能够递归读取这些文件。事实上，技能的一种常见用途是为 Claude 增加更多搜索能力，例如向它提供有关如何使用 API 或查询数据库的说明。

在一年时间里，Claude 从几乎无法构建自己的上下文，发展到能够跨多个文件层级进行嵌套搜索，找到所需的确切上下文。

渐进式披露如今是我们常用的一项技术，用于在不新增工具的情况下添加新功能。下一节将解释原因。

## 渐进式披露：Claude Code Guide agent {#progressive-disclosure-the-claude-code-guide-agent}

Claude Code 目前有 \~20 个工具，我们团队经常重新评估：是否必须保留所有这些工具，Claude 才能发挥最大效能。新增一个工具的门槛很高，因为这会让模型多一个需要考虑的选项。

例如，我们注意到 Claude 对如何使用 Claude Code 的了解还不够。如果你问它如何添加 MCP，或者某个斜杠命令有什么作用，它也无法回答。

我们本可以把所有这些信息都放进系统提示词中，但鉴于用户很少问到这些内容，这样做只会增加上下文腐化，并干扰 Claude Code 的主要工作：编写代码。

于是我们尝试了渐进式披露：给 Claude 一个文档链接，让它可以在需要时加载和搜索。这奏效了，但 Claude 会把大段文档拉入上下文，只为了找到用户本可以用一句话得到的答案。

因此我们构建了 Claude Code Guide——每当用户询问 Claude Code 本身时，Claude 都会调用的一个子代理。该子代理会在自己的上下文中完成文档搜索，遵循关于如何搜索以及提取哪些内容的详细指令，并且只返回答案。主代理的上下文则保持干净。

虽然这并不是一个完美的解决方案（当你询问 Claude 如何自行配置时，它仍可能感到困惑），但我们确实在不新增工具的情况下扩展了 Claude 的动作空间。

### 像智能体一样观察是一门艺术，而非科学 {#seeing-like-an-agent-is-an-art-not-a-science}

为模型设计工具既是一门科学，也是一门艺术。它在很大程度上取决于你使用的模型、智能体的目标以及智能体运行所处的环境。

我们最重要的建议是什么？多实验，认真查看输出，尝试新做法。最重要的是，试着用智能体的视角看问题。

*立即开始使用 [Claude Code](https://claude.com/product/claude-code)。*

***关于作者：*** *Thariq Shihipar 是 Anthropic 的技术团队成员，从事 Claude Code 相关工作。*