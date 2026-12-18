"""Only programmatic migration with an explicitly supplied connection."""
from alembic import context

connection = context.config.attributes.get("connection")
if connection is None or context.is_offline_mode():
    raise RuntimeError("Use reviewed migration runner with dedicated connection")

context.configure(connection=connection,
                  version_table_schema="studio_analytics" if connection.dialect.name == "postgresql" else None,
                  transactional_ddl=connection.dialect.name == "postgresql")
with context.begin_transaction():
    context.run_migrations()
