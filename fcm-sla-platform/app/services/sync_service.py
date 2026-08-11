from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.alert import Alert
from app.models.integration import IntegrationRun
from app.schemas.integration import FcmAlertPayload


class SyncService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def ingest_fcm_alerts(self, payloads: list[FcmAlertPayload]) -> IntegrationRun:
        run = IntegrationRun(integration_name="TEMENOS_FCM", status="RUNNING", received_count=len(payloads))
        self.db.add(run)
        self.db.flush()
        for payload in payloads:
            alert = self.db.scalar(select(Alert).where(Alert.source_reference == payload.external_id))
            data = payload.model_dump()
            external_id = data.pop("external_id")
            data["risk_level"] = data["risk_level"].upper()
            data["priority"] = data["priority"].upper()
            data["status"] = data["status"].upper()
            if alert:
                for field, value in data.items():
                    setattr(alert, field, value)
                run.updated_count += 1
            else:
                self.db.add(Alert(**data, source_reference=external_id))
                run.created_count += 1
        run.status = "COMPLETED"
        self.db.commit()
        self.db.refresh(run)
        return run
