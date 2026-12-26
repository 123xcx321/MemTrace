# scripts/ —— 一次性脚本与演示脚本

| 脚本（规划） | 用途 | 计划周 |
|---|---|---|
| `seed_demo.py` | 写入 100 条演示记忆（embedding + pgvector 冒烟） | W2 |
| `demo_ingest.py` | 喂 5 段模拟对话走写入流水线（抽取→决策→写库） | W3 |
| `demo_search.py` | 演示混合检索 + 引用输出 | W5 |
| `demo_evolution.py` | 演示改口/过期/冲突 + `explain` | W6 |
| `demo_governance.py` | 演示遗忘级联、回滚、隔离、投毒回滚 | W8 |

## 约定

- 只通过公开 API/模块调用；不复制业务逻辑。
- 脚本需在 README 中被引用，并能被项目演示视频直接使用。
- 真实密钥走 `.env`，不硬编码。
