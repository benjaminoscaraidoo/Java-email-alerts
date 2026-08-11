"""Deploy near FCM to publish transactional-outbox events from PostgreSQL, MSSQL, or Oracle."""
import os
import time
from datetime import datetime

import httpx
from sqlalchemy import create_engine, text


DATABASE_TYPE = os.getenv("FCM_OUTBOX_DATABASE_TYPE", "ORACLE").upper()
OUTBOX_TABLE = os.getenv("FCM_OUTBOX_TABLE", "FCM_SLA_EVENT_OUTBOX")


def _select_pending_sql() -> str:
    columns = "EVENT_ID, ALERT_ID, ALERT_NUMBER, STATUS, ALERT_CREATED_AT, ALERT_TYPE, RISK_LEVEL, RECIPIENT_EMAIL"
    if DATABASE_TYPE == "POSTGRESQL":
        return f"SELECT {columns} FROM {OUTBOX_TABLE} WHERE DELIVERED_AT IS NULL ORDER BY OUTBOX_CREATED_AT LIMIT 100 FOR UPDATE SKIP LOCKED"
    if DATABASE_TYPE == "MSSQL":
        return f"SELECT TOP 100 {columns} FROM {OUTBOX_TABLE} WITH (UPDLOCK, READPAST, ROWLOCK) WHERE DELIVERED_AT IS NULL ORDER BY OUTBOX_CREATED_AT"
    if DATABASE_TYPE == "ORACLE":
        return f"SELECT {columns} FROM {OUTBOX_TABLE} WHERE DELIVERED_AT IS NULL AND ROWNUM <= 100 FOR UPDATE SKIP LOCKED"
    raise ValueError("FCM_OUTBOX_DATABASE_TYPE must be POSTGRESQL, MSSQL, or ORACLE")


def _event_id(value) -> str:
    return value.hex() if isinstance(value, bytes) else str(value)


def _timestamp(value) -> str:
    return value.isoformat() if isinstance(value, datetime) else str(value)


def _mark_delivered_sql() -> str:
    timestamp = "SYSTIMESTAMP" if DATABASE_TYPE == "ORACLE" else "CURRENT_TIMESTAMP"
    return f"UPDATE {OUTBOX_TABLE} SET DELIVERED_AT = {timestamp}, LAST_ERROR = NULL WHERE EVENT_ID = :event_id"


def publish_pending_events() -> None:
    database_url = os.environ["FCM_OUTBOX_DATABASE_URL"]
    webhook_url = os.environ["SLA_EVENT_WEBHOOK_URL"]
    event_key = os.environ["FCM_EVENT_API_KEY"]
    engine = create_engine(database_url, pool_pre_ping=True)
    try:
        with engine.begin() as connection, httpx.Client(timeout=10) as client:
            rows = connection.execute(text(_select_pending_sql())).mappings().all()
            for row in rows:
                payload = {
                    "event_id": _event_id(row["event_id"]), "alert_id": str(row["alert_id"]),
                    "alert_number": str(row["alert_number"]), "status": str(row["status"]),
                    "created_at": _timestamp(row["alert_created_at"]),
                    "alert_type": str(row["alert_type"] or "FCM"), "risk_level": str(row["risk_level"] or "MEDIUM"),
                    "recipient_email": str(row["recipient_email"]) if row["recipient_email"] else None,
                }
                try:
                    response = client.post(webhook_url, json=payload, headers={"X-FCM-Event-Key": event_key})
                    response.raise_for_status()
                    connection.execute(text(_mark_delivered_sql()), {"event_id": row["event_id"]})
                except Exception as exc:
                    connection.execute(text(f"UPDATE {OUTBOX_TABLE} SET RETRY_COUNT = RETRY_COUNT + 1, LAST_ERROR = :error WHERE EVENT_ID = :event_id"), {"error": str(exc)[:1000], "event_id": row["event_id"]})
    finally:
        engine.dispose()


if __name__ == "__main__":
    interval = max(1, int(os.getenv("FCM_OUTBOX_POLL_SECONDS", "5")))
    while True:
        try:
            publish_pending_events()
        except Exception as error:
            print(f"FCM outbox connector error: {error}", flush=True)
        time.sleep(interval)
