-- Enable pgvector for the vin_agent database.
-- Runs only when the PostgreSQL data volume is initialized for the first time.
CREATE EXTENSION IF NOT EXISTS vector;
