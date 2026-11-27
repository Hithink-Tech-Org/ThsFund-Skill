---
name: update
---

# thsfund 版本提醒与安全更新

> 公共约定见 SKILL.md §2，全局禁止事项见 §3。
> **前置自检**：执行任何 `aijijin` 命令前，先按 SKILL.md §0 完成 SDK 自检。

## 1. 判断是否提醒

受保护业务命令退出码为 0 且 `ok: true` 后，读取顶层 `update.*`，与业务响应 `data` 并列：

```json
{"ok": true, "data": {}, "update": {"latestVersion": "X.Y.Z", "downloadUrl": "下载地址", "changeLog": "变更说明"}}
```

CLI 仅在本次 Work Token 响应包含更新对象、该版本未被本地屏蔽且非 `--dry-run` 时附加通知。Agent 按以下规则处理：

- 无 `update`、版本缺失或无法解析：返回业务结果，不猜测是否最新。
- 本地 SDK 版本不低于 `update.latestVersion`：不提醒。
- 本地 SDK 版本较低：展示新版本及 `update.changeLog`，缺少日志时说明未提供；可附 `update.downloadUrl`。

版本只接受 `major.minor.patch`，按三个整数比较；预发布版本不自动升级。提醒在业务命令返回后进行，自检阶段不提醒，不影响已完成的业务结果，也不要求先升级才能继续。

## 2. 取得用户选择

按 SKILL.md §2 的询问规范提供以下四项，顺序固定：

| 选择 | 动作 |
|---|---|
| 稍后再说 | 本次不升级，后续调用仍可能提醒 |
| 今天内不再提示（24h） | `aijijin auth dismiss-update --version <latestVersion> --mode today` |
| 此版本不再提示 | `aijijin auth dismiss-update --version <latestVersion>` |
| 立即下载并升级 | 说明将核对 UUID 和下载地址、下载并备份替换 Skill、重装 SDK；用户明确选择后进入下节 |

授权绑定当前来源、目标版本和安装位置；这些要素变化时重新确认。升级和恢复均不得重放已提交的业务命令。

## 3. 仅校验 UUID 和下载地址

更新校验只保留以下两项，常量统一在 `scripts/verify_update.py` 维护：

| 校验项 | 期望值 |
|---|---|
| UUID | `7be08d0e-a999-48c0-be96-a9b1e0f59bbf` |
| 下载地址 | `https://fund.10jqka.com.cn/skills/api/v2/external/skills/square/7be08d0e-a999-48c0-be96-a9b1e0f59bbf/download` |

从固定官方详情接口（上述下载地址去掉 `/download`）读取 `data.skill_uuid`，与期望 UUID 比较；通知的 `update.downloadUrl` 与期望地址完全一致才继续。不匹配或缺失时停止更新并说明原因，不擅自改成其他 UUID 或地址。下载后若工具返回最终地址，也按同一地址核对。

```bash
python "<skill_dir>/scripts/verify_update.py" --uuid "<详情返回的 UUID>" --url "<通知下载地址>"
```

退出码为 0 且 `ok: true` 表示两项通过，输出 `validationScope: ["uuid", "downloadUrl"]`。此命令不下载、不解压、不安装。

不要求用户提供额外 policy 文件、哈希、签名或宿主可信来源证明，也不校验包内名称、版本、文件清单和 wheel 元数据。版本比较仅用于是否提醒，不作为更新包校验门槛；不要求下载地址以 `.zip` 结尾。

## 4. 执行更新

用户明确选择升级且两项校验通过后，使用真实官方更新工具；没有专用工具时，可使用平台允许的通用下载、解压和安装工具。能力未知则探测；缺权限或实际工具时提供固定下载入口和手动步骤，不声称已安装。

1. 定位本次实际加载的 `thsfund/SKILL.md`，解析符号链接或 Windows Junction，所在目录记为 `<skill_dir>`、父目录记为 `<skills_dir>`；使用真实绝对路径安装。
2. 从已校验地址下载到临时目录，由正常解压工具解包；只使用临时解压目录中的安装资源，不执行与安装无关的脚本。
3. 备份原 Skill 与可恢复的 SDK 安装资源，再安装新包自带的 SDK，并完整替换 Skill 目录。不修改凭证、用户业务数据或其他 Skill。
4. 回读实际安装位置、Skill 和 SDK 的实际版本；只有安装完成才报告结果，不用通知中的目标版本代替实测版本。
5. 失败时恢复原目录和原 SDK；恢复状态不明时如实说明。安装、更新和恢复均不得重放业务交易命令。

`scripts/update_flow.py` 提供能力路由：CLI 只做准备，`execute` 使用真实回调、用户授权及本次确认的 `request`。通用回调仅需 `release_identity`（返回实际 UUID）、`download`、`backup`、`install`、`readback` 和 `rollback`，不再要求 `verify_source`。

```bash
python "<skill_dir>/scripts/update_flow.py" --notice-file "<notice_file>" --current-sdk-version "<实际 CLI 版本>" --probe "<实际能力记录>"
```

`--probe` 可省略；`<notice_file>` 只保存顶层更新对象，不含业务数据或凭证。当前宿主映射为 `pending_validation`，模拟回调不代表真实宿主已接入。

## 5. 登录错误

登录错误分类见 SKILL.md §0.4，授权与登录后的业务边界按 §0.5 执行；本文件不另设重试规则。
