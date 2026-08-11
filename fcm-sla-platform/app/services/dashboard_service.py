from collections import Counter

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.alert import Alert
from app.models.user import User


class DashboardService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def summary(self) -> dict:
        alerts = self.db.scalars(select(Alert)).all()
        open_alerts = [alert for alert in alerts if alert.status != "CLOSED"]
        sla = Counter(alert.sla_status or "UNCONFIGURED" for alert in open_alerts)
        return {"total_alerts": len(alerts), "open_alerts": len(open_alerts), "within_sla": sla["WITHIN_SLA"], "warning": sla["WARNING"], "breached": sla["BREACHED"], "unconfigured": sla["UNCONFIGURED"]}

    def ageing(self) -> dict:
        buckets = {"0-4 hours": 0, "4-8 hours": 0, "8-24 hours": 0, "1-3 days": 0, "3-7 days": 0, "7+ days": 0}
        for alert in self.db.scalars(select(Alert).where(Alert.status != "CLOSED")):
            minutes = alert.age_minutes
            key = "0-4 hours" if minutes < 240 else "4-8 hours" if minutes < 480 else "8-24 hours" if minutes < 1440 else "1-3 days" if minutes < 4320 else "3-7 days" if minutes < 10080 else "7+ days"
            buckets[key] += 1
        return buckets

    def workload(self) -> list[dict]:
        users = self.db.scalars(select(User).where(User.is_active.is_(True))).all()
        alerts = self.db.scalars(select(Alert).where(Alert.status != "CLOSED")).all()
        counts = Counter(alert.assigned_to_id for alert in alerts)
        return [{"user_id": user.id, "username": user.username, "role": user.role, "open_alerts": counts[user.id]} for user in users]

    def breach_risk(self) -> list[dict]:
        results = []
        for alert in self.db.scalars(select(Alert).where(Alert.status != "CLOSED")):
            score = {"LOW": 10, "MEDIUM": 30, "HIGH": 55, "CRITICAL": 75}.get(alert.risk_level, 20)
            if alert.sla_status == "WARNING": score += 25
            if alert.sla_status == "BREACHED": score = 100
            if not alert.assigned_to_id: score += 10
            results.append({"alert_id": alert.id, "alert_number": alert.alert_number, "breach_risk_score": min(score, 100), "reason": "Deterministic operational score based on risk, assignment, and SLA status."})
        return sorted(results, key=lambda item: item["breach_risk_score"], reverse=True)
