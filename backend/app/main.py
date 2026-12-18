"""FastAPI entry point: application factory, CORS policy and service routes.

Run the development server from the `backend` directory with::

    uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
"""

import logging
import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.endpoints import router as api_router
from app.services.cache import AnalysisCache

logger = logging.getLogger(__name__)

# Reported by `/health` and in the OpenAPI document.
API_VERSION = "2.0.0"

# Allow only browser-extension origins (Chrome, Firefox) and local development pages.
# Override with the VERITAS_CORS_ORIGIN_REGEX environment variable.
DEFAULT_CORS_ORIGIN_REGEX = (
    r"^(chrome-extension|moz-extension)://[^/]+$|^https?://(localhost|127\.0\.0\.1)(:\d+)?$"
)


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    """Log server startup and shutdown (FastAPI lifespan handler)."""
    logger.info("Starting up VERITAS API...")
    yield
    logger.info("Shutting down VERITAS API...")


def create_app() -> FastAPI:
    """Build and configure the FastAPI application.

    Sets up logging, attaches a process-wide `AnalysisCache` to `app.state` (routes get it
    through the `get_cache` dependency), installs the CORS policy and registers the
    health check and the API routes.

    Returns:
        The configured application.
    """
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
        datefmt="%H:%M:%S",
    )

    application = FastAPI(
        title="VERITAS API",
        description="Аналізатор достовірності новин — гібридний AI-конвеєр",
        version=API_VERSION,
        lifespan=lifespan,
    )
    application.state.analysis_cache = AnalysisCache()

    # The API is stateless and uses no cookies, so credentials are disabled and only the
    # methods and headers the extension actually sends are allowed.
    application.add_middleware(
        CORSMiddleware,
        allow_origin_regex=os.getenv("VERITAS_CORS_ORIGIN_REGEX", DEFAULT_CORS_ORIGIN_REGEX),
        allow_credentials=False,
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type"],
    )

    @application.get("/health")
    async def health_check() -> dict[str, str]:
        """Report that the service is up, with the API version."""
        return {
            "status": "ok",
            "version": API_VERSION,
            "algorithm": "Hybrid AI Pipeline",
            "phase": "Enterprise",
        }

    application.include_router(api_router)
    return application


# Module-level instance for ASGI servers (`uvicorn app.main:app`).
app = create_app()
