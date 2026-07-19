from __future__ import annotations

import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, RedirectResponse

from src.core.config import Settings
from src.core.database import dispose_engine, init_engine
from src.core.exceptions import AppError
from src.routers import health


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan: initialize services on startup, clean up on shutdown."""
    settings = Settings()
    init_engine(settings)
    yield
    await dispose_engine()


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    settings = Settings()

    app = FastAPI(
        title=settings.APP_NAME,
        lifespan=lifespan,
    )

    # ── Middleware ──────────────────────────────────────────────────────

    @app.middleware("http")
    async def correlation_id_middleware(request: Request, call_next):
        """Inject a correlation_id for every request."""
        correlation_id = request.headers.get(
            "X-Correlation-ID", str(uuid.uuid4())
        )
        request.state.correlation_id = correlation_id
        response = await call_next(request)
        response.headers["X-Correlation-ID"] = correlation_id
        return response

    @app.middleware("http")
    async def trial_check_middleware(request: Request, call_next):
        """Block admin routes if club trial has expired."""
        path = request.url.path
        # Only check admin routes
        if path.startswith("/api/admin") or path.startswith("/admin"):
            if hasattr(request.state, "current_club"):
                club = request.state.current_club
                if club.en_periodo_prueba and club.trial_expira_en:
                    from datetime import datetime, timezone

                    if club.trial_expira_en < datetime.now(timezone.utc):
                        return JSONResponse(
                            status_code=402,
                            content={
                                "error": {
                                    "code": "TRIAL_EXPIRADO",
                                    "message": "El período de prueba ha expirado. "
                        "Renové tu plan para continuar.",
                                    "status": 402,
                                    "details": {},
                                }
                            },
                        )
        response = await call_next(request)
        return response

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ── Global Exception Handler ────────────────────────────────────────

    @app.exception_handler(AppError)
    async def app_error_handler(request: Request, exc: AppError):
        correlation_id = getattr(request.state, "correlation_id", None)
        return JSONResponse(
            status_code=exc.status,
            content={
                "error": {
                    "code": exc.code,
                    "message": exc.message,
                    "status": exc.status,
                    "details": {
                        **(exc.details or {}),
                        **(
                            {"correlation_id": correlation_id}
                            if correlation_id
                            else {}
                        ),
                    },
                }
            },
        )

    @app.exception_handler(Exception)
    async def global_error_handler(request: Request, exc: Exception):
        correlation_id = getattr(request.state, "correlation_id", None)
        # Log the full exception server-side
        import logging

        logger = logging.getLogger("padx")
        logger.exception(
            "Unhandled exception: %s",
            exc,
            extra={"correlation_id": correlation_id},
        )
        return JSONResponse(
            status_code=500,
            content={
                "error": {
                    "code": "ERROR_INTERNO",
                    "message": "Ocurrió un error inesperado.",
                    "status": 500,
                    "details": (
                        {"correlation_id": correlation_id}
                        if correlation_id
                        else {}
                    ),
                }
            },
        )

    # ── Routers ─────────────────────────────────────────────────────────
    app.include_router(health.router)

    # ── Root Redirect ───────────────────────────────────────────────────

    @app.get("/")
    async def root():
        return RedirectResponse(url="/docs")

    return app


app = create_app()
