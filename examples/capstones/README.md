# Capstone fixtures / 综合项目夹具

```sh
python3 -B examples/capstones/generate_fixtures.py --output artifacts/capstones
```

Run from the repository root. Generates 180 text invoices for P3 and 240 intent tickets for P4, with separate input/reference files, grouped splits and a hash manifest. See the [worked proposals](../../docs/en/capstone-examples.md) for tasks, assumptions, budgets and acceptance. These synthetic public fixtures test workflow plumbing; they do not include OCR/images, trained models or measured product benefits.

从仓库根目录运行，生成 P3 的 180 份文本单据与 P4 的 240 条意图工单。输入、参考标签分开，来源/模板分组切分，并生成 hash 清单。任务、预算和验收见[开题示例](../../docs/zh/capstone-examples.md)。公开合成夹具只用于验证流程，不包含 OCR/图像、训练模型或实测产品收益。
