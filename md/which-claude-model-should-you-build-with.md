# 应该使用哪个 Claude 模型进行开发？Fable、Opus、Sonnet 还是 Haiku

选择哪款 Claude 模型、它们的费用是多少，以及如何搭配使用。

- Author: Addy Osmani（技术团队成员）
- Published: 2026-11-09
- URL: <https://claude.dev/blog/which-claude-model-should-you-build-with/>

---

当前 Claude 产品线包含四款已正式提供的模型：Claude Haiku 5.5、Claude Sonnet 5.5、Claude Opus 5.5 和 Claude Fable 5.2。Claude Mythos 5.2 是我们在网络安全和生命科学研究方面能力最强的模型，可通过我们的验证计划获得。

如果你基于 Claude Platform 开发，或使用 [Claude Code](https://claude.com/product/claude-code) 工作，可能会想知道常见任务该选择哪个模型。本文将帮助你回答这个问题，并说明如何权衡取舍。

[视频：一张小巷照片，由 Claude Haiku 5.5、Sonnet 5.5、Opus 5.5 和 Fable 5.2 用代码渲染。每张图像都是模型编写的一个 Python 程序，并调用它自己也编写的绘图引擎，展示从第一层到最终完成的过程。演示：Lance Martin。](../media/which-claude-model-should-you-build-with/c5d7df0a1f47ff734b6d8c6e050bbb99217ca37684b34f154e6939b14c06c99d.mp4) — 一张夜晚狭窄小巷的照片，旁边是由 Haiku 5.5、Sonnet 5.5、Opus 5.5 和 Fable 5.2 用代码生成的四种渲染效果，每一种都从第一层逐步构建到完成。

## TL;DR {#tldr}

简而言之，在 Opus 5.5 上开展大多数工作时，都应从其默认工作量级别 `medium` 开始。

它之所以是 Claude Code 的默认模型，是有原因的：其每个输入和输出 token 的成本只有 Fable 5.2 的一半，而且对于大多数编码和知识工作，我们都建议从这个模型入手。

从那时起：

- 对于范围界定清晰的日常工作，可切换到 Sonnet 5.5，例如修复 bug 或按规格说明开发功能。不过，规范清晰并不意味着就应该使用 Sonnet。迁移或性能优化可能有清晰的规范，但仍然足够困难，需要使用 Opus 5.5；如果是其中规模很大的任务，则使用 Fable 5.2。
- 对于最简单的、大批量工作，可进一步切换到 Haiku 5.5，例如分类、路由和抽取。Haiku 5.5 也很适合与子代理一起使用，处理更大型模型的辅助任务。
- 对于编程、金融和科学领域中最具挑战性的技术项目，则应升级使用 Claude Fable 5.2。当 Opus 5.5 在 `high` 下仍然不够用时，也应升级使用；或者用于[长时间无人值守运行](../posts/safely-scaling-multi-agent-teams-with-fable-5-2/)。

在换模型之前，先尝试调整你的推理投入级别。对于成本和能力而言，这是一个更精细的调节旋钮。超过 `high` 后，再提高一级推理投入的成本可能就与换用更大的模型相当，因此应在自己的实际任务上对两者进行比较。如果已经超过 `high`，不妨改为在较低推理投入下测试更高一档的模型。相反，降低一级也可能让你以更低的成本获得所需结果。

当模型需要更长时间思考、调用更多工具或进行更多自我检查时，提高思考强度会有所帮助。但请记住，这也会增加延迟。此外，提升到更高的思考强度并不会赋予模型它原本不具备的知识或技能。要做到这一点，你仍然需要升级到更高一档的模型。

## 按任务选择模型 {#pick-a-model-by-task}

| 任务 | 起始模型 | 起始推理强度 | 原因 |
| --------------------------------------------------------------------------------- | --------------------------------------------------- | ------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 日常工程开发和调试。跨多个 PR 的功能开发 | Opus 5.5 | `medium`（默认），然后 `high` | 在成本与能力之间取得平衡，适合日常任务。 |
| 分类、路由、打标和大批量抽取 | Haiku 5.5 | `medium`（默认） | 在该模型系列中成本和延迟最低。 |
| 用于搜索文件、读取日志或做总结的子代理 | Haiku 5.5 或 Sonnet 5.5 | 模型的默认设置 | 错误答案很容易识别，而需要判断的部分仍由主模型负责。 |
| 聊天和交互式会话 | Sonnet 5.5（或用于大量简单聊天的 Haiku 5.5） | `low` 或 `medium` | Sonnet 5.5 速度很快，尤其是在 `low` 或 `medium` 推理强度下。 |
| 范围明确的编码任务，例如修复 bug、功能迭代和规格驱动的工作 | Sonnet 5.5 | `medium`，难度更高时再 `high` | 它能很好地处理范围明确的任务，token 价格只有 Opus 5.5 的一半。 |
| 日常文档、幻灯片和电子表格 | Sonnet 5.5 | `high`（默认；在 Claude Code 中为 `medium`） | 它迭代速度快，且对设计有很强的判断力。对于复杂的财务模型，或基于大量原始素材整理的文档，建议从 Opus 5.5 开始。 |
| 需要反复执行的智能体任务，例如调查、审查或起草 | Sonnet 5.5 | `medium` | 定义清晰且重复执行的任务很少需要更大的模型。 |
| 计算机使用和视觉密集型工作流 | Opus 5.5 | `medium` | 这类运行会围绕大量截图和图像进行长时间的智能体循环，正是 Opus 5.5 专为处理的长时间智能体工作。 |
| 大型重构和迁移、架构规划，以及管理大量子代理 | Fable 5.2 | `medium`，然后 `high`（API 默认值为 `high`） | 它是 Anthropic 目前在技术领域能力最强的正式可用模型。 |
| 深度研究，以及科学或定量分析 | Fable 5.2 | `medium`，然后 `high`（API 默认值为 `high`） | 它专为编程、金融和科学领域中最困难的技术项目而打造。 |
| 你还不确定时 | Opus 5.5 | `medium`（默认） | Claude Code 在 Pro、Max、Ultra、Team、Enterprise 和 Anthropic API 上默认使用它，平台文档也推荐将其作为起点。 |

## 四个模型并排对比 {#the-four-models-side-by-side}

|                                                                                      | Haiku 5.5                                                            | Sonnet 5.5                                                      | Opus 5.5                                               | Fable 5.2                                     |
| ------------------------------------------------------------------------------------ | -------------------------------------------------------------------- | --------------------------------------------------------------- | ------------------------------------------------------ | --------------------------------------------- |
| **适用场景**                                                                        | 高吞吐量、成本敏感型任务                                            | 快速、可靠地协助范围明确的任务                                 | 我们日常处理复杂编码和知识工作的主力模型             | 最具挑战性的开放式技术工作                   |
| **相对延迟**                                                                        | 最快                                                                | 快                                                              | 中等                                               | 中等                                      |
| **输入 / 输出（每百万 token）**                                                     | 提示词不超过 100K token 时为 $0.10 / $0.50，超过 100K 时为 $0.50 / $2.50 | $2 / $10                                                        | $4 / $20                                               | $8 / $40                                      |
| **缓存读取（每百万 token）**                                                        | 不超过 100K 时为 $0.01，超过 100K 时为 $0.05                         | $0.10                                                           | $0.20                                                  | $0.20                                         |
| **上下文窗口**                                                                      | 1M token                                                            | 1M token                                                       | 1M token                                              | 1M token                                     |
| **最大输出**                                                                        | 128K token                                                          | 128K token                                                     | 128K token                                            | 128K token                                   |
| **API 上的 thinking**                                                               | 自适应，默认开启，且可关闭                                          | 自适应，默认开启；`between_tools` 跳过前置思考                  | 自适应，始终开启                                      | 自适应，始终开启                             |
| **API 上的默认 effort**（Claude Code 可能不同；`/effort status` 显示你当前的设置） | `medium`                                                             | `high`（Claude Code 中为 `medium`）                                | `medium`                                               | `high`（Claude Code 中为 `medium`）              |
| **Fast mode**                                                                       | 否                                                                  | 否                                                              | 是                                                    | 是                                           |

价格为 Claude API 标价。有关基准测试结果，请参阅 [Fable 5.2 页面](https://www.anthropic.com/claude/fable)。

[视频：Claude Fable 5.2、Opus 5.5、Sonnet 5.5 和 Haiku 5.5 各自构建同一个作品集网站，并排展示。演示：Addy Osmani。](../media/which-claude-model-should-you-build-with/fbb65d6e837fa666cd299a517960de215dab52aaf70d4a59f654d8164383d4c7.mp4) —— Fable 5.2、Opus 5.5、Sonnet 5.5 和 Haiku 5.5 构建的四个作品集网站，并排展示。

## 权衡取舍 {#the-trade-offs}

在模型之间做选择时，你实际上是在进行权衡取舍。例如，选择更大的模型，意味着优先获得能力，而牺牲延迟。这些就是需要仔细考虑的主要取舍。

### 能力与每完成一项任务的成本 {#capability-and-cost-per-finished-task}

一般来说，规模更大的模型每个 token 的成本更高，能力也更强，但成本与能力之间的这种权衡在任务层面并非普遍成立。

更高的每 token 价格并不总是意味着更高的每项任务成本，也不总是意味着更好的结果。正如我们在[投入精力](../posts/spending-your-effort/)中所示，在 Anthropic 的 Terminal-Bench 3.0 评测运行中，上一代 Fable 5.1 在 `max` 价位下得分为 58.0%，而 Opus 5.5 在 `high` 价位下得分为 58.9%，且 token 用量仅为前者的一半。

在最困难的任务上，价格差距可能会缩小。在 FrontierCode 2.0 上，Fable 5.2 在 `high` 下的得分与 Opus 5.5 在 `max` 下大致持平（45.3% 对 45.5%），而每项任务的成本大约只有后者的一半。因此，在困难任务上把 Opus 5.5 提升到 `high` 以上之前，可以先试试 Fable 5.2。对于日常工作，Opus 5.5 在 `medium` 下仍然是首选起点。基准测试结果见[发布公告](https://www.anthropic.com/claude-fable-and-mythos-5-2)。

不过，Claude Platform 的 [成本与智能水平测量](https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence) 也显示出小模型的局限。这类模型通常擅长处理输出可核验的大规模任务，而不太适合较长的智能体循环。

在比较两个模型时，除了核算典型任务的成本，也要核算任务集中最难任务的成本，因为最难任务通常占据大部分开销。在一个包含 20 道题的搜索基准测试中，仅两道题就占了 43% 的开销。

[视频：Fable 5.2 展示游戏引擎如何构建世界。它以十六种风格绘制同一个 3D 场景，从线框和像素艺术到光线追踪，并标注每种技术。Dan Fein 演示。](../media/which-claude-model-should-you-build-with/256138a2f0c93acabc4e4c891626530d7df56bf9eca51b6a9b92b100b7af3ccd.mp4) — 一个 3D 湖畔场景以十六种渲染风格重新绘制，从线框和像素艺术到光线追踪。

### 延迟与准确率的权衡 {#latency-against-accuracy}

更快的配置完成得更早，但可能遗漏更多。在选择模型和投入级别之前，先想清楚用户能等待多久。对于用户需要等待的回复，建议从 Sonnet 5.5 的 `low` 或 `medium` 级别开始。

新一代模型往往比前代模型更快。Fable 5.2 生成输出的速度最高比 Fable 5.1 快 30%。Sonnet 5.5 的运行速度比 Sonnet 5 快 30%。

effort 级别与延迟大致呈正相关。判断准确率提升是否值得额外延迟。例如，在 SWE-bench Pro 上，Opus 5.5 在 `medium` 下的得分比 `high` effort 设置低约 2.5 分，成本约为后者的 70%。在 `low` 下，它的得分低约 8 分，成本约为三分之一。在 `xhigh` 下，它比 `high` 得分高约 1.4 分，代价是成本达到 `high` 的 2.5 倍。

通常，与调整投入程度相比，提供一种自我验证手段更具成本效益，且增加的延迟更少。当模型不足以胜任某项任务时，请按顺序执行以下步骤：

1. 通过测试、构建或调用端点的脚本，检查模型是否能够[验证自身工作](../posts/how-the-claude-code-team-thinks-about-verification/)。
2. 将投入程度提高一级。
3. 切换到下一档更高级的模型，并从低于你在使用较小模型时所用的投入级别开始。

如果你能自动检查结果，就先用低档运行所有任务，只将失败项用高档重新运行。在同一个 SWE-bench Pro 子集上，Opus 5.5 在 `low` 下运行、失败项在 `high` 下重跑时，通过率约为 97%，每项约 $0.17；相比之下，所有任务都在 `high` 下运行时，通过率为 95.3%，每项约 $0.29。

如果你需要同一模型更快地回复，可以付费提升速度，而不必牺牲能力。在 Claude API 上，Opus 5.5 和 Fable 5.2 都提供 [快速模式](https://platform.claude.com/docs/en/build-with-claude/fast-mode)，以更高的价格提供更高的输出速度。

### 上下文与成本的权衡 {#context-against-cost}

当前一代的每个模型都拥有 100 万 token 的上下文窗口。大上下文有助于模型完成任务，但每一轮都会产生费用，因为每一轮都会重新发送它。话虽如此，[在长时间运行中，你的大部分输入费用都按缓存读取计费](https://claude.com/blog/claude-opus-5-5-built-for-coding-sessions-that-use-more-context)。

Opus 5.5 的缓存读取费用为每百万 token 0.20 美元，Sonnet 5.5 为 0.10 美元。Fable 5.2 的费用同样是 0.20 美元，因此在一次长时间且大量依赖缓存的运行中，Fable 与 Opus 之间的差距归结到未缓存的输入和输出上；在这些部分，Fable 每 token 的费用是 Opus 的两倍。

在 [Opus 5.5 上一个任务的成本](../posts/what-a-task-costs-on-opus-5-5/) 中，单轮的缓存读取成本在 150K token 上下文下约为 $0.03。在 20K token 下约为 $0.004。

由此可以得到一个启示：主模型越大，精简的主上下文就越重要。把昂贵模型的上下文留给决策，让更便宜的子代理去做冗长的阅读工作。

Haiku 5.5 是唯一一个 token 价格随提示词长度变化的模型。最多 100K 个 token 的提示词按较低档计费，超过 100K 的提示词则按该费率的五倍计费。即便进入长提示词档位，其成本也只有 Sonnet 5.5 每 token 价格的四分之一。因此，Haiku 5.5 在短提示词场景中最划算，此时其成本仅为 Sonnet 5.5 输入价格的二十分之一。

当每次调用都需要长提示词时，应将 Haiku 5.5 与 Sonnet 5.5 按每个已完成任务的成本进行比较，而不是按标价。

## 混合使用模型 {#mixing-models}

[视频：一个项目，四个模型，各负责一类工作。Claude Fable 5.2 将一家在线商店从 JavaScript 迁移到 TypeScript，Opus 5.5 构建月度订阅功能。Sonnet 5.5 撰写商品页面，Haiku 5.5 分类整理客户消息。Fable 5.2 的新代码合入后，Opus 5.5 开始开发其功能。Dan Fein 演示。](../media/which-claude-model-should-you-build-with/c8e9be266023661b9979d9af80bb8bc3e45766be6f55eb6726c788217b64e6d7.mp4) — 一家由四个模型同时构建的在线咖啡店：Fable 5.2 将代码迁移到 TypeScript，Opus 5.5 构建订阅功能，Sonnet 5.5 撰写商品页面，Haiku 5.5 分类整理客户消息。

### 在自然断点处切换 {#switch-at-a-natural-break}

提示缓存归属于创建它的模型。在新模型上的第一轮需要为整段对话支付缓存写入费用。为了让这一轮的输入更短，可以先在 Claude Code 中运行 `/compact`，或者用一个简短的书面计划开启新会话。在 API 上，请用截至目前工作的摘要而不是完整历史来开启新模型的对话。

每个思考块都会记录生成它的模型，而每个模型只会读取某些其他模型的思考块。在 Claude API 和 Claude Models on Google Cloud（Google managed）上，Opus 5.5 会读取 Sonnet 5.5 和 Haiku 5.5 的思考块。Sonnet 5.5 会读取 Haiku 5.5 的思考块。Fable 5.2 会读取 Opus 5.5、Sonnet 5.5 和 Haiku 5.5 的思考块。在 Claude API 上，Fable 5.1 会读取 Opus 5.5 的思考块。

向下切换到较低层级会丢失先前的推理过程，因为模型永远不会读取其上层级模型的思考块。其他移动方式也可能导致这种情况。当新模型无法读取先前模型的思考块时，API 会丢弃这些块，请求仍会成功。随后，新模型会在没有这些推理信息的情况下继续处理。

[保留的思考过程](https://platform.claude.com/docs/en/build-with-claude/preserved-thinking) 列出了每一种情况。从 Fable 5.2 切换到任何其他正式可用的模型，都会丢失其推理过程。

### 让子代理使用更小的模型 {#put-subagents-on-smaller-models}

[子代理在自己的上下文窗口中运行](https://claude.com/resources/articles/subagents-in-claude-code)，并返回一份摘要。你需要按其运行所用模型的费率支付其 token 费用。在 Claude Code 中，可以在子代理的定义中设置 `model: haiku` 或 `model: sonnet`。`CLAUDE_CODE_SUBAGENT_MODEL` 环境变量会为未指定模型的子代理设置默认值。

将其保存为 `.claude/agents/log-reader.md`：

```markdown
---
name: log-reader
description: Reads test output and logs, and reports each failing case. Use after a test run.
tools: Read, Grep, Glob, Bash
model: haiku
---

Read the logs you're given. For each failure, report the file, the test name and the first error line. Don't edit any files.
```

把小模型用在错误很容易被发现的任务上，比如查找文件、运行测试和读取日志。把代码修改和需要判断的任务交给主模型。如果小模型误读了搜索结果，主模型就可能打开错误的文件，并在上面浪费 token。

[视频：观众请求显示某个图层，例如高程、骑行路线、雾或温度。Opus 5.5 负责规划任务，并行的 Haiku 5.5 子智能体在共享地图上绘制各自的部分。温度仅作示意，雾效只是氛围呈现，并非预报。地图数据 © OpenStreetMap 贡献者；高程数据来自 USGS 3DEP 激光雷达。由 Lance Martin 演示。](../media/which-claude-model-should-you-build-with/950d272911f41476f75100a3b79841d819cb624f5a702082e58e46bae75d3557.mp4) —— 一张旧金山要塞区地图。输入的“高程”“骑行路线”“雾”和“温度”请求分别会在侧边面板中展开为一组 Haiku 5.5 子智能体，它们将各自负责的部分绘制到地图上。

在当前版本的 Claude Code 中，内置的 Explore 子代理会使用你当前会话的模型运行，而不是始终使用 Haiku。在 Claude API 上，该模型最高为 Opus。为了降低探索成本，可以定义一个名为 `Explore` 的自定义子代理，并配置 `model: haiku`。你可以使用 `ANTHROPIC_DEFAULT_HAIKU_MODEL` 固定 `haiku` 别名所使用的模型。

在 Anthropic API 上，`haiku` 别名现在解析为 Haiku 5.5，这需要 Claude Code v2.1.293 或更高版本。在 Amazon Bedrock、Google Cloud、Microsoft Foundry 和 Claude Platform on AWS 上，它仍解析为 Haiku 4.5。Claude Code 的[模型配置](https://code.claude.com/docs/en/model-config)文档提供了详细信息。

Claude Code 也有 `opusplan` 这个别名；使用该别名时，会在计划模式下用 Opus 制定计划，然后用 Sonnet 执行该计划。这会让你的代码编辑由 Sonnet 来完成。上面的建议则相反：它让代码编辑仍由主模型完成，只把那些出错也容易被发现的工作交给较小的模型。在将其作为默认选择之前，先在你自己的任务上评估 `opusplan`。

### 将艰难决策上报给顾问 {#escalate-hard-decisions-to-an-advisor}

[advisor 工具](https://platform.claude.com/docs/en/agents-and-tools/tool-use/advisor-tool)（beta）将更快、更便宜的 executor 模型与能力更强的 advisor 模型搭配使用。executor 负责执行任务，并可在执行过程中向 advisor 寻求指导。大多数 token 按 executor 的费率计费。只有在 advisor 能补上 executor 不具备的能力，并且 executor 请求建议时，advisor 才会提供帮助；而在低 effort 下，executor 请求建议的频率更低。

可能带来收益的场景：大多数轮次都是常规操作的智能体式工作。该平台的成本指南持谨慎态度：在其顾问表中的四种配对里，没有一个明确优于单独使用执行器；而且，只有在执行器主动咨询顾问时，顾问才能发挥作用。先测量执行器的咨询率。检查你的执行器接受哪些顾问。例如，Sonnet 5.5 执行器接受 Fable 5.2、Opus 5.5、Opus 5 和 Sonnet 5.5，而 Fable 5.2 执行器只接受 Fable 5.2 或 Mythos 5.2。

增益有限之处：其中一种组合是，在 `high` 下由 Opus 5.5 担任执行器、Fable 5.1 担任顾问，参与一项内部编码基准测试。它取得了 90.1% 的成绩，每次尝试花费 2.92 美元。这比在 `high` 下单独使用 Opus 5.5 高出 1.7 个百分点，但成本约为其 2.1 倍。这样幅度的提升已接近多次运行间噪声的边缘，也大致就是提高 effort 本可能换来的收益。

### 将批量工作委派给成本更低的执行者 {#delegate-bulk-work-to-cheaper-workers}

上文介绍的 Subagents 会在一个主模型保持主线推进的同时处理旁支任务。这种模式适用于规模超出单个上下文窗口的工作。顶级模型负责统筹，拆分任务，将各个部分并行交给多个成本更低的工作模型，再合并返回的结果。在一个覆盖约 2200 万 token 源代码的内部缺陷搜索基准测试中，由 Opus 5.5 担任主导模型、Sonnet 5.5 担任工作模型（最多同时 25 个）的方案，比 Opus 5.5 单独以默认 effort 运行时成本低约三分之一，得分大致相同。

在 Claude Platform 上，Claude Managed Agents 中的[多智能体编排](https://platform.claude.com/docs/en/managed-agents/multiagent-orchestration)会为你提供一个协调智能体和一组工作智能体。对于单条由相互依赖步骤组成的链，或能放进单个上下文窗口的工作，可以跳过这种方式；在这类场景中，规划和合并的开销超过了它们带来的收益。[何时将子智能体并入主智能体循环](https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop)介绍了什么时候单个智能体循环优于一组子智能体。

## 迁移前检查兼容性 {#check-compatibility-before-migrating}

模型选择主要取决于能力和成本，但并非总能只改一下模型名称、其他什么都不动。当前所有模型都支持工具使用和图像输入，但在将一个请求从一个模型迁移到另一个模型之前，仍有一些差异需要测试。

- **Fable 5.2 将保留 thinking 功能扩展到每个 API 账户。** 只要 Fable 5.2 thinking 块之前的任何内容发生变化，包括系统提示词、工具或较早的消息，API 就会返回 400 错误拒绝该请求，除非你选择删除受影响的 thinking。如果你通过 Claude Code、Claude Agent SDK 或 [Claude Managed Agents](https://claude.com/platform/claude-managed-agents) 构建请求，则无需做任何更改。如果你自己的代码会修改消息历史记录，请让其保持仅追加，并在切换前进行测试。
- **Thinking。** Opus 5.5 和 Fable 5.2 始终启用 thinking，关闭 thinking 的请求会返回错误。Sonnet 5.5 默认启用 thinking，`between_tools` 会将 thinking 限制在工具调用之间的间隙。Haiku 5.5 默认启用 thinking，你可以在 `high` effort 或更低级别下关闭 thinking。对于所有这些模型，请通过 `type` 读取内容块，因为响应可能以 thinking 块开头。
- **强制工具使用。** 在 Sonnet 5.5、Opus 5.5 和 Fable 5.2 上，将 `tool_choice` 设置为 `any` 或 `tool` 会返回 400 错误。改为发送 `auto`，将工具标记为 `strict: true`，并在提示词中说明何时使用它。
- **计算机使用。** Opus 5.5、Sonnet 5.5、Haiku 5.5 和 Fable 5.2 仅支持在 Claude API 和 Claude Models on Google Cloud (Google managed) 上通过 `computer_toolset_20260801` 工具集实现计算机使用功能。
- **从 Haiku 4.5 迁移到 Haiku 5.5。** 将 `budget_tokens` 替换为 effort 级别，并移除 `temperature`、`top_p` 和 `top_k` 的非默认值，它们会返回 400 错误。让 `messages` 以用户轮次结束，因为最后是供模型继续的助手轮次也会返回 400 错误。
- **安全回退。** Opus 5.5、Sonnet 5.5 和 Fable 5.2 会运行安全分类器，这些分类器最常标记网络安全和生物学内容。在 Claude Code 中，被标记的请求可能会改在较旧模型上重新运行，会话记录中的提示会告诉你是哪一个模型。Fable 5.2 沿用 Fable 5.1 使用的回退模型。被标记的网络安全请求会回退到 Opus 4.8，被标记的生物学请求会回退到 Opus 5。

如果一个系统运行多个模型，就按其中最严格的模型来构建每个请求：让历史记录保持仅追加，发送 `tool_choice: auto` 时附带严格的工具定义，通过 `type` 读取内容块，并以足够精确的措辞编写提示词和工具描述，让最严格按字面解释的模型也能正确理解。这样，某个步骤就可以在不同层级之间上下调整，而无需修改代码。当路由规则很简单时，例如每种步骤类型对应一个模型，就让代码来选择模型，而不要让模型来选择。

## 衡量自己的工作 {#measure-on-your-own-work}

像上文中的 SWE-bench Pro 和 Terminal-Bench 分数这样的公开结果，可以帮你确定一个起始模型。然后，在最终选定之前，用你自己的任务测试这些候选模型。

1. 抽取一批真实任务样本。为每项任务编写结果校验，例如通过的测试、已关闭的工单或正确的行数。
2. 让每个候选模型在两到三个投入级别下运行，每次都在各自独立的会话中进行，以免各次运行共享缓存。从每个响应的 `usage` 字段记录每项已完成任务的成本。
3. 绘制得分与支出的关系图。只有当多模型配置在该图上优于所有单模型点时，才保留它。
4. 在正式切换之前，先让胜出方案在一部分真实流量上以影子模式运行。

要在 Claude Code 中快速检查一下，可以通过 `/model` 在两个模型上运行待办列表中的一个任务，并比较 `/usage` 报告的结果。

## 了解更多 {#learn-more}

- [使用 Claude Sonnet 5.5 构建应用](../posts/building-with-claude-sonnet-5-5/) 介绍了何时选择 Sonnet 而非 Opus，以及定价、迁移和调优。
- [在 Claude 和 Claude Code 中充分发挥 Opus 5.5 的作用](../posts/getting-the-most-out-of-opus-5-5/) 介绍了如何向 Opus 5.5 发出提示以及如何引导长时间运行任务。
- [在 Opus 5.5 上执行任务的成本](../posts/what-a-task-costs-on-opus-5-5/) 分析了 effort、模型选择和 subagents 对成本的影响。
- 在 Claude 博客上，[为你的使用场景选择最佳 Claude 模型](https://claude.com/blog/claude-models-explained-choosing-the-best-model-for-your-use-case) 和 [在 Claude Code 中选择模型和 effort level](https://claude.com/blog/claude-model-and-effort-level-in-claude-code) 有更深入的讨论。
- 在文档中，请参阅 [选择模型](https://platform.claude.com/docs/en/about-claude/models/choosing-a-model)、[优化成本与智能水平](https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence)、[Effort](https://platform.claude.com/docs/en/build-with-claude/effort)、Claude Code [模型配置](https://code.claude.com/docs/en/model-config) 和 [subagents](https://code.claude.com/docs/en/sub-agents)。