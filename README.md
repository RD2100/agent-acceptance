# Agent Acceptance — 规范验收层

## 定位

- 为什么做：把多阶段 Agent/GPT 工作流变成带证据、带状态、带安全门、可冷启动、可迁移、可审核、可交接的 evidence-first 框架（依据：`BOOT_CONTEXT.md` §1、`PROJECT_HISTORY_FINAL.md` §1）。
- 给谁用：在本框架内执行任务的 Agent，以及做独立审查的 reviewer / GPT 对话；不直接面向终端用户（依据：`AGENTS.md`、`BOOT_CONTEXT.md` §2）。
- 什么算做成：合约、验收规则、validator、evidence pack schema 入库并通过验收；交付状态以 exit 0 PASS / GPT accepted + ledger entry 为准，`ready_for_review` 不等于 closed（依据：`PROJECT_HISTORY_FINAL.md` §5、§11）。
- 不做什么：不绑定特定执行引擎（仓描述）；不做具体业务代码执行，执行层由 `dev-frame-opencode` 与控制平面承担；Phase 0-5 边界内不注册其余 hook、不安装外部技能、不写记忆、不改包安装与 MCP 配置（依据：`AGENTS.md` Phase 0-5 Boundary）。

## 现在

- 状态：归档。GitHub 仓已标记 archived；最后提交 2026-12-18（`26fd0ca`，治理清单清理）。仓内留存的是验收 / 批量执行 / 恢复流水线框架的历史定稿；停止原因与后继仓：待确认（仓内未见说明）。
- 下一步：归档仓不再继续开发；若需接手，先按 `BOOT_CONTEXT.md` 冷启动顺序核对留档方向，后继关系待确认。
- 已知坑：7 个 dirty baseline 文件受保护、不得 whole-dirty-tree commit；CDP 通信依赖 Chrome `--remote-debugging-port=9222` 运行；`REVIEW-TEMPLATE-V2` 已 push 但未补 GPT 审查；历史上出现过 summary-only evidence pack、把 ready_for_review 当 closed、stale validation 等问题（依据：`BOOT_CONTEXT.md` §5、`PROJECT_HISTORY_FINAL.md` §4、§11）。
- 历史去哪看：`PROJECT_HISTORY.md`（完整项目历史）、`PROJECT_HISTORY_FINAL.md`（含 PAPER-C1 closure binding）、`BOOT_CONTEXT.md`（冷启动概览）。

## 入口

- 时间线：[docs/时间线.md](docs/时间线.md)
- 资料索引：[docs/资料索引.md](docs/资料索引.md)
- 运行/验证：`scripts/Run-Smoke.ps1`（7 项基础检查）、`scripts/Run-Batch.ps1`（批量质量检查）、`scripts/Run-AllQueues.ps1`（WorkQueue 批量执行）；退出码 0=PASS、1=BLOCKED、2=FAILED
- 关键文档：[BOOT_CONTEXT.md](BOOT_CONTEXT.md)、[docs/RECOVERY_PIPELINE_RUNBOOK.md](docs/RECOVERY_PIPELINE_RUNBOOK.md)、[docs/AGENT_WORKQUEUE_RULES.md](docs/AGENT_WORKQUEUE_RULES.md)、[docs/ARTIFACT_RETENTION_POLICY.md](docs/ARTIFACT_RETENTION_POLICY.md)、[AGENTS.md](AGENTS.md)

> **Agent 冷启动：请按顺序读取以下文件，不要跳过。**
>
> 1. `BOOT_CONTEXT.md` — 冷启动入口（3K 字符，60 秒可读完）
> 2. `memory/index.md` — 记忆索引（按需检索任务/知识）
> 3. `PROJECT_HISTORY.md` — 完整项目历史（需要时阅读）
> 4. `D:\devframe-control-plane\PROJECT_HISTORY.md` — 控制平面完整历史
>
> 读完 BOOT_CONTEXT 后按 CLAUDE.md 协议工作。不再使用 HANDOFF 文档，不再通过 CDP 做任务交接。

---

## 分层

| 层 | 目录 | 职责 |
|----|------|------|
| PowerShell Runner | `scripts/` | 单命令验收入口，exit code 语义 |
| Batch Runner | `scripts/` | 批量任务执行，每任务独立报告 |
| WorkQueue | `agent-workqueue/` | 队列化批量推进，Tier 分级，升级规则 |
| Parallel Group | `scripts/Run-QueueGroup.ps1` | 受控并行，冲突防护 |

## 快速开始

```powershell
# Smoke — 7 项基础检查
powershell -ExecutionPolicy Bypass -File scripts/Run-Smoke.ps1

# Batch — 10 项本地质量检查
powershell -ExecutionPolicy Bypass -File scripts/Run-Batch.ps1 `
  -TaskFile scripts/examples/batch-local-quality.json

# WorkQueue — 5 队列批量执行
powershell -ExecutionPolicy Bypass -File scripts/Run-AllQueues.ps1

# Parallel — 3 并行安全队列
powershell -ExecutionPolicy Bypass -File scripts/Run-QueueGroup.ps1 `
  -Parallel -MaxParallel 2 `
  -QueueFiles agent-workqueue/docs-quality.queue.json,...
```

## 核心约定

- Exit 0 = PASS, 1 = BLOCKED, 2 = FAILED
- Tier 0 自动执行，Tier 2 必须升级
- 禁止假绿：FAILED/BLOCKED 不伪装成 PASS
- 默认 dry-run，真实操作需要显式 flag

## 文档

- `docs/RECOVERY_PIPELINE_RUNBOOK.md` — OS kill 后如何恢复
- `docs/AGENT_WORKQUEUE_RULES.md` — 分级与升级规则
- `docs/ARTIFACT_RETENTION_POLICY.md` — 产物清理策略
- `docs/OPERATOR_RUNBOOK_INDEX.md` — 操作手册索引
- `docs/NEXT_AGENT_HANDOFF.md` — 下一智能体交接
