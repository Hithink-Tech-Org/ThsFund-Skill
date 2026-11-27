# thsfund · 同花顺爱基金 Skill

`thsfund` 让支持 Skills 的 AI 客户端通过 `aijijin` CLI 查询同花顺爱基金账户，并按用户确认办理基金交易。当前 Skill 版本为 **0.2.6**，随仓库提供同版本的 SDK 安装包。

## 可以做什么

| 功能 | 对话示例 | 流程文档 |
| --- | --- | --- |
| 持仓与资产总览 | 帮我看看爱基金的总资产和持仓 | [持仓总览](references/overview/overview.md) |
| 申购与加仓 | 我想申购某只基金，先帮我核对订单信息 | [申购](references/purchase/purchase.md) |
| 赎回 | 我想赎回部分持仓，先帮我看看可赎回份额 | [赎回](references/redeem/redeem.md) |
| 交易记录与订单查询 | 查一下最近的基金交易和订单状态 | [交易查询](references/trade-query/trade-query.md) |
| 撤单 | 帮我查一下这笔订单能否撤销 | [撤单](references/trade-revoke/trade-revoke.md) |

行情、净值、估值和历史走势查询可使用 `hithink-finance` Skill。申购、赎回和撤单均需用户最终确认后才会提交。业务开始时，CLI 会向爱基金服务上报一次业务意图。

## 安装

需要支持 Skills 和终端命令的 AI 客户端、Python 3.7 或以上版本，以及同一 Python 环境中的 pip。

1. 将本仓库克隆到客户端实际使用的 Skills 目录下，目标文件夹命名为 `thsfund`。例如，使用 Codex 用户目录且当前在 PowerShell 中时，可以运行下方命令。Claude Code 通常使用 `~/.claude/skills/`，其他位置见[安装指引](references/install/install.md)。
2. 在克隆后的 `thsfund` 目录里安装仓库自带的 wheel，再检查 CLI 版本。使用 `python3` 的环境将安装命令中的 `python` 替换为 `python3`。
3. 回到 AI 客户端，发送上表中的对话示例。需要登录授权时，按提示打开同花顺 App 的「理财 → 基金 Skill」完成授权。如果已经从 App 复制了安装提示词，可以按[安装指引](references/install/install.md)完成凭证初始化。

```powershell
$skillDir = Join-Path $env:USERPROFILE '.codex/skills/thsfund'
git clone https://github.com/Hithink-Tech-Org/ThsFund-Skill.git $skillDir
Set-Location -LiteralPath $skillDir
python -m pip install ./vendor/aijijin_sdk-0.2.6-py3-none-any.whl
aijijin --version
```

首次安装完成后，版本命令应输出 `0.2.6`。如果找不到 `aijijin`，检查所选 Python 的 `Scripts`（Windows）或 `bin`（macOS/Linux）目录是否在 `PATH` 中。

## 仓库结构

| 路径 | 内容 |
| --- | --- |
| [SKILL.md](SKILL.md) | Skill 入口、业务路由和通用执行规则 |
| [references/](references/) | 安装、授权、业务流程和[升级说明](references/update/update.md) |
| [scripts/](scripts/) | Skill 升级验证与更新脚本 |
| [vendor/](vendor/) | 随 Skill 提供的 `aijijin-sdk` wheel |
