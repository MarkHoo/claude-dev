# 构建 Claude Code 的经验教训：我们如何使用技能

我们在 Anthropic 内部构建并规模化推广数百项技能时学到了什么。

- 作者：Thariq Shihipar（技术人员）
- 发布日期：2026-06-03
- URL：<https://claude.dev/blog/lessons-from-building-claude-code-how-we-use-skills/>

---

技能已成为 [Claude Code](https://claude.com/product/claude-code) 中最常用的扩展点之一。它们灵活、易于创建，也易于分发。

但这种灵活性也让人们很难判断哪种做法效果最好。哪些类型的技能值得创建？技能应该如何组织？什么时候应该与他人共享这些技能？

我们在 Anthropic 的 Claude Code 中广泛使用 skills，目前有数百个 skills 正在实际使用。以下是我们在使用 skills 加速开发过程中总结出的经验。

## 什么是技能？ {#what-are-skills}

技能是包含指令、脚本和资源的文件夹，智能体可以发现并使用它们，从而更准确、更高效地完成任务。本文假定你已熟悉技能的基础知识；如果你还不了解，请先阅读我们的 [Claude Academy 上的智能体技能入门课程](https://academy.claude.com/courses/introduction-to-agent-skills)。

关于技能，我们经常听到的一个常见误解是，它们“只是 Markdown 文件”。实际上，它们是文件夹，里面可以包含脚本、资源、数据等内容，供智能体发现、探索和操作。

在 Claude Code 中，技能还提供[多种多样的配置选项](https://code.claude.com/docs/en/skills#frontmatter-reference)，包括注册动态钩子。

我们发现，Claude Code 中一些最有效的技能都充分利用了这些配置选项和文件夹结构。

## 技能类型 {#types-of-skills}

在梳理 Anthropic 内部的所有技能后，我们发现它们大致归为九类。最好的技能能恰好归入其中一类；那些试图包办太多的技能则会横跨多类，并让智能体感到困惑。这并不是一份权威清单，但它是一个有用的框架，可帮助你发现自己的技能库中的缺口。

![一张三乘三的技能类别网格，包含示例技能名称：库和 API 参考、产品验证、数据与分析、业务自动化、脚手架与模板、代码质量与审查、CI/CD 与部署、事故处理手册、基础设施运维。](../media/lessons-from-building-claude-code-how-we-use-skills/8c0b43b7a1f0aefab9af8990f3d69eb961d4c5eef12c1e72584828787e57cb5f.png)

*Claude Code 团队对我们的内部技能进行了归类，发现它们可以分为九个不同类别。*

### 1. 库和 API 参考 {#1-library-and-api-reference}

这些技能用于说明如何正确使用某个库、CLI 或 SDK。它们既可能针对内部库，也可能针对 Claude Code 有时难以处理的常见库。这些技能通常包含一个参考代码片段文件夹，以及一份 Claude 在编写脚本时应避免的易踩坑点清单。

示例包括：

- `billing-lib` — 你的内部计费库：边界情况、容易踩的坑等。
- `internal-platform-cli` — 你的内部 CLI 包装器的每个子命令，并附上何时使用它们的示例。
- `sandbox-proxy` — 为开发工作配置组织的出站网关：哪些主机可访问、如何调试 `"connection refused"` 错误、如何添加允许列表条目。

### 2. 产品验证 {#2-product-verification}

这些技能描述了如何测试或验证代码是否正常工作。它们通常与 playwright、tmux 或其他外部工具配合使用，以进行验证。

[验证技能](https://claude.com/resources/articles/building-verification-loops-in-claude-code-with-skills)在内部对 Claude 的输出质量产生了最可衡量的影响。让一名工程师花一周时间专门把你的验证技能打磨到出色，可能是值得的。

可以考虑一些技巧，例如让 Claude 录制其输出的视频，这样你就能准确看到它测试了什么；或者在每一步对状态强制执行程序化断言。这些通常是通过在技能中包含各种脚本来实现的。

示例包括：

- `signup-flow-driver` — 在无头浏览器中走完注册 → 邮箱验证 → 新手引导流程，并提供钩子，用于在每一步断言状态
- `checkout-verifier` — 使用 Stripe 测试卡操作结账 UI，并验证发票最终确实进入正确的状态
- `tmux-cli-driver` — 适用于交互式 CLI 测试，尤其是被验证对象需要 TTY 的场景

### 3. 数据获取与分析 {#3-data-fetching-and-analysis}

这些是连接到你的数据和监控技术栈的技能。这些技能可能包含用于通过凭据获取数据的库、特定的仪表盘 ID 等，以及关于常见工作流或获取数据方式的说明。

示例包括：

- `funnel-query` —— “要查看 signup → activation → paid，需要联接哪些事件”，以及真正包含标准 user_id 的表
- `cohort-compare` —— 比较两个同期群的留存或转化，标记统计上显著的差异，并链接到用户分群定义
- `grafana` —— 数据源 UID、集群名称、问题 → 仪表盘查找表
- `datadog` —— 字段参考（@request_id 与 trace_id）、服务列表、指标前缀约定

### 4. 业务流程与团队自动化 {#4-business-process-and-team-automation}

这些技能可将重复性的工作流自动化为一条命令。此类技能通常只是一些相当简单的指令，但可能会对其他技能或 MCPs 有更复杂的依赖。对于这类技能，将之前的结果保存在日志文件中，可以帮助模型保持一致，并回顾该工作流以往的执行情况。

示例包括：

- `standup-post` — 汇总你的工单跟踪系统、GitHub 活动和此前的 Slack 消息 → 格式化的站会更新，仅包含增量
- `create-<ticket-system>-ticket` — 强制执行 schema 约束（有效枚举值、必填字段）以及创建后的工作流（提醒审核人、在 Slack 中附上链接）
- `weekly-recap` — 已合并的 PR + 已关闭的工单 + 部署记录 → 格式化的总结帖

### 5. 代码脚手架和模板 {#5-code-scaffolding-and-templates}

这些技能用于生成代码库中特定功能的框架样板代码。你可以将这些技能与可组合的脚本结合使用。当你的脚手架需要满足无法完全由代码表达的自然语言要求时，它们尤其有用。

示例包括：

- `new-<framework>-workflow` — 根据你的注解为新的服务/工作流/处理器搭建脚手架
- `new-migration` — 你的迁移文件模板，以及常见坑点
- `create-app` — 创建新的内部应用，并预先接好你的身份验证、日志记录和部署配置

### 6. 代码质量与评审 {#6-code-quality-and-review}

这些技能可在组织内部落实代码质量规范，并辅助代码审查。它们可以包含确定性脚本或工具，从而尽可能提高稳健性。你可能还希望将这些技能作为 hooks 的一部分，或在 GitHub Action 中自动运行。

- `adversarial-review` — 启动一个具有全新视角的子代理进行评审，实施修复，并持续迭代，直到发现的问题降级为细枝末节
- `code-style` — 强制执行代码风格，尤其是 Claude 默认不擅长遵循的风格。
- `testing-practices` — 关于如何编写测试以及测试内容的说明。

### 7. CI/CD 与部署 {#7-cicd-and-deployment}

这些是帮助你在代码库中获取、推送和部署代码的技能。这些技能可能会引用其他技能来收集数据。

示例包括：

- `babysit-pr` — 监控 PR → 重试不稳定的 CI → 解决合并冲突 → 启用自动合并
- `deploy-<service>` — 构建 → 冒烟测试 → 结合错误率对比逐步放量 → 出现回归时自动回滚
- `cherry-pick-prod` — 隔离的 worktree → cherry-pick → 冲突解决 → 带模板的 PR

### 8. 运维手册 {#8-runbooks}

这些技能以某个症状（例如 Slack 话题串、告警或错误特征）为输入，逐步完成跨多种工具的调查，并生成结构化报告。

示例包括：

- `<service>-debugging` — 为流量最高的服务建立症状 → 工具 → 查询模式的映射
- `oncall-runner` — 获取告警 → 排查常见原因 → 格式化发现结果
- `log-correlator` — 给定请求 ID，从所有可能处理过该请求的系统中拉取匹配的日志

### 9. 基础设施运维 {#9-infrastructure-operations}

这些技能用于执行日常维护和运维流程，其中一些涉及破坏性操作，适合加入护栏机制。它们有助于工程师在关键操作中遵循最佳实践。

示例包括：

- `<resource>-orphans` — 发现孤立的 Pod/卷 → 发布到 Slack → 观察期 → 用户确认 → 级联清理
- `dependency-management` — 你所在组织的依赖审批工作流
- `cost-investigation` — “我们的存储/出站流量账单为何激增”，并附带具体的存储桶和查询模式

## 创建技能的技巧 {#tips-for-making-skills}

一旦决定了要创建哪个技能，该如何编写它？以下是一些 Claude Code 团队在创建技能时的最佳实践、技巧与窍门。

### 不要陈述显而易见的内容 {#dont-state-the-obvious}

Claude 已经知道如何编写代码，并且能够阅读你的代码库。一个只是重述 Claude 默认就会做的事情的技能，只会增加上下文，却不会带来价值。如果你要发布一个主要关于知识的技能，应聚焦于那些能促使 Claude 跳出常规思路的信息。

[前端设计技能](https://github.com/anthropics/skills/blob/main/skills/frontend-design/SKILL.md)就是一个很好的例子；它由 Anthropic 的一位工程师打造，他与客户反复迭代，提升 Claude 的设计品味，避免使用 Inter 字体和紫色渐变这类经典套路。

### 添加常见易错点章节 {#build-a-gotchas-section}

![同一个 Billing Lib 技能文件在第 1 天、第 2 周和第 3 个月的样子。“注意事项”一节出现后，从一行（按比例计费向下取整）扩展到了四行。](../media/lessons-from-building-claude-code-how-we-use-skills/16acf64a5f80810ad01275e7a7de64b689ff947b145ee1b188f328e614cdfe98.png)

任何技能中信息价值最高的内容都是“易错点”章节。这些章节应基于 Claude 使用你的技能时常遇到的失败点逐步积累。理想情况下，你应随着时间不断更新你的技能，把这些易错点记录下来。

例如：

- "`subscriptions` 表是只追加的。你要找的是版本最高的那一行，而不是最新的 `created_at`。"
- "这个字段在 API 网关中叫 `@request_id`，在计费服务中叫 `trace_id`。它们表示同一个值。"
- "预发布环境会返回 200，即使 Stripe webhook 实际上并未处理。请查看 `payment_events` 以确认真实状态。"

### 使用文件系统与渐进式披露 {#use-the-file-system-and-progressive-disclosure}

![一个队列调试技能文件夹，其中 SKILL.md 是中心，stuck-jobs.md、dead-letters.md、retry-storms.md 和 consumer-lag.md 是分支。SKILL.md 中包含一张症状到文件的对照表，用于告诉 Claude 应该读取哪个文件。](../media/lessons-from-building-claude-code-how-we-use-skills/d70d147c4c600c297d350ebd7a76f110c879ca670f9e40adb83b05882f71dd8c.png)

*SKILL.md 文件指向若干其他文件，Claude 可在特定情况下参考这些文件。例如，如果某个任务待处理，Claude 应参考 stuck-jobs.md。*

正如我们前面所说，技能是一个文件夹，而不只是一个 Markdown 文件。你可以把整个文件系统看作一种[上下文工程与渐进式披露](../posts/the-new-rules-of-context-engineering-for-claude-5-generation-models/)。告诉 Claude 你的技能中有哪些文件，它就会在适当的时候读取这些文件。

渐进式披露最简单的形式，是指向其他 Markdown 文件供 Claude 使用。例如，你可以将详细的函数签名和使用示例拆分到 `references/api.md` 中。

另一个例子：如果最终输出是 Markdown 文件，你可以在 `assets/` 中包含一个相应的模板文件，供复制和使用。

你可以准备一些文件夹，用于存放参考资料、脚本、示例等，从而帮助 Claude 更高效地工作。

### 避免将 Claude 逼入既定轨道 {#avoid-railroading-claude}

Claude 通常会尽量遵循你的指令；由于技能高度可复用，你要注意避免在指令中过度限定细节。为 Claude 提供所需信息，同时给它留出根据具体情况灵活调整的空间。

例如：

![cherry-pick 指令的两个版本。过于死板：六个编号步骤，逐一写明每条 git 命令。更好的写法：“将提交 cherry-pick 到一个干净的分支上。解决冲突时保留原有意图。如果无法无冲突地应用，请解释原因。”](../media/lessons-from-building-claude-code-how-we-use-skills/f634d39724ba5a2785fa6a8aa5614a1e4654c1d278a2d73b0e3b7ce0a74d84c4.png)

*说明目标和约束条件，不必列出每一步。*

### 仔细梳理配置过程 {#think-through-the-setup}

![一张 standup-post SKILL.md 的截图，其中“Your config”部分运行一个 shell 命令，读取 config.json；如果文件缺失，则回显 NOT\_CONFIGURED；说明要求 Claude 在未配置时询问 Slack 频道和一份示例站会内容，然后保存答案。](../media/lessons-from-building-claude-code-how-we-use-skills/c24d1f6d68756396e649a2a1ee89dcde197dad5675e9b75cf17099064345486e.png)

*如果配置中未包含 Slack 频道，上述技能会提示用户。*

有些技能可能需要使用用户提供的上下文进行设置。例如，如果你正在创建一个将你的站会更新发布到 Slack 的技能，你可能希望 Claude 询问要发布到哪个 Slack 频道。

一个好的做法是将这些设置信息存储在技能目录中的 config.json 文件里，就像上面的示例那样。如果尚未进行配置，智能体可以向用户询问相关信息。

如果你希望智能体提出结构化的多项选择题，可以指示 Claude 使用 AskUserQuestion 工具。

### 为模型而非人类编写描述 {#write-descriptions-for-the-model-not-for-humans}

Claude Code 启动会话时，会构建一份包含所有可用技能及其描述的列表。Claude 会扫描这份列表，以判断“这个请求是否有对应技能？”这意味着 description 字段不是摘要，而是[何时触发此技能的描述](https://claude.com/resources/articles/improving-skill-creator-test-measure-and-refine-agent-skills)。

![两张针对 babysit-pr 的 SKILL.md 描述。左侧：“一个用于在整个开发生命周期中监控拉取请求状态的综合工具。”右侧：“监控 PR 直至其合并。在 ‘babysit’、‘watch CI’、‘make sure this lands’ 时触发。”](../media/lessons-from-building-claude-code-how-we-use-skills/1debbf1fd04f39bcfeb62bcb458574268414bd0f519c4390d708bbac8f1b724e.png)

*在描述中包含该技能的触发词（如 “babysit”）会很有帮助。*

### 帮助 Claude 记住 {#help-claude-remember}

![一个 \~/.claude/standups.log 文件，其中包含连续三天的带日期条目；入职流程重新设计讨论串在所有条目中均被高亮显示。](../media/lessons-from-building-claude-code-how-we-use-skills/829d6345a17c88a8eb51d616918194402492d1afaba783b00e8b5fdf06b89edf.png)

*这个文本日志文件帮助 Claude 记住过去的事件，例如审查 Sarah 的 auth PR。*

某些技能可以通过在自身内部存储数据来包含某种形式的记忆。存储数据的载体可以很简单，比如只追加文本日志文件或 JSON 文件；也可以很复杂，比如 SQLite 数据库。

例如，一个 `standup-post` 技能可能会保留一个 standups.log，里面记录它写过的每一条站会更新；这意味着下次运行它时，Claude 会读取自己的历史记录，并判断自昨天以来发生了哪些变化。

你可以使用环境变量 `${CLAUDE_PLUGIN_DATA}` 来获取一个可用于存储数据的稳定目录。有关在 skills 中持久化数据的更多信息，请参阅这里：<https://code.claude.com/docs/en/plugins-reference#persistent-data-directory>。

### 存储脚本并生成代码 {#store-scripts-and-generate-code}

你可以赋予 Claude 的最强大工具之一就是代码。为 Claude 提供脚本和库，可以让它把每一轮交互都用在组合编排上——决定下一步该做什么，而不是重新构建样板代码。

例如，在你的 `data-science` 技能中，你可能有一个用于从事件源获取数据的函数库。为了让 Claude 进行复杂分析，你可以给它提供一组这样的辅助函数：

![lib/signups.py 包含三个辅助函数 fetch、by\_referrer 和 by\_landing\_page，它们的文档字符串记录了诸如 user\_id 在注册完成前一直为 null 之类的数据陷阱。](../media/lessons-from-building-claude-code-how-we-use-skills/9306b89148d50e676d639a58b675a7461b8df96079f41db272558651be023f5f.png)

*为 Claude 提供一个小型辅助函数库，并将容易踩坑的地方写入文档字符串。*

然后，Claude 可以即时生成脚本，将这些功能组合起来，针对“周二发生了什么？”这类提示词执行更高级的分析。

![investigate.py，由 Claude 生成，导入这些辅助函数，按引荐来源和落地页比较周一与周二的注册情况，并得出周二首页出现故障的结论。](../media/lessons-from-building-claude-code-how-we-use-skills/58c7ef840b2a94594f712995ad204a05360a28f0a02c74931a5c238c11426fa5.png)

*Claude 将这些辅助函数组合成一个针对当前问题的一次性脚本。*

### 使用按需钩子 {#use-on-demand-hooks}

Skills 可以包含仅在调用相应 Skill 时才会激活、且仅在当前会话期间有效的 hooks。适合用于那些你不想一直运行、但有时极其有用的、更有明确倾向的 hooks。

例如：

- **`/careful`** —— 通过 Bash 的 PreToolUse matcher 拦截 rm -rf、DROP TABLE、force-push、kubectl delete。只应在你明确知道自己正在操作生产环境时启用——一直开着会让人抓狂。
- **`/freeze`** —— 拦截指定目录之外的任何 Edit/Write。调试时很有用：“我想加日志，但总是不小心‘修复’无关代码。”

## 分发技能 {#distributing-skills}

技能最大的优势之一是，你可以与团队中的其他成员共享这些技能。

你可能希望通过两种方式与他人分享技能：

- 将你的技能检入仓库（位于 `./.claude/skills` 下）
- 制作一个 **插件**，并建立一个 Claude Code 插件市场，用户可以在其中上传并安装插件（有关详情，请参阅[文档](https://code.claude.com/docs/en/plugin-marketplaces)）

对于跨少量代码仓库工作的较小团队来说，将技能检入仓库效果很好。但每个检入的技能都会占用一点模型上下文。随着规模扩大，内部插件市场可以帮助你分发技能，让团队自行决定安装哪些技能，并加入设置流程。

## 管理技能市场 {#managing-a-skills-marketplace}

你们如何决定哪些技能会上架市场？用户如何提交这些技能？

在 Anthropic，我们没有负责决策的集中团队；相反，我们希望让最有用的技能自然浮现。如果有人手头有一项技能并希望大家试用，他们可以把它上传到 GitHub 中的 sandbox 文件夹，并在 Slack 或其他论坛中把它推荐给大家。

一旦某个 skill 达到了一定的采用度（是否达到由 skill 负责人自行判断），负责人就可以提交 PR，将其移入技能市场。

## 编写 skills {#composing-skills}

你可能希望技能之间相互依赖。例如，你可以有一个用于上传文件的文件上传技能，以及一个用于生成 CSV 并将其上传的 CSV 生成技能。目前市场或技能本身尚未原生支持这类依赖管理，但你可以直接按名称引用其他技能；如果这些技能已安装，模型就会调用它们。

## 衡量技能 {#measuring-skills}

为了了解某个技能的运行情况，我们使用一个 PreToolUse 钩子来记录公司内的技能使用情况（[示例代码见此处](https://gist.github.com/ThariqS/24defad423d701746e23dc19aace4de5)）。这样，我们就能发现哪些技能广受欢迎，哪些技能的触发频率低于预期。

## 快速开始 {#get-started}

Skills 的最佳实践仍在不断演进。我们大多数优秀的 Skills 最初只有几行内容和一个坑点，后来随着 Claude 遇到新的边界情况，人们不断向其中补充内容，它们才逐步完善。

理解技能的最佳方式是上手实践、不断尝试，找到最适合自己的方法。

- 查看[我们的技能文档](https://code.claude.com/docs/en/skills)
- [查找可自定义的示例技能](https://github.com/anthropics/skills)

*本文由 Anthropic 技术人员 Thariq Shihipar 撰写，他从事 Claude Code 相关工作。*