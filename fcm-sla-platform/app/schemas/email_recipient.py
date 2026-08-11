from pydantic import BaseModel, ConfigDict, EmailStr, Field


class EscalationEmailRecipientCreate(BaseModel):
    email: EmailStr
    display_name: str | None = Field(default=None, max_length=120)
    active: bool = True


class EscalationEmailRecipientResponse(EscalationEmailRecipientCreate):
    model_config = ConfigDict(from_attributes=True)
    id: str
    escalation_rule_id: str
