"""Add dedicated synthetic order table (expand only)."""
import sqlalchemy as sa
from alembic import op

revision = "m08_01_orders"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    schema = "studio_analytics" if op.get_context().dialect.name == "postgresql" else None
    table = op.create_table("studio_orders", sa.Column("order_id", sa.String(32), primary_key=True),
                            sa.Column("product", sa.String(80), nullable=False),
                            sa.Column("total", sa.Numeric(12, 2), nullable=False),
                            sa.CheckConstraint("total >= 0", name="ck_order_total"), schema=schema)
    op.bulk_insert(table, [{"order_id": "SYN-M08-001", "product": "Portrait", "total": 125},
                           {"order_id": "SYN-M08-002", "product": "Wedding album", "total": 245},
                           {"order_id": "SYN-M08-003", "product": "Studio rental", "total": 98}])


def downgrade():
    raise RuntimeError("Destructive downgrade prohibited; DBA recovery assessment required")
