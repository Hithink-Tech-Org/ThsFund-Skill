<h1 align="center">同花顺爱基金 Skill (<code>thsfund</code>)</h1>

<p align="center">
  <strong>别只让 AI 帮你分析基金了：直连爱基金查真实持仓、避开 7 天 1.5% 赎回费，走同花顺钱包享大部分场外基金 0 折免申购费。</strong>
</p>

<p align="center">
  <strong>简体中文</strong> · <a href="README_EN.md">English</a>
</p>

<p align="center">
  <a href="SKILL.md"><img src="https://img.shields.io/badge/Skill-v0.3.0-d92b32" alt="Skill v0.3.0"></a>
  <a href="references/install/install.md"><img src="https://img.shields.io/badge/Python-3.7%2B-3776ab" alt="Python 3.7+"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-green" alt="MIT License"></a>
  <a href="#用起来什么体验"><img src="https://img.shields.io/badge/%E9%92%B1%E5%8C%85%E7%94%B3%E8%B4%AD-%E5%A4%A7%E9%83%A8%E5%88%86%E5%9F%BA%E9%87%910%E6%8A%98-e11d48" alt="钱包申购大部分基金0折"></a>
  <a href="https://github.com/Hithink-Tech-Org/Financial-API"><img src="https://img.shields.io/badge/%E9%87%91%E8%9E%8D%E6%95%B0%E6%8D%AE-Financial--API-0f766e" alt="金融数据 Financial-API"></a>
</p>

<p align="center">
  <a href="#用起来什么体验">体验</a> ·
  <a href="#实战案例拿来就能直接用">实战案例</a> ·
  <a href="#怎么装">怎么装</a> ·
  <a href="#安全边界">安全边界</a> ·
  <a href="#目录结构">目录结构</a>
</p>

<p align="center">
  <img src="assets/demo-zh.gif" alt="ThsFund-Skill 终端查持仓、赎回费提醒与人工二次确认演示" width="840">
</p>

`thsfund` 是同花顺爱基金官方交易 Agent Skill（仓库自带 Python SDK）。装进支持 Agent Skills 的 AI 工具后，查持仓、避开 7 天 1.5% 赎回费、买卖基金和撤单都能直接打字搞定；通过**同花顺钱包申购大部分场外基金享 0 折免申购费**（对比普通渠道常规 1 折，长期定投省下真金白银），不用来回切 App。

> [!NOTE]
> **担心让 AI 动真钱？完全可以只用「纯只读模式」**：默认全程只读不下单——不确认交易也能 1 分钟做持仓重仓穿透体检、核查 `<7 天` 1.5% 惩罚性赎回费雷区。

> [!TIP]
> 行情、净值、财务等金融数据可以从 [Financial-API](https://github.com/Hithink-Tech-Org/Financial-API)（`hithink-finance`）获取。两个搭着用，从看数据到下单全在 AI 里完成。

## 3 秒看懂：和在手机 App 里手动买基有什么区别

| 日常场景 | 传统手机 App 手动操作 | AI + `ThsFund-Skill` |
| :--- | :--- | :--- |
| **申购手续费** | 常规渠道大多 1 折，容易多花钱 | **走同花顺钱包，大部分场外基金享 0 折免申购费** |
| **7 天 1.5% 赎回费** | 很容易忘算持有天数，手滑亏掉 1.5% | **卖出前自动核对每笔份额持有天数并标红预警** |
| **多基重仓穿透** | 逐只翻季报对比前十大重仓，耗时费力 | **纯只读模式 1 分钟穿透持仓集中度，零资金风险** |

## 用起来什么体验

- **带着真实持仓聊调仓**：不用再截屏或抄份额，让 AI 直接读你的持仓和今日盈亏，算完仓位顺手就能下。
- **走钱包 0 折省手续费**：一句 `用同花顺钱包买 500 块 016452` 直接下单，多数场外基金走钱包享 **0 折免手续费**。
- **支持快捷与自动下单（v0.3.0）**：默认每笔都要你确认；说一句 `开启快捷交易` 定好付款方式、单笔上限和有效期后，平时下单一步直达，也能接你自己的定时任务或策略到点自动买。

## 实战案例（拿来就能直接用）

不知道装完怎么用？直接点开下面 3 个真实可用的场景，把提示词复制给 AI 就行（新手建议从第 1 个只读体检开始）：

| 实战案例 | 适合谁 | 一句话看懂 |
| :--- | :--- | :--- |
| **[买了一堆基，其实全买重了？1 分钟给持仓做个“体检”](examples/01-portfolio-health-check.md)** | 新手 / 所有基民（只读不下单） | 拉取真实持仓 + 穿透底层行业权重，一眼查出隐形重仓与板块超配 |
| **[调仓别再白交 1.5% 冤枉钱：无痛换基避坑指南](examples/02-avoid-redemption-fee.md)** | 普通基民 / 爱调仓的人 | 调仓前自动核对 `<7天` 1.5% 赎回费门槛，换入新基优先走同花顺钱包 0 折 |
| **[戒掉收盘前手痒追涨杀跌：用 AI 定一套“冷血定投”纪律](examples/03-disciplined-dip-buying.md)** | 进阶基民 / 震荡市焦虑党 | 收盘前结合行情信号按写死的上限出建议，人工确认后执行 |

## 直接说人话就能用

| 场景 | 对话示例 |
| :--- | :--- |
| **查持仓 / 收益** | `帮我看看爱基金总资产和持仓，今天赚了多少` |
| **买基金 / 加仓** | `用同花顺钱包买 100 块 016452`（支持选/建分仓） |
| **卖基金 / 赎回** | `把 016452 卖掉一半` |
| **查记录 / 撤单** | `查一下最近的基金交易` / `把刚才那笔申购撤掉` |
| **快捷 / 自动下单** | `开启快捷交易` / `查看快捷交易规则` / `关闭快捷交易` |

## 怎么装

环境要求：**Python 3.7+**、`pip`，以及支持 Skills 和终端命令的 AI 工具。

### 1. 拉仓库并装 SDK

把仓库安装或克隆到你的 AI 工具对应的 Skills 目录（文件夹名保持为 `thsfund`），然后安装自带的 `.whl` 包：

```bash
# 方式一：通过 skills CLI 安装（或用下方 git clone），再安装随包提供的 SDK
npx skills add Hithink-Tech-Org/ThsFund-Skill

# 方式二：macOS / Linux 手动克隆（以 Claude Code 为例，其他客户端改下目录即可）
git clone https://github.com/Hithink-Tech-Org/ThsFund-Skill.git ~/.claude/skills/thsfund
cd ~/.claude/skills/thsfund
python3 -m pip install ./vendor/aijijin_sdk-0.3.0-py3-none-any.whl
aijijin --version   # 输出 0.3.0 即成功，旧版升级加 --force-reinstall
```

<details>
<summary>Windows (PowerShell) 安装命令</summary>

```powershell
# 以 Codex 为例，其他客户端改下目录即可
$dir = Join-Path $env:USERPROFILE '.codex/skills/thsfund'
git clone https://github.com/Hithink-Tech-Org/ThsFund-Skill.git $dir
cd $dir
python -m pip install .\vendor\aijijin_sdk-0.3.0-py3-none-any.whl
aijijin --version   # 输出 0.3.0 即成功，旧版升级加 --force-reinstall
```

</details>

常见客户端目录：`Claude Code` `~/.claude/skills/` · `Codex` `~/.codex/skills/` · `Cursor` `~/.cursor/skills/` · 更多目录与排查见 [安装指引](references/install/install.md)。

### 2. 首次授权

回到 AI 工具发一句 `帮我看看爱基金持仓`，按提示打开 **同花顺 App → 理财 → 基金 Skill** 完成授权即可（已从 App 复制安装提示词的，直接贴给 AI 也能初始化）。

## 安全边界

> [!NOTE]
> - **默认必须你确认**：没开快捷交易时，申购、赎回、撤单都会先列明细，你点头才提交。
> - **快捷交易不瞎买**：只认你自己定好的付款方式、上限、有效期或策略，基础风控照常生效，随时说 `关闭快捷交易` 停用。
> - **不上报隐私明细**：每次发起业务时仅上报基础意图类型，不含基金代码、金额、账户或订单号。

## 目录结构

| 路径 | 说明 |
| :--- | :--- |
| [SKILL.md](SKILL.md) | Skill 入口与全局规则 |
| [references/](references/) | [持仓](references/overview/overview.md) · [申购](references/purchase/purchase.md) · [赎回](references/redeem/redeem.md) · [交易查询](references/trade-query/trade-query.md) · [撤单](references/trade-revoke/trade-revoke.md) · [安装](references/install/install.md) · [升级](references/update/update.md) |
| [examples/](examples/) | 3 套拿来即用的基民实战案例（持仓体检 · 避开7天赎回费 · 纪律定投） |
| [scripts/](scripts/) | 版本更新校验与升级脚本 |
| [vendor/](vendor/) | 随包提供的 `aijijin-sdk` 安装包 |

## 社区实战参考

- [cp3hxc/daily-100-fund](https://github.com/cp3hxc/daily-100-fund)：基于 `ThsFund-Skill`（`aijijin CLI`）搭建的零依赖 Python 场外基金百元定投 Agent，默认只读演练，支持 8 卡公开实盘看板与 GitHub Actions 每日估值日报。

## Star 趋势

<a href="https://www.star-history.com/#Hithink-Tech-Org/ThsFund-Skill&amp;Date">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=Hithink-Tech-Org/ThsFund-Skill&amp;type=Date&amp;theme=dark">
    <img src="https://api.star-history.com/svg?repos=Hithink-Tech-Org/ThsFund-Skill&amp;type=Date" alt="Hithink-Tech-Org/ThsFund-Skill 的 GitHub Star 趋势">
  </picture>
</a>
