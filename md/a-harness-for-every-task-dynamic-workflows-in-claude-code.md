# 为每项任务配备合适的框架：Claude Code 中的动态工作流

Claude Code 现在可以即时编写并编排自己的多智能体框架。下面介绍动态工作流如何运作，以及哪些模式能充分发挥它们的优势。

- 作者：Thariq Shihipar 和 Sid Bidasaria（技术团队成员）
- 发布于：2026-06-02
- 网址：<https://claude.dev/blog/a-harness-for-every-task-dynamic-workflows-in-claude-code/>

---

上周，我们在 Claude Code 中发布了[动态工作流](https://code.claude.com/docs/en/workflows)。Claude 现在可以即时编写自己的[运行框架](https://code.claude.com/docs/en/glossary#agentic-harness)，并针对当前任务进行定制。

尽管默认的 [Claude Code](https://claude.com/product/claude-code) 运行框架是为编码而构建的，但它也适用于许多其他类型的任务，因为事实证明，许多任务都类似于编码任务。不过，对于某些类别的任务，我们需要在 Claude Code 之上构建定制运行框架，才能达到最佳表现，例如 [研究](https://support.claude.com/en/articles/11088861-using-research-on-claude)、[安全分析](https://support.claude.com/en/articles/11932705-automated-security-reviews-in-claude-code)、[智能体团队](https://code.claude.com/docs/en/agent-teams) 或 [代码审查](https://code.claude.com/docs/en/code-review)。

工作流使你能够动态创建基于 Claude Code 构建的框架，使 Claude 能够以更原生的方式解决所有这些问题。你还可以与他人共享并复用这些工作流。

在本文中，我会分享自己最初使用工作流时的经验与收获，帮助你充分利用其优势。请记住，最佳实践仍在不断发展：动态工作流通常会消耗更多 token，更适合复杂、高价值任务。

## 示例提示词 {#example-prompts}

在深入技术细节之前，我想先给出几个示例提示词，帮助你思考借助工作流可以实现哪些可能：

这个测试大约每 50 次运行会失败 1 次。搭建一个工作流来复现它。针对这个竞态条件提出多种相互竞争的理论，直到有一个理论经得住证据检验才停止。

"使用工作流，梳理我最近 50 次会话，挖掘其中我反复做出的修正，并将反复出现的修正转化为 `CLAUDE.md` 规则"

使用工作流梳理 Slack 中 #incidents 频道过去六个月的记录，找出反复出现但无人提交工单的根因。

拿我的商业计划书运行一个工作流，让不同的智能体分别从投资人、客户和竞争对手的角度对它进行严格剖析。

这里有一个包含 80 份简历的文件夹，请使用工作流按后端岗位对它们进行排名，并复核前十名。使用 AskUserQuestion 工具向我提问，以确定评分标准。

"I need to come up with a name for this CLI tool. Use a workflow to brainstorm a bunch of options and run a tournament to pick the top 3." 翻译为中文是：

"I need to come up with a name for this CLI tool. Use a workflow to brainstorm a bunch of options and run a tournament to pick the top 3."

等等，我需要直接给出译文。应为："我需要给这个 CLI 工具起个名字。用工作流集思广益想出一批备选方案，并通过锦标赛式筛选选出前三名。"

"使用工作流在所有地方将我们的 User model 重命名为 Account。"

“逐条检查我的博客文章草稿，并使用工作流对照代码库核实每一项技术论断；我不想发布任何有误的内容。”

## 动态工作流的工作原理 {#how-dynamic-workflows-work}

动态工作流会执行一个 JavaScript 文件，其中有一些特殊函数，用于生成并协调 [子代理](https://code.claude.com/docs/en/sub-agents)：

![标注了各选项的 agent(prompt, opts) 函数：prompt 是唯一必需的输入，schema 返回经过验证的 JSON，model 选择 opus、sonnet 或 haiku，isolation 取 worktree 或 remote，agentType 选择 subagent。其下方，parallel() 并行扇出并等待全部完成；pipeline() 将每一项以流式方式依次通过每个阶段。](../media/a-harness-for-every-task-dynamic-workflows-in-claude-code/405c8b387ec2cc574e6d48edba5431e02e23e4fca7c31d51184fc9738eaef70b.png)

*工作流脚本的三个构建块：agent() 派生一个子代理；parallel() 和 pipeline() 组合多个子代理。*

动态工作流还包含 JSON、Math 和 Array 等标准 JavaScript 函数，可帮助处理数据。

尤其有用的是，动态工作流能够决定智能体使用哪些模型，以及子智能体是否各自在其工作树中运行，从而使 Claude 能够选择所需的智能水平和隔离级别。

如果工作流被中断，例如由于用户操作或退出终端，恢复会话后工作流将从中断处继续执行。

## 为什么使用动态工作流 {#why-dynamic-workflows}

当你要求默认的 Claude Code 执行框架完成某项任务时，它需要在同一个上下文窗口中同时规划和执行。对许多编码任务来说，这非常有效，但在长时间运行、大规模并行、高度结构化和/或对抗性任务中，它可能会失效。

这是因为，Claude 在单个上下文窗口中处理复杂任务的时间越长，就越容易出现几种特定的失败模式：

- **智能体惰性**是指 Claude 在面对尤其复杂、包含多个部分的任务时提前停下，在只取得部分进展后就宣布任务完成，例如在安全审查中只处理了 50 项中的 35 项。
- **自我偏好偏差**是指 Claude 更倾向于偏爱自己的结果或发现，尤其是在被要求依据评分标准验证或评判这些结果或发现时。
- **目标漂移**是指在多轮对话中逐渐偏离原始目标，尤其是在上下文压缩之后。每一次摘要化都会造成信息损失，边界情况要求或“不要做 X”这类约束等细节可能会丢失。

创建工作流有助于应对这些问题：它可以编排多个独立的 Claude 子代理，让它们各自拥有上下文窗口，并专注于相互隔离的目标。

## 动态工作流与静态工作流 {#dynamic-vs-static-workflows}

你可能此前已经使用 Claude Agent SDK 或 `claude -p` 创建了一个静态工作流，用于协调多个 Claude Code 实例协同工作。

但由于静态工作流需要适用于所有边界情况，它们通常更通用。借助 [Claude Opus 4.8](https://www.anthropic.com/news/claude-opus-4-8) 和动态工作流，Claude 现在已具备足够能力，能够编写为你的用例量身定制的自定义框架。

![问题“我们是否应将结账服务迁移到新服务商？”的两种处理方式。静态框架执行五次网络搜索、抓取结果、验证并总结成一份通用研究报告。动态工作流读取计费代码，根据新服务商的文档逐项核对功能，按真实交易量测算成本，进行反方论证，最终给出明确建议。](../media/a-harness-for-every-task-dynamic-workflows-in-claude-code/fb7abff3846443de3b59b23208f0019bad6eb2555e5dd945594438ce4ee143c1.png)

*静态执行框架对每个问题都会执行相同的步骤；动态工作流则会根据当前问题量身调整。*

## 使用动态工作流时的实用模式 {#helpful-patterns-when-using-dynamic-workflows}

只需请 Claude 创建一个动态工作流，你就可以开始使用；或者使用触发词“`ultracode`”，确保 Claude Code 创建工作流。

不过，建立关于动态工作流如何运作的心智模型，将有助于你理解何时使用它们，以及如何通过提示词来引导 Claude。

Claude 在构建工作流时可能会使用并组合以下几种常见模式：

![六种工作流模式的小图示：分类后行动、扇出后综合、对抗式验证、生成后过滤、锦标赛，以及循环直到完成。](../media/a-harness-for-every-task-dynamic-workflows-in-claude-code/0a60d2d8c1dbddc23694ead5848908e1f2c9ef9e57ed0fbdbf53a0dc11e9ed16.png)

*Claude 组合工作流的六种模式。*

### 分类后行动 {#classify-and-act}

使用分类器智能体判断任务类型，然后根据任务将其路由到不同的智能体或执行不同的行为。或者，在末尾使用分类器来确定输出。

### 扇出与综合 {#fan-out-and-synthesize}

将任务拆分为许多更小的步骤，为每个步骤运行一个智能体，然后综合这些结果。当存在大量较小步骤，或者每个步骤都能从各自干净的上下文窗口中受益，从而避免相互干扰或交叉污染时，这种方式尤其有用。综合步骤是一道屏障：它会等待所有扇出智能体完成，然后将它们的结构化输出合并为一个结果。

### 对抗性验证 {#adversarial-verification}

对于每个派生出的智能体，启动另一个独立的派生智能体，根据评分标准或评判准则对其输出进行对抗性验证。

### 生成并过滤 {#generate-and-filter}

围绕某个主题生成若干想法，然后依据评分标准或验证结果进行筛选，去除重复项，并只返回质量最高且经过检验的想法。

### 锦标赛 {#tournament}

不要让智能体分工，而是让它们围绕同一项工作竞争。生成 N 个智能体，让每个智能体使用不同方法尝试完成同一任务。随后，提示词或模型会借助评判智能体以两两比较的方式评判结果，直到选出胜者。

### 循环直到完成 {#loop-until-done}

对于工作量未知的任务，应循环生成代理，直到满足停止条件（没有新发现，或日志中不再出现错误），而不是采用固定轮次。

## 用例 {#use-cases}

发挥创意，思考何时以及如何让 Claude Code 创建动态工作流。我发现，工作流有时对非技术工作甚至更有用。

### 迁移与重构 {#migrations-and-refactors}

借助工作流，[Bun](https://bun.com/) 从 Zig 重写为 Rust。你可以在 [Jarred 的帖子串](https://x.com/jarredsumner/status/2060050578026189172) 中阅读更多相关做法，或了解我们如何跨百万行代码库开展 [AI 代码迁移](https://claude.com/blog/ai-code-migration)。

关键是把任务拆解为一系列需要在对象上执行的步骤，例如调用点、失败的测试、模块等。为每项修复派生一个子代理，让它在独立工作树中完成修复，然后让另一个代理进行对抗性审查，再合并这些修复。可以考虑告知代理不要使用资源密集型命令，这样你就能尽可能提高并行度，同时避免耗尽本机资源。

### 深度研究 {#deep-research}

我们在 Claude Code 中发布了一项使用动态工作流的深度研究 skill（`/deep-research`）。具体而言，它会并行展开网络搜索、获取来源资料、对资料中的论断进行对抗式核验，并综合生成一份带引用的报告。

不过，这类研究并不只限于网页搜索。例如，让 Claude 根据 Slack 中的上下文整理状态报告，或者通过深入探索代码库来研究某个功能的实现方式。

### 深度验证 {#deep-verification}

![一份报告流入主张提取器，再分流至主张检查器 1 至 N，每个检查器之后均可选配一个来源审计器，最终汇聚成一份已验证的报告。](../media/a-harness-for-every-task-dynamic-workflows-in-claude-code/14981a07d95b7a4f10f6e995e34ea589c6a87836a753f3ffd70047363adb34dd.png)

*深度验证：每条事实主张配一个核查智能体，每个核查智能体背后还可选择配备一个来源审计员。*

另一方面，如果你有一份报告，想要对其引用的每一项事实性主张都进行核查并溯源，可以考虑生成一个工作流：先由一个智能体识别所有事实性主张，再为每一项主张派生一个子智能体进行详细核查。你还可以让验证智能体检查溯源子智能体，确保其来源质量可靠。

### 排序 {#sorting}

![1,000 个条目进入淘汰赛对阵表：第一轮将条目两两配对，每次比较使用一个新智能体；胜者在第二轮相遇，最后一次比较决定最终名次，输出为一个排序后的列表。](../media/a-harness-for-every-task-dynamic-workflows-in-claude-code/be7b8dc2e6f8a2791efb3c4589fa182f0c90b380bb56d8b41a1f18fc7cb04394.png)

*一种锦标赛排序：每次比较都由一个新的智能体来处理，因此无需让任何单个上下文容纳全部 1,000 个项目。*

你可能有一组项目，想按某种 Claude Code 擅长评估的定性指标进行排序，例如：按 bug 严重程度排序的支持工单。但如果你试图在单个提示词中排序 1000 多行，质量会下降，而且也无法放进上下文。相反，可以运行一场锦标赛、搭建一条由成对比较智能体组成的流水线（比较判断比绝对打分更可靠），或者并行进行分桶排序后再合并。每次比较都由独立的智能体完成，因此确定性循环负责维护对阵表，上下文中只保留当前排序状态。

### 记忆与规则遵循 {#memory-and-rule-adherence}

![一份包含 +142 行新增和 −87 行删除的差异正对照五条规则进行检查，每条规则配一个验证代理。两条规则标记了第 42 行和第 90 行；其余规则未发现问题。一个质疑代理重新读取每处标记，以区分真实违规与误报，最终只保留确认的违规。](../media/a-harness-for-every-task-dynamic-workflows-in-claude-code/fd6d2a8544c5541442fb2df1c24374ff8e2984274cc2bf796fe5e632bfcc400a.png)

*逐条规则审查：每条规则由一个验证器在干净上下文中检查，然后由质疑者筛选这些标记。*

如果你发现有一组特定规则，Claude 即使在其被写入 `CLAUDE.mds` 后仍会漏掉或难以遵守，就创建一个工作流：列出必须检查的规则清单，并由验证代理逐条核查——每条规则对应一个验证代理。创建一个“怀疑论者”角色子代理来审阅这些规则，确保它们与预期一致，有助于避免过多误报。

反方向同样可行：从最近的会话和代码审查意见中挖掘你反复被纠正的问题，用并行 agent 对它们进行聚类，对每个候选项进行对抗式验证（这条规则能防止一次真实发生的错误吗？），然后将幸存下来的规则重新提炼成一个 `CLAUDE.md`。

### 根因调查 {#root-cause-investigation}

调试时，最有效的做法是提出多个彼此独立的假设并逐一验证；但如果只使用单个上下文窗口，Claude 可能会出现自我偏好偏差。

工作流可以通过启动智能体基于互不重叠的证据生成假设，从结构上防止这种情况。例如，为日志、文件和数据分别设置智能体。然后，每个假设都可以交由一组验证者与反驳者进行审查。

这并不仅限于代码。工作流可用于销售场景（为什么三月份销售额下降了？）、数据工程（为什么这个 pipeline 失败了？），或任何复盘场景。

### 大规模分流 {#triaging-at-scale}

![不受信任的支持工单、错误报告和用户反馈积压项进入一个配备只读工具的隔离区；读取代理在其中对每个条目分类、与已跟踪内容去重，并仅生成结构化摘要。一个配备高权限工具的可信区中包含一个执行代理，它根据摘要采取行动：尝试修复，如可修复则创建 PR，否则升级给人工处理。/loop 会持续运行该流程。](../media/a-harness-for-every-task-dynamic-workflows-in-claude-code/ebf352766b6bb484729e8a8c08f9a72f918b19f78d02e998fe3384fcf3fd88e3.png)

*先隔离，再行动：读取代理在不具任何权限的情况下接触不可信内容；执行代理始终只能看到其摘要。*

每个团队都有支持队列、Bug 报告或其他积压任务，单靠人工无法全部处理完。

分流工作流会对每个条目进行分类，与已跟踪事项去重，然后采取行动。这可能意味着尝试修复，或转交人工用户处理。

分流工作流中有一个很有用的模式：隔离。它禁止读取不受信任的公开内容的智能体执行[高权限操作](https://claude.com/resources/articles/enterprise-guide-to-securing-coding-agents)，这些操作改由负责根据这些信息采取行动的智能体执行。

将分诊工作流与 /loop 搭配使用，让 Claude 持续执行此操作。

### 探索与品味 {#exploration-and-taste}

工作流有助于探索解决问题的不同方法，尤其适用于设计或命名这类依赖品味判断、且能从一套评价准则中受益的场景。

可以试着让 Claude 探索一系列解决方案，并为评审智能体提供一份评分标准，说明什么样的方案才算好。当评审智能体认为已经满足这些标准时，任务即告完成。也可以根据该评分标准，通过锦标赛式比较对各个解决方案进行排序或筛选。

### 评测 {#evals}

你可以针对特定任务运行轻量级评估：先在工作树中派生出独立的 agent，再派生出比较 agent，依据评分标准对具体输出进行比较和打分。例如，[依据特定标准评估并随后优化你创建的一项 skill](../posts/automating-eval-design-and-hillclimbing/)。

### 模型与智能路由 {#model-and-intelligence-routing}

创建一个针对你的任务进行调优的分类器智能体，由它来决定使用哪个模型。当你的任务会涉及大量工具调用，并且在执行前开展调研能够确定最适合该任务的模型时，这会很有帮助。

例如，对于“解释 auth 模块如何工作”这项任务，最佳模型取决于 auth 模块中有多少个文件，以及代码库的结构。分类器智能体可以先进行这类调研，然后根据任务的预期复杂度[路由到 Sonnet 或 Opus](../posts/building-with-claude-sonnet-5-5/)。

## 何时不应使用动态工作流 {#when-not-to-use-dynamic-workflows}

工作流是新功能。虽然在许多用例中，它能带来远超预期的效果，但并非每项任务都需要它，而且最终可能会消耗显著更多的 token。

最好创造性地使用工作流，以以往未曾尝试过的方式推动 Claude Code。对于常规编码任务，不妨先问问自己：它真的需要更多算力吗？例如，大多数传统编码任务并不需要 5 人评审小组。

同样的判断往上推一层，在架构层面也适用：[多智能体与单智能体](https://claude.com/blog/building-multi-agent-systems-when-and-how-to-use-them)的选择遵循类似逻辑——并行性和专业化分工必须证明其收益足以覆盖协调成本。

## 构建动态工作流的技巧 {#tips-for-building-dynamic-workflows}

### 提示 {#prompting}

使用我们上文描述的具体技巧，为动态工作流设计详细提示，效果最佳。

工作流并不只适用于大型任务。你可以提示模型使用“快速工作流”。例如，你可以对某个假设进行快速对抗性审查。

### 与 `/goal` 和 `/loop` 结合使用 {#combine-with-goal-and-loop}

对于可重复使用的工作流，例如分类研判、研究或验证，可将它们与 `/loop` 搭配，以便[按固定间隔运行](https://claude.com/resources/articles/getting-started-with-loops)，并使用 /goal 设置硬性完成要求。

### Token 用量预算 {#token-usage-budgets}

你可以为动态工作流设置明确的 token 用量预算，以限制任务使用的 token 数量。你可以使用类似 “use 10k tokens” 的提示来指定预算，这会设置上限。

### 保存与共享动态工作流 {#saving-and-sharing-dynamic-workflows}

你可以在工作流菜单中按 “s” 保存工作流。你可以将这些工作流检入 `~/.claude/workflows`，或通过技能进行分发。

![Claude Code 中的 Dynamic workflows 面板，显示了三条运行记录，包括智能体数量、token 总数和耗时：review-changes（14 个智能体，482k tokens，6 分 12 秒）、find-flaky-tests（6 个智能体，仍在运行）和 deep-research（22 个智能体，1.1M tokens，11 分 3 秒）。底部按键：select、enter 查看、s 保存、esc 关闭。](../media/a-harness-for-every-task-dynamic-workflows-in-claude-code/c8b4b65c4c43f1d01be880efd0851cdfc50e8bd9c8517a57d16a761ce7d0331a.png)

*动态工作流面板——按 s 可将一次运行保存为可复用工作流。*

要通过 skill 共享它们，请将 JavaScript 工作流文件放入 skill 文件夹，并在 `SKILL.md` 中引用它们。为了提高灵活性，你可能需要提示 Claude 将 skill 中的工作流视为模板，而不是必须逐字运行的脚本。

![位于 \~/.claude/skills/deep-verify/ 的技能文件夹，其中包含 SKILL.md、verify-claims.workflow.js 和 rubric.md；旁边是 SKILL.md 的内容，其中引用了 ./verify-claims.workflow.js，用各自的子代理检查每一项声明。](../media/a-harness-for-every-task-dynamic-workflows-in-claude-code/d3d1c7dcf59433f5178c509e7510aad3d26c33ab53bddd712a244c00b37e1047.png)

## 探索的新起点 {#a-new-starting-point-for-discovery}

工作流是扩展 Claude Code 的一种实用新方式。建议你把它们当作一个起点，探索用 Claude 协助完成任务的新方式。如何最有效地运用它们，仍有许多值得探索之处。欢迎分享你的发现。

*关于究竟哪些内容应放入 harness 的原则，参见使用 Claude 构建时的三种* [*harness 设计模式*](https://claude.com/blog/harnessing-claudes-intelligence) *。*

*本文由从事 Claude Code 工作的 Anthropic 技术人员 Thariq Shihipar 和 Sid Bidasaria 撰写。*