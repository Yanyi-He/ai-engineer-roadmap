# Starter code / 起步代码

Runnable L1 skeletons for two common AIE delivery scenarios. Each runs offline without a model API key, has tests and an evaluation gate in CI, and ships a Dockerfile. Protected HTTP routes require configured bearer credentials; each README supplies a local-demo setup. The [evidence checklist](../docs/en/project-acceptance.md) defines what remains for L2 and L3.

两个常见 AIE 交付场景的 L1 骨架：无需模型 API key 即可离线运行，带测试、CI 评测门槛和 Dockerfile。受保护接口需要配置 bearer 凭证，具体 README 附本地演示配置。L2、L3 的证据要求见[项目验收清单](../docs/zh/project-acceptance.md)。

| Starter | Capstone | Core skills shown |
|---|---|---|
| [p1-knowledge-service](p1-knowledge-service/) | P1 knowledge service / 企业知识服务 | Server-side roles, permission-filtered retrieval, citations, conservative full-reference evaluation and negative grader tests |
| [p2-approval-agent](p2-approval-agent/) | P2 workflow agent / 流程 Agent | Verified local identities, event deduplication, version-bound approval, bounded refunds, durable recovery and task evaluation |

```bash
cd starters/p1-knowledge-service
python3.12 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt && python -m pytest -q && python evals/run_eval.py
```
