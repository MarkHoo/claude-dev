# 云端 Claude Code：云端会话实战指南

当 Claude Code 在自己的机器上运行时会有哪些变化、哪些工作流最受益，以及如何一次成功连接 GitHub

- 作者：Addy Osmani（技术团队成员）
- 发布于：2026-10-06
- URL：<https://claude.dev/blog/claude-code-in-the-cloud/>

---

你可能会在自己的笔记本电脑上的终端中运行 [Claude Code](https://claude.com/product/claude-code)。该会话在三个方面依赖于这台笔记本电脑：

- 它与你共享工作树，因此同一个仓库中的两个会话可能会编辑同一文件，并争用同一个端口。
- 它使用你的凭据运行。
- 当你的电脑进入休眠或 Wi-Fi 断开时，它会停止运行。

[云会话](https://code.claude.com/docs/en/claude-code-on-the-web)会在专属机器上运行 Claude Code。每项任务都会分配一台全新的虚拟机，其中你的仓库已克隆到新分支上，环境设置也已完成。

你可以从 [claude.ai/code](https://code.claude.com/docs/en/web-quickstart)、[Claude mobile app](https://code.claude.com/docs/en/mobile)、[桌面应用](https://code.claude.com/docs/en/desktop#run-long-running-tasks-in-the-cloud)、[终端](https://code.claude.com/docs/en/claude-code-on-the-web#from-terminal-to-cloud) 以及 [Slack](https://code.claude.com/docs/en/slack) 启动一个。随后，你可以从浏览器、移动应用和 Desktop 继续跟进它。工作完成后，它会保留在一个分支上，你可以基于该分支创建拉取请求。

Pro、Max、Team 或 Enterprise 套餐已包含云端会话，无需额外付费：云计算机不会单独收费，且会话与 Claude Code 的其他功能使用相同的使用限额。根据你的套餐，组织所有者可能需要先[开启云端会话](https://claude.ai/admin-settings/claude-code)。

在本指南中，我针对一个小型示例仓库进行了四次真实的云端会话。它们的会话记录、diff 和耗时数据贯穿全文。截图中的仓库和用户均为虚构；但其中的工作、产出和数字都来自这些会话。

云端会话的主要优势之一是，你可以同时运行多个任务，而它们互不干扰。下面是我在 16 秒内启动的三个任务，每个任务都运行在各自的机器上。如果是在我的笔记本电脑上，我会一个接一个地运行它们，或者得花时间避免它们彼此干扰。

[视频：三个云端会话在同一仓库上的真实时间线，以首次启动为起点按秒计。阴影条纹表示重新创建示例仓库的设置步骤（正常使用中会用 GitHub clone 替代它），每个点表示一次工具调用。](../media/claude-code-in-the-cloud/84f43e2c4f4d1dce037e0807473d5bc41652ecd6a8dbffa5a835407a9bcc180f.mp4)——三个虚拟机中的三个云端会话时间线，它们的启动时间相隔不到 16 秒。在阴影条纹表示的设置步骤之后，不稳定测试修复在 65 秒完成，测试套件运行了 40 次且 0 次失败；文档重写在 62 秒完成，修复了 5 处文档错误；结构化日志改造在 87 秒完成，实现了 JSON 日志并新增 5 个测试。

## 三个任务，一个仓库，三台机器 {#three-tasks-one-repository-three-machines}

示例仓库是 **tidepool**，这是一个小型 Node API，用于预测三个虚构港口的潮汐。它有三个常见问题：大约每四次运行就有一次测试失败，API 文档描述了代码已不再读取的参数，并且日志记录器通过拼接字符串来构造日志行。

我在 16 秒内启动了三个云端会话，每个问题对应一个会话。它们是通过编程方式启动的，而且由于 tidepool 不在 GitHub 上，每个会话首先都要根据提示词中的文件重新创建仓库。如果有一个真实的仓库，就可以跳过这一步；而在终端里，每个会话只需一条 `claude --cloud` 命令。精简后，这三个提示词是：

```shell
claude --cloud "npm test fails maybe one run in four. Find the flaky test, fix the root cause in the code (not the test), and prove it by running the suite at least 30 times in a row."
claude --cloud "docs/API.md is out of date with src/server.js. Rewrite it so every endpoint, parameter, default and response shape matches the code. Start the server and run each curl example to check it."
claude --cloud "Make src/logger.js emit one JSON object per line, keep LOG_LEVEL, and log method, path, status and duration_ms as fields. Add a test for the logger."
```

这些会话分别运行了 61、65 和 72 秒，并且三个会话都在第一个会话开始后 87 秒完成。重新创建仓库大约占每次运行时间的三分之一到略高于一半。结果如下。

- **偶发失败的测试。** Claude 在 `TtlCache.get` 中发现了一处竞态条件。缓存只在加载器完成后才存储值，因此在加载过程中，同一键的第二次 `get` 会再次调用加载器。Claude 改为让缓存存储进行中的 Promise，在加载失败时移除对应条目，并连续运行 `npm test` 40 次，无一次失败。
- **文档。** Claude 启动服务器，对每个端点运行 curl，发现旧文档存在五处问题。它列出了 API 从不返回的字段，记录了一个代码会忽略的 `days` 参数，把本应为米的高度写成了英尺，漏掉了 `/next-high` 端点，还省略了错误响应。它还发现格式错误的 `from=` 值会返回空列表和 200，于是将其记录为一条注意事项，而没有改动并未要求它处理的服务器代码。
- **日志器。** Claude 编写了 JSON 日志器，将请求日志改为结构化字段，并新增了五个测试。该提交合入时仍有一个测试失败，因此 Claude 将缓存测试重新运行了八次，发现其中五次失败，并将失败追溯到第一次会话当时正在修复的同一处竞态条件。Claude 提出了同样的修复方案，但因缓存超出其任务范围而没有改动它，并在总结中说明测试套件并未全部通过。

![claude.ai/code 显示结构化日志记录会话：src/server.js 的展开 diff，将通过字符串拼接生成的请求日志替换为 logger.info('request', { method, path, status, duration\_ms })，以及 claude/structured-logging 的分支栏和 Create PR 按钮。](../media/claude-code-in-the-cloud/6dfaea2721b24b4bcaeb1ecd1888d0b592776c363e69f8563a1db7ea97413659.png)

*claude.ai/code 界面中的三个会话在本地运行，并重放其真实会话记录。设置步骤已裁剪，路径显示在 /home/user 下，底部三个侧边栏标题均为占位文本，模式标签显示的是默认模式。*

![修复不稳定测试的会话：修补 cache.js 并运行测试套件 40 次的命令，其输出为 runs=40 fails=0，以及 Claude 对 TtlCache.get 中竞态条件的解释。](../media/claude-code-in-the-cloud/caa714fdd2f78736773e380b98b2491123ef497120b00760b9bef931c21a29c0.png)

*修复不稳定测试的会话*

![Update the tidepool API docs 会话：Claude 总结旧版 docs/API.md 的五种错误之处。](../media/claude-code-in-the-cloud/a195ee38cd704981526163e2824c10fc9ba813b2dce9045ce2d6ab8651159a70.png)

*更新 tidepool API 文档的会话*

[视频：同一本地构建版本的 20 秒录屏：在三个会话之间点击切换，然后滚动查看 logger 会话的对话记录](../media/claude-code-in-the-cloud/f821b611fd96e1d6e5ef41e731d1c13a0b9d2fd5fa09d2e0c593f9d38a1a5095.mp4) — 在侧边栏中的三个会话之间点击切换，然后滚动查看 logger 会话的对话记录。

日志记录器的结果说明了为什么云端会话适合并行工作。每个会话都有各自的仓库副本、进程和分支。文档会话和日志记录器会话都启动了 API 服务器用于测试，但彼此互不影响。在单台笔记本电脑上，如果两个智能体在同一个检出目录中工作，它们会编辑相同的文件，并且除非各自选择不同的端口，否则还会发生端口冲突。

由于这种隔离，日志记录会话无法访问第一个会话正在进行的缓存修复。按文件边界拆分并行任务，按合理顺序合并分支，并要预料到某个会话可能会报告另一个会话已经在修复的问题。

## Claude Code 云端会话的内部机制 {#under-the-hood-of-a-claude-code-cloud-session}

云端会话是指运行在 Anthropic 管理的基础设施上的 Claude Code 会话，或通过[自托管环境](https://code.claude.com/docs/en/self-hosted-environments)运行在你所在组织自有机器上的会话。图中展示了各个组成部分。图后的四个要点，才是真正会改变你工作方式的内容。

![你从浏览器、手机、桌面端、终端、Slack 或例行任务启动一个会话。它运行在一个全新的虚拟机中，其中包含位于 claude 分支上的仓库克隆、处于自动模式的 Claude Code，以及你的环境配置。GitHub 流量会经过一个代理，该代理将你的令牌保存在虚拟机之外；其他流量则会经过一个应用网络允许列表的安全代理。结果是一个分支和一个拉取请求。](../media/claude-code-in-the-cloud/7c0f2a65796202281cbc6ededff3f0dbfe216aca98e3831640eec064e2b85165.png)

*云会话剖析。智能体能够触达的一切都位于 VM 内。你的 GitHub token 和网络策略则位于 VM 之外。*

- **每项任务都有独立机器。** 你会获得一台全新的 VM，其中克隆了你的仓库并检出了一个新分支，因此不同会话无法访问彼此的文件或端口。参见[已安装内容](https://code.claude.com/docs/en/cloud-environments#installed-tools)。
- **你的 GitHub 令牌绝不会进入 VM。** 代理会持有它，而会话会获得一个短期凭据，该凭据只能推送到自己的工作分支。参见[GitHub 代理](https://code.claude.com/docs/en/cloud-environments#github-proxy)。
- **仓库中的 Claude 配置会一并带上，个人配置则不会。** `CLAUDE.md`、规则、技能、代理和命令会随仓库一起迁移，而你的 `~/.claude` 仍留在本地电脑上。参见[云会话中的设置](https://code.claude.com/docs/en/settings#settings-in-cloud-sessions)。
- **空闲 VM 会被回收。** 重新打开会话后，你会获得一台全新的 VM，并恢复对话记录，因此请提交你需要保留的工作。参见[环境过期](https://code.claude.com/docs/en/claude-code-on-the-web#environment-expired)。

有关规格、[权限模式](https://code.claude.com/docs/en/permission-modes)和网络级别，请参阅[云环境文档](https://code.claude.com/docs/en/cloud-environments)。

## 本地还是云端？ {#local-or-cloud}

云端会话并不会取代本地会话，大多数人会两者都用。下表展示了它们的区别，表后的段落说明各自适用的场景。

|                           | 本地会话                                                                       | 云会话                                                                                                |
| ------------------------- | ------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------ |
| 运行位置                  | 你的机器                                                                       | 每个任务使用一台全新的虚拟机                                                                                     |
| 笔记本休眠或离线          | 会话停止                                                                       | 会话继续运行                                                                                      |
| 同一仓库上的多个任务      | 分别处理工作树、端口并额外留意                                                  | 每个任务一台虚拟机和一个分支                                                                               |
| 智能体可访问的范围        | 你的用户账户可访问的任何内容，包括 SSH 密钥、云 CLI 工具和 `~/.claude` | 仓库、你设置的网络级别、你启用的连接器，以及会话级 GitHub 凭据 |
| 启动或继续位置            | 那台机器，或通过远程控制使用手机                                                | 浏览器、手机、Desktop、终端、Slack、API 调用或定时任务                                          |
| 审批模式                  | 任意模式，包括逐命令审批                                                       | Auto、Accept edits 或 Plan                                                                                   |
| 最终产出                  | 工作树中的改动                                                                 | 一个分支，以及在你想要时创建的拉取请求                                                                       |
| 计算资源                  | 你的机器                                                                       | 不单独收取计算费用；使用你套餐中的额度                                                                        |

当任务需要依赖只有你本机才具备的资源时，就保持本地运行。这包括包含真实本地数据的数据库、通过 VPN 访问的服务、GPU、手机模拟器，或桌面上的硬件设备。如果你需要进行紧密的视觉迭代，希望在几秒内在自己的浏览器中看到每次改动，也应保持本地运行；当你的组织启用了 [零数据保留](https://code.claude.com/docs/en/zero-data-retention)（这会关闭云端会话）时，同样应保持本地运行。

这些选项之间还有两项功能。**远程控制**将会话保留在你的机器上，并允许你通过手机或浏览器操控它。**[自托管环境](https://code.claude.com/docs/en/self-hosted-environments)**面向 Team 和 Enterprise 提供 Beta 测试，可在你所在组织自己的基础设施上运行云端会话，因此能够访问私有网络。

如果上述情况都不适用，那么这项任务就很适合放到云端。下一节将介绍最能从中受益的工作流。

## 适用于云会话的七种工作流 {#seven-workflows-that-suit-cloud-sessions}

这些工作流让表格中的差异真正发挥作用：每项任务使用一台独立机器，会话在你离开时仍继续运行，最后还会留下一个分支供你审阅。

### 1. 并行清理积压任务 {#1-clear-a-backlog-in-parallel}

假设你有五个彼此无关的小修复。在本地，你可能会一个接一个地处理它们，或者建立五个 worktree，并将各自的端口和安装环境隔离开来。在云端，你可以启动五个会话并审查五个分支。

```shell
claude --cloud "Fix the flaky test in auth.spec.ts"
claude --cloud "Update the API documentation"
claude --cloud "Refactor the logger to use structured output"
```

`claude --cloud` 会在当前分支克隆你的 GitHub 远程仓库，因此请先推送本地提交。VM 启动期间，CLI 会实时显示设置步骤清单，并暂存你输入的任何内容。

把每项任务都写成一个自包含的工单，明确说明出了什么问题、完成标准是什么，以及如何证明已经完成。那个关于不稳定测试的提示词已经给出了验证方式：连续运行测试套件至少 30 次。该会话实际运行了 40 次。

当这些任务属于同一项更大的工作时，**[项目](https://claude.com/blog/projects-redesigned)**（面向 Pro 和 Max 的公开测试版）会运行一个协调对话，为你启动并跟踪云端会话。随后，它会按状态对这些会话进行分组：进行中、等待你处理、可供审阅。

### 2. 让它验证修复效果 {#2-let-it-prove-the-fix}

不稳定测试是需要反复验证的工作中最典型的例子：你必须一遍又一遍地运行测试套件，而你不希望这个循环占用你正在使用的机器。在云端，Claude 修补了缓存，并用一条命令将整个测试套件运行了 40 次。

![不稳定测试会话中的 Bash 步骤：对 src/cache.js 打补丁，缓存进行中的 Promise，然后循环运行测试套件 40 次，输出为 runs=40 fails=0。](../media/claude-code-in-the-cloud/6ce551ccd1a1cd64a0f9c0fb8b8116e1ca1e260a9f5de861de798e0fe578afe6.png)

*40 次运行，零失败：不稳定测试会话中的真实命令和输出，在本地运行的 claude.ai/code 界面中重放。Claude 修补了 src/cache.js，并在一步内将完整测试套件循环运行了 40 次。路径显示在 /home/user 下。*

这台虚拟机没有计算费用，CPU 也不归你独占，因此要索要充分的证明。把测试套件运行 200 次，在 50 个提交中对回归问题进行二分定位，运行较慢的集成测试层，或者启动应用并按照文档会话中的方式用 curl 发起请求。

Claude 的每一轮交互仍会计入你的套餐额度，但在单条命令中运行较长的测试耗费很少。[前台命令](https://code.claude.com/docs/en/cloud-environments) 默认会在 2 分钟后超时（最多 10 分钟），随后继续在后台运行最多 30 分钟。你可以使用环境变量中的 `BASH_DEFAULT_TIMEOUT_MS` 和 `BASH_MAX_TIMEOUT_MS` 提高这些默认值。

### 3. 在办公桌前规划，在云端构建，在终端完成 {#3-plan-at-your-desk-build-in-the-cloud-finish-in-your-terminal}

对于较大的改动，先在反复沟通成本较低的阶段就方案达成一致。以 plan mode 启动 Claude，一起制定计划，提交该计划并推送。

```shell
claude --permission-mode plan
# ...agree on the plan, save it to docs/migration-plan.md, commit and push...
claude --cloud "Execute the migration plan in docs/migration-plan.md"
```

云端会话构建期间，你的终端仍可用于其他工作。构建完成后，将该会话拉取到本地，即可手动完成后续操作。

```shell
claude --teleport            # pick a cloud session
claude --teleport <session-id>
```

Teleport 会检查你是否位于同一个仓库中，获取会话所在分支、检出该分支，并将整个对话加载到你的终端中。你需要保持工作区干净（它会提供 stash 选项），并且该分支必须已推送到远端。在 Claude Code 内部，`/teleport`（或 `/tp`）会打开同一个选择器，先 `/tasks` 再 `t` 也可以。桌面应用则方向正好相反，其 **Open in** 菜单会将本地会话发送到云端。

### 4. 使用手机签到 {#4-check-in-from-your-phone}

Claude 应用中的 Code 标签页会连接到相同的会话。通过手机，你可以发起任务、跟进进度、引导任务方向、回答 Claude 提出的问题，或让 Claude 关注某个拉取请求。

有些问题如果不立刻问，等走到键盘前就忘了；手机正适合提这类问题。于是我在第四个会话里抛出了这样一个适合随手在手机上输入的问题：tidepool 是如何预测潮汐的，它在时间窗口的边缘可能会怎样出错？它运行代码核对答案，发现了一个真正的 bug。这个循环从不检查第一个或最后一个采样点，因此当高潮恰好出现在时间窗口起点时，API 会漏掉它。

![手机宽度的 claude.ai/code 截图，显示 Claude 回答的开头：predictTides 存在两个边界问题，通过运行它得到确认，并带有一个 “How it works” 部分。](../media/claude-code-in-the-cloud/b07f3e2a23b519b872849b868c7ff83d07521d5e36a4fd7e9d4c0b0fb4f0701f.png)

*从手机上提出的问题：claude.ai/code 在浏览器中以手机宽度呈现（不是原生应用），本地运行并回放第四个会话的真实回答*

![答案末尾：一张表格，按站点统计所报告的高值和低值出现等高相邻项的频率，以及建议的修复方案。](../media/claude-code-in-the-cloud/350260c5c66006b458f3f1512cf039933643e404080ac8aaa8c0451b23374d51.png)

*Claude 通过针对样本数据运行代码核实了每一项说法，且未修改任何文件*

### 5. 将 CI 失败和评审意见交给 Claude {#5-hand-ci-failures-and-review-comments-to-claude}

在仓库中安装 Claude GitHub App 后，云会话可以监视拉取请求（PR）并根据其变化采取行动。在 claude.ai/code 的会话中，从 CI 栏开启 **Auto-fix**。你也可以在终端的 PR 分支上运行 `/autofix-pr`，让移动应用监视该 PR，或者将 PR URL 粘贴到会话中。

Claude 会针对失败的检查和评审意见推送清晰的修复，并说明它做了哪些更改。遇到含糊不清或架构层面的问题，它会向你确认。评审讨论串中的回复会以你的 GitHub 用户名发布，并标记为 Claude Code。Claude 不会收到与基准分支发生合并冲突的通知，因此需要让它执行 rebase。它的评论还可能触发由评论驱动的自动化流程，例如 Atlantis。

### 6. 无需你亲自启动即可开始工作 {#6-start-work-without-starting-it-yourself}

**routine**（研究预览）是为完成某项任务而准备的一组已保存资源，例如提示词、代码仓库、连接器和环境。每次运行都是一个由触发器启动的云端会话。触发器可以是定时任务（最高频率为每小时一次）、对 routine 自身端点的 HTTP 调用，或 GitHub 事件（例如打开 pull request 或创建 release）。可在 claude.ai/code/routines、桌面应用中创建一个，或在 CLI 中使用 `/schedule` 创建。Routine 运行时不会弹出审批提示，并且默认会推送到带有 `claude/` 前缀的分支。

这里有两个更轻量的工具很有用。你可以从任何已登录的机器（包括 CI 作业）将后续任务排入正在运行的会话。

```shell
claude -p "The integration tier is green now; rebase on main and push" --cloud <session-id>
```

你还可以收藏预填充的会话。像 `claude.ai/code?prompt=Triage+the+newest+issues&repositories=acme-labs/tidepool` 这样的 URL 会打开 claude.ai/code，并已填好提示词和仓库。

### 7. 运行你并不完全信任的代码 {#7-run-code-you-dont-fully-trust}

贡献者的拉取请求、新依赖的安装脚本，或你五分钟前克隆的仓库，都可能运行你从未读过的代码。在你的笔记本电脑上，这些代码与你的 SSH 密钥、云端 CLI 会话和浏览器配置文件处在同一环境中。而在云会话中，它运行在一个一次性 VM 里；那里没有这些内容，取而代之的是限定于当前会话的 GitHub 凭据，以及[一个可收紧的网络](https://claude.com/resources/articles/enterprise-guide-to-securing-coding-agents)。

如需采用最严格的运行方式，可将环境的网络访问设置为 **None**，或保持 **Trusted**，后者允许访问包注册表、GitHub 和主流云 SDK 主机。即使设置为 None，Claude Code 仍会向 Anthropic API 发送请求，因此数据仍可能通过这种方式离开 VM，并且会话仍可推送到自己的分支。所有出站流量都会经过代理，该代理会记录主机名。

## 连接 GitHub，避免卡壳 {#connecting-github-without-getting-stuck}

如果你的第一个云端会话出了问题，最可能的原因出在 GitHub。大多数问题都源于云端会话需要两项独立的 GitHub 权限。

- **使用 GitHub 登录**用于向 Claude 表明你的身份。
- 在账户或组织上**安装 Claude GitHub App**用于设置 Claude 在该账户或组织中可以看到哪些私有仓库。

公共仓库只需前者即可。私有仓库则需要后者，并且必须安装在拥有它们的账户或组织上。如果你已连接 GitHub，但某个私有仓库没有显示，通常是因为该应用尚未安装在拥有该仓库的账户或组织上。

| 你已连接的内容 | 公开仓库 | 你的私有仓库 | 组织的私有仓库 | 自动修复、GitHub 触发器、项目 |
| ------------------------------------------ | ------------ | ---------------------------- | ----------------------------- | ----------------------------------- |
| 仅使用 GitHub 登录 | 是 | 否 | 否 | 否 |
| + 个人账号上的 App | 是 | 是 | 否 | 你的仓库 |
| + 组织上的 App（所有者批准） | 是 | 仅当你的账号上也有该 App 时 | 是 | 组织仓库 |
| `/web-setup`（你的 `gh` 令牌） | 是 | 是 | 你的令牌可访问的所有仓库 | 否，需要 App |

### 路径 A：在浏览器中连接（推荐） {#path-a-connect-in-the-browser-recommended}

在 [claude.ai/connect-github](https://claude.ai/connect-github) 连接你的 GitHub 账户，然后在拥有该仓库的账户或组织上安装 Claude GitHub App。对于组织，通常需要由所有者批准安装。[快速入门](https://code.claude.com/docs/en/web-quickstart)会逐步讲解每个步骤。

![带有“Connect to GitHub”按钮的 Code with Claude anywhere 界面。](../media/claude-code-in-the-cloud/ff85ccc8f6a5ae3f2212014490ad5850c9bdb622908e85b8e33a8177cfc18942.png)

*第 1 步，使用 GitHub 登录。claude.ai/code 的入门引导界面在本地运行，使用的是示例数据；插图中的仓库名称和 Research preview 标签都是产品自身视觉素材的一部分。*

![“连接你的仓库”界面，提示你在仓库上安装 Claude GitHub App，并带有“跳过”和“连接仓库”按钮。](../media/claude-code-in-the-cloud/84004dce66bdcb7f9b4529e584e715f5d6e3d3930409689ca48df28aac45e685.png)

*第 2 步，安装 Claude GitHub App*

如果 GitHub 没有将你带回到 claude.ai/code，[claude.ai/connect-github](https://claude.ai/connect-github) 的连接页面会提供一个简短清单，列出常见原因。其中之一是单点登录步骤；如果跳过这一步，组织的仓库就不会显示出来。

![显示五条提示的“连接未完成”屏幕：登录正确的 GitHub 账号，在单点登录步骤中授权每个组织，如果看到“GitHub 连接未完成”请重新开始，先连接自己的账号并让所有者稍后批准组织访问权限，或者在终端运行 /web-setup。](../media/claude-code-in-the-cloud/0855b55ac62191f9b92cd9f5f1d5ab2d8181b03eb155678dd859cc7c8f8722ed.png)

*如果 GitHub 没有把你带回来：产品自带的 GitHub 连接中断检查清单，来自本地运行的 claude.ai/code 界面中的快速设置入门流程*

自动修复、由 GitHub 触发的例行任务以及项目也都依赖该 App，因此即使你通过其他方式连接，也仍需安装它。

### 路径 B：使用 /web-setup 从终端连接 {#path-b-connect-from-your-terminal-with-web-setup}

如果你已经在使用 `gh` CLI，请在 Claude Code 中运行 `/web-setup`，将你的 `gh` 令牌发送到 Claude 账户。随后，会话即可访问该令牌有权访问的任何仓库，无论是否使用 App。有关完整步骤，请参阅[从终端连接](https://code.claude.com/docs/en/web-quickstart#connect-from-your-terminal)。在 Team 和 Enterprise 套餐中，必须由所有者先开启[快速设置](https://code.claude.com/docs/en/claude-code-on-the-web#quick-setup-for-team-and-enterprise)。

### 方案 C：一次性跳过 GitHub {#path-c-skip-github-for-a-one-off}

在没有 GitHub 远程仓库、或未安装 App 的仓库中运行 `claude --cloud` 时，Claude Code 会上传你的仓库打包内容，而不是克隆该仓库。只有在你的 GitHub 连接对该仓库拥有推送权限时，会话才能向该仓库回推内容。文档列出了[打包中包含和不包含的内容](https://code.claude.com/docs/en/claude-code-on-the-web#send-local-repositories-without-github)。

### 如果你使用 Team 或 Enterprise {#if-you-run-team-or-enterprise}

所有者只需完成一份简短的清单：在 [claude.ai/admin-settings/connectors](https://claude.ai/admin-settings/connectors) 启用 GitHub 连接器，在 [Claude Code 管理设置](https://claude.ai/admin-settings/claude-code) 中允许云端会话，在组织的仓库上安装 Claude GitHub App（或批准成员的请求），并决定是否启用 [Quick setup](https://code.claude.com/docs/en/claude-code-on-the-web#quick-setup-for-team-and-enterprise)。使用 IP 允许列表或 GitHub Enterprise Server 的组织还需要多执行一步。请参阅有关 [IP 允许列表](https://code.claude.com/docs/en/claude-code-on-the-web#limitations) 和 [GitHub Enterprise Server](https://code.claude.com/docs/en/github-enterprise-server) 的文档。

### 如果仍然无法正常工作 {#when-it-still-doesnt-work}

| 你看到的现象 | 原因 | 修复方法 |
| --- | --- | --- |
| 选择器中缺少某个私有仓库 | 该 App 未安装在拥有该仓库的账户或组织上，或者其仓库访问权限未包含该仓库 | 在该账户或组织上安装该 App，或在 GitHub 设置中将该仓库添加到 App 的 Repository access |
| 出现一条错误，提示你必须是组织所有者才能进行关联 | 该组织阻止了成员身份检查，通常是由于有待处理的 App 权限请求、IP allow list 或 SAML single sign-on | 由所有者在组织的 GitHub App 设置中接受待处理的权限请求、为已安装的 GitHub Apps 开启 IP allow list inheritance，或（在 SAML 下）授予 Claude 访问该组织的权限 |
| 连接后某个组织的仓库立即缺失 | 该组织使用 SAML single sign-on，且其授权步骤被跳过 | 在 GitHub 的 "Single sign-on to your organizations" 步骤中，继续之前请点击每个组织旁边的 **Authorize**。如果你已经跳过该步骤，请在 GitHub 设置中为该组织授权 Claude，然后重新连接 |
| 每个云端会话都因身份验证错误而失败 | 你的 Claude 组织使用了 IP allowlisting | 请支持团队豁免 Anthropic 托管服务 |

如需处理其他问题，请参阅文档中的[故障排查](https://code.claude.com/docs/en/claude-code-on-the-web#troubleshooting)，其中包括[连接 GitHub 后未显示任何仓库](https://code.claude.com/docs/en/web-quickstart#no-repositories-appear-after-connecting-github)。若要完全断开 GitHub 连接，请使用 claude.ai/customize/connectors。

## 让会话具备自检所需的一切 {#give-sessions-what-they-need-to-check-their-own-work}

一个能够运行测试的会话，会在把成果交回给你之前先检查自己的工作。否则，你审阅的将是尚未有人运行验证的改动。本指南中演示的大部分价值，都来自 Claude 实际执行各种操作：把测试套件运行了 40 次，启动服务器并对它执行 curl 请求，以及在窗口边缘进行潮汐计算。花十分钟做好环境配置，就能让 Claude 运行这些检查。

![显示了名为 tidepool 的“添加云环境”对话框，其中配置了受信任的网络访问权限、LOG\_LEVEL=debug，以及一个使用 apt-get 安装 shellcheck 的设置脚本。](../media/claude-code-in-the-cloud/aba93ba97b08d40ee9705338d22e861ed592cc8a7e32b8ddd715b6545b3c4fcd.png)

*在 claude.ai/code 界面添加云环境，选择本地运行，并填写示例值：名称、网络访问级别、.env 格式的变量和设置脚本*

- **从 Default 环境开始。** 它使用 Trusted 网络访问、没有变量，也没有 setup script，这对大多数 JavaScript、Python、Go 和 Rust 仓库已经足够。
- **为机器配置 setup script。** 它会在 Claude Code 启动前以 root 身份运行，因此 `apt install` 可以正常工作。它必须以退出码 0 结束，否则会话不会启动；并且应在大约五分钟内完成，以便对环境进行缓存。此后，新会话会从快照启动，你的工具已在磁盘上。更改脚本或允许的主机时，缓存会重建；此外大约每七天也会重建一次。
- **为项目使用 [SessionStart hook](https://claude.com/resources/articles/how-to-configure-hooks)。** 将 `npm install` 及类似步骤放入仓库 `.claude/settings.json` 中的 hook，使这些步骤在本地和云端以相同方式运行。如果某个步骤只应在云端运行，请检查 `CLAUDE_CODE_REMOTE`。Repository hooks 会在单仓库会话中加载。
- **按会话启动服务。** 缓存保存的是文件，此前运行的进程不会随之保留下来。让 Claude 运行 `service postgresql start`，或在 SessionStart hook 中执行。
- **选择能够满足需求的最小网络级别。** Trusted 覆盖常用包仓库。使用 Custom 添加私有包仓库，只有在任务需要开放互联网时才使用 Full。更改会在大约一分钟内对正在运行的会话生效。
- **不要把机密信息放在共享变量中。** 环境变量对该环境的任何使用者都可见。在 Pro 和 Max 上，在 VM 外部，环境的 API 凭据会为发往你指定主机的请求附加密钥，因此密钥不会存放在变量中。
- **把这些命令写进 CLAUDE.md。** 你的个人 `~/.claude` 不会传到云端 VM。如果 Claude 需要知道如何运行集成测试，仓库里必须写明这一点。

## 带来回报的习惯 {#habits-that-pay-off}

- **一个任务，一个会话。** 小型且相互独立的会话更易审阅，丢弃成本也更低。
- **要求提供证据。** 点明能证明任务已完成的命令，并在查看 diff 之前阅读 Claude 的总结。
- **在 `claude --cloud` 之前推送。** VM 会从 GitHub 克隆，因此未推送的提交不会进入该 VM。
- **长任务要边做边提交。** 空闲 VM 可能会被回收。
- **在 diff 视图中审阅。** 内联评论会合并到你的下一条消息中，而 Create PR 可以打开完整 PR、草稿 PR 或 GitHub 的撰写页面。
- **在 Claude 工作时进行引导。** Claude 工作期间发送的消息会排队，你也可以撤回队列中的消息。
- **共享会话。** 在 Team 和 Enterprise 中，将某个会话的 visibility 设置为 Team，以便审阅者了解这项更改是如何完成的。来自云端会话的提交会带有一个指回对话记录的 `Claude-Session` trailer。
- **留意用量限制。** 并行会话会同时消耗你的套餐限额，因此五个会话消耗限额的速度大约是一个会话的五倍。Routines 有自己的每小时上限，[项目](https://code.claude.com/docs/en/claude-projects) 每天最多可以启动 200 个新线程。

## 常见问题 {#common-questions}

**谁可以使用云端会话？** Pro、Max 和 Team 套餐，以及拥有高级席位或 Chat + Claude Code 席位、并使用 claude.ai 账号登录的 Enterprise 用户。如果使用 Console API 密钥或第三方提供商，则无法使用云端会话。请参阅[云端会话文档](https://code.claude.com/docs/en/claude-code-on-the-web)。

**我的数据会去哪里？** Anthropic 会存储会话记录，保留时长取决于你的套餐和模型改进设置。虚拟机在闲置一段时间后会被回收，删除会话也会移除其数据。请参阅[数据使用](https://code.claude.com/docs/en/data-usage)和[安全](https://code.claude.com/docs/en/security)。

**Claude 会使用我的云端会话数据训练模型吗？** 云端会话遵循与 Claude Code 其他部分相同的政策。在 Team、Enterprise 和 API 上，除非你的组织选择加入，否则 Anthropic 不会使用你的代码或提示词训练模型。在 Free、Pro 和 Max 上，这取决于你的[模型改进设置](https://claude.ai/settings/data-privacy-controls)。请参阅[数据使用](https://code.claude.com/docs/en/data-usage)。

**它能处理我的大型仓库吗？** 这台虚拟机大约有 4 个 vCPU、16 GB 内存和 30 GB 磁盘空间。把耗资源的安装步骤放进 [setup 脚本](https://code.claude.com/docs/en/cloud-environments#setup-scripts)，这样它们只运行一次，并最终纳入缓存快照。

**GitLab 或 Bitbucket 呢？** `claude --cloud` 可以从任意 git 仓库上传 bundle，但会话无法将内容推送回这些平台。[GitHub Enterprise Server](https://code.claude.com/docs/en/github-enterprise-server) 在 Team 和 Enterprise 中受支持。请参阅[平台限制](https://code.claude.com/docs/en/claude-code-on-the-web#limitations)。

**并行分支发生冲突时会发生什么？** 这些会话彼此并不知道对方的存在。合并一个分支，然后[给下一个会话发送后续消息](https://code.claude.com/docs/en/claude-code-on-the-web#send-follow-ups-from-the-cli)，例如 `claude -p "rebase on main and fix any conflicts" --cloud <session-id>`。

**我的本地工具会丢失吗？** 用户级配置不会随环境迁移，因此请把团队需要的内容移入仓库：将团队需要的技能与命令提交到 `.claude/` 下，把项目级 MCP 服务器添加到 `.mcp.json`，并在 `CLAUDE.md` 中记录测试命令。[云会话中的设置](https://code.claude.com/docs/en/settings#settings-in-cloud-sessions) 列出了每个会话会读取的内容。

## 五分钟快速开始 {#start-in-five-minutes}

设置大约需要五分钟。之后，你可以把任务交出去，合上笔记本电脑，回来时就能看到一个可供审查的分支。

1. 打开 claude.ai/code，或在 Claude Code 中使用你的 claude.ai 账户运行 `/login`。
2. 连接 GitHub，并在仓库所在的位置安装 Claude GitHub App。
3. 选择仓库和 Default environment。
4. 从待办列表中给 Claude 分配一个任务，并提供一个能证明任务已完成的命令。
5. 关闭标签页。稍后通过手机查看进展，然后在 claude.ai/code 审查 diff 并创建 pull request。