from fastapi import APIRouter, Depends, HTTPException, status

from app.core.dependencies import CurrentUser, DbSession, require_roles
from app.schemas.alert import AlertAssignment, AlertResponse, AlertStatusUpdate, AlertUpdate
from app.schemas.audit import AuditLogResponse
from app.services.alert_service import AlertService

router = APIRouter(prefix="/api/v1/alerts", tags=["Alerts"])


@router.get("/", response_model=list[AlertResponse])
def list_alerts(db: DbSession, current_user: CurrentUser):
    return AlertService(db).list(current_user)


@router.get("/{alert_id}", response_model=AlertResponse)
def get_alert(alert_id: str, db: DbSession, current_user: CurrentUser):
    alert = AlertService(db).get(alert_id, current_user)
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    return alert


@router.patch("/{alert_id}", response_model=AlertResponse, dependencies=[Depends(require_roles("ADMIN", "COMPLIANCE_MANAGER", "TEAM_LEAD"))])
def update_alert(alert_id: str, payload: AlertUpdate, db: DbSession, current_user: CurrentUser):
    alert = AlertService(db).get(alert_id, current_user)
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    try:
        return AlertService(db).update(alert, payload, current_user)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.patch("/{alert_id}/assignment", response_model=AlertResponse, dependencies=[Depends(require_roles("ADMIN", "COMPLIANCE_MANAGER", "TEAM_LEAD"))])
def assign_alert(alert_id: str, payload: AlertAssignment, db: DbSession, current_user: CurrentUser):
    alert = AlertService(db).get(alert_id, current_user)
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    try:
        return AlertService(db).assign(alert, payload, current_user)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.patch("/{alert_id}/status", response_model=AlertResponse)
def change_status(alert_id: str, payload: AlertStatusUpdate, db: DbSession, current_user: CurrentUser):
    alert = AlertService(db).get(alert_id, current_user)
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    try:
        return AlertService(db).change_status(alert, payload, current_user)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.get("/{alert_id}/audit", response_model=list[AuditLogResponse])
def alert_audit_history(alert_id: str, db: DbSession, current_user: CurrentUser):
    if not AlertService(db).get(alert_id, current_user):
        raise HTTPException(status_code=404, detail="Alert not found")
    return AlertService(db).audit_history(alert_id)


@router.delete("/{alert_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(require_roles("ADMIN", "COMPLIANCE_MANAGER"))])
def delete_alert(alert_id: str, db: DbSession, current_user: CurrentUser):
    alert = AlertService(db).get(alert_id, current_user)
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    AlertService(db).delete(alert, current_user)
