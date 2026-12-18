# 构建 Claude Code 的经验：我们如何使用技能

我们在 Anthropic 内部构建和扩展数百个技能所学到的东西。

- 作者：Thariq Shihipar（技术团队成员）
- 发布于：2026-06-03
- URL：<https://claude.dev/blog/lessons-from-building-claude-code-how-we-use-skills/>

---

技能已经成为 [Claude Code](https://claude.com/product/claude-code) 中使用最广的扩展点之一。它们灵活、易于创建、也易于分发。

但这种灵活性也让人难以知道什么做法最好。什么类型的技能值得做？该如何组织一个技能？什么时候把它们分享给别人？

我们在 Anthropic 广泛地在 Claude Code 中使用技能，有数百个在活跃使用。以下是我们学到的、关于用技能加速开发的经验。

## 什么是技能？ {#what-are-skills}

技能是一个由指令、脚本和资源组成的文件夹，智能体可以发现并使用它们，把事情做得更准确、更高效。本文假定你已熟悉技能基础知识；如果你是新手，先从我们的 [Claude Academy 智能体技能入门课程](https://academy.claude.com/courses/introduction-to-agent-skills)开始。

我们听到的一个常见误解是技能“只是 markdown 文件”。它们实际上是文件夹，可以包含脚本、素材、数据等，供智能体发现、探索和操作。

在 Claude Code 里，技能还有[多种配置选项](https://code.claude.com/docs/en/skills#frontmatter-reference)，包括注册动态钩子。

我们发现，Claude Code 里一些最有效的技能，正是有效利用了这些配置选项和文件夹结构的技能。

## 技能的类型 {#types-of-skills}

在把 Anthropic 内部所有技能编目之后，我们发现它们聚成九类。最好的技能干净地归入其中一类；那些想做得太多的技能则横跨几类，让智能体困惑。这不是一份权威清单，但它是识别你自己技能库中缺口的有用框架。

![一张三乘三的技能类别网格，带示例技能名：库与 API 参考、产品验证、数据与分析、业务自动化、脚手架与模板、代码质量与评审、CI/CD 与部署、事故处理手册、基础设施运维。](https://claude.dev/media/8c0b43b7a1f0aefab9af8990f3d69eb961d4c5eef12c1e72584828787e57cb5f.png)

*Claude Code 团队把内部技能分类，发现它们可以归入九个不同的类别。*

### 1. 库与 API 参考 {#1-library-and-api-reference}

这类技能解释如何正确使用某个库、CLI 或 SDK。它们既可以针对内部库，也可以针对 Claude Code 有时难以处理的常见库。这类技能通常包含一个参考代码片段文件夹，以及一份给 Claude 的避坑清单，告诉它写脚本时要避免什么。

例子包括：

- `billing-lib` —— 你们的内部账单库：边界情况、易踩的坑等。
- `internal-platform-cli` —— 你们内部 CLI 包装器的每个子命令，并附上何时使用的示例。
- `sandbox-proxy` —— 为开发工作配置组织的出口网关：哪些主机可达、如何调试“connection refused”错误、如何添加允许列表条目。

### 2. 产品验证 {#2-product-verification}

这类技能描述如何测试或验证你的代码是否正常工作。它们常与 playwright、tmux 或其他外部工具配合做验证。

在内部，[验证技能](https://claude.com/resources/articles/building-verification-loops-in-claude-code-with-skills)对 Claude 输出质量的影响最可被量化。让一位工程师花一周时间把验证技能做到极致，是值得的。

可以考虑一些技巧，比如让 Claude 录下它输出的视频，好让你确切看到它测了什么；或者在每一步对状态强制施加程序化断言。这些通常通过在技能里包含各种脚本来实现。

例子包括：

- `signup-flow-driver` —— 在无头浏览器里走完注册 → 邮件验证 → 新手引导，并在每一步用钩子断言状态
- `checkout-verifier` —— 用 Stripe 测试卡驱动结账界面，验证发票确实落到正确状态
- `tmux-cli-driver` —— 用于被验证对象需要 TTY 的交互式 CLI 测试

### 3. 数据获取与分析 {#3-data-fetching-and-analysis}

这类技能连接到你的数据和监控技术栈。它们可能包含用凭据获取数据的库、特定的仪表盘 ID 等，以及关于常见工作流或获取数据方式的说明。

例子包括：

- `funnel-query` —— “我要关联哪些事件才能看到注册 → 激活 → 付费”，以及真正含有规范 user_id 的表
- `cohort-compare` —— 比较两个队列的留存或转化，标出统计上显著的差异，链接到分群定义
- `grafana` —— 数据源 UID、集群名、问题 → 仪表盘的查找表
- `datadog` —— 字段参考（@request_id 对 trace_id）、服务列表、指标前缀约定

### 4. 业务流程与团队自动化 {#4-business-process-and-team-automation}

这类技能把重复的工作流自动化成一条命令。它们通常是相当简单的指令，但可能对其他技能或 MCP 有更复杂的依赖。对这类技能，把先前结果保存在日志文件里，有助于模型保持一致并反思工作流以前的执行情况。

例子包括：

- `standup-post` —— 聚合你的工单系统、GitHub 活动和先前 Slack 内容 → 格式化的站会汇报，只报增量
- `create-<ticket-system>-ticket` —— 强制 schema（有效的枚举值、必填字段）以及创建后的工作流（提醒评审者、在 Slack 里链接）
- `weekly-recap` —— 已合并 PR + 已关闭工单 + 部署 → 格式化的周报

### 5. 代码脚手架与模板 {#5-code-scaffolding-and-templates}

这类技能为代码库中某个特定功能生成框架样板代码。你可以把它们与可组合的脚本结合。当你的脚手架含有无法纯靠代码覆盖的自然语言要求时，它们尤其有用。

例子包括：

- `new-<framework>-workflow` —— 用你的注解搭出一个新的服务/工作流/处理器
- `new-migration` —— 你的迁移文件模板加上常见避坑点
- `create-app` —— 新的内部应用，预先接好你的认证、日志和部署配置

### 6. 代码质量与评审 {#6-code-quality-and-review}

这类技能在你的组织内强制代码质量并帮助评审代码。它们可以包含确定性脚本或工具，以获得最大的稳健性。你可能希望把它们作为钩子的一部分或 GitHub Action 内部自动运行。

- `adversarial-review` —— 派生一个“新眼光”子智能体来挑刺，实施修复，迭代直到发现退化成吹毛求疵
- `code-style` —— 强制代码风格，尤其是 Claude 默认做得不好的风格。
- `testing-practices` —— 关于如何写测试、测什么的指令。

### 7. CI/CD 与部署 {#7-cicd-and-deployment}

这类技能帮助你在代码库里获取、推送和部署代码。它们可能引用其他技能来收集数据。

例子包括：

- `babysit-pr` —— 盯住一个 PR → 重试不稳定的 CI → 解决合并冲突 → 开启自动合并
- `deploy-<service>` —— 构建 → 冒烟测试 → 带错误率对比的渐进式流量放量 → 出现回退时自动回滚
- `cherry-pick-prod` —— 隔离的工作树 → cherry-pick → 解决冲突 → 带模板的 PR

### 8. 处理手册 {#8-runbooks}

这类技能接受一个症状（如 Slack 话题串、告警或错误特征），走一遍多工具调查，并产出一份结构化报告。

例子包括：

- `<service>-debugging` —— 为你流量最高的服务映射症状 → 工具 → 查询模式
- `oncall-runner` —— 拉取告警 → 检查常见嫌疑对象 → 格式化一份发现
- `log-correlator` —— 给定一个请求 ID，从每个可能触及它的系统里拉取匹配的日志

### 9. 基础设施运维 {#9-infrastructure-operations}

这类技能执行常规维护和操作流程，其中一些涉及破坏性操作，因此受益于护栏。它们让工程师更容易在关键操作中遵循最佳实践。

例子包括：

- `<resource>-orphans` —— 找到孤立的 pod/卷 → 发到 Slack → 静置期 → 用户确认 → 级联清理
- `dependency-management` —— 你组织的依赖审批工作流
- `cost-investigation` —— “为什么我们的存储/出口流量账单飙升”，附带具体的分桶和查询模式

## 制作技能的技巧 {#tips-for-making-skills}

一旦决定了要做什么技能，该怎么写呢？以下是 Claude Code 团队制作技能的一些最佳实践、技巧和诀窍。

### 别陈述显而易见的事 {#dont-state-the-obvious}

Claude 已经会写代码，也能读你的代码库。一个只是复述 Claude 默认就会做的事的技能，只增加了上下文却没有增加价值。如果你要发布一个主要关于知识的技能，聚焦那些能把 Claude 推出其常规思维方式的信息。

[前端设计技能](https://github.com/anthropics/skills/blob/main/skills/frontend-design/SKILL.md)是个很好的例子；它由 Anthropic 的一位工程师通过与客户一起迭代、改善 Claude 的设计品味而构建，避免 Inter 字体和紫色渐变这类经典套路。

### 建立一个 Gotchas（避坑）小节 {#build-a-gotchas-section}

![同一份 Billing Lib 技能文件在第 1 天、第 2 周和第 3 个月的样子。一个 Gotchas 小节出现并成长，从一行（按比例分摊向下取整）增长到四行。](https://claude.dev/media/16acf64a5f80810ad01275e7a7de64b689ff947b145ee1b188f328e614cdfe98.png)

任何技能里信号最强的内容，就是 Gotchas 小节。这些小节应当从 Claude 使用你的技能时遇到的常见失败点积累起来。理想情况下，你会随着时间不断更新技能，把这些坑记录下来。

例如：

- “`subscriptions` 表是只增的。你要的那一行是版本最高的那行，而不是 `created_at` 最新的那行。”
- “这个字段在 API 网关里叫 `@request_id`，在账单服务里叫 `trace_id`。它们是同一个值。”
- “预发布环境即使 Stripe webhook 实际没处理也会返回 200。要查 `payment_events` 才知道真实状态。”

### 利用文件系统和渐进式披露 {#use-the-file-system-and-progressive-disclosure}

![一个队列调试技能文件夹，SKILL.md 是中心，stuck-jobs.md、dead-letters.md、retry-storms.md 和 consumer-lag.md 是辐条。SKILL.md 含一张症状到文件的表，告诉 Claude 该读哪个文件。](https://claude.dev/media/d70d147c4c600c297d350ebd7a76f110c879ca670f9e40adb83b05882f71dd8c.png)

*SKILL.md 文件指向其他几个文件，Claude 可以在特定情况下引用它们。例如，如果一个任务处于 pending，它就应引用 stuck-jobs.md。*

正如我们前面说的，技能是一个文件夹，而不只是一个 markdown 文件。你应当把整个文件系统看作一种[上下文工程和渐进式披露](https://claude.dev/blog/the-new-rules-of-context-engineering-for-claude-5-generation-models/)。告诉 Claude 你的技能里有哪些文件，它会在合适的时候读取它们。

最简单的渐进式披露形式，是指向其他 markdown 文件供 Claude 使用。例如，你可以把详细的函数签名和用法示例拆到 `references/api.md`。

另一个例子：如果你的最终产出是一个 markdown 文件，你可以在 `assets/` 里放一个模板文件供它复制使用。

你可以有参考、脚本、示例等文件夹，帮助 Claude 更高效地工作。

### 别把 Claude 逼到轨道上 {#avoid-railroading-claude}

Claude 通常会努力遵守你的指令，而因为技能高度可复用，你要小心指令别写得太具体。给 Claude 它需要的信息，但给它适应情况的灵活性。

例如：

![两个版本的 cherry-pick 指令。过于指令化：六个编号步骤，逐步写明每条 git 命令。更好：“把提交 cherry-pick 到一个干净的分支上。解决冲突时保留意图。如果无法干净落地，说明原因。”](https://claude.dev/media/f634d39724ba5a2785fa6a8aa5614a1e4654c1d278a2d73b0e3b7ce0a74d84c4.png)

*陈述目标和约束，而不是每一步。*

### 想清楚配置环节 {#think-through-the-setup}

![一份 standup-post 的 SKILL.md，其“你的配置”小节运行一个 shell 命令读取 config.json，缺失则回显 NOT\_CONFIGURED；指令告诉 Claude 在未配置时询问 Slack 频道和一份站会样例，然后保存答案。](https://claude.dev/media/c24d1f6d68756396e649a2a1ee89dcde197dad5675e9b75cf17099064345486e.png)

*上面这个技能写成这样：如果配置里没有 Slack 频道，就提示用户提供。*

有些技能可能需要用来自用户的上下文来配置。例如，如果你要做一个把站会发到 Slack 的技能，你可能希望 Claude 问发到哪个频道。

一个好模式是把这些配置信息存在技能目录的 config.json 文件里，就像上面的例子。如果配置没设好，智能体就可以向用户询问信息。

如果你希望智能体给出结构化的多选题，可以指示 Claude 使用 AskUserQuestion 工具。

### 为模型写描述，不是为人写 {#write-descriptions-for-the-model-not-for-humans}

当 Claude Code 启动一个会话时，它会构建一个包含每个可用技能及其描述的列表。Claude 正是扫描这个列表来决定“这个请求有没有对应的技能？”这意味着描述字段不是摘要，而是[对何时触发该技能的描述](https://claude.com/resources/articles/improving-skill-creator-test-measure-and-refine-agent-skills)。

![babysit-pr 的两份 SKILL.md 描述。左：“一个跨开发生命周期监控拉取请求状态的综合工具。”右：“监控一个 PR 直到它合并。在‘babysit’、‘watch CI’、‘make sure this lands’时触发。”](https://claude.dev/media/1debbf1fd04f39bcfeb62bcb458574268414bd0f519c4390d708bbac8f1b724e.png)

*在描述里包含技能的触发词（如“babysit”）是有帮助的。*

### 帮 Claude 记住 {#help-claude-remember}

![一个 \~/.claude/standups.log 文件，有连续三天的带日期条目；新用户引导重设的话题串在三条里都被高亮。](https://claude.dev/media/829d6345a17c88a8eb51d616918194402492d1afaba783b00e8b5fdf06b89edf.png)

*这个文本日志文件帮助 Claude 记住过去的事，比如评审过 Sarah 的 auth PR。*

有些技能可以通过在内部存储数据来包含某种形式的记忆。你可以把数据存在任何地方，简单到只增的文本日志文件或 JSON 文件，复杂到 SQLite 数据库。

例如，一个 `standup-post` 技能可以维护一个 standups.log，记录它写过的每一份站会，这样下次运行时，Claude 会读自己的历史，就能说出自昨天以来发生了什么变化。

你可以用环境变量 `${CLAUDE_PLUGIN_DATA}` 获得一个稳定的目录来存数据，更多关于技能中持久化数据的阅读见这里：<https://code.claude.com/docs/en/plugins-reference#persistent-data-directory>。

### 存脚本并生成代码 {#store-scripts-and-generate-code}

你能给 Claude 的最强大工具之一就是代码。给 Claude 脚本和库，让它把轮次花在组合上，决定下一步做什么，而不是重建样板代码。

例如，在你的 `data-science` 技能里，你可以有一个从事件源获取数据的函数库。为了让 Claude 做复杂分析，你可以给它一组这样的辅助函数：

![lib/signups.py，含三个辅助函数 fetch、by\_referrer 和 by\_landing\_page，其 docstring 记录了数据坑，比如 user\_id 在注册前为 null。](https://claude.dev/media/9306b89148d50e676d639a58b675a7461b8df96079f41db272558651be023f5f.png)

*给 Claude 一个小型辅助函数库，把坑写进 docstring。*

然后 Claude 可以即时生成脚本，组合这些功能来做更高级的分析，回应诸如“周二发生了什么？”这样的问题。

![investigate.py，由 Claude 生成，导入那些辅助函数，按来源和落地页比较周一和周二的注册，结论是首页周二出了问题。](https://claude.dev/media/58c7ef840b2a94594f712995ad204a05360a28f0a02c74931a5c238c11426fa5.png)

*Claude 把辅助函数组合成针对当前问题的一次性脚本。*

### 使用按需钩子 {#use-on-demand-hooks}

技能可以包含只在技能被调用时才激活、且只持续会话期间的钩子。用它来放那些你不想一直运行、但有时极其有用的、更强硬的钩子。

例如：

- **`/careful`** —— 通过 PreToolUse 对 Bash 的匹配器，阻断 rm -rf、DROP TABLE、强制推送、kubectl delete。你只在明确知道要动生产环境时才想要它——一直开着会让你发疯。
- **`/freeze`** —— 阻断任何不在特定目录里的 Edit/Write。调试时很有用：“我想加日志，但总是不小心‘修’了不相关的代码。”

## 分发技能 {#distributing-skills}

技能最大的好处之一，是你可以把它们分享给团队其他人。

你可能会用两种方式与他人分享技能：

- 把技能检入你的仓库（在 `./.claude/skills` 下）
- 做一个**插件**，并建立一个 Claude Code 插件市场，供用户上传和安装插件（更多内容见[文档](https://code.claude.com/docs/en/plugin-marketplaces)）

对跨相对少量仓库的小团队，把技能检入仓库效果很好。但每一个检入的技能也会给模型上下文增加一点负担。随着规模扩大，一个内部插件市场让你能分发技能、让团队决定安装哪些，并包含一套配置流程。

## 管理技能市场 {#managing-a-skills-marketplace}

如何决定哪些技能进市场？人们如何提交？

在 Anthropic，我们没有专门的中央团队来决定；相反，我们努力以自然的方式发现最有用的技能。如果有人有一个想让大家试试的技能，他们可以把它上传到 GitHub 的一个沙箱文件夹，并在 Slack 或其他论坛里指给大家。

一旦某个技能获得了吸引力（这由技能所有者决定），他们就可以提一个 PR，把它移进市场。

## 组合技能 {#composing-skills}

你可能希望技能之间互相依赖。例如，你可能有一个上传文件的技能，和一个生成 CSV 并上传的技能。这类依赖管理目前还没有内建到市场或技能里，但你可以按名字引用其他技能，如果它们已安装，模型就会调用它们。

## 衡量技能 {#measuring-skills}

为了了解一个技能表现如何，我们使用一个 PreToolUse 钩子，记录公司内的技能使用情况（[示例代码在这里](https://gist.github.com/ThariqS/24defad423d701746e23dc19aace4de5)）。这让我们能找到受欢迎的技能，或相对于预期触发不足的技能。

## 上手 {#get-started}

技能最佳实践仍在演进。我们大多数最好的技能都始于几行和一个坑，然后因为人们不断在 Claude 遇到新边界情况时添加内容而变得更好。

理解技能最好的方式，就是开始动手、做实验、看看什么对你有效。

- 查看[我们的技能文档](https://code.claude.com/docs/en/skills)
- [找一些示例技能来改造](https://github.com/anthropics/skills)

*本文由 Anthropic 技术团队成员 Thariq Shihipar 撰写，从事 Claude Code 的工作。*
