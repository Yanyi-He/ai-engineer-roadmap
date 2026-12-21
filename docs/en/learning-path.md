# Learning path

This page answers three questions: what to study first, how long it takes, and when to start applying. For the unit-by-unit order, see the [study order](dependency-order.md); for what employers ask for, see the [role overview](role-overview.md).

## The core route in four phases

The plan below assumes backend experience and about 15 hours a week, using 18 weeks as a reference schedule. Calculate the actual duration from the 210–310-hour budget below. Don’t leave math and model internals (03–04) for the end; fit a little in every week from week 1.

| Phase | Weeks | Study | Build |
|---|---|---|---|
| 1 Foundations | 1–2 | Use the [entry diagnostic](entry-diagnostic.md) to find and fill gaps in 01–02; model APIs, structured output and tool calling (05.1–05.3); an evaluation baseline (11.1–11.4) | [L01](labs.md#l01): a tested model API service |
| 2 Build AI apps | 3–8 | Parsing, retrieval and RAG (06.1–06.6); an agent loop without a framework (07.1–07.5); LangGraph (08.1–08.3); MCP and tool safety (10.1–10.4) | [L02](labs.md#l02), [L13](labs.md#l13), [L03](labs.md#l03), [L05](labs.md#l05); [P1](capstones.md#p1-enterprise-knowledge-service) at L1 |
| 3 Evaluate and ship | 9–15 | Tracing, regression and security tests (11.5–11.12, 10.7, 14.7); deployment and operations (02.6, 14): IaC, CI/CD, gradual rollout, load tests, alerts | [L06](labs.md#l06), [L16](labs.md#l16), [L17](labs.md#l17), [L14](labs.md#l14); one project at L2 |
| 4 Get hired | 16–18 | Review Transformer internals (04, studied alongside since week 1), interview prep (15), résumé and applications | [Self-check questions](self-check.md), mock interviews |

The [capstones page](capstones.md#from-project-to-offer-levels-deployment-and-evidence) defines L1 and L2. P1 and P2 have [runnable starter code](../../starters/).

### Is the time realistic?

At 10–15 hours a week, 18 weeks give you 180–270 hours. The core route has 74 units including prerequisites, plus 10 labs and one project taken to L2. A rough split:

| Work | Estimated hours | Notes |
|---|---:|---|
| Unit reading and short exercises | 70–100 | With backend experience, most of 01–02 needs only the diagnostic; the time goes to 05–11 and 14 |
| 10 labs | 60–90 | Do the main path under "Deliverables" first, about 6–9 hours each; leave the fault drills under "Acceptance" until the project goes for L2 |
| One project to L2 | 40–60 | Deployment, eval set, CI, real users and one written-up optimization |
| Coding-interview practice | 40–60 | 3 hours a week from week 1, by topic from [LeetCode Top Interview 150](https://leetcode.com/studyplan/top-interview-150/) or a similar list; timed mocks in the last 3 weeks |
| Total | 210–310 | About 14–21 weeks at 15 hours/week or 21–31 at 10; add buffer for pilot recruitment, external integration and rework |

AIE roles at large North American tech companies (Amazon, Microsoft, Google and others) still include algorithm and system-design rounds, so start coding practice in week 1. Chinese employers and AI-native companies lean more on project deep-dives and RAG/agent design, so part of the practice time can go to polishing the project instead.

## Adjusting for your background

| Background | Hours per week | Core route | Focus |
|---|---|---|---|
| 2+ years of backend or full-stack work | 10–15 | 210–310 hours: about 14–21 weeks at 15 hours/week or 21–31 at 10, plus buffer | Skip most of 01–02; spend the time on 05–11 and 14, and bring a project to L2 |
| Already building AI apps (RAG, LangGraph) | 8–10 | About 8–12 weeks | Fill in evaluation (11), security (10.4–10.7, 14.7), shipping (14) and portfolio work |
| New graduate or career changer | 15–20 | About 6–9 months | Study 01–04 in full; get one project to L1, then to L2 |
| Adding a specialization | — | Another 6–10 weeks | Post-training (12) or inference optimization (13), not both |

## Choose one specialization

After the core route, go deeper in the direction your target roles need.

| Direction | Units | What your project adds |
|---|---|---|
| Enterprise knowledge and data | 06.5–06.9, 07.6, 08.7 | Incremental updates and deletions, document permissions, citations that match their sources; retrieval and answers evaluated separately |
| Agent platforms | 08.5–08.6, 09.4, 10.5 | A port to a second framework, durable workflows, sandboxes, cross-service collaboration, failure drills |
| Model behavior and data optimization | 12.2–12.9 | Preference or trajectory data, reliable rewards, a held-out test set, and a comparison with prompting at the same budget |
| Inference optimization | 04.3, 13.3–13.7 | Profiler results, load tests and capacity estimates, tradeoffs between batching, quantization and multiple GPUs |
| Multimodal and voice | 04.7, 05.6–05.7, 06.9 | Field-extraction accuracy, streaming latency, human confirmation and error handling |
| Enterprise integration in China | 02.8, 08.8, 14.9 | Java/Spring integration, a Dify prototype moved into code, content labeling and filing checklists |
| Enterprise AI/ML hybrid roles (banks, insurers, asset managers) | 03.6, 06.1, 12.4, 14.5–14.6 | Classical models in production with drift monitoring, data-platform pipelines, model-risk documentation, gradual rollout |
| World models and embodied AI | 16 | Simulation tasks, data and policy evaluation; then control and robotics as your target roles require |

## Courses and readings

Every unit names one primary reading and its scope. Read that, do the unit’s build task, and look up the other links only when you get stuck. These courses work well as a backbone:

- **Agent systems:** lectures, the harness assignment and the evaluation assignment from [Stanford CS329Z](https://cs329z.stanford.edu/), for modules 07–11. The course is still running; new material is added as it is published.
- **Model foundations:** selected [D2L](https://d2l.ai/) chapters for 03–04, then the [Hugging Face LLM Course](https://huggingface.co/learn/llm-course/en/chapter1/1) for tokenizers, models, data and fine-tuning. Write and run at least one small training loop yourself.
- **LangGraph:** the official [Intro to LangGraph](https://academy.langchain.com/courses/intro-to-langgraph) with its [course code](https://github.com/langchain-ai/langchain-academy), for 08.1–08.4; for long-running tasks, the [Deep Agents course](https://academy.langchain.com/courses/foundation-introduction-to-deepagents).
- **End-to-end products:** [FSDL LLM Bootcamp](https://fullstackdeeplearning.com/llm-bootcamp/) for requirements, evaluation, deployment and user feedback; [LLM Zoomcamp](https://github.com/DataTalksClub/llm-zoomcamp) to build a retrieval product as you learn.

Chip Huyen’s *AI Engineering* is worth reading but costs money; the author’s [companion repository](https://github.com/chiphuyen/aie-book) is free.

## When to start applying

You can start applying when these are true, even if you haven’t finished every unit:

- Aim for the [L2 checklist](project-acceptance.md): real-model independent evaluation, permissions, recovery, deployment and actual use. Eligible internship/early-career candidates can also apply with completed L1 work while improving it, clearly labeling its current scope.
- You can walk through one improvement: what you changed, how you measured it, how much it helped and what it cost.
- You can answer most core self-check questions without notes.
- You have filled the [coverage table](jd-project-map.md) for three same-market, same-level roles, checking qualifications before closing core skill/evidence gaps.

For training or platform roles, add a project in that specialization. For what interviews test, see the [assessment](assessment.md) and [module 15](modules/15.md).
