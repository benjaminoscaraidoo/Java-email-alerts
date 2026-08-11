# FCM DBA task: MSSQL real-time SLA outbox

## Objective

Publish a durable outbox event when an FCM alert is created or its status changes, without adding network or email work to the FCM transaction.

## Required work

1. Map the actual FCM alert table and fields for alert ID, alert number, status, original creation time, alert type, risk level, and recipient email.
2. Adapt and execute [mssql_outbox_setup.sql](mssql_outbox_setup.sql), replacing `dbo.FCM_ALERTS` and sample column names.
3. Create a least-privilege connector login with only `SELECT` and `UPDATE` on `dbo.FCM_SLA_EVENT_OUTBOX`.
4. Provide the connector URL: `mssql+pymssql://user:password@host:1433/fcm`.

## Acceptance criteria

- An inserted FCM alert creates one row in `dbo.FCM_SLA_EVENT_OUTBOX`.
- A status change to `EVAL` creates one additional outbox row.
- Updating any other field without a status change creates no outbox row.
- FCM processes alerts when the SLA connector is offline.
- The connector login cannot update the FCM alert table.

## Security requirements

- Do not put HTTP or email calls in the trigger.
- Restrict connector network access, rotate its password/API key, and monitor rows where `DELIVERED_AT IS NULL`.
