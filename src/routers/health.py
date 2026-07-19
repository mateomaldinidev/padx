from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_db

router = APIRouter(tags=["health"])


@router.get("/healthz/live")
async def liveness():
    """Liveness probe — no DB required, always returns 200."""
    return {"status": "ok"}


@router.get("/healthz/ready")
async def readiness(db: AsyncSession = Depends(get_db)):
    """Readiness probe — returns 200 if DB is reachable, 503 otherwise."""
    try:
        await db.execute(text("SELECT 1"))
        return {"status": "ok", "db": "reachable"}
    except Exception:
        from fastapi.responses import JSONResponse

        return JSONResponse(
            status_code=503,
            content={"status": "not_ready", "db": "unreachable"},
        )
