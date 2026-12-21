# P3 and P4: worked project proposals

[Capstones](capstones.md) · [Acceptance checklist](project-acceptance.md)

These are adjustable proposals. Users, budgets and quality thresholds are design assumptions, not measured model results or user benefits. Synthetic fixtures help connect data, interfaces and evaluation; implementing OCR, models, training and UI remains the learner's work.

## Generate reproducible small datasets

From the repository root:

```sh
python3 -B examples/capstones/generate_fixtures.py --output artifacts/capstones
```

Outputs are `inputs.jsonl`, `references.jsonl` for scoring/training labels, and `manifest.json` with counts and SHA-256 hashes. P3 has 180 text invoices, 60 per train/dev/test split. P4 has 240 tickets, split 160/40/40. Source and template groups do not cross splits. Send only `input` to the model, never IDs, grouping metadata or `expected`; training may use training-split labels only.

The deterministic generator and its synthetic data use the repository's MIT license and contain no real personal data. Formats and wording are narrow, and public generated tests are not blind tests. There are no scanned images, so these fixtures cannot measure OCR or vision-model performance. Build an authorized, frozen independent test set for the final project and check near duplicates, entities and templates.

## P3: procurement-invoice extraction and review

| Task-card field | Worked proposal |
|---|---|
| User and workflow | A hypothetical small procurement team imports batches, checks fields and confirms export; no payments are executed |
| Input/output | Start with text, then add PDF/images; output invoice ID, vendor, currency, subtotal, tax, total and field-level source locations |
| Baseline | Traditional parsing/rules across the three formats, then a general model with separate failure categories |
| Data/labels | P3 fixtures with integer-cent canonical labels; group real/scanned extensions by vendor/layout; mark missing or illegible fields rather than guessing |
| Business checks | Nonnegative amounts, allowed currencies and subtotal + tax = total; critical errors or missing evidence go to review |
| Quality hypothesis | Candidate field exact-match target ≥95%; critical amounts require rules and human confirmation; adjust to pilot error costs and report denominators/uncertainty |
| Review selection | Calibrate rule consistency or a scorer on dev; report review coverage vs residual errors on test; self-reported model confidence cannot authorize automatic acceptance |
| Human study | An independent reviewer handles comparable grouped cases; record time, corrections and disagreements; savings remain unmeasured until the study |
| Boundaries | Limit format/size/concurrency; deduplicate exports; visible cancellation/errors/reviewer conflict; no real sensitive invoices |

Resource assumptions: use an ordinary CPU computer for parsing, API, evaluation and review UI. An authorized VLM API avoids buying a GPU. Start at concurrency 1 with bounded pages/fields and a **$20 API spending ceiling**. This is an imposed limit, not a price or cost forecast: calculate against the provider's actual token/image rates before running and stop at the ceiling. Separate parsing, model, scoring and labeling costs.

Build in this order: text baseline and label checks → batch jobs and source spans → model adapter and failure analysis → review UI → small authorized scanned/noisy extension → independent evaluation and pilot. Preserve original files, conversion settings, pages/bboxes and label provenance for images.

## P4: a small model for four ticket intents

| Task-card field | Worked proposal |
|---|---|
| User/task | Suggest refund, tracking, cancel or address-change labels before P2 routing; labels cannot authorize tools |
| Strong baseline | Keywords/traditional classifier, then fixed prompting with the unadapted instruction model; retain rules or choose a harder real task if errors do not justify training |
| Model candidate | [Qwen2.5-1.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct), whose official card lists Apache-2.0 and about 1.54B parameters; pin revision, tokenizer and chat template at download |
| Data | Use P4 fixtures for plumbing; expand authorized training data and freeze dev/test for the final project; tiny public templates cannot demonstrate broad generalization |
| Comparisons | First fixed-model prompt vs LoRA; then fixed-adapter precision/serving changes, changing one main factor at a time |
| Quality hypothesis | Candidate target: no macro-F1 or critical-class recall regression; report abstention/invalid output separately; collect more independent cases when uncertainty is too wide |
| Serving assumptions | Up to 256 input and 32 output tokens; start with concurrency 1/4 and repeated warm runs; report cold starts separately; shorter output alone is not serving acceleration |
| Fallback | Keep negative LoRA/quantization results and restore the baseline when appropriate; P2 authorization and business checks still apply |

FP16 weights alone are roughly 1.54B × 2 bytes, or **3.08 GB**; add KV cache, activations and runtime overhead. A 16 GB unified-memory Mac is a planning starting point for inference, subject to backend/context/concurrency preflight. Budget NVIDIA training separately. Validate a small forward/backward batch, label masks and adapter save/reload before a full run. Without training hardware, finish the inference branch and label training unperformed.

Impose a first-training limit of 2 GPU hours or $20, whichever actual rental pricing reaches first. This is not a runtime forecast. Record total training spend separately from inference cost per success, including any assumed amortization volume. Above 80% available memory, reduce context or batch and record the change.

Submit the [selection card](../../templates/model-selection.md), [data card](../../templates/dataset-card.md), [resource budget](../../templates/resource-budget.md) and [experiment record](../../templates/experiment.md), with actual revisions, data hashes, learning curves, reload checks, per-case predictions and negative results. Fill performance numbers only after running.
