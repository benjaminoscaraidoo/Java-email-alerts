# FCM DBA task: real-time SLA outbox

## Objective

Publish an event whenever an FCM alert is created or its evaluation status changes, without adding HTTP/email work to the FCM transaction.

## Required work

1. Confirm the FCM database technology: PostgreSQL, Microsoft SQL Server, or Oracle.
2. Identify and map the FCM alert table and these fields: stable alert ID, alert number, status, original creation time, alert type, risk level, and recipient email.
3. Adapt and apply exactly one template:
   - `postgresql_outbox_setup.sql`
   - `mssql_outbox_setup.sql`
   - `oracle_outbox_setup.sql`
4. Create a least-privilege connector account with `SELECT` and `UPDATE` only on `FCM_SLA_EVENT_OUTBOX`.
5. Provide the matching connection URL to the SLA platform team. Examples:
   - PostgreSQL: `postgresql+psycopg://user:password@host:5432/fcm`
   - MSSQL: `mssql+pymssql://user:password@host:1433/fcm`
   - Oracle: `oracle+oracledb://user:password@host:1521/?service_name=FCM`

## Acceptance criteria

- Creating an FCM alert adds one outbox row.
- Changing the alert status from `OPEN` to `EVAL` adds one additional row.
- Re-saving the same status does not add an outbox row.
- The FCM transaction succeeds even if the SLA connector is offline.
- The connector account cannot alter FCM alert records.

## Security requirements

- Do not call HTTP, SMTP, or the SLA API directly from the database trigger.
- Restrict the connector to its source network and rotate its database password and API key according to bank policy.
