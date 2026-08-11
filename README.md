# Java Email Alerts

Small Java program that reads pending emails from a database table and sends them through SMTP.

## Requirements

- Java 17+
- Maven
- Microsoft SQL Server
- SMTP account, for example Gmail, Outlook, SendGrid, Mailgun, or your company mail server

## Database Table

Run the SQL in `schema.sql` to create a sample queue table:

```sql
CREATE TABLE email_queue (
    id BIGINT IDENTITY(1,1) PRIMARY KEY,
    recipient NVARCHAR(320) NOT NULL,
    subject NVARCHAR(255) NOT NULL,
    body NVARCHAR(MAX) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'PENDING',
    attempts INT NOT NULL DEFAULT 0,
    last_error NVARCHAR(1000) NULL,
    created_at DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME(),
    sent_at DATETIME2 NULL
);
```

Rows with `status = 'PENDING'` are sent. Successful rows are changed to `SENT`; failed rows stay `PENDING` until `MAX_ATTEMPTS` is reached.

## SQL Server Trigger

Use `trigger.sql` as the template for adding rows to `email_queue` after another table is updated.

Edit these placeholders before running it:

- `dbo.source_table`: the table being updated
- `notes`: the column that may contain the key phrase
- `requester_email`: the column containing the recipient email address
- `approved for payment`: the phrase that should create an email alert

The trigger inserts only when the updated row now contains the phrase and the old row did not. That prevents repeat queue rows when unrelated columns are updated later.

## Configuration

Set these environment variables before running the app:

```powershell
$env:DB_URL="jdbc:sqlserver://localhost:1433;databaseName=alerts_db;encrypt=true;trustServerCertificate=true"
$env:DB_USER="sa"
$env:DB_PASSWORD="your_db_password"

$env:SMTP_HOST="smtp.gmail.com"
$env:SMTP_PORT="587"
$env:SMTP_USER="your_email@gmail.com"
$env:SMTP_PASSWORD="your_app_password"
$env:SMTP_FROM="your_email@gmail.com"
```

Optional settings:

```powershell
$env:SMTP_STARTTLS="true"
$env:BATCH_SIZE="25"
$env:MAX_ATTEMPTS="3"
```

## Build and Run

```powershell
mvn clean package
java -jar target/java-email-alerts-1.0.0.jar
```

## How It Works

1. Connects to the database using `DB_URL`, `DB_USER`, and `DB_PASSWORD`.
2. Reads pending rows from `email_queue`.
3. Sends each message using the SMTP settings.
4. Updates each row to `SENT` or records the failure in `last_error`.
