"""Main FastAPI application for the Conversor Universal."""

import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncGenerator, List

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Load environment variables from .env file
load_dotenv()


def _configure_logging() -> None:
    """Configure logging without writing into a read-only install directory."""
    level = os.getenv("LOG_LEVEL", "INFO")
    fmt = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    handlers: List[logging.Handler] = [logging.StreamHandler()]

    log_file = os.getenv("LOG_FILE", "").strip()
    if not log_file:
        # Prefer AppData on Windows; fallback to temp
        appdata = os.getenv("APPDATA") or os.getenv("LOCALAPPDATA")
        if appdata:
            log_file = str(Path(appdata) / "ConversorUniversal" / "logs" / "conversor.log")
        else:
            log_file = str(Path(os.getenv("TEMP", ".")) / "conversor_universal.log")

    try:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        handlers.append(logging.FileHandler(str(log_path), encoding="utf-8"))
    except OSError:
        # Install dir read-only or path invalid — keep console only
        pass

    logging.basicConfig(level=level, format=fmt, handlers=handlers, force=True)


_configure_logging()

from .api.routes import router as api_router, websocket_conversion_progress
from .api.middleware import setup_middleware

# CORS origins from environment variable
cors_origins = os.getenv(
    "CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000"
).split(",")

# Request timeout from environment variable (seconds)
request_timeout = int(os.getenv("REQUEST_TIMEOUT", "120"))


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan manager."""
    # Startup
    logging.getLogger(__name__).info("Starting Conversor Universal API...")
    yield
    # Shutdown
    logging.getLogger(__name__).info("Shutting down Conversor Universal API...")


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    app = FastAPI(
        title="Conversor Universal API",
        description="API para conversão de arquivos multimídia para texto",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan,
    )

    # Configure CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Setup custom middleware
    setup_middleware(app)

    # Include API routes
    app.include_router(api_router, prefix="/api/v1")

    # WebSocket at /ws/... (matches frontend REACT_APP_WS_URL and api-contract)
    app.add_api_websocket_route(
        "/ws/conversions/{conversion_id}",
        websocket_conversion_progress,
    )

    # Health check endpoint
    @app.get("/health")
    async def health_check():
        """Health check endpoint."""
        return {"status": "healthy", "version": "1.0.0"}

    return app


# Create application instance
app = create_app()
