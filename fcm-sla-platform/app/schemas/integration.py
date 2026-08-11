from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class FcmAlertPayload(BaseModel):
    external_id: str = Field(min_length=1, max_length=100)
    alert_number: str = Field(min_length=1, max_length=50)
    alert_type: str = Field(min_length=1, max_length=100)
    risk_level: str
    priority: str = "MEDIUM"
    status: str = "OPEN"
    business_unit: str | None = None
    country: str | None = None
    assigned_to_id: str | None = None


class FcmIngestRequest(BaseModel):
    alerts: list[FcmAlertPayload]


class IntegrationRunResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    integration_name: str
    status: str
    received_count: int
    created_count: int
    updated_count: int
    error_message: str | None
    created_at: datetime
