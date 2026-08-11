from fastapi import APIRouter, Depends, HTTPException, status

from app.core.dependencies import CurrentUser, DbSession, require_roles
from app.models.escalation import EscalationRule
from app.models.escalation_recipient import EscalationEmailRecipient
from app.models.holiday import Holiday
from app.models.sla_rule import SlaRule
from app.schemas.calendar import HolidayCreate, HolidayResponse
from app.schemas.escalation import EscalationRuleCreate, EscalationRuleResponse
from app.schemas.email_recipient import EscalationEmailRecipientCreate, EscalationEmailRecipientResponse
from app.schemas.sla import SlaRuleCreate, SlaRuleResponse, SlaRuleUpdate
from app.schemas.sla_email_recipient import SlaEmailRecipientCreate, SlaEmailRecipientResponse
from app.models.sla_email_recipient import SlaEmailRecipient
from app.services.sla_engine import SlaEngine
from app.services.sla_service import SlaService

router = APIRouter(prefix="/api/v1/sla", tags=["SLA"])


@router.get("/rules", response_model=list[SlaRuleResponse])
def list_sla_rules(db: DbSession, _: CurrentUser):
    return SlaService(db).list()


@router.post("/rules", response_model=SlaRuleResponse, status_code=status.HTTP_201_CREATED, dependencies=[Depends(require_roles("ADMIN", "COMPLIANCE_MANAGER"))])
def create_sla_rule(payload: SlaRuleCreate, db: DbSession, current_user: CurrentUser):
    try:
        return SlaService(db).create(payload, current_user.id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc


@router.patch("/rules/{rule_id}", response_model=SlaRuleResponse, dependencies=[Depends(require_roles("ADMIN", "COMPLIANCE_MANAGER"))])
def update_sla_rule(rule_id: str, payload: SlaRuleUpdate, db: DbSession, current_user: CurrentUser):
    rule = db.get(SlaRule, rule_id)
    if not rule:
        raise HTTPException(status_code=404, detail="SLA rule not found")
    try:
        return SlaService(db).update(rule, payload, current_user.id)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.delete("/rules/{rule_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(require_roles("ADMIN", "COMPLIANCE_MANAGER"))])
def delete_sla_rule(rule_id: str, db: DbSession, current_user: CurrentUser):
    rule = db.get(SlaRule, rule_id)
    if not rule:
        raise HTTPException(status_code=404, detail="SLA rule not found")
    SlaService(db).delete(rule, current_user.id)


@router.post("/evaluate", dependencies=[Depends(require_roles("ADMIN", "COMPLIANCE_MANAGER"))])
def evaluate_slas(db: DbSession, _: CurrentUser):
    """Run an on-demand SLA evaluation; the scheduler runs this every five minutes."""
    return SlaEngine(db).evaluate_open_alerts()


@router.get("/holidays", response_model=list[HolidayResponse])
def list_holidays(db: DbSession, _: CurrentUser):
    from sqlalchemy import select
    return list(db.scalars(select(Holiday).order_by(Holiday.holiday_date)))


@router.post("/holidays", response_model=HolidayResponse, status_code=status.HTTP_201_CREATED, dependencies=[Depends(require_roles("ADMIN", "COMPLIANCE_MANAGER"))])
def create_holiday(payload: HolidayCreate, db: DbSession, _: CurrentUser):
    from sqlalchemy import select
    existing = db.scalar(select(Holiday).where(Holiday.holiday_date == payload.holiday_date, Holiday.country == payload.country))
    if existing:
        raise HTTPException(status_code=409, detail="Holiday already exists for this country and date")
    holiday = Holiday(**payload.model_dump())
    db.add(holiday)
    db.commit()
    db.refresh(holiday)
    return holiday


@router.delete("/holidays/{holiday_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(require_roles("ADMIN", "COMPLIANCE_MANAGER"))])
def delete_holiday(holiday_id: str, db: DbSession, _: CurrentUser):
    holiday = db.get(Holiday, holiday_id)
    if not holiday:
        raise HTTPException(status_code=404, detail="Holiday not found")
    db.delete(holiday)
    db.commit()


@router.get("/rules/{rule_id}/escalations", response_model=list[EscalationRuleResponse])
def list_escalation_rules(rule_id: str, db: DbSession, _: CurrentUser):
    from sqlalchemy import select
    return list(db.scalars(select(EscalationRule).where(EscalationRule.sla_rule_id == rule_id).order_by(EscalationRule.level)))


@router.post("/rules/{rule_id}/escalations", response_model=EscalationRuleResponse, status_code=status.HTTP_201_CREATED, dependencies=[Depends(require_roles("ADMIN", "COMPLIANCE_MANAGER"))])
def create_escalation_rule(rule_id: str, payload: EscalationRuleCreate, db: DbSession, _: CurrentUser):
    from sqlalchemy import select
    if not db.get(SlaRule, rule_id):
        raise HTTPException(status_code=404, detail="SLA rule not found")
    duplicate = db.scalar(select(EscalationRule).where(EscalationRule.sla_rule_id == rule_id, EscalationRule.level == payload.level))
    if duplicate:
        raise HTTPException(status_code=409, detail="An escalation already exists for this level")
    escalation = EscalationRule(sla_rule_id=rule_id, **payload.model_dump())
    db.add(escalation)
    db.commit()
    db.refresh(escalation)
    return escalation


@router.delete("/escalations/{escalation_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(require_roles("ADMIN", "COMPLIANCE_MANAGER"))])
def delete_escalation_rule(escalation_id: str, db: DbSession, _: CurrentUser):
    escalation = db.get(EscalationRule, escalation_id)
    if not escalation:
        raise HTTPException(status_code=404, detail="Escalation rule not found")
    db.delete(escalation)
    db.commit()


@router.get("/escalations/{escalation_id}/recipients", response_model=list[EscalationEmailRecipientResponse])
def list_escalation_recipients(escalation_id: str, db: DbSession, _: CurrentUser):
    from sqlalchemy import select
    return list(db.scalars(select(EscalationEmailRecipient).where(EscalationEmailRecipient.escalation_rule_id == escalation_id).order_by(EscalationEmailRecipient.email)))


@router.post("/escalations/{escalation_id}/recipients", response_model=EscalationEmailRecipientResponse, status_code=status.HTTP_201_CREATED, dependencies=[Depends(require_roles("ADMIN", "COMPLIANCE_MANAGER"))])
def create_escalation_recipient(escalation_id: str, payload: EscalationEmailRecipientCreate, db: DbSession, _: CurrentUser):
    from sqlalchemy import select
    if not db.get(EscalationRule, escalation_id):
        raise HTTPException(status_code=404, detail="Escalation rule not found")
    exists = db.scalar(select(EscalationEmailRecipient).where(EscalationEmailRecipient.escalation_rule_id == escalation_id, EscalationEmailRecipient.email == str(payload.email)))
    if exists:
        raise HTTPException(status_code=409, detail="Recipient already exists for this escalation level")
    recipient = EscalationEmailRecipient(escalation_rule_id=escalation_id, email=str(payload.email), display_name=payload.display_name, active=payload.active)
    db.add(recipient); db.commit(); db.refresh(recipient)
    return recipient


@router.delete("/recipients/{recipient_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(require_roles("ADMIN", "COMPLIANCE_MANAGER"))])
def delete_escalation_recipient(recipient_id: str, db: DbSession, _: CurrentUser):
    recipient = db.get(EscalationEmailRecipient, recipient_id)
    if not recipient:
        raise HTTPException(status_code=404, detail="Escalation recipient not found")
    db.delete(recipient); db.commit()


@router.get("/email-recipients", response_model=list[SlaEmailRecipientResponse])
def list_sla_email_recipients(db: DbSession, _: CurrentUser):
    from sqlalchemy import select
    return list(db.scalars(select(SlaEmailRecipient).order_by(SlaEmailRecipient.notification_stage, SlaEmailRecipient.email)))


@router.post("/email-recipients", response_model=SlaEmailRecipientResponse, status_code=status.HTTP_201_CREATED, dependencies=[Depends(require_roles("ADMIN", "COMPLIANCE_MANAGER"))])
def create_sla_email_recipient(payload: SlaEmailRecipientCreate, db: DbSession, _: CurrentUser):
    from sqlalchemy import select
    exists = db.scalar(select(SlaEmailRecipient).where(SlaEmailRecipient.notification_stage == payload.notification_stage, SlaEmailRecipient.email == str(payload.email)))
    if exists:
        raise HTTPException(status_code=409, detail="Recipient already exists for this notification stage")
    recipient = SlaEmailRecipient(notification_stage=payload.notification_stage, email=str(payload.email), active=payload.active)
    db.add(recipient); db.commit(); db.refresh(recipient)
    return recipient


@router.delete("/email-recipients/{recipient_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(require_roles("ADMIN", "COMPLIANCE_MANAGER"))])
def delete_sla_email_recipient(recipient_id: str, db: DbSession, _: CurrentUser):
    recipient = db.get(SlaEmailRecipient, recipient_id)
    if not recipient:
        raise HTTPException(status_code=404, detail="SLA email recipient not found")
    db.delete(recipient); db.commit()
