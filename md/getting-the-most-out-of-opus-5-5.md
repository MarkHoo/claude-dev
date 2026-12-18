# 在 Claude 和 Claude Code 中充分发挥 Opus 5.5 的最大潜力

如何在 Claude 应用和 Claude Code 中提示 Opus 5.5、引导长时间运行并检查结果。

- 作者：Addy Osmani（技术团队成员）
- 发布日期：2026-09-22
- URL：<https://claude.dev/blog/getting-the-most-out-of-opus-5-5/>

---

Opus 5.5 能很好地适配你现有的 Claude 使用方式。不过，有些行为会有所不同：它能更长时间地自主工作，会清楚说明自己做了什么，并且在每次回复前都会先思考。本指南介绍如何在 Claude 应用和 [Claude Code](https://claude.com/product/claude-code) 中使用 Opus 5.5，包括如何编写提示词、引导长时间运行，以及检查结果。

## 先试试这个 {#try-this-first}

**首次使用 Opus 5.5 时可尝试的三件事**

1. 移交整个任务。说清楚“完成”是什么样子，以及你希望它在什么时候停下并向你提问。然后让它继续工作。
2. 删除“仔细思考”这类行。Opus 5.5 在每次回复前都会先思考。
3. 长时间运行结束后，先看看它需要你提供什么。

## 1. 如何提问 {#1-how-to-ask}

### 明确定义“完成”的标准，然后让它运行 {#say-what-done-looks-like-then-let-it-run}

**该做什么。** 在一条消息中给出完整任务。说明完成标准，例如“测试通过”或“每个端点都已迁移”。然后让它自行推进。

**为什么这一点在 Opus 5.5 上很重要。** Opus 5.5 在长时间、多部分任务上的持续推进能力优于 Opus 5。与以往的 Opus 模型相比，它提升最大的地方在于多步骤工作，例如在大型代码库中推进一项变更，直到测试通过。早期测试者让它几乎无需监督地连续数小时执行长时间编码任务。只要终点明确，它就知道何时完成。

**如何。** 例如，在 Claude Code 中：

```prompt
Migrate the payment endpoints from the old client to the new one.
Done means: every endpoint uses the new client, the old client is deleted, and the test suite passes.
Stop and ask me only if a test fails for a reason you can't explain.
```

![示例提示被拆分为三个带标签的框：整个任务（将支付端点从旧客户端迁移到新客户端）、突出显示的完成标准（每个端点都使用新客户端，旧客户端已删除，并且测试套件通过），以及何时停止（仅当测试因你无法解释的原因失败时）。页脚：“在一条消息中给出整个任务。说清完成标准。然后就不要再管它。”](../media/getting-the-most-out-of-opus-5-5/88d75704ac7ad2bde70a2a5cb1fd5c1800228810397be996b1dbfd91b61a047e.png)

*一条消息：整个任务、终点线，以及何时停止。*

### 别再叫它“仔细思考” {#stop-telling-it-to-think-hard}

**该怎么做。** 从提示词和已保存的指令中删除“仔细思考”“一步步思考”以及类似的表述。

**为什么这在 Opus 5.5 上很重要。** Opus 5.5 总是在回复前先思考，并自行决定思考多少。你无需要求它思考。我们在一款聊天产品中测试时发现，去掉一行 “think carefully” 提示后，回复开始得更早，质量也没有明显下降。

**方法。** 删除该行。对于简单问题，如果想快速得到答案，就这样说：“直接回答。”若要调整 Claude Code 的思考强度，可[调整 effort](../posts/spending-your-effort/)。

### 添加到正在运行的任务 {#add-to-a-running-task}

**该怎么做。**如果在运行期间想起什么，可以在它继续工作时再输入一条补充消息。

**为什么这在 Opus 5.5 上很重要。** 现在运行过程更长了，因此重启的代价也更高。

**操作方法。** 在 Claude Code 中，在 Claude 工作期间输入消息并按 Enter 键，例如，“同时将旧的端点名称保留为别名。”

### 对于设计工作，请列出你不想要的风格 {#for-design-work-name-the-styles-you-dont-want}

**该怎么做。** 当你要求生成页面、应用或工件时，列出你希望排除的设计习惯。

**为什么这在 Opus 5.5 上很重要。** 没有设计方向时，Opus 5.5 会退回几种默认风格。像“避免千篇一律的外观”这样的笼统指令，大多只是把一种默认风格换成另一种。列出具体模式则有效得多。

**方法。** 命名这些模式：

```prompt
Build a personal website with placeholder content.
Don't use a cream or off-white background, italic accent words in headings, numbered "01 / 02 / 03" section labels, monospace labels, or pill-shaped buttons.
```

然后看看它选择了什么作为替代。如果你也不喜欢那个选项，就把它加入列表，再问一次。

## 2. 在 Claude Code 中引导长任务执行 {#2-steering-a-long-run-in-claude-code}

### 告诉它你想在哪些停止点停下 {#tell-it-which-stops-you-want}

**该怎么做。** 在[你的 CLAUDE.md 文件](https://claude.com/resources/articles/using-claude-md-files)中写一条简短规则，说明什么时候停下并询问，什么时候继续进行。

**为什么这在 Opus 5.5 上很重要。** Opus 5.5 会在工作过程中持续同步进展。在执行长任务时，它有时会停下来汇报，而不是继续推进：比如只指出下一步但不执行，提出是否继续，或给出一组并不阻塞工作推进的选项。它会遵循那些明确点出这些停顿行为的指令。也请明确说明你希望设置哪些停顿点。

**方法。** 将其添加到 CLAUDE.md，并根据你的项目进行修改：

```prompt
When a step doesn't need my input, keep going. Put status notes in the same message as your next action.
Stop and ask only when you can't continue without me, or before anything destructive: deleting data, force-pushing, or changing anything outside this repository.
```

![一张名为“告诉它你想在哪些地方停下”的 CLAUDE.md 卡片，包含两个框。继续推进：当某个步骤不需要我的输入时，就继续推进，并在执行下一步动作的那条消息中附上状态说明。停下并询问：仅当你没有我就无法继续时，或在执行任何破坏性操作之前：删除数据、强制推送，或更改本仓库之外的任何内容。页脚：“请根据你的项目进行修改。对于破坏性命令，也要保持权限提示开启。”](../media/getting-the-most-out-of-opus-5-5/33679878db758a7730f1bb8988328df623e2aca8acec93a4bb6ecba3bc37ee43.png)

*CLAUDE.md 规则：何时继续推进，何时停下来询问。*

如果一次运行停在“要我继续吗？”，请回复“continue”。如果这种情况经常发生，上面的规则会有所帮助。

一条让任务继续推进的规则意味着更少的停顿，因此在对任何有风险或难以撤销的操作之前，保留你自己的检查环节。上面那条规则的最后一行就是起这个作用的。对于破坏性命令，也要保持权限提示开启。

对于结对编程，你可能需要相反的做法：在开始前给出一行计划，并在结束时做简短复盘。把这一点写进你的 CLAUDE.md。Opus 5.5 两种都能遵循。

### 让它把大任务拆分给子代理 {#ask-it-to-split-big-work-across-subagents}

**操作建议。** 对于跨大型代码库的审计、迁移或审查，让 Opus 5.5 [将工作拆分给子代理](../posts/a-harness-for-every-task-dynamic-workflows-in-claude-code/)，并检查每个结果。

**为什么这在 Opus 5.5 上很重要。** 早期测试人员让 Opus 5.5 在几乎无人监督的情况下，协调并行子代理完成长时间的审计和迁移任务。

**如何。**

```prompt
Audit every service in services/ for the retry bug in the linked issue.
Give each service to its own subagent. When a subagent reports back, check its evidence before you accept it.
Finish with one table: service, affected yes or no, and the evidence.
```

![图示标题为“让每项服务由各自的子代理负责。”提示词“排查 services/ 中的每项服务是否存在关联问题中描述的重试 bug”分发给四个子代理。它们的报告在“核查证据”步骤汇聚（“当子代理汇报后，先核查其证据，再接受其结论”），随后一个箭头指向“最后汇总为一张表”，即一张空表，列为“服务”、“是否受影响”、“证据”。](../media/getting-the-most-out-of-opus-5-5/96f05d24a6728ed462139b2430e36c897ec36d8777109fb73ce839e6db266427.png)

*分发给子代理，检查各自的证据，最后用一张表格收尾。*

### 将任务列表保存在文件中 {#keep-the-task-list-in-a-file}

**该怎么做。** 对于会运行较长时间的任务，让 Opus 5.5 把任务列表保存在一个文件中，并随着进展持续更新。然后读取该文件，而不是回滚记录，就能知道任务运行到了哪一步。

**为什么这在 Opus 5.5 上很重要。** 现在的任务运行时间更长了。长时间运行会填满上下文窗口，随后 Claude Code 会总结较早的对话轮次。文件中的列表可以经受住这一过程，并让你一眼看出哪些已完成、哪些还未完成。

**做法。** “在 TASKS.md 中维护一份清单。每完成一项就勾选，发现任何新事项后也添加进去。”

## 3. 检查结果 {#3-checking-the-result}

### 先了解它需要你提供什么 {#read-what-it-needs-from-you-first}

**该做什么。** 长时间运行结束后，先查看 Claude 有哪些事项在等你处理，例如它留给你做的决定，或它希望你批准的更改。然后阅读 Claude 总结的其余部分。

**这在 Opus 5.5 上为何重要。** Opus 5.5 比 Opus 5 更清楚地汇报自己的工作。它的进度更新和最终总结会用简明易懂的语言说明它做了什么、发现了什么，以及需要你提供什么。

**做法。** 要更改摘要格式，请在 CLAUDE.md 中写明，例如：“每次运行结束时都使用三个标题：待我处理、已更改、发现。”

### 让它审查代码 {#ask-it-to-review-the-code}

**该做什么。** 让 Opus 5.5 在人工审查之前先审查 diff 或拉取请求。

**为何这一点在 Opus 5.5 上很重要。** 一位早期测试者表示，Opus 5.5 在最低努力级别下发现的缺陷比 Opus 5 在高努力级别下还多，而且误报更少。它还会用通俗易懂的语言解释其改动，因此其 pull request 描述更便于审阅。

**方法。** 将此提示词发送给 Claude：

```prompt
Review the diff on this branch against main.
List only problems you'd block the merge for. For each one, give the file and line, why it's wrong, and how to show it fails.
```

### 让它标记无法确认的内容 {#ask-it-to-mark-what-it-couldnt-confirm}

**该怎么做。** 在进行研究和分析时，让它说明哪些内容没有找到或无法核实。

**为什么这一点在 Opus 5.5 上很重要。** “我找不到这个”值得读一读，而主动提出这个需求，查找起来就容易多了。

**方法。** 在请求中加入“标注所有无法确认的内容，并说明你查过哪些地方”。这既适用于 Claude 研究报告，也适用于 Claude Code。

## 4. 在 Claude 应用中 {#4-in-claude-apps}

首先，确认模型选择器显示为 Opus 5.5。

### 分享图表或截图本身 {#share-the-chart-or-screenshot-itself}

**操作方法。** 附上图表、示意图、截图或幻灯片。不要重新输入数字。

**为什么这对 Opus 5.5 很重要。** Opus 5.5 读取图表、示意图和屏幕截图时比 Opus 5 更准确，而且无需额外步骤。它也更擅长理解取决于图像中元素位置关系的含义：箭头连接了哪些方框、同一示意图的两个版本之间发生了哪些变化，或者日历截图中会议的开始和结束时间。

**方法。** 附上图片并提出一个具体的问题：“这些服务中哪些直接调用计费 API？”

### 让它检查一份长文档 {#ask-it-to-check-a-long-document}

**怎么做。** 把一份长篇计划、报告或演示文稿交给它，让它找出错误。

**为什么这在 Opus 5.5 上很重要。** Opus 5.5 比以往的 Opus 模型更注重细节。在我们的测试中，它在一场冗长的规划对话中发现某个日期与对应的星期几不符，还发现一份演示文稿中的图表与其中的数字不一致。

**方法。** 提交以下提示词：“检查这份演示文稿中是否有任何自相矛盾之处：数字、日期和姓名。逐条引用问题原文并指出其位置。”

### 索取最终文件 {#ask-for-the-finished-file}

**该怎么做。** 当你想要电子表格或文档时，直接索要文件，而不是大纲。

**为什么这在 Opus 5.5 上很重要。** 在分享之前，Opus 5.5 生成的电子表格和文档比 Opus 5 生成的需要修改的地方更少。

**如何。**“把它做成一份我可以分享的电子表格：每个供应商一行，并包含成本、合同到期日期和负责人列。”

### 在项目中，说明答案何时确定 {#in-a-project-say-when-answers-are-settled}

**该怎么做。** 如果长对话中的后续提问响应变慢，添加一条指令，说明之前的回答已经敲定。

**为什么这在 Opus 5.5 上很重要。** 在较长的对话中，Opus 5.5 有时会在思考一个简短的后续问题时，重新回看之前的回答。这会拖慢回复速度。

**方法。** 将以下内容添加到项目的指令中：

```prompt
Once you have answered something, treat that answer as done. Focus on what I'm asking now, and don't go back over an earlier answer unless I ask about it or point out a problem with it.
```

不要将它用于需要长时间分析的项目，因为后续步骤可能会暴露出前面步骤中的错误。

## 5. 消息被标记时 {#5-when-a-message-is-flagged}

Opus 5.5 是首个在发布时就具备 Fable 级别生物与网络安全防护的 Opus 模型。在 Claude 应用和 Claude Code 中，大多数触发标记的消息会交由较旧的模型处理，你的工作也会在那里继续。允许查找源代码中的安全漏洞，日常健康和教育类问题仍应可以正常处理。这些防护措施有时会标记正常的任务；我们正在调整它们，以减少误报。如果你被切换到较旧的模型，下面是你会看到的情况以及该怎么做。

### 在 Claude 应用中 {#in-claude-apps}

**你会看到的情况。** 一条以“Switched to”和较旧模型名称开头的通知。Claude 会在该模型上回答，会话也会继续使用该模型。

**该做什么。**

- 要回到 Opus 5.5，请在模型选择器中选择它。如果之前的消息仍在聊天中，它可能会再次被标记。开启新聊天可以避免这种情况。
- 如果你希望先收到确认提示，请前往 Settings，然后进入 Capabilities，关闭“Switch models when a message is flagged.”。你会看到一张带有选项的“paused”卡片。

该检查覆盖对话中的所有内容，包括文件和搜索结果。因此，标记可能来自更早的内容，而不仅仅是你的最后一条消息。

### 在 Claude Code 中 {#in-claude-code}

**你会看到的内容。** 一条标出旧模型名称的通知。会话继续使用该模型。

**该做什么。**

- 运行 /model 切回原模型。
- 按两次 Esc 编辑上一条消息并重试。
- 如果希望先询问你，请运行 /config 并更改 “Switch models when a message is flagged.”。
- 如果该标记有误，请运行 /feedback。

### 不要要求它在回复中展示推理过程 {#dont-ask-it-to-show-its-reasoning-in-the-reply}

**该怎么做。** 从提示词和指令中删除要求在回复中复现其内部推理的请求。

**为什么这在 Opus 5.5 上很重要。** 对于要求在回复中复现其内部推理的请求，系统可能会拒绝。这属于标记类别之一。

**如何。** 改为直接向 Claude 提出你的需求，例如：“用三句话解释为什么你选择了这种方法。”

## 6. 速度 {#6-speed}

### 等待每条回复时开启快速模式 {#turn-on-fast-mode-when-youre-waiting-on-each-reply}

**该怎么做。** 在 Claude Code 中，对于需要来回沟通的工作，请使用 fast mode：先阅读每条回复，再发送下一条消息。

**为何 Fast mode 对 Opus 5.5 很重要。** Fast mode 在 Opus 5.5 发布时即作为研究预览功能提供。你使用的是同一个模型，只是文本返回得更快。它需要启用额外用量，而且按 token 计费比标准模式更贵。

**方法。** 在 Claude 中输入 /fast。

## 你的 Opus 5.5 检查清单 {#your-opus-55-checklist}

在执行下一个长时间任务之前，请先过一遍这些内容。

![这张清单以卡片形式呈现，包含四组复选框项：询问、Claude Code 中的长时间运行、检查和标志。下面以文本形式列出了同样的项目。](../media/getting-the-most-out-of-opus-5-5/70157ea87e7b847039bcb94cd8d1d5c83262cae578fc24bca80b91f7f98dbf56.png)

*检查清单速览。*

**提问**

- 任务说明清楚什么算“完成”
- 提示词或保存的指令中没有 “think hard” 这类表述
- 设计需求列出要排除的风格
- 图表和截图作为附件附上，而非重新录入

**Claude Code 中的长时间运行**

- CLAUDE.md 规定了何时停止、何时继续，以及在执行任何破坏性操作前必须先停止
- 对破坏性命令仍会显示权限提示
- 大型审计和迁移任务会拆分给多个子代理处理
- 任务列表保存在一个文件中

**检查中**

- 会首先阅读报告中的“需要你处理的事项”部分
- 在人工审查之前，会先执行一轮审查
- 研究答案会标记出无法确认的内容

**选项**

- 你知道如何切换回来：模型选择器，或 /model
- “当消息被标记时切换模型”已按你的需要设置好了

立即使用 [Opus 5.5](https://www.anthropic.com/claude-opus-5-5) 开始构建！

*感谢 Molly Vorwerck 审阅。*