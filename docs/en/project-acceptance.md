# Project acceptance: from an L1 skeleton to an L2 deliverable

[Capstones](capstones.md) · [Worked proposals](capstone-examples.md) · [JD-to-project mapping](jd-project-map.md)

L1–L3 are this roadmap's portfolio levels, not employer certification or screening probabilities. L2 means a complete, reproducible evidence package. Production suitability also depends on the business, traffic, environment and continuing operations. Build P1 or P2 as your main project and add one L3 investigation; completing all four is unnecessary.

## Evidence for every promotion

Copy this table into the project and attach a file path, command or CI link to each row, marked passed, failed or untested. Untested is not passed. Complete every applicable gate before promotion.

| Gate | L1 minimum | Required additions for L2 |
|---|---|---|
| Model and environment | Label rules, scripted or real models; clean startup | At least one real-model end-to-end run; fixed model, prompt, index, tool and dependency versions; unedited outputs and errors |
| Data | Sources, permission/license, labels, versions and a baseline | Group splits by source/entity/session/template; an untouched test set; per-case outputs and slice denominators; references never enter the model input |
| Scorer | Known correct and incorrect examples behave correctly | Reject negation, unsupported additions, bad citations, missing cases, model errors and grading timeouts; calibrate free-form scoring against human labels |
| Identity and permissions | Local credentials map to server-side identities; missing credentials fail closed | Verify OIDC issuer/audience/expiry, scopes and tenant boundaries; test spoofing, unauthorized access, revocation and expiry; keep credentials out of model context and logs |
| State and side effects | Requests, approvals, failures and results are traceable | Durable cross-process recovery; duplicate business events and conflicting payloads; concurrency, unknown outcomes and compensation; explicit external guarantees and human handoff |
| Delivery and operations | Setup instructions, tests and Docker | IaC, staging → prod, migrations and rollback drills; redacted traces, alerts and runbook; load profiles with concurrency, input/output lengths, cold/warm state and error rates |
| Product and use | An operable core flow | A real pilot or 5–10 real users with task counts, success, corrections and feedback; an interface or API consumer appropriate to the project and target JD |
| Independent reproduction | The developer can repeat the run | Someone outside development repeats it, investigates a failure and requests a change; label self-assessment honestly |

Small public fixtures check plumbing and scorers. A handful of users does not demonstrate large-scale traffic; public tests are not blind tests; Docker startup is not a cloud deployment; rule-simulator results do not measure real LLM performance.

## Required counterexamples by project

| Project | Acceptance cases | Quality and cost reporting |
|---|---|---|
| P1 | Role spoofing; document injection; stale facts; update/deletion propagation through indexes and caches; no-answer requests; missing/wrong citations and negated answers | Fair BM25/dense/hybrid/reranker comparison; separate retrieval, answers, citations and abstention; slice n, raw outputs, p50/p95 and cost per successful answer |
| P2 | Redelivery; conflicting payloads; different tickets refunding one order; changed payment arguments; action/version/order-state/ownership changes; unauthorized, self and over-limit approvals; hard exit after payment commit; independent competing workers | Rules vs real model at fixed tasks/tools/budget; separate success, takeover, unauthorized effects, duplicate effects and environment/model/scorer errors; trajectories and cost per successful task |
| P3 | Wrong amounts/currency; missing fields; inconsistent totals; unfamiliar layouts; corrupt/oversized/cancelled files; missing source spans; reviewer conflict and duplicate batches | Normalized field exact match, whole-document and rule correctness separately; calibrate review selection on dev, then report review coverage vs residual errors on test, throughput, spend and human minutes |
| P4 | Near duplicates across splits; template leakage; chat-template/label-mask errors; adapter reload; valid schema with wrong labels; quantization regressions; cold starts/OOM/overload and rollback | Sequential rules/prompt/SFT/quantization comparisons; separate training and serving changes; fixed lengths/concurrency/cache; quality, TTFT/TPOT, throughput, peak memory, training spend and cost per success |

P1's current full-reference gate rejects paraphrases; it is not a general semantic judge. P2's separate payment ledger is still a simulation. Test a real SaaS integration and real network failures separately. Providers without durable idempotency require reconciliation or manual handling.

## L3: one attributable improvement

Declare a hypothesis, freeze data and budget, retain the baseline, then change one main factor. Deliver paired per-case results, critical slices, failure analysis and quality/latency/cost tradeoffs. Report sample size, uncertainty and negative results; do not attribute a bundle of configuration changes to one component.

Possible directions: update/permission-aware retrieval in P1; recovery reliability or reduced needless escalation in P2; calibrated review or layout generalization in P3; adaptation or scheduling/quantization in P4. A Mac small-model experiment supports claims about that hardware and task. CUDA, multi-GPU systems and cluster operations each need additional evidence.

## Evidence behind résumé claims

| Claim | Minimum evidence |
|---|---|
| Improved quality | Frozen test version, paired outputs, metric definitions and sample size |
| Reduced cost or latency | Matched quality/load, lengths, hardware/pricing assumptions and error rates |
| No duplicate effects observed | Tested scope and count, business-event keys, external idempotency conditions and cross-process drills |
| Deployed and used | Deployment version, actual usage, feedback and incident/rollback records |
| Owned a component | Your design/code, decisions, review and ability to change it live |

Use measured numbers only. Label synthetic data, simulated services, AI assistance and personal responsibilities. Screening also requires matching education, graduation window, languages, experience and location in each target JD.
