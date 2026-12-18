# 像智能体一样看问题：Claude Code 如何设计和调整工具

从 AskUserQuestion 到渐进式披露：Claude Code 团队如何通过站在模型视角思考，来设计、测试并迭代工具。

- 作者：Thariq Shihipar（技术团队成员）
- 发布于：2026-04-10
- URL：<https://claude.dev/blog/seeing-like-an-agent/>

---

构建智能体 harness 最困难的部分之一，就是构造它的工具。

Claude 完全通过[工具调用](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview)来行动，但在 Claude API 里，可以用 [bash](https://platform.claude.com/docs/en/agents-and-tools/tool-use/bash-tool)、[技能](https://code.claude.com/docs/en/skills)和[代码执行](https://platform.claude.com/docs/en/agents-and-tools/tool-use/code-execution-tool)等原语，以多种方式构造工具。（你可以在 [@RLanceMartin 的新文章](https://x.com/RLanceMartin/status/2027450018513490419)中读到更多关于 Claude API 里程序化工具调用的内容。）

那么，你该如何设计智能体的工具？给它一个像 bash 或代码执行这样的通用工具？还是给五十个专用工具，每个用例配一个？

要站到模型的立场上想，可以想象它拿到了一道很难的数学题。解决它需要什么工具？这取决于它自己的技能组合！

纸和笔是最低配置，但你会被手工计算限制住。计算器更好，但你得知道怎么操作那些更高级的功能。最快、最强的选项是计算机，但你得会用写代码并执行代码。

这是设计智能体时很有用的一个框架：你要给它适合它自身能力的工具。但你怎么知道这些能力是什么？留心观察、读它的输出、做实验。你会学着像智能体一样看问题。

如果你在构建智能体，就会遇到和我们一样的问题：什么时候该加一个工具，什么时候该删掉一个工具，又该怎么判断。本文记录了我们在开发 Claude Code 过程中对这些问题的回答，包括我们一开始做错的地方。

## 用 AskUserQuestion 工具改进引导式提问 {#improving-elicitation-with-the-askuserquestion-tool}

![一张标题为「找到甜蜜点」的示意图：横轴从「毫无结构」延伸到「过于死板」。改造过的 Markdown 输出靠近「毫无结构」一端（自由但混乱、难以格式化）。ExitPlanTool 的参数靠近「过于死板」一端（计划已经成型，此时再提问为时已晚）。AskUserQuestion 工具被高亮在中间：结构化、可组合，并且有清晰的界面呈现。](https://claude.dev/media/047bf332e6ff4962c8faee154feb4060e1f5a2b0cc73cf5235f9ce8c1d9e3890.png)

在构建 AskUserQuestion 工具时，我们的目标是提升 Claude 提问的能力（通常称为 elicitation）。

虽然 Claude 本来就能用纯文本提问，但我们发现回答这些问题感觉会花掉不必要的时间。怎样才能降低这种摩擦，提高用户与 Claude 之间沟通的带宽？

### 尝试一：改造 ExitPlanTool {#attempt-1-editing-the-exitplantool}

我们试过的第一种办法，是给 ExitPlanTool 加一个参数，让它能在计划旁边附带一组问题。这是最容易实现的修法，但它把 Claude 搞糊涂了，因为我们同时在索要一份计划，以及一组关于这份计划的问题。如果用户的回答和计划里写的内容冲突怎么办？Claude 是不是得再调用一次 ExitPlanTool？我们知道这条路走不通，于是回到了绘图板前。（你可以在[我们关于提示词缓存的文章](https://x.com/trq212/status/2024574133011673516)里读到更多关于当初为什么要做 ExitPlanTool 的内容。）

### 尝试二：改变输出格式 {#attempt-2-changing-output-format}

接下来，我们试着更新 Claude 的输出指令，让它使用一种稍作修改的 Markdown 格式来提问。比如，我们可以要求它输出一组项目符号列表式的问题，并把备选选项放在方括号里。然后我们可以解析这个问题，并把它格式化成给用户看的界面。

Claude 通常能产出这种格式，但并不稳定。它会追加额外的句子、丢掉选项，或者干脆放弃这套结构。于是我们转向下一种方案。

### 尝试三：AskUserQuestion 工具 {#attempt-3-the-askuserquestion-tool}

![Claude Code 终端中的 AskUserQuestion 工具：有 Paradigm、Theme、Snacks、Indentation 和 Submit 等标签页，问题是「这个项目你更偏好哪种编程范式？」，编号选项包括 Functional、Object-Oriented、Procedural、Mixed、Type something 以及 Chat about this。](https://claude.dev/media/155e8e285e14309b55a9f5342ffd62d3bfb45be1a66d48c2496818836cb4062a.png)

最终，我们做的是一个 Claude 在任何时候都能调用的工具，但在规划模式下会特别提示它使用。工具触发时，我们会显示一个模态窗口来呈现问题，并阻塞智能体的循环，直到用户作答。

这个工具让我们能以结构化输出的方式提示 Claude，也帮助我们确保 Claude 给用户提供多个选项。它还为用户提供了组合这一能力的方式，比如在 [Agent SDK](https://platform.claude.com/docs/en/agent-sdk/overview) 中调用它，或在技能里引用它。

最重要的是，Claude 似乎很喜欢调用这个工具，而且我们发现它输出的效果很好。毕竟，设计得再好的工具，如果 Claude 不理解怎么调用，也起不了作用。

这就是 Claude Code 中引导式提问的最终形态吗？我们对此表示怀疑。随着 Claude 能力越来越强，服务它的工具也必须一起演进。下一节就展示了一个曾经有用的工具如何开始变成阻碍的案例。

### 随能力更新：任务与待办 {#updating-with-capabilities-tasks-todos}

![一张标题为「从待办到任务」的示意图：左边是一个智能体，拿着一份清单（搭建项目、写测试、实现功能、部署）。一条标注为「模型进步」的箭头指向右边，那里 Agent A 和 Agent B 共享带有依赖关系的任务：Task 1 和 Task 2 已完成并汇入正在进行的 Task 3，其后是 Task 4。](https://claude.dev/media/6ec2a2426b22bc0a627a34ed01cf7db43d6b9ea3b67f824363f8b3511e4e52e8.png)

Claude Code 刚推出时，我们意识到模型需要一个[待办清单](https://platform.claude.com/docs/en/agent-sdk/todo-tracking)来保持进度。待办可以在开始时写好，随着模型推进工作逐项勾选。为此，我们给了 Claude TodoWrite 工具，用来写入或更新待办，并把它们展示给用户。

但即便如此，我们还是经常看到 Claude 忘了自己该做什么。为了适应这一点，我们每 5 轮插入一次系统提醒，提醒 Claude 记住自己的目标。

随着模型进步，它们开始觉得待办清单是一种限制。收到待办清单提醒，会让 Claude 以为自己必须坚持照着清单走，而不是在意识到需要改变方向时修改清单。我们还看到 Opus 4.5 在使用子智能体方面变得出色得多，但子智能体要如何在一个共享待办清单上协同呢？

看到这一点后，我们用 [Task 工具](https://x.com/trq212/status/2014480496013803643)替换了 TodoWrite 功能。待办的重点是让模型保持在轨道上，而任务则帮助智能体彼此沟通。任务可以包含依赖关系、在子智能体之间共享更新，模型也可以修改和删除任务。

随着模型能力提升，模型曾经需要的工具现在可能反过来束缚它们。重要的是，要[不断重新审视关于需要哪些工具的旧假设](https://claude.dev/blog/the-new-rules-of-context-engineering-for-claude-5-generation-models/)。这也是为什么坚持只支持一小组能力特征相当接近的模型会很有用。

## 设计搜索界面 {#designing-a-search-interface}

我们构建过的影响最深远的工具，是那些让 Claude 能自己找到上下文的工具。

Claude Code 最初在内部发布时，我们用的是 RAG：向量数据库会预先为代码库建立索引，harness 在每次响应前检索相关片段并交给 Claude。RAG 强大而快速，但它需要索引和配置，在很多不同环境里都可能很脆弱。最关键的是，Claude 是被*递给*这些上下文，而不是自己找到上下文。

但如果 Claude 能在网上搜索，为什么它不能在代码库里搜索？通过给 Claude 一个 Grep 工具，我们就能让它自己搜索文件、构建上下文。

随着 Claude 变得更聪明，只要给它合适的工具，它就越来越擅长构建自己的上下文。

当我们推出 [Agent Skills](https://agentskills.io/home) 时，正式确立了渐进式披露的理念：智能体可以通过探索逐步发现相关上下文。

Claude 现在可以读取技能文件，而这些文件又可能引用其他文件，模型可以递归读取。事实上，技能的一个常见用途，就是为 Claude 增加更多搜索能力，比如教它如何使用某个 API，或如何查询数据库。

在一年时间里，Claude 从不太能构建自己的上下文，变成了可以跨多层文件做嵌套搜索，找到它需要的精确上下文。

现在，渐进式披露已经成为我们用来增加新功能、同时不增加工具数量的常用技术。下一节会解释原因。

## 渐进式披露：Claude Code Guide 智能体 {#progressive-disclosure-the-claude-code-guide-agent}

Claude Code 目前有约 20 个工具，我们的团队会频繁复查：要让 Claude 发挥最大效能，是否真的需要这么多工具。新增一个工具的门槛很高，因为这会让模型多一个需要思考的选项。

比如，我们注意到 Claude 对如何使用 Claude Code 了解得不够。如果你问它怎么添加 MCP，或者某个斜杠命令是做什么的，它答不上来。

我们本可以把这些信息全塞进系统提示词，但考虑到用户很少问这类问题，这会增加上下文腐化，并干扰 Claude Code 的主要任务：写代码。

于是我们尝试了渐进式披露：给 Claude 一个文档链接，让它在需要时加载并搜索。这奏效了，但 Claude 会把大块文档拉进上下文，只为找到一句用户本来就能直接得到的答案。

所以我们构建了 Claude Code Guide —— 每当用户问到 Claude Code 本身时，Claude 就会调用这个子智能体。子智能体在自己的上下文里做文档搜索，遵循关于如何搜索、提取什么的详细指令，然后只把答案交回来。主智能体的上下文保持干净。

虽然这还不是完美方案（当你问它如何配置自己时，Claude 仍可能困惑），但我们确实做到了在不新增工具的前提下，把新东西加进 Claude 的行动空间。

### 像智能体一样看问题是一门艺术，不是科学 {#seeing-like-an-agent-is-an-art-not-a-science}

为模型设计工具，既是一门科学，同样也是一门艺术。它在很大程度上取决于你用的模型、智能体的目标，以及它运行的环境。

我们最好的建议是什么？频繁做实验，读它的输出，尝试新东西。最重要的是，试着像智能体一样看问题。

*今天就上手 [Claude Code](https://claude.com/product/claude-code) 吧。*

***关于作者：** *Thariq Shihipar 是 Anthropic 的技术团队成员，从事 Claude Code 相关工作。*
