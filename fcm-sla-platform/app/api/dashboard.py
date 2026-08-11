import csv
from io import StringIO

from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from app.core.dependencies import CurrentUser, DbSession
from app.services.dashboard_service import DashboardService

router = APIRouter(prefix="/api/v1/dashboard", tags=["Dashboard"])


@router.get("/summary")
def summary(db: DbSession, _: CurrentUser):
    return DashboardService(db).summary()


@router.get("/ageing")
def ageing(db: DbSession, _: CurrentUser):
    return DashboardService(db).ageing()


@router.get("/workload")
def workload(db: DbSession, _: CurrentUser):
    return {"investigators": DashboardService(db).workload()}


@router.get("/breach-risk")
def breach_risk(db: DbSession, _: CurrentUser):
    return {"items": DashboardService(db).breach_risk()}


@router.get("/reports/breach-risk.csv")
def breach_risk_report(db: DbSession, _: CurrentUser):
    rows = DashboardService(db).breach_risk()
    buffer = StringIO()
    writer = csv.DictWriter(buffer, fieldnames=["alert_id", "alert_number", "breach_risk_score", "reason"])
    writer.writeheader()
    writer.writerows(rows)
    return StreamingResponse(iter([buffer.getvalue()]), media_type="text/csv", headers={"Content-Disposition": "attachment; filename=breach-risk-report.csv"})
