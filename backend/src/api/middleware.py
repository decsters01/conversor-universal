"""Error handling middleware for the Conversor Universal API."""

import logging
import time
import traceback
from typing import Callable

from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ErrorHandlingMiddleware(BaseHTTPMiddleware):
    """Middleware for handling errors globally."""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """Handle errors in request processing."""
        try:
            # Add request ID for tracking
            request_id = request.headers.get("X-Request-ID", str(time.time()))

            # Log request
            logger.info(
                f"Request: {request.method} {request.url.path} "
                f"[ID: {request_id}]"
            )

            # Process request
            start_time = time.time()
            response = await call_next(request)
            process_time = time.time() - start_time

            # Add timing header
            response.headers["X-Process-Time"] = str(process_time)

            # Log response
            logger.info(
                f"Response: {response.status_code} "
                f"[ID: {request_id}] "
                f"[Time: {process_time:.4f}s]"
            )

            return response

        except Exception as e:
            # Log error
            logger.error(
                f"Error processing request: {str(e)}\n"
                f"{traceback.format_exc()}"
            )

            # Return error response
            return JSONResponse(
                status_code=500,
                content={
                    "error": "Internal Server Error",
                    "message": "An unexpected error occurred",
                    "detail": str(e) if logger.isEnabledFor(logging.DEBUG) else None,
                }
            )


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Middleware for logging requests."""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """Log request details."""
        # Log request body for non-GET requests
        if request.method != "GET":
            try:
                body = await request.body()
                if body:
                    logger.debug(f"Request body: {body.decode()}")
            except Exception:
                pass

        response = await call_next(request)
        return response


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Simple rate limiting middleware."""

    def __init__(self, app: FastAPI, requests_per_minute: int = 60):
        """Initialize rate limiter."""
        super().__init__(app)
        self.requests_per_minute = requests_per_minute
        self.requests: dict[str, list[float]] = {}

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """Apply rate limiting."""
        client_ip = request.client.host if request.client else "unknown"
        current_time = time.time()

        # Clean old requests and remove empty entries
        if client_ip in self.requests:
            self.requests[client_ip] = [
                req_time for req_time in self.requests[client_ip]
                if current_time - req_time < 60
            ]
            if not self.requests[client_ip]:
                del self.requests[client_ip]
                self.requests[client_ip] = []
        else:
            self.requests[client_ip] = []

        # Check rate limit
        if len(self.requests[client_ip]) >= self.requests_per_minute:
            return JSONResponse(
                status_code=429,
                content={
                    "error": "Too Many Requests",
                    "message": "Rate limit exceeded. Please try again later.",
                }
            )

        # Add request timestamp
        self.requests[client_ip].append(current_time)

        response = await call_next(request)
        return response


def setup_middleware(app: FastAPI) -> None:
    """Setup all middleware for the application."""
    app.add_middleware(ErrorHandlingMiddleware)
    app.add_middleware(RequestLoggingMiddleware)
    app.add_middleware(RateLimitMiddleware, requests_per_minute=60)
