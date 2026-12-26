# MemTrace 设计文档（Design Doc）

> 文档类型：**详细设计（Working Draft）**
> 项目代号：**MemTrace**（暂定）｜ 定位：**可溯源的多 Agent 共享长期记忆服务**
> 版本：v0.1（W0 草案）｜ 创建：2026-12-18｜ 更新：2026-12-19｜ Owner：123xcx321
> 状态：**未冻结**。§4 领域模型计划 W2 冻结；§7 接口计划 W3 冻结；§9 治理策略计划 W6–W8 随 ADR 定稿。
> 规则：`✅ 已定` 改动需 ADR；`💡 草案` 待 spike/ADR 确认；`Open` 是必须在对应周决策的问题。

## 0. 阅读说明

1. 本文件是**从模板填出的第一版设计**，不是最终规格；所有参数、表名、接口在冻结前都允许变。
2. 每个取舍必须落 ADR（[`adr/README.md`](adr/README.md)），本文件只记录当前结论。
3. 所有数字（准确率、token、延迟、成本）必须来自 `eval/reports/`；本文件先写目标与测量口径。
4. 每章完成度：§1 `[x]` · §2 `[x]` · §3 `[x]` · §4 `[~]` · §5 `[x]` · §6 `[~]` · §7 `[~]` · §8 `[~]` · §9 `[~]` · §10 `[x]` · §11 `[~]` · §12 `[~]` · §13 `[x]` · §14 `[~]` · §15 `[x]`

---

## 1. 问题、目标与成功标准

### 1.1 一句话

**MemTrace 是一个给 AI Agent 用的长期记忆服务：它把对话和 Agent 执行记录整理成"有来源、有版本、可遗忘、可回滚、可解释"的记忆，再按需检索后提供给 Agent，让 Agent 跨会话越用越懂用户、也能在多 Agent 之间安全地共享经验。**

### 1.2 解决的问题

LLM API 本身无状态：每次调用从零开始。把全部历史塞进上下文有三个问题——**贵**（按 token 计费）、**装不下**（长任务工具输出爆炸）、**注意力被稀释**（Lost in the Middle / 上下文污染）。

"存聊天记录 + 向量检索"也不够，因为它回答不了：

1. 这条信息值不值得记？是用户说的、工具返回的，还是模型推断的？
2. 用户改口/信息过期时，该覆盖、并存还是保留版本？"现在喜欢什么"和"上周说过什么"怎么同时答对？
3. 按一次对话删除全部相关记忆时，派生的摘要、关联和向量能否一起删干净？
4. 被恶意工具输出污染的记忆，如何定位、隔离并回滚？
5. 多 Agent 之间哪些记忆共享、哪些隔离？
6. 怎么证明记忆层真的有用，而不是底座模型本身变强？

MemTrace 的回答：**写入时抽取并记录证据；存储时保留版本链与时间有效性；检索时混合召回并附来源；更新时按策略消解冲突；遗忘时按来源级联并留审计；评测时用公开基准与可复现基线回答"有没有用、代价多大"。**

### 1.3 目标用户与核心场景

| 场景 | 输入 | 期望结果 | 关键能力 |
|---|---|---|---|
| S1 跨会话偏好记忆 | 多天对话、用户约束与偏好 | 新会话直接记得，回答附依据 | 抽取、去重、时间、检索、注入 |
| S2 多 Agent 共享经验 | 多个 Agent 的任务执行记录 | 共享池经验复用；私有池互不可见 | scope、权限、版本、审计 |
| S3 改口与时间推理 | 前后矛盾的说法、带时间的问题 | 正确区分"当前状态"和"历史事件" | 冲突消解、valid time、`explain` |
| S4 遗忘/回滚/投毒 | 删除请求、恶意工具输出 | 删得干净、可恢复、可审计、可隔离 | 级联遗忘、trust、quarantine、rollback |

### 1.4 目标（可量化）

| 编号 | 目标 | 指标 | 对比基线 | 目标值 | 数据来源 |
|---|---|---|---|---|---|
| G1 | 记忆让回答更准 | LoCoMo 子集 QA 准确率（LLM judge） | 全量上下文 / 朴素向量 | **至少不低于全量上下文，力争更高**（小样本后回填数字） | `eval/reports/final.md` |
| G2 | 更省 token | 每查询注入 token / 费用 | 全量上下文 | 目标下降 ≥50%（W7 后回填） | 同上 |
| G3 | 响应够快 | 检索 p95 延迟（不含 LLM 生成） | — | 目标 p95 < 300ms（单机，待压测校准） | `eval/reports/stress.md` |
| G4 | 改口/时间题答对 | 知识更新 / 时间推理子集准确率 | 无记忆 / 朴素向量 | 小样本 round1 后定目标 | 同上 |
| G5 | 忘得干净、可回滚 | 遗忘合规率 / 回滚成功率 | — | 遗忘后检索不可见；回滚成功率 ≥95%（场景集） | 安全治理实验 |
| G6 | 可复现 | 一键评测 + 固定版本 + 3 次中位数 | — | 100% 结果可回溯 | `eval/` |

### 1.5 服务边界

MemTrace 提供记忆存储和检索接口，Agent 编排与业务流程由调用方负责。

### 1.6 立项成功标准

- [ ] v1.0 公开仓库：陌生人按 README 30 分钟跑通；CI 绿
- [ ] 评测报告：≥3 基线 × 关键指标 × 3 次重复中位数 + 方差 + 错误分析
- [ ] 能 5 分钟脱稿讲清"问题 → 取舍 → 数据 → 局限"
- [ ] 技术博客 + 3–5 分钟 demo 视频

---

## 2. 非目标

| 非目标 | 原因 |
|---|---|
| 微调 / SFT / DPO / RLHF / Agentic RL | 本期做推理期外部记忆，不做训练 |
| 多模态 / 语音记忆 | 先做文本记忆，字段与接口留扩展位 |
| Neo4j 等图数据库、复杂图推理 | Postgres 关系表 + pgvector 足够；确有需要再写 ADR |
| 重型前端 / Dashboard 大屏 | 只做 CLI/脚本/文档与评测图表 |
| 多租户计费、企业权限后台 | 只做 scope 隔离与最小权限 |
| 分布式 / K8s / 多机房 | 单机 Docker Compose 足够 |
| 从零实现向量索引 | 用 pgvector |
| 本地大模型训练与大规模推理 | 用 OpenAI 兼容 API；vLLM 仅可选小实验 |
| 复制改写 mem0 / Hindsight | 参考与对比基线；只做自己的增量与评测 |


---

## 3. 术语与核心概念

| 术语 | 定义 | 具体形态 |
|---|---|---|
| MemoryItem（逻辑记忆） | 一条可独立检索的、带类型的认知单元（偏好/事实/事件/经验） | `memories` 表一行，持有 `current_version_id` |
| MemoryVersion（记忆版本） | 逻辑记忆某一时刻的不可变快照 | `memory_versions` 表；内容、结构化槽位、时间、信任、embedding |
| Evidence（证据） | 支持某条记忆的原始片段与来源指针 | `evidences` 表；关联 `memory_id + version_id` |
| Provenance（溯源） | 记忆从哪来、如何被修改、被谁使用 | evidence + 版本链 + 审计事件 |
| Evidence vs Inference | "记录下来的事实"与"模型推断"必须区分 | `trust_level` + `source_type` + `kind` |
| Scope / Memory Bank | 记忆归属的边界（用户/会话/Agent/团队） | `scopes` 表 + `scope_type/scope_id` |
| Trust Level | 来源可信度等级 | T0 explicit_user / T1 user_turn / T2 tool_output / T3 llm_inference |
| Supersede | 新逻辑记忆取代旧逻辑记忆 | `memories.supersedes_id`；旧记忆 status=superseded |
| Update | 同一逻辑记忆内容变化 | 新 `memory_version`，`prev_version_id` 指向旧版本 |
| Conflict | 新信息与旧记忆在值、时间、来源上不兼容 | 决策矩阵 + 版本关系 |
| Consolidation | 多条情节记忆被摘要/抽象成语义记忆 | 可选异步流程，保留 evidence |
| Forgetting | 让记忆不可检索并可审计地移除 | 软删/硬删 + 级联 + audit |
| Rollback | 从指定历史版本恢复 | 生成新版本 + 审计，不改写历史 |
| Quarantine | 不可信记忆暂不进入正常检索 | status=quarantined |
| Hybrid Retrieval | 向量 + BM25 + 过滤融合召回 | dense / sparse → RRF → rerank |
| Token Budget Packing | 在 token 预算内挑选记忆并附引用 | 输出 items + sources + meta |
| `explain` | 解释记忆的来源、版本、被取代关系 | API + MCP 工具 |
| Judge | 评测时给回答打分的 LLM | 固定模型/prompt + 人工校准 |
| Baseline / Ablation | 对照方法 / 去掉某模块看贡献 | 无记忆、全量上下文、向量、BM25；消融矩阵 |

---

## 4. 领域模型（v0.1 草案，W2 冻结）

### 4.1 模型选择

💡 **采用"逻辑记忆 + 不可变版本"模型**：

- `memories`：一条逻辑记忆一行，只放身份、scope、当前状态、当前版本指针、取代关系。
- `memory_versions`：每次内容/信任/时间变化生成一个不可变版本，保存完整快照与 embedding。
- `evidences`：证据关联到**具体版本**（`version_id`），避免新版本引用旧证据造成歧义。
- `audit_events`：append-only；记录每次抽取决策、更新、取代、遗忘、回滚、隔离、越权。

这样设计的原因（待 ADR-003 完整论证）：

1. **更新同一槽位**（如用户改口）：同一 `memory_id` 增加版本，`current_version_id` 指向新版，旧版本可查。
2. **新事实取代旧事实**（如"住在北京"→"搬到上海"）：新建逻辑记忆 `supersedes_id=old_id`，旧记忆状态置 `superseded`；两个逻辑记忆都可追溯。
3. **检索只查当前 active 版本**（默认 join `memories.current_version_id`），避免历史版本污染当前回答。
4. **回滚**：以历史版本快照生成新版本，追加审计，不修改历史。

### 4.2 ER 关系（草案）
```mermaid
erDiagram
    SCOPE ||--o{ MEMORY_ITEM : owns
    MEMORY_ITEM ||--o{ MEMORY_VERSION : has_versions
    MEMORY_ITEM ||--o{ EVIDENCE : supported_by
    MEMORY_VERSION ||--o{ EVIDENCE : evidence_for
    MEMORY_ITEM ||--o{ AUDIT_EVENT : audited_by
    MEMORY_ITEM }o--o| MEMORY_ITEM : supersedes
```

### 4.3 表字段草案

#### `memories`（逻辑记忆）
| 字段 | 类型 | 说明 / 约束 |
|---|---|---|
| `memory_id` | `text` PK | `mem_<12hex>` |
| `scope_type` / `scope_id` | `text` | user/session/agent/team；索引 |
| `memory_type` | `enum` | preference / fact / episodic / procedural（是否精简待 ADR） |
| `status` | `enum` | active / superseded / quarantined / forgotten |
| `current_version_id` | `text` FK | 当前版本 |
| `supersedes_id` | `text` FK null | 指向被取代的旧逻辑记忆 |
| `created_at` / `updated_at` | `timestamptz` | 时间 |

#### `memory_versions`（不可变版本）
| 字段 | 类型 | 说明 / 约束 |
|---|---|---|
| `version_id` | `text` PK | `ver_<12hex>` |
| `memory_id` | `text` FK | 所属逻辑记忆 |
| `version_no` | `int` | 同一记忆内递增；`UNIQUE(memory_id, version_no)` |
| `prev_version_id` | `text` FK null | 同逻辑记忆上一版本 |
| `content` | `text` | 记忆正文 |
| `structured` | `jsonb` | 槽位/键值，用于冲突判定 |
| `trust_level` | `enum` | T0–T3 |
| `confidence` | `float` null | [0,1]；无依据为 NULL |
| `observed_at` | `timestamptz` | 何时观察到/获知 |
| `valid_from` / `valid_to` | `timestamptz` null | 事实在现实中何时为真；NULL 语义见 §8.4 |
| `recorded_at` | `timestamptz` | 写入时间 |
| `embedding` | `vector(D)` | 模型与维度待 ADR；HNSW 索引 |
| `embedding_model` | `text` | 模型/版本，换模型需重建 |
| `metadata` | `jsonb` | 扩展字段，不放关键约束 |

#### `evidences`（证据）
| 字段 | 类型 | 说明 / 约束 |
|---|---|---|
| `evidence_id` | `text` PK | `ev_<12hex>` |
| `memory_id` / `version_id` | `text` FK | 证据支持的具体版本 |
| `source_type` | `enum` | user_message / assistant_message / tool_output / task_result / manual |
| `source_id` | `text` | 对话/工具调用/任务/消息 ID |
| `scope_type` / `scope_id` | `text` | 来源作用域 |
| `excerpt` | `text` | 支持记忆的原文片段（可截断） |
| `trust_level` | `enum` | 来源信任等级 |
| `observed_at` | `timestamptz` | 证据时间 |
| `content_hash` | `text` | 幂等与去重；`UNIQUE(source_type, source_id, content_hash)` 候选 |

#### `audit_events`（审计）
| 字段 | 类型 | 说明 |
|---|---|---|
| `audit_id` | `text` PK | `aud_<12hex>` |
| `event_type` | `enum/text` | ingest / decision / update / supersede / search / forget / rollback / quarantine / permission_denied |
| `actor` | `text` | 用户 / Agent / 系统 |
| `scope_type` / `scope_id` | `text` | 作用域 |
| `target_id` | `text` null | memory/version/evidence/job ID |
| `payload` | `jsonb` | 旧值/新值、策略命中、原因、级联清单 |
| `created_at` | `timestamptz` | append-only |

#### `scopes` / `ingest_jobs`（W2 细化）
- `scopes`：`scope_id`, `scope_type`, `owner`, `visibility`（private/shared）、`created_at`。是否需要独立表还是仅在 `memories` 建作用域索引：**Open（W2）**。
- `ingest_jobs`：`job_id`, `idempotency_key`, `payload_hash`, `status`（pending/running/succeeded/failed/dead）、`retry_count`, `error`, `created_at/updated_at`。

### 4.4 不变量（Invariants）

- **I1 无源不记**：每条可检索 active 记忆至少一条 evidence（manual 来源也必须有记录）。
- **I2 推断不冒充事实**：T3 `llm_inference` 不得在无标注情况下作为已确认事实注入；T2 工具输出需隔离/降权。
- **I3 不静默覆盖**：更新产生新版本；取代写 `supersedes_id`；旧状态可追溯。
- **I4 遗忘必级联**：目标版本/证据/派生摘要/关联/向量按清单处理；审计追加而非删除。
- **I5 scope 默认隔离**：默认检索不越 scope；私有 scope 拒绝跨 Agent 读取。
- **I6 幂等**：同一来源重复提交不产生重复记忆/任务。
- **I7 时间可区分**：`observed_at`（何时知道）与 `valid_from/valid_to`（何时为真）不混用。

---

## 5. 系统架构

### 5.1 分层
```mermaid
flowchart TB
    subgraph Access["接入层"]
      REST["REST API (FastAPI)"]
      MCP["MCP Server (stdio/HTTP)"]
      CLI["CLI / demo scripts"]
    end
    subgraph App["应用层"]
      ING["Ingestion / Extraction"]
      EVO["Conflict / Temporal / Version / explain"]
      RET["Hybrid Retrieval / RRF / Rerank / Packing"]
      GOV["Forget / Rollback / Trust / Scope / Audit"]
    end
    subgraph Infra["基础设施"]
      PG["PostgreSQL + pgvector"]
      RD["Redis"]
      WK["Worker (arq / Celery，待定)"]
      LLM["LLM / Embedding API"]
      OBS["Structured logs + OTel + Prometheus"]
    end
    REST --> ING & EVO & RET & GOV
    MCP --> ING & RET & GOV
    CLI --> REST
    ING --> WK --> LLM
    ING & EVO & RET & GOV --> PG
    RET --> LLM
    WK --> RD
    App --> OBS
```

### 5.2 模块职责与依赖规则

| 模块 | 责任 | 不负责 | 位置 |
|---|---|---|---|
| API | 路由、校验、错误映射、请求 ID | 业务规则、SQL | `src/memtrace/api/` |
| MCP Server | 工具契约与协议适配 | 重复业务实现 | `src/memtrace/mcp_server/` |
| Core | 领域模型、抽取/决策/检索/遗忘纯逻辑 | HTTP/MCP 细节、直接环境变量 | `src/memtrace/core/` |
| Store | SQL、事务、迁移、仓储 | 调 LLM、业务判定 | `src/memtrace/store/`、`migrations/` |
| LLM adapters | 模型调用、结构化输出、重试/限流、成本 | 业务决策 | `src/memtrace/llm/` |
| Workers | 异步任务、幂等、重试、失败记录 | 业务规则 | `src/memtrace/workers/` |
| Observability | 日志、指标、trace | 业务 | `src/memtrace/observability/` |

依赖方向：`api/mcp_server → core → store/llm`；`workers → core`；禁止 `store/llm → core` 反向依赖、禁止循环依赖、禁止模块直接读环境变量（统一 `config.py`）。

### 5.3 运行形态
- 单机 Docker Compose：`api` + `postgres(pgvector)` + `redis`；W3 加 `worker`。
- 本地开发：`docker compose up -d postgres redis`，`uv run uvicorn` 起 API。

### 5.4 技术栈（✅ 已定 / 💡 待定）

| 层 | 选型 | 状态 |
|---|---|---|
| 语言 | Python 3.12+，uv | ✅ 已定（对齐大厂 Agent JD；ADR-001） |
| Web | FastAPI + Pydantic v2 + Uvicorn | ✅ 已定 |
| 存储 | PostgreSQL 16 + pgvector；SQLAlchemy 2.0/asyncpg；Alembic | ✅ 已定（ADR-002） |
| 缓存/队列 | Redis；worker 选型 | 💡 草案：arq（W3 前定，ADR-010） |
| Embedding | BGE-M3 / 通义/百炼 / 兼容 API | Open（W2–W4） |
| Reranker | API 或本地 cross-encoder；MVP 可先 RRF 降级 | Open（W4–W5） |
| LLM | OpenAI 兼容（DeepSeek/Qwen 等）；抽取与 judge 分离 | ✅ 方向已定；具体模型 Open |
| 协议 | REST + MCP（Python SDK，stdio+HTTP） | ✅ 已定 |
| 接入示例 | LangGraph | Should，W9 |
| 评测 | 自建 harness + LLM-as-judge + pandas/matplotlib | ✅ 已定 |
| 可观测 | 结构化日志 + OpenTelemetry + Prometheus | ✅ 已定；细节 W11 |

---

## 6. 核心流程（草案）

### 6.1 写入：Ingest → Extract → Decide → Persist
1. API 接收 `source`（对话/工具/执行记录）与 payload；校验 scope 与幂等键。
2. 保存原始证据/任务状态（`ingest_jobs`），返回 `202 job_id`。
3. Worker 调用抽取 LLM（JSON Schema/Pydantic），得到候选记忆（类型、内容、槽位、时间、来源信任）。
4. 规则优先：槽位/相似度/哈希/时间 → 取相关旧记忆。
5. 决策 LLM（或规则）输出 `ADD / UPDATE / SUPERSEDE / NOOP / QUARANTINE`，附原因。
6. 一个事务内写 `memories` / `memory_versions` / `evidences` / `audit_events`，更新 job 状态。
7. 失败：重试退避；耗尽标 `failed/dead`，保留原始证据，不产生无源记忆。

### 6.2 检索：Search → Dense+BM25 → RRF → Rerank → Pack
1. 解析 query、scope、过滤（status=active、trust 下限、时间）。
2. dense top-N + BM25 top-N；向量失败降级 BM25，BM25 失败降级 dense（或报错，策略待 ADR-007）。
3. RRF 融合（k 草案 60）。
4. rerank（可选；超时降级 RRF，记录 `degraded`）。
5. 去重、按 token 预算裁剪，输出记忆 + `[source: evidence_id]` 引用 + meta。

### 6.3 更新/冲突
- 同槽位更新 → 新版本，旧版本保留（历史查询用）。
- 新事实取代旧事实 → 新逻辑记忆 + `supersedes_id`，旧记忆 superseded。
- 重复 → 合并证据或 NOOP（幂等）。
- 低信任与高信任冲突 → 不覆盖高信任；低信任可隔离。
- 无法判定 → 并存 + 标记冲突 + 可解释（策略矩阵见 §9.3，W6 冻结）。

### 6.4 遗忘/回滚
- 按 `memory_id` / `source_id` / `scope` 遗忘：先算级联清单 → 软删/硬删（条件待 ADR-006）→ 解除引用/派生数据 → 向量随行删除 → 追加审计。
- 回滚：选历史版本 → 用快照生成新版本 → 更新 current 指针 → 写审计 → 返回 diff。

### 6.5 隔离与整合
- `quarantine`：不可信/可疑记忆不进入正常检索；仅显式管理查询可见；支持恢复/回滚。
- Consolidation（可选）：会话结束后异步生成摘要/经验，引用原始 evidence；不做自动后台大规模调度。

---

## 7. 接口规格（草案，W3 冻结）

### 7.1 REST
| 方法 | 路径 | 用途 | 形态 |
|---|---|---|---|
| GET | `/health` | 存活检查 | 已实现（骨架） |
| POST | `/v1/ingest` | 提交对话/执行记录 | 202 + job_id（异步） |
| GET | `/v1/jobs/{job_id}` | 查询摄取任务 | 状态/错误/结果摘要 |
| POST | `/v1/search` | 混合检索 + 引用 + 打包 | 同步 |
| GET | `/v1/memories/{memory_id}` | 记忆详情（当前版本） | 同步 |
| GET | `/v1/memories/{memory_id}/explain` | 来源、版本、取代关系 | Must |
| POST | `/v1/forget` | 按记忆/来源/scope 遗忘 | 同步或异步（待定） |
| POST | `/v1/rollback` | 回滚到指定版本 | 同步 |
| GET | `/v1/audit` | 查询审计 | 同步，分页/过滤待定 |

### 7.2 核心响应草案
```json
{
  "items": [
    {
      "memory_id": "mem_...",
      "version_id": "ver_...",
      "content": "...",
      "score": 0.0,
      "trust_level": "T1",
      "sources": ["ev_..."],
      "valid_from": null,
      "valid_to": null
    }
  ],
  "meta": {"tokens": 0, "latency_ms": 0, "strategy": "hybrid+rrf", "degraded": false}
}
```

### 7.3 错误语义
统一信封 `{"error": {"code": "...", "message": "...", "request_id": "..."}}`：
- 400 `INVALID_REQUEST`
- 403 `SCOPE_FORBIDDEN`
- 404 `MEMORY_NOT_FOUND`
- 409 `IDEMPOTENCY_CONFLICT`
- 422 `SCHEMA_INVALID`
- 429 `RATE_LIMITED`
- 503 `LLM_UNAVAILABLE` / `RERANK_DEGRADED`

### 7.4 MCP 工具（Must）
| 工具 | 参数草案 | 返回草案 |
|---|---|---|
| `memory_add` | content/messages + scope + source | memory_ids + status |
| `memory_search` | query + scope + top_k + token_budget | items + sources + meta |
| `memory_forget` | memory_id/source_id/scope | 级联清单/计数 |
| `memory_explain` | memory_id | 证据 + 版本链 + 审计摘要 |

传输：stdio + HTTP；兼容规则：v1 冻结后破坏性改动升版本并写 ADR。

---

## 8. 存储与检索设计（草案）

### 8.1 索引与迁移
- 迁移：Alembic；W2 初始化。
- `memories`：`(scope_type, scope_id, status)` B-tree；`supersedes_id`；`current_version_id`。
- `memory_versions`：`UNIQUE(memory_id, version_no)`；`(memory_type, status?)`（状态在 memories）；时间索引；`embedding` HNSW（`vector_cosine_ops`，参数待 spike）。
- `evidences`：`(memory_id, version_id)`；`(source_type, source_id)`；hash 幂等。
- `audit_events`：`(scope_type, scope_id, created_at)`。
- BM25：Postgres FTS + 中文分词（zhparser/pg_bigm）或应用层 jieba + rank_bm25 —— **Open，W4 对比后写 ADR**。

### 8.2 Embedding
- 模型/维度/归一化/距离函数：**Open（W2–W4）**；版本字段必须存；换模型重建索引；结果缓存。

### 8.3 混合检索参数（草案）
- `N_dense`, `N_sparse`, 阈值、RRF k=60、rerank top、最终 top_k、token 预算：W5 检索实验后定并写 ADR-007。
- 输出必须附 evidence 引用；rerank 关闭/失败时显式 `degraded=true`。

### 8.4 时间语义
- 存 UTC；`observed_at` = 何时知道，`recorded_at` = 何时写入，`valid_from/valid_to` = 事实何时为真。
- "当前有效"：`valid_from <= now` 且 (`valid_to IS NULL` 或 `now < valid_to`)；两个 NULL 的具体语义在 W6 定稿。
- 查询"上周三"需时间归一化；错误时返回无法判断/澄清，不编造。

### 8.5 事务与幂等
- 决策写入一个事务；并发更新用 `version_no` 唯一约束 + 行锁/乐观策略；幂等键 `source_type + source_id + content_hash`（最终 W3 定）。

---

## 9. 记忆演化与安全治理（草案，W6–W8 冻结）

### 9.1 写入策略
- 记：显式偏好/约束、用户事实、重要事件、纠正/改口、任务经验/成功模板。
- 不记：寒暄、一次性查询、模型猜测（T3 仅线索）、敏感信息（脱敏/拒绝规则待定）。

### 9.2 信任等级
| 等级 | 来源 | 默认行为 |
|---|---|---|
| T0 | `explicit_user` 用户显式声明/更正 | 可作 active 事实；可覆盖低信任 |
| T1 | `user_turn` 用户对话 | 正常写入；重要冲突保留版本 |
| T2 | `tool_output` 工具/外部返回 | 不自动升格为"用户事实"；注入风险筛查；可隔离 |
| T3 | `llm_inference` 模型推断 | 仅线索/摘要；带标注与降权，不冒充证据 |

### 9.3 冲突矩阵（草案）
| 场景 | 动作 | 旧记忆状态 |
|---|---|---|
| 同槽位偏好改口 | 同逻辑记忆新版本 | 旧版本保留（历史可查），当前指针更新 |
| 新事实取代旧事实 | 新逻辑记忆 + supersedes | 旧逻辑记忆 superseded |
| 重复信息 | 合并证据 / NOOP | 不重复建记忆 |
| 低信任 vs 高信任 | 不覆盖高信任；低信任隔离/并存 | 按 trust 处理 |
| 无法判定 | 并存 + conflict 标记 + 可解释 | 都保留，默认检索策略待定 |

### 9.4 遗忘与回滚
- 级联清单：evidences → memory_versions → memories → 派生摘要/关联（如后续引入）→ 向量随行 → 追加审计。
- 软删/硬删：软删默认；硬删仅管理请求且满足审计保留策略（W8 定）。
- 验证：API/search 不可见 + 无悬挂引用 + 删除证明（计数/哈希清单）。

### 9.5 作用域与权限（草案）
- `user`：用户私有；`session`：会话私有；`agent`：Agent 私有；`team`：团队共享池。
- 默认检索不跨 scope；共享需显式参数与权限；越权返回 403 并审计。
- 是否做 scope 管理 API：**Open（W8）**。

### 9.6 威胁模型（草案）
| 威胁 | 对策 | 验证 |
|---|---|---|
| 记忆投毒 | T2/T3 不自动升格；写入扫描；召回标注来源；按来源回滚 | 投毒→定位→回滚场景（Should） |
| 跨 scope 泄露 | 默认隔离 + 权限校验 | 越权单测 |
| 遗忘不彻底 | 级联清单 + 删除证明 + 审计 | 遗忘合规率 |
| PII 入库 | 抽取前后脱敏/拒绝策略 | 脱敏单测 |

---

## 10. 评测方案（Must，详细见 [`eval/evaluation-plan.md`](eval/evaluation-plan.md)）

- **问题**：更准吗？更省吗？改口/时间/冲突答得对吗？遗忘/隔离生效吗？代价多少？
- **主评测**：LoCoMo（全量或分层 200–400 题，W7 定）。
- **第二基准**：LongMemEval ≤100 题或 MemoryAgentBench（Should，W10 定）。
- **自建治理集**：20–40 条改口/时间/矛盾/删除/投毒/越权场景（Must）。
- **基线**：No-memory / Full-context / Naive vector / BM25 / MemTrace；mem0 OSS 可选。
- **指标**：QA 准确率、分组准确率、Evidence Recall@k、tokens/query、费用/题、p50/p95、遗忘合规率、回滚成功率、越权拒绝率。
- **协议**：judge 固定版本+prompt，人工校准 30–50 条，盲评；每方法 3 次取中位数+方差；同模型/同预算/同 judge；消融；一键复现。
- **目标成本**：全程 < 200 元（W7 小样本后校准预算）。

---

## 11. 可观测性、配置与部署（W1–W11 逐步落地）

### 11.1 日志与请求 ID
- 结构化 JSON；字段：`ts/level/event/trace_id/scope_type/scope_id/memory_id/latency_ms/tokens/error`。
- 中间件读取/生成 `X-Request-ID`，写入 contextvar，响应头回传；禁止打印密钥与完整 PII。

### 11.2 指标与 trace
- 指标：ingest jobs、抽取 token、检索各阶段耗时、检索结果数、forget 级联行数、quarantine 数。
- Span：`ingest→extract→decide→persist`；`search→dense/bm25→rrf→rerank→pack`。

### 11.3 配置与部署
- 配置：`.env.example` + `pydantic-settings`；密钥不入库。
- 部署：`docker-compose.yml`（api/postgres+pgvector/redis；W3 加 worker）；数据卷；健康检查。

---

## 12. 非功能需求（目标值待评测校准）

| 类别 | 要求 |
|---|---|
| 性能 | 检索 p95 目标 < 300ms（不含 LLM 生成）；写入 API 异步 |
| 可靠性 | 幂等、重试退避、失败任务可查、不产生无源记忆、迁移可回滚 |
| 成本 | 抽取/评测缓存；单次检索 token 上限；评测总预算 < 200 元 |
| 安全 | scope 隔离、trust/quarantine、PII 脱敏、审计 append-only、级联遗忘 |
| 可维护性 | 单测+集成测试+CI；类型标注+ruff+mypy；ADR 记录取舍 |
| 可移植性 | Postgres+pgvector、Redis、OpenAI 兼容 API；Docker 一键起 |
| 可复现性 | 固定模型版本/日期/随机性；原始输出与脚本存档 |

---

## 13. 里程碑与交付


先完成服务与数据模型，再实现记忆写入、检索、溯源和治理，最后开展评测并发布。

---

## 14. 风险与开放问题

### 14.1 风险
| 风险 | 概率 | 影响 | 应对 |
|---|---|---|---|
| 范围膨胀/完美主义 | 高 | 高 | 非目标 + Must/Should/Won't；每周 review；W14 缓冲 |
| 评测噪声/judge 偏差 | 中 | 高 | 固定 judge/prompt；人工校准；3 次中位数+方差；报告局限 |
| 抽取错误/幻觉入库 | 高 | 中 | 结构化校验+证据+不静默覆盖+回滚 |
| API 成本超预算 | 中 | 中 | 小样本先行；缓存；预算表 |
| Python 工程化返工 | 中 | 中 | W1 限时补课+骨架+测试先行 |
| 遗忘级联漏数据 | 中 | 高 | 级联清单+专项测试+删除证明 |

### 14.2 开放问题
| # | 问题 | 决策时间 | 当前倾向 |
|---|---|---|---|
| Q1 | 版本模型：逻辑记忆+版本行（本草案） | W2 | 采用草案，ADR-003 |
| Q2 | 中文 BM25：PG FTS 分词 vs 应用层 jieba+rank_bm25 | W4 | 小实验对比 |
| Q3 | rerank API vs 本地 vs 先 RRF 降级 | W4–W5 | 先接口化，可降级 |
| Q4 | embedding 模型/维度 | W2–W4 | BGE-M3 / 通义候选 |
| Q5 | worker：arq / Celery / Dramatiq | W3 | arq |
| Q6 | scope 管理 API vs 配置 | W8 | 最小 API |
| Q7 | 规则优先 vs LLM 决策边界 | W3 | 规则优先+LLM 兜底 |
| Q8 | LoCoMo 最终子集与预算 | W7 | round1 后定 |
| Q9 | 是否引入 entities/relations 表 | W2 | 暂不 |
| Q10 | 第二基准选哪个 | W10 | 按缺口选 |

---

## 15. ADR 索引

见 [`adr/README.md`](adr/README.md)。当前 ADR-001/002 已 Accepted，其余随周推进。

---

## 16. 变更记录

| 版本 | 日期 | 变更 | 作者 |
|---|---|---|---|
| v0.0 | 2026-12-18 | 初始化设计模板与章节骨架 | 123xcx321 |
| v0.1 | 2026-12-19 | 填入项目定位、非目标、领域模型草案、架构、流程、接口/治理/评测草案；明确 Must 不砍与 W0–W14 计划 | 123xcx321 |
| v0.1.1 | 2026-12-19 | W1 工程底座落地：结构化 JSON 日志、请求 ID 中间件、统一错误信封、Compose、CI、单测与 Docker 集成测试骨架 | 123xcx321 |
