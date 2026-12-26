# 文档索引（docs/）

| 文档 | 内容 | 什么时候看 |
|---|---|---|
| [design.md](design.md) | **设计文档（v0.1 草案，W2 冻结）**：问题/非目标/领域模型/架构/流程/接口/存储/治理/评测/风险/ADR 索引 | 每次做设计取舍 |
| [adr/README.md](adr/README.md) | ADR 索引与写法；模板见 [adr/0000-template.md](adr/0000-template.md) | 每当做一个有取舍的决策 |
| [eval/evaluation-plan.md](eval/evaluation-plan.md) | **评测执行模板**：数据集、基线、指标、LLM-judge 校准、实验矩阵、结果表 | W10 前填完；W11 按表执行 |
| [architecture/README.md](architecture/README.md) | ER 图、时序图、部署图等产物的存放约定 | 画图时 |

## 写作约定

1. `docs/design.md` 中 `✅ 已定` 的条目改动需写 ADR；`【待填】` 在 W2 冻结前必须补齐。
2. 数字必须能指到 `eval/reports/` 下的文件；没有数据不写结论。
3. 章节冻结后改动：同步更新 §16 变更记录，并在 commit message 写明 `docs(design): ...`。
