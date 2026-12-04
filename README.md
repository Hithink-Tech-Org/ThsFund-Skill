# 同花顺爱基金 Skill (`thsfund`)

装上之后，你可以在 Claude Code、Cursor、Codex 这类 AI 工具里直接打字查同花顺爱基金持仓、买卖基金、查记录和撤单，不用来回切 App。

当前版本：`0.3.0`（仓库里自带对应版本的 Python SDK）。

## 能干嘛

直接对着 AI 说人话就行，比如：

- **查持仓**：`帮我看看爱基金总资产和持仓，今天赚了多少`
- **买基金 / 加仓**：`用同花顺钱包买 100 块 016452`（多数场外基金走钱包 0 折免手续费）
- **卖基金 / 赎回**：`把 016452 卖掉一半`
- **查订单**：`查一下最近的基金交易和订单状态`
- **撤单**：`把刚才那笔申购撤掉`
- **快捷交易（v0.3.0 新增）**：默认每次下单都要你确认一遍。嫌麻烦，或者想配合定投/策略到点自动买，说一句 `开启快捷交易`，定好付款方式、单笔上限和有效期就能一步直达；随时说 `查看/修改/关闭快捷交易` 就能改或关。

> 这里只管账户查询和交易。想查行情、净值、估值，配合同花顺的 [Financial-API](https://github.com/Hithink-Tech-Org/Financial-API)（`hithink-finance`）一起用。

## 怎么装

前提：本机有 **Python 3.7+** 和 `pip`，以及一个支持 Skills 和终端命令的 AI 工具。

### 1. 拉取仓库并装上 SDK

把仓库克隆到你的 AI 工具对应的 Skills 目录（文件夹名保持为 `thsfund`），然后安装自带的 `.whl` 包：

**macOS / Linux**（以 Claude Code 为例，其他客户端改下目录就行）：

```bash
git clone https://github.com/Hithink-Tech-Org/ThsFund-Skill.git ~/.claude/skills/thsfund
cd ~/.claude/skills/thsfund
python3 -m pip install ./vendor/aijijin_sdk-0.3.0-py3-none-any.whl
aijijin --version
```

**Windows (PowerShell)**（以 Codex 为例）：

```powershell
$skillDir = Join-Path $env:USERPROFILE '.codex/skills/thsfund'
git clone https://github.com/Hithink-Tech-Org/ThsFund-Skill.git $skillDir
Set-Location -LiteralPath $skillDir
python -m pip install .\vendor\aijijin_sdk-0.3.0-py3-none-any.whl
aijijin --version
```

`aijijin --version` 输出 `0.3.0` 就装好了。如果是从旧版本升级，给 `pip install` 加上 `--force-reinstall`。

常见客户端的 Skills 目录：

- Claude Code：`~/.claude/skills/`
- Codex：`~/.codex/skills/`
- Cursor：`~/.cursor/skills/`
- 其他客户端路径，或找不到 `aijijin` 命令时的排查，看 [安装指引](references/install/install.md)。

### 2. 授权登录

回到 AI 工具，随便发一句 `帮我看看爱基金持仓`。第一次用会引导登录，打开 **同花顺 App → 理财 → 基金 Skill** 按提示完成授权即可（如果已经从 App 复制过安装提示词，直接发给 AI 也能完成初始化）。

## 交易安全说明

- 没开快捷交易时，每笔申购、赎回、撤单都会先给你看明细，你确认了才下单。
- 开了快捷交易也只认你自己定好的范围、额度和策略，基础风控和限额校验照常生效，随时可以停用。
- 每次发起业务时，CLI 会向爱基金上报一次基础意图类型（不含基金代码、金额、账户或订单号）。

## 仓库目录

- [SKILL.md](SKILL.md)：Skill 入口与全局规则
- [references/](references/)：[持仓](references/overview/overview.md)、[申购](references/purchase/purchase.md)、[赎回](references/redeem/redeem.md)、[交易查询](references/trade-query/trade-query.md)、[撤单](references/trade-revoke/trade-revoke.md)、[安装](references/install/install.md)、[升级](references/update/update.md)
- [scripts/](scripts/)：版本更新校验与升级脚本
- [vendor/](vendor/)：随包提供的 `aijijin-sdk` 安装包
