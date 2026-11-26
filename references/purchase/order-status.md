---
name: purchase/order-status
---

# 申购与赎回订单状态判定（thsfund / references/purchase/order-status）

> 公共约定见 SKILL.md §2。申购流程见 `./purchase.md`，赎回流程见 `../redeem/redeem.md` Step 9；两者共用本文件的详情状态规则。

> **前置自检**：执行任何 `aijijin` 命令前，先按 SKILL.md §0 完成 SDK 自检。

订单状态必须组合使用 `/order/v2/ai/detail` 返回的 `data.confirmFlag` 和 `data.checkFlag` 判断。接口层 `status_code` 只表示详情接口调用成功，不得作为订单成功或失败的判断依据。

## 状态判断优先级

严格按下列顺序命中第一条符合的规则并停止判断：

| 优先级 | 条件 | 订单状态 | 展示要求 |
|---:|---|---|---|
| 1 | `confirmFlag=3` | 基金公司确认成功 | 展示确认成功结果，不据此宣称资金已到账 |
| 2 | `checkFlag=0` 且 `confirmFlag=0` | 受理成功，待基金公司确认 | 展示已受理结果，不宣称最终成功或到账 |
| 3 | `confirmFlag=0` 且 `checkFlag!=0` | 订单处理中 | 提示用户稍后重新查询结果 |
| 4 | `confirmFlag=6` 且 `checkFlag!=0` | 订单失败 | 只展示失败原因；优先 `failMsg.thsMessage`，为空时用 `failMsg.message` |
| 5 | `confirmFlag=4` | 基金公司确认失败 | 展示基金公司确认失败 |
| 6 | `confirmFlag=2` | 基金公司部分确认成功，部分失败 | 展示部分确认结果 |
| 7 | `confirmFlag=1` | 已撤单 | 展示已撤单结果 |

未命中上述规则时，不得推断订单成功；提示：`暂时无法确认订单状态，请稍后重新查询`。

订单状态不等于资金已经到账。第 2 条（`checkFlag=0` 且 `confirmFlag=0`）统一展示“已受理，待基金公司确认”。第 1 条（`confirmFlag=3`）可展示“基金公司确认成功”，到账情况仍须依据实际到账信息，不能用预估到账时间代替。

## 失败原因

当 `confirmFlag=6` 且 `checkFlag!=0` 时：

1. 优先使用 `failMsg.thsMessage`。
2. `failMsg.thsMessage` 为空时使用 `failMsg.message`。
3. 不展示 `failMsg.code` 或任何错误码。

## 展示约束

面向用户展示订单详情时：

- 不展示 `confirmFlag`、`checkFlag` 的字段名、字段值或“状态标识”行。
- 不展示 `failMsg.code` 或任何错误码。
- 只展示中文状态描述和用户可理解的失败原因。
- `acceptTime` 为空时展示 `-`。
- 结果展示模板见 `references/purchase/display-templates.md`。


---

## 登录错误处理

登录错误分类见 SKILL.md §0.4，授权与登录后是否继续业务统一按 §0.5 执行；本文不另设重试规则。
