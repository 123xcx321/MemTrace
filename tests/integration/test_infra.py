"""Docker-backed smoke tests for PostgreSQL/pgvector and Redis.

These tests are skipped by default. To run them locally (Docker required):

    RUN_INTEGRATION=1 uv run pytest -m integration
"""

from __future__ import annotations

import asyncio
import os

import asyncpg
import pytest
import redis
from testcontainers.core.container import DockerContainer
from testcontainers.core.waiting_utils import wait_for_logs

pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(
        os.getenv("RUN_INTEGRATION") != "1",
        reason="set RUN_INTEGRATION=1 and ensure Docker is running",
    ),
]


def test_pgvector_extension_is_available() -> None:
    container = DockerContainer("pgvector/pgvector:pg16")
    container.with_exposed_ports(5432)
    container.with_env("POSTGRES_USER", "memtrace")
    container.with_env("POSTGRES_PASSWORD", "memtrace")
    container.with_env("POSTGRES_DB", "memtrace")
    container.start()
    try:
        wait_for_logs(container, "database system is ready to accept connections")
        host = container.get_container_host_ip()
        port = int(container.get_exposed_port(5432))

        async def check() -> None:
            connection = await asyncpg.connect(
                host=host,
                port=port,
                user="memtrace",
                password="memtrace",
                database="memtrace",
            )
            try:
                version = await connection.fetchval(
                    "SELECT extversion FROM pg_extension WHERE extname = 'vector'"
                )
                assert version is not None
            finally:
                await connection.close()

        asyncio.run(check())
    finally:
        container.stop()


def test_redis_ping() -> None:
    container = DockerContainer("redis:7-alpine")
    container.with_exposed_ports(6379)
    container.start()
    try:
        wait_for_logs(container, "Ready to accept connections")
        client = redis.Redis(
            host=container.get_container_host_ip(),
            port=int(container.get_exposed_port(6379)),
            decode_responses=True,
        )
        assert client.ping() is True
    finally:
        container.stop()
