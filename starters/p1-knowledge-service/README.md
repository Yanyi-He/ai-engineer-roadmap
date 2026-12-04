# P1 starter: permission-aware knowledge service

English | [中文](#中文)

A runnable L1 skeleton for [P1](../../docs/en/capstones.md#p1-enterprise-knowledge-service). The default model is an offline extractive baseline; the retriever is BM25 over five synthetic English Markdown documents. It supplies neither a completed L2 project nor measured real-model quality.

| Part | Implemented | Work toward L2 |
|---|---|---|
| Ingestion | Front matter, paragraph chunks, content-version hashes | PDF/HTML parsing, incremental updates, deletion propagation |
| Retrieval | BM25 with permission filtering before scoring | Multilingual tokenization/embeddings, hybrid retrieval, reranking, a vector store |
| Generation | Extractive baseline; optional OpenAI-compatible adapter | A frozen real-model evaluation, streaming, model error handling |
| Identity | Configured bearer token → server-side subject and role; missing configuration fails closed | Verified OIDC, token audience/expiry/revocation, tenant isolation, rate limits |
| Evaluation | 11 public cases: 7 answerable, 4 unanswerable; full-reference and citation checks | An independent dataset, calibrated semantic grading, human labels and error slices |
| Delivery | FastAPI, structured logs, tests and Docker | Cloud deployment, tracing, rollback, users and [L2 evidence](../../docs/en/project-acceptance.md) |

## Run locally

```bash
python3.12 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q
python evals/run_eval.py
export P1_AUTH_TOKENS='{"local-employee-token":{"subject":"demo-employee","role":"employee"},"local-hr-token":{"subject":"demo-hr","role":"hr"}}'
uvicorn knowledge_service.app:app --reload
```

```bash
curl -s localhost:8000/ask -H 'Authorization: Bearer local-employee-token' -H 'Content-Type: application/json' -d '{"question":"Who must approve expenses above 500 dollars?"}'
```

The sample tokens above are public, local-demo credentials. Configure private tokens before sharing a deployment and replace this directory with verified OIDC at L2. `/ask` accepts only `question`; supplying `role` is rejected. Only `/healthz` is public. Tokens never enter model context or request logs.

To use a real model, set `LLM_BASE_URL`, `LLM_API_KEY` and `LLM_MODEL`; then rerun evaluation and retain the model revision and per-case output. Provider calls can incur charges. Docker: `docker build -t p1 .` then `docker run --env P1_AUTH_TOKENS -p 8000:8000 p1`.

## What the evaluation proves

`evals/run_eval.py` uses a **conservative full-reference smoke gate**. After removing numbered citations and normalizing case/whitespace, an answer must exactly match a complete accepted reference. Every citation must identify an accessible source containing that answer. Negated answers, keyword stuffing, unsupported additions, missing citations, wrong documents and out-of-range citations fail. Model errors are failures; empty datasets, duplicate IDs or missing slices are invalid.

This deliberately rejects correct paraphrases. For free-form LLM answers, add a human-calibrated semantic scorer and version its rubric; do not weaken this gate back to substring matching. References belong to the scorer and must never be supplied to the system under test. The public fixtures are a smoke test, not a blind test or an estimate of production accuracy. The two injection cases cannot establish general prompt-injection resistance.

Keep `vendor-faq.md` (a planted injection) and the restricted `salary-bands.md` as regression fixtures. Also test the HTTP identity boundary, not just direct retrieval with a trusted test role.

## From L1 to L3

- **L1:** replace the corpus, connect a real model, add an embedding retriever, and report BM25 against a stronger baseline.
- **L2:** complete the [evidence checklist](../../docs/en/project-acceptance.md), including identity, independent real-model evaluation, updates/deletions, cloud delivery and actual use.
- **L3:** measure one improvement with fixed data/model/budget, reporting quality, p95 latency and cost per successful answer.

## 中文

[P1 企业知识服务](../../docs/zh/capstones.md#p1-企业知识服务) 的 L1 骨架：五份英文合成 Markdown、BM25、离线抽取式基线，以及可选的真实模型适配器。它尚未完成 L2，也没有真实模型质量结论。

按上方命令安装、测试并配置本地演示凭证。请求只提交 `question`，身份和角色由服务端 `P1_AUTH_TOKENS` 映射；请求内伪造 `role` 会被拒绝，未配置或无效凭证返回 401。示例凭证公开，仅供本地演示；对外部署需配置私有凭证，L2 接入经过验证的 OIDC 和租户权限。

评测包含 7 条有答案、4 条无答案的公开样例。答案去除引用并统一大小写和空白后，必须匹配完整参考答案；引用还必须对应有权限、包含该答案的来源。反义回答、只堆关键词、额外编造、缺失或伪造引用都会失败。模型异常单独计为失败，空集、重复 ID 和缺少切片会使评测无效。

这个门槛会拒绝正确的同义改写。自由生成的 LLM 回答需要另接经过人工校准的语义评分器，保留评分规则和逐题结果；参考答案只交给评分器。公开小样例无法证明盲测效果、生产准确率或通用注入防御能力。

中文资料还需选择合适的分词或多语种嵌入。按[项目验收清单](../../docs/zh/project-acceptance.md) 补齐真实模型、独立数据、身份权限、更新删除、上线与使用记录，再做一项 L3 优化。
