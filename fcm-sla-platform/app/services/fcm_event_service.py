from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.fcm_event_receipt import FcmEventReceipt
from app.schemas.fcm_event import FcmOutboxEvent
from app.services.fcm_polling_service import FcmPollingService


class FcmEventService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def process(self, event: FcmOutboxEvent) -> dict:
        receipt = self.db.scalar(select(FcmEventReceipt).where(FcmEventReceipt.event_id == event.event_id))
        if receipt:
            return {"status": "DUPLICATE", "event_id": event.event_id}
        receipt = FcmEventReceipt(event_id=event.event_id, external_alert_id=event.alert_id, fcm_status=event.status)
        self.db.add(receipt)
        result = FcmPollingService(self.db).process_alert_row(event.model_dump())
        receipt.processing_status = "SUPPRESSED" if event.status.upper() == "EVAL" else "PROCESSED"
        self.db.commit()
        return {"status": receipt.processing_status, "event_id": event.event_id, **result}
