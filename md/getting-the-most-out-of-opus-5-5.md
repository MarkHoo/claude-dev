# 在 Claude 和 Claude Code 中充分发挥 Opus 5.5

如何向 Opus 5.5 提问、引导一次长时间运行，并在 Claude 应用和 Claude Code 中检查你的结果。

- 作者：Addy Osmani（技术团队成员）
- 发布于：2026-09-22
- URL：<https://claude.dev/blog/getting-the-most-out-of-opus-5-5/>

---

Opus 5.5 很适配你已有的 Claude 使用方式。不过有几件事不太一样：它能更长时间地独立工作、会直白地告诉你它做了什么，而且每次回复前都会先思考。本指南涵盖如何在 Claude 应用和 [Claude Code](https://claude.com/product/claude-code) 中与 Opus 5.5 协作，包括如何提示模型、引导长时间运行，以及检查结果。

## 先试试这些 {#try-this-first}

**与你第一次使用 Opus 5.5 时该试的三件事**

1. 把整个任务交出去。说明“完成”是什么样子，以及你希望它何时停下询问。然后让它干活。
2. 删掉“仔细思考”之类的话。Opus 5.5 每次回复前本来就会思考。
3. 一次长时间运行结束后，先读它需要你做什么。

## 1. 如何提问 {#1-how-to-ask}

### 说清“完成”是什么样子，然后放手让它跑 {#say-what-done-looks-like-then-let-it-run}

**该做什么。** 在一条消息里给出完整任务。说出终点线，比如“测试通过”或“每个端点都迁移完”。然后放手让它做。

**为什么对 Opus 5.5 重要。** Opus 5.5 比 Opus 5 更擅长持续处理长时间、多部分的工作。与之前的 Opus 模型相比，它最大的进步在多步骤工作上，比如把一处改动贯穿一个大型仓库直到测试通过。早期测试者让它无人看管地连续跑了好几个小时的编码任务。有了清晰的终点线，它就知道自己何时完成。

**怎么做。** 例如在 Claude Code 中：

```prompt
Migrate the payment endpoints from the old client to the new one.
Done means: every endpoint uses the new client, the old client is deleted, and the test suite passes.
Stop and ask me only if a test fails for a reason you can't explain.
```

![示例提示词被拆成三个带标签的框：完整任务（把支付端点从旧客户端迁移到新客户端）、被高亮的终点线（每个端点都用新客户端、旧客户端被删除、测试套件通过），以及何时停下（仅当测试因你无法解释的原因失败时）。页脚：“在一条消息里给出完整任务。说出终点线。然后别去打扰它。”](https://claude.dev/media/88d75704ac7ad2bde70a2a5cb1fd5c1800228810397be996b1dbfd91b61a047e.png)

*一条消息：完整任务、终点线，以及何时停下。*

### 别再叫它“好好想想” {#stop-telling-it-to-think-hard}

**该做什么。** 从你的提示词和已保存的指令里删掉“仔细思考”“一步步思考”之类的说法。

**为什么对 Opus 5.5 重要。** Opus 5.5 回复前总会先思考，并且由它自己决定思考多少。你不需要叫它思考。我们在一款聊天产品中的测试显示，删掉一句“仔细思考”让回复更早开始，质量却没有明显下降。

**怎么做。** 删掉那一行。对于要快速回答的简单问题，就明说：“直接回答。”要在 Claude Code 中改变它思考的多少，[调整 effort](https://claude.dev/blog/spending-your-effort/)。

### 向运行中的任务追加内容 {#add-to-a-running-task}

**该做什么。** 如果运行中你想起了某件事，可以在它工作时输入一条后续消息。

**为什么对 Opus 5.5 重要。** 现在运行更长了，所以重启的代价更高。

**怎么做。** 在 Claude Code 里，在 Claude 工作时输入消息并按回车，例如“同时把旧的端点名保留为别名。”

### 设计类工作，点名你不想要的风格 {#for-design-work-name-the-styles-you-dont-want}

**该做什么。** 当你要求一个页面、一个应用或一件作品时，列出你希望排除的设计习惯。

**为什么对 Opus 5.5 重要。** 没有设计方向时，Opus 5.5 会退回几种默认风格。像“避免通用外观”这样的笼统指令，大多只是把一种默认换成另一种。列一份具体的模式清单效果好得多。

**怎么做。** 点名这些模式：

```prompt
Build a personal website with placeholder content.
Don't use a cream or off-white background, italic accent words in headings, numbered "01 / 02 / 03" section labels, monospace labels, or pill-shaped buttons.
```

然后看看它这次选了什么。如果你也不喜欢，把它加进清单再问一次。

## 2. 在 Claude Code 中引导长时间运行 {#2-steering-a-long-run-in-claude-code}

### 告诉它你想要哪些停顿 {#tell-it-which-stops-you-want}

**该做什么。** 在[你的 CLAUDE.md 文件](https://claude.com/resources/articles/using-claude-md-files)里放一条简短规则：什么时候停下询问，什么时候继续。

**为什么对 Opus 5.5 重要。** 有了清晰的规则，一次长时间运行就不必靠你不断盯着。早期测试者发现，一句“除非测试因无法解释的原因失败，否则不要停下”，比反复提醒更有效。

**怎么做。**

```prompt
Keep working until the task is done. Only stop to ask me if you're blocked or if a decision needs my input.
```

### 让它把工作拆给子智能体 {#ask-it-to-split-big-work-across-subagents}

**该做什么。** 对跨大型代码库的审计、迁移或评审，让 Opus 5.5 [把工作拆给子智能体](https://claude.dev/blog/a-harness-for-every-task-dynamic-workflows-in-claude-code/)并核对每一份结果。

**为什么对 Opus 5.5 重要。** 早期测试者让 Opus 5.5 在几乎没有监督的情况下，协调并行子智能体完成长时间审计和迁移。

**怎么做。**

```prompt
Audit every service in services/ for the retry bug in the linked issue.
Give each service to its own subagent. When a subagent reports back, check its evidence before you accept it.
Finish with one table: service, affected yes or no, and the evidence.
```

![一张标题为“给每项服务配一个子智能体”的图。提示词“审计 services/ 里的每项服务是否存在所链接 issue 中的重试 bug”扇出到四个子智能体。它们的报告汇聚到“核验证据”一步（“子智能体回报时，先核验证据再接受”），然后一个箭头指向“最后产出一张表格”，那是一张空表，列为 Service、是否受影响、证据。](https://claude.dev/media/96f05d24a6728ed462139b2430e36c897ec36d8777109fb73ce839e6db266427.png)

*扇出到子智能体，核对每一份证据，最后以一张表格收尾。*

### 把任务清单放进文件 {#keep-the-task-list-in-a-file}

**该做什么。** 对一次耗时的运行，让 Opus 5.5 把任务清单维护在一个文件里，并随着进展更新它。然后读那个文件、而不是滚动记录，来看运行到哪了。

**为什么对 Opus 5.5 重要。** 现在运行更长了。长时间运行会填满上下文窗口，Claude Code 随后会总结较早的轮次。文件里的清单能挺过这种压缩，并让你一眼看到什么已完成、什么还没做。

**怎么做。** “在 TASKS.md 里维护一份清单。每完成一项就打勾，发现新东西就加进去。”

## 3. 检查结果 {#3-checking-the-result}

### 先读它需要你做什么 {#read-what-it-needs-from-you-first}

**该做什么。** 一次长时间运行结束后，先找 Claude 正在等你处理的任何事，比如它留着没定的决定，或它想让你批准的改动。然后再读 Claude 总结的其余部分。

**为什么对 Opus 5.5 重要。** Opus 5.5 比 Opus 5 更清楚地汇报自己的工作。它的更新和最终总结用平实的语言说明它做了什么、发现了什么、需要你做什么。

**怎么做。** 要改变总结的格式，就在 CLAUDE.md 里说明，例如“每次运行以三个标题结尾：等我决定、已改动、已发现”。

### 让它审查代码 {#ask-it-to-review-the-code}

**该做什么。** 在人来审查之前，让 Opus 5.5 审查一份 diff 或一个拉取请求。

**为什么对 Opus 5.5 重要。** 一位早期测试者说，Opus 5.5 在最低 effort 下抓到的 bug 比 Opus 5 在高 effort 下还多，误报也更少。它还用平实的语言解释自己的改动，因此它的拉取请求描述更容易审查。

**怎么做。** 把这条提示词喂给 Claude：

```prompt
Review the diff on this branch against main.
List only problems you'd block the merge for. For each one, give the file and line, why it's wrong, and how to show it fails.
```

### 让它标出无法确认的内容 {#ask-it-to-mark-what-it-couldnt-confirm}

**该做什么。** 做研究和分析时，让它说明什么没找到或没法核查。

**为什么对 Opus 5.5 重要。** “我找不到这个”是值得读的内容，而主动要求能让它更容易被发现。

**怎么做。** 在请求里加上“标出任何你无法确认的内容，并说明你查过哪里”。这在 Claude 的研究报告和 Claude Code 里都有效。

## 4. 在 Claude 应用中 {#4-in-claude-apps}

首先，确认模型选择器显示的是 Opus 5.5。

### 直接分享图表或截图本身 {#share-the-chart-or-screenshot-itself}

**该做什么。** 附上图表、示意图、截图或幻灯片。别把数字重新敲一遍。

**为什么对 Opus 5.5 重要。** Opus 5.5 比 Opus 5 更准确地读取图表、示意图和截图，而且不需要额外步骤。它也更擅长理解依赖图中位置的含义：箭头连接了哪些框、一版示意图和另一版之间变了什么、会议在日历截图里何时开始和结束。

**怎么做。** 附上图片，问一个具体的问题：“这些服务里哪些直接调用账单 API？”

### 让它核查一份长文档 {#ask-it-to-check-a-long-document}

**该做什么。** 给它一份长计划、报告或演示文稿，让它找出错误。

**为什么对 Opus 5.5 重要。** Opus 5.5 比之前的 Opus 模型更注重细节。在我们的测试中，它在一段很长的规划对话里发现了一个日期落在错误星期几的问题，还发现了一份演示文稿里与数字不符的图表。

**怎么做。** 提交这条提示词：“检查这份演示文稿里任何自相矛盾之处：数字、日期和名字。逐条引用问题并说明位置。”

### 索要成品文件 {#ask-for-the-finished-file}

**该做什么。** 当你想要电子表格或文档时，索要文件，而不是大纲。

**为什么对 Opus 5.5 重要。** Opus 5.5 生成的电子表格和文档，在分享前需要你修改的地方比 Opus 5 更少。

**怎么做。** “把它做成一份我可以分享的电子表格：每个供应商一行，列出成本、合同到期日期和负责人几列。”

### 在项目里说明何时答案已定 {#in-a-project-say-when-answers-are-settled}

**该做什么。** 如果长对话里的后续问题感觉很慢，加一条指令说明先前的答案已经敲定。

**为什么对 Opus 5.5 重要。** 在长对话里，Opus 5.5 有时在思考一个简短的后续问题时，会回头重看先前的答案。这会拖慢回复。

**怎么做。** 在项目的指令里加上：

```prompt
Once you have answered something, treat that answer as done. Focus on what I'm asking now, and don't go back over an earlier answer unless I ask about it or point out a problem with it.
```

对于需要长期分析的项目，别加这条，因为后面某一步可能揭示早先某一步的错误。

## 5. 当一条消息被标记时 {#5-when-a-message-is-flagged}

Opus 5.5 是首个发布时就带有 Fable 级生物和网络安全防护的 Opus 模型。在 Claude 应用和 Claude Code 中，大多数被标记的消息会转给一个较旧的模型，你的工作在那里继续。在源代码里发现安全漏洞是允许的，日常的健康和教育问题也应该照常工作。这些防护有时会误伤合法工作，我们正在调整以减少错误标记。如果你被切换了，下面是你会看到的情况和应对办法。

### 在 Claude 应用中 {#in-claude-apps}

**你会看到什么。** 一条以“已切换到”开头、跟着某个较旧模型名字的通知。Claude 在那个模型上回答，对话也留在那里。

**该做什么。**

- 要切回 Opus 5.5，在模型选择器里选它。如果早先那条消息还在对话里，它可能再次被标记。开一个新对话可以避免这种情况。
- 要想先征询你，去设置里的“功能”页，关掉“消息被标记时切换模型”。你会看到一张带你各个选项的“已暂停”卡片。

检查覆盖对话里的所有内容，包括文件和搜索结果。所以标记可能来自更早的内容，而不只是你最后一条消息。

### 在 Claude Code 中 {#in-claude-code}

**你会看到什么。** 一条点名较旧模型的通知。会话在那个模型上继续。

**该做什么。**

- 运行 /model 切回来。
- 连按两次 Esc 编辑你最后一条消息后重试。
- 要想先征询你，运行 /config 更改“消息被标记时切换模型”。
- 如果标记是错的，运行 /feedback。

### 别让它在回复里展示推理过程 {#dont-ask-it-to-show-its-reasoning-in-the-reply}

**该做什么。** 从你的提示词和指令里删掉要求在回复中复现其内部推理的请求。

**为什么对 Opus 5.5 重要。** 要求它在回复中复现内部推理可能被拒绝。那是标记类别之一。

**怎么做。** 改为直接向 Claude 要你需要的东西，例如“用三句话解释你为什么选这个方法”。

## 6. 速度 {#6-speed}

### 当你每次都在等回复时打开快速模式 {#turn-on-fast-mode-when-youre-waiting-on-each-reply}

**该做什么。** 在 Claude Code 中，对需要来回往复的工作使用快速模式——也就是你读完每条回复再发下一条消息的场景。

**为什么对 Opus 5.5 重要。** Opus 5.5 在发布时提供快速模式作为研究预览。你得到的是同一个模型，只是文字来得更快。它需要启用额外用量，且每词元成本高于标准模式。

**怎么做。** 在 Claude 里输入 /fast。

## 你的 Opus 5.5 清单 {#your-opus-55-checklist}

在下一次长任务前过一遍这份清单。

![清单做成一张卡片，分四组复选框条目：提问、Claude Code 中的长时间运行、检查、标记。同样的条目在下面以文字列出。](https://claude.dev/media/70157ea87e7b847039bcb94cd8d1d5c83262cae578fc24bca80b91f7f98dbf56.png)

*一览清单。*

**提问**

- 任务写明了“完成”是什么样子
- 提示词或已保存指令里没有“好好想想”之类的话
- 设计请求列出了要排除的风格
- 图表和截图是直接附上的，而不是重敲的

**Claude Code 中的长时间运行**

- CLAUDE.md 写明了何时停、何时继续，以及做任何破坏性操作前先停
- 破坏性命令的权限提示仍然开着
- 大型审计和迁移拆给了子智能体
- 任务清单维护在一个文件里

**检查**

- 先读报告里“需要你处理”的部分
- 在人来审查前先跑一遍审查
- 研究类答案标出了无法确认的内容

**标记**

- 你知道怎么切回来：模型选择器，或 /model
- “消息被标记时切换模型”按你的意愿设置好了

开始用 [Opus 5.5](https://www.anthropic.com/claude-opus-5-5) 构建吧！

*感谢 Molly Vorwerck 的审阅。*
