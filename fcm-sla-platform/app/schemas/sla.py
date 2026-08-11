from pydantic import BaseModel, ConfigDict, Field, model_validator


class SlaRuleCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    alert_type: str = Field(min_length=1, max_length=100)
    risk_level: str
    business_unit: str | None = Field(default=None, max_length=100)
    sla_minutes: int = Field(gt=0)
    warning_minutes: int = Field(ge=0)
    escalation_level: int = Field(default=1, ge=1)
    active: bool = True

    @model_validator(mode="after")
    def warning_is_within_sla(self):
        if self.warning_minutes >= self.sla_minutes:
            raise ValueError("warning_minutes must be less than sla_minutes")
        return self


class SlaRuleUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    sla_minutes: int | None = Field(default=None, gt=0)
    warning_minutes: int | None = Field(default=None, ge=0)
    escalation_level: int | None = Field(default=None, ge=1)
    active: bool | None = None


class SlaRuleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    alert_type: str
    risk_level: str
    business_unit: str | None
    sla_minutes: int
    warning_minutes: int
    escalation_level: int
    active: bool

