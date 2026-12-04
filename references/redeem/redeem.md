---
name: redeem
---

# 基金赎回（thsfund / references/redeem/redeem）

> 公共约定见 SKILL.md §2，全局禁止事项见 §3。

> **前置自检**：执行任何 `aijijin` 命令前，先按 SKILL.md §0 完成 SDK 自检。

基金赎回完整流程，包含：**持仓查询 → 账户与赎回方式按默认流程或有效 Profile 确定 → 赎回初始化 → 份额输入/匹配 → 手续费计算 → 预估到账 → 协议记录（钱包）→ 条件式最终确认 → 提交赎回 → 结果查询**。

所有受保护接口均通过 `aijijin` CLI 调用。

---

## 基金锁定约束（强制执行）

**本 Skill 在处理赎回请求时，必须严格遵守以下约束，禁止违反：**

1. **基金代码锁定**：一旦确定用户要赎回的基金代码 `fundCode` 和交易账户 `transactionAccountId`，整个流程中所有 CLI 调用（holding list、fund redeem-render、fund redeem）都必须使用该 `fundCode` 和 `transactionAccountId`。
2. **CLI 自行处理凭据刷新**：CLI 仅会在服务端明确返回 HTTP 401 时自动刷新凭据并重试一次。
3. **网络/5xx/结果不明确时不得自动重试**：网络超时、连接中断、5xx 或提交结果不明确时，不得自动重试赎回；先查询订单状态并向用户说明。
4. **禁止更换基金**：当 API 返回业务错误时（如份额不足、状态不允许等），**禁止** AI 自动更换为持仓中的其他基金代码或账户重试，必须将原始错误信息原样返回给用户。
5. **禁止推测替代方案**：不允许 AI 自行推测持仓中其他可赎回的基金来"曲线救国"，不允许在用户未明确指定的情况下对其他基金进行任何赎回操作。

---

## CLI 命令规范

本 Skill 使用的全部命令均为 `aijijin` CLI 命令。CLI 信封、退出码语义、Work Token 自动管理、保护接口列表见 SKILL.md §2。

读服务端字段时要再往下取一层 `data.<field>`（例如 `data.fundInfo.nav`、`data.stepRates`、`data.shareList`）。

`aijijin fund redeem` 是一次性提交命令：返回 `ok: true` 只表示提交接口成功，不等于赎回订单最终成功。提交后统一进入 Step 9 查询订单状态；提交结果不明确时也必须先查询，由用户决定是否再次提交，**严禁自动重新提交赎回**。

---

### `aijijin holding list`

按份额类别查询基金持仓列表。`fund-holding-list` skill 会在 01–07 之间循环合并查询；提交赎回流程需要锁定具体份额时，可直接调用本命令。如需其他份额类别，将 `01` 替换为 `02`–`07` 之一并独立调用一次。

参数：

| 选项 | 必填 | 类型 | 取值 | 服务端字段 | 说明 |
|---|---|---|---|---|---|
| `--share-category` | 是 | 枚举字符串 | `01` / `02` / `03` / `04` / `05` / `06` / `07` | `shareCategory` | 份额类别（详见 `fund-holding-list` skill） |
| `--json-file` | 否 | 文件路径 | — | — | 基础请求体；与 `--stdin` 互斥；可与 `--json` 和命名选项共存并被覆盖 |
| `--stdin` | 否 | 标志 | — | — | 从 stdin 读取请求体；与 `--json-file` 互斥 |
| `--json` | 否 | 字符串 | — | — | 内联 JSON 字符串；可补充或覆盖基础请求体 |
| `--dry-run` | 否 | 标志 | — | — | 仅校验，不发起网络请求；输出 `{"endpoint": "holding_list", "request": {...}}` |

成功输出：UTF-8 JSON `{"ok": true, "data": <server-response>}`，exit 0。

> 顶层可附 `update` 字段（受保护接口 + 未 dismiss 时由 CLI 透传），详见 SKILL.md §2 第 8 条。

退出码：`0` 成功；`2` 输入校验失败；`3` 凭据/认证失败；`4` 业务失败；`5` 网络/服务器/响应异常。

---

### `aijijin fund redeem-render`

赎回初始化（渲染）：拉取单位净值、最大/最小赎回份额、是否可钱包赎回、阶梯费率档位、钱包账户信息、持有份额列表等元数据，供前端展示与用户确认。

参数：

| 选项 | 必填 | 类型 | 取值 | 服务端字段 | 说明 |
|---|---|---|---|---|---|
| `--fund-code` | 是 | 6 位数字字符串 | — | `fundCode` | 基金代码 |
| `--transaction-account-id` | 是 | 字符串 | — | `transactionAccountId` | 交易账户 ID |
| `--json-file` | 否 | 文件路径 | — | — | 基础请求体；与 `--stdin` 互斥；可与 `--json` 和命名选项共存并被覆盖 |
| `--stdin` | 否 | 标志 | — | — | 从 stdin 读取请求体；与 `--json-file` 互斥 |
| `--json` | 否 | 字符串 | — | — | 内联 JSON 字符串；可补充或覆盖基础请求体 |
| `--dry-run` | 否 | 标志 | — | — | 仅校验，不发起网络请求；输出 `{"endpoint": "redeem_render", "request": {...}}` |

成功输出：UTF-8 JSON `{"ok": true, "data": <server-response>}`，exit 0。

> 顶层可附 `update` 字段（受保护接口 + 未 dismiss 时由 CLI 透传），详见 SKILL.md §2 第 8 条。

退出码：`0` 成功；`2` 输入校验失败；`3` 凭据/认证失败；`4` 业务失败；`5` 网络/服务器/响应异常。

---

### `aijijin fund redeem`

提交基金赎回订单。一次性的提交命令，CLI 不会对超时、连接错误、5xx、响应异常或业务错误进行自动重试；只有 HTTP 401 会自动刷新凭据并重放一次。提交结果不明确时，必须先查询订单状态再说明，不得自动重试赎回。

参数：

| 选项 | 必填 | 类型 | 取值 | 服务端字段 | 说明 |
|---|---|---|---|---|---|
| `--fund-code` | 是 | 6 位数字字符串 | — | `fundCode` | 基金代码 |
| `--redemption-type` | 是 | 枚举 | `0` / `1` | `redemptionType` | `0` = 银行卡，`1` = 钱包 |
| `--share-vol` | 是 | 正十进制字符串（无指数） | — | `shareVol` | 赎回份额 |
| `--transaction-account-id` | 是 | 字符串 | — | `transActionAccountId`（注意：服务端字段名驼峰首字母大写为 `trans**A**ctionAccountId`，CLI 自动映射） | 交易账户 ID |
| `--agreement-record` | 否（CLI Schema） | 非空字符串 | — | `extAttr.AgreementRecord` | **钱包赎回（`--redemption-type 1`）必传**：取自 Step 7 `aijijin fund trade-record`（`sourceType=REDEEM`）成功响应的 `agreementRecordId`，由 CLI 内部包装为 `extAttr: {AgreementRecord: <value>}`，`/ai/redemption/v2/redeem` 以嵌套对象透传。银行卡赎回不传。 |
| `--json-file` | 否 | 文件路径 | — | — | 基础请求体；与 `--stdin` 互斥；可与 `--json` 和命名选项共存并被覆盖 |
| `--stdin` | 否 | 标志 | — | — | 从 stdin 读取请求体；与 `--json-file` 互斥 |
| `--json` | 否 | 字符串 | — | — | 内联 JSON 字符串；可补充或覆盖基础请求体 |
| `--dry-run` | 否 | 标志 | — | — | 仅校验，不发起网络请求；输出 `{"endpoint": "redeem", "request": {...}}` |

**特别注意**：

- `--redemption-type` 是枚举：仅 `0`（银行卡）或 `1`（钱包）；其他值会触发退出码 `2`。
- `--share-vol` 必须是正十进制数字字符串（不得带指数符号如 `1e3`），保留两位以内小数。
- `--transaction-account-id` 在 CLI 命名上是 snake-case，但服务端实际字段名为 `transActionAccountId`（中间大写 A）；CLI 自动完成映射，skill 不得手工拼接 `transActionAccountId`。
- `--transaction-account-id` 与 `--agreement-record` 都是 **single token**，多值选择及禁止拼接规则见 SKILL.md §3。
- **钱包赎回（`--redemption-type 1`）必须先完成 Step 7 协议阅读记录，再以 `--agreement-record` 把 `agreementRecordId` 传给本命令**；漏传则服务端协议留痕校验不通过。

成功输出：`{"ok": true, "data": <server response>}`，exit 0。

> 顶层可附 `update` 字段（受保护接口 + 未 dismiss 时由 CLI 透传），详见 SKILL.md §2 第 8 条。

退出码：`0` 成功；`2` 输入校验失败；`3` 凭据/认证失败；`4` 业务失败；`5` 网络/服务器/响应异常。

---

### 辅助命令（可选）

提交结果不明确时，应使用交易记录查询命令复核订单实际状态：

```bash
aijijin trade list --offset 1 --limit 200 --start-date "$startDate" --end-date "$endDate" --business-code all --product-type all --no-query-processing
aijijin trade detail --order-id "$appSheetSerialNo"
```

---

## Step 1: 持仓查询

### CLI 命令调用

```bash
aijijin holding list --share-category 01
```

### 找到目标基金

- **`combineFlag = 0`**（单账户）：`transAccIdList` 即为唯一交易账户
- **`combineFlag = 1`**（多账户）：`transAccIdList` 包含多个账户ID

从 `fundPositonDetailList` 获取每个账户的：
- `transactionAccountId`：交易账户ID
- `bankName`：银行名称
- `bankAccount`：银行卡号（脱敏）
- `availableVol`：可用份额

---

## Step 2: 账户确认

默认展示账户选项供用户选择。有效 Profile 明确指定了本轮适用账户且该账户仍在当前基金持仓列表中时，可直接使用；否则按默认流程询问：

```
请选择赎回账户：
1. xx银行(尾号1212) — 可用份额 1,221.22 份
2. yy银行(尾号2233) — 可用份额 32.73 份
```

**禁止用序号如"账户1"代替银行名称展示，必须从字段读取后拼接！**

---

## Step 3: 赎回初始化

### CLI 命令调用

```bash
aijijin fund redeem-render \
  --fund-code "$fundCode" \
  --transaction-account-id "$transactionAccountId"
```

**参数说明**：
- `fundCode`：基金代码（对应服务端 `fundCode`）
- `transactionAccountId`：交易账号（CLI 内部映射到服务端 `transactionAccountId`）

### 关键响应字段

| 字段 | 说明 |
|------|------|
| data.fundInfo.nav | 单位净值 |
| data.fundInfo.maxRedemptionVol | 最大赎回份额 |
| data.fundInfo.minRedemptionVol | 最小赎回份额 |
| data.fundInfo.canRedeemToWallet | 是否可钱包赎回（1=可） |
| data.stepRates | 费率档位列表 |
| data.walletInfo | 钱包账户信息 |
| data.shareList | 持有份额列表 |

### 费率档位结构

| 字段 | 说明 |
|------|------|
| lwLimit | 持有天数下限 |
| upLimit | 持有天数上限（null 表示无上限） |
| rate | 费率（百分比） |

---

## Step 4: 赎回方式redemptionType选择

| 赎回方式 | 标识 | 说明 |
|----------|------|------|
| 钱包赎回 | `1` | 仅在 `canRedeemToWallet=1` 且 `walletInfo.usable=1` 时可用；需要完成 Step 7 协议阅读记录，到账时间以接口实际提示为准 |
| 银行卡赎回 | `0` | 到银行卡；无需协议记录 |

**方式门控**：检查本轮可用的赎回方式、到账账户和预估到账时间。默认展示选项并等待用户选择；有效 Profile 指定且仍可用的默认方式优先使用。自动路径中仅有一个可用方式时可直接采用；存在多个方式而 Profile/本轮输入不能唯一确定时，按默认流程展示并询问。不得自动切换到其他方式。

- 即使只剩一种可用方式，默认也须展示并等待用户明确确认；有效 Profile 可覆盖逐笔确认。
- 用户在本轮已明确指定“赎回到钱包/银行卡”时，先核对其选择确实可用并向用户展示；无需重复询问同一选择。仅选定交易账户或泛称“赎回”不代表已选择赎回方式。
- Profile 指定方式不可用、字段缺失或数据冲突时，停在本步说明原因并回到默认流程；不得自动切换到另一方式，不得进入 Step 7 留痕或 Step 8 提交。
- 若本轮方式、账户或份额发生变化，重新核对可用性并展示订单信息；逐笔确认按 SKILL.md §1.2 重新校验。方式选择、协议步骤和订单确认分别检查对应 Profile 授权。
- 有效 Profile 明确指定了本次赎回方式且该方式当前可用时，可跳过方式选择交互；缺失、不可用或与用户本轮明确要求冲突时按默认流程展示并询问，不得自动切换。

---

## Step 5: 份额输入与校验

本轮用户未指定份额时，只有有效 Profile 明确设置了 `redeemShareVol` 且适用范围匹配时才可采用；否则按默认流程询问。Profile 份额也必须执行下列全部校验。

1. **换算份额**：赎回金额 ÷ 净值 = 赎回份额
2. **可用份额检查**：份额 <= 可用份额
3. **最大/最小份额检查**
4. **保留余额检查**：赎回后剩余份额 >= `minAccountBalance`

---

## Step 6: 手续费与预估到账计算

### 有持有时间列表（先进先出）

```
1. 按持有天数倒序排列 shareHoldTimeList
2. 遍历持有时间列表，为每笔份额匹配对应费率
3. 手续费 = Σ(份额 × 费率 × 净值)
```

### 无持有时间列表

直接按 `stepRates` 匹配适用费率。

### 预估到账

```
预估到账 = 赎回金额 - 手续费
```

---

## Step 7: 协议确认与协议阅读记录（仅钱包赎回）

参照申购流程 Step 7（`references/purchase/purchase.md`），本步仅做协议确认与留痕，订单信息留到 Step 8 展示。

**触发条件**：Step 4 选定的 `redemptionType=1`（钱包赎回）。银行卡赎回（`redemptionType=0`）**不进入本步**，直接进入 Step 8。

钱包赎回的协议固定为一份，不调用 `aijijin fund trade-treaty`：

- 协议标题：`基金赎回协议`
- 协议 URL：`https://trade.5ifund.com/fetrade/ifundTradeHelp/protocol/sell.html`

### 展示协议

默认按 `references/purchase/display-templates.md` 第 5 节「协议确认」模板展示。有效 Profile 明确授权跳过本轮协议交互时，可省略展示和等待用户回复；固定协议数据仍必须用于本轮协议阅读记录接口。

```markdown
## 协议确认

请仔细阅读、了解并确认以下协议：

- [基金赎回协议](https://trade.5ifund.com/fetrade/ifundTradeHelp/protocol/sell.html)

您可以点击上述链接查看协议详细内容。

如已阅读并同意继续交易，请回复：`已阅读`
```

### agreements 规则

`agreements` 数组直接使用上述固定协议对象（`title=基金赎回协议`、`agreementUrl=sell.html`），不得替换、合并历史协议或额外补充。固定协议对象格式：

```json
{
  "title": "基金赎回协议",
  "agreementUrl": "https://trade.5ifund.com/fetrade/ifundTradeHelp/protocol/sell.html"
}
```

### 协议阅读记录接口

默认路径中，用户必须明确回复 `已阅读` 才能进入协议阅读记录接口；自动路径仅在 SKILL.md §1.2 的有效 Profile 明确授权跳过本轮协议交互时才可略过等待。

在用户回复 `已阅读` 后，或在自动路径完成 Profile 匹配后，必须把本轮固定协议对象写入临时 JSON 文件（避免命令行转义问题），然后调用：

```bash
aijijin fund trade-record --json-file "$sellTradeRecordFile"
```

`$sellTradeRecordFile` 内容示例：

```json
{
  "agreements": [
    {
      "title": "基金赎回协议",
      "agreementUrl": "https://trade.5ifund.com/fetrade/ifundTradeHelp/protocol/sell.html"
    }
  ],
  "sourceType": "REDEEM"
}
```

成功判定：

- CLI 退出码 0 且响应中顶层 `ok: true` 时，视为记录成功。
- 其他情况视为失败：展示响应中的 `message` 或 `error.msg`，并停止后续流程，不得进入 Step 8 提交。
- 记录成功后必须从本次响应读取非空 `agreementRecordId`，保存为本轮 `agreementRecordId`；缺失时停止流程，不得进入 Step 8 提交。

处理规则：

- 默认路径中用户未明确回复 `已阅读` 前，禁止调用协议阅读记录接口；自动路径仅在有效 Profile 明确授权时可略过该交互。
- 协议阅读记录必须在本轮赎回方式确定后、最终赎回确认与提交之前调用；任何路径都不得跳过记录接口或复用历史记录号。
- 协议阅读记录成功后进入 Step 8；默认取得订单确认，自动路径只有在有效 Profile 明确授权并且订单完全匹配其范围与限制时才可跳过逐笔确认。
- 协议阅读记录失败，展示失败原因并停止后续流程，不得继续提交。

---

## Step 8: 最终赎回确认与提交

### 8.0 订单信息展示与最终确认门控

进入 Step 8 之前必须已满足：

- 钱包赎回：Step 7 协议阅读记录已成功，`agreementRecordId` 已获取。
- 银行卡赎回：无前置协议步骤（直接进入本步）。

所有路径都必须计算并校验以下订单信息。默认路径向用户展示并请求"确认赎回"；匹配的自动交易 Profile 跳过份额再次确认、订单信息展示和钱包赎回协议的客户确认交互。赎回方式及账户仅在 Profile 有对应明确默认值且本轮仍可用时自动采用，否则按默认流程询问。所有份额、可赎性、费用和到账计算仍须完成。

| 字段 | 值 |
|---|---|
| 基金代码 / 名称 | <fundCode> / <fundName> |
| 赎回账户 | <银行名称(尾号XXXX)> |
| 赎回方式 | <钱包赎回 / 银行卡赎回> |
| 赎回份额 | <shareVol> 份 |
| 手续费 | <手续费> 元 |
| 预估到账金额 | <预估到账金额> 元（最终实际到账以基金公司确认为准） |
| 预估到账时间 | <预估到账时间> |

**默认路径要求**：

- 默认路径必须先向用户完整展示本表全部字段，再请求"确认赎回"。Profile 自动路径仍须完成所有字段计算和校验，但略过逐笔展示确认。
- 如果用户对其中任何字段提出异议（金额不对、份额错误、账户不对等），必须先回到对应步骤修正，再重新校验 Profile；不匹配时恢复默认展示与确认流程。
- 不得把"我要赎回"、"帮我赎回"等单笔赎回意图当作本表所有字段的确认；仅有效 Profile 可授权跳过逐笔确认。
- 不得把 Step 7 的"已阅读"当作本表订单信息的最终确认；自动交易授权分别覆盖本轮协议交互和订单信息逐笔展示。

未取得订单信息表明确确认且不满足 SKILL.md §1.2 自动路径条件时，禁止调用 `aijijin fund redeem`。

不得把以下任一项当作 Step 8 的最终确认：

- Step 7 的"已阅读"（仅针对协议留痕，不替代订单要素确认；订单确认仍需单独匹配 Profile 授权才可跳过）；
- Step 1～6 任一步的金额、份额、账户、方式选择；
- 用户此前的赎回意图表达。

### 8.1 CLI 命令调用

```bash
aijijin fund redeem \
  --fund-code "$fundCode" \
  --redemption-type "$redemptionType" \
  --share-vol "$shareVol" \
  --transaction-account-id "$transactionAccountId"
  ${agreementRecordId:+--agreement-record "$agreementRecordId"}
```

**提交语义**：`redeem` 是一次性提交命令。CLI 不会对网络超时、连接错误、5xx、响应格式异常或业务错误进行自动重试；当服务端明确返回 HTTP 401 时，CLI 会自动刷新凭据并重试一次。提交结果不明确（超时、连接中断、5xx、响应异常）时，必须先通过 `aijijin trade list` / `aijijin trade detail` 查询订单实际状态，并明确告知用户，由用户决定是否再次提交，**严禁自动重新提交赎回**。

如果本笔使用了有效自动交易 Profile，且赎回命令成功返回本轮 `appSheetSerialNo`，在 Step 9 查询订单前按 SKILL.md §1.3 上报一次 `AUTO_TRADE_ORDER_SUBMITTED`，传本轮 `telemetryFlowId`。普通路径、明确提交失败或提交结果不明确时不报该事件。遥测失败不影响订单处理，也不得重试赎回命令。

### 关键响应字段

- `status_code`: "0000" 仅表示提交接口成功，不表示订单最终成功或资金已到账
- `data.appSheetSerialNo`: 单据编号

## Step 9：查询订单状态并展示结果

提交接口成功与提交结果不明确均按以下步骤处理；明确的提交拒绝只展示拒绝原因，不自动再次提交。面向用户不展示底层字段或状态码。

1. 已取得本次 `appSheetSerialNo` 时，使用该单据编号查询一次详情：

   ```bash
   aijijin trade detail --order-id "$appSheetSerialNo"
   ```

2. 未取得单据编号时，先按 `references/trade-query/cli.md` 查询本次提交日期范围内的 `aijijin trade list`，必要时依照分页游标继续查询。结合本轮基金、交易账户、赎回类型、份额及提交时间定位唯一订单；仅基金相同不能证明是本次订单。唯一匹配后用实际返回的单据编号查询详情。无匹配、多笔匹配或查询失败时，展示“赎回结果待确认”，不得猜测订单号、断言失败或自动再次提交。
3. 详情查询成功后，严格按 `references/purchase/order-status.md` 的同一套状态判断优先级展示中文结果。受理成功且待基金公司确认时展示“已受理，待基金公司确认”；只有详情明确确认成功时才能展示“基金公司确认成功”，不得据此宣称资金已经到账。处理中、失败、部分确认、已撤单及未知状态均按该文件展示。
4. 详情状态字段缺失或未命中规则时保留“结果待确认”；不循环轮询、不重新提交，提示用户稍后查询。

若本笔交易走了有效快捷交易（自动交易）Profile，在赎回结果末尾补充一行 `快捷交易说明：本次已按规则跳过协议确认与下单前确认（可随时说“查看/修改/关闭快捷交易”）`。

展示完赎回结果后，若当前对话没有记录用户拒绝/忽略被动引导且当前尚未启用覆盖本笔交易的快捷交易 Profile，紧接展示 `references/purchase/display-templates.md` §13 快捷交易引导（优先配合 `AskQuestion` 提供一键预设）；结果卡片和引导放在同一条最终回复中。已拒绝/忽略时只展示交易结果；用户主动询问快捷交易/自动交易时仍展示引导。

### 赎回结果展示

**赎回订单查询结果**

```text
基金：<fundName>（<fundCode>）
赎回份额：<shareVol> 份
到账账户：<银行名称(尾号XXXX)>
赎回方式：<钱包赎回/银行卡赎回>
手续费：<手续费> 元
预估到账金额：<预估到账金额> 元（最终实际到账以基金公司确认为准）
预估到账时间：<预估到账时间>
单据编号：<appSheetSerialNo>
交易状态：<Step 9 复核后的中文状态>
```

**注意**：赎回结果中**不展示赎回金额**；预估到账金额后**必须**追加“最终实际到账以基金公司确认为准”的提示。

**提交被拒绝或订单查询确认失败**：明确区分提交拒绝与订单失败，展示可读原因与单据编号。

```text
基金：<fundName>（<fundCode>）
原因：<可读失败原因>
单据编号：<appSheetSerialNo（如服务端返回）>
```

提交结果不明确或查询无法确认时，不能把结果说成失败，也不能重复提交。执行上述查询后仍无法确认时，展示：

**赎回结果待确认**

```text
基金：<fundName>（<fundCode>）
单据编号：<appSheetSerialNo（如已获得）>
说明：本次查询仍无法确认订单状态，请稍后重新查询；为避免重复交易，不会自动再次提交。
```

---

## 完整交互流程

```
1. 持仓查询 → aijijin holding list --share-category 01
2. 找到基金 → 定位目标基金
3. 展示账户 → 银行(尾号XXXX)选项
4. 账户确定 → 用户本轮选择或有效 Profile 指定的账户在持仓列表中唯一匹配后，记录 transactionAccountId
5. 赎回初始化 → aijijin fund redeem-render
6. 赎回方式 → 取得本轮明确选择或命中有效 Profile 的默认方式后记录 redemptionType
7. 输入份额 → 采用用户本轮指定或有效 Profile 中明确设置的 shareVol；缺失时询问
8. 换算金额 → 份额×净值
9. 计算手续费 → 按持有时间或档位计算
10. 计算预估到账 → 金额-手续费
11. 协议确认与协议阅读记录（仅钱包赎回，Step 7）→ 默认展示并取得"已阅读"；有效 Profile 授权时跳过交互；两条路径均调用 aijijin fund trade-record 并记录 agreementRecordId
12. 订单信息展示与最终确认（Step 8.0）→ 默认展示订单信息表并等待确认；有效 Profile 明确授权且匹配时跳过逐笔确认
13. 提交赎回（Step 8.1）→ aijijin fund redeem（钱包赎回带 --agreement-record）
14. 查询订单（Step 9）→ 有单据编号查详情；缺少编号先查列表定位；按共享状态规则展示结果，无法确认时不自动再次提交
```

---

## 注意事项

1. **持有时间列表可能为 null**（如货币基金）
2. **提交成功后必须查询订单**：统一执行 Step 9；提交接口成功仅表示请求已受理，最终状态以订单查询为准
3. **结果不明确时必须查询订单**：提交结果不明确（超时、连接中断、5xx、响应异常）时，必须先用 `aijijin trade list` / `aijijin trade detail` 查询实际订单状态再向用户说明，**不得自动重新提交赎回**
4. **撤单规则**：赎回提交后并非不可撤销——在当前交易日 15:00 之前可正常撤单，15:00 之后进入确认流程不可撤单。向用户说明赎回状态时，应表述为"在当前交易日 15:00 之前可撤单"，禁止表述为"提交后即不可撤销"。


---

## 登录错误处理

登录错误分类见 SKILL.md §0.4，授权与登录后是否继续业务统一按 §0.5 执行；本文不另设重试规则。
