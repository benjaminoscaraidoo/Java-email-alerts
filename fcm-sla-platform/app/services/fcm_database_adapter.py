import re
from datetime import UTC, datetime

from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

from app.core.secrets import decrypt_secret
from app.models.fcm_connection import FcmDatabaseConnection

_IDENTIFIER = re.compile(r"^[A-Za-z_][A-Za-z0-9_.$]*$")


class FcmDatabaseAdapter:
    """Read-only adapter for the configured FCM alert-export table.

    Expected source columns: alert_id, alert_number, status, created_at, alert_type,
    risk_level. `status = EVAL` suppresses all reminders. Recipients are managed
    centrally in the SLA platform, never sourced from FCM.
    """

    def fetch_not_evaluated(self, connection: FcmDatabaseConnection) -> list[dict]:
        if not _IDENTIFIER.fullmatch(connection.source_table):
            raise ValueError("Invalid FCM source table identifier")
        url = make_url(connection.db_url).set(username=connection.username, password=decrypt_secret(connection.encrypted_password))
        settings = get_settings()
        expected_dialects = {"POSTGRESQL": "postgresql", "MSSQL": "mssql", "ORACLE": "oracle"}
        database_type = connection.database_type.upper()
        if database_type not in expected_dialects or not url.drivername.startswith(expected_dialects[database_type]):
            raise ValueError(f"Database type {database_type} does not match database URL {url.drivername}")
        connect_args: dict = {}
        if url.drivername.startswith("postgresql"):
            connect_args["connect_timeout"] = settings.fcm_db_connect_timeout_seconds
        elif url.drivername.startswith("oracle"):
            connect_args["tcp_connect_timeout"] = settings.fcm_db_connect_timeout_seconds
        engine = create_engine(url, pool_pre_ping=True, connect_args=connect_args)
        query = text(f"SELECT alert_id, alert_number, status, created_at, alert_type, risk_level FROM {connection.source_table} WHERE UPPER(status) <> :evaluated_status")
        try:
            with engine.connect() as db:
                if url.drivername.startswith("postgresql"):
                    db.execute(text(f"SET LOCAL statement_timeout = {settings.fcm_db_query_timeout_seconds * 1000}"))
                elif url.drivername.startswith("oracle"):
                    db.connection.driver_connection.call_timeout = settings.fcm_db_query_timeout_seconds * 1000
                elif url.drivername.startswith("mssql"):
                    raw_connection = db.connection.driver_connection
                    if hasattr(raw_connection, "timeout"):
                        raw_connection.timeout = settings.fcm_db_query_timeout_seconds
                rows = db.execute(query, {"evaluated_status": "EVAL"}).mappings().all()
        finally:
            engine.dispose()
        results = []
        for row in rows:
            created_at = row.get("created_at") or datetime.now(UTC)
            if isinstance(created_at, str):
                created_at = datetime.fromisoformat(created_at.replace("Z", "+00:00"))
            if created_at.tzinfo is None:
                created_at = created_at.replace(tzinfo=UTC)
            results.append({**dict(row), "created_at": created_at.astimezone(UTC)})
        return results
