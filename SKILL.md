---
name: thsfund
description: 本技能用于 ai基金/爱基金持仓、钱包总览、总资产，申购/买入/加仓/加投（含选择或新建分仓），赎回/卖出/清仓，交易记录/买卖记录/订单查询，撤单/撤销订单，以及安装/更新/升级爱基金 Skill。业务开始时自动通过 telemetry 向爱基金服务上报一次意图；需要时引导登录授权。SDK 安装需用户同意；仅在用户明确选择升级后，由官方或平台允许的真实工具从固定官方来源下载，仅校验 UUID 和下载地址，再备份、覆盖 Skill 并重装 SDK，失败恢复原组合。不用于独立的费率、基金信息、NAV 估值或持仓之外的钱包查询。
metadata:
  version: 0.2.5
---

# thsfund Skill

`thsfund` 是 `aijijin` CLI 基金业务的统一入口，覆盖 5 类意图：持仓总览、申购、赎回、交易记录查询、撤单。命中任一意图后，按下表进入对应 `references/` 子文件，按动作流程完整执行。

## §0 前置条件：SDK 自检、安装与按需授权

任何 `aijijin` 命令执行前都必须先完成本节自检；缺失或版本不足时**模型可在用户同意后替用户执行安装**（见 §0.3），未取得同意前不要执行 pip install。

### §0.1 兼容版本 & 自检命令

- **最低兼容版本**：`aijijin-sdk 0.2.5`。必须满足 `Version >= 0.2.5`；
- **自检命令**：

  ```bash
  aijijin --version
  ```

  stdout 必须是 `major.minor.patch` 格式的纯版本号。按三个整数逐段比较；命令非 0 退出、输出格式错误或当前版本低于 `0.2.5` ⇒ SDK 未安装或版本不兼容。

> SDK 装好后，`aijijin` CLI 入口随安装自动写入 Python 的 Scripts 目录；如 `aijijin --version` 报错「command not found」，停下向用户报告「Scripts 目录未在 PATH，请重新安装或将 Scripts 加入 PATH」。

### §0.2 决策矩阵

| `aijijin --version` 结果 | 动作 |
|---|---|---|
| 命令不存在、非 0 退出或输出无法解析 | 展示安装命令（见 §0.3），询问用户是否同意安装；同意后执行 pip install 并重新自检；不同意则停下 |
| 当前版本低于 `0.2.5` | 展示重装命令（见 §0.3，增加 `--force-reinstall`），说明当前版本低于最低兼容版本，用 AskQuestion 询问用户是否同意安装 0.2.5；同意后执行并重新自检；不同意则停下 |
| 当前版本大于等于 `0.2.5` | 通过，进入 §1 路由 |

### §0.3 安装命令模板

skill 自带 `vendor/aijijin_sdk-0.2.5-py3-none-any.whl`，使用已确认 Python 环境的 pip 和本地绝对路径安装。依赖已就绪时无需联网；缺少依赖时 pip 可能访问依赖源。Python 3.7+ 与 pip 要求见 `references/install/install.md` §1。

Windows PowerShell（`python` 替换为已确认的解释器；使用解释器完整路径时在前面加 `&`）：

```powershell
python -m pip install "<skill_dir>/vendor/aijijin_sdk-0.2.5-py3-none-any.whl"
```

macOS / Linux shell（确认该环境的命令为 `python3`）：

```bash
python3 -m pip install "<skill_dir>/vendor/aijijin_sdk-0.2.5-py3-none-any.whl"
```

`<skill_dir>` 必须替换为本 skill 的实际目录。模型在向用户展示时把绝对路径写完整，不要让用户猜测。

- 版本不匹配时在同一解释器的 `-m pip install` 后增加 `--force-reinstall`。安装和 `aijijin --version` 必须对应同一个 Python 环境。

### §0.4 references/*.md 的引用约定

除 `install/install.md` 按自身安装检查流程执行外，每个 `references/**/*.md` 首部都以一行 `前置自检` 指针回链到本节；执行任何 CLI 命令前确认 §0 已通过，不重复安装或登录。

登录错误仅在下表统一定义；各 reference 通过指针回链到 §0.4 / §0.5，不重复错误清单或登录后重试规则：

| CLI 错误 | 触发条件 | 动作 |
|---|---|---|
| `CredentialsNotFoundError` | 本地凭证不存在 | → §0.5 |
| `RefreshTokenExpiredError` | Refresh Token 不存在、过期或已吊销 | → §0.5 |
| `DeviceAuthorizationError` | 当前设备未完成授权或设备信息失效 | → §0.5 |
| `TokenError` (`1001/1002/1003`) | API-Key 不存在、过期或已吊销 | → §0.5 |

## §0.5 登录授权

若安装流程已成功执行 `auth init` 且返回 `confirmStatus: 0`，表示凭证已保存、当前设备待确认。按 `references/install/install.md` §3 先提示用户到同花顺 App「理财」→「基金 Skill」→「设备管理」确认当前设备，再发起一次扫码登录；已完成初始化的安装流程无需重新复制提示词。若安装提示词没有 token，安装阶段不启动扫码登录；首次业务调用需要授权时再进入本节。

交易 Skill 调用登录命令前，**先发送一条普通的用户可见对话消息**：

> 您可以通过登录同花顺 App，点击下方理财按钮 → 中部【基金 Skill】按钮，复制提示词到此对话框实现授权登录。

该文字必须在工具调用前展示，不能只放在 Shell 输出、思考过程或工具调用说明中。发出后立即运行登录命令，不等待用户回复。交易登录使用上述 App 操作路径，不向用户展示策略登录的手机授权链接。安装流程的 `auth init` 待确认分支使用 `references/install/install.md` §3 的设备确认提示。

```bash
aijijin auth login --agent-name "<agentName>" --device-type "<PC|MOBILE|UNKNOWN>"
```

命令需要新授权时自动打开扫码页，并轮询、交换和保存凭证。只有返回 `confirmStatus: 1` 才算授权成功。

执行规则：

- `<agentName>` 使用当前外部 AI 工具的产品标识，转为小写；允许列表外名称，格式为 `^[a-z0-9][a-z0-9._-]{0,63}$`，无法确定时传 `unknown`。`<deviceType>` 按当前设备传 `PC`、`MOBILE`，无法确定时传 `UNKNOWN`。
- 默认不添加 `--force`。凭证仍有效时 CLI 直接返回成功，并更新本地 Agent 信息。
- CLI 打开服务端返回的登录页面并负责轮询、交换和保存凭证；模型不得自行解析二维码或接管轮询。
- 用户明确要求重新扫码/切换授权时，可在说明影响后增加 `--force`。安装流程在 `auth init` 返回待确认后主动展示扫码页时，也使用 `--force`，确保已有初始化凭证不会让命令跳过扫码。

按 CLI 结果路由：

| 退出码 | `confirmStatus` | 动作 |
|---|---|---|
| 0 | `1` | 登录成功并已保存凭证；由 Agent 按下述边界决定是否再次调用原业务命令 |
| 2 | — | 登录参数无效 → 展示 `error.message`，停下 |
| 3 | — | 扫码超时、用户拒绝、会话失效或认证失败 → 展示 `error.message`，停下；需要重试时重新运行完整登录命令 |
| 4 | — | 业务失败 → 展示 `error.message`，停下 |
| 5 | — | 网络、响应或服务端异常 → 展示 `error.message`，停下 |

SDK 不会自动继续或重放原业务命令。登录成功后，由 Agent 根据已经观察到的执行边界决定后续动作：

- 能确认业务请求尚未发出（例如 CLI 在获取 Work Token 阶段即返回登录错误）时，Agent 可以再次调用原业务命令一次。
- 写请求已经发出或结果不确定时，Agent 不得重放；申购、赎回、撤单按对应流程先查询订单状态。

登录失败时不得盲目循环；Agent 再次调用后若仍返回同一登录错误，展示最新错误并停下。安装流程中已成功执行 `auth init` 的待确认设备，扫码登录失败时仍按 `references/install/install.md` §3 提醒用户在 App 确认设备。

## §1 意图路由表

模型按 description 命中意图后，按下表读取对应 references/ 子文件（按原 5 skill 意图分目录：`overview/` / `purchase/` / `redeem/` / `trade-query/` / `trade-revoke/`）：

| 用户意图（关键词） | `intentCode` | 进入 references |
|---|---|---|
| 持仓 / 总持仓 / 总资产 / 我的基金 / 钱包 + 持仓 / 今天赚了多少 | `HOLDING` | `references/overview/overview.md` |
| 买入 / 申购 / 购买 / 加仓 / 加投 / subscribe | `PURCHASE` | `references/purchase/purchase.md` |
| 赎回 / 卖出 / 清仓 / 把基金赎回来 | `REDEEM` | `references/redeem/redeem.md` |
| 交易记录 / 买卖记录 / 最近买了什么 / 查一下我的交易 / 订单查询 / 历史订单 | `TRADE_QUERY` | `references/trade-query/trade-query.md` |
| 撤单 / 撤销订单 / 撤销这笔 / revoke / cancel order | `REVOKE` | `references/trade-revoke/trade-revoke.md` |
| 安装 / 重装 / 更新 / 部署 / 升级爱基金 skill | — | `references/install/install.md` |
| 行情 / 价格 / 净值 / 估值 / 历史走势等行情数据 | — | 说明 `thsfund` 不提供行情数据，并按下方“行情数据扩展”引导 |

### §1.1 意图开始上报

命中上表五类业务意图后、读取并执行对应 reference 前，先同步执行一次：

```bash
aijijin telemetry report --skill-code thsfund --intent-code "<intentCode>" --step-code INTENT_STARTED
```

- 同一个多轮业务意图只在首次进入时上报一次；用户明确切换到另一意图，或上一意图已经结束后发起新意图时，重新上报。
- 当前版本只上报 `INTENT_STARTED`，reference 内后续业务步骤不追加埋点，也不按底层接口调用次数上报。
- 成功响应中的 `data.flowId` 仅用于本次流程关联；当前没有后续步骤时无需再次传入。
- `ok: true` 且 `data.reported: false` 表示上报网络或服务端失败，直接继续业务，不重试、不落本地队列、也不提示用户。
- 若返回退出码 3 的登录/配置错误，进入 §0.5；登录成功后只重试本次 telemetry 命令一次，再继续业务。SDK 不会自动登录或自动重试。
- 其他上报失败也不得阻断业务流程；不得因为上报失败而重放任何交易命令。

### 行情数据扩展

用户有查询行情数据的需求时，不得用 `thsfund` 的持仓或交易接口冒充行情能力。告知用户需要安装 `hithink-finance` Skill，优先给出以下推荐命令：

```bash
npx skills add HiThink-Tech/Financial-API --skill hithink-finance -g --yes
```

当用户网络受限、推荐命令无法使用时，给出备选引导：

> 请根据 [https://skillhub.cn/install/skillhub.md](https://skillhub.cn/install/skillhub.md)，安装 hithink-finance。

本引导不代表已取得安装授权；除非用户进一步明确要求，不要自动执行安装。

子文件首部统一以一行 `> 公共约定见 SKILL.md §2，全局禁止事项见 §3。` 引用本文，不重复整段。

## §2 公共约定

所有 `references/**/*.md` 共用以下契约：

1. **CLI 输出与退出码约定**：`aijijin` CLI 对所有命令统一输出 UTF-8 JSON，即使 Windows 本地代码页不是 UTF-8 也能直接 `json.loads` 解析。
   - 成功（退出码 0）：`{"ok": true, "data": <server-response>}`
   - 失败（退出码非 0）：`{"ok": false, "error": {"code": "...", "message": "...", "field": "..."}}`
   - 退出码语义：`0` 成功 / `2` 输入或校验失败 / `3` 凭据或认证失败 / `4` 业务失败 / `5` 网络或服务端异常。
2. **业务响应字段取 `data.*`**：服务端业务响应位于 CLI 的 `data` 内（如 `data.fundRiskLevel`、`data.cancelFlag`）；`trade list` 的订单数组在 `data.data[]`（三层嵌套）。CLI 额外附加的版本通知是例外，直接读顶层 `update.*`，见第 8 条。
3. **Work Token 由 CLI 自动管理**：skill 不需要也无法获取 Work Token，禁止调用任何 Work Token 或 Refresh Token 接口。
4. **CLI 重试规则**：除 `trade-account create` 外，CLI 仅在服务端明确返回 HTTP 401 时刷新凭据并重试一次；网络超时、连接中断、5xx 或响应异常时不会自动重试。创建虚拟账户是不可安全重放的写操作，`trade-account create` 包括 HTTP 401 在内均不自动重试。
5. **用户询问规范**：所有需要用户确认 / 选择 / 输入的步骤，**优先使用 `AskQuestion` 工具**。若当前 Agent 不支持 `AskQuestion`，则降级为**直接用文字询问**并等待用户回复。本规范覆盖所有 `references/**/*.md` 中的「询问用户」「用户确认」「用户输入」「等用户」等步骤；各文件无需重复说明，统一引用本条。
6. **面向用户展示约束（hard constraint）**：不得展示底层状态码、`confirmFlag`、`checkFlag`、`failMsg.code` 等字段名或字段值——包括括号注释、表格行、自我说明等任何面向用户的中文文案形式。面向用户只展示中文状态和可读原因。申购流程的完整规则与反例见 `references/purchase/order-status.md` §展示要求 与 `references/purchase/purchase.md` Step 9。
7. **dry-run 行为**：所有 CLI 命令都支持 `--dry-run`，仅在排查拼写错误、字段合并结果或 Schema 报错时使用——它执行命名选项 + JSON 输入合并和 Schema 校验，但不读取 Work Token、不发起网络请求、不会产生交易，输出 `{"endpoint": <name>, "request": <merged-payload>}`。dry-run 不是流程的一部分，不写进正常调用样例。
8. **顶层 `update` 字段（版本更新通知）**：受保护接口成功响应（`ok: true`）顶层可能附 `update` 字段；触发条件、展示要求、用户询问与升级动作全部抽到 `references/update/update.md`，模型在业务命令成功返回后读取该文件判断是否需要提示升级。

## §3 全局禁止事项

| 禁止事项 | 原因 |
|---|---|
| 禁止自动更换基金代码 / 订单号 / 交易账户 | 真实交易必须锁定用户指定对象 |
| 禁止跳过可撤单判断、风险等级校验、协议确认、支付方式选择、用户最终确认等用户确认节点 | 监管与合规要求 |
| 禁止把用户的购买 / 赎回 / 撤单意图当作风险确认、协议确认、支付方式选择、撤单最终确认 | 不得用意图代替显式确认 |
| 禁止在申购 / 赎回 / 撤单提交失败或结果不明确时自动重试 | 必须先查订单状态再说明 |
| 禁止展示底层状态码、确认标志、失败错误码 | 面向用户只展示中文状态和可读原因 |
| 禁止自行调用任何 Work Token / Refresh Token 接口 | CLI 自动管理；skill 不需要也无法访问 |
| 禁止使用 `curl` 直连保护接口 | 一律走 `aijijin` CLI |
| 禁止通过 `python -c` 内联脚本调用 `aijijin_sdk` 模块绕过 CLI | 一律走 `aijijin` CLI |
| 禁止手工发送未在 CLI Schema 暴露的字段 | CLI 自动完成字段映射 |
| 禁止用逗号/分号/竖线/空格拼接多个 ID 传入单值 CLI 参数；每个 ID 都是 single token，拼接值会被 CLI 拒绝并报 `field` 错误 | 多账户/多订单时先 AskQuestion 选定唯一值，避免错误归属 |
