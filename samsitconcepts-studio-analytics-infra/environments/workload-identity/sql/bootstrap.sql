-- Run via approved DBA session ONLY, connected to dedicated sandbox database.
-- psql -X -v ON_ERROR_STOP=1 -v db_name=<approved_db> -f bootstrap.sql
-- Fails if role exists. Review prior role; do not silently take ownership.
BEGIN;
CREATE ROLE studio_analytics_app LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION;
GRANT rds_iam TO studio_analytics_app;
GRANT CONNECT ON DATABASE :"db_name" TO studio_analytics_app;
COMMIT;
-- No master credentials, schema CREATE, tables, or migration grants.
-- Review effective PUBLIC privileges on the isolated database; LAB29 adds schema privileges.
