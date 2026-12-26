# 架构图与图解（docs/architecture/）

> 存放不需要冻结在 `design.md` 里的可视化产物。文本用 Mermaid，源码即图，方便 diff。

## 规划的文件

| 文件 | 内容 | 产出周 |
|---|---|---|
| `er-diagram.md` | 数据库 ER 图（memories / evidences / memory_versions / audit_events / scopes / ingest_jobs） | W2 |
| `ingest-sequence.md` | 写入链路时序图（API → 队列 → 抽取 → 决策 → 写库） | W3 |
| `search-sequence.md` | 检索链路时序图（dense/BM25 → RRF → rerank → pack） | W5 |
| `governance-flows.md` | 遗忘级联 / 回滚 / quarantine 的状态与数据流 | W8 |
| `deployment.md` | Docker Compose 部署拓扑图 | W9 |
| `overview.md` | 一页总览图（可放 README 的图） | W12 |

## 约定

- 每张图配 2–3 句"怎么看"的说明；不要只贴图不说话。
- 图里的模块名、表名、字段名必须与代码和 `docs/design.md` 一致。
- 重要变更时同步更新 `design.md` 对应章节。
