"""FastAPI application entry point for MemTrace.

Application factory and operational endpoints. See docs/design.md.
"""

from fastapi import FastAPI, Request

from memtrace import __version__
from memtrace.api.errors import install_error_handlers
from memtrace.api.memories import router as memories_router
from memtrace.api.middleware import RequestIdMiddleware
from memtrace.config import get_settings
from memtrace.observability.logging import configure_logging


def create_app() -> FastAPI:
    """Application factory."""
    settings = get_settings()
    configure_logging(settings.log_level)

    app = FastAPI(
        title="MemTrace",
        description="Provenance-aware long-term memory service for multi-agent systems",
        version=__version__,
    )
    app.add_middleware(RequestIdMiddleware)
    install_error_handlers(app)
    app.include_router(memories_router)

    @app.get("/health", tags=["ops"])
    async def health(request: Request) -> dict[str, str]:
        return {
            "status": "ok",
            "version": __version__,
            "request_id": request.state.request_id,
        }

    @app.get("/hello", tags=["ops"])
    async def hello(request: Request) -> dict[str, str]:
        return {"message": "Hello World", "request_id": request.state.request_id}

    return app


app = create_app()
