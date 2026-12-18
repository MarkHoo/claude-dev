# 基于 Claude Sonnet 5.5 进行构建

何时选择 Sonnet 而非 Opus、成本如何，以及如何调优。

- 作者：Addy Osmani（技术团队成员）
- 发布日期：2026-09-28
- URL：<https://claude.dev/blog/building-with-claude-sonnet-5-5/>

---

Claude Sonnet 5.5 是我们继 [Opus 5.5](../posts/getting-the-most-out-of-opus-5-5/) 之后推出的 Claude 5.5 系列第二款模型。相比 Sonnet 5，它是一次明显升级：更智能、更高效，速度提升 30%。token 单价保持不变；而且由于 Sonnet 5.5 完成相同工作通常所需 token 要少得多，因此对大多数工作而言，成本最高可降低 30%。

[视频：Lance Martin 的代码绘画演示：每个模型都编写代码来重绘同一张照片。从左到右依次为：照片、Claude Sonnet 5、Claude Sonnet 5.5 和 Claude Opus 5.5。](../media/building-with-claude-sonnet-5-5/63c0bb81af17992642b05cdd8eb1d21a252a79c897ada4de85aeb93b6afc0aed.mp4) — 标有 Claude Sonnet 5 和 Claude Sonnet 5.5 的两块空白画布逐笔显现画面，每块画布下方显示不断累加的 brush-engine 调用数；各模型编写的代码正在绘制一幅夕阳下城市天际线的鸟瞰图。视频最后定格在四个并排的面板：原照片，以及 Claude Sonnet 5、Claude Sonnet 5.5 和 Claude Opus 5.5 绘制的画作。

*感谢 [@jkeatn](https://x.com/jkeatn) 提供了代码转绘画相关的想法，感谢 [@IceSolst](https://x.com/IceSolst) 提供参考图像。*

本指南介绍如何基于该模型进行构建。要试用它，请按原样运行以下请求：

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

该循环会按类型读取每个块，因为 Sonnet 5.5 默认启用思考，因此响应可能以 `thinking` 块开头，而读取 `content[0].text` 的代码会失效。

## 在 Sonnet 5.5 和 Opus 5.5 之间选择 {#choosing-between-sonnet-55-and-opus-55}

在 Claude 5.5 系列中，Opus 5.5 专为需要审慎判断的复杂工作而构建。Sonnet 5.5 适合范围明确的日常任务，例如修复 bug 和快速迭代功能。它还能生成精美的文档、幻灯片和电子表格，并具备敏锐的设计感。其速度使其非常适合快速迭代。[Claude Haiku 5.5](../posts/which-claude-model-should-you-build-with/) 将在未来几周加入该系列，面向大批量、低延迟的工作流。

| 你的工作负载 | 推荐起始模型 |
| ---------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------- |
| 范围明确的日常编码工作：修复 bug、快速迭代功能、对照需求进行验证 | Sonnet 5.5 |
| 大量日常开发工作 | Sonnet 5.5 |
| 需要打磨的文档、幻灯片和电子表格，例如单页材料、示意图、总结幻灯片、文档修改和电子表格整理，这类工作需要有设计眼光 | Sonnet 5.5 |
| 定义明确且反复执行的智能体任务：调研、评审、起草 | Sonnet 5.5 |
| 需要细致判断的复杂工作，包括长周期智能体式编码和知识型工作 | Opus 5.5   |
| 最棘手的问题，需要最强智能能力 | Opus 5.5   |

> “在 Epic 的早期测试中，Claude Sonnet 5.5 达到了你本以为只有更高层级模型才能达到的质量水准，并在系统设计审计和数据流审查中经受住了检验。这款新模型处理了游戏玩法系统架构中的数万行代码，保持响应迅速，能够处理长达数小时的任务，并且无需过多指令式提示也能交付成果。”（Daniel Vogel，Epic Games 首席运营官）

Sonnet 5.5 最适合用于任务有明确规格说明且可以检查结果的情况。正如[提示词指南](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5-5)所说：“对于最难的长周期任务，Opus 模型是更好的选择。”

## 定价 {#pricing}

| 每百万 tokens | Sonnet 5.5 | Opus 5.5 |
| ---------------------- | ---------- | -------- |
| 输入 | $2 | $4 |
| 输出 | $10 | $20 |
| 缓存写入，5 分钟 | $2.50 | $5 |
| 缓存写入，1 小时 | $4 | $8 |
| 缓存读取 | $0.20 | $0.20 |

Sonnet 5.5 的所有价格（包括批处理和提示缓存价格）都与 Sonnet 5 相同，因此更换模型 ID 不会改变你的按 token 计算的费用。仅在美国进行的推理（`inference_geo: "us"`）费用是标准价格的 1.1 倍。

虽然单 token 价格没有变化，但总体账单会发生变化，因为如前所述，Sonnet 5.5 每项任务通常比 Sonnet 5 使用更少的 token。

请注意，不同产品端针对 Sonnet 的默认 effort 设置可能不同，例如 Claude Platform 上为 high，而 [Claude Code](https://claude.com/product/claude-code) 中为 medium。

Sonnet 5.5 使用高分辨率图像档位，长边最高可达 2576 像素；一张 2000×1500 图像消耗的 token 大约是 Sonnet 4.6、Sonnet 4.5 或 Haiku 4.5 上的 2.5 倍。如果不需要这些细节，请在发送前缩小图像尺寸。

## 模型详情 {#model-details}

| 详情 | Sonnet 5.5 |
| --- | --- |
| **模型 ID** | `claude-sonnet-5-5` 用于 Claude API，以及 AWS、Google Cloud 和 Microsoft Foundry 上的 Claude Platform；`anthropic.claude-sonnet-5-5` 用于 Amazon Bedrock |
| **上下文窗口** | 1M tokens，原生支持，无需 beta header |
| **最大输出** | 128k tokens；使用 `output-300k-2026-03-24` beta header 时，Message Batches API 上最高可达 300k tokens |
| **知识截止日期** | 2026 年 6 月 |
| **思考** | 默认开启（自适应思考）；`between_tools` 会关闭前置思考 |
| **投入级别** | `low`, `medium`, `high`, `xhigh`, `max` |
| **默认投入级别** | Claude API 上为 `high`；Claude Code 中为 `medium` |
| **分词器** | 与 Sonnet 5 相同 |
| **最小可缓存提示词** | 512 tokens（Sonnet 5 为 1,024） |
| **速率限制** | 独立于 Sonnet 5，默认层级值相同 |
| **Priority Tier** | 在 Claude API 上可用 |
| **数据保留** | 可为符合条件的客户提供零数据保留 |

Claude API 默认使用 `high`，因此起步即可获得高质量结果。从该设置开始，先进行评估，再根据你的工作负载选择合适的投入级别。如果你想使用 `xhigh` 或 `max` 的投入级别，请记住，Sonnet 5.5 会思考更久，成本也更高。在某些任务上，你可能会失去 Sonnet 的部分优势：质量、速度和成本之间的平衡。在这种情况下，可以考虑 Opus 5.5。

## 从 Sonnet 5 迁移 {#migrating-from-sonnet-5}

思考功能默认开启。如果你在运行 Sonnet 5 时关闭了思考功能，可以使用 `between_tools` 来关闭预先思考。下面的第 1 步展示了具体做法。

将模型 ID 改为 `claude-sonnet-5-5`，然后逐一处理五项破坏性变更和一项响应结构变更。[Sonnet 5.5 迁移指南](https://platform.claude.com/docs/en/models/sonnet-5-5/migration-guide) 对每一项都有完整说明。

Claude Code 也可以帮你完成迁移。运行 `/claude-api migrate this project to claude-sonnet-5-5` 来调用内置的 [Claude API skill](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/claude-api-skill#migrating-to-a-newer-claude-model)，它会在你的代码库中完成模型 ID 替换，并应用不兼容的参数变更。

### 1. 使用 between_tools 关闭预先思考 {#1-turn-off-upfront-thinking-with-between_tools}

在 Sonnet 5.5 上，不带 `thinking` 字段的请求会以自适应思考模式运行，而 `thinking: {"type": "disabled"}` 会返回 400 错误。请改为发送新的 `between_tools` 设置。使用 `between_tools` 时，思考只会在工具调用之间发生，总响应时间相同甚至更短。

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

该示例还将 effort 从 `xhigh` 降到 `high`，因为 `between_tools` 存在以下限制：

- `between_tools` 支持 `low`、`medium` 和 `high` 这几个 effort 取值；设为 `xhigh` 或 `max` 时会返回 400 错误；若要在这些取值下运行，请使用 adaptive thinking。
- 它不接受其他字段。同时发送 `display`、`budget_tokens` 或 `block_binding` 会返回 400 错误。
- 使用 `between_tools` 时，effort 无法在对话中途更改。若要按轮次改变 effort，请使用 adaptive thinking。
- 模型在工具调用之间写入的简短进度更新仍会作为带有摘要文本的 `thinking` 块返回。按类型读取内容块，并将这些块与助手此次回复的其余部分一起原样传回。不使用工具时，响应只包含文本。
- 它适用于所有提供 Sonnet 5.5 的平台，无需 beta header。如果你的 SDK 版本未定义 `between_tools`，请更新 SDK。

如果你使用 `between_tools` 关闭了前置思考，那么对于无需工具但需要多步推理的请求，请改用自适应思考。

### 2. 用 auto 加 strict tools 替代强制 tool_choice {#2-replace-forced-tool_choice-with-auto-plus-strict-tools}

类型为 `any` 或 `tool` 的 `tool_choice` 会返回 400 错误，包括 token 计数端点在内。发送 `auto`，将工具标记为 `strict: true`，使其输入与 schema 匹配，并在提示词中说明何时使用它：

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

严格工具使用要求每个对象都包含 `additionalProperties: false`。

### 3. 让对话保持仅追加 {#3-keep-conversations-append-only}

Sonnet 5.5 的思考块与模型和对话绑定。Sonnet 5.5 会读取 Sonnet 5 的思考块，因此，如果你将某个对话从 Sonnet 5 切换到 Sonnet 5.5，该对话会保留其推理过程。没有其他模型会读取 Sonnet 5.5 的思考块。

### 4. 将计算机使用功能移至工具集 {#4-move-computer-use-to-the-toolset}

在 Claude API 和 Google Cloud 上，Sonnet 5.5 仅通过 `{"type": "computer_toolset_20260801"}` 支持计算机使用功能；声明 `computer_20251124` 的请求会返回 400 错误。从请求中移除 `anthropic-beta: computer-use-2025-11-24` 标头，并在 SDK 中移除 `betas` 参数，通过标准客户端而不是 beta 命名空间调用 Messages API。替换 `tools` 条目，并更新你的智能体循环，以支持 `tool_use` 成员块、批量操作以及结果上的 `toolset_name`。如果你发送 `fine-grained-tool-streaming-2025-05-14` beta 标头，也要移除它，因为它与工具集条目一起时会返回 400 错误；改为在每个需要它的工具上设置 `eager_input_streaming: true`。Amazon Bedrock 仍然接受 `computer_20251124`。

### 5. 检查你的顾问配对 {#5-check-your-advisor-pairing}

使用 advisor 工具时，Sonnet 5.5 执行器会拒绝将 Opus 4.8、Opus 4.7 和 Sonnet 5 用作 advisor。可接受的 advisor 包括 Opus 5.5、Opus 5 和 Sonnet 5.5 本身。每位被接受的 advisor 返回的建议都是加密的，以 `advisor_redacted_result` 块形式出现，因此你的代码无法读取建议文本。

### 6. 从思考块中读取工具调用之间的文本 {#6-read-text-between-tool-calls-from-thinking-blocks}

这项变更不会引发错误，但 UI 可能不再显示工具调用之间模型的说明文本。当这些说明文本超过一两句时，它们会以 progress-update `thinking` 块的形式返回；而在默认 `display` 下，这些块是空的。

启用自适应思考后，将 `thinking.display` 设置为 `"updates"`（beta，带 `thinking-display-updates-2026-08-18` 标头）或 `"summarized"`，并在每个非空的 `thinking` 区块后紧随的 `tool_use` 区块之前渲染该 `thinking` 区块。使用 `between_tools` 时，返回的文本中不含 `display`。

Sonnet 5.5 还新增了对逐条消息设置 effort（Beta）、对话中途插入系统消息，以及对话中途更改工具（Beta）的支持。如果你正从 Sonnet 4.6 或更早版本，或者从 Haiku 4.5 迁移过来，[迁移指南](https://platform.claude.com/docs/en/models/sonnet-5-5/migration-guide) 针对每个起始模型都提供了检查清单。

## 调优 {#tuning}

### 重新运行你的 effort 扫描 {#re-run-your-effort-sweep}

思考投入级别已重新校准，因此同一级别对应的思考量与在 Sonnet 5 上时不同，你之前的设置也不会沿用。除非你的任务是智能体式或对延迟敏感，否则先从 `high` 开始。对于智能体式编码和多步工具调用，定义明确的任务先从 `medium` 开始，更难或更长的任务则改用 `high`。对于聊天和其他对延迟敏感的工作，先从 `medium` 或 `low` 开始。只有在你的评估显示有质量提升时才使用 `xhigh` 或 `max`。

思考会计入 `max_tokens`，因此要留出余量。对于智能体式编码，请将 `max_tokens` 设置为 128,000（模型上限），并以流式方式返回响应。如果想减少思考量，请降低 effort level，因为在系统提示词中要求模型少思考并不能可靠地减少思考量。

### 移除针对 Sonnet 5 的变通方案 {#remove-sonnet-5-workarounds}

现有的 Sonnet 5 提示词无需修改即可表现良好。如果你的提示词中包含拒答引导、工具调用重试垫片或 "do not be lazy" 等变通做法，请先移除它们并重新运行评测，再进行其他调优。

### 以低投入提出实际检查要求 {#ask-for-real-checks-at-low-effort}

Sonnet 5.5 通常会在报告某项更改完成前检查自己的工作，但在 `low` 努力级别下，它有时会跳过能够验证该更改的检查。如果你看到更改被报告为已完成，但没有测试或构建输出，提示指南建议使用以下系统提示词段落：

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

### 使用 thinking.display 显示进度 {#use-thinkingdisplay-for-progress}

不要要求模型在响应中写出完整推理过程，因为这会招致 `reasoning_extraction` 拒绝。改为阅读思考摘要：

```python
thinking={"type": "adaptive", "display": "summarized"}
```

如果你希望自动输出面向用户的进度提示，可使用 `display: "updates"`（beta）。如果你希望在可预测的节点获得更新，例如在首次工具调用前输出一行说明，并在结尾做简短总结，请在系统提示词中说明。

### 缓存更多提示词 {#cache-more-of-your-prompt}

提示词可缓存的最低门槛降至 512 个 token，因此更短的系统提示词和工具定义现在也符合条件。缓存读取的价格为输入价格的十分之一。在请求之间更改顶层 effort 会[使缓存失效](../posts/lessons-from-building-claude-code-prompt-caching-is-everything/)；如果只想让某一轮使用不同级别，可使用 per-message effort（beta），这样可以保留缓存。

## 拒答与回退 {#refusals-and-fallback}

在我们的自动化行为审计中，Sonnet 5.5 在大多数对齐与诚实性指标上优于或持平于 Sonnet 5。它也是首个具备与我们能力最强模型类似的网络安全保障措施的 Sonnet 模型。大多数日常软件开发不受影响。

被拒绝的请求会返回带有 `stop_reason: "refusal"` 的 HTTP 200，`stop_details` 指定五类之一：`cyber`、`bio`、`frontier_llm`、`reasoning_extraction` 或 `general_harms`。服务端回退（`fallbacks: "default"`，beta，Claude API）会在 Sonnet 5 上重试 `cyber` 和 `frontier_llm` 两类拒绝，但不会重试其他三类。你还可以使用 SDK 中间件或自己的重试机制。

面向合法安全工作的 Cyber Verification Program 将很快扩展，纳入 Sonnet 5.5。

## 可用性 {#availability}

Claude Sonnet 5.5 现已在以下平台上线。在开发者平台上，请使用以下模型 ID：

- Claude API，即 `claude-sonnet-5-5`
- Amazon Bedrock，即 `anthropic.claude-sonnet-5-5`
- Claude Platform on AWS，即 `claude-sonnet-5-5`
- Google Cloud，即 `claude-sonnet-5-5`
- Microsoft Foundry，即 `claude-sonnet-5-5`，仅限 Global Standard 部署

### 在 Claude Code 中 {#in-claude-code}

从 Claude Code v2.1.284（Agent SDK for TypeScript v0.3.284 或更高版本）开始，`sonnet` 别名在 Claude API 上解析为 Sonnet 5.5。它默认以 `medium` effort 运行，并原生支持 1M 上下文窗口。在 Claude Code 中，无法为 Sonnet 5.5 关闭 thinking，而 effort 决定模型的思考量。Sonnet 5.5 没有 fast mode。`default` 模型仍是 Opus 5.5，因此对于范围明确的任务，可使用 `/model sonnet` 切换。

希望大家喜欢试用 Sonnet 5.5，也一如既往欢迎随时分享反馈。