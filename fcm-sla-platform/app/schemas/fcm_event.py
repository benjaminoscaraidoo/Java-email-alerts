from datetime import datetime

from pydantic import BaseModel, Field


class FcmOutboxEvent(BaseModel):
    event_id: str = Field(min_length=1, max_length=100)
    alert_id: str = Field(min_length=1, max_length=255)
    alert_number: str = Field(min_length=1, max_length=100)
    status: str = Field(min_length=1, max_length=50)
    created_at: datetime
    alert_type: str = "FCM"
    risk_level: str = "MEDIUM"
