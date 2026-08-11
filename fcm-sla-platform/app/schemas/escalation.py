from pydantic import BaseModel, ConfigDict, Field


class EscalationRuleCreate(BaseModel):
    level: int = Field(ge=1)
    trigger_after_minutes: int = Field(ge=1)
    target_role: str = Field(min_length=1, max_length=50)
    active: bool = True


class EscalationRuleResponse(EscalationRuleCreate):
    model_config = ConfigDict(from_attributes=True)
    id: str
    sla_rule_id: str
