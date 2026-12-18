"""Forward-only migration hook; no application IAM role or DB master credentials."""
import json
import os
import re
from pathlib import Path
from types import SimpleNamespace

import psycopg
import sqlalchemy as sa
from alembic import command
from alembic.config import Config
from alembic.runtime.migration import MigrationContext
from sqlalchemy.pool import NullPool

from app.secure_runtime import pod_identity_session, verify_ca

HEAD = "m08_02_delivery"
LOCK = 81202932


def migration_config(connection):
    cfg = Config()
    cfg.set_main_option("script_location", str(Path(__file__).parent / "migrations"))
    cfg.attributes["connection"] = connection
    return cfg


def upgrade(connection, revision="head"):
    """Caller holds transaction and, for PostgreSQL, advisory transaction lock."""
    command.upgrade(migration_config(connection), revision)


def run():
    env = os.environ
    account, role = env["SANDBOX_ACCOUNT"], env["M08_MIGRATION_ROLE"]
    host, db = env["EXPECTED_DB_HOST"], env["EXPECTED_DB_NAME"]
    if not (env.get("ENVIRONMENT") == "dev" and env.get("AWS_REGION") == "us-east-1"
            and re.fullmatch(r"[0-9]{12}", account) and account != "000000000000"
            and re.fullmatch(rf"arn:aws:iam::{account}:role/studio-analytics-[a-z0-9-]+-m08-migrate", role)
            and re.fullmatch(r"[a-z0-9-]+\.cluster-[a-z0-9-]+\.us-east-1\.rds\.amazonaws\.com", host)
            and re.fullmatch(r"[a-z][a-z0-9_]{0,62}", db)
            and re.fullmatch(r"[a-f0-9]{64}", env["RDS_CA_SHA256"])
            and env.get("RDS_CA_PATH") == "/etc/studio-rds-ca/global-bundle.pem"):
        raise RuntimeError("Migration scope rejected")
    expected = json.loads(env["M08_RELEASE_EXPECTED"])
    if set(expected) != {"APP_VERSION", "GIT_COMMIT", "BUILD_NUMBER"} or any(env.get(k) != v for k, v in expected.items()):
        raise RuntimeError("Release metadata mismatch")
    settings = SimpleNamespace(region="us-east-1", ca_path=env["RDS_CA_PATH"], ca_sha256=env["RDS_CA_SHA256"])
    verify_ca(settings)
    session = pod_identity_session(settings)
    sts = session.client("sts").get_caller_identity()
    if sts["Account"] != account or not sts["Arn"].startswith(f"arn:aws:sts::{account}:assumed-role/{role.rsplit('/', 1)[1]}/"):
        raise RuntimeError("Migration identity mismatch")
    rds = session.client("rds")

    def connect():
        token = rds.generate_db_auth_token(DBHostname=host, Port=5432, DBUsername="studio_analytics_migrate", Region="us-east-1")
        return psycopg.connect(host=host, port=5432, dbname=db, user="studio_analytics_migrate", password=token,
                               sslmode="verify-full", sslrootcert=settings.ca_path, connect_timeout=5)

    engine = sa.create_engine("postgresql+psycopg://", creator=connect, poolclass=NullPool, hide_parameters=True)
    try:
        with engine.begin() as conn:
            conn.execute(sa.text("SET LOCAL lock_timeout = '5s'"))
            conn.execute(sa.text("SET LOCAL statement_timeout = '60s'"))
            who = conn.execute(sa.text("SELECT current_user, pg_try_advisory_xact_lock(:lock)"), {"lock": LOCK}).one()
            if tuple(who) != ("studio_analytics_migrate", True):
                raise RuntimeError("Migration lock or identity rejected")
            upgrade(conn)
            current = MigrationContext.configure(conn, opts={"version_table_schema":"studio_analytics"}).get_current_revision()
            if current != HEAD:
                raise RuntimeError("Wrong schema revision")
        print("M08 migration committed; revision", HEAD)
    finally:
        engine.dispose()


if __name__ == "__main__":
    try:
        run()
    except Exception:
        # Never print connection parameters, passwords or SQL diagnostics.
        raise SystemExit("Migration failed; stop rollout and assess database recovery") from None
