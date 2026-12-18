-- DBA: connect ONLY to approved disposable DB. M07 application role must already exist.
-- psql -X -v ON_ERROR_STOP=1 -v db_name=<approved_db> -f bootstrap.sql
BEGIN;
CREATE ROLE studio_analytics_migrate LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION;
GRANT rds_iam TO studio_analytics_migrate;
GRANT CONNECT ON DATABASE :"db_name" TO studio_analytics_migrate;
CREATE SCHEMA studio_analytics AUTHORIZATION studio_analytics_migrate;
REVOKE ALL ON SCHEMA studio_analytics FROM PUBLIC;
GRANT USAGE ON SCHEMA studio_analytics TO studio_analytics_app;
-- Grant only SELECT on the app table AFTER migration. No default grants on alembic_version.
COMMIT;
