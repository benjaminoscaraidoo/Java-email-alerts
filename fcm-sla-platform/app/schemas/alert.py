from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class AlertCreate(BaseModel):
    alert_number: str = Field(min_length=1, max_length=50)
    alert_type: str = Field(min_length=1, max_length=100)
    risk_level: str
    priority: str = "MEDIUM"
    business_unit: str | None = Field(default=None, max_length=100)
    country: str | None = Field(default=None, max_length=50)
    source_reference: str | None = Field(default=None, max_length=100)


class AlertUpdate(BaseModel):
    risk_level: str | None = None
    priority: str | None = None
    business_unit: str | None = Field(default=None, max_length=100)
    country: str | None = Field(default=None, max_length=50)


class AlertAssignment(BaseModel):
    assigned_to_id: str | None = None


class AlertStatusUpdate(BaseModel):
    status: str


class AlertResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    alert_number: str
    alert_type: str
    risk_level: str
    priority: str
    status: str
    assigned_to_id: str | None
    business_unit: str | None
    country: str | None
    source_reference: str | None
    created_at: datetime
    updated_at: datetime
    closed_at: datetime | None
    sla_due_at: datetime | None
    sla_status: str | None
    age_minutes: int

