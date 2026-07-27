"""
FastAPI application factory for Project Sanju.

This module creates and configures the FastAPI app instance.
All startup/shutdown logic lives inside the lifespan context manager
so resources are properly acquired and released.
"""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.router import api_router
from app.core.config import get_settings
from app.core.exceptions import ProjectSanjuError
from app.core.logging import configure_logging, get_logger
from app.database.connection import create_engine_instance, dispose_engine
from app.prompts.prompt_loader import PromptLoader
from app.vectorstore.qdrant import QdrantService, create_qdrant_client

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    Application lifespan manager.

    Startup order:
      1. Configure structured logging
      2. Initialise database engine
      3. (Future phases: Qdrant client, compiled LangGraph, etc.)

    Teardown:
      - Dispose database engine (returns connections to pool)
    """
    configure_logging()
    settings = get_settings()

    logger.info(
        "application_starting",
        name=settings.app_name,
        version=settings.app_version,
        debug=settings.debug,
    )

    # Initialise the database engine if DATABASE_URL is configured.
    if settings.database_url:
        create_engine_instance()
        logger.info("database_engine_ready")
    else:
        logger.warning(
            "database_url_not_set",
            hint="Set DATABASE_URL in .env to enable database features.",
        )

    # Preload all prompt templates into memory cache.
    PromptLoader.preload_all()

    # Run startup validations
    from app.core.startup import validate_startup
    validation_status = await validate_startup()
    logger.info("startup_validation_complete", status=validation_status)

    yield

    # Teardown
    await dispose_engine()
    logger.info("application_shutdown")


def create_app() -> FastAPI:
    """
    Create and configure the FastAPI application.

    Returns a fully configured app instance ready for use with uvicorn.
    """
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description=(
            "Backend for Project Sanju — a personal AI memorial application "
            "that preserves Papa's personality through long-term memory and "
            "conversational AI."
        ),
        docs_url="/api/docs",
        redoc_url="/api/redoc",
        openapi_url="/api/openapi.json",
        lifespan=lifespan,
    )

    # ── Middleware ─────────────────────────────────────────────────────────────
    from app.api.middleware.request_id import RequestIDMiddleware
    app.add_middleware(RequestIDMiddleware)
    
    # ── CORS ───────────────────────────────────────────────────────────────────
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ── Routers ────────────────────────────────────────────────────────────────
    app.include_router(api_router)

    # ── Global exception handler ───────────────────────────────────────────────
    @app.exception_handler(ProjectSanjuError)
    async def project_sanju_exception_handler(
        request: Request, exc: ProjectSanjuError
    ) -> JSONResponse:
        logger.error(
            "unhandled_application_error",
            error_type=type(exc).__name__,
            path=request.url.path,
        )
        return JSONResponse(
            status_code=500,
            content={
                "error": {
                    "code": type(exc).__name__.upper(),
                    "message": str(exc) or "An unexpected error occurred.",
                }
            },
        )

    return app


# Module-level app instance used by uvicorn
app = create_app()
