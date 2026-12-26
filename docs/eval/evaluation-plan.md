# MemTrace 评测执行方案（模板，W10 前填完）

> 定位：`docs/design.md` §10 的详细执行版。**评测是 Must（M9），任何情况下不砍。**
> 规则：口径先定死再跑正式评测（W10 定稿后，除 bug 外不改指标定义；改动需 ADR-008 更新）。
> 填表说明：`【待填】` 必须在 W10 小样本 round1 前确定；`💡` 为草案建议。

---

## 1. 评测要回答的问题

| 编号 | 问题 | 对应实验 | 主要指标 |
|---|---|---|---|
| Q1 | 相比无记忆与全量上下文，MemTrace 是否更准/更省？ | E1 主对比 | 准确率、tokens/query、成本 |
| Q2 | 相比朴素向量 RAG / BM25，混合检索+治理带来多少增益？ | E1 / E3 消融 | 准确率、Evidence Recall@k |
| Q3 | 改口/时间/冲突这类演化问题是否答对？ | E2 分组分析 | 知识更新/时间子集准确率 |
| Q4 | 遗忘/回滚/隔离是否真实生效？ | E4 安全治理实验 | 遗忘合规率、回滚成功率、越权拒绝率 |
| Q5 | 代价是多少？ | E1 / 压测 | tokens/query、p50/p95 延迟、费用 |

---

## 2. 评测对象与版本冻结

| 项 | 内容 |
|---|---|
| 被测系统版本 | git commit `<待填>`；API/MCP 版本 `<待填>` |
| 运行日期 | 【待填】 |
| 模型（抽取/生成） | provider + 精确模型名 + 版本/快照：【待填】 |
| Embedding 模型 / 维度 | 【待填】 |
| Reranker | 【待填：模型或"关闭（降级为 RRF）"】 |
| Judge 模型 | 【待填：与生成/抽取不同家族优先】 |
| 关键参数 | temperature=【待填】；top_k；RRF k；token 预算；trust 过滤阈值 |
| 价格表 | 输入/输出单价 + 取价日期【待填】 |

> 注意：同一实验里所有方法必须用相同生成模型、相同上下文 token 预算、相同 judge。

---

## 3. 数据集与子集

| 用途 | 基准 | 版本/下载 | 子集与抽样方法 | 题量 | 说明 |
|---|---|---|---|---|---|
| 主评测（Must） | LoCoMo | https://github.com/snap-research/locomo | 【待填：全量 / 按题型分层抽样】 | 【待填：200–400 或全量】 | QA 为主；记录 question category 用于分组 |
| 第二基准（Should） | LongMemEval | https://github.com/xiaowu0162/LongMemEval | 【待填：≤100 题；优先 knowledge-update / temporal-reasoning / abstention】 | 【待填】 | 需统一 judge 口径 |
| 备选（Should） | MemoryAgentBench | https://github.com/HUST-AI-HYZ/MemoryAgentBench | 【待填】 | 【待填】 | 关注 CR（冲突消解）子集 |
| 自建治理集（Must） | 内部场景集 | `eval/datasets/scenarios/`（W8 产出） | 20–40 条：改口、过期、矛盾、删除、投毒、越权 | 【待填】 | 规则断言为主，不用 LLM judge |

**数据卫生**：
- 原始数据集不进 git（`.gitignore`）；用 `eval/datasets/README.md` 记录下载命令与版本。
- 固定抽样种子，抽样结果文件（question id 列表）随报告提交。
- 公开基准的样例不得用于 prompt 调参，避免污染；调参只在自己 dev 小集/自建集上做。

---

## 4. 基线

| 基线 | 定义 | 上下文预算 | 备注 |
|---|---|---|---|
| No-memory | 只给当前问题，不给历史 | 0 | 下限 |
| Full-context | 检索/截断后把所有可用历史塞入 prompt | 尽量填满上限 | 证明"更省/更准"的对照 |
| Naive vector RAG | 历史切块 + embedding top-k | 同预算 | 证明不是向量库套壳 |
| BM25-only | 关键词检索 top-k | 同预算 | 检索对照 |
| **MemTrace** | hybrid + 过滤 + 版本/信任/时间 + 打包 | 同预算 | 主角 |
| mem0 OSS（可选） | 同模型、默认/调优配置、记录版本 | 同预算 | 要注明版本/配置/日期，不拿弱配置刷分 |

---

## 5. 指标定义

| 指标 | 精确定义（公式/判定） | 数据来源 | 目标/预期 | 备注 |
|---|---|---|---|---|
| QA 准确率 | judge 输出 correct∈{0,1} 的均值；judge prompt 文件 `【待填路径】` | judge 评分表 | 【待填】 | 主指标；报告二项置信区间或题目级 bootstrap |
| 分组准确率 | 按题型（single-hop / multi-hop / temporal / knowledge-update / preference / abstention 等）分别统计 | 同上 | 【待填】 | 用来讲"增益来自哪里" |
| Evidence Recall@k | 标准 evidence 证据 id/片段是否出现在 top-k 检索结果或注入上下文的来源中 | 检索日志 | 【待填】 | 只看检索层，不经 judge |
| 每查询 token | 注入上下文的记忆/引用 token + prompt 固定开销（分列）；用 model tokenizer 计数 | 服务端记录 | 【待填】 | 与 Full-context 对比 |
| 每查询费用（元/题） | token × 单价（记录输入/输出单价与日期）+ embedding/rerank 费用 | 脚本汇总 | 【待填】 | 只算被测系统侧；judge 费用单列 |
| 检索延迟 p50/p95 | 服务端 `/search` 耗时（不含 LLM 生成），ms | 压测/埋点 | 【待填】 | 报告机器配置与并发数 |
| 知识更新正确率 | 改口/覆盖类问题的准确率 | 分组结果 | 【待填】 | 关键卖点 |
| 时间推理正确率 | 时间类问题准确率 | 分组结果 | 【待填】 | 关键卖点 |
| 遗忘合规率 | 执行 forget 后，目标记忆及其派生数据在检索/API/DB 中不可见的比例 | E4 场景脚本 | 【待填】 | 规则断言，需逐项清单 |
| 回滚成功率 | 执行 rollback 后，原可检索内容/状态恢复正确的比例 | E4 | 【待填】 | 需校验版本链与审计 |
| 投毒回滚成功率 | 注入→隔离/删除→污染消失的比例 | E4 | 【待填】 | 自建攻击脚本 |
| 越权拒绝率 | 跨 scope 未授权访问被拒绝的比例 | 单测+E4 | 【待填】 | 必须 100% |

---

## 6. LLM-as-judge 设计（必填）

| 项 | 约定 |
|---|---|
| Judge 模型 | 【待填；版本/日期；建议与抽取/生成不同家族】 |
| Judge prompt | 存 `eval/runners/judge_prompt_v1.md`（或 .py 常量）；版本号写进报告；含输出 JSON Schema（`{"correct": bool, "reason": "..."}`） |
| 输入格式 | 问题 + 参考答案 + 被测回答（必要时附引用证据）；**不暴露方法名**（盲评） |
| 偏差控制 | 比较型问题交换 A/B 顺序；避免看长度打分；单题独立判；不允许 judge 调工具 |
| 人工校准 | 随机抽 30–50 题，人工标 correct，与 judge 比较一致率、记录混淆矩阵；一致率 <【待填阈值如 80%】→ 改 prompt/换 judge |
| 一致性 | 同一题 judge 多次或不同家族双 judge（可选）：记录一致率；冲突时人工裁决 |
| 缓存 | 以 `(judge_model, prompt_version, question_id, answer_hash)` 为键缓存结果；原始输出存盘 |

> 偏差参考：LLM-as-a-judge 的位置偏差/冗长偏好/自我偏好（arXiv:2306.05685）。

---

## 7. 实验矩阵（要跑什么）

| 实验 | 目的 | 数据集 | 方法 | 重复 | 产出 |
|---|---|---|---|---|---|
| E1 主对比 | 证明整体有效 | LoCoMo 子集 + 自建治理集 | No-memory / Full-context / Naive vector / BM25 / MemTrace | 3 次 | 主结果表 + 图 |
| E2 分组分析 | 增益来自哪类题 | LoCoMo 分组 | MemTrace vs Full-context vs Naive vector | 3 次 | 分组柱状图 |
| E3 消融 | 模块贡献 | LoCoMo 子集 | MemTrace 去掉：BM25 / dense / rerank / 时间+信任过滤 / 版本治理（若可关） | 3 次 | 消融表 |
| E4 治理与安全 | 遗忘/回滚/隔离/投毒是否真生效 | 自建 20–40 场景 | MemTrace（执行 forget/rollback/quarantine/越权请求） | 1–3 次 | 合规/成功率表 + 证据 |
| E5 性能与成本 | 延迟/吞吐/费用 | 合成请求或历史查询回放（≥200 次） | Locust/k6 压测 `/search`；不同并发 1/5/10 | 3 次 | p50/p95/吞吐/成本 |
| E6 第二基准（Should） | 泛化到另一类能力 | LongMemEval 子集 或 MemoryAgentBench | No-memory / Full-context / 向量 / BM25 / MemTrace | 3 次 | 补充结果表 |

**为什么 3 次**：LLM 输出与检索排序（近似/非确定）都有波动；报中位数 + 极差/标准差/方差，避免单次幸运值。若某指标确定性（如规则断言），说明"确定性"可只报 1 次。

---

## 8. 公平性检查清单（跑正式评测前逐项打勾）

- [ ] 所有方法使用同一生成模型与版本、同一温度/系统提示（除记忆注入部分）
- [ ] 所有方法同一上下文 token 预算（按同一 tokenizer 计数）
- [ ] 所有方法同一 judge、同一 prompt 版本、同一输入模板（方法名匿名）
- [ ] 所有方法同一评测题目 id 列表（保存抽样文件）
- [ ] 同一价格表与日期；embedding/rerank 费用计入
- [ ] 超时/限流处理一致；失败题计入并单独报告失败率
- [ ] 调参只在 dev/自建集，不碰 test 题目
- [ ] 缓存与重跑：缓存键包含模型版本与 prompt 版本
- [ ] 原始输出、评分、统计脚本、随机种子全部存档

---

## 9. 成本预算

| 项 | 估算方式 | 预算 | 实际 |
|---|---|---|---|
| LoCoMo 主评测（5 方法 × 3 次） | 题量 × 每题 token × 单价 | 【待填】元 | 待记 |
| Judge 调用 | 题量 × 方法 × 次数 × judge 单价 | 【待填】元 | 待记 |
| 抽取/建库 | 对话轮数 × 每轮抽取 token | 【待填】元 | 待记 |
| 第二基准（Should） | 【待填】 | 【待填】元 | 待记 |
| 合计上限 | — | **【待填；建议 ≤200 元】** | |

> 先跑 30–50 题 round1 估实际单价，再决定最终子集大小；必须先填入本表再开跑。

---

## 10. 结果表模板（填完放 `eval/reports/final.md`）

### 10.1 主结果（E1）
| 方法 | 准确率（中位数 ± 方差/极差） | Evidence Recall@k | tokens/query | 费用/题 | p95 延迟(ms) | 失败率 |
|---|---|---|---|---|---|---|
| No-memory | | | | | | |
| Full-context | | | | | | |
| Naive vector | | | | | | |
| BM25-only | | | | | | |
| **MemTrace** | | | | | | |
| mem0 OSS（可选） | | | | | | |

### 10.2 分组准确率（E2）
| 方法 | single-hop | multi-hop | temporal | knowledge-update | preference | abstention |
|---|---|---|---|---|---|---|
| Full-context | | | | | | |
| Naive vector | | | | | | |
| **MemTrace** | | | | | | |

### 10.3 消融（E3）
| 配置 | 准确率 | Δ vs 完整版 | tokens/query | 结论 |
|---|---|---|---|---|
| MemTrace 完整版 | | — | | |
| - BM25 | | | | |
| - dense | | | | |
| - rerank | | | | |
| - 时间/信任过滤 | | | | |
| - 版本治理 | | | | |

### 10.4 治理与安全（E4）
| 用例 | 期望 | 实际 | 通过？ | 证据（日志/脚本输出） |
|---|---|---|---|---|
| 按来源遗忘（含派生摘要/向量） | 全部不可检索 | | | |
| 遗忘后审计仍可查 | 审计有记录 | | | |
| 回滚到旧版本 | 恢复可检索、生成新版本 | | | |
| 跨 scope 越权读取 | 403 拒绝 | | | |
| 投毒记忆隔离 | 不进入正常检索 | | | |
| 投毒后按来源回滚 | 污染消失 | | | |

### 10.5 错误分类（top bad cases）
| 类别 | 例子（题号/场景） | 数量/占比 | 根因假设 | 改进动作 |
|---|---|---|---|---|
| 检索漏召回 | | | | |
| 检索错召回（含过期/低信任） | | | | |
| 抽取遗漏/抽错 | | | | |
| 冲突判定错 | | | | |
| 时间解析错 | | | | |
| 生成/格式问题 | | | | |
| judge 误判 | | | | |

---

## 11. 复现说明（最终报告必须包含）

- 环境：OS、Python 版本、依赖锁文件、Docker 镜像 tag、git commit。
- 数据集：版本/下载日期/抽样文件路径/题量。
- 模型：抽取/生成/judge/embedding/rerank 的名字、版本/快照、价格日期。
- 命令：`【一键跑评测命令】`（例：`uv run python -m eval.runners.run_benchmark --config eval/configs/final.yaml`）。
- 产物：`eval/reports/final.md`、图表、原始结果（jsonl/csv，可放 git 或 release）、judge 原始输出。
- 已知局限：样本量、benchmark 本身局限、单语言、LLM judge 偏差、成本/延迟机器差异。
