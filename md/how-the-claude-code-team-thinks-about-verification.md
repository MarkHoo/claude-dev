# Claude Code 团队如何看待验证

端到端测试、属性测试和差分测试如何让编码智能体用证据验证自己的工作，以及 Claude Code 团队如何确保验证器保持诚实可靠。

- 作者：Addy Osmani（技术团队成员）
- 发布于：2026-11-16
- URL：<https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/>

---

在 Claude Code 团队，我们绝大多数代码（约 90%）由 Claude 编写并[由 Claude 审查](https://claude.dev/blog/solving-code-review-at-anthropic/)。在这样的规模下，我们如何装备智能体、让它们用证据验证自己的工作，变得极其重要。

验证循环是让你把更多工作交给 Claude 的基石。没有它，你一次其实只能跑一两个 Claude，因为每件事都得你亲自检查。有了它，你可以并行跑几十个甚至上百个。

这是因为给智能体[一种验证其输出的方法](https://claude.com/blog/building-verification-loops-in-claude-code-with-skills)是提升质量的有效途径。在围绕结构化文件生成的内部测试中，用一个独立的评分器对照评分标准检查 Claude 的工作，相比标准的提示词循环[把任务成功率最多提升了 10 个百分点](https://claude.com/blog/claude-managed-agents)，而在最难的问题上收益最大。

曾经验证起来昂贵的东西（测试、基准、规格、真实的端到端运行），如今向智能体索取变得廉价。和代码一样，智能体能快速生成测试、基准和规格。而一旦生成，这些测试和基准就作为软件运行，因此可以随时频繁运行，不用消耗多少额外词元。

你也可以通过结果来闭合验证循环，提升智能体在该任务上的表现。例如，如果一个智能体反复通不过某个检查日志里是否有用户数据的测试，你就可以创建一个钩子，或在 CLAUDE.md 里写一条更明确的规则，避免将来再出问题。这（大体上）能防止问题重演。

那么，如果验证对于高速产出高质量代码至关重要，你该用哪些类型的测试，又该如何在整个流程中运用它们？本文回答这些问题，并分享 [Claude Code](https://claude.com/product/claude-code) 团队所用的流程。

## 并非所有测试都生而平等：三种值得投入的测试 {#not-all-tests-are-created-equal-3-tests-worth-investing-in}

无论你选哪种测试类型，都有几种失败模式要避免。

如果你的测试不稳定（flaky），你会把智能体训练成重跑测试而不是修复出错的代码。如果你的测试很慢，智能体在各批次中做的测试就会更少，从而难以定位问题。较重的测试最好在你提交改动之前部署。

现在，来看看我认为最值得投入的三种测试。

### 端到端测试 {#e2e-tests}

如果只能专注一种测试类型，选端到端。这类测试描述真实的用户流程，比如把商品加入购物车、结账、进入确认页面。

端到端测试如此有效，是因为它们难以糊弄——要么整个功能能用，要么不能用。它们还有明确的完成标准，能具体告诉你哪里坏了。

![单元测试失败与端到端测试失败的对比。左：checkout.test.ts 只显示“FAIL checkout.test.ts / Error: Timeout after 30s”，配文“盲目射击。没有步骤，没有踪迹。”右：checkout.spec.ts 显示一条步骤轨迹（注册、加商品到购物车、结账失败、未到达确认页）、一张 shop.example/checkout 的截图（显示“支付表单加载失败”和一个禁用的“下单”按钮），以及“哪一步失败了：结账——因为支付表单从未加载，‘下单’一直处于禁用状态”，配文“截图、轨迹，以及对失败步骤的描述。”](https://claude.dev/media/3c9c60f4b0696a20f33ef62b6ddcb99c322fd19c440c28de234a6c804f7912a4.png)

*单元测试可能只显示“Error: Timeout after 30 seconds”，而端到端测试能给出一张截图，并描述哪里出了问题。*

虽然单元测试更快、更不容易不稳定，但有可能通过单元测试却仍然破坏了功能。这是因为智能体和测试都不理解完整的任务。

有了端到端测试，让智能体对真实运行中的系统有“手和眼”是很有效的。你可以用一个技能，借助 [CDP](https://chromedevtools.github.io/devtools-protocol/)、模拟器或 API 框架等工具来启动、驱动和检查应用。

功能地图可以作为智能体的指引和评分标准，因为它们通常从用户视角列出功能，并描述路径、键盘快捷键、选择器和预期结果。

### 属性测试：不可打破的约束 {#property-tests-constraints-that-cant-break}

很多测试基于你认为可能出错的地方。属性测试关注的是人们容易遗漏的边界情况，而这正是智能体经常失败的地方。

你先写一条你认为不会失败的断言，然后用测试库（JS/TS 用 [fast-check](https://fast-check.dev/)，Python 用 [Hypothesis](https://hypothesis.readthedocs.io/en/latest/)，Rust 用 [proptest](https://proptest-rs.github.io/proptest/) 生成成千上万的输入，试图证明你错了。

几乎每个软件项目里都有很多属性，例如：

- **往返编码**：“如果你把 X 编码，再解码回来，得到的是 X。”这对解析和序列化同样适用。
- **不变量**：必须始终为真的东西，比如“账户余额永远不能为负”。
- **幂等性**：做某个动作（迁移、归一化、重试）两次，效果与做一次相同。
- **等价性**：优化后的代码与朴素但正确的代码产生相同结果。

属性库是让智能体保持诚实的好办法，因为它用的边界情况，和写出原始代码的智能体并非出于同样的偏见。当规格已经偏离生产行为、不再是可靠的验证来源时，它们对重写尤其有帮助。

### 差分测试：旧系统就是判据 {#differential-tests-the-old-system-is-the-oracle}

差分测试对[大规模迁移](https://claude.com/resources/articles/ai-code-migration)场景特别有效，因为这类场景期望功能保持不变。做这类测试时，你用相同的输入同时运行旧系统和新系统，看结果是否不同。如果不同，就存在一个 bug 或破坏性改动需要修复。

差分测试的关键是使用随机生成的输入，或生产流量的样本。你还要把空白字符之类无关因素归一化，并为新环境理应与旧环境不同的情况保留一份已批准的变更清单。

## Claude Code 团队如何看待验证 {#how-the-claude-code-team-thinks-about-verification}

我们此前写过[代码评审在 Anthropic 是如何运作的](https://claude.dev/blog/solving-code-review-at-anthropic/)，但本文旨在更深入地讲我们如何验证自己的工作。

### 验证意味着把改动跑起来 {#verification-means-running-the-change}

把应用端到端跑起来，比测试更重要。你不会不在模拟器里试一下就发布一个 iOS 改动，对 Claude 也一样。

Claude 能像人或 QA 工程师那样测试整个应用。对网页改动，让它使用 [Claude Chrome 扩展](https://claude.com/claude-in-chrome)；对移动端，用 iOS 或 Android MCP；对桌面端，用 computer use；对后端工作，让它在本地运行服务。

要把如何启动模拟器或运行应用固化下来，[创建一个叫 verify 的技能](https://claude.dev/blog/lessons-from-building-claude-code-how-we-use-skills/)。把它放在仓库的 .claude/skills/ 文件夹里，尽可能靠近相关代码，需要多少个就建多少个。Claude 知道在提交改动前要使用 verify 技能。

然后投入让 verify 技能又快又可靠。让 Claude 迭代它、对它做压力测试。它是你的冒烟测试框架，所以你希望它坚如磐石。

当你给 Claude 一个端到端冒烟测试自己改动的方法，你会得到好得多的结果。你会看到它像人一样迭代、更快地抓住真正的错误。Anthropic 几乎所有改动都是这样测试的。

### 失败的测试需要人来关注 {#failing-tests-require-human-attention}

没人能读完每一处改动，所以我们把失败作为判断什么需要人的一种方式。Claude 运行检查，并[尝试修复任何失败](https://claude.dev/blog/the-work-after-you-open-a-pr/)。如果某项检查在三轮之后仍然失败，Claude 就停下来，请人介入。

### 代码负责人写自己的检查 {#code-owners-write-their-own-checks}

拥有代码的人为它编写检查，并不断打磨，直到它们能标记出负责人自己会标记的东西。当一项检查拉来一位评审者时，它应当说明原因，这样对方就不必从 diff 里自己推断。

### 可靠性检查由 diff 触发 {#reliability-checks-trigger-on-the-diff}

我们维护一份包含 39 项的可靠性清单，每一项都有一个可从 diff 中读取的触发器、一项检查，以及背后的事故或 PR。其中一项是“--resume 加载旧会话记录”。当会话存储或消息类型发生变化时，我们会问一个新字段能否安全加载，因为较早的会话记录里没有它。

Claude 读取 diff，只检查触发器匹配的项——通常是 3 到 10 项——所以没人需要记住过去的事故。

### 一位评审者，多轮评审 {#one-reviewer-multiple-rounds}

我们并不试图通过叠加更多评审者来改进评审。在主要评审者之上再加一个更昂贵的评审者，往往不如调优主要评审者。相反，我们有一份 [REVIEW.md](https://code.claude.com/docs/en/code-review-customize)，说明评审者针对这份代码应当关注什么。

我们还认为评审和验证的各轮次应当建立在彼此之上。我们把每一轮都指向早前轮次的上下文和过去的失败，而不是从头重新检查一切。这样更便宜，而且能发现更多问题。

### 改动不能修改自己的检查 {#changes-cant-modify-their-own-checks}

如果一项改动能修改评判它的检查，那项检查就被破坏了。Code Review 从基线分支或默认分支读取 REVIEW\.md 文件，[绝不从拉取请求的改动中读取](https://code.claude.com/docs/en/code-review-customize)。Claude Code 团队确保那些为改动设置门槛的规则，位于改动无法修改的分支上。

Claude Code 团队还把评审保留给特定的提交。如果有人在评审进行期间推送，那么评审结果就不再有用。对一个过时提交的成功评审毫无意义。

团队还先运行廉价的检查。如果智能体在本地测试之前就推送，它本可以自己抓住 bug，却消耗了共享的评审和 CI 时间。在我们团队，Claude 在打开拉取请求之前先运行测试、构建和 linter。你可以用一个在 Claude 完成时运行测试的[钩子](https://code.claude.com/docs/en/hooks)，或一个测试套件通过的 [/goal](https://code.claude.com/docs/en/goal) 来强制这一点。

### 以观察模式启动新的门槛 {#start-a-new-gate-in-observe-mode}

在我们自己的仓库里，我们给每个提交打上它是如何被验证的标记。标记甚至包括“none”，这样我们就能查询哪些改动没有经过验证。

我们还创建了一个提交门槛：如果某次会话里没有包含 /code-review 或 /verify，它就能阻断该提交。我们把它设为三档：off（关闭）、observe（观察）和 enforce（强制）。

观察模式会记录本该被阻断的东西，这样我们就能审查任何误报，确保没有人受影响。

强制模式会阻断提交。任何提交都可以在提交信息里附上说明，解释它为何未经验证。如果一次会话中某个提交已被阻断两次，下一个就会被放行，以免 Claude 卡住——Claude Code 并不完美。

### 用真正重要的东西来测试你的检查 {#test-your-checks-on-what-actually-matters}

Claude Code 团队还定期审查那些评审者。我们追踪有多少已合并的改动被回退、有多少改动在合并前被维护者拒绝，以及一组规模匹配的、始终干净的改动。

这也可以通过一次正式的评测来做。在[我们的代码评审文章](https://claude.dev/blog/solving-code-review-at-anthropic/)里，我们描述了 Code Review 团队如何搭建一套基于过往事故和回退的评测。对每个样例，他们把仓库重建到评审当时的状态，并给出一句话说明 bug 是什么作为标准答案。只有正确描述了该 bug 的发现才算得分。他们用已合并且稳定的改动作为对照，防止过度标记。他们的调优集与用于评估系统的固定测试集是分开的。

他们还分别评测了原始发现、验证后、最终评审三个阶段的召回率。这让他们看出系统是否丢掉了它本已发现的 bug。任何把这三阶段当成单一端到端分数的评测，都抓不到这种细微差别。

除了有效性，我们关心的另一个维度是这项改动有多重要。一个好的评审者能抓住大多数技术上正确的东西，但人们关心的是某个 bug 属于必须修、应该修、还是无伤大雅。

Code Review 正是这样做的，它会把事情标记为[重要、吹毛求疵或既有问题](https://code.claude.com/docs/en/code-review-pull-requests)。“既有问题”这个标记意味着评审者不该让作者为一个本来就存在的 bug 负责。

最后，Claude Code 团队把召回率一路调到这样一个点：再往上改进就是在对评测过拟合，而不是在真正抓 bug 了。

### 把漏检变成规则 {#turn-misses-into-rules}

在 Claude Code 仓库里，我们有两种把漏检案例变成规则的方法。第一种是从人工代码评审意见和 PR 回退中提取模式，识别常见问题。这些必须在至少两个 PR 中出现、且能从 diff 中识别出来，才会被当作潜在规则。三个智能体会尝试反驳它们，然后由人在一个 PR 中评审批准。

第二种方法是对一个与已知事故关联的 PR 重放三个 bug 发现器。如果其中至少两个发现了 bug，它就是一个可检测的 bug。如果这个 bug 在一个小 diff 上被漏掉了，那这就是一个值得在 REVIEW\.md 里变成规则的缺口。

不稳定的测试受到同样处理。Claude 不能跳过它们、加 sleep 或重试直到通过。如果它找不到根本原因，它就删除测试并写下原因。

规则也需要清理。测试套件、验证步骤和 .md 文件只有在你放任它们时才会增长，所以我们定期整理它们。

## 好的测试，好的结果 {#good-tests-good-results}

我们发现，给智能体一种用强反馈循环验证自己工作的方法，会带来决定性的差别。把你的验证层当成任何其他系统来对待。让它远离它所评判的改动，用真正对你重要的 bug 给它打分，当它漏掉什么时把教训写下来以免重蹈覆辙，并定期清理这些教训，让它们始终值得运行。

做到这些，你的工作就从阅读每一份 diff，转变为定义“完成”是什么样子、并审查证据——正是这一点，让你能同时运行很多个 Claude。
