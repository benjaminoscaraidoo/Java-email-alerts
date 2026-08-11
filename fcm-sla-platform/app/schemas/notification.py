from datetime import datetime

from pydantic import BaseModel, ConfigDict


class NotificationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    alert_id: str | None
    channel: str
    title: str
    message: str
    read: bool
    created_at: datetime
