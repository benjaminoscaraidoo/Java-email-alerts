-- Apply to the SLA platform PostgreSQL database before enabling database-type selection.
ALTER TABLE fcm_database_connections
    ADD COLUMN IF NOT EXISTS database_type VARCHAR(20) NOT NULL DEFAULT 'POSTGRESQL';
