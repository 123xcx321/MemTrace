# 架构决策记录（ADR）

> 每个"有取舍"的技术决定都写一条 ADR：为什么选 A 不选 B、代价是什么、以后怎么验证。
> 模板：[0000-template.md](0000-template.md)。新建文件命名：`NNNN-kebab-case-title.md`（如 `0003-provenance-version-model.md`），并在下表登记。

## 什么时候必须写 ADR

- 选型类：语言/框架/数据库/队列/embedding/rerank/judge 模型。
- 模型类：版本链粒度、信任分级、冲突策略矩阵、遗忘级联与硬删条件、scope 权限。
- 评测类：指标口径、judge prompt 与校准方式、重复次数/统计方法、子集选择。
- 接口类：REST 路径、MCP 工具名/参数、错误码语义、兼容规则。
- 任何"以后可能会被问为什么"的决定。

## 状态取值

`Proposed`（提议中）→ `Accepted`（已采纳）→ 可被 `Superseded by ADR-XXXX`（被取代）或 `Deprecated`（废弃）。

## ADR 索引

| 编号 | 标题 | 状态 | 日期 | 文件 |
|---|---|---|---|---|
| ADR-001 | 语言与主技术栈：Python + FastAPI + PostgreSQL/pgvector | Accepted | 2026-12-18 | 待写（`0001-language-and-stack.md`） |
| ADR-002 | 存储选型：PG+pgvector+Redis，不引入独立向量库/图数据库 | Accepted | 2026-12-18 | 待写（`0002-storage-choice.md`） |
| ADR-003 | 溯源与版本模型（逻辑记忆 + 版本链粒度） | Proposed | — | 待写（W2） |
| ADR-004 | 信任分级与隔离（T0–T3、quarantine） | Proposed | — | 待写（W7–W8） |
| ADR-005 | 冲突消解策略矩阵 | Proposed | — | 待写（W6） |
| ADR-006 | 遗忘级联、软删/硬删与回滚 | Proposed | — | 待写（W7–W8） |
| ADR-007 | 混合检索、RRF、rerank 与 token 打包 | Proposed | — | 待写（W5） |
| ADR-008 | 评测口径、LLM-as-judge 与重复/方差协议 | Proposed | — | 待写（W10） |
| ADR-009 | REST/MCP 接口契约与版本规则 | Proposed | — | 待写（W9） |
| ADR-010 | 异步管道、worker 选型与幂等键 | Proposed | — | 待写（W3） |
| ADR-011 | 作用域（scope）、共享/私有与权限模型 | Proposed | — | 待写（W7–W8） |
| ADR-012 | 评测基准与子集选择（LoCoMo 主、第二基准） | Proposed | — | 待写（W10） |

> 说明：ADR-001/002 的方向已在立项时确定（见 `docs/design.md` §5.4）；文件需在 W1 补写完整，说明技术选型依据。
