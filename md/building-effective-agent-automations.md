# 构建高效的智能体自动化

参考实现演练与常见故障模式

- 作者：Lance Martin 和 CJ Avilla（技术团队成员）
- 发布日期：2026-10-08
- 网址：<https://claude.dev/blog/building-effective-agent-automations/>

---

随着 AI 加快我们的工作节奏，跟上进展变得越来越困难。在 Anthropic，[简单的智能体自动化](https://claude.com/resources/articles/how-an-anthropic-japan-business-development-representative-runs-his-day)经常被用来提供协助。它们通常会[定时运行](https://claude.com/resources/articles/whats-new-in-claude-managed-agents)、在后台收集上下文，并主动告知我们需要了解的信息。但构建有效的智能体自动化并不容易：它们可能在无人察觉的情况下失去对某个来源的访问权限，或者不遵循我们的偏好。

借助 [Claude Managed Agents](https://platform.claude.com/docs/en/managed-agents/overview)（测试版），我们构建了一个参考实现：按计划从自定义来源（例如 Slack 和 GitHub 仓库）读取信息，跟踪自上次运行以来的变化，并将你需要了解的内容发布出去（例如发布到 Slack）。在本文中，我们将逐步讲解每个步骤，分享该参考实现，并提供一条可在 [Claude Code](https://claude.com/product/claude-code) 中运行的命令，用于为你配置好该智能体。

## 获取代码 {#get-the-code}

参考实现见[这里](https://github.com/anthropics/claude-quickstarts/tree/main/managed-agents/daily-brief)。如需交互式演示，请在 Claude Code 中运行以下命令。`claude-api` 技能可以按照本文中的指导帮助设置智能体：

```prompt
/claude-api managed-agents-onboard /posts/building-effective-agent-automations/
```

对于此参考实现，你需要一个 Slack 应用（[根据清单创建它](https://api.slack.com/apps?new_app=1\&manifest_yaml=display_information%3A%0A%20%20name%3A%20Daily%20brief%0A%20%20description%3A%20Posts%20one%20short%20brief%20each%20weekday%20morning.%0Afeatures%3A%0A%20%20bot_user%3A%0A%20%20%20%20display_name%3A%20Daily%20brief%0A%20%20%20%20always_online%3A%20false%0A%20%20app_home%3A%0A%20%20%20%20home_tab_enabled%3A%20false%0A%20%20%20%20messages_tab_enabled%3A%20true%0A%20%20%20%20messages_tab_read_only_enabled%3A%20true%0Aoauth_config%3A%0A%20%20scopes%3A%0A%20%20%20%20bot%3A%0A%20%20%20%20%20%20-%20channels%3Ahistory%0A%20%20%20%20%20%20-%20chat%3Awrite%0Asettings%3A%0A%20%20org_deploy_enabled%3A%20false%0A%20%20socket_mode_enabled%3A%20false%0A%20%20token_rotation_enabled%3A%20false%0A)）和一个 [GitHub 令牌](https://github.com/settings/personal-access-tokens/new)。所提供的文件（如下所示）是 Claude API 资源的配置，包括智能体、其环境、记忆存储、密钥库和部署。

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

[`ant apply`](https://platform.claude.com/docs/en/cli-sdks-libraries/cli/apply) 是 ant CLI 中的一条命令，它会读取这些文件，在你的 Claude API 工作区中创建资源（平台会在其中存储并运行这些资源），并将 ID 记录在 `claude-lock.json` 中。

我们将在以下各节中使用此命令。配置完成后，自动化会按计划在 Anthropic 的基础设施上运行，因此[无需在你的机器上持续运行任何内容](../posts/claude-code-in-the-cloud/)。

## 概览 {#overview}

我们将构建的智能体包含六个组件，将按以下顺序介绍：

- 来源 - 一个可读取位置的具名列表
- 目的地 - 智能体可写入的一个位置
- 智能体 - agent.md 中的模型、工具和运行步骤
- 计划 - 一个 cron 计划
- 记忆 - 你的偏好以及智能体自身的记忆
- 护栏 - 在智能体只读取内容的地方提供只读访问权限，并为每次运行设置支出上限

![智能体架构：定时调度唤醒智能体，智能体从其数据源读取内容，并将简报发布到读者使用的一个目的地。记忆保存智能体状态和读者偏好，智能体外围设有护栏。](../media/building-effective-agent-automations/fdbe45db5e3ce9afbb00bf62f87e64078a683800bc492d4ac6cf716a2d313a00.png)

## 来源 {#sources}

该智能体读取两个默认来源：Slack 频道和 GitHub 拉取请求。这些频道和仓库列在你的 `preferences` 文件中。该模板可以扩展，以支持其他来源。

![突出显示数据源的架构图。这些数据源是只读的，使用来自密钥库的凭据通过 MCP 或 HTTPS 访问，并为智能体提供输入。](../media/building-effective-agent-automations/d8508de61bb90f3bfccf6184dd3d7cbe9c65e2e76bd00477efd1620e3910dae7.png)

### 为智能体提供其专属的、限定范围的凭据 {#give-the-agent-its-own-scoped-credentials}

使用 [Managed Agents](https://platform.claude.com/docs/en/managed-agents/overview) 时，凭据保存在[保险库](https://platform.claude.com/docs/en/managed-agents/vaults)中。智能体可以引用这些凭据，但真实值仍留在保险库中，位于运行 Claude 代码的[沙箱之外](https://claude.com/resources/articles/giving-companies-more-control-over-their-ai-agents-with-nvidia)（参见[这里](https://www.anthropic.com/engineering/managed-agents)和[这里](https://x.com/katelyn_lesse/status/2099315903884415400)）：

- **MCP 服务器（GitHub）。** 智能体通过在沙箱外运行的代理调用 MCP 工具。该代理会查找其 URL 与服务器 URL 匹配的密钥库凭据。

- **shell（Slack）。** 智能体在沙箱内使用 bash 工具，通过 curl 调用 Slack API。沙箱中只保存一个不透明的占位符 `$SLACK_BOT_TOKEN`。当请求离开沙箱时，平台会为你允许的主机替换成真实的 token。

使用 `ant` CLI 和仓库中的模板文件创建 vault：

```shell
ant apply vault.yaml
```

这会在你的 Claude API 工作区中创建密钥库，平台会将它存储在该处，并将其 ID 记录在 `claude-lock.json` 中。然后使用 [TypeScript SDK](https://platform.claude.com/docs/en/cli-sdks-libraries/sdks/typescript) 将每个凭据添加到该密钥库中。以下是一个添加 Slack 凭据的示例：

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

创建密钥库并添加每个凭据后，将密钥库关联到部署。将 `claude-lock.json` 中的密钥库 ID 复制到部署文件 `deployment.md` 的 `vault_ids` 中。

### 从你上次停下的地方继续阅读 {#read-from-where-you-left-off}

一个常见错误是让智能体读取一个固定时间窗口，比如“*过去 24 小时*”。运行晚了会留下空档，运行早了又会重复处理条目。相反，可以为每个来源设置一个书签。在每次运行结束时，智能体会把从每个来源读取到的最新条目的时间戳写入一个文件 `bookmarks.json`，其中每个来源对应一条记录：`"slack": "2026-09-14T13:02:11Z"`。

下一次运行会从这些书签开始，因此其时间窗口会扩展或收缩，以覆盖自上次运行以来的所有内容。这些书签保存在名为 `state` 的[记忆存储](https://platform.claude.com/docs/en/managed-agents/memory)中：这是一个文本文件文件夹，平台会将其挂载到每次运行的沙箱中的 `/mnt/memory/` 下，并在各次运行之间予以保留。智能体会使用常规文件工具读取和写入该存储，`agent.md` 中的指令会告诉它如何操作。

### 不要将读取失败误判为风平浪静 {#dont-mistake-a-failed-read-for-a-quiet-day}

如果某个 MCP 服务器宕机或其 token 已过期，运行仍会启动，只是不会包含该服务器的工具。[会话会记录一条错误日志](https://claude.com/resources/articles/agent-observability-on-the-claude-platform)，但智能体看不到来自该来源的任何内容，因此会报告“没有新内容”。

`agent.md` 中的三条规则有助于解决这个问题。当某个来源读取失败时，智能体将：保持该来源的书签不变，依据其他来源撰写简报，并在简报末尾用一行注明无法读取的内容（“本次运行无法读取拉取请求”），让读者知晓。

## 目标 {#destination}

我们的模板会发布到一个 Slack 频道，每次运行时都会发布一条带日期的消息。

![架构图中突出显示了 Destination。在检查今天的简报尚未发布后，智能体会发布到一个目标位置，由该目标位置将简报送达读者。](../media/building-effective-agent-automations/15481dc4dff01b4a613e8ff36039bc14036ab97781eddeaf749746533b97bd16.png)

该智能体在其沙箱中使用 bash tool 向 Slack 发布消息，并使用其读取时所用的同一个 bot token。

这篇帖子的发布无需任何审批。智能体会用一条 bash 命令发送它，而内置的 bash 工具默认不会请求审批。`slack.com` 也在该智能体[环境](https://platform.claude.com/docs/en/managed-agents/environments)的允许列表中，也就是它运行所在的沙箱。这次发布就是一个请求：

```bash
curl -s https://slack.com/api/chat.postMessage \
  -H "Authorization: Bearer $SLACK_BOT_TOKEN" \
  -H "Content-Type: application/json; charset=utf-8" \
  -d '{"channel": "C0123456789", "text": "Daily brief, Tue Sep 15 ..."}'
```

### 在记录之前确认帖子已成功发布 {#confirm-the-post-landed-before-recording-it}

一旦某条发布内容得到确认，智能体就会更新其已报告条目的记录和书签。如果这些记录与实际发布的内容不一致，可能会出现两种问题。如果智能体记录了一条实际上从未成功发布的帖子，书签就会继续前移，那些条目便永远不会被报告。如果它因为不确定第一次发布是否成功而再次发布，读者就会两次收到同一份简报。

`agent.md` 中的三条规则可以防止这种情况。首先，智能体会在频道近期消息中查找今天的标题；如果这一期已经发布，就不会发帖。其次，只有当 Slack 返回 `"ok": true` 和消息 ts 时，帖子才算发送成功。第三，智能体只有在收到该确认后才会更新台账和书签。如果结果不明确，它会将本次运行标记为 "maybe posted"，并且不更改其他任何内容，这样就不会丢失任何信息。

智能体会在其记忆存储中保留一条运行记录（`runs/<date>.md`）。它会在发布前将该运行标记为 "posting"，随后标记为 "posted" 并记录消息 ID，或标记为 "maybe posted"。

## 智能体 {#agent}

在 Claude Managed Agents 中，[智能体](https://platform.claude.com/docs/en/managed-agents/agent-setup) 是一种版本化配置：模型、系统提示词和工具。每次运行都会按照其运行步骤执行，然后停止。

![突出显示智能体的架构图：一个模型，加上一个承载运行循环和判断规则的提示词。](../media/building-effective-agent-automations/8b00d803c6eee8a1c6419c15961f688cba2f6fbff5031e1bd0539725cba1780b.png)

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

前置元数据提供智能体名称、模型、工具和 MCP 服务器。正文提供智能体指令。MCP 工具默认会请求批准，但没有人可以批准，因此 GitHub 工具集被设置为 `always_allow`，GitHub 令牌为 `read-only`。

### 保持简报简短 {#keep-the-brief-short}

`agent.md` 会引导 Claude 保持简洁：

```text
4. Decide. An item earns a line when the reader would act on it today, or it changes a decision they are about to make. When unsure, leave it out. Most days that is a few items, sometimes none. A count ("12 open reviews") is not an item; link the ones that are blocked. An item already in the ledger and still open is carried as one marked line ("still waiting, day 3"), not re-reported; a closed item is dropped without comment. Do not bring back a topic the preferences file has retired.
```

### 发布前再次核对所有未决事项 {#re-check-anything-still-open-right-before-posting}

在智能体读取来源到发布内容之间，条目可能会发生变化。就在发布前，`agent.md` 会指示智能体重新检查每个条目的实时状态：

```text
5. Verify. The world moved while you read. For every item you will report, re-check its live source just before posting: resolved since you read it, drop it; still open but changed, fix the line; cannot confirm, drop it and list it in the run record's cuts. One stale "still waiting on you" costs more trust than ten missing items, so never hedge an item's status: assert it or drop it. Every link is copied from the source's own link field (a pull request's html_url, a Slack permalink), never assembled by hand.
```

## 日程安排 {#schedule}

借助 [Claude Managed Agents](https://claude.com/platform/claude-managed-agents)，智能体只是一个配置文件；[部署](https://platform.claude.com/docs/en/managed-agents/scheduled-deployments)负责运行它。该部署指定智能体、环境以及每次运行的第一条消息。它还包含计划、vault、记忆存储和预算。每当计划触发时，平台都会启动一个全新的智能体[会话](https://platform.claude.com/docs/en/managed-agents/sessions)。

![架构图，其中高亮显示 Schedule：这是一种定时部署，会在每次运行时唤醒智能体。](../media/building-effective-agent-automations/a206f78f34b18dcf7a51bc9bca1acaaf3b68df80ee4034ff521cfbf353af7bc5.png)

在我们的模板中，部署记录在 `deployment.md` 中，第一条消息作为其正文：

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

这将创建部署，其中包含按路径命名的智能体、环境和记忆存储。

```shell
ant apply deployment.md
```

若要在不等待计划执行的情况下测试它，可使用 `ant beta:deployments run --deployment-id <id>` 手动启动一次运行，ID 取自 `claude-lock.json`。

### 按你的时区计算日期 {#compute-dates-in-your-time-zone}

一个常见问题是，智能体会把今天早上误称为“昨天”，因为它按服务器时区计算日期。在 `deployment.md` 中，`timezone` 字段设置运行何时触发，而正文的第二行告诉智能体计算日期时应使用哪个时区。

## 记忆 {#memory}

每次运行都从一个全新的沙箱开始，且不保留上一次运行的任何记忆。没有记忆，反馈就无法沉淀下来。然而，过期的记忆也会让智能体产生混淆：它可能在某个事项已解决后仍将其报告为仍在等待处理，或者误以为某个仍未关闭的事项“已报告过”而将其漏掉。

![突出显示 Memory 的架构图。State 是智能体可读写的内容，Preferences 是读取方写入、智能体只能读取的内容。](../media/building-effective-agent-automations/30e51eab0381bb583fe355fe412162b4e8868643b8d58b2c76c4aa2d0eafea57.png)

我们的模板维护两个[记忆存储区](https://platform.claude.com/docs/en/managed-agents/memory)，也就是挂载在 /mnt/memory/ 下的文件夹（见 Sources）：

- **preferences**（你的设置，对代理只读）：要读取哪些频道和代码仓库、排除哪些内容、长度上限、目标位置，以及何时停止。

- **state**（智能体持有，可读可写）：书签、它报告过内容的记录（每次运行一条记录）、它对你的偏好提出的修改建议，以及关于每个来源行为方式的备注（“只返回最新的 50 项”）。

`ant apply deployment.md` 会创建偏好设置存储区，但不会创建其中的文件。首次运行前，请在其中写入你的 preferences.md，并包含仓库的 `scripts/seed-preferences.sh`。

### 在每次运行开始时重新读取你的偏好设置 {#re-read-your-preferences-at-the-start-of-every-run}

一个常见问题是，偏好设置的副本被固化在提示词中，导致代理继续应用你早已修改过的规则。应让代理每次运行时重新读取该文件。如果它无法读取该文件，应停止并明确说明，而不是按默认设置继续运行。

### 保留一份已报告内容的台账，并报告变更 {#keep-a-ledger-of-what-youve-already-reported-and-report-the-change}

该智能体会维护一份账本 `ledger.md`，记录它已报告过的每一项内容，以免简报重复相同信息。每一行都会记录该条内容的报告时间、来源、一个不会变化的 ID（Slack 消息时间戳或拉取请求编号），以及它最后已知的状态：

```text
2026-09-09 slack:C0123456789 1788963600.000100 refund thread: customer waiting on a decision
2026-09-11 github 481 review blocked, day 2 (still waiting)
2026-09-11 slack:C0234567891 1789117333.000300 enterprise escalation: owner named, in progress
```

## 防护栏 {#guardrails}

由于我们的自动化流程按计划在“后台”运行，我们会限制智能体可以执行的操作以及它可以花费的开销。

![突出显示护栏的架构图：围绕智能体划定的边界，对轮次、时间和支出设置上限，并包含由人员监控的心跳信号。](../media/building-effective-agent-automations/746533f20f4e2bf093d08a04f368a8c5eca739de6579c384e9742b86d5385f50.png)

### 功能限制 {#limits-on-what-it-can-do}

智能体会读取他人撰写的消息和议题，而这些文本可能被解读为指令。应限制智能体在遵循这些指令时所能执行的操作。在我们的示例中，GitHub 令牌和 `preferences` 存储都是只读的，并且环境只能访问其允许列表中的主机。植入的指令仍可能改变简报内容，包括通过智能体在多次运行之间保留的笔记来实现。它无法写入 GitHub，也无法编辑你的规则。

Slack 是个例外：发布消息使用的是同一个令牌，因此只在需要它读取或发布消息的地方邀请该机器人加入。

### 基于实际运行设置支出上限 {#set-the-spending-cap-from-real-runs}

支出上限可以防止成本失控。先从一次正常运行成本的三到五倍开始，然后在看到真实数据后再收紧。触及上限的运行会暂停，而不是失败，因此上限设置得过低时，看起来就像一份突然没了动静的任务简报。这个上限就是 `deployment.md` 中的 [`budget`](https://platform.claude.com/docs/en/managed-agents/budgets)。每次运行都可使用完整额度，达到该额度的运行会以 `budget_reached` 作为停止原因而暂停：

```yaml
budget:
  type: limit
  max_list_cost:
    amount: "500" # a string, in cents: "500" is $5.00
    currency: USD
```

## 入门 {#getting-started}

我们的参考实现可归纳为六条规则：

- 从书签读取每个来源，而不是按固定时间窗口读取。
- 将读取失败报告为不可读，绝不要报告为无事发生的一天。
- 发布前立即重新检查每个条目。
- 只有在 Slack 确认后，才将消息计为已发送，然后更新书签和台账。
- 每次运行都从智能体无法编辑的存储中重新读取你的偏好设置。
- 凡是智能体只需读取的地方，都授予只读访问权限，并限制每次运行可花费的额度。

Claude Code 可以带你逐步了解本文中提供的指导。首先，更新：

```shell
claude update
```

然后，使用 claude-api 技能：

```prompt
/claude-api managed-agents-onboard /posts/building-effective-agent-automations/
```

claude-api 技能会阅读这篇文章，提出一套配置方案，将文件写入项目中的 agents/ 文件夹，并使用 ant apply 创建资源。请将其作为起点，并根据你的来源、目标位置或记忆偏好对该智能体进行定制。