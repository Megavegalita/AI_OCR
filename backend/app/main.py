"""FastAPI application entry point."""

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1 import health, invoices, system, tasks, benchmark, benchmark
from app.config import get_settings

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan events."""
    # Startup
    yield
    # Shutdown


def create_app() -> FastAPI:
    """Create and configure FastAPI application."""
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="AI OCR Invoice Processing System API",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )

    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include routers
    app.include_router(health.router, prefix=settings.api_v1_prefix, tags=["health"])
    app.include_router(system.router, prefix=settings.api_v1_prefix, tags=["system"])
    app.include_router(invoices.router, prefix=settings.api_v1_prefix, tags=["invoices"])
    app.include_router(tasks.router, prefix=settings.api_v1_prefix, tags=["tasks"])
    app.include_router(benchmark.router, prefix=settings.api_v1_prefix, tags=["benchmark"])

    return app


app = create_app()

