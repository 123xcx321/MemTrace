.PHONY: install lint format type test check up down logs

# 安装全部本地开发依赖
install:
	uv sync --extra dev --extra worker --extra mcp --extra eval

lint:
	uv run ruff check .
	uv run ruff format --check .

format:
	uv run ruff format .
	uv run ruff check --fix .

type:
	uv run mypy src

test:
	uv run pytest

check: lint type test

# 启动基础设施 + API（后台）
up:
	docker compose up -d --build

down:
	docker compose down

logs:
	docker compose logs -f api
