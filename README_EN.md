<h1 align="center">Tonghuashun iFund Agent Skill (<code>thsfund</code>)</h1>

<p align="center">
  <strong>Stop just analyzing funds with AI — query live portfolios, avoid 7-day 1.5% redemption fees, and buy most China OTC mutual funds with 0% subscription fee via Tonghuashun Wallet.</strong>
</p>

<p align="center">
  <a href="README.md">简体中文</a> · <strong>English</strong>
</p>

<p align="center">
  <a href="SKILL.md"><img src="https://img.shields.io/badge/Skill-v0.3.0-d92b32" alt="Skill v0.3.0"></a>
  <a href="references/install/install.md"><img src="https://img.shields.io/badge/Python-3.7%2B-3776ab" alt="Python 3.7+"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-green" alt="MIT License"></a>
  <a href="#key-capabilities"><img src="https://img.shields.io/badge/Subscription%20Fee-0%25%20via%20Wallet-e11d48" alt="0% Subscription Fee via Wallet"></a>
  <a href="https://github.com/Hithink-Tech-Org/Financial-API"><img src="https://img.shields.io/badge/Market%20Data-Financial--API-0f766e" alt="Financial-API"></a>
</p>

<p align="center">
  <img src="assets/demo-en.gif" alt="ThsFund-Skill terminal demo: holdings, 7-day fee check, and 2-step human confirmation" width="840">
</p>

`thsfund` is the **official Tonghuashun iFund (同花顺爱基金) trading Agent Skill** with a bundled Python CLI (`aijijin-sdk`). Install it into Claude Code, Cursor, Codex, OpenClaw, or any Agent Skills–compatible client to inspect live holdings, avoid punitive `<7d` 1.5% redemption fees, and submit/cancel real OTC mutual fund orders with **0% subscription fee on most supported China OTC mutual funds via Tonghuashun Wallet** under explicit safety guardrails.

> [!NOTE]
> **Read-Only First (Zero Risk to Try)**: No order is ever placed without explicit human confirmation. You can use `thsfund` strictly in read-only mode to run [portfolio overlap audits](examples/01-portfolio-health-check.md) and check `<7d` 1.5% redemption-fee windows.

> [!TIP]
> Pair with [Hithink-Tech-Org/Financial-API](https://github.com/Hithink-Tech-Org/Financial-API) (`hithink-finance`) for live A-share/fund market data, NAVs, and financials — research and execute in one workflow.

## Why Use It (3-Second Comparison)

| Daily Workflow | Manual Mobile App Flow | AI + `ThsFund-Skill` |
| :--- | :--- | :--- |
| **Subscription Fee** | Typically 10% of standard fee (0.1x) | **0% subscription fee on most OTC funds via Tonghuashun Wallet** |
| **<7-Day 1.5% Penalty** | Easy to miscount holding days and lose 1.5% | **Automatically checks holding days before redemption and flags fees** |
| **Portfolio Overlap** | Manually cross-check quarterly reports | **1-minute read-only holdings overlap check with zero trading risk** |

## Key Capabilities

- **Live Portfolio & Wallet Overview**: Query real-time holdings, total assets, daily P&L, and wallet balance directly inside your coding agent.
- **0-Fee Wallet Subscriptions & Sub-Accounts**: Buy China OTC mutual funds via Tonghuashun Wallet (0-discount subscription fee on most supported funds) with sub-portfolio selection.
- **Holding-Day Fee Guardrails**: Inspect holding days before redeeming to avoid accidental `<7d` 1.5% short-term redemption penalties.
- **Strict Execution Safety**:
  - **2-Step Human Confirmation by Default**: Every buy, redeem, and cancel prints full order details and waits for explicit human approval.
  - **One-Shot Submits & Ground-Truth Reconciliation**: Never auto-retries on timeout, connection drop, or 5xx; forces a read-only `aijijin trade detail` status check before reporting final order/cancel state.
  - **Optional Express Profile (`v0.3.0`)**: Opt-in local rules with configurable per-trade amount cap, max risk tier, and expiry — disabled by default and revocable anytime.

## Quick Install

Requirements: **Python 3.7+**, `pip`, and an Agent Skills–compatible AI client.

```bash
# Option 1: Install via skills CLI
npx skills add Hithink-Tech-Org/ThsFund-Skill

# Option 2: Clone manually (example: Claude Code)
git clone https://github.com/Hithink-Tech-Org/ThsFund-Skill.git ~/.claude/skills/thsfund
cd ~/.claude/skills/thsfund
python3 -m pip install ./vendor/aijijin_sdk-0.3.0-py3-none-any.whl
aijijin --version
```

Also available for zero-code one-click install on **WorkBuddy** (search `同花顺` in Skills → `同花顺爱基金交易助手`, free).

## Ready-to-Use Workflows (`examples/`)

- **[1-Minute Portfolio Health Check (Read-Only)](examples/01-portfolio-health-check.md)** — Pull real iFund holdings and detect hidden sector/stock overlap across multiple funds.
- **[Fee-Free Rebalancing Guide](examples/02-avoid-redemption-fee.md)** — Check `<7d` 1.5% redemption penalty lots via live `fee-rule` before redeeming, and route buys through 0-fee Tonghuashun Wallet.
- **[Disciplined Dip-Buying & Take-Profit Workflow](examples/03-disciplined-dip-buying.md)** — Combine `Financial-API` market signals with hard per-trade caps and explicit human confirmation.

## Example Prompts

- *"Show my iFund portfolio, wallet balance, and today's P&L."*
- *"Check which fund lots have been held for more than 7 days to avoid the 1.5% redemption fee."*
- *"Buy 100 RMB of 016452 using Tonghuashun Wallet and show the confirmation card first."*
- *"Check my recent fund orders and cancel the pending subscription."*

## Repository Structure

| Path | Description |
| :--- | :--- |
| [SKILL.md](SKILL.md) | Skill entrypoint, intent router, and global safety rules |
| [references/](references/) | Workflows for holdings, purchase, redeem, trade query, revoke, install, and update |
| [scripts/](scripts/) | Version verification and update scripts |
| [vendor/](vendor/) | Bundled `aijijin-sdk` wheel package |

## Star History

<a href="https://www.star-history.com/#Hithink-Tech-Org/ThsFund-Skill&amp;Date">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=Hithink-Tech-Org/ThsFund-Skill&amp;type=Date&amp;theme=dark">
    <img src="https://api.star-history.com/svg?repos=Hithink-Tech-Org/ThsFund-Skill&amp;type=Date" alt="Star History Chart for Hithink-Tech-Org/ThsFund-Skill">
  </picture>
</a>

## License

MIT — see [LICENSE](LICENSE).
