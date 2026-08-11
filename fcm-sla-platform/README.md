# FCM SLA Platform

Phase 1 foundation for a Temenos FCM SLA and alert-ageing service.

## Run locally

1. Copy `.env.example` to `.env` and set a secure `JWT_SECRET_KEY`.
2. Run `docker compose up --build`.
3. Open http://localhost:8000/docs.

The React operations console is available at http://localhost:5173 after `docker compose up --build`.

The first registered user is assigned the `ADMIN` role. Later registrations default to `INVESTIGATOR`.

## Phase 2 endpoints

Use the Swagger UI to create and manage alerts, assign investigators, update workflow status, review alert audit history, and configure SLA rules. The SLA deadlines and automated escalations are deliberately deferred to Phase 3.

## Phase 3 SLA operations

The scheduler evaluates open alerts every five minutes. It measures age only during 08:00–17:00 UTC on weekdays, excluding configurable country-specific or global holidays. Configure an SLA rule, optional escalation levels, and holidays through `/docs`; use `POST /api/v1/sla/evaluate` for an immediate manual evaluation.

## Phases 4–7

- `POST /api/v1/integrations/fcm/ingest` accepts mapped FCM alerts from a webhook or middleware. `POST /sync` pulls from FCM when `FCM_API_URL` and `FCM_API_TOKEN` are configured.
- Escalations create in-app notifications for active users in the configured target role. Email, Teams, Slack, and SMS providers can be added as delivery adapters without changing the workflow.
- Dashboard endpoints provide live summary, ageing, workload, breach-risk, and CSV export views.
- The breach-risk endpoint is an explainable deterministic operational score, not a trained AI model; it is a safe baseline for a future governed predictive model.

## FCM database polling and reminder workflow

Configure an FCM database connection in `POST /api/v1/integrations/fcm/database`. The password is encrypted at rest and never returned by the API. The configured export table must expose `alert_id`, `alert_number`, `status`, `created_at`, `alert_type`, `risk_level`, and `recipient_email` columns. The polling job runs every minute and ignores every row whose status is `EVAL`.

`FCM_DB_CONNECT_TIMEOUT_SECONDS` (default: 10) limits PostgreSQL/Oracle connection attempts. `FCM_DB_QUERY_TIMEOUT_SECONDS` (default: 30) limits the poll query. Set both in `.env` to match the bank network policy.

For each remaining row, reminders are sent to `recipient_email` at 0, 10, and 30 minutes from `created_at`. After 30 minutes, the system sends one escalation email to the configured recipients of the first matching SLA escalation level. Configure recipients with `POST /api/v1/sla/escalations/{escalation_id}/recipients` and SMTP settings in `.env`.

## Real-time FCM outbox connector

Use this path when FCM database polling latency is not acceptable:

1. The FCM DBA adapts and applies the matching [DBA task](fcm-outbox/FCM_DBA_OUTBOX_TASK.md): [PostgreSQL](fcm-outbox/postgresql_outbox_setup.sql), [MSSQL](fcm-outbox/mssql_outbox_setup.sql), or [Oracle](fcm-outbox/oracle_outbox_setup.sql). The trigger only writes to `FCM_SLA_EVENT_OUTBOX`, so it does not make network calls inside an FCM transaction.
2. Deploy the connector close to the FCM database. Set `FCM_OUTBOX_DATABASE_TYPE`, `FCM_OUTBOX_DATABASE_URL`, `FCM_OUTBOX_TABLE`, `SLA_EVENT_WEBHOOK_URL`, and a strong shared `FCM_EVENT_API_KEY`.
3. Start the optional service with `docker compose --profile fcm-connector up -d`.

The connector posts events every five seconds by default. The SLA API authenticates each call, records each `event_id` once, and processes non-`EVAL` alerts immediately. An `EVAL` event is accepted but generates no reminder.
