from app.models.alert import Alert
from app.models.sla_rule import SlaRule


def test_alert_defaults():
    alert = Alert(alert_number="AML-1", alert_type="AML", risk_level="HIGH", status="OPEN", priority="MEDIUM")
    assert alert.status == "OPEN"
    assert alert.priority == "MEDIUM"


def test_sla_rule_defaults():
    rule = SlaRule(name="High AML", alert_type="AML", risk_level="HIGH", sla_minutes=240, warning_minutes=30)
    assert rule.sla_minutes == 240
