# MemTrace（工作代号）

> **给 AI Agent 的可溯源长期记忆服务** —— 让 Agent 跨会话记得住、改得对、忘得干净、效果可评测。
> 当前已实现健康检查、请求 ID、结构化日志、统一错误响应和记忆输入校验。POST /memories 回显校验结果，尚未持久化。

[![CI](https://github.com/123xcx321/MemTrace/actions/workflows/ci.yml/badge.svg)](https://github.com/123xcx321/MemTrace/actions/workflows/ci.yml)

---

## 项目目标

大模型 API 本身没有记忆：每次对话从零开始。把所有历史塞进上下文又贵、装不下、还会被噪声淹没。**MemTrace** 计划提供独立的长期记忆服务（REST + MCP），面向个人助手与多 Agent 系统：

- **记得有依据**：每条记忆都带来源（哪轮对话 / 哪个工具 / 哪个 Agent）、时间、置信度与版本链，可以 `explain` "为什么我记得这条"。
- **改得对**：用户改口、信息过期、事实矛盾时，保留版本而不是静默覆盖；区分"现在是什么"与"过去说过什么"。
- **忘得干净**：支持按来源级联遗忘、版本回滚、不可信来源隔离（quarantine）与审计。
- **多 Agent 共享与隔离**：按 user / session / agent / team 作用域管理私有池与共享池。
- **效果可评测**：在公开基准（LoCoMo 主评测）上与无记忆、全量上下文、朴素向量、BM25 等基线做可复现对比，报告准确率、token、延迟与成本。

> 完整问题定义、非目标、领域模型与接口模板见 **[docs/design.md](docs/design.md)**。
> 当前所有 `【待填】` 与未勾选项都是待完成工作，**不要当成已完成能力**。

## 快速开始（当前骨架可运行）

前置：Python 3.12+、[uv](https://docs.astral.sh/uv/)、Docker + Docker Compose。

```bash
git clone https://github.com/123xcx321/MemTrace.git
cd MemTrace

# 1) 安装依赖（开发 + 可选依赖）
uv sync --extra dev

# 2) 配置环境变量（首次）
cp .env.example .env        # Windows PowerShell: Copy-Item .env.example .env

# 3) 启动基础设施（Postgres+pgvector、Redis）
docker compose up -d postgres redis

# 4) 本地运行 API
uv run uvicorn memtrace.main:app --reload --port 8000
# 浏览器/curl 访问 http://127.0.0.1:8000/health

# 5) 测试（当前：健康检查、错误信封；基础设施集成测试默认跳过）
uv run pytest

# 如需 Docker 集成冒烟测试（Postgres/pgvector + Redis；需 Docker daemon 运行）
# macOS/Linux:
RUN_INTEGRATION=1 uv run pytest -m integration
# Windows PowerShell:
# $env:RUN_INTEGRATION="1"; uv run pytest -m integration

# 或者：全部用 Compose 起（API + Postgres + Redis）
docker compose up --build
```

> 备注：数据库迁移（Alembic）、worker、评测脚本等在 W2 之后逐步加入；本 README 会随进度更新。

### 使用 Anaconda / Conda（替代 uv 的方案）

Anaconda 是 Python 发行版和环境管理器，uv 是项目依赖管理器；你可以用 conda 创建独立环境，再用 pip 安装本项目。**不要把项目依赖装进 Anaconda 的 base 环境。**

```powershell
# 1) 新建并激活独立环境（Python 3.12 与项目要求兼容）
conda create -n memtrace python=3.12 -y
conda activate memtrace

# 2) 进入项目并安装（可编辑安装，改 src/ 代码立即生效）
cd MemTrace
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"

# 3) 运行测试 / API
python -m pytest -vv
python -m uvicorn memtrace.main:app --reload --port 8000
```

注意：

- 项目里已有一个 uv 创建的 `.venv/`（被 Git 忽略）。使用 conda 时不用管它；**不要同时用 `uv run` 和 conda 的 `python`，否则会混用两套环境**。
- 用 conda 时，所有命令都用 `python -m ...`，并先确认 `python -c "import sys; print(sys.executable)"` 指向 `Anaconda3\envs\memtrace`。
- `pip install -e ".[dev]"` 按 `pyproject.toml` 的版本约束安装，不会严格使用 `uv.lock` 的锁定版本；学习阶段足够。若要严格复现锁定版本，继续用 uv 方案。
- PyCharm / VS Code 里把解释器选为 conda 的 `memtrace` 环境即可。
- Docker 集成测试仍需 Docker daemon：PowerShell 中 `$env:RUN_INTEGRATION="1"; python -m pytest -m integration -vv`。

## 仓库结构

```
agent记忆项目/
├── README.md                  # 本页
├── pyproject.toml             # 依赖与工具配置（uv / ruff / mypy / pytest）
├── Dockerfile / docker-compose.yml
├── Makefile                   # 常用命令（install / lint / test / up）
├── .env.example               # 环境变量样例（真实 .env 不入库）
├── .github/workflows/ci.yml   # CI：ruff + mypy + pytest
├── src/memtrace/
│   ├── main.py                # FastAPI 入口（当前仅 /health）
│   ├── config.py              # 配置（pydantic-settings）
│   ├── api/                   # HTTP 路由（W2+）
│   ├── core/                  # 领域模型与业务逻辑（抽取/冲突/检索/遗忘）
│   ├── store/                 # Postgres + pgvector 仓储层
│   ├── llm/                   # LLM / embedding 适配与 prompt
│   ├── mcp_server/            # MCP Server（W9）
│   ├── workers/               # 异步摄取 worker（W3）
│   └── observability/         # 日志 / 指标 / trace
├── migrations/                # Alembic 迁移（W2）
├── tests/
│   ├── unit/                  # 单元测试
│   └── integration/           # 集成测试（Testcontainers / compose）
├── eval/                      # 评测：datasets / runners / baselines / reports
├── examples/                  # MCP 客户端与 LangGraph 接入示例
├── scripts/                   # 演示与一次性脚本
└── docs/
    ├── design.md              # ★ 设计文档模板（填写中，W2 冻结）
    ├── adr/                   # 架构决策记录（模板 + 索引）
    ├── eval/evaluation-plan.md# ★ 评测执行模板
    ├── architecture/          # ER/时序/部署图（Mermaid）
    └── research/              # 论文/仓库阅读笔记模板
```

## 文档地图

| 我想…… | 看哪里 |
|---|---|
| 知道项目要做什么、不做什么、怎么设计 | [docs/design.md](docs/design.md) |
| 记录一个技术取舍 | [docs/adr/README.md](docs/adr/README.md) · [模板](docs/adr/0000-template.md) |
| 知道评测怎么跑、指标怎么定义 | [docs/eval/evaluation-plan.md](docs/eval/evaluation-plan.md) |
| 看代码从哪进 | `src/memtrace/`；子目录说明见 `docs/architecture/` |

## 许可

待定（建议在 v1.0 发布前选 MIT 或 Apache-2.0，并在 README 顶部补充）。
