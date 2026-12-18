# 解除智能体框架的束缚

应避免的常见反模式。

- 作者：Lance Martin（技术团队成员）
- 发布于：2026-12-08
- URL：<https://claude.dev/blog/unhobbling-agent-harnesses/>

---

智能体框架需要在*提供结构化约束*与*不干扰 Claude*之间取得平衡。

框架工程通常涉及*增加结构*，例如加入规定性指令，以弥补模型局限或修复已观察到的智能体失败案例。但随着 Claude 的能力越来越强，重要的是通过移除不再有帮助的结构来*给 Claude 让路*（图 1）。

本文指出了若干会拖累前沿模型表现的 harness 反模式。我们还在 [claude-api skill](https://github.com/anthropics/skills/tree/main/skills/claude-api) 中提供了两个命令，[harness-audit 和 prompt-audit](../posts/unhobbling-agent-harnesses/#applying-this-guidance)，帮助你发现并修复这些问题。

[视频：不同模型的 harness 结构“恰到好处”区间各不相同](../media/unhobbling-agent-harnesses/ed673d996eff9552dbc1d0c6153c8fd47d3117c597fa7895be4d9cc88924e1a7.mp4) —— 一张性能随 harness 结构变化的概念图。与较早模型相比，较新模型的曲线峰值更高，且在结构化程度更低处达到峰值；因此，原本对较早模型恰到好处的 harness，如今会过度约束较新模型。

## 补齐 Claude 已不再存在的空白 {#patching-a-gap-that-claude-no-longer-has}

Claude 在检查自身工作和执行更长周期任务方面有所提升，这使过去的最佳实践变成了如今的反模式。下面的补丁现在往往只会增加成本，而不会带来任何性能提升。

### 验证流程 {#verification-rituals}

早期的 Claude 模型[会在未检查的情况下就宣称工作已完成](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)。为解决这个问题，运行框架采用“再检查一遍你的工作”这类明确指令来增加结构性约束。

能力更强的模型自 Opus 5 版本起，开始无需提示便自查工作。我们现在在文档中建议[移除这类仪式化的验证指令](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5#task-scope-and-over-verification)。

为展示负面影响，我们在一个简化的客服台基准测试中使用了一种验证流程。当我们注入一条流程，要求 Claude Opus 5.5 在任何退款或升级处理后再次查询订单时，我们发现由于不必要的查询，成本增加了 \~23%，而性能没有任何提升（图 2）。

![智能体循环示意图：提示词中的一行再次检查指令增加了一次重复的订单查询。柱状图显示每张工单成本上升 23%，从没有这一例行检查时的 1.59¢ 增至加入该检查后的 1.95¢。](../media/unhobbling-agent-harnesses/fbc53c0bfb80918044c8b98c55bfa81508b3c8929aa96e10f5ab575d0bac8a46.png)

*在一个客服台基准测试中，一条要求智能体在任何退款或工单升级后再次查询订单的核验流程，在全部 44 个工单中使平均每单成本增加了 \~23%。*

### 冗余的审查步骤 {#redundant-review-steps}

早期的 Claude 模型在长周期任务上可靠性较低。可以通过增加结构化约束的外围框架来缓解这一问题，例如提示 Claude 审查*中间*操作或工作阶段，以引导其下一步决策。例如，在使用 Claude Opus 4.5 构建游戏制作工具时，[我们添加了一个评估智能体](https://www.anthropic.com/engineering/harness-design-long-running-apps)，在每个构建阶段之后测试应用。

在 Claude Opus 4.6 中，我们将此评估器从中间构建阶段移至对最终应用进行的单次工作完成检查。现在，你可以使用评测框架功能，例如 Claude Code 中的 [`/goal`](https://code.claude.com/docs/en/goal) 和 Claude Managed Agents (beta) 中的 [动态工作流](https://platform.claude.com/docs/en/managed-agents/workflow-runs)，来执行这些最终完成检查。

在我们的客服工单基准测试中，一个会检查每一次工具调用的审查器将每张工单的成本提高了约 89%，但并未提升准确率（图 3）。

![一个智能体循环，其中审阅模型会在每次工具调用到达工具之前对其进行检查。一张柱状图显示每张工单成本上升了 89%，从没有审阅模型时的 1.81 美分升至有审阅模型时的 3.42 美分。](../media/unhobbling-agent-harnesses/4ffaa369fd941d892651004b70f10d8c18b522f423e166ba43e8d024b20b9266.png)

*在我们的支持台基准测试中，审阅模型检查每一次工具调用，使每张工单的平均成本相较基线测试框架增加了约 89%。*

### 推理脚手架 {#reasoning-scaffolds}

在内置思考出现之前，Claude 只能在其可见输出中进行推理。运行框架增加了一些结构，指示 Claude 在特定的 `<brainstorm>` 标签中把思考过程说出来或进行头脑风暴。后来，运行框架还可以使用专用的 [“think” 工具](https://www.anthropic.com/engineering/claude-think-tool)，在工具调用之间启用思考。

从 Claude 4 模型开始，[交错思考](https://platform.claude.com/docs/en/build-with-claude/extended-thinking) 让 Claude 能够在工具调用之间原生推理，因此在大多数情况下，专用思考工具已不再必要。到了 [Opus 5.5](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5)，要求 Claude 写出其推理过程的指令甚至可能导致请求被拒绝。

## 指导 Claude 如何解决问题 {#telling-claude-how-to-solve-problems}

结构可以规定 Claude 如何解决问题，但如今 Claude 往往能自行找到更好的解决方案（图 4）。

[视频：运行框架可以通过规定特定解题方式来约束 Claude](../media/unhobbling-agent-harnesses/be194e02c6999b9f745be927c743ef70c5516f51234b81de6518c56cbce82017.mp4) — 一个智能体循环，工具调用上带有一个 “Fixed steps” 框。旁边，一条较长的五步路线和 Claude 较短的两步路径都从 Start 通向 Done。

### 固定流程指导 {#fixed-process-guidance}

早期的 Claude 模型往往需要指导它们如何完成任务。框架会在代码中加入这种结构，例如采用步骤顺序固定的[工作流](https://www.anthropic.com/research/building-effective-agents)，或者采用规则。在我们的游戏制作器中，Claude Opus 4.5 需要[将耗时较长的构建拆分为多个冲刺](https://www.anthropic.com/engineering/harness-design-long-running-apps)才能保持连贯，而 Claude Code 则使用规则来防止删除文件之类的错误。

对于 Claude Opus 5 和 Claude Fable 5 等模型，Claude Code [删除了其系统提示词中超过 80% 的内容](../posts/the-new-rules-of-context-engineering-for-claude-5-generation-models/)，其中包括许多固定规则，而编码评测中没有出现可测量的性能损失。这一改动将判断工作从提示词转移到了 Claude 本身。

例如，旧的 Claude Code 系统提示词要求 Claude 默认避免添加注释。这条规则是预先确定的，因此对于包含详细文档字符串的代码库来说，它可能并不合适。取代它的提示词则要求 Claude 匹配周围代码的“注释密度、命名和惯用写法”，这样 Claude 就能根据代码库上下文作出判断。

我们对[费马大定理](../posts/safely-scaling-multi-agent-teams-with-fable-5-2/)（FLT）的形式化也体现出类似的变化。在[首次形式化](https://www.anthropic.com/research/formalizing-fermats-last-theorem)中，智能体在几次早期尝试里失去了对项目的把握。我们改用 Prove2Me 来增强结构性，这是一个用于组织智能体如何拆分和跟踪工作的平台。随后，一个大致相当于 Claude Fable 5.1 的内部研究模型完成了证明。在[后续运行](../posts/safely-scaling-multi-agent-teams-with-fable-5-2/)中，我们用 git、SQL 数据库等通用工具替代了 Prove2Me。Fable 5.2 的一个早期版本选择了团队的协调方式（图 5）。从先前证明的部分内容出发，团队更快完成了任务，并且只用了三分之一的输出 token。

[视频：在 FLT 的形式化过程中，我们给了 Claude 一个数据库，却没有告诉 Claude 如何使用它。主智能体建立了供 1,000 个智能体组成的团队写入（红色）和读取（绿色）的表。](../media/unhobbling-agent-harnesses/996a30494cb2f3ede1c24e67fe2c93f6e9129a71e844fe732131edd6a2acaf38.mp4)——一段 30 小时运行过程的动画。数据库最初为空。主智能体建立了名为 announce、assign、notes、subtasks 和 landed 的表，随后又出现其他表。一个由 1,000 个智能体组成的团队向这些表写入，显示为从团队向下延伸至每张表的红线；也从这些表读取，显示为从每张表向下延伸至同一团队的绿线。到第 30 小时，写入次数为 36,612 次，读取次数为 311,734 次。notes 是最繁忙的表，写入 20,625 次、读取 177,177 次。

### 窄范围工具 {#narrow-tools}

工具通过决定 Claude 可以采取哪些行动，塑造其解决问题的方式。范围较窄的工具可以通过让某个特定行动易于发现和使用，来帮助能力较弱的模型。例如，消息传递工具为智能体提供了清晰的沟通方式。

但随着 Claude 能力不断增强，[范围狭窄的工具可能成为上限](../posts/seeing-like-an-agent/)，因为它的作者已经预先决定了它能做什么。能力更强的模型能够更好地利用通用工具；这类工具通常既有 Claude 容易理解的简单接口，又能覆盖广泛的用途。

在我们的 [FLT](../posts/safely-scaling-multi-agent-teams-with-fable-5-2/) 工作中，我们为智能体提供的是一个共享 SQL 数据库，而不是消息传递工具。Claude 为公告、任务分配、笔记、子任务和已完成工作创建了数据库表（图 5）。

### 校准不当的子代理 {#mis-calibrated-sub-agents}

框架还可以通过拆分工作来影响 Claude 解决问题的方式。对于早期模型，框架有时会加入一些结构，将上下文拆分到预定义的子智能体角色中，并强制执行子智能体委派决策。

Claude 在上下文管理方面有所改进，并且[无需明确指示便委派给子代理](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices#subagent-orchestration)。在多个企业部署中，我们[发现](https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop)，单个使用 skills 管理上下文的代理，往往优于预定义的专业子代理团队。

在我们的客服台基准测试中，要求 Claude 将事实查证交给专家处理，而不是仅仅提供一个专家供其使用，使每张工单的成本增加了约 55%。专家会自行执行查询，而 Claude 仍经常自行查询同一个订单（图 6）。

![图中展示了一个智能体循环：提示词中的一条强制委派指令将工作交给专家智能体，后者自行执行查询，而 Claude 自身的查询仍在继续。柱状图显示，每张工单成本上涨 55%，从无该强制要求时的 1.63¢ 升至有该要求时的 2.52¢。](../media/unhobbling-agent-harnesses/1b63d7d7ed649d4c7c889027c7753d56e502d66fd4c7e447df8554612f9aa46c.png)

*在我们的服务台基准测试中，相较于同一评测框架下仅提供专家但不强制使用的设置，强制将事实查证工作委派给专家会使每张工单的平均成本高出 \~55%。*

## 隐藏或扭曲资源信号 {#hiding-or-distorting-resource-signals}

为了决定如何解决问题，Claude 通常会受益于了解自己有多少时间、可以投入多少时间，以及需要付出多大努力。运行框架可能会隐藏或扭曲这些信号（图 7）。

[视频：Claude 无法围绕看不见的限制进行规划，而过小的限制会让工作提前中止](../media/unhobbling-agent-harnesses/9dba267cb8c0784bcc275a54cac28d852db79741caf18053a2f1eaf6b43e43b1.mp4) — 从 Claude 到完成的三条路径。看不见的限制会中止工作，可见但过小的限制会让 Claude 过早收尾，而与工作量相匹配的可见限制则能让 Claude 完成工作。

### token 预算过小 {#undersized-token-budgets}

运行框架可以添加一些结构性约束来限制 Claude 的工作输出，例如固定的 token 预算。不同模型的 token 用量各不相同，为某个模型设定的预算，对另一个模型而言可能过小。

例如，思考功能会增加每个请求的输出 [token 数](https://platform.claude.com/docs/en/models/opus-5-5/migration-guide)，在 Claude Opus 4.8 及更早的 Opus 模型中默认关闭。在 Opus 5.5 中，该功能始终开启。

当预算不足以完成任务时，Claude 可能会在工作完成前停止。在我们的服务台基准测试中，我们为 Claude 处理一个包含 12 个工单的班次提供了 6,000 token 预算，并向其显示倒计时。

并没有什么机制强制执行这一限制，但随着倒计时所剩无几，Claude 停下来并写下了交接笔记，却无人接手。它在每个班次中最后五个工单的解决率只有 41%，相比之下，40,000-token 预算下为 100%（图 8）。

![一个智能体循环：工具结果返回时，6,000-token 倒计时也随之到来，Claude 写下交接说明，却无人接手。柱状图显示，晚班工单解决率下降了 59 个百分点，从 40,000-token 预算下的 100% 降至 6,000-token 预算下的 41%。](../media/unhobbling-agent-harnesses/86ac4a3cbcd02a37894a06307736601a5238ccab6f9a39c66dbcd6bc27839c13.png)

*在我们简化的服务台基准测试中，对于包含 12 张工单的班次，6,000 token 预算只能解决 90 张班次后段工单中的 37 张（41%）；相比之下，同样的倒计时若从 40,000 token 开始，则 90 张中解决了 90 张。“班次后段”指 18 个班次中每个班次的最后 5 张工单。*

### 没有时间感 {#no-sense-of-time}

运行框架可以引入结构化约束来限制 Claude 的工作时长，例如超时限制。如果没有一个时钟来显示相对于该限制已过去了多少时间，Claude 可能会误判自己已经工作了多久。它可能会开始一些无法在超时前完成的工作，也可能在仍有时间检查工作时就停下来。

当运行框架显示已用时间时，Opus 5.5 [对已用时间高度敏感](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5#time-signals-for-multi-agent-harnesses)。这对管理子代理很有用，因为 Claude 需要决定如何使用分配到的时间。有了时间预算，Claude 可以把控工作节奏，并让更多子代理保持并行工作，从而更快完成任务。

### 助推器 {#boosters}

较早的模型对指令的响应较弱。评测框架则会增加结构，以促使 Claude 付出更多努力，例如加入 IMPORTANT、MUST 或 CRITICAL 等指令增强词。

此后，Claude 对系统提示的[响应更加灵敏](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices#tool-usage)，你可以使用 [effort 参数](https://platform.claude.com/docs/en/build-with-claude/effort) 来控制它投入多少工作。增强提示现在只是次要的、未校准的努力程度信号。在我们的客服台基准测试中，“对每个工单都格外小心”会使退款工单增加一项对客户退款历史的检查，从而将成本提高约 11%（图 9）。

![一个智能体循环，其中提示词里一句“格外小心”的指令增加了退款历史检查。柱状图显示每张工单成本上涨 11%，从未使用该增强提示时的 1.59¢ 上升到使用该增强提示时的 1.77¢。](../media/unhobbling-agent-harnesses/51df205dfbd50998dd82112ce4bb80eca5065849fb908c0acce8e404f4d9db61.png)

*在我们的客服支持基准测试中，一条要求智能体在处理每张工单时都格外小心的增强提示，平均使每张工单的成本上升了 11%。*

## 添加和移除结构 {#adding-and-removing-structure}

### 总体指导 {#overall-guidance}

以下是我们目前关于如何解决和避免这些反模式的指导。

**验证**

- 依据明确的完成标准，对已完成的工作[运行检查](../posts/how-the-claude-code-team-thinks-about-verification/)。
- 将具体的验证失败信息反馈给 Claude，并限制重试次数。
- 避免重复的验证指令或中间质量审查步骤。

**工作量**

- 通过 [effort](https://platform.claude.com/docs/en/build-with-claude/effort) 控制 Claude 的工作强度。
- 避免使用强化词（IMPORTANT、MUST、CRITICAL）和脚本式推理。
- 如果结果看起来不够深入，先尝试提高 effort，再添加指令。

**流程指导**

- 向 Claude 提供目标、[目标背后的原因](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices#add-context-to-improve-performance)以及完成标准。
- 除非步骤的顺序或完整性很关键，否则不要硬性规定步骤。
- 删除过时的规则。
- 对于保留下来的规则，说明其适用条件和原因。

**工具设计**

- 为 Claude 提供接口简单的通用工具（例如 shell 或 SQL）。
- 避免功能重叠的单一用途工具。
- 保留能施加边界约束、或经测试证明有用的窄范围工具。

**多智能体**

- 告诉 Claude [何时值得向子代理委派任务](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5#controlling-subagent-spawning)。
- 避免强制委派。
- 让 Claude [按各部分所需的上下文拆分工作](https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop)。
- 避免固定的子代理角色（例如，照搬你的组织架构的角色）。

**资源信号与持久化**

- 向 Claude 明确它应据以规划的实际时间和 token 限制。
- 说明是快速完成，还是充分利用可用资源。
- 如果 Claude [提前停止](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2)，要指出应避免的停止类型，但保留必要的审批。
- 避免把资源限制设置得对任务而言过小，但保留硬性限制作为兜底保障。

### 应用这些指导原则 {#applying-this-guidance}

我们还将这些指导原则整理为一个可在 Claude Code 中运行的 [技能](https://github.com/anthropics/skills/tree/main/skills/claude-api)。要审计你的 Claude Code 指令（例如 `CLAUDE.md` 和技能），请在终端中更新，并在会话中运行以下命令：

```text
$ claude update
$ claude
> /doctor prompt-audit
```

对于基于 [Claude Platform](https://platform.claude.com/) 构建的自定义 harness，请在智能体的工作目录中运行以下命令，以检查提示词、工具描述或技能：

```text
$ claude update
$ claude
> /claude-api prompt-audit
```

你也可以检查测试框架代码本身是否存在反模式：

```text
> /claude-api harness-audit
```

我们在服务台基准测试中逐一植入八种反模式，并针对每一种运行相应的审计。平均而言，这些审计命令将每张工单的成本降低了约 23%（图 10）。这些模式均为我们自行植入，因此应将其视为说明性示例。

![两幅柱状图。存在反模式时，每张工单成本为 2.23 美分，审计后为 1.72 美分，下降 23%。存在反模式时，准确率为 99.1%，审计后为 99.9%，提高 0.8 个百分点。](../media/unhobbling-agent-harnesses/ead32ed2119e1177324bddc8d671a485b83983c76fd2e916a39c7930a767d292.png)

*在我们的客服台基准测试中，审计机制使每张工单的成本降低了约 23%，准确率提高了约 0.8 个百分点。每根柱形都是五种提示词模式和三种评测框架模式的平均值，每种模式均单独注入并测量。*

我们发现这些指南总体很有用，但它们未必适用于每个评测框架。要衡量这些改动对你自己的评测框架的影响，请在应用各项审计建议的改动前后分别运行评测，并比较得分和成本。要想发现你的评测框架中超出本文指导范围的问题，让 Claude 来告诉你。

在无人值守运行中，为 Claude 提供一个工具，用于报告任务或环境中的问题，例如文件缺失、凭据不可用，或工具失败但未报错。这些报告可以揭示运行框架中原本可能被忽略的问题。`/claude-api harness-audit` 建议在没有该工具的无人值守运行框架中加入此工具。如果你的项目保留了这些报告，审计会将其作为证据。

随着 Claude 能力不断增强，这些指导以及运行框架结构中“恰到好处”的区间也会随时间变化。这些命令会随之更新，以体现我们当前的最佳指导，因此你可以继续使用这些命令，校准你的提示和运行框架，使其与 Claude 的能力相匹配。