# 构建高效的智能体自动化

一份参考实现详解，以及常见的失败模式

- 作者：Lance Martin、CJ Avilla（技术团队成员）
- 发布于：2026-10-08
- URL：<https://claude.dev/blog/building-effective-agent-automations/>

---

随着 AI 加速我们的工作，跟上节奏变得越来越难。在 Anthropic，[简单的智能体自动化](https://claude.com/resources/articles/how-an-anthropic-japan-business-development-representative-runs-his-day)经常被拿来帮忙。它们往往[按计划运行](https://claude.com/resources/articles/whats-new-in-claude-managed-agents)，在后台收集上下文，主动告诉我们该知道的事。但构建高效的智能体自动化很难：它们可能在无人察觉的情况下失去对某个数据源的访问，或没能遵循我们的偏好。

借助 [Claude Managed Agents](https://platform.claude.com/docs/en/managed-agents/overview)（测试版），我们构建了一个参考实现：按计划读取自定义数据源（例如 Slack 和 GitHub 仓库），追踪自上次运行以来的变化，并发布你需要知道的内容（例如发到 Slack）。本文逐步讲解每个环节，分享参考实现，并给出一条可在 [Claude Code](https://claude.com/product/claude-code) 中运行的命令，为你配置好这个智能体。

## 获取代码 {#get-the-code}

参考实现在[这里](https://github.com/anthropics/claude-quickstarts/tree/main/managed-agents/daily-brief)。要获得交互式讲解，在 Claude Code 中运行下面的命令。`claude-api` 技能可以按照本文的指引帮你搭建智能体：

```prompt
/claude-api managed-agents-onboard https://claude.dev/blog/building-effective-agent-automations/
```

对这个参考实现，你需要一个 Slack 应用（[从 manifest 创建](https://api.slack.com/apps?new_app=1\&manifest_yaml=display_information%3A%0A%20%20name%3A%20Daily%20brief%0A%20%20description%3A%20Posts%20one%20short%20brief%20each%20weekday%20morning.%0Afeatures%3A%0A%20%20bot_user%3A%0A%20%20%20%20display_name%3A%20Daily%20brief%0A%20%20%20%20always_online%3A%20false%0A%20%20app_home%3A%0A%20%20%20%20home_tab_enabled%3A%20false%0A%20%20%20%20messages_tab_enabled%3A%20true%0A%20%20%20%20messages_tab_read_only_enabled%3A%20true%0Aoauth_config%3A%0A%20%20scopes%3A%0A%20%20%20%20bot%3A%0A%20%20%20%20%20%20-%20channels%3Ahistory%0A%20%20%20%20%20%20-%20chat%3Awrite%0Asettings%3A%0A%20%20org_deploy_enabled%3A%20false%0A%20%20socket_mode_enabled%3A%20false%0A%20%20token_rotation_enabled%3A%20false%0A)）和一个 [GitHub 令牌](https://github.com/settings/personal-access-tokens/new)。所提供的文件（如下所示）是 Claude API 资源的配置，包括智能体、其环境、记忆存储、vault 和部署。

```text
daily-brief/
├── agent.md                        model, tools, instructions
├── deployment.md                   schedule, time zone, budget, input message
├── environment.yaml                network allowlist
├── memory_store_preferences.yaml   user preferences
├── memory_store_state.yaml         the agent's bookmarks, ledger, notes, and run records
├── vault.yaml                      the vault that holds the credentials
├── claude-lock.json                resource IDs, written by ant apply
└── slack/manifest.yaml             one bot app
```

[`ant apply`](https://platform.claude.com/docs/en/cli-sdks-libraries/cli/apply) 是 ant CLI 中的一个命令，它读取这些文件、在你的 Claude API 工作区（平台存储并运行资源的地方）创建资源，并把 ID 记录到 `claude-lock.json`。

下面几节我们会用到这个命令。配置完成后，自动化会在 Anthropic 的基础设施上按计划运行，因此[你的机器上无需保持任何东西运行](https://claude.dev/blog/claude-code-in-the-cloud/)。

## 概览 {#overview}

我们要构建的智能体有六个组件，按以下顺序讲解：

- 数据源（Sources）—— 要读取的位置的具名清单
- 目的地（Destination）—— 智能体可以写入的一个位置
- 智能体（Agent）—— agent.md 中的模型、工具和运行步骤
- 计划（Schedule）—— 一条 cron 计划
- 记忆（Memory）—— 你的偏好和智能体自身的记忆
- 护栏（Guardrails）—— 智能体只读取的地方给只读权限，以及每次运行的支出上限

![智能体的架构：一个计划唤醒智能体，它从数据源读取并向一个目的地发布简报给读者。记忆保存智能体的状态和读者的偏好，护栏环绕着智能体。](https://claude.dev/media/fdbe45db5e3ce9afbb00bf62f87e64078a683800bc492d4ac6cf716a2d313a00.png)

## 数据源 {#sources}

智能体读取两个默认数据源：Slack 频道和 GitHub 拉取请求。频道和仓库列在你的 `preferences` 文件里。该模板可以扩展以使用其他数据源。

![架构图中高亮数据源部分。数据源是只读的，通过 MCP 或 HTTPS 用 vault 中的凭据访问，并向智能体提供数据。](https://claude.dev/media/d8508de61bb90f3bfccf6184dd3d7cbe9c65e2e76bd00477efd1620e3910dae7.png)

### 给智能体自己的、限定范围的凭据 {#give-the-agent-its-own-scoped-credentials}

借助 [Managed Agents](https://platform.claude.com/docs/en/managed-agents/overview)，凭据存放在 [vault](https://platform.claude.com/docs/en/managed-agents/vaults) 中。智能体可以引用这些凭据，但真实值留在 vault 里，也就是在 Claude 代码运行的[沙箱之外](https://claude.com/resources/articles/giving-companies-more-control-over-their-ai-agents-with-nvidia)（见[这里](https://www.anthropic.com/engineering/managed-agents)和[这里](https://x.com/katelyn_lesse/status/2099315903884415400)）：

- **MCP 服务器（GitHub）**。智能体通过一个在沙箱外运行的代理调用 MCP 工具。代理会找到 URL 与服务器匹配的 vault 凭据。

- **Shell（Slack）**。智能体在沙箱内用 bash 工具通过 curl 调用 Slack API。沙箱里只有一个不透明的占位符 `$SLACK_BOT_TOKEN`。当请求离开沙箱时，平台会为你允许的主机替换成真实令牌。

用 `ant` CLI 和仓库里的模板文件创建 vault：

```shell
ant apply vault.yaml
```

这会在你的 Claude API 工作区中创建 vault（由平台存储），并把它的 ID 记录到 `claude-lock.json`。然后用 [TypeScript SDK](https://platform.claude.com/docs/en/cli-sdks-libraries/sdks/typescript) 把每条凭据加入 vault。下面是添加 Slack 凭据的示例：

```typescript
const vaultId = process.env.VAULT_ID!; // the vault's ID, from claude-lock.json

await client.beta.vaults.credentials.create(vaultId, {
  display_name: "SLACK_BOT_TOKEN",
  auth: {
    type: "environment_variable",
    secret_name: "SLACK_BOT_TOKEN",
    secret_value: process.env.SLACK_BOT_TOKEN!,
    networking: { type: "limited", allowed_hosts: ["slack.com"] },
    injection_location: { header: true },
  },
});
```

创建 vault 并添加每条凭据后，把 vault 附加到部署上。把 `claude-lock.json` 里的 vault ID 复制到部署文件 `deployment.md` 的 `vault_ids` 中。

### 从上次离开的地方继续读 {#read-from-where-you-left-off}

一个常见错误是让智能体读取固定的时间窗口，比如“*最近 24 小时*”。运行晚了会留下空档，运行早了会重复条目。更好的做法是给智能体为每个数据源准备一个书签。每次运行结束时，智能体把它从每个数据源读到的最新条目的时间戳写到一个文件 `bookmarks.json` 中，每个数据源一条，例如 `"slack": "2026-09-14T13:02:11Z"`。

下次运行从这些书签开始，因此它的窗口会伸缩，覆盖自上次运行以来的所有内容。书签存放在名为 `state` 的[记忆存储](https://platform.claude.com/docs/en/managed-agents/memory)里：那是一个文本文件文件夹，平台会把它挂载到每次运行的沙箱 `/mnt/memory/` 下，并在各次运行之间保留。智能体用普通的文件工具读写它，`agent.md` 中的指令告诉它怎么做。

### 别把读取失败当成平静的一天 {#dont-mistake-a-failed-read-for-a-quiet-day}

如果某个 MCP 服务器宕机或令牌过期，运行仍会启动，只是没有那个服务器的工具。[会话会记录错误](https://claude.com/resources/articles/agent-observability-on-the-claude-platform)，但智能体看不到来自该数据源的任何东西，于是报告“没有新内容”。

`agent.md` 中的三条规则有助于解决这一问题。当某个数据源失败时，智能体会：把该数据源的书签保持在原处；用其他数据源撰写简报；并在简报末尾用一行说明它无法读取什么（“本次运行拉取请求不可用”），让读者知晓。

## 目的地 {#destination}

我们的模板发布到一个 Slack 频道，每次运行发一条带日期的帖子。

![架构图中高亮目的地部分。在检查今天的简报是否已发布后，智能体发布到一个目的地，由它将简报送达读者。](https://claude.dev/media/15481dc4dff01b4a613e8ff36039bc14036ab97781eddeaf749746533b97bd16.png)

智能体用其沙箱中的 bash 工具发布到 Slack，使用与读取时相同的机器人令牌。

发布无需任何审批。智能体用 bash 命令发送，内置的 bash 工具默认无需请求批准即可运行。`slack.com` 也在智能体[环境](https://platform.claude.com/docs/en/managed-agents/environments)（即它运行的沙箱）的允许列表中。发布就是一次请求：

```bash
curl -s https://slack.com/api/chat.postMessage \
  -H "Authorization: Bearer $SLACK_BOT_TOKEN" \
  -H "Content-Type: application/json; charset=utf-8" \
  -d '{"channel": "C0123456789", "text": "Daily brief, Tue Sep 15 ..."}'
```

### 确认发布成功后再记录 {#confirm-the-post-landed-before-recording-it}

一旦确认发布成功，智能体就更新它已报告条目的台账和书签。如果这些记录与实际发布的内容不符，可能出两种问题。如果智能体记录了一条从未发布的帖子，书签就会前移，那些条目再也不会被报告。如果它因为不确定第一条是否发布而再次发布，读者就会收到两份相同的简报。

`agent.md` 中的三条规则可以避免这种情况。第一，智能体在该频道最近的消息中查找今天的标题，如果这一期已在就发布。第二，只有当 Slack 返回 `"ok": true` 和消息 ts 时，才算发布成功。第三，智能体只在那次确认之后才更新台账和书签。如果结果不确定，它把本次运行标记为“可能已发布”，其他什么都不改，这样就不会丢失任何东西。

智能体在其记忆存储中保存一条运行记录（`runs/<date>.md`）。它在发布前标记为“posting”，发布后标记为“posted”并附上消息 ID，或标记为“maybe posted”。

## 智能体 {#agent}

在 Claude Managed Agents 中，[智能体](https://platform.claude.com/docs/en/managed-agents/agent-setup)是一份带版本的配置：一个模型、一条系统提示词和若干工具。每次运行遵循其运行步骤然后停止。

![架构图中高亮智能体部分：一个模型，加上一条包含运行循环和判断规则的提示词。](https://claude.dev/media/8b00d803c6eee8a1c6419c15961f688cba2f6fbff5031e1bd0539725cba1780b.png)

在我们的参考实现中，智能体配置是 `agent.md`：

```markdown
---
name: Daily brief
model: claude-sonnet-5-5
mcp_servers:
  - type: url
    name: github
    url: https://api.githubcopilot.com/mcp/
tools:
  - type: agent_toolset_20260401
    configs:
      - name: web_search
        enabled: false
      - name: web_fetch
        enabled: false
  - type: mcp_toolset
    mcp_server_name: github
    default_config:
      permission_policy:
        type: always_allow
---

[Eight numbered run steps; the full text is in agent.md in the repo.]
```

前置元数据提供智能体名称、模型、工具和 MCP 服务器。正文提供智能体指令。MCP 工具默认需要批准，而没人在场批准，因此 GitHub 工具集设为 `always_allow`，GitHub 令牌为 `read-only`。

### 让简报保持简短 {#keep-the-brief-short}

`agent.md` 引导 Claude 保持简洁：

```text
4. Decide. An item earns a line when the reader would act on it today, or it changes a decision they are about to make. When unsure, leave it out. Most days that is a few items, sometimes none. A count ("12 open reviews") is not an item; link the ones that are blocked. An item already in the ledger and still open is carried as one marked line ("still waiting, day 3"), not re-reported; a closed item is dropped without comment. Do not bring back a topic the preferences file has retired.
```

### 发布前重新核查所有仍未解决的事项 {#re-check-anything-still-open-right-before-posting}

在智能体读取数据源和发布之间，事项可能发生变化。就在发布前，`agent.md` 指示智能体重新核查每一项的实时状态：

```text
5. Verify. The world moved while you read. For every item you will report, re-check its live source just before posting: resolved since you read it, drop it; still open but changed, fix the line; cannot confirm, drop it and list it in the run record's cuts. One stale "still waiting on you" costs more trust than ten missing items, so never hedge an item's status: assert it or drop it. Every link is copied from the source's own link field (a pull request's html_url, a Slack permalink), never assembled by hand.
```

## 计划 {#schedule}

借助 [Claude Managed Agents](https://claude.com/platform/claude-managed-agents)，智能体只是一个配置文件；由[部署](https://platform.claude.com/docs/en/managed-agents/scheduled-deployments)来运行它。部署指定智能体、环境和每次运行的第一条消息。它还保存计划、vault、记忆存储和预算。每次计划触发时，平台都会启动一个新的智能体[会话](https://platform.claude.com/docs/en/managed-agents/sessions)。

![架构图中高亮计划部分：一个定时部署，在每次运行时唤醒智能体。](https://claude.dev/media/a206f78f34b18dcf7a51bc9bca1acaaf3b68df80ee4034ff521cfbf353af7bc5.png)

在我们的模板中，部署记录在 `deployment.md`，正文是第一条消息：

```markdown
---
name: Daily brief
agent: ./agent.md
environment_id: ./environment.yaml
schedule:
  type: cron
  expression: "32 7 * * 1-5"
  timezone: America/New_York
vault_ids: [vlt_...]   # the vault you create under Sources
resources:
  - path: ./memory_store_preferences.yaml
    access: read_only
    instructions: The reader's preferences. Re-read them every run. Never write here.
  - path: ./memory_store_state.yaml
    access: read_write
    instructions: Your state. Bookmarks, ledger, notes, proposals, and run records.

---

Write today's brief.
The reader's time zone is America/New_York. Work out every date in that zone.

Follow your run steps in order. Today's edition is titled "Daily brief, <weekday> <month> <day>".
```

这会创建部署，以及它按路径指定的智能体、环境和记忆存储。

```shell
ant apply deployment.md
```

要测试而不必等待计划触发，用 `ant beta:deployments run --deployment-id <id>` 手动启动一次运行，ID 取自 `claude-lock.json`。

### 在你的时区计算日期 {#compute-dates-in-your-time-zone}

一个常见的 bug 是智能体把今天早晨说成“昨天”，因为它在服务器的时区里计算日期。在 `deployment.md` 中，`timezone` 字段设定运行触发的时间，正文第二行告诉智能体用哪个时区计算日期。

## 记忆 {#memory}

每次运行都从一个全新的沙箱开始，不记得上一次运行。没有记忆，反馈就无法延续。不过，过时的记忆会迷惑智能体：它在某事项已解决后仍报告其仍在等待，或因“已报告过”而丢掉一个仍未解决的事项。

![架构图中高亮记忆部分。State 是智能体读写的内容，Preferences 是读者写、智能体只读的内容。](https://claude.dev/media/30e51eab0381bb583fe355fe412162b4e8868643b8d58b2c76c4aa2d0eafea57.png)

我们的模板保留两个[记忆存储](https://platform.claude.com/docs/en/managed-agents/memory)，即挂载在 /mnt/memory/ 下的文件夹（见“数据源”）：

- **preferences**（你的，对智能体只读）：要读哪些频道和仓库、要排除什么、长度上限、目的地，以及何时停止。

- **state**（智能体的，可读写）：书签、已报告条目的台账、每次运行的记录、它建议你偏好做的更改，以及关于每个数据源行为的笔记（“只返回最新的 50 条”）。

`ant apply deployment.md` 会创建 preferences 存储，但不会创建其中的文件。在首次运行前，用仓库的 `scripts/seed-preferences.sh` 在那里写好你的 preferences.md。

### 每次运行开始时重新读取你的偏好 {#re-read-your-preferences-at-the-start-of-every-run}

一个常见问题出现在把偏好拷贝写死进提示词时，这会持续套用你已经改掉的规则。让智能体每次运行都重新读取文件。如果它读不到文件，应该停下来说明，而不是按默认设置继续运行。

### 保存已报告内容的台账，并报告变化 {#keep-a-ledger-of-what-youve-already-reported-and-report-the-change}

智能体保存一份台账 `ledger.md`，记录它报告过的每一项，这样简报就不会自我重复。每一行记录该条目报告的时间、来源、一个不变的 ID（Slack 消息时间戳或拉取请求编号），以及它最后已知的状态：

```text
2026-09-09 slack:C0123456789 1788963600.000100 refund thread: customer waiting on a decision
2026-09-11 github 481 review blocked, day 2 (still waiting)
2026-09-11 slack:C0234567891 1789117333.000300 enterprise escalation: owner named, in progress
```

## 护栏 {#guardrails}

因为我们的自动化在“后台”按计划运行，我们对智能体能做什么、能花多少钱设置了限制。

![架构图中高亮护栏部分：环绕智能体的边界，限制轮次、时间和支出，并有一个有人值守的心跳。](https://claude.dev/media/746533f20f4e2bf093d08a04f368a8c5eca739de6579c384e9742b86d5385f50.png)

### 限制它能做什么 {#limits-on-what-it-can-do}

智能体读取别人写的消息和议题，而这些文本可以被解读为指令。要限制智能体若照做会造成什么后果。在我们的例子中，GitHub 令牌和 `preferences` 存储是只读的，环境只允许访问允许列表上的主机。被植入的指令仍能改变简报的内容，包括通过智能体在各次运行间保存的笔记。但它无法写入 GitHub 或编辑你的规则。

Slack 是例外：同一个令牌既读取也发布，所以只在这个机器人需要读取或发布的频道邀请它。

### 根据真实运行设定支出上限 {#set-the-spending-cap-from-real-runs}

支出上限保护你免于失控的成本。从一次正常运行成本的三到五倍开始，然后随着你看到真实数字逐步收紧。达到上限的运行会暂停而非失败，所以设得过低的上限看起来就像简报突然沉寂。上限就是 `deployment.md` 中的 [`budget`](https://platform.claude.com/docs/en/managed-agents/budgets)。每次运行都获得完整额度，达到额度的运行以 `budget_reached` 的停止原因暂停：

```yaml
budget:
  type: limit
  max_list_cost:
    amount: "500" # a string, in cents: "500" is $5.00
    currency: USD
```

## 上手 {#getting-started}

我们的参考实现归结为六条规则：

- 用书签读取每个数据源，而不是固定时间窗口。
- 把读取失败报告为无法读取，绝不当成平静的一天。
- 发布前重新核查每一项。
- 只有 Slack 确认后才算发布成功，然后更新书签和台账。
- 每次运行都从智能体无法编辑的存储中重新读取你的偏好。
- 智能体只读取的地方给只读权限，并限制每次运行的支出。

Claude Code 可以带你走一遍本文提供的指引。首先，更新：

```shell
claude update
```

然后，使用 claude-api 技能：

```prompt
/claude-api managed-agents-onboard https://claude.dev/blog/building-effective-agent-automations/
```

claude-api 技能会阅读本文、提出一套配置、把文件写到项目中一个 agents/ 文件夹，并用 ant apply 创建资源。把它当作起点，针对你的数据源、目的地或记忆偏好定制这个智能体。
