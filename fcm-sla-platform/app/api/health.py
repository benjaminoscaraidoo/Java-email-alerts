from fastapi import APIRouter, HTTPException
from sqlalchemy import text

from app.core.database import SessionLocal

router = APIRouter(tags=["Health"])


@router.get("/health")
def health():
    return {"status": "UP", "service": "FCM SLA Platform"}


@router.get("/live")
def live():
    return {"status": "ALIVE"}


@router.get("/ready")
def ready():
    try:
        with SessionLocal() as db:
            db.execute(text("SELECT 1"))
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Database is unavailable") from exc
    return {"status": "READY"}

