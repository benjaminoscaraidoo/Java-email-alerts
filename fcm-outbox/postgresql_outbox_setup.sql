-- Run in the FCM PostgreSQL database after replacing fcm_alerts and column names.
CREATE EXTENSION IF NOT EXISTS pgcrypto;
CREATE TABLE fcm_sla_event_outbox (
    event_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    alert_id VARCHAR(255) NOT NULL,
    alert_number VARCHAR(100) NOT NULL,
    status VARCHAR(50) NOT NULL,
    alert_created_at TIMESTAMPTZ NOT NULL,
    alert_type VARCHAR(100),
    risk_level VARCHAR(20),
    recipient_email VARCHAR(255),
    outbox_created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    delivered_at TIMESTAMPTZ,
    retry_count INTEGER NOT NULL DEFAULT 0,
    last_error VARCHAR(1000)
);
CREATE INDEX ix_fcm_sla_outbox_pending ON fcm_sla_event_outbox (delivered_at, outbox_created_at);

CREATE OR REPLACE FUNCTION fn_fcm_alert_sla_outbox() RETURNS TRIGGER AS $$
BEGIN
    IF TG_OP = 'INSERT' OR NEW.status IS DISTINCT FROM OLD.status THEN
        INSERT INTO fcm_sla_event_outbox (alert_id, alert_number, status, alert_created_at, alert_type, risk_level, recipient_email)
        VALUES (NEW.alert_id, NEW.alert_number, NEW.status, NEW.created_at, NEW.alert_type, NEW.risk_level, NEW.recipient_email);
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_fcm_alert_sla_outbox
AFTER INSERT OR UPDATE OF status ON fcm_alerts
FOR EACH ROW EXECUTE FUNCTION fn_fcm_alert_sla_outbox();
