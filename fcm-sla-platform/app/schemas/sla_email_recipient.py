from pydantic import BaseModel, ConfigDict, EmailStr, Field


class SlaEmailRecipientCreate(BaseModel):
    notification_stage: str = Field(pattern="^(REMINDER_0|REMINDER_10|REMINDER_30|ESCALATION)$")
    email: EmailStr
    active: bool = True


class SlaEmailRecipientResponse(SlaEmailRecipientCreate):
    model_config = ConfigDict(from_attributes=True)
    id: str
