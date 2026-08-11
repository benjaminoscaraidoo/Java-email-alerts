from apscheduler.schedulers.background import BackgroundScheduler

from app.core.config import get_settings
from app.core.database import SessionLocal
from app.models.fcm_connection import FcmDatabaseConnection
from app.services.fcm_polling_service import FcmPollingService
from app.services.sla_engine import SlaEngine

scheduler = BackgroundScheduler(timezone="UTC")


def evaluate_slas() -> None:
    with SessionLocal() as db:
        SlaEngine(db).evaluate_open_alerts()


def poll_fcm_databases() -> None:
    from sqlalchemy import select
    with SessionLocal() as db:
        for connection in db.scalars(select(FcmDatabaseConnection).where(FcmDatabaseConnection.enabled.is_(True))):
            try:
                FcmPollingService(db).poll(connection)
            except Exception:
                db.rollback()


def start_scheduler() -> None:
    settings = get_settings()
    if settings.sla_scheduler_enabled and not scheduler.running:
        scheduler.add_job(evaluate_slas, "interval", minutes=settings.sla_evaluation_interval_minutes, id="sla_evaluation", replace_existing=True)
        scheduler.add_job(poll_fcm_databases, "interval", minutes=1, id="fcm_database_poll", replace_existing=True)
        scheduler.start()


def stop_scheduler() -> None:
    if scheduler.running:
        scheduler.shutdown(wait=False)
