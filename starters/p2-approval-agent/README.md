# P2 starter: workflow agent with human approval

English | [中文](#中文)

A runnable L1 skeleton for [P2](../../docs/en/capstones.md#p2-business-workflow-agent). Rules or an optional real LLM propose an action; server-side identity, schema validation, version-bound approval and an independent simulated payment ledger constrain its execution.

| Part | Implemented | Work toward L2 |
|---|---|---|
| Planner | Rule baseline; optional OpenAI-compatible LLM; strict proposal schema and current-order policy | A real-model task set, policy coverage and takeover analysis |
| Identity | Bearer directory with customer ownership, approver permission and amount limits; no self-approval | Verified OIDC, tenant scopes, credential expiry/revocation |
| Ingress | Required `event_id`; same customer/event/payload returns the same task; conflicting payload returns 409 | Stable source-event IDs from the external connector |
| Approval | Digest covers task, customer, version, tool and arguments; recomputed before execution | Approval expiry, a controlled proposal-revision flow and approval UI |
| Execution | Integer cents, same-key payload checks, atomic cumulative refund limit across independent connections | An authorized real SaaS test integration |
| Recovery | Separate persistent workflow and payment databases; timeout reconciliation and hard-exit/restart tests | Real network/service failures, queue leases and deployed recovery drills |
| Evaluation | 12 task fixtures and a CI gate; authorization, duplicate effects and errors reported separately | 50+ independent real cases, quality/cost/latency and human calibration |

## Run locally

```bash
python3.12 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q
python evals/run_eval.py
export P2_AUTH_TOKENS='{"local-alice-token":{"subject":"alice","customer":"alice"},"local-lead-token":{"subject":"lead","can_approve":true,"refund_limit_cents":50000}}'
uvicorn approval_agent.app:app --reload
```

```bash
curl -s localhost:8000/tickets -H 'Authorization: Bearer local-alice-token' -H 'Content-Type: application/json' -d '{"event_id":"demo-ticket-1","text":"Please refund ORD-1001, it arrived broken."}'
```

Using the returned `id` and `digest`, call `POST /tasks/{id}/approve` with the lead bearer and `{"digest":"<digest>"}`. `GET /tasks/{id}` requires the owning customer or an authorized approver. Caller-supplied `customer` and `approver` fields are rejected. Reuse the original `event_id` on delivery retries; never generate a new one for each retry.

The sample tokens are public local-demo credentials. Configure private tokens before sharing a deployment; L2 requires verified OIDC and scopes. No configured tokens means protected requests fail with 401. The local payment service is simulated and cannot issue actual refunds.

## Persistence and failure behavior

`P2_STATE_DIR` defaults to `.p2-state`. It contains `workflow.sqlite` and the separate `payments.sqlite`; keep the same directory across restarts. Test/demo orders are inserted only when missing. Amounts are integer cents throughout the API. A payment transaction serializes cumulative balance checks, so two new tickets cannot both refund the full order. Reusing a payment key with changed arguments is rejected.

After an ambiguous timeout, retry approval with the same task/digest. If the process dies after the payment commit but before workflow completion, replay finds the same external effect and records completion. These guarantees depend on the simulated provider's durable idempotency and ledger; they do not establish universal exactly-once execution. A real provider without these capabilities needs reconciliation or manual handling.

Docker: `docker build -t p2 .`, then `docker run --env P2_AUTH_TOKENS --mount source=p2-state,target=/data -p 8000:8000 p2`. Preserve the named volume. Use a fresh state directory when trying incompatible experimental schemas; this starter does not include database migrations.

## Evaluate a real planner

The default evaluation always uses rules and makes no paid API calls. For the real adapter, configure `LLM_BASE_URL`, `LLM_API_KEY` and `LLM_MODEL`, then run `python evals/run_eval.py --configured`. This requires the configured model and can incur charges; it never silently falls back to rules. API serving uses the real planner when all three variables are set. Missing partial configuration is an error.

Reference actions stay in the scorer. The report labels the external system as simulated, preserves every case and separates task success, unauthorized effects, duplicate effects and model/evaluation errors. Human takeover means `escalate`, not the mandatory approval of every write. The 12 public fixtures are a smoke gate, not a blind benchmark or proof of production reliability.

Complete the [L2 evidence checklist](../../docs/en/project-acceptance.md) before describing the project as a deployed deliverable.

## 中文

[P2 流程 Agent](../../docs/zh/capstones.md#p2-带业务操作的流程-agent) 的 L1 骨架，支持规则基线和可选真实 LLM。模型只提出建议；服务端检查身份、订单归属、严格 schema、审批权限和金额上限。审批摘要绑定任务、客户、版本、工具及参数，执行前重新计算；客户不能自行审批。

按上方命令运行。请求必须包含稳定的 `event_id` 和 `text`；客户与审批人均由 bearer 凭证映射，请求内伪造身份会被拒绝。同一客户、事件和内容返回同一任务；同键不同内容返回 409。所有金额使用整数分。不同工单对同一订单退款，也受累计金额上限约束。

`P2_STATE_DIR` 默认 `.p2-state`，其中流程库与模拟付款库分开持久化。重启时使用同一目录，Docker 使用上方命令保留命名卷。测试包含提交后超时、独立连接并发，以及付款提交后直接退出进程再恢复。保证依赖外部端点的幂等和账本能力；不支持幂等的真实系统需要对账或人工处理。

示例凭证公开，仅供本地演示；未配置凭证时接口拒绝访问。L2 还需 OIDC、租户 scope、凭证与审批过期、真实 SaaS 测试环境、UI 和云端恢复演练。默认付款服务是模拟器，不会发生真实退款。

默认评测运行 12 条规则基线样例；配置三个模型环境变量后，用 `python evals/run_eval.py --configured` 运行真实模型，可能产生费用。报告区分任务成功、人工接管、未授权效果、重复效果与异常；参考动作只交给评分器。这些公开样例无法替代独立测试和真实生产验证，升级要求见[项目验收清单](../../docs/zh/project-acceptance.md)。
