# 给智能体 harness 松绑

应当避免的常见反模式。

- 作者：Lance Martin（技术团队成员）
- 发布于：2026-12-08
- URL：<https://claude.dev/blog/unhobbling-agent-harnesses/>

---

智能体 harness 需要在*增加结构*与*别挡 Claude 的路*之间取得平衡。

harness 工程往往意味着*增加结构*，比如用规定性指令去弥补模型局限，或修掉观察到的智能体失败。但随着 Claude 能力增强，重要的是*别挡 Claude 的路*：去掉那些不再有用的结构（图 1）。

本文指出若干会拖累前沿模型的 harness 反模式。我们还分享了两条命令，[harness-audit 与 prompt-audit](https://claude.dev/blog/unhobbling-agent-harnesses/#applying-this-guidance)，位于 [claude-api 技能](https://github.com/anthropics/skills/tree/main/skills/claude-api)中，帮你找出并修复它们。

[视频：harness 结构的「金发姑娘」区间会随着模型不同而变化。](https://claude.dev/media/ed673d996eff9552dbc1d0c6153c8fd47d3117c597fa7895be4d9cc88924e1a7.mp4) —— 一张概念图，横轴是 harness 结构量，纵轴是性能。新模型的曲线峰值更高，且落在结构更少的位置；因此，对旧模型刚刚好的 harness，现在会把新模型约束得过头。

## 修补 Claude 已经没有的缺口 {#patching-a-gap-that-claude-no-longer-has}

Claude 在检查自己的工作和处理长跨度任务上变得更好了，这让昨天的最佳实践变成了今天的反模式。下面这些补丁，如今往往只增加成本，却不带来任何性能提升。

### 验证仪式 {#verification-rituals}

早期的 Claude 模型[会在没检查的情况下就说工作完成](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)。为了解决这个问题，harness 增加了一些结构，形式是说「再检查一下你的工作」这类规定性指令。

从 Opus 5 发布开始，更高级的模型无需被要求，就会自己检查工作。我们现在在文档里建议[移除这类验证仪式指令](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5#task-scope-and-over-verification)。

为了展示负面影响，我们在一个玩具客服台基准测试里加了一条验证仪式。当我们注入一条指令，要求 Claude Opus 5.5 在任何退款或升级之后重新查一次订单时，成本上升了约 23%，原因是做了不必要的查询，而性能没有任何提升（图 2）。

![一个智能体循环，提示词里的一行复核指令增加了一次重复的订单查询。柱状图显示每张工单成本从没有仪式时的 1.59 美分升到有仪式时的 1.95 美分，上涨 23%。](https://claude.dev/media/fbc53c0bfb80918044c8b98c55bfa81508b3c8929aa96e10f5ab575d0bac8a46.png)

*在客服台基准测试里，一条要求智能体在退款或升级后重新查订单的验证仪式，让 44 张工单的平均每张成本上升了约 23%。*

### 冗余的审查步骤 {#redundant-review-steps}

早期的 Claude 模型在长跨度任务上不够可靠。这可以通过增加结构的 harness 来缓解，比如提示 Claude 审查*中间*动作或工作阶段，以引导它的下一步决策。例如，当我们用 Claude Opus 4.5 做一个游戏制作器时，[我们加了一个评估智能体](https://www.anthropic.com/engineering/harness-design-long-running-apps)，在每个构建阶段之后测试应用。

到了 Claude Opus 4.6，我们把这个评估器从中间构建阶段移到了对最终应用的一次性完成检查。现在，你可以用 harness 功能做这类最终完成检查，比如 Claude Code 里的 [`/goal`](https://code.claude.com/docs/en/goal)，以及 Claude Managed Agents（beta）里的[动态工作流](https://platform.claude.com/docs/en/managed-agents/workflow-runs)。

在我们的客服台基准测试里，一个检查每次工具调用的审查器让每张工单成本上升约 89%，却没有提升准确率（图 3）。

![一个智能体循环，审查模型在每次工具调用到达工具之前先检查它。柱状图显示每张工单成本从没有审查器时的 1.81 美分升到有审查器时的 3.42 美分，上涨 89%。](https://claude.dev/media/4ffaa369fd941d892651004b70f10d8c18b522f423e166ba43e8d024b20b9266.png)

*在我们的客服台基准测试里，一个检查每次工具调用的审查模型，让每张工单的平均成本比基线 harness 高约 89%。*

### 推理脚手架 {#reasoning-scaffolds}

在内置思考能力出现之前，Claude 只能在可见输出里推理。harness 增加了结构，让 Claude 把思考大声说出来，或在特定的 `<brainstorm>` 标签里头脑风暴。后来，harness 还可以使用专门的[「think」工具](https://www.anthropic.com/engineering/claude-think-tool)，在工具调用之间启用思考。

从 Claude 4 系列开始，[交错思考](https://platform.claude.com/docs/en/build-with-claude/extended-thinking)让 Claude 原生就能在工具调用之间推理，专门的 think 工具在多数情况下变得不再必要。到了 [Opus 5.5](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5)，要求 Claude 把推理过程写出来的指令，甚至可能导致请求被拒绝。

## 告诉 Claude 如何解题 {#telling-claude-how-to-solve-problems}

结构可以规定 Claude 怎么解题，但如今 Claude 常常能自己找到更好的解法（图 4）。

[视频：harness 可以通过指定某种特定解题方式来约束 Claude](https://claude.dev/media/be194e02c6999b9f745be927c743ef70c5516f51234b81de6518c56cbce82017.mp4) —— 一个智能体循环，工具调用上盖着一个「固定步骤」框。旁边，一条长长的五步路线和 Claude 更短的两步路径，都从「开始」走到了「完成」。

### 固定流程指导 {#fixed-process-guidance}

早期的 Claude 模型常常需要关于如何做任务的指导。harness 会在代码里加上这种结构，比如一个步骤顺序固定的[工作流](https://www.anthropic.com/research/building-effective-agents)，或者一组规则。在我们的游戏制作器里，Claude Opus 4.5 需要[把长构建拆成冲刺](https://www.anthropic.com/engineering/harness-design-long-running-apps)才能保持连贯；Claude Code 则用规则防止删文件之类的错误。

对 Claude Opus 5 和 Claude Fable 5 这类模型，Claude Code 删掉了[系统提示词的 80% 以上](https://claude.dev/blog/the-new-rules-of-context-engineering-for-claude-5-generation-models/)，其中包括很多固定规则，在编码评测里没有可测量的损失。这个变化把判断力从提示词移给了 Claude。

比如，旧的 Claude Code 系统提示词告诉 Claude 默认避免注释。这条规则是提前定好的，所以对一个有大量文档字符串的代码库来说可能是错的。替代它的提示词要求 Claude 匹配周围代码的「注释密度、命名和惯用法」，于是 Claude 能根据代码库上下文自己决定。

我们对[费马大定理](https://claude.dev/blog/safely-scaling-multi-agent-teams-with-fable-5-2/)（FLT）的形式化工作也显示出类似转变。在[第一次形式化](https://www.anthropic.com/research/formalizing-fermats-last-theorem)里，智能体在几次早期尝试中跟丢了项目。我们通过改用 Prove2Me 来增加结构，那是一个组织智能体如何拆分和追踪工作的平台。随后，一个大致相当于 Claude Fable 5.1 的内部研究模型完成了证明。在[后来的一次运行](https://claude.dev/blog/safely-scaling-multi-agent-teams-with-fable-5-2/)里，我们用 git 和 SQL 数据库这类通用工具替换了 Prove2Me。早期版 Fable 5.2 自己选择如何协调团队（图 5）。团队从之前证明的一部分出发，完成得更快，输出词元只有原来的三分之一。

[视频：在 FLT 形式化中，我们给了 Claude 一个数据库，但没告诉它怎么用。负责人智能体建好了表，1000 个智能体团队向其中写入（红色）和读取（绿色）。](https://claude.dev/media/996a30494cb2f3ede1c24e67fe2c93f6e9129a71e844fe732131edd6a2acaf38.mp4) —— 一段 30 小时运行的动画。数据库一开始是空的。负责人智能体建起 announce、assign、notes、subtasks 和 landed 等表，随后又出现更多表。1000 个智能体组成的团队向表里写入，显示为从团队向下延伸到各表的红线；也从表里读取，显示为从各表向下延伸到同一个团队的绿线。到第 30 小时，计数为 36612 次写入和 311734 次读取。Notes 是最繁忙的表，有 20625 次写入和 177177 次读取。

### 狭窄工具 {#narrow-tools}

工具通过决定 Claude 能采取哪些动作，来塑造它解题的方式。狭窄工具能让能力较弱的模型更容易找到并使用某个特定动作。比如，消息工具为智能体提供清晰的沟通方式。

但随着 Claude 能力增强，[狭窄工具可能变成天花板](https://claude.dev/blog/seeing-like-an-agent/)，因为它的作者提前决定了它能做什么。能力更强的模型能更好地利用通用工具，后者往往把 Claude 很熟悉的简单界面与广泛用途结合起来。

在我们的 [FLT](https://claude.dev/blog/safely-scaling-multi-agent-teams-with-fable-5-2/) 工作里，我们给智能体的是一个共享 SQL 数据库，而不是消息工具。Claude 自己创建了用于公告、分派、笔记、子任务和已完成工作的数据库表（图 5）。

### 校准失当的子智能体 {#mis-calibrated-sub-agents}

harness 还可以通过拆分工作，来塑造 Claude 解题的方式。在早期模型上，harness 有时会加上结构，把上下文拆进预先定义的子智能体角色，并强制子智能体按规则委派。

Claude 在上下文管理上变得更好了，也会[在没被要求的情况下委派给子智能体](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices#subagent-orchestration)。在若干企业部署里，我们[发现](https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop)，一个用技能管理自己上下文的单智能体，往往胜过预先定义好的专家子智能体团队。

在我们的客服台基准测试里，强制 Claude 把事实核查派给专家，而不只是把专家设为可选项，让每张工单成本上升约 55%。专家会自己跑一遍查询，而 Claude 往往还是又查了同一个订单（图 6）。

![一个智能体循环，提示词里一行「必须委派」的指令把工作发给一个运行自己查询的专家智能体，与此同时 Claude 自己的查询仍在继续。柱状图显示每张工单成本从没有强制时的 1.63 美分升到有强制时的 2.52 美分，上涨 55%。](https://claude.dev/media/1b63d7d7ed649d4c7c889027c7753d56e502d66fd4c7e447df8554612f9aa46c.png)

*在我们的客服台基准测试里，强制把事实核查委派给专家，比同一个但只提供专家、不强制使用的 harness，平均每张工单成本高出约 55%。*

## 隐藏或扭曲资源信号 {#hiding-or-distorting-resource-signals}

为了决定怎么解题，Claude 常常需要知道自己有多少时间、能花多少资源、该多努力。harness 可能隐藏或扭曲这些信号（图 7）。

[视频：Claude 无法围绕看不见的限制做规划，而过小的限制会让工作早早停住](https://claude.dev/media/9dba267cb8c0784bcc275a54cac28d852db79741caf18053a2f1eaf6b43e43b1.mp4) —— 从 Claude 到「完成」的三条路径。隐藏的限制会切断工作；可见但过小的限制会让 Claude 提前收尾；可见且与工作量匹配的限制则让它顺利完成。

### 词元预算过小 {#undersized-token-budgets}

harness 可以增加结构来限制 Claude 的工作产出，比如固定词元预算。词元用量因模型而异，为某个模型定的预算，对另一个模型可能太小。

比如，思考（它会增加[每次请求的输出词元](https://platform.claude.com/docs/en/models/opus-5-5/migration-guide)）在 Claude Opus 4.8 及更早的 Opus 模型里默认关闭。到了 Opus 5.5，它始终开启。

当预算对任务来说太小时，Claude 可能在工作完成前就停下。在我们的客服台基准测试里，我们给 Claude 一个 6000 词元的预算，处理 12 张工单的一个班次，并向它显示倒计时。

没有任何东西强制执行这个限制，但当倒计时快见底时，Claude 停下来，写了一份没人接手的交接笔记。每个班次里最后五张工单，它只解决了 41%，而 40000 词元预算下是 100%（图 8）。

![一个智能体循环，6000 词元倒计时随工具结果一起到来，Claude 写下一份没人接手的交接笔记。柱状图显示班次后段工单解决率下降 59 个百分点，从 40000 词元预算下的 100% 降到 6000 词元预算下的 41%。](https://claude.dev/media/86ac4a3cbcd02a37894a06307736601a5238ccab6f9a39c66dbcd6bc27839c13.png)

*在我们的玩具客服台基准测试里，一个班次 12 张工单、6000 词元预算，只解决了 90 张班次后段工单中的 37 张（41%）；同样带倒计时但预算 40000 词元时，90 张全部解决（100%）。「后段」指最后五张工单，共 18 个班次。*

### 没有时间感 {#no-sense-of-time}

harness 可以增加结构来限制 Claude 能工作多久，比如超时。如果没有一个时钟把已用时间和上限显示出来，Claude 可能误判自己已经干了多久。它可能开始一项在超时前完不成的工作，或者明明还有时间检查却停了下来。

当 harness 把时间信号展示出来时，Opus 5.5 对[已用时间高度敏感](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5#time-signals-for-multi-agent-harnesses)。这对管理子智能体很有用，因为 Claude 必须决定如何使用分配到的时间。有了时间预算，Claude 能安排工作节奏，并让更多子智能体并行工作，以更早完成。

### 助推器 {#boosters}

早期模型对指令的响应较弱。harness 增加了结构来激发 Claude 的投入，包括 IMPORTANT、MUST 或 CRITICAL 这类指令助推器。

此后，Claude 变得[更听从系统提示词](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices#tool-usage)，你可以用 [effort 参数](https://platform.claude.com/docs/en/build-with-claude/effort)控制它做多少工作。现在，助推器只是次要的、未校准的投入程度信号。在我们的客服台基准测试里，「每张工单都要格外小心」这句话，让退款工单多了一次客户退款历史检查，成本上升约 11%（图 9）。

![一个智能体循环，提示词里一行「格外小心」增加了一次退款历史检查。柱状图显示每张工单成本从没有助推器时的 1.59 美分升到有助推器时的 1.77 美分，上涨 11%。](https://claude.dev/media/51df205dfbd50998dd82112ce4bb80eca5065849fb908c0acce8e404f4d9db61.png)

*在我们的客服台基准测试里，一条要求智能体对每张工单格外小心的助推器，让平均每张工单成本上升 11%。*

## 增加与移除结构 {#adding-and-removing-structure}

### 总体指导 {#overall-guidance}

以下是我们当前关于如何解决和避免这些反模式的指导。

**验证**

- 对已完成的工作，按清晰的完成标准[运行检查](https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/)。
- 把具体的验证失败信息发回给 Claude，并限制重试次数。
- 避免冗余的验证指令，或中间环节的质量审查步骤。

**投入程度**

- 用 [effort](https://platform.claude.com/docs/en/build-with-claude/effort) 控制 Claude 工作得多卖力。
- 避免助推器（IMPORTANT、MUST、CRITICAL）和脚本化推理。
- 如果工作看起来浅，先试试更高的 effort，再加指令。

**流程指导**

- 给 Claude 目标、[目标背后的原因](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices#add-context-to-improve-performance)，以及完成标准。
- 除非步骤顺序或完整性确实重要，否则别规定步骤。
- 删掉过时的规则。
- 对你保留的规则，说明它们何时适用、为什么适用。

**工具设计**

- 给 Claude 提供界面简单的通用工具（比如 shell 或 SQL）。
- 避免功能重叠的单一用途工具。
- 保留那些强制边界、或经测试证明有用的狭窄工具。

**多智能体**

- 告诉 Claude [什么时候委派给子智能体是值得的](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5#controlling-subagent-spawning)。
- 避免强制委派。
- 让 Claude [按每部分需要的上下文来拆分工作](https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop)。
- 避免固定的子智能体角色（比如照抄组织架构图的角色）。

**资源信号与持续性**

- 向 Claude 展示它应当围绕其做规划的真实的时限和词元限制。
- 说明是要快速完成，还是用掉可用资源。
- 如果 Claude [过早停下](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2)，点明要避免的停顿类型，但保留必需的批准环节。
- 避免资源限制小到任务无法完成，但要把硬限制留作兜底。

### 应用这些指导 {#applying-this-guidance}

我们还把这些指导写进了一个可在 Claude Code 里运行的[技能](https://github.com/anthropics/skills/tree/main/skills/claude-api)。要审查你的 Claude Code 指令（如 `CLAUDE.md` 和技能），先更新终端，然后在会话里运行：

```text
$ claude update
$ claude
> /doctor prompt-audit
```

对于基于 [Claude Platform](https://platform.claude.com/) 搭建的自定义 harness，在智能体的工作目录里运行下面这些命令，检查提示词、工具描述或技能：

```text
$ claude update
$ claude
> /claude-api prompt-audit
```

你也可以检查 harness 代码本身有没有反模式：

```text
> /claude-api harness-audit
```

我们在客服台基准测试里，一次植入一个反模式，共八个，并对每一个运行相应的审查。平均而言，这些审查命令让每张工单成本降低约 23%（图 10）。这些模式是我们自己植入的，所以请把它当作示例。

![两张柱状图。有反模式时每张工单成本为 2.23 美分，审查后降到 1.72 美分，下降 23%。准确率在有反模式时为 99.1%，审查后为 99.9%，提升 0.8 个百分点。](https://claude.dev/media/ead32ed2119e1177324bddc8d671a485b83983c76fd2e916a39c7930a767d292.png)

*在我们的客服台基准测试里，审查让每张工单成本降低约 23%，准确率提升约 0.8 个百分点。每根柱子平均了五个提示词模式和三个 harness 模式，每个都是单独注入并测量的。*

我们发现这些指南总体有用，但它们未必适用于每一个 harness。要衡量对你自己 harness 的影响，在应用审查建议的改动前后跑一遍评测，比较分数和成本。要发现本指导范围之外的 harness 问题，就让 Claude 来告诉你。

在无人值守的运行里，给 Claude 一个工具，让它报告任务或环境的问题，比如文件缺失、凭据失效，或者某个工具失败却不报错。这些报告能揭示你原本可能错过的 harness 问题。`/claude-api harness-audit` 会建议给没有这类工具的无人值守 harness 加上它。如果你的项目保留了这些报告，审查会把它们当作证据。

随着时间推移，这份指导以及 harness 结构的「金发姑娘」区间，都会随 Claude 能力增强而变化。这些命令会持续更新，以反映我们当下最好的指导，所以你可以继续用它们，把自己的提示词和 harness 校准到 Claude 的能力上。
