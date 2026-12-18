"""Run migration on an isolated Unix-socket-only PostgreSQL test cluster."""
import sys
from pathlib import Path

import sqlalchemy as sa
from alembic.runtime.migration import MigrationContext
from sqlalchemy.engine import URL

from app.migrate import HEAD, LOCK, upgrade

sock=Path(sys.argv[1]).resolve()
if not sock.is_dir() or not sock.name.startswith("m08-pg-"):
    raise SystemExit("Dedicated temporary socket directory required")
url=URL.create("postgresql+psycopg", database="postgres", query={"host":str(sock),"port":"55432"})
engine=sa.create_engine(url,hide_parameters=True)
with engine.begin() as conn:
    conn.execute(sa.text("CREATE SCHEMA studio_analytics"))
    assert conn.execute(sa.text("SELECT pg_try_advisory_xact_lock(:lock)"),{"lock":LOCK}).scalar() is True
    with engine.begin() as contender:
        assert contender.execute(sa.text("SELECT pg_try_advisory_xact_lock(:lock)"),{"lock":LOCK}).scalar() is False
    upgrade(conn,"m08_01_orders")
    assert conn.execute(sa.text("SELECT count(*),sum(total) FROM studio_analytics.studio_orders")).one()==(3,468)
try:
    with engine.begin() as conn:
        upgrade(conn)
        raise RuntimeError("deliberate transaction rollback")
except RuntimeError as e:
    if str(e)!="deliberate transaction rollback":
        raise
with engine.begin() as conn:
    ctx=MigrationContext.configure(conn,opts={"version_table_schema":"studio_analytics"})
    assert ctx.get_current_revision()=="m08_01_orders"
    assert "delivery_status" not in {c["name"] for c in sa.inspect(conn).get_columns("studio_orders",schema="studio_analytics")}
    upgrade(conn)
    upgrade(conn)
    assert ctx.get_current_revision()==HEAD
    assert conn.execute(sa.text("SELECT count(*),sum(total) FROM studio_analytics.studio_orders")).one()==(3,468)
engine.dispose()
print("PostgreSQL migration, lock contention, rollback, idempotence and old-reader compatibility PASS")
