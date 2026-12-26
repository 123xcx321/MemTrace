# eval/ —— 评测代码、数据与报告

> 评测是 Must（M9），不砍。口径与执行细则见 [`docs/eval/evaluation-plan.md`](../docs/eval/evaluation-plan.md)。

## 目录

| 目录 | 放什么 | 规则 |
|---|---|---|
| `datasets/` | 原始基准数据、抽样题目 id、自建场景集 | **公开数据集不提交进 git**（见 `.gitignore`）；只提交下载脚本、抽样结果、自建小场景；写 `datasets/README.md` 记录来源/版本/命令 |
| `runners/` | eval harness：加载题目 → 调服务 → judge → 汇总；judge prompt 文件 | 一条命令可重跑；seed/版本可配置；输出落到 `reports/` |
| `baselines/` | 基线实现：no-memory / full-context / naive vector / BM25 /（可选）mem0 OSS | 每个基线独立、可读、与 MemTrace 共用同一套生成/judge 口径 |
| `reports/` | 实验报告、图表、原始结果（jsonl/csv） | 报告里的每个数字可回溯到原始输出；`final.md` 是最终版 |

## 规划的命令（W10 前实现）

```bash
# 示例（实现后替换）
uv run python -m eval.runners.run_benchmark --config eval/runners/configs/round1.yaml
uv run python -m eval.runners.report --results eval/reports/raw/round1.jsonl --out eval/reports/round1.md
```

## 报告命名

- `retrieval.md`：检索层小实验（dense vs BM25 vs hybrid，Recall@k、p95）—— W5
- `round1.md`：小样本试跑（30–50 题）+ judge 校准一致率 + 成本估算 —— W10
- `final.md`：最终评测报告（主结果、分组、消融、安全治理、错误分类、复现说明、局限）—— W11
- `stress.md`：压测报告（p50/p95/吞吐/并发）—— W11
