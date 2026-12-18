# 基于 Claude Sonnet 5.5 构建

何时选择 Sonnet 而非 Opus、成本如何，以及如何调优。

- 作者：Addy Osmani（技术团队成员）
- 发布于：2026-09-28
- URL：<https://claude.dev/blog/building-with-claude-sonnet-5-5/>

---

Claude Sonnet 5.5 是 Claude 5.5 家族中继 [Opus 5.5](https://claude.dev/blog/getting-the-most-out-of-opus-5-5/) 之后的第二个模型。它相较 Sonnet 5 是一次明显升级：更聪明、更高效，而且快 30%。每词元价格不变，而且由于 Sonnet 5.5 完成同样的工作通常需要的词元少得多，对大多数工作而言成本最多降低 30%。

[视频：Lance Martin 的代码绘画演示：每个模型写代码重绘同一张照片。从左到右：照片、Claude Sonnet 5、Claude Sonnet 5.5 和 Claude Opus 5.5。](https://claude.dev/media/63c0bb81af17992642b05cdd8eb1d21a252a79c897ada4de85aeb93b6afc0aed.mp4) —— 两块分别标着 Claude Sonnet 5 和 Claude Sonnet 5.5 的空白画布被一笔一笔填满，各自下方是实时计数的画笔引擎调用次数，两个模型写出的代码正描绘出一幅城市天际线的日落鸟瞰图。最后定格在并排的四幅画面：照片，然后是 Claude Sonnet 5、Claude Sonnet 5.5 和 Claude Opus 5.5 的画作。

*感谢 [@jkeatn](https://x.com/jkeatn) 在代码绘画相关思路上的贡献，以及 [@IceSolst](https://x.com/IceSolst) 提供的参考图片。*

本指南讲的是如何用这个模型构建应用。要试一试，按原样运行这个请求：

```python
import anthropic

client = anthropic.Anthropic()

response = client.messages.create(
    model="claude-sonnet-5-5",
    max_tokens=4096,
    messages=[
        {
            "role": "user",
            "content": "Analyze the trade-offs between microservices and monolithic architectures",
        }
    ],
    output_config={"effort": "medium"},
)

for block in response.content:
    if block.type == "text":
        print(block.text)
```

这个循环按类型读取每个 block，因为 Sonnet 5.5 默认会思考，所以响应可能以一个 `thinking` block 开头，读取 `content[0].text` 的代码会出错。

## 在 Sonnet 5.5 与 Opus 5.5 之间选择 {#choosing-between-sonnet-55-and-opus-55}

在 Claude 5.5 家族中，Opus 5.5 为需要审慎判断的复杂工作而构建。把 Sonnet 5.5 用于范围明确的日常任务，例如修 bug 和快速迭代功能。它也能创建精致的文档、幻灯片和电子表格，而且对设计很有眼光。它的速度使其非常适合快速迭代。[Claude Haiku 5.5](https://claude.dev/blog/which-claude-model-should-you-build-with/) 将在未来几周加入这个家族，用于高吞吐、低延迟的工作流。

| 你的工作负载 | 从哪个开始 |
| ---------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------- |
| 范围明确的日常编码：修 bug、快速迭代功能、对照需求验证 | Sonnet 5.5 |
| 高吞吐的日常开发 | Sonnet 5.5 |
| 精致的文档、幻灯片和电子表格，例如单页纸、图表、摘要幻灯片、文档编辑和表格整理，这些场景里设计眼光很有帮助 | Sonnet 5.5 |
| 定义清晰、反复运行的智能体任务：调查、评审、起草 | Sonnet 5.5 |
| 需要仔细判断的复杂工作，包括长时程的智能体编码和知识工作 | Opus 5.5   |
| 最难的问题，你需要最强的智能 | Opus 5.5   |

> “在 Epic 的早期测试中，Claude Sonnet 5.5 达到了你期望从更高一档模型获得的质量标准，在系统架构审计和数据流评审中都站得住脚。这个新模型管理了数万行游戏系统架构代码，保持响应迅捷，处理了长达数小时的任务，并且用更少的指令式提示就完成了交付。”（Daniel Vogel，Epic Games 首席运营官）

当任务有清晰的规格、且有办法检查结果时，Sonnet 5.5 最为合适。正如[提示词指南](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5-5)所说：“对于最难的长时程工作，Opus 模型是更好的选择。”

## 定价 {#pricing}

| 每百万词元     | Sonnet 5.5 | Opus 5.5 |
| -------------- | ---------- | -------- |
| 输入           | $2         | $4       |
| 输出           | $10        | $20      |
| 缓存写入，5 分钟 | $2.50      | $5       |
| 缓存写入，1 小时 | $4         | $8       |
| 缓存读取       | $0.20      | $0.20    |

Sonnet 5.5 的所有价格，包括批处理和提示词缓存，都与 Sonnet 5 一致，因此更换模型 ID 不会改变你的每词元账单。仅限美国的推理（`inference_geo: "us"`）价格为标准价格的 1.1 倍。

虽然每词元价格不变，但总账单会变化，因为如前所述，Sonnet 5.5 每项任务通常比 Sonnet 5 使用更少的词元。

注意，不同界面给 Sonnet 设定的默认 effort 可能不同，例如 Claude Platform 上是 high，而 [Claude Code](https://claude.com/product/claude-code) 中是 medium。

Sonnet 5.5 使用高分辨率图像档位，长边最高 2576 像素，一张 2000×1500 的图像大约消耗 Sonnet 4.6、Sonnet 4.5 或 Haiku 4.5 上 2.5 倍的词元。如果你不需要那些细节，发送前先缩小图像。

## 模型细节 {#model-details}

| 细节                         | Sonnet 5.5                                                                                                                                         |
| ---------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------- |
| **模型 ID**                 | Claude API、AWS 上的 Claude Platform、Google Cloud 和 Microsoft Foundry 上为 `claude-sonnet-5-5`；Amazon Bedrock 上为 `anthropic.claude-sonnet-5-5` |
| **上下文窗口**               | 1M 词元，原生支持，无需 beta 请求头                                                                                                                  |
| **最大输出**                 | 128k 词元；带 `output-300k-2026-03-24` beta 请求头时，Message Batches API 上最高 300k                                                                   |
| **知识截止**                 | 2026 年 6 月                                                                                                                                          |
| **思考**                     | 默认开启（自适应思考）；`between_tools` 会关闭前置思考                                                                                                      |
| **Effort 级别**              | `low`、`medium`、`high`、`xhigh`、`max`                                                                                                            |
| **默认 effort**              | Claude API 上为 `high`；Claude Code 中为 `medium`                                                                                                  |
| **分词器**                   | 与 Sonnet 5 相同                                                                                                                                   |
| **最小可缓存提示词**         | 512 词元（Sonnet 5 为 1,024）                                                                                                                     |
| **速率限制**                 | 与 Sonnet 5 分开，默认档位值相同                                                                                                                     |
| **Priority Tier**            | Claude API 上可用                                                                                                                                  |
| **数据保留**                 | 可为符合条件的客户提供零数据保留                                                                                                                      |

Claude API 默认使用 `high`，让你一开始就能得到强结果。从那里开始，评估，然后选择你的工作负载所需的 effort 级别。如果你有意使用 `xhigh` 或 `max` effort，请记住 Sonnet 5.5 会思考更久、成本更高。在某些任务上，你可能失去 Sonnet 有用的某些特质：它在质量、速度和成本之间的平衡。那种情况下，考虑 Opus 5.5。

## 从 Sonnet 5 迁移 {#migrating-from-sonnet-5}

思考默认开启。如果你在关闭思考的情况下运行 Sonnet 5，可以用 `between_tools` 关闭前置思考。下面的第 1 步展示了做法。

把模型 ID 改为 `claude-sonnet-5-5`，然后处理五项破坏性变更和一项响应结构变化。[Sonnet 5.5 迁移指南](https://platform.claude.com/docs/en/models/sonnet-5-5/migration-guide)全面涵盖了每一项。

Claude Code 也可以帮你完成迁移。运行 `/claude-api migrate this project to claude-sonnet-5-5` 调用自带的 [Claude API 技能](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/claude-api-skill#migrating-to-a-newer-claude-model)，它会在你的代码库中应用模型 ID 替换和破坏性参数变更。

### 1. 用 between_tools 关闭前置思考 {#1-turn-off-upfront-thinking-with-between_tools}

在 Sonnet 5.5 上，不带 `thinking` 字段的请求会以自适应思考运行，而 `thinking: {"type": "disabled"}` 会返回 400 错误。改为发送新的 `between_tools` 设置。使用 `between_tools` 时，思考只发生在工具调用之间，总响应时间相同或更快。

```python
# Before: Claude Sonnet 5
client.messages.create(
    model="claude-sonnet-5",
    max_tokens=16000,
    thinking={"type": "disabled"},
    output_config={"effort": "xhigh"},
    messages=[{"role": "user", "content": "..."}],
)

# After: Claude Sonnet 5.5
client.messages.create(
    model="claude-sonnet-5-5",
    max_tokens=16000,
    thinking={"type": "between_tools"},
    output_config={"effort": "high"},
    messages=[{"role": "user", "content": "..."}],
)
```

这个例子还把 effort 从 `xhigh` 降到 `high`，因为 `between_tools` 有以下限制：

- `between_tools` 在 `low`、`medium` 和 `high` effort 下工作。在 `xhigh` 或 `max` 下会返回 400 错误；要在那里运行，使用自适应思考。
- 它不接受其他字段。随它发送 `display`、`budget_tokens` 或 `block_binding` 会返回 400 错误。
- 使用 `between_tools` 时，effort 不能在对话中途更改。要按轮次改变 effort，使用自适应思考。
- 模型在工具调用之间写的简短进度更新仍以 `thinking` block 返回，带有摘要文本。按类型读取内容 block，并把这些 block 连同助手轮次的其余部分原样传回。没有工具时，响应只包含文本。
- 它在所有提供 Sonnet 5.5 的平台上工作，无需 beta 请求头。如果你的 SDK 版本没有定义 `between_tools`，更新它。

如果你用 `between_tools` 关闭了前置思考，那么对于没有工具、但需要几步推演的请求，改用自适应思考。

### 2. 用 auto 加严格工具替换强制 tool_choice {#2-replace-forced-tool_choice-with-auto-plus-strict-tools}

`any` 或 `tool` 类型的 `tool_choice` 会返回 400 错误，在词元计数端点上也是如此。改为发送 `auto`，把工具标记为 `strict: true` 使其输入符合 schema，并在提示词中说明何时使用它：

```python
weather_tool = {
    "name": "get_weather",
    "description": "Get the current weather in a given location",
    "input_schema": {
        "type": "object",
        "properties": {"location": {"type": "string"}},
        "required": ["location"],
        "additionalProperties": False,
    },
    "strict": True,
}

client.messages.create(
    model="claude-sonnet-5-5",
    max_tokens=1024,
    tools=[weather_tool],
    tool_choice={"type": "auto"},  # was {"type": "tool", "name": "get_weather"}
    messages=[
        {"role": "user", "content": "What's the weather in Paris? Use the get_weather tool."}
    ],
)
```

严格工具使用要求每个对象都设置 `additionalProperties: false`。

### 3. 保持对话只增不改 {#3-keep-conversations-append-only}

Sonnet 5.5 的思考 block 与模型和对话绑定。Sonnet 5.5 能读取 Sonnet 5 的思考 block，因此你从 Sonnet 5 切换到 Sonnet 5.5 的对话会保留其推理。其他模型都无法读取 Sonnet 5.5 的 block。

### 4. 把 computer use 迁移到工具集 {#4-move-computer-use-to-the-toolset}

在 Claude API 和 Google Cloud 上，Sonnet 5.5 只通过 `{"type": "computer_toolset_20260801"}` 支持 computer use；声明 `computer_20251124` 的请求会返回 400 错误。从你的请求中去掉 `anthropic-beta: computer-use-2025-11-24` 请求头，在 SDK 中移除 `betas` 参数，并通过标准客户端而非 beta 命名空间调用 Messages API。替换 `tools` 条目，并更新你的智能体循环以处理成员 `tool_use` block、批量动作和结果上的 `toolset_name`。如果你发送了 `fine-grained-tool-streaming-2025-05-14` beta 请求头，也把它去掉，因为它与工具集条目一起时会返回 400 错误；改为在需要它的每个工具上设置 `eager_input_streaming: true`。Amazon Bedrock 仍接受 `computer_20251124`。

### 5. 检查你的顾问配对 {#5-check-your-advisor-pairing}

使用 advisor 工具时，Sonnet 5.5 执行器会拒绝 Opus 4.8、Opus 4.7 和 Sonnet 5 作为顾问。可接受的顾问包括 Opus 5.5、Opus 5 和 Sonnet 5.5 本身。来自每个可接受顾问的建议都以加密形式返回，作为一个 `advisor_redacted_result` block，因此你的代码读不到建议文本。

### 6. 从思考 block 读取工具调用之间的文本 {#6-read-text-between-tool-calls-from-thinking-blocks}

这项变更不会导致错误，但界面可能不再显示模型在工具调用之间的备注。那些备注如果长度超过一两句话，会作为进度更新的 `thinking` block 返回，在默认 `display` 下是空的。

使用自适应思考时，把 `thinking.display` 设为 `"updates"`（beta，需 `thinking-display-updates-2026-08-18` 请求头）或 `"summarized"`，并在其后的 `tool_use` block 之前渲染每个非空的 `thinking` block。使用 `between_tools` 时，文本无需 `display` 就会返回。

Sonnet 5.5 还新增了按消息设置 effort（beta）、对话中途的系统消息和对话中途的工具变更（beta）。如果你从 Sonnet 4.6 或更早版本、或从 Haiku 4.5 迁移，[迁移指南](https://platform.claude.com/docs/en/models/sonnet-5-5/migration-guide)为每个起始模型提供了清单。

## 调优 {#tuning}

### 重新跑一遍你的 effort 扫描 {#re-run-your-effort-sweep}

Effort 级别经过重新校准，因此某一级别产生的思考量不再与 Sonnet 5 上相同，你过去的设置不会沿用。除非你的工作负载是智能体式的或对延迟敏感，否则从 `high` 开始。对于智能体编码和多步工具使用，范围明确的任务从 `medium` 开始，更难或更长的任务移到 `high`。对于聊天和其他延迟敏感的工作，从 `medium` 或 `low` 开始。只在你的评测显示有质量提升的地方使用 `xhigh` 或 `max`。

思考计入 `max_tokens`，所以要留出空间。对于智能体编码，把 `max_tokens` 设为模型上限 128,000，并流式读取响应。要减少思考，就降低 effort 级别，因为在系统提示词里要求模型少想并不可靠。

### 移除 Sonnet 5 的权宜之计 {#remove-sonnet-5-workarounds}

现有的 Sonnet 5 提示词无需改动就应表现良好。如果你的提示词带有一些权宜之计，例如拒答引导、工具调用重试垫片或“别偷懒”，把它们移除，并在做任何其他调优之前重新跑一遍评测。

### 在 low effort 下要求做真实检查 {#ask-for-real-checks-at-low-effort}

Sonnet 5.5 通常会在报告变更完成前检查自己的工作，但在 `low` effort 下，它有时会跳过真正检验变更的检查。如果你看到变更在没有测试或构建输出的情况下被报告为已完成，提示词指南推荐这段系统提示词：

```text
When you change code that can be run, built, or type-checked, run a real
check that exercises the change before reporting it done: the project's
tests, type-checker, or build, or the changed command itself. A syntax-only
check, or a check command that failed to start, does not count; if all
that is missing is the project's declared dependencies, install them with
its own package manager and lockfile (e.g. npm install, pip
install -r requirements.txt), never via sudo or the system package manager,
unless told not to. Only if no real check can run here, say which one you
did not run and why instead of reporting the change as done.
```

### 用 thinking.display 显示进度 {#use-thinkingdisplay-for-progress}

不要要求模型在响应中写出它的推理，那会招致 `reasoning_extraction` 拒答。改为读取摘要式思考：

```python
thinking={"type": "adaptive", "display": "summarized"}
```

对于单独面向用户的进度备注，使用 `display: "updates"`（beta）。如果你希望在可预期的位置给出更新，例如第一次工具调用前的一行和结尾的简短回顾，就在系统提示词中说明。

### 缓存更多提示词 {#cache-more-of-your-prompt}

最小可缓存提示词降到 512 词元，因此更短的系统提示词和工具定义现在也符合条件。一次缓存读取的成本是输入价格的十分之一。在请求之间改变顶层 effort 会[使缓存失效](https://claude.dev/blog/lessons-from-building-claude-code-prompt-caching-is-everything/)；要以不同级别运行某一轮，使用按消息 effort（beta），它保留缓存。

## 拒答与回退 {#refusals-and-fallback}

在我们的自动化行为审计中，Sonnet 5.5 在大多数对齐和诚实度指标上优于或持平 Sonnet 5。它也是首个具备与我们最强模型类似的网络安全防护的 Sonnet 模型。大多数常规软件开发不受影响。

被拒答的请求返回 HTTP 200，带 `stop_reason: "refusal"`，`stop_details` 指出五类之一：`cyber`、`bio`、`frontier_llm`、`reasoning_extraction` 或 `general_harms`。服务端回退（`fallbacks: "default"`，beta，Claude API）会在 Sonnet 5 上重试 `cyber` 和 `frontier_llm` 拒答。它不会重试另外三类。你也可以使用 SDK 中间件或你自己的重试。

对于合法的安全工作，Cyber Verification Program 将很快扩展以纳入 Sonnet 5.5。

## 可用性 {#availability}

Claude Sonnet 5.5 今天已在以下平台提供。在开发者平台上，使用这些模型 ID：

- Claude API，用 `claude-sonnet-5-5`
- Amazon Bedrock，用 `anthropic.claude-sonnet-5-5`
- AWS 上的 Claude Platform，用 `claude-sonnet-5-5`
- Google Cloud，用 `claude-sonnet-5-5`
- Microsoft Foundry，用 `claude-sonnet-5-5`，仅限 Global Standard 部署

### 在 Claude Code 中 {#in-claude-code}

从 Claude Code v2.1.284（TypeScript 版 Agent SDK v0.3.284 或更高）开始，`sonnet` 别名在 Claude API 上解析为 Sonnet 5.5。它默认以 `medium` effort 运行，原生的 1M 上下文窗口。你无法在 Claude Code 中为 Sonnet 5.5 关闭思考，effort 决定模型思考多少。Sonnet 5.5 没有快速模式。`default` 模型仍是 Opus 5.5，所以对范围明确的任务用 `/model sonnet` 切换。

我们希望你会喜欢尝试 Sonnet 5.5，并且一如既往地欢迎分享反馈。
