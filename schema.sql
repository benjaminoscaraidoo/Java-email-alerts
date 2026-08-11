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

INSERT INTO email_queue (recipient, subject, body)
VALUES ('someone@example.com', 'Test alert', 'This email was read from the database.');
