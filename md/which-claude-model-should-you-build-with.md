# 该用哪个 Claude 模型来构建？Fable、Opus、Sonnet 还是 Haiku

该选哪个 Claude 模型、它们要多少钱，以及如何把它们搭配起来用。

- 作者：Addy Osmani（技术团队成员）
- 发布于：2026-11-09
- URL：<https://claude.dev/blog/which-claude-model-should-you-build-with/>

---

目前 Claude 产品线有四个全面可用的模型：Claude Haiku 5.5、Claude Sonnet 5.5、Claude Opus 5.5 和 Claude Fable 5.2。Claude Mythos 5.2 是我们在网络安全和生命科学研究方面能力最强的模型，通过我们的验证计划提供。

如果你在 Claude Platform 上构建，或者在 [Claude Code](https://claude.com/product/claude-code) 里工作，可能会想知道常见任务该用哪个模型。本文帮你回答这个问题，并说明如何权衡。

[视频：同一张小巷照片，分别由 Claude Haiku 5.5、Sonnet 5.5、Opus 5.5 和 Fable 5.2 用代码渲染。每张图都是模型写出的 Python 程序，调用它自己写的绘图引擎，从第一层展示到完成。演示：Lance Martin。](https://claude.dev/media/c5d7df0a1f47ff734b6d8c6e050bbb99217ca37684b34f154e6939b14c06c99d.mp4) —— 一张夜晚狭窄小巷的照片，旁边是 Haiku 5.5、Sonnet 5.5、Opus 5.5 和 Fable 5.2 用代码做的四个渲染版本，每个都从第一层逐步搭到完成。

## 太长不看 {#tldr}

简单来说：大多数工作都应该从 Opus 5.5 的默认 effort 级别 `medium` 开始。

它成为 Claude Code 默认模型是有原因的。它的输入和输出词元价格只有 Fable 5.2 的一半，也是我们推荐大多数编码和知识工作起步用的模型。

在此基础之上：

- 对范围清晰的日常工作，比如修 bug 或按规格做功能，降到 Sonnet 5.5。不过，规格清楚并不意味着就该用 Sonnet。一次迁移或性能优化即使规格清楚，也可能难到需要用 Opus 5.5；大工程则要用 Fable 5.2。
- 对最简单的、量大面广的工作，比如分类、路由和抽取，再降到 Haiku 5.5。Haiku 5.5 也适合给围绕更大模型做旁支任务的子智能体使用。
- 对编码、金融和科学领域最难的技术项目，升到 Claude Fable 5.2。当 Opus 5.5 在 `high` 仍然不够时，或者面对[长时间无人值守运行](https://claude.dev/blog/safely-scaling-multi-agent-teams-with-fable-5-2/)时，也要升级。

在换模型之前，先试试调 effort 级别。它对成本和能力的调节更精细。超过 `high` 后，再升一级 effort 的成本可能和换更大模型一样，所以要在你自己的任务上把两者都比一比。如果你已经超过 `high`，不如试试用更低 effort 的下一档模型。反过来，降一级也能以更低的费率拿到你要的结果。

当模型需要想得更久、调用更多工具，或者多检查自己的工作时，更高 effort 会有帮助。但请记住，它也会增加延迟。另外，升 effort 不会给模型带来它本来没有的知识或技能。那需要你升级模型。

## 按任务选模型 {#pick-a-model-by-task}

| 任务 | 起步模型 | 起步 effort | 原因 |
| ---- | -------- | ----------- | ---- |
| 日常工程与调试，跨多个 PR 的功能工作 | Opus 5.5 | `medium`（默认），然后 `high` | 日常任务在成本与能力之间取得平衡。 |
| 分类、路由、打标和大量抽取 | Haiku 5.5 | `medium`（默认） | 模型家族里成本和延迟最低。 |
| 搜索文件、读日志或做摘要的子智能体 | Haiku 5.5 或 Sonnet 5.5 | 模型默认值 | 错误答案很容易被发现，判断权反正握在主模型手里。 |
| 聊天和交互式会话 | Sonnet 5.5（量大且简单聊天用 Haiku 5.5） | `low` 或 `medium` | Sonnet 5.5 很快，尤其在 `low` 或 `medium` effort 下。 |
| 范围明确的编码，如修 bug、功能迭代和规格驱动的工作 | Sonnet 5.5 | `medium`，难任务再 `high` | 它能以 Opus 5.5 一半的词元价格，很好地处理有范围的任务。 |
| 日常文档、幻灯片和表格 | Sonnet 5.5 | `high`（默认；Claude Code 里是 `medium`） | 迭代快，设计眼光也强。对复杂财务模型，或基于一大堆源材料做的文档，从 Opus 5.5 开始。 |
| 反复运行的智能体任务，如调查、审查或起草 | Sonnet 5.5 | `medium` | 定义清晰、重复的任务很少需要更大的模型。 |
| 计算机使用和重度依赖视觉的工作流 | Opus 5.5 | `medium` | 这类运行是围绕大量截图和图片的长智能体循环，正是 Opus 5.5 为之打造的那类长时智能体工作。 |
| 大型重构与迁移、架构规划，以及带领大量子智能体 | Fable 5.2 | `medium`，然后 `high`（API 默认是 `high`） | 它是 Anthropic 在技术方向上能力最强的全面可用模型。 |
| 深度研究，以及科学或定量分析 | Fable 5.2 | `medium`，然后 `high`（API 默认是 `high`） | 它专为编码、金融和科学领域最难的技术项目打造。 |
| 你还不确定 | Opus 5.5 | `medium`（默认） | Claude Code 在 Pro、Max、Ultra、Team、Enterprise 和 Anthropic API 上默认用它，平台文档也推荐它作为起点。 |

## 四个模型并排看 {#the-four-models-side-by-side}

|  | Haiku 5.5 | Sonnet 5.5 | Opus 5.5 | Fable 5.2 |
| - | --------- | ---------- | -------- | --------- |
| **为谁打造** | 量大、成本敏感的任务 | 对范围明确任务的快速、得力帮助 | 我们处理复杂编码与知识工作的日常主力 | 最有野心、最开放的技术工作 |
| **相对延迟** | 最快 | 快 | 中等 | 中等 |
| **每百万词元输入／输出** | 10 万词元以内 $0.10 / $0.50，以上 $0.50 / $2.50 | $2 / $10 | $4 / $20 | $8 / $40 |
| **每百万词元缓存读取** | 10 万以内 $0.01，以上 $0.05 | $0.10 | $0.20 | $0.20 |
| **上下文窗口** | 100 万词元 | 100 万词元 | 100 万词元 | 100 万词元 |
| **最大输出** | 128K 词元 | 128K 词元 | 128K 词元 | 128K 词元 |
| **API 上的思考** | 自适应，默认开启，可以关掉 | 自适应，默认开启；`between_tools` 跳过前置思考 | 自适应，始终开启 | 自适应，始终开启 |
| **API 默认 effort**（Claude Code 可能不同；`/effort status` 显示你的设置） | `medium` | `high`（Claude Code 里是 `medium`） | `medium` | `high`（Claude Code 里是 `medium`） |
| **快速模式** | 否 | 否 | 是 | 是 |

价格是 Claude API 标价。基准结果请看 [Fable 5.2 页面](https://www.anthropic.com/claude/fable)。

[视频：Claude Fable 5.2、Opus 5.5、Sonnet 5.5 和 Haiku 5.5 各自搭同一个作品集网站，并排展示。演示：Addy Osmani。](https://claude.dev/media/fbb65d6e837fa666cd299a517960de215dab52aaf70d4a59f654d8164383d4c7.mp4) —— Fable 5.2、Opus 5.5、Sonnet 5.5 和 Haiku 5.5 搭出的四个作品集网站，并排展示。

## 权衡 {#the-trade-offs}

在模型之间选择时，你是在做权衡。比如选更大的模型，就是拿延迟换能力。以下是需要想清楚的主要权衡。

### 能力与每个已完成任务的成本 {#capability-and-cost-per-finished-task}

一般来说，更大的模型每个词元更贵、能力更强，但成本与能力的权衡在任务层面并不总是成立。

更高的单价并不总意味着每个任务成本更高，或结果更好。正如我们在[《如何分配你的精力》](https://claude.dev/blog/spending-your-effort/)里展示的，在 Anthropic 跑的 Terminal-Bench 3.0 上，上一代 Fable 5.1 在 `max` 得分 58.0%，而 Opus 5.5 在 `high` 用一半词元拿到 58.9%。

在最难的工作上，价格差距可能缩小。在 FrontierCode 2.0 上，Fable 5.2 在 `high` 的得分大致与 Opus 5.5 在 `max` 持平（45.3% 对 45.5%），而每个任务成本大约只有一半。所以在难任务上把 Opus 5.5 升过 `high` 之前，先测测 Fable 5.2。日常工作里，Opus 5.5 在 `medium` 仍是起点。基准结果见[发布文章](https://www.anthropic.com/claude-fable-and-mythos-5-2)。

不过，Claude Platform 的[成本与智能度量](https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence)也显示了小模型的局限。这类模型通常在输出可检查的、量大的工作上表现良好，而不太适合长智能体循环。

比较模型时，要把你任务集里最难的题和典型题一起算价，因为最难的任务占了大部分开销。在一个 20 题的搜索基准里，两道题就占了 43% 的花费。

[视频：Fable 5.2 展示一个游戏引擎如何搭出一个世界。它把一个 3D 场景用十六种风格画出来，从线框、像素艺术到光线追踪，并标出每种技术。演示：Dan Fein。](https://claude.dev/media/256138a2f0c93acabc4e4c891626530d7df56bf9eca51b6a9b92b100b7af3ccd.mp4) —— 一个 3D 湖边场景被重画成十六种渲染风格，从线框、像素艺术到光线追踪。

### 延迟对准确率 {#latency-against-accuracy}

更快的配置完成得更早，但可能漏得更多。选模型和 effort 级别前，先想清楚一个人能等多久。对人要等的回复，从 Sonnet 5.5 的 `low` 或 `medium` 开始。

新一代模型往往比前代更快。Fable 5.2 生成输出最多比 Fable 5.1 快 30%。Sonnet 5.5 比 Sonnet 5 快 30%。

effort 级别和延迟大致正相关。判断准确率的提升是否值这些额外延迟。比如在 SWE-bench Pro 上，Opus 5.5 在 `medium` 得分比 `high` 低约 2.5 分，但成本只有 `high` 的约 70%。在 `low` 时低约 8 分，成本约为三分之一。在 `xhigh` 时高约 1.4 分，成本是 `high` 的 2.5 倍。

很多时候，提供自我验证的手段，比改 effort 级别更划算，延迟也更小。当模型对某个任务还不够好时，按顺序做这些事：

1. 检查模型能否[验证自己的工作](https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/)：用测试、构建，或调用端点的脚本。
2. 把 effort 升一级。
3. 换到下一档模型，并从比你用在小模型上更低的 effort 开始。

如果你能自动检查结果，就把所有任务都放在低级别跑，只对失败的任务用高级别重跑。在同一个 SWE-bench Pro 子集上，Opus 5.5 在 `low` 跑、失败的用 `high` 重跑，通过率约 97%，每个任务约 $0.17；而所有任务都用 `high` 是 95.3%，每个 $0.29。

如果你需要同一个模型更快回复，可以花钱买速度，而不是放弃能力。在 Claude API 上，Opus 5.5 和 Fable 5.2 都提供[快速模式](https://platform.claude.com/docs/en/build-with-claude/fast-mode)。

### 上下文对成本 {#context-against-cost}

当前这一代每个模型都有 100 万词元的上下文窗口。大上下文能帮模型完成任务，但每一轮都要为此付费，因为每一轮都会重新发送它。话虽如此，在长时间运行里，你输入的大部分都按缓存读取计费。

Opus 5.5 的缓存读取是每百万词元 $0.20，Sonnet 5.5 是 $0.10。Fable 5.2 同样是 $0.20，所以在长时间、缓存密集的运行里，Fable 和 Opus 的差距只剩未缓存的输入和输出，而在那里 Fable 的每个词元价格是 Opus 的两倍。

在[《Opus 5.5 上一个任务要花多少钱》](https://claude.dev/blog/what-a-task-costs-on-opus-5-5/)里，上下文有 15 万词元时，一轮的缓存读取约 $0.03；在 2 万词元时约 $0.004。

由此可以得出一点：主模型越大，精简的主上下文越重要。把昂贵模型的上下文留给做决定，让更便宜的子智能体去做啰嗦的阅读。

Haiku 5.5 是唯一一个词元价格随提示词长度变化的模型。不超过 10 万词元的提示词按较低档计费，超过 10 万则按五倍费率计费。长提示词档仍只有 Sonnet 5.5 单价的四分之一。因此 Haiku 5.5 在短提示词上最划算，此时它的价格只有 Sonnet 5.5 输入价格的二十分之一。

当每次调用都需要长提示词时，要按每个已完成任务的成本来比较 Haiku 5.5 和 Sonnet 5.5，而不是按标价。

## 混用模型 {#mixing-models}

[视频：一个项目、四个模型，各自负责一类工作。Claude Fable 5.2 把一个在线商店从 JavaScript 迁到 TypeScript，Opus 5.5 做月度订阅。Sonnet 5.5 写产品页，Haiku 5.5 给客户消息分类。Fable 5.2 的新代码进来后，Opus 5.5 才开始自己的功能。演示：Dan Fein。](https://claude.dev/media/c8e9be266023661b9979d9af80bb8bc3e45766be6f55eb6726c788217b64e6d7.mp4) —— 一家由四个模型同时搭出的在线商店：Fable 5.2 把代码迁到 TypeScript，Opus 5.5 做订阅，Sonnet 5.5 写产品页，Haiku 5.5 给客户消息分类。

### 在自然断点处切换 {#switch-at-a-natural-break}

提示词缓存属于写下它的那个模型。你到新模型上的第一轮，要为整段对话付缓存写入的钱。要让这一轮更小，先在 Claude Code 里跑 `/compact`，或者用一份简短的书面计划开个新会话。在 API 上，让新模型的对话从一份截至目前的工作摘要开始，而不是完整历史。

每个思考块都记录了产出它的模型，而每个模型只会读取某些其他模型的块。在 Claude API 和 Google Cloud 上的 Claude 模型（Google 托管）上，Opus 5.5 会读 Sonnet 5.5 和 Haiku 5.5 的思考块。Sonnet 5.5 读 Haiku 5.5 的。Fable 5.2 读 Opus 5.5、Sonnet 5.5 和 Haiku 5.5 的。在 Claude API 上，Fable 5.1 读 Opus 5.5 的。

往下一档移动会丢掉先前的推理，因为模型永远不会读比它高一档模型的块。其他移动也可能丢掉。当新模型读不到前一个模型的思考块时，API 会把它们丢掉，请求仍然成功。新模型随后在没有那些推理的情况下工作。

[保留思考](https://platform.claude.com/docs/en/build-with-claude/preserved-thinking)列出了所有情况。从 Fable 5.2 移到任何其他全面可用的模型，都会丢掉它的推理。

### 把子智能体放在小模型上 {#put-subagents-on-smaller-models}

[子智能体在自己的上下文窗口里运行](https://claude.com/resources/articles/subagents-in-claude-code)，并交回一份摘要。你按它所用模型的费率，为它的词元付费。在 Claude Code 里，在子智能体定义中设置 `model: haiku` 或 `model: sonnet`。`CLAUDE_CODE_SUBAGENT_MODEL` 环境变量为没有指定模型的子智能体设置默认值。

把它存成 `.claude/agents/log-reader.md`：

```markdown
---
name: log-reader
description: Reads test output and logs, and reports each failing case. Use after a test run.
tools: Read, Grep, Glob, Bash
model: haiku
---

Read the logs you're given. For each failure, report the file, the test name and the first error line. Don't edit any files.
```

把小模型留在错误很容易被发现的工作上，比如找文件、跑测试和读日志。把代码编辑和判断类决定留给主模型。当小模型误读了一条搜索结果时，主模型会打开错误的文件，并在上面花掉词元。

[视频：观看者请求一个图层，比如高程、骑行路线、雾或温度。Opus 5.5 规划工作，并行的 Haiku 5.5 子智能体把各块画到一张共享地图上。温度仅作示意，雾是一种印象而非预报。地图数据 © OpenStreetMap 贡献者；高程来自 USGS 3DEP 激光雷达。演示：Lance Martin。](https://claude.dev/media/950d272911f41476f75100a3b79841d819cb624f5a702082e58e46bae75d3557.mp4) —— 一张旧金山 Presidio 的地图。输入的高程、骑行路线、雾和温度请求，各自在侧栏展开成一列 Haiku 5.5 子智能体，它们把自己那块画到地图上。

在当前版本的 Claude Code 里，内置的 Explore 子智能体运行在你会话的模型上，而不是始终跑在 Haiku 上。在 Claude API 上，那个模型上限是 Opus。为了让探索保持便宜，你可以自己定义一个叫 `Explore`、设为 `model: haiku` 的子智能体。你可以用 `ANTHROPIC_DEFAULT_HAIKU_MODEL` 固定 `haiku` 别名所用的模型。

在 Anthropic API 上，`haiku` 别名现在解析到 Haiku 5.5，这需要 Claude Code v2.1.293 或更高版本。在 Amazon Bedrock、Google Cloud、Microsoft Foundry 和 AWS 上的 Claude Platform 上，它仍解析到 Haiku 4.5。Claude Code 的[模型配置](https://code.claude.com/docs/en/model-config)文档有细节。

Claude Code 还有 `opusplan` 别名：在规划模式下用 Opus 规划，然后用 Sonnet 执行计划。这把代码编辑交给了 Sonnet。上面的建议正好相反：把代码编辑留在主模型上，只把错误容易发现的工作交给小模型。在把 `opusplan` 设为默认之前，先在你要做的任务上测一测。

### 把艰难决定升级给顾问 {#escalate-hard-decisions-to-an-advisor}

[advisor 工具](https://platform.claude.com/docs/en/agents-and-tools/tool-use/advisor-tool)（beta）把一个更快、更便宜的执行模型和一个更强的顾问模型配对。执行模型跑任务，中途可以向顾问求指导。大部分词元按执行模型的费率计费。只有顾问能补上执行模型缺的能力、且执行模型主动请教时，它才有用；而在低 effort 下，执行模型较少请教。

可能值得用的场景：大多数轮次都是常规工作的智能体任务。平台的成本指南很谨慎：在它的顾问配对表里，四组配对没有一组明显胜过单独的执行模型，而且顾问只有在执行模型咨询它时才能帮忙。先测一下你执行模型的咨询率。查一下你的执行模型接受哪些顾问。比如 Sonnet 5.5 执行模型接受 Fable 5.2、Opus 5.5、Opus 5 和 Sonnet 5.5，而 Fable 5.2 执行模型只接受 Fable 5.2 或 Mythos 5.2。

帮助不大的场景：其中一组配对是内部编码基准上用 Opus 5.5 在 `high` 做执行模型、Fable 5.1 做顾问。它得分 90.1%，每次尝试 $2.92。这比单独 Opus 5.5 在 `high` 高 1.7 分，但钱大约翻了 2.1 倍。这么大的增益已经接近运行间噪声的边缘，而且和直接提高 effort 差不多。

### 把批量工作交给更便宜的工人 {#delegate-bulk-work-to-cheaper-workers}

上面的子智能体是在一个主模型保持主线时处理旁支任务。这个模式适用于比一个上下文窗口更大的工作。顶层模型负责牵头、拆任务、把各块并行交给许多更便宜的工人，再合并回来的结果。在一个对约 2200 万词元源代码做的内部缺陷搜索基准上，Opus 5.5 牵头、Sonnet 5.5 做工人（最多同时 25 个），成本比 Opus 5.5 单独在默认 effort 下低约三分之一，得分大致相同。

在 Claude Platform 上，Claude Managed Agents 里的[多智能体编排](https://platform.claude.com/docs/en/managed-agents/multiagent-orchestration)给你一个协调者智能体和一组工人名单。如果是一条依赖步骤链，或者工作能放进一个上下文窗口，就别用它；那种情况下规划和合并的开销大于收益。[何时把子智能体折进主智能体循环](https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop)讲了什么时候单个智能体循环胜过子智能体团队。

## 迁移前先检查兼容性 {#check-compatibility-before-migrating}

模型选择主要是能力和成本问题，但你不能总是只改个模型名、其他什么都不动。当前每个模型都支持工具调用和图片输入，但把请求从一个模型挪到另一个模型之前，还有差异要测。

- **Fable 5.2 把保留思考扩展到了所有 API 账户。** 如果 Fable 5.2 思考块之前的任何内容发生变化，包括系统提示词、工具或更早的消息，API 会以 400 错误拒绝请求，除非你选择丢掉受影响的思考。如果你通过 Claude Code、Claude Agent SDK 或 [Claude Managed Agents](https://claude.com/platform/claude-managed-agents) 构建请求，无需改动任何东西。如果你自己的代码会改写历史，请保持它只追加，并在切换前测试。
- **思考。** Opus 5.5 和 Fable 5.2 始终思考，关掉思考的请求会报错。Sonnet 5.5 默认思考，`between_tools` 把思考限制在工具调用之间。Haiku 5.5 默认思考，且可以在 `high` 或更低 effort 下关掉。在所有模型上，都要按 `type` 读取内容块，因为响应可能以思考块开头。
- **强制工具使用。** 在 Sonnet 5.5、Opus 5.5 和 Fable 5.2 上，`tool_choice` 设为 `any` 或 `tool` 会返回 400 错误。要发 `auto`，把工具标为 `strict: true`，并在提示词里说明何时用它。
- **计算机使用。** Opus 5.5、Sonnet 5.5、Haiku 5.5 和 Fable 5.2 在 Claude API 以及 Google Cloud 上的 Claude 模型（Google 托管）上，只通过 `computer_toolset_20260801` 工具集支持计算机使用。
- **Haiku 4.5 到 Haiku 5.5。** 用 effort 级别替换 `budget_tokens`，并去掉非默认的 `temperature`、`top_p` 和 `top_k` 值，它们会返回 400 错误。让 `messages` 以用户轮次结尾，因为让模型继续的最后一条助手轮次也会返回 400 错误。
- **安全回退。** Opus 5.5、Sonnet 5.5 和 Fable 5.2 会运行安全分类器，最常标记网络安全和生物内容。在 Claude Code 里，被标记的请求可以改在旧模型上重跑，记录里会有一条通知告诉你是哪一个。Fable 5.2 保留了 Fable 5.1 使用的回退模型：被标记的网络安全请求回退到 Opus 4.8，被标记的生物请求回退到 Opus 5。

如果一个系统跑多个模型，就按其中最严格的那个来构建每个请求：历史保持只追加，带严格工具发 `tool_choice: auto`，按 `type` 读取内容块，提示词和工具描述写得足够精确，让最字面的那个模型也能懂。这样某一步就能升级或降级，而不用改代码。当路由规则很简单时，比如每种步骤类型对应一个模型，让代码来选模型，而不是让模型来选。

## 用你自己的任务来测量 {#measure-on-your-own-work}

像上面的 SWE-bench Pro 和 Terminal-Bench 数字这样的公开结果，能给你一个起步模型。然后在投入之前，用你自己的任务测一测候选模型。

1. 抽取一批真实任务。为每一个写一个结果检查，比如测试通过、工单关闭或行数正确。
2. 每个候选模型跑两到三个 effort 级别，每次都在独立会话里跑，这样运行之间不共享缓存。从每个响应的 `usage` 字段记录每个已完成任务的成本。
3. 画出分数对花费的图。只有当多模型配置在这张图上胜过每一个单模型点时，才保留它。
4. 全面切换前，先在一小部分真实流量上以影子模式跑胜出的方案。

在 Claude Code 里快速检查：用 `/model` 在两个模型上跑 backlog 里的同一个任务，比较 `/usage` 报告的结果。

## 了解更多 {#learn-more}

- [用 Claude Sonnet 5.5 构建](https://claude.dev/blog/building-with-claude-sonnet-5-5/)讲了什么时候选 Sonnet 而不是 Opus、价格、迁移和调优。
- [充分发挥 Claude 和 Claude Code 里 Opus 5.5 的能力](https://claude.dev/blog/getting-the-most-out-of-opus-5-5/)讲了提示 Opus 5.5 和引导长时间运行。
- [Opus 5.5 上一个任务要花多少钱](https://claude.dev/blog/what-a-task-costs-on-opus-5-5/)给 effort、模型选择和子智能体算了价。
- 在 Claude 博客上，[为你的用例选最好的 Claude 模型](https://claude.com/blog/claude-models-explained-choosing-the-best-model-for-your-use-case)和[在 Claude Code 里选模型与 effort 级别](https://claude.com/blog/claude-model-and-effort-level-in-claude-code)讲得更深。
- 文档里请看[选择模型](https://platform.claude.com/docs/en/about-claude/models/choosing-a-model)、[成本与智能优化](https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence)、[Effort](https://platform.claude.com/docs/en/build-with-claude/effort)、Claude Code [模型配置](https://code.claude.com/docs/en/model-config)和[子智能体](https://code.claude.com/docs/en/sub-agents)。
