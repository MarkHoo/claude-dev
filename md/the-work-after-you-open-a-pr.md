# 开 PR 之后的工作

Claude 如何盯着你的 pull request、修掉失败的检查、处理评审意见，并把更大的决定交回给你。

- 作者：Addy Osmani（技术团队成员）
- 发布于：2026-11-24
- URL：<https://claude.dev/blog/the-work-after-you-open-a-pr/>

---

你开完 pull request 之后，通常还有一堆后续工作要做：

- CI 失败
- 评审回来带着六条意见
- 主分支合并造成冲突

它们都是很小的小任务，但每一件都会把你从专注的工作里拽出来。

在 Claude Code 团队里，这些后续工作通常由智能体来做。比如，它可以接手评审者发现的问题，于是作者回来时，PR 已经更新过一轮了。

以我的经验，这是一种更高产、也更愉快的编码方式。它把上下文切换降到最低，让我保持在心流状态。

我们在[这里](https://claude.dev/blog/solving-code-review-at-anthropic/)讲过 Claude Code 团队的代码审查流程，在[这里](https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/)讲过它下面的验证流程。**本文讲如何用我们随 [Claude Ship 发布](https://claude.com/resources/articles/introducing-claude-ship)新增的一些功能，把你自己的仓库配置成也能这么做。**

本文面向的是团队在 GitHub 上工作、且没有管理员权限的开发者或技术负责人。你现在就可以自己跑几条命令起步，把学到的东西存进仓库里的文件，供团队评审。只有当你们想让智能体自动处理团队的 PR 时，才需要管理员介入。

你仍然是流程的建筑师：你要定义构建什么、怎么构建，以及合入的门槛是什么。

## PR 之后流程 {#the-post-pr-process}

开完 PR 之后，你要找出问题、处理问题，并对这个变更是否可以合入做最终决定。

Claude Ship 是三个做这些工作的智能体：Code Review、PR Steward（beta）和 Claude Approvals（beta）。Code Review 已经全面可用，另外两个还在 beta。`/ship` 是你在 Claude Code 里自己运行的命令，用来在自己的 pull request 上试 Claude Ship。它随最新版 Claude Code 一起提供，即使在管理员还没有开启任何智能体时也能用。今天你就可以把前两步部分自动化。最后一步是你在分支保护里设定的决定，以及（如果团队采用了）你的策略文件。用 Claude Ship 的三个智能体来拆，是这样的：

| 你希望 Claude 做的事 | 运行 | 运行在哪里 |
| -------------------- | ---- | ---------- |
| 在任何人查看之前找出 bug | `/code-review` | 你的会话 |
| 开一个 PR、审查它，并继续处理回来的东西 | `/ship` | 你的会话 |
| 照看一个你已经开好的 PR | `/steward` | 你的会话 |
| 自动跨团队 PR 做这些事 | Claude Ship | 默认在 Anthropic 云端，由你的团队配置 |

## 你自己的 PR {#on-your-own-prs}

### 今天就从 `/code-review` 开始 {#getting-started-today-with-code-review}

在推送之前先做一次代码审查。它会检查你分支上的提交和未提交的改动，找正确性 bug。

```text
/code-review
```

几个变体：

```text
/code-review high 1234       # 以 high effort 审查 PR 1234
/code-review --fix           # 把发现应用到工作区
/code-review --comment 1234  # 把发现贴到 PR 上
/code-review ultra           # 在云端做更深入的审查
```

effort 从 low 到 max。low 只显示审查器最有把握的发现；越高显示越多，包括它不太确定的。Claude 会记住你上次用的级别，所以风险变了就重设一次。

几点注意：

- `ultra` 在云端运行，需要在 claude.ai 登录，可能单独计费。试之前先读 [ultrareview 文档](https://code.claude.com/docs/en/ultrareview)。
- 后台审查期间由 `--fix` 做的改动，`/rewind` 可能抓不到。想容易回退，就先提交。
- 本地 `/code-review` 会读你的 `CLAUDE.md` 文件，但不会读 `REVIEW.md`。后面会讲到这一点。

建议你先跑几次 `/code-review`，搞清楚它抓什么、哪里会搞错。后面写规则时会用到。

### 下一个 PR 跑 `/ship` {#run-ship-for-your-next-pr}

准备好了就输入：

```text
/ship
```

如果你的分支还没有 PR，`/ship` 会：

1. 提交你待处理的改动。它的行为就像你跑了 `git add -A`，因此会遵守你的 `.gitignore`。必要时它会建分支，并用你的会话写提交信息。提交前会通知你，按 Esc 可以中止。
2. 以你的身份推送并创建 PR。
3. 用 `/code-review` 做代码审查，除非这个提交已经被 Code Review 审过。如果审查报告了问题，它会替你修掉它判断为有效的问题。
4. 最多盯这个 PR 七天。它会处理失败的检查、冲突和评审意见；PR 合并或关闭后退出。

第一步中 `/ship` 像跑了 `git add -A` 一样提交你的待处理改动，有时会让人猝不及防，所以跑 `/ship` 前一定要先跑 `git status`。

这条命令不会提交那些改动了看起来像密钥的文件，也不会提交设置规则的文件，比如 `CLAUDE.md`、`REVIEW.md`，以及 `.claude/` 或 `.github/` 目录下的任何东西。这些需要你事先手动提交。

另外，如果你在公开仓库里工作，这条命令不会替你提交任何改动。你必须先手动提交所有待处理改动，才能继续；如果 PR 已经存在，它也不会包含你的待处理改动。

**可选：指定 effort 级别、PR 或机器人**

```text
/ship high            # 以 high effort 运行
/ship 41              # 处理 pull request #41
/ship +my-lint-bot    # 也读取 my-lint-bot 的评论
/ship stop            # 结束盯守
```

这条命令默认会读取你、有写权限的人，以及 Claude GitHub App 的评论。你可以用 `+name` 形式指定额外的机器人。如果那个机器人留了评论，它会被当作一条要对代码核对的断言。

#### 让 Claude 盯着 PR {#letting-claude-watch-the-pr}

Claude 以你的身份、在你的机器上盯 PR，并用你的配额。合上笔记本就会停下，所以要让会话开着、机器别睡。你还需要登录 GitHub CLI（先跑 `gh auth login`），而且它只盯你自己开的 PR。

除了[自动模式](https://code.claude.com/docs/en/permission-modes)，[盯守](https://code.claude.com/docs/en/ship-command#what-claude-does-during-a-watch)会在每个提示词处停下，等你回应。它不会在绕过权限的模式下盯守。注意，在 Windows 上 `/ship` 会开 PR 并做审查，但盯守不会启动。

要确保盯守有独立的检出。你需要让那个分支保持检出状态。如果你要直接跳到下一个任务，就给其中一个用独立的 worktree。

如果盯守启动失败，Claude 会解释原因，但仍然会审查 PR。比如，如果你的仓库 `.claude/settings.json` 里对 Bash 设了 `PreToolUse` 或 `PermissionRequest` hook，就无法启动盯守。

另外，盯守会在你离开时消耗模型轮次，因此会计入你的套餐用量或 API 账单。第一次使用时，最好待在机器旁边，确认用量符合预期。

#### 只在信任的仓库上开启盯守 {#only-run-the-watch-on-repos-you-trust}

必要时，盯守会先把基础分支合并进你的分支，然后运行测试之类的命令。换句话说，任何有能力把变更落到基础分支的人，都有能力在盯守期间在你的机器上运行命令。**只有在你能信任所有可向基础分支落地变更的人的仓库里，才在本地运行盯守。**

Claude 被告知永远不要合并 PR，Claude Code 也会限制它在无人值守轮次里能运行的 gh 和 git 命令，防止直接合并或强推。盯守自己的提交也会避开那些设置规则的文件：`.github/`、`CODEOWNERS`、`CLAUDE.md`、`.claude/`、git hook 等。

不过，这并不能防住所有向量。比如测试脚本也在你的凭据下运行；如果你在某轮里输入了一条消息，那一轮的限制就会被解除。另外，如果开了自动合并，盯守做的一次修复可能正好让 GitHub 完成合并。

还有，盯守期间 Claude 做的提交和推送不受你仓库里 git hook 的影响，所以要确保任何必需的检查都加进了 CI 和分支规则。

首次使用前，可以在产品里运行 `/ship terms`，查看盯守的完整条款。

### 已有 PR 用 `/steward` {#steward-for-existing-prs}

很多 PR 不需要再审查一遍，只需要有人把它推到合入。如果你有这样的 PR，检出分支并运行：

```text
/steward 41
```

它只运行 `/ship` 里的盯守部分。它会盯着你开的 PR，做修失败检查、解冲突、处理评论之类的事，但不会先审查它。

如果你不指定 PR 号，它会盯当前分支的 PR。它接受同样的 `+name` 机器人参数，之前的注意事项同样适用。

不过，如果 PR 已经打了 Steward 标签，它就不会运行本地盯守；如果它无法启动盯守，`/steward` 什么也不做。

要停掉盯守，可以用 `/steward stop`，也可以用 `/ship stop`。由于一个会话一次只能跑一个盯守，启动新的会终止旧的。

别把 `/steward` 和 PR Steward 搞混：后者是由管理员开启后以 `claude[bot]` 身份运行的团队服务。`/steward` 命令则是以你的身份、在你的会话里运行。

检查是红的 PR 是个不错的起点。卡在冲突循环里的 PR 也是好候选。反过来，正陷在设计争论中的 PR 不适合，因为那是该由你来解决的争论。

### 更大的决定会升级给你 {#claude-escalates-bigger-calls-to-you}

作为盯守的一部分，Claude 被告知做小改动，把更大的改动升级给你。比如：

- 要求重新设计某样东西，比如一个新 API 或更大范围
- 它无法解决的安全问题

对同一个问题，它最多推送 3 次，然后报告尝试过的解决方案。

这大致相当于我们在[验证那篇文章](https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/)里的说法：如果同一项检查一直跑、三轮后还是失败，那多半是路子不对。

这时，它会升级给代码的作者。

## 写进你的仓库 {#in-your-repo}

处理了几个 PR 之后，你会开始看到模式，比如：

- 同一个评审者反复留同一条评论
- 某条环境搭建指令 Claude 每次都得自己摸出来
- 某个检查不稳定

你可以把这些写下来给团队看，写进哪个文件取决于哪个工具要读它：

| 反复出现的东西 | 放在哪里 | 谁会读 |
| -------------- | -------- | ------ |
| 代码应遵循的约定 | `CLAUDE.md` | Claude Code、本地 `/code-review`、Code Review 和 PR Steward |
| PR 该怎么审的规则 | `REVIEW.md` | Code Review 和 PR Steward，本地 `/code-review` 不读 |
| 怎么启动和操作应用 | `.claude/skills/verify/SKILL.md` | Claude Code 验证变更时 |
| 这里的 PR 该怎么照看 | `.claude/skills/steward/SKILL.md` | `/ship`、`/steward` 和 PR Steward |

### 重复的评论变成审查规则 {#repeat-comments-become-review-rules}

假设有同事两次要求你确保新增查询带上租户检查。如果你用本地审查，可以写进 `CLAUDE.md`，因为 `/ship` 用 `/code-review` 来审查。如果你的仓库开了 Code Review，可以把只用于审查的规则写进根目录的 `REVIEW.md`：

```markdown
# Review instructions

## What Important means here
Wrong results, leaked data or anything that blocks a rollback.
Style and naming are Nit at most.

## Always check
- Database queries are scoped to the caller's tenant.
- New API routes have an integration test.

## Keep it quiet
- Report at most five Nits.
- Skip generated files and lockfiles.
- Behavior claims need a file and line.
```

Code Review 不会从被审查的 PR 里读 `REVIEW.md`。而且只有在默认分支受保护时，它才会遵守其中某些指令，比如排除路径和限制 nit 数量。

不是每条评论都值得升级。我们团队有一条原则：一个模式至少要在 2 个 PR 上重复出现，才会被考虑写成规则。然后由人批准那条加规则的 PR。这是个值得采用的标准。你也需要按需删掉规则。

### 重复的搭建步骤变成 verify 技能 {#repeat-setup-becomes-verify-skills}

如果你发现自己一直在告诉 Claude 怎么启动应用、怎么跳到特定页面，那就该写下来。创建 `.claude/skills/verify/SKILL.md`。它可以放在根目录，也可以放在代码所在目录。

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

一定要把命令改成你自己的。

让 Claude 跑几次，修掉不稳定的行为。人们不会理他们不信任的验证。

### 重复的 PR 维护变成 steward 规则 {#repeat-pr-maintenance-becomes-steward-rules}

这一点容易漏掉。本地盯守会从你的工作目录读 `.claude/skills/steward/SKILL.md`。

运行在 Anthropic 云端的 PR Steward，则从默认分支读它。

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

上面例子里，两个设置让它不出现在 `/` 菜单里，也不出现在 Claude 自己会挑的技能里。

steward 文件改变不了盯守的限制。不过，任何能合入仓库的人都能编辑它，所以审查对它的改动，要像审查对 CI 的改动一样仔细。

如果你的团队以后开启 PR Steward，那些指南一旦进入默认分支，就会在 Anthropic 云端生效。

## 跨团队 PR {#across-your-teams-prs}

### 把 PR 之后的流程标准化 {#standardizing-the-post-pr-process}

当你在自己的几个 PR 上跑过 `/ship` 后，就会对 Claude Ship 能在团队 PR 上做什么有个好感觉。本文剩下的部分，是你和管理员聊这件事用的：该要什么，以及如何安全推出。

要[开始](https://code.claude.com/docs/en/claude-ship#who-can-use-claude-ship)，你需要请管理员给一个仓库、几个志愿者，以及一段有限的时间，在你们自己的 pull request 上试 Claude Ship。

1. **事先约定预算约束。**
2. **保护仓库的默认分支。** 仓库管理员可以设置这一要求，确保任何更新都需要一个 PR，且最新推送上要有批准，同时 Claude GitHub App 不在绕过名单里。
3. **为这个仓库启用 Code Review。** Owner（你 Claude 组织里的管理员角色）可以启用 Code Review。
4. **以 Manual 模式启用 PR Steward。** 同一个 Owner 可以启用 PR Steward：当有写权限的人评论 `@claude steward` 时启动，或者作者选择自动启动时启动。评论 `@claude stop` 可以停止 Steward。
5. **创建观察模式下的批准策略。** 这个文件和其他文件一样；你可以在自己的 PR 里创建它，但由于合入这个文件会为仓库启用 Approvals，要先和 Owner 说清楚。

PR Steward 的设计是不批准也不合并 pull request，所以一定要用分支保护，要求你在合并前拿到想要的批准。

PR Steward 会读评审者的评论，并根据它们执行一些动作。和任何解析文本的智能体一样，它可能被人们说的话骗到。确保只在协作者可信的仓库里使用它，并且核查 PR Steward 对不可信用户评论所做的改动。

### 配置你的第一条批准策略 {#configure-your-first-approval-policy}

批准策略方面，Claude Approvals 从默认分支上的 `.claude/approvals.yml` 文件读取。一个简单起步策略可以是：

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

`seats` 是必须批准的人数，作者可以占其中一个席位。

有个坑：盯守合并基础分支后，最新提交会是一个合并提交，没有人在作者席上，所以 PR 作者应该评论 `@claude approve`。

当一条规则的裁决是 `claude: comments` 时，Claude 不会批准。如果有多条规则匹配，最严格的那条胜出。在观察模式下，检查只是告诉你它会怎么决定。Claude 不会批准任何东西。

别把 advisory 那行删掉。策略文件一旦进默认分支，Code Review 只会在匹配到点名它的规则的 PR 上自动启动。没有那行，你的自动审查就停了。advisory 审查不改变裁决，它按你现有的设置运行。一条点名 Code Review 的策略，即使在 Code Review 关闭的地方，也可能启动计费审查。

如果你想看看一次通过的 Claude 审查，哪里能降低某条路径的要求，可以把 advisory 那行换成 override，并相应更新规则的 purpose，比如「当 Claude 的审查通过时，一个人就够，且 Claude 批准」。

```yaml
    override:
      - { if: "claude/code_review = pass", verdict: { claude: approves, seats: 1 } }
```

这个 override 也点名了 Code Review，所以那些 pull request 仍会得到自动审查。审查通过时，override 把规则的裁决换成一席加 Claude 的批准。作者可以占那一席，于是检查现在可以报告 Claude 本来会批准。但 pull request 里的文字会影响 Claude 的审查；一旦产生影响，这个 override 就会降低那个 PR 的要求。

如果有一些路径需要始终要求人，就把它们放进一条没有 override 的规则里（下一节第 1 步）。合入之前，告诉预算负责人。**以这种方式使用 Claude 审查的策略，即使在观察模式下，也会开始对 Code Reviews 计费。** 它可能在你每次推送时计费，而不管你的 Code Review 设置如何。

你也可以自己构建分类器，回答「这个 PR 是否和迁移有关」这类问题。[自定义分类器](https://code.claude.com/docs/en/approvals-classifiers#add-a-custom-classifier)放在默认分支上的 `.claude/classifiers/<name>/def.yml`，每次运行都会计费，即使在观察模式下。起步时先聚焦路径和 Code Review 结果。

### 监控并过渡到强制执行 {#monitoring-and-transitioning-to-enforcement}

我们团队用自己的[内部提交闸门](https://claude.dev/blog/our-prs-doubled-every-45-days/)时，用的是和观察模式一样的流程。它会记录自己在观察模式下本会做的决定，这样我们在把它们变成强制之前，可以分析误报。你会在 Claude Approvals 检查和相应评论里看到这些决定。

记住：只有你真的去监控，观察模式才有价值。运行一两周后，回看已合入的 PR，看看这些决定和评审者的行为相比如何。

加入 override 之后，前两行才适用。

| 策略说 | 你的评审者 | 该做什么 |
| ------ | ---------- | -------- |
| 会批准 | 批准且没什么要补充 | 保留规则 |
| 会批准 | 要求改动 | 加一条需要人的路径规则，或者如果审查本该抓到，就修 `REVIEW.md` |
| 需要两人 | 每次扫一眼就批准 | 看过足够多例子后，考虑收窄规则 |
| 需要两人 | 真有问题 | 保留规则 |

过几个示例 PR。你会怎么决定？是哪条规则做的决定？你会改什么？最要紧的是第二行，在放宽任何规则之前，先把那些修好。

强制执行前要知道一件事：Claude 的批准在 GitHub 上算真批准。如果某条规则集只需要一个批准，Claude 的批准本身可能就够。所以要把你的策略和分支规则放在一起读。

如果你用了自动合并，又有只有作者能满足的策略（比如上面的 override），就可能出现 PR 在没人动手的情况下被合入。要明确决定这对每条路径是否可接受，并写下来。

然后按这个顺序锁死：

1. 对始终需要第二双眼睛的路径，用一条没有 if 或 override 的规则。任何分类器结果都不能覆盖它，`nested: inherit` 会把它带进有自己的策略的子目录。

   ```yaml
     - purpose: "Auth, billing and CI take a person who isn't an author."
       paths: ["src/auth/**", "src/billing/**", ".github/**"]
       nested: inherit
       verdict:
         claude: comments
         seats: [{ count: 1, from: [humans, "!pr/authors"] }]
   ```

2. 去掉 `mode: observe` 并合入。现在 Claude 可以在规则说它批准的地方批准。

3. 大约五分钟后，在开放的 PR 上评论 `@claude approvals rerun`，清理过期结果。重跑可能再次产生分类器费用。

4. 请仓库管理员把 Claude Approvals 检查设为必需，并选择 Claude 应用作为来源。在那之前，不管检查说什么，你的 PR 都可能被合入。

Claude Ship 和本地命令使用 AI，它们可能漏掉 bug、安全问题和其他问题，所以保留你现有的所有测试、扫描器和评审者。

## 本周可以试的事 {#things-to-try-this-week}

我想说清楚：在 Claude Code 团队里，调用智能体的人要对一个变更负责。就像代码是他自己敲的一样。

你的团队仍然要对 PR 的范围、设计、证据，以及何时可合入的规则负责。带着这些原则，可以从这里起步：

1. **今天：** 在当前分支上跑 `/code-review`。记下它搞错的和漏掉的。
2. **下一个 PR：** 在一个你信任所有可合入者的仓库里试 `/ship`，并守在旁边。在另一个终端和 git 检出里，对一个已有 PR 试 `/steward`。
3. **周五前：** 建一个小 PR，把你重复最多的一条规则写进 `CLAUDE.md`、`REVIEW.md` 或某项技能。提交要自己做，因为 `/ship` 不会提交规则文件。把这个 PR 和观察模式策略示例分享给团队。

如果你这么做了，我很想知道哪个规则文件影响最大，以及哪些任务你选择继续自己做。
