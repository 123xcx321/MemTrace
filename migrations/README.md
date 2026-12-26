# migrations/ —— 数据库迁移（Alembic）

> 从 W2 开始使用。规划目录结构（初始化 Alembic 时生成）：

```
migrations/
├── env.py
├── script.py.mako
└── versions/
    └── 0001_initial_schema.py
```

## 规则

1. 每个 schema 变更一个 revision；提交前本地升级/回滚各跑一次（`alembic upgrade head` / `alembic downgrade -1`）。
2. 表/字段命名与 `docs/design.md` §4、§8 一致；改字段必须同步改设计文档并记 ADR（若影响契约）。
3. 迁移脚本不写业务逻辑、不调用 LLM/网络；数据迁移用单独脚本放 `scripts/`。
4. 初始表（W2 计划）：`scopes`（如需）、`memories`、`evidences`、`memory_versions`、`audit_events`、`ingest_jobs`。
