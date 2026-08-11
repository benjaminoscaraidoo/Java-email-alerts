/*
    SQL Server trigger template.

    Replace these names before running:
    - dbo.source_table: the table being updated
    - notes: the text column that may contain the key phrase
    - requester_email: the column containing the recipient address
    - approved for payment: the key phrase to search for
*/

CREATE OR ALTER TRIGGER dbo.trg_source_table_email_queue
ON dbo.source_table
AFTER UPDATE
AS
BEGIN
    SET NOCOUNT ON;

    IF NOT UPDATE(notes)
    BEGIN
        RETURN;
    END;

    INSERT INTO dbo.email_queue (recipient, subject, body)
    SELECT
        i.requester_email,
        CONCAT('Alert for record ', i.id),
        CONCAT(
            'Record ', i.id,
            ' was updated and contains the key phrase.',
            CHAR(13), CHAR(10),
            'Current notes: ', i.notes
        )
    FROM inserted i
    INNER JOIN deleted d ON d.id = i.id
    WHERE i.notes LIKE '%approved for payment%'
      AND (d.notes IS NULL OR d.notes NOT LIKE '%approved for payment%')
      AND i.requester_email IS NOT NULL
      AND LTRIM(RTRIM(i.requester_email)) <> '';
END;
