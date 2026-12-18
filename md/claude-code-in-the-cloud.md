# 云端 Claude Code：云端会话实战指南

当 Claude Code 在自己的机器上运行会有哪些变化、哪些工作流最受益，以及如何一次就成功连接 GitHub。

- 作者：Addy Osmani（技术团队成员）
- 发布于：2026-10-06
- URL：<https://claude.dev/blog/claude-code-in-the-cloud/>

---

你大概是在自己笔记本电脑的终端里运行 [Claude Code](https://claude.com/product/claude-code) 的。那个会话在三个方面依赖这台笔记本：

- 它共享你的工作树，所以同一个仓库上的两个会话可能编辑同一文件、争抢同一个端口。
- 它用你的凭据运行。
- 电脑休眠或 Wi-Fi 断开时它就停了。

[云端会话](https://code.claude.com/docs/en/claude-code-on-the-web)让 Claude Code 跑在一台专属机器上。每项任务都会得到一台全新的虚拟机，你的仓库已克隆到一个新分支，环境配置也已完成。

你可以从 [claude.ai/code](https://code.claude.com/docs/en/web-quickstart)、[Claude 移动应用](https://code.claude.com/docs/en/mobile)、[桌面应用](https://code.claude.com/docs/en/desktop#run-long-running-tasks-in-the-cloud)、[终端](https://code.claude.com/docs/en/claude-code-on-the-web#from-terminal-to-cloud)和 [Slack](https://code.claude.com/docs/en/slack) 启动它。之后你可以在浏览器、移动应用和桌面应用里跟进它。工作完成后，它停在一个分支上，你可以据此创建拉取请求。

云端会话随你的 Pro、Max、Team 或 Enterprise 套餐免费提供：云机器不单独收费，会话与 Claude Code 的其他功能共用同样的用量额度。视套餐而定，组织所有者可能需要先[开启云端会话](https://claude.ai/admin-settings/claude-code)。

为写这篇指南，我针对一个小示例仓库跑了四次真实的云端会话。它们的会话记录、diff 和耗时贯穿全文。截图中的仓库和用户是虚构的，但其中的工作、产出和数字都来自那些会话。

云端会话的主要优点之一，是你可以同时跑多个任务，而它们互不干扰。下面这三个是我在 16 秒内先后启动的，各自跑在自己的机器上。要是在我的笔记本上，我只能一个接一个地跑，或者得花心思让它们别互相干扰。

[视频：一个仓库上三个云端会话的真实时间线，以第一次启动为起点按秒计。斜纹条是重建示例仓库的搭建步骤（正常使用中会是 GitHub 克隆），每个点是一次工具调用。](https://claude.dev/media/84f43e2c4f4d1dce037e0807473d5bc41652ecd6a8dbffa5a835407a9bcc180f.mp4) —— 三个云端会话在三台 VM 中的时间线，启动时间相隔不到 16 秒。斜纹搭建条之后，不稳定测试修复在 65 秒完成，测试套件跑了 40 次、0 失败；文档重写在 62 秒完成，修了 5 处文档错误；结构化日志改动在 87 秒完成，产出 JSON 日志和 5 个新测试。

## 三个任务，一个仓库，三台机器 {#three-tasks-one-repository-three-machines}

示例仓库是 **tidepool**，一个为三个虚构港口预测潮汐的小型 Node API。它有三个普通问题：一个测试大约每四次运行失败一次，API 文档描述了代码已不再读取的参数，日志器用字符串拼接来生成日志行。

我在 16 秒内启动了三个云端会话，每个问题一个。我用程序方式启动它们，因为 tidepool 不在 GitHub 上，每个会话首先根据提示词里的文件重建仓库。用真实仓库时你会跳过这一步，而从终端启动时，每个会话就是一条 `claude --cloud` 命令。三个提示词简写如下：

```shell
claude --cloud "npm test fails maybe one run in four. Find the flaky test, fix the root cause in the code (not the test), and prove it by running the suite at least 30 times in a row."
claude --cloud "docs/API.md is out of date with src/server.js. Rewrite it so every endpoint, parameter, default and response shape matches the code. Start the server and run each curl example to check it."
claude --cloud "Make src/logger.js emit one JSON object per line, keep LOG_LEVEL, and log method, path, status and duration_ms as fields. Add a test for the logger."
```

这些会话分别运行了 61、65 和 72 秒，三个都在第一个会话启动后 87 秒内完成。重建仓库大约占每次运行时间的三分之一到一半多一点。结果如下。

- **不稳定测试。** Claude 在 `TtlCache.get` 里发现了一个竞态。缓存只在加载器完成后才存值，因此加载期间对同一个键发起的第二次 `get` 会再次调用加载器。Claude 把缓存改成存储进行中的 promise，加载失败时丢弃该条目，然后连续跑了 40 次 `npm test`，零失败。
- **文档。** Claude 启动服务，对每个端点跑了 curl，发现旧文档有五处错误。它列出了 API 从不返回的字段，记录了代码忽略的 `days` 参数，把高度写成英尺（实际是米），漏掉了 `/next-high` 端点，还省略了错误响应。它还发现一个畸形的 `from=` 值会返回空列表和 200，于是把它作为注意事项记录下来，而没有去改它没被要求动的服务器代码。
- **日志器。** Claude 写了 JSON 日志器，把请求日志改成结构化字段，加了五个测试。它的提交里带进了一个失败的测试，于是 Claude 把缓存测试重跑了八次，发现其中五次失败，追溯到一个不稳定测试会话正在修复的同一个竞态。它提出了同样的修复方案，但没动缓存，因为那超出了它的任务，并在总结里说明测试套件并不干净。

![claude.ai/code 显示结构化日志会话：src/server.js 的展开 diff，把用字符串拼出的请求日志替换为 logger.info('request', { method, path, status, duration\_ms })，以及 claude/structured-logging 的分支栏和一个 Create PR 按钮。](https://claude.dev/media/6dfaea2721b24b4bcaeb1ecd1888d0b592776c363e69f8563a1db7ea97413659.png)

*claude.ai/code 界面里的三个会话，在本地运行并回放它们真实的会话记录。搭建步骤被裁剪，路径显示在 /home/user 下，侧边栏底部三个标题是填充内容，模式标签显示的是默认值。*

![修复不稳定测试会话：给 cache.js 打补丁并运行测试套件 40 次的命令，输出 runs=40 fails=0，以及 Claude 对 TtlCache.get 中竞态的解释。](https://claude.dev/media/caa714fdd2f78736773e380b98b2491123ef497120b00760b9bef931c21a29c0.png)

*修复不稳定测试会话*

![更新 tidepool API 文档会话：Claude 对旧 docs/API.md 五处错误的总结。](https://claude.dev/media/a195ee38cd704981526163e2824c10fc9ba813b2dce9045ce2d6ab8651159a70.png)

*更新 tidepool API 文档会话*

[视频：同一本地构建的 20 秒录屏：在三个会话之间点击切换，然后滚动日志会话的会话记录](https://claude.dev/media/f821b611fd96e1d6e5ef41e731d1c13a0b9d2fd5fa09d2e0c593f9d38a1a5095.mp4) —— 在侧边栏的三个会话之间点击切换，然后滚动日志会话的记录。

日志器的结果说明了为什么云端会话适合并行工作。每个会话都有自己那份仓库副本、自己的进程和自己的分支。文档会话和日志会话各自启动了 API 服务来测试，彼此互不影响。在单台笔记本上，两个智能体在同一个检出目录里工作会编辑同一文件，除非各自选不同端口，否则还会在端口上撞车。

正因为这种隔离，日志会话无法访问第一个会话正在做的缓存修复。请按文件边界拆分并行任务，按合理顺序合并分支，并预期会看到一个会话报告另一个会话正在修复的问题。

## 云端 Claude Code 会话的内部机制 {#under-the-hood-of-a-claude-code-cloud-session}

云端会话是运行在 Anthropic 托管基础设施上的 Claude Code 会话，或者通过[自托管环境](https://code.claude.com/docs/en/self-hosted-environments)跑在你组织自己的机器上。图中展示了各个组成部分。图后的四条要点是真正会改变你工作方式的。

![你可以从浏览器、手机、桌面、终端、Slack 或例行任务启动一个会话。它运行在一台全新 VM 里，你的仓库克隆在一个 claude 分支上，Claude Code 处于自动模式，并带你的环境配置。GitHub 流量经过一个把令牌留在 VM 之外的代理；其他流量经过一个执行网络允许列表的安全代理。结果是一个分支和一个拉取请求。](https://claude.dev/media/7c0f2a65796202281cbc6ededff3f0dbfe216aca98e3831640eec064e2b85165.png)

*云端会话剖析。智能体能触及的一切都在 VM 之内。你的 GitHub 令牌和网络策略在 VM 之外。*

- **每项任务都有自己的机器。** 一台全新 VM，你的仓库克隆在一个新分支上，所以会话之间碰不到对方的文件或端口。参见[安装了什么](https://code.claude.com/docs/en/cloud-environments#installed-tools)。
- **你的 GitHub 令牌从不进入 VM。** 一个代理持有它，会话得到的是一个短期凭据，只能推送到自己的工作分支。参见 [GitHub 代理](https://code.claude.com/docs/en/cloud-environments#github-proxy)。
- **仓库里的 Claude 配置会跟过来，你的个人配置不会。** `CLAUDE.md`、规则、技能、智能体和命令随仓库走，而你的 `~/.claude` 留在笔记本上。参见[云端会话中的设置](https://code.claude.com/docs/en/settings#settings-in-cloud-sessions)。
- **空闲 VM 会被回收。** 重新打开会话时你会得到一台全新 VM，对话被恢复，所以把你关心的工作及时提交。参见[环境过期](https://code.claude.com/docs/en/claude-code-on-the-web#environment-expired)。

关于规格、[权限模式](https://code.claude.com/docs/en/permission-modes)和网络级别，参见[云端环境文档](https://code.claude.com/docs/en/cloud-environments)。

## 本地还是云端？ {#local-or-cloud}

云端会话不会取代本地会话，多数人两者都用。下表展示它们的区别，表后的段落说明各自适合什么场景。

|                           | 本地会话                                                                        | 云端会话                                                                                                |
| ------------------------- | ------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------- |
| 运行位置                  | 你自己机器上的终端                                                              | Anthropic 托管的基础设施，或你组织自托管的机器                                                          |
| 电脑休眠 / 断网           | 会话停止                                                                        | 会话继续                                                                                                |
| 同一仓库多任务           | 共享工作树，可能改同一文件、抢同一端口                                         | 每项任务各自独立机器，互不干扰                                                                          |
| 机器人访问的来源          | 你的凭据                                                                        | 你的 GitHub 令牌从不进入 VM，代理持有它                                                                 |
| 配置                      | 你的个人 `~/.claude` 配置生效                                                     | 随仓库走的是 `CLAUDE.md`、规则、技能、智能体与命令；个人的不跟过来                                         |
| 存储        | 工作留在本地                                                                    | 结果留在分支上，需要时变成拉取请求；空闲 VM 会被回收                                                       |

当任务需要只有你机器上才有的东西时，留在本地。当工作可以并行拆分、任务会跑到笔记本难以承受的时长、或者你想让不受信任的代码在隔离环境里运行时，用云端。多数人两者都用。

## 充分发挥云端会话优势的七个工作流 {#seven-workflows-that-suit-cloud-sessions}

这些工作流把上表中的差异真正用了起来：每项任务一台独立机器、你离开时会话仍在跑、结束时留一个分支供你审查。

### 1. 并行消化积压任务 {#1-clear-a-backlog-in-parallel}

假设你有五个互不相关的小修复。在本地，你得一个接一个做，或者搭五个工作树、把它们的端口和安装依赖隔离开。在云端，你启动五个会话，然后审查五个分支。

```shell
claude --cloud "Fix the flaky test in auth.spec.ts"
claude --cloud "Update the API documentation"
claude --cloud "Refactor the logger to use structured output"
```

`claude --cloud` 会在你当前分支上克隆你的 GitHub 远程，所以要先把本地提交推送上去。VM 启动期间，CLI 会显示一份实时的配置步骤清单，并把你输入的任何内容排入队列。

把每项任务写成一张自包含的工单，说明哪里出了问题、完成是什么样子、以及如何证明。那个不稳定测试的提示词就写明了证明方式：连续把测试套件跑至少 30 次。会话跑了 40 次。

当这些任务属于一项更大的工作时，**[项目](https://claude.com/blog/projects-redesigned)**（Pro 和 Max 的公开测试版）会运行一个协调者对话，替你启动并跟踪这些云端会话，然后按状态分组：进行中、等待你、待审查。

### 2. 让它证明修复有效 {#2-let-it-prove-the-fix}

不稳定测试是需要反复证明的最典型场景：你得一遍遍跑测试套件，又不想让这个循环占住你正在工作的机器。在云端，Claude 给缓存打了补丁，并在一条命令里把整个套件跑了 40 次。

![不稳定测试会话的 Bash 步骤：给 src/cache.js 打补丁以缓存进行中的 promise，然后循环运行测试套件 40 次，输出 runs=40 fails=0。](https://claude.dev/media/6ce551ccd1a1cd64a0f9c0fb8b8116e1ca1e260a9f5de861de798e0fe578afe6.png)

*40 次运行、零失败：不稳定测试会话的真实命令和输出，在本地运行的 claude.ai/code 界面里回放。Claude 给 src/cache.js 打了补丁，并在一步里把整个套件循环跑了 40 次。路径显示在 /home/user 下。*

VM 不收算力费，它的 CPU 也不是你的，所以尽管要求彻底的验证。把测试套件跑 200 次，在 50 个提交间二分定位一次回归，跑最慢的集成测试层，或者像文档会话那样启动应用并用 curl 打它。

Claude 的每一轮仍计入你的套餐额度，但一条命令里的长时间测试几乎不花什么。[前台命令](https://code.claude.com/docs/en/cloud-environments)默认 2 分钟超时（最多 10 分钟），之后会在后台继续最多 30 分钟。你可以在环境变量里用 `BASH_DEFAULT_TIMEOUT_MS` 和 `BASH_MAX_TIMEOUT_MS` 提高默认值。

### 3. 在桌前规划，在云端构建，在终端收尾 {#3-plan-at-your-desk-build-in-the-cloud-finish-in-your-terminal}

对较大的改动，先在来回沟通成本低的地方把方案敲定。以计划模式启动 Claude，一起把计划定下来，提交并推送。

```shell
claude --permission-mode plan
# ...agree on the plan, save it to docs/migration-plan.md, commit and push...
claude --cloud "Execute the migration plan in docs/migration-plan.md"
```

云端会话构建时，你的终端腾出来做别的事。完成后，把会话拉下来手工收尾。

```shell
claude --teleport            # pick a cloud session
claude --teleport <session-id>
```

Teleport 检查你在同一个仓库、拉取会话分支、检出它，并把整段对话加载进你的终端。你需要一个干净的工作树（它会提供暂存选项），分支也必须已推送。在 Claude Code 内部，`/teleport`（或 `/tp`）打开同样的选择器，`/tasks` 然后按 `t` 也可以。桌面应用则相反，它的 **Open in** 菜单把本地会话送到云端。

### 4. 用手机随时查看 {#4-check-in-from-your-phone}

Claude 应用里的 Code 标签连着同一批会话。从手机上你可以启动任务、跟进、引导、回答 Claude 的提问，或告诉 Claude 盯着一个拉取请求。

手机很适合那些你走到键盘前就会忘掉的问题。我给第四个会话提了这样一个问题：tidepool 如何预测潮汐，在时间窗口的边缘它可能怎么出错？它运行代码验证答案，发现了一个真实的 bug：那个循环从不检查第一个或最后一个样本，因此 API 会漏掉恰好落在窗口起点的涨潮。

![手机宽度的 claude.ai/code，显示 Claude 回答的开头：predictTides 有两个边缘问题，经运行确认，并带一个“工作原理”小节。](https://claude.dev/media/b07f3e2a23b519b872849b868c7ff83d07521d5e36a4fd7e9d4c0b0fb4f0701f.png)

*用手机提的问题：浏览器里手机宽度的 claude.ai/code（不是原生应用），本地运行并回放第四个会话的真实回答*

![回答的结尾：一张表格，按站点统计上报的高潮和低潮有等高峰值邻居的频率，以及建议的修复方案。](https://claude.dev/media/350260c5c66006b458f3f1512cf039933643e404080ac8aaa8c0451b23374d51.png)

*Claude 通过对样本数据运行代码核对了每一条论断，没有改动任何文件*

### 5. 把 CI 失败和评审意见交给 Claude {#5-hand-ci-failures-and-review-comments-to-claude}

在仓库安装了 Claude GitHub App 后，云端会话可以盯着一个拉取请求并据此行动。在 claude.ai/code 的会话里，从 CI 栏打开 **Auto-fix**。你也可以在终端里对 PR 分支运行 `/autofix-pr`，让移动应用盯着该 PR，或把 PR 链接粘贴进一个会话。

Claude 会为失败的检查和评审意见推送清晰的修复，并解释它改了什么。遇到任何含糊或涉及架构的事，它会来问你。评审线程里的回复以你的 GitHub 用户名发布，并标注为 Claude Code。Claude 不会收到与基线分支合并冲突的通知，所以要让它 rebase。它的评论还可能触发由评论驱动的自动化，例如 Atlantis。

### 6. 不用自己动手就开始工作 {#6-start-work-without-starting-it-yourself}

**例行任务**（研究预览）是把若干保存的资源组合起来完成一项任务，例如一个提示词、几个仓库、连接器和一个环境。每次运行都是一个由触发器启动的云端会话。触发器可以是定时计划（最常见是按小时）、对例行任务自身端点的一次 HTTP 调用，或 GitHub 事件（如 PR 打开或发布）。你可以在 claude.ai/code/routines、桌面应用里创建，或在 CLI 里用 `/schedule`。例行任务运行时不弹审批提示，默认推送到 `claude/` 前缀的分支。

有两个小工具能帮上忙。你可以从任何已登录的机器（包括 CI 任务）向运行中的会话排入一条后续指令。

```shell
claude -p "The integration tier is green now; rebase on main and push" --cloud <session-id>
```

你还可以把预填好的会话存成书签。像 `claude.ai/code?prompt=Triage+the+newest+issues&repositories=acme-labs/tidepool` 这样的 URL，打开 claude.ai/code 时提示词和仓库就已填好。

### 7. 运行你不完全信任的代码 {#7-run-code-you-dont-fully-trust}

贡献者的拉取请求、新依赖的安装脚本、或你五分钟前克隆的仓库，都可能运行你没读过的代码。在笔记本上，这些代码紧挨着你的 SSH 密钥、云 CLI 会话和浏览器配置运行。在云端会话里，它运行在一次性的 VM 中，那里没有这些东西，只有一个会话级的 GitHub 凭据和[一张你可以收窄的网络](https://claude.com/resources/articles/enterprise-guide-to-securing-coding-agents)。

把环境的网络访问设为 **None** 是最严格的运行方式，或者保留 **Trusted**，它允许包注册源、GitHub 和主要的云 SDK 主机。即便是 None，Claude Code 仍会向 Anthropic API 发请求，所以数据仍可能经由那条路离开 VM，会话也仍能推送到自己的分支。所有出站流量都经过一个记录主机名的代理。

## 连接 GitHub 时不卡壳 {#connecting-github-without-getting-stuck}

如果你的第一个云端会话出问题，GitHub 是最可能的原因。大多数问题源于云端会话需要两项独立的 GitHub 权限。

- **用 GitHub 登录**告诉 Claude 你是谁。
- 在账户或组织上**安装 Claude GitHub App**决定 Claude 在那里能看到哪些私有仓库。

公共仓库只需第一项。私有仓库需要第二项，并且安装在拥有它们的那个账户或组织上。如果你已连接 GitHub 但某个私有仓库不见了，通常是 App 没装在拥有它的账户或组织上。

| 你已连接的                              | 公共仓库 | 你的私有仓库                 | 组织的私有仓库                | 自动修复、GitHub 触发器、项目 |
| --------------------------------------- | -------- | ---------------------------- | ----------------------------- | ----------------------------- |
| 仅用 GitHub 登录                        | 是       | 否                           | 否                            | 否                            |
| + 个人账户上装了 App                    | 是       | 是                           | 否                            | 你的仓库                      |
| + 组织上装了 App（需所有者批准）        | 是       | 仅当个人账户上也装了          | 是                            | 组织仓库                      |
| `/web-setup`（你的 `gh` 令牌）           | 是       | 是                           | 你的令牌能触及的任何仓库      | 否，需要 App                  |

### 路径 A：在浏览器里连接（推荐） {#path-a-connect-in-the-browser-recommended}

在 [claude.ai/connect-github](https://claude.ai/connect-github) 连接你的 GitHub 账户，然后在拥有你仓库的账户或组织上安装 Claude GitHub App。对组织来说，通常需要所有者批准安装。[快速入门](https://code.claude.com/docs/en/web-quickstart)会逐步讲解。

![“随处使用 Claude 编码”界面，带一个 Connect to GitHub 按钮。](https://claude.dev/media/ff85ccc8f6a5ae3f2212014490ad5850c9bdb622908e85b8e33a8177cfc18942.png)

*第 1 步，用 GitHub 登录。claude.ai/code 的引导界面，本地运行并使用示例数据；插图里的仓库名和 Research preview 标签都是产品自身的素材。*

![“连接你的仓库”界面，要求你在仓库上安装 Claude GitHub App，带 Skip 和 Connect repositories 按钮。](https://claude.dev/media/84004dce66bdcb7f9b4529e584e715f5d6e3d3930409689ca48df28aac45e685.png)

*第 2 步，安装 Claude GitHub App*

如果 GitHub 没有把你送回 claude.ai/code，[claude.ai/connect-github](https://claude.ai/connect-github) 的连接页面可以显示一份针对常见原因的简短清单。其中之一是单点登录步骤，跳过它会隐藏组织的仓库。

![“连接未完成”界面，给出五条提示：登录正确的 GitHub 账户、在单点登录步骤授权每个组织、如果看到 GitHub connection not completed 就重新开始、先连接自己的账户再让所有者稍后批准组织访问、或者从终端运行 /web-setup。](https://claude.dev/media/0855b55ac62191f9b92cd9f5f1d5ab2d8181b03eb155678dd859cc7c8f8722ed.png)

*如果 GitHub 没把你送回来：产品自带的 GitHub 连接中断检查清单，来自本地运行的 claude.ai/code 界面中的快速配置引导流程*

自动修复、GitHub 触发的例行任务和项目也依赖 App，所以即使你用别的方式连接，也要安装它。

### 路径 B：从终端用 /web-setup 连接 {#path-b-connect-from-your-terminal-with-web-setup}

如果你已经在用 `gh` CLI，在 Claude Code 里运行 `/web-setup`，把你的 `gh` 令牌发给你的 Claude 账户。这样会话就能触及该令牌能访问的任何仓库，无论是否装了 App。参见[从终端连接](https://code.claude.com/docs/en/web-quickstart#connect-from-your-terminal)的讲解。在 Team 和 Enterprise 套餐上，所有者必须先开启[快速配置](https://code.claude.com/docs/en/claude-code-on-the-web#quick-setup-for-team-and-enterprise)。

### 路径 C：一次性场景下跳过 GitHub {#path-c-skip-github-for-a-one-off}

在一个没有 GitHub 远程、或没装 App 的仓库里运行 `claude --cloud`，Claude Code 会改为上传你仓库的一个包，而不是克隆它。只有当你的 GitHub 连接对该仓库有推送权限时，会话才能推回去。文档列出了[这个包包含和不包含什么](https://code.claude.com/docs/en/claude-code-on-the-web#send-local-repositories-without-github)。

### 如果你用 Team 或 Enterprise {#if-you-run-team-or-enterprise}

所有者有一份简短清单：在 [claude.ai/admin-settings/connectors](https://claude.ai/admin-settings/connectors) 开启 GitHub 连接器，在 [Claude Code 管理设置](https://claude.ai/admin-settings/claude-code)里允许云端会话，在组织的仓库上安装 Claude GitHub App（或批准成员的请求），并决定是否开启[快速配置](https://code.claude.com/docs/en/claude-code-on-the-web#quick-setup-for-team-and-enterprise)。带 IP 允许列表或 GitHub Enterprise Server 的组织多一个步骤。

### 当它还是不工作时 {#when-it-still-doesnt-work}

| 你看到的                                              | 原因                                                                                                  | 修复                                                                                                                                                                                       |
| ----------------------------------------------------- | ----------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 选择器里缺了一个私有仓库                              | App 没装在拥有它的账户或组织上，或者它的仓库访问设置排除了该仓库                                       | 在那里安装 App，或在 GitHub 设置的 App 仓库访问里把这个仓库加进去                                                                                                                           |
| 一条错误说你必须是组织的所有者才能连接它              | 组织屏蔽了成员身份检查，通常是因为有待处理的 App 权限请求、IP 允许列表或 SAML 单点登录                  | 所有者在组织的 GitHub App 设置里接受待处理的权限请求、为已安装的 GitHub App 开启 IP 允许列表继承，或者（在 SAML 下）授予 Claude 对该组织的访问权限                                            |
| 刚连接完就缺了一个组织的仓库                          | 该组织使用 SAML 单点登录，其授权步骤被跳过                                                             | 在 GitHub 的“单点登录到你的组织”步骤里，继续之前先点每个组织旁的 **Authorize**。如果已经跳过，在 GitHub 设置里为该组织授权 Claude，然后重连                                               |
| 每个云端会话都因认证错误而失败                        | 你的 Claude 组织使用了 IP 允许列表                                                                     | 请支持人员豁免 Anthropic 托管的服务                                                                                                                                                           |

其他情况，参见文档里的[故障排查](https://code.claude.com/docs/en/claude-code-on-the-web#troubleshooting)，包括[连接 GitHub 后不显示任何仓库](https://code.claude.com/docs/en/web-quickstart#no-repositories-appear-after-connecting-github)。要彻底断开 GitHub，用 claude.ai/customize/connectors。

## 让会话有能力检查自己的工作 {#give-sessions-what-they-need-to-check-their-own-work}

一个能运行你测试的会话，会在把工作交还之前检查自己的工作。做不到这一点，你审查的就是没人跑过的改动。本指南演示中的大部分价值，来自 Claude 真正去运行东西：测试套件跑 40 次、启动服务并用 curl 请求、在窗口边缘做潮汐计算。花十分钟配置环境，就能让 Claude 有能力跑这些检查。

![添加云端环境对话框，名称为 tidepool，网络访问为 Trusted，LOG\_LEVEL=debug，以及一个用 apt-get 安装 shellcheck 的搭建脚本。](https://claude.dev/media/aba93ba97b08d40ee9705338d22e861ed592cc8a7e32b8ddd715b6545b3c4fcd.png)

*在 claude.ai/code 界面添加云端环境，本地运行并使用示例值：名称、网络访问级别、.env 格式的变量，以及一个搭建脚本*

- **从 Default 环境开始。** 它使用 Trusted 网络访问、没有变量、没有搭建脚本，这对大多数 JavaScript、Python、Go 和 Rust 仓库已经够用。
- **用搭建脚本配置机器。** 它在 Claude Code 启动前以 root 身份运行，所以 `apt install` 可以用。它必须退出码为 0，否则会话不会启动，并且应该在大约五分钟内完成，好让环境被缓存。之后，新会话会从快照启动，你的工具已经在磁盘上。当你改动脚本或允许的主机时，缓存会重建，大约每七天也会重建一次。
- **用 [SessionStart 钩子](https://claude.com/resources/articles/how-to-configure-hooks)配置项目。** 把 `npm install` 和类似步骤放进仓库 `.claude/settings.json` 的钩子里，这样它们在本地和云端都以同样方式运行。如果某一步只应在云端运行，检查 `CLAUDE_CODE_REMOTE`。
- **按会话启动服务。** 缓存存放的是文件，运行中的进程不会存活下来。让 Claude 运行 `service postgresql start`，或者在 SessionStart 钩子里做。
- **选能用的最窄网络级别。** Trusted 覆盖常见注册源。用 Custom 添加一个私有注册源，只在任务需要开放互联网时用 Full。改动大约在一分钟内到达运行中的会话。
- **别把秘密放进共享变量。** 环境变量对任何使用该环境的人都可见。在 Pro 和 Max 上，环境的 API 凭据会在 VM 之外为你指定的主机把密钥附加到请求上，因此密钥不会出现在变量里。
- **把命令写进 CLAUDE.md。** 你的个人 `~/.claude` 到不了云端 VM。如果 Claude 需要知道怎么跑集成测试，仓库必须说明。

## 值得养成的习惯 {#habits-that-pay-off}

- **一个任务，一个会话。** 小而独立的会话更容易审查，丢弃成本也更低。
- **索要证据。** 说出那条能证明任务完成的命令，并在看 diff 之前先读 Claude 的总结。
- **在 `claude --cloud` 之前先推送。** VM 从 GitHub 克隆，所以未推送的提交到不了它那里。
- **长任务边做边提交。** 空闲的 VM 可能被回收。
- **在 diff 视图里审查。** 行内评论会被批量送进你的下一条消息，**Create PR** 可以打开完整 PR、草稿或 GitHub 的撰写页面。
- **在 Claude 工作时继续引导。** 你发过去的消息会排队，你也可以撤回一条排队的消息。
- **分享会话。** 在 Team 和 Enterprise 上，把会话可见性设为 Team，审查者就能看到改动是怎么做出来的。云端会话的提交带一个 `Claude-Session` 尾注，链接回会话记录。
- **留意你的额度。** 并行会话并行消耗套餐额度，所以五个会话消耗额度大约是单个的五倍。例行任务有自己的每小时上限，[项目](https://code.claude.com/docs/en/claude-projects)每天最多可启动 200 个新线程。

## 常见问题 {#common-questions}

**谁能用云端会话？** Pro、Max 和 Team 套餐，以及拥有高级席位或 Chat + Claude Code 席位的 Enterprise 用户，需用 claude.ai 账户登录。Console API 密钥或第三方提供商不可用。参见[云端会话文档](https://code.claude.com/docs/en/claude-code-on-the-web)。

**我的数据去哪儿了？** Anthropic 存储会话记录，保留时长取决于你的套餐和模型改进设置。VM 在闲置后被回收，删除会话会移除其数据。参见[数据使用](https://code.claude.com/docs/en/data-usage)和[安全](https://code.claude.com/docs/en/security)。

**Claude 会用我的云端会话数据训练吗？** 云端会话遵循与 Claude Code 其他部分相同的策略。在 Team、Enterprise 和 API 上，除非你的组织选择加入，Anthropic 不会用你的代码或提示词训练模型。在 Free、Pro 和 Max 上，取决于你的[模型改进设置](https://claude.ai/settings/data-privacy-controls)。

**它能处理我的大型仓库吗？** VM 大约有 4 个 vCPU、16 GB 内存和 30 GB 磁盘。把繁重的安装放进[搭建脚本](https://code.claude.com/docs/en/cloud-environments#setup-scripts)，这样它们只跑一次并进入缓存快照。

**GitLab 或 Bitbucket 呢？** `claude --cloud` 可以从任何 git 仓库上传一个包，但会话无法推回那些主机。[GitHub Enterprise Server](https://code.claude.com/docs/en/github-enterprise-server)在 Team 和 Enterprise 上受支持。

**并行分支冲突了怎么办？** 会话彼此不知道对方的存在。合并一个分支，然后[给下一个会话发一条后续指令](https://code.claude.com/docs/en/claude-code-on-the-web#send-follow-ups-from-the-cli)，比如 `claude -p "rebase on main and fix any conflicts" --cloud <session-id>`。

**我会丢掉本地工具吗？** 用户级配置不会跟过去，所以把团队需要的东西移进仓库：把技能和命令提交到 `.claude/` 下，把项目级 MCP 服务器加进 `.mcp.json`，并在 `CLAUDE.md` 里记录测试命令。[云端会话中的设置](https://code.claude.com/docs/en/settings#settings-in-cloud-sessions)列出了每个会话读取什么。

## 五分钟上手 {#start-in-five-minutes}

配置大约需要五分钟。之后，你可以交出一个任务、合上笔记本，回来时得到一个待审查的分支。

1. 打开 claude.ai/code，或者在 Claude Code 里用你的 claude.ai 账户运行 `/login`。
2. 连接 GitHub，并在你的仓库所在位置安装 Claude GitHub App。
3. 选择仓库和 Default 环境。
4. 从待办里给 Claude 一个任务，并附一条能证明它完成的命令。
5. 关掉标签页。稍后用手机查看，然后审查 diff 并在 claude.ai/code 创建拉取请求。
