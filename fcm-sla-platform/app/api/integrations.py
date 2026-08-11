from fastapi import APIRouter, Depends, Header, HTTPException, status

from app.core.dependencies import CurrentUser, DbSession, require_roles
from app.core.secrets import encrypt_secret
from app.core.config import get_settings
from app.models.fcm_connection import FcmDatabaseConnection
from app.schemas.fcm_connection import FcmDatabaseConnectionCreate, FcmDatabaseConnectionResponse, FcmDatabaseConnectionUpdate
from app.schemas.fcm_event import FcmOutboxEvent
from app.services.fcm_event_service import FcmEventService
from app.schemas.integration import FcmIngestRequest, IntegrationRunResponse
from app.services.fcm_polling_service import FcmPollingService
from app.services.sync_service import SyncService

router = APIRouter(prefix="/api/v1/integrations/fcm", tags=["Temenos FCM Integration"])


@router.post("/events", status_code=status.HTTP_202_ACCEPTED)
def receive_outbox_event(event: FcmOutboxEvent, db: DbSession, x_fcm_event_key: str | None = Header(default=None)):
    """Authenticated low-latency ingress for the FCM outbox connector."""
    settings = get_settings()
    if not settings.fcm_event_api_key or x_fcm_event_key != settings.fcm_event_api_key:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid FCM event key")
    try:
        return FcmEventService(db).process(event)
    except Exception as exc:
        db.rollback()
        raise HTTPException(status_code=422, detail=f"FCM event processing failed: {exc}") from exc


@router.post("/ingest", response_model=IntegrationRunResponse, status_code=status.HTTP_201_CREATED, dependencies=[Depends(require_roles("ADMIN", "COMPLIANCE_MANAGER"))])
def ingest_webhook(payload: FcmIngestRequest, db: DbSession, _: CurrentUser):
    """Webhook/batch entry point for a middleware component that receives FCM events."""
    try:
        return SyncService(db).ingest_fcm_alerts(payload.alerts)
    except Exception as exc:
        db.rollback()
        raise HTTPException(status_code=422, detail=f"FCM ingestion failed: {exc}") from exc


@router.get("/database", response_model=list[FcmDatabaseConnectionResponse], dependencies=[Depends(require_roles("ADMIN", "COMPLIANCE_MANAGER"))])
def list_database_connections(db: DbSession):
    from sqlalchemy import select
    return list(db.scalars(select(FcmDatabaseConnection).order_by(FcmDatabaseConnection.name)))


@router.post("/database", response_model=FcmDatabaseConnectionResponse, status_code=status.HTTP_201_CREATED, dependencies=[Depends(require_roles("ADMIN", "COMPLIANCE_MANAGER"))])
def create_database_connection(payload: FcmDatabaseConnectionCreate, db: DbSession):
    from sqlalchemy import select
    if db.scalar(select(FcmDatabaseConnection).where(FcmDatabaseConnection.name == payload.name)):
        raise HTTPException(status_code=409, detail="A connection with this name already exists")
    connection = FcmDatabaseConnection(name=payload.name, database_type=payload.database_type, db_url=payload.db_url, username=payload.username, encrypted_password=encrypt_secret(payload.password), source_table=payload.source_table, enabled=payload.enabled)
    db.add(connection); db.commit(); db.refresh(connection)
    return connection


@router.patch("/database/{connection_id}", response_model=FcmDatabaseConnectionResponse, dependencies=[Depends(require_roles("ADMIN", "COMPLIANCE_MANAGER"))])
def update_database_connection(connection_id: str, payload: FcmDatabaseConnectionUpdate, db: DbSession):
    connection = db.get(FcmDatabaseConnection, connection_id)
    if not connection:
        raise HTTPException(status_code=404, detail="FCM database connection not found")
    changes = payload.model_dump(exclude_unset=True)
    if "password" in changes:
        changes["encrypted_password"] = encrypt_secret(changes.pop("password"))
    for field, value in changes.items(): setattr(connection, field, value)
    db.commit(); db.refresh(connection)
    return connection


@router.delete("/database/{connection_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(require_roles("ADMIN", "COMPLIANCE_MANAGER"))])
def delete_database_connection(connection_id: str, db: DbSession):
    connection = db.get(FcmDatabaseConnection, connection_id)
    if not connection:
        raise HTTPException(status_code=404, detail="FCM database connection not found")
    db.delete(connection); db.commit()


@router.post("/database/{connection_id}/poll", dependencies=[Depends(require_roles("ADMIN", "COMPLIANCE_MANAGER"))])
def poll_database(connection_id: str, db: DbSession):
    connection = db.get(FcmDatabaseConnection, connection_id)
    if not connection or not connection.enabled:
        raise HTTPException(status_code=404, detail="Active FCM database connection not found")
    try:
        return FcmPollingService(db).poll(connection)
    except Exception as exc:
        db.rollback()
        raise HTTPException(status_code=502, detail=f"FCM database poll failed: {exc}") from exc
