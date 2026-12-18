# 使用 Claude Code 完成交付的实用指南

打开拉取请求后，使用 /ship 将后续工作交给 Claude Code。下面介绍如何微调你的偏好设置，保持顺畅的工作节奏。

- Author: Addy Osmani（技术团队成员）
- Published: 2026-11-24
- URL: <https://claude.dev/blog/the-work-after-you-open-a-pr/>

---

发起拉取请求后，通常还有一系列后续工作要完成：

- CI 失败
- 代码审查返回了六条意见
- 合并到 main 时产生冲突

这些都是些琐碎的小任务，但每一项都会打断你的专注工作。

在 Claude Code 团队中，智能体通常会承担这类后续工作。例如，它可以接手处理审阅者发现的问题，这样等作者回来时，PR 已经更新过一轮了。

根据我的经验，这是一种更高效、也更令人愉悦的编码方式。它减少了上下文切换，让我保持在心流状态。

我们已经在[这里](../posts/solving-code-review-at-anthropic/)讨论过 Claude Code 团队用于代码审查的流程，也在[这里](../posts/how-the-claude-code-team-thinks-about-verification/)讨论过其背后的验证流程。**本文关注的是如何借助我们最近随 [Claude Ship launch](https://claude.com/resources/articles/introducing-claude-ship) 新增的一些功能，让你自己的仓库也能做到这一点。**

它面向的是开发者或技术负责人：其团队在 GitHub 上协作，但他们没有管理员权限。你现在就可以自行开始，只需运行几条命令，并把学到的内容保存到仓库中的文件里，供团队审阅。只有当你的团队希望让智能体在团队的 PR 上自动执行此操作时，管理员才需要介入。

你仍然是流程的架构师，因此你要确定要构建什么、如何构建，以及合并的门槛。

## PR 后的流程 {#the-post-pr-process}

在你提交 PR 之后，你需要发现问题、解决问题，并最终决定该变更是否可以合并。

Claude Ship 由三个负责这项工作的智能体组成：Code Review、PR Steward (beta) 和 Claude Approvals (beta)。Code Review 已正式可用，另外两个处于 beta 阶段。`/ship` 是你在 Claude Code 中自行运行的一条命令，用于在自己的拉取请求上试用 Claude Ship。它随最新版 Claude Code 一起提供，即使管理员尚未启用任何智能体，它也能运行。如今，你可以将前两个步骤部分自动化。最后一步则是在分支保护规则以及（如果团队采用了的话）策略文件中设定的一项决策。下面结合 Claude Ship 包含的三个智能体来拆解说明：

| 你希望 Claude | 运行 | 运行位置 |
| --- | --- | --- |
| 抢在其他人之前发现 bug | `/code-review` | 你的会话 |
| 创建 PR、审查它，并持续处理返回的反馈 | `/ship` | 你的会话 |
| 跟进你已创建的 PR | `/steward` | 你的会话 |
| 自动对团队的 PR 执行此操作 | Claude Ship | 默认运行在 Anthropic 云端，由你的团队配置 |

## 关于你自己的 PR {#on-your-own-prs}

### 立即开始使用 `/code-review` {#getting-started-today-with-code-review}

如果你从这篇文章里只做一件事，那就是在推送前检查你的分支。你在这里发现的问题，不太可能再以评审意见或检查失败的形式出现，打断你进行下一个任务。在 Claude Code 提示符处，输入以下命令：

```text
/code-review
```

它会检查你分支上的提交以及你未提交的更改中是否存在正确性缺陷。需要留意的一些变体：

```text
/code-review high 1234       # review PR 1234 at high effort
/code-review --fix           # apply the findings to your working tree
/code-review --comment 1234  # post the findings on the PR
/code-review ultra           # run a deeper review in the cloud
```

力度从 low 到 max。设为 low 时，你只会看到审查最有把握的发现项。调高后，你会看到更多结果，包括一些审查把握较低的内容。Claude 会记住你上次使用的级别，因此如果风险发生变化，请重新设置。

几点注意事项：

- 使用 ultra 设置时要格外小心：它在云端运行、需要登录 claude.ai，并且可能会另行计费，而不计入你的套餐。尝试之前请阅读 [ultrareview 文档](https://code.claude.com/docs/en/ultrareview)。
- `--fix` 在后台审查期间所做的修改可能不会被 `/rewind` 检测到。如果你希望之后容易恢复，请先 commit。
- 本地 `/code-review` 会读取你的 `CLAUDE.md` 文件，但不会读取 `REVIEW.md`。这一点在后面很关键。

首先要做的是运行 `/code-review` 几次，了解它能发现哪些问题，以及哪些情况下会出错。你稍后会用到这些信息。

### 为你的下一个 PR 运行 `/ship` {#run-ship-for-your-next-pr}

准备好后，输入：

```text
/ship
```

如果你的分支还没有 PR，`/ship` 将：

1. 提交你尚未提交的更改。它的行为就像你运行了 `git add -A`，因此会遵循你的 `.gitignore`。如有必要，它会创建一个分支，并使用你的会话来撰写提交信息。提交前你会收到通知，可以按 Esc 中止。
2. 以你的身份推送并创建 PR。
3. 使用 `/code-review` 执行代码审查，除非该提交已由 Code Review 审查过。如果代码审查报告了任何问题，它会修复其认为对你有效的那些问题。
4. 持续关注该 PR，最多七天。它会处理失败的检查、冲突和审查意见；如果 PR 被合并或关闭，它会退出。

第一步中，`/ship` 会像你运行了 `git add -A` 一样提交你尚未提交的更改，这一点有时会让人措手不及，因此请务必在运行 `/ship` 之前先运行 `git status`。

该命令不会提交涉及名称看起来像密钥的文件，或设置规则的文件（例如 `CLAUDE.md`、`REVIEW.md`，或 `.claude/` 或 `.github/` 目录中的任何文件）的更改。你需要事先手动完成这些提交。

此外，如果你在公开仓库中工作，该命令不会替你提交任何更改。你需要先手动提交所有未提交的更改，然后才能继续；如果 PR 已经存在，它将不会包含你的未提交更改。

**可选：指定工作量级别、PR 或机器人**

```text
/ship high            # run at high effort
/ship 41              # work on pull request #41
/ship +my-lint-bot    # also read comments from my-lint-bot
/ship stop            # end the watch
```

该命令默认情况下会读取你、具有写入权限的人员以及 Claude GitHub App 发表的评论。你可以通过 `+name` 的形式指定其他机器人。如果该机器人发表评论，该评论将被视为一条断言，用于对照代码进行检查。

#### 让 Claude 关注该 PR {#letting-claude-watch-the-pr}

Claude 会以你的身份、在你的机器上监视 PR，并使用你的配额。合上笔记本电脑会使其停止运行，因此请保持会话开启，并让机器保持唤醒状态。你还需要登录 GitHub CLI（先运行 `gh auth login`），并且它只会监视由你发起的 PR。

除 [auto mode](https://code.claude.com/docs/en/permission-modes) 外的任何模式下，[监视功能](https://code.claude.com/docs/en/ship-command#what-claude-does-during-a-watch) 都会在每次出现提示时暂停，并需要你作出响应。它不会在 bypass-permissions mode 下进行监视。请注意，在 Windows 上，`/ship` 会打开 PR 和评审内容，但监视功能不会启动。

确保 watch 有自己独立的检出副本。你需要保持该分支处于检出状态。如果你打算直接开始下一个任务，请确保为其中一个任务使用单独的 worktree。

如果 watch 无法启动，Claude 会解释原因，但仍会审查 PR。例如，如果你在仓库的 `.claude/settings.json` 中为 Bash 设置了 `PreToolUse` 或 `PermissionRequest` hook，就无法运行 watch。

此外，watch 会在你离开时消耗模型轮次，因此会计入你的套餐用量或 API 账单。首次使用时，建议守在机器旁，确认用量在预期范围内。

#### 只在你信任的仓库上运行 watch {#only-run-the-watch-on-repos-you-trust}

必要时，watch 会将基础分支合并到你的分支中，然后运行测试等命令。换句话说，任何能够将变更合入基础分支的人，都有能力在 watch 期间在你的机器上执行命令。**只应在你能信任所有可将变更合入基础分支的人的仓库中本地运行 watch。**

Claude 被告知绝不可合并该 PR，Claude Code 还会限制其在无人值守的一轮执行期间可以运行的 gh 和 git 命令，从而阻止直接合并或强制推送。watch 自身的提交也未包含用于设定规则的文件：`.github/`、`CODEOWNERS`、`CLAUDE.md`、`.claude/`、git hooks 等。

不过，这并不能防范所有攻击向量。例如，测试脚本也会在你的凭据下运行；如果你在某一回合中输入消息，就会使该回合的约束被解除。此外，如果启用了 auto-merge，来自 watch 的修复最终可能让 GitHub 完成合并。

此外，Claude 在 watch 期间进行的提交和推送不受仓库中 git hooks 的影响，因此请确保将任何必需的检查添加到 CI 和分支规则中。

如需查看该 watch 功能的完整条款，请在首次使用它之前在产品中运行 `/ship terms`。

### 针对现有 PR 的 `/steward` {#steward-for-existing-prs}

许多 PR 并不需要再有人审一遍，而是需要有人推动它们直至合并。如果你有这样的 PR，请检出对应分支并运行：

```text
/steward 41
```

它只会运行 `/ship` 的 watch 组件。它会持续关注你发起的 PR，并执行修复失败的检查、解决冲突、处理评论等操作，而不会先对其进行审查。

如果未指定 PR 编号，它将跟踪当前分支对应的 PR。它会使用相同的 `+name` 机器人，之前的注意事项同样适用。

不过，如果某个 PR 已标记为 Steward，则不会运行本地 watch。如果无法运行 watch，`/steward` 将不会执行任何操作。

如果要停止监视，可以使用 `/steward stop` 或 `/ship stop`。由于一个会话一次只能运行一个监视任务，启动新的监视任务会终止前一个。

不要将 `/steward` 与 PR Steward 混淆；后者是一个团队服务，在由管理员启用后会以 `claude[bot]` 运行。`/steward` 命令则以你的身份在你的会话中运行。

检查项飘红的 PR 是不错的起点。陷入冲突循环的 PR 也是不错的候选。相反，正处于设计争论中的 PR 则不适合，因为那场争论需要由你来解决。

### Claude 将更大的调用升级给你 {#claude-escalates-bigger-calls-to-you}

作为 watch 流程的一部分，Claude 会被要求做一些小改动，并将较大的改动升级处理。例如：

- 重新设计某项内容的请求，例如新的 API 或更大的范围
- 它未能解决的安全问题

它还会针对特定问题最多推送 3 次，然后报告尝试过的解决方案。

这大致等同于我们在[验证博文](../posts/how-the-claude-code-team-thinks-about-verification/)中的说法：如果我们持续运行同一项检查，而三轮之后它仍然失败，那么这种方法可能就是错误的。

此时，问题会被上报给代码作者处理。

## 在你的仓库中 {#in-your-repo}

随着你完成几个 PR、积累了一些经验，你就会开始注意到一些规律。例如：

- 同一位审查者提出的相同意见
- 一条需要 Claude 自行弄清楚的设置说明
- 一项偶发失败的检查

你可以先把这些内容记录下来，供团队使用，写入以下几个文件之一，具体取决于哪个工具需要读取它：

| 反复出现的内容 | 放在哪里 | 读取方 |
| ------------------------------------ | --------------------------------- | ------------------------------------------------------------- |
| 代码应遵循的约定 | `CLAUDE.md` | Claude Code、本地 `/code-review`、Code Review 和 PR Steward |
| 关于 PR 如何评审的规则 | `REVIEW.md` | Code Review 和 PR Steward，而不是本地 `/code-review` |
| 如何启动和运行应用 | `.claude/skills/verify/SKILL.md` | Claude Code（验证变更时） |
| 此处的 PR 应如何处理 | `.claude/skills/steward/SKILL.md` | `/ship`、`/steward` 和 PR Steward |

### 反复出现的评审意见会成为审查规则 {#repeat-comments-become-review-rules}

假设有同事两次要求你确保新查询包含租户检查。如果你使用本地评审，可以把这一点记录在 `CLAUDE.md` 中，因为 `/ship` 使用 `/code-review` 进行评审。如果你的仓库启用了 Code Review，可以在根目录的 `REVIEW.md` 中编写仅用于评审的规则：

```markdown
# Review instructions

## What Important means here {#what-important-means-here}
Wrong results, leaked data or anything that blocks a rollback.
Style and naming are Nit at most.

## Always check {#always-check}
- Database queries are scoped to the caller's tenant.
- New API routes have an integration test.

## Keep it quiet {#keep-it-quiet}
- Report at most five Nits.
- Skip generated files and lockfiles.
- Behavior claims need a file and line.
```

Code Review 不会读取所审查 PR 中的 `REVIEW.md` 文件。当默认分支受保护时，它也只会遵循某些指令，例如排除路径和限制 nit 数量。

并非每条评论都应该被提升为规则。在我们团队，有一条原则：某种模式至少要在 2 个 PR 中重复出现，才会被考虑制定为规则。随后由人工批准添加该规则的 PR。这是一个值得采用的门槛。你也应该根据需要删除规则。

### 重复配置转为验证技能 {#repeat-setup-becomes-verify-skills}

如果你发现自己总是要告诉 Claude 如何启动应用并导航到特定页面，那就应该把它写下来。创建 `.claude/skills/verify/SKILL.md`。它可以放在根目录中，也可以放在代码目录中。

```markdown
---
name: verify
description: Run the web app and exercise a change end to end. Use before committing.
---

1. Start the stack with npm run dev:stack.
2. Wait for /healthz on port 3000 to return 200.
3. Sign in with the seeded test account.
4. Exercise the changed flow in the browser and take a screenshot.
5. Report the steps you ran and what you saw. Don't report success without them.
```

请务必根据需要修改这些命令。

让 Claude 多运行几次，并修复任何不稳定的行为。人们会忽略自己不信任的验证。

### 重复的 PR 维护工作演变为 steward 规则 {#repeat-pr-maintenance-becomes-steward-rules}

这一点很容易被忽略。本地监视器会从你的工作目录读取 `.claude/skills/steward/SKILL.md` 文件。

PR Steward 在 Anthropic 的云端运行，会从默认分支读取它。

```markdown
---
name: steward
description: House rules for looking after PRs in this repository
user-invocable: false
disable-model-invocation: true
---

- Regenerate the lockfile with npm install; don't edit it by hand.
- `e2e-nightly` is flaky. Re-run it once before looking for a cause.
- Run npm test and npm run lint before pushing a fix.
- Leave comments about API design to the author.
```

在上面的示例中，这两个设置使它不出现在 / 菜单中，也不会出现在 Claude 自行挑选的技能中。

steward 文件无法更改 watch 的限制。不过，任何能够向仓库合并代码的人都可以编辑该文件，因此应像审查任何 CI 变更一样仔细审查对它的更改。

如果你的团队之后启用了 PR Steward，一旦这些准则进入默认分支，它们就会在 Anthropic 云端生效。

## 在团队的 PR 中 {#across-your-teams-prs}

### 标准化 PR 后流程 {#standardizing-the-post-pr-process}

在你自己的几个 PR 上运行 `/ship` 之后，你就能很好地了解 Claude Ship 在你们团队的 PR 中能发挥什么作用。本文余下部分就是为与管理员的讨论而写：该提出哪些需求，以及如何安全地推广落地。

要[开始使用](https://code.claude.com/docs/en/claude-ship#who-can-use-claude-ship)，你需要向管理员申请一个代码仓库、几名志愿者和少量时间，以便在自己的拉取请求上测试 Claude Ship。

1. **提前就预算限制达成一致。**
2. **保护仓库的默认分支。** 仓库管理员可以设置此要求，确保任何更新都必须通过 PR 进行，并且最新推送必须获得批准，同时 Claude GitHub App 不在绕过列表中。
3. **为该仓库启用 Code Review。** Owner（Claude 组织中的管理员角色）可以启用 Code Review。
4. **在 Manual mode 下启用 PR Steward。** 同一位 Owner 可以启用 PR Steward，使其在具有写入权限的用户评论 `@claude steward` 时启动，或者在作者选择让它自动启动时启动。评论 `@claude stop` 可停止 Steward。
5. **创建 observe mode 审批策略。** 该文件的处理方式与其他文件一样；你可以在自己的 PR 中创建它，但由于合并该文件会为该仓库启用 Approvals，请先征得 Owner 同意。

PR Steward 的设计目的并不是批准或合并拉取请求，因此请务必使用分支保护，在合并前要求所需的审批。

PR Steward 会读取审阅者的评论，并根据这些评论执行一些操作。与任何文本解析代理一样，它可能会被人们所说的话误导。请确保仅在拥有受信任协作者的仓库中使用它，并审查 PR Steward 针对不受信任用户的评论所做的更改。

### 配置你的第一个审批策略 {#configure-your-first-approval-policy}

对于审批策略，Claude Approvals 会从默认分支上的 `.claude/approvals.yml` 文件读取。一个简单的初始策略可以是：

```yaml
# .claude/approvals.yml
version: 1
mode: observe
rules:
  - purpose: "A change takes two people."
    paths: ["**"]
    verdict: { claude: comments, seats: 2 }
    advisory: [claude/code_review]
  - purpose: "A change to the review rules takes two people."
    paths: ["**/.claude/**", "**/REVIEW.md", "**/CLAUDE.md", "**/CODEOWNERS", ".github/**"]
    nested: inherit
    verdict: { claude: comments, seats: 2 }
```

`seats` 是必须参与审批的人数，作者可以占据其中一个席位。

有一点需要注意。watch 合并基础分支后，最新提交将是一个合并提交，而该提交没有对应的作者，因此 PR 作者应评论 `@claude approve`。

当规则的判定结果为 `claude: comments` 时，Claude 不会批准。如果有多条规则匹配，则以最严格的规则为准。在 observe 模式下，检查只会告诉你它本会作出什么决定；Claude 不会批准任何操作。

不要删掉 advisory 这一行。一旦策略文件进入默认分支，Code Review 只会在匹配到明确指定它的规则的 PR 上自动启动。没有那一行，你的自动审查就会停止。advisory 审查不会改变判定结果，并且会按你已有的设置运行。策略中只要点名 Code Review，就可能启动计费审查，即使在 Code Review 已关闭的情况下也是如此。

如果你想查看 Claude 审核通过会在哪些情况下降低某条路径所需的门槛，可以将 advisory 行换成 override，并相应更新规则的目的，例如：“当 Claude 审核通过时，一个即可，并由 Claude 批准。”

```yaml
    override:
      - { if: "claude/code_review = pass", verdict: { claude: approves, seats: 1 } }
```

该覆盖规则也把 Code Review 纳入其中，因此这些拉取请求仍会获得自动审查。当审查通过时，覆盖规则会将该规则的决定替换为一个席位加上 Claude 的批准。作者可以填补那个席位，因此检查现在可以报告 Claude 本会批准。但拉取请求中的文本可能会影响 Claude 的审查；一旦发生这种情况，该覆盖规则就会降低该拉取请求需要满足的要求。

如果有一些路径必须始终需要人工参与，请将它们放入一条不带覆盖项的规则中（下一节，第 1 步）。在合并之前，请告知预算负责人。**以这种方式使用 Claude 审查的策略会开始对 Code Reviews 计费，即使处于 observe 模式也是如此。** 无论你的 Code Review 设置如何，它都可能在每次 push 时计费。

你还可以构建自己的分类器，用于回答“这个 PR 是否与迁移相关？”这类问题。[自定义分类器](https://code.claude.com/docs/en/approvals-classifiers#add-a-custom-classifier) 位于默认分支上的 `.claude/classifiers/<name>/def.yml` 中，并且每次运行都会计费，即使是在 observe 模式下也是如此。一开始可重点关注路径和 Code Review 结果。

### 监控并向强制执行过渡 {#monitoring-and-transitioning-to-enforcement}

我们的团队对[我们自己的内部提交门禁](../posts/our-prs-doubled-every-45-days/)采用与观察模式相同的流程。它会记录在观察模式下原本会做出的决策，以便我们在将这些决策设为强制项之前分析误报。你会在 Claude Approvals 检查和相关评论中看到这些决策。

请记住，只有真正监控观察模式，才能从中获得价值。启用一两周后，重新查看已合并的 PR，看看这些决策与审阅者的行为是否一致、有哪些差异。

添加覆盖设置后，前两行即适用。

| 策略规定 | 审阅者的表现 | 处理方式 |
| ---------------- | ------------------------------- | --------------------------------------------------------------------------------------- |
| 会批准 | 直接批准，没有补充意见 | 保留该规则 |
| 会批准 | 要求修改 | 增加一条需要人工参与的路径规则，或者如果审阅本应发现该问题，则修复 `REVIEW.md` |
| 需要两人审批 | 每次都一眼就批准 | 在看到足够多示例后，考虑缩小该规则的范围 |
| 需要两人审批 | 提出了实质性问题 | 保留该规则 |

逐一查看几个示例 PR。你会如何判定？依据的是哪条规则？你会做哪些修改？重点关注第二行，并在放宽任何规则之前先修复其中的问题。

在强制执行之前有一点需要知道：Claude 的批准在 GitHub 上算作真实批准。如果某个规则集只需要一次批准，那么 Claude 的批准本身可能就足够了。因此，请结合阅读你的策略和分支规则。

如果你使用自动合并，并且制定的策略只有作者本人才能满足（比如上面的覆盖操作），那么就会出现 PR 在无人采取任何操作的情况下被合并的情况。针对每条路径，明确决定这种做法是否可以接受，并将其记录下来。

然后按以下顺序进行加固：

1. 对始终需要二次审阅的路径，使用一条不带 if 或 override 的规则。任何分类器结果都不能覆盖它，而 `nested: inherit` 会将它带入具有自身策略的子目录。

   ```yaml
     - purpose: "Auth, billing and CI take a person who isn't an author."
       paths: ["src/auth/**", "src/billing/**", ".github/**"]
       nested: inherit
       verdict:
         claude: comments
         seats: [{ count: 1, from: [humans, "!pr/authors"] }]
   ```

2. 删除 `mode: observe` 并合并。现在，在任何规则规定 Claude 应批准的情形下，Claude 都可以批准。

3. 大约五分钟后，在未关闭的 PR 上发布评论 `@claude approvals rerun`，以便清理所有过期结果。重新运行可能再次产生分类器费用。

4. 请仓库管理员将 Claude Approvals 检查设为必需，并选择 Claude 应用作为其来源。在此之前，无论该检查结果如何，你的 PR 都可能被合并。

Claude Ship 和本地命令会使用 AI，可能会漏掉缺陷、安全问题及其他问题，因此请保留所有现有的测试、扫描工具和审查人员。

## 本周值得尝试的事项 {#things-to-try-this-week}

我想明确说明，对 Claude Code 团队而言，调用智能体的人要对变更负责，就像这些变更是他们亲自输入的一样。

你的团队仍应负责 PR 的范围、设计、依据以及何时可以合并的规则。基于这些原则，你可以从以下方面入手：

1. **今天：** 在当前分支上运行 `/code-review`。记下它出错和遗漏的地方。
2. **下一个 PR：** 在一个你信任所有有合并权限者的仓库中，尝试 `/ship`，并持续观察。在另一个终端和 git checkout 中，对现有 PR 尝试 `/steward`。
3. **周五前：** 将你重复次数最多的规则写入你的 `CLAUDE.md`、`REVIEW.md` 或某个 skill，创建一个小 PR。自己完成提交，因为 `/ship` 不会提交规则文件。与团队分享该 PR 和示例 observe-mode 策略。

如果你这样做了，我很想知道哪个规则文件影响最大，以及哪些任务你选择继续亲自处理。