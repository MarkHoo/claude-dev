# 使用 Claude Code：如何分配你的精力

effort 究竟是什么，在 Claude Code 里何时该用哪个级别——来自我对三个构建版本的亲测，以及对 Opus 5.5 和 Fable 5.1 在 Terminal-Bench 3.0 上表现的深入剖析。

- 作者：Thariq Shihipar（技术团队成员）
- 发布于：2026-09-25
- URL：<https://claude.dev/blog/spending-your-effort/>

---

我们最新的 Claude 模型有一个很棒的特性：它们能根据 effort（投入程度）调整响应，同时不会在 Claude Code 中[破坏提示缓存](../posts/lessons-from-building-claude-code-prompt-caching-is-everything/)，不过用户对此提出了很多疑问。[effort 到底是什么](https://claude.com/blog/claude-model-and-effort-level-in-claude-code)？什么时候该用哪个 effort 级别？我们为什么还需要 effort？

为了回答这些问题，我决定深入研究评测结果，并在日常工作中亲自测试 effort 的表现。

宏观来看，我发现 effort 是调节 Claude 做多少验证、测多少边界情况，以及动用多少自身判断力的绝佳手段。在那些验证和边界测试更有价值的领域——比如硬件、代码审查和安全——投入更多 effort 带来了更好的结果。

对于常规的软件工程工作，我的工作流是这样的：先让模型来访谈我，然后以 low effort 实现，审查它构建出来的东西，最后以 high effort 跑验证。

## 什么是 effort？ {#what-is-effort}

从大方向上说，effort 让模型大致知道你希望它在这项任务上投入多少算力。它在某种程度上对应着你对任务难度的估计。

可以这样想：如果有人让你在 12 小时里连续做一件事，你可能会以为他们只是想让你把它做出来，于是拼命去做。如果有人让你在 1 小时内做同一件事，你会尽力交出一个满足要求的最佳版本，然后预期在此基础上继续迭代。

又或者，你可能会反驳说这件事*至少*需要 3 小时，然后踏踏实实做满 3 小时再交付。

你应该用同样的方式理解 effort。Claude 总会尽力合理地把任务做好，但 effort 越高，Claude 就会采取更多自主行动去做判断和验证。

## Effort 曲线 {#effort-curves}

Fable 5.1 和 Opus 5.5 的 effort 曲线是我们迄今最好的：在每一档上，基准分数和消耗的词元数都在上升。

*图：仅 Terminal-Bench 3.0：Opus 5.5、Fable 5.1、Opus 5 和 Fable 5 的通过率与每次尝试的中位词元数对比（对数刻度），从 low 到 max 每个 effort 设置对应一个点。Opus 5.5 在每一档都得分最高，从 low 的 36.6% 到 max 的 65.7%；Fable 5.1 在每一档都高于 Opus 5 和 Fable 5。Opus 5.5 在 high 档仅用一半词元就达到了 Fable 5.1 在 max 档的表现（58.9% 对 58.0%）。Fable 5 从 xhigh 到 max 稳定在 43.4%。*

*Terminal-Bench 3.0，每个模型使用同一组 70 个任务（4 个 GPU 任务未纳入）。Opus 5.5 大约在三周后运行，回复上限为 128k 词元，且无法访问 GitHub 或 PyPI；Opus 5 的最高成绩来自其 effort-120 运行。*

但这在实践中意味着什么？为了评估这一点，我在不同的 effort 级别下尝试了多项任务，并仔细研读了各项基准。

## 带着 effort 去构建 {#building-with-effort}

理解模型如何工作的最好办法是做实验。我在 Opus 5.5 上用几种不同的 effort 级别尝试同样的任务，看看它会做哪些工作。我在各种各样的工作上都这么做过，这里用几个小例子来说明。

### 规格不明确的构建任务 {#underspecified-build-task}

如果我让 Claude“做一个个人健身与锻炼追踪应用”，effort 会极大改变这个应用的完成度，也会让 Claude 在此过程中做出更多选择。low effort 下，这个健身应用只是一个日志和一张简单图表；effort 更高时，应用更复杂、细节更多；max effort 下，还会出现一张热力图。

*交互式图：Claude 根据一行提示词，在 low、medium、high 和 max effort 下构建的健身应用，每个版本都会演示自己的功能。可在页面上体验：<https://claude.dev/blog/spending-your-effort/>*

如果我只是想要一个简单的底座来迭代，low effort 就够了；如果我想要 Claude 一次性交出最好的成果，那就用 max effort。

### 规格较简略的设计任务 {#lightly-specified-design-task}

如果我手上有一个已经定义得相当清楚的任务，但仍想借助 Claude 做一些探索呢？举个例子，我尝试让它重新设计 [Claude Code](https://claude.com/product/claude-code) 里的 `/config` 菜单。每一轮的思路都差不多：采用子菜单和更好的搜索。

low effort 下（耗时 1 分钟），我得到一个交互式草图，它传达了思路，但看起来不太像 Claude Code。

max effort 下（耗时 28 分钟），我得到一个看起来非常像 Claude Code 的模型，还附带了一堆针对不同流程的操作演示。

如果我的目标是迭代并给出反馈，low effort 会快得多。但 max effort 一上来就给我一个精致得多的成果。对这个具体任务，我认为自己更愿意用 low effort 来理解 Claude 的思路。

*交互式图：在 low、medium、high 和 max effort 下重新设计的 Claude Code /config 菜单，一次呈现一个实时界面。可在页面上体验：<https://claude.dev/blog/spending-your-effort/>*

### 规格高度明确的构建任务 {#highly-specified-build-task}

如果我给 Claude 大量细节会怎样？我尝试让 Claude 就这款健身应用对我做深入访谈，然后把这份规格交给不同模型、以不同 effort 级别去实现。

我发现，有了这份规格，各模型的行为相似得多。我得到的设计看起来相当接近，实现也类似，只是细节不同；在 max effort 下，Claude 还花了一些时间简化其中几处细节。

*交互式图：根据访谈规格，在 low、medium、high 和 max effort 下构建、并在手机中呈现的健身应用，由一个演示串起。可在页面上体验：<https://claude.dev/blog/spending-your-effort/>*

### 要点 {#takeaways}

对常规软件工程来说，尤其是新功能开发，effort 级别很大程度上取决于我希望自己参与到什么程度。low effort 让 Claude 快速给出一个起点；effort 越高，完成的工作越多，但 Claude 也会替我做更多假设。

我一直在用的一个非常有效的功能开发循环是：

- 给 Claude 一份规格，让它就我遗漏的任何细节对我进行访谈
- 用 low effort 实现它
- 审查，确保它抓住了核心要点，必要时用 low effort 迭代
- 用 high effort 做验证和测试

## Effort 级别如何影响困难任务的输出 {#how-effort-levels-impact-output-on-difficult-tasks}

但这些显然都是小例子，Claude 完全能胜任。如果差别在于 Claude 到底能不能完成任务呢？

要找到这类难题，就得去看基准，于是我钻研了一个自己喜欢的基准：Terminal-Bench 3.0，一个由社区贡献的基准。

Terminal-Bench 3.0 的题目大致可分为安全、硬件、机器学习、科学、软件、运维和媒体等类别。你可以在这里看到所有题目：<https://github.com/harbor-framework/terminal-bench/releases/tag/v3.0.0>。它们来自社区，任何人都可以贡献。

值得一读，感受一下这些模型面对的是什么类型的题目。我发现很多任务的广度和野心让我惊讶，它们比我平时遇到的任务复杂得多。

比如，其中一些任务包括：

- **硬件**(`retro-console-soc`)：用 Verilog 构建一台 8 位游戏机，能装进一块小型 FPGA，并渲染一个测试 ROM。
- **科学**(`takens-embedding-lean`)：在 Lean 4 中形式化证明 Takens 嵌入定理。
- **机器学习**(`mp-checkpoint-consolidation`)：把一个混合专家（mixture-of-experts）checkpoint 的 16 个分片合并成一个文件，并复现参考 logits。
- **运维**(`intrastat-meldung`)：端到端完成一家公司月末的欧盟贸易统计申报。
- **媒体**(`layout-config-recreation`)：把一张海报图重建为可编辑的布局文件。

### 边界情况多时，更高 effort 更有帮助 {#higher-effort-levels-help-when-there-are-many-edge-cases}

我读 Terminal-Bench 3.0 结果最大的收获是：**对于隐藏边界情况多的任务，更高 effort 最有效。**

一个干净的例子是 `html-js-filter`，这是 Terminal-Bench 3.0 的一项任务，要求做一个 HTML 消毒器，剥掉一切把 JavaScript 夹带进页面的方式。Fable 5.1 从 low 的 1/5 提升到了 xhigh 的 5/5。¹

low effort 下一次典型的尝试大约 2 分钟。每次尝试都大致一遍写出过滤器，然后用一个手写的页面测一下。

high effort 的一次运行大约 33 分钟。在我追踪的那次运行中，它先对抗性地审查了初稿，然后读已安装解析器的源码来查 bug，跑了很多干净的测试用例直到输出与输入一致，跑了一套标准的 XSS 测试套件，最后还写了一个随机文档模糊测试器。

对于像 HTML 消毒器这样充满边界情况的东西，这份额外的 effort 非常值得。[为求周全而多花词元](https://claude.dev/blog/what-a-task-costs-on-opus-5-5/)，对性能优化或安全审查这类高生产要求的复杂任务同样合理。

但你不必对每个任务都用这种级别的 effort。

下图展示了所有 Terminal-Bench 3.0 结果及其失败方式，横跨不同模型和 effort 级别。总体来看，提高 effort 往往能减少因遗漏边界情况导致的失败（紫色块），但当模型思路本身就错时（蓝色块）却无能为力。

*交互式图：每个模型、每个 effort 级别下，所有 Terminal-Bench 3.0 尝试按失败原因分类。可在页面上体验：<https://claude.dev/blog/spending-your-effort/>*

### effort 真正起作用的领域 {#problem-areas-where-effort-helps}

我用 Terminal-Bench 3.0 评估这些模型时，最有意思的收获之一是：有些问题领域从 effort 中获益，比其他领域更多。你可以在下图中看到细分：

*交互式图：effort 在哪里见效——每个模型在 low 和最高 effort 下按任务类别的通过率。可在页面上体验：<https://claude.dev/blog/spending-your-effort/>*

为了说明这一点，我从 Terminal-Bench 3.0 里挑了几个不同领域的问题，Opus 5.5 在 low effort 下失败、在 high effort 下成功——主要是因为它做了测试并考虑到了边界情况：

**`mvcc-lsm-compaction`**：一项 Terminal-Bench 3.0 任务，要求根据崩溃报告修复一个存储引擎的 bug，且不能破坏压缩（compaction）。Opus 5.5 从 low 的 0/5 提升到了 xhigh 的 4/5。

在 low 档（每次约 1 分钟），Claude 会在构建或运行复现脚本之前就改代码，而且没有检查它的新测试是否真能抓到原来的 bug。

在 xhigh 档（约 11 分钟），Claude 先复现了崩溃，针对一个从不压缩的参照实现写了随机测试，并检查了这些测试在半成品修复上是否会失败。

**`cli-2ph-simplex`**：一项 Terminal-Bench 3.0 任务，要求用 Python 写一个命令行线性规划求解器。Opus 5.5 从 low 的 0/5 提升到了 high 的 5/5。

low 档的尝试一遍就写出了求解器，用几个小问题验了验，在约 10k 词元时就停下了。在最后一条消息里，Claude 提醒说它在大规模问题上可能很慢，但并没有去验证。

high 档的尝试中，Claude 用随机问题把它的求解器和一个独立的暴力求解器做对比测试，然后给更大的问题计时，撞上运行过久或崩溃的案例后，又重做了搜索策略。

**`gsea-proteomics`**：一项 Terminal-Bench 3.0 任务，要求对蛋白质组学数据做基因集富集分析（GSEA），找出八种处理中哪一种与目标组织相似。Opus 5.5 从 low 的 0/5 提升到了 high 的 4/5。

low effort 下，Claude 选了一种听起来合理的数据预处理方式，按这一种方式跑了分析，然后报告了结果。

high 档下，Claude 试了两种数据预处理方式，注意到显著处理的列表发生了变化，于是在选定正确方式之前深挖了原因。

如果有用户参与其中，Claude 可能会问用户该如何设置这个问题；但没有用户参与时，high effort 的表现更好。

### 在 Claude Code 中何时使用不同的 effort 级别 {#when-to-use-different-effort-levels-in-claude-code}

关于何时使用哪个 effort 级别，我的经验法则是：

- **Low**：当我想要快速响应、且处于协作循环中时，例如头脑风暴、勾勒方案、简单改动
- **Medium**：我大部分常规的软件工程工作，例如新功能实现。
- **High**：验证很重要、或存在边界情况的工作，例如在成熟的既有代码库中修 bug。
- **Max**：当我希望 Claude 完全自主地开展工作来解决难题时，例如端到端地构建并验证一个应用、在关键软件中发现安全漏洞。

试试在 Claude Code 里用 `/effort`，根据任务、甚至在对话中途为 Opus 5.5 和 Fable 5.1 调整 effort，并告诉我这是否符合你的直觉。

*¹ 关于这些数字的说明：它们来自我们自己的内部运行，每项任务尝试 5 次，且对 Fable 5.1 关闭了生产环境的安全干预；在 Claude 产品中，Fable 5.1 的安全防护会把部分安全相关请求转交给 Opus。这些安全任务还在无互联网访问的情况下运行，因此这里每项任务的计数与公开排行榜或发布文章中的数字不会吻合。示例解答来自单次运行，其中部分处于中间的 effort 设置。*
