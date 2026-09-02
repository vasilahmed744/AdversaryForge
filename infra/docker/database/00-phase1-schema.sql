-- Phase 1 intentionally delegates application tables and seed data to the API
-- startup routine (SQLAlchemy).  This file verifies that the mounted database
-- initialization path is active without embedding credentials or lab flaws.
CREATE TABLE IF NOT EXISTS platform_metadata (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

INSERT INTO platform_metadata (key, value)
VALUES ('schema_phase', '1')
ON CONFLICT (key) DO UPDATE SET value = EXCLUDED.value;
