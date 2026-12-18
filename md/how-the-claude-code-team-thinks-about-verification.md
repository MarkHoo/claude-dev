# Claude Code 团队如何看待验证

端到端测试、属性测试和差分测试如何让编码智能体用证据验证自己的工作，以及 Claude Code 团队如何确保验证器诚实可信。

- 作者：Addy Osmani（技术团队成员）
- 发布日期：2026-11-16
- 网址：<https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/>

---

在 Claude Code 团队中，我们的绝大多数代码（约 90%）都由 Claude 编写，并由 Claude [审查](../posts/solving-code-review-at-anthropic/)。在这样的规模下，我们如何赋予智能体用证据验证自身工作的能力，变得极其重要。

验证循环是让你把更多工作交给 Claude 的基础构件。没有它们，你实际上一次只能运行一两个 Claude，因为所有内容都得亲自检查。有了它们，你可以并行运行数十个甚至数百个 Claude。

原因在于，为智能体提供一种[验证其输出的方式](https://claude.com/blog/building-verification-loops-in-claude-code-with-skills)，能有效提升质量。在围绕结构化文件生成的内部测试中，让一个独立的评分器依据评分标准检查 Claude 的工作，相比标准提示循环，[将任务成功率最高提升了 10 个百分点](https://claude.com/blog/claude-managed-agents)，其中最困难的问题提升最大。

过去验证起来成本高昂的事情（测试、基准测试、规格说明、真实的端到端运行），如今向智能体请求即可低成本获得。和代码一样，智能体可以快速生成测试、基准测试和规格说明。一旦生成，这些测试和基准测试就会作为软件运行，因此可以频繁执行，而无需额外消耗大量 token。

你也可以利用结果提升智能体在该任务上的表现，从而形成验证闭环。例如，如果某个智能体反复未通过一项检查日志中是否包含用户数据的测试，你可以创建一个 hook，或在 CLAUDE.md 中写入一条更明确的规则，以避免今后出现类似问题。这基本能避免问题再次发生。

那么，如果验证对于高速产出高质量代码至关重要，你应该使用哪些类型的测试，又该如何在整个流水线中应用它们？本文回答了这些问题，并分享了 [Claude Code](https://claude.com/product/claude-code) 团队所使用的流程。

## 并非所有测试都同等重要：3 种值得投入的测试 {#not-all-tests-are-created-equal-3-tests-worth-investing-in}

无论选择哪种测试类型，都有一些需要避免的失败模式。

如果测试不稳定，你等于在训练智能体重新运行测试，而不是修复导致失败的代码。如果测试运行缓慢，智能体在多个批次中执行的测试就会更少，从而难以准确定位问题。开销更大的测试最好安排在提交变更之前运行。

现在，我认为最值得投入的三类测试如下。

### 端到端测试 {#e2e-tests}

如果只能专注于一种测试类型，那就选择端到端测试。这些测试描述真实的用户流程，例如将商品加入购物车、结账，以及进入确认页面。

E2E 测试之所以如此有效，是因为它们很难蒙混过关——要么整个功能可用，要么不可用。它们还有明确的完成标准，并能具体告诉你哪里出了问题。

![单元测试失败与端到端测试失败对比。左侧：checkout.test.ts 只显示“FAIL checkout.test.ts / Error: Timeout after 30s”，配文为“盲目试错：没有步骤，也没有追踪信息。”右侧：checkout.spec.ts 显示步骤追踪（Register、Add item to cart、Checkout failed、See confirmation page not reached）、shop.example/checkout 的截图，其中显示“支付表单加载失败”和处于禁用状态的“Place order”按钮，以及“失败步骤：Checkout：‘Place order’ 一直处于禁用状态，因为支付表单从未加载”，配文为“截图、追踪信息，以及对失败步骤的描述。”](../media/how-the-claude-code-team-thinks-about-verification/3c9c60f4b0696a20f33ef62b6ddcb99c322fd19c440c28de234a6c804f7912a4.png)

*单元测试可能显示 “Error: Timeout after 30 seconds”，而端到端测试则可以展示一张截图，并附上对故障的描述。*

虽然单元测试速度更快，也更少出现偶发失败，但即使通过了这些测试，功能仍可能被破坏。这是因为智能体和测试都没有把握完整的任务。

借助端到端测试，让智能体能够直接操作和观察真实运行的系统，是非常有效的。你可以使用一项技能，通过 [CDP](https://chromedevtools.github.io/devtools-protocol/)、模拟器或 API 测试框架等工具来启动、驱动并检查应用。

功能地图可以作为智能体的指南和评分标准，因为智能体通常会从用户视角列出各项功能，并描述路径、键盘快捷键、选择器和预期结果。

### 属性测试：不会被破坏的约束 {#property-tests-constraints-that-cant-break}

很多测试都是基于你预想可能出错的情况设计的。属性测试则关注人们容易忽略的边界情况，而这正是智能体经常失败的地方。

你首先写下一条你认为绝不会失败的断言，然后使用测试库（[fast-check](https://fast-check.dev/) 用于 JS/TS、[Hypothesis](https://hypothesis.readthedocs.io/en/latest/) 用于 Python、[proptest](https://proptest-rs.github.io/proptest/) 用于 Rust 等）生成数千个输入，试图推翻它。

几乎每个软件项目都有许多属性，例如：

- **往返编码**：“如果你对 X 编码，再将其解码回来，得到的仍是 X。”这同样适用于解析和序列化。
- **不变量**：必须始终为真的条件，例如“账户余额永远不能为负”。
- **幂等性**：执行某项操作（迁移、归一化、重试）两次与执行一次的效果相同。
- **等价性**：优化后的代码与简单但正确的代码产生相同结果。

属性库是一种很好的方式，可以引入那些并非由创建原始代码的智能体带着同样偏差生成的边界情况，从而检验智能体是否真正符合预期。当规格说明已经与生产环境中的实际行为发生偏离，不再能作为可靠的验证依据时，它们对重写尤其有帮助。

### 差分测试：以旧系统为准 {#differential-tests-the-old-system-is-the-oracle}

差分测试对于期望功能保持不变的[大规模迁移](https://claude.com/resources/articles/ai-code-migration)用例尤其有效。对于这类测试，你需要用相同的输入分别运行旧系统和新系统，并查看结果是否不同。如果结果不同，就说明存在一个需要修复的 bug 或破坏性变更。

差分测试的关键是使用随机生成的输入或生产流量样本。你还应对空白字符等无关因素进行归一化处理，并在新环境本应不同于旧环境时维护一份已批准变更列表。

## Claude Code 团队如何看待验证 {#how-the-claude-code-team-thinks-about-verification}

我们此前曾撰文介绍[Anthropic 的代码评审如何运作](../posts/solving-code-review-at-anthropic/)，但本文旨在更深入地探讨我们如何验证自己的工作。

### 验证意味着运行该变更 {#verification-means-running-the-change}

端到端运行应用比测试更重要。你不会在没有先在模拟器中试用的情况下发布 iOS 改动，Claude 也是如此。

Claude 可以像人类或 QA 工程师一样测试整个应用。可以让它使用 [Claude Chrome extension](https://claude.com/claude-in-chrome) 进行网页改动，使用 iOS 或 Android MCP 处理移动端，使用 computer use 处理桌面端，或者本地运行服务以完成后端工作。

若要将如何启动模拟器或运行应用的方式固化为规范，可以[创建一个名为 verify 的技能](../posts/lessons-from-building-claude-code-how-we-use-skills/)。将其放在仓库中的 .claude/skills/ 文件夹下，尽量靠近相关代码，并根据需要添加任意多个。Claude 知道在提交更改前使用 verify 技能。

那么，就要投入精力把你的 verify skill 做得快速且可靠。让 Claude 对它进行迭代并做压力测试。它是你的冒烟测试框架，所以你希望它稳如磐石。

当你为 Claude 提供一种对改动进行端到端冒烟测试的方式时，效果会好得多。你会看到它像人一样更快地进行迭代并发现真正的错误。在 Anthropic，我们几乎所有改动都是这样测试的。

### 失败的测试需要人工关注 {#failing-tests-require-human-attention}

没有人能审阅每一项变更，因此我们把失败情况作为判断哪些变更需要人工介入的一个依据。Claude 运行检查，并[尝试修复所有失败项](../posts/the-work-after-you-open-a-pr/)。如果某项检查在三轮尝试后仍然失败，Claude 就会停止并交由人工处理。

### 代码所有者编写自己的检查规则 {#code-owners-write-their-own-checks}

代码的负责人会为它编写检查规则，并不断打磨这些规则，直到它们能标出负责人会标出的问题。当某个检查需要审阅者介入时，它应说明原因，这样审阅者就不必从 diff 中自行推断。

### 可靠性检查基于差异触发 {#reliability-checks-trigger-on-the-diff}

我们维护一份包含 39 个条目的可靠性检查清单，每个条目都有一个可从 diff 中识别的触发条件、一项检查，以及其背后的事故或 PR。其中一条是“--resume 加载旧会话记录”。当会话存储或消息类型发生变化时，我们会确认新字段能否安全加载，因为较旧的会话记录不会有这个字段。

Claude 会读取 diff，并只检查触发条件命中的条目——通常是 3 到 10 项——这样任何人都不必记住过去发生过哪些故障。

### 一位审阅者，多轮审阅 {#one-reviewer-multiple-rounds}

我们不会通过堆叠更多评审者来改进评审。在主要评审者之上再增加一个成本更高的评审者，往往不如直接调优主要评审者。相反，我们会使用一个 [REVIEW.md](https://code.claude.com/docs/en/code-review-customize)，其中写明评审者在这份代码中应关注什么。

我们还认为，审查和验证轮次应当逐步递进、相互承接。我们会让每一轮都聚焦于此前轮次的上下文和过往失败案例，而不是从头重新检查所有内容。这样成本更低，也能发现更多问题。

### 变更无法修改自身的检查 {#changes-cant-modify-their-own-checks}

如果一项变更能够修改用于评判它的检查，那么这个检查就失效了。Code Review 会从基线分支或默认分支读取 REVIEW\.md 文件，[绝不会从拉取请求的改动中读取](https://code.claude.com/docs/en/code-review-customize)。Claude Code 团队会确保用于把关变更的规则位于变更无法修改的分支上。

Claude Code 团队也会将审查绑定到具体的提交。如果审查进行期间有人推送代码，那么审查结果就不再有用。针对过时提交给出的通过审查毫无意义。

团队也会先做低成本检查。如果智能体在没有本地测试前就推送代码，它本可以自己发现问题，却消耗了团队共享的评审和 CI 时间。在我们团队，Claude 会在发起拉取请求前运行测试、构建和 linter。你可以通过一个 [hook](https://code.claude.com/docs/en/hooks) 在 Claude 完成后运行测试，或设置 [/goal](https://code.claude.com/docs/en/goal) 为测试套件全部通过，来强制落实这一点。

### 以观察模式启动新的 gate {#start-a-new-gate-in-observe-mode}

在我们自己的仓库中，我们会给每个 commit 打上其验证方式的标记。这个标记甚至包含 "none"，这样我们就能查询出未经验证的 commit。

我们还创建了一个提交门禁；如果会话中没有执行 /code-review 或 /verify，它可以阻止提交。我们为其设置了 off、observe 和 enforce 三种模式。

观察模式会记录原本会被拦截的内容，以便我们检查是否存在误报，并确保不会影响任何人。

强制模式会阻止提交。任何提交都可以在其提交信息中说明未通过验证的原因。如果本次会话中提交已被阻止两次，则下一次提交将被放行，以免 Claude 卡住——Claude Code 并非完美无缺。

### 用真正重要的事项检验你的检查项 {#test-your-checks-on-what-actually-matters}

Claude Code 团队也会定期审视评审者本身。我们跟踪有多少已合并变更被回滚、有多少变更在合并前被维护者拒绝，以及一组规模匹配且未出现问题的变更。

这也可以通过正式评估来实现。在我们的[代码审查文章](../posts/solving-code-review-at-anthropic/)中，我们介绍了 Code Review 团队如何基于过往事故和回滚建立评估。针对每个示例，他们会把代码仓库还原到审查时的状态，并给出一句话的标准答案，说明 bug 是什么。只有正确描述目标 bug 的审查发现才会得分。他们使用已合并且稳定的变更作为对照，以防止过度标记。他们的调优集从用于评估系统的固定测试集中单独划分出来。

他们还分别评估了原始发现、验证后阶段和最终复核阶段的召回率。这使他们能够判断系统是否会丢掉已经发现的缺陷。任何将这些都合并为一个端到端分数的评估，都无法体现这种细微差别。

除了是否正确之外，我们关心的另一个维度是这项修改有多重要。优秀的评审者会发现大多数技术层面的正确性问题，但人们还会关心某个 bug 是必须修复、应该修复，还是只是一个小瑕疵。

Code Review 正是基于这一思路，它会将内容标记为 [Important, Nit or Pre-existing](https://code.claude.com/docs/en/code-review-pull-requests)。“pre-existing” 标签表示，如果某个问题在本次改动之前就已存在，审查者不应要求作者为此负责。

最后，Claude Code 团队将召回率调高到这样一个临界点：再继续提升就会变成对评测过拟合，而不是真正发现 bug。

### 将遗漏转化为规则 {#turn-misses-into-rules}

在 Claude Code 仓库中，我们有两种将遗漏案例转化为规则的方法。第一种是从人工代码审查意见和 PR 回滚中提取模式，以识别常见问题。这些模式必须至少出现在两个 PR 中，并且能够从 diff 中识别出来，才会被视为潜在规则。随后，三个智能体会尝试反驳它们，并由人工在 PR 中审核和批准这些候选规则。

第二种方法是对某个与已知事故相关的 PR 重新运行三个缺陷发现工具。如果其中至少两个发现了该缺陷，那么它就是一个可检测的缺陷。如果该缺陷在一个小改动中被漏掉，这说明存在一个值得在 REVIEW\.md 中固化为规则的缺口。

不稳定测试也按同样的规则处理。Claude 不能跳过它们、添加 sleep 等待，或者不断重试直到它们通过。如果找不到根因，它就会删除该测试，并记录原因。

规则也需要清理。如果你放任不管，测试套件、验证步骤和 .md 文件只会不断膨胀，所以我们会定期整理它们。

## 好测试，好结果 {#good-tests-good-results}

我们发现，让你的智能体能够通过强有力的反馈循环验证自己的工作成果，效果会大不相同。要像对待其他任何系统一样对待你的验证层：让它与被评判的改动保持隔离，不受这些改动影响，用你真正关心的 bug 来衡量它；当它漏掉问题时，把经验教训写下来，避免同类问题重复发生，并精简这些经验规则，让它们始终值得执行。

这样做之后，你的工作就从逐一查看每个 diff，转变为明确“完成”的标准并审阅证据，而正是这一点让你能够同时运行多个 Claude。